"""Every Stripe API call the platform makes, in one place.

Design (from Stripe's Connect, Billing and Payments best practices):
- SaaS platform with direct charges: each business is the merchant of record.
- Connected accounts use Accounts v2 with dashboard "full", fees and losses
  collected by Stripe, and two configurations:
    * merchant  -> the business accepts card payments from its own customers;
    * customer  -> the platform bills the business its SaaS subscription
                   through `customer_account` (no separate v1 Customer).
- All payment UIs are Stripe-hosted Checkout; no card data touches this app.
- `payment_method_types` is never passed, so dynamic payment methods apply.
"""

import math

import stripe

# Labels for comparing Checkout flows in the Dashboard (fixed 8-letter suffix).
INTEGRATION_ID_SAAS = "platform-saas-plan-qhtvmzkd"
INTEGRATION_ID_SELLER_PAYMENT = "seller-one-time-rbwnxlcy"
INTEGRATION_ID_SELLER_SUBSCRIPTION = "seller-subscription-gjpsfeua"

ACCOUNT_INCLUDE = ["configuration.merchant", "configuration.customer", "requirements"]


class NotReadyForPayments(Exception):
    """The connected account cannot take card payments yet."""


class UnknownPrice(Exception):
    """The price doesn't exist on this business's account, or is archived."""


def make_client(secret_key: str) -> stripe.StripeClient:
    if not secret_key:
        raise RuntimeError("STRIPE_SECRET_KEY is not set")
    # The SDK pins the API version it was built for (2026-11-18.endive for 17.1.0).
    return stripe.StripeClient(secret_key)


def card_payments_status(account) -> str:
    """Read the v2 capability status (never the deprecated charges_enabled)."""
    try:
        return account.configuration.merchant.capabilities.card_payments.status
    except AttributeError:
        return "unknown"


class StripeService:
    def __init__(self, client: stripe.StripeClient, settings):
        self.client = client
        self.settings = settings

    # ---- Connect: connected accounts ------------------------------------

    def create_connected_account(self, *, name: str, email: str):
        return self.client.v2.core.accounts.create(
            {
                "contact_email": email,
                "display_name": name,
                "identity": {"country": "us"},
                "dashboard": "full",
                "defaults": {
                    "currency": "usd",
                    "responsibilities": {
                        "fees_collector": "stripe",
                        "losses_collector": "stripe",
                    },
                },
                "configuration": {
                    "customer": {},
                    "merchant": {"capabilities": {"card_payments": {"requested": True}}},
                },
                "include": ACCOUNT_INCLUDE,
            }
        )

    def retrieve_account(self, account_id: str):
        return self.client.v2.core.accounts.retrieve(
            account_id, {"include": ACCOUNT_INCLUDE}
        )

    def create_onboarding_link(self, account_id: str, business_id: int):
        base = self.settings.base_url
        return self.client.v2.core.account_links.create(
            {
                "account": account_id,
                "use_case": {
                    "type": "account_onboarding",
                    "account_onboarding": {
                        # Must create a fresh link and redirect (links are single-use).
                        "refresh_url": f"{base}/businesses/{business_id}/onboarding",
                        "return_url": f"{base}/businesses/{business_id}/onboarding/return",
                    },
                },
            }
        )

    def create_account_session(self, account_id: str):
        """Client secret for Connect embedded components in your web UI."""
        return self.client.v1.account_sessions.create(
            {
                "account": account_id,
                "components": {
                    "account_onboarding": {"enabled": True},
                    # Keeps accounts healthy as requirements change.
                    "notification_banner": {"enabled": True},
                    "account_management": {"enabled": True},
                    "payments": {"enabled": True},
                    "payouts": {"enabled": True},
                },
            }
        )

    def ensure_can_take_payments(self, account_id: str) -> None:
        status = card_payments_status(self.retrieve_account(account_id))
        if status != "active":
            raise NotReadyForPayments(
                f"card_payments is '{status}'; finish onboarding first"
            )

    # ---- Billing: the platform's own SaaS subscription ------------------

    def saas_price_ids(self) -> dict:
        prices = self.client.v1.prices.list(
            {"lookup_keys": list(self.settings.saas_price_lookup_keys), "active": True}
        )
        return {p.lookup_key: p.id for p in prices.data}

    def create_saas_checkout(self, *, account_id: str, price_id: str, business_id: int):
        base = self.settings.base_url
        return self.client.v1.checkout.sessions.create(
            {
                "mode": "subscription",
                # Bill the business through its v2 customer configuration.
                "customer_account": account_id,
                "line_items": [{"price": price_id, "quantity": 1}],
                "integration_identifier": INTEGRATION_ID_SAAS,
                "success_url": f"{base}/businesses/{business_id}/billing?session_id={{CHECKOUT_SESSION_ID}}",
                "cancel_url": f"{base}/businesses/{business_id}/billing",
            }
        )

    def create_saas_portal(self, *, account_id: str, business_id: int):
        return self.client.v1.billing_portal.sessions.create(
            {
                "customer_account": account_id,
                "return_url": f"{self.settings.base_url}/businesses/{business_id}/billing",
            }
        )

    # ---- Payments + Billing on each business (direct charges) -----------

    def application_fee_amount(self, unit_amount: int, quantity: int) -> int:
        return math.floor(unit_amount * quantity * self.settings.platform_fee_percent / 100)

    def create_seller_product(self, *, account_id: str, name: str, unit_amount: int,
                              interval: str | None = None):
        """One Product per plan or item, created on the business's own account."""
        opts = {"stripe_account": account_id}
        product = self.client.v1.products.create({"name": name}, opts)
        price = {"product": product.id, "unit_amount": unit_amount, "currency": "usd"}
        if interval:
            price["recurring"] = {"interval": interval}
        return self.client.v1.prices.create(price, opts)

    def create_seller_checkout(self, *, account_id: str, price_id: str, quantity: int = 1):
        """Checkout for an end customer buying from a business.

        A recurring price becomes a subscription with application_fee_percent;
        a one-time price becomes a payment with application_fee_amount.
        """
        self.ensure_can_take_payments(account_id)
        opts = {"stripe_account": account_id}
        try:
            price = self.client.v1.prices.retrieve(price_id, None, opts)
        except stripe.InvalidRequestError as exc:
            raise UnknownPrice(price_id) from exc
        if not price.active:
            raise UnknownPrice(price_id)
        base = self.settings.base_url
        params = {
            "line_items": [{"price": price_id, "quantity": quantity}],
            "success_url": f"{base}/checkout/success?session_id={{CHECKOUT_SESSION_ID}}",
            "cancel_url": f"{base}/checkout/cancel",
        }
        if price.recurring:
            params["mode"] = "subscription"
            params["integration_identifier"] = INTEGRATION_ID_SELLER_SUBSCRIPTION
            params["subscription_data"] = {
                "application_fee_percent": self.settings.platform_fee_percent
            }
        else:
            params["mode"] = "payment"
            params["integration_identifier"] = INTEGRATION_ID_SELLER_PAYMENT
            params["payment_intent_data"] = {
                "application_fee_amount": self.application_fee_amount(
                    price.unit_amount, quantity
                )
            }
        return self.client.v1.checkout.sessions.create(params, opts)

    # ---- Webhook parsing (signatures always verified) -------------------

    def parse_snapshot_event(self, payload: bytes, sig_header: str, secret: str):
        return self.client.construct_event(payload, sig_header, secret)

    def parse_thin_event(self, payload: bytes, sig_header: str, secret: str):
        return self.client.parse_event_notification(payload, sig_header, secret)

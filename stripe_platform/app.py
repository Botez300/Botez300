"""Flask app: a SaaS platform on Stripe Connect + Billing + Payments.

Run:  python -m stripe_platform.app   (from the repo root, with env vars set)

Access:
- /auth/*                 register, sign in, sign out, current user
- /businesses/<id>/...    signed-in owner of that business only
- /stores/<id>/checkout   public: end customers buying from a business
- /checkout/*, /webhooks/* public (webhooks are verified by Stripe signature)
"""

import logging

import stripe
from flask import Flask, abort, g, jsonify, redirect, request

from .auth import configure_sessions, csrf_guard, login_required, owned_business, register_auth_routes
from .config import load_settings
from .store import Store
from .stripe_service import NotReadyForPayments, StripeService, UnknownPrice, card_payments_status, make_client
from .webhooks import handle_connect_event, handle_platform_event, handle_thin_event

log = logging.getLogger("stripe_platform")


def create_app(settings=None, service=None, store=None) -> Flask:
    settings = settings or load_settings()
    service = service or StripeService(make_client(settings.stripe_secret_key), settings)
    store = store or Store(settings.database_path)

    app = Flask(__name__)
    configure_sessions(app, settings)
    app.before_request(csrf_guard(settings))
    register_auth_routes(app, store)
    owner_only = login_required(store)

    def business_or_404(business_id):
        return owned_business(store, business_id)

    def body():
        return request.get_json(silent=True) or {}

    # ---- Connect onboarding --------------------------------------------

    @app.post("/businesses")
    @owner_only
    def create_business():
        data = body()
        name, email = data.get("name"), data.get("email") or g.user["email"]
        if not name:
            return jsonify(error="name is required"), 400
        account = service.create_connected_account(name=name, email=email)
        business_id = store.create_business(
            g.user["id"], name, email, account.id, card_payments_status(account)
        )
        return jsonify(business_id=business_id, stripe_account_id=account.id), 201

    @app.get("/businesses/<int:business_id>/onboarding")
    @owner_only
    def onboarding(business_id):
        # Also the refresh_url: always mint a new single-use link.
        biz = business_or_404(business_id)
        link = service.create_onboarding_link(biz["stripe_account_id"], business_id)
        return redirect(link.url)

    @app.get("/businesses/<int:business_id>/onboarding/return")
    @owner_only
    def onboarding_return(business_id):
        # Returning here does not mean onboarding is complete: re-check status.
        biz = business_or_404(business_id)
        status = card_payments_status(service.retrieve_account(biz["stripe_account_id"]))
        store.set_card_payments_status(biz["stripe_account_id"], status)
        return jsonify(business_id=business_id, card_payments=status)

    @app.post("/businesses/<int:business_id>/account_session")
    @owner_only
    def account_session(business_id):
        biz = business_or_404(business_id)
        session = service.create_account_session(biz["stripe_account_id"])
        return jsonify(client_secret=session.client_secret)

    # ---- Billing: your SaaS plan ---------------------------------------

    @app.get("/businesses/<int:business_id>/billing")
    @owner_only
    def billing_status(business_id):
        biz = business_or_404(business_id)
        return jsonify(
            subscription_id=biz["saas_subscription_id"],
            status=biz["saas_subscription_status"],
            plans=service.saas_price_ids(),
        )

    @app.post("/businesses/<int:business_id>/billing/checkout")
    @owner_only
    def saas_checkout(business_id):
        biz = business_or_404(business_id)
        plan = body().get("plan")
        prices = service.saas_price_ids()
        if plan not in prices:
            return jsonify(error=f"unknown plan; choose one of {sorted(prices)}"), 400
        session = service.create_saas_checkout(
            account_id=biz["stripe_account_id"], price_id=prices[plan], business_id=business_id
        )
        return jsonify(url=session.url)

    @app.post("/businesses/<int:business_id>/billing/portal")
    @owner_only
    def saas_portal(business_id):
        biz = business_or_404(business_id)
        portal = service.create_saas_portal(
            account_id=biz["stripe_account_id"], business_id=business_id
        )
        return jsonify(url=portal.url)

    # ---- Each business selling to its own customers ---------------------

    @app.post("/businesses/<int:business_id>/products")
    @owner_only
    def create_product(business_id):
        biz = business_or_404(business_id)
        data = body()
        try:
            unit_amount = int(data["unit_amount"])
        except (KeyError, TypeError, ValueError):
            return jsonify(error="unit_amount (in cents) is required"), 400
        interval = data.get("interval")
        if interval not in (None, "day", "week", "month", "year"):
            return jsonify(error="interval must be day, week, month or year"), 400
        if not data.get("name") or unit_amount <= 0:
            return jsonify(error="name and a positive unit_amount are required"), 400
        price = service.create_seller_product(
            account_id=biz["stripe_account_id"], name=data["name"],
            unit_amount=unit_amount, interval=interval,
        )
        return jsonify(price_id=price.id, recurring=bool(interval)), 201

    @app.post("/stores/<int:business_id>/checkout")
    def seller_checkout(business_id):
        # Public: the buyer is the business's customer, not a platform user.
        biz = store.get_business(business_id)
        if not biz:
            abort(404)
        data = body()
        price_id = data.get("price_id")
        if not isinstance(price_id, str) or not price_id.startswith("price_"):
            return jsonify(error="price_id is required"), 400
        quantity = data.get("quantity", 1)
        if not isinstance(quantity, int) or isinstance(quantity, bool) or not 1 <= quantity <= 99:
            return jsonify(error="quantity must be a whole number from 1 to 99"), 400
        try:
            session = service.create_seller_checkout(
                account_id=biz["stripe_account_id"], price_id=price_id, quantity=quantity,
            )
        except NotReadyForPayments:
            return jsonify(error="this store can't take payments yet"), 409
        except UnknownPrice:
            # Missing, archived, or belonging to another account.
            return jsonify(error="unknown price"), 404
        return jsonify(url=session.url)

    @app.get("/checkout/success")
    def checkout_success():
        # Display only. Fulfilment happens in the webhook handler.
        return jsonify(message="Thanks! Your payment is being confirmed.")

    @app.get("/checkout/cancel")
    def checkout_cancel():
        return jsonify(message="Checkout cancelled.")

    # ---- Webhooks --------------------------------------------------------

    def _verified(parse, secret):
        if not secret:
            log.error("Webhook secret not configured")
            abort(500)
        try:
            return parse(request.get_data(), request.headers.get("Stripe-Signature"), secret)
        except (ValueError, stripe.SignatureVerificationError):
            abort(400)

    @app.post("/webhooks/stripe")
    def platform_webhook():
        event = _verified(service.parse_snapshot_event, settings.webhook_secret)
        handle_platform_event(event, service, store)
        return "", 200

    @app.post("/webhooks/stripe/connect")
    def connect_webhook():
        event = _verified(service.parse_snapshot_event, settings.connect_webhook_secret)
        handle_connect_event(event, service, store)
        return "", 200

    @app.post("/webhooks/stripe/v2")
    def thin_webhook():
        notification = _verified(service.parse_thin_event, settings.thin_webhook_secret)
        handle_thin_event(notification, service, store)
        return "", 200

    return app


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    create_app().run(port=4242)

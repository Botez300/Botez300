"""Offline tests: Stripe API calls are mocked; webhook signatures are real."""

import hashlib
import hmac
import json
import os
import tempfile
import time
import unittest
from types import SimpleNamespace
from unittest import mock

import stripe

from stripe_platform.app import create_app
from stripe_platform.config import Settings
from stripe_platform.store import Store
from stripe_platform.stripe_service import StripeService

SECRET, CONNECT_SECRET, THIN_SECRET = "whsec_platform", "whsec_connect", "whsec_thin"


def ns(**kw):
    return SimpleNamespace(**kw)


def merchant_account(acct_id, status):
    return ns(id=acct_id, configuration=ns(merchant=ns(
        capabilities=ns(card_payments=ns(status=status)))))


def sign(payload: str, secret: str) -> str:
    ts = int(time.time())
    sig = hmac.new(secret.encode(), f"{ts}.{payload}".encode(), hashlib.sha256).hexdigest()
    return f"t={ts},v1={sig}"


def event(etype, obj, account=None, event_id=None):
    data = {"id": event_id or f"evt_{etype}_{obj['id']}", "object": "event", "type": etype,
            "data": {"object": obj}}
    if account:
        data["account"] = account
    return json.dumps(data)


class PlatformTest(unittest.TestCase):
    def setUp(self):
        fd, self.db = tempfile.mkstemp(suffix=".sqlite3")
        os.close(fd)
        self.settings = Settings(
            stripe_secret_key="sk_test_dummy", webhook_secret=SECRET,
            connect_webhook_secret=CONNECT_SECRET, thin_webhook_secret=THIN_SECRET,
            base_url="https://platform.example", platform_fee_percent=2.5,
            saas_price_lookup_keys=("pro_monthly",), database_path=self.db,
        )
        self.client = stripe.StripeClient("sk_test_dummy")
        self.service = StripeService(self.client, self.settings)
        self.store = Store(self.db)
        self.app = create_app(self.settings, self.service, self.store).test_client()
        self.biz_id = self.store.create_business("Acme", "a@example.com", "acct_1", "restricted")

    def tearDown(self):
        os.remove(self.db)

    def post_webhook(self, path, payload, secret):
        return self.app.post(path, data=payload,
                             headers={"Stripe-Signature": sign(payload, secret),
                                      "Content-Type": "application/json"})

    # ---- Connect ---------------------------------------------------------

    def test_create_business_uses_accounts_v2_saas_defaults(self):
        with mock.patch.object(self.client.v2.core.accounts, "create",
                               return_value=merchant_account("acct_new", "restricted")) as create:
            res = self.app.post("/businesses", json={"name": "Shop", "email": "s@example.com"})
        self.assertEqual(res.status_code, 201)
        params = create.call_args.args[0]
        self.assertEqual(params["dashboard"], "full")
        self.assertEqual(params["defaults"]["responsibilities"],
                         {"fees_collector": "stripe", "losses_collector": "stripe"})
        self.assertIn("customer", params["configuration"])
        self.assertTrue(params["configuration"]["merchant"]["capabilities"]["card_payments"]["requested"])
        self.assertNotIn("type", params)
        self.assertEqual(self.store.get_business_by_account("acct_new")["card_payments_status"], "restricted")

    def test_onboarding_redirects_to_fresh_link(self):
        with mock.patch.object(self.client.v2.core.account_links, "create",
                               return_value=ns(url="https://connect.stripe.com/setup/x")) as create:
            res = self.app.get(f"/businesses/{self.biz_id}/onboarding")
        self.assertEqual(res.status_code, 302)
        self.assertEqual(res.headers["Location"], "https://connect.stripe.com/setup/x")
        use_case = create.call_args.args[0]["use_case"]["account_onboarding"]
        self.assertTrue(use_case["refresh_url"].endswith(f"/businesses/{self.biz_id}/onboarding"))

    # ---- Seller checkout (direct charges) -------------------------------

    def test_seller_checkout_blocked_until_card_payments_active(self):
        with mock.patch.object(self.service, "retrieve_account",
                               return_value=merchant_account("acct_1", "restricted")):
            res = self.app.post(f"/businesses/{self.biz_id}/checkout", json={"price_id": "price_1"})
        self.assertEqual(res.status_code, 409)

    def test_one_time_checkout_takes_application_fee_on_connected_account(self):
        price = ns(id="price_1", unit_amount=2000, recurring=None)
        with mock.patch.object(self.service, "retrieve_account",
                               return_value=merchant_account("acct_1", "active")), \
             mock.patch.object(self.client.v1.prices, "retrieve", return_value=price), \
             mock.patch.object(self.client.v1.checkout.sessions, "create",
                               return_value=ns(url="https://checkout.stripe.com/x")) as create:
            res = self.app.post(f"/businesses/{self.biz_id}/checkout",
                                json={"price_id": "price_1", "quantity": 2})
        self.assertEqual(res.status_code, 200)
        params, opts = create.call_args.args
        self.assertEqual(opts, {"stripe_account": "acct_1"})
        self.assertEqual(params["mode"], "payment")
        self.assertEqual(params["payment_intent_data"]["application_fee_amount"], 100)  # 2.5% of 4000
        self.assertNotIn("payment_method_types", params)

    def test_recurring_checkout_uses_application_fee_percent(self):
        price = ns(id="price_2", unit_amount=1500, recurring=ns(interval="month"))
        with mock.patch.object(self.service, "retrieve_account",
                               return_value=merchant_account("acct_1", "active")), \
             mock.patch.object(self.client.v1.prices, "retrieve", return_value=price), \
             mock.patch.object(self.client.v1.checkout.sessions, "create",
                               return_value=ns(url="https://checkout.stripe.com/y")) as create:
            self.app.post(f"/businesses/{self.biz_id}/checkout", json={"price_id": "price_2"})
        params = create.call_args.args[0]
        self.assertEqual(params["mode"], "subscription")
        self.assertEqual(params["subscription_data"], {"application_fee_percent": 2.5})

    # ---- SaaS billing -----------------------------------------------------

    def test_saas_checkout_bills_customer_account(self):
        with mock.patch.object(self.service, "saas_price_ids", return_value={"pro_monthly": "price_p"}), \
             mock.patch.object(self.client.v1.checkout.sessions, "create",
                               return_value=ns(url="https://checkout.stripe.com/z")) as create:
            res = self.app.post(f"/businesses/{self.biz_id}/billing/checkout", json={"plan": "pro_monthly"})
        self.assertEqual(res.status_code, 200)
        params = create.call_args.args[0]
        self.assertEqual(params["customer_account"], "acct_1")
        self.assertEqual(params["mode"], "subscription")
        self.assertNotIn("customer", params)

    def test_unknown_plan_rejected(self):
        with mock.patch.object(self.service, "saas_price_ids", return_value={"pro_monthly": "price_p"}):
            res = self.app.post(f"/businesses/{self.biz_id}/billing/checkout", json={"plan": "gold"})
        self.assertEqual(res.status_code, 400)

    # ---- Webhooks -----------------------------------------------------------

    def test_bad_signature_rejected(self):
        payload = event("customer.subscription.updated", {"id": "sub_1", "object": "subscription"})
        res = self.app.post("/webhooks/stripe", data=payload,
                            headers={"Stripe-Signature": sign(payload, "whsec_wrong")})
        self.assertEqual(res.status_code, 400)

    def test_platform_subscription_event_updates_saas_status(self):
        payload = event("customer.subscription.updated",
                        {"id": "sub_saas", "object": "subscription", "status": "past_due",
                         "customer_account": "acct_1"})
        self.assertEqual(self.post_webhook("/webhooks/stripe", payload, SECRET).status_code, 200)
        biz = self.store.get_business(self.biz_id)
        self.assertEqual((biz["saas_subscription_id"], biz["saas_subscription_status"]),
                         ("sub_saas", "past_due"))

    def test_delayed_payment_fulfilled_only_on_async_success(self):
        session = {"id": "cs_1", "object": "checkout.session", "mode": "payment",
                   "payment_status": "unpaid", "amount_total": 2000, "currency": "usd",
                   "subscription": None}
        self.post_webhook("/webhooks/stripe/connect",
                          event("checkout.session.completed", session, "acct_1"), CONNECT_SECRET)
        self.assertEqual(self.store.get_order("cs_1")["fulfilled"], 0)
        session["payment_status"] = "paid"
        self.post_webhook("/webhooks/stripe/connect",
                          event("checkout.session.async_payment_succeeded", session, "acct_1"),
                          CONNECT_SECRET)
        self.assertEqual(self.store.get_order("cs_1")["fulfilled"], 1)

    def test_duplicate_event_is_processed_once(self):
        session = {"id": "cs_2", "object": "checkout.session", "mode": "payment",
                   "payment_status": "paid", "amount_total": 500, "currency": "usd",
                   "subscription": None}
        payload = event("checkout.session.completed", session, "acct_1", event_id="evt_dup")
        with mock.patch("stripe_platform.webhooks.fulfil_order") as fulfil:
            self.post_webhook("/webhooks/stripe/connect", payload, CONNECT_SECRET)
            self.post_webhook("/webhooks/stripe/connect", payload, CONNECT_SECRET)
        self.assertEqual(fulfil.call_count, 1)

    def test_connect_risk_event_recorded(self):
        payload = event("charge.dispute.created", {"id": "dp_1", "object": "dispute"}, "acct_1")
        self.post_webhook("/webhooks/stripe/connect", payload, CONNECT_SECRET)
        self.assertEqual(self.store.risk_events()[0]["stripe_account_id"], "acct_1")

    def test_thin_event_refreshes_capability_status(self):
        payload = json.dumps({
            "id": "evt_thin_1", "object": "v2.core.event",
            "type": "v2.core.account[configuration.merchant].capability_status_updated",
            "created": "2026-12-14T00:00:00.000Z", "livemode": False, "context": None,
            "related_object": {"id": "acct_1", "type": "v2.core.account",
                               "url": "/v2/core/accounts/acct_1"},
        })
        with mock.patch.object(self.service, "retrieve_account",
                               return_value=merchant_account("acct_1", "active")):
            res = self.post_webhook("/webhooks/stripe/v2", payload, THIN_SECRET)
        self.assertEqual(res.status_code, 200)
        self.assertEqual(self.store.get_business(self.biz_id)["card_payments_status"], "active")


if __name__ == "__main__":
    unittest.main()

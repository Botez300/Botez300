"""Webhook event handlers. Webhooks are the source of truth for payment state.

Three endpoints, each with its own signing secret:
- platform events (your SaaS subscription billed to businesses),
- Connect events (payments and subscriptions on each business's account;
  these carry `event.account`),
- Accounts v2 thin events (connected-account capability changes).

Fulfilment happens here, never on the Checkout success page.
"""

import logging

from .stripe_service import card_payments_status

log = logging.getLogger("stripe_platform.webhooks")

RISK_EVENTS = {"charge.dispute.created", "charge.refunded", "radar.early_fraud_warning.created"}
SUBSCRIPTION_EVENTS = {
    "customer.subscription.created",
    "customer.subscription.updated",
    "customer.subscription.deleted",
}
INVOICE_EVENTS = {"invoice.paid", "invoice.payment_failed"}
CHECKOUT_PAID_EVENTS = {"checkout.session.completed", "checkout.session.async_payment_succeeded"}

# Subscribe the platform endpoint to these (and nothing else) in the Dashboard.
PLATFORM_EVENT_TYPES = sorted(
    CHECKOUT_PAID_EVENTS | {"checkout.session.async_payment_failed"}
    | SUBSCRIPTION_EVENTS | INVOICE_EVENTS | RISK_EVENTS
)
# The Connect endpoint ("Events on connected accounts") listens to the same set.
CONNECT_EVENT_TYPES = PLATFORM_EVENT_TYPES


def _get(obj, *path):
    for name in path:
        if obj is None:
            return None
        obj = getattr(obj, name, None)
    return obj


def _id(value):
    """Expandable fields arrive as an ID string or an expanded object."""
    return value if isinstance(value, str) or value is None else getattr(value, "id", None)


def _invoice_subscription_id(invoice):
    return _id(_get(invoice, "parent", "subscription_details", "subscription"))


def handle_platform_event(event, service, store) -> None:
    """Events on the platform account: your SaaS plan billed to each business."""
    if not store.mark_event_processed(event.id):
        return
    obj = event.data.object
    etype = event.type

    if etype in CHECKOUT_PAID_EVENTS and obj.mode == "subscription":
        account_id = _id(_get(obj, "customer_account"))
        if account_id and obj.payment_status != "unpaid":
            sub = service.client.v1.subscriptions.retrieve(_id(obj.subscription))
            store.set_saas_subscription(account_id, sub.id, sub.status)
    elif etype in SUBSCRIPTION_EVENTS:
        account_id = _id(_get(obj, "customer_account"))
        if account_id:
            store.set_saas_subscription(account_id, obj.id, obj.status)
    elif etype in INVOICE_EVENTS:
        sub_id = _invoice_subscription_id(obj)
        if sub_id:
            sub = service.client.v1.subscriptions.retrieve(sub_id)
            account_id = _id(_get(sub, "customer_account"))
            if account_id:
                store.set_saas_subscription(account_id, sub.id, sub.status)
        if etype == "invoice.payment_failed":
            log.warning("SaaS invoice %s failed; Stripe retries per your dunning settings", obj.id)
    elif etype in RISK_EVENTS:
        store.record_risk_event(event.id, etype, None, obj.id)
        log.warning("Risk event %s on platform object %s", etype, obj.id)


def fulfil_order(store, session_id: str) -> None:
    """Grant what was bought. Runs once per order (see mark_order_fulfilled)."""
    if store.mark_order_fulfilled(session_id):
        log.info("Fulfilled order %s", session_id)
        # Put your fulfilment here: email receipt, grant access, ship goods...


def handle_connect_event(event, service, store) -> None:
    """Events on connected accounts: businesses selling to their own customers."""
    account_id = _get(event, "account")
    if not account_id:
        log.error("Connect event %s has no account; check endpoint setup", event.id)
        return
    if not store.mark_event_processed(event.id):
        return
    obj = event.data.object
    etype = event.type
    opts = {"stripe_account": account_id}

    if etype in CHECKOUT_PAID_EVENTS or etype == "checkout.session.async_payment_failed":
        store.upsert_order(obj.id, account_id, obj.mode, obj.payment_status,
                           obj.amount_total, obj.currency)
        if obj.mode == "subscription" and obj.subscription:
            sub = service.client.v1.subscriptions.retrieve(_id(obj.subscription), None, opts)
            store.upsert_end_customer_subscription(sub.id, account_id, sub.status)
        # Delayed methods: completed arrives "unpaid"; fulfil on async success.
        if etype in CHECKOUT_PAID_EVENTS and obj.payment_status != "unpaid":
            fulfil_order(store, obj.id)
    elif etype in SUBSCRIPTION_EVENTS:
        store.upsert_end_customer_subscription(obj.id, account_id, obj.status)
    elif etype in INVOICE_EVENTS:
        sub_id = _invoice_subscription_id(obj)
        if sub_id:
            sub = service.client.v1.subscriptions.retrieve(sub_id, None, opts)
            store.upsert_end_customer_subscription(sub.id, account_id, sub.status)
    elif etype in RISK_EVENTS:
        store.record_risk_event(event.id, etype, account_id, obj.id)
        log.warning("Risk event %s on %s object %s", etype, account_id, obj.id)


def handle_thin_event(notification, service, store) -> None:
    """Accounts v2 thin events: re-read the account and store its capability status."""
    if not notification.type.startswith("v2.core.account"):
        return
    related = _get(notification, "related_object")
    account_id = _get(related, "id")
    if not account_id or not store.get_business_by_account(account_id):
        return
    status = card_payments_status(service.retrieve_account(account_id))
    store.set_card_payments_status(account_id, status)
    log.info("Account %s card_payments is now %s", account_id, status)

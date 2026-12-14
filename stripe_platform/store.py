"""Minimal SQLite store mapping your businesses to Stripe IDs and states.

Swap this for your real database. It keeps only what the app acts on:
Stripe stays the source of truth, and webhooks keep these rows in sync.
"""

import sqlite3
import threading

SCHEMA = """
CREATE TABLE IF NOT EXISTS businesses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL,
    stripe_account_id TEXT UNIQUE,
    card_payments_status TEXT,
    saas_subscription_id TEXT,
    saas_subscription_status TEXT
);
CREATE TABLE IF NOT EXISTS orders (
    checkout_session_id TEXT PRIMARY KEY,
    stripe_account_id TEXT NOT NULL,
    mode TEXT NOT NULL,
    payment_status TEXT NOT NULL,
    amount_total INTEGER,
    currency TEXT,
    fulfilled INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS end_customer_subscriptions (
    subscription_id TEXT PRIMARY KEY,
    stripe_account_id TEXT NOT NULL,
    status TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS risk_events (
    event_id TEXT PRIMARY KEY,
    type TEXT NOT NULL,
    stripe_account_id TEXT,
    object_id TEXT
);
CREATE TABLE IF NOT EXISTS processed_events (
    event_id TEXT PRIMARY KEY
);
"""


class Store:
    def __init__(self, path: str):
        self._conn = sqlite3.connect(path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._lock = threading.Lock()
        with self._lock:
            self._conn.executescript(SCHEMA)

    def _exec(self, sql, params=()):
        with self._lock:
            cur = self._conn.execute(sql, params)
            self._conn.commit()
            return cur

    def _one(self, sql, params=()):
        with self._lock:
            row = self._conn.execute(sql, params).fetchone()
            return dict(row) if row else None

    # Webhook idempotency: Stripe can deliver an event more than once.
    def mark_event_processed(self, event_id: str) -> bool:
        """Return True the first time an event is seen, False on a repeat."""
        cur = self._exec(
            "INSERT OR IGNORE INTO processed_events (event_id) VALUES (?)", (event_id,)
        )
        return cur.rowcount == 1

    def create_business(self, name, email, stripe_account_id, card_payments_status):
        cur = self._exec(
            "INSERT INTO businesses (name, email, stripe_account_id, card_payments_status)"
            " VALUES (?, ?, ?, ?)",
            (name, email, stripe_account_id, card_payments_status),
        )
        return cur.lastrowid

    def get_business(self, business_id):
        return self._one("SELECT * FROM businesses WHERE id = ?", (business_id,))

    def get_business_by_account(self, account_id):
        return self._one(
            "SELECT * FROM businesses WHERE stripe_account_id = ?", (account_id,)
        )

    def set_card_payments_status(self, account_id, status):
        self._exec(
            "UPDATE businesses SET card_payments_status = ? WHERE stripe_account_id = ?",
            (status, account_id),
        )

    def set_saas_subscription(self, account_id, subscription_id, status):
        self._exec(
            "UPDATE businesses SET saas_subscription_id = ?, saas_subscription_status = ?"
            " WHERE stripe_account_id = ?",
            (subscription_id, status, account_id),
        )

    def upsert_order(self, session_id, account_id, mode, payment_status, amount, currency):
        self._exec(
            "INSERT INTO orders (checkout_session_id, stripe_account_id, mode,"
            " payment_status, amount_total, currency) VALUES (?, ?, ?, ?, ?, ?)"
            " ON CONFLICT(checkout_session_id) DO UPDATE SET payment_status = excluded.payment_status",
            (session_id, account_id, mode, payment_status, amount, currency),
        )

    def mark_order_fulfilled(self, session_id) -> bool:
        """Return True only for the call that actually fulfilled the order."""
        cur = self._exec(
            "UPDATE orders SET fulfilled = 1 WHERE checkout_session_id = ? AND fulfilled = 0",
            (session_id,),
        )
        return cur.rowcount == 1

    def get_order(self, session_id):
        return self._one(
            "SELECT * FROM orders WHERE checkout_session_id = ?", (session_id,)
        )

    def upsert_end_customer_subscription(self, subscription_id, account_id, status):
        self._exec(
            "INSERT INTO end_customer_subscriptions (subscription_id, stripe_account_id, status)"
            " VALUES (?, ?, ?) ON CONFLICT(subscription_id) DO UPDATE SET status = excluded.status",
            (subscription_id, account_id, status),
        )

    def get_end_customer_subscription(self, subscription_id):
        return self._one(
            "SELECT * FROM end_customer_subscriptions WHERE subscription_id = ?",
            (subscription_id,),
        )

    def record_risk_event(self, event_id, type_, account_id, object_id):
        self._exec(
            "INSERT OR IGNORE INTO risk_events (event_id, type, stripe_account_id, object_id)"
            " VALUES (?, ?, ?, ?)",
            (event_id, type_, account_id, object_id),
        )

    def risk_events(self):
        with self._lock:
            return [dict(r) for r in self._conn.execute("SELECT * FROM risk_events")]

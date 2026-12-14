"""Settings for the Stripe platform, read from the environment only.

Secrets (the API key and webhook signing secrets) are never written in code.
In production, load them from your host's secrets vault into these variables.
"""

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    # Use a restricted key (rk_...) holding only the permissions this app needs.
    stripe_secret_key: str
    # Signing secret for the platform's own snapshot-event endpoint (/webhooks/stripe).
    webhook_secret: str
    # Signing secret for the Connect snapshot-event endpoint (/webhooks/stripe/connect).
    connect_webhook_secret: str
    # Signing secret for the Accounts v2 thin-event destination (/webhooks/stripe/v2).
    thin_webhook_secret: str
    # Public URL of this app, used for redirect URLs.
    base_url: str
    # Your cut of each payment a business takes, in percent (e.g. 2.5).
    platform_fee_percent: float
    # Lookup keys of your own SaaS plan Prices (created on the platform account).
    saas_price_lookup_keys: tuple
    database_path: str
    # Signs the login session cookie. Long random value, kept in your secrets vault.
    session_secret: str
    # Send the session cookie over HTTPS only. Turn off only for local http testing.
    secure_cookies: bool


def load_settings() -> Settings:
    keys = os.environ.get(
        "SAAS_PRICE_LOOKUP_KEYS", "platform_pro_monthly,platform_pro_annual"
    )
    return Settings(
        stripe_secret_key=os.environ.get("STRIPE_SECRET_KEY", ""),
        webhook_secret=os.environ.get("STRIPE_WEBHOOK_SECRET", ""),
        connect_webhook_secret=os.environ.get("STRIPE_CONNECT_WEBHOOK_SECRET", ""),
        thin_webhook_secret=os.environ.get("STRIPE_THIN_WEBHOOK_SECRET", ""),
        base_url=os.environ.get("APP_BASE_URL", "http://localhost:4242").rstrip("/"),
        platform_fee_percent=float(os.environ.get("PLATFORM_FEE_PERCENT", "2.5")),
        saas_price_lookup_keys=tuple(k.strip() for k in keys.split(",") if k.strip()),
        database_path=os.environ.get("DATABASE_PATH", "stripe_platform.sqlite3"),
        session_secret=os.environ.get("SESSION_SECRET", ""),
        secure_cookies=os.environ.get("SECURE_COOKIES", "true").lower() != "false",
    )

# Stripe platform: Connect + Billing + Payments

A US SaaS platform where businesses sign up, pay you a SaaS subscription, and
take payments (one-time and recurring) from their own customers. You take a
fee on each payment. Built with Flask and `stripe` 17.1.0 (API version
`2026-11-18.endive`).

## Integration plan

| Need | Stripe choice | Why |
|---|---|---|
| Businesses take payments from their own customers | **Connect, direct charges**. The business is the merchant of record. | It's a SaaS platform: businesses own their customers. |
| Connected accounts | **Accounts v2** (`/v2/core/accounts`) with `dashboard: "full"` and `fees_collector` / `losses_collector: "stripe"` | Stripe's SaaS defaults. Stripe owns negative-balance risk, and each business gets the full Dashboard. No legacy `type: express/custom/standard`. |
| Onboarding | Stripe-hosted **Account Links**, plus an **Account Session** for embedded components (`account_onboarding`, `notification_banner`, `account_management`, `payments`, `payouts`) | No sensitive identity data touches your servers. The notification banner keeps accounts compliant as requirements change. |
| Ready to sell? | v2 `configuration.merchant.capabilities.card_payments.status == "active"` | Not the deprecated `charges_enabled`. Checked before every seller checkout and kept fresh by v2 thin events. |
| Your SaaS fee charged to businesses | **Billing** subscription, paid through **Checkout** with `customer_account=acct_…`, and the **Customer Portal** for plan changes, cards and cancellation | Bills the business through the v2 account's customer configuration, so no separate v1 Customer. |
| Businesses' one-time sales | **Checkout** (`mode=payment`) on the connected account with `application_fee_amount` | Stripe-hosted UI, smallest PCI scope. |
| Businesses' subscriptions | **Checkout** (`mode=subscription`) on the connected account with `subscription_data.application_fee_percent` | Billing handles renewals, retries and dunning. |
| Payment methods | Dynamic: `payment_method_types` is never sent | Turn methods on and off in the Dashboard, with no code changes. |
| Payment state | **Webhooks**: three endpoints, signatures verified, events deduplicated | Fulfilment happens in the webhook, never on the success page. |

Not covered yet (decide before launch):
- **Password reset and email verification**: see the API section.
- **Stripe Tax**: if you or your businesses must collect US sales tax, set up Stripe Tax and its registrations *before* turning on `automatic_tax`. Without an active registration, Stripe collects no tax and raises no error. See https://docs.stripe.com/billing/taxes/collect-taxes.
- **Usage-based pricing**: if you add it later, Stripe recommends Metronome.

## Setup

1. **Keys.** In the Dashboard, create a **restricted key** (`rk_test_…`) with only the permissions this app uses: Connect accounts and account links, Account Sessions, Checkout Sessions, Billing Portal, Products, Prices, Subscriptions and Events. Don't use a full-access `sk_` key in production. Keep keys in your host's secrets vault, never in code or a committed `.env`.
2. **Sandboxes.** Develop in a separate Stripe sandbox, not your live account's shared test mode.
3. Install and configure:
   ```
   pip install -r stripe_platform/requirements.txt
   cp stripe_platform/.env.example .env   # fill in, never commit
   python -m stripe_platform.setup_catalog   # creates the SaaS plans (safe to re-run)
   python -m stripe_platform.app             # http://localhost:4242 (SECURE_COOKIES=false locally)
   ```
4. **Webhook endpoints** (Dashboard → Developers → Webhooks). Each has its own signing secret:

   | Endpoint | Listen to | Env var |
   |---|---|---|
   | `/webhooks/stripe` | Events on **your account** | `STRIPE_WEBHOOK_SECRET` |
   | `/webhooks/stripe/connect` | Events on **connected accounts** | `STRIPE_CONNECT_WEBHOOK_SECRET` |
   | `/webhooks/stripe/v2` | **Thin** (v2) events: `v2.core.account[configuration.merchant].capability_status_updated`, `v2.core.account.updated` | `STRIPE_THIN_WEBHOOK_SECRET` |

   Snapshot events for both v1 endpoints: `checkout.session.completed`, `checkout.session.async_payment_succeeded`, `checkout.session.async_payment_failed`, `customer.subscription.created`, `customer.subscription.updated`, `customer.subscription.deleted`, `invoice.paid`, `invoice.payment_failed`, `charge.dispute.created`, `charge.refunded`, `radar.early_fraud_warning.created`.

   Local testing: `stripe listen --forward-to localhost:4242/webhooks/stripe --forward-connect-to localhost:4242/webhooks/stripe/connect`.
5. **Customer Portal**: configure it once at Dashboard → Settings → Billing → Customer portal.

## API

Platform users (people who run businesses) sign in with email and password.
The login lives in a signed, `HttpOnly`, `SameSite=Lax` session cookie, sent
over HTTPS only unless `SECURE_COOKIES=false`. Every `/businesses/<id>` route
checks that the signed-in user owns `<id>`, and returns 404 for anyone else's
business so its ID isn't confirmed. POST requests must be JSON and, if the
browser sends an `Origin` header, come from `APP_BASE_URL`; this blocks
cross-site request forgery.

| Route | Who | What it does |
|---|---|---|
| `POST /auth/register` `{email, password}` | anyone | Creates a user (password at least 12 characters, hashed with scrypt) and signs them in |
| `POST /auth/login` `{email, password}` | anyone | Signs in; 5 failures per 15 minutes from one address returns 429 |
| `POST /auth/logout` | anyone | Signs out |
| `GET /auth/me` | signed in | Current user and their businesses |
| `POST /businesses` `{name, email?}` | signed in | Creates the v2 connected account, owned by you (email defaults to yours) |
| `GET /businesses/<id>/onboarding` | owner | Redirects to a fresh onboarding link (also the refresh URL) |
| `GET /businesses/<id>/onboarding/return` | owner | Re-checks the `card_payments` status |
| `POST /businesses/<id>/account_session` | owner | Client secret for Connect embedded components |
| `GET /businesses/<id>/billing` | owner | SaaS subscription status and plans |
| `POST /businesses/<id>/billing/checkout` `{plan}` | owner | Checkout for your SaaS plan |
| `POST /businesses/<id>/billing/portal` | owner | Customer Portal for the business |
| `POST /businesses/<id>/products` `{name, unit_amount, interval?}` | owner | Adds a product on the business's account |
| `POST /stores/<id>/checkout` `{price_id, quantity?}` | anyone | Checkout for that business's customers. Only that business's active prices work, and it returns 409 until the business is onboarded |
| `/webhooks/*` | Stripe | Verified by signature, not by session |

Production notes:
- The login throttle is kept in memory. With more than one app process, move it to a shared store such as Redis, or rate-limit at your proxy.
- No password reset or email verification yet. Add both before launch, or swap this module for your identity provider (Auth0, Cognito, Clerk...). `auth.py` is the only file that needs to change.

## Tests

```
python -m unittest stripe_platform.tests.test_platform
```

The Stripe API is mocked, and webhook signature checks are real.

## Before going live

- Live restricted key and `SESSION_SECRET`, kept in a secrets vault; separate keys per environment; IP access policy on the key.
- Live webhook endpoints and signing secrets.
- Set `PLATFORM_FEE_PERCENT`. If it's under about 4%, account for Stripe's processing fees in your pricing.
- Add a CSP header that allows `https://*.stripe.com` in `script-src`, `frame-src` and `connect-src` on pages that load Stripe.js.
- Go through https://docs.stripe.com/get-started/checklist/go-live.

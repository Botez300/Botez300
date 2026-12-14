"""Create the platform's own SaaS plans in Stripe (safe to re-run).

    python -m stripe_platform.setup_catalog

One Product per plan, with monthly and annual Prices as billing variants of it.
Edit PLANS for your real pricing. Lookup keys must match SAAS_PRICE_LOOKUP_KEYS.
"""

from .config import load_settings
from .stripe_service import make_client

PLANS = [
    {
        "name": "Platform Pro",
        "prices": [
            {"lookup_key": "platform_pro_monthly", "unit_amount": 4900, "interval": "month"},
            {"lookup_key": "platform_pro_annual", "unit_amount": 49000, "interval": "year"},
        ],
    },
]


def main():
    client = make_client(load_settings().stripe_secret_key)
    for plan in PLANS:
        keys = [p["lookup_key"] for p in plan["prices"]]
        existing = {p.lookup_key for p in client.v1.prices.list({"lookup_keys": keys}).data}
        missing = [p for p in plan["prices"] if p["lookup_key"] not in existing]
        if not missing:
            print(f"{plan['name']}: already set up")
            continue
        found = client.v1.products.search({"query": f"name:'{plan['name']}' AND active:'true'"}).data
        product = found[0] if found else client.v1.products.create({"name": plan["name"]})
        for p in missing:
            price = client.v1.prices.create({
                "product": product.id, "currency": "usd", "unit_amount": p["unit_amount"],
                "recurring": {"interval": p["interval"]}, "lookup_key": p["lookup_key"],
            })
            print(f"{plan['name']}: created {p['lookup_key']} -> {price.id}")


if __name__ == "__main__":
    main()

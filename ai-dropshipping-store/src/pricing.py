"""The margin engine — the part that decides whether you actually make money.

Given a supplier cost and your config, it computes the retail price, applies
charm pricing, and reports the unit economics so you can see the math before
anything goes live.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Priced:
    supplier_cost: float
    retail_price: float
    margin_usd: float          # gross margin per unit before ad spend
    margin_pct: float
    ad_budget_per_sale: float  # what you can spend acquiring one sale
    profit_after_ads: float    # margin_usd - ad_budget_per_sale (your take-home)


def _charm(price: float) -> float:
    """Round up to the nearest .99 (classic conversion nudge)."""
    whole = int(price)
    return whole + 0.99 if price <= whole + 0.99 else whole + 1 + 0.99


def price_product(supplier_cost: float, cfg) -> Priced:
    p = cfg.pricing
    mult = float(p.get("markup_multiplier", 3.0))
    ad_pct = float(p.get("ad_cost_allowance_pct", 30)) / 100.0

    retail = supplier_cost * mult
    if p.get("charm_pricing", True):
        retail = _charm(retail)

    margin_usd = retail - supplier_cost
    margin_pct = (margin_usd / retail * 100) if retail else 0.0
    ad_budget = retail * ad_pct
    profit_after_ads = margin_usd - ad_budget

    return Priced(
        supplier_cost=round(supplier_cost, 2),
        retail_price=round(retail, 2),
        margin_usd=round(margin_usd, 2),
        margin_pct=round(margin_pct, 1),
        ad_budget_per_sale=round(ad_budget, 2),
        profit_after_ads=round(profit_after_ads, 2),
    )

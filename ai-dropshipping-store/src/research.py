"""AI-driven product research.

Two stages, both powered by Claude:
  1. pick_niche()      -> researches the live market, returns one niche + why
  2. find_products()   -> finds concrete candidate products with supplier data
                          and a 0-100 "winner score", filtered by your config.

Everything Claude returns here is grounded in live web search, then squeezed
into a strict JSON shape so the rest of the pipeline can rely on it.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Any

from . import llm

# ── data model ───────────────────────────────────────────────────────────────


@dataclass
class Product:
    name: str
    category: str
    est_supplier_cost_usd: float   # what you pay the supplier per unit
    est_market_price_usd: float    # what competitors typically charge
    winner_score: int              # 0-100, Claude's confidence it can sell
    why: str                       # one-line rationale
    target_customer: str
    search_terms: list             # keywords for finding the exact supplier item
    problems_solved: list          # buyer pain points (fuel for the listing/ads)
    risks: list                    # shipping, saturation, returns, etc.

    def to_dict(self) -> dict:
        return asdict(self)


# ── JSON schemas for structured extraction ───────────────────────────────────

_NICHE_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "properties": {
        "niche": {"type": "string"},
        "why": {"type": "string"},
        "audience": {"type": "string"},
        "demand_signal": {"type": "string"},
        "competition_level": {"type": "string", "enum": ["low", "medium", "high"]},
        "runner_up_niches": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["niche", "why", "audience", "demand_signal", "competition_level"],
}

_PRODUCTS_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "properties": {
        "products": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "name": {"type": "string"},
                    "category": {"type": "string"},
                    "est_supplier_cost_usd": {"type": "number"},
                    "est_market_price_usd": {"type": "number"},
                    "winner_score": {"type": "integer"},
                    "why": {"type": "string"},
                    "target_customer": {"type": "string"},
                    "search_terms": {"type": "array", "items": {"type": "string"}},
                    "problems_solved": {"type": "array", "items": {"type": "string"}},
                    "risks": {"type": "array", "items": {"type": "string"}},
                },
                "required": [
                    "name", "category", "est_supplier_cost_usd",
                    "est_market_price_usd", "winner_score", "why",
                    "target_customer", "search_terms", "problems_solved", "risks",
                ],
            },
        }
    },
    "required": ["products"],
}


# ── prompts ──────────────────────────────────────────────────────────────────

_ANALYST_SYSTEM = (
    "You are a sharp, skeptical e-commerce product researcher who has launched "
    "dozens of profitable dropshipping stores. You care about REAL demand, thin "
    "competition, healthy margins, and shipping/returns risk. You are honest about "
    "saturation and never recommend trademarked, unsafe, or ad-policy-violating "
    "products. Ground every claim in what you can actually find searching the web."
)


def _avoid_block(cfg) -> str:
    avoid = cfg.niche.get("avoid", [])
    return "\n".join(f"- {a}" for a in avoid) or "- (none specified)"


# ── stage 1: niche ───────────────────────────────────────────────────────────


def pick_niche(cfg) -> dict:
    """Research and return one niche to build the store around."""
    if cfg.niche.get("mode") == "fixed" and cfg.niche.get("focus"):
        focus = cfg.niche["focus"]
        return {
            "niche": focus,
            "why": "Fixed by config.",
            "audience": "as defined by the niche",
            "demand_signal": "operator-selected",
            "competition_level": "medium",
        }

    model = cfg.ai.get("research_model", "claude-opus-4-8")
    effort = cfg.ai.get("effort", "high")

    research = llm.research_with_web(
        _ANALYST_SYSTEM,
        (
            "Find ONE dropshipping niche that is a genuinely good bet to launch right now.\n"
            "Requirements: real and growing demand, LOW-to-medium competition, products "
            "that support a 3x+ markup, lightweight and durable enough to ship cheaply, "
            "and a passionate or problem-driven buyer.\n\n"
            "Hard constraints — do NOT pick anything that hits these:\n"
            f"{_avoid_block(cfg)}\n\n"
            "Search the web for current trends, search-volume signals, and competitor "
            "saturation. Then recommend the single best niche and 2-3 runner-ups, with "
            "evidence for why demand is real and competition is beatable."
        ),
        model=model,
        effort=effort,
    )

    return llm.structured(
        _ANALYST_SYSTEM,
        "Extract the recommended niche from this research into JSON:\n\n" + research,
        _NICHE_SCHEMA,
        model=model,
        effort="low",
    )


# ── stage 2: products ────────────────────────────────────────────────────────


def find_products(cfg, niche: str) -> list[Product]:
    """Find concrete candidate products inside a niche, scored and filtered."""
    model = cfg.ai.get("research_model", "claude-opus-4-8")
    effort = cfg.ai.get("effort", "high")
    n = int(cfg.catalog.get("products_per_run", 8))
    supplier = cfg.supplier.get("type", "generic")

    research = llm.research_with_web(
        _ANALYST_SYSTEM,
        (
            f"Niche: {niche}\n"
            f"Supplier channel: {supplier}\n\n"
            f"Find {n + 4} concrete, specific products that could each be a winner in "
            "this niche. For each, search the web to estimate a realistic supplier cost "
            f"(what a {supplier} seller charges) and the typical market/retail price "
            "competitors sell it at. Prefer products that solve an obvious problem, "
            "demo well in a short video ad, and aren't already sold in every big-box store.\n\n"
            "Hard constraints — exclude anything matching these:\n"
            f"{_avoid_block(cfg)}\n\n"
            "Give each product a winner_score from 0-100 reflecting your real confidence, "
            "and be candid about risks (shipping time, saturation, return rate, ad policy)."
        ),
        model=model,
        effort=effort,
    )

    data: dict[str, Any] = llm.structured(
        _ANALYST_SYSTEM,
        (
            f"Extract up to {n + 4} products from this research into JSON. Keep costs and "
            "prices as your best numeric estimates in USD.\n\n" + research
        ),
        _PRODUCTS_SCHEMA,
        model=model,
        effort="low",
    )

    products = [Product(**p) for p in data.get("products", [])]
    products = _filter(cfg, products)
    products.sort(key=lambda p: p.winner_score, reverse=True)
    return products[:n]


def _filter(cfg, products: list[Product]) -> list[Product]:
    """Drop products that can't clear the margin/price floor, or that our
    markup would price uncompetitively above what the market already pays."""
    mult = float(cfg.pricing.get("markup_multiplier", 3.0))
    min_margin = float(cfg.pricing.get("min_margin_pct", 55))
    # How far above the typical market price we'll tolerate our markup landing.
    price_tolerance = 1.15
    kept = []
    for p in products:
        cost = float(p.est_supplier_cost_usd or 0)
        market = float(p.est_market_price_usd or 0)
        if cost <= 0:
            continue
        retail = cost * mult
        margin_pct = (retail - cost) / retail * 100 if retail else 0
        if retail < 8:                     # config floor: sub-$8 can't recoup ad spend
            continue
        if margin_pct < min_margin:
            continue
        # If competitors sell it near cost, our 3x markup is unsellable. Reject
        # products whose required retail overshoots the market price.
        if market > 0 and retail > market * price_tolerance:
            continue
        kept.append(p)
    return kept

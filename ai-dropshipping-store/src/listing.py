"""AI copywriting — turns a researched product into a complete, ready-to-sell
listing plus marketing assets, all in your brand voice.

Returns: title, HTML description, SEO title/description, tags, and a set of
short ad hooks you can drop straight into TikTok/Meta/Google.
"""
from __future__ import annotations

from dataclasses import dataclass

from . import llm
from .research import Product

_LISTING_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "properties": {
        "title": {"type": "string"},
        "description_html": {"type": "string"},
        "seo_title": {"type": "string"},
        "seo_description": {"type": "string"},
        "tags": {"type": "array", "items": {"type": "string"}},
        "ad_hooks": {"type": "array", "items": {"type": "string"}},
        "image_prompt": {"type": "string"},
    },
    "required": [
        "title", "description_html", "seo_title", "seo_description",
        "tags", "ad_hooks", "image_prompt",
    ],
}


@dataclass
class Listing:
    title: str
    description_html: str
    seo_title: str
    seo_description: str
    tags: list
    ad_hooks: list
    image_prompt: str

    def to_dict(self) -> dict:
        return self.__dict__


def _system(cfg) -> str:
    voice = cfg.store.get("brand_voice", "friendly, clear, benefit-led")
    name = cfg.store.get("name", "our store")
    return (
        f"You are the copywriter for '{name}', a modern e-commerce brand. "
        f"Write in this voice: {voice}. Convert browsers into buyers with honest, "
        "specific, benefit-led copy. Never invent certifications, fake reviews, "
        "fake countdown timers, or unverifiable medical claims. Product descriptions "
        "are clean semantic HTML (h3, p, ul/li) — no inline styles, no <script>."
    )


def generate(cfg, product: Product, retail_price: float) -> Listing:
    model = cfg.ai.get("listing_model", "claude-opus-4-8")
    effort = cfg.ai.get("effort", "high")
    ship = cfg.supplier.get("ship_time_days", "7-15")
    free_ship = cfg.pricing.get("free_shipping", True)

    brief = (
        f"Product: {product.name}\n"
        f"Category: {product.category}\n"
        f"Target customer: {product.target_customer}\n"
        f"Problems it solves: {', '.join(product.problems_solved)}\n"
        f"Retail price: ${retail_price:.2f}\n"
        f"Shipping window: {ship} days"
        + (" (free shipping — say so)\n" if free_ship else "\n")
        + "\nWrite a complete Shopify listing and marketing kit:\n"
        "- title: punchy, ~60 chars, includes the main keyword\n"
        "- description_html: scannable HTML — a hook, a short benefits list, a "
        "  'why you'll love it' section, and an honest shipping note\n"
        "- seo_title (<=60 chars) and seo_description (<=155 chars)\n"
        "- tags: 6-10 lowercase tags for organization and search\n"
        "- ad_hooks: 5 scroll-stopping one-liners for short-form video / paid social\n"
        "- image_prompt: one vivid prompt for generating a clean product hero image"
    )

    data = llm.structured(
        _system(cfg), brief, _LISTING_SCHEMA, model=model, effort=effort, max_tokens=6000
    )
    return Listing(**data)

"""The orchestrator: research -> price -> write listings -> (optionally) publish.

Each product becomes a `BuiltProduct` bundling the research, the unit economics,
and the finished listing. Nothing is published unless you ask for it.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from pathlib import Path

from . import listing as listing_mod
from . import pricing as pricing_mod
from . import research as research_mod
from .config import Config, ROOT
from .research import Product
from .pricing import Priced
from .listing import Listing


@dataclass
class BuiltProduct:
    product: Product
    priced: Priced
    listing: Listing

    def to_dict(self) -> dict:
        return {
            "product": self.product.to_dict(),
            "priced": asdict(self.priced),
            "listing": self.listing.to_dict(),
        }


def build_catalog(cfg: Config, log=print) -> tuple[dict, list[BuiltProduct]]:
    """Run the full research + generation pipeline (no publishing)."""
    cfg.require_anthropic()

    log("🔎  Researching a niche...")
    niche = research_mod.pick_niche(cfg)
    log(f"    → {niche['niche']}  (competition: {niche.get('competition_level','?')})")
    log(f"      {niche['why']}")

    log("🧪  Finding + scoring candidate products...")
    products = research_mod.find_products(cfg, niche["niche"])
    log(f"    → {len(products)} products cleared the margin filter")

    built: list[BuiltProduct] = []
    for i, p in enumerate(products, 1):
        priced = pricing_mod.price_product(float(p.est_supplier_cost_usd), cfg)
        log(
            f"✍️   [{i}/{len(products)}] {p.name}  "
            f"(cost ${priced.supplier_cost} → sell ${priced.retail_price}, "
            f"~${priced.profit_after_ads}/sale after ads)"
        )
        lst = listing_mod.generate(cfg, p, priced.retail_price)
        built.append(BuiltProduct(product=p, priced=priced, listing=lst))

    return niche, built


def save_catalog(niche: dict, built: list[BuiltProduct], path: Path | None = None) -> Path:
    out = path or (ROOT / "data" / "catalog.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "niche": niche,
        "products": [b.to_dict() for b in built],
    }
    out.write_text(json.dumps(payload, indent=2))
    return out


def publish(cfg: Config, built: list[BuiltProduct], log=print) -> list[dict]:
    """Push built products into Shopify. Returns created product summaries."""
    cfg.require_shopify()
    from .shopify_client import ShopifyClient  # lazy import (needs requests)

    client = ShopifyClient(cfg.shopify_store, cfg.shopify_token)
    status = cfg.catalog.get("status_on_publish", "DRAFT")
    vendor = cfg.store.get("name", "")
    created = []

    for i, b in enumerate(built, 1):
        p, lst, pr = b.product, b.listing, b.priced
        log(f"🛒  [{i}/{len(built)}] publishing '{lst.title}' @ ${pr.retail_price} ({status})")
        node = client.create_product(
            title=lst.title,
            description_html=lst.description_html,
            tags=lst.tags,
            price=pr.retail_price,
            seo_title=lst.seo_title,
            seo_description=lst.seo_description,
            vendor=vendor,
            product_type=p.category,
            status=status,
        )
        created.append({"title": node["title"], "id": node["id"], "handle": node["handle"]})

    return created

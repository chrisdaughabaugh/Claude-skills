#!/usr/bin/env python3
"""AI Dropshipping Store — command line.

  python cli.py research     # AI picks a niche + scores products (prints, saves)
  python cli.py build        # research + write full listings -> data/catalog.json
  python cli.py publish      # push the built catalog.json into Shopify
  python cli.py run          # build + publish in one go
  python cli.py check        # verify API keys / Shopify connection

Everything is steered by config.yaml. Run `check` first.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from src import config as config_mod
from src import pipeline
from src.pipeline import BuiltProduct
from src.research import Product
from src.pricing import Priced
from src.listing import Listing

ROOT = Path(__file__).resolve().parent
CATALOG = ROOT / "data" / "catalog.json"


def _load_built(cfg) -> tuple[dict, list[BuiltProduct]]:
    if not CATALOG.exists():
        sys.exit("No data/catalog.json yet. Run `python cli.py build` first.")
    data = json.loads(CATALOG.read_text())
    built = [
        BuiltProduct(
            product=Product(**b["product"]),
            priced=Priced(**b["priced"]),
            listing=Listing(**b["listing"]),
        )
        for b in data["products"]
    ]
    return data["niche"], built


def cmd_check(cfg) -> None:
    print("ANTHROPIC_API_KEY:", "set ✅" if cfg.anthropic_api_key else "MISSING ❌")
    print("SHOPIFY_STORE:    ", cfg.shopify_store or "MISSING ❌")
    print("SHOPIFY token:    ", "set ✅" if cfg.shopify_token else "MISSING ❌")
    if cfg.shopify_store and cfg.shopify_token:
        try:
            from src.shopify_client import ShopifyClient

            name = ShopifyClient(cfg.shopify_store, cfg.shopify_token).shop_name()
            print(f"Shopify connection: OK — connected to '{name}' ✅")
        except Exception as e:  # noqa: BLE001
            print(f"Shopify connection: FAILED ❌  ({e})")


def cmd_research(cfg) -> None:
    cfg.require_anthropic()
    from src import research

    niche = research.pick_niche(cfg)
    print(f"\n🎯 Niche: {niche['niche']}\n   {niche['why']}\n")
    products = research.find_products(cfg, niche["niche"])
    for p in products:
        print(f"  [{p.winner_score:3d}] {p.name}  "
              f"(~${p.est_supplier_cost_usd}→${p.est_market_price_usd})  — {p.why}")
    print(f"\n{len(products)} products passed the filter.")


def cmd_build(cfg) -> None:
    niche, built = pipeline.build_catalog(cfg)
    out = pipeline.save_catalog(niche, built)
    print(f"\n✅ Built {len(built)} full listings → {out}")
    print("   Review them, then `python cli.py publish` to push to Shopify.")


def cmd_publish(cfg) -> None:
    _niche, built = _load_built(cfg)
    created = pipeline.publish(cfg, built)
    print(f"\n✅ Published {len(created)} products to Shopify "
          f"(status: {cfg.catalog.get('status_on_publish','DRAFT')}).")
    for c in created:
        print(f"   • {c['title']}  ({c['handle']})")


def cmd_run(cfg) -> None:
    niche, built = pipeline.build_catalog(cfg)
    pipeline.save_catalog(niche, built)
    created = pipeline.publish(cfg, built)
    print(f"\n✅ Done: researched, built, and published {len(created)} products.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=["check", "research", "build", "publish", "run"])
    parser.add_argument("-c", "--config", default=None, help="path to config.yaml")
    args = parser.parse_args()

    cfg = config_mod.load(args.config)
    {
        "check": cmd_check,
        "research": cmd_research,
        "build": cmd_build,
        "publish": cmd_publish,
        "run": cmd_run,
    }[args.command](cfg)


if __name__ == "__main__":
    main()

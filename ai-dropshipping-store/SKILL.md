---
name: ai-dropshipping-store
description: Use when the user wants to build, run, or operate an AI-powered dropshipping store — researching winning products, generating Shopify product listings and ad copy, pricing for margin, and publishing to Shopify. Examples - "find me winning products to sell", "build my dropshipping store", "research a niche and write listings", "add products to my Shopify store", "run the dropshipping pipeline", "what should I sell".
---

# AI Dropshipping Store

A self-driving toolkit where Claude does the research, writes the listings and ad
copy, prices every product for margin, and publishes to Shopify. This skill teaches
Claude to operate the toolkit that lives alongside it in this directory.

## The honest deal (say this up front)

Code cannot *guarantee* revenue — dropshipping profit comes from product-market
fit, ad spend, and margins, not software. This toolkit removes ~90% of the manual
grind (research, listings, pricing, publishing). The operator still supplies: a
Shopify plan, a supplier/fulfillment account (AliExpress/CJ), a small ad budget,
and the decision to turn products live. Set that expectation before promising outcomes.

## What the operator must provide once

- `ANTHROPIC_API_KEY` (or `ant auth login`) — powers all AI work.
- A Shopify store + a custom-app Admin token with `write_products` → `.env`.
- A supplier account (CJ Dropshipping / AliExpress) to actually fulfill orders.

## How to operate it

1. **Configure.** Copy `config.example.yaml` → `config.yaml` and `.env.example` →
   `.env`. The config is the whole control surface: niche mode (`auto` lets AI
   pick, `fixed` locks a focus), supplier + shipping window, and the pricing levers
   (`markup_multiplier`, `min_margin_pct`, `ad_cost_allowance_pct`).

2. **Check the connection.** `python cli.py check` — verifies keys and Shopify.

3. **Research.** `python cli.py research` — Claude searches the live web, picks a
   niche, and returns scored candidate products. Products are auto-filtered: below
   `min_margin_pct`, under $8 retail, or priced far above market → rejected.

4. **Build.** `python cli.py build` — research **plus** full listings (title, HTML
   description, SEO, tags, 5 ad hooks, an image prompt) + unit economics, written to
   `data/catalog.json`. Review this before publishing.

5. **Publish.** `python cli.py publish` — pushes the catalog to Shopify. Defaults to
   `DRAFT` status (`catalog.status_on_publish`) so nothing goes live unreviewed.

   `python cli.py run` does build + publish in one shot.

## When operating inside a Claude session (no local shell)

If Shopify MCP tools are connected, you can run the same pipeline conversationally:
call `src.research`/`src.listing`/`src.pricing` to generate the catalog, then create
each product with the Shopify `create-product` MCP tool instead of `shopify_client`.
Always show the operator the unit economics (cost → price → profit/sale after ads)
for each product and get a nod before publishing as `ACTIVE`.

## Guardrails (enforce these)

- Never write fake reviews, fake scarcity/countdowns, or unverifiable medical claims.
- Respect the `niche.avoid` list (unsafe, trademarked, fragile, sub-$8 items).
- Keep shipping windows honest — surface the real supplier lead time in copy.
- Publish as `DRAFT` unless the operator explicitly asks to go live.
- Report real numbers: if a product's margin is thin, say so; don't oversell it.

## Files

- `cli.py` — commands: `check`, `research`, `build`, `publish`, `run`.
- `src/research.py` — niche + product research (web-grounded, scored, filtered).
- `src/pricing.py` — the margin engine (markup, charm pricing, profit-after-ads).
- `src/listing.py` — AI copywriting (listing + SEO + ad hooks).
- `src/shopify_client.py` — Shopify Admin GraphQL publisher.
- `src/pipeline.py` — orchestration (research → price → write → publish).

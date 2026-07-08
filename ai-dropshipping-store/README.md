# AI Dropshipping Store 🛒🤖

An automation toolkit where **AI does the research, the product listings, the ad
copy, and the pricing** — then publishes straight to your Shopify store. You point
it at a niche (or let it pick one), and it hands you a review-ready catalog.

---

## Read this first (the honest part)

**No software can guarantee "a few thousand a month."** Dropshipping revenue comes
from product-market fit, ad spend, and margins — not code. What this toolkit *does*
is remove ~90% of the manual grind:

- 🔎 **Researches** trending, low-competition, high-margin products (grounded in live web search)
- 🧮 **Prices** every product for real margin and tells you your profit-per-sale after ads
- ✍️ **Writes** the full Shopify listing — title, description, SEO, tags — plus 5 ad hooks
- 🚀 **Publishes** to your Shopify store in one command

**What you still own:** a Shopify plan (~$29/mo), a supplier/fulfillment account
(CJ Dropshipping or AliExpress), a small ad budget to test products, and the
decision to flip a product from draft to live. That's the realistic deal.

---

## The economics it optimizes for

The whole game is unit economics. With the default config (3.2× markup, 30% ad
allowance) a product that costs **$6.50** from the supplier becomes:

| | |
|---|---|
| Supplier cost | $6.50 |
| Retail price (3.2×, charm-priced) | **$20.99** |
| Gross margin | $14.49 (69%) |
| Ad budget per sale (30%) | $6.30 |
| **Profit per sale after ads** | **~$8.19** |

At ~$8/sale, roughly **13 sales/day** clears a few thousand a month — *if* your ads
convert. The toolkit's job is to stack the deck: pick products that can hit these
margins and write copy that converts. Testing ad creative is on you.

---

## Setup

```bash
cd ai-dropshipping-store
pip install -r requirements.txt

cp config.example.yaml config.yaml     # your control surface — edit the levers
cp .env.example .env                   # your API keys
```

Fill in `.env`:

- **`ANTHROPIC_API_KEY`** — powers all the AI. Get one at
  [console.anthropic.com](https://console.anthropic.com/), or run `ant auth login`.
- **`SHOPIFY_STORE` / `SHOPIFY_ACCESS_TOKEN`** — in Shopify admin:
  Settings → Apps → *Develop apps* → create an app, grant it **`write_products`** +
  **`read_products`**, install it, and copy the Admin API access token.

Then edit `config.yaml` — niche mode, supplier, and the pricing levers.

---

## Usage

```bash
python cli.py check      # verify keys + Shopify connection
python cli.py research   # AI picks a niche and scores candidate products
python cli.py build      # research + write full listings → data/catalog.json
python cli.py publish    # push the catalog to Shopify (DRAFT by default)
python cli.py run        # build + publish in one go
```

**Recommended first run:** `check` → `research` (see what it finds) → `build`
(review `data/catalog.json`) → `publish`. Products publish as **DRAFT** so you can
eyeball everything in Shopify before going live. Flip to live by setting
`catalog.status_on_publish: ACTIVE` or toggling in the Shopify admin.

---

## How the AI does "everything"

| Stage | File | What the AI does |
|---|---|---|
| Niche | `src/research.py` | Web-searches trends, saturation, and demand; recommends one niche + runner-ups |
| Products | `src/research.py` | Finds specific products, estimates supplier vs market price, scores 0–100, filters by your margin rules |
| Pricing | `src/pricing.py` | Applies markup + charm pricing, computes margin and profit-after-ads |
| Listings | `src/listing.py` | Writes title, HTML description, SEO, tags, and 5 short-form ad hooks in your brand voice |
| Publish | `src/shopify_client.py` | Creates each product in Shopify via the Admin GraphQL API |

All AI calls use Claude with adaptive thinking and web search. Models are set per
stage in `config.yaml` (`ai.research_model` / `ai.listing_model`) — drop the listing
model to `claude-sonnet-5` or `claude-haiku-4-5` to cut cost on high-volume runs.

---

## Guardrails baked in

- Rejects unsafe, trademarked, fragile, and sub-$8 products (configurable in `niche.avoid`).
- Rejects products whose required markup would price them far above the market.
- No fake reviews, fake scarcity, or unverifiable medical claims in generated copy.
- Honest shipping windows surfaced from your supplier config.
- Publishes as **DRAFT** unless you opt into live.

---

## Roadmap ideas (not built yet)

- Auto-generate hero images from the `image_prompt` each listing produces.
- Wire supplier APIs for live cost + inventory sync.
- Order-fulfillment routing and a simple profit dashboard from Shopify analytics.

This is a foundation you own and can extend — not a black box.

"""Publish generated listings into a real Shopify store via the Admin GraphQL API.

Requires SHOPIFY_STORE (your-store.myshopify.com) and SHOPIFY_ACCESS_TOKEN
(a custom-app admin token with write_products). No SDK — just the HTTP API.
"""
from __future__ import annotations

import json
from typing import Optional

import requests

API_VERSION = "2025-01"

_PRODUCT_CREATE = """
mutation CreateProduct($input: ProductInput!) {
  productCreate(input: $input) {
    product { id title handle status onlineStoreUrl }
    userErrors { field message }
  }
}
"""

_VARIANT_UPDATE = """
mutation SetPrice($productId: ID!, $variants: [ProductVariantsBulkInput!]!) {
  productVariantsBulkUpdate(productId: $productId, variants: $variants) {
    productVariants { id price }
    userErrors { field message }
  }
}
"""


class ShopifyError(RuntimeError):
    pass


class ShopifyClient:
    def __init__(self, store: str, token: str):
        self.endpoint = f"https://{store}/admin/api/{API_VERSION}/graphql.json"
        self.headers = {
            "X-Shopify-Access-Token": token,
            "Content-Type": "application/json",
        }

    def _gql(self, query: str, variables: dict) -> dict:
        resp = requests.post(
            self.endpoint,
            headers=self.headers,
            data=json.dumps({"query": query, "variables": variables}),
            timeout=30,
        )
        resp.raise_for_status()
        body = resp.json()
        if "errors" in body:
            raise ShopifyError(json.dumps(body["errors"]))
        return body["data"]

    def create_product(
        self,
        *,
        title: str,
        description_html: str,
        tags: list,
        price: float,
        seo_title: str = "",
        seo_description: str = "",
        vendor: str = "",
        product_type: str = "",
        status: str = "DRAFT",
        image_url: Optional[str] = None,
    ) -> dict:
        """Create a product and set its price. Returns the created product node."""
        product_input = {
            "title": title,
            "descriptionHtml": description_html,
            "tags": tags,
            "status": status,
            "vendor": vendor or None,
            "productType": product_type or None,
            "seo": {"title": seo_title or title, "description": seo_description},
        }
        if image_url:
            product_input["images"] = [{"src": image_url}]
        product_input = {k: v for k, v in product_input.items() if v is not None}

        data = self._gql(_PRODUCT_CREATE, {"input": product_input})
        result = data["productCreate"]
        if result["userErrors"]:
            raise ShopifyError(json.dumps(result["userErrors"]))
        product = result["product"]

        # A brand-new product has one default variant; set its price.
        self._set_price(product["id"], price)
        return product

    def _set_price(self, product_id: str, price: float) -> None:
        variant_id = self._first_variant_id(product_id)
        if not variant_id:
            return
        data = self._gql(
            _VARIANT_UPDATE,
            {"productId": product_id, "variants": [{"id": variant_id, "price": f"{price:.2f}"}]},
        )
        errs = data["productVariantsBulkUpdate"]["userErrors"]
        if errs:
            raise ShopifyError(json.dumps(errs))

    def _first_variant_id(self, product_id: str) -> Optional[str]:
        query = """
        query($id: ID!) {
          product(id: $id) { variants(first: 1) { nodes { id } } }
        }
        """
        data = self._gql(query, {"id": product_id})
        nodes = data["product"]["variants"]["nodes"]
        return nodes[0]["id"] if nodes else None

    def shop_name(self) -> str:
        data = self._gql("query { shop { name } }", {})
        return data["shop"]["name"]

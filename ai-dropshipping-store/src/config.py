"""Load and validate configuration from config.yaml + environment (.env)."""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent


def _load_dotenv(path: Path) -> None:
    """Minimal .env loader so we don't need an extra dependency."""
    if not path.exists():
        return
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, val = line.partition("=")
        os.environ.setdefault(key.strip(), val.strip())


@dataclass
class Config:
    raw: dict
    anthropic_api_key: str
    shopify_store: str
    shopify_token: str

    # convenience accessors ---------------------------------------------------
    @property
    def store(self) -> dict:
        return self.raw.get("store", {})

    @property
    def niche(self) -> dict:
        return self.raw.get("niche", {})

    @property
    def supplier(self) -> dict:
        return self.raw.get("supplier", {})

    @property
    def pricing(self) -> dict:
        return self.raw.get("pricing", {})

    @property
    def catalog(self) -> dict:
        return self.raw.get("catalog", {})

    @property
    def ai(self) -> dict:
        return self.raw.get("ai", {})

    def require_anthropic(self) -> None:
        if not self.anthropic_api_key:
            raise SystemExit(
                "ANTHROPIC_API_KEY is not set. Copy .env.example to .env and add "
                "your key, or run `ant auth login`."
            )

    def require_shopify(self) -> None:
        if not (self.shopify_store and self.shopify_token):
            raise SystemExit(
                "SHOPIFY_STORE / SHOPIFY_ACCESS_TOKEN are not set. Add them to .env "
                "(see .env.example) before publishing."
            )


def load(config_path: str | os.PathLike | None = None) -> Config:
    _load_dotenv(ROOT / ".env")

    path = Path(config_path) if config_path else ROOT / "config.yaml"
    if not path.exists():
        example = ROOT / "config.example.yaml"
        raise SystemExit(
            f"No config found at {path}. Copy {example.name} to config.yaml and edit it."
        )
    raw = yaml.safe_load(path.read_text()) or {}

    return Config(
        raw=raw,
        anthropic_api_key=os.environ.get("ANTHROPIC_API_KEY", ""),
        shopify_store=os.environ.get("SHOPIFY_STORE", ""),
        shopify_token=os.environ.get("SHOPIFY_ACCESS_TOKEN", ""),
    )

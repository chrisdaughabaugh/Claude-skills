"""Thin wrapper around the Anthropic SDK for the three ways we use Claude:

  - research_with_web(): let Claude search the live web (server-side web_search)
  - structured():        force a JSON response that matches a schema
  - write():             generate long-form copy (streamed to avoid timeouts)

All calls use adaptive thinking + the effort control, per current Claude API
guidance. Model and effort are passed in from config.
"""
from __future__ import annotations

import json
from functools import lru_cache

import anthropic

# Latest web-search server tool (dynamic filtering; Opus 4.6+/Sonnet 4.6+).
WEB_SEARCH_TOOL = {"type": "web_search_20260209", "name": "web_search"}


@lru_cache(maxsize=1)
def _client() -> anthropic.Anthropic:
    # Resolves ANTHROPIC_API_KEY (or an `ant auth login` profile) from the env.
    return anthropic.Anthropic()


def research_with_web(
    system: str,
    user: str,
    *,
    model: str,
    effort: str = "high",
    max_uses: int = 8,
    max_tokens: int = 8000,
) -> str:
    """Run one research turn with live web search. Returns the model's text.

    Handles `pause_turn` (server-tool loop hit its internal cap) by resending
    until the turn completes.
    """
    client = _client()
    tools = [{**WEB_SEARCH_TOOL, "max_uses": max_uses}]
    messages = [{"role": "user", "content": user}]

    for _ in range(6):  # bound the pause_turn resume loop
        resp = client.messages.create(
            model=model,
            max_tokens=max_tokens,
            system=system,
            messages=messages,
            tools=tools,
            thinking={"type": "adaptive"},
            output_config={"effort": effort},
        )
        if resp.stop_reason == "pause_turn":
            messages.append({"role": "assistant", "content": resp.content})
            continue
        break

    return "".join(b.text for b in resp.content if b.type == "text").strip()


def structured(
    system: str,
    user: str,
    schema: dict,
    *,
    model: str,
    effort: str = "medium",
    max_tokens: int = 8000,
) -> dict:
    """Return a dict guaranteed to match `schema` (JSON Schema object)."""
    client = _client()
    resp = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        system=system,
        messages=[{"role": "user", "content": user}],
        thinking={"type": "adaptive"},
        output_config={
            "effort": effort,
            "format": {"type": "json_schema", "schema": schema},
        },
    )
    text = next((b.text for b in resp.content if b.type == "text"), "{}")
    return json.loads(text)


def write(
    system: str,
    user: str,
    *,
    model: str,
    effort: str = "high",
    max_tokens: int = 16000,
) -> str:
    """Generate long-form copy. Streamed so large outputs don't hit timeouts."""
    client = _client()
    with client.messages.stream(
        model=model,
        max_tokens=max_tokens,
        system=system,
        messages=[{"role": "user", "content": user}],
        thinking={"type": "adaptive"},
        output_config={"effort": effort},
    ) as stream:
        msg = stream.get_final_message()
    return "".join(b.text for b in msg.content if b.type == "text").strip()

"""Fireworks API integration point for candidate-test generation.

Set FIREWORKS_API_KEY in the environment to enable model-generated
candidates (open-weight model on Fireworks, Ultra-fast tier during the
buildathon). Without a key, TestForge falls back to the rule-based
generator in generator.py — the pipeline (run + classify) is identical.

The key is read from the environment only; never hardcode it.
"""
from __future__ import annotations

import json
import os
import urllib.request

API_URL = "https://api.fireworks.ai/inference/v1/chat/completions"
DEFAULT_MODEL = os.environ.get(
    "FIREWORKS_MODEL", "accounts/fireworks/models/deepseek-v4p1-flash"
)


def available() -> bool:
    return bool(os.environ.get("FIREWORKS_API_KEY"))


def generate_candidates(source: str, function_name: str, n: int = 8) -> list[str]:
    """Ask the model for candidate test snippets. Returns [] if no key."""
    key = os.environ.get("FIREWORKS_API_KEY")
    if not key:
        return []
    prompt = (
        "You write Python tests. Given this module source, write "
        f"{n} independent assert-based test snippets for the function "
        f"`{function_name}`, focusing on boundary values implied by the "
        "docstring/spec. Each snippet must be self-contained statements "
        "using only the imported function name. Separate snippets with a "
        "line containing only ---TEST---. No explanations, no markdown.\n\n"
        f"```python\n{source}\n```"
    )
    body = json.dumps(
        {
            "model": DEFAULT_MODEL,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.7,
            "max_tokens": 2048,
        }
    ).encode()
    req = urllib.request.Request(
        API_URL,
        data=body,
        headers={
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.load(resp)
    text = data["choices"][0]["message"]["content"]
    return [chunk.strip() for chunk in text.split("---TEST---") if chunk.strip()]

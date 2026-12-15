"""Fireworks API integration point for candidate-test generation.

Set FIREWORKS_API_KEY in the environment to enable model-generated
candidates. The default model is ``auto`` — the Nexus router, which
picks a model per request (during the buildathon it routed to an
Ultra-fast open-weight model). Override with FIREWORKS_MODEL.
Without a key, TestForge falls back to the rule-based generator in
generator.py — the pipeline (run + classify) is identical.

The key is read from the environment only; never hardcode it.
Model/API failures return [] so a network hiccup never breaks a run;
the rule-based candidates still execute.
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request

API_URL = "https://api.fireworks.ai/inference/v1/chat/completions"
DEFAULT_MODEL = os.environ.get("FIREWORKS_MODEL", "auto")


def available() -> bool:
    return bool(os.environ.get("FIREWORKS_API_KEY"))


def generate_candidates(source: str, function_name: str, n: int = 8) -> list[str]:
    """Ask the model for candidate test snippets. Returns [] if no key
    or the API call fails for any reason."""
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
            "max_tokens": 4096,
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
    try:
        with urllib.request.urlopen(req, timeout=90) as resp:
            data = json.load(resp)
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError):
        return []
    choices = data.get("choices") or []
    if not choices:
        return []
    text = choices[0].get("message", {}).get("content") or ""
    # Strip markdown fences the model may add despite instructions.
    text = text.replace("```python", "").replace("```", "")
    return [chunk.strip() for chunk in text.split("---TEST---") if chunk.strip()]

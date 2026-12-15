"""Meaningfulness scoring + dedup for executed candidates.

Generation is cheap; selection is the product. Every candidate is run
first (runner.py), then scored here so only tests that prove something
are surfaced:

- A test that catches a bug (code disagrees with its own spec) is the
  most valuable thing TestForge can produce.
- A passing spec-example test pins intended behaviour.
- A passing boundary probe pins edge behaviour / determinism.
- Errors (crashes, timeouts, broken model snippets) prove nothing and
  are filtered out, but counted so the report stays honest.

Duplicates (same normalized code, e.g. a model snippet that restates a
spec example) are collapsed, keeping the highest-scoring copy.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from .runner import BUG, ERROR, PASS, Result

# Base score by outcome; origin breaks ties within an outcome.
_BASE = {BUG: 100, PASS: 50, ERROR: 0}
_ORIGIN_BONUS = {"spec-example": 10, "fireworks-model": 5, "boundary": 0}

DEFAULT_MIN_SCORE = 40


@dataclass
class ScoredResult:
    result: Result
    score: int
    reason: str

    @property
    def meaningful(self) -> bool:
        return self.score >= DEFAULT_MIN_SCORE


def _normalize(code: str) -> str:
    """Collapse whitespace/comments so restated tests dedup together."""
    lines = []
    for line in code.splitlines():
        line = re.sub(r"#.*$", "", line).strip()
        if line:
            lines.append(re.sub(r"\s+", " ", line))
    return "\n".join(lines)


def score_result(result: Result) -> ScoredResult:
    status = result.status
    origin = result.candidate.origin
    score = _BASE.get(status, 0) + _ORIGIN_BONUS.get(origin, 0)
    if status == BUG:
        reason = "menangkap bug: kode bertentangan dengan spec-nya sendiri"
    elif status == PASS and origin == "spec-example":
        reason = "lulus dan mengunci perilaku sesuai spec"
    elif status == PASS and origin == "boundary":
        reason = "lulus di nilai batas, deterministik"
    elif status == PASS:
        reason = "lulus, kandidat model terverifikasi eksekusi"
    else:
        reason = "error/timeout — tidak membuktikan apa pun, disaring"
        score = 0
    return ScoredResult(result=result, score=score, reason=reason)


def select(
    results: list[Result], min_score: int = DEFAULT_MIN_SCORE
) -> tuple[list[ScoredResult], dict]:
    """Dedup + score + sort. Returns (kept, stats).

    Kept = meaningful results (score >= min_score), best first.
    Stats counts every candidate so filtering is never silent.
    """
    scored = [score_result(r) for r in results]
    by_code: dict[str, ScoredResult] = {}
    duplicates = 0
    for s in scored:
        key = _normalize(s.result.candidate.code)
        existing = by_code.get(key)
        if existing is None:
            by_code[key] = s
        else:
            duplicates += 1
            if s.score > existing.score:
                by_code[key] = s
    unique = list(by_code.values())
    kept = sorted(
        (s for s in unique if s.score >= min_score),
        key=lambda s: (-s.score, s.result.candidate.name),
    )
    stats = {
        "total": len(results),
        "unique": len(unique),
        "duplicates_removed": duplicates,
        "kept": len(kept),
        "bugs_caught": sum(1 for s in unique if s.result.status == BUG),
        "passing": sum(1 for s in unique if s.result.status == PASS),
        "errors_filtered": sum(1 for s in unique if s.result.status == ERROR),
    }
    return kept, stats

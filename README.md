# TestForge 🔨

[![CI](https://github.com/Radjarecehan/testforge/actions/workflows/ci.yml/badge.svg)](https://github.com/Radjarecehan/testforge/actions/workflows/ci.yml)

**The missing tests — written, run, and proven before merge.**

Paste a Python module (or point TestForge at a changed file + its diff).
TestForge generates many candidate tests, executes every candidate in an
isolated sandbox, scores them by meaningfulness, and only surfaces the
ones that prove something:

- 🔴 **gagal-menangkap-bug** (score 110) — the test fails because the
  code disagrees with its own spec: a bug caught before merge.
- 🟢 **lulus** (score 50–60) — passing tests that pin spec examples and
  boundary behaviour.
- ⚠️ **error** (score 0) — candidates that crash/time out, filtered out
  for you (but counted, never silently dropped).

Duplicates are collapsed before scoring. Generation is cheap and
mass-producible; **selection by execution** is the product. That is
exactly the workload Fireworks Nexus Ultra-fast open models accelerate:
generate hundreds of candidates in parallel, keep the few that prove
something.

## Demos (red → green, both runnable)

```bash
# Demo 1: boundary bug — orders of exactly 100 miss their 10% discount
python3 demo/run_demo.py

# Demo 2: money math — banker's-rounding tax + loyalty points that
# round instead of floor. Writes demo2/report.html and a commit-ready
# demo2/test_checkout_forged.py (4 bug-catching tests, 4 passing).
python3 demo2/run_demo2.py
```

In both demos the repo's existing tests pass and miss the bug;
TestForge goes red; the same forged tests go green after the fix.

## Quick start (Python 3.10+, zero dependencies)

```bash
# Forge tests for a module, optionally targeting only diff-touched functions
python3 -m testforge.cli --module demo/pricing.py --diff examples/pricing-change.diff

# HTML report + commit-ready test file
python3 -m testforge.cli --module demo2/checkout.py \
  --report report.html --write-tests test_checkout_forged.py

# One-page web UI (paste a module, see scored results)
python3 -m testforge.web   # http://127.0.0.1:8765

# TestForge's own tests (8 tests)
python3 -m unittest discover -s tests -v
```

Exit code: `1` when a bug is caught (CI-friendly), `0` when clean.

## How it works

1. `testforge/diffparse.py` — parses a unified diff, finds touched functions.
2. `testforge/generator.py` — candidate tests from docstring `Example:`
   spec lines + boundary probes around comparison constants; adds
   Fireworks-model candidates when `FIREWORKS_API_KEY` is set.
3. `testforge/runner.py` — runs each candidate in an isolated subprocess
   (temp dir, hard timeout, scrubbed environment) and classifies it.
4. `testforge/scoring.py` — dedup + meaningfulness score; errors filtered.
5. `testforge/report.py` — self-contained HTML report and commit-ready
   unittest file (bug-catching tests marked, they fail until fixed).

## Built for the Fireworks Ultra-fast Buildathon

- Track: **Indie** (solo) · Build period 14–20 Dec 2026 · Submit by 21 Dec 2026
- Built with a coding agent routed through **Fireworks Nexus**
  (Nexus CLI; usage evidence attached privately at submission)
- Candidate generation integrates the Fireworks API
  (`FIREWORKS_API_KEY` env var, see `testforge/fireworks_client.py`);
  without a key it falls back to the built-in rule-based generator
  (docstring spec examples + numeric boundary probes)

## Honest limits

- Python modules only; single-file targets.
- Rule-based oracle comes from docstring spec examples — modules without
  them get boundary/determinism probes, and model candidates when a
  Fireworks key is configured.
- Sandbox is process isolation (temp dir, timeout, scrubbed env), not a
  full network namespace yet.

## License

MIT

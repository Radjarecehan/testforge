# TestForge 🔨

**The missing tests — written, run, and proven before merge.**

Paste a Python module (or point TestForge at a changed file + its diff).
TestForge generates many candidate tests, executes every candidate in an
isolated sandbox, and only surfaces the meaningful ones:

- 🔴 **gagal-menangkap-bug** — the test fails because the code disagrees
  with its own spec: a bug caught before merge.
- 🟢 **lulus** — passing tests that pin down boundary behaviour.
- ⚠️ **error** — candidates that crash/time out, filtered out for you.

Generation is cheap and mass-producible; **selection by execution** is
the product. That is exactly the workload Fireworks Nexus Ultra-fast
open models accelerate: generate hundreds of candidates in parallel,
keep the few that prove something.

## Built for the Fireworks Ultra-fast Buildathon

- Track: **Indie** (solo) · Build period 14–20 Dec 2026 · Submit by 21 Dec 2026
- Coding agent connected to **Fireworks Nexus** (Nexus Auto) during the build
- Candidate generation integrates the Fireworks API
  (`FIREWORKS_API_KEY` env var, see `testforge/fireworks_client.py`);
  without a key it falls back to the built-in rule-based generator
  (docstring spec examples + numeric boundary probes)

## Quick start (Python 3.10+, zero dependencies)

```bash
# End-to-end demo: existing tests pass, TestForge goes red, fix goes green
python3 demo/run_demo.py

# Forge tests for a module, optionally targeting only diff-touched functions
python3 -m testforge.cli --module demo/pricing.py --diff examples/pricing-change.diff

# One-page web UI
python3 -m testforge.web   # http://127.0.0.1:8765

# TestForge's own tests
python3 -m unittest discover -s tests -v
```

## How it works

1. `testforge/diffparse.py` — parses a unified diff, finds touched functions.
2. `testforge/generator.py` — candidate tests from docstring `Example:`
   spec lines + boundary probes around comparison constants; adds
   Fireworks-model candidates when `FIREWORKS_API_KEY` is set.
3. `testforge/runner.py` — runs each candidate in an isolated subprocess
   (temp dir, hard timeout, scrubbed environment) and classifies it.

## Honest limits (v0)

- Python modules only; single-file targets.
- Rule-based oracle comes from docstring spec examples — modules without
  them get boundary/determinism probes, and model candidates when a
  Fireworks key is configured.
- Sandbox is process isolation, not a full network namespace yet.

## License

MIT

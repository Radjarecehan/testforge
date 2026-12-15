"""Candidate test generation.

v0 strategy (rule-based, no key needed):
1. Spec examples in docstrings: lines like ``Example: f(100) == 90``
   become assert tests — these encode intended behaviour, so a failure
   means the code disagrees with its own spec (bug captured).
2. Boundary probes around numeric constants in comparisons
   (``x >= 100`` -> probe 99/100/101) checked for determinism and
   no-crash, which catches crashes at edges even without an oracle.

When FIREWORKS_API_KEY is set, model-generated candidates from
fireworks_client are added on top; execution + classification decide
which candidates are meaningful. Generation is cheap and mass-producible
(the Ultra-fast angle); selection by execution is the product.
"""
from __future__ import annotations

import ast
import re
from dataclasses import dataclass

from . import fireworks_client


@dataclass
class Candidate:
    name: str
    code: str
    origin: str  # "spec-example" | "boundary" | "fireworks-model"


_EXAMPLE_RE = re.compile(r"Example:\s*(.+?)\s*==\s*(.+)$")


def _functions(source: str) -> dict[str, ast.FunctionDef]:
    tree = ast.parse(source)
    return {
        node.name: node
        for node in ast.walk(tree)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    }


def generate(source: str, function_name: str) -> list[Candidate]:
    funcs = _functions(source)
    node = funcs.get(function_name)
    if node is None:
        return []
    candidates: list[Candidate] = []
    doc = ast.get_docstring(node) or ""

    for i, line in enumerate(doc.splitlines()):
        m = _EXAMPLE_RE.search(line.strip())
        if m:
            expr, expected = m.group(1).strip(), m.group(2).strip()
            candidates.append(
                Candidate(
                    name=f"{function_name}__spec_example_{i}",
                    code=f"assert {expr} == {expected}, "
                    f"'spec says {expr} == {expected}, got ' + repr({expr})",
                    origin="spec-example",
                )
            )

    params = [a.arg for a in node.args.args]
    # Numeric constants from real comparisons only (not docstring text).
    constants = sorted({
        float(n.value)
        for cmp_node in ast.walk(node)
        if isinstance(cmp_node, ast.Compare)
        for n in [cmp_node.left, *cmp_node.comparators]
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float))
    })
    if len(params) == 1 and constants:
        p = params[0]
        for c in constants:
            for delta in (-1, 0, 1):
                v = c + delta
                v = int(v) if v == int(v) else v
                candidates.append(
                    Candidate(
                        name=f"{function_name}__boundary_{v}",
                        code=(
                            f"_r1 = {function_name}({v})\n"
                            f"_r2 = {function_name}({v})\n"
                            f"assert _r1 == _r2, 'non-deterministic at {p}={v}'"
                        ),
                        origin="boundary",
                    )
                )

    if fireworks_client.available():
        for i, snippet in enumerate(
            fireworks_client.generate_candidates(source, function_name)
        ):
            candidates.append(
                Candidate(name=f"{function_name}__model_{i}", code=snippet, origin="fireworks-model")
            )
    return candidates

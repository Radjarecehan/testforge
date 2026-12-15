"""Sandbox runner: execute each candidate in an isolated subprocess.

Isolation v0: separate process, temp working dir containing only the
target module, hard timeout, no inherited environment secrets beyond
PATH. (Network namespace isolation is a hardening step for later.)
"""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

from .generator import Candidate

PASS = "lulus"
BUG = "gagal-menangkap-bug"
ERROR = "error"


@dataclass
class Result:
    candidate: Candidate
    status: str  # PASS | BUG | ERROR
    detail: str


def run_candidate(module_path: Path, candidate: Candidate, timeout: float = 5.0) -> Result:
    module_name = module_path.stem
    script = f"from {module_name} import *\n{candidate.code}\nprint('OK')\n"
    with tempfile.TemporaryDirectory() as tmp:
        Path(tmp, module_path.name).write_text(module_path.read_text())
        Path(tmp, "_candidate.py").write_text(script)
        env = {"PATH": os.environ.get("PATH", ""), "PYTHONDONTWRITEBYTECODE": "1"}
        try:
            proc = subprocess.run(
                [sys.executable, "_candidate.py"],
                cwd=tmp,
                env=env,
                capture_output=True,
                text=True,
                timeout=timeout,
            )
        except subprocess.TimeoutExpired:
            return Result(candidate, ERROR, f"timeout > {timeout}s")
    out = (proc.stdout + proc.stderr).strip()
    if proc.returncode == 0:
        return Result(candidate, PASS, out)
    if "AssertionError" in out:
        last = [ln for ln in out.splitlines() if "AssertionError" in ln]
        return Result(candidate, BUG, last[-1].strip() if last else out)
    last = out.splitlines()[-1] if out else "unknown error"
    return Result(candidate, ERROR, last.strip())


def run_all(module_path: Path, candidates: list[Candidate]) -> list[Result]:
    return [run_candidate(module_path, c) for c in candidates]

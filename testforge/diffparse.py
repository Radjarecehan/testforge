"""Parser unified diff (stdlib only).

Extracts changed files, added/removed lines and the names of Python
functions touched by added lines, so the generator knows where to aim.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field


@dataclass
class FileChange:
    path: str
    added: list[str] = field(default_factory=list)
    removed: list[str] = field(default_factory=list)
    functions: list[str] = field(default_factory=list)


@dataclass
class DiffResult:
    files: list[FileChange] = field(default_factory=list)

    @property
    def changed_functions(self) -> list[tuple[str, str]]:
        return [(f.path, fn) for f in self.files for fn in f.functions]


_DEF_RE = re.compile(r"^\s*(?:async\s+)?def\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(")
_HUNK_RE = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@")


def parse_diff(text: str) -> DiffResult:
    result = DiffResult()
    current: FileChange | None = None
    for raw in text.splitlines():
        if raw.startswith("+++ "):
            path = raw[4:].strip()
            if path.startswith("b/"):
                path = path[2:]
            if path == "/dev/null":
                current = None
                continue
            current = FileChange(path=path)
            result.files.append(current)
            continue
        if current is None:
            continue
        if raw.startswith("@@"):
            # Hunk header carries the enclosing definition as context,
            # e.g. "@@ -8,6 +8,6 @@ def apply_discount(total):"
            m = _DEF_RE.match(raw.split("@@", 2)[-1].strip())
            if m and m.group(1) not in current.functions:
                current.functions.append(m.group(1))
            continue
        if raw.startswith("+") and not raw.startswith("+++"):
            line = raw[1:]
            current.added.append(line)
            m = _DEF_RE.match(line)
            if m and m.group(1) not in current.functions:
                current.functions.append(m.group(1))
        elif raw.startswith("-") and not raw.startswith("---"):
            current.removed.append(raw[1:])
        elif raw.startswith(" "):
            # Context line: remember enclosing function definitions so a
            # body-only change still maps to its function.
            m = _DEF_RE.match(raw[1:])
            if m and m.group(1) not in current.functions:
                current.functions.append(m.group(1))
    return result

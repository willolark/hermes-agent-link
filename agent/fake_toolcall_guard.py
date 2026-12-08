"""Catch tool calls a model wrote as reply TEXT instead of emitting as real ``tool_calls``.

Small local models (e.g. qwen3-coder on Ollama) sometimes "narrate" a tool call: a fenced
```python block calling ``mari_read_file('x')``, or a raw ``<tool_call>`` / ``<function=...>``
block that the server never parsed. Nothing runs, but the model then reports the work as done.

``detect_fake_tool_call`` is pure (no agent imports) so it is unit-testable. A fenced block is
flagged only when EVERY statement in it is a bare call whose name is a real tool or clearly
derived from one (``mari_read_file`` -> ``read_file``), so ordinary code samples are left alone.
"""

from __future__ import annotations

import difflib
import re
from dataclasses import dataclass
from typing import Iterable, Optional

_FENCE_RE = re.compile(r"```[ \t]*([\w+-]*)[ \t]*\n(.*?)```", re.DOTALL)
_XML_CALL_RE = re.compile(r"<tool_call>|<function=([\w.-]+)>|<function_call>", re.IGNORECASE)
_CALL_START_RE = re.compile(r"^\s*(?:await\s+)?([A-Za-z_][\w.]*)\s*\(")
_FENCE_LANGS = {"", "python", "py", "json", "tool", "tool_call", "xml", "javascript", "js"}

FAKE_TOOLCALL_NUDGE = (
    "[System: Your last message wrote a tool call as plain text. Nothing was executed, so no file "
    "was read or changed and none of what you described has happened. Do not claim any result. "
    "Call the real tool through the tool-calling interface now, using exactly one of the tool "
    "names you were given. If you cannot, say plainly that you could not run it.]"
)


@dataclass(frozen=True)
class FakeToolCall:
    kind: str          # "fenced" | "xml"
    name: str          # the name the model wrote ("" if unknown)
    real_name: str     # nearest real tool name ("" if none)


def _canonical(name: str) -> str:
    return name.strip().lower().replace("-", "_").split(".")[-1]


def _nearest_tool(name: str, valid: set[str]) -> str:
    """Real tool the written name means: exact, suffix (``mari_read_file``), or close spelling."""
    n = _canonical(name)
    if n in valid:
        return n
    for v in sorted(valid, key=len, reverse=True):
        if len(v) >= 4 and (n.endswith("_" + v) or n.startswith(v + "_")):
            return v
    close = difflib.get_close_matches(n, list(valid), n=1, cutoff=0.8)
    return close[0] if close else ""


def _statement_calls(body: str) -> Optional[list[str]]:
    """Names of the calls in ``body`` if it is ONLY bare calls; None if it holds anything else."""
    names: list[str] = []
    depth = 0
    in_call = False
    triple: Optional[str] = None
    for line in body.splitlines():
        s = line.strip()
        if triple:
            if triple in s:
                triple = None
            continue
        if not s or s.startswith("#"):
            continue
        if depth == 0:
            m = _CALL_START_RE.match(s)
            if not m:
                return None
            names.append(m.group(1))
            in_call = True
        for q in ('"""', "'''"):
            if s.count(q) % 2 == 1:
                triple = q
        depth += sum(s.count(c) for c in "([{") - sum(s.count(c) for c in ")]}")
        if depth <= 0:
            depth = 0
            in_call = False
    return None if (in_call or triple) else names


def detect_fake_tool_call(text: str, valid_tool_names: Iterable[str]) -> Optional[FakeToolCall]:
    """Return the first fake call found in ``text``, or None."""
    if not text or not valid_tool_names:
        return None
    valid = {_canonical(v) for v in valid_tool_names}

    m = _XML_CALL_RE.search(text)
    if m:
        written = m.group(1) or ""
        return FakeToolCall("xml", written, _nearest_tool(written, valid) if written else "")

    for fm in _FENCE_RE.finditer(text):
        if fm.group(1).lower() not in _FENCE_LANGS:
            continue
        names = _statement_calls(fm.group(2))
        if not names:
            continue
        real = [_nearest_tool(n, valid) for n in names]
        if all(real):
            return FakeToolCall("fenced", names[0], real[0])
    return None

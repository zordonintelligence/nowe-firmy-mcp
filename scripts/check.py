#!/usr/bin/env python3
"""Deterministic checks for this documentation repo — no network, no dependencies.

Run: python3 scripts/check.py
"""

from __future__ import annotations

import json
import pathlib
import py_compile
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKIP_DIRS = {"node_modules", ".git"}

# Phrases that would make a public claim we cannot back with evidence.
BANNED = [
    "verified e-mail",
    "verified email",
    "verified phone",
    "verified contacts",
    "zweryfikowane kontakty",
    "zweryfikowane e-maile",
    "trusted by",
    "setki firm",
    "100% firm",
    "100% of companies",
]

LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
IMG_RE = re.compile(r"<img[^>]+src=\"([^\"]+)\"")
SKIP_SCHEMES = ("http://", "https://", "mailto:", "#")


def files(pattern: str):
    return [
        path
        for path in ROOT.rglob(pattern)
        if not any(part in SKIP_DIRS for part in path.parts)
    ]


def check_json(errors: list[str]) -> None:
    for path in files("*.json"):
        try:
            json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"{path.relative_to(ROOT)}: invalid JSON — {exc}")


def check_python(errors: list[str]) -> None:
    for path in files("*.py"):
        try:
            py_compile.compile(str(path), doraise=True)
        except py_compile.PyCompileError as exc:
            errors.append(f"{path.relative_to(ROOT)}: {exc.msg}")


def check_claims(errors: list[str]) -> None:
    for path in files("*.md"):
        text = path.read_text(encoding="utf-8").lower()
        for phrase in BANNED:
            if phrase in text:
                errors.append(
                    f"{path.relative_to(ROOT)}: banned claim {phrase!r} — see docs/CLAIMS.md"
                )


def check_links(errors: list[str]) -> None:
    for path in files("*.md"):
        text = path.read_text(encoding="utf-8")
        for target in LINK_RE.findall(text):
            if target.startswith(SKIP_SCHEMES):
                continue
            clean = target.split("#", 1)[0]
            if not clean:
                continue
            resolved = (path.parent / clean).resolve()
            if not resolved.exists():
                errors.append(
                    f"{path.relative_to(ROOT)}: broken link → {target}"
                )

        for src in IMG_RE.findall(text):
            if src.startswith(SKIP_SCHEMES):
                continue
            if not (path.parent / src).resolve().exists():
                errors.append(f"{path.relative_to(ROOT)}: broken image → {src}")


def main() -> int:
    errors: list[str] = []
    check_json(errors)
    check_python(errors)
    check_claims(errors)
    check_links(errors)

    if errors:
        print(f"FAIL — {len(errors)} issue(s)")
        for error in errors:
            print(f"  - {error}")
        return 1

    print("OK — JSON, Python, claims and links are clean")
    return 0


if __name__ == "__main__":
    sys.exit(main())

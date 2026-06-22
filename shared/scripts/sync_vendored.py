#!/usr/bin/env python3
"""Sync the canonical shared client into each skill's scripts/ dir.

Each skill must be self-contained so it works under per-skill install models
(e.g. OpenClaw copies a single skill directory and nothing outside it). The
canonical source stays in shared/scripts/zaobiju_client.py; this tool vendors a
copy into every skill so there is still a single source of truth.

Usage:
    python3 shared/scripts/sync_vendored.py          # write vendored copies
    python3 shared/scripts/sync_vendored.py --check   # fail if copies drift
"""
import os
import sys

_REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
_SOURCE = os.path.join(_REPO_ROOT, "shared", "scripts", "zaobiju_client.py")
_SKILLS = ("inventory", "customers")
_VENDORED_NAME = "zaobiju_client.py"

_BANNER = (
    "# AUTO-GENERATED — vendored copy of shared/scripts/zaobiju_client.py.\n"
    "# Do not edit here. Edit the shared source, then run:\n"
    "#     python3 shared/scripts/sync_vendored.py\n"
)


def _render():
    with open(_SOURCE, "r", encoding="utf-8") as handle:
        body = handle.read()
    lines = body.splitlines(keepends=True)
    if lines and lines[0].startswith("#!"):
        return lines[0] + _BANNER + "".join(lines[1:])
    return _BANNER + body


def _targets():
    return [
        os.path.join(_REPO_ROOT, skill, "scripts", _VENDORED_NAME)
        for skill in _SKILLS
    ]


def sync():
    rendered = _render()
    for target in _targets():
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, "w", encoding="utf-8") as handle:
            handle.write(rendered)
        print(f"vendored: {os.path.relpath(target, _REPO_ROOT)}")


def check():
    rendered = _render()
    drift = []
    for target in _targets():
        try:
            with open(target, "r", encoding="utf-8") as handle:
                current = handle.read()
        except FileNotFoundError:
            drift.append(os.path.relpath(target, _REPO_ROOT) + " (missing)")
            continue
        if current != rendered:
            drift.append(os.path.relpath(target, _REPO_ROOT) + " (out of date)")
    if drift:
        print("Vendored copies are out of sync:", file=sys.stderr)
        for item in drift:
            print(f"  - {item}", file=sys.stderr)
        print("Run: python3 shared/scripts/sync_vendored.py", file=sys.stderr)
        return 1
    print("Vendored copies are up to date.")
    return 0


def main():
    if "--check" in sys.argv[1:]:
        sys.exit(check())
    sync()


if __name__ == "__main__":
    main()

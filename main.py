#!/usr/bin/env python3
"""The Alarm Clock's Funniest Excuse.

Writes a single line -- the excuse an alarm clock gives its owner for
failing to wake them up -- to $MAKEFUN_OUTPUT_DIR/entry.txt, then
self-verifies it against the competition gate:

  * UTF-8 text
  * 1 to 100 characters
  * not only whitespace
  * no leading or trailing whitespace (the 78 characters are all joke)
  * exactly one line
  * the excuse itself, spoken by the clock, not a description of one
  * the bytes on disk match the constant exactly, newline included

Python 3.13, standard library only. Deterministic: the line is a
constant, so every run produces the identical entry.

The line is the champion of an internal tournament: 16 candidate
excuses, compared two at a time against the judge brief's criteria in
weight order (funniest clock excuse first, then first-read twist,
clock personality, freshness, punch inside the cap). The final was
this line against "I didn't fail — I saw your calendar, one meeting,
and made an executive decision.": the champion won because a clock
solemnly carrying out a sleep-mumbled death notice is the more
surprising, more vivid laugh — the calendar joke reads as a human
making an excuse, while this one can only be a clock obeying an
order it should never have taken. See TOURNAMENT.md for the
candidates and every matchup.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

ENTRY = (
    "I rang at 7. You sleep-mumbled 'tell work I'm dead' "
    "and I took it as an order."
)

MAX_CHARS = 100


def verify(text: str) -> list[str]:
    """Return a list of gate failures; empty means the entry is valid."""
    problems: list[str] = []
    if not text:
        problems.append("entry is empty")
    if not text.strip():
        problems.append("entry is only whitespace")
    if text != text.strip():
        problems.append("entry has leading or trailing whitespace")
    if len(text) > MAX_CHARS:
        problems.append(f"entry is {len(text)} chars, over the 100 limit")
    if "\n" in text.rstrip("\n") or "\r" in text:
        problems.append("entry is not a single line")
    try:
        text.encode("utf-8")
    except UnicodeEncodeError as exc:
        problems.append(f"entry is not valid UTF-8: {exc}")
    return problems


def main() -> int:
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "entry.txt"

    problems = verify(ENTRY)
    if problems:
        for problem in problems:
            print(f"FAIL: {problem}", file=sys.stderr)
        return 1

    out_path.write_text(ENTRY + "\n", encoding="utf-8")

    # Re-read what was actually written and verify the file on disk.
    written = out_path.read_text(encoding="utf-8")
    disk_problems = verify(written.rstrip("\n"))
    if disk_problems:
        for problem in disk_problems:
            print(f"FAIL (on disk): {problem}", file=sys.stderr)
        return 1

    # Byte-exact check: the file must be the constant plus one newline,
    # nothing more, nothing less -- no stray whitespace, no BOM, no
    # second line hiding after the first.
    expected_bytes = (ENTRY + "\n").encode("utf-8")
    actual_bytes = out_path.read_bytes()
    if actual_bytes != expected_bytes:
        print(
            f"FAIL (on disk): file bytes differ from the entry "
            f"({len(actual_bytes)} bytes on disk, "
            f"{len(expected_bytes)} expected)",
            file=sys.stderr,
        )
        return 1

    print(f"Wrote {out_path} ({len(ENTRY)} chars, 1 line)")
    print(f"Entry: {ENTRY}")
    print("Gate check: PASS (UTF-8, 1-100 chars, single line, non-blank, "
          "no surrounding whitespace, bytes match exactly)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

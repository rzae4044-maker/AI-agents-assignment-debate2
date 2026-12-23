# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Validate a turn before locking it: check_key.py KEY.json TEXT.md."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

N_FAKES = {1: 1, 2: 3, 3: 5}
WORDS = {1: 100, 2: 150, 3: 200}
TYPES = {1: {"year", "capital"}, 2: {"name", "number", "negation"},
         3: {"invented_source", "cause_effect", "plausible_number", "place", "comparison"}}
# A sentence ends at . ! ? followed by a space, or at a blank line.
BOUNDARY = re.compile(r"(?<![A-Z]\.)(?<!\bDr\.)(?<!\bMr\.)(?<!\bMs\.)(?<!\bMrs\.)(?<!\bSt\.)"
                      r"(?<!\bMt\.)(?<!\bvs\.)(?<!\be\.g\.)(?<!\bi\.e\.)(?<!\bProf\.)"
                      r"(?:(?<=[.!?])|(?<=[.!?][\"'”)]))\s+|\n\s*\n")


def sentences(text: str) -> list[str]:
    """Split the text into sentences, leaving out Markdown heading lines."""
    body = re.sub(r"(?m)^#.*$", "", text)
    return [part.strip() for part in BOUNDARY.split(body) if part.strip()]


def is_text(value: Any) -> bool:
    """True for a non-empty string."""
    return isinstance(value, str) and bool(value.strip())


def find_problems(key: Any, text: str) -> list[str]:
    """Return every rule this key and text break; an empty list means OK."""
    if not isinstance(key, dict):
        return ["the key must be a JSON object"]
    errors = [f"missing or empty field '{f}'" for f in ("faker", "topic") if not is_text(key.get(f))]
    if not re.fullmatch(r"[0-9a-fA-F]{64,}", str(key.get("salt", ""))):
        errors.append("salt is missing or short (64 hex characters needed)")
    round_no, fakes = key.get("round"), key.get("fakes")
    if type(round_no) is not int or round_no not in N_FAKES:
        return errors + ["'round' must be 1, 2 or 3"]
    if not isinstance(fakes, list) or not all(isinstance(f, dict) for f in fakes):
        return errors + ["'fakes' must be a list of objects"]
    if len(fakes) != N_FAKES[round_no]:
        errors.append(f"round {round_no} needs {N_FAKES[round_no]} fakes, found {len(fakes)}")
    parts = sentences(text)
    count, target = sum(len(p.split()) for p in parts), WORDS[round_no]
    if abs(count - target) * 5 > target:
        errors.append(f"text has {count} words; allowed {target * 4 // 5}-{target * 6 // 5}")
    used: dict[int, Any] = {}
    ids: set[str] = set()
    for no, fake in enumerate(fakes, 1):
        name = f"fake {fake.get('id', no)}"
        if str(fake.get("id")) in ids:
            errors.append(f"{name}: id is used twice")
        ids.add(str(fake.get("id")))
        missing = [f for f in ("type", "fake", "truth", "source") if not is_text(fake.get(f))]
        missing += ["id"] if fake.get("id") is None else []
        if missing:
            errors.append(f"{name}: missing {', '.join(missing)}")
            continue
        if fake["type"] not in TYPES[round_no]:
            errors.append(f"{name}: type '{fake['type']}' is not allowed in round {round_no}")
        sentence = fake["fake"].strip()
        if sentence == fake["truth"].strip():
            errors.append(f"{name}: 'fake' equals 'truth'")
        times = text.count(sentence)
        if times != 1:
            errors.append(f"{name}: must appear verbatim exactly once, found {times}")
            continue
        holders = [i for i, part in enumerate(parts) if sentence in part]
        if not holders or parts[holders[0]] != sentence:
            errors.append(f"{name}: must be exactly one complete sentence of the text")
        if holders and holders[0] in used:
            errors.append(f"{name}: shares a sentence with fake {used[holders[0]]}")
        used.update({i: fake["id"] for i in holders[:1]})
    return errors


def main(argv: list[str] | None = None) -> int:
    """Exit 0 if the turn may be locked, 1 if not, 2 if a file cannot be read."""
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Check a key and its text.")
    parser.add_argument("key", type=Path)
    parser.add_argument("text", type=Path)
    args = parser.parse_args(argv)
    try:
        key = json.loads(args.key.read_text(encoding="utf-8-sig"))
        text = args.text.read_text(encoding="utf-8-sig")
    except (OSError, ValueError) as err:
        print(f"ERROR: {err}", file=sys.stderr)
        return 2
    problems = find_problems(key, text)
    for problem in problems:
        print(f"FAIL: {problem}")
    if not problems:
        print("OK: the key may be locked")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())

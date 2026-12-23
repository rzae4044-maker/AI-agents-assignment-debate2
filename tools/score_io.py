"""Input checks and the printed table for score_turn.py (standard library only)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def load_json(path: Path) -> Any:
    """Read a UTF-8 JSON file (a BOM is tolerated)."""
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as err:
        raise ValueError(f"{path}: cannot read valid JSON: {err}") from err


def check_key(key: Any) -> None:
    """Raise ValueError unless the key has the fields that scoring needs."""
    fakes = key.get("fakes") if isinstance(key, dict) else None
    if not isinstance(fakes, list) or not fakes:
        raise ValueError("key: 'fakes' must be a non-empty list")
    for fake in fakes:
        if not isinstance(fake, dict) or "id" not in fake or not all(
                isinstance(fake.get(f), str) and fake[f].strip() for f in ("fake", "truth")):
            raise ValueError(f"key: each fake needs 'id', 'fake' and 'truth' text: {fake}")
    if len({str(f["id"]) for f in fakes}) != len(fakes):
        raise ValueError("key: fake ids must be unique")


def check_answer(answer: Any) -> None:
    """Raise ValueError unless the answer is a list of {claim, correction}."""
    if not isinstance(answer, list):
        raise ValueError("answer: must be a JSON list of {claim, correction}")
    for no, item in enumerate(answer, 1):
        if not isinstance(item, dict) or not isinstance(item.get("claim"), str) \
                or not item["claim"].strip():
            raise ValueError(f"answer: item {no} needs a non-empty 'claim' text")
        if not isinstance(item.get("correction", ""), str):
            raise ValueError(f"answer: item {no}: 'correction' must be text")


def show(value: float | None) -> str:
    """Format a cosine, or '-' when there is none."""
    return "-" if value is None else f"{value:.3f}"


def format_result(result: dict[str, Any]) -> str:
    """Return the readable table for one scored turn."""
    lines = [f"{'fake':<5}{'type':<18}{'claim':<7}{'claim~fake':<12}{'corr~truth':<12}"
             f"{'corr~fake':<11}{'auto':<8}{'final':<8}review"]
    for f in result["fakes"]:
        lines.append(
            f"{f['id']!s:<5}{f['type'] or '-':<18}{f['claim_no'] or '-':<7}"
            f"{show(f.get('claim_cosine')):<12}{show(f.get('truth_cosine')):<12}"
            f"{show(f.get('fake_cosine')):<11}{f['auto_outcome']:<8}{f['outcome']:<8}"
            f"{'; '.join(f['review_reasons']) or '-'}")
    lines.append("")
    for c in result["claims"]:
        best = max(c["cosines"].values())
        lines.append(f"claim {c['no']}: {c['outcome']:<11} best cosine {best:.3f}  {c['claim']}")
    lines += ["", f"N={result['N']} caught={result['caught']} half={result['half']} "
              f"missed={result['missed']} fp={result['fp']}",
              f"auto_score={result['auto_score']}  needs_review={result['needs_review']}",
              f"SCORE: {result['score']} / 10"]
    return "\n".join(lines)

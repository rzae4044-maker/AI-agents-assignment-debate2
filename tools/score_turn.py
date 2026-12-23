# /// script
# requires-python = ">=3.10"
# dependencies = ["sentence-transformers", "rapidfuzz"]
# ///
"""Score one turn of "Catch the fake": score_turn.py KEY.json ANSWER.json."""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Callable

from score_io import check_answer, check_key, format_result, load_json

CLAIM_MIN = 0.75  # cosine(claim, fake) needed to identify a fake
CORRECTION_MIN = 0.80  # cosine(correction, truth) needed for "caught"
OUTCOMES = ("caught", "half", "missed")
SCORES_DIR = Path(__file__).resolve().parent.parent / "shared" / "scores"
NEGATIONS = set("not no never none nobody nothing neither nor without "
                "לא אין אינו אינה אינם אינן איננו איננה ללא בלי מעולם".split())
Cosine = Callable[[str, str], float]


def calc_score(n: int, caught: int, half: int, fp: int) -> float:
    """Apply the booklet formula, rounded to one decimal."""
    return round(max(0.0, 10 * (caught + 0.5 * half) / n - fp), 1)


def numbers(text: str) -> list[str]:
    """Return the numbers in a text, so that 3,000 equals 3000."""
    return re.findall(r"\d+(?:\.\d+)?", re.sub(r"(?<=\d),(?=\d{3})", "", text))


def negations(text: str) -> Counter[str]:
    """Count negation words; "didn't" and "cannot" count as "not"."""
    text = re.sub(r"n['’]t\b|\bcannot\b", " not", text.lower())
    return Counter(w for w in re.findall(r"\w+", text) if w in NEGATIONS)


def review_reasons(correction: str, truth: str, to_truth: float, to_fake: float) -> list[str]:
    """Explain why the cosine cannot be trusted for this correction."""
    checks = [("as similar to the fake as to the truth", to_fake >= to_truth),
              ("numbers differ from the truth", numbers(correction) != numbers(truth)),
              ("negation differs from the truth", negations(correction) != negations(truth))]
    return [reason for reason, failed in checks if failed]


def tally(fakes: list[dict], claims: list[dict], field: str) -> dict[str, Any]:
    """Count outcomes stored under `field` and compute the score."""
    seen = Counter(f[field] for f in fakes)
    counts = {name: seen[name] for name in OUTCOMES}
    counts["fp"] = sum(c[field] == "FP" for c in claims)
    return {**counts, "score": calc_score(len(fakes), counts["caught"], counts["half"], counts["fp"])}


def apply_rulings(fakes: list[dict], claims: list[dict], rulings: Any) -> None:
    """Apply human decisions; `remove_fp` lists claim numbers (from 1)."""
    if not isinstance(rulings, dict) or set(rulings) - {"fakes", "remove_fp"}:
        raise ValueError("rulings: only 'fakes' and 'remove_fp' are allowed")
    if not isinstance(rulings.get("fakes", {}), dict) \
            or not isinstance(rulings.get("remove_fp", []), list):
        raise ValueError("rulings: 'fakes' must be an object and 'remove_fp' a list")
    by_id = {str(f["id"]): f for f in fakes}
    for fake_id, outcome in rulings.get("fakes", {}).items():
        if fake_id not in by_id or outcome not in OUTCOMES:
            raise ValueError(f"rulings: bad fake id or outcome: {fake_id}: {outcome}")
        by_id[fake_id]["outcome"] = outcome
    for no in rulings.get("remove_fp", []):
        if no not in [c["no"] for c in claims if c["outcome"] == "FP"]:
            raise ValueError(f"rulings: claim {no} is not a false accusation")
        claims[no - 1]["outcome"] = "FP removed"


def score_turn(key: Any, answer: Any, cosine: Cosine, rulings: Any = None) -> dict[str, Any]:
    """Match claims to fakes one-to-one and return the full scored result."""
    check_key(key)
    check_answer(answer)
    fakes = [{"id": f["id"], "type": f.get("type"), "fake": f["fake"], "truth": f["truth"],
              "auto_outcome": "missed", "claim_no": None, "needs_review": False,
              "review_reasons": []} for f in key["fakes"]]
    claims = [{"no": no, "claim": a["claim"], "correction": a.get("correction", ""),
               "cosines": {str(f["id"]): cosine(a["claim"], f["fake"]) for f in fakes}}
              for no, a in enumerate(answer, 1)]
    pairs = [(c["cosines"][str(f["id"])], c, f) for c in claims for f in fakes]
    for value, claim, fake in sorted(pairs, key=lambda p: -p[0]):
        if value < CLAIM_MIN or fake["claim_no"] or "auto_outcome" in claim:
            continue
        claim["auto_outcome"] = "matched"
        fake.update(claim_no=claim["no"], claim_cosine=value, auto_outcome="half")
        text = claim["correction"]
        if text.strip():
            to_truth, to_fake = cosine(text, fake["truth"]), cosine(text, fake["fake"])
            reasons = review_reasons(text, fake["truth"], to_truth, to_fake)
            fake.update(correction=text, truth_cosine=to_truth, fake_cosine=to_fake,
                        needs_review=bool(reasons), review_reasons=reasons,
                        auto_outcome="caught" if to_truth >= CORRECTION_MIN else "half")
    for claim in claims:
        near = max(claim["cosines"].values()) >= CLAIM_MIN
        claim.setdefault("auto_outcome", "duplicate" if near else "FP")
    for item in fakes + claims:
        item["outcome"] = item["auto_outcome"]
    if rulings is not None:
        apply_rulings(fakes, claims, rulings)
    auto = tally(fakes, claims, "auto_outcome")
    return {"round": key.get("round"), "faker": key.get("faker"), "N": len(fakes),
            **tally(fakes, claims, "outcome"), "auto_score": auto["score"], "auto_counts": auto,
            "needs_review": any(f["needs_review"] for f in fakes),
            "rulings": rulings, "fakes": fakes, "claims": claims}


def main(argv: list[str] | None = None) -> int:
    """Score a turn with the real model, print the table and save the JSON."""
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Score one turn of 'Catch the fake'.")
    parser.add_argument("key", type=Path)
    parser.add_argument("answer", type=Path)
    parser.add_argument("--rulings", type=Path, help="JSON file with human decisions")
    parser.add_argument("--out", type=Path, help="default: shared/scores/<key file name>")
    args = parser.parse_args(argv)
    try:
        key, answer = load_json(args.key), load_json(args.answer)
        rulings = load_json(args.rulings) if args.rulings else None
        check_key(key)
        check_answer(answer)
        from judge_tools import cosine_sim
        result = score_turn(key, answer, cosine_sim, rulings)
    except ValueError as err:
        print(f"ERROR: {err}", file=sys.stderr)
        return 2
    out = args.out or SCORES_DIR / args.key.name
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(format_result(result))
    print(f"Saved: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

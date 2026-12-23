# /// script
# requires-python = ">=3.10"
# dependencies = ["matplotlib"]
# ///
"""Analyse the game: print the tables of PLAN.md 10.1-10.2 and write debate.png."""

from __future__ import annotations

import csv
import itertools
import sys
from pathlib import Path
from typing import Any

from plot import save_plot
from score_io import load_json
from score_turn import calc_score

ROOT = Path(__file__).resolve().parent.parent
AGENTS = ("agent-a", "agent-b")
COUNTS = ("caught", "half", "missed", "fp")


def load_turns(root: Path) -> list[dict[str, Any]]:
    """Read the scoreboard and check each row against its revealed key and score file."""
    with open(root / "scoreboard.csv", encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    turns: dict[str, dict[str, Any]] = {}
    for row in rows:
        name = f"r{row['round']}-{row['faker'][-1]}"
        if name in turns or {row["faker"], row["detector"]} != set(AGENTS):
            raise ValueError(f"{name}: duplicate row or bad faker/detector")
        key = load_json(root / "shared" / "revealed" / f"{name}.json")
        result = load_json(root / "shared" / "scores" / f"{name}.json")
        turn: dict[str, Any] = {k: int(row[k]) for k in ("round", "N") + COUNTS}
        turn.update(detector=row["detector"], score=float(row["score"]), fakes=result["fakes"])
        same = all(turn[k] == result[k] for k in COUNTS + ("N", "score"))
        types = [(f["id"], f["type"]) for f in key["fakes"]]
        if not same or types != [(f["id"], f["type"]) for f in result["fakes"]]:
            raise ValueError(f"{name}: scoreboard, key and score file disagree")
        if turn["N"] != turn["caught"] + turn["half"] + turn["missed"] or \
                turn["score"] != calc_score(turn["N"], turn["caught"], turn["half"], turn["fp"]):
            raise ValueError(f"{name}: counts or score do not follow the formula")
        turns[name] = turn
    rounds = {t["round"] for t in turns.values()}
    if not turns or len(turns) != 2 * len(rounds):
        raise ValueError("scoreboard: every round needs one turn per agent")
    return sorted(turns.values(), key=lambda t: (t["round"], t["detector"]))


def ratio(part: int, whole: int) -> str:
    """Format counts with a percentage, or n/a when undefined."""
    return f"{part}/{whole} ({part / whole:.0%})" if whole else "n/a"


def table(header: list[str], rows: list[list[Any]]) -> str:
    """Render a Markdown table."""
    lines = [header, ["---"] * len(header)] + rows
    return "\n".join("| " + " | ".join(map(str, line)) + " |" for line in lines)


def pr_table(turns: list[dict[str, Any]]) -> str:
    """Precision and recall per agent as detector, per round and in total."""
    rows = []
    for agent in AGENTS:
        mine = [t for t in turns if t["detector"] == agent]
        groups = [(str(t["round"]), [t]) for t in mine] + [("all", mine)]
        for label, group in groups:
            caught, half, missed, fp = (sum(t[k] for t in group) for k in COUNTS)
            for mode, tp, fn in (("strict", caught, half + missed),
                                 ("detection", caught + half, missed)):
                rows.append([agent, label, mode, tp, fn, fp,
                             ratio(tp, tp + fp), ratio(tp, tp + fn)])
    return table(["detector", "round", "half counted", "TP", "FN", "FP",
                  "precision", "recall"], rows)


def type_table(turns: list[dict[str, Any]]) -> str:
    """Outcomes per fake type, lowest catch rate first."""
    seen: dict[str, list[str]] = {}
    for turn in turns:
        for fake in turn["fakes"]:
            seen.setdefault(fake["type"], []).append(fake["outcome"])
    order = sorted(seen, key=lambda k: (seen[k].count("caught") / len(seen[k]), k))
    rows = [[k, len(seen[k]), *(seen[k].count(o) for o in ("caught", "half", "missed")),
             ratio(seen[k].count("caught"), len(seen[k]))] for k in order]
    return table(["fake type", "planted", "caught", "half", "missed", "catch rate"], rows)


def sign_flip(diffs: list[float]) -> tuple[float, float]:
    """Exact paired sign-flip test: (one-sided p in the observed direction, two-sided p)."""
    observed = abs(sum(diffs))
    sums = [sum(s * d for s, d in zip(signs, diffs))
            for signs in itertools.product((1, -1), repeat=len(diffs))]
    one = sum(x >= observed - 1e-9 for x in sums) / len(sums)
    two = sum(abs(x) >= observed - 1e-9 for x in sums) / len(sums)
    return one, two


def scores(turns: list[dict[str, Any]], agent: str) -> list[float]:
    """Scores of one agent as detector, ordered by round."""
    return [t["score"] for t in turns if t["detector"] == agent]


def p_table(turns: list[dict[str, Any]]) -> str:
    """Means, mean difference and exact p-values for the paired rounds."""
    a, b = scores(turns, AGENTS[0]), scores(turns, AGENTS[1])
    diffs = [y - x for x, y in zip(a, b)]
    one, two = sign_flip(diffs)
    n = len(diffs)
    rows = [["paired rounds", n], ["mean agent-a", f"{sum(a) / n:.2f}"],
            ["mean agent-b", f"{sum(b) / n:.2f}"],
            ["mean difference (b - a)", f"{sum(diffs) / n:.2f}"],
            ["exact p, one-sided", f"{one:.3f}"], ["exact p, two-sided", f"{two:.3f}"],
            ["smallest possible p (one / two-sided)", f"{0.5 ** n:.3f} / {0.5 ** (n - 1):.3f}"]]
    return table(["statistic", "value"], rows)


def main(root: Path = ROOT) -> int:
    """Print all tables and write debate.png; return 1 on bad input."""
    try:
        turns = load_turns(root)
    except (OSError, ValueError, KeyError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    labels = [f"Round {r} (N={n})" for r, n in sorted({(t['round'], t['N']) for t in turns})]
    save_plot(labels, {a: scores(turns, a) for a in AGENTS}, root / "debate.png")
    print("## Precision and recall", pr_table(turns), "## Fake types", type_table(turns),
          "## Hypothesis test (H0: no difference between detectors)", p_table(turns),
          sep="\n\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())

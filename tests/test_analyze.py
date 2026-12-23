# /// script
# requires-python = ">=3.10"
# dependencies = ["pytest", "matplotlib"]
# ///
"""Tests for analyze.py and plot.py on small made-up games."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import analyze  # noqa: E402
import plot  # noqa: E402

HEADER = "round,faker,detector,N,caught,half,missed,fp,score,appeal\n"


def make_game(root: Path, board_score: str = "10.0") -> Path:
    """Write a one-round game: a perfect turn and a turn with one half and one FP."""
    for folder in ("revealed", "scores"):
        (root / "shared" / folder).mkdir(parents=True)
    turns = {"r1-a": ("caught", 0, 10.0), "r1-b": ("half", 1, 4.0)}
    for name, (outcome, fp, score) in turns.items():
        fake = {"id": 1, "type": "year", "outcome": outcome}
        result = {"N": 1, "caught": int(outcome == "caught"), "half": int(outcome == "half"),
                  "missed": 0, "fp": fp, "score": score, "fakes": [fake]}
        key = {"fakes": [{"id": 1, "type": "year"}]}
        (root / "shared" / "scores" / f"{name}.json").write_text(json.dumps(result), "utf-8")
        (root / "shared" / "revealed" / f"{name}.json").write_text(json.dumps(key), "utf-8")
    (root / "scoreboard.csv").write_text(
        HEADER + f"1,agent-a,agent-b,1,1,0,0,0,{board_score},none\n"
        "1,agent-b,agent-a,1,0,1,0,1,4.0,none\n", "utf-8")
    return root


def test_end_to_end(tmp_path: Path, capsys: pytest.CaptureFixture) -> None:
    """A valid game prints the tables and writes a PNG."""
    assert analyze.main(make_game(tmp_path)) == 0
    out = capsys.readouterr().out
    assert "| agent-a | 1 | strict | 0 | 1 | 1 | 0/1 (0%) | 0/1 (0%) |" in out
    assert "| agent-a | 1 | detection | 1 | 0 | 1 | 1/2 (50%) | 1/1 (100%) |" in out
    assert "| year | 2 | 1 | 1 | 0 | 1/2 (50%) |" in out
    assert (tmp_path / "debate.png").read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"


def test_mismatch_is_rejected(tmp_path: Path, capsys: pytest.CaptureFixture) -> None:
    """A scoreboard score that differs from the score file stops the run."""
    assert analyze.main(make_game(tmp_path, "9.0")) == 1
    assert "disagree" in capsys.readouterr().err
    assert not (tmp_path / "debate.png").exists()


def test_missing_turn_is_rejected(tmp_path: Path) -> None:
    """A round with only one turn cannot be paired."""
    root = make_game(tmp_path)
    board = (root / "scoreboard.csv").read_text("utf-8").splitlines()[:2]
    (root / "scoreboard.csv").write_text("\n".join(board), "utf-8")
    with pytest.raises(ValueError, match="one turn per agent"):
        analyze.load_turns(root)


def test_undefined_precision() -> None:
    """No claims means precision is n/a, not zero."""
    assert analyze.ratio(0, 0) == "n/a"


@pytest.mark.parametrize("diffs,expected", [([0, 0, 0], (1.0, 1.0)),
                                            ([1, 2, 3], (0.125, 0.25)),
                                            ([-1, -2, -3], (0.125, 0.25))])
def test_sign_flip(diffs: list[float], expected: tuple[float, float]) -> None:
    """Exact p-values, including all ties and a clean sweep."""
    assert analyze.sign_flip(diffs) == expected


@pytest.mark.parametrize("score", [0.0, 10.0])
def test_equal_scores_stay_visible(score: float) -> None:
    """Equal series are drawn side by side, not on top of each other."""
    figure = plot.make_figure(["R1", "R2"], {"agent-a": [score] * 2, "agent-b": [score] * 2})
    first, second = figure.axes[0].get_lines()
    assert all(x < y for x, y in zip(first.get_xdata(), second.get_xdata()))
    assert list(first.get_ydata()) == list(second.get_ydata()) == [score] * 2
    assert first.get_marker() != second.get_marker()
    plot.plt.close(figure)

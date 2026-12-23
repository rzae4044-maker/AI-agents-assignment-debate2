# /// script
# requires-python = ">=3.10"
# dependencies = ["pytest"]
# ///
"""Scoring tests with a fake cosine, so no model is loaded."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import score_turn as st  # noqa: E402

SIMILAR: dict[tuple[str, str], float] = {("claim-a", "Fake 1."): 0.80, ("claim-b", "Fake 1."): 0.95,
                                         ("claim-b", "Fake 2."): 0.90, ("at-limit", "Fake 1."): 0.75,
                                         ("below", "Fake 1."): 0.7499, ("ok-corr", "Truth 1."): 0.80,
                                         ("bad-corr", "Truth 1."): 0.7999}


def cosine(a: str, b: str) -> float:
    """Return 1 for equal texts, a listed value, or 0."""
    return 1.0 if a == b else SIMILAR.get((a, b), 0.0)


def make_key(n: int) -> dict:
    """Build a key with fakes 'Fake i.' and truths 'Truth i.'."""
    return {"fakes": [{"id": i, "type": "name", "fake": f"Fake {i}.", "truth": f"Truth {i}."}
                      for i in range(1, n + 1)]}


def claim(text: str, correction: str = "") -> dict:
    """Build one detector item."""
    return {"claim": text, "correction": correction}


def counts(result: dict) -> tuple:
    """Return (caught, half, missed, fp, score)."""
    return tuple(result[k] for k in ("caught", "half", "missed", "fp", "score"))


@pytest.mark.parametrize("n,caught,half,fp,expected", [
    (1, 1, 0, 0, 10.0), (1, 0, 1, 0, 5.0), (1, 0, 0, 2, 0.0), (3, 2, 0, 0, 6.7),
    (3, 1, 1, 0, 5.0), (5, 5, 0, 1, 9.0), (5, 3, 1, 1, 6.0)])
def test_formula_table(n, caught, half, fp, expected):
    """Every row of the PLAN 5.4 table, by formula and through full matching."""
    assert st.calc_score(n, caught, half, fp) == expected
    answer = [claim(f"Fake {i}.", f"Truth {i}." if i <= caught else "")
              for i in range(1, caught + half + 1)]
    answer += [claim(f"True sentence {i}.") for i in range(fp)]
    result = st.score_turn(make_key(n), answer, cosine)
    assert counts(result) == (caught, half, n - caught - half, fp, expected)


def test_empty_answer():
    assert counts(st.score_turn(make_key(3), [], cosine)) == (0, 0, 3, 0, 0.0)


def test_duplicate_claim_gives_no_credit_and_no_fp():
    answer = [claim("Fake 1.", "Truth 1."), claim("Fake 1.", "Truth 1.")]
    result = st.score_turn(make_key(3), answer, cosine)
    assert counts(result) == (1, 0, 2, 0, 3.3)
    assert result["claims"][1]["outcome"] == "duplicate"


def test_highest_cosine_is_matched_first():
    result = st.score_turn(make_key(2), [claim("claim-a"), claim("claim-b")], cosine)
    assert [f["claim_no"] for f in result["fakes"]] == [2, None]
    assert result["claims"][0]["outcome"] == "duplicate"


def test_thresholds_are_inclusive():
    def run(text, corr):
        return counts(st.score_turn(make_key(1), [claim(text, corr)], cosine))[:4]
    assert run("at-limit", "ok-corr") == (1, 0, 0, 0)
    assert run("at-limit", "bad-corr") == (0, 1, 0, 0)
    assert run("below", "ok-corr") == (0, 0, 1, 1)


def test_marking_every_sentence_costs_points():
    answer = [claim(f"Fake {i}.", f"Truth {i}.") for i in range(1, 6)]
    answer += [claim(f"True sentence {i}.") for i in range(7)]
    assert counts(st.score_turn(make_key(5), answer, cosine)) == (5, 0, 0, 7, 3.0)


@pytest.mark.parametrize("text", ["{not json", '{"claim": "x"}', '[{"correction": "x"}]',
                                  '[{"claim": "x", "correction": 5}]', '["x"]'])
def test_malformed_answer_is_rejected(text, tmp_path, capsys):
    key, answer = tmp_path / "key.json", tmp_path / "answer.json"
    key.write_text(st.json.dumps(make_key(1)), encoding="utf-8")
    answer.write_text(text, encoding="utf-8")
    assert st.main([str(key), str(answer), "--out", str(tmp_path / "out.json")]) == 2
    assert "ERROR" in capsys.readouterr().err
    assert not (tmp_path / "out.json").exists()


def test_hebrew_utf8(tmp_path):
    fake, truth = "הנחיתה על הירח הייתה בשנת 1968.", "הנחיתה על הירח הייתה בשנת 1969."
    path = tmp_path / "key.json"
    path.write_text(st.json.dumps({"fakes": [{"id": 1, "fake": fake, "truth": truth}]},
                                  ensure_ascii=False), encoding="utf-8")
    result = st.score_turn(st.load_json(path), [claim(fake, truth)], cosine)
    assert counts(result) == (1, 0, 0, 0, 10.0) and not result["needs_review"]


@pytest.mark.parametrize("correction,truth,to_fake,flagged", [
    ("It was in 1969.", "It was in 1969.", 0.9, False), ("It was in 1968.", "It was in 1969.", 0.9, True),
    ("It had 3000 men.", "It had 3,000 men.", 0.9, False), ("He did agree.", "He did not agree.", 0.9, True),
    ("He didn't agree.", "He did not agree.", 0.9, False), ("Same.", "Same.", 0.95, True),
    ("הוא הסכים.", "הוא לא הסכים.", 0.9, True)])
def test_review_reasons(correction, truth, to_fake, flagged):
    assert bool(st.review_reasons(correction, truth, 0.95, to_fake)) is flagged


def test_rulings_change_final_score_but_not_auto_score():
    answer = [claim("Fake 1.", "Truth 1."), claim("Fake 2.", "Truth 2."), claim("True.")]
    rulings = {"fakes": {"2": "half"}, "remove_fp": [3]}
    result = st.score_turn(make_key(3), answer, cosine, rulings)
    assert (result["auto_score"], result["score"], result["fp"]) == (5.7, 5.0, 0)
    for bad in ({"fakes": {"9": "half"}}, {"remove_fp": [1]}, {"fakes": {"1": "x"}}, {"other": 1}):
        with pytest.raises(ValueError):
            st.score_turn(make_key(3), answer, cosine, bad)


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-v", *sys.argv[1:]]))

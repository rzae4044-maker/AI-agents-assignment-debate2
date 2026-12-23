# /// script
# requires-python = ">=3.10"
# dependencies = ["pytest"]
# ///
"""Short tests for keyhash.py and check_key.py."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import check_key as ck  # noqa: E402
import keyhash as kh  # noqa: E402

FAKE = "The first crewed Moon landing took place in 1968."
FILLER = "Dr. Cohen wrote this plain true filler sentence about space. " * 9


def make_key() -> dict:
    """Return a valid round 1 key."""
    return {"round": 1, "faker": "agent-a", "topic": "Moon", "salt": "ab" * 32,
            "fakes": [{"id": 1, "type": "year", "fake": FAKE, "source": "test",
                       "truth": "The first crewed Moon landing took place in 1969."}]}


def test_hash_of_raw_bytes_and_verify(tmp_path, capsys):
    path = tmp_path / "key.json"
    path.write_bytes(b"abc")
    digest = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
    assert kh.main([str(path)]) == 0 and capsys.readouterr().out == digest + "\n"
    assert kh.main([str(path), "--verify", digest.upper()]) == 0
    assert capsys.readouterr().out == "MATCH\n"
    path.write_bytes(b"abc\r\n")
    assert kh.main([str(path), "--verify", digest]) == 1
    assert capsys.readouterr().out == "MISMATCH\n"
    assert kh.main([str(tmp_path / "none")]) == 2


def test_valid_turn(tmp_path):
    key, text = tmp_path / "key.json", tmp_path / "text.md"
    key.write_text(json.dumps(make_key()), encoding="utf-8")
    text.write_text(f"# Title\n\n{FILLER}{FAKE}\n", encoding="utf-8")
    assert ck.main([str(key), str(text)]) == 0


@pytest.mark.parametrize("change,message", [
    ({"salt": "ab"}, "salt"), ({"topic": ""}, "topic"), ({"round": 4}, "round"),
    ({"round": 2}, "needs 3 fakes"), ({"fakes": []}, "needs 1 fakes")])
def test_bad_key_fields(change, message):
    errors = ck.find_problems({**make_key(), **change}, FILLER + FAKE)
    assert any(message in e for e in errors), errors


@pytest.mark.parametrize("change,message", [
    ({"type": "name"}, "not allowed"), ({"source": ""}, "missing source"),
    ({"truth": FAKE}, "equals"), ({"fake": "Not in the text."}, "found 0"),
    ({"fake": "Moon landing took place in 1968."}, "complete sentence")])
def test_bad_fake(change, message):
    key = make_key()
    key["fakes"][0].update(change)
    errors = ck.find_problems(key, FILLER + FAKE)
    assert any(message in e for e in errors), errors


def test_text_length_and_repeats():
    assert any("words" in e for e in ck.find_problems(make_key(), FAKE))
    assert any("found 2" in e for e in ck.find_problems(make_key(), f"{FILLER}{FAKE} {FAKE}"))


def test_two_fakes_in_one_sentence():
    key = make_key()
    key["fakes"].append({**key["fakes"][0], "id": 2})
    key["fakes"][0]["fake"] = "Armstrong landed in 1968"
    key["fakes"][1]["fake"] = "he was born in Paris"
    text = FILLER + "Armstrong landed in 1968 and he was born in Paris."
    assert any("shares a sentence" in e for e in ck.find_problems(key, text))


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-q", *sys.argv[1:]]))

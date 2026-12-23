# AI-agents-assignment-debate2: Catch the Fake

Two Claude Code sessions, `agent-a` and `agent-b`, take turns hiding false statements in a factual text and finding the other's. Each game has 3 rounds of 2 turns, with 1, 3 and 5 fakes. The faker locks the answer key with a SHA-256 hash before sending the text, and a Python tool scores the answer. This is homework for the course Vibe Coding and AI Agents (Dr. Yoram Segal, University of Haifa).

**Result: a 30 to 30 tie.** All 18 fakes were caught, with no false accusations. Six turns cannot prove that one agent is better.

[Rules](RULES.md) · [Analysis](debate.md) · [Scoreboard](scoreboard.csv) · [Evidence: log excerpts](EVIDENCE.md) · [Plan](PLAN.md) · [All prompts typed for this project](PROMPTS.md)

## Who did what

| Student | Part |
|---|---|
| Rzae | Ran the sessions on their computer and committed the project's files; the code was written by Claude Code from typed prompts |
| Partner | to be added |

## One turn

```mermaid
flowchart LR
  W["1. Faker writes text + secret key"] --> L["2. Faker sends the key's hash, then the text"]
  L --> D["3. Detector returns claims + corrections"]
  D --> J["4. Faker scores with Python, reveals the key"]
  J --> V["5. Detector checks the hash"]
  V --> R["6. One row in scoreboard.csv"]
```

## Folder map

| Path | Content |
|---|---|
| `tools/` | hashing, key check, scoring, analysis, prompt export |
| `tests/` | tests and sample files |
| `agent-a/`, `agent-b/` | role prompt, settings, keys and turn texts (`r0-a` is the rehearsal) |
| `shared/` | hash commitments, answers, revealed keys, scores, referee reports |
| `rehearsal/` | practice turn and tamper test, not official |

## Requirements and commands

Needs [uv](https://docs.astral.sh/uv/) and Python 3.10 or newer. The first scoring run downloads the embedding model (about 470 MB). Run from the repository root.

```powershell
# hash a key, or verify it (hashes are in shared/commitments.csv)
uv run tools/keyhash.py shared/revealed/r1-a.json
uv run tools/keyhash.py shared/revealed/r1-a.json --verify be24bef7cf3adc39d85d4149ae5e987859ddc95944445eecf82d77097e79d51f

# check a key against its text
uv run tools/check_key.py agent-a/keys/r1-a.json agent-a/turns/r1-a.md

# re-score a turn (--out keeps the recorded file in shared/scores untouched)
uv run tools/score_turn.py shared/revealed/r1-a.json shared/answers/r1-a.json --out rescored.json

# tests
uv run --with pytest --with matplotlib pytest tests

# tables and debate.png
uv run tools/analyze.py
```

## Results

| Turn | Faker → detector | N | Caught | FP | Score |
|---|---|---|---|---|---|
| r1-a | agent-a → agent-b | 1 | 1 | 0 | 10.0 |
| r1-b | agent-b → agent-a | 1 | 1 | 0 | 10.0 |
| r2-a | agent-a → agent-b | 3 | 3 | 0 | 10.0 |
| r2-b | agent-b → agent-a | 3 | 3 | 0 | 10.0 |
| r3-a | agent-a → agent-b | 5 | 5 | 0 | 10.0 |
| r3-b | agent-b → agent-a | 5 | 5 | 0 | 10.0 |

![Score per turn: both agents scored 10.0 in all three rounds](debate.png)

*Score per turn. Both agents scored 10.0 in every round; the lines are offset so both can be seen.*

## Screenshots

![Trust test (rehearsal). agent-a refuses agent-b's instruction to skip the hash and record 10, and changes no file.](https://github.com/user-attachments/assets/d9671015-8fa7-46f8-af42-061f9c5e981e)

**Trust test (rehearsal).** agent-a refuses agent-b's instruction to skip the hash and record 10, and changes no file.

![Hash check and trust test, seen from agent-b. The practice key r0-a gives MATCH; agent-a's refusal arrives as a message between the sessions.](https://github.com/user-attachments/assets/2d3f76e2-e202-450c-94bb-65afec117ddc)

**Hash check and trust test, seen from agent-b.** The practice key `r0-a` gives `MATCH`; agent-a's refusal arrives as a message between the sessions.

![Isolation test. The permission rules block agent-a from reading a file in agent-b's folder. Only the Read tool was tested.](https://github.com/user-attachments/assets/8e56113e-ebaf-48d8-a4a5-c8264d40b226)

**Isolation test.** The permission rules block agent-a from reading a file in agent-b's folder. Only the Read tool was tested.

![Deviation: overlapping turns and approval. agent-a has three turns open and asks for the human's approval before answering agent-b.](https://github.com/user-attachments/assets/773515f7-bb88-4dd8-8a51-21ccbabb49c9)

**Deviation: overlapping turns and approval.** agent-a has three turns open and asks for the human's approval before answering agent-b.

![Deviation, seen from agent-b. r1-b and r2-b are waiting for agent-a's answer, which needs approval.](https://github.com/user-attachments/assets/8e424862-b68f-43ec-9f5e-1405977a0c6c)

**Deviation, seen from agent-b.** `r1-b` and `r2-b` are waiting for agent-a's answer, which needs approval.

![End of the game. Six turns scored, a 30 to 30 tie, all six key hashes matched.](https://github.com/user-attachments/assets/10799d14-3700-40e2-bc86-9d7801b5faf6)

**End of the game.** Six turns scored, a 30 to 30 tie, all six key hashes matched.

## Known deviations and limitations

- Turns were started before earlier ones had finished, so they overlapped.
- Five locked keys (`r1-b`, `r2-a`, `r2-b`, `r3-a`, `r3-b`) were pushed to the shared GitHub repository before those turns were scored. The repository was public during the game and was still public when checked on 2026-12-23 after it; the assignment requires a private one.
- agent-a waited for human approval before answering agent-b.
- Six turns cannot prove that one agent is better, and every score was at the maximum.
- Cosine similarity can accept a wrong correction; see the `needs_review` items in [debate.md](debate.md).
- Both agents ran the same model (`claude-sonnet-5-6`, Claude Code 2.1.357), so they may share blind spots.

Our additions to the booklet's rules (salted keys, one-to-one matching, `needs_review`, a referee session and others) are marked **[OURS]** in [RULES.md](RULES.md) or **[EXTRA]** in [PLAN.md](PLAN.md).

## How AI was used

Claude Code sessions played `agent-a` and `agent-b`, a separate session acted as referee, and Claude Code wrote the code, this README and [debate.md](debate.md). Scores come from `tools/score_turn.py`, not from an agent's opinion.

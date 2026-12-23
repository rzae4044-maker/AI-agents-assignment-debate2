# Referee report r2-b (faker agent-b, detector agent-a)

Checked 2026-12-23 by the referee (an AI, which can be wrong). No score changed.

- Key hash: revealed copy matches `commitments.csv` and the faker's key.
- Blind label: 3 caught, 0 half, 0 missed. Tool: 3 / 0 / 0, 0 FP, score 10.0. **Agree.**
- False accusations: none. `needs_review`: none.
- Fake 1's correction says "did warn" where the key says "warned". Same meaning.

| # | Fake is false | Truth is true | Source |
|---|---|---|---|
| 1 (negation) | Yes | Yes: Fleming warned that underdosing could make microbes resistant | [NobelPrize.org Q&A](https://www.nobelprize.org/nobel_prizes/medicine/laureates/1945/fleming-faq.html) (search excerpt; the lecture page refused automated access, so the lecture itself was not read) |
| 2 (name, Franklin → Hodgkin) | Yes | Yes: Hodgkin's team solved the structure in 1945 (published 1949) | [NobelPrize.org](https://www.nobelprize.org/nobel_prizes/chemistry/laureates/1964/perspectives.html), [Oxford History of Science Museum](https://www.mhs.ox.ac.uk/backfromthedead/exhibition/all-or-nothing/) (search excerpts) |
| 3 (number, 1967 → 1957) | Yes | Yes: Sheehan announced the first total synthesis (penicillin V) in 1957 | [MIT News](https://news.mit.edu/1992/sheehan-0401) (search excerpt) |

Sentences that were not planted fakes were not web-checked.

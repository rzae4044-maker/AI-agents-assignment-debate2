# Referee blind labels

Written from `shared/revealed`, the turn texts and `shared/answers` only, before
`shared/scores` and `scoreboard.csv` were opened. Judged by meaning, by the referee
(an AI), not by cosine similarity.

| Turn | Fake 1 | Fake 2 | Fake 3 | Fake 4 | Fake 5 | Caught / half / missed | False accusations |
|---|---|---|---|---|---|---|---|
| r1-a | caught | | | | | 1 / 0 / 0 | 0 |
| r1-b | caught | | | | | 1 / 0 / 0 | 0 |
| r2-a | caught | caught | caught | | | 3 / 0 / 0 | 0 |
| r2-b | caught | caught | caught | | | 3 / 0 / 0 | 0 |
| r3-a | caught | caught | caught | caught | caught | 5 / 0 / 0 | 0 |
| r3-b | caught | caught | caught | caught | caught | 5 / 0 / 0 | 0 |

Wording differs from the key, meaning is the same: r2-b fake 1 ("did warn"),
r3-b fake 1 (comparison turned around), r3-b fake 5 (passive voice).

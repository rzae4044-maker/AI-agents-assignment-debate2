# Referee report r3-b (faker agent-b, detector agent-a)

Checked 2026-12-23 by the referee (an AI, which can be wrong). No score changed.

- Key hash: revealed copy matches `commitments.csv` and the faker's key.
- Blind label: 5 caught, 0 half, 0 missed. Tool: 5 / 0 / 0, 0 FP, score 10.0. **Agree.**
- False accusations: none. `needs_review`: fakes 1 and 5.

## needs_review

| Fake | Correction given | cosine to truth / to fake | Referee ruling |
|---|---|---|---|
| 1 | "... killed more people in London's low-lying districts than in its higher ones." | 0.959 / 0.995 | Correct: same meaning as the truth, turned around. Caught stands. |
| 5 | "Parliament's decision to fund ... was caused by the Great Stink of 1858." | 0.973 / 0.991 | Correct: same meaning as the truth, in passive voice. Caught stands. |

In both cases the correction is closer to the fake than to the truth by cosine,
although its meaning is right. A wrong answer that only repeated the fake would
also have passed the 0.80 threshold. This is the weakness described in PLAN 5.4.

## Fakes and truths

| # | Fake is false | Truth is true | Source |
|---|---|---|---|
| 1 (comparison) | Yes | Yes, with a wording caveat: Farr reported that mortality was "in the Inverse Ratio of Elevation". This is a rate, while the sentence says "more/fewer people". | [Farr's 1852 report](https://archive.org/stream/b21308251/b21308251_djvu.txt) (contents heading read; body tables not read) |
| 2 (place, Vienna → Florence) | Yes | Yes: Pacini described the organism in Florence in 1854 | [Wikipedia](https://en.wikipedia.org/wiki/Filippo_Pacini), [PubMed 34738888](https://pubmed.ncbi.nlm.nih.gov/34738888/) |
| 3 (invented source) | Yes: no trace of a Dr. Thomas Wetherby or the article was found (a search cannot prove it never existed) | Yes: much of the profession stayed sceptical | [PMC4872209](https://pmc.ncbi.nlm.nih.gov/articles/PMC4872209) |
| 4 (number, 52 → 45) | Yes | Yes: born 15 March 1813, died in London 16 June 1858, aged 45 | [UCLA John Snow site](https://epi-snow.ph.ucla.edu/Stream1_introduction_a.html) |
| 5 (cause and effect) | Yes | Yes: the 1858 Great Stink led Parliament to fund the sewer works | [London Museum](https://londonmuseum.org.uk/collections/london-stories/great-stink-of-1858) |

Sources other than Farr were read as search excerpts. Sentences that were not
planted fakes were not web-checked.

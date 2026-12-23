# Referee report r3-a (faker agent-a, detector agent-b)

Checked 2026-12-23 by the referee (an AI, which can be wrong). No score changed.

- Key hash: revealed copy matches `commitments.csv` and the faker's key.
- Blind label: 5 caught, 0 half, 0 missed. Tool: 5 / 0 / 0, 0 FP, score 10.0. **Agree.**
- False accusations: none. `needs_review`: none.

"Snow" below is John Snow, *On the Mode of Communication of Cholera* (1855),
[full text](https://gutenberg.org/cache/epub/72894/pg72894.txt), passages read directly.

| # | Fake is false | Truth is true | Source |
|---|---|---|---|
| 1 (number, 900 → 500) | Yes | Yes: "upwards of five hundred fatal attacks of cholera in ten days" within 250 yards | Snow |
| 2 (comparison) | Yes | Yes: only ten deaths were in houses decidedly nearer another pump | Snow |
| 3 (place, Islington → Hampstead) | Yes, see note A | Yes: the widow lived at West End, Hampstead, and had the water carted to her | Snow |
| 4 (invented source) | Yes, see note B | Yes: Whitehead doubted Snow at first, then helped to support the theory | [UCLA John Snow site](https://epi-snow.ph.ucla.edu/Stream2_BSPoutbreak_e.html) |
| 5 (cause and effect) | Yes | **Partly uncertain**, see note C | [UCLA John Snow site](https://epi-snow.ph.ucla.edu/Stream2_BSPoutbreak_e.html), [Wikipedia](https://en.wikipedia.org/wiki/1854_Broad_Street_cholera_outbreak) |

**Note A.** The widow's niece drank the same water and died in Islington. The fake
is still false, because it places the widow there.

**Note B.** No trace of "Edmund Harcourt" or *The Soho Fever* was found. A search
cannot prove that a book never existed.

**Note C.** The key's truth is simpler than the history. The parish Cholera
Inquiry Committee concluded that the outbreak was "in some manner attributable"
to the impure well water (summary of the UCLA page, not read verbatim). The
finding that the cesspool was percolating into the well came from a surveyor's
examination in 1855. The General Board of Health's inquiry rejected Snow's
explanation. The direction of cause and effect in the truth is right, so the
score is not affected. A tighter truth: "Later examination showed that the
cesspool beside the well had been leaking into the drinking water."

Sentences that were not planted fakes were not systematically checked.

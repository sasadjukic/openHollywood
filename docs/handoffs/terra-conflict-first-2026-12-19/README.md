# Experiment G · Choosing the conflict before seeing endings

19 December 2026 · [Side-by-side results and Terra’s reasons](reader.html) · [Frozen protocol](protocol.json) · [Comparison data](comparison.json) · [Call records](records.json) · [Verification](verification.json)

**The separate method chose the same conflict in both orders for all four stories. It repeated three exact combinations.** The whole-menu method repeated three conflicts and two exact combinations. The only difference in producer shortlist matches came from *At Your Service*. The film still prevailed in *The Friday Shift*.

## Results

Every code refers to the [Experiment F menus](../terra-autonomous-ideas-2026-12-18/menus/reader.html). Each cell with two codes gives the original reading first and the reversed reading second. Bold codes were on the producer’s original shortlist.

| Story | Earlier F choice | Whole menu | Conflict first |
| --- | --- | --- | --- |
| [His Father’s Coat](reader.html#coat) | 4C | 4B / **4A** | 3A / **3B** |
| [At Your Service](reader.html#service) | **2A** | 2B / 5B | **2A** / **2A** |
| [The Friday Shift](reader.html#friday) | 1C | 1C / 1C | 1C / 1C |
| [The Fitting](reader.html#fitting) | **1C** | **2B** / **2B** | **1C** / **1C** |

| Comparison | Whole menu | Conflict first |
| --- | ---: | ---: |
| Same conflict across orders | 3 of 4 | 4 of 4 |
| Same exact combination across orders | 2 of 4 | 3 of 4 |
| Same ending when the conflict stayed the same | 2 of 3 | 3 of 4 |
| Exact match with producer shortlist | 3 of 8 | 5 of 8 |
| Conflict represented on producer shortlist | 6 of 8 | 6 of 8 |
| Exact repeat of earlier F choice | 2 of 8 | 6 of 8 |

Each method drew on the same four stories twice. The eight readings per method are not eight independent premises. Each method matched the producer once on the Western, zero times on the family drama and twice on the horror. The farce accounts for both additional matches. The producer had kept at least one ending from every conflict in three of the menus. On those three stories any conflict choice would register a conflict match.

### What changed when we reversed the menu?

**The whole-menu selector also changed its mind when nothing in the request changed.** In the four original-order controls the provider request fingerprints matched F exactly. Only *The Friday Shift* repeated its prior combination. The Western went from 4C to 4B, the farce from 2A to 2B and the horror from 1C to 2B. Fresh sampling can produce a different choice. A change between directions alone cannot establish that position caused it. The reversal also leaves the middle conflict and middle ending in their original positions.

### Did the selected endings follow through on the decisions?

These are editorial interpretations of Terra’s returned decisions and reasons. The reader preserves the exact texts. Each method had one selection per order.

**His Father’s Coat.** With all the endings in view the model chose the pursuit. In the original order, the son refuses to let the prisoner drown. In reverse, the mother arrives after her son has killed him. The same broad conflict changes who decides the outcome. Choosing a conflict first produced the question of whether the widow could trust her husband’s killer against the rancher’s gunmen. In 3A she answers by fighting beside him. In 3B the son saves her, and the man surrenders. The second answer leaves the widow’s trust less tested. Conflict 3 occupies the middle position in both directions. The first choice is stable while responsibility for the final action moves.

**At Your Service.** Whole-menu choices 2B and 5B look different by code, yet both promote an animal to hotel manager. The conflict-first readings ask whether the former manager will challenge the lobster’s authority and risk breaking the promise. Both recover 2A. She serves the contract with butter and the rival eats it. That gives the person who made the original promise a way to protect the hotel through a comic act. The producer had already kept 2A and preferred the plan developed from it in F. The model attributes the promise to the guest in its decision wording even though the manager made it.

**The Friday Shift.** All four new outcomes and the previous full-menu selection were 1C. In the two conflict-only calls, the film was first in one direction and last in the other. Terra still chose it before it saw any ending. Both statements of the decision centered on destruction versus screening. In the chosen ending, the boy deletes the film and the daughter replaces it with her own account. That settles who controls the footage. The developed F plan had introduced another wound, the sister who could not remember being told. Replacing the film does little to settle that relationship.

The producer’s preferred conflict 5 concerns telling a grieving mother about a possible half-brother. Neither the absence of the endings nor reversing the order brought that conflict forward. We did not ask Terra to compare the two conflicts directly or explain why it passed over number 5. The evidence weakens the idea that seeing a tidy ending was necessary to attract Terra to the film. It leaves open whether the model prefers the concrete dispute over a film, its subject matter, or another feature of the wording.

**The Fitting.** Both whole-menu readings chose 2B, the house that pursues the escaping pair through the wallpaper. The separate readings both chose 1C, the dressmaker trapped outside the altered life. The initial decision belongs to the dressmaker, yet the selected ending gives the bride the action. One reason assumes the dressmaker helps her victim. The saved ending does not say how. The [original developed version](../terra-autonomous-ideas-2026-12-18/reader.html#fitting-4) makes the dressmaker refuse the final seam and the bride finish it. That sequence puts both decisions on the page. The producer shortlisted both ideas. This is the clearest case of a stable difference between methods, with no shortlisting advantage either way.

## Method and cost

We reused the four prompts, 20 conflicts and 60 endings from [Experiment F](../terra-autonomous-ideas-2026-12-18/README.md). There were no new story ideas, plans or editorial suggestions in the requests. A fresh whole-menu call saw the complete list in each order and returned one code and a reason. A separate call saw just the prompt and five conflicts. It chose one and identified a consequential decision. After all eight conflict choices and all eight controls were saved, a fresh call for each choice received the prompt, selected conflict, Terra’s verbatim decision and only that conflict’s three endings. The decision was passed forward, so the comparison tests both delayed exposure and explicitly stating a decision.

The reversed variant reversed the five conflicts and the three endings inside each one. Numbers and letters were assigned by presentation position. The audit mapped all 120 presented combinations back to the original codes. The selector did not see story titles, earlier choices, producer preferences, developed plans or the other method’s responses.

| Work | Calls | Input tokens | Output tokens | Estimated cost |
| --- | ---: | ---: | ---: | ---: |
| Whole menu | 8 | 6,696 | 420 | $0.01047000 |
| Conflict only | 8 | 2,876 | 409 | $0.00564000 |
| Ending after conflict | 8 | 2,425 | 393 | $0.00499625 |
| Total | 24 | 11,997 | 1,222 | $0.02110625 |

The two-step method cost $0.01063625 for eight choices, about 1.6% more than the whole-menu method for these saved inputs. These are selection costs only. The existing menus required no new generation. Terra used `gpt-6.1-terra`, temperature 0.65, reasoning off, default service tier and no provider seed. The cap was $0.28. All 24 generations returned valid results and receipts, with zero cached or reasoning tokens, retries or missing receipts. Costs use the project’s frozen rates.

The offline rehearsal checked every possible handoff, both order mappings and all four exact replays. The audit reconstructed the live requests from their parent artifacts and checked response identifiers, schema validity, choice mapping, usage and cost. The reader was checked at 1,440, 1,000 and 390 pixels against all 16 combinations, eight decision statements and 16 reasons, plus the prior F choices and print visibility.

## Next decision

A repeatable choice can still be the less promising story. The cleanest next comparison is to develop the two stable *Fitting* choices, 2B and 1C, with the same direct planner in fresh contexts. Use one new sample per idea, the original prompt and verbatim conflict and ending only. Keep the decision text and selector reasons out of development. Blind the pair for human feel and potential. Familiarity with the earlier 1C plan remains a limitation.

For *The Friday Shift*, a separate diagnostic could compare 1C and a producer-shortlisted version of conflict 5. That would be a human-directed comparison of potential. It could not count as Terra finding conflict 5 autonomously. No follow-up generations, changes to production or automatic approval are part of G.

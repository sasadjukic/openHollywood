# Experiment D · Where did the choices narrow?

18 December 2026 · [Revealed side-by-side reader](comparison.html) · [Unchanged blind reader](reader.html) · [Method](README.md)

**Terra could propose the kind of stories the producer wanted.** The producer shortlisted 34 endings under 17 of 20 conflicts. The earlier studies repeatedly developed a single explanation of the premise before considering alternatives. That is the first place to investigate. This study did not carry any idea through to a Blueprint.

## What Terra would develop

| Story | Producer’s shortlist | Terra | Overlap |
| --- | --- | --- | --- |
| [Paid in Advance](comparison.html#paid) | 1B, 2B, 3A, 3C, 4A, 4B, 4C, 5A, 5C | 1A | Same conflict, different ending |
| [At the Gate](comparison.html#gate) | 1A, 1B, 1C, 2B, 2C, 4C | 3C | No selection from conflict 3 |
| [The Vanishing Mayor](comparison.html#mayor) | 2A, 2B, 2C, 3B, 3C, 4A, 4B, 5C | 2A | Shortlisted |
| [Before Dusk](comparison.html#dusk) | 1A, 1C, 2A, 2B, 2C, 3A, 3B, 3C, 4B, 4C, 5C | 3B | Shortlisted |

The producer could keep several ideas. Terra had to pick one. An exact match means the producer would consider the combination. It gives no ranking. Endings are specific to their conflict, so a shared letter across different conflicts has no meaning.

- **Paid in Advance.** Terra liked the empty coffin, the wife confronting her violent brother and the approaching dust storm. The producer kept 1B, where the concealed wound leads the undertaker to shoot first, and every version of the hired killer conflict. In 4C the undertaker can exploit the very service the killer bought.
- **At the Gate.** Terra preferred the stranger burning the ledger to protect his father and the wife testifying from memory. The producer singled out conflicts 1 and 2. In 1A a corrupt sheriff makes the stranger’s sacrifice necessary. In 2B the wife anticipates betrayal and plants the badge. The producer also kept 4C, where the sheriff recognizes a forgery and rescues her. A rule against official intervention would discard a wanted option.
- **The Vanishing Mayor.** Terra and the producer both saw potential in the mayor holding a council meeting inside a top hat. The farce has a way to keep escalating because each attempt to retrieve her makes more people disappear. The producer felt some jokes matched the offline rehearsal. The old joint award still appears in 4C, outside the shortlist.
- **Before Dusk.** Terra chose the keeper finding his own preserved body and the light going out. The producer kept that and singled out 4C and 5C. The daughter in 4C willingly follows the bell her father fears. She comes back with her missing mother’s photograph and the tide reveals a road to the drowned village. What she knew before she left remains open. In 5C, the keeper’s hospitality costs him his place in the world. Each idea can change what the opening picture means.

**Selection remains an open question.** Terra picked a shortlisted conflict in three stories and an exact combination in two. Both exact hits came where all three endings had been shortlisted. Given the shortlist sizes, a uniform draw per story would average 3.4 conflict matches and 2.27 exact matches across four stories. This is a scale reference only. There was one selection per menu, no reranking and no test of stability.

**An unexpected pattern, found after the reveal.** The first conflict in generation order accounted for 11 shortlisted endings out of 12. It appeared as 4, 2, 2 and 2 respectively in the reader. The totals by generation position were 11, 7, 5, 6 and 5, each out of 12. It is possible that asking for a range changes even the first proposal. Three menus put that proposal second on screen, the endings share a conflict, and a first idea in a list can differ from an idea requested on its own. Test this on fresh prompts before considering any selection rule.

## Where the earlier stories took shape

### The default Blueprint path

The [planning graph](../../../engine/open_hollywood_engine/workflows/blueprint_graph.py#L225-L236) sends the brief to the premise architect before the character and world specialists. The [premise contract](../../../engine/open_hollywood_engine/artifacts/schemas.py#L194-L205) requires a central conflict, arc and proposed ending. The [specialist instructions](../../../apps/api/open_hollywood_api/services/blueprint_model_executor.py#L210-L245) ask for a “complete arc, deliberate ending” and later say “Reach the declared ending.”

On the initial pass, the [assembly code](../../../apps/api/open_hollywood_api/services/blueprint_model_executor.py#L1266-L1276) copies those choices into the Blueprint. [Validation](../../../apps/api/open_hollywood_api/services/blueprint_model_executor.py#L1399-L1416) rejects a different conflict, arc or ending. This protects continuity. It also makes an invention from the first planning pass as difficult to revisit as a fact the producer supplied. The evaluator sees the assembled story with no competing premise to compare.

### The alternate path for Paid in Advance

The [encounter pilot](../../../scripts/alternate_blueprint_pilot.py#L71-L89) already deferred the ending. Its architect received “Develop one action and reply. If generic, try another within this call.” Only one history, action, reply and unresolved choice could go forward. We can inspect the sole returned encounter. We cannot tell how many ideas Terra considered privately.

I checked the saved creative briefs and first encounters from both [maturity pairs](../terra-maturity-2026-12-13/results.md). All four briefs left the stranger’s motive open. None required a trial, false testimony or confession. **All four encounters introduced testimony or a conviction before the character and world roles ran.**

| Reading | What the first encounter had already decided |
| --- | --- |
| [First Standard](../terra-maturity-2026-12-13/pair-2/Blueprint-One.md) | A false statement condemned Mara’s father. Her demand for a signed confession and threat to involve the judge are already present. |
| [First Mature](../terra-maturity-2026-12-13/pair-2/Blueprint-Two.md) | Eli’s testimony sent the stranger’s brother to the gallows. The open choice includes whether to bring proof of guilt. |
| [Repeat Standard](../terra-maturity-2026-12-13/pair-5/Blueprint-One.md) | Eli testified against Rusk. The missing payroll gives Rusk a personal reason to delay revenge. |
| [Repeat Mature](../terra-maturity-2026-12-13/pair-5/Blueprint-Two.md) | Daniel has already admitted lying at a robbery trial and wants help reaching the sheriff. |

Rusk is the useful exception within that pattern. Once he has the money he still wants revenge. Ada’s intervention decides the outcome. Eli’s later admission does different work. The timing and purpose of an admission matter more than its presence.

### The three other premises

The [earlier compact plan exercise](../terra-fresh-motives-2026-12-16/protocol.json) also started with the original writing prompts. It asked for three motivations and five scenes including the ending in about 350 words. The [first responses](../terra-fresh-motives-2026-12-16/records.json) already contained the bank draft, shared Golden Rabbit and confession delivered to a captain. Later development improved the middle. By the [independent endings](../terra-independent-endings-2026-12-17/records.json) and [fifth question](../terra-fifth-question-2026-12-17/records.json) tests, only the final fields were open.

| Story | What those ending calls inherited | What all four new Terra continuations across A and C retained |
| --- | --- | --- |
| At the Gate | Scene 4 has Mara offer to go to the sheriff with Ruth. Only scene 5 is open. | Mara signs the bank draft. |
| The Vanishing Mayor | Both rivals want the trophy. Dot has asked Mel to help, and the mayor is already in the tea room guarding the prize. | The mayor awards both magicians the Golden Rabbit. |
| Before Dusk | The keeper wants to escape punishment, Mara wants proof, Agnes wants to make amends. The call resumes at the turn of scene 4. | The old wreck and the surviving evidence remain central to the resolution. |

The shared portions still allowed other endings, as the [offline exercise](../offline-endings-2026-12-16/producer-review.md) showed. The instructions narrowed the choices available. They did not uniquely determine the result. See also the [earlier comparison across planning stages](../terra-plan-development-2026-12-16/endings.md).

## What this isolates

The three earlier compact plans and the new menus used the same recorded model ID, reasoning off and temperature 0.65. Total output for those three first plans was 2,157 tokens against 2,473 for the three menus. The writing tasks used those tokens very differently. The earlier Western maturity runs used the same model ID with temperature omitted. The receipts cannot establish identical underlying weights.

Experiment D changed the number of requested alternatives, the amount of detail per idea, the output format and the point in development. Each menu came from **one** call. Splitting the earlier ending requests into separate calls still yielded very similar continuations on these premises. This comparison cannot isolate a training cause, prove that five is the ideal number, or show how many sketches would make good complete plans. Even here all five horror conflicts interpret “picture” as a photograph.

## Recommended next check · development only

Start with *Before Dusk* 4C and *The Vanishing Mayor* 2A. One is a producer highlight Terra passed over, the other a shared choice. Use the exact stored prompt, conflict and ending. Withhold the reviews, other candidates and reasons for choosing them.

1. Give both arms the same seed as a **provisional** idea. One develops a compact five-scene plan directly. The other develops the encounter, characters and world before integrating five scenes. Keep story constraints, final fields, model settings and total budget comparable. Save each intermediate response.
2. In a blind comparison, look for what makes the daughter act, what her father does in response and what her return changes. For the farce, check whether attempts to fix one disappearance cause the next and earn the reveal. Keep these evaluation questions out of generation.
3. Locate the first point where the deciding action or its consequence is displaced. Keeping the last image alone is insufficient. A stronger replacement can succeed. If both versions work, turn to how the model selects among promising conflicts. If both fail, check whether the short sketch concealed an unresolved motive.

This is a proposed diagnostic using known examples. It cannot estimate the benefit of autonomous selection on fresh premises. Test that separately before changing normal planning. No production approval, drafting or further calls.

## Record

The [selection record](records.json) and [pre-reading observations](observations.md) matched their [recorded fingerprints](verification.json) and [observation digest](observation-fingerprint.json). All six original reading files and all 60 label assignments were verified. The [comparison data](comparison.json) use the choices pasted by the producer. The [revealed reader](comparison.html) shows all 60 texts, both sets of marks and Terra’s complete reasons in the original display order. The eight original calls cost an estimated $0.02327125 of the $0.18 cap. The review used saved artifacts only.

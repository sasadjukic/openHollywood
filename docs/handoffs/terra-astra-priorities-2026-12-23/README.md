# Experiment AD · Which problem deserves attention first?

23 December 2026 · [Open the blind reader](reader.html) · [Reading copies](plans.json) · [Run verification](verification.json)

**Both review runs are complete. The independent first reading is pending.** The model replies, expected distinctions, reviewer assignments and preliminary evidence assessment are held separately for the reveal.

| Story | Genre |
| --- | --- |
| [The Blue Corner](reader.html#corner) | Family drama |
| [The Spare Pair](reader.html#boots) | Farce |
| [A Mare Called Sunday](reader.html#harness) | Western |
| [Extension Twelve](reader.html#extension) | Suspense |

## First reading

Each story has one five-scene plan. I wrote the four plans offline. Terra and Astra read identical copies. Note your first impressions next to each scene. At the end of a plan, tell us which one issue you would address first and why, or mark **No significant concerns**. You can still make small creative suggestions if the plan works.

**Reading notes** collects the notes across the four stories. Copy or save them before closing or refreshing the tab. The reader works offline and sends nothing automatically.

## What was compared

The [open-ended review from Experiment X](../terra-transition-diagnosis-2026-12-22/README.md) and the [priority review proposed in AC](../offline-priorities-2026-12-23/README.md) each received four plans twice in fresh contexts. The second instruction used AC’s four questions and the additional check on what the later action requires. Its answer directions were adapted to X’s common decision and reading fields. This comparison tests the two complete instructions. It cannot identify the effect of a single sentence.

I randomized order within each of two rounds and used that same schedule for both models. Terra’s 16 calls completed and were sealed before Astra’s 16 began. Every call contained one review instruction, the original writing prompt, the cast and five scenes. There were no producer notes, earlier responses, story variants or predetermined criticisms. All calls used the same strict reply format, 3,072-token input ceiling and 1,152-token output ceiling. The latter includes any reasoning tokens.

I used the configurations from the project’s earlier runs. Terra used reasoning off with temperature 0.65. Astra used low reasoning with temperature omitted. Neither sent a seed. No reply reported any reasoning tokens. That count alone cannot establish that the settings were equivalent. Model, settings and batch position vary together.

## Usage and time

| Configuration | Valid calls | Input | Cached input | Output | Median call | Estimated spend |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Terra · gpt-6.1-terra | 16 | 17,716 | 7,882 | 2,787 | 4.25 s | $0.0266216 |
| Astra · gpt-6.3-astra | 16 | 17,716 | 7,882 | 3,003 | 6.98 s | $0.2216128 |

Total estimated expenditure was **$0.2482344 of $1.44** at the project’s recorded rates. All 32 calls returned receipts. No retries or unreceipted calls occurred. Astra cost about 8.32 times as much on these inputs. The adapter’s elapsed time includes the input-token check and the generation request. These are review costs for the same four plans and do not estimate the cost of drafting a manuscript.

## Interpreting the results

Before reading producer feedback, I reviewed the shuffled responses without model, method, call or round labels. The writing can suggest which instruction produced a reply. I knew the intended distinctions because I authored the material. The preliminary assessment remains separate from the producer’s judgment and can be challenged.

For each model, the additional questions must uncover a consequential issue the open review misses on both readings, preserve plans that warrant restraint and avoid new unsupported material criticism. The model comparison will consider the evidence behind each decision, including defensible alternatives, missed consequences and unnecessary interventions. Repeating a verdict alone earns no credit. The recording of first impressions precedes the reveal.

No production workflow or saved Blueprint was modified. The prior research stays frozen. [Verification](verification.json) records the local hashes for the reveal.

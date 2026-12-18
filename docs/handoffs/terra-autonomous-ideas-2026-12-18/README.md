# Experiment F · Can Terra choose an idea to develop on its own?

18 December 2026 · [Blind side-by-side reader](reader.html) · [All plans in Markdown](reading.md) · [Frozen protocol](protocol.json) · [Verification](verification.json)

**Both readings and the reveal are complete.** [Compare the eight plans and expand their menus](comparison.html) or read the [results and proposed next check](producer-review.md). The menu path won both clear decisions and tied twice. The [plan review](plan-review.md) and [ratings](plan-ratings.json) preceded the [blind menu reading](menus/reader.html). All original reading files remain unchanged.

| Story | Genre | Reading copies |
| --- | --- | --- |
| [His Father's Coat](reader.html#coat) | Western suspense · 1886 | [Text](coat.md) |
| [At Your Service](reader.html#service) | Farce | [Text](service.md) |
| [The Friday Shift](reader.html#friday) | Family drama | [Text](friday.md) |
| [The Fitting](reader.html#fitting) | Gothic horror · 1894 | [Text](fitting.md) |

## First reading

The reader shows only the original prompt and the unedited plans. Use **Turns and outcomes only** to compare how each scene changes the story. In **Reading notes**, rate human feel and development potential independently. Plan One, Plan Two, Tie and Neither are available. Select a rating again to clear it. A blank rating stays undecided. Comments are optional.

Use **Copy all notes** to paste the review into chat or **Save text file** to keep a copy. Nothing is sent automatically. Ratings and comments remain in this tab until it closes or reloads.

## Design

The [proposal after Experiment E](../terra-idea-development-2026-12-18/producer-review.md) addresses an open question from the two handpicked examples. Can Terra find the material for a stronger plan without the producer picking an idea first?

- The direct path received just the writing prompt as story material.
- The other path used [Experiment D’s instructions](../terra-conflict-menus-2026-12-18/protocol.json) to generate five conflicts with three endings each in one response per premise. A fresh selector saw the same prompt and a shuffled menu and chose one combination with a short reason. All four selections were saved before any plans were generated. No human selected, replaced or revised a combination.
- Both planners used the same conditional version of the [direct development instruction from E](../terra-idea-development-2026-12-18/protocol.json). Only the second path received an additional provisional conflict and ending. They were copied verbatim without a code, reason, other options or review. Both paths could develop the story freely within the original prompt. The reader titles stayed out of generation.
- Both produced three named motivations and five scenes with a viewpoint, summary, turn and outcome. The target was about 350 words for motivations and scene prose combined. The final calls had 3,072 input and 2,048 output token limits. Every call started fresh. The final generation order alternated. A separate private shuffle set the display order before generation.
- This is a compact planning exercise using the project adapter. The additional work includes both proposing and selecting alternatives. The test cannot isolate the selector’s contribution or establish how these plans would perform in production.

## Cost and checks

Terra used `gpt-6.1-terra`, temperature 0.65, reasoning off, default service tier and no provider seed. Estimated cost uses the project rates frozen in the protocol.

| Work | Calls | Input tokens | Output tokens | Estimated cost |
| --- | ---: | ---: | ---: | ---: |
| Direct plans | 4 | 1,931 | 2,920 | $0.01701375 |
| Menus | 4 | 1,391 | 3,080 | $0.01713875 |
| Choices | 4 | 3,348 | 210 | $0.00523500 |
| Plans using the selected ideas | 4 | 2,228 | 3,031 | $0.01794000 |
| Total | 16 | 8,898 | 9,241 | $0.05732750 |

The full path with menus cost $0.04031375 across the four prompts. The approved cap was $0.30, with $0.03 per menu and $0.015 per selection or plan. Missing receipts would consume the full reservation. All 16 calls returned valid results and receipts, with zero retries, reasoning tokens or cached tokens.

The offline rehearsal checked 16 requests and all 60 possible combinations. The subsequent audit rebuilt each request, checked every option’s code against the selector’s input and confirmed that each selected plan received precisely its chosen pair. The direct planner never received a menu. The reader was checked against all eight plans and 40 scenes at widths of 1,440, 1,000 and 390 pixels, including navigation, condensed view, ratings, print visibility, text downloads and both simulated clipboard paths.

## Two-stage reveal

The four [shuffled menus](menus/reader.html) match the selector’s input word for word. All six files matched the [menu hashes](menu-hashes.json) covered by the original [verification record](verification.json). Choose any conflict and ending combinations worth developing. Note a promising conflict separately if none of its endings work. An undecided story and no preference remain distinct. Familiarity with the finished plans may influence this second reading.

After both readings the [trial record](records.json) and [editorial observations](observations.md) matched the [verification record](verification.json) and [pre-reading fingerprint](observation-fingerprint.json). The [comparison data](comparison.json) contain the original selections, reasons, plan identities, ratings and producer shortlists. The [results reader](comparison.html) was checked at widths of 1,440, 1,000 and 390 pixels against all 40 scenes, 60 endings, 24 producer choices and four Terra selections. No production changes or new calls.

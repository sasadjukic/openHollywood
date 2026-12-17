# Experiment A · Can separate calls give Terra more variety?

17 December 2026 · [Side-by-side reader](reader.html) · [Individual copies](reading.md) · [Protocol](protocol.json) · [Verification](verification.json)

**Reading complete.** The [producer review and reveal](producer-review.md) records one preference for a new ending in *Unclaimed* and no preference in the other three stories. Each story has its unchanged developed ending and two new Terra endings. The reading order was randomized and balanced across stories before generation.

## What to look for

Which endings make the characters do something meaningfully different, or leave a different feeling behind? Which, if any, would you develop? A preference is optional. A good ending can resemble another one.

| Story | First field to supply |
| --- | --- |
| [At the Gate](gate.md) | Scene 5 summary |
| [The Vanishing Mayor](mayor.md) | Scene 4 outcome |
| [Unclaimed](luggage.md) | Scene 5 summary |
| [Before Dusk](portrait.md) | Scene 4 turn |

## What changed

The [previous protocol](../terra-ending-trios-2026-12-17/protocol.json) asked for two deliberately different endings in one response. Here each request asked for one ending, with no mention of a second attempt. Each response had room for 1,024 output tokens instead of sharing 2,048. The same total output allowance was available per story.

Terra received the same user message for each story as in the paired run, including the original prompt, cast, shared scenes, viewpoints, remaining fields and length target. The four questions were unchanged.

1. What happens if nobody yields?
2. What remains unresolved if everybody already knows the truth?
3. Who must make the final consequential decision?
4. What other ending could emerge from these same characters?

No writing request contained an existing ending, other response, reader feedback, editorial notes, fifth question or example solution. Each call used a fresh client without conversation history. Calls ran sequentially in two rounds of four. Both provider request hashes matched within each story, including the instructions and schema. No calls used reasoning, a seed or stored responses. The model was `gpt-6.1-terra` at temperature 0.65.

The question concerns the effect of sharing an answer context. Dispatch timing was held outside the experiment. Generating separately also removes the instruction to distinguish two endings. This is a practical comparison of two ways to request alternatives. It cannot isolate the effect of seeing the first ending from the effect of explicitly asking for contrast. There is only one pair per method per story, and the originals may be familiar.

## Cost and checks

| Method | Generations | Input tokens | Output tokens | Estimated cost |
| --- | ---: | ---: | ---: | ---: |
| [Earlier paired run](../terra-ending-trios-2026-12-17/verification.json) | 4 | 3,498 | 1,581 | $0.01227750 |
| Separate calls | 8 | 6,468 | 1,617 | $0.01617000 |

The new run used $0.01617 of the $0.08 cap at the recorded rates. All eight calls returned valid responses and usage receipts. There were zero retries, missing receipts, cached tokens or reasoning tokens. Two continuations exceeded the suggested length range. Every response was retained without edits.

The four shared passages and 12 displayed endings matched the source plans and responses in both formats. The local reader passed checks at 1,440, 1,024 and 390 pixels for navigation, column alignment or mobile switching, context, notes and copying with a test clipboard. All 12 endings were available for printing.

## After the reading

The [record and reading files](verification.json) and [editorial notes](observation-fingerprint.json) matched their fingerprints before release. The [assignment key and exact responses](records.json) and [observations written before review](observations.md) are now available. The [comparison](producer-review.md) covers both methods and distinguishes changes in character decisions from differences the producer felt. No production approval or harness change is part of this test.

# Experiment B · Astra endings

17 December 2026 · [Three-column reader](reader.html) · [Individual copies](reading.md) · [Frozen protocol](protocol.json) · [Verification](verification.json)

**Reading complete.** The producer chose *Before Dusk* Three, a new Astra ending, and had no preference for the other stories. [Full review and reveal](producer-review.md) · [Compare the newly generated endings](comparison.html).

## Reading

Read the shared opening and compare the three continuations. Which leave a different impression, or make a character’s choice change what happens? Is there one you would develop? A preference is optional.

| Story | First field to supply |
| --- | --- |
| [At the Gate](gate.md) | Scene 5 summary |
| [The Vanishing Mayor](mayor.md) | Scene 4 outcome |
| [Unclaimed](luggage.md) | Scene 5 summary |
| [Before Dusk](portrait.md) | Scene 4 turn |

## Comparison with Experiment A

We kept the original prompts, cast, scenes through the agreed stopping point, viewpoints, field order, word targets, system instructions and response schemas. The four questions were unchanged.

1. What happens if nobody yields?
2. What remains unresolved if everybody already knows the truth?
3. Who must make the final consequential decision?
4. What other ending could emerge from these same characters?

No request contained a title, another ending, a previous response, editorial feedback, a producer review or an additional question. Each call used a fresh client without conversation state. The two rounds each covered all four stories in order. Calls ran sequentially. Within each story the two outgoing request hashes matched.

The initial proposal assumed that Astra could run with reasoning off. [OpenAI’s Astra model page](https://developers.openai.com/api/docs/models/gpt-6.3-astra) lists low as its lowest fixed effort. The producer approved that change before generation. The project adapter omits temperature at low effort.

| Setting | [Experiment A](../terra-independent-endings-2026-12-17/README.md) | Experiment B |
| --- | --- | --- |
| Model | `gpt-6.1-terra` | `gpt-6.3-astra` |
| Reasoning effort | None | Low |
| Temperature sent | 0.65 | Omitted |
| Output allowance, including reasoning | 1,024 tokens per call | 1,024 tokens per call |
| Seed | Omitted | Omitted |
| Service tier | Default | Default |

For each serialized Astra request, substituting the three Terra settings reproduced the corresponding Experiment A receipt hash. The writing messages and schemas also matched the earlier request files exactly.

These results compare available configurations. Any differences could reflect the model, reasoning effort, sampling settings or ordinary variation. Each configuration supplied just one pair per story. The shared plans came from Terra, the cuts came from an earlier editorial exercise and the producer has seen the originals before. A reader may recognize them. The Experiment B reader does not contain the new endings from Experiment A.

## Cost and verification

| Run | Generations | Input tokens | Output tokens | Reported reasoning tokens | Estimated cost |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Terra](../terra-independent-endings-2026-12-17/verification.json) | 8 | 6,468 | 1,617 | 0 | $0.01617 |
| [Astra](verification.json) | 8 | 6,468 | 1,463 | 0 | $0.12320 |

Astra cost about 7.62 times as much for this run. The approved cap was $0.64 with $0.08 reserved per generation. All eight calls returned valid endings and receipts. There were no retries, missing receipts or cached tokens. Every request specified low effort and every usage receipt reported zero reasoning tokens. That count does not establish that the two configurations were equivalent.

The [protocol](protocol.json) uses the rates from the earlier project catalog. The estimate counts uncached input at the [30-minute cache write rate](https://developers.openai.com/api/docs/models/gpt-6.3-astra) of $10 per million tokens and output at $40 per million. These are estimates from reported usage. No invoice was checked.

All eight continuations met the suggested word ranges and were retained without editing. All four shared plans and 12 ending positions matched their sources in HTML and Markdown. Local browser checks covered navigation, aligned columns, phone tabs, expandable context, notes and copying with a test clipboard at widths of 1,440, 1,024 and 390 pixels. Print layout included all 12 endings.

## After the reading

The [record and reading files](verification.json) and [pre-reading observations](observation-fingerprint.json) matched their fingerprints. The [assignment key and responses](records.json), [observations](observations.md) and [16 comparisons of wording](word-comparison.json) are available for review. No approval, drafting or production changes are part of the study.

# Terra plans and writes three stories

December 1, 2026. Terra completed all 16 scenes across the three projects. All three manuscripts met the 2,500–5,000-word target. [Reading copies](../../data/diagnostics/terra-premise-trio-2026-12-01/results/reader/README.md) · [Blind Perfect Silence pair](../../data/diagnostics/terra-premise-trio-2026-12-01/results/reader/perfect-silence-comparison/README.md)

| Manuscript | Scenes | First-draft words | Final words | Approved Blueprint |
| --- | ---: | ---: | ---: | --- |
| [Perfect Silence](../../data/diagnostics/terra-premise-trio-2026-12-01/results/reader/perfect-silence.md) | 6 | 4,281 | 4,322 | [Blueprint](../../data/diagnostics/terra-premise-trio-2026-12-01/live/perfect-silence/blueprint.json) |
| [Between Floors](../../data/diagnostics/terra-premise-trio-2026-12-01/results/reader/between-floors.md) | 5 | 4,501 | 4,475 | [Blueprint](../../data/diagnostics/terra-premise-trio-2026-12-01/live/between-floors/blueprint.json) |
| [The Piano Buyer](../../data/diagnostics/terra-premise-trio-2026-12-01/results/reader/the-piano-buyer.md) | 5 | 4,438 | 4,483 | [Blueprint](../../data/diagnostics/terra-premise-trio-2026-12-01/live/the-piano-buyer/blueprint.json) |

All six planning roles and four production roles used `gpt-6.1-terra`. Planning used prompt v9 and graph 4. Each project recorded the reader’s advance approval against the exact first Blueprint version at the usual checkpoint. Production used prompt v61 and graph 9. Each story had one scene revised before acceptance. Every reading copy matches the Markdown rendered from the ordered, accepted scene versions. [Version and decision audit](../../data/diagnostics/terra-premise-trio-2026-12-01/results/coordinator/audit.json) · [Approved test plan](../handoffs/terra-premise-trio-2026-12-01.md)

## Reader follow-up on story format

The reader found Terra's prose human-like across the three titles and flagged reader instructions and alternative scenes in every manuscript. The earliest common clue is in the first saved planning request. Each brief architect received the original premise alongside `frozen_benchmark_constraints.category = "interactive"`. All three prompts included that label once. None of the three premises asked the reader to choose what happened. The worker uses the word for the interactive workflow, the test setup copied its constraints, and the Blueprint prompt sent the complete constraints object to the model. The strongest explanation is that Terra interpreted the label as a request for interactive fiction. The archive establishes when branching appeared. Isolating the effect of that one word would require a controlled comparison. [Worker defaults](../../apps/worker/open_hollywood_worker/runtime.py) · [Test setup](../../data/diagnostics/terra-premise-trio-2026-12-01/prepare.py) · [Blueprint prompt construction](../../apps/api/open_hollywood_api/services/blueprint_model_executor.py)

| Story | What appeared in the first creative brief | What reached the accepted scene prose |
| --- | --- | --- |
| Perfect Silence | The reader makes consequential choices and the story has distinct endings. | “Continue with the section matching your earlier spoon choice.” The wording is present in scene four's first draft, accepted as written. [Blueprint](../../data/diagnostics/terra-premise-trio-2026-12-01/live/perfect-silence/blueprint.json) · [Manuscript](../../data/diagnostics/terra-premise-trio-2026-12-01/results/reader/perfect-silence.md) |
| Between Floors | The reader controls one passenger and their choices determine which endings are available. | Scene two's first draft includes “If you choose HELP MARA:” and a separate route for insisting on silence. [Blueprint](../../data/diagnostics/terra-premise-trio-2026-12-01/live/between-floors/blueprint.json) · [Manuscript](../../data/diagnostics/terra-premise-trio-2026-12-01/results/reader/between-floors.md) |
| The Piano Buyer | The daughter’s choices shape disclosure and the piano’s fate. The brief calls for manageable branches and distinct endings. | Scene one's first draft says “Choose what Mara does:” and supplies three paths. [Blueprint](../../data/diagnostics/terra-premise-trio-2026-12-01/live/the-piano-buyer/blueprint.json) · [Manuscript](../../data/diagnostics/terra-premise-trio-2026-12-01/results/reader/the-piano-buyer.md) |

The Blueprint critics on all three titles requested clearer branch logic. The production critics subsequently treated delivery of the planned alternatives as a success criterion. In the spoon scene, the critic explicitly passed the draft for preserving the earlier branches. For all three examples above, the scene writer received branching obligations, generated the quoted wording in the stored `SceneDraft.prose` field, and that exact draft version appears in the ordered acceptance record. The reading copies match the export hashes. The OpenAI adapter skips reasoning items and takes assistant output text, and the Markdown renderer takes the accepted scene prose. The count therefore includes mutually exclusive passages a reader following one path would skip. [Critic and version audit](../../data/diagnostics/terra-premise-trio-2026-12-01/results/coordinator/audit.json) · [OpenAI response handling](../../engine/open_hollywood_engine/models/openai.py) · [Markdown renderer](../../engine/open_hollywood_engine/rendering/text.py)

The archived Gemma planning request for *Perfect Silence* contained the same category. Gemma's original brief interpreted the premise as a satirical character study and introduced no reader choices. This explains why replaying that earlier Blueprint with Terra as writer did not expose the ambiguity. The offline rehearsal for the new trio exercised the workflow with fixtures, and export verification checked fidelity to the accepted drafts. Neither test checked whether the Blueprint had turned the reader into a participant. A corrective test should keep workflow mode out of the model's creative constraints, specify a linear short story, and inspect the first brief for reader-controlled branches before committing to a full production. [September source manifest](../../data/diagnostics/terra-september-replay-2026-11-29/perfect-silence/case.json)

## Stage usage

| Story | Stage | Calls | Input tokens | Output tokens | Estimated USD |
| --- | --- | ---: | ---: | ---: | ---: |
| Perfect Silence | Planning | 6 | 20,634 | 6,878 | $0.06018250 |
| Perfect Silence | Production | 27 | 565,656 | 30,375 | $0.85243500 |
| Between Floors | Planning | 6 | 19,738 | 6,893 | $0.05913750 |
| Between Floors | Production | 23 | 524,234 | 28,599 | $0.79177750 |
| The Piano Buyer | Planning | 6 | 20,105 | 7,663 | $0.06344625 |
| The Piano Buyer | Production | 23 | 506,244 | 27,011 | $0.76135000 |
| **All three** | **Planning** | **18** | **60,477** | **21,434** | **$0.18276625** |
| **All three** | **Production** | **73** | **1,596,134** | **85,985** | **$2.40556250** |

The total usage estimate was **$2.58832875** against the approved **$5.25** ceiling. All 91 generation requests have matching receipts. This is a usage estimate using reported cache hits and the project's conservative cache-write price for remaining input. [Batch closure](../../data/diagnostics/terra-premise-trio-2026-12-01/live/closure.json)

The new *Perfect Silence* and the earlier Terra manuscript share the original comedy premise. The earlier manuscript used Gemma’s approved Blueprint. The two reading copies are anonymously labeled, with the assignment in a separate coordinator file.

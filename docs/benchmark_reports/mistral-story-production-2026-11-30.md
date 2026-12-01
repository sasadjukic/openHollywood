# Mistral Large 4 story production results

Mistral wrote five first-draft scenes across three titles. The production graph accepted the first two scenes of *The Bone Labyrinth*. All three runs ended at the scene critic, and none reached manuscript export. Estimated usage was **$0.2232027 across 18 calls** under the original $1.61 ceiling. [Batch closure](../../data/diagnostics/mistral-story-comparison-2026-11-30/live-native/closure.json)

## Read the writing

| Mistral first drafts | Scenes available | Prose words | Scenes accepted by the graph |
| --- | --- | ---: | ---: |
| [Perfect Silence](../../data/diagnostics/mistral-story-comparison-2026-11-30/results-native/coordinator/perfect-silence-mistral-first-drafts.md) | Scene 1 | 493 | 0 of 5 planned |
| [The Bone Labyrinth](../../data/diagnostics/mistral-story-comparison-2026-11-30/results-native/coordinator/the-bone-labyrinth-mistral-first-drafts.md) | Scenes 1–3 | 1,391 | 2 of 6 planned |
| [The Seamstress](../../data/diagnostics/mistral-story-comparison-2026-11-30/results-native/coordinator/the-seamstress-mistral-first-drafts.md) | Scene 1 | 422 | 0 of 6 planned |

The anonymous reading set pairs each excerpt with Terra’s first drafts for the same scenes and approved Blueprint. It uses identical formatting and varies the reading order across titles. *The Bone Labyrinth* provides two scene transitions from each writer. Each excerpt was checked against the content hashes of the stored scene versions. The model key is separate from the reading copies. [Anonymous Mistral/Terra pairs](../../data/diagnostics/mistral-story-comparison-2026-11-30/results-native/reader/README.md) · [First-impression form](../../data/diagnostics/mistral-story-comparison-2026-11-30/results-native/reader/review.md)

## Why production stopped

The v61 contract limits the scene critic’s written assessment of the assigned turning point to 600 characters. On each title, both its initial review and its retry exceeded that limit. Here are the character counts from the saved review evidence. [Critic instruction and schema](../../apps/api/open_hollywood_api/services/production_critic_obligations.py)

| Story | Blocked at | First review | Retry |
| --- | --- | ---: | ---: |
| Perfect Silence | Scene 1 | 627 | 733 |
| The Bone Labyrinth | Scene 3 | 619 | 616 |
| The Seamstress | Scene 1 | 625 | 680 |

Each response finished normally at the provider. The application rejected the critic’s structured output before it could use the verdict. The writer’s prose remains available for reading, including the drafts whose reviews failed. The six original review attempts, validation errors, draft versions and two accepted-scene records are preserved in the run databases. [Perfect Silence run](../../data/diagnostics/mistral-story-comparison-2026-11-30/live-native/perfect-silence/mistral/production.sqlite) · [The Bone Labyrinth run](../../data/diagnostics/mistral-story-comparison-2026-11-30/live-native/the-bone-labyrinth/mistral/production.sqlite) · [The Seamstress run](../../data/diagnostics/mistral-story-comparison-2026-11-30/live-native/the-seamstress/mistral/production.sqlite)

## Usage and settings

| Story | Metered calls | Input tokens | Output tokens | Estimated uncached usage |
| --- | ---: | ---: | ---: | ---: |
| Perfect Silence, including the original call | 4 | 49,483 | 7,733 | $0.0508774 |
| The Bone Labyrinth | 11 | 116,703 | 24,135 | $0.1323756 |
| The Seamstress | 3 | 39,578 | 5,831 | $0.0399497 |
| **Total** | **18** | **205,764** | **37,699** | **$0.2232027** |

All four production roles used `mistral-large-4:cloud` through Ollama Cloud, on prompt v61 and graph 9. All 18 responses reported the expected remote ID, `mistral-large-4`, and a nonempty thinking field. The original call was metered and stopped before its final answer reached the workflow. After the user approved native reasoning, the other 17 calls kept the rehearsed request settings. The adapter discarded thinking text and delivered only final answers to the application. The output total uses the provider’s full `eval_count`. Ollama did not itemize reasoning tokens or report the effective reasoning level. There are no unresolved reservations. The estimate uses the frozen uncached rates. Actual account billing is unknown. [Preflight and continuation scope](../handoffs/mistral-story-comparison-2026-11-30.md) · [Production and usage audit](../../data/diagnostics/mistral-story-comparison-2026-11-30/results-native/coordinator/production-audit.json)

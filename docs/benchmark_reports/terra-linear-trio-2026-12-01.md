# Terra’s linear short-story rerun

Terra planned and wrote the same comedy, horror, and drama premises on December 1, 2026. Each finished manuscript follows one sequence of events to one ending. All three fell within the 2,500–5,000-word target.

| Reading copy | Scenes | Final words | Planning and production cost |
| --- | ---: | ---: | ---: |
| [Perfect Silence](../../data/diagnostics/terra-linear-trio-2026-12-01/results/reader/perfect-silence.md) | 5 | 3,626 | $0.56803200 |
| [Between Floors](../../data/diagnostics/terra-linear-trio-2026-12-01/results/reader/between-floors.md) | 5 | 3,984 | $0.77712875 |
| [The Piano Buyer](../../data/diagnostics/terra-linear-trio-2026-12-01/results/reader/the-piano-buyer.md) | 5 | 3,894 | $0.69922125 |

## What changed

All six Blueprint specialists received the same story-form instruction in planning prompt v10.

> Plan a linear short story. The characters make the decisions, and the reader follows one sequence of events to one ending.

The worker also stopped putting the workflow label `interactive` into new projects’ creative constraints. The planning executor filters that specific label when resuming older projects. Each rerun began in a fresh project with the original premise, run seed, model, and budgets. Terra used the same production prompt and graph as before. The two planning changes were tested together, so this comparison measures their combined effect. [Planning prompt](../../apps/api/open_hollywood_api/services/blueprint_model_executor.py) · [Worker defaults](../../apps/worker/open_hollywood_worker/runtime.py) · [Rerun manifest](../../data/diagnostics/terra-linear-trio-2026-12-01/prepared/manifest.json)

## Where the reader choices disappeared

In the previous run, all three first creative briefs gave decisions to the reader. In this run, each first Blueprint gave the decisions to its characters. Each Blueprint was checked against its saved version and approved as Terra delivered it. Terra chose the cast, action, and ending. [Previous findings](terra-premise-trio-2026-12-01.md) · [Comedy Blueprint](../../data/diagnostics/terra-linear-trio-2026-12-01/live/perfect-silence/blueprint.json) · [Horror Blueprint](../../data/diagnostics/terra-linear-trio-2026-12-01/live/between-floors/blueprint.json) · [Drama Blueprint](../../data/diagnostics/terra-linear-trio-2026-12-01/live/the-piano-buyer/blueprint.json)

The check covered the prose of all 15 first drafts and both revised scenes. It looked for reader commands, numbered and lettered alternatives, conditional passages that depend on earlier reader choices, and references to the writing process. The search detected the spoon instructions in the earlier comedy and reader-choice passages in the earlier horror and drama. It found zero candidate paragraphs in the new drafts. Reading each scene opening, handoff, and ending also showed a continuous action. Each reading copy matched the Markdown rendered from its five accepted scene versions byte for byte. [Paragraph checks against both batches](../../data/diagnostics/terra-linear-trio-2026-12-01/results/coordinator/narrative-format.json) · [Scene and version audit](../../data/diagnostics/terra-linear-trio-2026-12-01/results/coordinator/audit.json)

One recurring choice survived the format change. None of the premises names a character, yet Mara appeared in all three earlier Blueprints and returned in both the comedy and the horror. The two drama Blueprints both named the father Daniel Ellis and gave the buyer the surname Calder.

## Usage

| Stage | Calls | Input tokens | Output tokens | Estimated cost |
| --- | ---: | ---: | ---: | ---: |
| Planning | 18 | 54,241 | 17,981 | $0.15770625 |
| Production | 66 | 1,259,655 | 66,067 | $1.88667575 |
| **Total** | **84** | **1,313,896** | **84,048** | **$2.04438200** |

The pre-run estimate was **$2.59** and the approved ceiling was **$5.25**. All 84 calls returned usage receipts. The figure uses the project’s configured rates and reported cache hits. [Batch cost record](../../data/diagnostics/terra-linear-trio-2026-12-01/live/closure.json)

The full regression suite passed with 3,117 Python tests and 49 frontend tests. Pytest reported 56 serialization warnings in assessment tests. Ruff, strict mypy, frontend formatting, lint, type checks, and the production build passed.

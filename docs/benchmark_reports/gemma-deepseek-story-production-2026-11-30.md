# Gemma and DeepSeek production results

November 30, 2026. All six approved productions finished on prompt contract v61 and graph 9. The 34 accepted challenger scenes and 17 archived Terra scenes were rendered in acceptance order and checked against the corresponding Markdown exports. The reading set contains nine complete manuscripts. [Anonymous reading set](../../data/diagnostics/ollama-story-comparison-2026-11-30/reader/README.md) · [First-impression form](../../data/diagnostics/ollama-story-comparison-2026-11-30/reader/review.md)

## Production evidence

These tables identify the production models and manuscript lengths. Readers who want a blind comparison can start with the reading set above.

| Story and run database | Final manuscript | Scenes | First-draft words | Final words | Attempts | Validation retries | Prose revisions |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [Perfect Silence · Gemma](../../data/diagnostics/ollama-story-comparison-2026-11-30/live/perfect-silence/gemma/production.sqlite) | [Markdown](../../data/diagnostics/ollama-story-comparison-2026-11-30/live/perfect-silence/gemma/perfect-silence.md) | 5 | 3,899 | 3,899 | 25 | 5 | 0 |
| [Perfect Silence · DeepSeek](../../data/diagnostics/ollama-story-comparison-2026-11-30/live/perfect-silence/deepseek/production.sqlite) | [Markdown](../../data/diagnostics/ollama-story-comparison-2026-11-30/live/perfect-silence/deepseek/perfect-silence.md) | 5 | 10,505 | 10,456 | 23 | 0 | 1 |
| [The Bone Labyrinth · Gemma](../../data/diagnostics/ollama-story-comparison-2026-11-30/live/the-bone-labyrinth/gemma/production.sqlite) | [Markdown](../../data/diagnostics/ollama-story-comparison-2026-11-30/live/the-bone-labyrinth/gemma/the-bone-labyrinth.md) | 6 | 3,744 | 3,744 | 24 | 0 | 0 |
| [The Bone Labyrinth · DeepSeek](../../data/diagnostics/ollama-story-comparison-2026-11-30/live/the-bone-labyrinth/deepseek/production.sqlite) | [Markdown](../../data/diagnostics/ollama-story-comparison-2026-11-30/live/the-bone-labyrinth/deepseek/the-bone-labyrinth.md) | 6 | 9,530 | 9,530 | 25 | 1 | 0 |
| [The Seamstress · Gemma](../../data/diagnostics/ollama-story-comparison-2026-11-30/live/the-seamstress/gemma/production.sqlite) | [Markdown](../../data/diagnostics/ollama-story-comparison-2026-11-30/live/the-seamstress/gemma/the-seamstress.md) | 6 | 4,377 | 4,377 | 24 | 0 | 0 |
| [The Seamstress · DeepSeek](../../data/diagnostics/ollama-story-comparison-2026-11-30/live/the-seamstress/deepseek/production.sqlite) | [Markdown](../../data/diagnostics/ollama-story-comparison-2026-11-30/live/the-seamstress/deepseek/the-seamstress.md) | 6 | 11,572 | 11,986 | 30 | 3 | 1 |

Words count whitespace-separated prose, excluding headings. Gemma’s three manuscripts met the 2,500–5,000-word guidance. DeepSeek’s three exceeded it. All lengths above come from the drafts the graph accepted. The nine validation failures each had measured usage and recovered through the normal retry policy. Each database preserves every persisted first draft and revision, critic and continuity decision, input version and accepted draft. The audit identifies these versions and aggregates usage by role. [Production audit](../../data/diagnostics/ollama-story-comparison-2026-11-30/live/coordinator/production-audit.json)

## Usage and limits

| Story | Model | Input tokens | Output tokens | Peak uncached usage value |
| --- | --- | ---: | ---: | ---: |
| Perfect Silence | Gemma | 354,189 | 23,970 | $0.05917446 |
| Perfect Silence | DeepSeek | 518,765 | 37,646 | $0.20080470 |
| The Bone Labyrinth | Gemma | 291,515 | 20,816 | $0.04913850 |
| The Bone Labyrinth | DeepSeek | 467,043 | 33,316 | $0.18009210 |
| The Seamstress | Gemma | 329,499 | 23,634 | $0.05558346 |
| The Seamstress | DeepSeek | 610,307 | 44,841 | $0.23690130 |
| **Total** | **151 attempts** | **2,571,318** | **184,223** | **$0.78169452** |

The approved ceiling was $1.61. The target workload estimate was $0.80 at peak rates. The highest single-call usage was 60,256 input tokens and 4,763 output tokens, within the 96,000 / 8,000 allowances. All 151 request reservations have corresponding usage receipts. The per-run records reconcile with the workflow database and fit the 40-attempt, 1,000,000-input, 60,000-output and two-hour limits. [Approval and frozen routes](../../data/diagnostics/ollama-story-comparison-2026-11-30/live/approval.json) · [Preflight and rate assumptions](../handoffs/gemma-deepseek-production-preflight-2026-11-30.md)

The requests ran between 10:46 and 10:59 UTC. At the published DeepSeek off-peak rates for that window, the total uncached estimate is $0.47279547. The account’s actual charge and cache discounts are unknown. [Ollama pricing](https://ollama.com/pricing)

Ollama 0.40.19 routed `gemma4:31b-cloud` to `gemma4:31b` and `deepseek-v4.1-flash:cloud` to `deepseek-v4.1-flash`. All replies returned the expected ID, reported `stop`, and had an empty or absent thinking field. Every call requested 104,000 tokens of context with thinking disabled. Ollama’s response does not report the allocated context window.

The blind reading order varied across titles. The reader submitted attribution guesses, then requested the key. [Comparison scorecard](../../data/diagnostics/terra-comparative-story-test-plan-2026-11-30.md)

## Reader observations after the reveal

The reader correctly identified seven of the nine versions, including all three Terra manuscripts. They had read Terra’s stories the previous evening and remembered them. Natural transitions between scenes served as a second recognition cue.

The reader ranked Terra first, DeepSeek second and Gemma third for human-like feel. They expected Terra to require the least editing and Gemma the most. This was a judgment about the editing they would expect to do. No timed editing trial or numerical quality scores were recorded.

DeepSeek’s dialogue in *Perfect Silence* made its authorship particularly recognizable. The reader connected that impression to earlier experience with DeepSeek v3.1 and v3.2. On *The Bone Labyrinth*, the reader swapped DeepSeek and Gemma. They heard habits in DeepSeek’s prose that they associated with Gemma after more than a year reading Gemma 3 and 4, particularly in scene transitions and recurring styles of scene description. They found DeepSeek’s version of this title weak on human-like feel. These are the reader’s observations on this set.

Two passages help locate those impressions. In DeepSeek’s *Perfect Silence*, Arthur says “I’m on a schedule.” Barbara repeats “Oh, a schedule,” delighted, and steps through his door. His attempt to end the visit becomes her way into the room. In DeepSeek’s *The Bone Labyrinth*, scenes two and four both end with “something that had been waiting a very long time” stirring or attending to Elara in the dark ahead. The approved plans give those scenes different exit states, and that phrase appears nowhere in the archived inputs. These examples were selected after the reader shared their impressions. [Perfect Silence](../../data/diagnostics/ollama-story-comparison-2026-11-30/live/perfect-silence/deepseek/perfect-silence.md) · [The Bone Labyrinth](../../data/diagnostics/ollama-story-comparison-2026-11-30/live/the-bone-labyrinth/deepseek/the-bone-labyrinth.md)

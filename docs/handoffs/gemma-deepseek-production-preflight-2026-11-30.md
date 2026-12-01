# Gemma and DeepSeek production preflight

November 30, 2026. **Six runs prepared and rehearsed. Live production awaits approval.** The proposed order is Gemma then DeepSeek on *Perfect Silence*, followed by the same pair on *The Bone Labyrinth* and *The Seamstress*. The existing Terra manuscript supplies the third version of each story. The estimate for all six is **$0.80** at peak uncached rates. The proposed combined usage ceiling at those rates is **$1.608**, rounded up to **$1.61**.

## Ollama routes

The local daemon at `http://127.0.0.1:11434` returned version **0.40.19**. The checks used `GET /api/version`, `GET /api/tags` and `POST /api/show`. The tags and remote hosts below came from the current catalog. The generation response IDs were independently checked in all 48 archived October responses, 24 per model. This preflight sent zero generation requests. [October route evidence](../benchmark_reports/reviewer-gemma-deepseek-v61-results-2026-10-20.md)

| Requested label | Cloud host | Remote model and October response ID | Advertised context | Advertised thinking default |
| --- | --- | --- | ---: | --- |
| `gemma4:31b-cloud` | `https://ollama.com:443` | `gemma4:31b` | 262,144 | Off |
| `deepseek-v4.1-flash:cloud` | `https://ollama.com` | `deepseek-v4.1-flash` | 1,048,576 | High |

Local manifest SHA-256 digests match the October records.

- Gemma — `c382fbfbc73b6fdd08c8549c23caedc6e62eb09933c65a1fb82dbf3398320a4e`
- DeepSeek — `e04da138d31e0c9468e982e1ae9503d06cb7e170caa16a90c17d931c4aa140f8`

The ordinary production request explicitly sends `think: false` for every role. Both routes advertise support for this setting. Each rehearsed request carried `num_ctx=104000` and `num_predict=8000`. The cloud service’s effective context allocation and adherence to these options for a new request remain unmeasured. The first approved dispatch should record the exact returned ID, finish reason, thinking and usage. Ollama Cloud receives the structured contract in the prompt, and Open Hollywood validates returned JSON. Terra used OpenAI’s provider-enforced schema. [Ollama Cloud capabilities](https://docs.ollama.com/cloud)

## Frozen inputs and rehearsals

| Story | Verified artifact versions | Scenes | Characters | Archived run seed | Terra v61 attempts / successes |
| --- | ---: | ---: | ---: | ---: | ---: |
| Perfect Silence | 18 | 5 | 3 | 2080676429 | 26 / 23 |
| The Bone Labyrinth | 20 | 6 | 2 | 856193250 | 27 / 27 |
| The Seamstress | 22 | 6 | 4 | 2024587469 | 27 / 27 |

For each story, the sealed SQLite and JSON file hashes matched the case manifest. All artifact contents, version IDs and canonical content hashes matched across the bundle, September source, isolated seed and completed Terra database. The applied approval decision and event identify the same approved Blueprint. Its ordered plans, cast assignments and version-one Story Bible matched the production handoff. Rendering the completion event’s ordered accepted draft versions reproduced each archived Terra Markdown file byte for byte. [Run IDs, hashes and accepted versions](../../data/diagnostics/ollama-story-comparison-2026-11-30/prepared/verification.json)

Each challenger has its own pending v61 / graph 9 child, model profile and SQLite seed. Each model handles scene writing, criticism, continuity and Story Bible updates. The runs retain the original 2,500–5,000-word story guidance and two revision cycles per scene. The per-call seed is the archived run seed plus 100 times the scene number plus the revision number. The normal temperatures are 0.85 for writing, 0.2 for the initial critic operation and 0.1 for continuity, Bible maintenance and adjudication. Top-p is 0.95. *Perfect Silence* originally staged a 48,000-token input limit for Terra and needed an increase during production. Its challenger seeds start at 96,000.

Only the frozen pre-production lineage was copied into the challenger inputs. Existing manuscripts, reader notes and the comparison scorecard stay outside the model requests. In disposable copies, 136 synthetic specialist calls exercised the ordinary graph, Ollama request serialization, response parser, application validators and export. Each of the six rehearsals produced all expected scenes. A second offline pass reproduced the receipt, including the six first-writer request hashes. The saved seeds each contain zero production invocations. To repeat from the repository root, run `.\.venv\Scripts\python.exe data/diagnostics/ollama-story-comparison-2026-11-30/preflight.py --verify`. [Offline rehearsal](../../data/diagnostics/ollama-story-comparison-2026-11-30/preflight.py)

## Expected usage

The projection assigns each challenger the recorded workload of the same story’s completed v61 Terra run. *Perfect Silence* includes three failed invocation records with zero recorded tokens. The largest reference call used 59,860 input tokens. Actual usage depends on tokenization, prompt representation, generated length, revisions and validation retries.

| Story | Attempts per model | Input per model | Output per model | Gemma estimated credits | DeepSeek estimated credits |
| --- | ---: | ---: | ---: | ---: | ---: |
| Perfect Silence | 26 | 448,820 | 23,752 | $0.0723 | $0.1631 |
| The Bone Labyrinth | 27 | 491,158 | 26,756 | $0.0795 | $0.1795 |
| The Seamstress | 27 | 577,417 | 31,857 | $0.0936 | $0.2115 |
| **Three runs per model** | **80** | **1,517,395** | **82,365** | **$0.2454** | **$0.5541** |

Across six runs this gives **160 attempts, 3,034,790 input tokens and 164,730 output tokens**. *Perfect Silence* alone projects to **$0.24 for the pair**. Per million uncached tokens, Gemma costs $0.14 input and $0.40 output. DeepSeek costs $0.30 input and $1.20 output at peak. If all DeepSeek calls receive off-peak rates, the six-run estimate falls to approximately $0.52 before any cache savings. The account’s remaining credits and any out-of-pocket charge are unknown. Ollama’s balance API requires a credential that was unavailable in the rehearsal process. [Ollama pricing](https://ollama.com/pricing) · [Ollama usage and balances](https://docs.ollama.com/cloud/usage)

## Proposed limits for approval

| Scope | Attempts including retries | Input tokens | Output tokens | Peak uncached usage value |
| --- | ---: | ---: | ---: | ---: |
| One call | 1 | 96,000 | 8,000 | $0.01664 Gemma / $0.03840 DeepSeek |
| One model on one story | 40 | 1,000,000 | 60,000 | $0.164 Gemma / $0.372 DeepSeek |
| One title, both models | 80 | 2,000,000 | 120,000 | $0.536 |
| **All six runs** | **240** | **6,000,000** | **360,000** | **$1.608** |

Run serially, with two hours of active wall time per model and title. The graph checks the remaining allowance before starting the next model call. The proposed dispatch policy counts every transmitted attempt, including failures, and retains enough headroom for the full next call. Stop on route drift, unexpected thinking, missing or excessive usage, an ambiguous transport failure, or exhaustion of a limit. Keep the database and any incomplete manuscript for inspection. A repeated dispatch or increased allowance after such a stop needs a new decision.

The dollar figures value the proposed token limits at the published peak rates. The Ollama gateway records cloud cost as unknown. Live enforcement needs to track actual attempts and token counts and reserve outstanding calls, including any request whose usage is unknown. The provider controls final metering. [Ollama gateway](../../engine/open_hollywood_engine/models/ollama.py)

Approval covers sending the archived story material and the resulting drafts and editorial context for these six productions through the local daemon to Ollama Cloud. After all six finish, the reading set will include the three existing Terra references, uniformly formatted with anonymous labels, varied order and a separate model key. The next model decision follows that comparison. [Original handoff](gemma-deepseek-terra-story-tests-2026-11-30.md)

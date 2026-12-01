# Muse Spark Open story production

Muse completed all three manuscripts on November 30, 2026. All 17 planned scenes reached export. The estimated uncached cost was **$1.75918950** across 72 calls, under the approved $3.00 ceiling. [Batch closure](../../data/diagnostics/muse-spark-story-comparison-2026-11-30/live/closure.json)

## Blind reading

Each title has two complete manuscripts, one by Terra and one by Muse, in the same format. The order varies across titles and the model key is stored separately. The reading form asks which version you would keep reading and which passages led to that preference. After recording a first impression, the second-reading notes let you read each closing paragraph beside the following scene opening and check two recurring sentence patterns per 1,000 words. [Anonymous manuscripts](../../data/diagnostics/muse-spark-story-comparison-2026-11-30/results/reader/README.md) · [Reading form](../../data/diagnostics/muse-spark-story-comparison-2026-11-30/results/reader/review.md) · [Second-reading notes](../../data/diagnostics/muse-spark-story-comparison-2026-11-30/results/coordinator/second-reading.md)

## Production results

### Reader impressions

The reader found Muse’s dialogue in *Perfect Silence* fun and engaging and felt the story moved quickly and naturally. This echoed their experience with DeepSeek on the same title. They also saw a parallel in *The Bone Labyrinth*, where scene transitions drew their attention away from the story. For prose that feels human-written, the reader placed Muse alongside DeepSeek and above Gemma. They expected Terra to need the least editing.

The reader correctly identified Version B of *The Bone Labyrinth* as Muse. The exact phrase “Dr. Elara Vane” occurs seven times in Muse’s manuscript. It appears near the start of all six scenes and once more within scene five when Elara thinks about her professional identity. In scenes two through six, it appears in the second paragraph every time. Scene three makes the effect especially clear. “The septum had closed behind her” carries Elara across the break with a pronoun. The next paragraph opens with “Dr. Elara Vane did not hear it happen.” Terra uses the full title and name once, in scene one. When scene two opens, the vanished entrance tells the reader where Elara has been and the moving vertebrae give her something new to notice. [Terra, Version A](../../data/diagnostics/muse-spark-story-comparison-2026-11-30/results/reader/the-bone-labyrinth/version-a.md) · [Muse, Version B](../../data/diagnostics/muse-spark-story-comparison-2026-11-30/results/reader/the-bone-labyrinth/version-b.md)

### Manuscripts and usage

| Muse manuscript | Scenes | First-draft words | Final words | Calls | Input tokens | Output tokens | Uncached estimate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [Perfect Silence](../../data/diagnostics/muse-spark-story-comparison-2026-11-30/live/perfect-silence/muse/perfect-silence.md) | 5/5 | 5,136 | 5,136 | 20 | 300,367 | 23,726 | $0.47629425 |
| [The Bone Labyrinth](../../data/diagnostics/muse-spark-story-comparison-2026-11-30/live/the-bone-labyrinth/muse/the-bone-labyrinth.md) | 6/6 | 5,092 | 5,092 | 25 | 388,722 | 28,209 | $0.60579075 |
| [The Seamstress](../../data/diagnostics/muse-spark-story-comparison-2026-11-30/live/the-seamstress/muse/the-seamstress.md) | 6/6 | 5,752 | 5,926 | 27 | 428,008 | 33,434 | $0.67710450 |
| **Total** | **17/17** | **15,980** | **16,154** | **72** | **1,117,097** | **85,369** | **$1.75918950** |

The first two manuscripts retained every first draft. On *The Bone Labyrinth*, the critic supplied an invalid repair reference in its first review and corrected it on retry. On *The Seamstress*, the critic caught a missing handoff in scene five. The revision showed the delivery required by the Blueprint and added 174 words. Across all three titles, 16 of 17 accepted scenes were first drafts. [Decisions, retries, first drafts and usage by role](../../data/diagnostics/muse-spark-story-comparison-2026-11-30/results/coordinator/production-audit.json)

All three manuscripts exceeded the 5,000-word upper target. *Perfect Silence* ran 136 words over, *The Bone Labyrinth* 92, and *The Seamstress* 926. Word counts use prose only. Each exported file was re-rendered from the ordered accepted scene versions and matched byte for byte. The archived databases retain the original drafts, revisions, critic decisions and continuity reports. [Perfect Silence database](../../data/diagnostics/muse-spark-story-comparison-2026-11-30/live/perfect-silence/muse/production.sqlite) · [The Bone Labyrinth database](../../data/diagnostics/muse-spark-story-comparison-2026-11-30/live/the-bone-labyrinth/muse/production.sqlite) · [The Seamstress database](../../data/diagnostics/muse-spark-story-comparison-2026-11-30/live/the-seamstress/muse/production.sqlite)

All 72 requests returned the expected model ID, reported a normal stop and had a matching usage receipt. All responses contained native reasoning. The largest input and output counts across individual calls were 39,151 and 2,146 respectively. No reservations remain open. [Dispatch closure](../../data/diagnostics/muse-spark-story-comparison-2026-11-30/live/closure.json) · [Production audit](../../data/diagnostics/muse-spark-story-comparison-2026-11-30/results/coordinator/production-audit.json)

## Comparison setup

Muse Spark Open used the same three human-approved Blueprints as Terra, Gemma, DeepSeek and Mistral. The archive check covered 60 immutable artifact versions, including the scene plans, cast and starting Story Bibles. The comparison kept prompt v61, graph 9, the archived seeds, a 2,500–5,000-word target and up to two revision cycles. Muse handled all four production roles. The other models’ manuscripts and the reader’s comments stayed outside its prompts. All 17 scenes passed offline rehearsal. [Verified inputs and first-request hashes](../../data/diagnostics/muse-spark-story-comparison-2026-11-30/prepared/verification.json)

Ollama 0.40.19 resolved `muse-spark-open:cloud` to `muse-spark-open` at Ollama Cloud. Each dispatch requested low reasoning, 104,000 tokens of context and at most 8,000 output tokens. The comparison adapter applied the low setting at dispatch. The workflow database records the ordinary graph default, and the reservation for each request records the setting actually sent. The adapter forwarded the final answer to the workflow and counted the full output usage Ollama reported. [Frozen route and limits](../../data/diagnostics/muse-spark-story-comparison-2026-11-30/live/scope.json) · [First request reservation](../../data/diagnostics/muse-spark-story-comparison-2026-11-30/live/perfect-silence/muse/call-01/reservation.json) · [Model listing](https://ollama.com/library/muse-spark-open)

At the published rates of $1.25 per million uncached input tokens and $4.25 per million output tokens, repeating Gemma’s workload would cost $1.51 and repeating DeepSeek’s would cost $2.49. The midpoint estimate was $2.00. The approved batch ceiling was $3.00. The runner reserved up to $0.154 before each request and allowed up to 40 attempts, one million input tokens, 60,000 output tokens and two hours per story. The provider also lists a cached-input rate of $0.15 per million. Dollar figures here use uncached input and do not establish the account charge. [Ollama pricing](https://ollama.com/pricing) · [Gemma and DeepSeek usage](gemma-deepseek-story-production-2026-11-30.md)

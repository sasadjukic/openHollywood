# Six fresh premises · blind comparison freeze

**Frozen 2026-12-10, before generation.** One producer will make four first comparisons as Blueprints and two as finished stories. Both planners receive each premise. The question is whether the alternate planner produces a story the reader wants more often, and whether the choice that earned that preference survives drafting. The *Innocence* rehearsal is recorded separately.

## Premises

| Prompt ID | Working title | What the producer gives the planner |
| --- | --- | --- |
| OH-FC-001 | Slow lane | A quiet romantic comedy about two regulars who have shared a swimming lane for a year. Today the pool is empty. |
| OH-FC-002 | The bench | Two cousins meet a stonecutter about their grandmother’s bench. The producer specifies the final image of the installed bench with its inscription space blank. |
| OH-FC-003 | Last train | A retired weather presenter hears her voice making the train announcements. A child knows them by heart. |
| OH-FC-004 | Saturday matinee | In 1912 a marionette company plays to an audience of one. The woman making the sound effects has the point of view. |
| OH-FC-005 | Night crossing | A relief ferry captain finds the regular captain sitting in the passenger lounge in uniform. A dark suspense story spans the crossing. |
| OH-FC-006 | On air | Two veteran cricket commentators learn that the players can hear their commentary over the loudspeakers. |

The [machine-readable protocol](protocol.json) contains the six exact texts, their UTF-8 hashes, and a project seed per pair. The table gives reader shorthand. Only the exact prompt text supplies creative direction, alongside the common short-fiction constraints. All six were written for this comparison. The freshness check found zero matches against 42 distinct prior texts in the checked local story and benchmark records. The new IDs and each premise’s distinctive phrase also cleared the repository text check.

<details>
<summary>Reader allocation, including the two reserved prose IDs</summary>

The producer reads **OH-FC-002, 003, 004 and 006** as Blueprint pairs. This includes the prescribed ending so the reader can inspect how each cast arrives there. **OH-FC-001 and OH-FC-005** are reserved for prose. They test whether a choice survives the writer handoff in two contrasting registers, quiet romance and dark suspense. The reserve applies to both arms, even if a plan looks disappointing.

</details>

## Versions and generation settings

| Stage | Frozen configuration |
| --- | --- |
| Current planner | Blueprint prompt v12, graph 4. |
| Alternate planner | `encounter-pilot-v2`, graph 4. Each cast and relationship entry carries a choice under pressure. Integration resolves the turn and ending. |
| Manuscripts | Production prompt v61, graph 9 for both arms. Use the ordinary approval on the exact reserved first offers and supply zero notes or edits. Export the ordered accepted scenes. |
| Model | OpenAI `gpt-6.1-terra` for every role. Standard synchronous Responses, reasoning `none`, top-p 0.95, strict structured output, one cloud route. |
| Planning temperatures | Brief 0.30, premise/character/world 0.80, integration 0.50, critic 0.20. |
| Production temperatures | Writer 0.85, critic 0.20, continuity/critic adjudication/continuity adjudication/story-bible update 0.10. The optional dialogue pass is disabled. |

Each arm starts in a fresh project with the same text, seed, constraints and model settings as its partner. The word target is 2,500–5,000. The harness records the project seed, and scene production derives its usual per-unit seeds. Terra’s Responses route omits the seed, so repeated calls can produce different draws. The provider’s reviewed Terra identifier has no dated snapshot in this catalog. Record the returned identifier on every receipt and run each pair close together.

The protocol pins the current source files, including the refined candidate. Check the pins and order commitment before dispatch. Retain each exact input and artifact version. An arm is its first offer at the ordinary approval checkpoint with the critic acting in an advisory capacity. Technical retries stay in their original slot and budget. A literary disappointment stays in the packet. If drift or a failure prevents a matched comparison, preserve the evidence and report the affected slot.

## Budgets

| Stage | Count | Expected total | Per-item cap | Stage cap |
| --- | ---: | ---: | ---: | ---: |
| Blueprints | 12 | $0.71 | $0.20 | $2.40 |
| Manuscripts | 4 | $2.52 | $1.50 | $6.00 |
| **Entire comparison** | | **$3.23** | | **$8.40** |

The planning estimate uses the two *Innocence* first offers. The prose estimate uses the mean production-only usage of three completed Terra stories, which ranged from $0.52 to $0.72 each under the harness’s conservative accounting. Scene count and revision workload can change those estimates. Each run has its own ceiling, including retries. The earlier rehearsal spend is outside this envelope. [Planning evidence](../innocence-first-offers-2026-12-09/README.md) · [Production reference journals](../../../data/diagnostics/terra-linear-trio-2026-12-01/live)

| Limit | Per Blueprint | Per manuscript |
| --- | ---: | ---: |
| Model calls | 8 | 40 |
| Total input / output tokens | 100,000 / 40,000 | 1,000,000 / 60,000 |
| Input / output tokens and dollars reserved per call | 24,000 / 8,000 / $0.07 | 96,000 / 8,000 / $0.16 |
| Active time | 1 hour | 2 hours |
| Graph steps | 64 | 12 per approved scene, up to 96 |

The combined envelope is 256 calls, 5.2 million input tokens and 720,000 output tokens. Retryable specialist nodes allow at most two attempts per invocation. Production also allows up to two native revision cycles per scene, within the same ceilings. Reserve before dispatch and reconcile ambiguous charges before continuing. Step 4 incurred $0. These caps govern any subsequently authorized run.

## Blind reading and decision

Randomize pair order and which copy appears first. Each planner appears first twice among the four plan pairs and once among the two prose pairs. The coordinator drew and sealed both schedules before generation. Dispatch order is balanced independently. The private order key carries a random salt. The protocol commits to its SHA-256 without publishing the assignment.

1. Give the producer the original prompt and neutral **One / Two** copies, one pair at a time. For Blueprints, show verbatim logline, central conflict, relationships, scene plans and proposed ending in that order. For prose, show the complete manuscripts. Hold the reserved Blueprints, route identities, critic reports, costs and technical findings until all six first impressions are recorded.
2. For each plan pair ask **“Which story would you rather read, and what moment made the difference?”** For each prose pair ask **“Which story would you keep, and what moment stayed with you?”** Accept One, Two, tie or couldn’t judge. Record the first answer in the reader’s words, then ask whether the turn felt earned for these people in this place and fit the requested experience.
3. After all six readings are sealed, reveal the key and trace the cited moments through the saved versions. **Advance v2 to independent replication** if it wins at least **3 of 4 Blueprint pairs outright**, wins at least **1 of 2 manuscript pairs outright**, and earns a **win or tie on the other manuscript**. Require all six complete pairs, both alternate manuscripts to pass the whole-story hard gates, and reader-cited turns in preferred alternate stories to arise in at least two genuinely different ways. The formal product qualification remains separate. [Whole-story rubric and hard gates](../../../open_hollywood_bible/product_contract_and_benchmarks.md#5-canonical-evaluation-rubric)

Keep ties, abstentions, missing pairs, gate failures, cost and completion visible. A tie or abstention earns zero outright wins. An abstention cannot satisfy the second manuscript’s win-or-tie requirement. A control failure gives no automatic preference point. A missing deliverable makes the qualification inconclusive. Preserve failed slots for diagnosis. If the completed comparison falls short, record which condition missed before deciding on any follow-up.

**Freeze receipt.** The SHA-256 of the exact bytes of `protocol.json` is `b8ff6a99b6c8d96229de2d77f18678c87f47eecfbab411ccc3f29f216267e181`. Future first-offer IDs, manuscript IDs, receipts and blind choices belong in the results ledger as they become available.

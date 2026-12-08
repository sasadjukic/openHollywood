# Open Hollywood

Open Hollywood is a local-first agentic story studio that turns a user premise
into an approved story blueprint and then autonomously produces a versioned,
evaluated, properly formatted work through a durable specialist-agent workflow.

The [producer’s guide to revisions](open_hollywood_bible/producer_revision_guide.md)
walks through editing a blueprint, directing rewrites and comparing drafts.

## Project status

**2026-10-16 — Fulfillment handoff implementation:** new production runs use prompt
v61 / graph v9. Eligible writer revisions receive exact, version-bound native-met
evidence from the preceding successful critic; a persisted snapshot fixes the
decision across retries and replay. Existing v59 runs retain their request identity.
See [ADR 0037](docs/adr/0037-durable-writer-fulfillment-handoff.md). Local verification
is recorded in the implementation tracker; ordinary-model qualification and story
quality remain separate, pending work. Step 19 is **IN PROGRESS**; Step 20 is
**NOT STARTED**.

The [ordinary-critic comparison](docs/benchmark_reports/production-fulfillment-v61-results-2026-10-16.md)
finished in 27 of 72 allowed calls. Only one of four paired cases was eligible;
the evidence arm added restatement where current context preserved the clean text.
All four unmet controls were repaired. Broader qualification remains incomplete;
the full workflow canary has not started.

**Testing direction, 2026-09-11:** `gemma4:31b` through Ollama Cloud
(`gemma4:31b-cloud`) is now the designated testing model. Active E4B tuning and
narrow proofreading experiments are deferred in favor of complete production
runs, recovery diagnostics and human story-quality review. Local, Hybrid and
Cloud remain available product options. Step 19 remains **IN PROGRESS**; this
decision does not change runtime profiles, prompt v29 or graph v7.

- [Why we are moving on from E4B and the Cloud-first evaluation policy](docs/benchmark_reports/model-testing-direction-2026-09-11.md)
- [31B creative-writing tests: exact results and evidence register](docs/benchmark_reports/gemma4-31b-evaluation-register-2026-09-11.md)
- [September 12 manual v29 Cloud: 10/10 completions and recovery evidence](docs/benchmark_reports/manual-v29-cloud-production-2026-09-12.md)
- [September 13 manual Cloud v29–v33: 12 stories, revisions and recovery](docs/benchmark_reports/manual-v29-v33-cloud-production-2026-09-13.md)
- [v33 Cloud canary batch 1: 4/4 completions and matched v29 diagnostics](docs/benchmark_reports/step-19-cloud-v33-batch-1-2026-09-14.md)
- [v33 Cloud canary batch 2: 4/4 completions, including prior failures 005 and 007](docs/benchmark_reports/step-19-cloud-v33-batch-2-2026-09-14.md)
- [v33 Cloud canary: 12/12 completions and consolidated diagnostics](docs/benchmark_reports/step-19-cloud-v33-consolidated-2026-09-14.md)
- [v29 Cloud canary batch 1: 4/4 completions, 99/99 valid calls](docs/benchmark_reports/step-19-cloud-v29-batch-1-2026-09-12.md)
- [v29 Cloud canary: all 12 cases and consolidated diagnostics](docs/benchmark_reports/step-19-cloud-v29-consolidated-2026-09-12.md)
- [v29 follow-up: exact revisions and corrected unassigned-POV diagnosis](docs/benchmark_reports/step-19-cloud-v29-pov-revision-follow-up-2026-09-12.md)
- [Deferred critic/word-repair GitHub issue draft](docs/issue_drafts/gemma4-31b-critic-repair-follow-up.md)

The legacy scene-execution prototype is preserved on the
`openHollywood-legacy` branch and at the immutable `legacy-v2-final` tag. The
active rewrite now includes a browser-based React client, a local FastAPI
service, a generated TypeScript SDK shared through the contracts package, and a
migration-managed SQLite persistence layer for projects, conversations,
artifacts, workflow runs, model invocations, profiles, and evaluations. Workflow
activity is exposed through a durable append-only event log with paginated
cursor replay and resumable Server-Sent Events. The provider-neutral model
gateway supports dynamically discovered local Ollama models and optional Ollama
Cloud inference with explicit per-model capabilities and budgeted calls. Runtime
secret handles and fail-closed gateway, persistence, fixture, and database-export
guards keep model credentials outside story data and observability records.
The provider-neutral engine now exposes immutable Pydantic schemas for every
v0.1 planning artifact, including an integrated Story Blueprint with validated
character, location, beat, and scene references. A deterministic context-packet
compiler assembles only manifest-declared artifact versions, story-bible
sections, and nearby summaries under explicit input-token budgets. Creative
workflow execution now begins with a fixed, SQLite-checkpointed Story Blueprint
LangGraph. It runs the brief and premise stages, parallel world and character
specialists, integration, and evaluation before pausing at the mandatory
blueprint review boundary. Checkpoints retain only orchestration state and exact
immutable artifact-version references, and failed parallel work resumes without
repeating a successful sibling branch. The review is now a real durable human
interrupt with typed, idempotent approve, revise, reject, and fork commands.
Approval marks the exact blueprint version accepted; revision and rejection
create immutable descendant versions through bounded graph routes; forks create
linked child workflow threads without discarding the source lineage. The
FastAPI command boundary and generated TypeScript SDK expose the same durable
transition contract to the persisted workspace UI. The responsive three-panel
client now reads projects, conversations, workflow activity, run state,
artifact versions, provenance, and evaluations from SQLite-backed API views.
It keeps the Story Blueprint decision beside its source artifact and activity
timeline while preserving the product boundary against a general-purpose
manuscript editor. A new installation opens directly in that workspace shell:
the first-premise composer atomically creates the local project, conversation,
user message, and queued Story Blueprint run, so the empty library is no longer
a separate welcome-screen dead end.

Model configuration is now a first-class persisted workflow surface. The
workspace offers Local, Cloud, and Hybrid presets backed by fixed,
provider-neutral role-routing policies and dynamically discovered Ollama model
catalogs. A preset cannot become active until all of its required exact model
slots are configured. Stored profiles contain model identifiers and inference
placement only; cloud credentials continue to resolve from runtime secret
handles and never enter SQLite or the generated API contract.

The useful legacy character-agent dialogue experiment has also been ported as
an isolated, bounded subgraph rather than restored as an application module.
Two registered character actors speak in sequence under a dialogue director
that briefs once and evaluates after each round. Dialogue bodies and director
assessments use typed immutable artifacts, while checkpoint state retains only
budgets, counters, model-profile IDs, and exact version references. This
subgraph is now an optional specialist pass inside the bounded scene-production
loop; it does not add a second human checkpoint or a standalone scene editor.

After blueprint approval, the provider-neutral production graph processes the
three-to-eight planned prose scenes in stable order. Each scene receives an
initial writer pass, an optional embedded dialogue pass and prose integration,
and an independent critique against the exact draft version. Non-passing scenes
return to the writer only while the configured revision allowance remains.
Every accepted scene records whether it passed the rubric or reached that hard
limit, and later scenes receive only immutable references to earlier accepted
work. Checkpoints contain plans, counters, dispositions, and artifact-version
references—not prose, critiques, prompts, or conversation history. The same
unit contract can support chapters when a later product version adds a
long-form format; v0.1 deliberately produces scenes only.

Before any scene becomes canonical, a continuity supervisor checks its exact
draft and plan versions against the exact current Story Bible. Severe findings
enter the shared bounded revision loop and fail closed at the hard limit.
Continuity-cleared scenes produce typed deltas that a deterministic reducer
applies to immutable full-snapshot Story Bible versions. Accepted-scene and
timeline history only append, established identifiers cannot be reused,
resolved mysteries and setup/payoff promises cannot reopen, and the next scene
receives the exact resulting canonical version.

Workflow runs now expose durable, idempotent pause, resume, stop,
retry-from-node, and budget-update commands. Active pause requests take effect
at the next safe node boundary; stop cancels the run and any open invocation;
resume continues from the SQLite checkpoint without repeating completed work.
Retry-from-node creates a linked child run for Story Blueprint changes. A failed
production specialist node retries the same durable production checkpoint, so
completed scenes, immutable artifact versions, events, and invocation history
remain intact while only the failed node is attempted again. Aggregate model-call, token,
cost, and wall-clock usage is visible in the workspace and checked before each
model-backed node so an unaffordable next call pauses with partial artifacts
preserved. Human approval remains a distinct pause reason and still requires
the Story Blueprint decision flow.

The browser runtime is composed through the local workflow worker. It claims
ordinary queued Story Blueprint runs sequentially, freezes the active complete
model profile before the first call, resumes durable checkpoints after restart,
and starts scene production after Blueprint approval. Benchmark runs remain
isolated under the operator harness and are never claimed by the interactive
worker.

Completed short-prose projects now have a deterministic publication boundary.
The provider-neutral engine assembles only complete, latest approved Scene
Draft versions in contiguous story order, renders canonical Markdown, and
exports searchable PDF and editable DOCX files with stable metadata and bytes.
A separate typed Fountain renderer supports future screenplay-family formats
without guessing screenplay structure from prose. The API exposes export
readiness, exact source-version lineage, content hashes, and downloads; the
workspace shows Markdown, PDF, and DOCX controls only when the manuscript
invariants pass.

The Step 19 evaluation harness is now in progress. Its provider-neutral core
loads the frozen 12-prompt v0.1 corpus, pins exact graph, prompt-contract, and
model-profile snapshots into explicitly scoped campaign plans: 24 cases for
Cloud-first (12 Cloud plus 12 direct baselines), or 48 for all profiles. It resumes
failure-isolated case execution, builds provenance-free blind A/B review packets
with separate answer keys, and
aggregates the accepted rubric, hard gates, preference rate, completion rate,
and cost criteria. The direct baseline now runs through a bounded
provider-neutral call with idempotent SQLite prompt, invocation, workflow, and
story lineage; long campaigns atomically checkpoint after every case. Formal
operators can extend the Ollama transport timeout for long-form inference;
timeout failures are distinct from provider outages, and a retry reconciles
invocations left running by an interrupted process without mutating their
immutable input artifacts. Ollama Cloud response aliases are normalized only
when they resolve to the requested frozen model, while both requested and
provider-reported identifiers remain persisted for audit. Failed structured
calls retain provider usage, finish reason, response hash, and response length;
a lone JSON Markdown fence is normalized without accepting mixed commentary.
Failed production reviews also retain bounded, redacted attempted findings and
request-bound evidence under invocation request settings. These diagnostic-only
records distinguish unassigned POV from same-character allegations without
changing prompts or retry behavior. See [ADR 0011](docs/adr/0011-bounded-failed-review-evidence.md).
The agentic path now runs profile-routed, schema-validated specialists through
the real durable Story Blueprint graph and stops at its mandatory human approval
interrupt without duplicate calls on replay. Prompted non-schema invariants keep
benchmark constraints exact, parallel World output cannot invent unresolved
character IDs, and integration generates only new beats and scene plans while
the application assembles authoritative specialist artifacts deterministically.
Creative Brief prompt contract v6 likewise asks the model only for creative
choices; the application attaches the exact frozen premise, format, genres,
maturity, required elements, and forbidden elements so optional model fields
cannot silently weaken benchmark intent.
Prompt contract v9 also bounds Blueprint integration to a compact world summary,
the Creative Brief's exact scene count, and at most two beats per scene. When
prompt-only cloud structured output fails, the persisted retry count and safe
validation locations feed the one allowed retry without retaining or echoing the
failed story response. Word bounds remain application-validated instead of
emitting grammar keywords unsupported by local Ollama structured output.
Model-executing operator commands reject campaign plans whose baseline,
Blueprint, production prompt, or graph versions differ from the running build,
so diagnostic staging cannot silently become formal benchmark evidence.
The frozen runtime snapshot includes the direct-story graph and nested dialogue
subgraph as well. Blueprint graph v4, scene-production graph v2, and dialogue
subgraph v2 allow model-backed nodes up to 900 seconds for formal long-form
inference; ordinary provider timeouts can remain shorter. Cancelling or timing
out a model task now closes its persisted invocation instead of leaving it
indefinitely running.
Operators can prepare selected cases independently. Batch preparation isolates
terminal Blueprint failures and continues with sibling cases; production reports
carry those failures forward while still requiring explicit approval for every
surviving Blueprint. Once approved, the
benchmark materializes immutable Scene Plans and an initial Story Bible, executes
the checkpointed
writer/critic/continuity/bible-maintainer loop, and deterministically assembles
accepted scene versions into a complete benchmark story with exact usage and
lineage. The formal
operator flow can stage all three profiles, preserve the mandatory Blueprint
approval through an offline, digest-bound human review packet and completed
reviewer form, route frozen local/cloud deployments
through signed-in local Ollama or direct Ollama Cloud, and resume production
into the same atomically checkpointed report. `run-agentic --case-id` is
repeatable, allowing deterministic operator-sized batches without creating a
new campaign; separate processes merge their case results under an interprocess
checkpoint lock instead of overwriting one another. `--batch-size` plus
one-based `--batch-number` also partitions the selected target in frozen plan
order (for example, Cloud batches 1-3 at size 4). Production wall-clock budgets
count persisted active node intervals rather than paused downtime, and
an interrupted open interval is discarded when the durable graph is recovered.
Cloud and Hybrid stories default to a configurable `$5.00` aggregate ceiling
(`--cost-ceiling-usd`); Local production retains its derived no-cloud ceiling.
Recorded amounts now carry cost provenance. Ollama Cloud does not supply a dollar
charge through the current adapter, so its numeric placeholder cannot establish
cost acceptance or prove a billed-spend ceiling. The
bounded second production attempt now receives safe structural validation
diagnostics and records its retry ordinal without application-authored semantic
repairs. Scene-production prompt contract v8 scopes benchmark requirements
deterministically for continuity: non-final scenes receive only opaque IDs for
story-wide requirements deferred until the ending, while the final scene
receives their exact frozen text as due-now gates. Scene Plan requirements
remain current-scene obligations except when a non-final plan repeats an exact
story-wide benchmark requirement that is still deferred. Continuity re-checks express an
unresolved or newly exposed blocker through typed disposition, repair-assessment,
and revised-evidence fields instead of being judged by textual difference alone;
the Local profile remains fail-closed and the existing audited Hybrid-only
stagnation escalation remains bounded. The harness also creates reviewer-specific
CSV forms and provenance-free rubric guides, imports complete human scores, and
cryptographically binds review evidence to the exact public blind packet and
private answer key. Complete campaigns can be sealed into deterministic,
tamper-evident archives whose manifest, member hashes, review coverage, summary,
and cross-document lineage are independently reverified. `plan --scope cloud-first`
requires only the Cloud preset; preparation, approval and execution default to
the plan's agentic targets. New plans explicitly declare their scope, while
legacy plan hashes and sealing requirements are preserved. See the
[operator guide](benchmarks/README.md) and [ADR 0016](docs/adr/0016-scoped-benchmark-campaigns.md).
The current qualification phase is Cloud-first. Formal comparative evaluation,
actual blind human reviews, cost acceptance and repeatability remain pending, so
Step 19 is not yet marked complete; Local and Hybrid qualification is deferred.

Cost acceptance now requires explicit evidence for every invocation in every
planned Cloud/Hybrid story, including Blueprint preparation and recovered attempts.
Summary schema 2 reports known/unknown case coverage and leaves the median and
budget criterion `null` when coverage is incomplete. Reported zero charges remain
valid; unqualified historical amounts remain unknown. New evidence seals use
schema 2; existing schema-1 archives still verify under their original policy.
Migration 0008 adds invocation cost provenance without reinterpreting old amounts.
See [ADR 0017](docs/adr/0017-evidence-based-cost-acceptance.md).

The first Local v8 canary batch completed two of five production-runnable cases.
Its failed invocations exposed that ordinary application validation messages
were being reduced to `$:ValueError`, leaving the bounded Local retry without
actionable field guidance. Scene-production prompt contract v9 now persists a
redacted, bounded diagnostic envelope with field location, validation type, and
message while retaining only the failed provider response's hash, length, finish
reason, and usage metadata. Local structured-output retries receive a concise
operation-specific repair packet focused on those locations, including paired
continuity re-check fields and canonical Story Bible IDs. Cloud retries do not
receive Local guidance, and the existing Hybrid-only continuity-stagnation
escalation remains unchanged and drops the Local packet when routed to Cloud.

The first Local v9 canary batch completed one of five production-runnable cases;
the success produced 3,365 words within target and passed every automated hard
gate. The four terminal failures shared one exact cause: initial continuity
calls populated fields intended only for continuity re-checks. Prompt contract
v10 now selects an explicit `initial_check` or `recheck` output schema from
immutable input lineage. The initial schema omits the re-check disposition,
repair-assessment, and revised-evidence fields entirely and receives no re-check
instructions; the re-check schema exposes them with the existing verification
contract. The selected variant is identical in the prompt and Local provider
grammar and is persisted for replay diagnostics. Canonical artifact validation,
Cloud behavior, bounded repair, and Hybrid-only escalation remain unchanged.

The first Local v10 canary batch again completed one of five
production-runnable cases; its success produced 3,455 words within target and
passed every automated hard gate. Two failures omitted
`recommended_resolution` from blocking findings after repair, while two reached
the revision limit after continuity re-checks cited non-exact evidence or copied
stale assessments despite changed drafts. Prompt contract v11 now gives initial
and re-check continuity findings severity-discriminated schemas: error/blocking
branches require a concrete resolution, advisory branches do not, and the
application-owned `blocks_approval` field is unavailable to the model. Re-check
blocking branches also require their three audit fields together. Application
validation binds every revised-evidence excerpt to the exact current draft,
rejects copied assessments when evidence changes, and requires an explicit
explanation when evidence is unchanged. Exact story-wide benchmark requirements
copied into non-final Scene Plans are deferred and redacted from the continuity
prompt view. Canonical artifacts, retry limits, Cloud behavior, and Hybrid-only
escalation remain unchanged.

The first Local v11 canary batch completed two of five production-runnable
cases; both successes passed all automated hard gates. Its failures showed that
one finding shape still allowed missing requirements and absent forbidden
shortcuts to masquerade as contradictions, that world-rule checks could ignore
explicit companion-rule authorization, and that critic-only revisions could
consume the revision allowance before continuity ran. Prompt contract v12 now
uses separate contradiction, missing-requirement, and forbidden-shortcut
branches with basis-specific source and evidence fields. Exact draft evidence
is validated during initial checks and re-checks. World-rule blockers must cite
canonical rule IDs, assess companion rules and exceptions, and cannot block a
condition declared explicitly authorized. Production graph v3 evaluates critic
and continuity for every candidate, consolidates their feedback, and increments
the revision counter once. Benchmark failures now retain the redacted persisted
Production node and cause instead of a generic wrapper.

The first Local v12 canary batch completed none of its five
production-runnable cases. Prompt contract v13 keeps production graph v3 and
turns exact continuity evidence and canonical provenance into model-selected,
enum-constrained references. The prompt identifies one candidate draft as the
only valid evidence source, labels earlier accepted drafts as context only, and
exposes its prose as deterministic exact-excerpt handles. A bounded canonical
claim catalog carries the supporting statement plus immutable artifact and path
provenance; the application resolves selected evidence handles into the
canonical persisted `evidence` fields. Due requirement IDs and canonical World
Rule IDs are also constrained by the call-specific schema, advisory findings
cannot emit evidence, impossible requirement branches are omitted, and
application-owned report lineage is no longer generated by the model.

The first Local v13 canary batch completed none of its five
production-runnable cases, but it eliminated the v12 exact-evidence,
canonical-reference, requirement-ID, and truncated-JSON failure classes. The
remaining continuity failures were concentrated in world-rule analysis fields:
missing companion-rule assessments, absent or invalid rule IDs, incorrect
authorization state, and world-only fields attached to a non-world finding.
Prompt contract v14 retains production graph v3 and gives every blocking basis
an explicit world-rule branch and an explicit non-world branch. World branches
structurally require call-valid rule IDs, a companion-rule assessment, and
`condition_explicitly_authorized=false`; non-world branches cannot emit any of
those fields. Benchmark `report.json` failures now prefer the terminal failed
invocation's exact redacted field-level diagnostic, falling back to the durable
workflow cause only when no model invocation caused the failure.

The first Local v14 canary batch again completed none of its five
production-runnable cases, while OH-V01-006 retained its terminal Blueprint
failure. The explicit world-rule/non-world branches eliminated every v13
world-field shape failure. Two stories instead stopped on continuity re-check
stagnation, and three advanced far enough to exceed the unchanged 20,000-token
continuity input ceiling after accepting four scenes between them. A
representative all-bases v14 continuity schema is about 70% larger than v13,
making schema compaction the first follow-up before changing the production
budget. The run also exposed one reporting-precedence edge case: a recovered
failed invocation can mask a later, specific workflow-level terminal cause in
`report.json`.

Prompt contract v15 retains production graph v3 while removing the v14 schema
cross-product. Blocking findings now carry one shared object plus independent
`basis_details` and `category_details` unions; this preserves all six semantic
combinations while reducing representative initial and re-check schemas by
59.4% and 58.4%, respectively. Local calls receive that schema only through
Ollama's enforced `format` channel instead of duplicating it in the user
message. Every invocation records content-free byte, hash, and diagnostic token
estimates for system, artifact, control, retry/repair, inline-schema, and
gateway-schema contributions, while provider-reported usage is retained even
when it exceeds budget. Re-check contradiction and forbidden-shortcut details
must declare whether exact evidence is `changed`, `unchanged`, or
`newly_exposed`; the application verifies the declaration against the prior
report. Benchmark failure reporting now prefers a specific terminal workflow
cause over any earlier failed invocation that a retry subsequently recovered.

The first Local v15 canary still completed no cases, but it narrowed the failure
surface: the v14 world-branch shape failures did not recur, 45 of 58 production
invocations succeeded, and four scenes were accepted before terminal continuity
failures. Prompt contract v16 retains production graph v3 and separates an
exhaustive Scene Plan requirement audit from affirmative contradictions. Every
due obligation has a stable ID and must be classified exactly once as covered or
missing; the application derives canonical missing-finding identity, category,
lineage, and routing state. Re-check evidence change is now application-owned,
so an unchanged exact blocker follows the existing revision path while a copied
assessment is rejected only after evidence actually changes. Canonical claims
are grouped, only the immediately prior accepted scene ending is supplied, and
the critic's overall score is the deterministic mean of bounded rubric scores.

The first Local v16 canary also completed no cases, but every production-runnable
story reached its final scene and accepted 18 scenes, up from four under v15.
Successful production calls rose to 91 of 103, continuity calls to 21 of 33,
critic failures fell to zero, and the largest continuity input remained below
the unchanged 20,000-token ceiling. Terminal failures were isolated to omitted
IDs in parallel coverage arrays, model-authored re-check disposition, one
application validator that rejected a valid Scene Plan scalar requirement, and
one copied-assessment heuristic. Prompt contract v17 retains production graph v3
and replaces those boundaries with one application-deduplicated due requirement
catalog and a schema-required `requirement_coverage` object keyed by exact IDs.
The application now owns missing-finding identity and category for every due ID,
as well as blocker identity and re-check disposition. Contradictions cannot use
the `constraint` category, forbidden shortcuts remain a separate catalog, and a
copied assessment after changed exact evidence is persisted as advisory telemetry
instead of invalidating the output.
Safe persisted diagnostics retain focused reason codes for invalid evidence,
requirement-basis misuse, copied changed-evidence assessments, and invalid
re-check disposition.

The first Local v17 canary completed two of five production-runnable cases,
with 81 of 87 production invocations and 22 of 26 continuity calls succeeding.
The v16 coverage-partition failures disappeared. One remaining structured
failure came from application-generated positional finding IDs colliding across
consecutive re-checks; two stories reached the revision limit after continuity
misread a pursued Scene Plan goal as a required outcome or promoted intentional
dramatic/pacing choices to World Rule blockers. Prompt contract v18 retains
production graph v3 and replaces re-check finding references with an exhaustive
keyed prior audit plus separate new findings and revision-scoped IDs. Requirement
catalog policy v2 declares fulfillment semantics and companion requirements,
including goal-as-pursuit. World Rule blockers require exact rule-source
provenance, an explicit violation kind, and a direct conflict assessment, while
duplicate missing-requirement contradictions are rejected.

The first Local v18 canary completed three of five production-runnable cases,
accepted 18 scenes, and produced no revision-limit failure. OH-V01-003 moved
from a false World Rule revision-limit failure under v17 to a complete story,
while OH-V01-002 and OH-V01-004 remained successful. Continuity structured-
output reliability nevertheless fell to 18 of 25 calls: one World Rule ID/source
copy mismatch occurred, and a missing/contradiction text-overlap validator fired
six times across four runnable cases. Prompt contract v19 retains production
graph v3, derives World Rule canonical provenance from enum-constrained rule IDs,
and deterministically consolidates an exact repeated missing summary-and-repair
pair while allowing independently evidenced contradictions that merely share
general wording. Local repair packets now carry issue-specific structural
directives and exact key sets without retaining failed story responses.
Benchmark failures also preserve an ordered, redacted `failure_history` for
every failed production invocation so an earlier attempt cannot disappear behind
the terminal message.

The first Local v19 canary completed two of five production-runnable cases and
accepted 15 scenes, below v18's three completions and 18 scenes. Call reliability
improved to 95 of 98 production calls and 26 of 29 continuity calls, and the new
ordered failure history worked, but false semantic blockers remained. Explicit
early-afternoon/long-shadow and dusk-light evidence still reached the revision
limit, non-world contradictions could select unrelated canonical handles such
as Scene Plan titles, and a `pursue` goal was evaluated as though achievement
were required. Prompt contract v20 retains production graph v3 and replaces
untyped non-world source selection with typed canonical claims carrying category,
entity/scene, and requirement lineage. Requirement coverage now uses
satisfaction-mode-specific status pairs and exact positive evidence, while
entry-state and time-context omissions are advisory. Rechecks return compact
decisions and current evidence; the application rehydrates the persisted finding.
Local repair policy v3 exposes exact claim types and lineage without retaining
failed response content.

The first Local v20 canary completed none of the five production-runnable cases
and accepted only two scenes. Its typed continuity schema roughly doubled the
v19 initial-check and recheck grammar sizes, while duplicate Scene Plan claim
and coverage representations allowed requirements to be recast as unrelated
contradictions. Prompt contract v21 retains production graph v3 but makes keyed
coverage the exclusive Scene Plan path, uses a shared `met`/`partial`/`absent`
contract with exact evidence or an explicit negative search result, and keeps
partial or qualitative coverage advisory. The application now owns continuity
metadata and stable semantic identity; compact contradiction and World Rule
catalogs plus focused Local repair policy v4 remove repeated grammar. Evidence:
`docs/benchmark_reports/step-19-local-v20-canary-2026-09-02.md`.

The mixed v21 canary completed two of five Local production-runnable cases and
one of four Cloud cases; the Local batch also retained one budget-paused run and
the known OH-V01-006 Blueprint failure. Local semantic continuity overreach
remained, while two Cloud cases emitted invalid draft-evidence references and a
third reported 21,161 provider input tokens against the 20,000-token ceiling.
Prompt contract v21 and production graph v3 remain unchanged while runtime
hardening addresses these operational failures: production budgets now reserve
all ten model calls per scene implied by two revision cycles, Cloud-capable
profiles receive a bounded 24,000-token input allowance, and the Cloud inline
continuity schema shares one draft-evidence definition instead of repeating the
same enum. Exact catalog excerpts can be normalized to an unambiguous evidence
handle, while invalid handles persist bounded rejected values in the safe
field-level diagnostic. Regenerated approved Blueprints append deterministic
Scene Plan and initial Story Bible versions instead of colliding with version
one. Pre-graph handoff failures create terminal production children so the
worker cannot retry one source forever or starve later stories. The workspace
now labels Blueprint and Production phases separately and offers failed
production retry at the exact persisted node. Evidence:
`docs/benchmark_reports/step-19-local-cloud-v21-canary-2026-09-03.md`.
The exact premises, seeds, run metrics, safe specialist errors, retry outcomes,
and Local continuity/critic findings for the seven related manual stories are
preserved in
`docs/benchmark_reports/manual-v21-story-diagnostics-2026-09-03.md`.

The prompt-v22 Local/Cloud canary exposed a new structural bottleneck: all six
production-terminal failures were initial continuity validations of redundant
model-authored non-world certificate fields, while genuine World Rule repairs
continued to work. Scene-production prompt contract v23 keeps graph v3 but
reduces that model contract to a canonical claim selector, exact draft evidence,
a direct-conflict disposition, a corrective action, and an optional ungated
explanation. The application derives category, conflict kind, exact assertion,
provenance, and lineage. Focused schema repair now applies equally to Local and
Cloud and can carry bounded expected/received diagnostics. Writers and critics
also receive remaining story-wide advisory word-budget context; the application
prevents a word-count-only critique from becoming a scene revision gate unless
the request explicitly declares a hard scene-length constraint. The detailed
comparison and fresh-v23 acceptance criteria are recorded in
`docs/benchmark_reports/step-19-local-cloud-v22-canary-2026-09-04.md`.

The prompt-v23 canary then completed six of nine production-runnable cases,
double v22's result. It eliminated the redundant non-world certificate
failures, restored Local continuity throughput, recovered every isolated
structured-output failure on the bounded retry, and kept all completed stories
inside the advisory word range. Two Local cases still exhausted revisions:
one through semantic continuity ping-pong, and one after a near-total rewrite
substituted future-scene material while the critic incorrectly returned PASS.
A separate Local pause coincided with Windows correcting a two-hour host-clock
error after an Ubuntu-to-Windows dual boot and is treated as environmental.

Production graph v4 and prompt contract v24 add a current-scene-only Blueprint
view, explicit scene-assignment gates, application-built revision repair
ledgers, a 0.35 similarity floor for continuity-only revisions, cumulative
per-scene continuity history with stable semantic recurrence IDs, narrower
Blueprint contradiction authority, and cause-oriented revision-limit
diagnostics. Blind human review remains the authority for semantic prompt
requirements, target format, quality scores, and preference. Evidence and
fresh-v24 acceptance criteria are recorded in
`docs/benchmark_reports/step-19-local-cloud-v23-canary-2026-09-04.md`.

The completed v24 canary regressed to four of nine production-runnable cases:
Cloud retained four of four completions, while Local fell from two of five to
zero of five. Cloud production input fell 17.7%, every Cloud structured call
succeeded, and revision preservation improved across profiles. Local exposed
two keyword-driven false critic blockers, continuity judgments that changed
meaning while keeping an old finding identity, and a resolved Story Bible
thread whose status-dependent requirements were not expressed in the model
schema. The permanent Local OH-V01-006 Blueprint failure remains excluded from
the production denominator.

Production graph v5 and prompt v25 replace keyword escalation with explicit,
evidence-bound assignment findings, align critic obligation timing with
continuity, narrow canonical claims and expose their scope, allow unsupported
recheck findings to be invalidated or made advisory, and distinguish recurrence
by source plus original allegation. Story Bible thread output now has explicit
open/resolved branches and application-derived resolution-scene lineage.
Nonblocking Blueprint observations expose ambiguous building names without
changing approved content. Hard critique issues now fail at the revision cap;
soft quality revisions retain bounded acceptance. These checks validate
structure and evidence provenance, while semantic correctness still requires
evaluation. Detailed findings and the v25 validation plan are recorded in
`docs/benchmark_reports/step-19-local-cloud-v24-canary-2026-09-05.md`.
The completed v25 canary restored six of nine runnable completions and reached
38 of 44 accepted scenes, compared with v23's 32 and v24's 24. Local OH-V01-001
completed for the first time, OH-V01-004 recovered, and Cloud retained four of
four completions. Two Local runs cleared their current scene reviews but failed
when already-resolved Bible threads were re-emitted in a later scene's delta.
Local OH-V01-005 still failed an unsupported continuity judgment. Technical
completion does not establish literary quality; blind human scores remain pending.

Production graph v6 and prompt v26 preserve resolved-thread history, add one
bounded terminal non-world continuity adjudication, reject contradictory
resolved/new-finding partitions, require a separate evidence-bound viewpoint
audit, and persist failure layers plus selected-claim assessments. Adjudication
cannot release World Rules, missing requirements, forbidden shortcuts, or hard
critic gates; uncertainty stays blocking. It uses existing specialist routing,
budgets, cancellation, durable checkpoints, and at most two model attempts.

The six changes and remaining semantic validation work are documented in
`docs/benchmark_reports/step-19-local-cloud-v25-canary-2026-09-07.md`.
`scripts/canary_review.py` compares future clean canaries against hash-pinned v23
and v25 baselines and packages matched completed stories for blind human review.
See `benchmarks/README.md` for the repeatability protocol. No v26 canary or human
review was run by this implementation; Step 19 remains **IN PROGRESS**.

The completed v26 canary regressed to 3/9 runnable completions and 16/44 accepted
scenes. All five Local initial drafts exactly matched v25, but the new viewpoint
quotation gate failed across all nine runnable cases. Selective repairs retain
v26's Bible-history fix and terminal adjudication while simplifying aligned
viewpoint reviews, using evidence handles for real violations, separating reviewer
response repair from story revision, and exposing original continuity allegations
and combined terminal gates. New runs use graph v7 / prompt v27 so v26 evidence
remains immutable. Offline tests are not proof of live semantic correctness.
`scripts/production_probe.py` can inspect and explicitly run isolated saved-input
critic/Bible probes in new diagnostic directories, without resuming a canary or
modifying canonical state. Eight probes are predeclared in
`benchmarks/v0.1/production-probes-v27.json`; no live probe or new canary was run
by this repair. See `docs/benchmark_reports/step-19-local-cloud-v26-canary-2026-09-08.md`
and ADR 0008. v23/v25 remain the comparison baselines.

The 31b candidate's v28 full-critic transfer preserved all nine target POV
decisions but validated only six complete reviews: assignment findings confused
evidence references with quotations. New prompt contract v29 (graph v7 unchanged)
uses one version-bound evidence-reference interface for assignment, POV, and craft
findings, resolves exact excerpts server-side, and pins a three-dimension scene
craft rubric separately from hard compliance gates. Canonical artifacts remain
compatible; no model is promoted and no canary is started. Outcome calibration
and live semantic verification remain pending. See ADR 0010 and
`docs/benchmark_reports/step-19-31b-transfer-v29-corrections-2026-09-09.md`.

Prompt contract v30 (graph v7) specialized the critic schema to the exact
approved assignment: unassigned POV exposes only aligned status, and assignment
findings expose only populated anchors. Prompts, budgets, retries and manuscript
validation rules are unchanged. See [ADR 0012](docs/adr/0012-assignment-bound-critic-schema.md).

Prompt v31 / graph v8 gives writer and critic the same version-bound repair
tests and requires current-evidence met/unmet assessments on revision. Unmet hard
repairs remain blocking. Context projections replace duplicated review/scene
prose; retry and revision limits remain unchanged. Successful and failed repair
assessments are diagnostic evidence, not proof of literary correctness. See
[ADR 0013](docs/adr/0013-revision-acceptance-tests.md).

Prompt v32 / graph v9 adds focused terminal adjudication for disputed
POV and scene-assignment findings. It shares the existing single adjudication
allowance with continuity; uncertain or upheld findings still block, and neither
path can bypass competing hard review gates. Original critiques and exact
adjudication decisions remain inspectable. Ordinary prompts and production
limits are unchanged. See [ADR 0014](docs/adr/0014-bounded-critic-adjudication.md).

Prompt v33 / graph v9 distinguishes incompatible assertions from later
story development. Timeline claims bind events to their time; state claims identify
their update scene; administrative thread labels cannot supply contradictions.
History and explicit constraints remain binding. Continuity instructions are
shorter, and budgets/retries/revision limits are unchanged. Restart diagnostics
also close interrupted calls with an explicit unknown provider outcome. Offline
checks passed; live semantic validation remains pending. See
[ADR 0015](docs/adr/0015-scoped-continuity-development.md).

Prompt v34 / graph v9 separates active continuity rechecks from historical
findings and removes duplicate requirement-coverage fields. Gap summaries come
from the coverage assessment; exact evidence and existing blocking rules remain
mandatory. Response errors point to the model's keyed coverage fields. Matched
requests are shorter, with no increase in retries or limits. Two frozen-input
Cloud probes validated on their first attempts, but each retained a blocking
finding; semantic judgment and full-story recovery remain unqualified. See
[ADR 0018](docs/adr/0018-current-continuity-rechecks-and-compact-coverage.md).

Prompt v35 / graph v9 applies the changed-evidence guard to inactive
historical allegations as well as new finding IDs. Continuity guidance requires
consideration of adjacent explanations and other counterevidence. Matched
requests are shorter; production limits and writer/critic instructions remain
unchanged. Offline regression checks pass. Four live probes validated and both
injected contradictions remained blocking, but the original scenes still block;
semantic recovery and full-story qualification remain unestablished. See
[ADR 0019](docs/adr/0019-inactive-continuity-recurrence-and-counterevidence.md).

Prompt v36 / graph v9 omits obsolete repair advice from inactive
historical findings in the continuity supervisor's request, while preserving
their identities and complete persisted history. Active repairs, canonical
evidence and validation gates remain unchanged. Four live probes validated;
002 still blocks and 010 clears on one call despite having no history affected
by this change. Semantic recovery remains unestablished. See
[ADR 0020](docs/adr/0020-inactive-review-advice-projection.md).

Prompt v37 / graph v9 gives the existing writer and critic a shared
current endpoint and next-scene reservation from exact approved artifact versions.
It replaces global plot detail in their scoped requests and retains the existing
assignment gate. Five isolated Cloud critic probes validated, but the original
premature verification still passed. The shared context is implemented; improved
overrun detection and writer behavior remain unqualified. See
[ADR 0021](docs/adr/0021-shared-scene-boundary.md) and the
[probe report](docs/benchmark_reports/scene-boundary-v37-2026-10-08.md).

Prompt v38 / graph v9 requires an evidence-backed boundary comparison
inside the existing critic response and retains it in invocation/probe diagnostics.
Malformed comparisons use bounded review repair; reported overruns become blocking
assignment issues. Five live probes validated, but the original overrun still
passed. Its comparison acknowledges early verification and permits it as a general
match preceding a particular secret flourish. This exposes the model's stated
interpretation; improved detection remains unqualified. See
[ADR 0022](docs/adr/0022-required-critic-boundary-comparison.md) and the
[probe report](docs/benchmark_reports/critic-boundary-v38-2026-10-08.md).

Prompt v39 / graph v9 makes the current endpoint independently binding:
retaining a more specific later detail does not authorize an earlier result.
Writer and critic share the policy; reported overruns can now block even without
a next reservation. Seven live probes validated, but the original overrun still
passes while being described as preliminary verification. The five legitimate
progress controls pass and the missing-turn control still blocks. Improved
semantic detection remains unqualified. See
[ADR 0023](docs/adr/0023-binding-current-scene-endpoint.md) and the
[probe report](docs/benchmark_reports/binding-endpoint-v39-2026-10-08.md).

The October 9 controlled reservation comparison leaves production at v39.
The original overrun passes under three paired seeds both with and without the
explicit next-scene reservation. Removing it changes the explanation but does
not recover detection; broader story guidance remains a possible influence.
The inconclusive and authorized-verification controls pass, and the missing-turn
control blocks in both conditions. See the
[comparison report](docs/benchmark_reports/reservation-context-comparison-2026-10-09.md).

The subsequent broader-context comparison also leaves production at v39.
Removing broader Blueprint guidance while retaining the complete current scene
plan does not recover detection: the original overrun passes under all three
paired seeds in both conditions, with all twelve reviews valid on their first
calls. One reduced-context review restates the assigned decision as completed
verification. Endpoint interpretation remains unresolved. See the
[broader-context report](docs/benchmark_reports/broader-context-comparison-2026-10-09.md).

The explicit-endpoint comparison retains full story context and production v39.
Adding a synthetic requirement that no handwriting match is established by scene
end makes the original overrun require revision under all three seeds; original
decision wording and authorized verification still pass. Inconclusive action
remains allowed and the missing turn still blocks. All twelve first calls
validate, but positive detections produce duplicate blocking issues and writer
repair remains untested. See the
[explicit-endpoint report](docs/benchmark_reports/explicit-endpoint-comparison-2026-10-09.md).

Production contract v40 / graph v9 consolidates boundary and assignment
reports that share an anchor and exact evidence handles into one blocker,
preserving both assessments and repairs. Independent findings remain intact.
Three isolated writer/critic pairs under the explicit synthetic endpoint yield
two accepted repairs and one unresolved match/authenticity ambiguity; the unchanged
control still blocks. Two critic reviews require evidence-format retries. Unmet
historical repair checks can still repeat current findings through a separate
route. See [ADR 0024](docs/adr/0024-consolidated-scene-overrun-reporting.md) and the
[writer-repair report](docs/benchmark_reports/consolidated-overrun-writer-repair-2026-10-09.md).

Production contract v41 / graph v9 adds explicit links between current
findings and original repair tests. Valid links preserve one original obligation
with current evidence; independent findings remain separate. The unchanged-draft
probe now retains two original repairs instead of four repeated issues. Of five
live critic probes, four validate; one supplies invalid links on met checks on
both attempts. A missing-turn control notices the omission without reporting a
separate repair, and an ambiguous saved revision changes from REVISE to PASS.
The 28 focused cases and other quality gates pass, but the final full Python
suite has 737 passes and one recurring worker shutdown failure. Candidate
verification and reviewer qualification remain open. See
[ADR 0025](docs/adr/0025-linked-historical-repair-findings.md) and the
[v41 diagnostic report](docs/benchmark_reports/linked-repair-findings-v41-2026-10-09.md).

Production contract v42 / graph v9 separates met/unmet repair schema
alternatives: satisfied repairs require empty current-finding links. The critic
must report an independent missing turn separately and keep original repair
assessments tied to their original claims. The worker cleanup race is reproduced
locally and corrected by joining specialist persistence before workflow closure,
including repeated cancellation. A separate SQLite stop-command stall is fixed
by keeping generic control-store writes off the event loop. Six saved responses
replay unchanged. All 758 Python tests and the other local quality gates pass.
The approved five-case diagnostic uses six calls: satisfied repairs now have
valid empty links and the missing turn is reported independently, but also as a
duplicate plot issue. The unchanged control fails both attempts through
incompatible original-repair links. Reviewer reliability and Step 19 acceptance
remain open. See
[ADR 0026](docs/adr/0026-durable-worker-cancellation-cleanup.md),
[ADR 0027](docs/adr/0027-satisfied-repair-schema-and-independent-findings.md) and the
[v42 implementation report](docs/benchmark_reports/worker-cleanup-critic-v42-2026-10-09.md).

Production contract v43 / graph v9 constrains each original repair's
eligible links by category, severity and populated scene assignment. Generic
issues explicitly identify whether they repeat a current assignment finding;
declared repetitions consolidate with their text, evidence and repair advice
preserved. Independent issues and original repair identities remain separate.
The 26 new local cases cover eligibility, rejection, consolidation, audit and
persisted repair propagation. All 784 Python tests and other local quality gates
pass. The approved five-case diagnostic uses six calls: the missing turn now
creates one repair instead of two and three saved revisions pass. The unchanged
control still fails both attempts through invalid restatement metadata, with
further link-coverage and category errors isolated offline. Reviewer qualification
remains open. See
[ADR 0028](docs/adr/0028-eligible-repair-links-and-assignment-restatements.md) and the
[v43 report](docs/benchmark_reports/eligible-repair-links-v43-2026-10-10.md).

Production contract v44 / graph v9 made nonblocking restatement
references null-only and gives critic structural retries precise, version-bound
link corrections. Rejected allegations remain excluded from retry input. The
two saved v43 failures receive the missing reference/category/route information
while all four valid responses materialize identically. The 22 new local cases
include persisted retry propagation with no extra writer call. The approved five
probes used eight calls: four valid reviews and one failed unchanged control.
Both missing boundary links were corrected on retry, but the unchanged retry
introduced an invalid reference. The ambiguous revision recovered structurally
while retaining a generic pacing duplicate. Reviewer qualification remains open.
All 806 Python tests and final local quality gates pass; the report
retains an initial frontend worker startup timeout before the passing rerun. See
[ADR 0029](docs/adr/0029-severity-bound-restatements-and-precise-retries.md) and the
[v44 report](docs/benchmark_reports/restatement-retries-v44-2026-10-10.md).

Production contract v45 / graph v9 requires each generic critic issue to
compare its claim and remedy with reported assignment findings. Independent
craft must explain the separate defect that survives the assignment correction;
declared repetitions at any severity consolidate without losing advice or source
severity in the audit. Original repair identities remain separate. The 23 new
regressions include durable propagation of distinct assignment and craft repairs.
Saved v44 responses and labeled offline annotations exercise both paths. The five
approved live probes used six calls: four valid reviews and one failed unchanged
control. That control recognized repetition, but its malformed comparison was
reclassified during retry and still failed. All valid responses had no generic
issues; the missing-turn control gained an additional outcome complaint. Live
semantic performance remains unqualified.
All 829 Python tests, 11 frontend tests and final quality gates pass.
See [ADR 0030](docs/adr/0030-explicit-assignment-and-craft-comparison.md) and the
[v45 report](docs/benchmark_reports/claim-comparison-v45-2026-10-10.md).

Production contract v46 / graph v9 preserves structurally valid critic
classification choices during a review-format retry. Bounded metadata identifies
category, severity, exact current evidence and reference counts; runtime validation
rejects silent reclassification, dropping or duplicating retained complaints.
Reordering is allowed. Rejected allegation prose is not replayed, original repair
IDs stay unchanged, and retention does not establish semantic correctness.
Initial requests are unchanged. Local replay preserves four valid v45 reviews
and rejects its retry's reclassification even when comparison coverage is fixed.
All three approved controlled retries preserved classification and corrected the
comparison, but failed after linking an original repair to a generic complaint
already consolidated into an assignment finding. Offline one-field corrections
isolate that failure without counting it as live success. All 862 Python tests,
11 frontend tests and required quality gates pass.
See [ADR 0031](docs/adr/0031-preserve-critic-classification-during-structural-repair.md)
and the [v46 report](docs/benchmark_reports/retry-classification-v46-2026-10-10.md).

Production contract v47 / graph v9 allows only independent craft issues
to select an original craft `repair_test_id`. Schema alternatives bind that choice
to null assignment classification and exact category/severity. Original craft
checks require empty link arrays; consolidated complaints cannot be separate
repair links. Runtime validation rejects invalid links before translating explicit
ownership into internal routes, preserving original obligations and evidence.
Canonical artifacts and writer inputs are unchanged. The 22 new regressions and
saved-response replays cover exclusion and legitimate independent links. All three
approved controlled retries exclude the invalid link and retain classification;
two fully validate with the same two original repairs and no new targets. One
still returns its comparison as text instead of the required object.
See [ADR 0032](docs/adr/0032-independent-craft-owns-original-repair-links.md) and the
[v47 report](docs/benchmark_reports/independent-repair-links-v47-2026-10-10.md).

Production contract v48 / graph v9 restates the required comparison object
in structural retries: `finding_refs` is a distinct-reference array and
`assessment` is bounded nonblank text. The targeted directive includes the exact
shape derived from the existing schema, limited to reported assignment references.
Classification retention, repair-link restrictions and retry allowances are
unchanged. Eight local regressions and saved-response replays pass. All three
approved controlled retries validate with correct comparison objects, retained
classification and exactly the two original repairs without duplicates. See the
[v48 report](docs/benchmark_reports/comparison-shape-v48-2026-10-10.md).

Production contract v54 / graph v9 asks the existing critic to retain met
for completely fulfilled obligations and keep optional craft preferences outside
mandatory repairs. Optional preferences alone should produce pass; genuine
independent craft defects can still warrant revision. This extends the v49-v53
mandatory-check, complete-fact, comparison and source-basis guidance without
changing validators, writer behavior, graph routing or retry policy 17. Local
tests cover instruction delivery and durable verdict-to-revision routing. The
approved 24-probe comparison completes in 25 calls: one optional-only judgment
now passes, but its summary remains inconsistent, five false blockers persist,
and both explicit-order controls regress to false passes. Correct native check
pairs fall from 19/24 to 17/24; the remedy is not qualified. See the
[v54 implementation and results](docs/benchmark_reports/compliance-craft-v54-2026-10-11.md).

A subsequent twenty-probe diagnostic holds v54 fixed. At both seeds, order-only
wording blocks reversed chronology, adding the causal waiver produces a false
pass, and separately stating required order and optional causation restores the
blocker. Repair advice still invents relationships in other cases, and one of six
exact historical requests changes judgment. This isolates a wording-sensitive
failure without qualifying a remedy. See the
[order/causation diagnostic](docs/benchmark_reports/order-causation-v54-2026-10-12.md).

Production contract v55 / graph v9 replaces the existing source-basis
and minimum-repair guidance with a slightly shorter rule pair. It asks the critic
to assess facts, order/immediacy and causation separately, scope permissions to
the named relationship, and carry those distinctions into repairs. Complete-fact
met, optional craft guidance, schemas, validation and retry policy 17 remain
unchanged. All local checks pass. The approved twenty-probe comparison completes
in twenty-one calls: both causal-waiver false passes are corrected, and final
native pairs improve from 16/20 to 19/20. First-review pairs are 18/20; one gain
depends on a structural retry. A false blocker and excessive repair conditions
remain, so the remedy is not qualified. See the
[v55 implementation and results](docs/benchmark_reports/relationship-scope-v55-2026-10-12.md).

The v57 candidate starts from retained v55; the rejected v56 prompt change is not
included. The critic must list every mandatory assignment repair condition with
exact source citations and a support assessment, including linked restatements.
Validation checks complete repair-text coverage, source versions and exact
quotations. Invocation audits preserve the records; citation validity does not
prove semantic support. The v55 meaning of met and relationship guidance stay
unchanged. All 998 Python tests, strict type checks and frontend checks/build pass.
The approved twenty-probe comparison completes in thirty calls. Raw assignment
pairs match all twenty cases, but only ten reviews validate: every repair-bearing
review fails exact text coverage on both attempts. All 41 supplied citations
resolve; separate advice still adds unsupported conditions. Keep main at v55;
the candidate is not qualified. The next recommendation is to render mandatory
advice from one authoritative condition list instead of asking the model to
write matching advice twice. This would establish coverage, not semantic support.
See [ADR 0034](docs/adr/0034-traceable-assignment-repair-conditions.md) and the
[v57 implementation and results](docs/benchmark_reports/repair-condition-sources-v57-2026-10-12.md).

The v58 candidate makes structured conditions the single authored source of
mandatory assignment advice. The application renders existing recommendation
fields from those conditions and rejects separately authored assignment advice,
including linked generic additions. V55's meaning of met is unchanged. Source
traceability remains distinct from semantic support. Local verification and a
frozen twenty-case comparison are tracked in
[ADR 0035](docs/adr/0035-rendered-assignment-repair-advice.md) and the
[v58 report](docs/benchmark_reports/rendered-repair-advice-v58-2026-10-13.md).
All 1,010 Python tests and required lint/type/frontend checks and build pass.
The approved twenty-probe run uses twenty-two calls: eighteen reviews validate,
including eight native repairs, and all twenty first/final raw assignment pairs
match the controls. Both missing-facts cases still fail around repeated generic
criticism. Main remains at v55; v58 is not qualified for promotion.

The v59 candidate gives each native assignment finding one condition set.
Declared generic restatements reuse the validated finding's rendered advice;
their explanations and evidence survive without duplicating writer repairs.
The complete v55 meaning of met remains unchanged. All twenty saved v58 first
responses now validate locally, including the two formerly rejected missing-facts
reviews. The approved twenty-probe comparison finishes in 21 calls: nineteen
first reviews and all twenty final reviews validate, with all assignment pairs
matching the controls. Four accepted generic repetitions share native conditions
without duplicate repairs. Source citations resolve, but some explanatory prose
still conflates order and causation. The focused contract passes this matrix;
writer and broader semantic qualification remain open. Main stays v55. See
[ADR 0036](docs/adr/0036-shared-consolidated-repair-conditions.md) and the
[v59 report](docs/benchmark_reports/shared-repair-conditions-v59-2026-10-13.md).

After that comparison, v59 was merged to main at `72bed6f`. The
[fixed-v59 writer repair experiment](docs/benchmark_reports/writer-repairs-v59-2026-10-14.md)
completed fifteen approved calls with production unchanged. All six repairs pass
their critic reviews, and the three controls behave as expected. Existing facts
and indirect endings are preserved, but both missing-decision repairs complete
entry beyond the threshold and the critic permits it. Endpoint preservation remains
open. All 34 relevant local tests pass; the recorded-rate estimate is USD 0.03743416,
with actual charges unknown. See the report for inspection details and limitations.

The [fixed-v59 endpoint wording comparison](docs/benchmark_reports/endpoint-wording-v59-2026-10-14.md)
completed in 24 calls with no retries: all twenty declared boundary controls
matched. Entry passed under original threshold wording and explicit permission,
but all four explicit outside-at-end violations required revision. Decisions and
original repairs stayed met in all 24 reviews. Production stays v59; 45 relevant
local tests pass. The recorded-rate estimate is USD 0.08499880, with actual charges
unknown. That comparison did not test writer repair of the explicit boundary defects.

The [fixed-v59 outside-boundary writer repair test](docs/benchmark_reports/outside-boundary-repairs-v59-2026-10-14.md)
completed in thirteen calls: four writers repair the boundary by changing only the
final sentence; all four follow-up critics and four outside controls pass. One
critic requires its existing retry to correct a repair ID. Every generated ending
uses explicit decision narration, so writer preservation of an independently valid
indirect expression remains open. Production stays v59; 45 relevant tests pass.
The recorded-rate estimate is USD 0.03843890, with actual charges unknown.

The [fixed-v59 indirect-decision preservation test](docs/benchmark_reports/indirect-decision-preservation-v59-2026-10-14.md)
completed eight probes in eight calls. Both writers remove the separate forbidden
entry but also rewrite an already valid final sentence into more explicit intention;
deletion-only preservation is 0/2. Both unchanged indirect controls and both revised
drafts pass. Facts and preparatory actions remain intact. Production stays v59;
45 relevant tests pass. Recorded-rate estimate: USD 0.02457922, actual charges unknown.
The next focused target is writer preservation during a sufficient deletion-only repair.

The [v60 writer preservation clarification](docs/benchmark_reports/writer-minimal-repair-v60-2026-10-14.md)
adds one compact paragraph allowing deletion as a complete repair while preserving
already fulfilled expression. Critic instructions and gates remain unchanged.
All twelve approved probes validated on their first calls. Neither preservation
repair was deletion-only (0/2, unchanged from v59); both again replaced the accepted
last sentence with an explicit decision. Both genuinely missing decisions were
repaired correctly while remaining outside. The candidate has not demonstrated a
preservation benefit and is not promoted; main remains v59. Recorded-rate estimate:
USD 0.03352928, actual charges unknown. The next diagnostic target is the influence
of an already satisfied historical decision complaint in the writer's context.

The [fixed-v59 writer-history diagnostic](docs/benchmark_reports/writer-satisfied-history-v59-2026-10-14.md)
completed all twelve probes in twelve first-attempt-valid calls. Deletion-only
preservation remained 0/2 with full history and 0/2 with the satisfied decision
complaint omitted. Both missing-decision controls repaired the genuinely unmet
outcome; all six full-history critics passed. Production and main stay v59. Usage
estimate: USD 0.02911740 at recorded October 8 rates; actual charges remain unknown.
The next diagnostic target is the current boundary advice asking to restore an
already met outcome along with the violated exit state.

The [fixed-v59 boundary-advice diagnostic](docs/benchmark_reports/writer-boundary-advice-v59-2026-10-15.md)
completed all fourteen probes in fourteen first-attempt-valid calls. Deletion-only
preservation remained 0/2 with current advice and 0/2 with endpoint-only advice;
all four writers added explicit decision wording. Both mixed missing-decision/entry
controls repaired both defects, and all six unchanged post-critics passed. Production
and main stay v59. Local fixtures and 45 focused regressions pass. Recorded-rate usage
estimate: USD 0.03589308; actual charges remain unknown. The next diagnostic target
is exposing the latest review's met requirements and cited current passages to the
writer, while keeping genuinely unmet requirements repairable.

The [fixed-v59 fulfilled-evidence diagnostic](docs/benchmark_reports/writer-fulfilled-evidence-v59-2026-10-15.md)
completed all twelve probes in twelve first-attempt-valid calls. Adding the latest
review's met checks and cited current passages produced exact deletion-only repair
in 2/2 cases, versus 0/2 with current context. Both missing-decision/entry controls
repaired both defects; all six unchanged critics passed. Local checks and 45 focused
regressions pass. Recorded-rate usage estimate: USD 0.02947416, actual charges unknown.
Production and main remain v59. The next test is transfer to another scene before
proposing production integration of this positive-evidence handoff.

The [fixed-v59 evidence transfer diagnostic](docs/benchmark_reports/writer-evidence-transfer-v59-2026-10-15.md)
completed after six first-attempt-valid critic calls on OH-V01-002. Both baselines
accepted the indirect decision; all four overrun reviews marked that decision unmet
because the later endpoint was exceeded. Both missing-date controls detected their
genuine defect. The gates skipped all twelve dependent writer/post-critic probes,
so transfer of the writer treatment remains unmeasured. Local checks and 45 focused
regressions pass. Recorded-rate usage estimate: USD 0.01951168; actual charges unknown.
Production remains v59. The next target is separating native requirement fulfillment
from boundary compliance while preserving both necessary blockers and valid evidence.

The [fixed-v59 fulfillment-scope diagnostic](docs/benchmark_reports/critic-fulfillment-scope-v59-2026-10-15.md)
completed all sixteen probes in sixteen first-attempt-valid calls. The clarification
did not improve the disputed classification: fulfilled decisions stayed met in 0/4
overrun cases in either arm. Both arms blocked all overruns, accepted valid baselines,
and detected genuinely missing dates and decisions. Local fixtures, six historical
replays and 45 focused regressions pass. Recorded-rate usage estimate: USD 0.05109744;
actual charges unknown. Production remains v59. Do not promote the candidate guidance;
the next target is requiring each unmet check to identify the failed part of its own
exact assigned requirement while endpoint violations remain separately blocking.

The [fixed-v59 failed-clause diagnostic](docs/benchmark_reports/critic-failed-clause-v59-2026-10-15.md)
completed sixteen probes in seventeen calls, including one structural link retry.
Fulfilled decisions stayed met while the overrun was blocked in 3/4 experimental
reviews versus 0/4 under ordinary v59. Both arms accepted valid baselines and detected
both negative controls at both seeds. One experimental claim has correct source
and evidence references but still treats a later match as contradicting the prior
decision. Twenty mock calls, sixteen historical replays and 45 focused regressions
pass. Recorded-rate usage estimate: USD 0.05645612; actual charges unknown. Keep
production v59. Next, distinguish a required event from an explicit terminal condition
in a controlled wording comparison; writer transfer remains unqualified.

The [fixed event-versus-terminal diagnostic](docs/benchmark_reports/critic-event-terminal-v59-2026-10-15.md)
completed sixteen probes in eighteen calls, including two structural link retries.
All four paired overruns retain a met decision under event wording and fail the
own no-match clause under terminal wording; both retain the boundary blocker.
Both negative controls and valid baselines are correctly classified. Terminal
reviews do not positively certify the fulfilled decision, and three of four final
date repairs omit explicit character realization. Local checks, seventeen historical
replays and 45 focused regressions pass. Usage estimate: USD 0.06213036 at recorded
rates; actual charges unknown. Production stays v59. Next, test actual writer
preservation and complete repairs under the explicit event-scoped assignment.

The [gated event-scope writer-evidence test](docs/benchmark_reports/writer-event-evidence-v59-2026-10-15.md)
completed sixteen probes in sixteen calls, with no retries. Evidence-assisted
overrun repairs are deletion-only in 2/2 cases; current-context repairs preserve the
decision but add verification language in 2/2. Both date-plus-realization and
missing-decision controls are fully repaired at both seeds. All eight post critics
pass; all six existing indirect verification passages remain verbatim. Twenty-four
no-network mock calls and 45 focused regressions pass. Usage estimate: USD 0.03741088
at recorded rates; actual charges unknown. Production v59 and the failed-clause
diagnostic remain fixed. Next, test necessary edits within a cited fulfillment
passage that also contains the defect.

The [preservation-exception diagnostic](docs/benchmark_reports/writer-preservation-exception-v59-2026-10-15.md)
completed eighteen probes in nineteen calls, including one structural retry.
Both evidence-assisted writers repair the defect inside the cited passage while
retaining the decision; both current writers succeed too. Neither arm is clause-only.
Both genuinely missing decisions are repaired, all six date realizations remain
intact and all six post reviews pass. Twenty-seven no-network mock calls, sixteen
historical replays and 45 focused regressions pass. Usage estimate: USD 0.04859624
at recorded rates; actual charges unknown. Production v59 and both diagnostic
components remain fixed. Next, examine a small production handoff of version-bound
fulfillment evidence while keeping the critic diagnostic separate.

The [production handoff examination](docs/handoffs/fulfillment-evidence-production-design-2026-10-15.md)
identifies existing successful critic audits as the source for an optional writer
fulfillment packet. The proposal validates exact draft, assignment and shared canon,
preserves all mandatory repairs, and pins the packet for retry/replay. All six saved
fulfillment records reconstruct exactly from the inspected audits and catalogs.
This is a design only: production remains v59, the critic diagnostic stays separate,
and no new model calls or production integration were performed.

Benchmark word-count ranges are advisory creative targets. New outputs persist a
non-gating adherence measurement with the target, actual count, status, and word
deviation. Automatic completion reflects a finished, non-truncated document,
while requested short-prose format remains a human hard-gate judgment; merely
falling outside the preferred range cannot fail either gate.

The v0.1 target is deliberately narrow: short prose fiction, local-first
storage, optional local/cloud/hybrid inference, and one mandatory story
blueprint approval before autonomous drafting.

## Source of truth

- [`open_hollywood_future.md`](open_hollywood_future.md) describes the product
  vision and the distinction between Open Hollywood and SammyAI.
- [`open_hollywood_bible/`](open_hollywood_bible/) contains the accepted product,
  architecture, workflow, evaluation, and UI guidance.
- [`open_hollywood_bible/step_by_step_implementation.md`](open_hollywood_bible/step_by_step_implementation.md)
  is the authoritative implementation progress tracker.
- [`docs/adr/`](docs/adr/) records accepted architecture decisions.

## Toolchain

- Python 3.13
- uv 0.11.28+
- Node.js 24 LTS
- pnpm 11.12.0+

Versions are pinned in `.python-version`, `.node-version`, `pyproject.toml`,
and `package.json` where appropriate.

## Repository layout

```text
apps/          Deployable API, worker, web, and desktop applications
engine/        Provider-neutral creative workflow and domain engine
packages/      Shared TypeScript contracts and UI components
migrations/    Database migrations
tests/         Cross-package, integration, evaluation, and legacy fixtures
docs/          Architecture decisions and technical documentation
images/        Open Hollywood brand assets
```

## Open the read-only archive viewer

With the workspace dependencies installed, run `pnpm build` from the repository
root once and after web client updates. Start the viewer from that directory.

```powershell
uv run --extra api python -m scripts.open_archive
```

Open the printed loopback URL in a browser. The default opens the registered
Q008 archive. Under **Benchmark OH-V01-001 — cloud**, select **Critique — scene_1**
v2 or **The Pristine Lure** (Scene Draft) v1, then **View saved assessment**.
Both open the same saved delivery.

For **The Impossible Card**, start the Q013 archive.

```powershell
uv run --extra api python -m scripts.open_archive --workspace q013
```

Open the printed URL and select **Benchmark OH-V01-002 — cloud**. Choose
**Critique — scene_1** v3 or **The Impossible Card** (Scene Draft) v1, then
**View saved assessment**. Both selections open one Q013 assessment and share
its original generation usage.

Use `--workspace ordinary` for the registered ordinary workspace. In any mode,
`--port` selects a loopback port. Press **Enter** or **Ctrl+C** in the launcher
terminal to stop the server and remove its temporary navigation snapshot.
Each mode requires its original local registration. Navigation reflects saved
rows at launch. Assessment and provenance lookups recheck their sources on
demand. The viewer runs independently of the workflow worker and Vite server.
[Three-mode launcher verification](docs/handoffs/q013-read-only-archive-launcher-2026-11-22.md)

## Development

Run every command in this section from the repository root. Install the pinned
Python and JavaScript dependencies:

```powershell
uv sync --extra api
pnpm install
```

The uv workspace installs `open_hollywood_engine`, `open_hollywood_api`, and
`open_hollywood_worker` as editable local packages. No `PYTHONPATH`
configuration or Uvicorn `--app-dir` option is required.

Create or upgrade the local SQLite database before starting the API. The
default database is `./data/open_hollywood.db`:

```powershell
uv run alembic upgrade head
```

Then start the worker-composed API and web client in separate terminals.

Terminal 1 — API + workflow worker:

```powershell
uv run --extra api uvicorn open_hollywood_worker.app:app --reload
```

Terminal 2 — web client:

```powershell
pnpm --filter @open-hollywood/web dev
```

Open `http://127.0.0.1:5173`. The API health endpoint is
`http://127.0.0.1:8000/api/v1/health`, and its interactive documentation is at
`http://127.0.0.1:8000/docs`.

`open_hollywood_api.app:app` remains available for API-only contract and storage
development, but it intentionally has no workflow executor. Use the
worker-composed command above for browser story execution and run controls.

The defaults require no environment variables. To use another database, set
its path in the API terminal before running Alembic and Uvicorn:

```powershell
$env:OPEN_HOLLYWOOD_DB_PATH = "C:\path\to\open_hollywood.db"
uv run alembic upgrade head
uv run --extra api uvicorn open_hollywood_worker.app:app --reload
```

To use an API origin other than `http://127.0.0.1:8000`, set the client
variable before starting Vite:

```powershell
$env:VITE_API_URL = "http://127.0.0.1:8000"
pnpm --filter @open-hollywood/web dev
```

Local Ollama must be running only when using local models. Direct Ollama Cloud
catalog discovery additionally reads `OLLAMA_API_KEY` from the API process
environment; credentials must never be written to project files.

OpenAI is also available in the Cloud and Hybrid model dropdowns. The backend
resolves its runtime secret from `OPENAI_OH_KEY`; import an existing Windows User
value into the API terminal with
`$env:OPENAI_OH_KEY = [Environment]::GetEnvironmentVariable('OPENAI_OH_KEY', 'User')`
before starting the worker. Existing processes do not automatically inherit
new User environment values. No frontend credential or dotenv file is needed.
See [OpenAI setup and model switching](docs/openai-provider.md) for reviewed
model IDs, premium-model settings, catalog extensions, budgets and the synthetic
connectivity check. Existing selections and benchmark campaigns are unchanged.

When a project has three to eight complete, approved Scene Draft artifacts, its
workspace header enables Markdown, PDF, and DOCX downloads. The same downloads
are available from:

```text
GET /api/v1/projects/{project_id}/exports
GET /api/v1/projects/{project_id}/exports/{markdown|pdf|docx}
```

The manifest reports the exact immutable scene-version IDs used. A project
that does not yet form a complete, contiguous manuscript reports no available
formats, and a direct download attempt returns `409 Conflict`.

Choose **Read full draft** beside the exports to open a finished story in the
inspector. **Request a rewrite** accepts one to three whole-story or scene notes
and an optional detail to preserve. Read the resulting draft or use **Compare
drafts** to review the changes. **Keep as current draft** sets the default for
reading and export. Earlier drafts remain in the manuscript selector.

Highlight a passage within one scene to **Add a revision note**, **Keep my
wording**, or **Use this as an example**. Saving your wording creates a separate
draft immediately. Notes and examples stay with the selected draft and can be
chosen under **Request a rewrite**. Mark a direct edit that changes a story fact
to have its consequences checked in the next rewrite.

Choose **Revisit blueprint** in the full-draft reader to explore a different
direction from the manuscript on screen. **Open working blueprint** returns to
the familiar planning checkpoint without calling a model. You can read the
source and resume the working blueprint before approving. Approval starts a
full production with a new story bible. **Compare drafts** opens against the
source manuscript. The project keeps its current draft and default export
until you explicitly choose another.

At the checkpoint, expand **Possible blueprint conflicts** to compare the
wording of linked details. Pink underlines identify both sides when the check
finds opposing actions or different locations. **Opening to compare** highlights
excerpts from the keep instruction, source and planned entry. **Linked details
to review** highlights revised wording and leaves inherited details plain for
context. These checks can remain visible when the wording is intentional.
On a short screen, scroll through the details while
the decision buttons stay visible. **Expand checkpoint** uses the full middle
panel. **Restore checkpoint size** brings the story header and timeline back
and keeps the note you are writing. You can edit the proposed ending as well as the
beats and scene plans. In production, a partial or missed producer requirement
sends the scene back for repair within the existing budget. In **Compare
drafts**, quotation style and nonbreaking spaces are grouped under
**Typography only**, where both versions remain available.

In **Read full draft → Creative preferences**, save a craft note for later drafts
of this story or for one manuscript branch. Add a scene exception to skip the
note there or give the writer different guidance. You can also attach an
example to follow or avoid and say why. **Request a rewrite** shows the current
preferences. Give fresh notes or choose to use the saved preferences alone.
The reader shows the exact preference versions used for a finished rewrite.
**Retire** stops a preference from guiding future drafts and preserves its history.
See the [producer trial](open_hollywood_bible/producer_revision_plan.md#6-carry-creative-direction-across-later-rewrites).

Before starting a rewrite, choose whether the change affects wording or story
facts, then choose **Preview rewrite scope**. The preview explains which scenes
will carry forward, receive continuity checks or go to the writer. You can add
scenes or choose **Full redraft**. After production, open **Rewrite scope and
actual usage** in the draft reader to see what changed and what the pass cost.
A revisited blueprint also offers **Review production scope** before approval.
See the [two-pass trial](open_hollywood_bible/producer_revision_plan.md#7-reuse-unaffected-work-and-measure-the-result).

When a FastAPI route or response model changes, regenerate the shared SDK:

```powershell
pnpm contracts:generate
```

Inspect saved ordinary-critic reviews without a running model or daemon:

```powershell
uv run --extra api python scripts/review_evidence_export.py inventory --database data/open_hollywood.db
uv run --extra api python scripts/review_evidence_export.py export `
  --database data/open_hollywood.db `
  --invocation-id "REPLACE_WITH_EXACT_INVOCATION_UUID" `
  --output data/diagnostics/saved-review-evidence
```

Replace the invocation placeholder with an ID from the inventory. Repeat
`--invocation-id` for up to twelve distinct reviews. Inventory lists metadata
candidates; export validates their complete sources. The supported contract is
ordinary v61/schema-7 criticism in a matching graph-9/v61 run. Older, missing or
inconsistent records produce explicit non-results without model calls.

The read-only command writes local JSON, Markdown and a manifest to the selected
destination, preserving complete original reviews and separately labeled
application text comparisons. It compares each exact assignment field with all
of its selected evidence handles; matching text does not establish fulfillment
or literary quality. Original/revision correspondence remains unresolved. An
identical repeat verifies and reuses the destination; changed or partial output
is never overwritten. No prompts, database records, acceptance gates or writer
routes change. See [ADR 0038](docs/adr/0038-read-only-review-evidence-export.md).

Export the separately supported October 16 diagnostic-probe archive:

```powershell
uv run --extra api python scripts/probe_review_export.py `
  --archive data/diagnostics/production-fulfillment-v61-2026-10-16-live `
  --trial-id s19101-elara-clean-initial `
  --output data/diagnostics/probe-review-export
```

Repeat `--trial-id` for up to twelve distinct trials. The sibling prepared archive
must also be present. This command verifies the registered archive seals, retains
raw responses, normalized reviews and native audits, and writes an index plus
Markdown/JSON pairs. Synthetic context and absent production creators are explicit.
It rechecks sources before publication; changed or partial output is never
overwritten. The bundles contain unpublished source material and are local
operator artifacts. No database or model call is made. See
[ADR 0039](docs/adr/0039-diagnostic-probe-review-export.md) and the
[twelve-capture export report](docs/handoffs/reviewer-probe-export-results-2026-10-30.md).

The same command also supports seven explicitly qualified October 17 reviews:
four ordinary initials in `fulfillment-contrasts-v61-2026-10-17-live`, and the
ordinary craft-source review plus E0/E1 post-reviews in
`fulfillment-adjudication-edits-v61-2026-10-17-live`. Their sibling preparations
are required; the post-reviews also require the contrasts preparation/live pair
for their parent critique. Selection is limited to the seven IDs listed in the
[qualification report](docs/handoffs/oct17-intake-qualification-2026-11-12.md).
Archive trust is selected by pinned closure bytes; there is no CLI pin override.

Export the separately registered November 7 native B assessment captures:

```powershell
uv run --extra api python scripts/assessment_archive_export.py `
  --archive data/diagnostics/reviewer-bh-b-export-audit-v61-2026-11-07/captures `
  --trial-id BH-1-A-B-SC `
  --output data/diagnostics/native-assessment-export
```

Repeat `--trial-id` for one to twelve distinct B captures. This command requires
the immutable local archive snapshot from the previous B/H audit; it does not
read the current checkout as historical evidence. The CLI authenticates the
registered seal and complete source closure, then replays the native assessment
contracts without running archived programs, calling a model or opening a database.

Each selected capture has full-context JSON, literal Markdown and a separate
operator provenance/copy receipt. Original requests, finals, delivery and usage
remain intact; the receipt was absent from B model input. Missing scope evidence
stays visible. Structural checks do not establish factual support, edit necessity
or craft and cannot authorize a writer. Gold and scoring annotations are excluded.
An exact repeat reuses all files without writes; changed, partial or extra output
is refused. Incomplete/failed deliveries and incompatible archives are not admitted.
See [ADR 0046](docs/adr/0046-read-only-native-assessment-archive-export.md) and the
[twelve-capture verification report](docs/handoffs/native-assessment-export-2026-11-12.md).

The provider-neutral `evaluations.assessment_work` module now supplies read-only
work items and completion checks for diagnostic assessment. It retains full
context and whole selected statements, keeps declared relations together, and
requires every expected batch exactly once. Complete delivery or citation binding
does not grant factual support, edit necessity or writer permission. See
[ADR 0041](docs/adr/0041-read-only-assessment-work.md), the
[implementation record](docs/handoffs/assessment-work-integration-2026-11-02.md),
and the
[DeepSeek/Luna workload plan](docs/handoffs/reviewer-assessment-workload-frozen-plan-2026-11-02.md).
The plan requires separate live approval. This adds no production routing,
model-profile activation or database change.

The companion `evaluations.assessment_result` module binds one required response
slot per active claim and renders exact source locations alongside full context.
It retains raw delivery, rejects extra/missing claims and source-identity drift,
and supplies a derived receipt to the existing completion checks. Location binding
does not establish evidence adequacy or authorize a writer. See
[ADR 0042](docs/adr/0042-active-assessment-results-and-evidence-locations.md) and the
[integration record](docs/handoffs/assessment-result-integration-2026-11-03.md).
This is a read-only engine component; provider serialization and schema support
require separate verification. Production prompts and routing remain unchanged.

`evaluations.assessment_claim_scope` adds authored claim-scope declarations and a
literal audit display beside those components. It binds exact selections to
declared predicates, source authority, material qualifiers and evidence scope,
while exposing missing or conflicting declarations. It preserves complete context
and can display a native bound result without changing its schema or completion
behavior. Consistent declarations do not prove factual support, evidence adequacy,
editorial effect or edit necessity. There is no automatic scope extraction or
writer route. See [ADR 0043](docs/adr/0043-read-only-claim-scope-declarations.md)
and the [bounded integration record](docs/handoffs/assessment-claim-scope-integration-2026-11-05.md).

Prepare read-only ordinary-review assessment intake from the supported sources:

```powershell
uv run --extra api python scripts/assessment_intake.py probe `
  --archive data/diagnostics/production-fulfillment-v61-2026-10-16-live `
  --review-id s19101-elena-clean-initial `
  --output data/diagnostics/intake-inventory
```

Repeat `--review-id` for one to twelve distinct captures. For compatible saved
production reviews, use `saved --database data/open_hollywood.db` and exact
invocation IDs from the existing review-evidence inventory. The database adapter
uses the existing read-only export contract; incompatible records remain non-results.
The probe command supports the registered October 16 archive and the seven
qualified October 17 reviews described above. See
[ADR 0048](docs/adr/0048-oct17-probe-intake-contracts.md) for exact format and lineage rules.

The first command writes full-context review views and an empty `plan.json`.
Copy that plan outside the immutable output directory, identify its author, and
add explicit whole-field choices using the displayed field/statement identities
and source references. Each factual choice needs a native scope declaration and
work brief. Then repeat the command with `--plan PATH_TO_AUTHORED_PLAN` and a new
output directory. See the [intake guide and verification report](docs/handoffs/assessment-intake-integration-2026-11-12.md)
for the plan shape and limits.

Literal procedure claims require declared definition and performance scope.
Editorial, mixed and ambiguous claims remain visible holds. Pending work keeps
complete context and original provenance but contains no model request, assessment
result or writer permission. Exact repeats reuse every file without writes;
changed or partial output is refused. No inference or production routing changes.
See [ADR 0047](docs/adr/0047-read-only-ordinary-review-intake.md).

The [six-claim local completion rehearsal](docs/handoffs/assessment-completion-rehearsal-2026-11-12.md)
verifies intake through native result binding, completion and literal rendering
using explicitly authored responses. Its private bundles are rehearsal artifacts;
the registered B archive exporter does not admit arbitrary intake completions.
Complete delivery and citation binding leave evidence adequacy, factual support
and writer permission unqualified. The subsequent
[source-bound completion design](docs/handoffs/assessment-completion-design-2026-11-12.md)
and [ADR 0049](docs/adr/0049-source-bound-assessment-completion-publication.md)
define an authored-fixture publisher over registered probe sources, with exact
source/input binding and recomputed completion. The narrow authored publisher is
now implemented as described below. Authenticated model delivery needs a separately
qualified adapter. Live calls remain paused and the canary on hold.

### Read-only authored assessment completion

Prepare exact offline batch inputs from one compatible declared probe-intake member:

```powershell
uv run --extra api python scripts/assessment_completion.py prepare `
  --intake PATH_TO_INTAKE_BUNDLE/review-01.json `
  --output data/exports/authored-inputs-001
```

This authenticates the registered original archive, revalidates the saved intake
and writes full-context `input-NN.json` files, `submission.template.json` and a
preparation manifest. The template intentionally has blank `authored_by` and
`raw_final` fields and is not a valid submission yet. Copy it outside that immutable
directory, identify the local author and fill each existing batch's `raw_final`
with an authored JSON response matching that input's schema. Retain the generated
source pins, batch IDs and input digests. These are fixtures, not model responses.

```powershell
uv run --extra api python scripts/assessment_completion.py publish `
  --intake PATH_TO_INTAKE_BUNDLE/review-01.json `
  --submission PATH_TO_AUTHORED_SUBMISSION.json `
  --output data/exports/authored-completion-001
```

The command recomputes native binding and whole-work completion, then publishes
the exact intake, canonical submission, source receipt, full envelope, literal
Markdown view and manifest. All original holds/unselected fields remain visible.
Complete delivery and binding leave factual support, adequate evidence, editing
necessity and craft unassessed; writer permission remains false. No model call,
database access or workflow dispatch occurs.

Use new output directories outside the intake, source archives and submission.
Exact repeats verify and reuse every file without writes; stale sources, secret
content, linked/protected paths and partial/changed/extra output are refused.
An interrupted publication can leave a directory without a manifest; it is never
automatically repaired or deleted. Both commands emit summary-only status/errors.
Only authored fixtures over registered diagnostic-probe sources are supported;
saved database reviews and authenticated model deliveries are not admitted here.
See the [implementation and verification report](docs/handoffs/assessment-completion-publisher-2026-11-12.md)
and [submission schema](docs/contracts/assessment-authored-submission-1.schema.json).

The subsequent [six-delivery admission audit](docs/handoffs/assessment-delivery-admission-2026-11-12.md)
verified the selected saved B deliveries under their original archive contract.
None matches the current intake work. Reuse the existing native archive exporter;
broader delivery support first needs a prospective intake-bound request/terminal
contract. No model delivery can be attached by relabeling an authored submission.

The [intake-bound request/terminal design](docs/handoffs/assessment-request-terminal-design-2026-11-13.md)
now specifies that boundary, with separate source/presentation/endpoint/final hashes,
application-owned dispatch evidence, explicit failed terminals and honest unknown
usage. Three fixture-only schemas and a local prototype are verified against the
four existing intake works and authored failure scenarios. These are design
artifacts, not runnable provider requests. The subsequent
[tracked fixture implementation](docs/handoffs/assessment-terminal-integration-2026-11-13.md)
provides the local preparation and terminal-audit path below. Production prompts
remain unchanged, live calls paused and the canary on hold.

### Fixture request preparation and terminal audit

The [OpenAI mapping qualification](docs/handoffs/assessment-openai-mapping-2026-11-13.md)
adds a network-free request/response mapper and injected replay tests. It reuses
the production request serializer without changing its output, reproduces six
original saved deliveries, and keeps failures and unknown usage explicit. It does
not enable OpenAI in the synthetic fixture commands below. The separate
[intake-bound OpenAI rehearsal](docs/handoffs/assessment-openai-integration-2026-11-13.md)
integrates exact OpenAI-format requests with source authentication and a durable
injected-fixture journal through `scripts/assessment_openai_delivery.py`. Its
`prepare` command also requires explicit `--settings`; `capture-fixture` and `audit`
retain authored origin and zero live calls. The separate
[four-work smoke plan](docs/handoffs/assessment-openai-four-work-smoke-plan-2026-11-13.md)
qualifies real transport locally and freezes four counts/four generation attempts,
with no retries. `scripts/assessment_openai_smoke.py verify` and `audit` are read-only;
explicit live execution requires the approved plan hash and its fixed journal.
The approved [smoke execution](docs/handoffs/assessment-openai-four-work-smoke-results-2026-11-13.md)
stopped at the first count: 350,749 input tokens exceeded the frozen 272,000 cap.
One count, zero generation attempts and zero retries were used. The subsequent
[local payload audit](docs/handoffs/assessment-payload-resource-audit-2026-11-13.md)
verified reversible source/registry factoring and local provenance retention.
The [version-two diagnostic presentation](docs/handoffs/assessment-compact-presentation-2026-11-14.md)
now has a separate local export path. It retains full visible source texts and all
original claims/scope, with compact source locators and separately bound local
operator provenance. Existing OpenAI mapping and frozen version-one requests remain
unchanged. Further live calls remain paused; the closed plan cannot resume.
Existing fixture commands below stay fixture-only.

The [separate version-two OpenAI qualification](docs/handoffs/assessment-openai-compact-qualification-2026-11-14.md)
adds exact count/generation mapping, source-bound manifests and an injected-fixture
journal for the compact presentation. It retains the original work and response
schema. The exact local provenance file is bound to preparation and export, but
is absent from both endpoint bodies. No live runner or authorization is added.

```powershell
uv run --extra api python scripts/assessment_openai_compact_delivery.py prepare `
  --intake PATH_TO_INTAKE_BUNDLE/review-01.json `
  --presentation data/exports/compact-presentation-001 `
  --settings PATH_TO_EXPLICIT_REHEARSAL_SETTINGS.json `
  --run-id compact-local-001 --output data/exports/compact-requests-001

uv run --extra api python scripts/assessment_openai_compact_delivery.py capture-fixture `
  --intake PATH_TO_INTAKE_BUNDLE/review-01.json `
  --presentation data/exports/compact-presentation-001 `
  --preparation data/exports/compact-requests-001 `
  --fixtures PATH_TO_EXPLICIT_AUTHORED_FIXTURES.json `
  --output data/exports/compact-fixture-journal-001

uv run --extra api python scripts/assessment_openai_compact_delivery.py audit `
  --intake PATH_TO_INTAKE_BUNDLE/review-01.json `
  --presentation data/exports/compact-presentation-001 `
  --preparation data/exports/compact-requests-001 `
  --journal data/exports/compact-fixture-journal-001 `
  --output data/exports/compact-terminal-audit-001
```

The settings use the existing `assessment-openai-rehearsal-settings-1` contract;
the request set and journal have distinct version-two contracts. Populate the
exported fixture template explicitly; its empty responses are not runnable model
results. Exact preparation/audit repeats preserve bytes and mtimes. A journal is
one-shot, including an interrupted journal; audit it without retrying or repairing
it. Counts, usage and finals in this path remain authored fixtures, not billing or
model-quality evidence. Prepare a separately approved smoke before live use.

The [version-two four-work smoke plan](docs/handoffs/assessment-openai-compact-smoke-plan-2026-11-14.md)
uses a separate runner, exact compact-export bindings and a new one-shot journal.
It reserves four input counts before four generation attempts, with no retries.
The old smoke stays closed. Production prompts and the qualified version-two
messages/schema remain unchanged. The approved
[version-two execution](docs/handoffs/assessment-openai-compact-smoke-results-2026-11-14.md)
completed all four counts before four generations, with zero retries. Counts of
62,243–66,729 fit the reservation; all four works bind and complete. Inspection of
all six claims supports four returned supported judgments and two uncertainties
about unavailable future opening states. Known generation usage is 260,216 input
and 3,416 output tokens, including 2,045 reasoning tokens; the frozen conservative
estimate is $0.6847, with actual billing unknown. This qualifies delivery for these
works, not story quality or writer permission. The subsequent
[local regression and export audit](docs/handoffs/assessment-observed-handoff-audit-2026-11-14.md)
preserves all four deliveries and passes 97 scenario checks. Native binding/rendering
replays exactly; the full smoke audit preserves observed origin, terminal accounting
and intake dispositions that a bare receipt/view cannot carry. A separate
[observed-completion publisher](docs/handoffs/assessment-observed-completion-2026-11-14.md)
now admits this registered four-work run through the existing audit. It recomputes
whole-work binding/completion, checks accounting separately, and exports full intake
and terminal envelopes with native evidence views. Authored publication and B export
remain unchanged. All semantics stay unassessed and writer permission stays false.
Further calls are paused; canary remains on hold.

Publish the four saved observed completions locally (no provider or count calls):

```powershell
uv run --extra api python scripts/assessment_observed_completion.py `
  --source compact-smoke-2026-11-14 `
  --output data/exports/observed-completion-001
```

The source identifier selects fixed registered plan/audit digests and their original
journal, intakes, presentations and exact requests. No caller receipt, origin/trust
override or successful subset is accepted. Unknown cached usage and other accounting
holds refuse completion publication even when native binding is complete. The full
source audit remains the failure-evidence export. Publication creates 27 members
exclusively with the manifest last; exact reuse does not rewrite them. Its per-work
`completion.json` envelopes preserve held/unselected fields and terminal provenance
that native `view.md` projections alone do not carry. The original intake's pending
result/receipt placeholders stay null. See [ADR 0056](docs/adr/0056-observed-assessment-completion-publication.md).

Observed origin records application-owned local transport evidence, not a provider
signature or semantic qualification. Actual bills and original raw HTTP bytes are
unavailable. Local publication makes zero calls; the original four count/four
generation observations remain visible in the copied source audit.

The subsequent [fresh factual-claim admission](docs/handoffs/assessment-fresh-claim-admission-2026-11-15.md)
qualifies nine authored controls across three new scene families: three supported,
three contradicted and three with unavailable evidence. Complete sources, whole
claims, scope, gold and adequate-evidence criteria are retained locally; three
editorial summaries remain unselected. **286 tests pass**, plus lint, formatting
and strict type checks. These are authored controls, not new model observations.
Their native work remains `synthetic_fixture`; the saved-review intake and fixed
observed registration do not admit this source type. Next is local qualification of
an explicit authored-source integration before an end-to-end inference freeze.
Production prompts remain unchanged; live calls are paused and the canary is on hold.

The [explicit authored-source integration](docs/handoffs/assessment-authored-source-integration-2026-11-15.md)
now qualifies a separate registered source/presentation and fixture-completion path
for those three packets. All nine whole claims bind; full sources and unselected
summaries remain intact. **371 tests pass**, plus lint, formatting and strict types.
Source origin remains `authored_diagnostic`; fixture delivery remains `authored_fixture`.
The existing saved-review and observed-delivery paths are unchanged. Gold never
enters assessment input, and this local rehearsal grants no semantic or writer approval.

Use `scripts/assessment_authored_source.py prepare` or `publish-fixture` with
`--source fresh-claims-2026-11-15 --family F01` (also F02/F03) and a new `--output`.
Publication additionally requires `--submission` pointing to an explicitly authored
fixture outside the source archive. Exact reuse verifies without rewriting.
See [ADR 0057](docs/adr/0057-explicit-authored-assessment-sources.md) for the contract.
Next is local source-aware transport/journal qualification, followed by a separately
approved three-work smoke plan if ready. No live plan or budget is frozen.

The [authored-source OpenAI qualification](docs/handoffs/assessment-authored-openai-qualification-2026-11-15.md)
adds a separate exact mapping and durable injected-fixture journal for F01/F02/F03.
All three counts precede generation; every slot is audited, including pending and
undispatched slots. Complete, HTTP 500 and interrupted-generation rehearsals retain
full context, error evidence and nullable usage. All nine claims bind in the success
fixture; this is not model-performance evidence. **388 tests pass** (47 new/341
existing), plus lint, formatting and strict types. The CLI
`scripts/assessment_openai_authored_delivery.py` supports only local `prepare`,
`capture-fixture` and `audit`. See [ADR 0058](docs/adr/0058-authored-source-openai-fixture-journal.md).
The [authored three-work smoke plan](docs/handoffs/assessment-authored-three-work-smoke-plan-2026-11-15.md)
now qualifies that wrapper and its separate observed-delivery audit locally. It freezes
three input counts before three generations, no retries, over nine whole claims in
three fresh families. Sol/high; $1 conservative estimate per generation, $3 total.
Full context goes to both endpoints; gold stays operator-only. The separate CLI
`scripts/assessment_openai_authored_smoke.py` supports `verify`, `audit` and an
explicitly approved one-shot `run`. **52 new wrapper tests passed**, plus full-packet
injected rehearsals and existing regressions; see
[ADR 0059](docs/adr/0059-authored-three-work-observed-smoke.md). All-work delivery and
accounting clearance are required; native semantic/writer holds remain.

The [approved three-work smoke results](docs/handoffs/assessment-authored-three-work-smoke-results-2026-11-15.md)
record three counts followed by three generations, zero retries, all HTTP 200.
All nine whole-claim labels match frozen gold, with adequate evidence for all sixteen
material components on separate inspection. Generation usage: 35,134 input / 1,983
output tokens, including 801 reasoning tokens; conservative estimate **$0.107665**
within the $3 allowance, actual billing unknown. The read-only audit retains authored
source origin separately from observed delivery. The
[local regression and publication audit](docs/handoffs/assessment-authored-observed-handoff-2026-11-15.md)
preserves all three deliveries and verifies **78 local scenarios / 254 existing tests**.
The current smoke audit exports the observations correctly; the existing fixture
publisher and registered probe publisher correctly refuse this different source/delivery
combination. The separate
[registered observed-authored publisher](docs/handoffs/assessment-authored-observed-completion-2026-11-15.md)
now exports all three saved deliveries as 43 files, preserving full original sources,
exact requests, four usage counters and separate request-bound authority. It requires
complete observed delivery/accounting for all three works and leaves semantic,
editorial and craft status unassessed with writer permission false.

```powershell
uv run --extra api python scripts/assessment_authored_observed_completion.py `
  --source authored-smoke-2026-11-15 `
  --output data/exports/authored-observed-completion-001
```

Only this fixed registration is accepted; no caller receipts, origin overrides or
subsets. Exact repeats reuse bytes and mtimes; partial/conflicting exports remain
untouched. See [ADR 0060](docs/adr/0060-registered-authored-observed-completion.md).
The [seven-work consumer rehearsal](docs/handoffs/assessment-consumer-rehearsal-2026-11-19.md)
retains 63 recorded fields: 15 assessed claims, four existing holds and 44 unselected
fields. Model judgments, evidence obligations, accounting and semantic/editorial
status remain separate. None of the seven works has a qualified canonical production
review/artifact association; the local view preserves that absence.
The [tracked consumer exporter](docs/handoffs/assessment-consumer-export-2026-11-19.md)
authenticates either fixed publication, retains all original members and adds literal
JSON/Markdown views. Select one complete registration and a new destination:

```powershell
uv run --extra api python scripts/assessment_consumer.py `
  --source authored-smoke-2026-11-15 `
  --output data/diagnostics/consumer-authored-operator

uv run --extra api python scripts/assessment_consumer.py `
  --source compact-smoke-2026-11-14 `
  --output data/diagnostics/consumer-probe-operator
```

Both commands are local and read-only with respect to their sources. The 51-file authored
and 37-file probe exports retain held/unselected fields, complete context, separate
model judgments and unassessed semantic/editorial status. Unknown usage, failed/missing
work or changed sources refuse the complete export. Exact repeats reuse bytes/mtimes;
partial/conflicting output is never repaired. See
[ADR 0061](docs/adr/0061-registered-read-only-assessment-consumer.md).

The [production-association audit](docs/handoffs/assessment-production-association-2026-11-19.md)
verifies exact review/draft links for six historical production reviews, including
two older revision pairs. All six remain unsupported by the current v61 intake;
identity verification does not supply an assessment completion. The seven diagnostic
consumer works remain unassociated.

The [tracked association exporter](docs/handoffs/assessment-association-export-2026-11-19.md)
now verifies the sealed six-review archive, recomputes exact identity bindings and
exports a 23-file local bundle. Historical heads are explicitly as of capture;
unsupported contract and missing assessment remain separate from verified identity.

```powershell
uv run --extra api python scripts/production_association.py `
  --source production-association-2026-11-19 `
  --output data/diagnostics/production-association-operator
```

The complete registered archive must remain available. Nine original evidence files
are copied byte-exact; the remaining files supply records, literal views and the final
manifest. Exact reuse preserves bytes/mtimes; partial/conflicting output is refused.
The exporter never opens the current database or attaches diagnostic assessments.
See [ADR 0062](docs/adr/0062-read-only-production-review-associations.md).
The [workspace lookup qualification](docs/handoffs/assessment-workspace-lookup-2026-11-19.md)
now verifies all twelve exact review/draft selections through the existing application
read model and a shared read-only transaction. Local file registration and current-row
checks are separate from the historical database digest; unrelated commits and valid
new heads do not replace the selected version. Copied sources, changed provenance and
ambiguous selections are refused. See [ADR 0063](docs/adr/0063-registered-read-only-workspace-association-lookup.md).

This is a bounded local registration, not a portable workspace identity. Replaced or
restored databases need explicit requalification. Assessment eligibility remains false.
The [artifact provenance view](docs/handoffs/assessment-provenance-inspector-2026-11-19.md)
now shows the exact review/draft relationship for selected critiques and scene drafts,
including older versions. It hides stale results and provides explicit unavailable
states. Unsupported contract and missing assessment remain separate from verified
identity; no assessment completion is attached. Source details are optional read-only
text. See [ADR 0064](docs/adr/0064-read-only-artifact-provenance-inspector.md).
The [saved-review completion adapter](docs/handoffs/assessment-saved-review-adapter-2026-11-19.md)
replays the closed v61 workspace from the [local fixture qualification](docs/handoffs/assessment-production-intake-qualification-2026-11-19.md).
Use `prepare` to export its exact intake, source receipt and offline request, `audit` to
inspect its authored terminal evidence, and `publish` to export a bound fixture completion.
All three commands take a registered source name and an output directory.

```powershell
$reviewFixture = 'saved-v61-authored-2026-11-19'
uv run --extra api python scripts/saved_review_completion.py prepare --source $reviewFixture --output data/diagnostics/saved-review-inputs
uv run --extra api python scripts/saved_review_completion.py audit --source $reviewFixture --journal intent-only --output data/diagnostics/saved-review-intent
uv run --extra api python scripts/saved_review_completion.py publish --source $reviewFixture --journal complete --output data/diagnostics/saved-review-completion
```

The registration requires the private qualification archive. The default selection is the
original critique. Pass `--selection` with its full review or draft identity as JSON
to select an exact version explicitly. The `absent` and `intent-only` journal controls
produce incomplete audits. Only the bound `complete` fixture qualifies for publication.
The operator export records source integrity and delivery coverage. Story quality remains
unassessed. [ADR 0065](docs/adr/0065-read-only-saved-review-completion-adapter.md)

To inspect the OpenAI count and generation bodies for that same saved review, run
the [injected-response qualification](docs/handoffs/assessment-saved-review-openai-2026-11-19.md).
Capture takes a fresh journal directory. Audit or publish reads the existing journal.

```powershell
$fixtureJournal = 'data/diagnostics/saved-review-openai-fixture-journal'
uv run --extra api python scripts/saved_review_openai_fixture.py capture --scenario complete --journal $fixtureJournal
uv run --extra api python scripts/saved_review_openai_fixture.py publish --scenario complete --journal $fixtureJournal --output data/diagnostics/saved-review-openai-fixture-publication
```

Use `--selection` with the same exact artifact identity for capture and export.
The default selects the original critique. The `missing-terminal` and `count-rejected`
scenarios support read-only `audit` export. Every exchange uses an in-memory transport.

For the captured Gemma review, pass `--source saved-v61-q008-2026-11-20` and use
the critique or draft selection from its private registration workspace. Both
selections exercise the same factual claim. [Q008 qualification and replay instructions](docs/handoffs/assessment-saved-review-q008-qualification-2026-11-20.md)

To open the **observed Q008 delivery**, publish it to a local directory using either
exact selection. These commands use the private Q008 registration and closed smoke
journal. The second command reuses the first bundle with the same generation usage.

```powershell
$q008Selections = 'data/diagnostics/q008-downstream-2026-11-20'
$q008Output = 'data/diagnostics/q008-published'
uv run --extra api python -m scripts.publish_q008_completion --selection "$q008Selections/original_review.json" --output $q008Output
uv run --extra api python -m scripts.publish_q008_completion --selection "$q008Selections/reviewed_draft.json" --output $q008Output
```

Open `delivery.json` for the original request identity and usage, `evidence.md`
for the claim and cited passages, and `operator-score.json` for the separate
adjudication. [Publisher qualification and limits](docs/handoffs/q008-observed-publication-2026-11-21.md)

<a id="q013-publication"></a>

The shared read-only publisher accepts `--registration q008` or `--registration q013`.
For **Q013, The Impossible Card**, either critique v3 or draft v1 opens the
same saved delivery. Run both commands with the same output directory to
create the bundle and verify exact reuse.

```powershell
$q013Selections = 'data/diagnostics/q013-downstream-2026-11-21'
$q013Output = 'data/diagnostics/q013-published'
uv run --extra api python -m scripts.publish_saved_review_completion --registration q013 --selection "$q013Selections/original_review.json" --output $q013Output
uv run --extra api python -m scripts.publish_saved_review_completion --registration q013 --selection "$q013Selections/reviewed_draft.json" --output $q013Output
```

Q013's `delivery.json` contains one generation usage record tied to the original
critique request. Its `operator-score.json` records claim correctness and evidence
coverage separately. The command requires the private source, original closed
journal and score for the selected registration. [Q013 verification and limits](docs/handoffs/q013-observed-publication-2026-11-22.md)

<a id="q008-lookup"></a>

To look up the existing, registered Q008 publication, pass one or both exact
selections from the project root. The command prints a JSON inventory. Each
selection gets a status. Both available selections reference one assessment
and one generation usage record.

```powershell
$q008Selections = 'data/diagnostics/q008-downstream-2026-11-20'
uv run --extra api python -m scripts.lookup_q008_completion --selection "$q008Selections/original_review.json" --selection "$q008Selections/reviewed_draft.json"
```

Each invocation verifies the private publication at
`data/diagnostics/q008-publication-2026-11-21/critique-first`. An adjacent
draft or a damaged publication returns `unavailable`. If every selection is
unavailable, the record lists are empty and the token totals are null. [Lookup contract and verification](docs/handoffs/q008-consumer-lookup-2026-11-21.md)

<a id="saved-review-lookup"></a>

To open saved Q008 and Q013 assessments together, pass their exact selection
files to the shared read-only command. Run it from the project root.

```powershell
$q008Selections = 'data/diagnostics/q008-downstream-2026-11-20'
$q013Selections = 'data/diagnostics/q013-downstream-2026-11-21'
uv run --extra api python -m scripts.lookup_saved_review_completion --selection "$q008Selections/original_review.json" --selection "$q013Selections/reviewed_draft.json" --selection "$q013Selections/original_review.json"
```

The `saved-review-consumer-lookup-1` JSON inventory keeps lookup rows in
request order and counts each available delivery once. Each call verifies the
selected publications against their fixed manifests and original deliveries.
If a publication becomes unavailable, its assessment and usage drop out on
refresh. Other verified deliveries still contribute to the totals. An adjacent
version receives its own unavailable row. [Shared lookup verification](docs/handoffs/q008-q013-consumer-lookup-2026-11-22.md)

With the registered Q013 archive on this machine and the web dependencies
installed, run the API and artifact-inspector qualification from the project root.

```powershell
uv run --extra api python -m scripts.qualify_q013_inspector
```

The replay opens critique v3 and draft v1 over loopback HTTP, rejects a separate
copy of the workspace, and exercises a version switch, publication damage and
recovery in the mounted inspector. It alters only a disposable publication.
The [read-only archive viewer](#open-the-read-only-archive-viewer) opens this
archive with `--workspace q013`.
[Q013 inspector qualification](docs/handoffs/q013-api-inspector-qualification-2026-11-22.md)

To replay **View saved assessment** from the artifact list in installed Google
Chrome, use the following command with the saved Q013 archive and registered
ordinary workspace available. Run the second command for Q008 compatibility.

```powershell
uv run --extra api python -m scripts.qualify_q013_browser
uv run --extra api python -m scripts.qualify_q008_browser
```

The Q013 replay uses the original publication for the exact versions and a
disposable publication for damaged refresh and recovery. It also checks the
return to ordinary review provenance. [Browser qualification](docs/handoffs/q013-browser-navigation-2026-11-22.md)

```powershell
uv run --extra api python scripts/assessment_openai_compact_smoke.py verify `
  --plan data/diagnostics/assessment-openai-compact-smoke-2026-11-14/plan.json
```

`verify` and `audit` are read-only and never dispatch provider requests. Explicit
`run` requires the exact approved plan hash, confirmation of full prose/context at
both OpenAI endpoints and the fixed empty live-journal path. An existing or
interrupted journal cannot be resumed. Local injected transport qualification has
a separate journal and remains authored evidence.

Prepare or verify a version-two diagnostic presentation from a registered probe
intake (both commands are local; neither invokes a provider):

```powershell
uv run --extra api python scripts/assessment_compact_presentation.py prepare `
  --intake PATH_TO_INTAKE_BUNDLE/review-01.json `
  --output data/exports/compact-presentation-001

uv run --extra api python scripts/assessment_compact_presentation.py verify `
  --intake PATH_TO_INTAKE_BUNDLE/review-01.json `
  --output data/exports/compact-presentation-001
```

The immutable export contains `intake.json`, `source-receipt.json`,
`local-provenance.json`, `presentation-NN.json`, `view.md` and `manifest.json`.
The local provenance file is required for reconstruction and is not model-visible.
The presentation is not a native work or an executable provider request. This path
does not accept arbitrary provenance removal or paragraph/partial-field citations.
Prepare into a new directory outside source archives; exact repeats reuse every
byte without rewriting. Verify does not create, repair or resume an export.

```powershell
uv run --extra api python scripts/assessment_delivery.py prepare `
  --intake PATH_TO_INTAKE/review-01.json --run-id local-check-001 `
  --output data/exports/fixture-requests-001

uv run --extra api python scripts/assessment_delivery.py capture-fixture `
  --intake PATH_TO_INTAKE/review-01.json `
  --preparation data/exports/fixture-requests-001 `
  --fixtures PATH_TO_AUTHORED_FIXTURES.json `
  --output data/exports/fixture-journal-001

uv run --extra api python scripts/assessment_delivery.py audit `
  --intake PATH_TO_INTAKE/review-01.json `
  --preparation data/exports/fixture-requests-001 `
  --journal data/exports/fixture-journal-001 `
  --output data/exports/fixture-audit-001
```

Copy the generated `fixtures.template.json` outside the immutable preparation
directory, name its author and fill its fixed authored replies before capture.
These commands support registered probe intake and in-process mock transport only.
They make no provider, count or generation calls and accept no real model origin.
See the [operator guide](docs/handoffs/assessment-terminal-integration-2026-11-13.md)
for the fixture format, limits and failure behavior.

Capture checks actual outgoing bytes and flushes an intent before invoking the
fixture. Every existing journal is refused for capture; there is no resume or retry.
Audit can export failures and interrupted prefixes without changing the journal.
Complete publication requires a closed journal and binding for every original batch.
Unknown usage remains unknown; authored counts are not billing. Exact preparation
and audit repeats reuse bytes without rewriting them. Semantic support, adequate
evidence, editing and craft remain unassessed; writer permission stays false.

Inspect the active revision or roll back one migration during development:

```powershell
uv run alembic current
uv run alembic downgrade -1
```

Run the applicable quality checks before handing off a change:

```powershell
uv run --extra api ruff check apps/api apps/worker engine scripts tests migrations
uv run --extra api ruff format --check apps/api apps/worker engine scripts tests migrations
uv run --extra api mypy apps/api apps/worker engine scripts tests migrations
uv run --extra api pytest
pnpm format:check
pnpm lint
pnpm typecheck
pnpm test
pnpm build
```

## License

Open Hollywood is available under the [MIT License](LICENSE). Contributions,
forks, experimentation, and derivative projects are welcome under its terms.

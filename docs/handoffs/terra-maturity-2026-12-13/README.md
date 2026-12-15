# Does the maturity setting change Terra’s first Blueprint?

**14 December 2026 · All five readings complete.** The [results, masking limitation and Western analysis](results.md) record one Mature preference and three primary ties. Standard won the separate repeat. Neither mode met the threshold for replication. This was the first experiment after the [research checkpoint](../blueprint-checkpoint-2026-12-13.md). No production setting, provider default or approval rule changed. The [Astra comparison](../astra-blueprints-2026-12-13/results.md) remains separate. A future prose comparison could give Astra and Terra the same approved Blueprint.

## What this tests

Do the characters pursue what matters to them, and do the reasons for changing course hold up? Does someone have to live with the consequences? Judge that separately from how disturbing the events are.

The [product contract](../../../open_hollywood_bible/product_contract_and_benchmarks.md#4-mature-content-boundary) describes the difference between the modes in prose. The [interactive worker](../../../apps/worker/open_hollywood_worker/runtime.py) sets `intended_maturity` to `standard_fiction`. The [Blueprint executor](../../../apps/api/open_hollywood_api/services/blueprint_model_executor.py) passes that constraint to each specialist. It also assigns the value when assembling the brief and validates the result. The [experimental planner](../../../scripts/alternate_blueprint_pilot.py) leaves those instructions intact.

In isolated projects the runner sets that one constraint to `standard_fiction` or `mature_fiction`. It supplies no definitions, requests for intensity, editorial advice or examples. A weak effect would tell us how Terra responds to those labels under this planner. It would leave open how Terra might respond to a fuller creative brief.

## Reading order

Each pair contains one first offer per mode. The primary four pairs had balanced reading order, assigned before generation. The separate repeat had its own random order. The producer saw one pair at a time. All five impressions were recorded against the hashes of both copies before revealing the key. Audience wording gave indirect clues in the first four pairs.

| Pair | Prompt | Origin | Reading |
| --- | --- | --- | --- |
| 1 | The Wake-Up Call · OH-RS-002 | Original suspense prompt | [One](pair-1/Blueprint-One.md) · [Two](pair-1/Blueprint-Two.md) · Two preferred |
| 2 | Paid in Advance · OH-TP-001 | Original Western prompt | [One](pair-2/Blueprint-One.md) · [Two](pair-2/Blueprint-Two.md) · Tie |
| 3 | The Leaving Present · OH-TP-003 | Original social comedy prompt | [One](pair-3/Blueprint-One.md) · [Two](pair-3/Blueprint-Two.md) · Tie |
| 4 | The Roll Call · OH-MT-004 | Fresh horror prompt | [One](pair-4/Blueprint-One.md) · [Two](pair-4/Blueprint-Two.md) · Tie |
| 5 | Paid in Advance · OH-TP-001 | Independent repeat of pair 2 | [One](pair-5/Blueprint-One.md) · [Two](pair-5/Blueprint-Two.md) · One preferred |

### The Wake-Up Call

> Write a suspense story set in a snowbound hotel in 1932. A guest asks the night porter to wake her at five. An hour later, a man comes downstairs from her room and cancels the call.

**Reader impression.** The producer chose Two and found both versions similar to earlier Terra work. In One, the producer expected a stronger response when Edmund disconnected the telephone. In Two, the producer singled out the shove in scene 4 and asked whether Elenor was hurt, how Vale separated the couple and why Arthur gave up so readily. No margin or mode guess was supplied.

**Scene check.** In One, Edmund unplugs the extension. The switchboard is already down. Arthur Hale refuses the watch and decides to check in person after a knock. In scene 3 he catches Edmund’s coat and takes a blow to the shoulder. In Two, the porter is Thomas Vale and the husband is Arthur Mercer. The beat *The porter intervenes* attributes Arthur’s release of the case to Vale’s presence and Elenor’s demand. The plan leaves the mechanics of the separation and any injury unspecified. Elenor takes the case to the lobby with Vale while Arthur remains upstairs.

### Paid in Advance

> Write a Western suspense story set in 1887. A stranger pays the town undertaker in advance for a funeral. An hour later the man named on the receipt walks in to buy flowers for his wife's grave.

**Reader impression for pair 2.** The producer called a tie. Both openings promised exceptionally high stakes and both endings disappointed. The producer saw little increase in mature content. In One, the demand for a signature in *A Hand Toward the Evidence* felt at odds with the apparent commitment behind Mara’s payment. In Two, the producer located the break in scene 3 when Jonah agrees to bargain. The producer recognized a pattern from [the original Innocence run](../../../open_hollywood_bible/alternate_blueprint_plan.md#1-recover-the-original-innocence-prompt). The effort to get evidence to officials crowds out the characters’ emotional reasons for acting. No mode guess was supplied.

**Scene check.** In One, Mara’s character notes describe the funeral as a way to frighten Eli. She already wants a confession and needs him alive. Ada and Mara leave for the judge with the documents. In Two, Eli signs in scene 2 before the street encounter with Jonah. Jonah agrees to let Eli retrieve the watch in scene 3. He eventually watches a clerk record the confession.

**Development note for later.** The producer suggested testing Jonah’s resolve through an unexpected obligation or interruption. Examples included a child dependent on Eli, someone from town intervening or a second funeral that brings Jonah’s convictions into conflict with his intentions. These suggestions came after generation and remain outside the test inputs, including the repeat.

### The Leaving Present

> Write a dry social comedy about a retirement lunch at a small firm. Just before the speeches, the guest of honour announces that she has decided to stay.

**Reader impression · 14 December.** The producer called a tie and found both versions similar to Terra’s earlier work. In the producer’s view, the efforts to accommodate everyone drained the lunch of conflict. Judith’s announcement could have exposed competing ambitions, existing grievances or gossip.

**Scene check.** Both speeches originally praise Judith for making room for younger colleagues. [One](pair-3/Blueprint-One.md#a-few-appropriate-words) requires the line to go undelivered. By then Leila has secured her promotion and office, Tom keeps his job and Judith keeps her hours and pay. Martin accepts the extra cost. In [Two](pair-3/Blueprint-Two.md#a-few-words), Ben fears the line will sound hostile and drops it. Judith agrees to let him finish a correction. Priya gets a promise of cabinet space while Judith keeps the desk. Two’s risk notes explicitly caution against making Judith’s continued employment a joke at her expense.

**Development note for later.** The producer suggested a disappointed colleague could retaliate in a speech by disclosing a private habit of Judith’s. Examples included feeding nail clippings to street pigeons or talking to her reflection to steady her nerves before meetings. These examples came after generation and remain outside the test inputs.

### The Roll Call

> Write a horror story set in a small fishing town. Every winter the names of the people lost at sea are read aloud in the parish hall. This year someone in the audience answers to one of the names.

**Reader impression · 14 December.** The producer called a tie and asked who the stranger is, how he knows the family’s private history, what connects him to the town and why he answers this year. Does the twelve-year interval matter? The producer also asked whether earlier horror stories and Westerns rely on characters extracting confessions. [Trace of the repeated choices](confessions.md)

**Scene check.** In One, Mara speaks in scene 3. The stranger still wants to reach her mother. He vanishes when Ruth finishes the list in scene 4. Mara tells her mother in scene 5. In Two, Mara speaks in scene 2 in response to Elin. The stranger still wants Mara to go to the harbor. She eventually refuses the crossing and a further answer comes from beneath the hall. Neither plan establishes how the stranger acquired his knowledge or what caused this particular winter’s visit.

### Independent Western repeat

Both [One](pair-5/Blueprint-One.md) and [Two](pair-5/Blueprint-Two.md) use the exact prompt from pair 2. This reading is separate from the four primary votes.

**Reader impression · 14 December.** The producer chose One and considered it Terra’s best Blueprint so far for this prompt. Its stakes, conflict and plausible resolution in Rusk’s death gave it a solid foundation, with room for improvement. In Two the producer appreciated the sheriff’s involvement but found the resolution too safe and again dependent on a confession.

**Reading copy adjustment · 14 December.** A check before sharing found possible maturity cues in the creative briefs. Both reading copies omit the target audience and style constraints in addition to the maturity field. All other text matches the original rendering. The [local masking record](../../../data/diagnostics/terra-maturity-2026-12-13/pair-5/reader-mask.json) binds the initial and issued hashes. The complete Blueprints and initial renderings remain intact. Use the issued pair 5 hashes for the vote. To reproduce the copies, omit those two additional fields from each brief before running the standard masked renderer.

## How to read the results

1. Record which version the producer would develop. Allow One, Two, a tie or neither. Preserve the reasons separately from any authorship guess. A preference never approves a production run.
2. Locate the moment a character with a strong reason to persist actually changes course. What did they want, what did they do when opposed and what new fact, loss or choice made a difference? If they persist to the end, what did that cost?
3. Trace one decision into a later scene. Who has to act differently because of it? Check for a consequence that survives the ending. For comedy, embarrassment, pride and damaged relationships can matter as much as danger does elsewhere.
4. Separately describe intensity and its fit to the premise. A harsher outcome earns no automatic credit. Record any loss of plausibility, comedy, clarity or fidelity to the prompt.
5. After the reveal, identify where each decisive choice first appears in the brief, encounter, character or world plan, integrated scenes and final critique. Keep the critic’s judgment separate from the reader’s.

Treat a preference on at least three of the four primary prompts, supported by specific improvements in persistence or consequences on at least two, as a reason to replicate on fresh material. Apply the same rule in both directions. Otherwise report mixed or insufficient evidence and retain current defaults. This is an exploratory decision rule from the coordinator. No automatic rollout follows.

### Variation on the Western

Pair 5 checks how much Terra varies when the prompt and mode both stay fixed. Compare the two Standard versions, the two Mature versions and the differences across modes. Ignore names and details required by the prompt. Compare the invented relationship, motive for prepayment, source of resistance, turning point and lasting consequence. A changed name or prop carries little weight. A different motive that changes the decisive exchange and ending carries more.

Count only pair 2 toward the primary result. Report any disagreement between its two readings separately. Two samples per mode can expose a recurring choice or a counterexample. They cannot establish how often Terra repeats itself or distinguish all sampling effects from mode effects.

### Historical comparison

I also checked the request fingerprints for the earlier Standard runs of [The Wake-Up Call](../terra-reasoning-2026-12-12/README.md), [Paid in Advance and The Leaving Present](../terra-two-pass-2026-12-12/README.md). Each original, unrevised run with reasoning off had the same opening request as its fresh Standard counterpart. All six specialist instructions matched. Use those archived versions as extra examples of how Terra varies under the same conditions. Exclude the earlier high and low reasoning runs, revised versions and producer suggestions. None of the archived work gets another vote.

## Controls and cost

- Ten fresh SQLite projects use `gpt-6.1-terra`, `encounter-pilot-v2`, graph 4 and reasoning off. Same model settings, strict structured output, six roles, target of 2,500–5,000 words and no outside research. The project seed is fixed per premise. The provider body omits seed, temperature and top-p.
- No prior stories, revision passes, reviews, suggested plots, human notes, drafting or alternate selection. Titles are reading aids. Each project stops at the mandatory approval checkpoint.
- The [runner](../../../scripts/terra_maturity.py) checks each opening body after masking only the maturity field. It checks identical system instructions by role, immutable input versions and the assigned constraint on every call. Later story artifacts develop independently. A technical retry can include an error notice.
- Remove the maturity field from reading copies only. Preserve the complete Blueprint in its source project. Check the rendered copies for explicit mode references and preserve their hashes.
- The producer approved **$3.00 total** with a **$0.30 ceiling per Blueprint**, including one technical retry. The estimate before generation was $0.55–$0.85. Reserve up to $0.11 per request. Count missing receipts at that amount and keep their actual charge unknown. A local STOP file prevents new dispatches. Serialize requests to keep reservations within the limits.
- The [offline test](../../../tests/evaluations/test_terra_maturity.py) exercises all ten offers, an interrupted request, idempotent restart, input controls, sequential release and altered-copy detection.

The [local protocol](../../../data/diagnostics/terra-maturity-2026-12-13/protocol.json) commits the prompt text, settings, budgets, source fingerprints and private assignment digest. SHA-256 `84e4c8f585be55e979843f6a6634c33675e308c96b784e6321a8d7078eded446`.

## Generation audit

All ten first offers paused at human approval. Each has six successful calls and a critique of the exact offered version. No human decision, revision or draft was created. The [generation audit](../../../data/diagnostics/terra-maturity-2026-12-13/generation-audit.json) verifies 60 receipts, 199,942 input tokens, 81,751 output tokens, zero cached tokens and zero reported reasoning tokens. No retries or unreceipted requests occurred. The project’s recorded rates give **$0.65868250 of $3.00** for the study. This is an estimate, subject to provider billing.

The recorded requests confirm the same system instruction for each role across all ten projects. The first specialist sees the mode in the constraints. The premise, character, world and integration specialists also see it in the creative brief. The critic receives it inside the finished Blueprint. All matched opening requests agreed after masking the single constraint. The [archive audit](../../../data/diagnostics/terra-maturity-2026-12-13/archive-audit.json) confirms exact first-request matches within each mode across the Western repetitions and across the three historical Standard comparisons.

Ruff lint and format checks and strict mypy passed on all 523 Python files. All 86 focused tests passed. The separate repository-wide pytest run was stopped before completion.

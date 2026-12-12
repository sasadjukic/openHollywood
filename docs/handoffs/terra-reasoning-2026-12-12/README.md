# Does high reasoning change Terra’s first Blueprint?

**2026-12-12 · Complete.** The producer narrowly preferred high reasoning for *First Prize* and no additional reasoning for *The Wake-Up Call*. One preference each leaves the effect on creative quality unresolved. Retain the existing effort setting for the next comparison. The proposed two rounds of creative reconsideration remain a separate experiment.

## What the reader sees

1. **OH-RS-001 · First Prize**
   Write a gloriously silly contemporary comedy about a seaside town holding a celebrity lookalike contest. Halfway through the judging, the real celebrity turns up and asks to enter.
2. **OH-RS-002 · The Wake-Up Call**
   Write a suspense story set in a snowbound hotel in 1932. A guest asks the night porter to wake her at five. An hour later, a man comes downstairs from her room and cancels the call.

The titles were labels for the reader. Terra received the prompt alone with the normal interactive fiction constraints. Each pair had independently shuffled One and Two labels. The coordinator released one pair at a time and kept the key, per-offer usage and critic assessments private until both impressions were recorded.

| Premise | First reading | Reader impression |
| --- | --- | --- |
| First Prize | [Blueprint One](pair-1/Blueprint-One.md) · [Blueprint Two](pair-1/Blueprint-Two.md) | Blueprint One, close preference |
| The Wake-Up Call | [Blueprint One](pair-2/Blueprint-One.md) · [Blueprint Two](pair-2/Blueprint-Two.md) | Blueprint Two, close preference |

### First Prize · Reader impression

The producer narrowly preferred One because contestants could withhold their legal identities. Nisha privately confirms Kit Barlow’s identity in scene one. The producer would move the public announcement from [scene three](pair-1/Blueprint-One.md#the-real-thing) to scene five, letting Kit play along for longer. Even then, some spectators might insist she is an impersonator.

In Two, the producer liked the year’s supply of pickled onions and the [late entrant’s compulsory foam quiff](pair-1/Blueprint-Two.md#contestant-eleven), and wanted Basil’s identity kept secret too. The producer felt that the dialogue in a finished story could reverse the preference. This judgment covers the Blueprints only. The [first reading record](../../../data/diagnostics/terra-reasoning-2026-12-12/impression-1.json) is bound to the issued copies.

### The Wake-Up Call · Reader impression

The producer liked both plans and preferred Two for the small discrepancies Arthur notices. Clara registered alone. An unfamiliar man claiming to be her husband cancels her instructions. Arthur sees no ring on either Clara or Edward. The producer read the man as unregistered. The [opening scene](pair-2/Blueprint-Two.md#the-ledger) establishes Clara’s solo registration and Edward’s refusal to allow confirmation. It treats the rings as a reason to ask questions.

Both endings felt deflated. The producer wanted a stronger confrontation with a credible possibility of harm or tragedy and felt Edward gave up too easily for the stakes. The [second reading record](../../../data/diagnostics/terra-reasoning-2026-12-12/impression-2.json) was saved before the reveal. Neither preference authorizes production.

### Reading procedure

Ask which version the reader would develop, allowing a tie or neither, and which decision mattered most. Record whether the difference felt negligible, modest or substantial. For comedy look for an action that makes the situation funnier as other characters respond. For suspense look for a believable change in what someone risks or suspects. In both cases check how the characters, setting and ending fit together.

The decision rule called for a larger replication if both preferences pointed the same way. Mixed results leave the effect unresolved. With one generation per condition on each premise, we cannot separate ordinary variation from an effort effect with confidence.

## Reveal and findings

| Prompt | Copy | Effort | Preference | Input tokens | Output including reasoning | Reasoning tokens | Elapsed | Estimated USD |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| First Prize | One | High | Preferred | 22,191 | 16,971 | 6,327 | 4m 58s | 0.1126 |
| First Prize | Two | None | | 19,510 | 7,728 | 0 | 2m 35s | 0.0630 |
| The Wake-Up Call | One | High | | 20,334 | 19,388 | 10,062 | 5m 38s | 0.1224 |
| The Wake-Up Call | Two | None | Preferred | 21,064 | 8,956 | 0 | 2m 50s | 0.0711 |

The same reading order occurred twice by chance. Generation order reversed between premises. Elapsed time runs from the first specialist’s start to the last specialist’s completion, counting the parallel stages once. Totals from unrounded records were $0.2350 and 10m 36s for high, $0.1341 and 5m 25s for none. [Verified records by copy and role](../../../data/diagnostics/terra-reasoning-2026-12-12/results.json)

### Where the choices entered

**First Prize.** The high-effort premise left open whether Nisha would announce Kit before the scores. World planning supplied the legal-identity rule. Integration chose disclosure in scene three. The same premise had already awarded Mo the trophy and described the closing celebration in the response field. The winner was settled before cast and world planning. In the other version, the onions and the ill-fitting compulsory quiff both came from the premise. Both critics found the comedy needed more escalation.

**The Wake-Up Call.** Both briefs left the relationship open. Both premise planners independently chose a man claiming to be the husband. Neither prompt supplied the names Arthur, Clara or Edward. High created a race to the room at 4:58 and a porter haunted by a guest’s earlier death. The other premise introduced the missing rings, refusal to confirm and warning under the door. Its character planner added the registration detail and made Edward Clara’s brother.

Both character planners gave Edward financial motives and a dependence on appearing respectable. In [One](pair-2/Blueprint-One.md#the-refusal), Arthur’s threat to put events on record makes Edward hesitate long enough for the others to escape into the office. Edward remains outside. In [Two](pair-2/Blueprint-Two.md#the-key-changes-hands), Arthur takes the key and waits with Edward. The arriving crew supplies the witnesses who deter him. Both plans explain the retreat, but neither makes Clara or Arthur pay much for it.

### What the harness can change

The request supplied the [Standard Fiction](../../../open_hollywood_bible/product_contract_and_benchmarks.md#standard-fiction) label, which the project associates with limited violence. The instructions did not mandate a peaceful ending or prohibit tragedy. The high-effort brief itself chose a restrained tone. No provider refusal occurred. This experiment did not vary content mode, training or the model, so it cannot establish their causal effects.

All four critics recommended revision. The high-effort suspense critic questioned how Edward failed to stop the escape. The other critic flagged the static wait and the vague personal stakes of the letters. The [graph](../../../engine/open_hollywood_engine/workflows/blueprint_graph.py#L231) moves directly from evaluation to approval. Of the 16,389 high-effort reasoning tokens, 4,081 went to critiques after the first offers were written.

**Next experiment.** Hold effort and maturity constant. In the first pass, challenge the early choice that determines how long the genre’s central tension can last. In the second, ask what the person about to lose would still plausibly try and what that would cost someone else. Compare that ending against the earlier one. Preserve an earned retreat or quiet ending when it works. Keep the reader’s specific plot repairs out of fresh inputs.

## Controlled comparison

| Setting | Both versions |
| --- | --- |
| Planner | Alternate encounter-pilot-v2, graph 4 |
| Model | gpt-6.1-terra, standard service |
| Only setting varied | Reasoning effort none or high throughout the six specialists |
| Stages | Brief, premise, parallel cast and world, integration, advisory Blueprint critique |
| Sampling | Omit temperature, top-p and seed from both generation requests |
| Inputs | Matching seed within each pair in the local harness. Fresh version IDs and downstream content belong to each individual project. |
| Stop | First mandatory approval checkpoint, with zero human decisions and no production |
| Per offer | $0.40, eight calls at most, two attempts at most per role, 100,000 input and 64,000 output tokens |
| Per request | $0.11, 24,000 input and 16,000 output tokens including reasoning |
| Campaign | $1.60 approved across four separate allowances. No borrowing between versions. |

Dispatch order is counterbalanced across premises. Each request is rendered again offline with the opposite effort and the same inputs. Its serialized contents must match after excluding effort. The two initial requests for each premise must also match on that basis. Later differences in generated artifacts are part of the effect being studied.

Before each dispatch the runner reserves the full per-call allowance, including simultaneous reservations for cast and world. A missing receipt keeps the full allowance reserved pending inspection. Estimates use the frozen project catalog and include its conservative input multiplier. Reasoning tokens are included in the output total. The adapter records whether each breakdown was supplied and discards reasoning content.

## Execution audit

All four projects paused at the first mandatory approval checkpoint with one Blueprint each. No human decisions or production runs were created. Both pairs started from matching request bodies after removing the effort field. The coordinator verified each subsequent request against its own saved input versions and checked the six successful specialist receipts against the effective settings in SQLite.

| Measurement | Combined result |
| --- | --- |
| Generation calls | 24 completed, zero retries and zero missing receipts |
| Reported effort usage | All 12 high calls reported positive reasoning usage. All 12 none calls reported zero. |
| Input tokens | 83,099 |
| Output tokens | 53,043 including 16,389 reasoning tokens |
| Estimated spend | $0.36908875 of the $1.60 ceiling. Actual invoice amount unknown. |

The coordinator recorded the first impression before releasing the second pair, then recorded the second before revealing the assignments. Both reading records matched the release hashes. All four copies matched the versions saved at approval.

## Reproducibility

- The [local protocol](../../../data/diagnostics/terra-reasoning-2026-12-12/protocol.json) includes source fingerprints, both exact prompts, limits, prices and a salted commitment to the private assignment. Its SHA-256 is `dde21cb51e2469ea47f3a86e9025d3a624cd571437586ca225890422d1f925fe`.
- The [runner](../../../scripts/terra_blueprint_reasoning.py) uses the normal OpenAI adapter and the [existing alternate planner](../../../scripts/alternate_blueprint_pilot.py). The settings override is scoped to its executor. Replaying an ordinary project preserves its existing fingerprint and controls.
- The [offline rehearsal](../../../tests/evaluations/test_terra_blueprint_reasoning.py) uses authored fixture responses through a mock HTTP transport. It covers all six roles, input counting, a 9,000-token simulated reasoning allocation at integration, cost accounting, isolated checkpoints, prevention of duplicate dispatch and blind exports. Fixture content is never supplied to live models.

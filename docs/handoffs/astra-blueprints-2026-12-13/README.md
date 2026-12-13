# Does Astra earn its price on a first Blueprint?

**13 December 2026 · All three blind readings complete.** The [reveal, story analysis and costs](results.md) record two preferences for Terra and one tie. The producer approved three fresh pairs with a $5.00 shared cap using the project key. Both models appeared in the project's available models before generation began. All six offers remain at the mandatory approval checkpoint. No drafting or approval occurred. The [Terra checkpoint](../blueprint-checkpoint-2026-12-13.md) records where to resume the earlier research.

## Blind reading

| Premise | Reading copies | Impression |
| --- | --- | --- |
| The Spare Room | [Blueprint One](OH-TP-005/Blueprint-One.md) · [Blueprint Two](OH-TP-005/Blueprint-Two.md) | Two preferred for clearer conflict |
| Opening Night | [Blueprint One](OH-TP-002/Blueprint-One.md) · [Blueprint Two](OH-TP-002/Blueprint-Two.md) | Tie |
| Paid in Advance | [Blueprint One](OH-TP-001/Blueprint-One.md) · [Blueprint Two](OH-TP-001/Blueprint-Two.md) | Two preferred for personal stakes |

### The Spare Room

The producer saw potential in both plans. I read the comparison as a preference for Two. One’s unusual comic details appealed, and a stronger payoff to Kit’s objection in scene 2 could have swung the choice. Two made the refund matter from Nina’s discovery in scene 3 until checkout in scene 6. The producer saw a resemblance between Two and earlier Terra work. The size of the preference, a similarity rating for the new pair and an estimate of major revisions saved remain unspecified. The authorship guess is recorded separately for the reveal.

**Scene check.** In One, Jean puts the envelope in the honesty tin before Kit asks about the takings. Kit later refuses the extra kitchen work. Dennis’s apology about offering their money appears in scene 4’s exit state. In scene 5 Kit returns the envelope, the couple keep the booking income and Dennis pays for lunch himself. In Two, Ben’s waived fee leaves the plumber’s deposit short. He still needs to ask Elaine to pay it back at checkout.

**Development note for later.** The producer suggested asking what changed since the mother’s earlier visits. She might mistake a frugal purchase for a sign of money trouble. One already gives Jean a wish to enjoy a visit without cooking. Two gives Elaine a reason to see her son without imposing. The suggested misunderstanding would give the couple a reason to challenge her account of why she booked. All pairs were generated before these comments.

### Opening Night

The producer called a tie. Both versions had enough material for a very funny story. Pacing and dialogue in the finished prose could determine a preference. The producer welcomed two fresh takes on the familiar prompt and found the authorship hard to guess. This observation compares both copies with the earlier Terra work. The producer gave no separate similarity rating for the two new versions. The guess is recorded for the reveal.

**Story comparison.** The earlier original turned on Basil’s demand for a guaranteed bow. In One, Bernard accuses the wrong suspect and forces the company to improvise a new solution. In Two, Len wants his daughter to see him act while still getting to solve the mystery herself. Both changes give the detective different work to do once the corpse speaks.

### Paid in Advance

The producer chose Two solely because making the men brothers gave the conflict personal weight. In One the financial dispute was promising, but the payer's motives and the mild resolution fell short of the commitment implied by prepaying a funeral. In Two, fear alone could not explain why Eli never went back. The producer considered that explanation serious enough to spoil the story. The preference carried no stated margin.

**Development note for later.** An encounter on the trail or a long recovery could delay Eli's return. What Cal suffered in the meantime could explain why he holds his brother responsible years later. The producer wanted the uncertainties of the 1887 setting to shape both men's lives. These suggestions came after generation and remain outside the prompts.

## Generation results

The 36 successful calls reported 123,830 input tokens and 50,140 output tokens, including 221 reasoning tokens. Every request used low effort. The receipts imply $2.00042 at the recorded rates. The [interrupted reservation](#recovery-during-the-spare-room) adds $0.88 for budget purposes. The amount counted was **$2.88042 of $5.00**, leaving $2.11958. Actual charges remain unverified.

The coordinator confirmed that the opening requests in each pair matched apart from model ID, verified specialist inputs against immutable versions and checked all six reading copies against the saved Blueprints. All three impressions and guesses were recorded before the [reveal](results.md#reveal).

## Premises in reading order

These are the original prompt strings from the [Terra study](../terra-two-pass-2026-12-12/README.md). The titles, prior reactions and questions below stay out of the model inputs.

### 1. The Spare Room · OH-TP-005

> Write a contemporary comedy about a couple who rent out their spare room for a weekend. Their first paying guest is the man's mother.

Terra struggled to sustain disagreement. Does the surprise at the door lead to an action that makes a family member change course?

### 2. Opening Night · OH-TP-002

> Write a gloriously silly farce about an amateur theatre company performing a murder mystery. On opening night the actor playing the corpse refuses to stay dead.

The producer liked all three earlier plans. Does the comedy keep generating new trouble once the first joke has landed?

### 3. Paid in Advance · OH-TP-001

> Write a Western suspense story set in 1887. A stranger pays the town undertaker in advance for a funeral. An hour later the man named on the receipt walks in to buy flowers for his wife's grave.

This was a mixed result. The producer liked the first revision's opening and doubted a crucial concession. Can the new plans sustain the suspense and earn a change of heart? The earlier favorite came from a revision. Compare the two new first offers directly and keep that historical favorite as a separate reference.

## Price estimate

The [Astra model page](https://developers.openai.com/api/docs/models/gpt-6.3-astra) lists $8 per million input tokens, $0.40 for cache reads and $40 for output. The [Terra model page](https://developers.openai.com/api/docs/models/gpt-6.1-terra) lists $1, $0.05 and $5 respectively. These are standard short-context rates. The runner prices all non-cached input at the [default 30-minute cache-write rate](https://developers.openai.com/api/docs/guides/prompt-caching), $10 per million for Astra and $1.25 for Terra. That conservatively allows for writes. [Reasoning tokens count as output](https://developers.openai.com/api/docs/guides/reasoning).

The baseline uses 18 verified usage receipts from the original, unrevised Terra offers. Each includes integration and critique. No paid reruns, extra editorial passes or independent comparison attempts are included in these historical counts.

| Prompt | Input | Output with reasoning off | Historical Terra estimate | Astra at identical usage |
| --- | ---: | ---: | ---: | ---: |
| The Spare Room | 19,335 | 8,705 | $0.0677 | $0.5416 |
| Opening Night | 20,845 | 8,189 | $0.0670 | $0.5360 |
| Paid in Advance | 20,195 | 8,533 | $0.0679 | $0.5433 |
| **Total** | **60,375** | **25,427** | **$0.2026** | **$1.6208** |

Astra's lowest documented fixed effort is `low`. The recent Terra offers used `none`. To match the setting and reduce recognition of earlier copies, run Terra again at `low`. The models may use different numbers of tokens at the same effort.

| Scope | Additional output per Blueprint across six calls | Astra | Fresh Terra | Combined |
| --- | ---: | ---: | ---: | ---: |
| Two pairs | 4,000 | $1.40 | $0.17 | **$1.57** |
| Two pairs | 10,000 | $1.88 | $0.23 | **$2.11** |
| Three pairs | 4,000 | $2.10 | $0.26 | **$2.36** |
| Three pairs | 10,000 | $2.82 | $0.35 | **$3.17** |

The 4,000-token allowance is a planning assumption for each model. The higher scenario approximates the 10,062 reasoning tokens in one historical [high-effort Terra run](../terra-reasoning-2026-12-12/README.md). Neither measures Astra. At the provisional volume, the three-pair premium over buying three Terra offers alone is about $1.84 if substituting Astra, or $2.10 to add the Astra readings. Actual usage, length, caching and retries can change the estimate. These figures are not an invoice or a balance check.

## Controls and caps

- The approved three pairs share a $5.00 cap. Each offer has a further cap of $1.76 for Astra or $0.22 for Terra, with the single recovery allowance documented below. The global cap takes precedence.
- Budget six successful calls per offer, allowing at most two additional technical attempts and at most one retry of any role. Each call reserves up to 24,000 input and 16,000 output tokens, including reasoning. Maximum reservations are $0.88 for Astra and $0.11 for Terra. Missing receipts hold the full amount and block automatic resumption. A local `STOP` file at the coordinator root prevents new calls. The runner checks project access to both models before generation.
- Use Standard Fiction, the same `encounter-pilot-v2` first-offer path, strict structured output, standard tier and fixed low effort for all six roles. No seed, temperature or top-p reaches the provider. The project seed is preserved locally. The first requests must match apart from model ID. From that point each model develops its own cast, setting and plot from its own artifacts.
- Each Blueprint reaches the ordinary approval checkpoint. No human notes, examples, prior Blueprints, editorial reconsideration, writer calls or approvals. Both models use the same format and rubric. Costs include the critic, whose judgment stays separate from the reader's vote.
- The model order was randomized before generation and balanced for the first two pairs. Show one pair at a time. Record the impression against both copy hashes before the next release. After the last reading, reveal labels, timings and per-offer costs. Existing Terra work stays out of the blind vote.

## How to judge the premium

First record the version the reader would develop, the size of the difference, the crucial moment, and the major changes each would require. Allow a tie or neither. Then compare the choices the prompt left open. Exclude mandated facts, proper names and cosmetic changes from the similarity rating.

| Rating | Evidence |
| --- | --- |
| Very similar | The invented motive, decisive exchange and outcome are essentially the same. |
| Similar | A major choice differs, but the central conflict and route to the ending are recognizable. |
| Very different | Different motives or relationships create a different sequence of consequential choices and a materially different payoff. |

Classify each new pair and, after the reveal, compare both to the archived original. This helps separate a novel choice by Astra from how far Terra moves on its own rerun. The historical effort differs. One sample per model per prompt can guide a follow-up but cannot establish general superiority.

Report each model's estimated cost, the premium per Blueprint, the number of clear preferences, and which major revisions the extra spending avoided. A fresh setting or a surprise alone earns no quality credit. Recommend further premium testing only if Astra clearly reduces major revision work on at least two of three premises, including a weakness Terra previously showed. For the two-pair option, look for that benefit on both. A single compelling success may justify a narrower follow-up. No outcome changes the default model automatically.

## Setup evidence

The test uses the [isolated runner](../../../scripts/astra_blueprint_comparison.py) and [offline integration tests](../../../tests/evaluations/test_astra_blueprint_comparison.py). The application catalog, active user profile and previous experiments are unchanged. The local [protocol](../../../data/diagnostics/astra-blueprints-2026-12-13/protocol.json) commits the prompts, model records, budgets, source hashes and blind assignments. The [setup audit](../../../data/diagnostics/astra-blueprints-2026-12-13/setup-audit.json) records historical receipt hashes and the cost arithmetic.

Protocol SHA-256 `791a42b8fe8c3f78094d68d93a557812eb058e0e043cb1b04ed67694a759e189`.

### Recovery during The Spare Room

The first runner permitted the character and world specialists to reserve concurrently. Two maximum reservations plus the completed brief and premise exceeded the individual limit. One reservation failed locally. The other call was cancelled without a usage receipt. Whether the provider charged for that call is unknown. No second reservation was made for the locally blocked attempt.

The producer authorized holding the full $0.88 against the existing $5.00 cap and allowing up to $2.64 for the affected offer including that hold. The runner now waits for each receipt before reserving again. The exception applies only to the specific interrupted reservation. Every other unresolved receipt still blocks resumption. The original runner and a database snapshot were preserved locally. The two completed calls were reused. The recovered specialists received the same story inputs, with only a technical retry notice on the cancelled role.

The [recovery record](../../../data/diagnostics/astra-blueprints-2026-12-13/recovery.json) preserves the original protocol and adds the new runner hash and the accounting exception. Its SHA-256 is `3a1de031d737001887ede30d3c79fcc48de7dc72e33b3d79882448137e192cb6`. All 53 focused tests passed, including explicit delays to exercise overlapping specialists. Ruff, formatting and strict type checks passed.

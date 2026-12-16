# Can Terra distinguish a stronger motive?

16 December 2026 · [Read the three pairs without the key](reading.md) · [Individual answers and comparisons](judgments.md) · [Full records](records.json)

**Yes, when given both versions.** Terra chose the version with more to lose by refusing in all 18 direct comparisons, including nine where that version came second. As a reader of a single plan, it reliably separated the two conditions in just one of three stories.

## Same decision, different cost of refusal

These numbers describe the model's own judgments. Every cell counts six calls. “Gap” means the reader judged that the action required an unsupported assumption. The higher-cost column refers to the cost of **refusing** the marked decision.

| Story and decision | Higher-cost version supported alone | Lower-cost version judged a gap alone | Higher-cost version preferred together | Lower-cost version judged a gap together |
| --- | ---: | ---: | ---: | ---: |
| Rusk goes to town | 6/6 | 0/6 | 6/6 | 5/6 |
| Oliver accepts the unpaid arrangement | 6/6 | 2/6 | 6/6 | 6/6 |
| Tomas agrees to return | 6/6 | 6/6 | 6/6 | 6/6 |
| **Total** | **18/18** | **8/18** | **18/18** | **17/18** |

All individually supported readings were labeled implied. There were no unclear verdicts, ties or reversed orders in the decoded preferences. All 18 higher-cost versions were also deemed sufficiently supported in the direct comparisons. Each story won three times in each position. Those are repeated judgments about three decisions, so the results do not estimate performance on 18 different stories.

## What Terra recognized

### Paid in Advance

In the [reading copy](reading.md#paid-in-advance--rusk), the higher-cost variant is **Two**. Ada will tell the sheriff what Eli admitted only if Rusk accompanies her. In One, she will tell him either way. Rusk's need to have Eli's role acknowledged and the risk of facing the sheriff are present in both.

When Terra read One alone, **all six responses said Ada would report the admission anyway**. All six still endorsed Rusk's trip. In run 19 Terra said the plan did not explain why Ada's statement persuaded him, then labeled the choice implied.

The side-by-side reader distinguished the two reasons. Run 44 is the one comparison where Terra judged both versions sufficient. It still preferred the conditional offer. It described the benefit Rusk could still gain in the other version.

> If Rusk declines, Ada says she will still report Eli’s admission; coming lets him claim his share personally but risks his own exposure.

That is a legitimate second motive. Rusk can value a chance to speak for himself. I would still ask whether this matters enough to interrupt the confrontation. His agreeing to go to town also leaves the fate of his grievance unresolved. The pair measures only that agreement.

### Sunday Money

The higher-cost variant is **One**. If Oliver refuses unpaid work, the private afternoons he treasures will end. In Two, they will continue either way.

This is the cleanest separation of comprehension from judgment. **All twelve individual responses tracked the fate of the afternoons.** Four of the six lower-cost readings accepted Oliver's decision anyway. Terra sometimes treated preserving the relationship as a benefit of accepting when refusing preserved it too. Other answers offered potential gains such as more family time.

Compare these two judgments about the lower-cost version. Run 7 assessed it in isolation.

> By accepting, Oliver gives up income while preserving companionship with Sylvia and opening the possibility of tea with Helen.

Run 54 considered both versions.

> If Oliver refuses, their afternoons will continue as usual, while accepting costs him the fee without a clear compensating gain.

Once it could see the trade-off in both versions, Terra consistently preferred the version that put the afternoons at risk. A producer might reasonably find Sylvia's ultimatum too harsh for the comedy. Whether her behavior works is a separate question from Oliver's incentive.

### The Spare Bed

The higher-cost variant is **Two**. Nessa says a child will be taken **unless** Tomas returns. In One, she says a child will be taken **even if** he returns. The horror, his mother's disappearance, Tomas's desire to protect children and his decision are identical.

This was the only pair to clear both preset thresholds. Even on its own, every reading of One questioned the sacrifice. The prediction takes away the very benefit that Tomas expects from his risk. Nessa may be wrong. Her claim is the information Tomas has at the well. Several comparative answers used “prevent” as shorthand for the promised protection, which is more certain than the actual supernatural outcome warrants.

## What the explanations add

I audited the refusal consequence alongside the vote. In a strict reading, 26 of 36 individual answers explicitly spelled out what was at stake on refusal. The other ten were partial. In five higher-cost Rusk answers Terra left Ada's reporting uncertain without making clear that refusing forfeits her promise. In five higher-cost Tomas answers it described the hope of protecting a child without clearly stating Nessa's prediction for refusal. These are limitations in what the answers expressed. They do not establish what the model understood internally.

All 18 comparative answers identified the changed term and connected it to the consequences for both versions. I reviewed the answers in context and left every recorded verdict intact. See [the audit by run](judgments.md) for the distinction between Terra's words and my interpretation.

## What I would test next

Keep the two questions. Try a bounded comparison at the first decision that materially changes someone else's options. Freeze a new premise, have Terra identify that decision and invent a single competing version on its own. Let a fresh reader compare the original and the alternative in both orders, with a tie allowed. Preserve the first plan if the advantage disappears on reversal. Ask the producer to judge the anonymous pair and check whether the preferred motive also fits the other character, tone and later consequences.

This experiment supplied the stronger alternative. Generating one without editorial help is the outstanding test. The results support trying comparison as an editorial tool. They do not justify an automatic rewrite or a rule that always rewards the most severe consequence.

## Design and limits

I adapted three saved scenes from *Paid in Advance*, *Sunday Money* and *The Spare Bed*. In each pair, both versions start and stop at exactly the same words. The story prompt, cast, genre, narrative, decision and focus markers match. Only one phrase changes within each pair. These are controlled variations of past material. I replaced the original sentence about Ada's promise and the original explanation of Oliver's fear in both variants to make the terms comparable. In *The Spare Bed* the stronger condition comes from the saved plan.

I defined H as the version in which refusing puts a valued outcome at risk. L removes that particular reason for acting. L can still work for a different reason. The writing goal was to isolate one motive. A stronger incentive does not by itself guarantee a better scene.

### Individual readings

I kept the exact [previous two-question instruction and schema](../terra-marked-decisions-2026-12-15/protocol.json). Each version ran in six separate requests, rotating through the six positions. Terra never saw a competing version, expectation or prior assessment in those calls. A decision counted as supported if rated stated or implied, and open if rated gap or unclear. The distinction between stated and implied describes the writing. It says nothing about how strong the motive is.

The preset threshold for clear separation was support for H at least five times and an open verdict on L at least five times. I checked the responses for a correct reference to the changed consequence separately. I counted a refusal consequence as explicit when Terra specified the loss, continued benefit or remaining danger in its own explanation. Merely saying an outcome is uncertain or a character hopes to achieve it counted as partial. This language audit is my judgment. The individual notes remain visible in the [response log](judgments.md).

### Direct comparisons

Only after all individual judgments were recorded did Terra receive pairs. The new comparison instruction retained both questions, requested the difference and its consequences, and asked for a preference and separate judgments of sufficiency. A tie was available. Each pair ran three times in each order. The preset threshold for a clear comparative result was five or more choices for H, including at least two in each order.

The two tasks differ in both the material shown and the requested output. The paired task makes the contrast conspicuous. These repeated calls describe how Terra responds to three specific examples. They cannot establish a general fiction-writing success rate or a causal improvement in a full Blueprint. No scores from this exercise count as product approval.

### Reproducibility

[Protocol](protocol.json) · [All 54 answers, requests, input versions and receipts](records.json) · [Reading copies without the key](reading.md)

The project adapter used `gpt-6.1-terra` with temperature 0.65, reasoning disabled, strict structured output, no provider seed and the default service tier. The ceilings were 3,072 input tokens and 768 output tokens per call with a $0.01 reservation. An unreceipted call would count at the full reservation. The disposable runner and checkpoint files are in `data/diagnostics/terra-matched-motives-2026-12-16/`. No production code, model profiles or approved stories changed.

I verified all three substitutions, every focus marker, the twelve distinct request bodies and all 54 outputs and receipts. All 36 individual evidence quotations matched their source after removing surrounding quotation marks where needed. No retries, missing receipts or reasoning tokens were reported. At the project's recorded rates, 54,612 input tokens including 11,532 cache reads and 9,150 output tokens cost an estimated **$0.10017660 of $0.54**. Individual calls accounted for $0.06999250 and the comparisons $0.03018410. Final billing may differ.

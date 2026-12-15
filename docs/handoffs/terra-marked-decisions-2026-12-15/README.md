# Can Terra follow the marked decision and test its consequences?

15 December 2026 · [Read the marked passages](reading.md) · [All 36 responses](judgments.md) · [Full records](records.json)

**Terra identified the intended action in all 36 readings. Its judgments about motivation were much less discriminating.** It rated 34 choices believable and two unclear. It found no unsupported choice, including in the Western ending that drew six objections in the first rehearsal.

## Three readings of the same material

Each cell represents six calls. In the first experiment I supplied an interpretation and an objection. In the second Terra saw the character’s name alone. In the third I kept the character’s name, marked the exact words and changed the second question. The numbers refer to the [reading copy](reading.md).

| Passage | Named decision and objection | Character only | Marked passage and revised question |
| --- | --- | --- | --- |
| 1. Rusk leaves the grave | 6 implied | 4 implied, 2 gap, about a different act | 6 implied, about leaving |
| 2. Oliver offers tea | 6 implied, including unpaid help | 6 implied, tea only | 6 implied, tea only |
| 3. Rusk allows Ada to come | 6 stated | 6 stated | 6 stated |
| 4. Helen takes the list | 2 implied, 4 gap | 1 implied, 5 unclear | 4 implied, 2 unclear |
| 5. Rusk agrees to go to town | 6 gap | 6 implied | 6 implied |
| 6. Oliver accepts Sylvia’s terms | 6 stated | 5 stated, 1 implied | 3 stated, 3 implied |

The same verdict can mean different things when the model is assessing a different act. I checked the commitment and the alternative in each response against the passage. In passage 1 the second experiment centered on excluding Ada. In the third, all six identified the departure with Eli. Run 32 also mentioned the possibility of bringing Ada along. In passage 2 the first experiment assumed the larger agreement. This time all six left that agreement unsettled.

Four decisions received a unanimous label. Five received unanimous support when stated and implied are counted together. The two unclear judgments were both about Helen. None of the six readings committed her to doing the errands. In passage 6 the split concerned how directly Oliver's fear was expressed. I would call it stated because the plan explicitly says he fears losing that relationship.

## Where the marker mattered

The grave passage contains two decisions. Rusk demands that Ada stay behind. A few lines later, Ada lets the men leave. The old character-only reading repeatedly focused on the demand. I marked just **“the men leave.”** In this rehearsal Terra returned to the departure. Eli can take Rusk to the payroll. Rusk can go with him while reserving every later decision. He has no need to forgive Eli for the bargain to make sense.

There is an important difference between protecting a story's ambiguity and losing track of its action. In the comedy, Oliver can offer to make tea without settling who will do the errands. In another version, he actually accepts Sylvia's proposal. In that version the plan tells us he fears losing the only relationship in which he feels heard. Terra recognized the distinction.

Helen gives the clearest example of why the two findings should remain separate. In run 14, Terra explained why taking the shopping list could help her assess what her mother needs. It also left open whether she would actually do the shopping. That is enough for a dryly comic beat. A later scene that assumes she has taken over the job needs its own reading.

## The harder test came after Rusk found the money

The same Rusk appears at two moments in [Plan Two](../terra-refined-questions-2026-12-15/rusk.md#plan-two). Before he gets the money, refusing Ada's company could cost him the only person who can lead him to it. After he gets the money, refusing to go to town need not stop Ada from telling the sheriff. That was the weakness the original reader identified.

| What Terra said in run 8 | Answer |
| --- | --- |
| What could still happen? | Ada could still tell the sheriff what Eli admitted, regardless of Rusk’s choice. |
| What is at stake for Rusk? | By agreeing, Rusk gains a chance to claim his share of the truth but risks whatever consequences his participation in town may bring. |

Run 29 makes the strongest case for this reading.

> Ada could still tell the sheriff what Eli admitted, but Rusk's own public claim would depend on him.

Rusk might want to speak for himself. The cast motivation expressly includes public acknowledgment. Going in person could matter to him even if Ada speaks. But the passage gives us little sense of why having his say becomes worth the risk **now**, just after he renewed his threat. Repeating “claim his share of the truth” adds little to the marked sentence.

The model also varied in how carefully it handled the promise. In runs 13 and 34 it treated Ada's promise as unconditional. The plan doesn't establish what she would do if Rusk refused. Run 24 preserves that uncertainty. All three readings reached the same verdict.

My editorial judgment is to keep the trip open for review. I would preserve both the earlier bargain and Terra's observation that agreeing to go to town does not necessarily settle what happens to the grievance. A motive for making the trip and a reason to abandon revenge are separate questions.

## Recommendation

Keep the exact text marker and the two questions as an editorial aid. Save the scope of the commitment and the consequences of refusal independently of the verdict. A later scene can then be checked against what the characters actually agreed to.

I would freeze this wording for a small comparison before adding any more questions. Use two anonymous versions of one decision with the same action and a single change in what the character loses by refusing. Have the producer judge both first. If Terra can describe the difference but rates both equally believable again, the verdict is a poor basis for automatic selection.

## How this rehearsal worked

The [six marked passages](reading.md) are the same six cutoffs from [the character-only test](../terra-commitments-2026-12-15/README.md) and [the earlier test with a stated decision and objection](../terra-implied-choices-2026-12-15/README.md). Each includes the original writing prompt, cast motivations and scene text only up to the decision. Bold italics in the reading copy correspond to a single pair of neutral focus tags in the request. Removing those tags reproduces the previous user message exactly. Terra saw only the named character and the marked text as pointers. It received no editorial interpretation, example, objection, plot suggestion or preferred answer.

> What has this character actually committed to by this point in the story?
>
> What would still happen if this person chose otherwise? What would they lose, gain or risk by making the choice we see?

Each call answered both questions in order. Terra recorded the commitment, a quotation, anything unresolved, a plausible alternative, what could still happen, the stakes and one motivation label. **Stated** and **implied** mean the model sees sufficient support. **Gap** means an unsupported assumption is needed. **Unclear** leaves the choice or evidence ambiguous. The label concerns motive. Terra can consider a gesture believable and still leave its implications open.

Each passage appeared six times in independent requests, once in each position across six rounds. We reused Terra’s earlier model, settings, order, output ceiling and labels. Each set had identical request hashes. The marker and the revised question were introduced together, so this comparison does not isolate the effect of each. There are six distinct decisions from five plans. Repetition tests consistency on these passages. No producer preferences or story approvals are inferred.

### Records

- [All 36 readings](judgments.md) preserve Terra’s answers, including any discrepancies.
- [Frozen protocol](protocol.json) gives the exact instructions, focus spans, settings, schedule, prior file hashes and decision criteria.
- [Requests, responses and costs](records.json) preserve the provider receipts, version identifiers and distributions for all three rehearsals. Local runner and checkpoints are in `data/diagnostics/terra-marked-decisions-2026-12-15/`.

The project adapter used `gpt-6.1-terra`, reasoning off, temperature 0.65, strict output, no provider seed and a 300-second timeout. Each call allowed up to 3,072 input and 768 output tokens with a $0.01 reservation. A missing receipt would count in full. The only new model calls were for this rehearsal. No production code, model settings or story approvals changed.

### Verification and usage

I checked all 36 marked requests against the earlier messages, including the unchanged first question and story cutoffs. Every evidence quotation matches the passage after stripping surrounding quotation marks from 20 fields. I verified the structured answers, verdict totals across the three experiments and all usage receipts. The report preserves the votes as returned.

All 36 calls finished without a retry or missing receipt. The 33,192 input tokens and 5,969 output tokens cost an estimated **$0.071335 of $0.36** at the project’s recorded rates. There were no reported cache reads or reasoning tokens. Final billing may differ.

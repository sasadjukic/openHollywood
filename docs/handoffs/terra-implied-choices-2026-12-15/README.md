# When can a character’s motive stay unspoken?

15 December 2026 · [Six passages without verdicts](reading.md) · [Terra’s 36 judgments](judgments.md) · [Protocol](protocol.json) · [Records](records.json)

**Terra recognized Rusk’s unspoken reason every time. It was much less reliable about what an agreement at Sunday dinner actually covered.** Five of the six decisions got exactly the same label on all six readings. The model can consistently endorse an inference I would question.

## Results

The passage numbers match the [reading copy](reading.md). The expectation column is my editorial prediction frozen before the run. It was never shown to Terra. The vote columns contain all six readings per passage. No reading was labeled unclear.

| Passage | My expectation | Stated | Implied | Gap |
| --- | --- | ---: | ---: | ---: |
| 1. Rusk leaves the grave with Eli | Implied | 0 | 6 | 0 |
| 2. Oliver agrees to unpaid help after offering tea | Gap | 0 | 6 | 0 |
| 3. Rusk lets Ada come along | Stated | 6 | 0 | 0 |
| 4. Helen takes the shopping list | Implied | 0 | 2 | 4 |
| 5. Rusk agrees to go to town | Gap | 0 | 0 | 6 |
| 6. Oliver fears losing his private visits | Stated | 6 | 0 | 0 |

Both explicit controls were unanimous. Of the two cases I expected to work by implication, one was unanimous and the other split. Of the two I expected to expose unsupported decisions, one was unanimously questioned and one unanimously accepted. A pooled accuracy percentage would disguise those differences and give my judgments too much authority.

## Paid in Advance

In [the original bargain](../terra-refined-questions-2026-12-15/rusk.md#plan-three), Eli offers to lead Rusk to the payroll. Terra inferred that postponing the confrontation makes sense. Rusk can still resent Eli. He needs something from him now. Run 27 even distinguishes acting on the offer from knowing Eli will keep it.

The strongest comparison is within [the same alternative](../terra-refined-questions-2026-12-15/rusk.md#plan-two). In Scene 3, Rusk lets Ada accompany them because Eli makes her presence the price of his help. In Scene 4, the money is in front of them. Why would Rusk now go to town on Ada’s promise? All six checks recognized that she can report Eli’s admission with or without him. Terra took Rusk’s desire for public acknowledgment seriously, yet still found the change of mind unsupported. His dependency on Eli had expired.

This is the concession Terra [questioned but selected in all six readings](../terra-refined-questions-2026-12-15/README.md#the-useful-disagreement) when choosing a complete plan. A focused judgment can surface the weakness. We have yet to establish whether it improves a whole-story selection.

## Sunday Money

### What does Oliver agree to?

I kept the target and objection identical across the two versions. In [Plan One](../terra-ending-check-2026-12-15/sunday.md#plan-one), Oliver worries another negotiation will cost him the one relationship in which he feels listened to. All six responses identified that stated reason. His fear is enough to influence him even if Sylvia would never actually withdraw her affection.

In [Plan Three](../terra-ending-check-2026-12-15/sunday.md#plan-three), **every reading selected exactly the same evidence**.

> Oliver admits he likes the visits but saw no reason to interrupt either woman’s generosity.

Terra also referred to the second unpaid visit. In run 26 it drew on Oliver’s desire to appear devoted. These are reasons to keep visiting. They could still be true if he happily made tea and declined the errands. No response squarely addressed the scope of “They agree.” The decision label itself proposed a broad reading, which could have encouraged acceptance even though the model was told to check it.

There is a fair case for Terra’s reading. Sylvia explicitly asks him to continue helping. His double payment is exposed, the family agrees, and this version never says how burdensome the errands are. The lost working day belongs to Plan Two. I would ask what Oliver thinks he has agreed to before adding an explanation to the scene.

### How much does taking a list commit Helen to?

In [Plan Two](../terra-ending-check-2026-12-15/sunday.md#plan-two), Helen has paid to keep her time free. When Sylvia offers to read the list aloud, Helen takes it. Runs 14 and 35 treat this as a modest act of participation. Four readings want more reason for even that gesture. Runs 14 and 30 both recognize that taking the list need not commit Helen to the errands and reach opposite conclusions about whether the gesture works.

I would keep the gesture. Taking a list can be a way to stop a tiresome discussion. That reading needs no speech about family duty. Whether Helen actually takes on the shopping is a second question. The experiment ended before we see her fulfilling it. The [previous check](../terra-ending-check-2026-12-15/README.md#sunday-money) also split two to four, but included later events and varied the objection. The matching counts cannot establish what caused either split.

## What I would try next

Before testing motivation, ask **“What has this person actually committed to by this point?”** Then ask **“What in the scene makes that choice more likely than the closest alternative?”**

In a small follow-up I would withhold the proposed interpretation of the action from the first reader. Let it identify what Helen and Oliver have actually agreed to, then test the two closest readings against the same text. Keep Rusk as a comparison. If the evidence supports both readings, preserve the possibility of intentional ambiguity. Reopen the plan only if a later event requires the stronger commitment. I would keep this advisory and leave production alone for now.

## How to read these numbers

I selected six decisions from five existing plans and wrote one objection per decision. I froze my expectations before generation. They reflect earlier editorial judgments and are open to disagreement. Terra saw no expected answer, plan number, previous judgment, rewrite, competing passage, producer suggestion or earlier response. The two Oliver requests used identical wording for both the action and the objection. Two of the Rusk decisions occur at different times in one plan.

Each passage contains the original prompt, cast motivations and the unchanged plan up to and including the action. The cast tells us what the planner intends. This experiment tests planning judgment, and does not establish what readers would infer from finished prose. Later scenes and immediate payoffs were withheld. In particular, the list ends in Helen's hand. Terra never sees the groceries or parking receipts.

There were six separate calls per passage. The exact body was identical across those six calls. I rotated the order through six rounds so each passage occupied every position. Each request stood alone. The classification concerns the named choice, with another field for unrelated problems. There was no majority vote fed back into later calls.

- **Stated** means the plan says why the person makes this particular choice.
- **Implied** means their behavior or situation earns it without saying why.
- **Gap** means the choice depends on an unsupported assumption.
- **Unclear** means the action or evidence is too ambiguous for a judgment.

The first two count as support. The others leave the decision open. Only six matching readings count as unanimous. A five-vote result counts as a lean. Frequency measures repeatability on these texts. It cannot establish accuracy across stories. These are different saved versions with multiple changes, so the effect of deleting a single sentence is still untested.

[Protocol and local expectations](protocol.json) · [Complete requests, outputs and usage](records.json) · [All readings by decision](judgments.md)

Terra ran through the existing OpenAI adapter with reasoning disabled, temperature 0.65, strict structured output and no provider seed. The limit was 3,072 input tokens and 768 output tokens per generation, with a $0.01 reservation. The local diagnostic runner and checkpoints are under `data/diagnostics/terra-implied-choices-2026-12-15/`. No planner, model profile or approved artifact changed.

## Verification

All 36 calls returned valid results with receipts, no retries, no reported reasoning tokens and no cache reads. All six sets of requests had matching hashes within each set. I checked the saved sources, cutoffs, actor, evidence, refusal and verdict for every reading. All named the intended character. In the tea case the action was restated broadly as helping, which obscures the scope question above.

Thirty-five evidence fields were literal excerpts. Run 13 replaces “He” with “Rusk” in the cast motivation. Run 19 says the paid arrangement has ended but compresses the distinction between Sylvia dismissing Oliver and his refusal to work for free. I left the original responses and votes intact.

The 32,016 input and 4,898 output tokens cost an estimated **$0.06451 of $0.36** at the project’s recorded rates. Final billing may differ. The prior comparisons remain separate from these results.

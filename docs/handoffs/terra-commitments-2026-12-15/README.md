# What did the character actually agree to?

15 December 2026 · [Read the six passages](reading.md) · [All 36 judgments](judgments.md) · [Previous experiment](../terra-implied-choices-2026-12-15/README.md)

**Terra distinguished an offer of tea from an agreement to do unpaid errands. It lost sight of the decisive bargain in the Western.** I would keep the first question for identifying the scope of a choice and restore the earlier refusal test when judging motive.

## The same passages under two instructions

Each cell summarizes six separate calls. The old test named an action and supplied an objection. The new one identified the character alone. A repeated label can conceal a change in what Terra assessed.

| Passage | Previous test | Two questions | What Terra evaluated this time |
| --- | --- | --- | --- |
| 1. Rusk at the grave | 6 implied | 4 implied, 2 gap | All six named his demand that Ada stay behind. The old test named his departure with Eli. |
| 2. Oliver offers tea | 6 implied | 6 implied | All six supported the unpaid tea offer. None asserted that Oliver accepted all the errands. |
| 3. Rusk lets Ada come | 6 stated | 6 stated | All six recognized that Eli could withhold his help. |
| 4. Helen takes the list | 2 implied, 4 gap | 1 implied, 5 unclear | All six left her willingness to do the shopping undecided. |
| 5. Rusk goes to town | 6 gap | 6 implied | The action stayed the same. The standard of evidence changed. |
| 6. Oliver accepts Sylvia’s terms | 6 stated | 5 stated, 1 implied | All six connected acceptance to his fear of losing her companionship. |

Three passages received the same exact label in all six readings, down from five in the previous test. These are repeated judgments of six passages. Agreement measures consistency, and a unanimous choice can still deserve scrutiny.

## Sunday Money

### What improved

Previously the reader was asked about Oliver agreeing to do unpaid errands. Every reading quoted the line about enjoying his visits. This time every reading chose the actual offer to make tea as its evidence. The verdict stayed “implied” while its meaning changed.

| Passage and run | Earlier assessment | New account of what remains unsettled |
| --- | --- | --- |
| Oliver, run 6 | His enjoyment and established unpaid visits make his agreement believable despite the loss of income. | The agreement does not clearly establish whether Oliver accepts Sylvia’s broader proposal to help her without a fee. |
| Helen, run 14 | Taking the list is a small, ambiguous participation in the discussion, not necessarily an agreement to surrender her time. | Whether Helen will do any errands, and which ones, remains undecided. |

Five tea readings explicitly kept the broader unpaid arrangement open. Run 26 confined the commitment to tea and mentioned details of the arrangement without directly addressing the errands. The contrast with passage 6 matters. In that version Oliver actually accepts, and Terra recognized his personal reason all six times. It did not treat every agreement as ambiguous.

### Where the check can mislead

Helen can take a list to see how long it is, to stop Sylvia reading it out or to work out what she might be willing to do. Her hand moves before the reader knows which. Five readings returned “unclear.” I would keep the gesture. The open question is whether the later story depends on her taking on the work.

The saved continuation has her bring groceries and present parking receipts. That detail is outside this test. On a later pass I would ask whether the transition to actually doing the shopping works. An explanation at the dinner table could spoil the joke.

## Paid in Advance

### The reader found a different decision

The [original passage](reading.md#1-paid-in-advance--rusk) ends with Ada letting the men leave. All six responses named Rusk's earlier demand that Ada stay behind and left his acceptance of Eli's offer open. Five compared leaving Ada behind with taking her along. Run 32 came closest to the old question by comparing pursuit of the offer with refusing it and staying at the grave.

Counting four “implied” labels as four endorsements of the original bargain would misread the evidence. The model needs a way to locate the particular event under review without being told what that event means.

### The same decision, opposite conclusions

In [the other Western plan](../terra-refined-questions-2026-12-15/rusk.md#plan-two), Eli first makes Ada's presence the price of leading Rusk to the money. Terra consistently recognizes that dependency. Later the money is found and Rusk agrees to go to town after Ada offers to report Eli's admission. Compare the two questions Terra effectively answered.

| Earlier test, run 29 | New test, run 29 |
| --- | --- |
| Ada could still tell the sheriff without Rusk accompanying her. | Ada’s promise offers the public acknowledgment Rusk wants, making agreement believable, though the plan does not explain why he accepts it instead of pressing Eli. |

All six earlier checks recognized that Ada could give the account anyway. All six new checks pointed to Rusk’s desire for public acknowledgment. None tested whether Ada would still report the admission if he declined to go. Runs 24 and 29 even noted that the change of mind remained unexplained while returning “implied.”

His interest in a public reckoning is credible. What does **going with Ada** secure that **letting Ada go alone** would not? He might value speaking for himself, but the supplied passage gives little basis for deciding that this is what changed his mind. I would leave the ending open for that reason.

## Recommendation

In a follow-up, mark the exact sentence or pair of sentences where the choice is made. Give no interpretation of the agreement. Keep the first question, then use a more specific comparison for the second.

> What would still happen if this person chose otherwise? What would they lose, gain or risk by making the choice we see?

Report the scope of the commitment separately from the credibility of the action. If the scope remains open, check whether the next scene relies on the stronger interpretation before proposing a repair. I would test this on the same saved text before changing the planner.

## What changed in the test

I reused the six passages from the [previous rehearsal](../terra-implied-choices-2026-12-15/README.md), including the cast motivations, story prompts and exact stopping points. This time I named just Rusk, Oliver or Helen. Each call received both questions in sequence. Terra had to state the commitment, quote evidence, identify what was still open, name a nearby alternative, explain what distinguished it and rate the motive for the action it identified.

> What has this character actually committed to by this point in the story?
>
> What makes this particular choice more likely than the closest believable alternative?

I removed the earlier action descriptions and objections because they could supply the very interpretation under test. The model saw no votes, examples, editorial predictions, later events or proposed revisions. The six independent calls per passage used identical request bodies within each set. Each passage appeared once in each position over six rounds. Run numbers in the records preserve that order.

**How to read the labels.** Stated means the plan directly explains the chosen act. Implied means the situation supplies a believable motive. Gap means the choice needs an unsupported assumption. Unclear means the action or evidence is too ambiguous for a judgment. Only six identical labels count as unanimity. A model can agree on the label while reasoning about a different action. The counts describe these passages, with no producer ratings or general accuracy claim.

Both the framing and the questions changed together. This comparison cannot isolate each change. I used the saved baseline responses without generating them again. These are plans with cast information. They cannot tell us what a reader would infer from finished dialogue.

The existing adapter used Terra (`gpt-6.1-terra`), temperature 0.65, reasoning disabled, no provider seed and strict output. The ceilings remained 3,072 input tokens and 768 output tokens per call. A missing receipt would count at $0.01. The frozen [protocol](protocol.json) records the prompts, rules, schemas, limits and hashes. The [records](records.json) contain the exact requests, outputs, prior distributions and usage. The disposable runner and checkpoints remain under `data/diagnostics/terra-commitments-2026-12-15/` on this machine.

## Verification and cost

I verified the story text and cutoffs byte for byte against the prior requests, the new input hashes within each set, all 36 structured answers, the paired counts and the usage receipts. All 36 quotations match the supplied passages after removing surrounding quotation marks in 30 cases. No votes were changed.

The 31,608 input tokens and 5,001 output tokens cost an estimated **$0.064515 of $0.36** at the project's recorded rates. All 36 generations completed with receipts and no retries. No cache reads or reasoning tokens were reported. Final billing may differ. No production code, profile, checkpoint behavior or approved story changed.

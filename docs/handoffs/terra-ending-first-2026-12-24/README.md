# Experiment AE · What is still at stake at the end?

24 December 2026 · Complete · [Side-by-side reader](comparison.html) · [All replies and scoring](reveal.json) · [Frozen protocol](protocol.json) · [Verification](verification.json)

**Both settings added something useful in five of eight readings. Each repeated a useful contribution on only one of four plans.** The rule required at least two plans per setting, with no forced repairs. Neither setting qualifies for fresh material under that rule. I would keep the observations for development and continue testing on the same texts.

In the reader, choose **AE + AD** and **Both** to see the new readings and their saved comparisons. Uncheck **Assessments** to read Terra alone. The AD and AE identifiers belong to separate experiments.

## The question

> Start at the last scene. What did this story make you care about earlier, and where does that matter most to these particular people by the end? Give the strongest reason the story has already done enough. If something important is still missing, name the one earlier detail and later consequence that make the difference. Say whether the story needs a repair, has room for a stronger choice, or should be left alone. Do not write a solution.

The proposal asked whether a separate look at the ending could add more than repeating the priority review. I compared each new response with the [two saved AD priority readings](../terra-ad-reasoning-2026-12-24/comparison.html) for that setting. The first AD reading is common to each comparison. The second AD reading represents another chance with the same instruction. AE received neither reply. For a fair comparison at high reasoning I used the same matched AD repeat for both settings.

## What each reading added

A **yes** means the response explained a consequential connection or a relationship opportunity that neither of its AD controls had developed. The connection can be a payoff worth protecting. General praise, a restatement of the conflict or a different decision label earns no additional credit. A **no** can still be a good editorial judgment. Each reading stands on its own.

| Story | Standard 1 | Standard 2 | High 1 | High 2 |
| --- | --- | --- | --- | --- |
| [The Blue Corner](comparison.html#corner) | No | Yes | No | Yes |
| [The Spare Pair](comparison.html#boots) | No | Yes | No | Yes |
| [A Mare Called Sunday](comparison.html#harness) | Yes | Yes | Yes | No |
| [Extension Twelve](comparison.html#extension) | No | Yes | Yes | Yes |

Neither setting forced a repair of a choice I considered defensible. Standard selected “repair” once, “stronger choice” three times and “leave alone” four times. High selected them twice, three times and three times respectively. All repair verdicts concerned Des reaching the wrapping room before Winnie. Every AD priority review of that story had already identified the problem.

### The Blue Corner

Standard’s second reading asks whether the same authority will follow Gareth into a livelihood that could make him independent. High’s second reading notices the reversal for Emlyn. He started by assuming that the bread round would have to fit around another fight. Now he sits in the passenger seat learning the children’s work. Both are specific interpretations a writer could use. Each first reading largely repeated AD’s earlier position about continuing authority.

I would preserve both possibilities while developing the scene through Ceri. She has put money into the business. Her first sight of Emlyn in that seat could mean help has arrived or the business is about to be organized around boxing again. That is my interpretation after the run.

One caution in AE R03, high’s first reading. The plan says someone brought wages in a brown envelope. Describing the heckler as Emlyn’s former employer is more definite than the text permits. It does not affect my reading of the nod.

### The Spare Pair

The standout is high’s second reading, AE R02. Lionel was promised a photograph for his mother. The show has turned him into a public exhibit. Terra identified the unused personal stake without insisting on a different ending. The first high reading also noticed the photograph and expressly defended leaving it out. That is a creative disagreement about the same detail.

Standard’s second reading noticed a different payoff. Stan ends up displaying his mistake in public on the very person he was trying to keep it from. The first standard reading stayed with the familiar collision of prize, rules and dignity.

My own preference is to protect the north-facing-wall joke. If the photograph comes back, the writer could let us notice the photographer lining up the shot just before the final exchange. No new punchline is needed.

### A Mare Called Sunday

Both standard readings go beyond listing Benito’s ambition. In the first scene Rosa stops him reaching for the shotgun. Later she trusts him to help lift his wounded uncle onto a horse. The boy who expected another afternoon at the window has earned a place in the rescue. His joke gives him something to contribute that a stronger pair of arms could not. The contrast between the two instructions from Rosa is my reading of the thread Terra found.

High’s first reading also connected participation to Benito’s goal. Its second acknowledged his help, then concentrated on whether Rosa knew what Sunday would do. Its two “stronger choice” verdicts concerned Rosa’s intent and luck. Both were variations on AD’s concern.

**No AE response asked whether the armed Laird might return for the grey or how he came by Mateo’s watch.** One explicitly said the family’s relief could land without settling Laird’s fate. Laird’s eventual fate and the family’s immediate safety are separate questions. A writer could leave the former open while taking the latter seriously.

### Extension Twelve

Both high readings make the witnesses serve a second purpose. Pat can make a scene in public without telling anyone where Winnie has been staying. The drivers help protect a secret as well as interrupt an assault. Standard’s second reading also made that link. Its first connected the grip and the desire for secrecy but left the role of the witnesses in protecting that secret implicit.

All four responses challenged Des’s advance arrival. None made the history that drove Winnie into hiding a priority. The instruction allowed one main concern. We cannot infer what else the model might have recognized if asked separately.

## How sensitive is the outcome?

Three close calls matter. I recorded the individual assessments with the settings concealed and compared them to the matched controls after the reveal.

- **Standard · Extension Twelve · AE R10.** The response names both the hosts and the witnesses. I did not give extra credit for an implication the editor has to supply.
- **High · A Mare Called Sunday · AE R07.** Sharing a rescue is mentioned. The earlier exclusion and its change into trust are left implicit.
- **High · The Spare Pair · AE R14.** The response notices the photograph and says the joke works without it. It does not develop the consequence of bringing the photograph back. I counted this as restraint.

Giving credit for R10 would take standard to two plans. Giving credit for either R07 or R14 would take high to two. I would keep the stricter interpretation this time. The small sample and judgment calls make a ranking between the settings particularly fragile. If the sole goal were to find a genuinely unresolved issue twice, neither setting achieved it on any story.

## Cost and controls

| Setting | New reviews | Reasoning tokens | Other output tokens | Median call | Estimated cost |
| --- | ---: | ---: | ---: | ---: | ---: |
| Standard | 8 | 0 | 995 | 3.83 s | $0.0116617 |
| High | 8 | 5,213 | 1,022 | 16.01 s | $0.0378617 |

The new reviews cost an estimated **$0.0495234 of $0.40** using the project’s recorded rates. All 16 returned valid answers and usage receipts. No retries. No missing charges. Saved AD reviews incurred no additional cost. High cost about 3.25 times as much, and its median call took 4.18 times as long. The adapter’s elapsed time includes the token check.

I verified the [four unchanged plans](plans.json) and the exact instruction against the [original AE proposal](../terra-astra-priorities-2026-12-23/results.md). Both batches used gpt-6.1-terra, the same two rounds in the same order, independent contexts, identical story messages and an output limit of 4,096 tokens including reasoning. Standard used reasoning off and temperature 0.65. I verified the standard batch before running high with temperature omitted. Both received 8,454 input tokens, including 3,234 cached. All eight high calls reported reasoning tokens.

Only the prompt, cast, scenes, instruction and reply schema entered the reviews. The checklist was frozen and every cited field verified before live calls. These are my editorial judgments on familiar texts. I knew the prior producer discussion. Batch order and temperature handling vary with reasoning. The AD controls are historical and use different verdict options. This experiment concerns review quality, with no drafting or product changes.

## Proposed Experiment AF · Follow the consequence

I would try another question on these same plans. AE explicitly asks for the strongest defense of the ending. That may help explain why it found payoffs so readily, though this experiment did not isolate the effect of the wording.

> At the last moment when somebody changes another person’s options, what did each of them want just before it happened? What can each still do, and what would that mean for the other person’s immediate future? Use one earlier detail and one later action. Does the ending already account for the consequence, leave it open in a way that works, or overlook something that changes how the ending feels? Do not write a continuation or a fix.

Use both settings in the agreed order. Keep two isolated readings per plan and setting. Compare each with the saved AE and AD readings. Freeze what counts as an explicit link before spending. Credit a new consequence only when the response connects the earlier fact, the remaining option and its effect on someone else. Require repeatable additions on at least two plans per setting, with no insistence that a sound ending must continue. Keep the separate question of why a relationship broke down for another test. The proposal carries no spending authority.

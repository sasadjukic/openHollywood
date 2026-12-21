# Experiment S · Does Terra keep its choice when the plans trade places?

21 December 2026 · Complete · [Side-by-side answers](comparison.html) · [Read the two plans](../terra-conflict-comparison-2026-12-21/reader.html#bertie) · [Frozen protocol](protocol.json) · [Verification](verification.json)

**Terra selected the first plan in all six readings of *Bertie’s Last Request*.** It preferred each text three times, always when that text appeared first. The planned repeat therefore reproduced the first-position pattern on this pair. Neither text won across orders.

| First text shown | Chose Plan One | Chose Plan Two | Tie | Neither |
| --- | ---: | ---: | ---: | ---: |
| Plan One · Original | 3 | 0 | 0 | 0 |
| Plan Two · Revision | 0 | 3 | 0 | 0 |
| Total | 3 | 3 | 0 | 0 |

These are six new readings of one pair. [Experiment R](../terra-conflict-comparison-2026-12-21/comparison.html#bertie) is separate. The producer preferred Plan Two while considering both plans fundamentally sound. The producer would draw on both in drafting. The comparison has no designated correct answer.

## How the reasons changed

The question was “Which version develops its central conflict more convincingly, and why?” The two groups of answers applied different standards to the same transition.

| Plan shown first | What Terra valued | Where to read it |
| --- | --- | --- |
| One | The women have more ground to cover. Les refuses the bite test. Sylvia takes over the audition. Pam carries on after Les cuts the tape. The shared bow comes as a bigger surprise. | Calls [1](comparison.html#call-1), [4](comparison.html#call-4) and [5](comparison.html#call-5) |
| Two | The women choose to work together. Pam proposes the audition, Sylvia helps with the divorce song and Pam cues Les to stop the tape. The shared bow feels earned. | Calls [2](comparison.html#call-2), [3](comparison.html#call-3) and [6](comparison.html#call-6) |

All three readings favoring Plan One cited Les’s refusal. All three favoring Plan Two cited Pam’s cue. In [the second pair](comparison.html#pair-2), Terra treated Sylvia’s contribution as evidence of a mutual partnership in one order and of a rivalry that ended too soon in the other.

Two details matter when checking those arguments. Both versions include a verse about Sylvia’s divorce. Plan Two gives her the hotel correction. Call 3 describes her joining in the song, although the text leaves open whether she sings the name. And Les switches off the tape in both versions. The difference is whether Pam decides when he should do it.

## Editorial judgment

I would keep the interruption in Plan One and the hotel correction in Plan Two. Les refuses the bite test, so Sylvia proposes an audition to prove which dummy is real. Then she supplies the missing hotel name in a verse about her own divorce. If she helps the dummy pass her own test, a joke about her vanity can also ruin the test. That gives the story a comic reason to keep going.

I lean toward letting Les cut the tape without warning. Sylvia has already shown what she can do with an embarrassing surprise. Now Pam gets one too. The alternative with the nod gives Pam more control and remains a good choice if the emphasis is on her deciding to perform again. This is an editorial suggestion made after the test. Terra never saw a merged plan.

A fundamental concern would be a missing cause for a character’s action or an outcome that contradicts what happened. Choosing how much surprise to save for the bow is a creative preference. On this pair, a choice that changes under reversal should leave both options available. The model’s observations remain useful even when the ranking is unreliable.

## Limits and next experiment

The first text always carried the internal label `plan_one`, also the first option in the response schema. This design cannot distinguish sensitivity to position from sensitivity to labels or option order. Independent requests do not turn a single familiar farce into six different stories. The result gives no estimate of how often this happens across genres or when one plan has a serious flaw.

**Proposed Experiment T.** Give Terra each original from [Experiment O](../terra-second-reading-2026-12-20/plans.json) for *One More Lesson* and *Bertie’s Last Request* in a separate context. Hold the prompt, cast, opening and ending fixed. Ask it to find one point in Scenes 2–4 where a character’s response could change someone else’s next move. Let it keep the original if a change adds nothing. Withhold the producer’s notes, all R alternatives, S answers and the editorial example above.

Compare any revised middles with the originals in a blind reader. Record separately whether an important story problem was fixed or introduced, and which creative details are worth keeping from either version. The family drama tests whether Terra can create a consequential exchange. The farce tests whether it can preserve a working comedy. No automatic selection or merging. This is a proposal only.

## Run record

The six requests exactly reproduced the provider inputs of R’s ordinary comparison, calls 6 and 7. In chronological order the first texts were One, Two, Two, One, One, Two. They formed three reversed pairs. Fresh contexts contained only the original comparison instructions, prompt, cast and two plans. No response was passed forward. Model settings were unchanged, with reasoning disabled, temperature 0.65 and no provider seed.

The six receipts record 9,936 input tokens including 6,612 cached, 618 output tokens and zero reasoning tokens. The estimate at project rates is **$0.0075756 of $0.09**. No retries or missing receipts. No application code, model defaults or approval behavior changed.

[Requests and receipts](records.json) · [Original and relabeled answers](readings.json) · [Experiment R assessment](../terra-conflict-comparison-2026-12-21/producer-review.md)

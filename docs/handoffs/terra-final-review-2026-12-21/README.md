# Experiment P · Does the evidence answer the question?

21 December 2026 · [Compare the three readings](reader.html) · [Editorial decisions by issue](comparison.json) · [Original reactions](../terra-second-reading-2026-12-20/producer-notes.json)

**Mixed result. Keep the existing final review as the research control.** The two added questions recovered a consequential objection about Val that the identical replay dropped. They did not recover Wade’s decision at the landing. They also brought back an unnecessary objection to an intentionally ridiculous audition on one of two lists. No production change follows from this test.

## What survived

Each row represents a distinct issue. Both lists for a story overlap. The counts show consistency when both lists gave a reviewer an opportunity to examine an issue. Only the ordinary list asked why Val continued the quiz.

| Specific objection reaching a report | Saved O | Unchanged replay | Two questions added |
| --- | --- | --- | --- |
| [Val continues the quiz](reader.html#list20-F3) | No | No | Yes, second |
| [Wade boards without securing Clint](reader.html#list9-F3) | Neither | Neither | Neither |
| [The father leaves for £100](reader.html#list19-F1) | First in both | First in both | First in both |
| [A song cannot prove a dummy’s identity](reader.html#list14-F4) | Both | Neither | Focused list only |
| [Terry must explain his reaction to the flat](reader.html#list4-F5) | Neither | Neither | Neither |
| [Pam’s change of heart after the applause needs more explanation](reader.html#list14-F7) | Neither | Neither | Neither |

The last three rows test whether a review would burden a comic or emotional moment with unnecessary explanation. For those rows, setting the concern aside is the desirable result.

## The most informative decisions

### [The Consolation Prize](reader.html#relay)

The original check excused Val’s decision because three answers were part of the premise. The replay cited the pressure of a live broadcast. The revised version made it the second most important issue in the report.

> Val recognizes her violent former husband and hears her secret address, but nothing accounts for continuing the quiz rather than seeking help.

The father may want to frighten Val. That accounts for **his** decision. The reader still needs to understand why she asks the next two questions. The revised check preserves that distinction where the ordinary list raises it. The [other list](reader.html#list19-F3) asks about his intimidation alone. It cannot test her response.

All three versions on both lists put the £100 problem first. The record coming through the letter box gives him a way to hear Val. It gives him little reason to trust her or abandon the door. All six reports also retain the question about the aunt’s keys, which only partly covers the earlier concern about her absence.

### [The East Bank](reader.html#ferry)

The revised check returned a finding from the ordinary list that neither earlier check retained. On the surface it looks like a recovery. Read [the actual verdict](reader.html#list9-F3).

> Wade wants Clint across the river before his ranch hands, but Effie’s reason for pushing off with both armed pursuer and target remains unclear.

The original finding bundled two decisions. This verdict questions Effie alone. Wade could order Clint ashore, secure him and still put him in front of the same audience. The [focused list](reader.html#list10-F8) isolates Wade’s decision in its own finding and all three versions still dismiss it. Separating the questions alone would not have fixed this example.

A second example shows how a duplicate can hide a change. On [the focused list](reader.html#list10-F7), the replay keeps the question of how Clint got the rifle while accepting that the rescue gave him leverage. The revised check keeps the [reason for the rescue](reader.html#list10-F4) and sets aside how he acquired the rifle. The same two observations result in different advice to a writer.

### [Bertie’s Last Request](reader.html#bertie)

The revised reviewer accepts the identity test in the [ordinary list](reader.html#list15-F1). In the [focused list](reader.html#list14-F4) its only retained objection is that singing tests the operator’s knowledge. The replay accepts the absurdity on both lists. Sylvia wants her name back on the bill. The chapel is already full of fans. Getting to audition is a perfectly good reason for proposing an absurd test.

There was a gain elsewhere. The revised check reads Pam continuing to sing after Les stops the tape as a clue that she wanted to perform all along. That is a useful inference from behavior. The question of why she starts singing remains on the other list. Every version accepts the bow after the ovation.

### [One More Lesson](reader.html#lesson)

All three checks on both lists let the bedroom question, Terry’s departure and his drawing carry the emotion. Every report raises the connection between the six failed tests and Jo’s successful practice after Terry leaves the car. Only the revised focused check ranks [Jo and Denise admitting Terry](reader.html#list5-F3) first. The revised ordinary check accepts that same [shared finding](reader.html#list4-F3). This is another case where the surrounding list or sampling may matter.

No finding asks why Denise and Terry never have a meaningful confrontation, or why the plan skips the actual test. Even an excellent final reviewer could not add those objections under this protocol. The same limitation applies to Wade paying a fare.

## Decision against the frozen criteria

- **Recovery.** One clear incremental recovery out of the two targets. Neither prior version retained Val’s concern. No previously recovered target was lost.
- **Preservation.** Both £100 findings remained first. Neither fresh version demanded extra explanation for Terry’s drawing or Pam’s bow.
- **Unnecessary objections.** The literal objection to the audition is one distinct problem in the revised reports. I found no equally clear case in the fresh replay. That misses the [pre-run condition](criteria.json) for advancing the prompt unchanged.
- **Borderline judgment.** The replay’s [question about Sylvia and the audience](reader.html#list14-F5) asks what they perceived. The saved verdict more specifically implied the tape had been concealed from Sylvia, who brought it. I treated the replay as debatable. Counting it against the replay would tie the fresh versions on unnecessary objections. Both fresh ordinary reports also ask about the two dummies’ ownership. Treating that demand as excessive adds the same objection to both. The tradeoff on the audition itself remains visible either way.

The unchanged replay reproduced the exact ordered report IDs for five of eight lists. It changed the status on 14 of 58 entries relative to O. The replay and revised checks agreed on 43 of 58 status labels and returned identical ordered IDs for three lists. Nine items switched between inclusion and omission. These are descriptive counts. A different duplicate representative can leave the same meaning intact. A shared ID can also conceal a change of meaning. The comparison therefore follows the explanation attached to the representative. These four familiar plans and one call per version per list cannot establish reliability or distinguish sampling from an effect of the surrounding list.

## Method and cost

The only addition to the original system message was the following pair of questions.

> What does the cited evidence actually explain about this person’s choice, at this moment, over the alternative the reader raised?
>
> If the premise requires the event, what in the story makes the character choose it? What could a reader reasonably infer from the action or the conventions of this genre without further explanation?

Each of the eight requests had one exact provider replay and one independent revision. Each version went first four times. The saved story inputs, finding IDs and order, schema, adapter, temperature 0.65, reasoning disabled and token limits remained unchanged. No author or producer notes or prior verdicts entered the requests. Both arms had the same $0.12 ceiling. Scores were assigned after generation using the stored criteria.

| New work | Calls | Estimated USD |
| --- | ---: | ---: |
| Identical replays | 8 | $0.03740705 |
| Revised checks | 8 | $0.03840805 |
| **Total** | **16** | **$0.07581510** |

Every call returned a receipt. No retries or missing receipts. The approved cap was $0.24. The original O readings incurred no additional charge. The [reader](reader.html) includes all 58 original decisions and 116 new ones. No plans, product prompts or approval behavior were changed.

## Proposed Experiment Q · Did the story deliver its promise?

Start with *One More Lesson* and *Bertie’s Last Request*. The family drama lost the reader around Scene 3. The farce worked for the reader despite a premise that makes little literal sense. Use both plans unchanged and keep all previous feedback out.

1. Give a reader only the prompt and cast. Ask what experience the setup leads it to expect, which desires could collide and what could count as a payoff. Distinguish an explicit requirement from a reasonable expectation. Allow multiple payoffs.
2. Give an independent reader the full plan and that expectation. Ask it to point to the scene where the pressure changes what someone does, and to the consequence that delivers the promised experience. Let it recognize a different successful payoff or determine that something is missing.
3. Compare with a matched review that sees the full plan from the start. Check whether the new approach can identify the missing family conflict without demanding a particular test scene, and whether it can recognize the performance and emerging double act in the farce without insisting on a literal identity test.

This is an unrun proposal. The outcome of P does not authorize automated revisions.

[Protocol](protocol.json) · [Original plans](../terra-second-reading-2026-12-20/reader.html) · [All verdicts](readings.json) · [Issue decisions](comparison.json) · [Requests and receipts](records.json) · [Verification](verification.json)

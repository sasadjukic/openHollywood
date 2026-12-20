# Experiment N · When does Terra notice a problem?

20 December 2026 · [Side-by-side reader](reader.html) · [Original plans](../terra-intent-and-authority-2026-12-19/reader.html) · [Experiment M’s first reading](../terra-intent-and-authority-2026-12-19/producer-review.md)

**Keep the full-plan review as the research baseline.** The scene reader found a good reason to accept Dan’s invitation in *Table Nine*. It missed all three concerns we were watching for. The full-plan review caught June’s timing. Neither method caught the two cinema questions in this run.

## Where each question appeared

The [criteria](criteria.json) were saved before the calls. They reflect the producer’s clarification that the change of course and the last image in *The Long Return* allow more than one interpretation. These are three particular reader concerns, not a complete list of everything a good reader might notice.

| Reader concern | Earlier full plan, M | New full plan, N | First impression, N | Final report, N |
| --- | --- | --- | --- | --- |
| [Why does June wait until halfway?](reader.html#return-1) | Missed | Finding 2, Scene 1 | Missed | Never considered |
| [Why does Vic choose a busy performance?](reader.html#lights-1) | Finding 1, Scene 4 | Missed | Missed | Never considered |
| [What passes between Vic and the girl?](reader.html#lights-2) | Missed | Missed | Missed | Never considered |

The new full-plan calls reused the exact provider requests from M’s Review B, including settings and plans. They picked up different problems. That variability matters when evaluating any apparent gain from changing a prompt.

The scene reader asked **no questions through Scene 3** in *Table Nine*, *The Long Return* or *The House Lights*. Its first opportunity to notice each of the three concerns passed in those quiet scenes. The final review could reconsider only recorded questions. None of the three were lost in the ranking. The reader never raised them in the first place.

## What Terra did with its first impressions

| Plan | Full-plan findings | First questions | Left unresolved | Retained in the final report |
| --- | ---: | ---: | ---: | ---: |
| [Table Nine](reader.html#table) | 3 | 1 | 0 | 0 |
| [The Long Return](reader.html#return) | 3 | 1 | 0 | 0 |
| [The House Lights](reader.html#lights) | 3 | 3 | 2 | 2 |
| [The Guest of Honour](reader.html#goat) | 3 | 8 | 5 | 4 |
| **Total** | **12** | **13** | **7** | **6** |

Terra classified two questions as answered later, two as easy to miss, one as a genre convention and one as supported by the scene. Seven remained unresolved. Only the whereabouts of Iris’s hat fell out of the final ranking among those seven. The figures count questions, not confirmed story flaws.

### [Table Nine · The place card](reader.html#table-4)

At the kitchen door Dan tells Rita to stay away. At dessert he offers her his father’s chair. Both methods question the change. The scene reader later connects it to Dan asking her to tell the table what caring for his father cost him. The card makes the connection stronger. Dan has given his mother a place she can lose again. When she answers in terms of the money she sent, he turns the card back over.

That is one plausible reading of an invitation that looks contradictory in isolation. The producer accepted the behavior. The full-plan review also questions the visit to the kitchen and the public reckoning. The people within earshot had heard Rita’s funeral speech. Their presence can be the point.

### [The Long Return · A reason to go tonight](reader.html#return-1)

The full-plan review asks exactly the timing question. June had found warm tea in May’s cup that morning. The demolition crew arrives at dawn. Those facts give June reasons to be on this particular ferry. Nothing in the plan appears to change for her at the midpoint before she asks Ned to turn around.

The scene reader’s only question comes three scenes later. Why does June change her mind at the sight of the feet? It credits the combination of a childhood hiding place and Ned’s earlier account of May disappearing whenever he returned to the steps. It classifies the connection as easy to miss. A reader can accept that inference and still wonder why June waited.

The full-plan reviewer also assumes Ned sees the man on the mainland from the island. The final sentence places the man there without explicitly assigning that observation to Ned. The image can remain open.

### [The House Lights · What the reader fills in](reader.html#lights-2)

Vic has a reason to return to the cinema. Neither method asks why he chooses a screening full of witnesses. The full-plan review mentions a nearby child when assessing Len’s risk. It never asks what the girl sees when she leans over, or how Vic responds. The child gives Dora a reason to hold back and Len a reason to get her out. Her role in the plot and her own reaction are separate questions. Neither method objected to Dora’s musical warning, which Scene 3 explains.

The sequential report’s first concern is that Dora keeps hitting the piano after the money falls out. For two years she has rehearsed hitting Vic with that spanner. Len reminds her who would care for their father if she went to prison. The extra blows can tell us how much anger is left after she chooses where to put it. Asking for a spoken explanation here could weaken the scene.

The other retained question assumes Vic explains the tuning at gunpoint. The text explicitly gives him the demand to open the piano. The next sentence supplies background. It could be information for the writer, and the plan never explicitly has Vic aim at Dora. A reviewer should check those assumptions before requesting a change.

### [The Guest of Honour · Where to let the joke land](reader.html#goat-4)

Terra accepts the chairman handing over his chain as comic exaggeration. It still objects to the committee obeying Iris. The adults arranging themselves by height can be the punchline. A retired headmistress has just turned them back into schoolchildren. The producer accepted that choice.

The two reviews also ask why Bert gives up the lead and why Fran offers £50. Without knowing how much Fran would lose on thirty calendars, we cannot say the offer makes her worse off. The scene reader gives Fran credit for recovering the order later, which only partly explains how readily she refunded Bert’s deposit. It also asks how Bert sees the dance after going home. Fran’s back-cover photograph provides one possible route. The plan leaves the transition implicit.

## Proposed Experiment O · Can a second reader add something different?

Use four fresh plans with the producer’s first impressions recorded independently before revealing either review. Keep the stories unchanged. Include moments where a reader can infer an answer from behavior. Freeze the plans and evaluation before asking Terra to read them.

1. Run one ordinary full-plan B review per plan. Share that result as the starting point for both comparisons.
2. In two fresh contexts, ask for another ordinary B review and an independent review using the two questions below. Neither sees the first answer. Each may raise up to four concerns or none.
3. Compare the first review plus an unchanged second reading against the same first review plus the focused reading. Give each pair the same final check of the combined findings against the text. Keep an explicit record of duplicates, answers in the text and dropped concerns. Cap each final report at four.
4. Compare newly spotted reader concerns, useful questions lost on review and unnecessary demands to explain behavior. Report each case separately. Prefer the focused reading only if it adds useful coverage beyond an ordinary second reading without raising more unsupported objections.

> Which choices does the premise require someone to make? Given what that person knew, why choose this moment, this place and these circumstances?
>
> When something happens that another person could notice, what can we actually tell they perceived? Does their response or silence make sense in light of what they want?

These questions are a proposal. They were absent from N. The design tests the value of a different question against the benefit of simply asking twice. No further calls have been made.

## Method and cost

Terra (`gpt-6.1-terra`) ran at temperature 0.65 with reasoning disabled. A fresh full-plan review could return zero to four findings. Each sequential reading saw the original prompt and cast, the current and earlier scenes, and its exact previous questions. It could add up to two new questions per scene. Only the sixth call saw all five sets of notes. It had to account for each ID with a classification and evidence and could rank up to four outstanding issues. The order of the two methods alternated across stories. No producer or editorial notes entered either condition.

| Work | Calls | Estimated USD |
| --- | ---: | ---: |
| Full plans | 4 | $0.00974125 |
| Scene readings | 20 | $0.02243125 |
| Final checks | 4 | $0.01096375 |
| **Total** | **28** | **$0.04313625** |

All 28 calls returned valid results and receipts. There were no retries or missing receipts. The project’s recorded rates give an estimate against the approved $0.42 cap. The sequential method cost about 3.4 times as much as the four controls. It also had a different prompt, more calls and a restricted final task. Four familiar plans with one run per condition cannot isolate the effect of reading order or establish a general model limitation. No product workflow, prompt or approval behavior changed.

[Protocol](protocol.json) · [Reader criteria](criteria.json) · [All requests, replies and receipts](records.json) · [Questions and classifications](readings.json) · [Editorial comparisons](comparison.json) · [Verification](verification.json)

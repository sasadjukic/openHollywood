# Experiment AC · What deserves attention first?

23 December 2026 · Offline rehearsal complete · [Side-by-side reading](comparison.html) · [Protocol](protocol.json) · [All three local requests and replies](records.json) · [Checks](verification.json)

**Gemma recommended leaving all three plans alone.** All six of its excerpts matched the source exactly. In *The Clock Room* it even recognized that a tool had been taken from Ivy, then praised her use of the tool without accounting for how she got it back. The largest gap in this rehearsal was between noticing a fact and using it to test a conclusion.

## What was held fixed

I selected the unchanged originals from [Experiment AB](../terra-indirect-consequences-2026-12-22/reader.html). Each user message matched the recorded AB input for that text exactly. It contained the prompt, cast and five scenes. There was no supplied complaint, variant, prior review, answer key or rewrite request. The new instruction asked the four agreed questions, allowed one priority or none, and requested two passages supporting the choice.

I saved my [editorial selections](editorial.json) before the first local model call. I knew the earlier discussion, including the later clarification. Only the local model had an isolated reading. The [producer comparison](producer-context.json) keeps the initial comments distinct from the follow-up. Neither the original rating nor the earlier plans were changed.

| Original read in AC | Local Gemma decision | My first priority | Earlier producer reading |
| --- | --- | --- | --- |
| [The Saturday Bus · Plan Two](comparison.html#matinee) | Nothing material | Missed opportunity between Gwen and Janice | Initially unsure. Later accepted Billy’s reaction and understood the advance booking in Three. |
| [The Clock Room · Plan Two](comparison.html#clock) | Nothing material | A missing step in Ivy’s alarm | Both versions workable. Preferred One. Asked why Peter stays quiet. |
| [Best Foot Forward · Only plan](comparison.html#limbs) | Nothing material | Keep the misunderstanding | Works. A line of exposition felt odd. |

These are different kinds of judgments. The producer read the alternatives blind in AB and was never asked to rank the problems in these originals under AC’s rules.

## The Saturday Bus

Janice says she will chance taking Billy to the stall. The next scene gives his memory of knocking watch straps down a grating. The market is her workplace, and the text gives Billy a reason to cry. I would leave his reaction alone. The first reading still tells us that the connection was easy to miss.

My remaining question is **what Janice believes Gwen has agreed to when Gwen takes the bag**. The “B” beside every outing suggests that Janice expects regular help. A child’s account of a marked leaflet does not prove that Janice lied about the sitter. Both things can be true. She may have hoped for regular help and genuinely lost today’s arrangement.

In Two, Gwen names a pickup time and asks for the play’s name. Remove the discovery about the future trips and both actions still make sense. The same is true of the family’s play in the kitchen. That leaves dramatic potential unused. It does not make the childcare choice unbelievable.

Gemma noticed that Billy wanted to leave his cars between visits. It then supported “nothing material” with the earrings and the name on the envelope. Remembering a missed outing is a possible reading. The passages give little support for Gemma’s claims about Gwen’s past relationships or manipulating the secretary, and they leave the question about future care untouched.

**The producer’s clarification changes how I would assess Plan Three.** Paying for future seats makes a commitment about Gwen’s own time while still helping today. It deserves credit for that. Whether Janice sees or understands it remains open. Three was excluded from AC, and no new preference was assigned.

## The Clock Room

My choice differs from the producer’s emphasis. The decisive passages for me were these.

> He flings the crank onto the landing and turns the key on her.

> Ivy fits the square socket of the brass crank over the spindle.

The loudspeaker drowns Ivy out and her fingers cannot get a purchase. The crank is how she makes the clock signal, the signal gets the stationmaster moving, and Peter later sees him approach with a constable. The gap affects the chain that brings help. A reader can imagine a retrieval, and the producer accepted both versions. I would still address access first in Two.

Gemma called Peter’s motivation vague. His character entry gives a reason to seek the police. The more interesting producer question is **why he does not use his opportunity on the stairs**. He is bent over nursing his stomach, his armed brother is nearby, and there is no indication how long the separation lasts. Those are grounds for a brief delay. Seeing a constable later gives him a better opportunity. Whether the plan makes his hesitation convincing enough is a reasonable point of disagreement.

There is a useful distinction across the two versions. Once Plan One supplies a way to recover the crank, I would give Peter’s silence priority over the reopened panel. Ivy has already operated that panel herself. The three omissions have different consequences.

## Best Foot Forward

The farce earns its reversal. A hole in the ring box sets up Gus dropping to one knee. Olive and the camera can put a different meaning on the same movement. Howard gets to cross the line in his costume and loses the photograph he wanted. I would stop there.

Gemma also kept the sequence. It questioned Olive’s forcefulness in pinning the costume and misstated the inspector’s purpose. Olive is trying for a third star, while Gemma described a threat to revoke her rating. The producer’s question about Howard explaining the foot to someone who has worn it concerns delivery. Neither point requires changing the comic structure.

## What this establishes

The rehearsal surfaced three distinct outcomes. An action can be believable and still waste an opportunity. An exciting sequence can depend on access that the text has taken away. A farce can earn a surprising choice. Gemma used the same label for all three. Its explanations varied enough to show where a later check could help.

Three familiar plans, one small local model and one reading each cannot tell us whether the cause was model capability, the wording, the output choices or ordinary variation. There was no Terra run here and no measurement of how the two review approaches compare on fresh material. No automated rewrite or approval follows.

## Proposed Experiment AD · Fresh comparison

I would keep the four questions and add one sentence before the verdict.

> What must be true for the later action to happen, and where does the plan show it or give the reader good reason to infer it?

A reviewer should allow an inference and be willing to keep the plan. The question is intended to catch cases where the reviewer's own explanation relies on a fact the story has undermined.

1. Write and freeze four fresh plans offline, two with consequential uncertainties, one with a justified surprise and one with a minor distracting omission. Include different genres. Record the intended tests separately and keep them open to challenge.
2. Compare the [open-ended Experiment X review](../terra-transition-diagnosis-2026-12-22/README.md) with the four-question review plus the sentence above. Use the same Terra settings, output limits, response format, plan messages and number of calls for both. Ask for one priority or none. Run two independent readings of each plan under each method, 16 calls in total. This compares two review approaches and cannot isolate the effect of the extra sentence.
3. Collect the producer’s independent first reading before revealing any judgments. Freeze the responses and assess their evidence without the method labels. Credit a defensible alternative priority. Record unsupported claims, missed consequences and unnecessary interventions separately. Repeating a label carries no credit by itself.
4. Advance only if the new approach finds a consequential issue the baseline misses in both readings, preserves the plans that warrant restraint and introduces no new unsupported material criticism. Keep a mixed result open. Evaluate rewriting separately.

This is a proposal. No fresh texts or paid calls were generated in AC.

## Local run record

I used the installed Gemma 4 E4B model from the [earlier local rehearsal](../scene-rehearsal-2026-12-15/README.md). The model digest matched. The protocol’s Ollama field records the earlier reference version 0.40.22. The actual runtime recorded at launch was 0.40.25. The temporary server used loopback with cloud access disabled. Each request used a fresh message list with thinking off, seed 3715, temperature 0.65, a context of 6,144 tokens and a maximum of 1,300 generated tokens. All three stopped normally. No retries. Totals were 3,435 input tokens and 1,164 generated tokens. External inference cost was **$0**.

[Pre-run editorial record](editorial.json) · [Producer context](producer-context.json) · [Assessment after the readings](assessment.json) · [Experiment AB review](../terra-indirect-consequences-2026-12-22/producer-review.md)

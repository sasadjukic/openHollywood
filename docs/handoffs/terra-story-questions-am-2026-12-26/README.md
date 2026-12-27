# Experiment AM · Who writes the questions?

**Generation verified 26 December 2026 · Blind reading and diagnostics complete 27 December 2026**

[Open all eight matched comparisons](reveal.html) · [Questions, design notes, judgments and first readings](reveal.json)

## Results

The pivotal choice earned the same rating in both plans of every matched pair. Ratings measure whether the reader could accept a choice. They do not capture every creative preference.

| Grouping | Works | Partly works | Doesn’t work |
| --- | ---: | ---: | ---: |
| General questions | 3 | 1 | 4 |
| Story-specific questions | 3 | 1 | 4 |
| Standard Terra | 4 | 0 | 4 |
| High reasoning | 2 | 2 | 4 |

The first two rows and the last two rows group the same 16 plans in two ways. The story judgments were consistent across human feel, genre effect and creative potential.

| Story | Standard general | Standard specific | High general | High specific | Producer’s preference |
| --- | --- | --- | --- | --- | --- |
| The Buttonhole | A2 | A1 | A4 | A3 | None |
| Seat Seventeen | B4 | B3 | B1 | B2 | B3 and B4 tied, then B1, then B2 |
| Lead Him Out | C4 | C2 | C3 | C1 | None |
| The Prize Marrow | D4 | D2 | D3 | D1 | D1 |

The eight general requests matched their AL provider payloads exactly. Seven ratings repeated. The standard general version of *Seat Seventeen* moved from partly works in AL to works in AM. Both methods produced a favourite here. An improvement on this story is consistent with ordinary variation across attempts. One sample per combination cannot establish that either method or reasoning setting is better.

## What we learned

- **The Buttonhole.** The supplied situation made the bride responsible for two expectations. A3’s first question directed attention toward her choosing her father. I originally preferred the cost of that choice in the withheld dance. The producer’s reading showed how effectively that scene made Dennis the person to root for.
- **Seat Seventeen.** B3 gives the witness a concrete reason to worry even if she stays behind. B4 gives the cleaner a personal reason to discount the retraction. Both sets of generated questions ask about the witness’s response to the cleaner. Neither asks what makes the killer risk exposure.
- **Lead Him Out.** The original prompt only established knowledge of innocence. The extra situation required the cowboy to have stolen and sold the horses. Both question sets concentrate on saving the prisoner. All four writers independently chose Eli Mercer, a family expense, a confession, written proof and legal custody. C3 added the deliberate framing of the prisoner. The cost of letting someone else face the rope remains a separate moral question from the reason for taking the horses.
- **The Prize Marrow.** D1 starts its questions with a voluntary withdrawal. A public embarrassment gives Ethel a reason to help Arthur and a second public slight gives him a reason to reciprocate. This plan was the producer’s sole outright favourite. Every farce passed the pivotal-choice test.

All 16 pivotal judgments, 16 overall comments, 41 scene notes, 12 story ratings, four closing notes and one entry on motives are preserved in the local export. The reveal reproduces the original editorial reading, separates subsequent interpretations and summarises the producer’s comments. Questions and design notes document the inputs and outputs. The links to particular scene decisions are editorial interpretations.

**Proposed AN for discussion.** Test the drama and Western at three levels of freedom. Retain the complete situation, remove only the highlighted sentence assigning responsibility, or supply the original prompt alone. Repeat each twice per setting with the same general questions, 24 fresh plans across both stories. Record who earns sympathy and whether the conflict remains compelling. No further generation or production changes were made.

## Original protocol

[Open the side-by-side reader](reader.html) · [Blind plans](plans.json) · [Run checks](verification.json)

Can Terra use the people and circumstances in a brief to ask better questions before it writes? Does doing so change the choices and consequences in a finished plan?

## First reading

| Group | Story | Genre |
| --- | --- | --- |
| [A](reader.html#A) | The Buttonhole | Family drama |
| [B](reader.html#B) | Seat Seventeen | Suspense |
| [C](reader.html#C) | Lead Him Out | Western |
| [D](reader.html#D) | The Prize Marrow | Farcical comedy |

All four stories use the same prompt and decision situation as AL. Each has four freshly written plans, presented in a separate random order for each story. The first two columns open by default. **Show Three & Four** switches to the other pair. You can select any two plans or view all four on a wide screen. The names of the methods, reasoning settings, questions and design notes are withheld from the reading copy.

Rate human feel, genre effect and creative potential independently. Ties, no acceptable plan and undecided are all valid. The optional **Pivotal choice and notes by plan** section lets you assess each of the four choices separately. A specific moment when a choice became more or less convincing is especially useful. The reader keeps notes in the current tab when storage is available. Use **Reading notes** to copy or save all four stories before closing it.

## What changed

Every writer received AL’s original brief, fixed starting stakes, story instructions and output format. Every plan has three character entries and five scenes. Writers were free to invent histories, actions and endings. Both methods supplied three questions within the first planning request.

- **General** repeated AL’s three questions verbatim. The plan was generated afresh.
- **Story-specific** used a separate, independent call at the same reasoning setting to formulate three questions from the prompt and situation. Terra was asked to identify the consequential decision most in need of justification, another person whose reaction could change its consequences, and the apparently easier alternative a reader might expect. It was told to leave the answers open. The next call received the three returned questions in that order, without edits. Only that block differed from the general writing request.

The full set comprised eight question sets and sixteen plans. The two settings developed their own questions. All eight matched comparisons used fresh contexts. No earlier plans, reviews, editorial examples or answers were supplied. There was no post-plan critique, selection, replacement or revision. The question step uses an additional call and changes what the writer is asked to consider. The comparison measures this procedure as a whole.

## Execution

Standard Terra completed its twelve calls first. All twelve passed the usage, schema and input checks before high reasoning began. Each batch used the same schedule, with four question sets followed by eight plans, up to three calls in flight at once. Both used gpt-6.1-terra without a seed. Standard used reasoning effort none and temperature 0.65. High used effort high and omitted temperature.

| Terra | Question sets | Plans | Input tokens | Reasoning tokens | Other output tokens | Estimated USD |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Standard | 4 | 8 | 7,078 | 0 | 8,790 | $0.05279750 |
| High | 4 | 8 | 7,087 | 12,197 | 7,928 | $0.10948375 |
| Total | 8 | 16 | 14,165 | 12,197 | 16,718 | $0.16228125 |

All 24 calls returned receipts. The eight question-writing calls together cost an estimated $0.01234750. The eight general plans cost $0.07325250. The eight story-specific plans cost $0.07668125 plus their questions. These estimates use the project’s recorded model rates.

AL’s planning limits applied to both kinds of writer. Each plan allowed 3,072 input tokens and 8,192 output tokens including reasoning. Each set of questions allowed 2,048 input and 4,096 output. The approved maximum was $0.50 per batch and $1.00 total, with $0.025 reserved per question set and $0.05 per plan. A missing receipt would count at the full reservation. No retries.

The offline rehearsal exercised 24 requests. The saved control requests matched the eight corresponding AL provider requests exactly. Every story-specific request received its own three questions verbatim. Each matched pair had the same brief, writer settings, schema and limits. High reasoning usage appeared on all twelve high calls.

All sixteen texts were distinct, each with three different cast names and five scenes. Every viewpoint was in the cast. No writer reported a prompt conflict. Plans ranged from 505 to 707 words against a soft target of 500–600. The reader includes the complete plans without trimming. These checks establish format and delivery. Creative assessment remains open.

The offline reader test verified the four prompts and situations, 48 cast entries, 80 scenes, layout changes, note retention, copy and download, narrow screens and print. Editorial impressions were saved from the shuffled copies before viewing the assignment key or the generated questions. The editor knew the earlier AL reading and the AM study design.

## Review method recorded before the reading

Save the first impressions before examining the assignments or questions. Compare the general and story-specific plans within each story and setting. Count the pivotal-choice ratings separately from creative preferences. A favourite leaves the other plans unranked. Trace a decision to its effect on another person and a later choice or consequence. Allow convincing implications. Check whether the initial stakes survive and whether the resolution fits the genre. Record repeated ideas, newly escalated stakes and disagreements.

After the reading, check each question set for specificity, implied solutions, unsupported assumptions and overlooked decisions. Then check what the writer did with each question. Distinguish asking about the wrong problem from leaving a useful question unanswered. One plan per combination and one story per genre limit generalization. Reasoning settings also differ in temperature and run order.

**Future comparison for discussion.** Separately vary how much of the story Terra may invent, including the cause and severity of the conflict as in AK, while preserving the user’s premise. Keep the question method fixed for that comparison. Verify any promising approach on unseen premises before changing the product. No production workflow changes were made.

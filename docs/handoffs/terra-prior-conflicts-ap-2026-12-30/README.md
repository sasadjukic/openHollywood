# Experiment AP · Does seeing earlier conflicts help Terra find new ones?

**30 December 2026 · Generation, blind reading and review complete**

[Open the revealed reader](reveal.html) · [Read the audit](producer-review.md) · [Review data](reveal.json)

In all four pairs, seeing the earlier conflicts led to more new ideas. The reader kept 10 new conflicts from the informed menus and 5 from the independent ones. Across new and familiar conflicts together, the independent menus earned 17 marks and the informed menus 11.

All eight closing notes, 31 conflict notes, 40 selected endings and three conflict-only marks were checked. The original export remains local. The comparison reproduces Terra’s reasons and the earlier editorial observations alongside summaries of the reader’s comments. The offline Chrome checks verified 120 texts and their marks, 40 references and first readings, eight reasons, navigation and print visibility at desktop and mobile widths.

[Open the side-by-side reader](reader.html) · [Blind text data](menus.json) · [Verification](verification.json)

| Premise | Reading sets | Conflicts | Endings |
| --- | --- | ---: | ---: |
| The Buttonhole | [A](reader.html#A) · [C](reader.html#C) · [E](reader.html#E) · [G](reader.html#G) | 20 | 60 |
| Lead Him Out | [B](reader.html#B) · [D](reader.html#D) · [F](reader.html#F) · [H](reader.html#H) | 20 | 60 |

## Reading

Open one tab. Use the navigation at the top for all eight sets. Choose any endings you would develop or use **Keep conflict only** if you would replace all three endings. Select again to undo. Mark **No preference** to pass on a set or leave it undecided.

Brief notes are welcome wherever a choice particularly worked or fell short. You can leave any note blank. The preview under **Reading notes** covers all eight sets. Use **Copy all notes** or **Save text file** before closing the tab. The reader uses session storage where available and sends nothing. Separate tabs may hold different copies.

## Comparison

Each of the two original premises was tested at standard and high reasoning. Within each of those four pairs, one writer received the premise alone. The other also received exactly the first five conflict descriptions Terra generated in [AO](../terra-conflict-menus-ao-2026-12-28/README.md) for the same story and reasoning setting. This was the original generation order, before the earlier reader shuffled the options.

Both writers received the same system instruction, schema and token limits within each pair. We varied which condition ran first across stories and settings. Each writer had a fresh context. Neither writer saw earlier endings, selections, editorial notes, reviews, proposed plots or the other AP attempt.

## Exact instructions

The writing instruction begins with the original [D](../terra-conflict-menus-2026-12-18/README.md) text.

> Offer five ideas for conflict in this story given the prompt. For every conflict offer three ideas of how the story could end. Use one or two sentences per field. Return only the requested text in the supplied format, without headings or numbering inside the fields.

We appended the same two sentences in both conditions.

> Make the five conflicts meaningfully different from one another and from any earlier conflicts supplied. Vary who wants what from whom, what stands in their way, what happened before the story, who pays a price and which decision determines the outcome.

The only change in the informed user message was a blank line, the heading “Earlier conflicts” and the five original conflict descriptions on separate lines after the premise. This comparison tests whether access to those descriptions helps under that common instruction. A comparison to AO also changes the writing instruction.

Each separate selector saw the premise and one new shuffled menu, in the same order and with the same codes as the reader. It received no earlier menu and no condition label.

> Which one conflict and ending combination would you most want to develop into a short story for this prompt? Select one listed option by its code and give your reason in one or two sentences. Do not rewrite the choices.

All 40 conflicts and 120 endings appear verbatim. We kept the assignments, original order, selectors’ reasons and editorial reading sealed until the producer returned the notes.

## Run and cost

Standard Terra finished and passed verification before high reasoning began. Each batch comprised four menus followed by four selections. The model was `gpt-6.1-terra`. Standard used reasoning effort none and temperature 0.65. High used effort high and omitted temperature. All four high writing calls and three of four high selection calls reported positive reasoning usage. The fourth selection receipt explicitly reported zero reasoning tokens despite a verified high setting. We kept that completed selection as returned. Treat the high group as assigned to high reasoning, with usage varying by call. Both used default service tier, no seed, no tools and no conversation history.

| Terra | Task | Calls | Input tokens | Output tokens | Of which reasoning | Estimated USD |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Standard | Menus | 4 | 1,957 | 3,233 | 0 | $0.01861125 |
| Standard | Selections | 4 | 3,538 | 208 | 0 | $0.0054625 |
| High reasoning | Menus | 4 | 2,071 | 9,171 | 5,674 | $0.04844375 |
| High reasoning | Selections | 4 | 3,712 | 354 | 137 | $0.00641 |

All 16 calls returned valid structured results and receipts. The total estimate at the project's recorded rates was **$0.0789275 of $0.48**. There were no retries or replacement calls.

| Terra | Task | Input limit | Output limit including reasoning | Reservation per call |
| --- | --- | ---: | ---: | ---: |
| Standard | Menu | 2,048 | 5,120 | $0.03 |
| Standard | Selection | 8,192 | 768 | $0.015 |
| High | Menu | 2,048 | 8,192 | $0.05 |
| High | Selection | 4,096 | 3,840 | $0.025 |

The two spending limits were $0.18 and $0.30. A missing receipt would have counted at its full reservation. The offline rehearsal checked 16 mock calls and 120 label mappings. The run audit reconstructed all requests including the reference text and each selector’s input, verified input versions and provider receipts, and matched the blind files to every source option. An offline browser check covered all eight sets, three viewport widths, selection, conflict-only marks, saving, reloading, copying, export and print layout.

## Reading plan

Judge each new pitch against the five corresponding AO conflicts. Distinguish an old dilemma from a familiar situation that changes what someone must decide and from a new source of conflict. Compare reader interest, first ideas and selector choices separately. Preserve all repeated options. A different subject alone need not produce a better story.

The independent editorial reading also asks whether changing the relationship would change the decision, and what the ending does with that connection. This extra question stayed out of the model requests. The producer's response to each story remains a separate judgment.

There are four matched pairs and only one joint generation per condition in each pair. The informed requests include additional text. The reasoning configurations also have different sampling and token settings. These menus can identify promising choices to test in scenes. They cannot demonstrate that an ending will feel earned in a complete story. No automatic development, drafting, approvals or product changes are part of AP.

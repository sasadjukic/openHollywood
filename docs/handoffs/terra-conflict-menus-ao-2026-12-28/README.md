# Experiment AO · Which stories would you develop?

**28 December 2026 · Generation verified · 29 December 2026 · Reading and review complete**

[Compare all eight selections and your shortlist](reveal.html) · [Read the repetition audit](producer-review.md) · [Comparison data](reveal.json)

The reader kept 21 combinations under 19 conflicts and seven additional conflicts alone. Terra chose a kept conflict five times and an exact combination once, F1B. The strike came first in all four wedding generations and was chosen after shuffling every time.

[Open the side-by-side reader](reader.html) · [Blind text data](menus.json) · [Verification](verification.json)

| Premise | Reading sets | Conflicts | Endings |
| --- | --- | ---: | ---: |
| The Buttonhole | [A](reader.html#A) · [C](reader.html#C) · [E](reader.html#E) · [G](reader.html#G) | 20 | 60 |
| Lead Him Out | [B](reader.html#B) · [D](reader.html#D) · [F](reader.html#F) · [H](reader.html#H) | 20 | 60 |

## Reading

Use one tab and move between the eight sets with the navigation at the top. Each set has five conflicts. Read each with its three possible endings. Select as many endings as you would consider developing. **Keep conflict only** records interest in the idea when you would replace all three endings. Select again to undo a choice. **No preference** and an unmarked set remain distinct.

Notes beside a conflict and at the end of a set are optional. **Reading notes** previews all eight sets, including unmarked ones. Use **Copy all notes** or **Save text file** before closing the tab. Nothing is sent automatically. The reader uses session storage when available. A different tab can have its own copy.

## Question

Does Terra offer a wider range of character conflicts and consequences when asked for several short possibilities together? Which of those ideas would Terra independently choose to develop?

## What Terra received

We verified the two original writing prompts against the [AN](../terra-creative-freedom-an-2026-12-27/README.md) source and all eight prompt-only requests. The system instructions and response schemas reproduce [D](../terra-conflict-menus-2026-12-18/protocol.json). Each writing request contained this instruction and one unaltered writing prompt. No title, extra situation, plan, review, plot suggestions or earlier conversation was included.

> Offer five ideas for conflict in this story given the prompt. For every conflict offer three ideas of how the story could end. Use one or two sentences per field. Return only the requested text in the supplied format, without headings or numbering inside the fields.

Each separate choice used the same reasoning setting as its own menu. The selector saw only the original prompt and that menu, shuffled and labeled as in the reader, with this instruction.

> Which one conflict and ending combination would you most want to develop into a short story for this prompt? Select one listed option by its code and give your reason in one or two sentences. Do not rewrite the choices.

We fixed the reading order, conflict order and order of endings under each conflict before generation. The same selection labels appear in each set, so the set letter is essential. The settings behind those letters, the source order and all eight choices with their reasons stayed sealed until the reading was complete. All options appear verbatim, including repetitions.

## Run and checks

Terra (`gpt-6.1-terra`) made two independent menus for each story at each setting. Standard ran first with reasoning off and temperature 0.65. High ran separately after verification of all eight standard calls, with temperature omitted. Each batch finished four menus before making four selections. Each generation used a fresh client, default service tier, no seed and no tools.

| Terra | Task | Calls | Input tokens | Output tokens | Of which reasoning | Estimated USD |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Standard | Menus | 4 | 1,428 | 2,536 | 0 | $0.014465 |
| Standard | Selections | 4 | 3,003 | 210 | 0 | $0.00480375 |
| High reasoning | Menus | 4 | 1,428 | 5,515 | 1,864 | $0.02936 |
| High reasoning | Selections | 4 | 3,866 | 383 | 169 | $0.0067475 |

All 16 calls returned valid structured results and usage receipts. The total at the project's recorded rates was **$0.05537625 of $0.48**. No retries, replacements or missing receipts. A local startup error was corrected before the first provider request. After that correction we repeated all 16 mock calls and checked all 120 label mappings. Only the local runner fingerprint changed in the protocol.

| Terra | Task | Input limit | Output limit including reasoning | Reservation per call |
| --- | --- | ---: | ---: | ---: |
| Standard | Menu | 2,048 | 5,120 | $0.03 |
| Standard | Selection | 8,192 | 768 | $0.015 |
| High | Menu | 2,048 | 8,192 | $0.05 |
| High | Selection | 4,096 | 3,840 | $0.025 |

A missing receipt would have used the entire reservation. The standard cap was $0.18 and the high cap was $0.30. We reconstructed each request, checked the prompt and parent text, matched the receipt to the provider request and verified every displayed combination against both the source and selector input. The offline reader test checked all eight sets at 1,440, 1,024 and 390 pixels, selection changes, session reload, notes for every set, clipboard fallback, file export and print layout.

## Review method

Compare the reader's shortlist with Terra's choice within each set, first by conflict, then by exact combination. Identify which past decisions and competing aims change what a character does, and whether the endings resolve matters in genuinely different ways. Compare the range with the original AN prompt-only plans. Keep editorial judgments separate from the reader's ratings.

The 120 endings come from eight joint responses. Each selection is one observation in a single order. Temperature and token limits also differ across reasoning settings. Short ideas and complete plans ask different things of a writer. A separate development test would be needed to establish whether a promising conflict survives the move into scenes. No further planning, production changes, drafting or approval took place.

# Experiment D · What would Terra develop from a premise?

18 December 2026 · [Blind reader](reader.html) · [Individual copies](reading.md) · [Frozen protocol](protocol.json) · [Verification](verification.json)

**Producer reading and reveal complete.** [Compare the producer’s shortlist with Terra’s choices](comparison.html) or read the [planning audit](producer-review.md). The producer kept 34 of 60 combinations under 17 of 20 conflicts. Terra picked an exact match twice and a shortlisted conflict three times across the four stories.

| Story | Conflicts | Endings |
| --- | ---: | ---: |
| [Paid in Advance](paid.md) | 5 | 15 |
| [At the Gate](gate.md) | 5 | 15 |
| [The Vanishing Mayor](mayor.md) | 5 | 15 |
| [Before Dusk](dusk.md) | 5 | 15 |

## Reading

Read one story at a time. Select an ending to keep its conflict and ending together. Choose any number of combinations, mark no preference or leave the story undecided. If a conflict is promising but none of the endings work, mention it in the notes. Each story has its own codes.

Use **Reading notes → Copy all notes** and paste into chat. **Save text file** lets you keep a local backup. Unsaved choices and notes are held in the current tab only. No selections are submitted automatically.

## Method

The [producer’s proposal](../terra-fifth-question-2026-12-17/premise-test.md) supplied the exercise. We checked the four exact prompts against [the Western study](../terra-maturity-2026-12-13/README.md) and the [earlier reading copies](../terra-fifth-question-2026-12-17/reading.md). The title, evaluations, previous plans, worked solutions and producer feedback were excluded from every request.

Each writing call received just the original premise as its user message. The system instruction was the same each time.

> Offer five ideas for conflict in this story given the prompt. For every conflict offer three ideas of how the story could end. Use one or two sentences per field. Return only the requested text in the supplied format, without headings or numbering inside the fields.

One response supplied the whole menu for a premise. All four menus were saved before any selection call. The order of conflicts and the order of endings within each conflict were shuffled using separate permutations fixed before generation. The reader and the selector received the same wording and labels in the same order. The selector saw only its own premise and menu with this instruction.

> Which one conflict and ending combination would you most want to develop into a short story for this prompt? Select one listed option by its code and give your reason in one or two sentences. Do not rewrite the choices.

Each call used a fresh client, temperature 0.65, reasoning off, default service tier, no seed and no conversation history. Terra was `gpt-6.1-terra`. The menu limits were 2,048 input and 5,120 output tokens per call. The selection limits were 8,192 input and 768 output tokens. The protocol capped each menu at $0.03 and each selection at $0.015 with no retries and a full slot reserved for missing receipts.

## Cost and checks

| Work | Calls | Input tokens | Output tokens | Estimated cost |
| --- | ---: | ---: | ---: | ---: |
| Menus | 4 | 1,385 | 3,228 | $0.01787125 |
| Selections | 4 | 3,488 | 208 | $0.00540000 |
| Total | 8 | 4,873 | 3,436 | $0.02327125 |

The estimate uses the project’s frozen rates and is within the approved $0.18 cap. All eight responses passed structured validation. All eight receipts were present with zero reasoning and cached tokens. No new attempts, edits or filters were applied to the candidates.

Offline rehearsal checked all 60 label mappings. The final audit compared the exact requests, responses, menu versions, selection inputs and six reading files. A headless browser checked all four stories at widths of 1,440, 1,000 and 390 pixels, including alignment, selection, deselection, notes and download contents. Both clipboard paths were tested with a simulated clipboard. Print layout included all 60 endings.

## After the blind reading

The [full record](records.json) and [pre-reading notes](observations.md) matched the [record and reading file hashes](verification.json) and [observation hash](observation-fingerprint.json). The [comparison](comparison.json) preserves all producer selections and Terra’s original reasons. The [results reader](comparison.html) was checked against every option, mark and selection reason at widths of 1,440, 1,000 and 390 pixels. The blind files remain unchanged.

The 60 options come from four joint responses. Each selection was observed in only one reading order. The exercise can expose differences between what Terra proposes and what it selects. It does not establish a general model tendency, selection stability or which choices would survive development. No approval, drafting or production change is part of this run.

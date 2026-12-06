# 0071. Direct a rewrite from selected prose

**Accepted · 2026-12-06**

## Decision

A selection in the full-draft reader belongs to one manuscript and one immutable scene version. Store the selected quotation and its start and exclusive end in Unicode code points. Validate all four against the saved source before accepting an edit or a note. The producer can select one occurrence of a repeated sentence, including text spanning paragraphs within a scene.

- **Add a revision note** and **Use this as an example** save producer annotations as local workflow events. The rewrite form lets the producer choose up to three directions, including whole-story and scene notes. The writer and critic receive the quotation, its location, adjacent words, the producer’s text and its intended use. A saved annotation stays with the draft where it was written.
- **Keep my wording** saves a new human-authored scene version and a separate completed manuscript. All other scene references are reused. The existing draft library, comparison, selection and export paths use the new manifest. The transaction records the parent and protects against duplicate submissions. Saving the edit uses zero model calls.
- Subsequent writing passes can return an explicit marker for each protected passage. The application inserts the literal text before critique or continuity review and records its new position against the producing invocation. Unambiguous literal output is also accepted. A missing or ambiguous passage takes the existing bounded retry path. Drafts retain their protection through subsequent edits and rewrites.
- The producer marks edits that change a story fact. The reader names the affected scenes and requires a completed continuity rewrite before making the result current. The production pass checks those changes against later scenes and builds a fresh story bible. An edited manuscript never claims that an older bible was validated against its new prose.

## Producer trial

When comparing a candidate with its immediate source, label differences inside the selected words, at their boundaries, or elsewhere. A direct edit compares the exact selected occurrence. Other baselines still show all differences without attributing them to a selection made on a different draft.

Save an exact line first. On that edited draft select another passage and give an example or a note. Read the rewrite, compare with the edited source, and check the protected line, the surrounding prose and the later consequences. [Producer revision plan](../../open_hollywood_bible/producer_revision_plan.md#4-give-a-passage-note-or-supply-the-words-yourself)

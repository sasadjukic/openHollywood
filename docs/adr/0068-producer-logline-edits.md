# ADR 0068 — Producer logline edits at blueprint review

- Status: Accepted
- Date: 2026-12-03

At the existing Story Blueprint checkpoint, the producer can replace the logline in the artifact inspector. Save validates the blueprint and commits a successor version and a human edit event together in SQLite. The event binds the run, graph interrupt, parent and result. All prose lives in the artifact versions. Previous versions and critiques retain their original identities.

The workspace publishes the saved version ID as the new review token. Save and decision recording take the same SQLite write reservation before checking the review. A repeated save of the same wording against the same parent returns the same version. A different edit or decision from an obsolete review gets a conflict. Both old and new runs use the existing graph interrupt until the producer submits a decision.

On approval the graph checkpoints the exact reviewed version. A composer revision under the same premise carries the producer's logline into integration. Production checks its approval record and verifies the chain of human logline changes back to the original model invocation. The inspector reads authorship from the human edit event, and shows the parent's wording. Opening, saving and cancelling an edit require zero model calls.

The edit uses the existing artifact-version and append-only workflow-event schemas. The interaction applies to the logline of the blueprint under review. Further editable fields and post-production revisions have their own milestones. [Producer revision plan](../../open_hollywood_bible/producer_revision_plan.md)

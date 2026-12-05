# 0070. Commission and compare a rewrite of a completed short story

**Accepted · 2026-12-05**

## Context

A producer who has read a finished story can have a specific change in mind while still wanting to keep the first draft. Opening an export lets them read the prose but gives them no way to direct another writing pass from that manuscript.

## Decision

- **Read full draft** opens the complete manuscript in the right inspector. Its source is one completed production's ordered list of accepted scene versions. Earlier workspace productions with that record are readable immediately.
- A producer can commission a rewrite with one to three notes. Each applies to the whole story or a named scene. One optional instruction names something the writer should keep. Three is an initial interface limit for the manual trial.
- A request creates a separate production run linked to its source. The request records the exact approved blueprint, accepted source scenes, final source bible when available, and producer direction. Submitting the same request again returns its existing run. The worker uses the ordinary scene production graph and a fresh budget with the source run's limits.
- For each scene the writer receives the source prose, applicable notes, and preservation instruction. The critic receives the applicable direction. New scenes pass through continuity review and build the candidate's own story bible in order. A scene-specific note can have consequences in later scenes. A rewrite can therefore cost about as much as another production.
- A finished candidate can be read in full or compared with any completed draft in that project. The comparison aligns scenes by identity and shows paragraph additions and removals. **Keep as current draft** records the producer's choice for the project and its default exports. Explicitly opening or exporting another draft uses that draft's own accepted versions.

## Consequences

The producer can return to the original or branch again from any completed workspace draft. History and producer notes are stored locally. Passage selection and preference learning across rounds are later steps in the [producer revision plan](../../open_hollywood_bible/producer_revision_plan.md).

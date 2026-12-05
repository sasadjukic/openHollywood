# ADR 0069 — Direct edits to planning artifacts

- Status: Accepted
- Date: 2026-12-04

At the Story Blueprint checkpoint, a field edit identifies the reviewed blueprint version, the interrupt, the planning section, the item's stable story ID and the field. The API validates the entire proposed blueprint, including references between its characters, relationships, locations, rules, beats and scenes. Names and descriptions are editable. Item identities and ordering stay stable.

The integration invocation records the exact specialist versions from which it assembled the blueprint. Editing a character, relationship, location or world rule creates successors of both that source version and the reviewed blueprint in one SQLite transaction. The human edit event records their parentage. The inspector uses those exact versions when a project has several attempts.

The world summary, beats and scene plans originate inside the blueprint. Their library entries open the corresponding item in an immutable blueprint version. The version selector opens the same item in an earlier blueprint by story ID. Production materializes its scene assignments from the approved blueprint and uses the matching pinned character dossiers.

Save uses the same review lock and idempotent version mechanism as logline editing. A validation failure leaves the review untouched. A successful save advances the review and makes no model call. A subsequent composer revision receives the edited specialist versions and the producer's changes to integrated fields as inputs to the next blueprint proposal. The producer reviews that proposal before production. [Logline editing decision](0068-producer-logline-edits.md)

The *Super Picnic* trial showed that a note opened from a dossier needs an explicit destination. A scoped Revise decision stores the artifact key and field alongside the producer's instruction. The review lock verifies that the selected field belongs to the reviewed blueprint. The existing character or world specialist returns a single replacement value, validated against the original dossier and its blueprint. Its successor points to the exact source version. The integrator and production receive the new version. An ordinary blueprint note skips the specialist.

For either form of Revise, the integrator receives the prior world summary, beats and scene plans, tied to the exact reviewed version. It proposes field changes against stable item IDs. List changes append entries and can explicitly remove existing ones. A structural beat change can supply a replacement sequence. The application validates the assembled result before publication. This preserves an earlier reveal when a later note changes another field in the same scene. A producer can request a reveal in a scene's required elements when the backstory is intended to surface in the prose.

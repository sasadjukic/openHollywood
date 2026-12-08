# Producer-directed revisions for short fiction

**Proposed sequence · 2026-12-02.** Begin with a change a producer can try in minutes. Build up to the point where they can read a fifth draft, recognize the direction they gave on the second, and return to the first whenever they choose. Implementation status belongs in the [project tracker](step_by_step_implementation.md).

The normal path still has one required human decision, Story Blueprint approval. After production, the producer can finish with the delivered story, **Request a rewrite** under the approved blueprint, or **Revisit blueprint** to change the story's direction. Both actions start from the version on screen. The product contract already describes final review and the effect of changing an approved blueprint. [Product contract](product_contract_and_benchmarks.md) · [Artifact review design](ui_ux.md)

## 1. Edit one blueprint field and take it through production

Start with the logline at the existing approval checkpoint. Click the text in the right panel, edit, and choose **Save** or **Cancel**. Saving creates an immutable, human-authored successor locally with zero model calls. Show the previous wording and keep the composer available. Approval applies to the saved version.

The production handoff recognizes a recorded human edit, validates its parentage, and binds the approved version to the production run. Repeating a save returns the same version. An outdated tab receives a conflict when it tries to save different wording or approve its old version. [Production handoff](../apps/api/open_hollywood_api/services/production_workflow.py) · [Logline editing decision](../docs/adr/0068-producer-logline-edits.md)

**Manual trial.** Replace the logline with a sentence you already have in mind. Cancel once, save once, reload, then approve. Can you tell what you authored and which version went into production? Engineering checks the recorded inputs and model-call count.

## 2. Edit the planning artifacts you actually review

Extend the same interaction to character, world, and scene-plan content. Make it work from the artifact selected in the lower-left list as well as from its section in the blueprint. A change made in either place must appear in the assembled blueprint the producer approves. Prior versions stay available in history. Preserve internal references and show any broken references with the affected field. When a change calls another creative choice into question, let the producer resolve it directly or give the agents a note.

**Manual trial.** At blueprint approval, change one character's motivation from their dossier. Open the blueprint, expand that character, and check the wording. Open a scene plan from the library and check how the motivation fits its goal or turning point. Use **Add a revision note** for a second change where you know the desired effect but haven't found the wording. Review the resulting blueprint before approving, then read the scene in the finished story. Report where either interaction made you repeat yourself. [Planning edits decision](../docs/adr/0069-producer-planning-edits.md)

**Producer feedback · *Super Picnic*, blueprint v6 and finished story.** Editing beat four and adding and removing Flora's secret worked. The first **Revise** put her Sprite Olympics setback in blueprint v5, including a reveal in scene five. Her dossier still showed an empty Secrets field. The second revision dropped that reveal. The producer read the finished story and confirmed that Gary acted as the villain across scenes four through six, as intended. Flora's secret was the missing change.

**Follow-up trial.** On a story awaiting approval, open a character sheet, choose **Add a revision note**, select **Secrets**, and describe the backstory. To put the reveal on the page, name the moment it should surface. Choose **Revise field and blueprint**. Check the character's Secrets and the chosen scene's Required elements. Give a second note from the blueprint about a different character in that scene, choose **Revise**, and check both details before approving. The finished *Super Picnic* remains the record of the original trial.

**Continue from a saved blueprint.** Open Story Blueprint, choose a version in the inspector and select **Continue from this version**. It opens a linked attempt at approval using the saved brief, premise, specialist artifacts and critique. Reopening makes zero model calls. The previous attempt remains in history. The control is available when the review and its inputs can be recovered. On *The Deep Frequency*, try v4, open Mara Vale's Secrets, then give the beat and scene note using **Revise**.

**Cast revision trial.** At the checkpoint, select **Add a character** under **Revision scope**, enter the name, and say what they should do and in which scene. Choose **Revise cast and blueprint**. Check the new dossier, relationship changes, and scene participants. To try removal, select **Remove a character**, choose the name, open the list of referenced planning items, and say who takes over their actions or which moments to cut. Compare both versions in the inspector before approving.

## 3. Commission Draft 2 and compare it with Draft 1

Choose **Read full draft** beside the story exports. The right inspector shows the complete manuscript in scene order. Open **Request a rewrite** on the draft you want to use. Give one to three notes, choose the whole story or a named scene for each, and optionally say what the writer should keep. You can switch to **Read** while composing notes on that draft, then return to the form. Choose **Preview rewrite scope**, review the scenes, then choose **Start rewrite**.

The worker takes the selected prose, its approved blueprint and story bible through a new production pass with its own budget and run controls. Read the candidate, then choose **Compare drafts** to see which scenes changed and which paragraphs were added or removed. The comparison opens against its source. You can select Draft 1 for comparison in later rounds. Choose **Keep as current draft** to make the candidate the default. Either draft can be read, exported, or used for another pass. [Rewrite decision](../docs/adr/0070-producer-directed-story-rewrites.md)

**Manual trial.** Use a real note you had after reading *Innocence*. Read Draft 2 as a story before opening the diff. Which draft would you keep, where did the note land, and which passage would you want back? A preference for Draft 1 is a useful result.

## 4. Give a passage note or supply the words yourself

Let the producer select text in the right panel and attach a note, make an exact replacement, or provide example wording for a rewrite. Label the two uses of supplied prose **Keep my wording** and **Use this as an example**. Bind selections to an exact draft, scene and passage so repeated phrases and later edits cannot move a note silently.

Save a direct correction locally with human authorship and no model call. Make it readable in its own draft version. If the producer commissions a rewrite, carry protected wording forward and show changes outside the selected passage in the comparison. A change to a story fact must identify the continuity work it needs before the revised draft becomes current. The existing correction proposal and writer experiments provide cases where a small request changed a neighboring passage. [Precise human corrections, step 11](../docs/story_quality/story-quality-implementation-guide-2026-10-05.md#step-11-support-precise-human-corrections) · [Writer edit scope](../issues/006-writer-edit-scope.md)

**Manual trial**

1. Open a completed story and choose **Read full draft**. Highlight one line of dialogue within a scene, choose **Keep my wording**, enter the replacement and choose **Save edited draft**. Use **Compare drafts** to check that only those words changed.
2. Choose **Read** on the edited draft. Highlight a second passage, choose **Add a revision note**, describe the effect you want and choose **Save note**.
3. Highlight a third passage, choose **Use this as an example**, enter a sample of the voice you want and choose **Save example**.
4. Open **Request a rewrite**, check the saved directions you want to send, choose **Preview rewrite scope**, then **Start rewrite**. The first three steps use no model calls.
5. Read the new draft, then choose **Compare drafts** against the edited source. Check your first line verbatim. Look at the other two passages and at changes labeled **Outside selected passages**. Choose **Keep as current draft** if you prefer the rewrite.

To try a factual correction, tick **Changes a story fact** when saving the direct edit. The reader holds that draft for a continuity check. Request a rewrite and check the later consequences before choosing the result as current. [Passage decision](../docs/adr/0071-producer-passage-direction.md)

## 5. Return to pre-production from a finished draft

Add **Revisit blueprint** beside **Request a rewrite**. Open a working copy of the blueprint that produced the selected draft, linked to both. Let the producer edit it or request model changes through the familiar checkpoint. Show the proposed production scope and why. Approval starts a new production run on this branch. The producer can leave the working copy and return to the completed story at any time.

Start with a safe option to redraft the full story when the implications are broad. Carry the source draft and the producer's keep notes into the new assignment. Build the branch's story bible against the new blueprint and accepted scenes. Scope draft selection, approvals and exports to the branch so exploring a different ending cannot displace the original.

**Manual trial**

1. Open *Innocence*, choose **Read full draft**, and select the manuscript with the revised coin exchange. Choose **Revisit blueprint**. Optionally enter “Keep Mason’s exchange with the man when he flips the coin,” then choose **Open working blueprint**.
2. At the familiar checkpoint, edit the final scene plan or give a structural note using **Revise**. Read the resulting plan. Only the working blueprint receives the changes.
3. Before approving, choose **Read source draft** and check the ending you started from. Choose **Revisit blueprint** and **Resume working blueprint** to return to your saved changes.
4. Expand **Review production scope** and confirm how the scenes will be handled. The default is a full redraft. **Approve blueprint** starts a separate production with its own story bible. Choose **Read new direction** when it finishes, then **Compare drafts**. The comparison opens against the manuscript you selected in step 1.
5. Read the coin exchange and the ending in both drafts. Both can be exported. Choose **Keep as current draft** only if you want to change the project default. [Blueprint branch decision](../docs/adr/0072-revisit-a-finished-drafts-blueprint.md)

**Follow-up trial on Innocence**

1. Choose Draft 4 if you want the exchange in its original position outside the saloon. Revisit its blueprint and enter a keep instruction that includes “before Mason enters the saloon.” A review opened from Draft 5 uses Draft 5’s opening as its source.
2. In Scene 4, describe the confrontation between Mason, Ruth and Laramy and the outcome you want. Expand **Possible blueprint conflicts** at the checkpoint. Compare the new scene with the quoted beats, continuity requirements and **Proposed ending**. Edit any text you disagree with. For the opening, compare the source passage with Scene 1’s planned entry.
3. Approve the working version. During production, incomplete coverage of an explicit scene direction sends the scene through the existing repair cycle. A persistent omission can stop the attempt at the revision limit. The previous manuscript remains available.
4. Open **Read new direction** and **Compare drafts**. Read the opening and all three characters’ roles in the ending. Expand **Typography only** in a scene to see both versions of cosmetic changes. Report whether each role and the exchange’s placement read as you intended.

## 6. Carry creative direction across later rewrites

Give each story a short, inspectable record of the producer's direction. Let them keep a note for later drafts, attach an accepted or rejected example and its reason, limit it to a scene or branch, and amend or retire it. Carry the relevant active entries into each writer assignment within its context budget. New explicit direction takes precedence. Choosing a draft alone does not establish which of its qualities the producer liked. Pin the exact direction used for each run so switching models or reopening an older draft preserves its history. [Preference design, step 12](../docs/story_quality/story-quality-implementation-guide-2026-10-05.md#step-12-remember-preferences-deliberately)

**Manual trial.** On Draft 2, record something you want the writer to keep doing. On a later pass, give an exception for one scene. By Draft 4 or 5, can you recognize the preference in a new passage and the exception where you asked for it? Check a different project for accidental carryover.

1. Open **Read full draft → Creative preferences → Remember a preference**. Try “Keep dialogue brief and leave pauses unexplained.” Leave **Use on** set to all drafts of this story. Optionally start from a saved note or add a short example and the reason to follow or avoid it.
2. Choose **Exception for one scene** and select the final scene. Under **Use instead**, try “Let one character finish a longer thought without interruption.” Leaving it blank suspends the preference in that scene. Choose **Save preference**.
3. Choose **Request a rewrite**. Expand **Saved preferences for this rewrite** to check the scope and exception. Give a one-time note or tick **Use saved preferences without adding a rewrite note**, then choose **Preview rewrite scope** and **Start rewrite**.
4. In the resulting manuscript, expand **Creative preferences used for this draft**. Read the dialogue in two scenes and compare how the exception worked. New explicit notes take precedence if you give a different direction for one pass.
5. Open **Creative preferences → Retire**. The next rewrite will omit that preference. The previous draft still shows the version it used. **Retired preferences → Restore** makes it available again. Saving, editing and retiring use no model calls. [Preference decision](../docs/adr/0073-remember-producer-preferences.md)

## 7. Reuse unaffected work and measure the result

Refine the scope preview using feedback from the earlier trials. For each scene, explain whether its existing prose can carry forward, it needs a continuity check, or it needs rewriting. Account for who knows what, motivation, and setup and payoff across scenes. Let the producer widen the assignment. Rebuild or recheck the affected story-bible history before publishing the new draft, and retain a full-redraft option when the consequences are uncertain.

**Manual trial.** Use *Between Floors* for two contrasting requests. Tighten a late exchange, then separately change which passenger first understands the voice. Compare the predicted scope with what actually changed, the calls and cost for each, and whether the consequences read convincingly. Reuse earns its place when it saves work and the resulting story still holds together. [Between Floors reading copy and run record](../docs/benchmark_reports/terra-linear-trio-2026-12-01.md)

1. Open **Read full draft** and pick a source manuscript. Under **Request a rewrite**, target a late scene by name and ask to shorten an exchange without changing what anyone learns. Select **Local wording or dialogue only** and **Preview rewrite scope**. A new or amended story-wide preference may send additional scenes to the writer. Preferences the source already used can stay in place without widening this request.
2. Read the explanation for each scene. Under **Also rewrite specific scenes**, add an earlier scene and preview again. Try **Full redraft** to see all scenes go to the writer. Return to the wording option and clear the extra scene before starting the trial. Previews spend no model calls.
3. Choose **Start rewrite**. Read the candidate. Open **Rewrite scope and actual usage** and **Compare drafts**. Check the earlier prose, the targeted exchange, how many calls were used and the estimated cost.
4. Select the **same source manuscript** in the draft selector. Target the same scene and ask for a change in who first understands the voice. Select **Story facts, knowledge, motivation or setup**. Preview and run it. Read the earlier clues and the later reactions, then compare the results and usage of the two passes. Choosing a current draft is optional. An alternative workspace trial is *Called Off*, using scene 5 for a dialogue edit and then for a change in who first understands the warehouse decision.
5. To try blueprint scope separately, open **Revisit blueprint**, change one scene plan, and expand **Review production scope** at the checkpoint. Choose a scope, inspect its reasons, and choose **Save production scope** before approving. Revising the blueprint again resets that version's choice to a full redraft. [Scene reuse decision](../docs/adr/0074-scene-scope-for-producer-revisions.md)

**On the producer's saved workspace.** *Innocence*, Draft 7, already used the saved dialogue preference. For scene 3, *The Planted Knife*, the wording preview carried scenes 1–2, sent scene 3 to the writer and checked scene 4. Changing who recognizes Mason's intention first sent scenes 1–2 and 4 through review. Draft 4 was still selected as current and had not used that preference, so both requests there sent all four scenes to the writer. These were read-only previews.

## How manual feedback changes the plan

After each slice, engineering supplies a runnable path and records the source and result versions, checks performed, and model usage where applicable. The producer can respond in ordinary language. One sentence about an awkward interaction or a passage worth keeping is enough. Add observations beneath the relevant step with the date, draft, and resulting decision. Use that feedback to adjust the current slice or reorder the next one. Mention ties, regressions and abandoned experiments alongside improvements.

Each implementation slice includes the necessary SQLite migrations, generated API contract updates and applicable repository checks. Verify normal autonomous drafting alongside the new path. Update the authoritative tracker with evidence as slices land. For literary comparisons, gather the producer's reading first and show mechanical evidence afterward.

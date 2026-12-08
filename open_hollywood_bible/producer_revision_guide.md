# Open Hollywood producer’s guide to revisions

Use these tools when you know a line should change, when you want the writer to solve a story problem, or when reading a finished draft gives you an idea for another version. The seven sections are tools you can use independently. A single dialogue edit doesn’t require all seven.

**Before the first draft**, work at the **Human checkpoint** in the middle panel. Select an artifact from the lower-left list to inspect it on the right. **After production**, choose **Read full draft** beside the exports. In the right panel, the **Manuscript** selector determines which draft your next action starts from. The draft marked **Current** is the default for reading and export. You can explore another draft without changing that default.

## 1. Edit the logline yourself

At the checkpoint, open **Story Blueprint** and select the version marked **in review**. The logline is the short pitch at the top. Click its text or **Edit**, enter your wording, then choose **Save**. The new version appears immediately. Expand **Your logline edit · Previous wording** to see what you changed.

**Cancel** discards an unsaved edit. **Save** records your words locally with no model call and leaves the blueprint open for further work. Choose **Approve blueprint** only when you’re ready for production to start.

## 2. Change a planning artifact before approval

Open the character sheet, beat, scene plan, or world detail you want to change. You can also expand it inside **Story Blueprint**. Choose the action that matches your intention.

| What you want to do | How to do it |
| --- | --- |
| Supply the exact detail | Click the field’s **Edit** link, enter the change and **Save**. Check the corresponding entry in the blueprint. |
| Ask the model to revise one field | On the artifact, choose **Add a revision note**. In the checkpoint, choose the field, write the note and select **Revise field and blueprint**. |
| Change how the story unfolds | Leave **Revision scope** on **Story plan**, describe the affected beats or scenes, and choose **Revise**. |
| Add or remove a cast member | Under **Revision scope**, choose **Add a character** or **Remove a character**. Name the character and describe their role, or say who takes over their actions. Choose **Revise cast and blueprint**, then check the cast list, character sheets and affected scenes. |

A secret and its reveal are two different requests. “Give Flora a secret about why she left the games” belongs in **Secrets**. If the reader should learn it, add “Have Flora tell Pip in scene 5.” Check both Flora’s sheet and the scene plan before approving.

**Regenerate** replans from the premise in the same attempt. **Fork direction** closes that attempt and explores a different plan in a linked one. For a specific change to the existing plan, use **Revise**. To recover an earlier blueprint, select it under **Version** and choose **Continue from this version** when available. Reopening that review uses no model calls.

## 3. Commission a rewrite and compare the manuscripts

1. Choose **Read full draft**, select your source under **Manuscript**, then choose **Request a rewrite**.
2. Give one to three focused notes. For each, choose a named scene or **Whole story**. Use **What should the writer keep?** for details you want preserved. “Keep Mason’s exchange with the man *before he enters the saloon*” specifies both the moment and its placement.
3. Choose **Preview rewrite scope**, inspect the scene list, then **Start rewrite**. The original remains available.
4. Read the candidate. Open **Compare drafts** to compare it with its source, or select Draft 1 as the comparison. **Typography only** lets you inspect cosmetic changes separately. Choose **Keep as current draft** if you want this candidate to become the default.

## 4. Work on a specific passage

In **Read**, highlight the words you mean within a single scene. Choose what the writer should do with them.

| Action | What happens |
| --- | --- |
| **Add a revision note** | Describe the effect you want, then **Save note**. The note stays attached to that passage for a rewrite. |
| **Keep my wording** | Enter the exact replacement and choose **Save edited draft**. You get a new manuscript immediately, with your wording protected in later rewrites. |
| **Use this as an example** | Enter sample wording and choose **Save example**. The writer can follow its tone or rhythm in different words. |

All three saves use no model calls. To send a note or example, open **Request a rewrite** on the draft where you saved it and select the items under **Saved passage notes and examples**. They count toward the three-note limit. If your replacement changes something that is true in the story, tick **Changes a story fact** when saving. Commission a rewrite to check its consequences before making the result current.

## 5. Reopen the blueprint to explore a different story direction

Use **Revisit blueprint** when the idea changes the plan itself, such as giving the ending to a different character.

1. Select the finished draft you want to build on. Choose **Revisit blueprint**, enter anything this direction should keep, then **Open working blueprint**. Opening the copy uses no model calls.
2. Edit or revise the working blueprint at the checkpoint. If **Possible blueprint conflicts** appears, read the pink-underlined wording on both sides. A linked detail is a prompt to compare. If two instructions really disagree, edit the beat, scene or ending that still describes the old direction.
3. Open **Review production scope**. A revisited blueprint defaults to a full redraft. If you change the scope, choose **Save production scope** before approving. Review it again if you revise the blueprint version.
4. Choose **Approve blueprint** to start production. When it finishes, choose **Read new direction** and compare it with the source. The original stays available. If you leave before approval, return from the source draft with **Revisit blueprint → Resume working blueprint**.

## 6. Remember a preference, make an exception, or retire it

Open **Creative preferences → Remember a preference** in the draft reader. Write a direction such as “Keep dialogue brief and leave pauses unexplained.” You can start from a saved passage note or add an example to follow or avoid, with a reason.

Under **Use on**, choose **All drafts of this story** or **Source draft and its descendants**. Under **Apply in**, choose a scene or **All scenes**. With all scenes selected, **Exception for one scene** lets you give the final scene different guidance, such as “Let Ruth finish one thought without interruption.” Leave the replacement blank to skip the preference there. Choose **Save preference**.

Check **Saved preferences for this rewrite** before commissioning a pass. A one-time note can override a preference for that pass. You can also choose **Use saved preferences without adding a rewrite note** to ask for a pass devoted to those preferences. Afterward, **Creative preferences used for this draft** shows what the writer received. **Edit preference**, **Retire** and **Restore** affect future work. Earlier drafts keep their record.

## 7. Preview the work and check what actually changed

In **Request a rewrite**, choose **Local wording or dialogue only** for a line edit. Choose **Story facts, knowledge, motivation or setup** if another scene may need a different clue or reaction. **Preview rewrite scope** is free and explains each scene’s assignment.

| Preview | What to expect |
| --- | --- |
| **Carry forward** | The existing prose and its accepted story history still match. The scene carries over unchanged with no model call. |
| **Check continuity** | The reviewers start with the existing prose. If it still works, it can stay word for word. If they find a problem, the writer can revise it. |
| **Rewrite** | The scene goes to the writer. Some of its original wording may still work. |

To widen the pass, open **Also rewrite specific scenes** or choose **Full redraft**, then preview again. After production, **Rewrite scope and actual usage** shows where the writer worked, which scenes changed, the call and token counts, and estimated cost when available.

**A two-pass test for your next story.** Start both requests from the same draft and target the same scene. In scene 3 of *Innocence*, “Tighten Mason’s questions without changing what anyone learns” produced tighter dialogue in Draft 8. For the second pass, the producer returned to Draft 7 and asked for Ruth to recognize Mason’s intention before Laramy did. The preview flagged scenes 1, 2 and 4 for continuity checks. Try the same pair of changes with your own characters. For each pass, jot down the source and result draft numbers, the note, and one passage that tells you whether it worked. Read the story first, then use the comparison and usage figures to explain what you noticed.

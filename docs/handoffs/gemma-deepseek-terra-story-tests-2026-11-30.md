# Handoff for the dedicated story-testing thread

November 30, 2026 · Open Hollywood · `C:\Users\sasad\Desktop\Projects\openHollywood`

**Start here.** Prepare the six Ollama Cloud production comparisons below. Verify the two routes and frozen inputs, rehearse the handoffs offline, and present the expected usage, cost or quota impact and proposed limits before live dispatch. The previous Terra budget approvals covered completed runs. This handoff is the starting plan for a new batch.

## 1. Gemma and DeepSeek on the same approved stories

Run both models on each of the following three titles, starting with *Perfect Silence*. Assign one model to all four production roles in each run (scene writer, scene critic, continuity supervisor and Story Bible maintainer). Use **production prompt contract v61 and graph 9**. The existing Terra manuscript is the third version available for comparison on each title.

| Story | Archived inputs and run IDs | Existing Terra reference |
| --- | --- | --- |
| Perfect Silence · 5 scenes | [Case manifest](../../data/diagnostics/terra-september-replay-2026-11-29/perfect-silence/case.json) · [Pre-production artifacts](../../data/diagnostics/terra-september-replay-2026-11-29/perfect-silence/preproduction.json) | [Manuscript](../../data/diagnostics/terra-september-replay-2026-11-29/approved-results/perfect-silence/perfect-silence.md) |
| The Bone Labyrinth · 6 scenes | [Case manifest](../../data/diagnostics/terra-september-replay-trio-2026-11-29/the-bone-labyrinth/case.json) · [Pre-production artifacts](../../data/diagnostics/terra-september-replay-trio-2026-11-29/the-bone-labyrinth/preproduction.json) | [Manuscript](../../data/diagnostics/terra-september-replay-trio-2026-11-29/approved-results/the-bone-labyrinth/the-bone-labyrinth.md) |
| The Seamstress · 6 scenes | [Case manifest](../../data/diagnostics/terra-september-replay-trio-2026-11-29/the-seamstress/case.json) · [Pre-production artifacts](../../data/diagnostics/terra-september-replay-trio-2026-11-29/the-seamstress/preproduction.json) | [Manuscript](../../data/diagnostics/terra-september-replay-trio-2026-11-29/approved-results/the-seamstress/the-seamstress.md) |

- **Gemma 4.** The user’s Ollama Cloud label is `gemma4:31b`. The September archive and Open Hollywood’s signed-in Ollama route recorded `gemma4:31b-cloud`. Verify the route resolves to the requested cloud model and record the exact requested and returned IDs.
- **DeepSeek.** Use `deepseek-v4.1-flash:cloud` on Ollama Cloud. Both cloud deployments have previously been exercised through the local Ollama daemon. [Recorded routes](../benchmark_reports/reviewer-gemma-deepseek-v61-results-2026-10-20.md)

Each manifest points to the September production, applied human approval, exact Blueprint and artifact hashes. The adjacent `approved-inputs.sqlite` also contains a Terra-bound production run. Create a fresh isolated run and profile per challenger from the archived pre-production lineage. Verify matching Blueprint, scene plans, characters and starting Bible, with the original archive and completed Terra runs kept intact. The [previous replay runner](../../data/diagnostics/terra-september-replay-2026-11-29/replay.py) is explicitly wired to Terra.

Match the reference runs’ length guidance, seed policy and revision limits. Use the 96,000 input-token and 8,000 output-token per-call allowances where supported, verify effective context and thinking settings, and document provider differences. Record retries, usage and incomplete runs. The September Gemma manuscripts are historical references for how Gemma performed under the older contracts.

**Decision after the six productions.** Deliver the results and ask whether the user wants to add another challenger. The user has reserved that choice until both Gemma and DeepSeek finish all three stories. If selected, compare the additional model on the same inputs. *Alyssa* and *Space Detective* are available for later confirmation.

## 2. Terra creates the Blueprint and writes the manuscript

After the comparison phase and the user’s model decision, run **three fresh projects** with `gpt-6.1-terra` on every pre-production and production specialist, using the project’s existing OpenAI credential configuration. Estimate planning and production usage separately. Record the pre-production contract and graph actually used, and keep production on v61 / graph 9 for comparison.

1. **Perfect Silence from the original user premise.** Read `input_state.premise` from the archived `story_blueprint` run identified by the [manifest](../../data/diagnostics/terra-september-replay-2026-11-29/perfect-silence/case.json). This is the original user text about an over-scheduled professional seeking silence. Give Terra that premise and the normal story constraints. Let it invent its own characters, scene plans and Bible.
2. **A previously unused dialogue-led premise.** Choose the premise with the user before generation. The story should depend on a sustained conversation.
3. **A previously unused discovery- or decision-led premise.** Choose a premise that gives a consequential realization or choice room to develop.

Present each Terra Blueprint at the normal **human approval checkpoint** before drafting. Save the Blueprint as presented, any requested changes and the approved version. This preserves what the user needs to judge Terra’s planning alongside its finished writing.

## Reading and deliverables

The reader preferred the five earlier Terra manuscripts for fewer conspicuous contrastive framings and triplets, more varied scene descriptions, fewer closing recaps, more natural sustained dialogue and better pacing. These are reader observations to investigate. Keep the review criteria, earlier manuscripts and critiques outside generation inputs.

Give the user uniformly formatted, anonymously labeled manuscripts in varied order, with the model key kept separately until preferences are recorded. Allow ties and record any recognized version. Use the [reader form](human-story-review-template-2026-10-20.md) for first impressions. Then use the [scorecard](../../data/diagnostics/terra-comparative-story-test-plan-2026-11-30.md) to examine recurring phrasing per 1,000 words, scene openings and endings, and passages where dialogue or pacing affected the reading.

For every completed story, link the manuscript and verify it against the ordered accepted scene versions. Keep the run database, first drafts, critic and continuity decisions, input/output tokens, final prose word count and cost or available quota evidence. For the full Terra runs, also link the approved Blueprints and show usage by stage. The [five-story audit](../../data/diagnostics/terra-writer-critic-audit-2026-11-30.md) explains how prior comparisons traced a reading preference back to a first draft or revision.

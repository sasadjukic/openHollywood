import assert from "node:assert/strict";
import { chromium } from "playwright-core";
import { preview } from "vite";

// Run from apps/web after building. All API traffic belongs to this fixture.
const server = await preview({
  configFile: false,
  preview: { host: "127.0.0.1", port: 0 },
});
const browser = await chromium.launch({ channel: "chrome", headless: true });
try {
  const page = await browser.newPage({
    viewport: { width: 1440, height: 900 },
  });
  const project = {
    id: "story",
    name: "The Last Ferry",
    story_format: "short_prose",
    artifact_count: 1,
  };
  const version = {
    id: "blueprint-v1",
    version_number: 1,
    created_at: "2026-12-05T12:00:00Z",
  };
  const artifact = {
    id: "blueprint",
    artifact_key: "integration_story_blueprint",
    artifact_type: "story_blueprint",
    active_version_id: version.id,
    title: "Story Blueprint",
    status: "approved",
    versions: [version],
  };
  const bibles = ["source-bible", "branch-bible"].map((id, i) => ({
    ...version,
    id,
    version_number: i + 1,
  }));
  const bible = {
    ...artifact,
    id: "bible",
    artifact_key: "canonical_story_bible",
    artifact_type: "story_bible",
    title: "Canonical Story Bible",
    active_version_id: "branch-bible",
    versions: bibles,
  };
  function scenes(candidate) {
    return ["The Fare", "The Crossing", "The Landing"].map((title, i) => ({
      title,
      scene_id: "scene-" + i,
      scene_number: i + 1,
      version_id: (candidate ? "new-" : "old-") + i,
      prose:
        i === 1
          ? candidate
            ? "Mara slid the letter into the river."
            : "Mara pocketed the letter."
          : i === 0
            ? "🌒 Wait. Wait. The ferry bell rang."
            : `The ferry bell rang ${i + 1} times.`,
    }));
  }
  let firstDraftReady = false,
    current = "first",
    direction,
    finished = false;
  const savedNotes = [];
  let remembered = null;
  let usedPreferences = [];
  let edit;
  let branch = false;
  let branchFinished = false;
  let previewedScope;
  let branchOptions = { impact: "full", widen: [] };
  function scopePlan(options, branchReview = false) {
    return {
      options,
      key: options.impact.padEnd(64, "0"),
      scenes: scenes(false).map((s, i) => ({
        ...s,
        source_version_id: s.version_id,
        action:
          branchReview && options.impact !== "full" && i !== 2
            ? "check"
            : "rewrite",
        reason: branchReview
          ? "Review the changed blueprint."
          : "An active creative preference applies here.",
      })),
    };
  }
  const revisionText =
    "Keep the greeting at the landing and revise the final exchange. "
      .repeat(8)
      .trim();
  let submittedRevision = null;
  const runs = () =>
    [
      ...(branchFinished ? ["alternative"] : []),
      ...(edit ? ["edited"] : []),
      ...(direction ? ["second"] : []),
      "first",
    ].map((id) => ({
      id,
      workflow_name: "scene_production",
      current_node: "accept",
      status: id === "second" && !finished ? "running" : "succeeded",
      approved_blueprint_version_id: version.id,
      parent_workflow_run_id:
        id === "alternative"
          ? "new-review"
          : id === "second"
            ? "first"
            : "planning",
      branch_source_draft_id: id === "alternative" ? "edited" : null,
      final_story_bible_version_id:
        id === "alternative"
          ? "branch-bible"
          : id === "edited"
            ? null
            : "source-bible",
      accepted_scene_version_ids:
        id === "second" && !finished
          ? []
          : scenes(id === "second").map((s) => s.version_id),
      budget: {},
      usage: {},
      retryable_nodes: [],
    }));
  const errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
  await page.route("**/api/v1/**", (route) => {
    const url = new URL(route.request().url()).pathname;
    const last = url.split("/").at(-1);
    let json;
    if (last === "preferences") {
      json = remembered ? [remembered] : [];
    } else if (url.includes("/preferences/")) {
      const change = route.request().postDataJSON();
      assert.equal(change.expected_version, remembered?.version ?? 0);
      remembered = {
        id: last,
        source_draft_id: "first",
        source_note_id: change.source_note_id,
        value: change.value,
        version: change.expected_version + 1,
      };
      json = remembered;
    } else if (last === "rewrite-scope") {
      previewedScope = scopePlan(route.request().postDataJSON().scope);
      json = previewedScope;
    } else if (url.includes("/branch-scope/")) {
      const request = route.request().postDataJSON();
      assert.equal(request.version_id, version.id);
      if (request.save) branchOptions = request.options;
      json = scopePlan(request.options ?? branchOptions, true);
    } else if (url.includes("/blueprint-branches/")) {
      assert.match(url, /drafts\/edited\/blueprint-branches\//);
      assert.deepEqual(route.request().postDataJSON(), {
        preserve: "Keep the ferry bell.",
      });
      branch = true;
      json = "new-review";
    } else if (last === "decisions") {
      assert.match(url, /new-review\/decisions$/);
      const decision = route.request().postDataJSON();
      assert.equal(decision.interrupt_id, "branch-token");
      if (decision.action === "revise") {
        assert.equal(decision.instruction, revisionText);
        submittedRevision = decision.instruction;
      } else {
        assert.equal(decision.action, "approve");
        branchFinished = true;
      }
      json = { status: "queued" };
    } else if (url.includes("/passage-notes/")) {
      const note = route.request().postDataJSON();
      assert.equal(note.passage.draft_id, "first");
      assert.equal(note.passage.scene_version_id, "old-0");
      assert.equal(note.passage.quote, "Wait.");
      assert.equal(note.passage.start, note.intent === "example" ? 2 : 8);
      assert.equal(note.passage.end, note.passage.start + 5);
      json = { id: last, note };
      savedNotes.push(json);
    } else if (url.includes("/passage-edits/")) {
      edit = route.request().postDataJSON();
      assert.equal(edit.passage.start, 8);
      assert.equal(edit.passage.draft_id, "second");
      assert.equal(edit.replacement, "Come back.");
      json = "edited";
    } else if (url.includes("/rewrites/")) {
      assert.equal(route.request().method(), "PUT");
      direction = route.request().postDataJSON();
      usedPreferences = [structuredClone(remembered)];
      assert.deepEqual(direction, {
        notes: [
          ...savedNotes.map((s) => s.note),
          { scene_number: 2, text: "Let Mara give up the letter." },
        ],
        preserve: "Keep the ferry bell.",
        scope: { impact: "story", widen: ["scene-2"] },
        preview_key: previewedScope.key,
      });
      json = "second";
    } else if (last === "selection") {
      current = "second";
      json = current;
    } else if (last === "drafts") {
      json = {
        current_run_id: current,
        drafts: [
          "first",
          ...(finished ? ["second"] : []),
          ...(edit ? ["edited"] : []),
          ...(branchFinished ? ["alternative"] : []),
        ].map((id) => ({
          run_id: id,
          blueprint_version_id: version.id,
          source_run_id:
            id === "alternative"
              ? "edited"
              : id === "edited"
                ? "second"
                : id === "second"
                  ? "first"
                  : null,
          from_revisited_blueprint: id === "alternative",
          edit: id === "edited" ? edit : null,
          continuity_scenes: id === "edited" && edit.changes_fact ? [1] : [],
          can_rewrite: true,
          direction: id === "second" ? direction : null,
        })),
      };
    } else if (url.includes("/comparison/")) {
      json = scenes(true).map((s, i) => ({
        scene_id: s.scene_id,
        after_title: s.title,
        before_title: s.title,
        changed: i !== 0,
        typography_only: i === 2,
        blocks:
          i === 1
            ? [
                {
                  kind: "removed",
                  paragraphs: [scenes(false)[i].prose],
                  scope: "outside",
                },
                { kind: "added", paragraphs: [s.prose], scope: "outside" },
              ]
            : i === 2
              ? [
                  {
                    kind: "typography",
                    previous_paragraphs: ['"Home," she said.'],
                    paragraphs: ["“Home,” she said."],
                  },
                ]
              : [{ kind: "kept", paragraphs: [s.prose] }],
      }));
    } else if (url.includes("/drafts/")) {
      json = {
        run_id: last,
        blueprint_version_id: version.id,
        can_revisit_blueprint: true,
        scenes: scenes(last !== "first").map((s, i) =>
          last === "edited" && i === 0
            ? {
                ...s,
                version_id: "human-0",
                prose: "🌒 Wait. Come back. The ferry bell rang.",
              }
            : s,
        ),
        saved_notes: last === "first" ? savedNotes : [],
        applied_preferences: last === "second" ? usedPreferences : [],
        rewrite_result:
          last === "second"
            ? {
                plan: previewedScope,
                prose_unchanged: ["scene-0"],
                writer_scenes: ["scene-0", "scene-1", "scene-2"],
                model_calls: 12,
                input_tokens: 850,
                output_tokens: 750,
                cost_usd: "0.14",
                source_model_calls: 15,
                source_cost_usd: null,
              }
            : null,
      };
    } else {
      const reads = {
        health: {
          state: "ok",
          service: "open-hollywood-api",
          api_version: "0.1.0",
        },
        projects: { projects: [project] },
        workspace: {
          project,
          workflow_runs: firstDraftReady
            ? [
                ...(branch
                  ? [
                      {
                        id: "new-review",
                        workflow_name: "story_blueprint",
                        current_node: "approval",
                        branch_source_draft_id: "edited",
                        status: branchFinished ? "succeeded" : "paused",
                        active_interrupt_id: branchFinished
                          ? null
                          : "branch-token",
                        review_blueprint_version_id: version.id,
                        review_warnings: [
                          {
                            kind: "possible_conflict",
                            scene: "Scene 3 · Crossing",
                            reason:
                              "The new outcome and earlier ending may disagree.",
                            direction: {
                              label: "Outcome",
                              text: "At dawn, Mara departs with the letter.",
                              highlights: [[9, 21]],
                            },
                            related: [
                              ...Array.from({ length: 8 }, (_, i) => ({
                                label: `Linked beat ${i + 1}`,
                                text: "Check how this moment leads into the final crossing and what the courier decides to do with the letter.",
                              })),
                              {
                                label: "Proposed ending",
                                text: "Mara stays behind with the letter.",
                                highlights: [[0, 17]],
                              },
                            ],
                          },
                        ],
                        parent_workflow_run_id: "planning",
                        retryable_nodes: [],
                        usage: {},
                        budget: {},
                      },
                    ]
                  : []),
                ...runs(),
              ]
            : [
                {
                  ...runs()[0],
                  status: "running",
                  accepted_scene_version_ids: [],
                },
              ],
          conversations: [],
          request_summary:
            "A courier on the last ferry of the night recognizes the final passenger and must choose whether to return a letter before the boat reaches the opposite shore.",
          artifacts: branchFinished ? [artifact, bible] : [artifact],
          current_draft_run_id: firstDraftReady ? current : null,
        },
        events: { events: [] },
        exports: {
          available_formats: firstDraftReady ? ["markdown", "pdf", "docx"] : [],
          source_versions: [],
          unavailable_reason: null,
        },
        [version.id]: {
          artifact,
          selected_version: version,
          content: { logline: "A letter goes missing on the last crossing." },
          evaluations: [],
        },
        ...Object.fromEntries(
          bibles.map((v) => [
            v.id,
            {
              artifact: bible,
              selected_version: v,
              content: {},
              evaluations: [],
            },
          ]),
        ),
        "model-profiles": { profiles: [] },
      };
      assert.ok(Object.hasOwn(reads, last), url);
      json = reads[last];
    }
    return route.fulfill({ json });
  });
  await page.goto(server.resolvedUrls.local[0]);
  const readButton = page.getByRole("button", { name: "Read full draft" });
  const textColor = (element) => getComputedStyle(element).color;
  await readButton.waitFor();
  assert.ok(await readButton.isDisabled());
  const disabledColor = await readButton.evaluate(textColor);
  assert.equal(
    disabledColor,
    await page.getByText("Markdown", { exact: true }).evaluate(textColor),
  );
  firstDraftReady = true;
  await readButton.click();
  const readyColor = await readButton.evaluate(textColor);
  assert.equal(
    readyColor,
    await page.getByRole("link", { name: "Markdown" }).evaluate(textColor),
  );
  assert.notEqual(readyColor, disabledColor);
  const reader = page.getByRole("complementary", { name: "Full story draft" });
  async function highlightWait(index) {
    await reader
      .locator("[data-scene-version]")
      .first()
      .evaluate((prose, occurrence) => {
        const start =
          occurrence === 1
            ? prose.textContent.indexOf("Wait.")
            : prose.textContent.lastIndexOf("Wait.");
        const selection = window.getSelection();
        const range = document.createRange();
        range.setStart(prose.firstChild, start);
        range.setEnd(prose.firstChild, start + 5);
        selection.removeAllRanges();
        selection.addRange(range);
      }, index);
  }
  await reader
    .getByText("Mara pocketed the letter.", { exact: true })
    .waitFor();
  const firstScene = reader.locator("[data-scene-version]").first();
  await firstScene.scrollIntoViewIfNeeded();
  const box = await firstScene.evaluate((prose) => {
    const start = prose.textContent.lastIndexOf("Wait.");
    const range = document.createRange();
    range.setStart(prose.firstChild, start);
    range.setEnd(prose.firstChild, start + 5);
    const rect = range.getBoundingClientRect();
    return {
      left: rect.left,
      right: rect.right,
      y: rect.top + rect.height / 2,
    };
  });
  await page.mouse.move(box.left + 0.5, box.y);
  await page.mouse.down();
  await page.mouse.move(box.right - 0.5, box.y, { steps: 8 });
  await page.mouse.up();
  await reader.getByRole("button", { name: "Keep my wording" }).click();
  const dialog = page.getByRole("dialog");
  assert.equal(
    await dialog.getByLabel("Your exact wording").inputValue(),
    "Wait.",
  );
  await dialog.getByLabel("Your exact wording").fill("Discard this.");
  await dialog.getByRole("button", { name: "Cancel" }).click();
  assert.equal(edit, undefined);
  await highlightWait(2);
  await reader.getByRole("button", { name: "Add a revision note" }).click();
  await dialog
    .getByLabel("Revision note", { exact: true })
    .fill("Make the second reply quieter.");
  await dialog.getByRole("button", { name: "Save note" }).click();
  await dialog.waitFor({ state: "hidden" });
  await highlightWait(1);
  await reader.getByRole("button", { name: "Use this as an example" }).click();
  await dialog
    .getByLabel("Example wording for the writer")
    .fill("Only the bell answered.");
  await dialog.getByRole("button", { name: "Save example" }).click();
  await dialog.waitFor({ state: "hidden" });
  await page.reload();
  await readButton.click();
  const preferencesTab = reader.getByRole("button", {
    name: "Creative preferences",
    exact: true,
  });
  await preferencesTab.click();
  await reader.getByRole("button", { name: "Remember a preference" }).click();
  await reader.getByLabel("Start from a note").selectOption("0");
  await reader
    .getByLabel("Preference", { exact: true })
    .fill("Leave room for silence.");
  await reader.getByLabel("Apply in").selectOption("");
  await reader.getByLabel("Exception for one scene").selectOption("scene-1");
  await reader
    .getByLabel("Use instead in this scene")
    .fill("Let the courier interrupt.");
  await reader.getByLabel("Example (optional)").selectOption("avoid");
  await reader.getByLabel("Example wording").fill("She felt very worried.");
  await reader
    .getByLabel("Why this example matters")
    .fill("The gesture already shows it.");
  await reader.getByRole("button", { name: "Save preference" }).click();
  await reader.getByText("Saved for future drafts.").waitFor();
  await reader.getByText("Original passage and note", { exact: true }).click();
  await reader
    .getByText(/Note from scene 1 · Make the second reply quieter/)
    .waitFor();
  await reader.getByRole("button", { name: "Request a rewrite" }).click();
  await reader.getByText(/Saved preferences for this rewrite/).click();
  await reader
    .getByText("Let the courier interrupt.", { exact: false })
    .waitFor();
  const preferencesOnly = reader.getByLabel(
    "Use saved preferences without adding a rewrite note",
  );
  await preferencesOnly.check();
  assert.ok(
    await reader
      .getByRole("button", { name: "Preview rewrite scope" })
      .isEnabled(),
  );
  await preferencesOnly.uncheck();
  await reader
    .getByRole("group", { name: "Saved passage notes and examples" })
    .waitFor();
  assert.equal(
    await reader.getByRole("checkbox", { checked: true }).count(),
    1,
  );
  // Remembering a passage note doesn't silently resend it as a one-time instruction.
  await reader
    .getByRole("group", { name: "Saved passage notes and examples" })
    .getByRole("checkbox")
    .first()
    .check();
  await reader.getByRole("button", { name: "Add another note" }).click();
  await reader.getByLabel("Scope for note 1").selectOption("2");
  await reader
    .getByLabel("Producer note 1")
    .fill("Let Mara give up the letter.");
  await reader
    .getByLabel("What should the writer keep?", { exact: false })
    .fill("Keep the ferry bell.");
  await reader.getByRole("button", { name: "Read", exact: true }).click();
  await reader
    .getByText("Mara pocketed the letter.", { exact: true })
    .waitFor();
  await reader.getByRole("button", { name: "Request a rewrite" }).click();
  assert.equal(
    await reader.getByLabel("Producer note 1").inputValue(),
    "Let Mara give up the letter.",
  );
  const previewButton = reader.getByRole("button", {
    name: "Preview rewrite scope",
  });
  await previewButton.click();
  await reader.getByText("The Fare · Rewrite").waitFor();
  assert.equal(direction, undefined);
  await reader.getByText("Also rewrite specific scenes").click();
  await reader.getByLabel("3. The Landing").check();
  await previewButton.click();
  await reader.getByRole("button", { name: "Start rewrite" }).click();
  await reader.getByText("The rewrite is in production.").waitFor();
  assert.ok(await readButton.isEnabled());
  finished = true;
  await reader
    .getByText("Mara slid the letter into the river.", { exact: true })
    .waitFor();
  await preferencesTab.click();
  await reader.getByRole("button", { name: "Retire", exact: true }).click();
  await reader.getByText("Retired for future drafts.").waitFor();
  await reader.getByText("Retired preferences", { exact: true }).click();
  await reader.getByRole("button", { name: "Restore", exact: true }).waitFor();
  await reader.getByRole("button", { name: "Read", exact: true }).click();
  await reader.getByText("Rewrite scope and actual usage").click();
  await reader.getByText("12 model calls").waitFor();
  await reader
    .getByText(
      "Source attempt · 15 calls · cost unavailable for one or more calls.",
    )
    .waitFor();
  await reader.getByText(/Prose unchanged · Writer produced a draft/).waitFor();
  await reader.getByText(/Creative preferences used for this draft/).click();
  await reader.getByText(/v1 · This story/).waitFor();
  await reader.getByRole("button", { name: "Compare drafts" }).click();
  await reader
    .getByText("1 of 3 scenes changed. Typography only in 1.")
    .waitFor();
  const cosmetic = reader.locator("details.draft-change").nth(2);
  assert.equal(await cosmetic.getAttribute("open"), null);
  await cosmetic.locator(":scope > summary").click();
  await cosmetic.getByText("Typography only", { exact: true }).click();
  await cosmetic.getByText('"Home," she said.', { exact: true }).waitFor();
  await cosmetic.getByText("“Home,” she said.", { exact: true }).waitFor();
  await reader.getByText("Removed", { exact: true }).waitFor();
  await reader.getByText("Added", { exact: true }).waitFor();
  assert.equal(
    await reader
      .getByText("Outside selected passages", { exact: true })
      .count(),
    2,
  );
  await reader.getByRole("button", { name: "Keep as current draft" }).click();
  await reader
    .getByRole("option", { name: "Draft 2 · Current" })
    .waitFor({ state: "attached" });
  await reader.getByLabel("Manuscript draft").selectOption("first");
  await reader
    .getByText("Mara pocketed the letter.", { exact: true })
    .waitFor();
  assert.match(
    await page.getByRole("link", { name: "Markdown" }).getAttribute("href"),
    /workflow_run_id=first/,
  );
  await page.reload();
  await page.getByRole("button", { name: "Read full draft" }).click();
  assert.equal(
    await reader.getByLabel("Manuscript draft").inputValue(),
    "second",
  );
  await page.setViewportSize({ width: 390, height: 800 });
  assert.ok(
    await reader.getByRole("button", { name: "Request a rewrite" }).isVisible(),
  );
  await highlightWait(2);
  await reader.getByRole("button", { name: "Keep my wording" }).click();
  await dialog.getByLabel("Your exact wording").fill("Come back.");
  await dialog.getByLabel("Changes a story fact").check();
  await dialog.getByRole("button", { name: "Save edited draft" }).click();
  await reader
    .getByText("🌒 Wait. Come back. The ferry bell rang.", { exact: true })
    .waitFor();
  assert.equal(
    await reader.getByRole("button", { name: "Keep as current draft" }).count(),
    0,
  );
  await reader.getByText(/Request a rewrite to check continuity/).waitFor();
  await page.setViewportSize({ width: 1440, height: 900 });
  await reader.getByRole("button", { name: "Revisit blueprint" }).click();
  await reader
    .getByLabel("What should this direction keep? (optional)")
    .fill("Keep the ferry bell.");
  await reader.getByRole("button", { name: "Open working blueprint" }).click();
  const review = page.getByRole("region", { name: "Revisited blueprint" });
  await review.getByText(/Approval starts a separate production/).waitFor();
  await review.getByText("Review production scope").click();
  await review.getByText("The Fare · Rewrite").waitFor();
  await review.getByLabel("What kind of change is this?").selectOption("story");
  await review.getByText("The Fare · Check continuity").waitFor();
  await review.getByRole("button", { name: "Save production scope" }).click();
  await review
    .getByRole("button", { name: "Save production scope" })
    .waitFor({ state: "hidden" });
  assert.equal(branchOptions.impact, "story");
  await review.getByText("Review production scope").click();
  await page
    .getByRole("complementary", { name: "Artifact inspector" })
    .getByText("In review", { exact: true })
    .waitFor();
  await page.getByRole("button", { name: "Approve blueprint" }).waitFor();
  const revise = page.getByRole("button", { name: "Revise", exact: true });
  const approve = page.getByRole("button", { name: "Approve blueprint" });
  async function inReach(control) {
    // A drawer can still cover the content while its closing transition finishes.
    const problem = await control.evaluate(async (el) => {
      await Promise.all(
        document
          .getAnimations()
          .filter((a) => a instanceof CSSTransition)
          .map((a) => a.finished.catch(() => {})),
      );
      const r = el.getBoundingClientRect();
      const hit = document.elementFromPoint(
        r.x + r.width / 2,
        r.y + r.height / 2,
      );
      return r.top >= 0 && r.bottom <= innerHeight + 1 && el.contains(hit)
        ? null
        : {
            rect: r.toJSON(),
            hit: hit?.className,
            viewport: [innerWidth, innerHeight],
          };
    });
    assert.equal(
      problem,
      null,
      `${await control.textContent()} clipped or covered: ${JSON.stringify(problem)}`,
    );
  }
  await page.setViewportSize({ width: 1366, height: 640 });
  await inReach(revise);
  await page.getByText(/Possible blueprint conflicts/).click();
  const marks = page.locator(".blueprint-warnings mark");
  assert.deepEqual(await marks.allTextContents(), [
    "Mara departs",
    "Mara stays behind",
  ]);
  assert.equal(
    await marks.first().evaluate((el) => getComputedStyle(el).color),
    "rgb(233, 165, 165)",
  );
  await inReach(approve);
  const lastDetail = page.getByText("Mara stays behind with the letter.", {
    exact: true,
  });
  const footerBeforeScroll = await approve.boundingBox();
  await lastDetail.scrollIntoViewIfNeeded();
  await inReach(lastDetail);
  await inReach(revise);
  assert.equal((await approve.boundingBox()).y, footerBeforeScroll.y);
  const expand = page.getByRole("button", { name: "Expand checkpoint" });
  const note = page.getByRole("textbox", { name: "Revision instruction" });
  await note.fill(revisionText);
  const checkpoint = page.getByRole("region", {
    name: /Review Story Blueprint/,
  });
  for (const [width, height] of [
    [1480, 766],
    [1280, 576],
    [390, 640],
    [820, 375],
  ]) {
    await page.setViewportSize({ width, height });
    const closeInspector = page
      .locator(".artifact-inspector--open")
      .getByRole("button", { name: "Close artifact inspector" });
    if (await closeInspector.isVisible()) await closeInspector.click();
    await inReach(revise);
    await inReach(approve);
    const before = await checkpoint.boundingBox();
    await expand.focus();
    await expand.press("Enter");
    assert.ok((await checkpoint.boundingBox()).height > before.height);
    await lastDetail.scrollIntoViewIfNeeded();
    await inReach(lastDetail);
    await inReach(revise);
    await note.scrollIntoViewIfNeeded();
    assert.equal(await note.inputValue(), revisionText);
    await page.getByRole("button", { name: "Restore checkpoint size" }).click();
    assert.equal(await note.inputValue(), revisionText);
  }
  await revise.click();
  await page.waitForFunction(
    () => document.querySelector(".decision-composer textarea")?.value === "",
  );
  assert.equal(submittedRevision, revisionText);
  await page.setViewportSize({ width: 1440, height: 900 });
  await lastDetail.waitFor();
  assert.ok(
    await page.getByRole("button", { name: "Approve blueprint" }).isEnabled(),
  );
  await review.getByRole("button", { name: "Read source draft" }).click();
  assert.equal(
    await reader.getByLabel("Manuscript draft").inputValue(),
    "edited",
  );
  await reader.getByRole("button", { name: "Revisit blueprint" }).click();
  await reader
    .getByRole("button", { name: "Resume working blueprint" })
    .click();
  await review.waitFor();
  await page.getByRole("button", { name: "Approve blueprint" }).click();
  await review.getByRole("button", { name: "Read new direction" }).click();
  assert.equal(
    await reader.getByLabel("Manuscript draft").inputValue(),
    "alternative",
  );
  await reader.getByRole("button", { name: "Compare drafts" }).click();
  assert.equal(
    await reader.getByLabel("Comparison draft").inputValue(),
    "edited",
  );
  assert.match(
    await page.getByRole("link", { name: "Markdown" }).getAttribute("href"),
    /workflow_run_id=alternative/,
  );
  assert.equal(current, "second");
  const bibleButton = page.getByRole("button", {
    name: /Canonical Story Bible/,
  });
  await bibleButton.click();
  assert.equal(
    await page.getByLabel("Artifact version").inputValue(),
    "branch-bible",
  );
  await page.getByLabel("Workflow attempt").selectOption("first");
  await bibleButton.click();
  assert.equal(
    await page.getByLabel("Artifact version").inputValue(),
    "source-bible",
  );
  assert.deepEqual(errors, []);
  console.log(
    "Draft reading, passage edits, rewrite delivery, comparison, export and reopening and resuming a working blueprint passed.",
  );
} finally {
  await browser.close();
  await server.close();
}

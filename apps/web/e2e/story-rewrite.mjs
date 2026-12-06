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
  let edit;
  const runs = () =>
    [
      ...(edit ? ["edited"] : []),
      ...(direction ? ["second"] : []),
      "first",
    ].map((id) => ({
      id,
      workflow_name: "scene_production",
      current_node: "accept",
      status: id === "second" && !finished ? "running" : "succeeded",
      approved_blueprint_version_id: version.id,
      parent_workflow_run_id: id === "second" ? "first" : "planning",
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
    if (url.includes("/passage-notes/")) {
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
      assert.deepEqual(direction, {
        notes: [
          ...savedNotes.map((s) => s.note),
          { scene_number: 2, text: "Let Mara give up the letter." },
        ],
        preserve: "Keep the ferry bell.",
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
        ].map((id) => ({
          run_id: id,
          blueprint_version_id: version.id,
          source_run_id:
            id === "edited" ? "second" : id === "second" ? "first" : null,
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
        changed: i === 1,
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
            : [{ kind: "kept", paragraphs: [s.prose] }],
      }));
    } else if (url.includes("/drafts/")) {
      json = {
        run_id: last,
        blueprint_version_id: version.id,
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
            ? runs()
            : [
                {
                  ...runs()[0],
                  status: "running",
                  accepted_scene_version_ids: [],
                },
              ],
          conversations: [],
          artifacts: [artifact],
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
  await reader.getByRole("button", { name: "Request a rewrite" }).click();
  await reader
    .getByRole("group", { name: "Saved passage notes and examples" })
    .waitFor();
  assert.equal(
    await reader.getByRole("checkbox", { checked: true }).count(),
    2,
  );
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
  await reader.getByRole("button", { name: "Start rewrite" }).click();
  await reader.getByText("The rewrite is in production.").waitFor();
  assert.ok(await readButton.isEnabled());
  finished = true;
  await reader
    .getByText("Mara slid the letter into the river.", { exact: true })
    .waitFor();
  await reader.getByRole("button", { name: "Compare drafts" }).click();
  await reader.getByText("1 of 3 scenes changed.").waitFor();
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
  assert.deepEqual(errors, []);
  console.log(
    "Draft reading, passage selection, cancellation, saved notes and examples, exact edits, rewrite delivery, comparison and export passed.",
  );
} finally {
  await browser.close();
  await server.close();
}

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
          : `The ferry bell rang ${i + 1} times.`,
    }));
  }
  let firstDraftReady = false,
    current = "first",
    direction,
    finished = false;
  const runs = () =>
    [...(direction ? ["second"] : []), "first"].map((id) => ({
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
    if (url.includes("/rewrites/")) {
      assert.equal(route.request().method(), "PUT");
      direction = route.request().postDataJSON();
      assert.deepEqual(direction, {
        notes: [{ scene_number: 2, text: "Let Mara give up the letter." }],
        preserve: "Keep the ferry bell.",
      });
      json = "second";
    } else if (last === "selection") {
      current = "second";
      json = current;
    } else if (last === "drafts") {
      json = {
        current_run_id: current,
        drafts: ["first", ...(finished ? ["second"] : [])].map((id) => ({
          run_id: id,
          blueprint_version_id: version.id,
          source_run_id: id === "second" ? "first" : null,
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
                { kind: "removed", paragraphs: [scenes(false)[i].prose] },
                { kind: "added", paragraphs: [s.prose] },
              ]
            : [{ kind: "kept", paragraphs: [s.prose] }],
      }));
    } else if (url.includes("/drafts/")) {
      json = {
        run_id: last,
        blueprint_version_id: version.id,
        scenes: scenes(last === "second"),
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
  await reader
    .getByText("Mara pocketed the letter.", { exact: true })
    .waitFor();
  await reader.getByRole("button", { name: "Request a rewrite" }).click();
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
  assert.deepEqual(errors, []);
  console.log(
    "Full-story reading, notes, candidate delivery, comparison, selection and original draft export passed.",
  );
} finally {
  await browser.close();
  await server.close();
}

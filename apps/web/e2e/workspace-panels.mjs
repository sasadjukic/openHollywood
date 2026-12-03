import assert from "node:assert/strict";
import { chromium } from "playwright-core";
import { preview } from "vite";

// Run from apps/web after the production build.
const server = await preview({
  configFile: false,
  preview: { host: "127.0.0.1", port: 0 },
});
const browser = await chromium.launch({ channel: "chrome", headless: true });
try {
  const page = await browser.newPage({
    viewport: { width: 1500, height: 900 },
  });
  const errors = [];
  page.on("pageerror", (error) => errors.push(error.message));
  const project = {
    id: "story",
    name: "The Last Ferry",
    story_format: "short_prose",
    artifact_count: 1,
  };
  const version = {
    id: "version-1",
    version_number: 1,
    created_at: "2026-12-03T10:00:00Z",
  };
  const blueprint = {
    id: "blueprint",
    artifact_key: "story-blueprint",
    artifact_type: "story_blueprint",
    active_version_id: version.id,
    title: "Story Blueprint",
    status: "draft",
    versions: [version],
  };
  const logline = "The ferryman recognizes his final passenger.";
  const summary =
    "A ferryman on the last crossing of the night recognizes a passenger and must decide whether to turn back before they reach the opposite shore.";
  const finishedRun = {
    status: "succeeded",
    budget: {},
    usage: {},
    retryable_nodes: [],
  };
  const responses = {
    health: {
      service: "open-hollywood-api",
      state: "ok",
      api_version: "0.1.0",
    },
    projects: { projects: [project] },
    workspace: {
      project,
      artifacts: [blueprint],
      conversations: [],
      request_summary: summary,
      workflow_runs: [
        {
          ...finishedRun,
          id: "production",
          workflow_name: "scene_production",
          current_node: "accept",
        },
        {
          ...finishedRun,
          id: "planning",
          workflow_name: "story_blueprint",
          current_node: "approval",
        },
      ],
    },
    events: { events: [] },
    exports: { available_formats: ["markdown", "docx", "pdf"] },
    [version.id]: {
      artifact: blueprint,
      selected_version: version,
      evaluations: [],
      content: { logline },
    },
    "model-profiles": { profiles: [] },
  };
  await page.route("**/api/v1/**", (route) => {
    const endpoint = new URL(route.request().url()).pathname.split("/").pop();
    assert.equal(route.request().method(), "GET");
    assert.ok(Object.hasOwn(responses, endpoint), endpoint);
    return route.fulfill({ json: responses[endpoint] });
  });
  await page.goto(server.resolvedUrls.local[0]);
  const library = page.getByRole("separator", { name: "Story library width" });
  const inspector = page.getByRole("separator", {
    name: "Artifact inspector width",
  });

  async function checkWidths(navigation, story, artifact) {
    await page.waitForFunction(
      (expected) => {
        const panels = [
          ".workspace-nav",
          ".story-workspace",
          ".artifact-inspector",
        ];
        return panels.every(
          (panel, index) =>
            document.querySelector(panel)?.getBoundingClientRect().width ===
            expected[index],
        );
      },
      [navigation, story, artifact],
    );
    const header = page.locator(".story-header");
    await header.getByRole("combobox", { name: "Workflow attempt" }).waitFor();
    await header.getByRole("link", { name: "Markdown" }).waitFor();
    const title = header.getByRole("heading", { name: project.name });
    const paragraph = header.getByText(summary, { exact: true });
    assert.ok(
      await title.evaluate((el) => el.clientWidth >= el.scrollWidth),
      `Story title clipped at a ${story}px panel width`,
    );
    const lines = await paragraph.evaluate((el) =>
      Math.round(
        el.getBoundingClientRect().height /
          parseFloat(getComputedStyle(el).lineHeight),
      ),
    );
    assert.ok(
      lines <= 5,
      `Story summary occupies ${lines} lines at a ${story}px panel width`,
    );
  }
  async function drag(divider, distance) {
    const { x, y, width, height } = await divider.boundingBox();
    const start = x + width / 2;
    await page.mouse.move(start, y + height / 2);
    await page.mouse.down();
    await page.mouse.move(start + distance, y + height / 2, { steps: 5 });
    await page.mouse.up();
  }

  await checkWidths(252, 812, 420);
  await page.getByText(logline, { exact: true }).waitFor();
  await drag(inspector, -120);
  await checkWidths(252, 692, 540);
  await drag(inspector, -60);
  await drag(library, 80);
  await checkWidths(332, 552, 600);
  await page.reload();
  await checkWidths(332, 552, 600);
  await inspector.press("ArrowRight");
  await checkWidths(332, 568, 584);
  await inspector.press("End");
  await checkWidths(332, 420, 732);
  await inspector.dblclick();
  await library.press("Home");
  await checkWidths(200, 864, 420);

  await page.setViewportSize({ width: 1000, height: 900 });
  await inspector.waitFor({ state: "hidden" });
  await library.press("ArrowRight");
  await checkWidths(216, 776, 430);
  await page.setViewportSize({ width: 390, height: 800 });
  await library.waitFor({ state: "hidden" });
  await checkWidths(286, 390, 390);
  await page.getByRole("button", { name: "Open story navigation" }).click();
  await page
    .getByRole("navigation")
    .getByRole("button", { name: /Story Blueprint/ })
    .click();
  await page.getByRole("button", { name: "Close artifact inspector" }).click();
  await page.setViewportSize({ width: 1500, height: 900 });
  await checkWidths(216, 848, 420);
  await library.press("Enter");
  await checkWidths(252, 812, 420);
  await page.setViewportSize({ width: 1800, height: 900 });
  await checkWidths(252, 1112, 420);
  const title = await page
    .getByRole("heading", { name: project.name })
    .boundingBox();
  const exports = await page
    .getByRole("region", { name: "Story exports" })
    .boundingBox();
  assert.ok(
    exports.x >= title.x + title.width,
    "Wide panels show the controls beside the story",
  );
  assert.deepEqual(errors, []);
  console.log(
    "Workspace panel dragging, keyboard resizing, reset, persistence and responsive layouts passed.",
  );
} finally {
  await browser.close();
  await server.close();
}

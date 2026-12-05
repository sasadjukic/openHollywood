import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import type {
  BlueprintPlanningEdit,
  ProjectWorkspace,
} from "@open-hollywood/contracts";
import { client } from "@open-hollywood/contracts/client";
import { render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";

import { App } from "./App";

const projectId = "11111111-1111-1111-1111-111111111111";
const runId = "22222222-2222-2222-2222-222222222222";
const productionRunId = "99999999-9999-4999-8999-999999999999";
const previousRunId = "22222222-2222-4222-8222-111111111111";
const artifactId = "33333333-3333-3333-3333-333333333333";
const versionId = "44444444-4444-4444-4444-444444444444";
const firstVersionId = "55555555-5555-5555-5555-555555555555";
const now = "2026-07-23T10:00:00Z";
const localProfileId = "00000000-0000-4000-8000-000000000131";

function renderApp() {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false, retryDelay: 0 } },
  });

  return render(
    <QueryClientProvider client={queryClient}>
      <App />
    </QueryClientProvider>,
  );
}

function configureWorkspaceApi(options?: {
  controlError?: string;
  workspace?: ReturnType<typeof workspaceResponse>;
  workspaceAfterApproval?: ReturnType<typeof workspaceResponse>;
  exportsAfterApprovalOnly?: boolean;
}) {
  let projectDeleted = false;
  let blueprintApproved = false;
  const configuredWorkspace = options?.workspace ?? workspaceResponse();
  const fetchMock = vi.fn((input: RequestInfo | URL, init?: RequestInit) => {
    const request = input instanceof Request ? input : null;
    const url = request?.url ?? requestUrl(input);
    const method = request?.method ?? init?.method ?? "GET";

    if (url.endsWith("/api/v1/health")) {
      return Promise.resolve(
        jsonResponse({
          api_version: "0.1.0",
          service: "open-hollywood-api",
          state: "ok",
        }),
      );
    }
    if (url.endsWith("/api/v1/projects")) {
      return Promise.resolve(
        jsonResponse({
          projects: projectDeleted
            ? []
            : [
                {
                  artifact_count: 1,
                  conversation_count: 1,
                  description: "A supernatural horror story.",
                  id: projectId,
                  latest_workflow_run_id: runId,
                  latest_workflow_name: "story_blueprint",
                  latest_workflow_node: "approval",
                  latest_workflow_status: "paused",
                  name: "The Untouched Stroller",
                  status: "active",
                  story_format: "short_prose",
                  updated_at: now,
                },
              ],
        }),
      );
    }
    if (url.endsWith(`/api/v1/projects/${projectId}`) && method === "DELETE") {
      projectDeleted = true;
      return Promise.resolve(new Response(null, { status: 204 }));
    }
    if (url.endsWith("/api/v1/model-profiles") && method === "GET") {
      return Promise.resolve(jsonResponse(modelProfilesResponse()));
    }
    if (url.endsWith("/api/v1/models/catalog")) {
      return Promise.resolve(jsonResponse(modelCatalogResponse()));
    }
    if (
      url.endsWith(`/api/v1/model-profiles/${localProfileId}`) &&
      method === "PUT"
    ) {
      return Promise.resolve(
        jsonResponse({
          ...modelProfilesResponse().profiles[0],
          is_complete: true,
          local_model: localModel(),
        }),
      );
    }
    if (
      url.endsWith(`/api/v1/model-profiles/${localProfileId}/activate`) &&
      method === "POST"
    ) {
      return Promise.resolve(
        jsonResponse({
          ...modelProfilesResponse().profiles[0],
          is_complete: true,
          is_default: true,
          local_model: localModel(),
        }),
      );
    }
    if (url.includes(`/api/v1/projects/${projectId}/workspace`)) {
      return Promise.resolve(
        jsonResponse(
          blueprintApproved && options?.workspaceAfterApproval
            ? options.workspaceAfterApproval
            : configuredWorkspace,
        ),
      );
    }
    if (
      new URL(url).pathname.endsWith(`/api/v1/projects/${projectId}/exports`)
    ) {
      return Promise.resolve(
        jsonResponse({
          available_formats:
            options?.exportsAfterApprovalOnly && !blueprintApproved
              ? []
              : ["markdown", "pdf", "docx"],
          project_id: projectId,
          source_versions: [
            {
              artifact_key: "scene_1",
              artifact_version_id: versionId,
              scene_number: 1,
            },
          ],
          unavailable_reason: null,
        }),
      );
    }
    if (url.includes("/api/v1/workflow-runs/") && url.includes("/events")) {
      return Promise.resolve(
        jsonResponse({
          events: [
            {
              event_type: "workflow.awaiting_approval",
              id: 1,
              occurred_at: now,
              payload: {
                checkpoint: "story_blueprint",
                interrupt_id: "interrupt-1",
                output_artifacts: [
                  {
                    artifact_key: "story-blueprint",
                    artifact_kind: "story_blueprint",
                    artifact_version_id: versionId,
                    schema_version: "1",
                  },
                ],
              },
              schema_version: "1",
              source: "approval",
              workflow_run_id: runId,
            },
          ],
          has_more: false,
          next_after: 1,
        }),
      );
    }
    if (url.includes(`/api/v1/artifact-versions/${versionId}`)) {
      return Promise.resolve(jsonResponse(artifactDetailResponse()));
    }
    if (
      url.includes(`/api/v1/workflow-runs/${runId}/decisions`) &&
      method === "POST"
    ) {
      blueprintApproved = true;
      return Promise.resolve(
        jsonResponse({
          artifacts: [],
          awaiting_approval: false,
          checkpoint_id: "checkpoint-approved",
          interrupt_id: null,
          workflow_run_id: runId,
        }),
      );
    }
    if (
      url.includes("/api/v1/workflow-runs/") &&
      url.endsWith("/controls") &&
      method === "POST"
    ) {
      if (options?.controlError) {
        return Promise.resolve(
          jsonResponse({ detail: options.controlError }, 503),
        );
      }
      return Promise.resolve(
        jsonResponse({
          action: "stop",
          budget: runBudget(),
          checkpoint_id: "checkpoint-approved",
          command_id: "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa",
          command_status: "applied",
          error_message: null,
          pause_reason: null,
          resulting_workflow_run_id: null,
          target_node: null,
          usage: runUsage(),
          workflow_run_id: runId,
          workflow_status: "cancelled",
        }),
      );
    }
    return Promise.resolve(new Response("Not found", { status: 404 }));
  });

  client.setConfig({ baseUrl: "http://api.test", fetch: fetchMock });
  return fetchMock;
}

describe("App", () => {
  it.each([false, true])(
    "creates a story (with file: %s)",
    async (withFile) => {
      const user = userEvent.setup();
      const reference =
        "# Story Bible\n" + "The light remembers.\n".repeat(650);
      let storyCreated = false;
      const fetchMock = vi.fn(
        (input: RequestInfo | URL, init?: RequestInit) => {
          const request = input instanceof Request ? input : null;
          const url = request?.url ?? requestUrl(input);
          const method = request?.method ?? init?.method ?? "GET";

          if (url.endsWith("/api/v1/health")) {
            return Promise.resolve(
              jsonResponse({
                api_version: "0.1.0",
                service: "open-hollywood-api",
                state: "ok",
              }),
            );
          }
          if (url.endsWith("/api/v1/projects") && method === "POST") {
            storyCreated = true;
            return Promise.resolve(
              jsonResponse(
                {
                  project_id: projectId,
                  status: "pending",
                  workflow_run_id: runId,
                },
                201,
              ),
            );
          }
          if (url.endsWith("/api/v1/projects")) {
            return Promise.resolve(
              jsonResponse({
                projects: storyCreated ? [workspaceResponse().project] : [],
              }),
            );
          }
          if (url.includes(`/api/v1/projects/${projectId}/workspace`)) {
            const workspace = workspaceResponse();
            const firstMessage = workspace.conversations[0]?.messages[0];
            if (withFile && firstMessage) {
              firstMessage.attachment_name = "Story Bible.md";
            }
            return Promise.resolve(jsonResponse(workspace));
          }
          if (url.endsWith(`/api/v1/projects/${projectId}/exports`)) {
            return Promise.resolve(
              jsonResponse({
                available_formats: [],
                project_id: projectId,
                source_versions: [],
                unavailable_reason: "The story is not complete yet.",
              }),
            );
          }
          if (url.includes(`/api/v1/workflow-runs/${runId}/events`)) {
            return Promise.resolve(
              jsonResponse({ events: [], has_more: false, next_after: 0 }),
            );
          }
          if (url.includes(`/api/v1/artifact-versions/${versionId}`)) {
            return Promise.resolve(jsonResponse(artifactDetailResponse()));
          }
          return Promise.resolve(new Response("Not found", { status: 404 }));
        },
      );
      client.setConfig({ baseUrl: "http://api.test", fetch: fetchMock });

      renderApp();

      expect(
        await screen.findByRole("heading", {
          name: "What should the studio create?",
        }),
      ).toBeInTheDocument();
      expect(
        screen.getByRole("navigation", {
          name: "Story projects and artifacts",
        }),
      ).toBeInTheDocument();
      expect(
        screen.getByRole("button", { name: "Model setup" }),
      ).toBeInTheDocument();

      await user.type(
        screen.getByRole("textbox", { name: "Working title" }),
        "The Untouched Stroller",
      );
      if (withFile) {
        const input = screen.getByLabelText("Story reference file");
        const submit = screen.getByRole("button", {
          name: "Create Story Blueprint",
        });
        const file = new File([reference], "Story Bible.md");
        await user.upload(
          input,
          new File(["x".repeat(24 * 1024 + 1)], "Long.txt"),
        );
        expect(await screen.findByRole("alert")).toHaveTextContent("24 KiB");
        expect(submit).toBeDisabled();
        await user.upload(input, file);
        await user.click(
          await screen.findByRole("button", { name: "Remove Story Bible.md" }),
        );
        expect(submit).toBeDisabled();
        await user.upload(input, file);
        expect(await screen.findByText("Story Bible.md")).toBeInTheDocument();
        expect(submit).toBeEnabled();
        expect(
          screen.getByRole("textbox", { name: "Story premise" }),
        ).toHaveValue("");
      }
      await user.type(
        screen.getByRole("textbox", { name: "Story premise" }),
        "A pristine stroller waits outside an abandoned building.",
      );
      await user.click(
        screen.getByRole("button", { name: "Create Story Blueprint" }),
      );

      expect(
        await screen.findByRole("heading", { name: "The Untouched Stroller" }),
      ).toBeInTheDocument();
      const createRequest = fetchMock.mock.calls.find(([input, init]) => {
        const request = input instanceof Request ? input : null;
        return (
          requestUrl(input).endsWith("/api/v1/projects") &&
          (request?.method ?? init?.method) === "POST"
        );
      })?.[0];
      expect(createRequest).toBeInstanceOf(Request);
      await expect(
        (createRequest as Request).clone().json(),
      ).resolves.toMatchObject({
        premise: "A pristine stroller waits outside an abandoned building.",
        title: "The Untouched Stroller",
        ...(withFile
          ? { attachment: { filename: "Story Bible.md", content: reference } }
          : {}),
      });
      if (withFile) {
        const timeline = screen.getByRole("list", {
          name: "Conversation and workflow activity",
        });
        expect(
          within(timeline).getByText("Story Bible.md").nextElementSibling,
        ).toHaveTextContent(
          "A pristine stroller waits outside an abandoned building.",
        );
      }
    },
  );

  it("renders the persisted three-panel story workspace", async () => {
    configureWorkspaceApi();

    renderApp();

    expect(
      await screen.findByRole("heading", { name: "The Untouched Stroller" }),
    ).toBeInTheDocument();
    expect(
      screen.getByText("A woman investigates an abandoned stroller."),
    ).toBeInTheDocument();
    expect(
      screen.queryByText("**Genre:** Supernatural horror"),
    ).not.toBeInTheDocument();
    expect(
      screen.getByText(
        "A pristine stroller waits outside an abandoned building.",
      ),
    ).toBeInTheDocument();
    expect(
      await screen.findByText("Story Blueprint ready for review"),
    ).toBeInTheDocument();
    expect(
      await screen.findByRole("heading", {
        name: "A woman follows an immaculate stroller into a concrete ruin.",
      }),
    ).toBeInTheDocument();
    expect(screen.getByText("88.50/100")).toBeInTheDocument();
    expect(
      screen.getByRole("heading", {
        name: "The Story Blueprint needs your decision.",
      }),
    ).toBeInTheDocument();
    expect(
      screen.getByRole("region", { name: "Workflow run controls" }),
    ).toHaveTextContent("Calls 0 / 32");
    expect(screen.getByRole("button", { name: "Stop" })).toBeInTheDocument();
    expect(
      await screen.findByRole("link", { name: "Markdown" }),
    ).toHaveAttribute(
      "href",
      `http://api.test/api/v1/projects/${projectId}/exports/markdown`,
    );
    expect(screen.getByRole("link", { name: "PDF" })).toHaveAttribute(
      "download",
    );
    expect(screen.getByRole("link", { name: "DOCX" })).toBeInTheDocument();
    expect(
      screen.queryByRole("button", { name: "Resume" }),
    ).not.toBeInTheDocument();
  });

  it("confirms and deletes a stopped story from the library", async () => {
    const user = userEvent.setup();
    const fetchMock = configureWorkspaceApi();
    const confirm = vi.spyOn(window, "confirm").mockReturnValue(true);

    renderApp();

    await screen.findByRole("heading", { name: "The Untouched Stroller" });
    await user.click(
      screen.getByRole("button", {
        name: "Delete story The Untouched Stroller",
      }),
    );

    expect(confirm).toHaveBeenCalledWith(
      expect.stringContaining("permanently"),
    );
    expect(
      await screen.findByRole("heading", {
        name: "What should the studio create?",
      }),
    ).toBeInTheDocument();
    expect(
      fetchMock.mock.calls.some(([input, init]) => {
        const request = input instanceof Request ? input : null;
        return (
          requestUrl(input).endsWith(`/api/v1/projects/${projectId}`) &&
          (request?.method ?? init?.method) === "DELETE"
        );
      }),
    ).toBe(true);
  });

  it("requires guidance for revision and submits approval without it", async () => {
    const user = userEvent.setup();
    const fetchMock = configureWorkspaceApi();

    renderApp();

    const reviseButton = await screen.findByRole("button", { name: "Revise" });
    expect(reviseButton).toBeDisabled();

    await user.type(
      screen.getByPlaceholderText(/Describe a change/),
      "Make the ending less supernatural.",
    );
    expect(reviseButton).toBeEnabled();

    await user.click(screen.getByRole("button", { name: "Approve blueprint" }));

    await waitFor(() => {
      expect(
        fetchMock.mock.calls.find(([input]) =>
          requestUrl(input).includes(`/workflow-runs/${runId}/decisions`),
        ),
      ).toBeDefined();
    });
    const decisionRequest = fetchMock.mock.calls.find(([input]) =>
      requestUrl(input).includes(`/workflow-runs/${runId}/decisions`),
    );
    const request = decisionRequest?.[0];
    expect(request).toBeInstanceOf(Request);
    await expect((request as Request).clone().json()).resolves.toMatchObject({
      action: "approve",
      interrupt_id: "interrupt-1",
    });
  });

  it("continues a selected historical blueprint in a new review after a failed attempt", async () => {
    const user = userEvent.setup();
    const workspace = workspaceResponse();
    const parent = workspace.workflow_runs[0];
    if (!parent) throw new Error("Missing blueprint fixture.");
    parent.status = "failed";
    parent.active_interrupt_id = null;
    parent.pause_reason = null;
    const baseFetch = configureWorkspaceApi({ workspace });
    const requests: string[] = [];
    client.setConfig({
      fetch: async (input, init) => {
        const url = requestUrl(input);
        if (url.endsWith(`/artifact-versions/${firstVersionId}`)) {
          return jsonResponse({
            ...artifactDetailResponse(),
            selected_version: workspace.artifacts[0]?.versions[1],
            can_continue_blueprint: true,
          });
        }
        if (
          url.includes("/continuations/") &&
          input instanceof Request &&
          input.method === "PUT"
        ) {
          requests.push(url);
          workspace.workflow_runs.unshift({
            ...parent,
            id: previousRunId,
            parent_workflow_run_id: parent.id,
            active_interrupt_id: "fresh-review",
            review_blueprint_version_id: firstVersionId,
            status: "paused",
            current_node: "approval",
            pause_reason: "human_approval",
          });
          return jsonResponse(previousRunId);
        }
        return baseFetch(input, init);
      },
    });
    renderApp();
    const picker = await screen.findByRole("combobox", {
      name: "Artifact version",
    });
    expect(
      screen.queryByRole("button", { name: "Continue from this version" }),
    ).toBeNull();
    await user.selectOptions(picker, firstVersionId);
    await user.click(
      await screen.findByRole("button", { name: "Continue from this version" }),
    );
    expect(requests).toHaveLength(1);
    expect(requests[0]).toContain(
      `/projects/${projectId}/blueprint-versions/${firstVersionId}/continuations/`,
    );
    expect(await screen.findByRole("button", { name: "Revise" })).toBeVisible();
    expect(
      screen.getByRole("combobox", { name: "Workflow attempt" }),
    ).toHaveValue(previousRunId);
    expect(picker).toHaveValue(firstVersionId);
    expect(
      within(picker).getByRole("option", { name: "v1 · in review" }),
    ).toBeVisible();
    expect(
      screen.queryByRole("button", { name: "Continue from this version" }),
    ).toBeNull();
  });

  it("cancels or saves a logline and approves its exact saved version after reopening", async () => {
    const user = userEvent.setup();
    const workspace = workspaceResponse();
    const run = workspace.workflow_runs[0];
    const artifact = workspace.artifacts[0];
    const parent = artifact?.versions[0];
    if (!run || !artifact || !parent)
      throw new Error("Missing blueprint review fixture.");
    run.review_blueprint_version_id = parent.id;
    const original = artifactDetailResponse().content.logline;
    const replacement = "The empty stroller knows the way home.";
    const editId = "99999999-1111-4444-8888-999999999999";
    const baseFetch = configureWorkspaceApi({ workspace });
    const writes: unknown[] = [];
    client.setConfig({
      fetch: async (input, init) => {
        const url = requestUrl(input);
        if (url.endsWith("/blueprint/logline") && input instanceof Request) {
          writes.push(await input.clone().json());
          artifact.versions.unshift({
            ...parent,
            id: editId,
            parent_version_id: parent.id,
            version_number: 3,
          });
          artifact.active_version_id =
            run.review_blueprint_version_id =
            run.active_interrupt_id =
              editId;
          return jsonResponse(editId);
        }
        if (url.endsWith(`/artifact-versions/${editId}`)) {
          const detail = artifactDetailResponse();
          return jsonResponse({
            ...detail,
            artifact,
            selected_version: artifact.versions[0],
            previous_logline: original,
            content: { ...detail.content, logline: replacement },
            evaluations: [],
          });
        }
        return baseFetch(input, init);
      },
    });
    const mounted = renderApp();
    const start = () => screen.findByRole("button", { name: /^Edit logline:/ });
    await user.click(await start());
    expect(
      screen.getByRole("button", { name: "Approve blueprint" }),
    ).toBeDisabled();
    await user.clear(screen.getByRole("textbox", { name: "Edit logline" }));
    await user.click(screen.getByRole("button", { name: "Cancel" }));
    expect(writes).toEqual([]);
    await user.click(await start());
    const field = screen.getByRole("textbox", { name: "Edit logline" });
    expect(field).toHaveValue(original);
    await user.clear(field);
    await user.type(field, replacement);
    await user.click(screen.getByRole("button", { name: "Save" }));
    await screen.findByText("Your logline edit · Previous wording");
    expect(writes).toEqual([
      {
        interrupt_id: "interrupt-1",
        parent_version_id: parent.id,
        logline: replacement,
      },
    ]);
    mounted.unmount();
    renderApp();
    expect(await start()).toHaveTextContent(replacement);
    await user.click(screen.getByText("Your logline edit · Previous wording"));
    expect(screen.getByText(original)).toBeVisible();
    await user.selectOptions(screen.getByLabelText("Version"), parent.id);
    expect(
      screen.getByRole("button", { name: "Approve blueprint" }),
    ).toBeDisabled();
    await user.click(screen.getByRole("button", { name: "Review artifact" }));
    await user.click(screen.getByRole("button", { name: "Approve blueprint" }));
    await waitFor(() => {
      expect(
        baseFetch.mock.calls.some(([input]) =>
          requestUrl(input).endsWith("/decisions"),
        ),
      ).toBe(true);
    });
    const decision = baseFetch.mock.calls.find(([input]) =>
      requestUrl(input).endsWith("/decisions"),
    )?.[0];
    if (!(decision instanceof Request))
      throw new Error("Missing approval request.");
    expect(await decision.clone().json()).toMatchObject({
      action: "approve",
      interrupt_id: editId,
    });
  });

  it("shares dossier edits with the blueprint and edits embedded scenes from the library", async () => {
    const user = userEvent.setup();
    const workspace = workspaceResponse();
    const run = workspace.workflow_runs[0];
    const blueprint = workspace.artifacts[0];
    const parent = blueprint?.versions[0];
    if (!run || !blueprint || !parent)
      throw new Error("Missing blueprint fixture");
    run.review_blueprint_version_id = parent.id;
    const characterVersion = { ...parent, id: "character-v1" };
    const dossier = {
      ...blueprint,
      id: "dossier",
      artifact_key: "character_mara",
      artifact_type: "character",
      title: "Mara",
      active_version_id: characterVersion.id,
      versions: [characterVersion],
    };
    workspace.artifacts.push(dossier);
    const character = {
      id: "mara",
      name: "Mara",
      motivation: "Keep her promise.",
    };
    const scene = {
      id: "ferry",
      title: "Last crossing",
      scene_number: 1,
      outcome: "She leaves.",
    };
    const writes: BlueprintPlanningEdit[] = [];
    const baseFetch = configureWorkspaceApi({ workspace });
    client.setConfig({
      fetch: async (input, init) => {
        const url = requestUrl(input);
        if (url.endsWith("/blueprint/planning") && input instanceof Request) {
          const edit = (await input.clone().json()) as BlueprintPlanningEdit;
          writes.push(edit);
          if (edit.target.section === "characters") {
            character.motivation = String(edit.value);
            dossier.active_version_id = "character-v2";
            dossier.versions.unshift({
              ...characterVersion,
              id: dossier.active_version_id,
              version_number: 2,
            });
          } else scene.outcome = String(edit.value);
          const id = `review-${String(writes.length)}`;
          blueprint.versions.unshift({
            ...parent,
            id,
            parent_version_id: edit.parent_version_id,
            version_number: parent.version_number + writes.length,
          });
          blueprint.active_version_id =
            run.review_blueprint_version_id =
            run.active_interrupt_id =
              id;
          return jsonResponse(id);
        }
        if (url.includes("/artifact-versions/")) {
          const id = url.split("/").at(-1);
          const isDossier = id?.startsWith("character-");
          const artifact = isDossier ? dossier : blueprint;
          return jsonResponse({
            ...artifactDetailResponse(),
            artifact,
            selected_version: artifact.versions.find((v) => v.id === id),
            content: isDossier
              ? {
                  ...character,
                  motivation:
                    id === characterVersion.id
                      ? "Keep her promise."
                      : character.motivation,
                }
              : { characters: [character], scene_plans: [scene] },
            planning_sources: isDossier
              ? null
              : { character_mara: dossier.active_version_id },
          });
        }
        return baseFetch(input, init);
      },
    });
    renderApp();
    const nav = within(
      await screen.findByRole("navigation", {
        name: "Story projects and artifacts",
      }),
    );
    await user.click(await nav.findByRole("button", { name: /Mara/ }));
    await user.click(
      await screen.findByRole("button", { name: /Edit Motivation:/ }),
    );
    const motive = screen.getByRole("textbox", { name: "Edit Motivation" });
    await user.clear(motive);
    await user.paste("Find the lost letter.");
    await user.click(nav.getByRole("button", { name: /Last crossing/ }));
    await user.click(
      screen.getByRole("button", { name: "Continue editing motivation" }),
    );
    expect(
      await screen.findByRole("textbox", { name: "Edit Motivation" }),
    ).toHaveValue("Find the lost letter.");
    expect(
      screen.getByRole("button", { name: "Approve blueprint" }),
    ).toBeDisabled();
    await user.click(screen.getByRole("button", { name: "Save" }));
    await screen.findByRole("button", {
      name: "Edit Motivation: Find the lost letter.",
    });
    await user.selectOptions(
      screen.getByRole("combobox", { name: "Artifact version" }),
      characterVersion.id,
    );
    expect(await screen.findByText("Keep her promise.")).toBeVisible();
    expect(
      screen.queryByRole("button", { name: /Edit Motivation:/ }),
    ).toBeNull();
    await user.click(nav.getByRole("button", { name: /^Story Blueprint/ }));
    await user.click(await screen.findByText("Mara", { selector: "summary" }));
    await user.click(
      screen.getByRole("button", {
        name: "Edit Motivation: Find the lost letter.",
      }),
    );
    await user.click(screen.getByRole("button", { name: "Cancel" }));
    await user.click(nav.getByRole("button", { name: /Last crossing/ }));
    await user.click(
      await screen.findByRole("button", { name: /Edit Outcome:/ }),
    );
    const outcome = screen.getByRole("textbox", { name: "Edit Outcome" });
    await user.clear(outcome);
    await user.paste("She stays.");
    await user.click(screen.getByRole("button", { name: "Save" }));
    await screen.findByRole("button", { name: "Edit Outcome: She stays." });
    await user.click(
      screen.getByRole("button", { name: "Add a revision note" }),
    );
    expect(
      screen.getByRole("textbox", { name: "Revision instruction" }),
    ).toHaveValue("For Last crossing, ");
    expect(writes).toEqual([
      {
        interrupt_id: "interrupt-1",
        parent_version_id: parent.id,
        target: { section: "characters", item_id: "mara", field: "motivation" },
        value: "Find the lost letter.",
      },
      {
        interrupt_id: "review-1",
        parent_version_id: "review-1",
        target: { section: "scene_plans", item_id: "ferry", field: "outcome" },
        value: "She stays.",
      },
    ]);
    await user.click(nav.getByRole("button", { name: /Mara/ }));
    await user.click(
      await screen.findByRole("button", { name: "Add a revision note" }),
    );
    const reviseField = screen.getByRole("button", {
      name: "Revise field and blueprint",
    });
    expect(reviseField).toBeDisabled();
    expect(screen.getByRole("button", { name: "Regenerate" })).toBeDisabled();
    await user.selectOptions(
      screen.getByRole("combobox", { name: "Field to revise" }),
      "motivation",
    );
    const instruction = screen.getByRole("textbox", {
      name: "Revision instruction",
    });
    await user.clear(instruction);
    await user.paste("Give her a reason to return the letter.");
    await user.click(reviseField);
    await waitFor(() => {
      expect(
        baseFetch.mock.calls.some(([input]) =>
          requestUrl(input).endsWith("/decisions"),
        ),
      ).toBe(true);
    });
    const request = baseFetch.mock.calls.find(([input]) =>
      requestUrl(input).endsWith("/decisions"),
    )?.[0];
    expect(request).toBeInstanceOf(Request);
    await expect((request as Request).clone().json()).resolves.toMatchObject({
      action: "revise",
      target: { artifact_key: "character_mara", field: "motivation" },
      instruction: "Give her a reason to return the letter.",
    });
  });

  it.each(["add", "remove"])(
    "sends an explicit %s cast revision from the checkpoint",
    async (operation) => {
      const user = userEvent.setup();
      const workspace = workspaceResponse();
      const run = workspace.workflow_runs[0];
      if (!run) throw new Error("Missing blueprint run");
      run.review_blueprint_version_id = versionId;
      const baseFetch = configureWorkspaceApi({ workspace });
      client.setConfig({
        fetch: (input, init) => {
          if (requestUrl(input).includes("/artifact-versions/")) {
            const detail = artifactDetailResponse();
            return Promise.resolve(
              jsonResponse({
                ...detail,
                content: {
                  ...detail.content,
                  characters: ["Mara", "Ren", "Ivo"].map((name) => ({
                    id: name.toLowerCase(),
                    name,
                  })),
                  beats: [
                    {
                      id: "signal",
                      title: "Signal lost",
                      character_ids: ["ren"],
                    },
                  ],
                },
              }),
            );
          }
          return baseFetch(input, init);
        },
      });
      renderApp();
      await user.selectOptions(
        await screen.findByLabelText("Revision scope"),
        operation,
      );
      const revise = screen.getByRole("button", {
        name: "Revise cast and blueprint",
      });
      expect(revise).toBeDisabled();
      expect(screen.getByRole("button", { name: "Regenerate" })).toBeDisabled();
      await user.click(
        screen.getByRole("textbox", { name: "Revision instruction" }),
      );
      await user.paste("Give the lost signal to the courier.");
      if (operation === "add") {
        const name = screen.getByLabelText("New character’s name");
        await user.click(name);
        await user.paste("Mara");
        expect(revise).toBeDisabled();
        await user.clear(name);
        await user.paste("Gary");
      } else {
        await user.selectOptions(
          screen.getByLabelText("Character to remove"),
          "ren",
        );
        await user.click(screen.getByText("Referenced in 1 planning item"));
        expect(screen.getByText(/Beat · Signal lost/i)).toBeVisible();
      }
      await user.click(revise);
      const request = baseFetch.mock.calls.find(([input]) =>
        requestUrl(input).endsWith("/decisions"),
      )?.[0];
      expect(request).toBeInstanceOf(Request);
      await expect((request as Request).clone().json()).resolves.toMatchObject({
        action: "revise",
        target: { operation, character: operation === "add" ? "Gary" : "ren" },
        instruction: "Give the lost signal to the courier.",
      });
    },
  );

  it("follows production after approval and preserves manual run selection", async () => {
    const user = userEvent.setup();
    configureWorkspaceApi({
      workspaceAfterApproval: workspaceWithRunningProduction(),
    });

    renderApp();
    await user.click(
      await screen.findByRole("button", { name: "Approve blueprint" }),
    );

    const selector = await screen.findByLabelText("Workflow attempt");
    await waitFor(() => {
      expect(selector).toHaveValue(productionRunId);
      expect(screen.getByText("Production at Draft")).toBeInTheDocument();
      expect(
        screen.getByRole("button", { name: /^The Untouched Stroller/ }),
      ).toHaveTextContent("Production · Running at Draft");
    });

    await user.selectOptions(selector, runId);

    expect(selector).toHaveValue(runId);
    expect(screen.getByText("Story Blueprint at Approval")).toBeInTheDocument();
  });

  it("refreshes the export links when production completes between workspace polls", async () => {
    const user = userEvent.setup();
    const completed = workspaceWithRunningProduction();
    const production = completed.workflow_runs[0];
    if (!production) throw new Error("Missing production fixture.");
    production.status = "succeeded";
    production.accepted_scene_version_ids = [versionId];
    completed.workflow_runs.push({
      ...production,
      id: previousRunId,
      accepted_scene_version_ids: [firstVersionId],
      approved_blueprint_version_id: firstVersionId,
    });
    completed.project.latest_workflow_status = "succeeded";
    configureWorkspaceApi({
      workspaceAfterApproval: completed,
      exportsAfterApprovalOnly: true,
    });
    renderApp();
    await screen.findByText("Markdown");
    expect(screen.queryByRole("link", { name: "Markdown" })).toBeNull();
    await user.click(
      await screen.findByRole("button", { name: "Approve blueprint" }),
    );
    const download = () => screen.findByRole("link", { name: "Markdown" });
    expect(await download()).toHaveAttribute(
      "href",
      expect.stringContaining(`workflow_run_id=${productionRunId}`),
    );
    await user.selectOptions(
      screen.getByLabelText("Workflow attempt"),
      previousRunId,
    );
    expect(await download()).toHaveAttribute(
      "href",
      expect.stringContaining(`workflow_run_id=${previousRunId}`),
    );
    expect(screen.getByLabelText("Artifact version")).toHaveValue(
      firstVersionId,
    );
  });

  it("submits a durable stop command from the active run controls", async () => {
    const user = userEvent.setup();
    const fetchMock = configureWorkspaceApi();

    renderApp();
    await user.click(await screen.findByRole("button", { name: "Stop" }));

    await waitFor(() => {
      expect(
        fetchMock.mock.calls.find(([input]) =>
          requestUrl(input).includes(`/workflow-runs/${runId}/controls`),
        ),
      ).toBeDefined();
    });
    const controlRequest = fetchMock.mock.calls.find(([input]) =>
      requestUrl(input).includes(`/workflow-runs/${runId}/controls`),
    );
    const request = controlRequest?.[0];
    expect(request).toBeInstanceOf(Request);
    await expect((request as Request).clone().json()).resolves.toMatchObject({
      action: "stop",
    });
  });

  it("selects and retries an earlier failed attempt independently", async () => {
    const user = userEvent.setup();
    const workspace = workspaceResponse();
    const latestRun = workspace.workflow_runs[0];
    if (!latestRun) {
      throw new Error("The workspace fixture requires a workflow run.");
    }
    latestRun.parent_workflow_run_id = previousRunId;
    workspace.workflow_runs.push({
      ...latestRun,
      active_interrupt_id: null,
      completed_at: "2026-07-23T09:53:00Z",
      current_node: "integration",
      error_code: "workflow_execution_failed",
      error_message:
        "Structured output validation failed (provider_finish_reason=length)",
      id: previousRunId,
      parent_workflow_run_id: null,
      pause_reason: null,
      status: "failed",
      updated_at: "2026-07-23T09:53:00Z",
    });
    const fetchMock = configureWorkspaceApi({ workspace });

    renderApp();
    await user.selectOptions(
      await screen.findByLabelText("Workflow attempt"),
      previousRunId,
    );

    expect(
      await screen.findByText(
        "Structured output validation failed (provider_finish_reason=length)",
      ),
    ).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "Retry" }));

    await waitFor(() => {
      expect(
        fetchMock.mock.calls.some(([input]) =>
          requestUrl(input).includes(
            `/workflow-runs/${previousRunId}/controls`,
          ),
        ),
      ).toBe(true);
    });
  });

  it("retries failed production from its exact node without offering stop", async () => {
    const user = userEvent.setup();
    const workspace = workspaceWithRunningProduction();
    const production = workspace.workflow_runs[0];
    if (!production) {
      throw new Error("The workspace fixture requires a production run.");
    }
    production.status = "failed";
    production.current_node = "continuity";
    production.completed_at = "2026-07-23T10:01:00Z";
    production.error_code = "workflow_execution_failed";
    production.error_message =
      "production specialist returned invalid structured output";
    production.failure_detail =
      "Structured output validation failed: rejected_values=['draft_evidence_021'].";
    production.retryable_nodes = ["continuity"];
    const fetchMock = configureWorkspaceApi({ workspace });

    renderApp();

    expect(
      await screen.findByText("Production at Continuity"),
    ).toBeInTheDocument();
    expect(
      screen.getByText(
        "Structured output validation failed: rejected_values=['draft_evidence_021'].",
      ),
    ).toBeInTheDocument();
    expect(
      screen.queryByRole("button", { name: "Stop" }),
    ).not.toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "Retry" }));

    await waitFor(() => {
      const controlRequest = fetchMock.mock.calls.find(([input]) =>
        requestUrl(input).includes(
          `/workflow-runs/${productionRunId}/controls`,
        ),
      );
      expect(controlRequest).toBeDefined();
    });
    const controlRequest = fetchMock.mock.calls.find(([input]) =>
      requestUrl(input).includes(`/workflow-runs/${productionRunId}/controls`),
    );
    const request = controlRequest?.[0];
    expect(request).toBeInstanceOf(Request);
    await expect((request as Request).clone().json()).resolves.toMatchObject({
      action: "retry_from_node",
      target_node: "continuity",
    });
  });

  it("shows the API detail when the workflow runtime is unavailable", async () => {
    const user = userEvent.setup();
    configureWorkspaceApi({
      controlError:
        "Workflow execution is unavailable; start the API through the workflow worker",
    });

    renderApp();
    await user.click(await screen.findByRole("button", { name: "Stop" }));

    expect(
      await screen.findByText(
        "Workflow execution is unavailable; start the API through the workflow worker",
      ),
    ).toBeInTheDocument();
  });

  it("keeps the local-library recovery state when the API is unavailable", async () => {
    client.setConfig({
      baseUrl: "http://api.test",
      fetch: vi.fn((input: RequestInfo | URL) => {
        if (requestUrl(input).endsWith("/health")) {
          return Promise.resolve(
            jsonResponse({
              api_version: "0.1.0",
              service: "open-hollywood-api",
              state: "ok",
            }),
          );
        }
        return Promise.reject(new TypeError("Network unavailable"));
      }),
    });

    renderApp();

    expect(
      await screen.findByRole("heading", {
        name: "Your story library is still safely stored on this device.",
      }),
    ).toBeInTheDocument();
    expect(
      screen.getByRole("button", { name: "Retry connection" }),
    ).toBeInTheDocument();
  });

  it("configures and activates a discovered Local model preset", async () => {
    const user = userEvent.setup();
    const fetchMock = configureWorkspaceApi();
    renderApp();

    await user.click(
      await screen.findByRole("button", { name: "Model setup" }),
    );
    expect(
      await screen.findByRole("heading", {
        name: "Choose how the studio thinks.",
      }),
    ).toBeInTheDocument();
    expect(screen.getByText("2 models discovered")).toBeInTheDocument();

    const localCard = screen
      .getByRole("heading", { name: "Local" })
      .closest("article");
    if (!(localCard instanceof HTMLElement)) {
      throw new Error("Local preset card was not rendered.");
    }
    const localControls = within(localCard);
    const action = localControls.getByRole("button", {
      name: "Use Local",
    });
    expect(action).toBeDisabled();

    await user.selectOptions(
      localControls.getByRole("combobox", { name: "Local model" }),
      "ollama:local:qwen3:8b",
    );
    await user.click(action);

    await waitFor(() => {
      expect(
        fetchMock.mock.calls.some(([input, init]) => {
          const request = input instanceof Request ? input : null;
          return (
            requestUrl(input).endsWith(
              `/model-profiles/${localProfileId}/activate`,
            ) && (request?.method ?? init?.method) === "POST"
          );
        }),
      ).toBe(true);
    });
  });
});

function workspaceResponse(): ProjectWorkspace {
  return {
    artifacts: [
      {
        active_version_id: versionId,
        artifact_key: "story-blueprint",
        artifact_type: "story_blueprint",
        id: artifactId,
        status: "draft",
        title: "Story Blueprint",
        versions: [
          {
            change_summary: "Sharpened the ending",
            created_at: now,
            id: versionId,
            model_identifier: "creative-model",
            parent_version_id: firstVersionId,
            provider: "ollama",
            schema_version: "1",
            specialist_role: "blueprint_integrator",
            version_number: 2,
          },
          {
            change_summary: "Initial blueprint",
            created_at: now,
            id: firstVersionId,
            model_identifier: "creative-model",
            parent_version_id: null,
            provider: "ollama",
            schema_version: "1",
            specialist_role: "blueprint_integrator",
            version_number: 1,
          },
        ],
      },
    ],
    conversations: [
      {
        id: "66666666-6666-6666-6666-666666666666",
        messages: [
          {
            content: "A pristine stroller waits outside an abandoned building.",
            created_at: "2026-07-23T09:55:00Z",
            id: "77777777-7777-7777-7777-777777777777",
            role: "user",
            sequence_number: 1,
            workflow_run_id: runId,
          },
          {
            content: "The Story Blueprint is ready for your review.",
            created_at: "2026-07-23T09:58:00Z",
            id: "88888888-8888-8888-8888-888888888888",
            role: "assistant",
            sequence_number: 2,
            workflow_run_id: runId,
          },
        ],
        status: "active",
        title: "Blueprint development",
      },
    ],
    project: {
      artifact_count: 1,
      conversation_count: 1,
      description: "**Genre:** Supernatural horror",
      id: projectId,
      latest_workflow_run_id: runId,
      latest_workflow_name: "story_blueprint",
      latest_workflow_node: "approval",
      latest_workflow_status: "paused",
      name: "The Untouched Stroller",
      status: "active",
      story_format: "short_prose",
      updated_at: now,
    },
    request_summary: "A woman investigates an abandoned stroller.",
    workflow_runs: [
      {
        active_interrupt_id: "interrupt-1",
        budget: runBudget(),
        completed_at: null,
        current_node: "approval",
        error_code: null,
        error_message: null,
        failure_detail: null,
        graph_version: "3",
        id: runId,
        parent_workflow_run_id: null,
        pause_reason: "human_approval",
        retryable_nodes: [
          "brief",
          "premise",
          "world_specialist",
          "character_specialist",
          "integration",
          "evaluation",
        ],
        started_at: "2026-07-23T09:54:00Z",
        status: "paused",
        updated_at: now,
        usage: runUsage(),
        workflow_name: "story_blueprint",
      },
    ],
  };
}

function workspaceWithRunningProduction(): ProjectWorkspace {
  const workspace = workspaceResponse();
  const blueprint = workspace.workflow_runs[0];
  if (!blueprint) {
    throw new Error("The workspace fixture requires a Blueprint run.");
  }
  const approvedBlueprint = {
    ...blueprint,
    active_interrupt_id: null,
    completed_at: "2026-07-23T10:00:01Z",
    pause_reason: null,
    status: "succeeded" as const,
    updated_at: "2026-07-23T10:00:01Z",
  };
  const production = {
    ...approvedBlueprint,
    completed_at: null,
    current_node: "draft",
    graph_version: "2",
    id: productionRunId,
    parent_workflow_run_id: runId,
    retryable_nodes: [],
    status: "running" as const,
    updated_at: "2026-07-23T10:00:02Z",
    workflow_name: "scene_production",
  };
  return {
    ...workspace,
    project: {
      ...workspace.project,
      latest_workflow_run_id: productionRunId,
      latest_workflow_name: "scene_production",
      latest_workflow_node: "draft",
      latest_workflow_status: "running",
    },
    workflow_runs: [production, approvedBlueprint],
  };
}

function runBudget() {
  return {
    max_cost_usd: "2.00",
    max_graph_steps: 12,
    max_input_tokens: 250_000,
    max_model_calls: 32,
    max_output_tokens: 50_000,
    max_wall_clock_seconds: 3_600,
    per_call_cost_usd: "0.25",
    per_call_input_tokens: 12_000,
    per_call_output_tokens: 8_000,
  };
}

function runUsage() {
  return {
    cost_usd: "0.00",
    graph_steps: 8,
    input_tokens: 0,
    model_calls: 0,
    output_tokens: 0,
    wall_clock_seconds: 240,
  };
}

function artifactDetailResponse() {
  const artifact = workspaceResponse().artifacts[0];
  if (!artifact) {
    throw new Error("The workspace fixture requires an artifact.");
  }
  return {
    artifact,
    content: {
      central_conflict:
        "She must decide whether the stroller is an invitation or a warning.",
      creative_brief: {
        genres: ["Supernatural horror"],
        maturity: "standard_fiction",
        tone: ["Uncanny", "Intimate"],
      },
      logline: "A woman follows an immaculate stroller into a concrete ruin.",
      proposed_ending: "She leaves the stroller untouched at sunrise.",
      story_arc: "A search for answers becomes an act of release.",
      thematic_thesis: "Grief makes ordinary objects into impossible doors.",
    },
    content_sha256: "2".repeat(64),
    evaluations: [
      {
        created_at: now,
        id: "99999999-9999-9999-9999-999999999999",
        rubric_name: "blueprint-quality",
        rubric_version: "1",
        scores: { originality: 5 },
        summary: "The central image and ending reinforce each other.",
        weighted_score: "88.50",
      },
    ],
    selected_version: artifact.versions[0],
  };
}

function modelProfilesResponse() {
  const roleAssignments = {
    blueprint_critic: "local",
    blueprint_integrator: "local",
    brief_architect: "local",
    character_architect: "local",
    premise_architect: "local",
    world_builder: "local",
  };
  return {
    profiles: [
      {
        cloud_model: null,
        created_at: now,
        description: "Keep every specialist on this device through Ollama.",
        id: localProfileId,
        is_complete: false,
        is_default: false,
        local_model: null,
        mode: "local",
        name: "Local",
        required_deployments: ["local"],
        role_assignments: roleAssignments,
        updated_at: now,
      },
      {
        cloud_model: null,
        created_at: now,
        description: "Use the selected cloud model for every specialist.",
        id: "00000000-0000-4000-8000-000000000132",
        is_complete: false,
        is_default: false,
        local_model: null,
        mode: "cloud",
        name: "Cloud",
        required_deployments: ["cloud"],
        role_assignments: Object.fromEntries(
          Object.keys(roleAssignments).map((role) => [role, "cloud"]),
        ),
        updated_at: now,
      },
      {
        cloud_model: null,
        created_at: now,
        description: "Keep routine work local and creative reasoning in cloud.",
        id: "00000000-0000-4000-8000-000000000133",
        is_complete: false,
        is_default: false,
        local_model: null,
        mode: "hybrid",
        name: "Hybrid",
        required_deployments: ["local", "cloud"],
        role_assignments: {
          ...roleAssignments,
          blueprint_integrator: "cloud",
          character_architect: "cloud",
          premise_architect: "cloud",
          world_builder: "cloud",
        },
        updated_at: now,
      },
    ],
  };
}

function modelCatalogResponse() {
  return {
    models: [
      {
        deployment: "local",
        digest: "local-digest",
        model_identifier: "qwen3:8b",
        parameter_size: "8.2B",
        provider: "ollama",
        quantization_level: "Q4_K_M",
        size_bytes: 5_000_000_000,
      },
      {
        deployment: "cloud",
        digest: null,
        model_identifier: "creative-cloud",
        parameter_size: null,
        provider: "ollama",
        quantization_level: null,
        size_bytes: null,
      },
    ],
    sources: [
      {
        detail: null,
        key: "ollama_local",
        label: "Ollama on this device",
        provider: "ollama",
        status: "available",
      },
    ],
  };
}

function localModel() {
  return {
    deployment: "local",
    model_identifier: "qwen3:8b",
    provider: "ollama",
  };
}

function jsonResponse(body: unknown, status = 200) {
  return new Response(JSON.stringify(body), {
    headers: { "Content-Type": "application/json" },
    status,
  });
}

function requestUrl(input: RequestInfo | URL) {
  if (typeof input === "string") {
    return input;
  }
  return input instanceof URL ? input.href : input.url;
}

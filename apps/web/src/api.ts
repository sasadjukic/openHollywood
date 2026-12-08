import {
  previewRewriteScope,
  reviewBranchScope,
  type BranchScopeRequest,
  listCreativePreferences,
  saveCreativePreference,
  type PreferenceChange,
  commissionStoryRewrite,
  revisitDraftBlueprint,
  editDraftPassage,
  savePassageNote,
  type PassageEdit,
  type ProducerNote,
  compareStoryDrafts,
  listStoryDrafts,
  readStoryDraft,
  selectStoryDraft,
  type RewriteRequest,
  activateModelProfile,
  configureModelProfile,
  controlWorkflowRun,
  continueBlueprintVersion,
  createStoryProject,
  deleteStoryProject,
  getArtifactVersion,
  getArtifactProvenance,
  getQ008Assessment,
  getQ013Assessment,
  getHealth,
  getProjectWorkspace,
  listModelCatalog,
  listModelProfiles,
  listProjectExports,
  listProjects,
  listWorkflowRunEvents,
  saveBlueprintLogline,
  saveBlueprintPlanningField,
  type BlueprintPlanningEdit,
  submitBlueprintDecision,
  type ArtifactVersionDetail,
  type ArtifactProvenance,
  type Q008InspectorView,
  type Q013InspectorView,
  type ArtifactSelection,
  type BlueprintDecisionAction,
  type BlueprintDecisionRequest,
  type BlueprintDecisionResponse,
  type ConfigureModelProfileRequest,
  type CreateStoryProjectResponse,
  type ModelCatalog,
  type ModelProfileList,
  type ModelProfileSummary,
  type ProjectList,
  type ProjectExportFormat,
  type ProjectExportManifest,
  type ProjectWorkspace,
  type RunBudgetPatch,
  type RunControlAction,
  type RunControlResponse,
  type ServiceStatus,
  type StoryAttachment,
  type WorkflowEventPage,
} from "@open-hollywood/contracts";
import { client } from "@open-hollywood/contracts/client";
import { readOnlyWorkspace } from "./workspaceMode";

const apiBaseUrl = readOnlyWorkspace
  ? window.location.origin
  : (import.meta.env.VITE_API_URL ?? "http://127.0.0.1:8000");

client.setConfig({ baseUrl: apiBaseUrl });

export async function fetchServiceStatus(): Promise<ServiceStatus> {
  const result = await getHealth();
  return requireData(
    result,
    "The local Open Hollywood API returned no service status.",
  );
}

export async function fetchProjects(): Promise<ProjectList> {
  const result = await listProjects();
  return requireData(result, "The project library could not be loaded.");
}

export async function startStoryProject(input: {
  attachment?: StoryAttachment;
  premise: string;
  requestId: string;
  title?: string;
}): Promise<CreateStoryProjectResponse> {
  const result = await createStoryProject({
    body: {
      attachment: input.attachment,
      premise: input.premise,
      request_id: input.requestId,
      title: input.title,
    },
  });
  return requireData(result, "The new story could not be created.");
}

export async function removeStoryProject(projectId: string): Promise<void> {
  const result = await deleteStoryProject({
    path: { project_id: projectId },
  });
  if (result.error) {
    throw new Error(
      "This story could not be deleted. Stop its workflow first, then try again.",
    );
  }
}

export async function fetchProjectWorkspace(
  projectId: string,
): Promise<ProjectWorkspace> {
  const result = await getProjectWorkspace({
    path: { project_id: projectId },
  });
  return requireData(result, "This story workspace could not be loaded.");
}

export async function fetchProjectExports(
  projectId: string,
  workflowRunId?: string,
): Promise<ProjectExportManifest> {
  const result = await listProjectExports({
    path: { project_id: projectId },
    query: { workflow_run_id: workflowRunId },
  });
  return requireData(result, "Export availability could not be loaded.");
}

export function projectExportUrl(
  projectId: string,
  format: ProjectExportFormat,
  workflowRunId?: string,
): string {
  const base = client.getConfig().baseUrl?.replace(/\/$/, "") ?? apiBaseUrl;
  const path = `${base}/api/v1/projects/${encodeURIComponent(projectId)}/exports/${format}`;
  return workflowRunId
    ? `${path}?workflow_run_id=${encodeURIComponent(workflowRunId)}`
    : path;
}

export async function fetchArtifactVersion(
  versionId: string,
): Promise<ArtifactVersionDetail> {
  const result = await getArtifactVersion({
    path: { artifact_version_id: versionId },
  });
  return requireData(result, "This artifact version could not be loaded.");
}

export async function continueFromBlueprint(
  projectId: string,
  versionId: string,
  requestId: string,
): Promise<string> {
  const result = await continueBlueprintVersion({
    path: {
      project_id: projectId,
      version_id: versionId,
      request_id: requestId,
    },
  });
  return requireData(result, "The blueprint review could not be opened.");
}

export async function openBlueprintBranch(
  projectId: string,
  draftId: string,
  requestId: string,
  preserve: string,
) {
  return requireData(
    await revisitDraftBlueprint({
      path: { project_id: projectId, run_id: draftId, request_id: requestId },
      body: { preserve: preserve.trim() || null },
    }),
    "This draft's blueprint could not be reopened.",
  );
}

export async function fetchArtifactProvenance(
  selection: ArtifactSelection,
  signal: AbortSignal,
): Promise<ArtifactProvenance> {
  const result = await getArtifactProvenance({
    path: { artifact_version_id: selection.version_id },
    query: {
      project_id: selection.project_id,
      artifact_id: selection.artifact_id,
      content_sha256: selection.content_sha256,
      role: selection.role,
    },
    signal,
    cache: "no-store",
  });
  return requireData(result, "Review provenance could not be checked.");
}

function assessmentRequest(selection: ArtifactSelection, signal: AbortSignal) {
  const { version_id, project_id, artifact_id, role, content_sha256 } =
    selection;
  return {
    path: { artifact_version_id: version_id },
    query: { project_id, artifact_id, role, content_sha256 },
    signal,
    cache: "no-store" as const,
  };
}

export async function fetchQ008Assessment(
  selection: ArtifactSelection,
  signal: AbortSignal,
): Promise<Q008InspectorView> {
  const result = await getQ008Assessment(assessmentRequest(selection, signal));
  return requireData(result, "The Q008 assessment could not be checked.");
}

export async function fetchQ013Assessment(
  selection: ArtifactSelection,
  signal: AbortSignal,
): Promise<Q013InspectorView> {
  const result = await getQ013Assessment(assessmentRequest(selection, signal));
  return requireData(result, "The Q013 assessment could not be checked.");
}

export async function fetchWorkflowEvents(
  workflowRunId: string,
): Promise<WorkflowEventPage> {
  const result = await listWorkflowRunEvents({
    path: { workflow_run_id: workflowRunId },
    query: { after: 0, limit: 500 },
  });
  return requireData(result, "The workflow timeline could not be loaded.");
}

export async function fetchModelProfiles(): Promise<ModelProfileList> {
  const result = await listModelProfiles();
  return requireData(result, "The model presets could not be loaded.");
}

export async function fetchModelCatalog(): Promise<ModelCatalog> {
  const result = await listModelCatalog();
  return requireData(result, "The Ollama model catalog could not be loaded.");
}

export async function saveModelProfile(
  profileId: string,
  configuration: ConfigureModelProfileRequest,
): Promise<ModelProfileSummary> {
  const result = await configureModelProfile({
    body: configuration,
    path: { profile_id: profileId },
  });
  return requireData(result, "The model preset could not be saved.");
}

export async function selectModelProfile(
  profileId: string,
): Promise<ModelProfileSummary> {
  const result = await activateModelProfile({
    path: { profile_id: profileId },
  });
  return requireData(result, "The model preset could not be activated.");
}

export interface SubmitDecisionInput {
  action: BlueprintDecisionAction;
  decisionId: string;
  instruction?: string;
  target?: BlueprintDecisionRequest["target"];
  interruptId: string;
  workflowRunId: string;
}

export async function saveLogline(input: {
  workflowRunId: string;
  interruptId: string;
  parentVersionId: string;
  logline: string;
}) {
  const result = await saveBlueprintLogline({
    path: { workflow_run_id: input.workflowRunId },
    body: {
      interrupt_id: input.interruptId,
      parent_version_id: input.parentVersionId,
      logline: input.logline,
    },
  });
  return requireData(result, "The logline could not be saved.");
}

export async function savePlanningField(input: {
  workflowRunId: string;
  body: BlueprintPlanningEdit;
}) {
  const result = await saveBlueprintPlanningField({
    path: { workflow_run_id: input.workflowRunId },
    body: input.body,
  });
  return requireData(result, "The planning edit could not be saved.");
}

export async function submitDecision(
  input: SubmitDecisionInput,
): Promise<BlueprintDecisionResponse> {
  const result = await submitBlueprintDecision({
    body: {
      action: input.action,
      decision_id: input.decisionId,
      instruction: input.instruction,
      target: input.target,
      interrupt_id: input.interruptId,
    },
    path: { workflow_run_id: input.workflowRunId },
  });
  return requireData(result, "The workflow did not accept this decision.");
}

export interface ControlRunInput {
  action: RunControlAction;
  budget?: RunBudgetPatch;
  commandId: string;
  targetNode?: string;
  workflowRunId: string;
}

export async function controlRun(
  input: ControlRunInput,
): Promise<RunControlResponse> {
  const result = await controlWorkflowRun({
    body: {
      action: input.action,
      budget: input.budget,
      command_id: input.commandId,
      target_node: input.targetNode,
    },
    path: { workflow_run_id: input.workflowRunId },
  });
  return requireData(result, "The workflow did not accept this run command.");
}

export async function fetchDraftLibrary(projectId: string) {
  return requireData(
    await listStoryDrafts({ path: { project_id: projectId } }),
    "The drafts could not be loaded.",
  );
}
export async function fetchRewriteScope(
  projectId: string,
  runId: string,
  body: RewriteRequest,
) {
  return requireData(
    await previewRewriteScope({
      path: { project_id: projectId, run_id: runId },
      body,
    }),
    "Could not preview this rewrite.",
  );
}
export async function fetchBranchScope(
  projectId: string,
  runId: string,
  reviewId: string,
  body: BranchScopeRequest,
) {
  return requireData(
    await reviewBranchScope({
      path: { project_id: projectId, run_id: runId, review_id: reviewId },
      body,
    }),
    "Could not review this production scope.",
  );
}
export async function fetchStoryDraft(projectId: string, runId: string) {
  return requireData(
    await readStoryDraft({ path: { project_id: projectId, run_id: runId } }),
    "The manuscript could not be opened.",
  );
}
export async function fetchCreativePreferences(
  projectId: string,
  runId: string,
) {
  return requireData(
    await listCreativePreferences({
      path: { project_id: projectId, run_id: runId },
    }),
    "The preferences could not be loaded.",
  );
}
export async function changeCreativePreference(
  projectId: string,
  runId: string,
  id: string,
  change: PreferenceChange,
) {
  return requireData(
    await saveCreativePreference({
      path: { project_id: projectId, run_id: runId, preference_id: id },
      body: change,
    }),
    "The preference could not be saved.",
  );
}
export async function fetchDraftComparison(
  projectId: string,
  earlierId: string,
  runId: string,
) {
  return requireData(
    await compareStoryDrafts({
      path: { project_id: projectId, run_id: runId, earlier_id: earlierId },
    }),
    "The comparison could not be loaded.",
  );
}
export async function keepStoryDraft(projectId: string, runId: string) {
  return requireData(
    await selectStoryDraft({ path: { project_id: projectId, run_id: runId } }),
    "The draft selection could not be saved.",
  );
}
export async function requestStoryRewrite(
  projectId: string,
  source: string,
  id: string,
  direction: RewriteRequest,
) {
  return requireData(
    await commissionStoryRewrite({
      path: { project_id: projectId, run_id: source, request_id: id },
      body: direction,
    }),
    "The rewrite could not be requested.",
  );
}

export async function saveDraftPassageEdit(
  projectId: string,
  runId: string,
  requestId: string,
  edit: PassageEdit,
) {
  return requireData(
    await editDraftPassage({
      path: { project_id: projectId, run_id: runId, request_id: requestId },
      body: edit,
    }),
    "The passage edit could not be saved.",
  );
}

export async function saveDraftPassageNote(
  projectId: string,
  runId: string,
  noteId: string,
  note: ProducerNote,
) {
  return requireData(
    await savePassageNote({
      path: { project_id: projectId, run_id: runId, note_id: noteId },
      body: note,
    }),
    "The passage note could not be saved.",
  );
}

function requireData<T>(
  result: { data?: T; error?: unknown },
  fallbackMessage: string,
): T {
  if (result.error || !result.data) {
    throw new Error(apiErrorMessage(result.error, fallbackMessage));
  }
  return result.data;
}

function apiErrorMessage(error: unknown, fallbackMessage: string): string {
  if (typeof error === "string" && error.trim()) {
    return error;
  }
  if (error && typeof error === "object" && "detail" in error) {
    const detail = error.detail;
    if (typeof detail === "string" && detail.trim()) {
      return detail;
    }
  }
  return fallbackMessage;
}

import type {
  ArtifactVersionDetail,
  ProjectWorkspace,
  WorkspaceArtifact,
} from "@open-hollywood/contracts";
import {
  useId,
  useLayoutEffect,
  useRef,
  useState,
  type ComponentType,
} from "react";

import { ArtifactProvenance } from "./ArtifactProvenance";
import {
  planningItems,
  planningKinds,
  type Collection,
  type PlanningEditor,
  type PlanningItem,
} from "../planning";
import { PlanningFields, PlanningFieldRow } from "./PlanningFields";
import { Q008Assessment } from "./Q008Assessment";
import { Q013Assessment } from "./SavedAssessment";
import type { ReviewPanelProps } from "./artifactSelection";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { continueFromBlueprint } from "../api";

interface ArtifactInspectorProps {
  reviewedVersionId?: string | null;
  onContinue?: (runId: string) => void;
  planningEditor?: PlanningEditor;
  embeddedItem?: PlanningItem;
  loglineEditor?: LoglineEditor;
  artifact: WorkspaceArtifact | null;
  detail: ArtifactVersionDetail | undefined;
  isLoading: boolean;
  isOpen: boolean;
  onClose: () => void;
  onSelectVersion: (versionId: string) => void;
  selectedVersionId: string | null;
  projectId: string | null;
  ReviewPanel?: ComponentType<ReviewPanelProps>;
  assessmentView?: ProjectWorkspace["saved_assessment_view"];
}

interface LoglineEditor {
  value: string | null;
  busy: boolean;
  error: string | null;
  onChange: (value: string | null) => void;
  onSave: () => void;
}

export function ArtifactInspector(props: ArtifactInspectorProps) {
  return (
    <SelectedArtifactInspector
      key={`${props.projectId ?? ""}:${props.artifact?.id ?? ""}`}
      {...props}
    />
  );
}

function SelectedArtifactInspector({
  reviewedVersionId,
  onContinue,
  planningEditor,
  embeddedItem,
  loglineEditor,
  artifact,
  detail,
  isLoading,
  isOpen,
  onClose,
  onSelectVersion,
  selectedVersionId,
  projectId,
  ReviewPanel,
  assessmentView,
}: ArtifactInspectorProps) {
  const [showAssessment, setShowAssessment] = useState(false);
  const reviewId = useId();
  const reviewRegion = useRef<HTMLDivElement>(null);
  const focusOnToggle = useRef(false);
  useLayoutEffect(() => {
    if (focusOnToggle.current) {
      reviewRegion.current?.focus();
      focusOnToggle.current = false;
    }
  }, [showAssessment]);
  const Assessment =
    assessmentView === "Q013" ? Q013Assessment : Q008Assessment;
  const Panel =
    ReviewPanel ?? (showAssessment ? Assessment : ArtifactProvenance);
  const boundDetail =
    detail?.selected_version.id === selectedVersionId &&
    detail.artifact.id === artifact?.id
      ? detail
      : undefined;
  const isReviewable =
    artifact?.artifact_type === "critique" ||
    artifact?.artifact_type === "scene_draft";
  const blueprintInReview =
    artifact?.artifact_type === "story_blueprint" &&
    !!reviewedVersionId &&
    reviewedVersionId === selectedVersionId;
  const collection = (Object.keys(planningKinds) as Collection[]).find(
    (section) => planningKinds[section] === artifact?.artifact_type,
  );
  const planningItem = embeddedItem
    ? planningItems(boundDetail?.content).find(
        (item) => item.key === embeddedItem.key,
      )
    : collection && boundDetail
      ? planningItems({ [collection]: [boundDetail.content] })[0]
      : undefined;
  return (
    <aside
      id="artifact-inspector"
      className={`artifact-inspector ${isOpen ? "artifact-inspector--open" : ""}`}
      aria-label="Artifact inspector"
    >
      <header className="inspector-header">
        <div>
          <p className="panel-label">Artifact inspector</p>
          <h2>
            {planningItem?.title ??
              embeddedItem?.title ??
              artifact?.title ??
              "Select an artifact"}
          </h2>
        </div>
        <button
          className="icon-button inspector-close"
          type="button"
          onClick={onClose}
          aria-label="Close artifact inspector"
        >
          ×
        </button>
      </header>

      {!artifact && (
        <div className="inspector-empty">
          <span aria-hidden="true">◫</span>
          <p>Choose an artifact to inspect its active version and lineage.</p>
        </div>
      )}

      {artifact && (
        <>
          <div className="artifact-toolbar">
            <span
              className={`artifact-status artifact-status--${blueprintInReview ? "draft" : artifact.status}`}
            >
              {blueprintInReview ? "In review" : artifact.status}
            </span>
            {projectId && isReviewable && !ReviewPanel && (
              <button
                type="button"
                className="provenance-recheck"
                aria-controls={reviewId}
                disabled={!boundDetail || isLoading}
                onClick={() => {
                  focusOnToggle.current = true;
                  setShowAssessment(!showAssessment);
                }}
              >
                {showAssessment
                  ? "Return to provenance"
                  : "View saved assessment"}
              </button>
            )}
            <label>
              <span>{embeddedItem ? "Blueprint version" : "Version"}</span>
              <select
                aria-label="Artifact version"
                value={selectedVersionId ?? ""}
                onChange={(event) => {
                  onSelectVersion(event.target.value);
                }}
              >
                {artifact.versions.map((version) => (
                  <option key={version.id} value={version.id}>
                    v{version.version_number}
                    {version.id === reviewedVersionId
                      ? " · in review"
                      : version.id === artifact.active_version_id
                        ? reviewedVersionId
                          ? " · latest"
                          : " · active"
                        : ""}
                  </option>
                ))}
              </select>
            </label>
          </div>

          {projectId &&
            onContinue &&
            !embeddedItem &&
            boundDetail?.can_continue_blueprint &&
            artifact.artifact_type === "story_blueprint" && (
              <ContinueBlueprint
                key={boundDetail.selected_version.id}
                projectId={projectId}
                versionId={boundDetail.selected_version.id}
                onContinue={onContinue}
              />
            )}
          <div className="inspector-scroll">
            {isLoading && <ArtifactSkeleton />}
            {!isLoading && detail && !boundDetail && (
              <p className="inspector-version-mismatch" role="status">
                The loaded artifact does not match the selected version.
              </p>
            )}
            {!isLoading && boundDetail && (
              <>
                {!showAssessment && (
                  <ArtifactContent
                    planningEditor={planningEditor}
                    planningItem={planningItem}
                    embedded={!!embeddedItem}
                    loglineEditor={loglineEditor}
                    previousLogline={boundDetail.previous_logline}
                    artifactType={artifact.artifact_type}
                    content={boundDetail.content}
                  />
                )}
                {projectId && isReviewable && (
                  <div id={reviewId} ref={reviewRegion} tabIndex={-1}>
                    <Panel
                      projectId={projectId}
                      detail={boundDetail}
                      key={`${projectId}:${boundDetail.artifact.id}:${boundDetail.selected_version.id}:${boundDetail.content_sha256}`}
                    />
                  </div>
                )}
                <VersionContext
                  detail={boundDetail}
                  embedded={!!embeddedItem}
                />
              </>
            )}
          </div>
        </>
      )}
    </aside>
  );
}

function ContinueBlueprint({
  projectId,
  versionId,
  onContinue,
}: {
  projectId: string;
  versionId: string;
  onContinue: (runId: string) => void;
}) {
  const [requestId] = useState(() => crypto.randomUUID());
  const cache = useQueryClient();
  const open = useMutation({
    mutationFn: () => continueFromBlueprint(projectId, versionId, requestId),
    onSuccess: async () => {
      await Promise.all([
        cache.invalidateQueries({ queryKey: ["projects"] }),
        cache.invalidateQueries({ queryKey: ["workspace", projectId] }),
      ]);
    },
  });
  return (
    <div className="continue-blueprint">
      <button
        type="button"
        className="provenance-recheck"
        disabled={open.isPending || open.isSuccess}
        title="Open a new review attempt with this blueprint and its saved planning artifacts."
        onClick={() => {
          open.mutate(undefined, { onSuccess: onContinue });
        }}
      >
        {open.isPending || open.isSuccess
          ? "Opening review…"
          : "Continue from this version"}
      </button>
      {open.error && <p role="alert">{open.error.message}</p>}
    </div>
  );
}

function ArtifactSkeleton() {
  return (
    <div className="artifact-skeleton" aria-label="Loading artifact">
      <span />
      <span />
      <span />
      <span />
    </div>
  );
}

function ArtifactContent({
  planningEditor,
  planningItem,
  embedded,
  loglineEditor,
  previousLogline,
  artifactType,
  content,
}: {
  planningEditor?: PlanningEditor;
  planningItem?: PlanningItem;
  embedded: boolean;
  loglineEditor?: LoglineEditor;
  previousLogline?: string | null;
  artifactType: string;
  content: Record<string, unknown>;
}) {
  if (planningItem || embedded) {
    return (
      <article className="structured-artifact">
        {planningItem ? (
          <PlanningFields item={planningItem} editor={planningEditor} />
        ) : (
          <p>This item did not appear in this blueprint version.</p>
        )}
      </article>
    );
  }
  if (artifactType === "story_blueprint") {
    return (
      <BlueprintContent
        planningEditor={planningEditor}
        content={content}
        editor={loglineEditor}
        previousLogline={previousLogline}
      />
    );
  }

  return (
    <article className="structured-artifact">
      {Object.entries(content).map(([key, value]) => (
        <StructuredSection key={key} label={key} value={value} />
      ))}
    </article>
  );
}

function BlueprintContent({
  planningEditor,
  content,
  editor,
  previousLogline,
}: {
  planningEditor?: PlanningEditor;
  content: Record<string, unknown>;
  editor?: LoglineEditor;
  previousLogline?: string | null;
}) {
  const logline = readString(content.logline, "Untitled story direction");
  const brief = asRecord(content.creative_brief);
  const items = planningItems(content);
  const risks = asStringArray(content.potential_risks);
  const unresolved = asStringArray(content.unresolved_decisions);
  const maturity = readString(brief.maturity);

  return (
    <article className="blueprint">
      <section className="blueprint-lead">
        <p className="eyebrow">Logline</p>
        {editor && editor.value !== null ? (
          <form
            className="logline-form"
            onSubmit={(event) => {
              event.preventDefault();
              editor.onSave();
            }}
          >
            <textarea
              aria-label="Edit logline"
              autoFocus
              rows={4}
              maxLength={10000}
              value={editor.value}
              disabled={editor.busy}
              onChange={(event) => {
                editor.onChange(event.target.value);
              }}
            />
            <div className="decision-actions">
              <button
                type="submit"
                className="primary-action"
                disabled={
                  editor.busy ||
                  !editor.value.trim() ||
                  editor.value.trim() === logline
                }
              >
                {editor.busy ? "Saving…" : "Save"}
              </button>
              <button
                type="button"
                className="secondary-action"
                disabled={editor.busy}
                onClick={() => {
                  editor.onChange(null);
                }}
              >
                Cancel
              </button>
            </div>
            {editor.error && (
              <p role="alert" className="decision-error">
                {editor.error}
              </p>
            )}
          </form>
        ) : (
          <h3>
            {editor ? (
              <button
                type="button"
                className="editable-logline"
                aria-label={`Edit logline: ${logline}`}
                disabled={editor.busy}
                onClick={() => {
                  editor.onChange(logline);
                }}
              >
                {logline}
                <span aria-hidden="true">Edit</span>
              </button>
            ) : (
              logline
            )}
          </h3>
        )}
        {previousLogline && (
          <details className="logline-history">
            <summary>Your logline edit · Previous wording</summary>
            <p>{previousLogline}</p>
          </details>
        )}
        <div className="chip-row">
          {asStringArray(brief.genres).map((genre) => (
            <span key={genre}>{genre}</span>
          ))}
          {asStringArray(brief.tone).map((tone) => (
            <span key={tone}>{tone}</span>
          ))}
          {maturity && <span>{humanize(maturity)}</span>}
        </div>
      </section>

      <BlueprintSection
        label="Thematic thesis"
        value={readString(content.thematic_thesis)}
      />
      {content.world_summary != null && (
        <div className="blueprint-section">
          <PlanningFieldRow
            target={{ section: "world_summary", field: "world_summary" }}
            value={content.world_summary}
            editor={planningEditor}
          />
        </div>
      )}
      <BlueprintSection
        label="Central conflict"
        value={readString(content.central_conflict)}
      />
      <BlueprintSection
        label="Story arc"
        value={readString(content.story_arc)}
      />

      {(Object.keys(planningKinds) as Collection[]).map((collection) => {
        const rows = items.filter((item) => item.section === collection);
        if (!rows.length) return null;
        return (
          <section className="blueprint-section" key={collection}>
            <div className="section-heading">
              <p className="eyebrow">{humanize(collection)}</p>
              <span>{rows.length}</span>
            </div>
            {rows.map((item) => (
              <details className="planning-item" key={item.key}>
                <summary>
                  {item.section === "scene_plans" &&
                    `${String(item.content.scene_number)}. `}
                  {item.title}
                  <span>
                    {readString(
                      item.content.description ??
                        item.content.summary ??
                        item.content.dynamic ??
                        item.content.story_consequence,
                    )}
                  </span>
                </summary>
                <PlanningFields item={item} editor={planningEditor} />
              </details>
            ))}
          </section>
        );
      })}

      {content.proposed_ending != null && (
        <div className="blueprint-section">
          <PlanningFieldRow
            target={{ section: "proposed_ending", field: "proposed_ending" }}
            value={content.proposed_ending}
            editor={planningEditor}
          />
        </div>
      )}
      <BlueprintSection
        label="Voice & style"
        value={readString(content.voice_and_style_guide)}
      />

      {(risks.length > 0 || unresolved.length > 0) && (
        <section className="blueprint-section risk-section">
          <p className="eyebrow">Review notes</p>
          <ul>
            {[...risks, ...unresolved].map((note) => (
              <li key={note}>{note}</li>
            ))}
          </ul>
        </section>
      )}
    </article>
  );
}

function BlueprintSection({
  featured = false,
  label,
  value,
}: {
  featured?: boolean;
  label: string;
  value: string;
}) {
  if (!value) {
    return null;
  }
  return (
    <section
      className={`blueprint-section ${featured ? "blueprint-section--featured" : ""}`}
    >
      <p className="eyebrow">{label}</p>
      <p>{value}</p>
    </section>
  );
}

function StructuredSection({
  label,
  value,
}: {
  label: string;
  value: unknown;
}) {
  if (value === null || value === undefined) {
    return null;
  }
  return (
    <section className="blueprint-section">
      <p className="eyebrow">{humanize(label)}</p>
      {Array.isArray(value) ? (
        <ul>
          {value.map((item, index) => (
            <li key={`${label}-${String(index)}`}>
              {displayValue(item, true)}
            </li>
          ))}
        </ul>
      ) : typeof value === "object" ? (
        <dl className="structured-fields">
          {Object.entries(value as Record<string, unknown>).map(
            ([field, fieldValue]) => (
              <div key={field}>
                <dt>{humanize(field)}</dt>
                <dd>{displayValue(fieldValue)}</dd>
              </div>
            ),
          )}
        </dl>
      ) : (
        <p>{displayValue(value)}</p>
      )}
    </section>
  );
}

function VersionContext({
  detail,
  embedded,
}: {
  detail: ArtifactVersionDetail;
  embedded: boolean;
}) {
  const version = detail.selected_version;
  const evaluation = detail.evaluations[0];
  return (
    <section className="version-context">
      <div className="section-heading">
        <p className="eyebrow">
          {embedded ? "Blueprint version history" : "Version history"}
        </p>
        <span>v{String(version.version_number)}</span>
      </div>
      <p className="change-summary">
        {version.change_summary ?? "Immutable artifact version"}
      </p>
      <dl className="provenance-grid">
        <div>
          <dt>Created by</dt>
          <dd>
            {detail.previous_logline || detail.producer_field
              ? "You"
              : humanize(version.specialist_role ?? "workflow")}
          </dd>
        </div>
        <div>
          <dt>Model</dt>
          <dd>
            {detail.previous_logline || detail.producer_field
              ? "No model call"
              : (version.model_identifier ?? "Deterministic step")}
          </dd>
        </div>
        <div>
          <dt>Created</dt>
          <dd>{formatDate(version.created_at)}</dd>
        </div>
        <div>
          <dt>Parent</dt>
          <dd>{version.parent_version_id ? "Linked version" : "Original"}</dd>
        </div>
      </dl>

      {evaluation && (
        <div className="evaluation-card">
          <div>
            <p className="eyebrow">Evaluation</p>
            <strong>
              {evaluation.weighted_score
                ? `${evaluation.weighted_score}/100`
                : "Scored"}
            </strong>
          </div>
          <p>{evaluation.summary ?? humanize(evaluation.rubric_name)}</p>
        </div>
      )}
    </section>
  );
}

function asRecord(value: unknown): Record<string, unknown> {
  return value !== null && typeof value === "object" && !Array.isArray(value)
    ? (value as Record<string, unknown>)
    : {};
}

function asStringArray(value: unknown): string[] {
  return Array.isArray(value)
    ? value.filter((item): item is string => typeof item === "string")
    : [];
}

function readString(value: unknown, fallback = "") {
  return typeof value === "string" ? value : fallback;
}

function displayValue(value: unknown, pretty = false): string {
  if (typeof value === "string") {
    return value;
  }
  if (typeof value === "number" || typeof value === "boolean") {
    return String(value);
  }
  if (value === null || value === undefined) {
    return "";
  }
  return JSON.stringify(value, null, pretty ? 2 : 0);
}

function humanize(value: string) {
  return value
    .replaceAll("_", " ")
    .replace(/\b\w/g, (letter) => letter.toUpperCase());
}

function formatDate(value: string) {
  return new Intl.DateTimeFormat(undefined, {
    day: "numeric",
    month: "short",
    year: "numeric",
  }).format(new Date(value));
}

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
import { Q008Assessment } from "./Q008Assessment";
import { Q013Assessment } from "./SavedAssessment";
import type { ReviewPanelProps } from "./artifactSelection";

interface ArtifactInspectorProps {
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
  return (
    <aside
      id="artifact-inspector"
      className={`artifact-inspector ${isOpen ? "artifact-inspector--open" : ""}`}
      aria-label="Artifact inspector"
    >
      <header className="inspector-header">
        <div>
          <p className="panel-label">Artifact inspector</p>
          <h2>{artifact?.title ?? "Select an artifact"}</h2>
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
              className={`artifact-status artifact-status--${artifact.status}`}
            >
              {artifact.status}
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
              <span>Version</span>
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
                    {version.id === artifact.active_version_id
                      ? " · active"
                      : ""}
                  </option>
                ))}
              </select>
            </label>
          </div>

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
                <VersionContext detail={boundDetail} />
              </>
            )}
          </div>
        </>
      )}
    </aside>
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
  loglineEditor,
  previousLogline,
  artifactType,
  content,
}: {
  loglineEditor?: LoglineEditor;
  previousLogline?: string | null;
  artifactType: string;
  content: Record<string, unknown>;
}) {
  if (artifactType === "story_blueprint") {
    return (
      <BlueprintContent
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
  content,
  editor,
  previousLogline,
}: {
  content: Record<string, unknown>;
  editor?: LoglineEditor;
  previousLogline?: string | null;
}) {
  const logline = readString(content.logline, "Untitled story direction");
  const brief = asRecord(content.creative_brief);
  const characters = asRecordArray(content.characters);
  const scenes = asRecordArray(content.scene_plans);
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
      <BlueprintSection
        label="World"
        value={readString(content.world_summary)}
      />
      <BlueprintSection
        label="Central conflict"
        value={readString(content.central_conflict)}
      />
      <BlueprintSection
        label="Story arc"
        value={readString(content.story_arc)}
      />

      {characters.length > 0 && (
        <section className="blueprint-section">
          <div className="section-heading">
            <p className="eyebrow">Characters</p>
            <span>{characters.length}</span>
          </div>
          <div className="character-list">
            {characters.map((character, index) => {
              const arc = readString(character.arc);
              return (
                <article key={readString(character.id, String(index))}>
                  <h4>{readString(character.name, "Unnamed character")}</h4>
                  <p className="character-role">
                    {readString(character.story_role)}
                  </p>
                  <p>{readString(character.description)}</p>
                  {arc && (
                    <dl>
                      <dt>Arc</dt>
                      <dd>{arc}</dd>
                    </dl>
                  )}
                </article>
              );
            })}
          </div>
        </section>
      )}

      {scenes.length > 0 && (
        <section className="blueprint-section">
          <div className="section-heading">
            <p className="eyebrow">Scene plan</p>
            <span>{scenes.length} scenes</span>
          </div>
          <ol className="scene-list">
            {scenes.map((scene, index) => (
              <li key={readString(scene.id, String(index))}>
                <span>{readNumber(scene.scene_number, index + 1)}</span>
                <div>
                  <h4>
                    {readString(scene.title, `Scene ${String(index + 1)}`)}
                  </h4>
                  <p>
                    {readString(
                      scene.summary ?? scene.scene_goal,
                      "Scene details are being integrated.",
                    )}
                  </p>
                </div>
              </li>
            ))}
          </ol>
        </section>
      )}

      <BlueprintSection
        label="Proposed ending"
        value={readString(content.proposed_ending)}
        featured
      />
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

function VersionContext({ detail }: { detail: ArtifactVersionDetail }) {
  const version = detail.selected_version;
  const evaluation = detail.evaluations[0];
  return (
    <section className="version-context">
      <div className="section-heading">
        <p className="eyebrow">Version history</p>
        <span>v{String(version.version_number)}</span>
      </div>
      <p className="change-summary">
        {version.change_summary ?? "Immutable artifact version"}
      </p>
      <dl className="provenance-grid">
        <div>
          <dt>Created by</dt>
          <dd>
            {detail.previous_logline
              ? "You"
              : humanize(version.specialist_role ?? "workflow")}
          </dd>
        </div>
        <div>
          <dt>Model</dt>
          <dd>
            {detail.previous_logline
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

function asRecordArray(value: unknown): Record<string, unknown>[] {
  return Array.isArray(value) ? value.map(asRecord) : [];
}

function asStringArray(value: unknown): string[] {
  return Array.isArray(value)
    ? value.filter((item): item is string => typeof item === "string")
    : [];
}

function readString(value: unknown, fallback = "") {
  return typeof value === "string" ? value : fallback;
}

function readNumber(value: unknown, fallback: number) {
  return typeof value === "number" ? value : fallback;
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

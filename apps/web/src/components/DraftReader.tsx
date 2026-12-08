import type {
  ScopeOptions,
  CreativePreference,
  DraftScene,
  DraftSummary,
  ProducerNote,
  RewriteRequest,
  SavedPassageNote,
  WorkspaceRun,
} from "@open-hollywood/contracts";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { useRef, useState } from "react";
import { PassageReader } from "./PassageReader";
import { ScopeFields, ScopeRows, ScopeResults } from "./RewriteScope";
import {
  CreativePreferences,
  PreferenceDescription,
} from "./CreativePreferences";
import {
  fetchDraftComparison,
  fetchRewriteScope,
  fetchDraftLibrary,
  fetchStoryDraft,
  fetchCreativePreferences,
  keepStoryDraft,
  openBlueprintBranch,
  requestStoryRewrite,
} from "../api";

interface ReaderProps {
  projectId: string;
  title: string;
  runId?: string;
  runs: WorkspaceRun[];
  isOpen: boolean;
  onClose: () => void;
  onSelect: (id: string) => void;
  onReview: (id: string, blueprintId: string) => void;
}

function draftLabel(drafts: DraftSummary[], id: string) {
  return `Draft ${String(drafts.findIndex((d) => d.run_id === id) + 1)}`;
}

export function DraftReader({
  projectId,
  title,
  runId,
  runs,
  isOpen,
  onClose,
  onSelect,
  onReview,
}: ReaderProps) {
  const queryClient = useQueryClient();
  const [view, setView] = useState<
    "read" | "rewrite" | "compare" | "branch" | "preferences"
  >("read");
  const [comparisonId, setComparisonId] = useState<string>();
  const completed = runs.filter(
    (r) => r.workflow_name === "scene_production" && r.status === "succeeded",
  );
  const shelf = useQuery({
    queryKey: [
      "draft-library",
      projectId,
      completed
        .map((r) => r.id)
        .sort()
        .join("/"),
    ],
    queryFn: () => fetchDraftLibrary(projectId),
  });
  const drafts = shelf.data?.drafts ?? [];
  const id = runId ?? shelf.data?.current_run_id;
  const draft = drafts.find((d) => d.run_id === id);
  const source =
    draft?.source_run_id ??
    runs.find((r) => r.id === id)?.parent_workflow_run_id;
  const baseline =
    comparisonId ??
    draft?.source_run_id ??
    drafts.find((d) => d.run_id !== id)?.run_id;
  const manuscript = useQuery({
    queryKey: ["manuscript", projectId, id],
    enabled: !!draft,
    queryFn: () => {
      if (!draft) throw new Error("Choose a completed draft.");
      return fetchStoryDraft(projectId, draft.run_id);
    },
  });
  const diff = useQuery({
    queryKey: ["draft-comparison", projectId, baseline, id],
    enabled: view === "compare" && !!draft && !!baseline,
    queryFn: () => {
      if (!draft || !baseline) throw new Error("Choose two completed drafts.");
      return fetchDraftComparison(projectId, baseline, draft.run_id);
    },
  });
  const preferences = useQuery({
    queryKey: ["creative-preferences", projectId, id],
    enabled:
      !!draft?.can_rewrite && (view === "preferences" || view === "rewrite"),
    queryFn: () => {
      if (!draft) throw new Error("Choose a draft.");
      return fetchCreativePreferences(projectId, draft.run_id);
    },
  });
  const applicable =
    preferences.data?.filter(
      (p) =>
        !p.value.retired &&
        manuscript.data?.scenes.some(
          (s) =>
            (!p.value.scene_id || p.value.scene_id === s.scene_id) &&
            (p.value.exception?.scene_id !== s.scene_id ||
              !!p.value.exception.instead),
        ),
    ) ?? [];
  const keep = useMutation({
    mutationFn: (target: string) => keepStoryDraft(projectId, target),
    onSuccess: async () => {
      await Promise.all([
        queryClient.invalidateQueries({
          queryKey: ["draft-library", projectId],
        }),
        queryClient.invalidateQueries({ queryKey: ["workspace", projectId] }),
        queryClient.invalidateQueries({
          queryKey: ["project-exports", projectId],
        }),
      ]);
    },
  });
  const waiting = runs.find((r) => r.id === id);
  function select(target: string) {
    setView("read");
    setComparisonId(undefined);
    onSelect(target);
  }
  return (
    <aside
      id="artifact-inspector"
      className={`artifact-inspector draft-reader ${isOpen ? "artifact-inspector--open" : ""}`}
      aria-label="Full story draft"
    >
      <header className="inspector-header">
        <div>
          <p className="panel-label">Full draft</p>
          <h2>{title}</h2>
        </div>
        <button type="button" className="text-button" onClick={onClose}>
          Close
        </button>
      </header>
      {shelf.isPending ? (
        <p className="draft-message">Loading drafts…</p>
      ) : shelf.error ? (
        <p role="alert">{shelf.error.message}</p>
      ) : !draft ? (
        <div className="draft-message" role="status">
          <p>
            {!id || waiting?.status === "succeeded"
              ? "The saved manuscript is unavailable."
              : waiting?.status === "failed"
                ? (waiting.failure_detail ??
                  waiting.error_message ??
                  "The rewrite failed.")
                : waiting?.status === "cancelled"
                  ? "The rewrite was stopped."
                  : waiting?.status === "paused"
                    ? "The rewrite is paused."
                    : "The rewrite is in production."}
          </p>
          {source && drafts.some((d) => d.run_id === source) && (
            <button
              className="secondary-action"
              onClick={() => {
                select(source);
              }}
            >
              Read source draft
            </button>
          )}
        </div>
      ) : (
        <>
          <div className="artifact-toolbar draft-toolbar">
            <label>
              Manuscript
              <select
                aria-label="Manuscript draft"
                value={draft.run_id}
                onChange={(e) => {
                  select(e.target.value);
                }}
              >
                {drafts.map((d) => (
                  <option key={d.run_id} value={d.run_id}>
                    {draftLabel(drafts, d.run_id)}
                    {d.from_revisited_blueprint ? " · Revisited blueprint" : ""}
                    {shelf.data.current_run_id === d.run_id ? " · Current" : ""}
                  </option>
                ))}
              </select>
            </label>
            {shelf.data.current_run_id !== id &&
              !draft.continuity_scenes?.length && (
                <button
                  className="text-button"
                  disabled={keep.isPending}
                  onClick={() => {
                    keep.mutate(draft.run_id);
                  }}
                >
                  Keep as current draft
                </button>
              )}
          </div>
          {keep.error && <p role="alert">{keep.error.message}</p>}
          {!!draft.continuity_scenes?.length && (
            <p className="draft-message" role="status">
              Story facts changed in scene {draft.continuity_scenes.join(", ")}.
              Request a rewrite to check continuity before keeping the result as
              current.
            </p>
          )}
          <div className="draft-actions" aria-label="Manuscript views">
            <button
              aria-pressed={view === "read"}
              onClick={() => {
                setView("read");
              }}
            >
              Read
            </button>
            {drafts.length > 1 && (
              <button
                aria-pressed={view === "compare"}
                onClick={() => {
                  setView("compare");
                }}
              >
                Compare drafts
              </button>
            )}
            {draft.can_rewrite && (
              <button
                aria-pressed={view === "rewrite"}
                onClick={() => {
                  setView("rewrite");
                }}
              >
                Request a rewrite
              </button>
            )}
            {manuscript.data?.can_revisit_blueprint && (
              <button
                aria-pressed={view === "branch"}
                onClick={() => {
                  setView("branch");
                }}
              >
                Revisit blueprint
              </button>
            )}
            {draft.can_rewrite && (
              <button
                aria-pressed={view === "preferences"}
                onClick={() => {
                  setView("preferences");
                }}
              >
                Creative preferences
              </button>
            )}
          </div>
          {draft.can_rewrite &&
            manuscript.data?.can_revisit_blueprint === false && (
              <small className="draft-message">
                The saved planning checkpoint is unavailable for this draft. You
                can still read it or request a manuscript rewrite.
              </small>
            )}
          <div
            hidden={
              (view === "rewrite" ||
                view === "branch" ||
                view === "preferences") &&
              !!manuscript.data
            }
            className="inspector-scroll draft-body"
            key={`${draft.run_id}/${view}`}
          >
            {draft.edit && draft.source_run_id && (
              <details className="draft-direction">
                <summary>
                  Your passage edit from{" "}
                  {draftLabel(drafts, draft.source_run_id)}
                </summary>
                <p>Original passage</p>
                <blockquote>{draft.edit.passage.quote}</blockquote>
                <p>Protected wording</p>
                <blockquote>{draft.edit.replacement}</blockquote>
              </details>
            )}
            {manuscript.data?.rewrite_result && (
              <ScopeResults result={manuscript.data.rewrite_result} />
            )}
            {!!manuscript.data?.applied_preferences?.length && (
              <details className="draft-direction">
                <summary>
                  Creative preferences used for this draft ·{" "}
                  {manuscript.data.applied_preferences.length}
                </summary>
                {manuscript.data.applied_preferences.map((p) => (
                  <div className="preference-item" key={p.id}>
                    <PreferenceDescription
                      pref={p}
                      scenes={manuscript.data.scenes}
                      drafts={drafts}
                    />
                  </div>
                ))}
              </details>
            )}
            {draft.from_revisited_blueprint && draft.source_run_id && (
              <p className="draft-direction">
                This direction began with{" "}
                {draftLabel(drafts, draft.source_run_id)}. Its production used
                the blueprint you approved on that branch.
              </p>
            )}
            {draft.source_run_id && draft.direction && (
              <details className="draft-direction">
                <summary>
                  Producer notes from {draftLabel(drafts, draft.source_run_id)}
                </summary>
                <ul>
                  {draft.direction.notes.map((n, i) => (
                    <li key={i}>
                      <strong>
                        {n.scene_number
                          ? `Scene ${String(n.scene_number)}`
                          : "Whole story"}
                      </strong>{" "}
                      ·{" "}
                      {n.passage
                        ? n.intent === "example"
                          ? "Example wording"
                          : "Passage note"
                        : ""}{" "}
                      {n.text}
                      {n.passage && <blockquote>{n.passage.quote}</blockquote>}
                    </li>
                  ))}
                </ul>
                {draft.direction.preserve && (
                  <p>Keep · {draft.direction.preserve}</p>
                )}
              </details>
            )}
            {view === "compare" ? (
              <>
                <label>
                  Compare {draftLabel(drafts, draft.run_id)} with{" "}
                  <select
                    aria-label="Comparison draft"
                    value={baseline}
                    onChange={(e) => {
                      setComparisonId(e.target.value);
                    }}
                  >
                    {drafts
                      .filter((d) => d.run_id !== id)
                      .map((d) => (
                        <option key={d.run_id} value={d.run_id}>
                          {draftLabel(drafts, d.run_id)}
                        </option>
                      ))}
                  </select>
                </label>
                {diff.isPending ? (
                  <p>Comparing drafts…</p>
                ) : diff.error ? (
                  <p role="alert">{diff.error.message}</p>
                ) : (
                  <>
                    <p>
                      {
                        diff.data.filter((s) => s.changed && !s.typography_only)
                          .length
                      }{" "}
                      of {diff.data.length} scenes changed.
                      {diff.data.some((s) => s.typography_only) &&
                        ` Typography only in ${String(diff.data.filter((s) => s.typography_only).length)}.`}
                    </p>
                    {diff.data.map((s, i) => (
                      <details
                        className="draft-change"
                        key={s.scene_id}
                        open={s.changed && !s.typography_only}
                      >
                        <summary>
                          {i + 1}. {s.after_title ?? s.before_title}
                          {s.typography_only
                            ? " · Typography only"
                            : s.changed
                              ? ""
                              : " · Unchanged"}
                        </summary>
                        {s.before_title &&
                          s.after_title &&
                          s.before_title !== s.after_title && (
                            <p>Earlier title · {s.before_title}</p>
                          )}
                        {s.blocks.map((b, j) =>
                          b.kind === "kept" ? (
                            <details key={j}>
                              <summary>Unchanged text</summary>
                              <p className="draft-prose">
                                {b.paragraphs.join("\n")}
                              </p>
                            </details>
                          ) : b.kind === "typography" ? null : (
                            <div
                              className={`draft-diff draft-diff--${b.kind}`}
                              key={j}
                            >
                              <strong>
                                {b.kind === "added" ? "Added" : "Removed"}
                              </strong>
                              {b.scope && (
                                <small className="draft-change-scope">
                                  {b.scope === "selected"
                                    ? "Selected passage"
                                    : b.scope === "outside"
                                      ? "Outside selected passages"
                                      : "At passage boundary"}
                                </small>
                              )}
                              <p className="draft-prose">
                                {b.paragraphs.join("\n")}
                              </p>
                            </div>
                          ),
                        )}
                        {s.blocks.some((b) => b.kind === "typography") && (
                          <details>
                            <summary>Typography only</summary>
                            {s.blocks
                              .filter((b) => b.kind === "typography")
                              .map((b, j) => (
                                <div key={j}>
                                  {b.scope === "selected" && (
                                    <small>Selected passage</small>
                                  )}
                                  <strong>Earlier wording</strong>
                                  <p className="draft-prose">
                                    {b.previous_paragraphs?.join("\n")}
                                  </p>
                                  <strong>Later wording</strong>
                                  <p className="draft-prose">
                                    {b.paragraphs.join("\n")}
                                  </p>
                                </div>
                              ))}
                          </details>
                        )}
                      </details>
                    ))}
                  </>
                )}
              </>
            ) : manuscript.isPending ? (
              <p>Opening manuscript…</p>
            ) : manuscript.error ? (
              <p role="alert">{manuscript.error.message}</p>
            ) : view === "read" ? (
              <PassageReader
                projectId={projectId}
                manuscript={manuscript.data}
                editable={draft.can_rewrite}
                onEdited={select}
              />
            ) : null}
          </div>
          {view === "preferences" && manuscript.data && (
            <div className="inspector-scroll draft-body">
              {preferences.error ? (
                <p role="alert">{preferences.error.message}</p>
              ) : !preferences.data ? (
                <p>Loading preferences…</p>
              ) : (
                <CreativePreferences
                  key={draft.run_id}
                  projectId={projectId}
                  manuscript={manuscript.data}
                  summary={draft}
                  drafts={drafts}
                  entries={preferences.data}
                />
              )}
            </div>
          )}
          {view === "branch" && manuscript.data?.can_revisit_blueprint && (
            <div className="inspector-scroll draft-body">
              <BranchForm
                key={draft.run_id}
                projectId={projectId}
                draftId={draft.run_id}
                label={draftLabel(drafts, draft.run_id)}
                keep={manuscript.data.suggested_keep ?? ""}
                openReviews={runs.filter(
                  (r) =>
                    r.workflow_name === "story_blueprint" &&
                    r.branch_source_draft_id === draft.run_id &&
                    ["pending", "running", "paused"].includes(r.status),
                )}
                onReview={async (id) => {
                  await queryClient.invalidateQueries({
                    queryKey: ["workspace", projectId],
                  });
                  onReview(id, draft.blueprint_version_id);
                }}
              />
            </div>
          )}
          {draft.can_rewrite && manuscript.data && (
            <div
              key={draft.run_id}
              hidden={view !== "rewrite"}
              className="inspector-scroll draft-body"
            >
              <RewriteForm
                projectId={projectId}
                draftId={draft.run_id}
                label={draftLabel(drafts, draft.run_id)}
                scenes={manuscript.data.scenes}
                savedNotes={manuscript.data.saved_notes ?? []}
                preferences={applicable}
                drafts={drafts}
                defaultNotes={
                  preferences.data
                    ? (manuscript.data.saved_notes ?? []).filter(
                        (n) =>
                          !preferences.data.some(
                            (p) =>
                              p.source_draft_id === draft.run_id &&
                              p.source_note_id === n.id,
                          ),
                      )
                    : []
                }
                preferenceError={preferences.error?.message}
                onPreferences={() => {
                  setView("preferences");
                }}
                onQueued={async (newId) => {
                  await queryClient.invalidateQueries({
                    queryKey: ["workspace", projectId],
                  });
                  select(newId);
                }}
              />
            </div>
          )}
        </>
      )}
    </aside>
  );
}

function BranchForm({
  projectId,
  draftId,
  label,
  keep,
  openReviews,
  onReview,
}: {
  projectId: string;
  draftId: string;
  label: string;
  keep: string;
  openReviews: WorkspaceRun[];
  onReview: (id: string) => Promise<void>;
}) {
  const [preserve, setPreserve] = useState(keep);
  const last = useRef<{ id: string; keep: string } | null>(null);
  const open = useMutation({
    mutationFn: () => {
      if (last.current?.keep !== preserve)
        last.current = { id: crypto.randomUUID(), keep: preserve };
      return openBlueprintBranch(projectId, draftId, last.current.id, preserve);
    },
    onSuccess: onReview,
  });
  return (
    <form
      className="rewrite-form"
      onSubmit={(e) => {
        e.preventDefault();
        if (!open.isPending) open.mutate();
      }}
    >
      <h3>Revisit the blueprint from {label}</h3>
      <p>
        Open a separate working blueprint to edit or revise. Opening it uses no
        model calls. Your current manuscript and exports stay as they are.
      </p>
      {openReviews.map((r, i) => (
        <button
          type="button"
          className="secondary-action"
          key={r.id}
          onClick={() => void onReview(r.id)}
        >
          Resume working blueprint
          {openReviews.length > 1 ? ` ${String(openReviews.length - i)}` : ""}
        </button>
      ))}
      <p>
        At approval you can review the production scope, widen it, or keep the
        full redraft. Production checks the new story bible in scene order.
        Protected wording carries over in scenes that remain in the plan.
        Production uses the creative preferences active when it starts.
      </p>
      <label>
        What should this direction keep? (optional)
        <textarea
          maxLength={1000}
          rows={2}
          value={preserve}
          disabled={open.isPending}
          onChange={(e) => {
            setPreserve(e.target.value);
          }}
        />
      </label>
      <button
        className="primary-action"
        disabled={open.isPending}
        type="submit"
      >
        {open.isPending
          ? "Opening…"
          : openReviews.length
            ? "Open another working blueprint"
            : "Open working blueprint"}
      </button>
      {open.error && <p role="alert">{open.error.message}</p>}
    </form>
  );
}

function RewriteForm({
  projectId,
  draftId,
  label,
  scenes,
  savedNotes,
  preferences,
  drafts,
  defaultNotes,
  preferenceError,
  onPreferences,
  onQueued,
}: {
  projectId: string;
  draftId: string;
  label: string;
  scenes: DraftScene[];
  savedNotes: SavedPassageNote[];
  preferences: CreativePreference[];
  drafts: DraftSummary[];
  defaultNotes: SavedPassageNote[];
  preferenceError?: string;
  onPreferences: () => void;
  onQueued: (id: string) => Promise<void>;
}) {
  const [typedNotes, setNotes] = useState<ProducerNote[]>([]);
  const [onlyPreferences, setOnlyPreferences] = useState(false);
  const onlySaved = onlyPreferences && preferences.length > 0;
  const [chosenIds, setChosenIds] = useState<string[]>();
  const choices =
    chosenIds ??
    defaultNotes.slice(0, 3 - typedNotes.length).map((item) => item.id);
  const chosen = savedNotes.filter((item) => choices.includes(item.id));
  const notes =
    typedNotes.length || chosen.length ? typedNotes : [{ text: "" }];
  const allNotes = [...chosen.map((item) => item.note), ...notes];
  const [preserve, setPreserve] = useState("");
  const [scope, setScope] = useState<ScopeOptions>({
    impact: "story",
    widen: [],
  });
  const request: RewriteRequest = {
    notes: onlySaved
      ? []
      : allNotes.map((n) => ({ ...n, text: n.text.trim() })),
    ...(onlySaved && { preferences_only: true }),
    preserve: preserve.trim() || null,
    scope,
  };
  const preview = useMutation({
    mutationFn: (body: RewriteRequest) =>
      fetchRewriteScope(projectId, draftId, body),
  });
  const current =
    JSON.stringify(preview.variables) === JSON.stringify(request)
      ? preview.data
      : undefined;
  const lastRequest = useRef<{ body: string; id: string } | null>(null);
  const submit = useMutation({
    mutationFn: (direction: RewriteRequest) => {
      const body = JSON.stringify(direction);
      if (lastRequest.current?.body !== body)
        lastRequest.current = { body, id: crypto.randomUUID() };
      return requestStoryRewrite(
        projectId,
        draftId,
        lastRequest.current.id,
        direction,
      );
    },
    onSuccess: onQueued,
  });
  function update(i: number, n: ProducerNote) {
    setNotes(notes.map((old, index) => (index === i ? n : old)));
  }
  return (
    <form
      className="rewrite-form"
      onSubmit={(e) => {
        e.preventDefault();
        if (
          (onlySaved || allNotes.every((n) => n.text.trim())) &&
          !submit.isPending
        ) {
          if (current) submit.mutate({ ...request, preview_key: current.key });
          else preview.mutate(request);
        }
      }}
    >
      <h3>Rewrite {label}</h3>
      <p>
        Give up to three focused notes, then preview which scenes need work.
        Previewing uses no model calls.
      </p>
      <fieldset disabled={submit.isPending}>
        {preferenceError && <p role="alert">{preferenceError}</p>}
        {preferences.length > 0 && (
          <details>
            <summary>
              Saved preferences for this rewrite · {preferences.length}
            </summary>
            <ul>
              {preferences.map((p) => (
                <li key={p.id}>
                  <PreferenceDescription
                    pref={p}
                    scenes={scenes}
                    drafts={drafts}
                  />
                </li>
              ))}
            </ul>
            <button
              type="button"
              className="text-button"
              onClick={onPreferences}
            >
              Review scopes and exceptions
            </button>
          </details>
        )}
        {preferences.length > 0 && (
          <label>
            <span>
              <input
                type="checkbox"
                checked={onlySaved}
                onChange={(e) => {
                  setOnlyPreferences(e.target.checked);
                }}
              />{" "}
              Use saved preferences without adding a rewrite note
            </span>
          </label>
        )}
        {!onlySaved && (
          <>
            {!!savedNotes.length && (
              <fieldset className="saved-passage-notes">
                <legend>Saved passage notes and examples</legend>
                {savedNotes.map(({ id, note }) => (
                  <label key={id}>
                    <span>
                      <input
                        type="checkbox"
                        checked={choices.includes(id)}
                        disabled={
                          !choices.includes(id) &&
                          typedNotes.length + chosen.length >= 3
                        }
                        onChange={(e) => {
                          setChosenIds(
                            e.target.checked
                              ? [...choices, id]
                              : choices.filter((choice) => choice !== id),
                          );
                        }}
                      />
                      {note.intent === "example" ? "Example" : "Revision note"}{" "}
                      · Scene {note.scene_number}
                    </span>
                    <q>{note.passage?.quote}</q>
                    <span>{note.text}</span>
                  </label>
                ))}
              </fieldset>
            )}
            {notes.map((n, i) => (
              <div key={i} className="rewrite-note">
                <label>
                  Note {i + 1}
                  <select
                    aria-label={`Scope for note ${String(i + 1)}`}
                    value={n.scene_number ?? ""}
                    onChange={(e) => {
                      update(i, {
                        ...n,
                        scene_number: e.target.value
                          ? Number(e.target.value)
                          : null,
                      });
                    }}
                  >
                    <option value="">Whole story</option>
                    {scenes.map((s) => (
                      <option key={s.scene_number} value={s.scene_number}>
                        {s.scene_number}. {s.title}
                      </option>
                    ))}
                  </select>
                </label>
                <textarea
                  aria-label={`Producer note ${String(i + 1)}`}
                  rows={3}
                  required
                  maxLength={1000}
                  value={n.text}
                  onChange={(e) => {
                    update(i, { ...n, text: e.target.value });
                  }}
                />
                {(notes.length > 1 || chosen.length > 0) && (
                  <button
                    type="button"
                    className="text-button"
                    onClick={() => {
                      setNotes(notes.filter((_, index) => index !== i));
                    }}
                  >
                    Remove note {i + 1}
                  </button>
                )}
              </div>
            ))}
            {allNotes.length < 3 && (
              <button
                type="button"
                className="text-button"
                onClick={() => {
                  setNotes([...notes, { text: "" }]);
                }}
              >
                Add another note
              </button>
            )}
          </>
        )}
        <label>
          What should the writer keep? (optional)
          <textarea
            rows={2}
            maxLength={1000}
            value={preserve}
            onChange={(e) => {
              setPreserve(e.target.value);
            }}
          />
        </label>
        <ScopeFields options={scope} onChange={setScope} scenes={scenes} />
        {current && (
          <>
            <h4>Planned scenes</h4>
            <ScopeRows plan={current} />
            <p>
              A continuity check uses the saved prose first. If it needs repair,
              the writer can revise it.
            </p>
          </>
        )}
        {preview.error && <p role="alert">{preview.error.message}</p>}
        {current && submit.error && (
          <button
            type="button"
            onClick={() => {
              preview.mutate(request);
            }}
          >
            Refresh scope
          </button>
        )}
        <button
          className="primary-action"
          type="submit"
          disabled={
            (!onlySaved && allNotes.some((n) => !n.text.trim())) ||
            submit.isPending ||
            preview.isPending
          }
        >
          {submit.isPending
            ? "Requesting…"
            : preview.isPending
              ? "Previewing…"
              : current
                ? "Start rewrite"
                : "Preview rewrite scope"}
        </button>
      </fieldset>
      {submit.error && <p role="alert">{submit.error.message}</p>}
    </form>
  );
}

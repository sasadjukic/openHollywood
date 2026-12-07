import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import type {
  CreativePreference,
  DraftScene,
  DraftSummary,
  PreferenceChange,
  PreferenceValue,
  StoryDraft,
} from "@open-hollywood/contracts";
import { changeCreativePreference, fetchStoryDraft } from "../api";

function sceneName(scenes: DraftScene[], id: string) {
  const scene = scenes.find((s) => s.scene_id === id);
  return scene
    ? `Scene ${String(scene.scene_number)} · ${scene.title}`
    : `Scene absent from this draft (${id})`;
}

export function PreferenceDescription({
  pref,
  scenes,
  drafts,
}: {
  pref: CreativePreference;
  scenes: DraftScene[];
  drafts: DraftSummary[];
}) {
  const v = pref.value;
  const source = drafts.findIndex((d) => d.run_id === pref.source_draft_id);
  const origin =
    source >= 0 ? `Draft ${String(source + 1)}` : "the source draft";
  return (
    <>
      <strong>{v.text}</strong>
      <p className="preference-meta">
        v{pref.version} ·{" "}
        {v.scope === "branch"
          ? `Branch from ${origin}`
          : `This story · Saved from ${origin}`}
        {v.scene_id && ` · ${sceneName(scenes, v.scene_id)}`}
        {v.retired && " · Retired"}
      </p>
      {v.exception && (
        <p>
          <b>Exception · {sceneName(scenes, v.exception.scene_id)}</b>
          <br />
          {v.exception.instead ?? "Skip this preference in this scene."}
        </p>
      )}
      {v.example && (
        <p>
          <b>
            {v.example.kind === "follow"
              ? "Follow this example"
              : "Avoid this example"}
          </b>
          <br />
          <q>{v.example.wording}</q>
          <br />
          {v.example.reason}
        </p>
      )}
    </>
  );
}

interface Editor {
  id: string;
  expected: number;
  value: PreferenceValue;
  sourceNote?: string | null;
}

function SourceNote({
  projectId,
  draftId,
  noteId,
}: {
  projectId: string;
  draftId: string;
  noteId: string;
}) {
  const [open, setOpen] = useState(false);
  const source = useQuery({
    queryKey: ["manuscript", projectId, draftId],
    enabled: open,
    queryFn: () => fetchStoryDraft(projectId, draftId),
  });
  const note = source.data?.saved_notes?.find((n) => n.id === noteId)?.note;
  return (
    <details
      onToggle={(e) => {
        setOpen(e.currentTarget.open);
      }}
    >
      <summary>Original passage and note</summary>
      {open &&
        (source.error ? (
          <p role="alert">{source.error.message}</p>
        ) : source.isPending ? (
          <p>Loading source passage…</p>
        ) : note ? (
          <>
            <blockquote>{note.passage?.quote}</blockquote>
            <p>
              {note.intent === "example" ? "Example" : "Note"} from scene{" "}
              {note.scene_number} · {note.text}
            </p>
          </>
        ) : (
          <p>The original note is unavailable.</p>
        ))}
    </details>
  );
}

const blank: PreferenceValue = { text: "", scope: "story" };

export function CreativePreferences({
  projectId,
  manuscript,
  summary,
  drafts,
  entries,
}: {
  projectId: string;
  manuscript: StoryDraft;
  summary: DraftSummary;
  drafts: DraftSummary[];
  entries: CreativePreference[];
}) {
  const cache = useQueryClient();
  const [editor, setEditor] = useState<Editor | null>(null);
  const [message, setMessage] = useState("");
  const save = useMutation({
    mutationFn: ({ id, change }: { id: string; change: PreferenceChange }) =>
      changeCreativePreference(projectId, manuscript.run_id, id, change),
    onSuccess: async (saved) => {
      await cache.invalidateQueries({
        queryKey: ["creative-preferences", projectId],
      });
      setEditor(null);
      setMessage(
        saved.value.retired
          ? "Retired for future drafts."
          : "Saved for future drafts.",
      );
    },
    onError: () =>
      void cache.invalidateQueries({
        queryKey: ["creative-preferences", projectId],
      }),
  });
  function open(pref?: CreativePreference) {
    save.reset();
    setMessage("");
    setEditor(
      pref
        ? {
            id: pref.id,
            expected: pref.version,
            value: pref.value,
            sourceNote: pref.source_note_id,
          }
        : { id: crypto.randomUUID(), expected: 0, value: blank },
    );
  }
  function patch(update: Partial<PreferenceValue>) {
    setEditor((e) => e && { ...e, value: { ...e.value, ...update } });
  }
  const seeds = [
    ...(manuscript.saved_notes ?? []).map((n) => ({ note: n.note, id: n.id })),
    ...(summary.direction?.notes ?? []).map((note) => ({ note, id: null })),
  ];
  const options = manuscript.scenes.map((s) => (
    <option key={s.scene_id} value={s.scene_id}>
      {sceneName(manuscript.scenes, s.scene_id)}
    </option>
  ));
  const v = editor?.value;
  const exception = v?.exception;
  const example = v?.example;
  const card = (p: CreativePreference) => (
    <div className="preference-item" key={p.id}>
      <PreferenceDescription
        pref={p}
        scenes={manuscript.scenes}
        drafts={drafts}
      />
      {p.source_note_id && (
        <SourceNote
          projectId={projectId}
          draftId={p.source_draft_id}
          noteId={p.source_note_id}
        />
      )}
      <div className="passage-actions">
        <button
          type="button"
          className="text-button"
          disabled={!!editor || save.isPending}
          onClick={() => {
            open(p);
          }}
        >
          Edit preference
        </button>
        <button
          type="button"
          className="text-button"
          disabled={!!editor || save.isPending}
          onClick={() => {
            setMessage("");
            save.mutate({
              id: p.id,
              change: {
                expected_version: p.version,
                source_note_id: p.source_note_id,
                value: { ...p.value, retired: !p.value.retired },
              },
            });
          }}
        >
          {p.value.retired ? "Restore" : "Retire"}
        </button>
      </div>
    </div>
  );
  return (
    <section
      aria-label="Manage creative preferences"
      className="creative-preferences"
    >
      <h3>Creative preferences</h3>
      <p>
        Remember up to six craft notes for this story. They guide future writing
        passes. A new rewrite instruction takes priority. Saving a preference
        uses no model calls.
      </p>
      {!editor && (
        <button
          className="secondary-action"
          onClick={() => {
            open();
          }}
        >
          Remember a preference
        </button>
      )}
      {editor && v && (
        <form
          className="rewrite-form"
          onSubmit={(e) => {
            e.preventDefault();
            if (!save.isPending)
              save.mutate({
                id: editor.id,
                change: {
                  expected_version: editor.expected,
                  source_note_id: editor.sourceNote,
                  value: v,
                },
              });
          }}
        >
          <fieldset disabled={save.isPending}>
            <legend>
              {editor.expected ? "Edit preference" : "New preference"}
            </legend>
            {!editor.expected && seeds.length > 0 && (
              <label>
                Start from a note (optional)
                <select
                  defaultValue=""
                  onChange={(e) => {
                    const seed = seeds[Number(e.target.value)];
                    if (!seed) return;
                    const scene = manuscript.scenes.find(
                      (s) => s.scene_number === seed.note.scene_number,
                    );
                    setEditor({
                      ...editor,
                      sourceNote: seed.id,
                      value: {
                        ...blank,
                        text:
                          seed.note.intent === "example" ? "" : seed.note.text,
                        example:
                          seed.note.intent === "example"
                            ? {
                                kind: "follow",
                                wording: seed.note.text,
                                reason: "",
                              }
                            : null,
                        scene_id: scene?.scene_id,
                      },
                    });
                  }}
                >
                  <option value="" disabled>
                    Choose a saved note
                  </option>
                  {seeds.map((s, i) => (
                    <option key={i} value={i}>
                      {s.note.text}
                    </option>
                  ))}
                </select>
              </label>
            )}
            <label>
              Preference
              <textarea
                aria-label="Preference"
                required
                maxLength={360}
                value={v.text}
                rows={3}
                onChange={(e) => {
                  patch({ text: e.target.value });
                }}
              />
            </label>
            {v.text.length > 360 && (
              <small>
                Shorten the saved note to 360 characters for the writer.
              </small>
            )}
            <label>
              Use on
              <select
                value={v.scope}
                onChange={(e) => {
                  patch({
                    scope: e.target.value === "branch" ? "branch" : "story",
                  });
                }}
              >
                <option value="story">All drafts of this story</option>
                <option value="branch">Source draft and its descendants</option>
              </select>
            </label>
            <label>
              Apply in
              <select
                value={v.scene_id ?? ""}
                onChange={(e) => {
                  patch({ scene_id: e.target.value || null, exception: null });
                }}
              >
                <option value="">All scenes</option>
                {options}
              </select>
            </label>
            {!v.scene_id && (
              <label>
                Exception for one scene
                <select
                  value={v.exception?.scene_id ?? ""}
                  onChange={(e) => {
                    patch({
                      exception: e.target.value
                        ? { scene_id: e.target.value, instead: null }
                        : null,
                    });
                  }}
                >
                  <option value="">No exception</option>
                  {options}
                </select>
              </label>
            )}
            {exception && (
              <label>
                Use instead in this scene (leave blank to skip)
                <textarea
                  rows={2}
                  maxLength={360}
                  value={exception.instead ?? ""}
                  onChange={(e) => {
                    patch({
                      exception: {
                        scene_id: exception.scene_id,
                        instead: e.target.value || null,
                      },
                    });
                  }}
                />
              </label>
            )}
            <label>
              Example (optional)
              <select
                value={v.example?.kind ?? ""}
                onChange={(e) => {
                  patch({
                    example: e.target.value
                      ? {
                          kind: e.target.value === "avoid" ? "avoid" : "follow",
                          wording: v.example?.wording ?? "",
                          reason: v.example?.reason ?? "",
                        }
                      : null,
                  });
                }}
              >
                <option value="">No example</option>
                <option value="follow">Follow this example</option>
                <option value="avoid">Avoid this example</option>
              </select>
            </label>
            {example && (
              <>
                <label>
                  Example wording
                  <textarea
                    required
                    maxLength={240}
                    value={example.wording}
                    onChange={(e) => {
                      patch({
                        example: { ...example, wording: e.target.value },
                      });
                    }}
                  />
                </label>
                <label>
                  Why this example matters
                  <textarea
                    required
                    maxLength={240}
                    value={example.reason}
                    onChange={(e) => {
                      patch({
                        example: { ...example, reason: e.target.value },
                      });
                    }}
                  />
                </label>
                {example.wording.length > 240 && (
                  <small>Choose up to 240 characters from the example.</small>
                )}
              </>
            )}
            <div className="passage-actions">
              <button
                type="button"
                className="secondary-action"
                onClick={() => {
                  setEditor(null);
                  save.reset();
                }}
              >
                Cancel
              </button>
              <button
                className="primary-action"
                disabled={
                  !v.text.trim() ||
                  v.text.length > 360 ||
                  (!!v.example &&
                    (!v.example.wording.trim() ||
                      v.example.wording.length > 240 ||
                      !v.example.reason.trim()))
                }
              >
                Save preference
              </button>
            </div>
          </fieldset>
        </form>
      )}
      {save.error && <p role="alert">{save.error.message}</p>}
      {message && <p role="status">{message}</p>}
      <h4>Active for this story or branch</h4>
      {entries.filter((p) => !p.value.retired).length > 1 && (
        <small>
          Newest change first. If saved preferences disagree, the newer one
          takes priority.
        </small>
      )}
      {entries.filter((p) => !p.value.retired).length ? (
        entries.filter((p) => !p.value.retired).map(card)
      ) : (
        <p>No active preferences here yet.</p>
      )}
      {entries.some((p) => p.value.retired) && (
        <details>
          <summary>Retired preferences</summary>
          {entries.filter((p) => p.value.retired).map(card)}
        </details>
      )}
    </section>
  );
}

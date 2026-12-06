import { useEffect, useRef, useState } from "react";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import type { PassageAnchor, StoryDraft } from "@open-hollywood/contracts";
import { saveDraftPassageEdit, saveDraftPassageNote } from "../api";

type Mode = "note" | "edit" | "example";
const actions: Record<Mode, string> = {
  note: "Add a revision note",
  edit: "Keep my wording",
  example: "Use this as an example",
};
interface SelectionTarget {
  passage: PassageAnchor;
  sceneNumber: number;
}

export function PassageReader({
  projectId,
  manuscript,
  editable,
  onEdited,
}: {
  projectId: string;
  manuscript: StoryDraft;
  editable: boolean;
  onEdited: (runId: string) => void;
}) {
  const body = useRef<HTMLDivElement>(null);
  const [target, setTarget] = useState<SelectionTarget | null>(null);
  const [editor, setEditor] = useState<{
    mode: Mode;
    target: SelectionTarget;
  } | null>(null);
  const [notice, setNotice] = useState("");
  const cache = useQueryClient();
  useEffect(() => {
    if (!editable || editor) return;
    const container = body.current;
    let dragging = false;
    function startDrag(event: PointerEvent) {
      dragging =
        event.pointerType === "mouse" &&
        event.target instanceof Element &&
        !!event.target.closest("[data-scene-version]");
    }
    function finishDrag() {
      if (!dragging) return;
      dragging = false;
      capture();
    }
    function capture() {
      if (dragging) return;
      const selection = document.getSelection();
      if (!selection?.rangeCount || selection.isCollapsed) return;
      const range = selection.getRangeAt(0);
      function proseFor(node: Node) {
        const el = node instanceof Element ? node : node.parentElement;
        return el?.closest<HTMLElement>("[data-scene-version]");
      }
      const prose = proseFor(range.startContainer);
      if (
        !prose ||
        !body.current?.contains(prose) ||
        prose !== proseFor(range.endContainer)
      ) {
        setTarget(null);
        return;
      }
      const quote = range.toString();
      if (!quote.trim()) {
        setTarget(null);
        return;
      }
      const scene = manuscript.scenes.find(
        (s) => s.version_id === prose.dataset.sceneVersion,
      );
      if (!scene) return;
      const prefix = range.cloneRange();
      prefix.selectNodeContents(prose);
      prefix.setEnd(range.startContainer, range.startOffset);
      const start = Array.from(prefix.toString()).length;
      setNotice("");
      setTarget({
        sceneNumber: scene.scene_number,
        passage: {
          draft_id: manuscript.run_id,
          scene_version_id: scene.version_id,
          start,
          end: start + Array.from(quote).length,
          quote,
        },
      });
    }
    document.addEventListener("selectionchange", capture);
    container?.addEventListener("pointerdown", startDrag);
    document.addEventListener("pointerup", finishDrag);
    document.addEventListener("pointercancel", finishDrag);
    return () => {
      document.removeEventListener("selectionchange", capture);
      container?.removeEventListener("pointerdown", startDrag);
      document.removeEventListener("pointerup", finishDrag);
      document.removeEventListener("pointercancel", finishDrag);
    };
  }, [editable, editor, manuscript]);

  return (
    <div ref={body}>
      {editable && (
        <div className="passage-tools">
          {target ? (
            <div
              className="passage-actions"
              aria-label="Selected passage actions"
            >
              {(Object.keys(actions) as Mode[]).map((mode) => (
                <button
                  key={mode}
                  type="button"
                  className="text-button"
                  onClick={() => {
                    setEditor({ mode, target });
                  }}
                >
                  {actions[mode]}
                </button>
              ))}
            </div>
          ) : (
            <p role="status">
              {notice ||
                "Select text within one scene to edit it or leave direction for a rewrite."}
            </p>
          )}
        </div>
      )}
      {manuscript.scenes.map((scene) => (
        <section key={scene.version_id} className="draft-scene">
          <h3>
            {scene.scene_number}. {scene.title}
          </h3>
          <div
            className="draft-prose"
            data-scene-version={scene.version_id}
            onPointerUp={() => {
              if (document.getSelection()?.isCollapsed) setTarget(null);
            }}
          >
            {scene.prose}
          </div>
        </section>
      ))}
      {editor && (
        <PassageDialog
          mode={editor.mode}
          target={editor.target}
          projectId={projectId}
          onClose={() => {
            setEditor(null);
          }}
          onSaved={async (runId) => {
            if (runId) {
              await Promise.all([
                cache.invalidateQueries({
                  queryKey: ["draft-library", projectId],
                }),
                cache.invalidateQueries({ queryKey: ["workspace", projectId] }),
              ]);
              onEdited(runId);
            } else {
              await cache.invalidateQueries({
                queryKey: ["manuscript", projectId, manuscript.run_id],
              });
              setNotice(
                "Saved for this draft. Select another passage or choose Request a rewrite.",
              );
            }
            document.getSelection()?.removeAllRanges();
            setTarget(null);
            setEditor(null);
          }}
        />
      )}
    </div>
  );
}

function PassageDialog({
  mode,
  target,
  projectId,
  onSaved,
  onClose,
}: {
  mode: Mode;
  target: SelectionTarget;
  projectId: string;
  onSaved: (runId: string | null) => Promise<void>;
  onClose: () => void;
}) {
  const dialog = useRef<HTMLDialogElement>(null);
  const [text, setText] = useState(mode === "edit" ? target.passage.quote : "");
  const [fact, setFact] = useState(false);
  const last = useRef<{ body: string; id: string } | null>(null);
  useEffect(() => {
    const el = dialog.current;
    el?.showModal();
    return () => el?.close();
  }, []);
  const save = useMutation({
    mutationFn: async () => {
      const key = JSON.stringify([text, fact]);
      if (last.current?.body !== key)
        last.current = { body: key, id: crypto.randomUUID() };
      const { passage, sceneNumber } = target;
      if (mode === "edit")
        return saveDraftPassageEdit(
          projectId,
          passage.draft_id,
          last.current.id,
          { passage, replacement: text, changes_fact: fact },
        );
      await saveDraftPassageNote(projectId, passage.draft_id, last.current.id, {
        passage,
        scene_number: sceneNumber,
        intent: mode,
        text,
      });
      return null;
    },
    onSuccess: onSaved,
  });
  return (
    <dialog
      ref={dialog}
      className="passage-dialog"
      aria-labelledby="passage-dialog-title"
      onCancel={(e) => {
        e.preventDefault();
        if (!save.isPending) onClose();
      }}
    >
      <form
        onSubmit={(e) => {
          e.preventDefault();
          if (!save.isPending) save.mutate();
        }}
      >
        <h3 id="passage-dialog-title">{actions[mode]}</h3>
        <p>Selected in scene {target.sceneNumber}</p>
        <blockquote>{target.passage.quote}</blockquote>
        <label>
          {mode === "edit"
            ? "Your exact wording"
            : mode === "example"
              ? "Example wording for the writer"
              : "Revision note"}
          <textarea
            autoFocus
            required
            rows={4}
            value={text}
            maxLength={mode === "edit" ? undefined : 1000}
            onChange={(e) => {
              setText(e.target.value);
            }}
          />
        </label>
        {mode === "edit" && (
          <label className="passage-fact">
            <input
              type="checkbox"
              checked={fact}
              onChange={(e) => {
                setFact(e.target.checked);
              }}
            />
            Changes a story fact
          </label>
        )}
        <p>
          {mode === "edit"
            ? fact
              ? "A rewrite will need to check this change for continuity before you can keep the draft as current."
              : "Save a separate draft immediately. Future rewrites will preserve your wording."
            : "Save this direction now and choose it when you request a rewrite."}
        </p>
        {save.error && <p role="alert">{save.error.message}</p>}
        <div className="passage-actions">
          <button type="button" disabled={save.isPending} onClick={onClose}>
            Cancel
          </button>
          <button
            type="submit"
            disabled={
              save.isPending ||
              !text.trim() ||
              (mode === "edit" && text === target.passage.quote)
            }
          >
            {mode === "edit"
              ? "Save edited draft"
              : mode === "example"
                ? "Save example"
                : "Save note"}
          </button>
        </div>
      </form>
    </dialog>
  );
}

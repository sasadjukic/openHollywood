import type { PlanningField, PlanningValue } from "@open-hollywood/contracts";
import { type PlanningEditor, type PlanningItem } from "../planning";

function label(key: string) {
  return key.replaceAll("_", " ").replace(/^./, (c) => c.toUpperCase());
}
function parsed(text: string, value: unknown, field: string): PlanningValue {
  if (Array.isArray(value))
    return text
      .split("\n")
      .map((line) => line.trim())
      .filter(Boolean);
  if (typeof value === "number") return Number(text);
  if (typeof value === "boolean") return text === "true";
  if (
    (value === null ||
      field === "point_of_view_character_id" ||
      field === "location_id") &&
    !text.trim()
  )
    return null;
  return text.trim();
}

export function PlanningFieldRow({
  target,
  value,
  editor,
}: {
  target: PlanningField;
  value: unknown;
  editor?: PlanningEditor;
}) {
  const name = label(target.field);
  const text = Array.isArray(value)
    ? value.join("\n")
    : typeof value === "string" ||
        typeof value === "number" ||
        typeof value === "boolean"
      ? String(value)
      : "";
  const draft = editor?.draft;
  const editing =
    !!draft &&
    draft.target.section === target.section &&
    draft.target.item_id === target.item_id &&
    draft.target.field === target.field;
  const editable =
    editor && !["id", "sequence", "scene_number"].includes(target.field);
  const referenceSection = target.field.includes("character_id")
    ? "characters"
    : target.field.includes("location_id")
      ? "locations"
      : target.field.includes("beat_id")
        ? "beats"
        : null;
  const choices =
    editor?.items.filter((item) => item.section === referenceSection) ?? [];
  return (
    <section className="planning-field">
      <p className="eyebrow">{name}</p>
      {editable && editing ? (
        <form
          className="logline-form"
          onSubmit={(event) => {
            event.preventDefault();
            editor.save(target, parsed(draft.text, value, target.field));
          }}
        >
          {referenceSection && Array.isArray(value) ? (
            <fieldset className="planning-options">
              <legend>{name}</legend>
              {choices.map((item) => {
                const ids = draft.text.split("\n").filter(Boolean);
                return (
                  <label key={item.id}>
                    <input
                      type="checkbox"
                      checked={ids.includes(item.id)}
                      disabled={editor.busy}
                      onChange={(event) => {
                        editor.change(
                          target,
                          (event.target.checked
                            ? [...ids, item.id]
                            : ids.filter((id) => id !== item.id)
                          ).join("\n"),
                        );
                      }}
                    />
                    {item.title} <small>{item.id}</small>
                  </label>
                );
              })}
            </fieldset>
          ) : typeof value === "boolean" || referenceSection ? (
            <select
              aria-label={`Edit ${name}`}
              autoFocus
              disabled={editor.busy}
              value={draft.text}
              onChange={(event) => {
                editor.change(target, event.target.value);
              }}
            >
              {typeof value === "boolean" ? (
                <>
                  <option value="true">Yes</option>
                  <option value="false">No</option>
                </>
              ) : (
                <>
                  {(target.field === "point_of_view_character_id" ||
                    target.section === "beats") && (
                    <option value="">None</option>
                  )}
                  {choices.map((item) => (
                    <option key={item.id} value={item.id}>
                      {item.title} ({item.id})
                    </option>
                  ))}
                </>
              )}
            </select>
          ) : (
            <>
              {Array.isArray(value) && <p>One entry per line.</p>}
              {typeof value === "number" ? (
                <input
                  type="number"
                  min={1}
                  step={1}
                  required
                  aria-label={`Edit ${name}`}
                  autoFocus
                  value={draft.text}
                  disabled={editor.busy}
                  onChange={(event) => {
                    editor.change(target, event.target.value);
                  }}
                />
              ) : (
                <textarea
                  aria-label={`Edit ${name}`}
                  autoFocus
                  rows={3}
                  value={draft.text}
                  disabled={editor.busy}
                  onChange={(event) => {
                    editor.change(target, event.target.value);
                  }}
                />
              )}
            </>
          )}
          <div className="decision-actions">
            <button
              type="submit"
              className="primary-action"
              disabled={editor.busy || draft.text === text}
            >
              Save
            </button>
            <button
              type="button"
              className="secondary-action"
              disabled={editor.busy}
              onClick={() => {
                editor.change(target, null);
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
      ) : editable ? (
        <button
          type="button"
          className="planning-value"
          aria-label={`Edit ${name}: ${text}`}
          disabled={editor.busy || !!draft}
          onClick={() => {
            editor.change(target, text);
          }}
        >
          {text || "None"} <span aria-hidden="true">Edit</span>
        </button>
      ) : (
        <p className="planning-value">{text || "None"}</p>
      )}
    </section>
  );
}

export function PlanningFields({
  item,
  editor,
}: {
  item: PlanningItem;
  editor?: PlanningEditor;
}) {
  return (
    <div className="planning-fields">
      {Object.entries(item.content).map(([field, value]) => (
        <PlanningFieldRow
          key={field}
          target={{
            section: item.section,
            item_id: item.section === "world_summary" ? undefined : item.id,
            field,
          }}
          value={value}
          editor={editor}
        />
      ))}
      {editor && (
        <button
          type="button"
          className="text-button planning-note"
          disabled={editor.busy || !!editor.draft}
          onClick={() => {
            editor.note(item);
          }}
        >
          Add a revision note
        </button>
      )}
    </div>
  );
}

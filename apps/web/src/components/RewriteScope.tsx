import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import type {
  RewriteResult,
  ScopeOptions,
  ScopePreview,
} from "@open-hollywood/contracts";
import { fetchBranchScope } from "../api";

const actions = {
  carry: "Carry forward",
  check: "Check continuity",
  rewrite: "Rewrite",
};
interface Scene {
  scene_id: string;
  scene_number: number;
  title: string;
}

export function ScopeFields({
  options,
  scenes,
  onChange,
}: {
  options: ScopeOptions;
  scenes: Scene[];
  onChange: (o: ScopeOptions) => void;
}) {
  const widened = options.widen ?? [];
  return (
    <fieldset className="scope-fields">
      <legend>Production scope</legend>
      <label>
        What kind of change is this?
        <select
          value={options.impact}
          onChange={(e) => {
            const value = e.target.value;
            onChange({
              ...options,
              impact:
                value === "full"
                  ? "full"
                  : value === "wording"
                    ? "wording"
                    : "story",
            });
          }}
        >
          <option value="story">
            Story facts, knowledge, motivation or setup
          </option>
          <option value="wording">Local wording or dialogue only</option>
          <option value="full">Full redraft</option>
        </select>
      </label>
      {options.impact !== "full" && (
        <details>
          <summary>Also rewrite specific scenes</summary>
          {scenes.map((s) => (
            <label key={s.scene_id}>
              <span>
                <input
                  type="checkbox"
                  checked={widened.includes(s.scene_id)}
                  onChange={(e) => {
                    onChange({
                      ...options,
                      widen: e.target.checked
                        ? [...widened, s.scene_id]
                        : widened.filter((id) => id !== s.scene_id),
                    });
                  }}
                />{" "}
                {s.scene_number}. {s.title}
              </span>
            </label>
          ))}
        </details>
      )}
    </fieldset>
  );
}

export function ScopeRows({ plan }: { plan: ScopePreview }) {
  return (
    <ol className="scope-rows">
      {plan.scenes.map((s) => (
        <li key={s.scene_id}>
          <strong>
            {s.title} · {actions[s.action]}
          </strong>
          <br />
          {s.reason}
        </li>
      ))}
    </ol>
  );
}

export function BranchScope({
  project,
  source,
  review,
  version,
}: {
  project: string;
  source: string;
  review: string;
  version: string;
}) {
  const [open, setOpen] = useState(false);
  const [edit, setEdit] = useState<ScopeOptions | null>(null);
  const cache = useQueryClient();
  const queryKey = ["branch-scope", project, source, review, version];
  const stored = useQuery({
    queryKey,
    enabled: open,
    queryFn: () =>
      fetchBranchScope(project, source, review, { version_id: version }),
  });
  const proposed = useQuery({
    queryKey: [...queryKey, edit],
    enabled: open && !!edit,
    queryFn: () =>
      fetchBranchScope(project, source, review, {
        version_id: version,
        options: edit,
      }),
  });
  const save = useMutation({
    mutationFn: (options: ScopeOptions) =>
      fetchBranchScope(project, source, review, {
        version_id: version,
        options,
        save: true,
      }),
    onSuccess: (plan) => {
      cache.setQueryData(queryKey, plan);
      setEdit(null);
    },
  });
  const plan = edit ? proposed.data : stored.data;
  return (
    <details
      className="branch-scope"
      onToggle={(e) => {
        setOpen(e.currentTarget.open);
      }}
    >
      <summary>Review production scope</summary>
      {stored.data && (
        <fieldset disabled={save.isPending}>
          <ScopeFields
            options={edit ?? stored.data.options}
            scenes={stored.data.scenes}
            onChange={setEdit}
          />
        </fieldset>
      )}
      {plan ? <ScopeRows plan={plan} /> : <p>Loading scene scope…</p>}
      {edit && (
        <button
          className="secondary-action"
          disabled={!proposed.data || save.isPending}
          onClick={() => {
            save.mutate(edit);
          }}
        >
          Save production scope
        </button>
      )}
      {edit ? (
        <p>
          Save this scope before approving. Until then the previous scope
          applies.
        </p>
      ) : (
        stored.data && (
          <p>
            This scope applies to the displayed blueprint version. A later
            blueprint revision opens with a full redraft.
          </p>
        )
      )}
      {(save.error ?? proposed.error ?? stored.error) && (
        <p role="alert">
          {(save.error ?? proposed.error ?? stored.error)?.message}
        </p>
      )}
    </details>
  );
}

export function ScopeResults({ result }: { result: RewriteResult }) {
  const cost = (value: string | null) =>
    value === null
      ? "cost unavailable for one or more calls"
      : `estimated $${value}`;
  return (
    <details className="draft-direction">
      <summary>Rewrite scope and actual usage</summary>
      <p>
        This pass used <b>{result.model_calls} model calls</b>,{" "}
        {result.input_tokens + result.output_tokens} tokens ·{" "}
        {cost(result.cost_usd)}.
      </p>
      <p>
        Source attempt · {result.source_model_calls} calls ·{" "}
        {cost(result.source_cost_usd)}.
      </p>
      <ol className="scope-rows">
        {result.plan.scenes.map((s) => (
          <li key={s.scene_id}>
            <strong>
              {s.title} · {actions[s.action]}
            </strong>
            <br />
            {result.prose_unchanged.includes(s.scene_id)
              ? "Prose unchanged"
              : "Prose changed"}{" "}
            ·{" "}
            {result.writer_scenes.includes(s.scene_id)
              ? "Writer produced a draft"
              : "No new writer draft"}
            <br />
            {s.reason}
          </li>
        ))}
      </ol>
    </details>
  );
}

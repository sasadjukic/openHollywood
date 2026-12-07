import type { BlueprintWarning, LinkedDetail } from "@open-hollywood/contracts";
import type { ReactNode } from "react";

const labels = {
  possible_conflict: "Possible conflict",
  opening_check: "Opening to compare",
  linked_check: "Linked details to review",
} satisfies Record<BlueprintWarning["kind"], string>;

function WarningText({ text, highlights }: LinkedDetail) {
  if (!highlights?.length) return text;
  // The API indexes Unicode code points. A JavaScript string indexes UTF-16 units.
  const points = Array.from(text);
  const parts: ReactNode[] = [];
  let cursor = 0;
  for (const [start, end] of highlights) {
    if (start < cursor || start >= end || end > points.length) return text;
    parts.push(points.slice(cursor, start).join(""));
    parts.push(<mark key={start}>{points.slice(start, end).join("")}</mark>);
    cursor = end;
  }
  return [...parts, points.slice(cursor).join("")];
}

export function BlueprintWarnings({
  warnings,
}: {
  warnings: BlueprintWarning[];
}) {
  if (!warnings.length) return null;
  const conflicts = warnings.filter(
    (w) => w.kind === "possible_conflict",
  ).length;
  const checks = warnings.length - conflicts;
  return (
    <details className="blueprint-warnings">
      <summary>
        Possible blueprint conflicts · {conflicts}
        {checks > 0 &&
          ` · ${String(checks)} review ${checks === 1 ? "check" : "checks"}`}
      </summary>
      <p>
        Pink underlines highlight wording to compare. Unmarked text gives
        context. If the details work together, you can approve the blueprint.
      </p>
      {warnings.map((warning, i) => (
        <section key={i}>
          <span className="warning-kind">{labels[warning.kind]}</span>
          <strong>{warning.scene}</strong>
          <p>{warning.reason}</p>
          <dl>
            {[warning.direction, ...warning.related].map((detail, j) => (
              <div key={j}>
                <dt>{detail.label}</dt>
                <dd>
                  <WarningText {...detail} />
                </dd>
              </div>
            ))}
          </dl>
        </section>
      ))}
    </details>
  );
}

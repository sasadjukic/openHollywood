import type { PlanningField, PlanningValue } from "@open-hollywood/contracts";

export const planningKinds = {
  characters: "character",
  relationships: "relationship",
  locations: "location",
  world_rules: "world_rule",
  beats: "beat",
  scene_plans: "scene_plan",
} as const;
export type Collection = keyof typeof planningKinds;
export interface PlanningItem {
  section: PlanningField["section"];
  kind: string;
  id: string;
  key: string;
  title: string;
  content: Record<string, unknown>;
}
export interface PlanningDraft {
  target: PlanningField;
  text: string;
  interruptId: string;
}
export interface PlanningEditor {
  draft: PlanningDraft | null;
  busy: boolean;
  error: string | null;
  items: PlanningItem[];
  change: (target: PlanningField, text: string | null) => void;
  save: (target: PlanningField, value: PlanningValue) => void;
  note: (item: PlanningItem) => void;
}

export function planningItems(
  blueprint?: Record<string, unknown>,
): PlanningItem[] {
  const items: PlanningItem[] = [];
  if (typeof blueprint?.world_summary === "string") {
    items.push({
      section: "world_summary",
      kind: "world_summary",
      id: "world_summary",
      key: "world_summary",
      title: "World summary",
      content: { world_summary: blueprint.world_summary },
    });
  }
  for (const section of Object.keys(planningKinds) as Collection[]) {
    const rows: unknown = blueprint?.[section];
    if (!Array.isArray(rows)) continue;
    for (const row of rows as unknown[]) {
      if (
        typeof row !== "object" ||
        row === null ||
        !("id" in row) ||
        typeof row.id !== "string"
      )
        continue;
      const content = row as Record<string, unknown>;
      const title =
        content.name ??
        content.title ??
        content.label ??
        content.statement ??
        row.id;
      items.push({
        section,
        kind: planningKinds[section],
        id: row.id,
        key: `${planningKinds[section]}_${row.id}`,
        title: typeof title === "string" ? title : row.id,
        content,
      });
    }
  }
  return items;
}

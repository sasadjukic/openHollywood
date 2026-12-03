import {
  type CSSProperties,
  type PointerEvent,
  type ReactNode,
  useRef,
  useState,
  useSyncExternalStore,
} from "react";

type Side = "navigation" | "inspector";
type Widths = Record<Side, number>;

const defaults: Widths = { navigation: 252, inspector: 420 };
const minimum: Widths = { navigation: 200, inspector: 320 };
const storageKey = "open-hollywood.workspace-panel-widths";
const dividerWidth = 8;
const minimumStoryWidth = 420;

function readWidths(): Widths {
  try {
    const saved = JSON.parse(
      localStorage.getItem(storageKey) ?? "null",
    ) as Partial<Widths> | null;
    const { navigation, inspector } = saved ?? {};
    if (
      typeof navigation === "number" &&
      Number.isFinite(navigation) &&
      typeof inspector === "number" &&
      Number.isFinite(inspector)
    )
      return { navigation, inspector };
  } catch {
    // Browser storage may be unavailable.
  }
  return defaults;
}

function subscribeToResize(notify: () => void) {
  window.addEventListener("resize", notify);
  return () => {
    window.removeEventListener("resize", notify);
  };
}

function viewportWidth() {
  return window.innerWidth;
}

function clamp(value: number, min: number, max: number) {
  return Math.max(min, Math.min(Math.round(value), max));
}

export function WorkspacePanels({
  children: [navigation, workspace, inspector],
}: {
  children: [ReactNode, ReactNode, ReactNode];
}) {
  const [preferred, setPreferred] = useState(readWidths);
  const [preview, setPreview] = useState<{ side: Side; width: number } | null>(
    null,
  );
  const viewport = useSyncExternalStore(subscribeToResize, viewportWidth);
  // At the CSS drawer breakpoint only navigation shares space with the story.
  const dockedInspector = viewport > 1180;
  const available =
    viewport - minimumStoryWidth - dividerWidth * (dockedInspector ? 2 : 1);
  const navWidth = clamp(
    preferred.navigation,
    minimum.navigation,
    available - (dockedInspector ? minimum.inspector : 0),
  );
  const inspectorWidth = clamp(
    preferred.inspector,
    minimum.inspector,
    available - navWidth,
  );
  const widths = { navigation: navWidth, inspector: inspectorWidth };
  const maximum = {
    navigation: Math.max(
      minimum.navigation,
      available - (dockedInspector ? inspectorWidth : 0),
    ),
    inspector: Math.max(minimum.inspector, available - navWidth),
  };
  if (preview)
    widths[preview.side] = clamp(
      preview.width,
      minimum[preview.side],
      maximum[preview.side],
    );

  function commit(side: Side, width: number) {
    setPreview(null);
    const next = { ...widths, [side]: width };
    if (!dockedInspector) next.inspector = preferred.inspector;
    setPreferred(next);
    try {
      localStorage.setItem(storageKey, JSON.stringify(next));
    } catch {
      // The layout still applies for this session.
    }
  }

  function divider(side: Side) {
    return (
      <PanelDivider
        side={side}
        width={widths[side]}
        max={maximum[side]}
        onPreview={(width) => {
          setPreview(width === null ? null : { side, width });
        }}
        onCommit={(width) => {
          commit(side, width);
        }}
      />
    );
  }

  return (
    <div
      className="workspace-grid"
      style={
        {
          "--navigation-width": `${String(widths.navigation)}px`,
          "--inspector-width": `${String(widths.inspector)}px`,
          "--divider-width": `${String(dividerWidth)}px`,
        } as CSSProperties
      }
    >
      {navigation}
      {divider("navigation")}
      {workspace}
      {divider("inspector")}
      {inspector}
    </div>
  );
}

function PanelDivider({
  side,
  width,
  max,
  onPreview,
  onCommit,
}: {
  side: Side;
  width: number;
  max: number;
  onPreview: (width: number | null) => void;
  onCommit: (width: number) => void;
}) {
  const drag = useRef<{ id: number; x: number; width: number } | null>(null);
  const navigation = side === "navigation";
  const direction = navigation ? 1 : -1;
  const min = minimum[side];
  function draggedWidth(event: PointerEvent) {
    const start = drag.current;
    if (event.pointerId !== start?.id) return null;
    return clamp(start.width + direction * (event.clientX - start.x), min, max);
  }

  return (
    <div
      className={`panel-divider panel-divider--${side}`}
      role="separator"
      tabIndex={0}
      aria-label={
        navigation ? "Story library width" : "Artifact inspector width"
      }
      aria-controls={navigation ? "story-navigation" : "artifact-inspector"}
      aria-orientation="vertical"
      aria-valuemin={min}
      aria-valuemax={max}
      aria-valuenow={width}
      aria-valuetext={`${String(width)} pixels`}
      title="Drag or use the arrow keys to resize. Double-click or press Enter to reset."
      onPointerDown={(event) => {
        if (!event.isPrimary || event.button !== 0) return;
        event.preventDefault();
        event.currentTarget.focus();
        event.currentTarget.setPointerCapture(event.pointerId);
        drag.current = { id: event.pointerId, x: event.clientX, width };
      }}
      onPointerMove={(event) => {
        const next = draggedWidth(event);
        if (next !== null) onPreview(next);
      }}
      onPointerUp={(event) => {
        const next = draggedWidth(event);
        if (next !== null && next !== drag.current?.width) onCommit(next);
      }}
      onLostPointerCapture={() => {
        drag.current = null;
        onPreview(null);
      }}
      onDoubleClick={() => {
        onCommit(clamp(defaults[side], min, max));
      }}
      onKeyDown={(event) => {
        const targets: Record<string, number> = {
          ArrowLeft: width - direction * 16,
          ArrowRight: width + direction * 16,
          Home: min,
          End: max,
          Enter: defaults[side],
        };
        const target = targets[event.key];
        if (typeof target !== "number") return;
        event.preventDefault();
        onCommit(clamp(target, min, max));
      }}
    />
  );
}

import type { BlueprintWarning } from "@open-hollywood/contracts";
import { render } from "@testing-library/react";
import { expect, it } from "vitest";
import { BlueprintWarnings } from "./BlueprintWarnings";

it("retains the exact wording around marked passages and leaves supporting context plain", () => {
  const warning: BlueprintWarning = {
    kind: "possible_conflict",
    scene: "Scene 2 · The pier",
    reason: "Compare the scene and beat locations.",
    direction: {
      label: "Scene",
      text: "🌊 At the pier.",
      highlights: [[9, 13]],
    },
    related: [
      { label: "Beat", text: "By the café.", highlights: [[7, 11]] },
      { label: "Also check", text: "Keep the <bell>." },
    ],
  };
  const { container, getByText } = render(
    <BlueprintWarnings warnings={[warning]} />,
  );
  expect(getByText("Possible conflict")).toBeInTheDocument();
  expect(getByText("Possible blueprint conflicts · 1")).toBeInTheDocument();
  expect(
    Array.from(container.querySelectorAll("dd"), (el) => el.textContent),
  ).toEqual(["🌊 At the pier.", "By the café.", "Keep the <bell>."]);
  expect(
    Array.from(container.querySelectorAll("mark"), (el) => el.textContent),
  ).toEqual(["pier", "café"]);
});

it("labels advisory comparisons and renders no disclosure for an empty review", () => {
  const { container, rerender, getByText } = render(
    <BlueprintWarnings warnings={[]} />,
  );
  expect(container).toBeEmptyDOMElement();
  const check = {
    scene: "Opening",
    reason: "Compare the earlier plan.",
    direction: { label: "Entry", text: "It rains." },
    related: [],
  };
  rerender(
    <BlueprintWarnings
      warnings={[
        { ...check, kind: "opening_check" },
        { ...check, kind: "linked_check" },
      ]}
    />,
  );
  expect(getByText("Opening to compare")).toBeInTheDocument();
  expect(getByText("Linked details to review")).toBeInTheDocument();
  expect(
    getByText("Possible blueprint conflicts · 0 · 2 review checks"),
  ).toBeInTheDocument();
  expect(container.querySelector("mark")).toBeNull();
});

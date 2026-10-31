import { describe, expect, it } from "vitest";
import { compact, folded } from "./pipelineLayout";
import type { ScopeGroup } from "./stepView";

const g = (scope: string | null, start: number, end: number): ScopeGroup => ({
  scope,
  start,
  end,
  reads: [],
});

// WITH a (3 steps), WITH b (2 steps), then the main query (4 steps).
const groups = [g("a", 0, 3), g("b", 3, 5), g(null, 5, 9)];

describe("folded", () => {
  it("folds groups without the current step, never the main query", () => {
    expect(folded(groups, 6, new Set())).toEqual([true, true, false]);
    expect(folded(groups, 1, new Set())).toEqual([false, true, false]);
  });

  it("keeps a group the user opened", () => {
    expect(folded(groups, 6, new Set([3]))).toEqual([true, false, false]);
  });
});

describe("compact", () => {
  it("keeps full steps when they fit", () => {
    expect(compact([g(null, 0, 7)], [false], 1000)).toBe(false);
    expect(compact(groups, [true, true, false], 1100)).toBe(false);
  });

  it("shrinks steps when they would not fit", () => {
    expect(compact([g(null, 0, 12)], [false], 1000)).toBe(true);
    expect(compact(groups, [false, false, false], 1100)).toBe(true);
  });

  it("does nothing before the width is known", () => {
    expect(compact([g(null, 0, 40)], [false], 0)).toBe(false);
  });
});

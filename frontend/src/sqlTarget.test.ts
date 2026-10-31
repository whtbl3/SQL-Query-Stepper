import { describe, expect, it } from "vitest";
import type { Step } from "./api";
import { codePoints, stepAtOffset } from "./sqlTarget";

const step = (label: string, main: number[][]): Step => ({
  kind: "where",
  label,
  sql: "",
  columns: [],
  rows: [],
  row_status: [],
  reasons: [],
  source_names: [],
  sources: [],
  detail: null,
  highlight: { main, reads: [], context: [] },
});

// SELECT DISTINCT a, SUM(b) OVER () FROM t WHERE a IN (SELECT x FROM u WHERE x > 1)
const steps = [
  step("FROM t", [[36, 42]]),
  step("FROM u", [[64, 70]]),
  step("WHERE x > 1", [[71, 82]]),
  step("WHERE a IN (…)", [[43, 83]]),
  step("SUM(b) OVER ()", [[19, 35]]),
  step("SELECT", [[0, 35]]),
  step("DISTINCT", [[7, 15]]),
];

describe("stepAtOffset", () => {
  it("finds the step whose part holds the offset", () => {
    expect(stepAtOffset(steps, 38)).toEqual({ index: 0, span: [36, 42] });
  });

  it("takes the smallest part when parts are nested", () => {
    expect(stepAtOffset(steps, 75)?.index).toBe(2);
    expect(stepAtOffset(steps, 50)?.index).toBe(3);
    expect(stepAtOffset(steps, 25)?.index).toBe(4);
    expect(stepAtOffset(steps, 10)?.index).toBe(6);
    expect(stepAtOffset(steps, 17)?.index).toBe(5);
  });

  it("finds nothing outside every part, or without highlights", () => {
    expect(stepAtOffset(steps, 35)).toBeNull();
    expect(stepAtOffset(steps, 200)).toBeNull();
    expect(stepAtOffset([{ ...steps[0], highlight: null }], 38)).toBeNull();
  });

  it("prefers the earlier step when two parts are the same", () => {
    const twice = [step("A", [[0, 5]]), step("B", [[0, 5]])];
    expect(stepAtOffset(twice, 2)?.index).toBe(0);
  });
});

describe("codePoints", () => {
  it("turns an editor offset into the server's code-point offset", () => {
    expect(codePoints("SELECT a", 4)).toBe(4);
    expect(codePoints("'😀' x", 5)).toBe(4);
  });
});

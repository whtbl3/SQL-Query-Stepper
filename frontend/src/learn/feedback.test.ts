import { describe, expect, it } from "vitest";
import type { CheckResult } from "../api";
import { feedbackFor } from "./feedback";

const base: CheckResult = {
  correct: false,
  columns: { expected: ["order_id", "status"], got: ["order_id", "status"] },
  missing: { count: 0, rows: [] },
  extra: { count: 0, rows: [] },
  order_ok: null,
  expected_rows: 2,
  got_rows: 2,
};

describe("feedback on a checked answer", () => {
  it("says correct with the row count, or that no rows were expected", () => {
    expect(feedbackFor({ ...base, correct: true }).lines).toEqual([
      "The query returns the 2 rows expected.",
    ]);
    const empty = feedbackFor({
      ...base,
      correct: true,
      expected_rows: 0,
      got_rows: 0,
    });
    expect(empty.lines[0]).toMatch(/returns no rows, as asked/);
  });

  it("names the columns when their number differs", () => {
    const f = feedbackFor({
      ...base,
      columns: { expected: ["order_id", "status"], got: ["order_id"] },
      missing: null,
      extra: null,
    });
    expect(f.title).toBe("Different column count");
    expect(f.lines[0]).toBe(
      "Your query returns 1 columns (order_id); the expected result has 2 (order_id, status).",
    );
  });

  it("counts missing and extra rows and shows examples", () => {
    const f = feedbackFor({
      ...base,
      missing: {
        count: 2,
        rows: [
          [1, "Completed"],
          [2, "Cancelled"],
        ],
      },
      extra: { count: 1, rows: [[3, "Cancelled"]] },
      got_rows: 1,
    });
    expect(f.title).toBe("Different rows");
    expect(f.lines).toEqual([
      "2 rows missing from the expected result.",
      "1 row not in the expected result.",
    ]);
    expect(f.samples.map((s) => s.rows.length)).toEqual([2, 1]);
  });

  it("says plainly when the answer has no rows", () => {
    const f = feedbackFor({
      ...base,
      missing: { count: 2, rows: [] },
      got_rows: 0,
    });
    expect(f.lines).toEqual(["The query returns no rows; expected 2 rows."]);
  });

  it("tells a wrong order from wrong rows", () => {
    const f = feedbackFor({ ...base, order_ok: false });
    expect(f.title).toBe("Wrong order");
    expect(f.lines).toEqual(["The rows are right, but not in the order asked for."]);
  });

  it("tells other column names over the same rows", () => {
    const f = feedbackFor({
      ...base,
      columns: { expected: ["order_id", "status"], got: ["id", "status"] },
    });
    expect(f.title).toBe("Different column names");
    expect(f.lines).toEqual([
      "Column names: yours are id, status; expected order_id, status.",
      "The rows match.",
    ]);
  });
});

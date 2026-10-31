import { describe, expect, it } from "vitest";
import type { RowStatus, Step } from "./api";
import { traceRow } from "./trace";

const step = (kind: string, n: number, extra: Partial<Step> = {}): Step => ({
  kind,
  label: kind.toUpperCase(),
  sql: "",
  columns: ["a"],
  rows: Array.from({ length: n }, (_, i) => [i]),
  row_status: Array.from({ length: n }, () => "kept" as RowStatus),
  reasons: Array.from({ length: n }, () => null),
  source_names: [],
  sources: [],
  detail: null,
  ...extra,
});

// FROM orders (5) → WHERE (row 1 removed) → GROUP BY (2 groups) → SELECT → ORDER BY.
const steps: Step[] = [
  step("from", 5, { sources: [[1], [2], [3], [4], [5]] }),
  step("where", 5, {
    sources: [[1], [2], [3], [4], [5]],
    row_status: ["removed", "kept", "kept", "kept", "kept"],
    reasons: ["order_id > 1 is FALSE", null, null, null, null],
  }),
  step("group", 2, {
    detail: {
      members: [
        [
          { row: 2, values: [] },
          { row: 3, values: [] },
        ],
        [
          { row: 4, values: [] },
          { row: 5, values: [] },
        ],
      ],
    },
  }),
  step("select", 2, { detail: { previous_rows: [1, 2] } }),
  step("order", 2, { detail: { previous_rows: [2, 1] } }),
];

describe("traceRow", () => {
  it("follows a source row forward to its group and result row", () => {
    const t = traceRow(steps, { step: 0, row: 2 });
    expect([...(t.rows.get(1) ?? [])]).toEqual([2]);
    expect([...(t.rows.get(2) ?? [])]).toEqual([0]);
    expect([...(t.rows.get(4) ?? [])]).toEqual([1]);
    expect(t.removed).toBeNull();
  });

  it("follows a result row back to every row it was made from", () => {
    const t = traceRow(steps, { step: 4, row: 0 });
    expect([...(t.rows.get(2) ?? [])]).toEqual([1]);
    expect([...(t.rows.get(1) ?? [])].sort()).toEqual([3, 4]);
    expect([...(t.rows.get(0) ?? [])].sort()).toEqual([3, 4]);
  });

  it("ends at the step that removed the row", () => {
    const t = traceRow(steps, { step: 0, row: 0 });
    expect(t.removed).toEqual({ step: 1, row: 0 });
    expect(t.rows.get(2)).toBeUndefined();
  });

  it("follows a join pair back to both of its rows", () => {
    const join = [
      step("from", 2, { source_names: ["c"], sources: [[1], [2]] }),
      step("join", 3, {
        source_names: ["c", "o"],
        sources: [
          [1, 1],
          [1, 2],
          [2, 3],
        ],
      }),
    ];
    expect([...(traceRow(join, { step: 0, row: 0 }).rows.get(1) ?? [])]).toEqual([0, 1]);
    expect([...(traceRow(join, { step: 1, row: 2 }).rows.get(0) ?? [])]).toEqual([1]);
  });

  it("follows a CTE's rows into the query that reads it", () => {
    const cte = [
      step("from", 3, { scope: "big", sources: [[1], [2], [3]] }),
      step("where", 3, {
        scope: "big",
        sources: [[1], [2], [3]],
        row_status: ["removed", "kept", "kept"],
        detail: { cte_result: { name: "big", kind: "cte", columns: [], rows: 2, notes: [] } },
      }),
      step("from", 2, { sources: [[1], [2]], detail: { cte_source: "big" } }),
    ];
    // The CTE's second kept row (where row 2) is row id 2 of the main FROM.
    expect([...(traceRow(cte, { step: 2, row: 1 }).rows.get(1) ?? [])]).toEqual([2]);
    expect([...(traceRow(cte, { step: 2, row: 1 }).rows.get(0) ?? [])]).toEqual([2]);
  });
});

describe("a row a JOIN drops", () => {
  it("ends with the JOIN and its reason", () => {
    const join = [
      step("from", 2, { source_names: ["o"], sources: [[1], [2]] }),
      step("join", 1, {
        source_names: ["o", "c"],
        sources: [[1, 1]],
        detail: {
          unmatched: [
            {
              side: "left",
              sources: [{ name: "o", row: 2 }],
              columns: [],
              values: [],
              reason: "cannot match: o.customer_id is NULL",
            },
          ],
        },
      }),
    ];
    expect(traceRow(join, { step: 0, row: 1 }).removed).toEqual({
      step: 1,
      row: -1,
      reason: "cannot match: o.customer_id is NULL",
    });
  });
});

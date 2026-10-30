import { describe, expect, it } from "vitest";
import type { Step } from "./api";
import { groupOutline } from "./groupOutline";

const step: Step = {
  kind: "group",
  label: "GROUP BY o.customer_id",
  sql: "",
  columns: ["o.customer_id", "COUNT(*)", "SUM(p.amount)"],
  rows: [
    [1, 3, 25.5],
    [null, 1, null],
  ],
  row_status: ["added", "added"],
  reasons: [null, null],
  source_names: [],
  sources: [],
  detail: {
    keys: ["o.customer_id"],
    aggregates: ["COUNT(*)", "SUM(p.amount)"],
    members: [
      [
        { row: 1, values: [1, 1, 20.5] },
        { row: 2, values: [1, 1, 5] },
        { row: 3, values: [2, 1, null] },
      ],
      [{ row: 6, values: [5, null, null] }],
    ],
    member_columns: ["o.order_id", "o.customer_id", "p.amount"],
    calculations: [
      ["COUNT(*) = 3 rows", "SUM(p.amount) = 20.5 + 5 = 25.5 (1 NULL skipped)"],
      ["COUNT(*) = 1 row", "SUM(p.amount) is NULL: every value is NULL"],
    ],
    inputs: [
      [null, [20.5, 5, null]],
      [null, [null]],
    ],
    inputs_per_row: [false, true],
    notes: [],
  },
};

describe("groupOutline", () => {
  it("puts each group's row above its member rows", () => {
    const rows = groupOutline(step, () => true);
    expect(rows.map((r) => r.kind)).toEqual([
      "group",
      "member",
      "member",
      "member",
      "group",
      "member",
    ]);
  });

  it("labels groups by their key values", () => {
    const [first] = groupOutline(step, () => true);
    expect(first).toMatchObject({ kind: "group", label: "o.customer_id = 1", size: 3 });
    expect(groupOutline(step, () => true)[4]).toMatchObject({ label: "o.customer_id = NULL" });
  });

  it("shows aggregate values with their calculation on group rows", () => {
    const [first] = groupOutline(step, () => true);
    expect(first.kind === "group" && first.aggregates[1]).toEqual({
      value: 25.5,
      note: "= 20.5 + 5 = 25.5 (1 NULL skipped)",
    });
  });

  it("shows what each member row contributes, when inputs line up", () => {
    const member = groupOutline(step, () => true)[1];
    expect(member).toMatchObject({ kind: "member", row: 1, values: [1, 1, 20.5] });
    // COUNT(*) has no per-row input; SUM(p.amount) gets 20.5 from this row.
    expect(member.kind === "member" && member.contributions).toEqual([undefined, 20.5]);
  });

  it("leaves out members of collapsed groups", () => {
    const rows = groupOutline(step, (g) => g === 1);
    expect(rows.map((r) => r.kind)).toEqual(["group", "group", "member"]);
  });

  it("names the single group when there is no GROUP BY", () => {
    const whole: Step = { ...step, detail: { ...step.detail, keys: [] } };
    expect(groupOutline(whole, () => false)[0]).toMatchObject({ label: "all rows" });
  });
});

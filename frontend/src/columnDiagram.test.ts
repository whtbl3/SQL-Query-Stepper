import { describe, expect, it } from "vitest";
import type { Lineage, Step } from "./api";
import { columnDiagram, columnSummary, droppedColumns, litColumns } from "./columnDiagram";

function step(
  kind: string,
  columns: string[],
  rows: Step["rows"],
  detail: Step["detail"] = null,
): Step {
  return {
    kind,
    label: kind,
    sql: "",
    columns,
    rows,
    row_status: rows.map(() => "kept"),
    reasons: rows.map(() => null),
    source_names: [],
    sources: [],
    detail,
  };
}

const same = (i: number): Lineage => ({ reads: [i], kind: "same", expression: null });
const from = step(
  "from",
  ["product_id", "name", "category", "price"],
  [
    [1, "Pen", "office", 1.5],
    [2, "Mug", "kitchen", 6],
  ],
);
const select = step(
  "select",
  ["name", "total", "one"],
  [
    ["Pen", 1.5, 1],
    ["Mug", 12, 1],
  ],
  {
    columns_in: from.columns,
    lineage: [
      same(1),
      { reads: [3, 0], kind: "computed", expression: "price * product_id" },
      { reads: [], kind: "constant", expression: "1" },
    ],
    previous_rows: [1, 2],
  },
);

describe("the SELECT column diagram", () => {
  it("joins each column read to its output and marks the rest dropped", () => {
    const model = columnDiagram(select);
    expect(model?.edges).toEqual([
      [1, 0],
      [3, 1],
      [0, 1],
    ]);
    expect(model?.inputs.map((c) => c.kept)).toEqual([true, true, false, true]);
    expect(model?.outputs[2]).toMatchObject({ name: "one", kind: "constant" });
  });

  it("has no diagram for other steps or without lineage", () => {
    expect(columnDiagram(from)).toBeNull();
    expect(columnDiagram(step("select", ["a"], [], null))).toBeNull();
  });

  it("lights the columns joined to a pointed one", () => {
    const model = columnDiagram(select);
    if (!model) throw new Error("no model");
    const out = litColumns(model, { side: "out", index: 1 });
    expect([...out.inputs].sort()).toEqual([0, 3]);
    expect([...out.outputs]).toEqual([1]);
    const input = litColumns(model, { side: "in", index: 2 });
    expect([...input.inputs]).toEqual([2]);
    expect([...input.outputs]).toEqual([]);
    expect(litColumns(model, null).inputs.size).toBe(0);
  });

  it("sums it up in one sentence", () => {
    const model = columnDiagram(select);
    if (!model) throw new Error("no model");
    expect(columnSummary(model)).toBe(
      "3 of 4 columns selected, 1 computed: total from price and product_id, 1 constant: one.",
    );
  });

  it("gives the dropped columns' values from the rows they came from", () => {
    expect(droppedColumns(select, from)).toEqual([
      { header: "category", values: ["office", "kitchen"], dropped: true },
    ]);
  });
});

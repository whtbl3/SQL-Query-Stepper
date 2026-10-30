import { describe, expect, it } from "vitest";
import type { Step } from "./api";
import { calculationNote, filtersRows, keptCount, truthColumns, visibleRows } from "./stepView";

const where: Step = {
  kind: "where",
  label: "WHERE x > 1",
  sql: "",
  columns: ["x"],
  rows: [[1], [2], [null]],
  row_status: ["removed", "kept", "removed"],
  reasons: ["1 > 1 is FALSE", "2 > 1 is TRUE", "x is NULL, so …"],
  source_names: [],
  sources: [],
  detail: {
    parts: ["x > 1"],
    combinator: null,
    part_values: [[false], [true], [null]],
    results: [false, true, null],
    exact: true,
    notes: [],
  },
};

describe("keptCount", () => {
  it("counts rows that were not removed", () => {
    expect(keptCount(where)).toBe(1);
    expect(keptCount({ ...where, row_status: ["added", "added", "added"] })).toBe(3);
  });
});

describe("visibleRows", () => {
  it("returns every row when not hiding", () => {
    expect(visibleRows(where, false)).toEqual([0, 1, 2]);
  });

  it("drops removed rows when hiding", () => {
    expect(visibleRows(where, true)).toEqual([1]);
  });
});

describe("truthColumns", () => {
  it("shows only the result for a single condition", () => {
    expect(truthColumns(where)).toEqual([{ header: "result", values: [false, true, null] }]);
  });

  it("shows each part, then the result, for compound conditions", () => {
    const compound: Step = {
      ...where,
      detail: {
        ...where.detail,
        parts: ["x > 1", "y = 2"],
        combinator: "AND",
        part_values: [
          [false, true],
          [true, true],
          [null, true],
        ],
      },
    };
    expect(truthColumns(compound).map((c) => c.header)).toEqual(["x > 1", "y = 2", "result"]);
    expect(truthColumns(compound)[1].values).toEqual([true, true, true]);
  });

  it("says 'not TRUE' when FALSE and NULL cannot be told apart", () => {
    const inexact: Step = {
      ...where,
      detail: { ...where.detail, exact: false, part_values: null },
    };
    expect(truthColumns(inexact)).toEqual([
      { header: "result", values: ["unknown", true, "unknown"] },
    ]);
  });

  it("is empty for steps that are not WHERE", () => {
    expect(truthColumns({ ...where, kind: "from", detail: null })).toEqual([]);
  });
});

describe("HAVING steps", () => {
  const having: Step = { ...where, kind: "having", label: "HAVING COUNT(*) > 1" };

  it("filter rows like WHERE", () => {
    expect(filtersRows(having)).toBe(true);
    expect(filtersRows(where)).toBe(true);
    expect(filtersRows({ ...where, kind: "group" })).toBe(false);
  });

  it("get the same truth columns as WHERE", () => {
    expect(truthColumns(having)).toEqual(truthColumns(where));
  });
});

describe("calculationNote", () => {
  it("drops the aggregate name the column header already shows", () => {
    expect(calculationNote("SUM(amount)", "SUM(amount) = 10 + 5 = 15")).toBe("= 10 + 5 = 15");
    expect(calculationNote("SUM(amount)", "SUM(amount) is NULL: every value is NULL")).toBe(
      "is NULL: every value is NULL",
    );
  });

  it("keeps notes that do not start with the name", () => {
    expect(calculationNote("n", "COUNT(*) = 2 rows")).toBe("COUNT(*) = 2 rows");
    expect(calculationNote("n", null)).toBe(null);
  });
});

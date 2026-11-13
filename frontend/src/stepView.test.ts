import { describe, expect, it } from "vitest";
import type { Step } from "./api";
import { speak } from "./lang";
import {
  calculationNote,
  cteResultStep,
  cteResultText,
  filtersRows,
  headerNotes,
  keptCount,
  perRowMarks,
  scopeGroups,
  setOpBands,
  setOpRanges,
  tailColumns,
  truthColumns,
  visibleRows,
} from "./stepView";

// These tests read the Vietnamese half of t(vi, en); the app speaks English (spec 056).
speak("vi");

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

describe("tail steps", () => {
  const base: Step = { ...where, kind: "select", detail: null };

  it("DISTINCT and LIMIT strike rows through like WHERE", () => {
    expect(filtersRows({ ...base, kind: "distinct" })).toBe(true);
    expect(filtersRows({ ...base, kind: "limit" })).toBe(true);
    expect(filtersRows({ ...base, kind: "order" })).toBe(false);
  });

  it("SELECT links each row to the step before", () => {
    const select: Step = { ...base, detail: { previous_rows: [2, 5, null] } };
    expect(tailColumns(select)).toEqual([{ header: "từ", values: ["#2", "#5", null] }]);
  });

  it("ORDER BY shows the previous position, ties and keys that are not selected", () => {
    const order: Step = {
      ...base,
      kind: "order",
      detail: {
        previous_rows: [3, 1, 2],
        ties: [false, true, true],
        extra: [{ header: "customer_id", values: [9, 4, 4] }],
      },
    };
    expect(tailColumns(order)).toEqual([
      { header: "trước đó", values: ["#3", "#1 · bằng nhau", "#2 · bằng nhau"] },
      { header: "customer_id (khóa sắp xếp, không được chọn)", values: [9, 4, 4] },
    ]);
  });

  it("is empty for other steps", () => {
    expect(tailColumns({ ...base, kind: "where" })).toEqual([]);
  });
});

describe("headerNotes", () => {
  it("keeps the expression part of `alias ← expression`", () => {
    const select: Step = {
      ...where,
      kind: "select",
      detail: { expressions: [null, "score ← customer_id * 10"] },
    };
    expect(headerNotes(select)).toEqual([null, "← customer_id * 10"]);
    expect(headerNotes({ ...select, kind: "order" })).toBeUndefined();
  });
});

describe("CTE steps in the pipeline", () => {
  const step = (scope: string | null, kind: string, detail: Step["detail"] = null): Step => ({
    kind,
    label: kind.toUpperCase(),
    sql: "",
    columns: [],
    rows: [],
    row_status: [],
    reasons: [],
    source_names: [],
    sources: [],
    detail,
    scope,
  });
  const result = (name: string) => ({
    cte_result: {
      name,
      kind: "cte" as const,
      columns: [],
      rows: 0,
      reads: 1,
      read_by: [],
      notes: [],
    },
  });
  const steps = [
    step("big", "from"),
    step("big", "where", result("big")),
    step("totals", "from", { cte_source: "big" }),
    step("totals", "group", result("totals")),
    step(null, "from", { cte_source: "totals" }),
    step(null, "select"),
  ];

  it("groups consecutive steps by the CTE they build, with the CTEs each group reads", () => {
    expect(scopeGroups(steps)).toEqual([
      { scope: "big", start: 0, end: 2, reads: [] },
      { scope: "totals", start: 2, end: 4, reads: ["big"] },
      { scope: null, start: 4, end: 6, reads: ["totals"] },
    ]);
  });

  it("is one group for a query without CTEs", () => {
    expect(scopeGroups([step(null, "from"), step(null, "select")])).toEqual([
      { scope: null, start: 0, end: 2, reads: [] },
    ]);
  });

  it("finds the step whose rows are a CTE's table", () => {
    expect(cteResultStep(steps, "big", 4)).toBe(1);
    expect(cteResultStep(steps, "totals", 4)).toBe(3);
    expect(cteResultStep(steps, "missing", 4)).toBeNull();
  });
});

describe("set operations", () => {
  const setop: Step = {
    kind: "setop",
    label: "UNION",
    sql: "",
    columns: ["id"],
    rows: [[1], [2], [1]],
    row_status: ["kept", "kept", "removed"],
    reasons: [null, null, "same as row #1"],
    source_names: [],
    sources: [],
    scope: null,
    detail: {
      set_op: {
        operator: "UNION",
        name: "query 1 UNION query 2",
        inputs: [
          { name: "query 1", rows: 2 },
          { name: "query 2", rows: 1 },
        ],
        sides: [0, 0, 1],
      },
    },
  };

  it("hides removed rows like WHERE", () => {
    expect(filtersRows(setop)).toBe(true);
  });

  it("bands rows by the side they come from", () => {
    expect(setOpBands(setop)).toEqual([
      { label: "query 1", band: 0, first: true },
      { label: "query 1", band: 0, first: false },
      { label: "query 2", band: 1, first: true },
    ]);
    expect(setOpBands({ ...setop, detail: null })).toBeUndefined();
  });

  it("gives each side its row range", () => {
    expect(setOpRanges(setop)).toEqual([
      { name: "query 1", from: 1, to: 2 },
      { name: "query 2", from: 3, to: 3 },
    ]);
  });

  it("lists the sides a combine step reads in its group", () => {
    const leaf = (scope: string): Step => ({ ...setop, kind: "select", scope, detail: null });
    expect(scopeGroups([leaf("query 1"), leaf("query 2"), setop])).toEqual([
      { scope: "query 1", start: 0, end: 1, reads: [] },
      { scope: "query 2", start: 1, end: 2, reads: [] },
      { scope: null, start: 2, end: 3, reads: ["query 1", "query 2"] },
    ]);
  });

  it("says what a query's rows are for", () => {
    const base = { columns: ["id"], rows: 2, notes: [], read_by: ["UNION"] };
    expect(cteResultText({ ...base, name: "query 1", kind: "query" })).toBe(
      "Các dòng này là query 1 (id): 2 dòng, được UNION kết hợp ở một bước sau.",
    );
    expect(cteResultText({ ...base, name: "query 2 INTERSECT query 3", kind: "set" })).toBe(
      "Các dòng này là kết quả của query 2 INTERSECT query 3 (id): 2 dòng, được UNION kết hợp ở một bước sau.",
    );
  });
});

describe("cteResultText", () => {
  const base = { name: "x", columns: ["a", "b"], rows: 2, notes: [] };

  it("names a CTE's table and its readers", () => {
    expect(cteResultText({ ...base, kind: "cte", reads: 2, read_by: ["t", null] })).toBe(
      "Các dòng này là bảng x (a, b): 2 dòng, được t và câu lệnh chính đọc.",
    );
    expect(cteResultText({ ...base, kind: "cte", reads: 0, read_by: [] })).toBe(
      "Các dòng này là bảng x (a, b): 2 dòng, không được phần còn lại của câu lệnh đọc.",
    );
  });

  it("names a subquery in FROM by its alias", () => {
    expect(cteResultText({ ...base, kind: "from" })).toBe(
      "Các dòng này là truy vấn con x (a, b): 2 dòng, được câu lệnh bao quanh đọc.",
    );
  });

  it("says what an expression subquery returns", () => {
    const sub = { ...base, name: "subquery_1", kind: "subquery" as const };
    expect(cteResultText({ ...sub, rows: 1, returns: { kind: "value", value: 10.125 } })).toBe(
      "Truy vấn con này trả về một giá trị: 10.125. Câu lệnh dùng giá trị này thay cho truy vấn con.",
    );
    expect(cteResultText({ ...sub, rows: 0, returns: { kind: "value", value: null } })).toBe(
      "Truy vấn con này không trả về dòng nào, nên giá trị của nó là NULL.",
    );
    expect(
      cteResultText({ ...sub, returns: { kind: "list", values: [1, 3, null], has_null: true } }),
    ).toBe(
      "Truy vấn con này trả về danh sách (1, 3, NULL). Danh sách có NULL: NOT IN không bao giờ là TRUE.",
    );
    expect(cteResultText({ ...sub, returns: { kind: "rows", count: 0 } })).toBe(
      "Truy vấn con này không trả về dòng nào, nên EXISTS là FALSE (và NOT EXISTS là TRUE) với mọi dòng.",
    );
  });
});

describe("per_row steps (spec 010)", () => {
  const perRow = (answerKind: string): Step => ({
    kind: "per_row",
    label: "EACH ROW subquery 1",
    sql: "",
    columns: ["customer_id", "name", "subquery 1"],
    rows: [[1, "Alice", 2]],
    row_status: ["added"],
    reasons: [null],
    source_names: [],
    sources: [],
    detail: {
      subquery: "subquery 1",
      answer_kind: answerKind,
      outer_columns: ["customer_id"],
      chosen: 0,
    },
  });

  it("notes what the answer column holds", () => {
    expect(headerNotes(perRow("exists"))).toEqual([null, null, "các dòng nó trả về"]);
    expect(headerNotes(perRow("scalar"))).toEqual([null, null, "giá trị của nó"]);
    expect(headerNotes(perRow("list"))).toEqual([null, null, "các giá trị nó trả về"]);
  });

  it("marks the outer columns the subquery reads", () => {
    expect(perRowMarks(perRow("exists"))).toEqual([0]);
  });
});

describe("sort key notes", () => {
  it("name each sort column's direction, and its rank when there are several", () => {
    const order: Step = {
      kind: "order",
      label: "ORDER BY status DESC, id",
      sql: "",
      columns: ["id", "status", "amount"],
      rows: [],
      row_status: [],
      reasons: [],
      source_names: [],
      sources: [],
      detail: { sort_columns: [1, 0], sort_desc: [true, false], sort_rank: [1, 2] },
    };
    expect(headerNotes(order)).toEqual([
      "↑ sắp xếp tăng dần (khóa 2)",
      "↓ sắp xếp giảm dần (khóa 1)",
      null,
    ]);
  });
});

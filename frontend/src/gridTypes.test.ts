import { describe, expect, it } from "vitest";
import { cellProblem, cellValue, gridProblems, inferType, splitPaste } from "./gridTypes";

describe("inferType", () => {
  it("picks the first type every value fits, like the server", () => {
    expect(inferType(["1", "2", null])).toBe("integer");
    expect(inferType(["1", "2.5"])).toBe("decimal");
    expect(inferType(["true", "False"])).toBe("boolean");
    expect(inferType(["2024-01-05", null])).toBe("date");
    expect(inferType(["2024-01-05 08:30", "2024-01-06"])).toBe("timestamp");
    expect(inferType(["007", "x"])).toBe("text");
    expect(inferType([null, null])).toBe("text");
  });
});

describe("cells", () => {
  it("reads an empty cell as NULL and '' as an empty text", () => {
    expect(cellValue("")).toBeNull();
    expect(cellValue("  ")).toBeNull();
    expect(cellValue("''")).toBe("");
    expect(cellValue(" paid ")).toBe("paid");
  });

  it("says why a cell does not fit its chosen type", () => {
    expect(cellProblem("10x", "integer")).toBe("'10x' is not an integer");
    expect(cellProblem("2024-02-31", "date")).toBe("'2024-02-31' is not a date (YYYY-MM-DD)");
    expect(cellProblem("maybe", "boolean")).toBe("'maybe' is not true or false");
    expect(cellProblem("12", "integer")).toBeNull();
    expect(cellProblem("", "integer")).toBeNull();
    expect(cellProblem("anything", "auto")).toBeNull();
  });
});

describe("gridProblems", () => {
  it("checks the table name, the column names and every typed cell", () => {
    const problems = gridProblems({
      name: "1orders",
      columns: [
        { name: "id", type: "integer" },
        { name: "ID", type: "auto" },
        { name: "", type: "auto" },
      ],
      rows: [["x", "1", "2"]],
    });
    expect(problems.table).toBe("Use letters, digits and _; start with a letter or _.");
    expect(problems.columns).toEqual([
      null,
      "Column names must be different.",
      "Name this column.",
    ]);
    expect(problems.cells.get("0:0")).toBe("'x' is not an integer");
  });
});

describe("splitPaste", () => {
  it("splits cells copied from a spreadsheet into rows and columns", () => {
    expect(splitPaste("a\tb\r\n1\t2\n")).toEqual([
      ["a", "b"],
      ["1", "2"],
    ]);
    expect(splitPaste("one")).toEqual([["one"]]);
  });
});

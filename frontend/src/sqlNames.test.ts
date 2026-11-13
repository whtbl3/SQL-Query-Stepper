import { PostgreSQL } from "@codemirror/lang-sql";
import { EditorState } from "@codemirror/state";
import { describe, expect, it } from "vitest";
import { sqlNameRanges } from "./sqlNames";

function names(doc: string) {
  const state = EditorState.create({ doc, extensions: [PostgreSQL] });
  return sqlNameRanges(
    state,
    new Set(["customers"]),
    new Set(["name", "customer_id", "email"]),
  ).map(({ from, to, kind }) => [state.sliceDoc(from, to), kind]);
}

describe("SQL names in the editor", () => {
  it("distinguishes aggregate and custom calls from columns and tables", () => {
    expect(names("SELECT COUNT(customer_id), UPPER(name), my_func(email) FROM customers")).toEqual([
      ["COUNT", "function"],
      ["customer_id", "column"],
      ["UPPER", "function"],
      ["name", "column"],
      ["my_func", "function"],
      ["email", "column"],
      ["customers", "table"],
    ]);
  });
  it("ignores strings and comments and does not color IN as a function", () => {
    expect(
      names("SELECT 'COUNT(name)' FROM customers -- SUM(email)\nWHERE customer_id IN (1, 2)"),
    ).toEqual([
      ["customers", "table"],
      ["customer_id", "column"],
    ]);
  });
  it("keeps quoted column names and a column called count distinct from calls", () => {
    expect(names('SELECT "name", count FROM customers')).toEqual([
      ['"name"', "column"],
      ["count", "column"],
      ["customers", "table"],
    ]);
  });
});

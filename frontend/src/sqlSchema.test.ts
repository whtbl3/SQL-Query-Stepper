import { CompletionContext } from "@codemirror/autocomplete";
import { PostgreSQL, schemaCompletionSource } from "@codemirror/lang-sql";
import { EditorState } from "@codemirror/state";
import { describe, expect, it } from "vitest";
import { type SqlSchema, schemaColumns } from "./sqlSchema";

const schema: SqlSchema = {
  orders: {
    self: { label: "orders", type: "class" },
    children: [
      { label: "order_id", type: "property", detail: "integer" },
      { label: "customer_id", type: "property", detail: "integer" },
    ],
  },
  customers: {
    self: { label: "customers", type: "class" },
    children: [
      { label: "customer_id", type: "property", detail: "integer" },
      { label: "name", type: "property", detail: "text" },
    ],
  },
};

/** The editor's suggestions for a document with the cursor at its end, as the SQL editor
 *  builds them (sqlSupport in SqlEditor.tsx). */
async function labelsAt(doc: string) {
  const source = schemaCompletionSource({
    dialect: PostgreSQL,
    schema,
    tables: schemaColumns(schema),
  });
  const state = EditorState.create({ doc, extensions: PostgreSQL.language });
  const result = await source(new CompletionContext(state, doc.length, false));
  return (result?.options ?? []).map((option) => option.label);
}

describe("schemaColumns", () => {
  it("lists each column once, even when two tables share it", () => {
    const labels = schemaColumns(schema).map((column) => column.label);
    expect(labels.sort()).toEqual(["customer_id", "name", "order_id"]);
  });

  it("is empty without a schema", () => {
    expect(schemaColumns(undefined)).toEqual([]);
  });
});

describe("SQL editor suggestions", () => {
  it("suggests a column without a table prefix", async () => {
    expect(await labelsAt("SELECT cu")).toContain("customer_id");
  });

  it("still suggests the table's columns after the table prefix", async () => {
    const labels = await labelsAt("SELECT orders.");
    expect(labels).toEqual(expect.arrayContaining(["order_id", "customer_id"]));
    expect(labels).not.toContain("name");
  });
});

import { describe, expect, it } from "vitest";
import { keyFor } from "./SchemaCanvas";
import type { Table } from "./grade";

const t = (name: string, ...cols: [string, boolean?][]): Table => ({
  name,
  columns: cols.map(([n, pk]) => ({ name: n, type: "INT", ...(pk ? { pk: true } : {}) })),
});

describe("keyFor: foreign keys by name (spec 052)", () => {
  it("links a column to another table's key of the same name", () => {
    const tables = [
      t("dim_customers", ["customer_id", true]),
      t("fact_orders", ["order_id", true]),
    ];
    expect(keyFor(tables, "fact_orders", "customer_id")).toBe("dim_customers.customer_id");
    expect(keyFor(tables, "fact_orders", "Customer_ID")).toBe("dim_customers.customer_id");
  });

  it("links <x>_id to the key of a table named for x", () => {
    expect(keyFor([t("customers", ["id", true])], "orders", "customer_id")).toBe("customers.id");
    expect(keyFor([t("dim_product", ["id", true])], "sales", "product_id")).toBe("dim_product.id");
  });

  it("does not link when nothing fits, when two fit, or within its own table", () => {
    expect(keyFor([t("customers", ["id", true])], "orders", "quantity")).toBeUndefined();
    const two = [t("a", ["user_id", true]), t("b", ["user_id", true])];
    expect(keyFor(two, "c", "user_id")).toBeUndefined();
    expect(
      keyFor([t("employees", ["employee_id", true])], "employees", "employee_id"),
    ).toBeUndefined();
    expect(keyFor([t("dim_customers", ["customer_id"])], "f", "customer_id")).toBeUndefined();
  });
});

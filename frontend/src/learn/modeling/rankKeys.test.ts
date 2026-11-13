import { describe, expect, it } from "vitest";
import { type KeyOption, rankKeys } from "./SchemaCanvas";

const key = (table: string, column: string, type = "INT"): KeyOption => ({
  ref: `${table}.${column}`,
  table,
  column,
  type,
});
const keys = [
  key("dim_customers", "cust_key"),
  key("dim_dates", "date_key", "DATE"),
  key("dim_products", "product_id"),
  key("fact_orders", "order_id"),
];
const best = (column: string, type = "INT") =>
  rankKeys({ table: "fact_orders", column, type }, keys).best?.ref ?? null;

describe("the foreign-key chooser's best match", () => {
  it("reads the table a column is named for, past prefixes, plurals and suffixes", () => {
    expect(best("customer")).toBe("dim_customers.cust_key");
    expect(best("customer_ref")).toBe("dim_customers.cust_key");
    expect(best("order_date", "DATE")).toBe("dim_dates.date_key");
    expect(best("product_id")).toBe("dim_products.product_id");
  });
  it("never offers the column's own table, and names no best match when nothing fits", () => {
    const { ranked } = rankKeys({ table: "fact_orders", column: "amount", type: "INT" }, keys);
    expect(ranked.map((k) => k.table)).not.toContain("fact_orders");
    expect(best("amount")).toBeNull();
  });
});

describe("plurals", () => {
  it("reads dates, addresses, categories and boxes", () => {
    const more = [
      key("dates", "date_key"),
      key("addresses", "address_id"),
      key("categories", "category_id"),
      key("boxes", "box_id"),
    ];
    const pick = (column: string) => rankKeys({ table: "x", column, type: "INT" }, more).best?.ref;
    expect(pick("date")).toBe("dates.date_key");
    expect(pick("address")).toBe("addresses.address_id");
    expect(pick("category")).toBe("categories.category_id");
    expect(pick("box")).toBe("boxes.box_id");
  });
});

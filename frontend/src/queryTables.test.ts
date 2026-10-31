import { describe, expect, it } from "vitest";
import type { QueryTable } from "./api";
import { chipLabel, usedColumnsByTable, usedIndexes } from "./queryTables";

const t = (name: string, alias: string | null, kind: QueryTable["kind"], columns: string[]) => ({
  name,
  alias,
  kind,
  columns,
});

describe("query tables", () => {
  it("labels tables, CTEs and subqueries", () => {
    expect(chipLabel(t("customers", "c", "table", []))).toBe("customers c");
    expect(chipLabel(t("orders", null, "table", []))).toBe("orders");
    expect(chipLabel(t("big_orders", "b", "cte", []))).toBe("big_orders b · CTE");
    expect(chipLabel(t("t", null, "subquery", []))).toBe("t · subquery");
  });

  it("finds the used columns of a table", () => {
    expect(usedIndexes(["customer_id", "name", "city"], ["Name", "customer_id"])).toEqual([0, 1]);
  });

  it("joins the columns a table is read through under several aliases", () => {
    const used = usedColumnsByTable([
      t("customers", "a", "table", ["customer_id", "name"]),
      t("customers", "b", "table", ["customer_id", "city"]),
      t("big", "x", "cte", ["n"]),
    ]);
    expect([...used.entries()]).toEqual([["customers", ["customer_id", "name", "city"]]]);
  });
});

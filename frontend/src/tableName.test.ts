import { describe, expect, it } from "vitest";
import { fileToTableName } from "./tableName";

describe("fileToTableName", () => {
  it.each([
    ["orders.csv", "orders"],
    ["My Orders.csv", "my_orders"],
    ["sales-2024 (final).CSV", "sales_2024_final"],
    ["2024_orders.csv", "t_2024_orders"],
    ["đơn hàng.csv", "don_hang"],
    ["...csv", "table"],
    ["noext", "noext"],
  ])("%s -> %s", (file, expected) => {
    expect(fileToTableName(file)).toBe(expected);
  });
});

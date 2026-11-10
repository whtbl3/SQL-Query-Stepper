import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { SchemaViewer } from "./LessonRenderer";
import { datasets } from "./datasets";
import { contentIndex } from "./index";

describe("sales_orders_v1 database metadata", () => {
  it("publishes ten complete table schemas without changing the Content Contract", () => {
    const schema = datasets.sales_orders_v1;
    expect(schema.tables.map((table) => table.name)).toEqual([
      "customers",
      "stores",
      "employees",
      "categories",
      "products",
      "vendors",
      "product_vendors",
      "orders",
      "order_items",
      "payments",
    ]);
    expect(schema.display_name).toBe("Chalkline Store");
    expect(schema.tables.reduce((count, table) => count + table.columns.length, 0)).toBe(78);
    for (const table of schema.tables) {
      expect(table.description).toBeTruthy();
      for (const column of table.columns) {
        expect(column).toMatchObject({
          name: expect.any(String),
          type: expect.any(String),
          description: expect.any(String),
          primary_key: expect.any(Boolean),
          foreign_key: expect.any(Boolean),
        });
        expect(column.description).toMatch(/[à-ỹ]/i);
      }
    }
    expect(schema.relationships).toHaveLength(13);
    expect(schema.relationships.filter((relation) => relation.from === relation.to)).toHaveLength(
      3,
    );
    expect(contentIndex.schema_version).toBe(1);
  });
  it("supports new tables contextually while keeping unrelated tables hidden", () => {
    const lesson = {
      ...contentIndex.lessons[0],
      tables_used: ["products", "vendors", "product_vendors"],
    };
    const html = renderToStaticMarkup(
      <SchemaViewer lesson={lesson} tables={["products", "vendors", "product_vendors"]} />,
    );
    for (const table of lesson.tables_used) expect(html).toContain(`<strong>${table}</strong>`);
    expect(html).toContain("Database · Chalkline Store");
    expect(html).toContain("Mã sản phẩm theo danh mục của nhà cung cấp");
    expect(html).toContain(" · PK");
    expect(html).toContain(" · FK");
    expect(html).toContain("product_vendors.product_id");
    expect(html).toContain("product_vendors.vendor_id");
    expect(html).not.toContain("<strong>payments</strong>");
    expect(html).not.toContain("<strong>customers</strong>");
  });
});

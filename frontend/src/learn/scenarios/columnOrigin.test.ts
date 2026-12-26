import { describe, expect, it } from "vitest";
import { columnOrigin } from "./columnOrigin";
import { SCENARIO_MODELING_LABS, previewCanvasTables } from "./scenarioModelingLab";
import { END_TO_END_SCENARIOS } from "./scenariosData";

describe("columnOrigin", () => {
  const byId = (id: string) => {
    const scenario = END_TO_END_SCENARIOS.find((s) => s.id === id);
    if (!scenario) throw Error(id);
    return scenario;
  };
  const shop = byId("ecommerce-platform");
  const sales = SCENARIO_MODELING_LABS[shop.id].sampleSolution;
  it("distinguishes a line key from its product lookup", () => {
    const draft = {
      ...sales,
      grainCols: ["oltp_order_items.order_id", "oltp_order_items.line_no"],
      includeProductSku: true,
    };
    const line = columnOrigin(shop, draft, draft.factName, "line_no", "vi");
    expect(line.source).toBe("oltp_order_items.line_no");
    expect(line.role).toContain("Khóa ghép");
    expect(line.explanation).toContain("order_id");
    expect(line.sample).toBe("1");
    const sku = columnOrigin(shop, draft, draft.factName, "product_sku", "en");
    expect(sku.source).toBe("master_products.product_sku");
    expect(sku.explanation).toContain("oltp_order_items.product_id = master_products.product_id");
    expect(sku.sample).toBe("MOUSE-10");
    expect(sku.role).not.toContain("PK");
  });
  it("follows a renamed dimension and its as-of foreign key", () => {
    const draft = {
      ...sales,
      dimensions: sales.dimensions.map((d) =>
        d.feedId === "sf-products" ? { ...d, name: "dim_catalog" } : d,
      ),
    };
    const key = columnOrigin(shop, draft, "dim_catalog", "catalog_sk", "en");
    expect(key.role).toContain("Surrogate");
    expect(key.source).toContain("master_products.product_id");
    const ref = columnOrigin(shop, draft, draft.factName, "catalog_sk", "vi");
    expect(ref.source).toContain("dim_catalog.catalog_sk");
    expect(ref.explanation).toContain("valid_from ≤ oltp_orders.order_ts < valid_to");
    expect(columnOrigin(shop, draft, draft.factName, "net_revenue", "en").sample).toBe("70");
  });
  it("uses the correct role for shared master data", () => {
    const scenario = byId("ride-hailing");
    const draft = SCENARIO_MODELING_LABS[scenario.id].sampleSolution;
    const origin = (table: string, col: string) => columnOrigin(scenario, draft, table, col, "vi");
    expect(origin("dim_riders", "rider_id").source).toBe("master_accounts.account_id");
    expect(origin("dim_riders", "rider_id").sample).not.toBe(
      origin("dim_drivers", "driver_id").sample,
    );
    expect(origin(draft.factName, "dropoff_location_id").source).toContain("dropoff_zone");
  });
  for (const scenario of END_TO_END_SCENARIOS) {
    it(`documents every source and target field of ${scenario.company}`, () => {
      const spec = SCENARIO_MODELING_LABS[scenario.id];
      const draft = spec.sampleSolution;
      for (const lang of ["vi", "en"] as const) {
        const raw = scenario.sourceTables.flatMap((t) =>
          t.columns.map((c) => columnOrigin(scenario, null, t.name, c, lang)),
        );
        const targets = previewCanvasTables(spec, draft).flatMap((t) =>
          t.columns.map((c) => columnOrigin(scenario, draft, t.name, c.name, lang)),
        );
        for (const origin of [...raw, ...targets]) {
          expect(origin.source).toBeTruthy();
          expect(origin.role).toBeTruthy();
          expect(origin.explanation).toBeTruthy();
          expect(JSON.stringify(origin)).not.toContain("undefined");
        }
      }
    });
  }
});

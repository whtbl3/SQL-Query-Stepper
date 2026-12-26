import { describe, expect, it } from "vitest";
import { generateSqlDdl } from "../modeling/ddl";
import {
  SCENARIO_MODELING_LABS,
  createEmptyModelDraft,
  evaluateMeasureFormula,
  evaluateScenarioModel,
  measureRows,
  modelStepStatus,
  previewCanvasTables,
} from "./scenarioModelingLab";
import { END_TO_END_SCENARIOS } from "./scenariosData";

describe("evaluateMeasureFormula", () => {
  const row = {
    "oltp_order_items.quantity": 2,
    "oltp_order_items.unit_price": 35,
    "oltp_orders.status": "completed",
    "app_conversions.amount": null as number | null,
  };

  it("evaluates arithmetic, CASE WHEN, COALESCE, IN, and IS NULL", () => {
    const prod = evaluateMeasureFormula(
      "oltp_order_items.quantity * oltp_order_items.unit_price",
      row,
    );
    expect(prod.ok && prod.value).toBe(70);

    const conditional = evaluateMeasureFormula(
      "CASE WHEN oltp_orders.status = 'completed' THEN quantity * unit_price ELSE 0 END",
      row,
    );
    expect(conditional.ok && conditional.value).toBe(70);

    const coalesced = evaluateMeasureFormula("COALESCE(app_conversions.amount, 0)", row);
    expect(coalesced.ok && coalesced.value).toBe(0);

    const inCheck = evaluateMeasureFormula(
      "CASE WHEN oltp_orders.status IN ('cancelled', 'refunded') THEN 0 ELSE 1 END",
      row,
    );
    expect(inCheck.ok && inCheck.value).toBe(1);

    const nullCheck = evaluateMeasureFormula(
      "CASE WHEN app_conversions.amount IS NULL THEN 0 ELSE 1 END",
      row,
    );
    expect(nullCheck.ok && nullCheck.value).toBe(0);
  });

  it("returns friendly errors for unknown columns and syntax issues", () => {
    const unknown = evaluateMeasureFormula("oltp_orders.missing_col * 2", row);
    expect(unknown.ok).toBe(false);
    if (!unknown.ok) expect(unknown.error.en).toContain("Unknown column");

    const empty = evaluateMeasureFormula("   ", row);
    expect(empty.ok).toBe(false);

    const badStr = evaluateMeasureFormula("CASE WHEN status = 'completed THEN 1 END", row);
    expect(badStr.ok).toBe(false);
  });
});

describe("SCENARIO_MODELING_LABS", () => {
  it("uses source line numbers and the matching product master SKU on every ShopFlow line", () => {
    const sc = END_TO_END_SCENARIOS.find((item) => item.id === "ecommerce-platform");
    const items = sc?.sourceTables.find((t) => t.name === "oltp_order_items");
    const products = sc?.sourceTables.find((t) => t.name === "master_products");
    if (!sc || !items || !products) throw new Error("Missing ShopFlow source data");
    const rows = measureRows(sc.id);
    expect(rows).toHaveLength(items.rows.length);
    const keys = new Set<string>();
    for (const item of items.rows) {
      const order = item[items.columns.indexOf("order_id")];
      const line = item[items.columns.indexOf("line_no")];
      const productId = item[items.columns.indexOf("product_id")];
      const product = products.rows.find(
        (row) => row[products.columns.indexOf("product_id")] === productId,
      );
      const sku = product?.[products.columns.indexOf("product_sku")];
      expect(typeof sku).toBe("string");
      expect(typeof line).toBe("number");
      keys.add(`${order}:${line}`);
      const orderItem = item[items.columns.indexOf("order_item_id")];
      expect(rows.find((r) => r["oltp_order_items.order_item_id"] === orderItem)).toMatchObject({
        "oltp_order_items.order_id": order,
        "oltp_order_items.line_no": line,
        "oltp_order_items.product_id": productId,
        "master_products.product_sku": sku,
      });
    }
    expect(keys.size).toBe(rows.length);
  });

  it("accepts either minimal line key and maps the SKU independently of the product FK", () => {
    const spec = SCENARIO_MODELING_LABS["ecommerce-platform"];
    const pair = ["oltp_order_items.order_id", "oltp_order_items.line_no"];
    const draft = { ...spec.sampleSolution, grainCols: pair, includeProductSku: true };
    const report = evaluateScenarioModel(spec, draft);
    expect(report.passed).toBe(true);
    const tables = previewCanvasTables(spec, draft);
    expect(report.canvasTables).toEqual(tables);
    const fact = tables[0];
    expect(fact.columns.filter((c) => c.pk).map((c) => c.name)).toEqual(["order_id", "line_no"]);
    expect(fact.columns.filter((c) => c.name === "order_id")).toHaveLength(1);
    expect(fact.columns.find((c) => c.name === "product_sku")).toEqual({
      name: "product_sku",
      type: "STRING",
    });
    expect(fact.columns.find((c) => c.name === "product_sk")?.ref).toBe("dim_products.product_sk");
    expect(
      tables.find((t) => t.name === "dim_products")?.columns.some((c) => c.name === "product_sku"),
    ).toBe(true);
    expect(generateSqlDdl(tables)).toContain("PRIMARY KEY (order_id, line_no)");
    expect(
      previewCanvasTables(spec, { ...draft, includeProductSku: false })[0].columns.some(
        (c) => c.name === "product_sku",
      ),
    ).toBe(false);
    const collision = {
      ...draft,
      measures: draft.measures.map((m, i) => (i === 0 ? { ...m, name: "product_sku" } : m)),
    };
    expect(evaluateScenarioModel(spec, collision).passed).toBe(false);
    expect(
      spec.grainStep.evaluateGrain(
        [...pair, ...spec.sampleSolution.grainCols],
        false,
        draft.factName,
      ).status,
    ).toBe("redundant");
    expect(spec.grainStep.evaluateGrain([pair[1]], false, draft.factName).ok).toBe(false);
    expect(
      spec.grainStep.evaluateGrain([pair[0], "master_products.product_sku"], false, draft.factName)
        .ok,
    ).toBe(false);
    expect(
      spec.grainStep.evaluateGrain(
        ["oltp_orders.order_id", "oltp_order_items.product_id"],
        false,
        draft.factName,
      ).ok,
    ).toBe(false);
  });

  it("ShopFlow catches coarse grain, SCD1 mutations, list_price, unfiltered refunds, and shipping fanout", () => {
    const lab = SCENARIO_MODELING_LABS["ecommerce-platform"];

    const coarse = lab.grainStep.evaluateGrain(["oltp_orders.order_id"], false, "fact_order_items");
    expect(coarse.ok).toBe(false);
    expect(coarse.sampleTable?.rows.length).toBeGreaterThan(0);

    const exact = lab.grainStep.evaluateGrain(
      ["oltp_order_items.order_item_id"],
      false,
      "fact_order_items",
    );
    expect(exact.ok).toBe(true);
    expect(exact.rowCount).toBe(6);

    const scd1Dims = lab.sampleSolution.dimensions.map((d) =>
      d.feedId === "sf-products" ? { ...d, history: "scd1" as const } : d,
    );
    const dimCheck = lab.dimensionStep.evaluateDimensions(scd1Dims);
    expect(dimCheck.ok).toBe(false);
    expect(dimCheck.historyOk).toBe(false);
    expect(dimCheck.diffTable).toBeDefined();

    // Trap: master_products.list_price mutates on Time-2
    const listPriceTrap = lab.factsStep.evaluateModel({
      ...lab.sampleSolution,
      measures: [
        lab.sampleSolution.measures[0],
        {
          id: "m-trap",
          name: "net_revenue",
          formula:
            "CASE WHEN oltp_orders.status = 'completed' THEN oltp_order_items.quantity * master_products.list_price ELSE 0 END",
          additivity: "additive",
          purpose: "revenue",
        },
      ],
    });
    expect(listPriceTrap.passed).toBe(false);
    expect(listPriceTrap.brokenTable?.name).toBe("time2_price_bug");

    // Trap: additive shipping_fee on line-item grain
    const shipTrap = lab.factsStep.evaluateModel({
      ...lab.sampleSolution,
      measures: [
        ...lab.sampleSolution.measures,
        {
          id: "m-ship",
          name: "shipping_fee",
          formula: "oltp_orders.shipping_fee",
          additivity: "additive",
          purpose: "auto",
        },
      ],
    });
    expect(shipTrap.passed).toBe(false);
    expect(shipTrap.brokenTable?.name).toBe("shipping_fanout_diff");

    // Trap: missing status = 'completed' filter
    const statusTrap = lab.factsStep.evaluateModel({
      ...lab.sampleSolution,
      measures: [
        lab.sampleSolution.measures[0],
        {
          id: "m-nostatus",
          name: "gross_revenue",
          formula: "oltp_order_items.quantity * oltp_order_items.unit_price",
          additivity: "additive",
          purpose: "revenue",
        },
      ],
    });
    expect(statusTrap.passed).toBe(false);
    expect(statusTrap.brokenTable?.name).toBe("unfiltered_status_bug");

    // Sample solution passes all 6 checks and produces Q1–Q3
    const pass = lab.factsStep.evaluateModel(lab.sampleSolution);
    expect(pass.passed).toBe(true);
    expect(pass.checks.every((c) => c.ok)).toBe(true);
    expect(pass.answerPreviews).toHaveLength(3);
  });

  it("PulseWeb catches un-deduped event_id, conversion fanout, and NULL revenue measures", () => {
    const lab = SCENARIO_MODELING_LABS["clickstream-analytics"];

    const noDedupe = lab.grainStep.evaluateGrain(
      ["raw_clickstream_events.event_id"],
      false,
      "fact_click_events",
    );
    expect(noDedupe.ok).toBe(false);
    expect(noDedupe.sampleTable?.name).toBe("duplicate_event_101");

    const convFanout = lab.grainStep.evaluateGrain(
      ["raw_clickstream_events.event_id", "app_conversions.conversion_id"],
      true,
      "fact_click_events",
    );
    expect(convFanout.ok).toBe(false);
    expect(convFanout.sampleTable?.name).toBe("conversion_fanout_rows");

    const nullTrap = lab.factsStep.evaluateModel({
      ...lab.sampleSolution,
      measures: [
        lab.sampleSolution.measures[0],
        {
          id: "m-null",
          name: "upgrade_revenue",
          formula: "app_conversions.amount",
          additivity: "additive",
          purpose: "revenue",
        },
      ],
    });
    expect(nullTrap.passed).toBe(false);
    expect(nullTrap.brokenTable?.name).toBe("null_measure_rows");

    const pass = lab.factsStep.evaluateModel(lab.sampleSolution);
    expect(pass.passed).toBe(true);
    expect(pass.answerPreviews).toHaveLength(2);
  });

  it("VeloRide catches feedback fanout, sparse mixed accounts, and ELSE 0 rating bug", () => {
    const lab = SCENARIO_MODELING_LABS["ride-hailing"];

    const fanout = lab.grainStep.evaluateGrain(
      ["oltp_trip_bookings.trip_id", "oltp_trip_feedback.feedback_id"],
      false,
      "fact_trips",
    );
    expect(fanout.ok).toBe(false);
    expect(fanout.sampleTable?.name).toBe("trip_101_fanout");

    const mixedTrap = lab.dimensionStep.evaluateDimensions([
      ...lab.sampleSolution.dimensions,
      {
        id: "trap",
        name: "dim_accounts",
        feedId: "vr-mixed-trap",
        history: "scd1",
        useSurrogateKey: false,
      },
    ]);
    expect(mixedTrap.ok).toBe(false);

    const elseZeroTrap = lab.factsStep.evaluateModel({
      ...lab.sampleSolution,
      measures: [
        lab.sampleSolution.measures[0],
        lab.sampleSolution.measures[1],
        {
          id: "m-zero",
          name: "rider_rating",
          formula:
            "CASE WHEN oltp_trip_feedback.author_role = 'rider' THEN oltp_trip_feedback.score ELSE 0 END",
          additivity: "semi_additive",
          purpose: "rating",
        },
      ],
    });
    expect(elseZeroTrap.passed).toBe(false);
    expect(elseZeroTrap.brokenTable?.name).toBe("else_zero_rating_bug");

    const pass = lab.factsStep.evaluateModel(lab.sampleSolution);
    expect(pass.passed).toBe(true);
    expect(pass.answerPreviews).toHaveLength(2);
  });
});

describe("scenario modeling decisions", () => {
  it.each(Object.keys(SCENARIO_MODELING_LABS))("%s has a valid worked example", (id) => {
    const lab = SCENARIO_MODELING_LABS[id];
    const draft = {
      ...lab.sampleSolution,
      factPlacement: "separate",
      missingPolicy: "unknown",
    } as const;
    expect(evaluateScenarioModel(lab, draft).passed).toBe(true);
    expect(evaluateScenarioModel(lab, { ...draft, factPlacement: "mixed" }).passed).toBe(false);
    expect(evaluateScenarioModel(lab, { ...draft, missingPolicy: "null" }).passed).toBe(false);
  });

  it("updates the star schema from mapped attributes, keys, and relationship choices", () => {
    const lab = SCENARIO_MODELING_LABS["clickstream-analytics"];
    const draft = {
      ...lab.sampleSolution,
      factPlacement: "separate",
      missingPolicy: "unknown",
    } as const;
    const [fact, pages, users, conversion] = previewCanvasTables(lab, draft);
    expect(conversion.columns.filter((column) => column.pk).map((column) => column.name)).toEqual([
      "conversion_id",
    ]);
    expect(pages.columns.map((column) => column.name)).toContain("valid_from");
    expect(users.columns[0].type).toBe("STRING");
    expect(fact.columns).toContainEqual({
      name: "anonymous_id",
      type: "STRING",
      ref: "dim_users.anonymous_id",
      notNull: true,
    });

    const edited = {
      ...draft,
      dimensions: draft.dimensions.map((dim) => ({
        ...dim,
        selectedColumns: [],
        lookup: null,
      })),
    };
    const [editedFact, editedPages] = previewCanvasTables(lab, edited);
    expect(editedFact.columns.every((column) => !column.ref)).toBe(true);
    expect(editedPages.columns.map((column) => column.name)).not.toContain("category");
    expect(evaluateScenarioModel(lab, edited).passed).toBe(false);
  });
});

describe("Nine modeling steps", () => {
  for (const spec of Object.values(SCENARIO_MODELING_LABS)) {
    it(`tracks the empty draft and complete solution for ${spec.scenarioId}`, () => {
      expect(modelStepStatus(spec, createEmptyModelDraft(spec))).toEqual(Array(9).fill(false));
      expect(modelStepStatus(spec, spec.sampleSolution)).toEqual(Array(9).fill(true));
      const incomplete = {
        ...spec.sampleSolution,
        dimensions: spec.sampleSolution.dimensions.map((d) => ({ ...d, lookup: null })),
      };
      const steps = modelStepStatus(spec, incomplete);
      expect(steps[6]).toBe(false);
      expect(steps[8]).toBe(false);
      expect(evaluateScenarioModel(spec, incomplete).passed).toBe(false);
    });
  }
});

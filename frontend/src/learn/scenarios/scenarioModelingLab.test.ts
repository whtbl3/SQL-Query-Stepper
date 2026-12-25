import { describe, expect, it } from "vitest";
import { SCENARIO_MODELING_LABS, evaluateMeasureFormula } from "./scenarioModelingLab";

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

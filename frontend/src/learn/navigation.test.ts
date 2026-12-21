import { describe, expect, it } from "vitest";
import { COMPARE_PAIRS } from "./compare/compareData";
import { parseRoute } from "./router";
import { matchScenarioStep } from "./scenarios/scenarioContext";
import { END_TO_END_SCENARIOS } from "./scenarios/scenariosData";
import { PATTERN_GROUPS, TOOLS, TOOL_TIERS } from "./system/sections";
import { INCIDENT_DRILLS, LINKED_SYS_DRILLS } from "./troubleshooting/troubleshootingData";

describe("4-group interview sidebar navigation and data integrity", () => {
  it("parses new Full-Loop, Troubleshooting, and Compare routes", () => {
    expect(parseRoute("#/practice/scenarios")).toEqual({ name: "practice", area: "scenarios" });
    expect(parseRoute("#/practice/scenarios/ecommerce-platform")).toEqual({
      name: "practice",
      area: "scenarios",
      item: "ecommerce-platform",
    });
    expect(parseRoute("#/practice/troubleshooting")).toEqual({
      name: "practice",
      area: "troubleshooting",
    });
    expect(parseRoute("#/practice/compare")).toEqual({ name: "practice", area: "compare" });
  });

  it("redirects legacy Data Quality and Governance tool URLs into Patterns & Principles", () => {
    expect(parseRoute("#/system/tool/quality")).toEqual({
      name: "system",
      section: "pattern",
      item: "data-quality",
    });
    expect(parseRoute("#/system/tool/quality/interview/reconciliation")).toEqual({
      name: "system",
      section: "pattern",
      item: "data-quality",
      tab: "interview",
      q: "reconciliation",
    });
    expect(parseRoute("#/system/tool/governance")).toEqual({
      name: "system",
      section: "pattern",
      item: "governance",
    });
  });

  it("keeps Tools free of Data Quality and Governance and covers every tool in 3 tiers", () => {
    const toolIds = TOOLS.map((t) => t.id);
    expect(toolIds).not.toContain("quality");
    expect(toolIds).not.toContain("governance");
    expect(PATTERN_GROUPS.map((g) => g.id)).toContain("data-quality");
    expect(PATTERN_GROUPS.map((g) => g.id)).toContain("governance");

    const tieredIds = TOOL_TIERS.flatMap((tier) => tier.toolIds);
    expect(TOOL_TIERS).toHaveLength(3);
    expect(new Set(tieredIds)).toEqual(new Set(toolIds));
  });

  it("defines unified 4-stage End-to-End Scenarios from raw Source/Master data through open-ended modeling and SQL", () => {
    expect(END_TO_END_SCENARIOS).toHaveLength(3);
    for (const sc of END_TO_END_SCENARIOS) {
      expect(sc.sourceTables.length).toBeGreaterThanOrEqual(3);
      expect(sc.designDecisions).toHaveLength(3);
      expect(sc.modeling.slug).toBeTruthy();
      expect(sc.modeling.businessQuestions.vi).toHaveLength(3);
      expect(sc.modeling.constraints.vi).toHaveLength(3);
      expect(sc.queries).toHaveLength(2);
      expect(sc.qa).toHaveLength(3);
      // Target warehouse tables modeled in Stage 2 must match the tables queried in Stage 3.
      const modeledEntities = new Set(sc.modeling.entities);
      for (const q of sc.queries) {
        for (const tbl of q.tablesUsed) {
          expect(modeledEntities.has(tbl)).toBe(true);
        }
      }
    }
    expect(INCIDENT_DRILLS.length).toBeGreaterThanOrEqual(5);
    expect(LINKED_SYS_DRILLS.length).toBeGreaterThanOrEqual(10);
    expect(COMPARE_PAIRS.length).toBeGreaterThanOrEqual(8);
  });

  it("provides continuous Full-Loop return and next-stage navigation without dead ends", () => {
    const modelingStep = matchScenarioStep(
      parseRoute("#/practice/modeling/ecommerce-star"),
      "ecommerce-platform",
    );
    expect(modelingStep?.stageNumber).toBe(2);
    expect(modelingStep?.nextHref).toContain("sc-ecom-category-revenue");

    const sql1 = matchScenarioStep(
      parseRoute("#/practice/interviews/sc-ecom-category-revenue"),
      null,
    );
    expect(sql1?.stageNumber).toBe(3);
    expect(sql1?.nextHref).toContain("sc-ecom-top-customers");

    const sql2 = matchScenarioStep(parseRoute("#/practice/interviews/sc-ecom-top-customers"), null);
    expect(sql2?.stageNumber).toBe(3);
    expect(sql2?.nextStage).toBe("qa");

    const deepCase = matchScenarioStep(
      parseRoute("#/system/roadmap/cases/cases/sys-cs-case-orders"),
      "ecommerce-platform",
    );
    expect(deepCase?.stageNumber).toBe(1);
    expect(deepCase?.nextHref).toContain("ecommerce-star");
  });
});

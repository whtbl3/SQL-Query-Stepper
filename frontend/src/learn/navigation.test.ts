import { describe, expect, it } from "vitest";
import { parseRoute } from "./router";
import { matchScenarioStep } from "./scenarios/scenarioContext";
import { END_TO_END_SCENARIOS } from "./scenarios/scenariosData";
import { DE_MILESTONES, DE_STAGES, milestoneDeepHref } from "./system/roadmapData";
import { PATTERN_GROUPS } from "./system/sections";
import { INCIDENT_DRILLS, LINKED_SYS_DRILLS } from "./troubleshooting/troubleshootingData";

describe("Data Engineer Roadmap, 4-stage scenarios, and navigation integrity", () => {
  it("parses Full-Loop, Troubleshooting, and Roadmap routes", () => {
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
    expect(parseRoute("#/system/roadmap")).toEqual({
      name: "system",
      section: "roadmap",
    });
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
    expect(PATTERN_GROUPS.map((g) => g.id)).toContain("data-quality");
    expect(PATTERN_GROUPS.map((g) => g.id)).toContain("governance");
  });

  it("defines 8 Data Engineer Roadmap stages and 39 unique bilingual milestones", () => {
    expect(DE_STAGES).toHaveLength(8);
    expect(DE_MILESTONES).toHaveLength(39);

    const stageIds = new Set(DE_STAGES.map((s) => s.id));
    const ids = new Set<string>();
    for (const m of DE_MILESTONES) {
      expect(ids.has(m.id)).toBe(false);
      ids.add(m.id);
      expect(stageIds.has(m.stageId)).toBe(true);
      expect(m.nodeId).toMatch(/^(area|pattern):/);
      expect(m.title.vi.length).toBeGreaterThan(0);
      expect(m.title.en.length).toBeGreaterThan(0);
      expect(m.contrast).toHaveLength(2);
      expect(milestoneDeepHref(m.nodeId)).toMatch(/^\/#\/system\/(roadmap|pattern)\//);
    }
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
      const modeledEntities = new Set(sc.modeling.entities);
      for (const q of sc.queries) {
        for (const tbl of q.tablesUsed) {
          expect(modeledEntities.has(tbl)).toBe(true);
        }
      }
    }
    expect(INCIDENT_DRILLS.length).toBeGreaterThanOrEqual(5);
    expect(LINKED_SYS_DRILLS.length).toBeGreaterThanOrEqual(10);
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

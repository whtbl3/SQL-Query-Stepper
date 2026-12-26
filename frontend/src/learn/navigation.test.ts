import { describe, expect, it } from "vitest";
import { parseRoute } from "./router";
import { matchScenarioStep } from "./scenarios/scenarioContext";
import { END_TO_END_SCENARIOS } from "./scenarios/scenariosData";
import { DE_MILESTONES, DE_STAGES } from "./system/roadmapData";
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

  it("defines 10 Data Engineer Roadmap stages and 45 unique bilingual topics", () => {
    expect(DE_STAGES).toHaveLength(10);
    expect(DE_MILESTONES).toHaveLength(45);

    const stageIds = new Set<string>();
    for (const stage of DE_STAGES) {
      expect(stageIds.has(stage.id)).toBe(false);
      stageIds.add(stage.id);
      expect(stage.title.vi.length).toBeGreaterThan(0);
      expect(stage.title.en.length).toBeGreaterThan(0);
      expect(stage.takeawayTitle.vi.length).toBeGreaterThan(0);
      expect(stage.takeawayTitle.en.length).toBeGreaterThan(0);
      expect(stage.summary.vi.length).toBeGreaterThan(0);
      expect(stage.summary.en.length).toBeGreaterThan(0);
      expect(stage.hudCaption.vi.length).toBeGreaterThan(0);
      expect(stage.hudCaption.en.length).toBeGreaterThan(0);
      expect(stage.flow).toHaveLength(4);
    }

    const topicIds = new Set<string>();
    for (const topic of DE_MILESTONES) {
      expect(topicIds.has(topic.id)).toBe(false);
      topicIds.add(topic.id);
      expect(stageIds.has(topic.stageId)).toBe(true);
      expect(topic.title.vi.length).toBeGreaterThan(0);
      expect(topic.title.en.length).toBeGreaterThan(0);
      expect(topic.tools.length).toBeGreaterThanOrEqual(2);
    }
  });

  it("defines unified 4-stage End-to-End Scenarios from raw Source/Master data through open-ended modeling and SQL", () => {
    expect(END_TO_END_SCENARIOS).toHaveLength(3);
    for (const sc of END_TO_END_SCENARIOS) {
      expect(sc.sourceTables.length).toBeGreaterThanOrEqual(3);
      expect(sc.designDecisions).toHaveLength(5);
      expect(sc.designDecisions.at(-1)?.id).toBe(`${sc.id}-warehouse-history`);
      for (const dd of sc.designDecisions) {
        expect(dd.options.length).toBeGreaterThanOrEqual(3);
        for (const opt of dd.options) {
          expect(opt.text.vi.length).toBeGreaterThan(0);
          expect(opt.text.en.length).toBeGreaterThan(0);
          expect(opt.why.vi.length).toBeGreaterThan(0);
          expect(opt.why.en.length).toBeGreaterThan(0);
        }
      }
      expect(sc.modeling.slug).toBeTruthy();
      expect(sc.modeling.businessQuestions.vi).toHaveLength(3);
      expect(sc.modeling.constraints.vi).toHaveLength(3);
      expect(sc.modeling.preflight).toHaveLength(2);
      for (const pf of sc.modeling.preflight) {
        expect(pf.options.length).toBeGreaterThanOrEqual(3);
        expect(pf.correct).toBeGreaterThanOrEqual(0);
        expect(pf.correct).toBeLessThan(pf.options.length);
      }
      expect(sc.queries).toHaveLength(2);
      expect(sc.qa).toHaveLength(3);
      for (const q of sc.qa) {
        expect(q.defenseOptions).toHaveLength(4);
        expect(q.defenseOptions.some((o) => o.valid)).toBe(true);
        expect(q.defenseOptions.some((o) => !o.valid)).toBe(true);
      }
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

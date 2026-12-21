import { describe, expect, it } from "vitest";
import { COMPARE_PAIRS } from "./compare/compareData";
import { parseRoute } from "./router";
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

  it("defines 4-stage End-to-End Scenarios, Troubleshooting drills, and Compare pairs", () => {
    expect(END_TO_END_SCENARIOS.length).toBeGreaterThanOrEqual(4);
    for (const sc of END_TO_END_SCENARIOS) {
      expect(sc.stages.map((s) => s.id)).toEqual(["design", "modeling", "coding", "qa"]);
      for (const stage of sc.stages) {
        expect(stage.tasks.length).toBeGreaterThan(0);
      }
    }
    expect(INCIDENT_DRILLS.length).toBeGreaterThanOrEqual(5);
    expect(LINKED_SYS_DRILLS.length).toBeGreaterThanOrEqual(10);
    expect(COMPARE_PAIRS.length).toBeGreaterThanOrEqual(8);
  });
});

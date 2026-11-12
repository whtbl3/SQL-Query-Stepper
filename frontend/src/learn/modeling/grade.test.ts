import { describe, expect, it } from "vitest";
import data from "../practice-data.json";
import { type ModelingExercise, type Table, grade, referenceTables, score } from "./grade";

const files = import.meta.glob<ModelingExercise>("./*.json", { eager: true, import: "default" });
const exercises = Object.values(files);

describe("Data Modeling content (spec 052)", () => {
  it("has one file for every library card, 43 in all", () => {
    const slugs = data.modeling.map((card) => card.slug).sort();
    expect(slugs).toHaveLength(43);
    expect(exercises.map((e) => e.slug).sort()).toEqual(slugs);
  });

  it("every exercise is in Vietnamese and has hints and a solution", () => {
    for (const ex of exercises) {
      expect(ex.scenario, ex.slug).toMatch(/Yêu cầu/);
      expect(ex.editorial, ex.slug).toMatch(/^## Lời giải/);
      expect(ex.hints.length, ex.slug).toBeGreaterThan(0);
    }
  });
});

describe("grade", () => {
  it.each(exercises.map((ex) => [ex.slug, ex] as const))(
    "%s: its reference schema passes every machine check",
    (_slug, ex) => {
      const report = grade(ex, referenceTables(ex));
      const failing = [
        ...report.entities.filter((e) => e.status !== "ok").map((e) => e.role),
        ...report.relationships.filter((r) => !r.ok).map((r) => r.detail),
        ...report.questions.filter((q) => !q.ok).map((q) => q.detail),
        ...report.automatic.filter((a) => !a.ok).map((a) => a.detail),
      ];
      expect(failing).toEqual([]);
      const { passed, total } = score(report);
      expect(passed).toBe(total);
    },
  );

  it("an empty draft has every entity missing and nothing passing", () => {
    for (const ex of exercises) {
      const report = grade(ex, []);
      expect(report.entities.every((e) => e.status === "missing")).toBe(true);
      expect(score(report).passed).toBe(0);
    }
  });

  const star = exercises.find((e) => e.slug === "ecommerce-star") as ModelingExercise;

  it("matches a table by a name hint and reports its missing columns and keys", () => {
    const tables: Table[] = [
      { name: "fct_sales", columns: [{ name: "id", type: "INT", pk: true }] },
    ];
    const fact = grade(star, tables).entities.find((e) => e.role === "fact_orders");
    expect(fact).toMatchObject({ status: "partial", table: "fct_sales" });
    expect(fact?.missingColumns).toEqual(["quantity", "total_amount"]);
    expect(fact?.foreignKeys).toEqual({ need: 3, have: 0 });
  });

  it("falls back to the required columns when no name matches", () => {
    const tables: Table[] = [
      {
        name: "sales",
        columns: [
          { name: "quantity", type: "INT" },
          { name: "TOTAL_AMOUNT", type: "DOUBLE" },
        ],
      },
    ];
    const fact = grade(star, tables).entities.find((e) => e.role === "fact_orders");
    expect(fact?.table).toBe("sales");
  });

  it("flags tables without a primary key and tables linked to nothing", () => {
    const tables: Table[] = [
      { name: "a_table", columns: [{ name: "x", type: "INT" }] },
      { name: "b_table", columns: [{ name: "y", type: "INT", pk: true }] },
    ];
    const auto = grade(star, tables).automatic;
    expect(auto.find((a) => a.id === "missing_primary_keys")).toMatchObject({ ok: false });
    expect(auto.find((a) => a.id === "orphan_tables")?.detail).toContain("a_table");
  });

  it("skips the orphan check where the reference itself has standalone tables", () => {
    const dashboards = exercises.find(
      (e) => e.slug === "denorm-dashboard-tables",
    ) as ModelingExercise;
    const report = grade(dashboards, referenceTables(dashboards));
    expect(report.automatic.map((a) => a.id)).not.toContain("orphan_tables");
  });
});

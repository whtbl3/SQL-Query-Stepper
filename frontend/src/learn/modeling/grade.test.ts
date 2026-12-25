import { describe, expect, it } from "vitest";
import data from "../practice-data.json";
import { generateSqlDdl } from "./ddl";
import {
  type ModelingExercise,
  type Table,
  fairOf,
  grade,
  inLanguage,
  referenceTables,
  score,
} from "./grade";

const files = import.meta.glob<ModelingExercise>("./*.json", { eager: true, import: "default" });
const exercises = Object.values(files);

describe("Data Modeling content (spec 052)", () => {
  it("has one file for every library card, 66 in all", () => {
    const slugs = data.modeling.map((card) => card.slug).sort();
    expect(slugs).toHaveLength(66);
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

describe("grading without the answer (spec 065)", () => {
  it.each(exercises.map((ex) => [ex.slug, ex] as const))(
    "%s: its `fair` is current (npx vite-node scripts/modeling-fair.ts)",
    (_slug, ex) => {
      expect(ex.fair).toEqual(fairOf(ex));
    },
  );

  it.each(exercises.map((ex) => [ex.slug, ex] as const))(
    "%s: a draft grades the same once the answer is left out",
    (_slug, ex) => {
      const { reference: _r, editorial: _e, alternatives: _a, ...served } = ex;
      const drafts = [
        referenceTables(ex),
        referenceTables(ex).slice(0, 1),
        referenceTables(ex).map((t) => ({
          ...t,
          columns: t.columns.map((c) => ({ ...c, ref: undefined })),
        })),
      ];
      for (const draft of drafts) expect(grade(served, draft)).toEqual(grade(ex, draft));
    },
  );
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

  /** The reference with every table renamed by `rename`, its foreign keys following. */
  const renamed = (ex: ModelingExercise, rename: (name: string) => string): Table[] => {
    const tables = referenceTables(ex);
    const to = new Map(tables.map((t) => [t.name.toLowerCase(), rename(t.name)]));
    return tables.map((t) => ({
      name: rename(t.name),
      columns: t.columns.map((c) => {
        if (!c.ref) return c;
        const [table = "", column] = c.ref.split(".");
        return { ...c, ref: `${to.get(table.toLowerCase()) ?? table}.${column}` };
      }),
    }));
  };

  it.each(exercises.map((ex) => [ex.slug, ex] as const))(
    "%s: the reference passes with singular/plural or upper-case table names",
    (_slug, ex) => {
      const plural = (n: string) => (n.endsWith("s") ? n.slice(0, -1) : `${n}s`);
      for (const rename of [plural, (n: string) => n.toUpperCase()]) {
        const { passed, total } = score(grade(ex, renamed(ex, rename)));
        expect(passed, rename(ex.reference?.tables[0]?.name ?? "")).toBe(total);
      }
    },
  );

  it("a foreign key to a column its target lacks does not count", () => {
    const tables = referenceTables(star).map((t) => ({
      ...t,
      columns: t.columns.map((c) => (c.ref ? { ...c, ref: `${c.ref.split(".")[0]}.nope` } : c)),
    }));
    expect(grade(star, tables).relationships.every((r) => !r.ok)).toBe(true);
  });

  it("reports in English when the brief is in English, with the same score", () => {
    for (const ex of exercises) {
      const vi = grade(ex, referenceTables(ex));
      const en = grade(inLanguage(ex, "en"), referenceTables(ex));
      expect(score(en), ex.slug).toEqual(score(vi));
      const texts = [
        ...en.entities.map((e) => e.description),
        ...en.relationships.map((r) => r.text),
        ...en.questions.map((q) => q.text),
        ...en.automatic.map((a) => a.text),
        ...en.selfCheck.map((s) => s.text),
      ];
      for (const t of texts)
        expect(t, ex.slug).not.toMatch(/[ăâđêôơưạảấầẩẫậắằẳẵặẹẻẽếềểễệịỉĩọỏốồổỗộớờởỡợụủũứừửữựỳỷỹỵ]/i);
    }
    expect(inLanguage(star, "vi")).toBe(star);
  });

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

describe("smart semantic & graph rubric", () => {
  const star = exercises.find((e) => e.slug === "ecommerce-star") as ModelingExercise;
  const vault = exercises.find((e) => e.slug === "vault-customer-360") as ModelingExercise;

  it.each(exercises.map((ex) => [ex.slug, ex] as const))(
    "%s: its reference schema scores 100/100 with zero type warnings",
    (_slug, ex) => {
      const report = grade(ex, referenceTables(ex));
      expect(report.rubric.typeWarnings).toEqual([]);
      expect(report.rubric.score).toBe(100);
      expect(report.rubric.passed).toBe(true);
    },
  );

  it("grades a blank-canvas semantic Kimball design as 100/100 and awards bonus points", () => {
    const draft: Table[] = [
      {
        name: "fct_order_items",
        columns: [
          { name: "order_item_sk", type: "INT", pk: true },
          { name: "customer_sk", type: "INT", ref: "dim_customer.customer_sk" },
          { name: "product_sk", type: "INT", ref: "dim_product.product_sk" },
          { name: "date_sk", type: "INT", ref: "dim_calendar.date_sk" },
          { name: "qty", type: "INT" },
          { name: "net_revenue", type: "DECIMAL" },
          { name: "discount", type: "DOUBLE" },
        ],
      },
      {
        name: "dim_customer",
        columns: [
          { name: "customer_sk", type: "INT", pk: true },
          { name: "customer_name", type: "STRING" },
          { name: "customer_email", type: "STRING" },
          { name: "city", type: "STRING" },
          { name: "country", type: "STRING" },
        ],
      },
      {
        name: "dim_product",
        columns: [
          { name: "product_sk", type: "INT", pk: true },
          { name: "product_category", type: "STRING" },
          { name: "unit_price", type: "DOUBLE" },
          { name: "brand", type: "STRING" },
        ],
      },
      {
        name: "dim_calendar",
        columns: [
          { name: "date_sk", type: "INT", pk: true },
          { name: "weekday", type: "STRING" },
          { name: "month_num", type: "INT" },
          { name: "qtr", type: "INT" },
          { name: "calendar_year", type: "INT" },
        ],
      },
    ];
    const report = grade(star, draft);
    expect(report.rubric.score).toBe(100);
    expect(report.rubric.passed).toBe(true);
    expect(report.rubric.bonusEarned).toBe(15);
    expect(report.bonus.every((b) => b.auto && b.earned)).toBe(true);
  });

  it("flags missing join paths when tables have columns but no FK link", () => {
    const tables = referenceTables(star).map((t) => ({
      ...t,
      columns: t.columns.map((c) => ({ ...c, ref: undefined })),
    }));
    const report = grade(star, tables);
    expect(report.questions.some((q) => !q.ok && q.detail?.includes("Missing join path"))).toBe(
      true,
    );
    expect(report.rubric.passed).toBe(false);
  });

  it("detects reversed FK direction from Dimension to Fact", () => {
    const tables = referenceTables(star).map((t) => {
      if (t.name === "fact_orders") {
        return {
          ...t,
          columns: t.columns.map((c) => (c.name === "customer_id" ? { ...c, ref: undefined } : c)),
        };
      }
      if (t.name === "dim_customers") {
        return {
          ...t,
          columns: [...t.columns, { name: "order_id", type: "INT", ref: "fact_orders.order_id" }],
        };
      }
      return t;
    });
    const report = grade(star, tables);
    expect(report.relationships.some((r) => !r.ok && r.detail?.startsWith("Reversed FK:"))).toBe(
      true,
    );
    expect(report.rubric.passed).toBe(false);
  });

  it("warns and deducts hygiene points when measures or temporal columns use STRING", () => {
    const tables = referenceTables(star).map((t) =>
      t.name === "fact_orders"
        ? {
            ...t,
            columns: t.columns.map((c) =>
              c.name === "total_amount" ? { ...c, type: "STRING" } : c,
            ),
          }
        : t,
    );
    const report = grade(star, tables);
    expect(report.rubric.typeWarnings.length).toBe(1);
    expect(report.rubric.typeWarnings[0]).toContain("fact_orders.total_amount");
    const hygiene = report.rubric.breakdown.find((b) => b.id === "hygiene");
    expect(hygiene?.earned).toBe(16);
  });

  it("auto-detects descriptive columns in fact tables and Data Vault hub violations", () => {
    const dirtyFact = referenceTables(star).map((t) =>
      t.name === "fact_orders"
        ? { ...t, columns: [...t.columns, { name: "customer_name", type: "STRING" }] }
        : t,
    );
    const factAuto = grade(star, dirtyFact).automatic;
    expect(factAuto.find((a) => a.id === "descriptive_in_fact")).toMatchObject({ ok: false });

    const dirtyVault = referenceTables(vault).map((t) =>
      t.name === "hub_customer"
        ? {
            ...t,
            columns: t.columns
              .filter((c) => c.name !== "load_date")
              .concat({ name: "email", type: "STRING" }),
          }
        : t,
    );
    const vaultAuto = grade(vault, dirtyVault).automatic;
    expect(vaultAuto.find((a) => a.id === "attributes_on_hub")).toMatchObject({ ok: false });
    expect(vaultAuto.find((a) => a.id === "missing_load_date")).toMatchObject({ ok: false });
  });

  it("generates SQL DDL topologically with dimensions before fact tables", () => {
    const ddl = generateSqlDdl(referenceTables(star));
    expect(ddl.indexOf("CREATE TABLE dim_customers")).toBeLessThan(
      ddl.indexOf("CREATE TABLE fact_orders"),
    );
    expect(ddl).toContain("REFERENCES dim_customers(customer_id)");
    expect(ddl).toContain("DOUBLE PRECISION");
  });
});

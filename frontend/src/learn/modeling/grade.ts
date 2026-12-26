/** Data Modeling exercises (spec 052): their content, and the check of a drafted schema
 *  against an exercise's own rules using a deterministic Semantic + Graph Topology 100-point
 *  Rubric engine. The check is pure: tables in, a report out. */

export interface Column {
  name: string;
  type: string;
  pk?: boolean;
  notNull?: boolean;
  /** The column this one points at, as `table.column`; set makes it a foreign key. */
  ref?: string;
}

export interface Table {
  name: string;
  columns: Column[];
}

export interface Entity {
  role: string;
  description: string;
  nameHints: string[];
  /** Required columns; `a|b` accepts either name. */
  columns: string[];
  minForeignKeys: number;
}

export interface Rules {
  entities: Entity[];
  relationships: { from: string; to: string; cardinality: string; description: string }[];
  antiPatterns: { id: string; text: string; severity: string }[];
  bonus: { id: string; text: string; points: number }[];
}

interface ReferenceColumn {
  name: string;
  type: string;
  isPrimaryKey?: boolean;
  isForeignKey?: boolean;
  references?: string;
}

export interface ModelingExercise {
  slug: string;
  title: string;
  level: string;
  topic: string;
  domain: string;
  summary: string;
  points: string[];
  scenario: string;
  questions: { id: string; text: string; concepts: string[] }[];
  constraints: string[];
  hints: string[];
  /** The answer (spec 065): the server sends these three only once chalk opened them. */
  alternatives?: { name: string; description: string; tradeoff: string; valid: boolean }[];
  editorial?: string;
  reference?: { tables: { name: string; columns: ReferenceColumn[] }[] };
  rules: Rules;
  /** The rules the reference meets, worked out at build time (scripts/modeling-fair.ts), so
   *  a draft is checked without the reference in the browser. */
  fair?: Fair;
  /** Whether the answer was left out, and what opening it costs. */
  solution_locked?: boolean;
  /** The brief in English, as LeetData wrote it (the page's EN/VI switch). */
  en?: {
    title: string;
    scenario: string;
    questions: string[];
    constraints: string[];
    hints: string[];
    editorial?: string;
    alternatives?: { name: string; description: string; tradeoff: string }[];
    /** The rules' descriptions, in the order of `rules.entities`, `rules.relationships`… */
    entities?: string[];
    relationships?: string[];
    antiPatterns?: string[];
    bonus?: string[];
  };
}

/** The exercise with its rules and questions in English, when it has them, so the check's
 *  report reads in the brief's language. The same object while the language is Vietnamese. */
export function inLanguage(ex: ModelingExercise, lang: "en" | "vi"): ModelingExercise {
  const en = lang === "en" ? ex.en : undefined;
  if (!en) return ex;
  const or = <T>(texts: string[] | undefined, i: number, fallback: T) => texts?.[i] || fallback;
  return {
    ...ex,
    questions: ex.questions.map((q, i) => ({ ...q, text: or(en.questions, i, q.text) })),
    rules: {
      ...ex.rules,
      entities: ex.rules.entities.map((e, i) => ({
        ...e,
        description: or(en.entities, i, e.description),
      })),
      relationships: ex.rules.relationships.map((r, i) => ({
        ...r,
        description: or(en.relationships, i, r.description),
      })),
      antiPatterns: ex.rules.antiPatterns.map((a, i) => ({
        ...a,
        text: or(en.antiPatterns, i, a.text),
      })),
      bonus: ex.rules.bonus.map((b, i) => ({ ...b, text: or(en.bonus, i, b.text) })),
    },
  };
}

/** The exercise's reference schema as draft tables. */
export function referenceTables(ex: Pick<ModelingExercise, "reference">): Table[] {
  return (ex.reference?.tables ?? []).map((t) => ({
    name: t.name,
    columns: t.columns.map((c) => ({
      name: c.name,
      type: c.type,
      ...(c.isPrimaryKey ? { pk: true } : {}),
      ...(c.references ? { ref: c.references } : {}),
    })),
  }));
}

export type EntityStatus = "ok" | "partial" | "missing";

export interface EntityResult {
  role: string;
  description: string;
  status: EntityStatus;
  table: string | null;
  missingColumns: string[];
  foreignKeys: { need: number; have: number };
}

export interface CheckResult {
  id: string;
  text: string;
  ok: boolean;
  detail?: string;
}

export interface BonusResult {
  id: string;
  text: string;
  points: number;
  earned: boolean;
  auto: boolean;
}

export interface RubricBreakdown {
  id: "entities" | "relationships" | "queries" | "hygiene";
  earned: number;
  max: number;
}

export interface RubricSummary {
  score: number;
  passScore: 80;
  passed: boolean;
  bonusEarned: number;
  bonusMax: number;
  typeWarnings: string[];
  breakdown: RubricBreakdown[];
}

export interface Report {
  entities: EntityResult[];
  relationships: CheckResult[];
  questions: CheckResult[];
  automatic: CheckResult[];
  bonus: BonusResult[];
  /** Anti-patterns and bonus points the check cannot see; the reader judges them. */
  selfCheck: { id: string; text: string; kind: "anti" | "bonus" }[];
  rubric: RubricSummary;
}

const low = (s: string) => s.trim().toLowerCase();
const refTable = (ref: string) => low(ref.split(".")[0] ?? "");

/** A table name without its modeling prefix or plural: `dim_dates`, `dim_date` and `dates`
 *  all read `date`; `sat_customer_crm` reads `customer_crm`. */
const stem = (s: string) =>
  low(s)
    .replace(/^(dim|fact|fct|hub|sat|link|lnk|stg|tbl|d|f)_(?=.)/, "")
    .replace(/ies$/, "y")
    .replace(/(?<=[^s])s$/, "");

/** Curated domain synonym clusters for semantic column equivalence. */
const SYNONYM_CLUSTERS: readonly (readonly string[])[] = [
  ["quantity", "qty", "item_qty", "item_quantity", "units", "unit_count"],
  [
    "total_amount",
    "net_revenue",
    "gross_revenue",
    "revenue",
    "sales_amount",
    "order_amount",
    "line_total",
    "extended_price",
    "total_price",
    "net_amount",
  ],
  ["amount", "payment_amount", "transaction_amount", "charge_amount"],
  ["price", "unit_price", "list_price", "item_price", "selling_price"],
  ["discount_amount", "discount", "discount_value", "promo_discount"],
  ["name", "full_name", "display_name"],
  ["day_of_week", "weekday", "dow", "day_name"],
  ["month", "month_num", "month_number", "calendar_month"],
  ["quarter", "quarter_num", "calendar_quarter", "qtr"],
  ["year", "year_num", "calendar_year"],
  ["is_weekend", "weekend_flag", "weekend"],
  ["valid_from", "effective_from", "start_date", "valid_start", "effective_start", "from_date"],
  ["valid_to", "effective_to", "end_date", "valid_end", "effective_end", "to_date"],
  ["is_current", "current_flag", "is_active", "active_flag"],
  ["load_date", "load_dts", "loaded_at", "load_timestamp"],
  ["record_source", "rec_src", "source_system"],
];

const SYNONYM_MAP = new Map<string, Set<string>>();
for (const cluster of SYNONYM_CLUSTERS) {
  const members = new Set(cluster);
  for (const word of cluster) {
    SYNONYM_MAP.set(word, members);
  }
}

/** Curated domain stem groups for flexible table matching (e.g. fact_order_items -> fact_orders). */
const TABLE_STEM_GROUPS: readonly (readonly string[])[] = [
  ["order", "order_item", "order_line", "line_item", "sale", "purchase"],
  ["date", "calendar", "time"],
  ["product", "item", "sku"],
  ["customer", "client", "buyer"],
];

const FORBIDDEN_FACT_DESCRIPTIVE = new Set([
  "email",
  "customer_email",
  "customer_name",
  "full_name",
  "product_name",
  "category",
  "subcategory",
  "brand",
  "city",
  "state",
  "country",
  "address",
  "phone",
  "department_name",
  "patient_name",
  "genre",
]);

const NUMERIC_MEASURE_RE =
  /^(quantity|qty|total_amount|net_revenue|gross_revenue|revenue|sales_amount|line_total|extended_price|unit_price|list_price|discount_amount|refund_amount|shipping_cost|daily_budget|fare)$/i;

const TEMPORAL_COL_RE =
  /^(valid_from|valid_to|effective_from|effective_to|load_date|created_at|updated_at|started_at|ended_at)$/i;

const HUB_KEY_RE = /(?:_id|_key|_hk|_hash_key|_code|_number|_sku|_mrn)$|^npi$/i;

const NUMERIC_TYPES = new Set(["INT", "BIGINT", "DOUBLE", "DECIMAL", "FLOAT", "NUMERIC"]);
const TEMPORAL_TYPES = new Set(["DATE", "TIMESTAMP", "DATETIME"]);

/** Exact column match (used when calibrating `fairRules` against reference schemas). */
function hasExactColumn(table: Table, required: string): boolean {
  const names = required.split("|").map(low);
  return table.columns.some((c) => names.includes(low(c.name)));
}

/** Strips `<x>_id` / `<x>_key` / `<x>_sk` / `<x>_hk` / `<x>_hash_key` to `<x>`. */
function surrogateBase(colName: string): string | null {
  const m = /^(.+)_(id|key|sk|hk|hash_key)$/.exec(colName);
  return m ? m[1] : null;
}

/** Normalizes a column name relative to its table/role own stem: `customer_name` -> `name`. */
function stripOwnPrefix(colName: string, stems: Set<string>): string | null {
  for (const s of stems) {
    if (s.length < 2) continue;
    const prefix = `${s}_`;
    if (colName.startsWith(prefix)) {
      const rest = colName.slice(prefix.length);
      // Never strip `<own>_id` to bare `id` to avoid colliding with unrelated FK columns.
      if (rest && rest !== "id") return rest;
    }
  }
  return null;
}

/** Semantic column match for learner drafts: exact -> own-entity prefix -> surrogate suffix -> synonym cluster. */
function hasSemanticColumn(table: Table, required: string, entityRole?: string): boolean {
  if (hasExactColumn(table, required)) return true;

  const ownStems = new Set<string>([stem(table.name)]);
  if (entityRole) ownStems.add(stem(entityRole));
  // Handle singular/plural stems of table words like `customers` -> `customer`.
  const targets = required.split("|").map(low);

  for (const col of table.columns) {
    const c = low(col.name);
    const cStripped = stripOwnPrefix(c, ownStems);
    const cBase = surrogateBase(c);
    const cSyns = SYNONYM_MAP.get(c);
    const cStrippedSyns = cStripped ? SYNONYM_MAP.get(cStripped) : undefined;

    for (const target of targets) {
      const tStripped = stripOwnPrefix(target, ownStems);
      // 1. Own-entity prefix equivalence (customer_name <-> name, product_category <-> category)
      if (cStripped === target || tStripped === c || (cStripped && cStripped === tStripped)) {
        return true;
      }
      // 2. Surrogate key suffix equivalence (customer_sk <-> customer_id <-> customer_hk)
      const tBase = surrogateBase(target);
      if (cBase && tBase && cBase === tBase) {
        return true;
      }
      // 3. Synonym clusters (bidirectional, including stripped form)
      if (cSyns?.has(target) || (tStripped && cSyns?.has(tStripped))) {
        return true;
      }
      if (cStrippedSyns?.has(target) || (tStripped && cStrippedSyns?.has(tStripped))) {
        return true;
      }
    }
  }
  return false;
}

/** A foreign key lands: its table is in the draft and, when it names one, so is its column. */
function pointsAt(c: Column, to: Table): boolean {
  if (!c.ref || refTable(c.ref) !== low(to.name)) return false;
  const col = c.ref.split(".")[1];
  return !col || hasExactColumn(to, col) || hasSemanticColumn(to, col);
}

/** Checks whether a table name/role behaves like a Fact table in dimensional modeling. */
function isFactRole(role: string): boolean {
  return /^(fact|fct)_|_facts?$/i.test(role);
}

/** Matches required entities to draft tables. `semantic=false` preserves exact `fairOf()` behavior. */
function matchEntities(entities: Entity[], tables: Table[], semantic = false): Map<string, Table> {
  const taken = new Set<string>();
  const found = new Map<string, Table>();
  const byName = (same: (name: string, hint: string) => boolean) => {
    for (const e of entities) {
      if (found.has(e.role)) continue;
      const hints = [e.role, ...e.nameHints].map(low);
      const hit = tables.find((t) => {
        const name = low(t.name);
        return !taken.has(name) && hints.some((h) => same(name, h));
      });
      if (hit) {
        found.set(e.role, hit);
        taken.add(low(hit.name));
      }
    }
  };
  byName((name, hint) => name === hint);
  byName((name, hint) => stem(name) === stem(hint));
  byName((name, hint) => name.length >= 3 && (name.includes(hint) || hint.includes(name)));

  // Pass 3.5 (draft grading only): domain stem alias + topology compatibility
  if (semantic) {
    for (const e of entities) {
      if (found.has(e.role) || e.description === IMPLICIT) continue;
      const roleStem = stem(e.role);
      const group = TABLE_STEM_GROUPS.find((g) => g.includes(roleStem));
      if (!group) continue;
      const factRole = isFactRole(e.role) || e.minForeignKeys >= 2;
      const candidates = tables.filter((t) => {
        const name = low(t.name);
        if (taken.has(name)) return false;
        const tStem = stem(t.name);
        if (!group.includes(tStem)) return false;
        if (factRole && tables.length > 1) {
          const outFks = t.columns.filter((c) => c.ref).length;
          const hasNum = t.columns.some((c) => NUMERIC_TYPES.has(c.type.toUpperCase()));
          if (outFks === 0 && !hasNum) return false;
        }
        return true;
      });
      if (candidates.length > 0) {
        candidates.sort((a, b) => {
          const aScore =
            e.columns.filter((req) => hasSemanticColumn(a, req, e.role)).length * 10 +
            Math.min(a.columns.filter((c) => c.ref).length, e.minForeignKeys) * 2;
          const bScore =
            e.columns.filter((req) => hasSemanticColumn(b, req, e.role)).length * 10 +
            Math.min(b.columns.filter((c) => c.ref).length, e.minForeignKeys) * 2;
          return bScore - aScore;
        });
        found.set(e.role, candidates[0]);
        taken.add(low(candidates[0].name));
      }
    }
  }

  // Pass 4: column overlap fallback (half at least)
  for (const e of entities) {
    if (found.has(e.role) || e.columns.length === 0) continue;
    if (e.description === IMPLICIT && e.columns.length < 2) continue;
    let best: Table | null = null;
    let bestShare = 0;
    let bestFkFit = -1;
    for (const t of tables) {
      if (taken.has(low(t.name))) continue;
      const matches = e.columns.filter((c) =>
        semantic ? hasSemanticColumn(t, c, e.role) : hasExactColumn(t, c),
      ).length;
      const share = matches / e.columns.length;
      const fkFit = semantic
        ? Math.min(t.columns.filter((c) => c.ref).length, e.minForeignKeys)
        : 0;
      if (share >= 0.5 && (share > bestShare || (share === bestShare && fkFit > bestFkFit))) {
        best = t;
        bestShare = share;
        bestFkFit = fkFit;
      }
    }
    if (best) {
      found.set(e.role, best);
      taken.add(low(best.name));
    }
  }
  return found;
}

/** Tables with no foreign key in or out, when there is more than one table. */
function orphans(tables: Table[]): string[] {
  if (tables.length < 2) return [];
  const names = new Set(tables.map((t) => low(t.name)));
  const linked = new Set<string>();
  for (const t of tables) {
    for (const c of t.columns) {
      const target = c.ref ? refTable(c.ref) : "";
      if (target && names.has(target) && target !== low(t.name)) {
        linked.add(low(t.name));
        linked.add(target);
      }
    }
  }
  return tables.filter((t) => !linked.has(low(t.name))).map((t) => t.name);
}

/** Undirected FK adjacency list for join-path reachability checks. */
function buildFkGraph(tables: Table[]): Map<string, Set<string>> {
  const byName = new Map(tables.map((t) => [low(t.name), t]));
  const adj = new Map<string, Set<string>>();
  for (const t of tables) adj.set(low(t.name), new Set());
  for (const t of tables) {
    const u = low(t.name);
    for (const c of t.columns) {
      if (!c.ref) continue;
      const target = byName.get(refTable(c.ref));
      if (!target || !pointsAt(c, target)) continue;
      const v = low(target.name);
      if (u !== v) {
        adj.get(u)?.add(v);
        adj.get(v)?.add(u);
      }
    }
  }
  return adj;
}

/** Checks whether all given table names lie in one connected FK component. */
function areJoinable(graph: Map<string, Set<string>>, tableNames: string[]): boolean {
  const unique = [...new Set(tableNames.map(low))];
  if (unique.length < 2) return true;
  const start = unique[0];
  const seen = new Set<string>([start]);
  const queue: string[] = [start];
  while (queue.length > 0) {
    const cur = queue.shift() as string;
    for (const next of graph.get(cur) ?? []) {
      if (!seen.has(next)) {
        seen.add(next);
        queue.push(next);
      }
    }
  }
  return unique.every((n) => seen.has(n));
}

/** A table has a key: a primary key column, or a composite one the reference schemas use
 *  unmarked: two foreign keys (a junction table), or a foreign key and a point in time (a
 *  history table or Data Vault satellite: hash key + load_date). */
function keyed(t: Table): boolean {
  if (t.columns.some((c) => c.pk)) return true;
  const fks = t.columns.filter((c) => c.ref).length;
  const when = t.columns.some((c) => !c.ref && (c.type === "DATE" || c.type === "TIMESTAMP"));
  return fks >= 2 || (fks === 1 && when);
}

type Exercise = Pick<ModelingExercise, "rules" | "reference" | "questions" | "fair">;

/** What grading needs from the reference schema, and no more: the rules it meets, the
 *  question concepts it has, and whether its tables are all linked. */
export interface Fair {
  /** Each entity's columns the reference has, by the entity's place in `rules.entities`. */
  columns: string[][];
  /** The places in `rules.relationships` the reference meets. */
  relationships: number[];
  concepts: Record<string, string[]>;
  linked: boolean;
}

const IMPLICIT = "\0implicit";

/** Tables the relationships and question concepts name that no entity stands for. They are
 *  matched like entities (by name, stem, or two or more of their concept columns) so a
 *  draft that names them `dim_date` or `customer_crm` is not failed, but they are not
 *  graded as entities themselves. */
function implicitEntities(rules: Rules, questions: Exercise["questions"]): Entity[] {
  const named = new Set(rules.entities.flatMap((e) => [e.role, ...e.nameHints].map(low)));
  const columns = new Map<string, Set<string>>();
  const add = (table: string, column?: string) => {
    const key = low(table);
    if (!key || named.has(key)) return;
    if (!columns.has(key)) columns.set(key, new Set());
    if (column) columns.get(key)?.add(column);
  };
  for (const r of rules.relationships) {
    add(r.from);
    add(r.to);
  }
  for (const q of questions) {
    for (const c of q.concepts) {
      const dot = c.indexOf(".");
      add(c.slice(0, dot), c.slice(dot + 1));
    }
  }
  return [...columns].map(([role, cols]) => ({
    role,
    description: IMPLICIT,
    nameHints: [],
    columns: [...cols],
    minForeignKeys: 0,
  }));
}

/** A rule's side in a draft: a role's matched table, else a table of that name. */
function resolver(
  rules: Rules,
  tables: Table[],
  questions: Exercise["questions"],
  semantic = false,
) {
  const found = matchEntities(
    [...rules.entities, ...implicitEntities(rules, questions)],
    tables,
    semantic,
  );
  const resolve = (side: string) =>
    found.get(side) ?? found.get(low(side)) ?? tables.find((t) => low(t.name) === low(side));
  return { found, resolve };
}

const conceptMet = (
  resolve: (side: string) => Table | undefined,
  concept: string,
  semantic = false,
) => {
  const dot = concept.indexOf(".");
  const role = concept.slice(0, dot);
  const col = concept.slice(dot + 1);
  const table = resolve(role);
  if (!table) return false;
  return semantic ? hasSemanticColumn(table, col, role) : hasExactColumn(table, col);
};

const fair = new WeakMap<Exercise, Rules & { concepts: Map<string, string[]> }>();

/** The rules a draft is held to: only what the exercise's own reference schema meets. A
 *  few source rules name a column the reference never has; they would fail every draft. */
function fairRules(ex: Exercise): Rules & { concepts: Map<string, string[]> } {
  const known = fair.get(ex);
  if (known) return known;
  if (ex.fair) {
    // By place, so the rules' text stays in the brief's language (inLanguage).
    const kept = new Set(ex.fair.relationships);
    const columns = ex.fair.columns;
    const rules = {
      ...ex.rules,
      entities: ex.rules.entities.map((e, i) => ({ ...e, columns: columns[i] ?? e.columns })),
      relationships: ex.rules.relationships.filter((_r, i) => kept.has(i)),
      concepts: new Map(Object.entries(ex.fair.concepts)),
    };
    fair.set(ex, rules);
    return rules;
  }
  const reference = referenceTables(ex);
  const { found, resolve } = resolver(ex.rules, reference, ex.questions, false);
  const rules = {
    ...ex.rules,
    entities: ex.rules.entities.map((e) => {
      const table = found.get(e.role);
      return table ? { ...e, columns: e.columns.filter((c) => hasExactColumn(table, c)) } : e;
    }),
    relationships: ex.rules.relationships.filter((r) => {
      const from = resolve(r.from);
      const to = resolve(r.to);
      return from && to && from.columns.some((c) => pointsAt(c, to));
    }),
    concepts: new Map(
      ex.questions.map((q) => [q.id, q.concepts.filter((c) => conceptMet(resolve, c, false))]),
    ),
  };
  fair.set(ex, rules);
  return rules;
}

/** Collects column data-type hygiene warnings for unambiguous measures and temporal columns. */
function detectTypeWarnings(tables: Table[]): string[] {
  const warnings: string[] = [];
  for (const t of tables) {
    for (const c of t.columns) {
      const typ = c.type.toUpperCase();
      if (NUMERIC_MEASURE_RE.test(c.name) && !NUMERIC_TYPES.has(typ)) {
        warnings.push(
          `${t.name}.${c.name} is ${c.type} (expected numeric: INT, DECIMAL, or DOUBLE)`,
        );
      } else if (TEMPORAL_COL_RE.test(c.name) && !TEMPORAL_TYPES.has(typ)) {
        warnings.push(`${t.name}.${c.name} is ${c.type} (expected DATE or TIMESTAMP)`);
      }
    }
  }
  return warnings;
}

/** Evaluates a bonus rule deterministically when a structural/column detector matches. */
function evalBonus(
  b: { id: string; text: string; points: number },
  tables: Table[],
  resolve: (side: string) => Table | undefined,
  found: Map<string, Table>,
  rules: Rules,
): BonusResult {
  const id = low(b.id);
  const hasAnyCol = (col: string) => tables.some((t) => hasSemanticColumn(t, col));
  const factTables = rules.entities
    .filter((e) => isFactRole(e.role) || e.minForeignKeys >= 2)
    .map((e) => found.get(e.role))
    .filter((t): t is Table => Boolean(t));

  if (id === "discount_measure") {
    const scope = factTables.length > 0 ? factTables : tables;
    return {
      ...b,
      auto: true,
      earned: scope.some((t) => hasSemanticColumn(t, "discount_amount")),
    };
  }
  if (id === "brand_attribute") {
    return { ...b, auto: true, earned: hasAnyCol("brand|brand_name") };
  }
  if (id === "geography_hierarchy") {
    const earned = tables.some((t) => {
      const hits =
        Number(hasSemanticColumn(t, "city")) +
        Number(hasSemanticColumn(t, "state|province|region")) +
        Number(hasSemanticColumn(t, "country"));
      return hits >= 2;
    });
    return { ...b, auto: true, earned };
  }
  if (id === "date_dimension") {
    const dateTable =
      resolve("dim_dates") ??
      resolve("dim_date") ??
      tables.find((t) => ["date", "calendar"].includes(stem(t.name)));
    const attrCount = dateTable
      ? ["year", "month", "quarter", "day_of_week"].filter((c) =>
          hasSemanticColumn(dateTable, c, "dim_dates"),
        ).length
      : 0;
    const hasIncomingFk =
      dateTable !== undefined &&
      tables.some((t) => t !== dateTable && t.columns.some((c) => pointsAt(c, dateTable)));
    return { ...b, auto: true, earned: attrCount >= 3 && hasIncomingFk };
  }
  if (id === "actor_tracking") {
    return {
      ...b,
      auto: true,
      earned: tables.some(
        (t) => hasSemanticColumn(t, "actor_type") && hasSemanticColumn(t, "actor_id"),
      ),
    };
  }

  // Generic deterministic detectors for explicit identifier-based bonuses.
  if (id.endsWith("_attribute") && id.length > "_attribute".length) {
    const col = id.slice(0, -"_attribute".length);
    return { ...b, auto: true, earned: hasAnyCol(col) };
  }
  if (id.endsWith("_table") || id.endsWith("_hub") || id.endsWith("_dimension")) {
    const suffix = id.endsWith("_table") ? "_table" : id.endsWith("_hub") ? "_hub" : "_dimension";
    const target = stem(id.slice(0, -suffix.length));
    const earned = tables.some((t) => {
      const s = stem(t.name);
      return target.length >= 3 && (s === target || s.includes(target));
    });
    return { ...b, auto: true, earned };
  }

  // Known exact column-name bonus ids (e.g. built_at, cost_price, daily_budget, churn_rate).
  if (
    /^(built_at|cost_price|daily_budget|deductible|churn_rate|change_reason|coverage_limit|customer_tenure)$/.test(
      id,
    )
  ) {
    return { ...b, auto: true, earned: hasAnyCol(id) };
  }

  return { ...b, auto: false, earned: false };
}

/** Computes the weighted 100-point rubric from the graded report sections. */
function computeRubric(
  entities: EntityResult[],
  relationships: CheckResult[],
  questions: CheckResult[],
  automatic: CheckResult[],
  bonus: BonusResult[],
  tables: Table[],
  typeWarnings: string[],
): RubricSummary {
  const bonusEarned = bonus.reduce((sum, b) => sum + (b.earned ? b.points : 0), 0);
  const bonusMax = bonus.reduce((sum, b) => sum + b.points, 0);

  if (tables.length === 0) {
    return {
      score: 0,
      passScore: 80,
      passed: false,
      bonusEarned: 0,
      bonusMax,
      typeWarnings: [],
      breakdown: [
        { id: "entities", earned: 0, max: 30 },
        { id: "relationships", earned: 0, max: 25 },
        { id: "queries", earned: 0, max: 25 },
        { id: "hygiene", earned: 0, max: 20 },
      ],
    };
  }

  // 1. Entities & Columns (30 pts)
  const entityScores = entities.map((e) => {
    if (e.status === "ok") return 1;
    if (e.status === "missing") return 0;
    const matchedCols = Math.max(0, 1 - e.missingColumns.length * 0.25);
    const fkRatio =
      e.foreignKeys.need > 0 ? Math.min(1, e.foreignKeys.have / e.foreignKeys.need) : 1;
    return 0.35 + 0.65 * matchedCols * fkRatio;
  });
  const entityEarned =
    entities.length > 0
      ? Math.round((30 * entityScores.reduce((a, b) => a + b, 0)) / entities.length)
      : 30;

  // 2. Keys & Relationships (25 pts)
  const keyedCount = tables.filter(keyed).length;
  const pkRatio = keyedCount / tables.length;
  const relEarned =
    relationships.length > 0
      ? Math.round(
          10 * pkRatio + (15 * relationships.filter((r) => r.ok).length) / relationships.length,
        )
      : Math.round(25 * pkRatio);

  // 3. Business Query Join-Paths (25 pts)
  const matchedEntitiesCount = entities.filter((e) => e.status !== "missing").length;
  const entityMatchShare = entities.length > 0 ? matchedEntitiesCount / entities.length : 1;
  const queryEarned =
    questions.length > 0
      ? Math.round((25 * questions.filter((q) => q.ok).length) / questions.length)
      : Math.round(25 * entityMatchShare);

  // 4. Data Types & Hygiene (20 pts)
  const failedAnti = automatic.filter((a) => !a.ok && a.id !== "missing_primary_keys").length;
  const rawHygiene = 20 * entityMatchShare - failedAnti * 6 - typeWarnings.length * 4;
  const hygieneEarned = Math.max(0, Math.min(20, Math.round(rawHygiene)));

  const totalScore = Math.max(
    0,
    Math.min(100, entityEarned + relEarned + queryEarned + hygieneEarned),
  );
  const hasMissingEntity = entities.some((e) => e.status === "missing");
  const hasMissingPk = automatic.some((a) => a.id === "missing_primary_keys" && !a.ok);
  const hasReversedFk = relationships.some((r) => !r.ok && r.detail?.startsWith("Reversed FK:"));

  return {
    score: totalScore,
    passScore: 80,
    passed: totalScore >= 80 && !hasMissingEntity && !hasMissingPk && !hasReversedFk,
    bonusEarned,
    bonusMax,
    typeWarnings,
    breakdown: [
      { id: "entities", earned: entityEarned, max: 30 },
      { id: "relationships", earned: relEarned, max: 25 },
      { id: "queries", earned: queryEarned, max: 25 },
      { id: "hygiene", earned: hygieneEarned, max: 20 },
    ],
  };
}

/** The draft checked against the exercise's rules. Orphan tables count only where the
 *  exercise's own reference schema has none (denormalized and audit tables stand alone). */
export function grade(ex: Exercise, tables: Table[]): Report {
  const rules = fairRules(ex);
  const { found, resolve } = resolver(rules, tables, ex.questions, true);
  const graph = buildFkGraph(tables);
  const linked = ex.fair ? ex.fair.linked : orphans(referenceTables(ex)).length === 0;

  const entities: EntityResult[] = rules.entities.map((e) => {
    const table = found.get(e.role) ?? null;
    if (!table) {
      return {
        role: e.role,
        description: e.description,
        status: "missing",
        table: null,
        missingColumns: e.columns,
        foreignKeys: { need: e.minForeignKeys, have: 0 },
      };
    }
    const missingColumns = e.columns.filter((c) => !hasSemanticColumn(table, c, e.role));
    const have = table.columns.filter((c) => c.ref).length;
    const ok = missingColumns.length === 0 && have >= e.minForeignKeys;
    return {
      role: e.role,
      description: e.description,
      status: ok ? "ok" : "partial",
      table: table.name,
      missingColumns,
      foreignKeys: { need: e.minForeignKeys, have },
    };
  });

  const relationships: CheckResult[] = rules.relationships.map((r, i) => {
    const from = resolve(r.from);
    const to = resolve(r.to);
    const id = `rel-${i}`;
    if (!from || !to) {
      return {
        id,
        text: r.description,
        ok: false,
        detail: `No table for ${!from ? r.from : r.to}`,
      };
    }
    const ok = from.columns.some((c) => pointsAt(c, to));
    if (!ok && to.columns.some((c) => pointsAt(c, from))) {
      return {
        id,
        text: r.description,
        ok: false,
        detail: `Reversed FK: ${to.name} points to ${from.name} (expected ${from.name} -> ${to.name})`,
      };
    }
    return {
      id,
      text: r.description,
      ok,
      detail: ok ? `${from.name} → ${to.name}` : `${from.name} has no foreign key to ${to.name}`,
    };
  });

  const questions: CheckResult[] = ex.questions.map((q) => {
    const reqs = rules.concepts.get(q.id) ?? [];
    const missing = reqs.filter((c) => !conceptMet(resolve, c, true));
    if (missing.length > 0) {
      return {
        id: q.id,
        text: q.text,
        ok: false,
        detail: `Missing: ${missing.join(", ")}`,
      };
    }
    if (linked && rules.relationships.length > 0) {
      const involved = [
        ...new Set(
          reqs
            .map((c) => resolve(c.slice(0, c.indexOf(".")))?.name)
            .filter((name): name is string => Boolean(name)),
        ),
      ];
      if (involved.length >= 2 && !areJoinable(graph, involved)) {
        return {
          id: q.id,
          text: q.text,
          ok: false,
          detail: `Missing join path between ${involved.join(" and ")}`,
        };
      }
    }
    return { id: q.id, text: q.text, ok: true };
  });

  // Track explicitly required columns/concepts per fact role so valid rules never trip descriptive_in_fact.
  const allowedByRole = new Map<string, Set<string>>();
  for (const e of rules.entities) {
    allowedByRole.set(low(e.role), new Set(e.columns.flatMap((c) => c.split("|").map(low))));
  }
  for (const q of ex.questions) {
    for (const c of rules.concepts.get(q.id) ?? []) {
      const dot = c.indexOf(".");
      const r = low(c.slice(0, dot));
      if (!allowedByRole.has(r)) allowedByRole.set(r, new Set());
      allowedByRole.get(r)?.add(low(c.slice(dot + 1)));
    }
  }

  const automatic: CheckResult[] = [];
  const selfCheck: Report["selfCheck"] = [];
  for (const a of rules.antiPatterns) {
    if (a.id === "missing_primary_keys") {
      const without = tables.filter((t) => !keyed(t)).map((t) => t.name);
      automatic.push({
        id: a.id,
        text: a.text,
        ok: tables.length > 0 && without.length === 0,
        ...(without.length ? { detail: `No primary key: ${without.join(", ")}` } : {}),
      });
    } else if (a.id === "orphan_tables" && linked) {
      const alone = orphans(tables);
      automatic.push({
        id: a.id,
        text: a.text,
        ok: tables.length > 0 && alone.length === 0,
        ...(alone.length ? { detail: `Not linked: ${alone.join(", ")}` } : {}),
      });
    } else if (a.id === "descriptive_in_fact") {
      const offending: string[] = [];
      for (const e of rules.entities) {
        if (!(isFactRole(e.role) || e.minForeignKeys >= 2)) continue;
        const t = found.get(e.role);
        if (!t) continue;
        const allowed = allowedByRole.get(low(e.role)) ?? new Set<string>();
        for (const c of t.columns) {
          const name = low(c.name);
          if (c.pk || c.ref || allowed.has(name)) continue;
          if (FORBIDDEN_FACT_DESCRIPTIVE.has(name)) offending.push(`${t.name}.${c.name}`);
        }
      }
      automatic.push({
        id: a.id,
        text: a.text,
        ok: tables.length > 0 && offending.length === 0,
        ...(offending.length
          ? { detail: `Descriptive columns in fact: ${offending.join(", ")}` }
          : {}),
      });
    } else if (a.id === "missing_date_dim") {
      const dateTable =
        resolve("dim_dates") ??
        resolve("dim_date") ??
        tables.find((t) => ["date", "calendar"].includes(stem(t.name)));
      const factLinked =
        dateTable !== undefined &&
        tables.some((t) => t !== dateTable && t.columns.some((c) => pointsAt(c, dateTable)));
      automatic.push({
        id: a.id,
        text: a.text,
        ok: tables.length > 0 && dateTable !== undefined && factLinked,
        ...(!(dateTable && factLinked) ? { detail: "No foreign key to a date dimension" } : {}),
      });
    } else if (a.id === "attributes_on_hub") {
      const badHubs: string[] = [];
      for (const t of tables) {
        if (!/^hub_/i.test(t.name)) continue;
        const badCols = t.columns.filter((c) => {
          if (c.ref) return true;
          if (c.pk) return false;
          if (HUB_KEY_RE.test(c.name)) return false;
          if (hasSemanticColumn({ name: t.name, columns: [c] }, "load_date")) return false;
          if (hasSemanticColumn({ name: t.name, columns: [c] }, "record_source")) return false;
          return true;
        });
        if (badCols.length > 0) {
          badHubs.push(`${t.name} (${badCols.map((c) => c.name).join(", ")})`);
        }
      }
      automatic.push({
        id: a.id,
        text: a.text,
        ok: tables.length > 0 && badHubs.length === 0,
        ...(badHubs.length
          ? { detail: `Hub contains attributes or FKs: ${badHubs.join("; ")}` }
          : {}),
      });
    } else if (a.id === "dates_on_link") {
      const badLinks: string[] = [];
      for (const t of tables) {
        if (!/^(link|lnk)_/i.test(t.name)) continue;
        const dateCols = t.columns.filter((c) =>
          /^(valid_from|valid_to|effective_from|effective_to)$/i.test(c.name),
        );
        if (dateCols.length > 0) {
          badLinks.push(`${t.name} (${dateCols.map((c) => c.name).join(", ")})`);
        }
      }
      automatic.push({
        id: a.id,
        text: a.text,
        ok: tables.length > 0 && badLinks.length === 0,
        ...(badLinks.length ? { detail: `Effectivity dates on link: ${badLinks.join("; ")}` } : {}),
      });
    } else if (a.id === "missing_load_date") {
      const vaultTables = tables.filter((t) => /^(hub|link|lnk|sat)_/i.test(t.name));
      const missingLoad = vaultTables
        .filter((t) => !hasSemanticColumn(t, "load_date"))
        .map((t) => t.name);
      automatic.push({
        id: a.id,
        text: a.text,
        ok: tables.length > 0 && missingLoad.length === 0,
        ...(missingLoad.length ? { detail: `Missing load_date: ${missingLoad.join(", ")}` } : {}),
      });
    } else if (a.id !== "orphan_tables") {
      selfCheck.push({ id: a.id, text: a.text, kind: "anti" });
    }
  }

  const bonus = rules.bonus.map((b) => evalBonus(b, tables, resolve, found, rules));
  for (const b of bonus) {
    if (!b.auto) selfCheck.push({ id: b.id, text: b.text, kind: "bonus" });
  }

  const typeWarnings = detectTypeWarnings(tables);
  const rubric = computeRubric(
    entities,
    relationships,
    questions,
    automatic,
    bonus,
    tables,
    typeWarnings,
  );

  return { entities, relationships, questions, automatic, bonus, selfCheck, rubric };
}

/** The build's work (scripts/modeling-fair.ts): the fair rules of an exercise that still
 *  carries its reference, in a form JSON keeps. */
export function fairOf(ex: Exercise): Fair {
  const { fair: _old, ...whole } = ex;
  const rules = fairRules(whole);
  return {
    columns: rules.entities.map((e) => e.columns),
    relationships: ex.rules.relationships.flatMap((r, i) =>
      rules.relationships.includes(r) ? [i] : [],
    ),
    concepts: Object.fromEntries(rules.concepts),
    linked: orphans(referenceTables(whole)).length === 0,
  };
}

/** How many of a report's machine checks pass, of how many. */
export function score(report: Report): { passed: number; total: number } {
  const checks = [
    ...report.entities.map((e) => e.status === "ok"),
    ...report.relationships.map((r) => r.ok),
    ...report.questions.map((q) => q.ok),
    ...report.automatic.map((a) => a.ok),
  ];
  return { passed: checks.filter(Boolean).length, total: checks.length };
}

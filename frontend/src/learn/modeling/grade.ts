/** Data Modeling exercises (spec 052): their content, and the check of a drafted schema
 *  against an exercise's own rules. The check is pure: tables in, a report out. */

export interface Column {
  name: string;
  type: string;
  pk?: boolean;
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

export interface Report {
  entities: EntityResult[];
  relationships: CheckResult[];
  questions: CheckResult[];
  automatic: CheckResult[];
  /** Anti-patterns and bonus points the check cannot see; the reader judges them. */
  selfCheck: { id: string; text: string; kind: "anti" | "bonus" }[];
}

const low = (s: string) => s.trim().toLowerCase();
const refTable = (ref: string) => low(ref.split(".")[0] ?? "");

function hasColumn(table: Table, required: string): boolean {
  const names = required.split("|").map(low);
  return table.columns.some((c) => names.includes(low(c.name)));
}

/** A table name without its modeling prefix or plural: `dim_dates`, `dim_date` and `dates`
 *  all read `date`; `sat_customer_crm` reads `customer_crm`. */
const stem = (s: string) =>
  low(s)
    .replace(/^(dim|fact|fct|hub|sat|link|lnk|stg|tbl|d|f)_(?=.)/, "")
    .replace(/ies$/, "y")
    .replace(/(?<=[^s])s$/, "");

/** A foreign key lands: its table is in the draft and, when it names one, so is its column. */
function pointsAt(c: Column, to: Table): boolean {
  if (!c.ref || refTable(c.ref) !== low(to.name)) return false;
  const col = c.ref.split(".")[1];
  return !col || hasColumn(to, col);
}

/** A required entity's table: first a name equal to its role or a hint, then one equal
 *  after `stem`, then a name that holds a hint (or is held by one), then, for those left,
 *  the table with the most of its required columns (half at least). */
function matchEntities(entities: Entity[], tables: Table[]): Map<string, Table> {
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
  for (const e of entities) {
    if (found.has(e.role) || e.columns.length === 0) continue;
    if (e.description === IMPLICIT && e.columns.length < 2) continue;
    let best: Table | null = null;
    let bestShare = 0;
    for (const t of tables) {
      if (taken.has(low(t.name))) continue;
      const share = e.columns.filter((c) => hasColumn(t, c)).length / e.columns.length;
      if (share >= 0.5 && share > bestShare) {
        best = t;
        bestShare = share;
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
function resolver(rules: Rules, tables: Table[], questions: Exercise["questions"]) {
  const found = matchEntities([...rules.entities, ...implicitEntities(rules, questions)], tables);
  const resolve = (side: string) =>
    found.get(side) ?? found.get(low(side)) ?? tables.find((t) => low(t.name) === low(side));
  return { found, resolve };
}

const conceptMet = (resolve: (side: string) => Table | undefined, concept: string) => {
  const dot = concept.indexOf(".");
  const table = resolve(concept.slice(0, dot));
  return table !== undefined && hasColumn(table, concept.slice(dot + 1));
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
  const { found, resolve } = resolver(ex.rules, reference, ex.questions);
  const rules = {
    ...ex.rules,
    entities: ex.rules.entities.map((e) => {
      const table = found.get(e.role);
      return table ? { ...e, columns: e.columns.filter((c) => hasColumn(table, c)) } : e;
    }),
    relationships: ex.rules.relationships.filter((r) => {
      const from = resolve(r.from);
      const to = resolve(r.to);
      return from && to && from.columns.some((c) => pointsAt(c, to));
    }),
    concepts: new Map(
      ex.questions.map((q) => [q.id, q.concepts.filter((c) => conceptMet(resolve, c))]),
    ),
  };
  fair.set(ex, rules);
  return rules;
}

/** The draft checked against the exercise's rules. Orphan tables count only where the
 *  exercise's own reference schema has none (denormalized and audit tables stand alone). */
export function grade(ex: Exercise, tables: Table[]): Report {
  const rules = fairRules(ex);
  const { found, resolve } = resolver(rules, tables, ex.questions);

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
    const missingColumns = e.columns.filter((c) => !hasColumn(table, c));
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
    return {
      id,
      text: r.description,
      ok,
      detail: ok ? `${from.name} → ${to.name}` : `${from.name} has no foreign key to ${to.name}`,
    };
  });

  const questions: CheckResult[] = ex.questions.map((q) => {
    const missing = (rules.concepts.get(q.id) ?? []).filter((c) => !conceptMet(resolve, c));
    return {
      id: q.id,
      text: q.text,
      ok: missing.length === 0,
      ...(missing.length ? { detail: `Missing: ${missing.join(", ")}` } : {}),
    };
  });

  const automatic: CheckResult[] = [];
  const selfCheck: Report["selfCheck"] = [];
  const linked = ex.fair ? ex.fair.linked : orphans(referenceTables(ex)).length === 0;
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
    } else if (a.id !== "orphan_tables") {
      selfCheck.push({ id: a.id, text: a.text, kind: "anti" });
    }
  }
  for (const b of rules.bonus) selfCheck.push({ id: b.id, text: b.text, kind: "bonus" });

  return { entities, relationships, questions, automatic, selfCheck };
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

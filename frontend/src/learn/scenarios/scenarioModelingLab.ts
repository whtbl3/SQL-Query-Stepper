import type { Column, Table } from "../modeling/grade";
import { MODELING_DESIGNS } from "./scenarioModelingDesign";
import type { BiText, SampleTable } from "./scenariosData";

/* ============================================================================
 * 1. Zero-eval Recursive-Descent SQL Formula Evaluator
 *    Supports: table.col / col, numbers, 'strings', NULL, + - * /, (),
 *    COALESCE(...), CASE WHEN ... THEN ... ELSE ... END,
 *    = != <> < <= > >=, IN (...), NOT IN (...), IS [NOT] NULL, AND, OR, NOT
 * ============================================================================ */

export type RowData = Record<string, string | number | boolean | null>;

export type FormulaResult =
  | { ok: true; value: number | null; referencedColumns: string[] }
  | { ok: false; error: BiText };

type TokenKind = "ident" | "number" | "string" | "op" | "lparen" | "rparen" | "comma" | "eof";

interface Token {
  kind: TokenKind;
  value: string;
}

const KEYWORDS = new Set([
  "CASE",
  "WHEN",
  "THEN",
  "ELSE",
  "END",
  "AND",
  "OR",
  "NOT",
  "IS",
  "NULL",
  "IN",
  "COALESCE",
  "TRUE",
  "FALSE",
]);

function tokenize(input: string): { ok: true; tokens: Token[] } | { ok: false; error: BiText } {
  const tokens: Token[] = [];
  let i = 0;
  while (i < input.length) {
    const ch = input[i];
    if (/\s/.test(ch)) {
      i++;
      continue;
    }
    if (ch === "(") {
      tokens.push({ kind: "lparen", value: ch });
      i++;
      continue;
    }
    if (ch === ")") {
      tokens.push({ kind: "rparen", value: ch });
      i++;
      continue;
    }
    if (ch === ",") {
      tokens.push({ kind: "comma", value: ch });
      i++;
      continue;
    }
    const two = input.slice(i, i + 2);
    if (two === "!=" || two === "<>" || two === "<=" || two === ">=") {
      tokens.push({ kind: "op", value: two });
      i += 2;
      continue;
    }
    if ("+-*/=<>".includes(ch)) {
      tokens.push({ kind: "op", value: ch });
      i++;
      continue;
    }
    if (ch === "'") {
      let j = i + 1;
      let str = "";
      while (j < input.length) {
        if (input[j] === "'" && input[j + 1] === "'") {
          str += "'";
          j += 2;
        } else if (input[j] === "'") {
          break;
        } else {
          str += input[j];
          j++;
        }
      }
      if (j >= input.length || input[j] !== "'") {
        return {
          ok: false,
          error: {
            vi: "Thiếu dấu nháy đơn đóng `'...` trong công thức.",
            en: "Unterminated string literal `'...` in formula.",
          },
        };
      }
      tokens.push({ kind: "string", value: str });
      i = j + 1;
      continue;
    }
    if (/[0-9]/.test(ch) || (ch === "." && /[0-9]/.test(input[i + 1] ?? ""))) {
      let j = i;
      while (j < input.length && /[0-9.]/.test(input[j])) j++;
      const numText = input.slice(i, j);
      if (Number.isNaN(Number(numText))) {
        return {
          ok: false,
          error: {
            vi: `Số không hợp lệ: \`${numText}\`.`,
            en: `Invalid numeric literal: \`${numText}\`.`,
          },
        };
      }
      tokens.push({ kind: "number", value: numText });
      i = j;
      continue;
    }
    if (/[A-Za-z_]/.test(ch)) {
      let j = i;
      while (j < input.length && /[A-Za-z0-9_.]/.test(input[j])) j++;
      tokens.push({ kind: "ident", value: input.slice(i, j) });
      i = j;
      continue;
    }
    return {
      ok: false,
      error: {
        vi: `Ký tự không được hỗ trợ trong công thức: \`${ch}\`.`,
        en: `Unsupported character in formula: \`${ch}\`.`,
      },
    };
  }
  tokens.push({ kind: "eof", value: "" });
  return { ok: true, tokens };
}

type EvalVal = string | number | boolean | null;

class ParseError extends Error {
  bi: BiText;
  constructor(bi: BiText) {
    super(bi.en);
    this.bi = bi;
  }
}

function asNumber(v: EvalVal): number | null {
  if (v === null || v === undefined) return null;
  if (typeof v === "number") return Number.isFinite(v) ? v : null;
  if (typeof v === "boolean") return v ? 1 : 0;
  const n = Number(v);
  return Number.isFinite(n) ? n : null;
}

function resolveIdentifier(raw: string, row: RowData, referenced: Set<string>): EvalVal {
  const lower = raw.toLowerCase();
  const keys = Object.keys(row);

  // Exact qualified match (table.column)
  const exact = keys.find((k) => k.toLowerCase() === lower);
  if (exact !== undefined) {
    referenced.add(exact.toLowerCase());
    return row[exact];
  }

  // Unqualified match (column) if unambiguous
  if (!lower.includes(".")) {
    const matches = keys.filter((k) => k.split(".").pop()?.toLowerCase() === lower);
    if (matches.length === 1) {
      referenced.add(matches[0].toLowerCase());
      return row[matches[0]];
    }
    if (matches.length > 1) {
      throw new ParseError({
        vi: `Tên cột \`${raw}\` xuất hiện ở nhiều bảng (${matches.join(", ")}). Hãy ghi rõ \`table.column\`.`,
        en: `Column \`${raw}\` is ambiguous (${matches.join(", ")}). Qualify it as \`table.column\`.`,
      });
    }
  }

  const hint = keys.slice(0, 6).join(", ");
  throw new ParseError({
    vi: `Không tìm thấy cột \`${raw}\`. Cột hợp lệ gồm: ${hint}…`,
    en: `Unknown column \`${raw}\`. Valid columns include: ${hint}…`,
  });
}

function equalsVal(a: EvalVal, b: EvalVal): boolean {
  if (a === null || b === null) return false;
  if (typeof a === "number" && typeof b === "number") return Math.abs(a - b) < 1e-9;
  return String(a) === String(b);
}

export function evaluateMeasureFormula(expr: string, row: RowData): FormulaResult {
  const trimmed = expr.trim();
  if (!trimmed) {
    return {
      ok: false,
      error: {
        vi: "Công thức đang để trống. Ví dụ: `oltp_order_items.quantity * oltp_order_items.unit_price`.",
        en: "Formula is empty. Example: `oltp_order_items.quantity * oltp_order_items.unit_price`.",
      },
    };
  }
  const lex = tokenize(trimmed);
  if (!lex.ok) return lex;

  const tokens = lex.tokens;
  let pos = 0;
  const referenced = new Set<string>();

  const peek = () => tokens[pos] ?? { kind: "eof", value: "" };
  const next = () => tokens[pos++] ?? { kind: "eof", value: "" };
  const isKeyword = (kw: string, offset = 0) => {
    const tok = tokens[pos + offset];
    return tok?.kind === "ident" && tok.value.toUpperCase() === kw;
  };
  const expectKeyword = (kw: string) => {
    if (!isKeyword(kw)) {
      throw new ParseError({
        vi: `Thiếu từ khóa \`${kw}\` trong công thức.`,
        en: `Expected keyword \`${kw}\` in formula.`,
      });
    }
    next();
  };

  function parseOr(): EvalVal {
    let left = parseAnd();
    while (isKeyword("OR")) {
      next();
      const right = parseAnd();
      left = left || right ? true : left === null || right === null ? null : false;
    }
    return left;
  }

  function parseAnd(): EvalVal {
    let left = parseNot();
    while (isKeyword("AND")) {
      next();
      const right = parseNot();
      left =
        (left !== null && !left) || (right !== null && !right)
          ? false
          : left === null || right === null
            ? null
            : true;
    }
    return left;
  }

  function parseNot(): EvalVal {
    if (isKeyword("NOT")) {
      next();
      const value = parseNot();
      return value === null ? null : !value;
    }
    return parseComparison();
  }

  function parseComparison(): EvalVal {
    const left = parseAddSub();

    if (isKeyword("IS")) {
      next();
      let negated = false;
      if (isKeyword("NOT")) {
        negated = true;
        next();
      }
      expectKeyword("NULL");
      return negated ? left !== null : left === null;
    }

    const notIn = isKeyword("NOT") && isKeyword("IN", 1);
    if (notIn || isKeyword("IN")) {
      if (notIn) next();
      next(); // IN
      if (peek().kind !== "lparen") {
        throw new ParseError({
          vi: "Thiếu dấu `(` sau `IN`.",
          en: "Expected `(` after `IN`.",
        });
      }
      next();
      const list: EvalVal[] = [];
      if (peek().kind === "rparen")
        throw new ParseError({
          vi: "Danh sách IN cần ít nhất một giá trị.",
          en: "IN requires at least one value.",
        });
      list.push(parseAddSub());
      while (peek().kind === "comma") {
        next();
        list.push(parseAddSub());
      }
      if (peek().kind !== "rparen") {
        throw new ParseError({
          vi: "Thiếu dấu `)` đóng danh sách `IN (...)`.",
          en: "Expected `)` closing `IN (...)`.",
        });
      }
      next();
      if (left === null) return null;
      const found = list.some((item) => equalsVal(left, item));
      if (!found && list.includes(null)) return null;
      return notIn ? !found : found;
    }

    const tok = peek();
    if (tok.kind === "op" && ["=", "!=", "<>", "<", "<=", ">", ">="].includes(tok.value)) {
      const op = next().value;
      const right = parseAddSub();
      if (left === null || right === null) return null;
      if (op === "=") return equalsVal(left, right);
      if (op === "!=" || op === "<>") return !equalsVal(left, right);
      const ln = asNumber(left);
      const rn = asNumber(right);
      if (ln !== null && rn !== null) {
        if (op === "<") return ln < rn;
        if (op === "<=") return ln <= rn;
        if (op === ">") return ln > rn;
        if (op === ">=") return ln >= rn;
      }
      const ls = String(left);
      const rs = String(right);
      if (op === "<") return ls < rs;
      if (op === "<=") return ls <= rs;
      if (op === ">") return ls > rs;
      if (op === ">=") return ls >= rs;
    }
    return left;
  }

  function parseAddSub(): EvalVal {
    let left = parseMulDiv();
    while (peek().kind === "op" && (peek().value === "+" || peek().value === "-")) {
      const op = next().value;
      const right = parseMulDiv();
      const ln = asNumber(left);
      const rn = asNumber(right);
      if (ln === null || rn === null) left = null;
      else left = op === "+" ? ln + rn : ln - rn;
    }
    return left;
  }

  function parseMulDiv(): EvalVal {
    let left = parseUnary();
    while (peek().kind === "op" && (peek().value === "*" || peek().value === "/")) {
      const op = next().value;
      const right = parseUnary();
      const ln = asNumber(left);
      const rn = asNumber(right);
      if (ln === null || rn === null) left = null;
      else if (op === "/") left = rn === 0 ? null : ln / rn;
      else left = ln * rn;
    }
    return left;
  }

  function parseUnary(): EvalVal {
    if (peek().kind === "op" && peek().value === "-") {
      next();
      const val = asNumber(parseUnary());
      return val === null ? null : -val;
    }
    if (peek().kind === "op" && peek().value === "+") {
      next();
      return asNumber(parseUnary());
    }
    return parsePrimary();
  }

  function parsePrimary(): EvalVal {
    const tok = peek();
    if (tok.kind === "number") {
      next();
      return Number(tok.value);
    }
    if (tok.kind === "string") {
      next();
      return tok.value;
    }
    if (tok.kind === "lparen") {
      next();
      const val = parseOr();
      if (peek().kind !== "rparen") {
        throw new ParseError({
          vi: "Thiếu dấu `)` đóng ngoặc đơn.",
          en: "Expected closing `)`.",
        });
      }
      next();
      return val;
    }
    if (tok.kind === "ident") {
      const upper = tok.value.toUpperCase();
      if (upper === "NULL") {
        next();
        return null;
      }
      if (upper === "TRUE") {
        next();
        return true;
      }
      if (upper === "FALSE") {
        next();
        return false;
      }
      if (upper === "COALESCE") {
        next();
        if (peek().kind !== "lparen") {
          throw new ParseError({
            vi: "Thiếu dấu `(` sau `COALESCE`.",
            en: "Expected `(` after `COALESCE`.",
          });
        }
        next();
        const args: EvalVal[] = [];
        if (peek().kind === "rparen")
          throw new ParseError({
            vi: "COALESCE cần ít nhất một giá trị.",
            en: "COALESCE requires at least one value.",
          });
        args.push(parseOr());
        while (peek().kind === "comma") {
          next();
          args.push(parseOr());
        }
        if (peek().kind !== "rparen") {
          throw new ParseError({
            vi: "Thiếu dấu `)` đóng `COALESCE(...)`.",
            en: "Expected `)` closing `COALESCE(...)`.",
          });
        }
        next();
        for (const a of args) {
          if (a !== null && a !== undefined) return a;
        }
        return null;
      }
      if (upper === "CASE") {
        next();
        if (!isKeyword("WHEN"))
          throw new ParseError({
            vi: "CASE cần điều kiện WHEN.",
            en: "CASE requires a WHEN condition.",
          });
        let matched = false;
        let result: EvalVal = null;
        while (isKeyword("WHEN")) {
          next();
          const cond = parseOr();
          expectKeyword("THEN");
          const branch = parseOr();
          if (!matched && Boolean(cond)) {
            matched = true;
            result = branch;
          }
        }
        if (isKeyword("ELSE")) {
          next();
          const fallback = parseOr();
          if (!matched) result = fallback;
        }
        expectKeyword("END");
        return result;
      }
      if (KEYWORDS.has(upper)) {
        throw new ParseError({
          vi: `Từ khóa \`${tok.value}\` đặt chưa đúng vị trí.`,
          en: `Unexpected keyword \`${tok.value}\`.`,
        });
      }
      next();
      return resolveIdentifier(tok.value, row, referenced);
    }
    throw new ParseError({
      vi: "Biểu thức SQL chưa hoàn chỉnh. Kiểm tra lại toán tử hoặc ngoặc đơn.",
      en: "Incomplete SQL expression. Check operators and parentheses.",
    });
  }

  try {
    const val = parseOr();
    if (peek().kind !== "eof") {
      return {
        ok: false,
        error: {
          vi: `Cú pháp thừa quanh \`${peek().value}\`.`,
          en: `Unexpected trailing token \`${peek().value}\`.`,
        },
      };
    }
    if (typeof val === "boolean") {
      return { ok: true, value: val ? 1 : 0, referencedColumns: [...referenced] };
    }
    if (val === null) {
      return { ok: true, value: null, referencedColumns: [...referenced] };
    }
    const num = asNumber(val);
    if (num === null) {
      return {
        ok: false,
        error: {
          vi: `Measure trên Fact phải trả về số (nhận được chuỗi \`${String(val)}\`).`,
          en: `Fact measure must evaluate to a number (got string \`${String(val)}\`).`,
        },
      };
    }
    return { ok: true, value: Math.round(num * 100) / 100, referencedColumns: [...referenced] };
  } catch (err) {
    if (err instanceof ParseError) {
      return { ok: false, error: err.bi };
    }
    return {
      ok: false,
      error: {
        vi: "Không đọc được công thức. Kiểm tra lại cú pháp.",
        en: "Could not parse formula syntax.",
      },
    };
  }
}

/* ============================================================================
 * 2. Shared Modeling Lab Types
 * ============================================================================ */

export type HistoryPolicy = "scd1" | "scd2" | "static";
export type MeasureAdditivity = "additive" | "semi_additive" | "non_additive";
export type FactPlacement = "separate" | "mixed" | "exclude";
export type MissingPolicy = "unknown" | "null" | "drop";

export interface ModelDimensionDraft {
  id: string;
  name: string;
  feedId: string;
  history: HistoryPolicy;
  useSurrogateKey: boolean;
  selectedColumns?: string[];
  lookup?: "key" | "as-of" | null;
  /** True when the learner wires two role-playing FKs (e.g. pickup + dropoff) */
  dualFk?: boolean;
}

export interface ModelMeasureDraft {
  id: string;
  name: string;
  formula: string;
  additivity: MeasureAdditivity;
  /** Optional role hint assigned in UI or auto-detected by evaluator */
  purpose: "auto" | "units" | "revenue" | "flag" | "rating";
}

export interface ScenarioModelDraft {
  processPick: number | null;
  factPlacement?: FactPlacement;
  missingPolicy?: MissingPolicy;
  factName: string;
  grainCols: string[];
  /** Keep a copy of the product SKU on the ShopFlow line fact, independently of the product FK. */
  includeProductSku?: boolean;
  dedupeRetries: boolean;
  dimensions: ModelDimensionDraft[];
  measures: ModelMeasureDraft[];
}

export interface GrainCheckResult {
  ok: boolean;
  status: "exact" | "coarse" | "fanout" | "redundant" | "empty";
  rowCount: number;
  expectedCount: number;
  grainSentence: BiText;
  message: BiText;
  sampleTable?: SampleTable;
}

export interface DimensionFeedSpec {
  id: string;
  label: BiText;
  defaultName: string;
  roleKey: string;
  columns: Column[];
  fkName: string;
  secondaryFkName?: string;
  /** Whether this dimension tracks mutable historical attributes */
  requiresHistory: "scd2" | "scd1_or_static";
  recommendedHistory: HistoryPolicy;
  dualFk?: boolean;
  description: BiText;
  /** Anti-pattern warning feed (e.g. unsplit mixed accounts table) */
  isTrap?: boolean;
  trapWhy?: BiText;
}

export interface DimensionCheckResult {
  ok: boolean;
  historyOk: boolean;
  keysOk: boolean;
  joinsOk: boolean;
  message: BiText;
  issues: BiText[];
  diffTable?: SampleTable;
}

export interface ModelCheckItem {
  id:
    | "grain"
    | "keys"
    | "joins"
    | "formulas"
    | "history"
    | "answers"
    | "process"
    | "fact-tables"
    | "mapping"
    | "lookups"
    | "missing";
  label: BiText;
  ok: boolean;
  detail: BiText;
}

export interface AnswerPreviewItem {
  question: BiText;
  table: SampleTable;
  ok: boolean;
}

export interface FullModelCheckResult {
  passed: boolean;
  checks: ModelCheckItem[];
  brokenTable?: SampleTable;
  answerPreviews: AnswerPreviewItem[];
  canvasTables: Table[];
  summary: BiText;
}

export interface ScenarioModelingLabSpec {
  scenarioId: string;
  processStep: {
    prompt: BiText;
    options: { label: BiText; shortTag: BiText; valid: boolean; why: BiText }[];
  };
  grainStep: {
    defaultFactPlaceholder: string;
    supportsDedupeToggle?: {
      label: BiText;
      hint: BiText;
    };
    availableColumns: { id: string; label: string; table: string; note: BiText }[];
    expectedRowCount: number;
    evaluateGrain: (
      selectedCols: string[],
      dedupeRetries: boolean,
      factName: string,
    ) => GrainCheckResult;
  };
  dimensionStep: {
    feeds: DimensionFeedSpec[];
    requiredRoleKeys: string[];
    evaluateDimensions: (dims: ModelDimensionDraft[]) => DimensionCheckResult;
  };
  factsStep: {
    requiredMeasures: { id: string; label: BiText; hint: BiText }[];
    quickTokens: string[];
    formulaPlaceholder: string;
    evaluateModel: (draft: ScenarioModelDraft) => FullModelCheckResult;
  };
  /** One-click sample solution loader for stuck learners */
  sampleSolution: ScenarioModelDraft;
}

const VALID_IDENT = /^[A-Za-z_][A-Za-z0-9_]*$/;

export function cleanTableName(raw: string, fallback: string): string {
  const cleaned = raw.trim().replace(/\s+/g, "_");
  return VALID_IDENT.test(cleaned) ? cleaned : fallback;
}

function buildCanvasTables(spec: ScenarioModelingLabSpec, draft: ScenarioModelDraft): Table[] {
  const factName = cleanTableName(draft.factName, spec.grainStep.defaultFactPlaceholder);
  const feedMap = new Map(spec.dimensionStep.feeds.map((f) => [f.id, f]));
  const tables: Table[] = [];
  const factCols: Column[] = [];

  // Fact PK / grain keys
  const grainList = draft.grainCols.length > 0 ? draft.grainCols : [];
  for (const colRef of grainList) {
    const colName = colRef.split(".").pop() ?? colRef;
    if (!factCols.some((c) => c.name === colName)) {
      factCols.push({
        name: colName,
        type: colName.endsWith("_ts")
          ? "TIMESTAMP"
          : ["anonymous_id", "page_url", "product_sku"].includes(colName)
            ? "STRING"
            : "BIGINT",
        pk: true,
      });
    }
  }

  // Preserve the order identifier for shipping reconciliation without changing item grain.
  if (
    spec.scenarioId === "ecommerce-platform" &&
    draft.factPlacement === "separate" &&
    !factCols.some((col) => col.name === "order_id")
  ) {
    factCols.push({ name: "order_id", type: "BIGINT" });
  }

  if (
    spec.scenarioId === "ecommerce-platform" &&
    draft.includeProductSku &&
    !factCols.some((col) => col.name === "product_sku")
  ) {
    factCols.push({ name: "product_sku", type: "STRING" });
  }

  // Dimensions + FKs back from Fact
  const seenNames = new Set<string>([factName.toLowerCase()]);
  for (const dim of draft.dimensions) {
    const feed = feedMap.get(dim.feedId);
    if (!feed) continue;
    let dimName = cleanTableName(dim.name, feed.defaultName);
    if (seenNames.has(dimName.toLowerCase())) {
      dimName = `${dimName}_dim`;
    }
    seenNames.add(dimName.toLowerCase());

    const baseCols = feed.columns.filter(
      (c) => c.pk || dim.selectedColumns === undefined || dim.selectedColumns.includes(c.name),
    );
    const pkColName = dim.useSurrogateKey
      ? `${dimName.replace(/^dim_/, "").replace(/s$/, "")}_sk`
      : (baseCols.find((c) => c.pk)?.name ?? `${dimName}_id`);

    const finalDimCols: Column[] = [];
    if (dim.useSurrogateKey) {
      finalDimCols.push({ name: pkColName, type: "BIGINT", pk: true });
      for (const c of baseCols) finalDimCols.push({ ...c, pk: false });
    } else {
      for (const c of baseCols) finalDimCols.push({ ...c });
    }

    if (dim.history === "scd2") {
      if (!finalDimCols.some((c) => c.name === "valid_from")) {
        finalDimCols.push({ name: "valid_from", type: "TIMESTAMP" });
      }
      if (!finalDimCols.some((c) => c.name === "valid_to")) {
        finalDimCols.push({ name: "valid_to", type: "TIMESTAMP" });
      }
      if (!finalDimCols.some((c) => c.name === "is_current")) {
        finalDimCols.push({ name: "is_current", type: "BOOLEAN" });
      }
    }

    tables.push({ name: dimName, columns: finalDimCols });

    if (dim.lookup === null) continue;
    const fkType = finalDimCols.find((c) => c.pk)?.type ?? "BIGINT";
    const dk = `${dimName}.${pkColName}`;
    const fkName = dim.useSurrogateKey
      ? feed.secondaryFkName
        ? `pickup_${pkColName}`
        : pkColName
      : feed.fkName;
    addReference(fkName, fkType, dk);
    if (feed.secondaryFkName && dim.dualFk !== false) {
      addReference(dim.useSurrogateKey ? `dropoff_${pkColName}` : feed.secondaryFkName, fkType, dk);
    }
  }

  // Preview only columns that the learner has mapped to a row-level expression.
  for (const m of draft.measures) {
    const colName = cleanTableName(m.name, "measure");
    if (m.formula.trim() && !factCols.some((c) => c.name === colName)) {
      factCols.push({ name: colName, type: "DECIMAL" });
    }
  }

  const other = MODELING_DESIGNS[spec.scenarioId].otherFact;
  if (draft.factPlacement === "mixed" && !factCols.some((c) => c.name === other.measure)) {
    factCols.push({ name: other.measure, type: other.type });
  }
  const result = [{ name: factName, columns: factCols }, ...tables];
  if (draft.factPlacement === "separate") {
    // These source identifiers carry context across grains. They aren't FKs to the
    // main fact: conversions and feedback can arrive before their event or trip.
    const context: Column[] =
      spec.scenarioId === "clickstream-analytics"
        ? [
            { name: "trigger_event_id", type: "BIGINT" },
            { name: "conversion_type", type: "STRING" },
          ]
        : spec.scenarioId === "ride-hailing"
          ? [
              { name: "trip_id", type: "BIGINT" },
              { name: "author_role", type: "STRING" },
            ]
          : [];
    result.push({
      name: other.name,
      columns: [
        { name: other.key, type: "BIGINT", pk: true },
        ...context,
        { name: other.measure, type: other.type },
      ],
    });
  }
  return result;

  function addReference(name: string, type: string, ref: string) {
    const existing = factCols.find((c) => c.name === name);
    if (existing && !existing.ref) {
      existing.ref = ref;
      existing.type = type;
      existing.notNull = draft.missingPolicy === "unknown";
    } else if (!existing) {
      factCols.push({ name, type, ref, notNull: draft.missingPolicy === "unknown" });
    }
  }
}

function sameSet(a: string[], b: string[]): boolean {
  if (a.length !== b.length) return false;
  const setB = new Set(b);
  return new Set(a).size === a.length && a.every((x) => setB.has(x));
}

function isSuperset(selected: string[], minimal: string[]): boolean {
  const setSel = new Set(selected);
  return minimal.every((m) => setSel.has(m)) && selected.length > minimal.length;
}

function validateAggregation(
  measure: ModelMeasureDraft,
  expected: MeasureAdditivity,
): BiText | null {
  if (measure.additivity === expected) return null;
  return expected === "additive"
    ? {
        vi: `Có thể cộng các giá trị của \`${measure.name}\` trên mọi dòng. Chọn Additive (SUM).`,
        en: `Values of \`${measure.name}\` can be summed across rows. Choose Additive (SUM).`,
      }
    : {
        vi: `Điểm \`${measure.name}\` cần tính trung bình trên các lượt khách đã chấm. Chọn Non-additive.`,
        en: `Average \`${measure.name}\` over rated trips only. Choose Non-additive.`,
      };
}

function round2(n: number): number {
  return Math.round(n * 100) / 100;
}

/* ============================================================================
 * 3. ShopFlow E-Commerce Live Dataset (Time-1 & Time-2 Mutations)
 * ============================================================================ */

interface ShopFlowJoinedRow extends RowData {
  "oltp_order_items.order_item_id": number;
  "oltp_order_items.order_id": number;
  "oltp_order_items.line_no": number;
  "oltp_order_items.product_id": number;
  "oltp_order_items.quantity": number;
  "oltp_order_items.unit_price": number;
  "oltp_orders.order_id": number;
  "oltp_orders.customer_id": number;
  "oltp_orders.order_ts": string;
  "oltp_orders.status": string;
  "oltp_orders.shipping_fee": number;
  "master_products.product_sku": string;
  "master_products.product_name": string;
  "master_products.category": string;
  "master_products.list_price": number;
  "master_customers.name": string;
  "master_customers.city": string;
  month: string;
}

const SHOPFLOW_T1: ShopFlowJoinedRow[] = [
  {
    "oltp_order_items.order_item_id": 501,
    "oltp_order_items.order_id": 1001,
    "oltp_order_items.line_no": 1,
    "oltp_order_items.product_id": 10,
    "oltp_order_items.quantity": 2,
    "oltp_order_items.unit_price": 35,
    "oltp_orders.order_id": 1001,
    "oltp_orders.customer_id": 1,
    "oltp_orders.order_ts": "2025-01-10 09:15:00",
    "oltp_orders.status": "completed",
    "oltp_orders.shipping_fee": 20,
    "master_products.product_sku": "MOUSE-10",
    "master_products.product_name": "Wireless Mouse",
    "master_products.category": "Electronics",
    "master_products.list_price": 35,
    "master_customers.name": "An",
    "master_customers.city": "Hanoi",
    month: "2025-01",
  },
  {
    "oltp_order_items.order_item_id": 502,
    "oltp_order_items.order_id": 1001,
    "oltp_order_items.line_no": 2,
    "oltp_order_items.product_id": 11,
    "oltp_order_items.quantity": 1,
    "oltp_order_items.unit_price": 90,
    "oltp_orders.order_id": 1001,
    "oltp_orders.customer_id": 1,
    "oltp_orders.order_ts": "2025-01-10 09:15:00",
    "oltp_orders.status": "completed",
    "oltp_orders.shipping_fee": 20,
    "master_products.product_sku": "KEYBOARD-11",
    "master_products.product_name": "Mechanical Keyboard",
    "master_products.category": "Electronics",
    "master_products.list_price": 90,
    "master_customers.name": "An",
    "master_customers.city": "Hanoi",
    month: "2025-01",
  },
  {
    "oltp_order_items.order_item_id": 503,
    "oltp_order_items.order_id": 1003,
    "oltp_order_items.line_no": 1,
    "oltp_order_items.product_id": 12,
    "oltp_order_items.quantity": 3,
    "oltp_order_items.unit_price": 40,
    "oltp_orders.order_id": 1003,
    "oltp_orders.customer_id": 2,
    "oltp_orders.order_ts": "2025-01-18 14:20:00",
    "oltp_orders.status": "completed",
    "oltp_orders.shipping_fee": 15,
    "master_products.product_sku": "MAT-12",
    "master_products.product_name": "Standing Desk Mat",
    "master_products.category": "Office",
    "master_products.list_price": 40,
    "master_customers.name": "Binh",
    "master_customers.city": "Hanoi",
    month: "2025-01",
  },
  {
    "oltp_order_items.order_item_id": 504,
    "oltp_order_items.order_id": 1004,
    "oltp_order_items.line_no": 1,
    "oltp_order_items.product_id": 11,
    "oltp_order_items.quantity": 1,
    "oltp_order_items.unit_price": 90,
    "oltp_orders.order_id": 1004,
    "oltp_orders.customer_id": 2,
    "oltp_orders.order_ts": "2025-01-18 15:00:00",
    "oltp_orders.status": "refunded",
    "oltp_orders.shipping_fee": 15,
    "master_products.product_sku": "KEYBOARD-11",
    "master_products.product_name": "Mechanical Keyboard",
    "master_products.category": "Electronics",
    "master_products.list_price": 90,
    "master_customers.name": "Binh",
    "master_customers.city": "Hanoi",
    month: "2025-01",
  },
  {
    "oltp_order_items.order_item_id": 505,
    "oltp_order_items.order_id": 1005,
    "oltp_order_items.line_no": 1,
    "oltp_order_items.product_id": 10,
    "oltp_order_items.quantity": 4,
    "oltp_order_items.unit_price": 35,
    "oltp_orders.order_id": 1005,
    "oltp_orders.customer_id": 3,
    "oltp_orders.order_ts": "2025-02-05 11:05:00",
    "oltp_orders.status": "completed",
    "oltp_orders.shipping_fee": 25,
    "master_products.product_sku": "MOUSE-10",
    "master_products.product_name": "Wireless Mouse",
    "master_products.category": "Electronics",
    "master_products.list_price": 35,
    "master_customers.name": "Chi",
    "master_customers.city": "Hanoi",
    month: "2025-02",
  },
  {
    "oltp_order_items.order_item_id": 506,
    "oltp_order_items.order_id": 1006,
    "oltp_order_items.line_no": 1,
    "oltp_order_items.product_id": 13,
    "oltp_order_items.quantity": 2,
    "oltp_order_items.unit_price": 15,
    "oltp_orders.order_id": 1006,
    "oltp_orders.customer_id": 3,
    "oltp_orders.order_ts": "2025-02-05 16:40:00",
    "oltp_orders.status": "cancelled",
    "oltp_orders.shipping_fee": 0,
    "master_products.product_sku": "MUG-13",
    "master_products.product_name": "Ceramic Mug",
    "master_products.category": "Home",
    "master_products.list_price": 15,
    "master_customers.name": "Chi",
    "master_customers.city": "Hanoi",
    month: "2025-02",
  },
];

// Time-2 mutation (Feb 15): Mechanical Keyboard changes list_price 90 -> 110 & category -> Gaming Gear;
// Customer An moves Hanoi -> Da Nang.
const SHOPFLOW_T2: ShopFlowJoinedRow[] = SHOPFLOW_T1.map((row) => {
  const next = { ...row };
  if (row["oltp_order_items.product_id"] === 11) {
    next["master_products.list_price"] = 110;
    next["master_products.category"] = "Gaming Gear";
  }
  if (row["oltp_orders.customer_id"] === 1) {
    next["master_customers.city"] = "Da Nang";
  }
  return next;
});

const SHOPFLOW_EXPECTED_UNITS = [2, 1, 3, 1, 4, 2];
const SHOPFLOW_EXPECTED_NET_REV = [70, 90, 120, 0, 140, 0];

const SHOPFLOW_LAB: ScenarioModelingLabSpec = {
  scenarioId: "ecommerce-platform",
  processStep: {
    prompt: {
      vi: "ShopFlow cần đo hoạt động nào để tính doanh thu theo sản phẩm và khách hàng?",
      en: "Which activity drives ShopFlow’s revenue by product and customer?",
    },
    options: [
      {
        label: {
          vi: "Khách hàng đặt mua từng dòng sản phẩm (kèm trạng thái hoàn thành / hoàn tiền)",
          en: "Customers placing product order lines (with completed / refunded status)",
        },
        shortTag: { vi: "Ordering / Sales", en: "Ordering / Sales" },
        valid: true,
        why: {
          vi: "Mỗi dòng trong `oltp_order_items` ghi số lượng và đơn giá. Tra trạng thái đơn từ `oltp_orders`, danh mục từ `master_products` và thành phố từ `master_customers`.",
          en: "Each `oltp_order_items` row records quantity and selling price. Look up order status in `oltp_orders`, category in `master_products` and city in `master_customers`.",
        },
      },
      {
        label: {
          vi: "Đội sản phẩm cập nhật giá niêm yết trên `master_products`",
          en: "Merchandising editing list prices in `master_products`",
        },
        shortTag: { vi: "Catalog edit", en: "Catalog edit" },
        valid: false,
        why: {
          vi: "Đây chỉ là sự kiện thay đổi thuộc tính Dimension (xử lý bằng SCD2), không phải sự kiện sinh doanh thu.",
          en: "That is a Dimension attribute change (handled via SCD2), not the revenue-generating process.",
        },
      },
      {
        label: {
          vi: "Khách hàng đổi địa chỉ thành phố trong `master_customers`",
          en: "Customers updating their city in `master_customers`",
        },
        shortTag: { vi: "CRM profile", en: "CRM profile" },
        valid: false,
        why: {
          vi: "Không chứa số lượng bán hay giá trị giao dịch để xếp hạng doanh thu.",
          en: "Carries no quantities or monetary amounts for revenue reporting.",
        },
      },
      {
        label: {
          vi: "Đội BI mở dashboard doanh thu mỗi sáng thứ Hai",
          en: "Analysts refreshing the BI revenue dashboard every Monday",
        },
        shortTag: { vi: "Reporting", en: "Reporting" },
        valid: false,
        why: {
          vi: "Đó là bước tiêu thụ báo cáo, không phải quy trình nghiệp vụ tạo ra dữ liệu nguồn.",
          en: "That is downstream consumption, not the source operational event.",
        },
      },
    ],
  },
  grainStep: {
    defaultFactPlaceholder: "fact_order_items",
    expectedRowCount: 6,
    availableColumns: [
      {
        id: "oltp_order_items.order_item_id",
        label: "oltp_order_items.order_item_id",
        table: "oltp_order_items",
        note: { vi: "Mã duy nhất của dòng hàng trên mọi đơn", en: "Globally unique line-item ID" },
      },
      {
        id: "oltp_order_items.order_id",
        label: "oltp_order_items.order_id",
        table: "oltp_order_items",
        note: { vi: "Mã đơn chứa dòng hàng", en: "Order containing this line" },
      },
      {
        id: "oltp_order_items.line_no",
        label: "oltp_order_items.line_no",
        table: "oltp_order_items",
        note: { vi: "Số dòng, duy nhất trong từng đơn", en: "Line number, unique within an order" },
      },
      {
        id: "oltp_orders.order_id",
        label: "oltp_orders.order_id",
        table: "oltp_orders",
        note: { vi: "Mã đơn hàng (1 đơn nhiều món)", en: "Order header ID" },
      },
      {
        id: "oltp_order_items.product_id",
        label: "oltp_order_items.product_id",
        table: "oltp_order_items",
        note: { vi: "Mã sản phẩm", en: "Product ID" },
      },
      {
        id: "oltp_orders.customer_id",
        label: "oltp_orders.customer_id",
        table: "oltp_orders",
        note: { vi: "Mã khách hàng", en: "Customer ID" },
      },
      {
        id: "oltp_orders.order_ts",
        label: "oltp_orders.order_ts",
        table: "oltp_orders",
        note: { vi: "Thời điểm đặt đơn", en: "Order timestamp" },
      },
    ],
    evaluateGrain(selectedCols, _dedupe, factName) {
      const fn = cleanTableName(factName, "fact_order_items");
      if (selectedCols.length === 0) {
        return {
          ok: false,
          status: "empty",
          rowCount: 0,
          expectedCount: 6,
          grainSentence: {
            vi: "Chưa chọn cột định nghĩa Grain.",
            en: "No grain columns selected yet.",
          },
          message: {
            vi: "Hãy chọn ít nhất 1 cột khóa từ bảng nguồn để máy đếm thử số dòng thực tế.",
            en: "Select at least 1 source column to count rows against the real OLTP export.",
          },
        };
      }
      const lineId = ["oltp_order_items.order_item_id"];
      const lineWithinOrder = ["oltp_order_items.order_id", "oltp_order_items.line_no"];
      if (sameSet(selectedCols, lineId) || sameSet(selectedCols, lineWithinOrder)) {
        return {
          ok: true,
          status: "exact",
          rowCount: 6,
          expectedCount: 6,
          grainSentence: {
            vi: `1 dòng trong \`${fn}\` = 1 dòng hàng trong đơn (\`${selectedCols.join(" + ")}\`).`,
            en: `One row in \`${fn}\` = one order line item (\`${selectedCols.join(" + ")}\`).`,
          },
          message: {
            vi: `✓ Grain hợp lệ — \`${fn}\`: 6 dòng khớp trọn 6 dòng chi tiết trong \`oltp_order_items\`. Giữ được cả \`category\`, \`customer_id\` lẫn \`date_id\`.`,
            en: `✓ Valid grain — \`${fn}\`: 6 rows from 6 export lines in \`oltp_order_items\`. Preserves \`category\`, \`customer_id\`, and \`date_id\`.`,
          },
        };
      }
      if (isSuperset(selectedCols, lineId) || isSuperset(selectedCols, lineWithinOrder)) {
        return {
          ok: false,
          status: "redundant",
          rowCount: 6,
          expectedCount: 6,
          grainSentence: {
            vi: `Grain đang dư cột thừa (${selectedCols.join(" + ")}).`,
            en: `Grain includes redundant columns (${selectedCols.join(" + ")}).`,
          },
          message: {
            vi: "Chọn riêng `order_item_id` hoặc cặp `order_id` và `line_no`. Mỗi cách đều đủ để xác định một dòng hàng.",
            en: "Use either `order_item_id` alone or the pair `order_id` and `line_no`. Each identifies a line without extra columns.",
          },
        };
      }
      // Compute real distinct row count & colliding rows on SHOPFLOW_T1
      const groups = new Map<string, ShopFlowJoinedRow[]>();
      for (const r of SHOPFLOW_T1) {
        const key = selectedCols.map((c) => String(r[c] ?? "NULL")).join(" | ");
        const list = groups.get(key) ?? [];
        list.push(r);
        groups.set(key, list);
      }
      const collidingRows = [...groups.values()]
        .filter((g) => g.length > 1)
        .flat()
        .slice(0, 6);

      const sampleOnly = groups.size === SHOPFLOW_T1.length;
      return {
        ok: false,
        status: "coarse",
        rowCount: groups.size,
        expectedCount: SHOPFLOW_T1.length,
        grainSentence: {
          vi: `Có ${groups.size} giá trị khác nhau cho \`${selectedCols.join(" + ")}\` trong 6 dòng mẫu.`,
          en: `The 6 sample lines contain ${groups.size} distinct values for \`${selectedCols.join(" + ")}\`.`,
        },
        message: sampleOnly
          ? {
              vi: "Các giá trị chỉ tình cờ khác nhau trong mẫu. Một đơn có thể có hai dòng cùng SKU. Hãy dùng mã dòng hàng hoặc số dòng trong đơn.",
              en: "These values happen to be unique in this sample. One order can have two lines for the same SKU. Use the line ID or the line number within the order.",
            }
          : {
              vi: `Chỉ còn ${groups.size}/6 dòng. Đối chiếu \`order_id\` và \`line_no\` của các dòng bị gộp bên dưới.`,
              en: `Only ${groups.size}/6 lines remain. Compare \`order_id\` and \`line_no\` in the colliding rows below.`,
            },
        sampleTable: sampleOnly
          ? undefined
          : {
              name: "colliding_rows",
              role: {
                vi: "Các dòng bị gộp trùng khi dùng Grain vừa chọn",
                en: "Rows that collide under the selected grain",
              },
              columns: [
                "order_item_id",
                "order_id",
                "line_no",
                "product_sku",
                "product_id",
                "category",
                "quantity",
                "unit_price",
              ],
              rows: collidingRows.map((r) => [
                r["oltp_order_items.order_item_id"],
                r["oltp_order_items.order_id"],
                r["oltp_order_items.line_no"],
                r["master_products.product_sku"],
                r["oltp_order_items.product_id"],
                r["master_products.category"],
                r["oltp_order_items.quantity"],
                r["oltp_order_items.unit_price"],
              ]),
            },
      };
    },
  },
  dimensionStep: {
    requiredRoleKeys: ["products", "customers", "dates"],
    feeds: [
      {
        id: "sf-products",
        label: { vi: "master_products → Sản phẩm", en: "master_products → Products" },
        defaultName: "dim_products",
        roleKey: "products",
        fkName: "product_id",
        requiresHistory: "scd2",
        recommendedHistory: "scd2",
        description: {
          vi: "Tên sản phẩm, danh mục (`category` thay đổi theo thời gian).",
          en: "Product name and mutable `category`.",
        },
        columns: [
          { name: "product_id", type: "BIGINT", pk: true },
          { name: "product_sku", type: "STRING" },
          { name: "product_name", type: "STRING" },
          { name: "category", type: "STRING" },
          { name: "list_price", type: "DECIMAL" },
        ],
      },
      {
        id: "sf-customers",
        label: { vi: "master_customers → Khách hàng", en: "master_customers → Customers" },
        defaultName: "dim_customers",
        roleKey: "customers",
        fkName: "customer_id",
        requiresHistory: "scd2",
        recommendedHistory: "scd2",
        description: {
          vi: "Tên khách, email, thành phố (`city` có thể đổi).",
          en: "Customer name, email, and mutable `city`.",
        },
        columns: [
          { name: "customer_id", type: "BIGINT", pk: true },
          { name: "name", type: "STRING" },
          { name: "email", type: "STRING" },
          { name: "city", type: "STRING" },
        ],
      },
      {
        id: "sf-dates",
        label: { vi: "Derived Calendar (từ order_ts)", en: "Derived Calendar (from order_ts)" },
        defaultName: "dim_dates",
        roleKey: "dates",
        fkName: "date_id",
        requiresHistory: "scd1_or_static",
        recommendedHistory: "static",
        description: {
          vi: "Lịch chuẩn hóa `date_id` (YYYYMMDD), tháng, quý, cuối tuần.",
          en: "Standardized `date_id` (YYYYMMDD), month, quarter, weekend flag.",
        },
        columns: [
          { name: "date_id", type: "INT", pk: true },
          { name: "full_date", type: "DATE" },
          { name: "year_month", type: "STRING" },
          { name: "quarter", type: "INT" },
          { name: "is_weekend", type: "BOOLEAN" },
        ],
      },
    ],
    evaluateDimensions(dims) {
      const feedMap = new Map(this.feeds.map((f) => [f.id, f]));
      const issues: BiText[] = [];
      const covered = new Set<string>();
      let historyOk = true;
      let keysOk = true;
      let diffTable: SampleTable | undefined;

      for (const d of dims) {
        const feed = feedMap.get(d.feedId);
        if (!feed) continue;
        covered.add(feed.roleKey);
        if (!VALID_IDENT.test(d.name.trim())) {
          keysOk = false;
          issues.push({
            vi: `Tên bảng \`${d.name}\` không hợp lệ (chỉ dùng chữ cái, số, \`_\`).`,
            en: `Table name \`${d.name}\` is invalid (use letters, digits, underscores).`,
          });
        }
        if (feed.requiresHistory === "scd2" && d.history !== "scd2") {
          historyOk = false;
          issues.push({
            vi: `\`${d.name || feed.defaultName}\` đang chọn \`${d.history.toUpperCase()}\` — khi thuộc tính thay đổi vào ngày 15/02, báo cáo tháng 01 bị sửa ngược!`,
            en: `\`${d.name || feed.defaultName}\` uses \`${d.history.toUpperCase()}\` — Feb 15 master updates retroactively rewrite closed Jan reports!`,
          });
          if (!diffTable) {
            diffTable = {
              name: "time2_history_diff",
              role: {
                vi: "Mô phỏng Time-2 (15/02): Keyboard đổi category → Gaming Gear, An chuyển → Da Nang",
                en: "Time-2 simulation (Feb 15): Keyboard category → Gaming Gear, An moved → Da Nang",
              },
              columns: ["order_id", "report_month", "expected_jan_dim", "your_scd1_result"],
              rows: [
                [1001, "2025-01", "Electronics", "Gaming Gear (CORRUPTED)"],
                [1001, "2025-01", "Hanoi", "Da Nang (CORRUPTED)"],
              ],
            };
          }
        }
        if ((feed.requiresHistory === "scd2" || d.history === "scd2") && !d.useSurrogateKey) {
          keysOk = false;
          issues.push({
            vi: `\`${d.name || feed.defaultName}\` bật SCD2 nhưng chưa bật Surrogate Key (\`_sk\`) — không lưu được 2 phiên bản cho cùng 1 natural key \`${feed.fkName}\`.`,
            en: `\`${d.name || feed.defaultName}\` uses SCD2 without a Surrogate Key (\`_sk\`) — cannot store multiple versions of \`${feed.fkName}\`.`,
          });
        }
      }

      const missing = this.requiredRoleKeys.filter((r) => !covered.has(r));
      const joinsOk = missing.length === 0;
      if (missing.length > 0) {
        issues.unshift({
          vi: `Thiếu bảng Dimension cho vai trò: ${missing.map((m) => `\`${m}\``).join(", ")}.`,
          en: `Missing required dimension roles: ${missing.map((m) => `\`${m}\``).join(", ")}.`,
        });
      }

      const ok = joinsOk && historyOk && keysOk;
      return {
        ok,
        historyOk,
        keysOk,
        joinsOk,
        issues,
        diffTable,
        message: ok
          ? {
              vi: "✓ Dimensions, khóa nối & SCD2 hợp lệ! Báo cáo tháng 01 giữ nguyên `Electronics` / `Hanoi` sau đợt cập nhật 15/02.",
              en: "✓ Dimensions, keys & SCD2 verified! January reports stay locked at `Electronics` / `Hanoi` after Feb 15 updates.",
            }
          : {
              vi: `✕ Phát hiện ${issues.length} lỗi ở bước Dimensions / Lịch sử SCD.`,
              en: `✕ Found ${issues.length} issue(s) in Dimensions / History checks.`,
            },
      };
    },
  },
  factsStep: {
    formulaPlaceholder:
      "CASE WHEN oltp_orders.status = 'completed' THEN oltp_order_items.quantity * oltp_order_items.unit_price ELSE 0 END",
    requiredMeasures: [
      {
        id: "units",
        label: { vi: "Số lượng đặt (`units_sold`)", en: "Units ordered (`units_sold`)" },
        hint: {
          vi: "Lấy trực tiếp số lượng dòng hàng từ `oltp_order_items` (cộng được theo mọi chiều).",
          en: "Line-level quantity from `oltp_order_items` (additive across all dimensions).",
        },
      },
      {
        id: "net_rev",
        label: {
          vi: "Doanh thu ròng thực thu (`net_revenue`)",
          en: "Net completed revenue (`net_revenue`)",
        },
        hint: {
          vi: "Chỉ tính đơn `completed`, dùng giá thực mua tại lúc giao dịch (KHÔNG dùng `list_price` hiện tại!).",
          en: "Include only `completed` orders using transacted purchase price (NOT mutable `list_price`!).",
        },
      },
    ],
    quickTokens: [
      "oltp_order_items.quantity",
      "oltp_order_items.unit_price",
      "oltp_orders.status",
      "oltp_orders.shipping_fee",
      "master_products.list_price",
      "CASE WHEN",
      "= 'completed'",
      "THEN",
      "ELSE 0 END",
      "*",
    ],
    evaluateModel(draft) {
      const grain = SHOPFLOW_LAB.grainStep.evaluateGrain(
        draft.grainCols,
        draft.dedupeRetries,
        draft.factName,
      );
      const dims = SHOPFLOW_LAB.dimensionStep.evaluateDimensions(draft.dimensions);
      const canvasTables = buildCanvasTables(SHOPFLOW_LAB, draft);

      // Evaluate every formula on T1 and T2
      let hasUnits = false;
      let hasNetRev = false;
      let formulaErr: BiText | null = null;
      let brokenTable: SampleTable | undefined;

      for (const m of draft.measures) {
        if (!m.formula.trim()) {
          formulaErr = {
            vi: `Measure \`${m.name || "measure"}\` chưa có công thức tính.`,
            en: `Measure \`${m.name || "measure"}\` is missing its formula.`,
          };
          continue;
        }
        const t1Vals: (number | null)[] = [];
        const t2Vals: (number | null)[] = [];
        let refCols: string[] = [];
        for (const r of SHOPFLOW_T1) {
          const res = evaluateMeasureFormula(m.formula, r);
          if (!res.ok) {
            formulaErr = res.error;
            break;
          }
          t1Vals.push(res.value);
          refCols = res.referencedColumns;
        }
        if (formulaErr) break;
        for (const r of SHOPFLOW_T2) {
          const res = evaluateMeasureFormula(m.formula, r);
          if (!res.ok) {
            formulaErr = res.error;
            break;
          }
          t2Vals.push(res.value);
        }
        if (formulaErr) break;

        // Trap 1: shipping_fee added raw as additive measure on line-item grain!
        if (refCols.includes("oltp_orders.shipping_fee") && m.additivity === "additive") {
          formulaErr = {
            vi: `✕ Bẫy cộng lặp ở \`${m.name}\`: \`oltp_orders.shipping_fee\` là cột cấp đơn hàng — đặt additive ở grain dòng hàng khiến đơn \`1001\` bị cộng phí ship 2 lần (20 + 20 = 40)!`,
            en: `✕ Double-count trap in \`${m.name}\`: \`oltp_orders.shipping_fee\` is order-level — marking it additive at line-item grain doubles order \`1001\` (20 + 20 = 40)!`,
          };
          brokenTable = {
            name: "shipping_fanout_diff",
            role: {
              vi: "Đơn 1001 có 2 dòng hàng — shipping_fee = 20 bị cộng lặp!",
              en: "Order 1001 has 2 line items — shipping_fee = 20 gets counted twice!",
            },
            columns: ["order_item_id", "order_id", "your_shipping_val", "expected_total_for_1001"],
            rows: [
              [501, 1001, 20, 20],
              [502, 1001, 20, "TOTAL = 40 (WRONG)"],
            ],
          };
          break;
        }

        const matchesUnits = SHOPFLOW_EXPECTED_UNITS.every((exp, i) => t1Vals[i] === exp);
        const matchesRevT1 = SHOPFLOW_EXPECTED_NET_REV.every((exp, i) => t1Vals[i] === exp);
        const matchesRevT2 = SHOPFLOW_EXPECTED_NET_REV.every((exp, i) => t2Vals[i] === exp);

        if (matchesUnits || (matchesRevT1 && matchesRevT2)) {
          formulaErr = validateAggregation(m, "additive");
          if (formulaErr) break;
          if (matchesUnits) hasUnits = true;
          else hasNetRev = true;
        } else if (matchesRevT1 && !matchesRevT2) {
          formulaErr = {
            vi: `✕ Lỗi Time-2 ở \`${m.name}\`: công thức đang tham chiếu \`master_products.list_price\`! Khi bàn phím đổi giá \`90 → 110\` ngày 15/02, doanh thu tháng 01 bị nhảy sai từ \`160 → 180\`.`,
            en: `✕ Time-2 mutation bug in \`${m.name}\`: formula references \`master_products.list_price\`! When Keyboard list price changes \`90 → 110\`, closed Jan revenue mutates \`160 → 180\`.`,
          };
          brokenTable = {
            name: "time2_price_bug",
            role: {
              vi: "So sánh kết quả Time-1 vs Time-2 trên các dòng hàng",
              en: "Time-1 vs Time-2 comparison across order items",
            },
            columns: ["order_item_id", "order_id", "expected_rev", "your_time2_rev"],
            rows: SHOPFLOW_T1.map((r, i) => [
              r["oltp_order_items.order_item_id"],
              r["oltp_order_items.order_id"],
              SHOPFLOW_EXPECTED_NET_REV[i],
              t2Vals[i],
            ]),
          };
        } else if (
          t1Vals[0] === 70 &&
          t1Vals[1] === 90 &&
          t1Vals[2] === 120 &&
          ((t1Vals[3] ?? 0) > 0 || (t1Vals[5] ?? 0) > 0)
        ) {
          formulaErr = {
            vi: `✕ Công thức \`${m.name}\` chưa lọc bỏ đơn \`refunded\` (#1004 = 90) và \`cancelled\` (#1006 = 30)!`,
            en: `✕ Formula \`${m.name}\` fails to exclude \`refunded\` (#1004 = 90) and \`cancelled\` (#1006 = 30) orders!`,
          };
          brokenTable = {
            name: "unfiltered_status_bug",
            role: {
              vi: "Các dòng đáng lẽ = 0 vì đơn đã hủy/hoàn tiền",
              en: "Rows that should net to 0 due to cancelled/refunded status",
            },
            columns: ["order_item_id", "order_id", "status", "expected_rev", "your_val"],
            rows: SHOPFLOW_T1.map((r, i) => [
              r["oltp_order_items.order_item_id"],
              r["oltp_order_items.order_id"],
              r["oltp_orders.status"],
              SHOPFLOW_EXPECTED_NET_REV[i],
              t1Vals[i],
            ]),
          };
        }
      }

      const formulasOk = !formulaErr && hasUnits && hasNetRev;
      if (!formulasOk && !formulaErr) {
        const missingParts: string[] = [];
        if (!hasUnits) missingParts.push("units_sold (`oltp_order_items.quantity`)");
        if (!hasNetRev) missingParts.push("net_revenue (`completed` × `unit_price`)");
        formulaErr = {
          vi: `Chưa đủ công thức Measure chuẩn: còn thiếu ${missingParts.join(" và ")}.`,
          en: `Missing required measure formula(s): ${missingParts.join(" and ")}.`,
        };
      }

      const answersOk = grain.ok && dims.ok && formulasOk;
      const checks: ModelCheckItem[] = [
        {
          id: "grain",
          label: { vi: "Grain", en: "Grain" },
          ok: grain.ok,
          detail: grain.message,
        },
        {
          id: "keys",
          label: { vi: "Keys", en: "Keys" },
          ok: dims.keysOk && grain.ok,
          detail: dims.keysOk
            ? {
                vi: "Khóa chính & Surrogate Key SCD2 hợp lệ.",
                en: "PKs and SCD2 surrogate keys valid.",
              }
            : {
                vi: "Bổ sung Surrogate Key (`_sk`) cho Dim SCD2.",
                en: "Enable surrogate keys for SCD2 dimensions.",
              },
        },
        {
          id: "joins",
          label: { vi: "Joins", en: "Joins" },
          ok: dims.joinsOk,
          detail: dims.joinsOk
            ? {
                vi: "Mỗi dòng fact tra đúng một dòng trong từng dimension (N:1).",
                en: "Each fact row matches one row in each dimension (N:1).",
              }
            : {
                vi: "Thiếu bảng Dim cần thiết để nối câu hỏi nghiệp vụ.",
                en: "Missing required dimension table(s).",
              },
        },
        {
          id: "formulas",
          label: { vi: "Formulas", en: "Formulas" },
          ok: formulasOk,
          detail: formulasOk
            ? {
                vi: "Cả `units_sold` và `net_revenue` đều đúng số trên dữ liệu thật.",
                en: "Both `units_sold` and `net_revenue` match real row outputs.",
              }
            : (formulaErr ?? {
                vi: "Kiểm tra lại công thức Fact.",
                en: "Review Fact measure formulas.",
              }),
        },
        {
          id: "history",
          label: { vi: "History", en: "History" },
          ok: dims.historyOk && formulasOk,
          detail:
            dims.historyOk && formulasOk
              ? {
                  vi: "Mô phỏng Time-2 (15/02): báo cáo tháng 01 giữ nguyên 100%.",
                  en: "Time-2 check (Feb 15): closed Jan totals stay immutable.",
                }
              : {
                  vi: "Đổi giá/danh mục làm lệch báo cáo tháng 01.",
                  en: "Price or category updates mutated January totals.",
                },
        },
        {
          id: "answers",
          label: { vi: "Answers", en: "Answers" },
          ok: answersOk,
          detail: answersOk
            ? { vi: "Mô hình trả lời khớp toàn bộ Q1–Q3.", en: "Model answers Q1–Q3 accurately." }
            : {
                vi: "Hoàn thiện các mục đỏ phía trên để mở kết quả Q1–Q3.",
                en: "Fix failing checks above to unlock Q1–Q3 answers.",
              },
        },
      ];

      // Compute real Q1/Q2/Q3 tables from T1
      const revByMonthCat = new Map<string, number>();
      const revByCityCust = new Map<string, number>();
      const unitsBySku = new Map<number, { name: string; units: number; rev: number }>();
      SHOPFLOW_T1.forEach((r, i) => {
        const net = SHOPFLOW_EXPECTED_NET_REV[i];
        const qty = SHOPFLOW_EXPECTED_UNITS[i];
        if (net > 0) {
          const mk = `${r.month}|${r["master_products.category"]}`;
          revByMonthCat.set(mk, (revByMonthCat.get(mk) ?? 0) + net);
          const ck = `${r["master_customers.city"]}|${r["master_customers.name"]}`;
          revByCityCust.set(ck, (revByCityCust.get(ck) ?? 0) + net);
        }
        const pid = r["oltp_order_items.product_id"];
        const cur = unitsBySku.get(pid) ?? {
          name: r["master_products.product_name"],
          units: 0,
          rev: 0,
        };
        cur.units += qty;
        cur.rev += net;
        unitsBySku.set(pid, cur);
      });

      const answerPreviews: AnswerPreviewItem[] = [
        {
          question: {
            vi: "Q1 · Doanh thu ròng theo tháng & danh mục (`as-was`)",
            en: "Q1 · Monthly net revenue by category (`as-was`)",
          },
          ok: answersOk,
          table: {
            name: "q1_category_revenue",
            role: {
              vi: "Kết quả chạy trực tiếp trên mô hình đã kiểm định",
              en: "Computed live from your verified model",
            },
            columns: ["month", "category", "net_revenue"],
            rows: [...revByMonthCat.entries()].map(([k, v]) => {
              const [m, c] = k.split("|");
              return [m, c, round2(v)];
            }),
          },
        },
        {
          question: {
            vi: "Q2 · Xếp hạng khách hàng VIP theo thành phố",
            en: "Q2 · Top customers by city",
          },
          ok: answersOk,
          table: {
            name: "q2_vip_customers",
            role: {
              vi: "Tổng hợp từ `completed` orders",
              en: "Aggregated from `completed` orders",
            },
            columns: ["city", "customer_name", "lifetime_spend"],
            rows: [...revByCityCust.entries()]
              .sort((a, b) => b[1] - a[1])
              .map(([k, v]) => {
                const [city, name] = k.split("|");
                return [city, name, round2(v)];
              }),
          },
        },
        {
          question: {
            vi: "Q3 · Đối soát Time-2 (15/02 sau khi Keyboard đổi giá 90 → 110)",
            en: "Q3 · Time-2 immutability check (Keyboard 90 → 110)",
          },
          ok: answersOk,
          table: {
            name: "q3_sku_time2_audit",
            role: { vi: "Doanh thu thực thu bất biến", en: "Immutable transacted revenue" },
            columns: ["product_name", "units_sold", "net_revenue_t2"],
            rows: [...unitsBySku.values()].map((v) => [v.name, v.units, round2(v.rev)]),
          },
        },
      ];

      return {
        passed: answersOk,
        checks,
        brokenTable: brokenTable ?? dims.diffTable,
        answerPreviews,
        canvasTables,
        summary: answersOk
          ? {
              vi: "✓ Xuất sắc! Cả 6 bài kiểm tra (Grain, Keys, Joins, Formulas, History, Answers) đều xanh — mô hình ShopFlow sẵn sàng cho Chặng 3 SQL!",
              en: "✓ Passed all 6 checks (Grain, Keys, Joins, Formulas, History, Answers) — ShopFlow model is ready for Stage 3 SQL!",
            }
          : {
              vi: "Còn bài kiểm tra chưa đạt — xem bảng dòng lỗi bên dưới để chỉnh công thức hoặc cấu hình SCD.",
              en: "Some checks failed — inspect the counterexample rows below to adjust your formula or SCD policy.",
            },
      };
    },
  },
  sampleSolution: {
    processPick: 0,
    factPlacement: "separate",
    missingPolicy: "unknown",
    factName: "fact_order_items",
    grainCols: ["oltp_order_items.order_item_id"],
    dedupeRetries: false,
    dimensions: [
      {
        id: "d1",
        name: "dim_products",
        feedId: "sf-products",
        history: "scd2",
        useSurrogateKey: true,
      },
      {
        id: "d2",
        name: "dim_customers",
        feedId: "sf-customers",
        history: "scd2",
        useSurrogateKey: true,
      },
      {
        id: "d3",
        name: "dim_dates",
        feedId: "sf-dates",
        history: "static",
        useSurrogateKey: false,
      },
    ],
    measures: [
      {
        id: "m1",
        name: "units_sold",
        formula: "oltp_order_items.quantity",
        additivity: "additive",
        purpose: "units",
      },
      {
        id: "m2",
        name: "net_revenue",
        formula:
          "CASE WHEN oltp_orders.status = 'completed' THEN oltp_order_items.quantity * oltp_order_items.unit_price ELSE 0 END",
        additivity: "additive",
        purpose: "revenue",
      },
    ],
  },
};

/* ============================================================================
 * 4. PulseWeb Clickstream Live Dataset
 * ============================================================================ */

interface ClickRow extends RowData {
  "raw_clickstream_events.event_id": number;
  "raw_clickstream_events.anonymous_id": string;
  "raw_clickstream_events.user_id": string | null;
  "raw_clickstream_events.page_url": string;
  "raw_clickstream_events.event_type": string;
  "app_page_catalog.category": string;
  "app_conversions.amount": number | null;
  "app_conversions.conversion_type": string | null;
}

const CLICK_DEDUPED_T1: ClickRow[] = [
  {
    "raw_clickstream_events.event_id": 101,
    "raw_clickstream_events.anonymous_id": "anon_a",
    "raw_clickstream_events.user_id": null,
    "raw_clickstream_events.page_url": "/blog/sql-guide",
    "raw_clickstream_events.event_type": "page_view",
    "app_page_catalog.category": "blog",
    "app_conversions.amount": null,
    "app_conversions.conversion_type": null,
  },
  {
    "raw_clickstream_events.event_id": 102,
    "raw_clickstream_events.anonymous_id": "anon_a",
    "raw_clickstream_events.user_id": null,
    "raw_clickstream_events.page_url": "/pricing",
    "raw_clickstream_events.event_type": "page_view",
    "app_page_catalog.category": "pricing",
    "app_conversions.amount": null,
    "app_conversions.conversion_type": null,
  },
  {
    "raw_clickstream_events.event_id": 103,
    "raw_clickstream_events.anonymous_id": "anon_a",
    "raw_clickstream_events.user_id": "u_42",
    "raw_clickstream_events.page_url": "/pricing/team",
    "raw_clickstream_events.event_type": "click",
    "app_page_catalog.category": "pricing",
    "app_conversions.amount": 49,
    "app_conversions.conversion_type": "upgrade",
  },
  {
    "raw_clickstream_events.event_id": 104,
    "raw_clickstream_events.anonymous_id": "anon_b",
    "raw_clickstream_events.user_id": null,
    "raw_clickstream_events.page_url": "/pricing",
    "raw_clickstream_events.event_type": "page_view",
    "app_page_catalog.category": "pricing",
    "app_conversions.amount": null,
    "app_conversions.conversion_type": null,
  },
];

const CLICK_EXP_PRICING = [0, 1, 1, 1];
const CLICK_EXP_REV = [0, 0, 49, 0];

const CLICKSTREAM_LAB: ScenarioModelingLabSpec = {
  scenarioId: "clickstream-analytics",
  processStep: {
    prompt: {
      vi: "Phễu chuyển đổi và sessionization của PulseWeb đều xuất phát từ quy trình nghiệp vụ nào?",
      en: "Which core business process drives PulseWeb's sessions and conversion funnel?",
    },
    options: [
      {
        label: {
          vi: "Người dùng tương tác (click / page_view) trên web & mobile app",
          en: "Visitors firing click / page_view events on web & mobile",
        },
        shortTag: { vi: "User interaction", en: "User interaction" },
        valid: true,
        why: {
          vi: "Chuẩn xác: từ dòng sự kiện atomic này ta xây dựng tiếp `sessions`, `conversions` và `daily_aggregates`.",
          en: "Correct: atomic user interactions power `sessions`, `conversions`, and `daily_aggregates`.",
        },
      },
      {
        label: {
          vi: "Đội Marketing sửa nhóm URL trong `app_page_catalog`",
          en: "Marketing renaming URL categories in `app_page_catalog`",
        },
        shortTag: { vi: "Catalog edit", en: "Catalog edit" },
        valid: false,
        why: {
          vi: "Đó là cập nhật Dimension (`pages`), không phải chuỗi hành vi khách hàng.",
          en: "That is a Dimension update (`pages`), not the visitor behavior stream.",
        },
      },
      {
        label: {
          vi: "Công việc compaction file Parquet hằng đêm",
          en: "Nightly Parquet file compaction jobs",
        },
        shortTag: { vi: "Ops job", en: "Ops job" },
        valid: false,
        why: {
          vi: "Chỉ là bảo trì hạ tầng, không phải quy trình nghiệp vụ đo lường.",
          en: "Infrastructure maintenance, not a business process.",
        },
      },
      {
        label: {
          vi: "Kế toán đối chiếu hóa đơn cuối tháng",
          en: "Finance closing monthly invoices",
        },
        shortTag: { vi: "Billing close", en: "Billing close" },
        valid: false,
        why: {
          vi: "Không chứa các bước đọc blog và xem `/pricing` trước khi mua.",
          en: "Misses pre-signup blog and `/pricing` touchpoints entirely.",
        },
      },
    ],
  },
  grainStep: {
    defaultFactPlaceholder: "fact_click_events",
    expectedRowCount: 4,
    supportsDedupeToggle: {
      label: {
        vi: "Khử trùng sự kiện retry theo `event_id` (loại dòng lặp từ SDK)",
        en: "Deduplicate retried `event_id` events (remove SDK duplicates)",
      },
      hint: {
        vi: "Để ý `raw_clickstream_events` có 2 dòng `event_id = 101` giống hệt nhau!",
        en: "Notice `raw_clickstream_events` contains two identical `event_id = 101` rows!",
      },
    },
    availableColumns: [
      {
        id: "raw_clickstream_events.event_id",
        label: "raw_clickstream_events.event_id",
        table: "raw_clickstream_events",
        note: { vi: "Mã sự kiện (có retry lặp)", en: "Event ID (has retry dup)" },
      },
      {
        id: "raw_clickstream_events.anonymous_id",
        label: "raw_clickstream_events.anonymous_id",
        table: "raw_clickstream_events",
        note: { vi: "Định danh khách ẩn danh", en: "Anonymous visitor ID" },
      },
      {
        id: "raw_clickstream_events.page_url",
        label: "raw_clickstream_events.page_url",
        table: "raw_clickstream_events",
        note: { vi: "URL trang xem", en: "Visited URL" },
      },
      {
        id: "app_conversions.conversion_id",
        label: "app_conversions.conversion_id",
        table: "app_conversions",
        note: { vi: "Mã chuyển đổi (CẨN THẬN FANOUT!)", en: "Conversion ID (FANOUT RISK!)" },
      },
    ],
    evaluateGrain(selectedCols, dedupeRetries, factName) {
      const fn = cleanTableName(factName, "fact_click_events");
      if (selectedCols.length === 0) {
        return {
          ok: false,
          status: "empty",
          rowCount: 0,
          expectedCount: 4,
          grainSentence: { vi: "Chưa chọn cột Grain.", en: "No grain columns selected yet." },
          message: {
            vi: "Chọn ít nhất 1 cột nguồn để kiểm tra số dòng.",
            en: "Pick at least 1 source column to test row counts.",
          },
        };
      }
      if (selectedCols.includes("app_conversions.conversion_id")) {
        return {
          ok: false,
          status: "fanout",
          rowCount: 5,
          expectedCount: 4,
          grainSentence: {
            vi: "Trộn `conversion_id` vào Fact sự kiện làm nhân dòng!",
            en: "Mixing `conversion_id` into the event Fact creates fanout!",
          },
          message: {
            vi: "✕ Bẫy M:N fanout: `event_id = 103` sinh ra cả `signup (501)` lẫn `upgrade (502)` nên trộn `conversion_id` nhân sự kiện 103 lên 2 lần!",
            en: "✕ M:N fanout: `event_id = 103` triggers both `signup (501)` and `upgrade (502)`, duplicating event 103!",
          },
          sampleTable: {
            name: "conversion_fanout_rows",
            role: {
              vi: "Sự kiện 103 bị nhân đôi khi gộp bảng conversions",
              en: "Event 103 duplicated by joining raw conversions",
            },
            columns: ["event_id", "anonymous_id", "conversion_id", "conversion_type", "amount"],
            rows: [
              [103, "anon_a", 501, "signup", 0],
              [103, "anon_a", 502, "upgrade", 49],
            ],
          },
        };
      }
      if (sameSet(selectedCols, ["raw_clickstream_events.event_id"])) {
        if (!dedupeRetries) {
          return {
            ok: false,
            status: "fanout",
            rowCount: 5,
            expectedCount: 4,
            grainSentence: {
              vi: "1 dòng = 1 `event_id` nhưng chưa bật khử trùng retry.",
              en: "Key is `event_id`, but retry deduplication is OFF.",
            },
            message: {
              vi: "✕ Phát hiện 5 dòng thay vì 4! `event_id = 101` xuất hiện 2 lần trong log thô — hãy bật khử trùng retry.",
              en: "✕ Got 5 rows instead of 4! `event_id = 101` appears twice in raw logs — enable retry deduplication.",
            },
            sampleTable: {
              name: "duplicate_event_101",
              role: {
                vi: "Dòng retry trùng hệt trong raw_clickstream_events",
                en: "Duplicate retried rows in raw_clickstream_events",
              },
              columns: ["event_id", "anonymous_id", "page_url", "event_ts"],
              rows: [
                [101, "anon_a", "/blog/sql-guide", "2025-03-01 09:00:00"],
                [101, "anon_a", "/blog/sql-guide", "2025-03-01 09:00:00"],
              ],
            },
          };
        }
        return {
          ok: true,
          status: "exact",
          rowCount: 4,
          expectedCount: 4,
          grainSentence: {
            vi: `1 dòng trong \`${fn}\` = 1 sự kiện duy nhất (\`event_id\`, đã khử trùng retry).`,
            en: `One row in \`${fn}\` = one deduplicated event (\`event_id\`).`,
          },
          message: {
            vi: `✓ Grain hợp lệ — \`${fn}\`: 4 sự kiện duy nhất từ 5 dòng log thô (đã loại bản retry \`101\`).`,
            en: `✓ Valid grain — \`${fn}\`: 4 unique events from 5 raw rows (deduped retry \`101\`).`,
          },
        };
      }
      if (isSuperset(selectedCols, ["raw_clickstream_events.event_id"])) {
        return {
          ok: false,
          status: "redundant",
          rowCount: 4,
          expectedCount: 4,
          grainSentence: { vi: "Grain đang dư cột thừa.", en: "Grain includes redundant columns." },
          message: {
            vi: "`event_id` đã đủ xác định duy nhất 1 sự kiện — bỏ các cột thừa để khóa gọn nhất.",
            en: "`event_id` already uniquely identifies each event — remove extra columns.",
          },
        };
      }
      return {
        ok: false,
        status: "coarse",
        rowCount: 2,
        expectedCount: 4,
        grainSentence: {
          vi: "Grain quá thô — mất trình tự từng trang xem!",
          en: "Grain too coarse — loses page sequence!",
        },
        message: {
          vi: "✕ Nhóm theo `anonymous_id` / `page_url` sẽ mất thứ tự click `09:00 → 09:30 → 10:01`, không chia được phiên 30 phút!",
          en: "✕ Grouping by `anonymous_id` / `page_url` destroys click ordering (`09:00 → 09:30 → 10:01`), breaking 30-min sessions!",
        },
      };
    },
  },
  dimensionStep: {
    requiredRoleKeys: ["pages", "users"],
    feeds: [
      {
        id: "cw-pages",
        label: { vi: "app_page_catalog → Danh mục URL", en: "app_page_catalog → Pages" },
        defaultName: "dim_pages",
        roleKey: "pages",
        fkName: "page_id",
        requiresHistory: "scd2",
        recommendedHistory: "scd2",
        description: {
          vi: "URL và phân nhóm `category` (`blog`, `pricing`, `checkout`).",
          en: "Page URL and mutable `category` (`blog`, `pricing`, `checkout`).",
        },
        columns: [
          { name: "page_id", type: "BIGINT", pk: true },
          { name: "url", type: "STRING" },
          { name: "category", type: "STRING" },
        ],
      },
      {
        id: "cw-users",
        label: {
          vi: "Identity Map (anonymous_id ↔ user_id)",
          en: "Identity Map (anonymous_id ↔ user_id)",
        },
        defaultName: "dim_users",
        roleKey: "users",
        fkName: "anonymous_id",
        requiresHistory: "scd1_or_static",
        recommendedHistory: "scd1",
        description: {
          vi: "Ánh xạ danh tính ẩn danh sang `user_id` sau khi đăng ký.",
          en: "Maps `anonymous_id` to canonical `user_id` upon signup.",
        },
        columns: [
          { name: "anonymous_id", type: "STRING", pk: true },
          { name: "user_id", type: "STRING" },
        ],
      },
    ],
    evaluateDimensions(dims) {
      const feedMap = new Map(this.feeds.map((f) => [f.id, f]));
      const covered = new Set<string>();
      const issues: BiText[] = [];
      let historyOk = true;
      let keysOk = true;
      let diffTable: SampleTable | undefined;

      for (const d of dims) {
        const feed = feedMap.get(d.feedId);
        if (!feed) continue;
        covered.add(feed.roleKey);
        if (feed.requiresHistory === "scd2" && d.history !== "scd2") {
          historyOk = false;
          issues.push({
            vi: `\`${d.name || feed.defaultName}\` đang để \`${d.history.toUpperCase()}\` — khi \`/pricing/team\` đổi phân nhóm sang \`enterprise\`, phễu tháng cũ bị nhảy số!`,
            en: `\`${d.name || feed.defaultName}\` uses \`${d.history.toUpperCase()}\` — recategorizing \`/pricing/team\` rewrites past funnel reports!`,
          });
          diffTable = {
            name: "page_category_time2_diff",
            role: {
              vi: "Mô phỏng Time-2: `/pricing/team` đổi category → enterprise",
              en: "Time-2 check: `/pricing/team` recategorized → enterprise",
            },
            columns: ["url", "event_date", "expected_as_was", "your_scd1_result"],
            rows: [["/pricing/team", "2025-03-01", "pricing", "enterprise (CORRUPTED)"]],
          };
        }
        if ((feed.requiresHistory === "scd2" || d.history === "scd2") && !d.useSurrogateKey) {
          keysOk = false;
          issues.push({
            vi: `\`${d.name || feed.defaultName}\` dùng SCD2 cần bật Surrogate Key (\`_sk\`).`,
            en: `\`${d.name || feed.defaultName}\` needs a Surrogate Key (\`_sk\`) for SCD2.`,
          });
        }
      }
      const missing = this.requiredRoleKeys.filter((r) => !covered.has(r));
      const joinsOk = missing.length === 0;
      if (missing.length > 0) {
        issues.unshift({
          vi: `Thiếu bảng Dimension bắt buộc: ${missing.map((m) => `\`${m}\``).join(", ")}.`,
          en: `Missing required dimension(s): ${missing.map((m) => `\`${m}\``).join(", ")}.`,
        });
      }
      const ok = joinsOk && historyOk && keysOk;
      return {
        ok,
        historyOk,
        keysOk,
        joinsOk,
        issues,
        diffTable,
        message: ok
          ? {
              vi: "✓ Dimensions chuẩn: giữ `anonymous_id` qua `dim_users` và bảo toàn phân nhóm URL lịch sử bằng SCD2 `dim_pages`.",
              en: "✓ Dimensions valid: preserves anonymous attribution via `dim_users` and historical URL categories via SCD2 `dim_pages`.",
            }
          : {
              vi: `✕ Phát hiện ${issues.length} vấn đề ở bước Dimensions / SCD.`,
              en: `✕ Found ${issues.length} issue(s) in Dimensions / SCD.`,
            },
      };
    },
  },
  factsStep: {
    formulaPlaceholder: "COALESCE(app_conversions.amount, 0)",
    requiredMeasures: [
      {
        id: "pricing_flag",
        label: {
          vi: "Sự kiện trong nhóm trang pricing (`is_pricing_view`)",
          en: "Pricing event indicator (`is_pricing_view`)",
        },
        hint: {
          vi: "Trả về `1` khi `app_page_catalog.category = 'pricing'`, ngược lại `0`.",
          en: "Evaluate to `1` when `app_page_catalog.category = 'pricing'`, else `0`.",
        },
      },
      {
        id: "conv_rev",
        label: {
          vi: "Doanh thu nâng cấp (`upgrade_revenue`)",
          en: "Upgrade revenue (`upgrade_revenue`)",
        },
        hint: {
          vi: "Dùng `COALESCE` hoặc `CASE WHEN ... = 'upgrade'` để trả về `0` khi chưa chuyển đổi (không bị NULL).",
          en: "Return `0` (not NULL) on non-converting events using `COALESCE` or `CASE WHEN`.",
        },
      },
    ],
    quickTokens: [
      "app_page_catalog.category",
      "app_conversions.amount",
      "app_conversions.conversion_type",
      "CASE WHEN",
      "= 'pricing'",
      "= 'upgrade'",
      "THEN 1 ELSE 0 END",
      "COALESCE(",
      ", 0)",
    ],
    evaluateModel(draft) {
      const grain = CLICKSTREAM_LAB.grainStep.evaluateGrain(
        draft.grainCols,
        draft.dedupeRetries,
        draft.factName,
      );
      const dims = CLICKSTREAM_LAB.dimensionStep.evaluateDimensions(draft.dimensions);
      const canvasTables = buildCanvasTables(CLICKSTREAM_LAB, draft);

      let hasPricing = false;
      let hasRev = false;
      let formulaErr: BiText | null = null;
      let brokenTable: SampleTable | undefined;

      for (const m of draft.measures) {
        const vals: (number | null)[] = [];
        for (const r of CLICK_DEDUPED_T1) {
          const res = evaluateMeasureFormula(m.formula, r);
          if (!res.ok) {
            formulaErr = res.error;
            break;
          }
          vals.push(res.value);
        }
        if (formulaErr) break;
        const pricing = CLICK_EXP_PRICING.every((exp, i) => vals[i] === exp);
        if (pricing || CLICK_EXP_REV.every((exp, i) => vals[i] === exp)) {
          formulaErr = validateAggregation(m, "additive");
          if (formulaErr) break;
          if (pricing) hasPricing = true;
          else hasRev = true;
        } else if (vals.some((v) => v === null) && m.formula.toLowerCase().includes("amount")) {
          formulaErr = {
            vi: `✕ Công thức \`${m.name}\` trả về \`NULL\` cho các dòng chưa mua hàng — bọc thêm \`COALESCE(..., 0)\` hoặc \`ELSE 0 END\`!`,
            en: `✕ Formula \`${m.name}\` yields \`NULL\` on non-converting events — wrap with \`COALESCE(..., 0)\` or \`ELSE 0 END\`!`,
          };
          brokenTable = {
            name: "null_measure_rows",
            role: {
              vi: "Các dòng thiếu COALESCE trả về NULL",
              en: "Rows returning NULL instead of 0",
            },
            columns: ["event_id", "page_url", "expected", "your_value"],
            rows: CLICK_DEDUPED_T1.map((r, i) => [
              r["raw_clickstream_events.event_id"],
              r["raw_clickstream_events.page_url"],
              CLICK_EXP_REV[i],
              vals[i],
            ]),
          };
        }
      }

      const formulasOk = !formulaErr && hasPricing && hasRev;
      if (!formulasOk && !formulaErr) {
        const missing: string[] = [];
        if (!hasPricing) missing.push("is_pricing_view (`category = 'pricing'`)");
        if (!hasRev) missing.push("upgrade_revenue (`COALESCE(app_conversions.amount, 0)`)");
        formulaErr = {
          vi: `Còn thiếu công thức chuẩn: ${missing.join(" và ")}.`,
          en: `Missing required measure formula(s): ${missing.join(" and ")}.`,
        };
      }

      const passed = grain.ok && dims.ok && formulasOk;
      const checks: ModelCheckItem[] = [
        { id: "grain", label: { vi: "Grain", en: "Grain" }, ok: grain.ok, detail: grain.message },
        {
          id: "keys",
          label: { vi: "Keys", en: "Keys" },
          ok: dims.keysOk && grain.ok,
          detail: dims.keysOk
            ? {
                vi: "Khóa `event_id` duy nhất & `_sk` SCD2 chuẩn.",
                en: "Unique `event_id` & SCD2 `_sk` valid.",
              }
            : {
                vi: "Bật Surrogate Key cho `dim_pages`.",
                en: "Enable surrogate key on `dim_pages`.",
              },
        },
        {
          id: "joins",
          label: { vi: "Joins", en: "Joins" },
          ok: dims.joinsOk,
          detail: dims.joinsOk
            ? {
                vi: "Không fanout — `anon_a` nâng cấp đúng `49`.",
                en: "No fanout — `anon_a` upgrade totals exactly `49`.",
              }
            : { vi: "Thiếu bảng Dim bắt buộc.", en: "Missing required dimensions." },
        },
        {
          id: "formulas",
          label: { vi: "Formulas", en: "Formulas" },
          ok: formulasOk,
          detail: formulasOk
            ? {
                vi: "Cả `is_pricing_view` và `upgrade_revenue` đều hợp lệ.",
                en: "Both `is_pricing_view` and `upgrade_revenue` verified.",
              }
            : (formulaErr ?? { vi: "Kiểm tra lại công thức.", en: "Check formulas." }),
        },
        {
          id: "history",
          label: { vi: "History", en: "History" },
          ok: dims.historyOk,
          detail: dims.historyOk
            ? {
                vi: "SCD2 bảo toàn phân nhóm URL lịch sử.",
                en: "SCD2 preserves historical URL categories.",
              }
            : { vi: "Bật SCD2 cho `dim_pages`.", en: "Enable SCD2 on `dim_pages`." },
        },
        {
          id: "answers",
          label: { vi: "Answers", en: "Answers" },
          ok: passed,
          detail: passed
            ? {
                vi: "Đáp án phễu `/pricing` khớp chuẩn.",
                en: "Funnel preview matches ground truth.",
              }
            : { vi: "Sửa các mục đỏ để xem kết quả cuối.", en: "Resolve failed checks above." },
        },
      ];

      const answerPreviews: AnswerPreviewItem[] = [
        {
          question: {
            vi: "Q1 · Đếm sự kiện thuộc nhóm trang `pricing` sau khi khử trùng",
            en: "Q1 · Deduplicated events in the `pricing` category",
          },
          ok: passed,
          table: {
            name: "q1_pricing_views",
            role: {
              vi: "4 sự kiện duy nhất (đã loại retry 101)",
              en: "4 unique events (retry 101 removed)",
            },
            columns: ["anonymous_id", "total_events", "pricing_events"],
            rows: [
              ["anon_a", 3, 2],
              ["anon_b", 1, 1],
            ],
          },
        },
        {
          question: {
            vi: "Q2 · Doanh thu nâng cấp không fanout",
            en: "Q2 · Fanout-free upgrade revenue",
          },
          ok: passed,
          table: {
            name: "q2_upgrade_revenue",
            role: { vi: "anon_a = 49 (không bị 98)", en: "anon_a = 49 (not 98)" },
            columns: ["anonymous_id", "upgrade_revenue"],
            rows: [
              ["anon_a", 49],
              ["anon_b", 0],
            ],
          },
        },
      ];

      return {
        passed,
        checks,
        brokenTable: brokenTable ?? dims.diffTable,
        answerPreviews,
        canvasTables,
        summary: passed
          ? {
              vi: "✓ Hoàn hảo! Mô hình PulseWeb khử trùng chuẩn, chặn fanout và sẵn sàng sang Chặng 3 SQL!",
              en: "✓ Passed all 6 checks! PulseWeb model is deduped, fanout-safe, and ready for Stage 3 SQL!",
            }
          : {
              vi: "Còn lỗi cần chỉnh — xem bảng dòng minh họa bên dưới.",
              en: "Checks failed — inspect the counterexample rows below.",
            },
      };
    },
  },
  sampleSolution: {
    processPick: 0,
    factPlacement: "separate",
    missingPolicy: "unknown",
    factName: "fact_click_events",
    grainCols: ["raw_clickstream_events.event_id"],
    dedupeRetries: true,
    dimensions: [
      { id: "d1", name: "dim_pages", feedId: "cw-pages", history: "scd2", useSurrogateKey: true },
      { id: "d2", name: "dim_users", feedId: "cw-users", history: "scd1", useSurrogateKey: false },
    ],
    measures: [
      {
        id: "m1",
        name: "is_pricing_view",
        formula: "CASE WHEN app_page_catalog.category = 'pricing' THEN 1 ELSE 0 END",
        additivity: "additive",
        purpose: "flag",
      },
      {
        id: "m2",
        name: "upgrade_revenue",
        formula: "COALESCE(app_conversions.amount, 0)",
        additivity: "additive",
        purpose: "revenue",
      },
    ],
  },
};

/* ============================================================================
 * 5. VeloRide Ride-Hailing Live Dataset
 * ============================================================================ */

interface TripRow extends RowData {
  "oltp_trip_bookings.trip_id": number;
  "oltp_trip_bookings.driver_id": number;
  "oltp_trip_bookings.pickup_zone": string;
  "oltp_trip_bookings.dropoff_zone": string;
  "oltp_trip_bookings.city": string;
  "oltp_trip_bookings.fare": number;
  "oltp_trip_bookings.status": string;
  "oltp_trip_feedback.author_role": string | null;
  "oltp_trip_feedback.score": number | null;
}

const VELORIDE_T1: TripRow[] = [
  {
    "oltp_trip_bookings.trip_id": 101,
    "oltp_trip_bookings.driver_id": 1,
    "oltp_trip_bookings.pickup_zone": "Noi Bai Airport",
    "oltp_trip_bookings.dropoff_zone": "Hoan Kiem",
    "oltp_trip_bookings.city": "Hanoi",
    "oltp_trip_bookings.fare": 320,
    "oltp_trip_bookings.status": "completed",
    "oltp_trip_feedback.author_role": "rider",
    "oltp_trip_feedback.score": 5,
  },
  {
    "oltp_trip_bookings.trip_id": 102,
    "oltp_trip_bookings.driver_id": 1,
    "oltp_trip_bookings.pickup_zone": "Noi Bai Airport",
    "oltp_trip_bookings.dropoff_zone": "Hoan Kiem",
    "oltp_trip_bookings.city": "Hanoi",
    "oltp_trip_bookings.fare": 340,
    "oltp_trip_bookings.status": "completed",
    "oltp_trip_feedback.author_role": "rider",
    "oltp_trip_feedback.score": 4,
  },
  {
    "oltp_trip_bookings.trip_id": 103,
    "oltp_trip_bookings.driver_id": 1,
    "oltp_trip_bookings.pickup_zone": "Hoan Kiem",
    "oltp_trip_bookings.dropoff_zone": "Cau Giay",
    "oltp_trip_bookings.city": "Hanoi",
    "oltp_trip_bookings.fare": 90,
    "oltp_trip_bookings.status": "cancelled",
    "oltp_trip_feedback.author_role": null,
    "oltp_trip_feedback.score": null,
  },
  {
    "oltp_trip_bookings.trip_id": 104,
    "oltp_trip_bookings.driver_id": 2,
    "oltp_trip_bookings.pickup_zone": "Hoan Kiem",
    "oltp_trip_bookings.dropoff_zone": "Cau Giay",
    "oltp_trip_bookings.city": "Hanoi",
    "oltp_trip_bookings.fare": 95,
    "oltp_trip_bookings.status": "completed",
    "oltp_trip_feedback.author_role": "driver",
    "oltp_trip_feedback.score": 5,
  },
  {
    "oltp_trip_bookings.trip_id": 105,
    "oltp_trip_bookings.driver_id": 3,
    "oltp_trip_bookings.pickup_zone": "Tan Son Nhat",
    "oltp_trip_bookings.dropoff_zone": "District 1",
    "oltp_trip_bookings.city": "HCMC",
    "oltp_trip_bookings.fare": 250,
    "oltp_trip_bookings.status": "completed",
    "oltp_trip_feedback.author_role": "rider",
    "oltp_trip_feedback.score": 5,
  },
  {
    "oltp_trip_bookings.trip_id": 106,
    "oltp_trip_bookings.driver_id": 4,
    "oltp_trip_bookings.pickup_zone": "Tan Son Nhat",
    "oltp_trip_bookings.dropoff_zone": "District 1",
    "oltp_trip_bookings.city": "HCMC",
    "oltp_trip_bookings.fare": 110,
    "oltp_trip_bookings.status": "cancelled",
    "oltp_trip_feedback.author_role": null,
    "oltp_trip_feedback.score": null,
  },
];

const VELO_EXP_COMPLETED = [1, 1, 0, 1, 1, 0];
const VELO_EXP_FARE = [320, 340, 0, 95, 250, 0];
const VELO_EXP_RIDER_SCORE = [5, 4, null, null, 5, null];

const VELORIDE_LAB: ScenarioModelingLabSpec = {
  scenarioId: "ride-hailing",
  processStep: {
    prompt: {
      vi: "Bảng hiệu suất tài xế và bản đồ tuyến đường nóng của VeloRide đo lường quy trình nghiệp vụ nào?",
      en: "Which core business process drives VeloRide's driver scorecard and top-route reports?",
    },
    options: [
      {
        label: {
          vi: "Các chuyến xe được đặt & hoàn thành (`oltp_trip_bookings`)",
          en: "Trip bookings & completions (`oltp_trip_bookings`)",
        },
        shortTag: { vi: "Trip execution", en: "Trip execution" },
        valid: true,
        why: {
          vi: "Chuẩn xác: số chuyến, cước phí và cặp điểm đón–trả đều thuộc quy trình thực hiện chuyến đi.",
          en: "Correct: completed counts, fares, and pickup/dropoff routes come from trip execution.",
        },
      },
      {
        label: {
          vi: "Hành khách mở app nhưng chưa đặt xe",
          en: "Riders opening the app without booking",
        },
        shortTag: { vi: "App open", en: "App open" },
        valid: false,
        why: {
          vi: "Không tạo cước phí hay tuyến đón–trả hoàn thành.",
          en: "Produces no fares or completed trip routes.",
        },
      },
      {
        label: {
          vi: "Tài xế đổi phương tiện trong `master_accounts`",
          en: "Drivers changing vehicle type in `master_accounts`",
        },
        shortTag: { vi: "Fleet edit", en: "Fleet edit" },
        valid: false,
        why: {
          vi: "Là cập nhật thuộc tính Dimension (`drivers`), không phải bảng Fact chuyến đi.",
          en: "That is a Dimension attribute change (`drivers`), not the trip Fact process.",
        },
      },
      {
        label: {
          vi: "Đội vận hành gửi thông báo khuyến mãi",
          en: "Operations sending promo notifications",
        },
        shortTag: { vi: "Marketing", en: "Marketing" },
        valid: false,
        why: {
          vi: "Không phải sự kiện cốt lõi sinh cước phí và đánh giá.",
          en: "Not the core operational event behind fares and ratings.",
        },
      },
    ],
  },
  grainStep: {
    defaultFactPlaceholder: "fact_trips",
    expectedRowCount: 6,
    availableColumns: [
      {
        id: "oltp_trip_bookings.trip_id",
        label: "oltp_trip_bookings.trip_id",
        table: "oltp_trip_bookings",
        note: { vi: "Mã chuyến đi duy nhất", en: "Unique trip PK" },
      },
      {
        id: "oltp_trip_bookings.driver_id",
        label: "oltp_trip_bookings.driver_id",
        table: "oltp_trip_bookings",
        note: { vi: "Mã tài xế", en: "Driver ID" },
      },
      {
        id: "oltp_trip_feedback.feedback_id",
        label: "oltp_trip_feedback.feedback_id",
        table: "oltp_trip_feedback",
        note: { vi: "Mã phản hồi (CẨN THẬN FANOUT!)", en: "Feedback ID (FANOUT RISK!)" },
      },
    ],
    evaluateGrain(selectedCols, _dedupe, factName) {
      const fn = cleanTableName(factName, "fact_trips");
      if (selectedCols.length === 0) {
        return {
          ok: false,
          status: "empty",
          rowCount: 0,
          expectedCount: 6,
          grainSentence: { vi: "Chưa chọn cột Grain.", en: "No grain columns selected yet." },
          message: {
            vi: "Chọn ít nhất 1 cột nguồn để kiểm tra.",
            en: "Select at least 1 column to verify.",
          },
        };
      }
      if (selectedCols.includes("oltp_trip_feedback.feedback_id")) {
        return {
          ok: false,
          status: "fanout",
          rowCount: 7,
          expectedCount: 6,
          grainSentence: {
            vi: "Trộn `feedback_id` vào Fact chuyến đi nhân đôi chuyến `101`!",
            en: "Mixing `feedback_id` into `fact_trips` duplicates trip `101`!",
          },
          message: {
            vi: "✕ Bẫy fanout nghiêm trọng: chuyến `101` (cước `320`) có 2 dòng feedback (`rider` + `driver`) nên bị đếm thành `640`!",
            en: "✕ Serious fanout: trip `101` (`fare = 320`) has 2 feedback rows (`rider` + `driver`), doubling its fare to `640`!",
          },
          sampleTable: {
            name: "trip_101_fanout",
            role: {
              vi: "Chuyến 101 bị nhân đôi cước phí vì feedback 2 chiều",
              en: "Trip 101 fare doubled by two-way feedback",
            },
            columns: ["trip_id", "fare", "feedback_id", "author_role", "score"],
            rows: [
              [101, 320, 1, "rider", 5],
              [101, 320, 2, "driver", 4],
            ],
          },
        };
      }
      if (sameSet(selectedCols, ["oltp_trip_bookings.trip_id"])) {
        return {
          ok: true,
          status: "exact",
          rowCount: 6,
          expectedCount: 6,
          grainSentence: {
            vi: `1 dòng trong \`${fn}\` = 1 chuyến xe (\`trip_id\`).`,
            en: `One row in \`${fn}\` = one vehicle trip (\`trip_id\`).`,
          },
          message: {
            vi: `✓ Grain hợp lệ — \`${fn}\`: 6 chuyến khớp trọn 6 dòng \`oltp_trip_bookings\` (không bị lặp bởi feedback).`,
            en: `✓ Valid grain — \`${fn}\`: 6 trips matching 6 booking rows (safe from feedback fanout).`,
          },
        };
      }
      return {
        ok: false,
        status: "coarse",
        rowCount: 4,
        expectedCount: 6,
        grainSentence: { vi: "Grain chưa chuẩn.", en: "Invalid grain selection." },
        message: {
          vi: "✕ Hãy dùng đúng khóa tối giản `oltp_trip_bookings.trip_id` để giữ nguyên từng chuyến đơn lẻ.",
          en: "✕ Use the minimal key `oltp_trip_bookings.trip_id` to preserve each individual trip.",
        },
      };
    },
  },
  dimensionStep: {
    requiredRoleKeys: ["drivers", "riders", "locations"],
    feeds: [
      {
        id: "vr-drivers",
        label: { vi: "Tách Drivers từ master_accounts", en: "Split Drivers from master_accounts" },
        defaultName: "dim_drivers",
        roleKey: "drivers",
        fkName: "driver_id",
        requiresHistory: "scd2",
        recommendedHistory: "scd2",
        description: {
          vi: "Tài xế kèm `vehicle_type`, `license_no` (SCD2 giữ lịch sử đổi xe).",
          en: "Drivers with `vehicle_type`, `license_no` (SCD2 tracks vehicle upgrades).",
        },
        columns: [
          { name: "driver_id", type: "BIGINT", pk: true },
          { name: "name", type: "STRING" },
          { name: "vehicle_type", type: "STRING" },
          { name: "license_no", type: "STRING" },
          { name: "city", type: "STRING" },
        ],
      },
      {
        id: "vr-riders",
        label: { vi: "Tách Riders từ master_accounts", en: "Split Riders from master_accounts" },
        defaultName: "dim_riders",
        roleKey: "riders",
        fkName: "rider_id",
        requiresHistory: "scd1_or_static",
        recommendedHistory: "scd1",
        description: {
          vi: "Hành khách gọn sạch, không dính cột NULL `vehicle_type`/`license_no`.",
          en: "Clean riders table with zero sparse `vehicle_type`/`license_no` NULLs.",
        },
        columns: [
          { name: "rider_id", type: "BIGINT", pk: true },
          { name: "name", type: "STRING" },
          { name: "city", type: "STRING" },
        ],
      },
      {
        id: "vr-locations",
        label: {
          vi: "Role-Playing Locations (2 FK: pickup & dropoff)",
          en: "Role-Playing Locations (Dual FK: pickup & dropoff)",
        },
        defaultName: "dim_locations",
        roleKey: "locations",
        fkName: "pickup_location_id",
        secondaryFkName: "dropoff_location_id",
        requiresHistory: "scd1_or_static",
        recommendedHistory: "static",
        dualFk: true,
        description: {
          vi: "1 bảng khu vực duy nhất nối 2 lần từ `trips` (`pickup` + `dropoff`).",
          en: "Single authoritative zone table linked twice (`pickup` + `dropoff`).",
        },
        columns: [
          { name: "location_id", type: "BIGINT", pk: true },
          { name: "zone_name", type: "STRING" },
          { name: "city", type: "STRING" },
        ],
      },
      {
        id: "vr-mixed-trap",
        label: {
          vi: "Giữ nguyên master_accounts gộp (Anti-pattern)",
          en: "Keep raw mixed master_accounts (Anti-pattern)",
        },
        defaultName: "dim_accounts",
        roleKey: "mixed_trap",
        fkName: "account_id",
        requiresHistory: "scd1_or_static",
        recommendedHistory: "scd1",
        isTrap: true,
        trapWhy: {
          vi: "Trộn chung tài xế và khách khiến toàn bộ hành khách (`Lan`, `Huy`) bị NULL cột `vehicle_type` & `license_no`.",
          en: "Mixing drivers and riders leaves `vehicle_type` & `license_no` NULL for every rider.",
        },
        description: {
          vi: "Bảng gộp chứa nhiều cột NULL thưa theo vai trò.",
          en: "Sparse mixed table carrying role-specific NULLs.",
        },
        columns: [
          { name: "account_id", type: "BIGINT", pk: true },
          { name: "role", type: "STRING" },
          { name: "vehicle_type", type: "STRING" },
          { name: "license_no", type: "STRING" },
        ],
      },
    ],
    evaluateDimensions(dims) {
      const feedMap = new Map(this.feeds.map((f) => [f.id, f]));
      const covered = new Set<string>();
      const issues: BiText[] = [];
      let historyOk = true;
      let keysOk = true;
      let diffTable: SampleTable | undefined;

      for (const d of dims) {
        const feed = feedMap.get(d.feedId);
        if (!feed) continue;
        if (feed.isTrap) {
          keysOk = false;
          issues.push(
            feed.trapWhy ?? { vi: "Bảng gộp sai chuẩn.", en: "Sparse mixed table trap." },
          );
          continue;
        }
        covered.add(feed.roleKey);
        if (feed.requiresHistory === "scd2" && d.history !== "scd2") {
          historyOk = false;
          issues.push({
            vi: `\`${d.name || feed.defaultName}\` đang để \`${d.history.toUpperCase()}\` — khi tài xế \`Nam\` nâng cấp từ \`Bike → Sedan\`, doanh thu chuyến cũ bị quy sai loại xe!`,
            en: `\`${d.name || feed.defaultName}\` uses \`${d.history.toUpperCase()}\` — when \`Nam\` upgrades \`Bike → Sedan\`, past trip attribution breaks!`,
          });
          diffTable = {
            name: "driver_vehicle_time2_diff",
            role: {
              vi: "Mô phỏng Time-2: Nam đổi xe Bike → Sedan",
              en: "Time-2 check: Nam upgraded Bike → Sedan",
            },
            columns: ["trip_id", "driver", "expected_vehicle", "your_scd1_result"],
            rows: [[104, "Nam", "Bike", "Sedan (CORRUPTED)"]],
          };
        }
        if ((feed.requiresHistory === "scd2" || d.history === "scd2") && !d.useSurrogateKey) {
          keysOk = false;
          issues.push({
            vi: `\`${d.name || feed.defaultName}\` bật SCD2 cần Surrogate Key (\`_sk\`).`,
            en: `\`${d.name || feed.defaultName}\` needs a surrogate key (\`_sk\`) for SCD2.`,
          });
        }
      }
      const missing = this.requiredRoleKeys.filter((r) => !covered.has(r));
      const joinsOk = missing.length === 0;
      if (missing.length > 0) {
        issues.unshift({
          vi: `Thiếu bảng Dimension bắt buộc: ${missing.map((m) => `\`${m}\``).join(", ")}.`,
          en: `Missing required dimension(s): ${missing.map((m) => `\`${m}\``).join(", ")}.`,
        });
      }
      const ok = joinsOk && historyOk && keysOk;
      return {
        ok,
        historyOk,
        keysOk,
        joinsOk,
        issues,
        diffTable,
        message: ok
          ? {
              vi: "✓ Dimensions chuẩn: tách sạch `drivers` (SCD2), `riders`, và Role-Playing `locations` (2 FK).",
              en: "✓ Dimensions valid: clean `drivers` (SCD2), `riders`, and Role-Playing `locations` (dual FK).",
            }
          : {
              vi: `✕ Phát hiện ${issues.length} lỗi ở bước Dimensions.`,
              en: `✕ Found ${issues.length} issue(s) in Dimensions.`,
            },
      };
    },
  },
  factsStep: {
    formulaPlaceholder:
      "CASE WHEN oltp_trip_bookings.status = 'completed' THEN oltp_trip_bookings.fare ELSE 0 END",
    requiredMeasures: [
      {
        id: "completed_flag",
        label: {
          vi: "Cờ chuyến hoàn thành (`is_completed`)",
          en: "Completed trip flag (`is_completed`)",
        },
        hint: {
          vi: "1 nếu `status = 'completed'`, ngược lại 0.",
          en: "1 when `status = 'completed'`, else 0.",
        },
      },
      {
        id: "completed_fare",
        label: {
          vi: "Cước phí thực thu (`completed_fare`)",
          en: "Completed fare (`completed_fare`)",
        },
        hint: {
          vi: "Loại chuyến hủy (`103` = 90, `106` = 110) khỏi tổng thu nhập tài xế.",
          en: "Exclude cancelled trips (`103` = 90, `106` = 110) from driver earnings.",
        },
      },
      {
        id: "rider_score",
        label: {
          vi: "Điểm từ hành khách (`rider_rating`)",
          en: "Rider-only score (`rider_rating`)",
        },
        hint: {
          vi: "Chỉ lấy `author_role = 'rider'`, không khớp phải để **`NULL`** (KHÔNG được `ELSE 0`!).",
          en: "Keep only `author_role = 'rider'`; unmatched rows MUST return **`NULL`** (never `ELSE 0`!).",
        },
      },
    ],
    quickTokens: [
      "oltp_trip_bookings.status",
      "oltp_trip_bookings.fare",
      "oltp_trip_feedback.author_role",
      "oltp_trip_feedback.score",
      "CASE WHEN",
      "= 'completed'",
      "= 'rider'",
      "THEN",
      "ELSE 0 END",
      "ELSE NULL END",
    ],
    evaluateModel(draft) {
      const grain = VELORIDE_LAB.grainStep.evaluateGrain(
        draft.grainCols,
        draft.dedupeRetries,
        draft.factName,
      );
      const dims = VELORIDE_LAB.dimensionStep.evaluateDimensions(draft.dimensions);
      const canvasTables = buildCanvasTables(VELORIDE_LAB, draft);

      let hasFlag = false;
      let hasFare = false;
      let hasRating = false;
      let formulaErr: BiText | null = null;
      let brokenTable: SampleTable | undefined;

      for (const m of draft.measures) {
        const vals: (number | null)[] = [];
        for (const r of VELORIDE_T1) {
          const res = evaluateMeasureFormula(m.formula, r);
          if (!res.ok) {
            formulaErr = res.error;
            break;
          }
          vals.push(res.value);
        }
        if (formulaErr) break;
        const flag = VELO_EXP_COMPLETED.every((exp, i) => vals[i] === exp);
        const fare = VELO_EXP_FARE.every((exp, i) => vals[i] === exp);
        const rating = VELO_EXP_RIDER_SCORE.every((exp, i) => vals[i] === exp);
        if (flag || fare || rating) {
          formulaErr = validateAggregation(m, rating ? "non_additive" : "additive");
          if (formulaErr) break;
          if (flag) hasFlag = true;
          if (fare) hasFare = true;
          if (rating) hasRating = true;
        } else if (vals[3] === 0 && vals[0] === 5 && vals[1] === 4) {
          formulaErr = {
            vi: `✕ Bẫy \`ELSE 0\` ở \`${m.name}\`: biến chuyến chưa có đánh giá từ khách (\`Nam\`, chuyến 104) thành **0 sao**, kéo tụt điểm trung bình oan! Hãy đổi thành \`ELSE NULL END\`.`,
            en: `✕ \`ELSE 0\` trap in \`${m.name}\`: turns unrated trip \`104\` (\`Nam\`) into a **0-star review**! Use \`ELSE NULL END\`.`,
          };
          brokenTable = {
            name: "else_zero_rating_bug",
            role: { vi: "So sánh NULL vs 0 sao sai thực tế", en: "NULL vs fake 0-star comparison" },
            columns: ["trip_id", "author_role", "expected_score", "your_score"],
            rows: VELORIDE_T1.map((r, i) => [
              r["oltp_trip_bookings.trip_id"],
              r["oltp_trip_feedback.author_role"],
              VELO_EXP_RIDER_SCORE[i],
              vals[i],
            ]),
          };
        } else if (vals[3] === 5 && vals[0] === 5) {
          formulaErr = {
            vi: `✕ \`${m.name}\` chưa lọc \`author_role = 'rider'\` — đang lấy cả điểm tài xế chấm ngược lại hành khách (chuyến 104 của Nam)!`,
            en: `✕ \`${m.name}\` fails to filter \`author_role = 'rider'\` — leaks driver-authored review on trip 104!`,
          };
        }
      }

      const formulasOk = !formulaErr && hasFlag && hasFare && hasRating;
      if (!formulasOk && !formulaErr) {
        const missing: string[] = [];
        if (!hasFlag) missing.push("is_completed");
        if (!hasFare) missing.push("completed_fare");
        if (!hasRating) missing.push("rider_rating (ELSE NULL)");
        formulaErr = {
          vi: `Thiếu công thức chuẩn: ${missing.join(", ")}.`,
          en: `Missing required measure formula(s): ${missing.join(", ")}.`,
        };
      }

      const passed = grain.ok && dims.ok && formulasOk;
      const checks: ModelCheckItem[] = [
        { id: "grain", label: { vi: "Grain", en: "Grain" }, ok: grain.ok, detail: grain.message },
        {
          id: "keys",
          label: { vi: "Keys", en: "Keys" },
          ok: dims.keysOk && grain.ok,
          detail: dims.keysOk
            ? {
                vi: "Tách sạch bảng Dim, không dính cột NULL thưa.",
                en: "Clean split dimensions with zero sparse NULLs.",
              }
            : {
                vi: "Sửa lại bảng Dim hoặc bật Surrogate Key SCD2.",
                en: "Fix trap dimension or enable SCD2 surrogate keys.",
              },
        },
        {
          id: "joins",
          label: { vi: "Joins", en: "Joins" },
          ok: dims.joinsOk,
          detail: dims.joinsOk
            ? {
                vi: "Role-Playing `locations` nối 2 FK đón/trả chuẩn.",
                en: "Role-Playing `locations` wired with dual FKs.",
              }
            : { vi: "Thiếu bảng Dim bắt buộc.", en: "Missing required dimensions." },
        },
        {
          id: "formulas",
          label: { vi: "Formulas", en: "Formulas" },
          ok: formulasOk,
          detail: formulasOk
            ? {
                vi: "Cả `is_completed`, `completed_fare` và `rider_rating` đều chuẩn.",
                en: "All 3 formulas verified.",
              }
            : (formulaErr ?? { vi: "Kiểm tra lại công thức.", en: "Review formulas." }),
        },
        {
          id: "history",
          label: { vi: "History", en: "History" },
          ok: dims.historyOk,
          detail: dims.historyOk
            ? {
                vi: "SCD2 bảo toàn loại xe lịch sử của tài xế.",
                en: "SCD2 preserves historical driver vehicle types.",
              }
            : { vi: "Bật SCD2 cho `dim_drivers`.", en: "Enable SCD2 on `dim_drivers`." },
        },
        {
          id: "answers",
          label: { vi: "Answers", en: "Answers" },
          ok: passed,
          detail: passed
            ? {
                vi: "Scorecard tài xế & tuyến đường khớp chuẩn.",
                en: "Scorecard and route previews match truth.",
              }
            : { vi: "Hoàn thành các mục đỏ phía trên.", en: "Fix failing checks above." },
        },
      ];

      const answerPreviews: AnswerPreviewItem[] = [
        {
          question: {
            vi: "Q1 & Q3 · Scorecard tài xế (giữ Nam = NULL)",
            en: "Q1 & Q3 · Driver scorecard (Nam stays NULL)",
          },
          ok: passed,
          table: {
            name: "q1_driver_scorecard",
            role: {
              vi: "Không cộng chuyến hủy 103/106, không gán 0 sao oan",
              en: "Excludes cancelled 103/106, keeps unrated NULL",
            },
            columns: ["driver", "completed_trips", "total_fare", "avg_rider_rating"],
            rows: [
              ["Minh", 2, 660, 4.5],
              ["Nam", 1, 95, null],
              ["Linh", 1, 250, 5.0],
            ],
          },
        },
        {
          question: {
            vi: "Q2 · Tuyến đón–trả nóng nhất (Role-Playing `locations`)",
            en: "Q2 · Top directed routes (Role-Playing `locations`)",
          },
          ok: passed,
          table: {
            name: "q2_top_routes",
            role: { vi: "Tính trên chuyến completed", en: "Completed trips only" },
            columns: ["city", "pickup_zone", "dropoff_zone", "trips"],
            rows: [
              ["Hanoi", "Noi Bai Airport", "Hoan Kiem", 2],
              ["HCMC", "Tan Son Nhat", "District 1", 1],
            ],
          },
        },
      ];

      return {
        passed,
        checks,
        brokenTable: brokenTable ?? dims.diffTable,
        answerPreviews,
        canvasTables,
        summary: passed
          ? {
              vi: "✓ Xuất sắc! Cả 6 bài kiểm tra VeloRide đều đạt — sẵn sàng sang Chặng 3 SQL!",
              en: "✓ Passed all 6 VeloRide checks — ready for Stage 3 SQL!",
            }
          : {
              vi: "Còn bài kiểm tra chưa đạt — xem dòng minh họa bên dưới.",
              en: "Some checks failed — inspect the counterexample rows below.",
            },
      };
    },
  },
  sampleSolution: {
    processPick: 0,
    factPlacement: "separate",
    missingPolicy: "unknown",
    factName: "fact_trips",
    grainCols: ["oltp_trip_bookings.trip_id"],
    dedupeRetries: false,
    dimensions: [
      {
        id: "d1",
        name: "dim_drivers",
        feedId: "vr-drivers",
        history: "scd2",
        useSurrogateKey: true,
      },
      {
        id: "d2",
        name: "dim_riders",
        feedId: "vr-riders",
        history: "scd1",
        useSurrogateKey: false,
      },
      {
        id: "d3",
        name: "dim_locations",
        feedId: "vr-locations",
        history: "static",
        useSurrogateKey: false,
        dualFk: true,
      },
    ],
    measures: [
      {
        id: "m1",
        name: "is_completed",
        formula: "CASE WHEN oltp_trip_bookings.status = 'completed' THEN 1 ELSE 0 END",
        additivity: "additive",
        purpose: "flag",
      },
      {
        id: "m2",
        name: "completed_fare",
        formula:
          "CASE WHEN oltp_trip_bookings.status = 'completed' THEN oltp_trip_bookings.fare ELSE 0 END",
        additivity: "additive",
        purpose: "revenue",
      },
      {
        id: "m3",
        name: "rider_rating",
        formula:
          "CASE WHEN oltp_trip_feedback.author_role = 'rider' THEN oltp_trip_feedback.score ELSE NULL END",
        additivity: "non_additive",
        purpose: "rating",
      },
    ],
  },
};

export const SCENARIO_MODELING_LABS: Record<string, ScenarioModelingLabSpec> = {
  "ecommerce-platform": SHOPFLOW_LAB,
  "clickstream-analytics": CLICKSTREAM_LAB,
  "ride-hailing": VELORIDE_LAB,
};

export function createEmptyModelDraft(spec: ScenarioModelingLabSpec): ScenarioModelDraft {
  return {
    processPick: null,
    factName: spec.grainStep.defaultFactPlaceholder,
    grainCols: [],
    dedupeRetries: false,
    dimensions: [],
    measures: [
      {
        id: "m-init-1",
        name: spec.factsStep.requiredMeasures[0]?.id ?? "measure_1",
        formula: "",
        additivity: "additive",
        purpose: "auto",
      },
    ],
  };
}

export function previewCanvasTables(
  spec: ScenarioModelingLabSpec,
  draft: ScenarioModelDraft,
): Table[] {
  return buildCanvasTables(spec, draft);
}

const REPORT_COLUMNS: Record<string, string[]> = {
  "sf-products": ["category", "product_name"],
  "sf-customers": ["city", "name"],
  "sf-dates": ["year_month", "quarter"],
  "cw-pages": ["url", "category"],
  "cw-users": ["user_id"],
  "vr-drivers": ["name", "vehicle_type"],
  "vr-riders": ["name"],
  "vr-locations": ["city", "zone_name"],
};

function uniqueNames(names: string[]) {
  return (
    names.every((name) => VALID_IDENT.test(name.trim())) &&
    new Set(names.map((name) => name.trim().toLowerCase())).size === names.length
  );
}

export function evaluateScenarioModel(
  spec: ScenarioModelingLabSpec,
  draft: ScenarioModelDraft,
): FullModelCheckResult {
  const report = spec.factsStep.evaluateModel(draft);
  const { otherFact } = MODELING_DESIGNS[spec.scenarioId];
  const { dimensions, measures } = draft;
  const roles = spec.dimensionStep.feeds.filter((feed) =>
    spec.dimensionStep.requiredRoleKeys.includes(feed.roleKey),
  );
  const complete =
    dimensions.length === roles.length &&
    roles.every((feed) => dimensions.some((dim) => dim.feedId === feed.id));
  const tableNames = [draft.factName, ...dimensions.map((d) => d.name)];
  if (draft.factPlacement === "separate") tableNames.push(otherFact.name);
  const validTableNames = uniqueNames(tableNames);
  const missingColumns: string[] = [];
  const missingLookups: string[] = [];
  const missingKeys: string[] = [];
  const missingHistory: string[] = [];
  for (const feed of roles) {
    const dim = dimensions.find((d) => d.feedId === feed.id);
    if (!dim) {
      missingColumns.push(feed.defaultName);
      continue;
    }
    // Legacy drafts with no column list or lookup mode included all attributes
    // and inferred the join from history. New drafts start with [] and null.
    for (const column of REPORT_COLUMNS[dim.feedId] ?? []) {
      if (dim.selectedColumns && !dim.selectedColumns.includes(column))
        missingColumns.push(`${dim.name}.${column}`);
    }
    const needsHistory = feed.requiresHistory === "scd2";
    const versioned = needsHistory || dim.history === "scd2";
    if (versioned && !dim.useSurrogateKey) missingKeys.push(dim.name);
    if (needsHistory && dim.history !== "scd2") missingHistory.push(dim.name);
    const lookup =
      dim.lookup === undefined ? (dim.history === "scd2" ? "as-of" : "key") : dim.lookup;
    if (
      lookup !== (versioned ? "as-of" : "key") ||
      (feed.secondaryFkName && dim.dualFk === false)
    ) {
      missingLookups.push(dim.name);
    }
  }
  const mappingOk = complete && validTableNames && !missingColumns.length;
  const connected = complete && !missingLookups.length;
  // A measure with the name of an existing key would silently disappear in the DDL.
  const reserved = report.canvasTables[0].columns
    .filter((col) => col.pk || col.ref)
    .map((col) => col.name);
  if (
    draft.factPlacement === "separate" &&
    spec.scenarioId === "ecommerce-platform" &&
    !reserved.includes("order_id")
  ) {
    reserved.push("order_id");
  }
  if (
    spec.scenarioId === "ecommerce-platform" &&
    draft.includeProductSku &&
    !reserved.includes("product_sku")
  ) {
    reserved.push("product_sku");
  }
  const validMeasureNames = uniqueNames([...reserved, ...measures.map((m) => m.name)]);
  const named = (names: string[]) => names.map((name) => `\`${name}\``).join(", ");
  const designChecks: ModelCheckItem[] = [
    {
      id: "process",
      label: { vi: "Quy trình nghiệp vụ", en: "Business process" },
      ok: draft.processPick !== null && Boolean(spec.processStep.options[draft.processPick]?.valid),
      detail: {
        vi: "Chọn hoạt động mà fact đo lường.",
        en: "Choose the activity the fact measures.",
      },
    },
    {
      id: "fact-tables",
      label: { vi: "Bảng fact theo grain", en: "Fact tables by grain" },
      ok: draft.factPlacement === "separate" || draft.factPlacement === "exclude",
      detail: otherFact.risk,
    },
    {
      id: "mapping",
      label: { vi: "Ánh xạ thuộc tính", en: "Attribute mapping" },
      ok: mappingOk,
      detail: !validTableNames
        ? {
            vi: "Mỗi bảng cần một tên riêng, bắt đầu bằng chữ hoặc dấu gạch dưới, chỉ chứa chữ, số và dấu gạch dưới.",
            en: "Use distinct table names. Begin with a letter or underscore and use letters, numbers and underscores only.",
          }
        : missingColumns.length
          ? {
              vi: `Bổ sung các bảng hoặc cột cần cho báo cáo ${named(missingColumns)}.`,
              en: `Map the missing reporting tables or columns ${named(missingColumns)}.`,
            }
          : {
              vi: "Mỗi vai trò trong báo cáo cần một dimension riêng với đủ thuộc tính để lọc và nhóm.",
              en: "Give each reporting role one dimension with the attributes needed to filter and group.",
            },
    },
    {
      id: "lookups",
      label: { vi: "Tra đúng một dimension", en: "Resolve exactly one dimension row" },
      ok: connected,
      detail: {
        vi: `${missingLookups.length ? `Kiểm tra ${named(missingLookups)}. ` : ""}Tra theo khóa và thời điểm cho SCD2, theo khóa cho các bảng khác.`,
        en: `${missingLookups.length ? `Check ${named(missingLookups)}. ` : ""}Use an as-of lookup for SCD2 and a key lookup for other dimensions.`,
      },
    },
    {
      id: "missing",
      label: { vi: "Khóa thiếu", en: "Missing keys" },
      ok: draft.missingPolicy === "unknown" && connected,
      detail: {
        vi: "Nối các khóa ngoại và dùng dòng Unknown khi tra không thấy để giữ đủ số liệu.",
        en: "Connect the fact keys and route unmatched lookups to Unknown to keep every fact in the totals.",
      },
    },
  ];
  const checks = [...designChecks, ...report.checks];
  const reject = (id: ModelCheckItem["id"], vi: string, en: string) => {
    const check = checks.find((item) => item.id === id);
    if (check) {
      check.ok = false;
      check.detail = { vi, en };
    }
  };
  if (!VALID_IDENT.test(draft.factName.trim())) {
    reject("grain", "Nhập tên bảng fact hợp lệ.", "Enter a valid fact table name.");
  }
  if (!validMeasureNames) {
    reject(
      "formulas",
      "Mỗi số đo cần tên cột hợp lệ, khác tên khóa và các số đo còn lại.",
      "Give each measure a valid name distinct from all keys and other measures.",
    );
  }
  if (!complete) {
    for (const id of ["keys", "joins", "history"] as const) {
      reject(
        id,
        "Tạo đủ dimension trước khi kiểm tra bước này.",
        "Create one dimension for each required role before checking this step.",
      );
    }
  } else {
    if (missingKeys.length) {
      reject(
        "keys",
        `Cấp surrogate key cho từng phiên bản của ${named(missingKeys)}.`,
        `Assign a surrogate key per version in ${named(missingKeys)}.`,
      );
    }
    if (!connected) {
      reject(
        "joins",
        "Nối đủ các vai trò theo quan hệ N:1. Điểm đón và điểm trả cần hai khóa riêng.",
        "Connect each role with a many-to-one join. Pickup and drop-off need separate keys.",
      );
    }
    if (missingHistory.length) {
      reject(
        "history",
        `Dùng SCD2 để giữ lịch sử thay đổi của ${named(missingHistory)}.`,
        `Use SCD2 to retain the history of ${named(missingHistory)}.`,
      );
    }
  }
  const passed = report.passed && checks.every((check) => check.ok);
  if (!passed)
    reject(
      "answers",
      "Sửa các bước chưa đạt để xem kết quả báo cáo.",
      "Resolve the failed checks to see the report results.",
    );
  return {
    ...report,
    passed,
    checks,
    answerPreviews: passed ? report.answerPreviews : [],
    summary: passed
      ? report.summary
      : {
          vi: "Mô hình còn quyết định cần sửa. Xem các kiểm tra bên dưới.",
          en: "Review the failed checks below before moving on.",
        },
  };
}

/** Follow the nine decisions in ScenarioModelingStage, using the same checks as submission. */
export function modelStepStatus(
  spec: ScenarioModelingLabSpec,
  draft: ScenarioModelDraft,
): boolean[] {
  const { checks } = evaluateScenarioModel(spec, draft);
  const passed = (id: ModelCheckItem["id"]) => checks.some((check) => check.id === id && check.ok);
  return [
    passed("process"),
    passed("grain"),
    passed("formulas"),
    passed("fact-tables"),
    passed("mapping"),
    passed("keys"),
    passed("joins") && passed("lookups"),
    passed("history"),
    passed("missing"),
  ];
}

/** The same joined, grain-safe rows used by the scenario checks. */
export function measureRows(scenarioId: string): RowData[] {
  switch (scenarioId) {
    case "ecommerce-platform":
      return SHOPFLOW_T1;
    case "ride-hailing":
      return VELORIDE_T1;
    case "clickstream-analytics":
      return CLICK_DEDUPED_T1;
    default:
      return [];
  }
}

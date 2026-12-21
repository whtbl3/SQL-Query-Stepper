import {
  type Completion,
  type CompletionContext,
  type CompletionResult,
  insertBracket,
  pickedCompletion,
} from "@codemirror/autocomplete";
import { globalCompletion, localCompletionSource } from "@codemirror/lang-python";
import { type EditorState, type Extension, StateField } from "@codemirror/state";
import { type EditorView, type Tooltip, showTooltip } from "@codemirror/view";

/** Code suggestions for a pandas or PySpark answer (2026-11-26): the problem's tables and
 *  columns, then the methods and functions an interview answer reaches for, by what comes
 *  before the cursor: `orders.` (columns and DataFrame methods), `orders["` or `F.col("`
 *  (column names), `F.` (pyspark.sql.functions), `pd.`, `.str.`, `.dt.`, `Window.`. Python's
 *  own suggestions (local names, keywords) still come from the language. */

export interface TableInfo {
  name: string;
  columns: { name: string; type: string }[];
}

type Entry = [label: string, detail: string];

const PANDAS_FRAME: Entry[] = [
  ["groupby", "(by, as_index=True, dropna=True) → DataFrameGroupBy"],
  ["agg", "(**named) aggregate: total=('amount', 'sum')"],
  [
    "merge",
    "(right, how='inner', on=None, left_on=None, right_on=None, suffixes=('_x', '_y')) join two frames",
  ],
  ["join", "(other, on=None, how='left', lsuffix='', rsuffix='') join on the index"],
  ["sort_values", "(by, ascending=True, na_position='last')"],
  ["sort_index", "()"],
  ["reset_index", "(drop=False) the index back to a column"],
  ["set_index", "(keys)"],
  ["rename", "(columns={'old': 'new'})"],
  ["assign", "(name=lambda df: ...) new columns"],
  ["query", "('amount > 100 and status == \"paid\"')"],
  ["loc", "[rows, columns] by label or mask"],
  ["iloc", "[rows, columns] by position"],
  ["filter", "(items=, like=, regex=) columns by name"],
  ["drop", "(columns=[...])"],
  ["drop_duplicates", "(subset=, keep='first')"],
  ["dropna", "(subset=)"],
  ["fillna", "(value)"],
  ["isna", "()"],
  ["notna", "()"],
  ["head", "(n=5)"],
  ["tail", "(n=5)"],
  ["nlargest", "(n, columns)"],
  ["nsmallest", "(n, columns)"],
  ["rank", "(method='average', ascending=True)"],
  ["cumsum", "()"],
  ["shift", "(periods=1)"],
  ["diff", "(periods=1)"],
  ["pct_change", "()"],
  ["rolling", "(window) moving windows"],
  ["expanding", "()"],
  ["apply", "(func, axis=0)"],
  ["pivot", "(index=, columns=, values=)"],
  ["pivot_table", "(index=, columns=, values=, aggfunc='sum', fill_value=0)"],
  ["melt", "(id_vars=, value_vars=)"],
  ["explode", "(column)"],
  ["value_counts", "()"],
  ["nunique", "()"],
  ["count", "()"],
  ["sum", "()"],
  ["mean", "()"],
  ["median", "()"],
  ["min", "()"],
  ["max", "()"],
  ["std", "()"],
  ["size", "number of rows (groupby: rows per group)"],
  ["transform", "(func) per group, same shape"],
  ["cumcount", "() row number within each group"],
  ["first", "()"],
  ["last", "()"],
  ["idxmax", "()"],
  ["idxmin", "()"],
  ["astype", "(dtype)"],
  ["where", "(cond, other)"],
  ["mask", "(cond, other)"],
  ["round", "(decimals)"],
  ["abs", "()"],
  ["clip", "(lower, upper)"],
  ["copy", "()"],
  ["to_frame", "(name) Series → DataFrame"],
  ["columns", "the column labels"],
  ["shape", "(rows, columns)"],
  ["empty", "True when there are no rows"],
];
const PANDAS_SERIES: Entry[] = [
  ["isin", "(values)"],
  ["between", "(left, right, inclusive='both')"],
  ["map", "(dict or func)"],
  ["unique", "()"],
  ["str", "string methods: .str.contains(...)"],
  ["dt", "date parts: .dt.year, .dt.to_period('M')"],
];
const PANDAS_STR: Entry[] = [
  ["contains", "(pat, case=True, regex=True)"],
  ["startswith", "(pat)"],
  ["endswith", "(pat)"],
  ["lower", "()"],
  ["upper", "()"],
  ["strip", "()"],
  ["replace", "(pat, repl)"],
  ["split", "(pat, expand=False)"],
  ["len", "()"],
  ["slice", "(start, stop)"],
  ["extract", "(pat) regex groups"],
  ["match", "(pat)"],
  ["cat", "(sep='')"],
  ["zfill", "(width)"],
];
const PANDAS_DT: Entry[] = [
  ["year", "year"],
  ["month", "month 1–12"],
  ["day", "day of month"],
  ["quarter", "quarter 1–4"],
  ["dayofweek", "Monday = 0"],
  ["hour", "hour"],
  ["date", "the date part"],
  ["day_name", "() Monday, Tuesday…"],
  ["month_name", "()"],
  ["to_period", "('M') month as a period"],
  ["strftime", "('%Y-%m') as text"],
  ["floor", "('D')"],
  ["normalize", "() midnight of each day"],
  ["days", "a timedelta's days"],
  ["total_seconds", "() a timedelta in seconds"],
  ["isocalendar", "() ISO year, week, day"],
];
const PANDAS_TOP: Entry[] = [
  ["merge", "(left, right, how='inner', on=None, left_on=None, right_on=None)"],
  ["concat", "([frames], ignore_index=True)"],
  ["to_datetime", "(values)"],
  ["to_numeric", "(values)"],
  ["DataFrame", "(data, columns=)"],
  ["Series", "(data)"],
  ["NamedAgg", "(column, aggfunc)"],
  ["Grouper", "(key=, freq='M')"],
  ["Timestamp", "('2024-01-01')"],
  ["Timedelta", "(days=7)"],
  ["DateOffset", "(months=1)"],
  ["date_range", "(start, end, freq='D')"],
  ["period_range", "(start, end, freq='M')"],
  ["cut", "(values, bins, labels=)"],
  ["qcut", "(values, q)"],
  ["crosstab", "(index, columns)"],
  ["isna", "(value)"],
  ["notna", "(value)"],
  ["NA", "missing value"],
  ["NaT", "missing date"],
];
const SPARK_FRAME: Entry[] = [
  ["select", "(*cols)"],
  ["selectExpr", "(*expr) SQL expressions"],
  ["filter", "(condition)"],
  ["where", "(condition)"],
  ["withColumn", "(name, col)"],
  ["withColumns", "({name: col})"],
  ["withColumnRenamed", "(old, new)"],
  ["drop", "(*cols)"],
  ["distinct", "()"],
  ["dropDuplicates", "(subset=None)"],
  ["groupBy", "(*cols) → GroupedData"],
  ["agg", "(*exprs)"],
  ["join", "(other, on=None, how='inner')"],
  ["crossJoin", "(other)"],
  ["union", "(other)"],
  ["unionByName", "(other)"],
  ["exceptAll", "(other)"],
  ["subtract", "(other)"],
  ["intersect", "(other)"],
  ["orderBy", "(*cols)"],
  ["sort", "(*cols)"],
  ["limit", "(n)"],
  ["alias", "(name)"],
  ["fillna", "(value, subset=None)"],
  ["dropna", "(subset=None)"],
  ["count", "()"],
  ["collect", "()"],
  ["show", "(n=20)"],
  ["toPandas", "()"],
  ["createOrReplaceTempView", "(name) for spark.sql"],
  ["columns", "the column names"],
  ["printSchema", "()"],
  ["pivot", "(column, values=None) after groupBy"],
  ["sum", "(*cols) after groupBy"],
  ["avg", "(*cols) after groupBy"],
  ["min", "(*cols) after groupBy"],
  ["max", "(*cols) after groupBy"],
];
const SPARK_COLUMN: Entry[] = [
  ["alias", "(name)"],
  ["cast", "('int' | 'double' | 'date' | 'string')"],
  ["isNull", "()"],
  ["isNotNull", "()"],
  ["isin", "(*values)"],
  ["between", "(low, high)"],
  ["like", "('%text%')"],
  ["rlike", "(regex)"],
  ["contains", "(text)"],
  ["startswith", "(text)"],
  ["endswith", "(text)"],
  ["substr", "(start, length)"],
  ["desc", "()"],
  ["asc", "()"],
  ["desc_nulls_last", "()"],
  ["asc_nulls_first", "()"],
  ["over", "(window)"],
  ["otherwise", "(value) after F.when"],
  ["when", "(condition, value)"],
  ["eqNullSafe", "(other)"],
];
const SPARK_F: Entry[] = [
  ["col", "('name')"],
  ["lit", "(value)"],
  ["when", "(condition, value).otherwise(other)"],
  ["coalesce", "(*cols)"],
  ["expr", "('SQL expression')"],
  ["count", "(col)"],
  ["countDistinct", "(*cols)"],
  ["count_distinct", "(*cols)"],
  ["approx_count_distinct", "(col)"],
  ["sum", "(col)"],
  ["sum_distinct", "(col)"],
  ["avg", "(col)"],
  ["mean", "(col)"],
  ["min", "(col)"],
  ["max", "(col)"],
  ["first", "(col, ignorenulls=False)"],
  ["last", "(col, ignorenulls=False)"],
  ["median", "(col)"],
  ["percentile_approx", "(col, 0.5)"],
  ["stddev", "(col)"],
  ["collect_list", "(col)"],
  ["collect_set", "(col)"],
  ["row_number", "() .over(window)"],
  ["rank", "() .over(window)"],
  ["dense_rank", "() .over(window)"],
  ["percent_rank", "() .over(window)"],
  ["ntile", "(n) .over(window)"],
  ["cume_dist", "() .over(window)"],
  ["lag", "(col, offset=1) .over(window)"],
  ["lead", "(col, offset=1) .over(window)"],
  ["round", "(col, scale=0)"],
  ["abs", "(col)"],
  ["floor", "(col)"],
  ["ceil", "(col)"],
  ["sqrt", "(col)"],
  ["pow", "(col, p)"],
  ["greatest", "(*cols)"],
  ["least", "(*cols)"],
  ["concat", "(*cols)"],
  ["concat_ws", "(sep, *cols)"],
  ["upper", "(col)"],
  ["lower", "(col)"],
  ["trim", "(col)"],
  ["length", "(col)"],
  ["substring", "(col, pos, len)"],
  ["regexp_replace", "(col, pattern, replacement)"],
  ["regexp_extract", "(col, pattern, group)"],
  ["split", "(col, pattern)"],
  ["lpad", "(col, len, pad)"],
  ["format_number", "(col, d)"],
  ["format_string", "(format, *cols)"],
  ["to_date", "(col, format=None)"],
  ["to_timestamp", "(col, format=None)"],
  ["date_format", "(col, 'yyyy-MM')"],
  ["date_trunc", "('month', col)"],
  ["trunc", "(col, 'month')"],
  ["year", "(col)"],
  ["month", "(col)"],
  ["dayofmonth", "(col)"],
  ["dayofweek", "(col) Sunday = 1"],
  ["weekofyear", "(col)"],
  ["quarter", "(col)"],
  ["hour", "(col)"],
  ["datediff", "(end, start) days"],
  ["months_between", "(end, start)"],
  ["date_add", "(col, days)"],
  ["date_sub", "(col, days)"],
  ["add_months", "(col, months)"],
  ["current_date", "()"],
  ["explode", "(col)"],
  ["array", "(*cols)"],
  ["struct", "(*cols)"],
  ["isnull", "(col)"],
  ["asc", "(col)"],
  ["desc", "(col)"],
];
const SPARK_WINDOW: Entry[] = [
  ["partitionBy", "(*cols)"],
  ["orderBy", "(*cols)"],
  ["rowsBetween", "(start, end)"],
  ["rangeBetween", "(start, end)"],
  ["unboundedPreceding", "frame start"],
  ["unboundedFollowing", "frame end"],
  ["currentRow", "frame bound"],
];
/** After groupBy(...) / groupby(...): what a grouped frame offers. */
const GROUPED: Entry[] = [
  ["agg", "(...) one row per group"],
  ["count", "()"],
  ["sum", "()"],
  ["mean", "()"],
  ["avg", "() PySpark"],
  ["min", "()"],
  ["max", "()"],
  ["size", "() pandas: rows per group"],
  ["transform", "(func) pandas: same shape"],
  ["pivot", "(column) PySpark"],
  ["apply", "(func) pandas"],
];
const NUMPY: Entry[] = [
  ["where", "(cond, a, b)"],
  ["select", "(conditions, choices, default)"],
  ["nan", "missing number"],
  ["round", "(values, decimals)"],
  ["floor", "(values)"],
  ["ceil", "(values)"],
];
/** Attributes, not calls: offered without an opening bracket. */
const PROPERTIES = new Set([
  "loc",
  "iloc",
  "columns",
  "shape",
  "empty",
  "str",
  "dt",
  "year",
  "month",
  "day",
  "quarter",
  "dayofweek",
  "hour",
  "date",
  "days",
  "NA",
  "NaT",
  "nan",
  "unboundedPreceding",
  "unboundedFollowing",
  "currentRow",
]);

/** A call is put in whole, `name()`, with the cursor between the brackets; the closing
 *  bracket is the editor's own (closeBrackets), so typing ")" steps over it as it would after
 *  typing "(". When a bracket already follows (renaming a call), only the name is written. */
export function applyCall(view: EditorView, completion: Completion, from: number, to: number) {
  const name = completion.label;
  view.dispatch({
    changes: { from, to, insert: name },
    selection: { anchor: from + name.length },
    annotations: pickedCompletion.of(completion),
  });
  if (view.state.sliceDoc(view.state.selection.main.head).startsWith("(")) return;
  const bracket = insertBracket(view.state, "(");
  if (bracket) view.dispatch(bracket);
  else
    view.dispatch({
      changes: { from: from + name.length, insert: "()" },
      selection: { anchor: from + name.length + 1 },
    });
}

/** What an answer reaches for most: offered first when several names fit what is typed. */
const COMMON = new Set([
  "col",
  "lit",
  "when",
  "otherwise",
  "sum",
  "count",
  "avg",
  "max",
  "min",
  "round",
  "row_number",
  "rank",
  "dense_rank",
  "lag",
  "lead",
  "countDistinct",
  "date_trunc",
  "to_date",
  "year",
  "month",
  "datediff",

  "groupby",
  "agg",
  "merge",
  "sort_values",
  "reset_index",
  "rename",
  "assign",
  "loc",
  "head",
  "query",
  "drop_duplicates",
  "fillna",
  "isin",
  "value_counts",
  "nunique",
  "shift",
  "cumsum",
  "pivot_table",
  "to_datetime",
  "select",
  "filter",
  "withColumn",
  "groupBy",
  "join",
  "orderBy",
  "alias",
  "over",
  "partitionBy",
  "desc",
  "asc",
  "limit",
  "distinct",
]);

function options(entries: Entry[], type: string, boost = 0): Completion[] {
  return entries.map(([label, detail]) => {
    const property = PROPERTIES.has(label);
    return {
      label,
      detail,
      // The side panel says it in full, as a parameter hint does.
      info: property ? detail : `${label}${detail.startsWith("(") ? "" : " "}${detail}`,
      type: property ? "property" : type,
      apply: property || label === "loc" || label === "iloc" ? label : applyCall,
      boost: boost + (COMMON.has(label) ? 1 : 0),
    };
  });
}

function dedupe(found: Completion[]): Completion[] {
  const seen = new Set<string>();
  return found.filter((item) => !seen.has(item.label) && seen.add(item.label));
}

/** Python's keywords: the language's own suggestions leave them out. */
const KEYWORDS: Completion[] = [
  "return",
  "def",
  "if",
  "elif",
  "else",
  "for",
  "while",
  "in",
  "not",
  "and",
  "or",
  "is",
  "None",
  "True",
  "False",
  "lambda",
  "import",
  "from",
  "as",
  "with",
  "try",
  "except",
  "finally",
  "raise",
  "break",
  "continue",
  "pass",
  "yield",
  "global",
  "nonlocal",
  "assert",
  "class",
  "del",
].map((label) => ({ label, type: "keyword" }));
/** Builtin exceptions and warnings rarely belong in an answer: listed last. */
const RARE = /(Error|Exception|Warning|Exit|Interrupt|Iteration)$/;

/** One list, as an IDE's IntelliSense shows (LeetCode and HackerRank use Monaco, VS Code's
 *  editor): this problem's names first, then Python's own (the answer's variables, keywords,
 *  builtins), each name once. After a dot or inside quotes only this problem's suggestions
 *  apply. The solution's own function and the word being typed are never offered. */
export function dfSuggestions(engine: string, tables: TableInfo[], entry?: string) {
  const ours = dfCompletions(engine, tables);
  const argumentsOf = argumentCompletions(engine);
  return async (context: CompletionContext): Promise<CompletionResult | null> => {
    const argument = argumentsOf(context);
    // A quoted argument with known values (how='…'): those only.
    if (argument && context.state.sliceDoc(argument.from - 1, argument.from).match(/["']/))
      return argument;
    const found = ours(context);
    // Keyword arguments (how=, on=) join the names offered at the start of an argument.
    const mine =
      argument && found
        ? { ...found, options: [...argument.options, ...found.options] }
        : (found ?? argument);
    const typed = context.matchBefore(/\w*$/);
    const word = typed?.text ?? "";
    const skip = (label: string) =>
      label === entry ||
      (word !== "" && label === word) ||
      // Dunder names (__package__…) only when an underscore is typed, as an IDE does.
      (label.startsWith("__") && !word.startsWith("_"));
    const before = mine ? context.state.sliceDoc(Math.max(0, mine.from - 1), mine.from) : "";
    if (mine && (before === "." || before === '"' || before === "'")) {
      return { ...mine, options: mine.options.filter((item) => !skip(item.label)) };
    }
    if (!typed || (word === "" && !context.explicit)) return mine;
    const theirs = await Promise.all([localCompletionSource(context), globalCompletion(context)]);
    const seen = new Set<string>();
    const options: Completion[] = [];
    const add = (items: readonly Completion[], boost: number) => {
      for (const item of items) {
        if (seen.has(item.label) || skip(item.label)) continue;
        seen.add(item.label);
        options.push({ ...item, boost: (item.boost ?? 0) + boost });
      }
    };
    if (mine) add(mine.options, 3);
    const [locals, builtins] = theirs;
    // The answer's own names, then keywords, then builtins; exceptions last.
    if (locals && locals.from === typed.from) add(locals.options, 2);
    add(
      KEYWORDS.filter((item) => item.label.startsWith(word)),
      1,
    );
    if (builtins && builtins.from === typed.from) {
      add(
        builtins.options.filter((item) => !RARE.test(item.label)),
        0,
      );
      // Exceptions and warnings only when a capital is typed (Value… → ValueError).
      if (/^[A-Z]/.test(word))
        add(
          builtins.options.filter((item) => RARE.test(item.label)),
          -2,
        );
    }
    return options.length ? { from: typed.from, options } : null;
  };
}

/** Where the bracket closing at `end` opens, strings skipped; -1 when it does not. */
function matching(text: string, end: number): number {
  let depth = 0;
  let quote = "";
  for (let i = end; i >= 0; i--) {
    const c = text[i];
    if (quote) {
      if (c === quote) quote = "";
      continue;
    }
    if (c === "'" || c === '"') quote = c;
    else if (c === ")" || c === "]" || c === "}") depth++;
    else if ((c === "(" || c === "[" || c === "{") && --depth === 0) return i;
  }
  return -1;
}
/** An assignment's value: to the end of its line, or of its brackets when they span lines;
 *  comments and line breaks folded to spaces. */
function rightSide(text: string, from: number): string {
  let depth = 0;
  let quote = "";
  let end = text.length;
  for (let i = from; i < text.length; i++) {
    const c = text[i];
    if (quote) {
      if (c === quote) quote = "";
      continue;
    }
    if (c === "'" || c === '"') quote = c;
    else if (c === "#") {
      const stop = text.indexOf("\n", i);
      if (stop < 0) break;
      i = stop - 1;
    } else if ("([{".includes(c)) depth++;
    else if (")]}".includes(c)) depth--;
    else if (c === "\n" && depth <= 0 && text[i - 1] !== "\\") {
      end = i;
      break;
    }
  }
  return text
    .slice(from, end)
    .replace(/#[^\n]*/g, "")
    .replace(/\\\s*\n/g, " ")
    .replace(/\s+/g, " ")
    .trim();
}
/** Of a DataFrame's methods, those a pandas Series has too and an answer uses on one. */
const SERIES_METHODS = new Set([
  "value_counts",
  "nunique",
  "count",
  "sum",
  "mean",
  "median",
  "min",
  "max",
  "std",
  "round",
  "abs",
  "astype",
  "fillna",
  "isna",
  "notna",
  "shift",
  "diff",
  "cumsum",
  "rank",
  "apply",
  "where",
  "mask",
  "clip",
  "head",
  "tail",
  "nlargest",
  "nsmallest",
  "idxmax",
  "idxmin",
  "sort_values",
  "drop_duplicates",
  "reset_index",
  "to_frame",
  "pct_change",
  "rolling",
]);
/** What `df.groupby(...)["col"]` answers: per-group reductions and same-shape results. */
const GROUPED_SERIES = new Set([
  "sum",
  "mean",
  "count",
  "nunique",
  "min",
  "max",
  "median",
  "first",
  "last",
  "transform",
  "cumsum",
  "cumcount",
  "rank",
  "shift",
  "diff",
  "value_counts",
  "apply",
  "std",
  "size",
]);

export function dfCompletions(engine: string, tables: TableInfo[]) {
  const spark = engine === "pyspark";
  const tableNames = new Set(tables.map((table) => table.name));
  const columnsOf = (table?: string): Completion[] =>
    dedupe(
      tables
        .filter((item) => !table || item.name === table)
        .flatMap((item) =>
          item.columns.map((column) => ({
            label: column.name,
            detail: `${column.type} · ${item.name}`,
            type: "property",
            boost: 2,
          })),
        ),
    );
  const frame = spark ? options(SPARK_FRAME, "method") : options(PANDAS_FRAME, "method");
  const value = spark
    ? [...options(SPARK_COLUMN, "method"), ...frame]
    : [...frame, ...options(PANDAS_SERIES, "method")];

  const groupedEntries = GROUPED.filter(([, detail]) =>
    spark ? !detail.includes("pandas") : !detail.includes("PySpark"),
  );
  // What a pandas Series answers most: its own methods, then the reductions.
  const seriesEntries = PANDAS_FRAME.filter(([label]) => SERIES_METHODS.has(label));
  const groupedSeriesEntries = [
    ...groupedEntries,
    ...PANDAS_FRAME.filter(([label]) => GROUPED_SERIES.has(label)),
  ];

  /** What an expression is: "frame", "grouped", "grouped-series", "column" (PySpark),
   *  "series" (pandas), "window", "number" or "unknown". */
  const kindOf = (expression: string, prior: string, depth: number): string => {
    const head = expression.trim();
    if (depth > 4 || !head) return "unknown";
    if (/(^|[^\w])\d+$/.test(head)) return "number";
    const last = head[head.length - 1];
    if (last === ")" || last === "]") {
      const open = matching(head, head.length - 1);
      if (open < 0) return "unknown";
      const inner = head.slice(open + 1, -1);
      const callee = head.slice(0, open).trimEnd();
      if (last === "]") {
        const base = kindOf(callee, prior, depth + 1);
        if (spark) return "column";
        if (/\.i?loc$/.test(callee)) return "frame";
        const single = /^\s*(['"])[^'"]*\1\s*$/.test(inner);
        if (base === "grouped") return single ? "grouped-series" : "grouped";
        return single ? "series" : "frame";
      }
      const name = /([A-Za-z_]\w*)$/.exec(callee)?.[1];
      if (!name) return kindOf(inner, prior, depth + 1); // ( … ) around an expression
      const ownerText = callee.slice(0, -name.length).trimEnd();
      if (!ownerText.endsWith(".")) return "unknown"; // a function of the answer's own
      const ownerHead = ownerText.slice(0, -1).trimEnd();
      if (/^group[bB]y$/.test(name)) return "grouped";
      if (spark && /(^|[^\w.])F$/.test(ownerHead)) return "column";
      if (spark && /Window$/.test(ownerHead.split(".")[0] ?? "")) return "window";
      if (!spark && /(^|[^\w.])pd$/.test(ownerHead))
        return ["merge", "concat", "DataFrame", "crosstab", "pivot_table"].includes(name)
          ? "frame"
          : "series";
      const base = kindOf(ownerHead, prior, depth + 1);
      if (base === "window") return "window";
      if (base === "column") return "column";
      if (base === "grouped" || base === "grouped-series") {
        if (spark) return name === "pivot" ? "grouped" : "frame";
        if (["transform", "cumcount", "cumsum", "rank", "shift", "diff", "size"].includes(name))
          return "series";
        return base === "grouped-series" && name !== "agg" ? "series" : "frame";
      }
      if (base === "series") return ["reset_index", "to_frame"].includes(name) ? "frame" : "series";
      if (base === "frame") {
        if (spark) return SPARK_FRAME.some(([label]) => label === name) ? "frame" : "unknown";
        return ["sum", "mean", "count", "nunique", "max", "min", "median", "std"].includes(name)
          ? "series"
          : "frame";
      }
      return "unknown";
    }
    // The text is everything before the dot: only its last word counts.
    const word = /(\.?)\s?([A-Za-z_]\w*)$/.exec(head);
    if (!word) return "unknown";
    const name = word[2];
    if (word[1]) {
      // An attribute: a column of a frame (users.city), else unknown.
      const base = kindOf(head.slice(0, word.index), prior, depth + 1);
      return base === "frame" ? (spark ? "column" : "series") : "unknown";
    }
    if (tableNames.has(name)) return "frame";
    // A variable: the last `name = …` before the cursor, its value read the same way.
    const assigned = [
      ...prior.matchAll(new RegExp(`(^|\\n)[ \\t]*${name}[ \\t]*=(?!=)`, "g")),
    ].pop();
    if (!assigned || assigned.index === undefined) return "unknown";
    const value = rightSide(prior, assigned.index + assigned[0].length);
    return kindOf(value, prior.slice(0, assigned.index), depth + 1);
  };

  return (context: CompletionContext): CompletionResult | null => {
    // Inside quotes: a column name, whatever the call (df["…"], F.col("…"), groupby("…")).
    const quoted = context.matchBefore(/["'][\w ]*$/);
    if (quoted) {
      const from = quoted.from + 1;
      return { from, options: columnsOf(), validFor: /^[\w ]*$/ };
    }
    // After a dot, the owner may be lines away: a chain broken with `\` or inside brackets
    // (orders \ ⏎ .filter(...) ⏎ .groupBy("a") ⏎ .), so read back past line breaks.
    const typed = context.matchBefore(/\w*$/);
    const at = typed ? typed.from : context.pos;
    const before = context.state
      .sliceDoc(Math.max(0, at - 2000), at)
      .replace(/\\\s*\n/g, " ")
      .replace(/#[^\n]*/g, "")
      .replace(/\s+/g, " ");
    if (/\.\s?$/.test(before)) {
      const head = before.replace(/\s?\.\s?$/, "");
      const owner = /([A-Za-z_]\w*)$/.exec(head)?.[1];
      // What the dot is on, read from the code: a table, a variable assigned earlier (its
      // value read the same way), a call's result or an index (2026-11-27: `result = users
      // .join(...)` then `result.` offered column methods).
      const prior = context.state.sliceDoc(0, at);
      const kind = kindOf(head, prior, 0);
      let found: Completion[];
      if (kind === "number") found = [];
      else if (owner === "F" && spark) found = options(SPARK_F, "function");
      else if (owner === "Window" && spark) found = options(SPARK_WINDOW, "method");
      else if (owner === "pd" && !spark) found = options(PANDAS_TOP, "function");
      else if (owner === "np" && !spark) found = options(NUMPY, "function");
      else if (owner === "str" && !spark) found = options(PANDAS_STR, "method");
      else if (owner === "dt" && !spark) found = options(PANDAS_DT, "method");
      else if (owner && tableNames.has(owner)) found = [...columnsOf(owner), ...frame];
      else if (kind === "frame")
        found = spark ? [...frame, ...columnsOf()] : [...frame, ...columnsOf()];
      else if (kind === "grouped") found = [...options(groupedEntries, "method", 3), ...value];
      else if (kind === "grouped-series")
        found = [...options(groupedSeriesEntries, "method", 3), ...value];
      else if (kind === "column") found = options(SPARK_COLUMN, "method", 2);
      else if (kind === "series")
        found = [
          ...options(PANDAS_SERIES, "method", 2),
          ...options(seriesEntries, "method", 1),
          ...frame,
        ];
      else if (kind === "window") found = options(SPARK_WINDOW, "method");
      else found = value; // something the code does not say
      return { from: at, options: dedupe(found), validFor: /^\w*$/ };
    }
    // A bare word: the tables and the helpers. Column names come inside quotes (df["…"],
    // F.col("…"), df.query("…")): a bare column name is not a Python name.
    const word = context.matchBefore(/[A-Za-z_]\w*$/);
    if (!word && !context.explicit) return null;
    const names: Completion[] = tables.map((table) => ({
      label: table.name,
      detail: `${spark ? "DataFrame" : "pd.DataFrame"} · ${table.columns.length} columns`,
      type: "variable",
      boost: 3,
    }));
    const helpers: Completion[] = spark
      ? [
          { label: "F", detail: "pyspark.sql.functions", type: "namespace" },
          { label: "Window", detail: "pyspark.sql.Window", type: "class" },
          { label: "spark", detail: "SparkSession", type: "variable" },
        ]
      : [
          { label: "pd", detail: "pandas", type: "namespace" },
          { label: "np", detail: "numpy", type: "namespace" },
        ];
    return { from: word ? word.from : context.pos, options: [...names, ...helpers] };
  };
}

// --- Parameters (2026-11-27), as an IDE gives them: a signature popup while typing the
// arguments, the active one in bold; the keyword arguments (how=, on=) as suggestions;
// and inside quotes the values an argument takes (how='left') before column names.

/** The call the cursor is in: its name, what it is called on, which argument is being
 *  written and that argument's text so far. Strings and nested brackets are skipped. */
export interface CallAt {
  name: string;
  owner: string;
  index: number;
  arg: string;
}
export function callAt(state: EditorState, pos: number): CallAt | null {
  const start = Math.max(0, pos - 3000);
  const text = state.sliceDoc(start, pos);
  const stack: { char: string; at: number; commas: number; argFrom: number }[] = [];
  let quote = "";
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (quote) {
      if (c === "\\") i++;
      else if (c === quote) quote = "";
      continue;
    }
    if (c === "#") {
      const end = text.indexOf("\n", i);
      if (end < 0) break;
      i = end;
    } else if (c === '"' || c === "'") quote = c;
    else if (c === "(" || c === "[" || c === "{")
      stack.push({ char: c, at: i, commas: 0, argFrom: i + 1 });
    else if (c === ")" || c === "]" || c === "}") stack.pop();
    else if (c === "," && stack.length) {
      const top = stack[stack.length - 1];
      top.commas++;
      top.argFrom = i + 1;
    }
  }
  const top = stack[stack.length - 1];
  if (!top || top.char !== "(") return null;
  const head = text.slice(0, top.at);
  const found = /(?:([A-Za-z_]\w*)\s*\.\s*)?([A-Za-z_]\w*)\s*$/.exec(head);
  if (!found) return null;
  return { name: found[2], owner: found[1] ?? "", index: top.commas, arg: text.slice(top.argFrom) };
}

/** `(right, how='inner', on=None)` → ["right", "how='inner'", "on=None"]. */
function params(detail: string): string[] {
  if (!detail.startsWith("(")) return [];
  let depth = 0;
  let end = -1;
  for (let i = 0; i < detail.length; i++) {
    if ("([{".includes(detail[i])) depth++;
    else if (")]}".includes(detail[i]) && --depth === 0) {
      end = i;
      break;
    }
  }
  const inner = detail.slice(1, end < 0 ? detail.length : end);
  const found: string[] = [];
  let part = "";
  depth = 0;
  for (const c of inner) {
    if ("([{".includes(c)) depth++;
    if (")]}".includes(c)) depth--;
    if (c === "," && depth === 0) {
      found.push(part.trim());
      part = "";
    } else part += c;
  }
  if (part.trim()) found.push(part.trim());
  return found.filter((item) => item && item !== "...");
}
const paramName = (param: string) => param.replace(/^\*+/, "").split("=")[0].trim();

interface Signature {
  label: string;
  params: string[];
  note: string;
}
function signatureOf(engine: string, call: CallAt): Signature | null {
  const spark = engine === "pyspark";
  const lists: Entry[][] =
    call.owner === "F" && spark
      ? [SPARK_F]
      : call.owner === "Window" && spark
        ? [SPARK_WINDOW]
        : call.owner === "pd" && !spark
          ? [PANDAS_TOP]
          : call.owner === "np" && !spark
            ? [NUMPY]
            : call.owner === "str" && !spark
              ? [PANDAS_STR]
              : call.owner === "dt" && !spark
                ? [PANDAS_DT]
                : spark
                  ? [SPARK_FRAME, SPARK_COLUMN, GROUPED]
                  : [PANDAS_FRAME, PANDAS_SERIES, GROUPED];
  for (const list of lists) {
    const entry = list.find(([label, detail]) => label === call.name && detail.startsWith("("));
    if (entry) {
      const list2 = params(entry[1]);
      const close = entry[1].indexOf(")") + 1;
      return { label: entry[0], params: list2, note: entry[1].slice(close).trim() };
    }
  }
  return null;
}
/** Which parameter the cursor is on: a keyword argument by its name, else by position. */
function activeParam(signature: Signature, call: CallAt): number {
  const keyword = /^\s*([A-Za-z_]\w*)\s*=(?!=)/.exec(call.arg)?.[1];
  if (keyword) return signature.params.findIndex((param) => paramName(param) === keyword);
  const star = signature.params.findIndex(
    (param) => param.startsWith("*") && !param.startsWith("**"),
  );
  if (star >= 0 && call.index >= star) return star;
  return call.index < signature.params.length ? call.index : -1;
}

/** The values an argument takes, by engine, call and parameter. */
const VALUES: Record<string, string[]> = {
  "pyspark:join:how": [
    "inner",
    "left",
    "right",
    "full",
    "outer",
    "left_semi",
    "left_anti",
    "cross",
  ],
  "pandas:merge:how": ["inner", "left", "right", "outer", "cross"],
  "pandas:join:how": ["left", "right", "inner", "outer", "cross"],
  "pyspark:cast:0": [
    "int",
    "bigint",
    "double",
    "string",
    "date",
    "timestamp",
    "boolean",
    "decimal(10,2)",
  ],
  "pandas:astype:0": ["int", "int64", "float", "str", "datetime64[ns]", "category", "bool"],
  "pyspark:date_trunc:0": ["year", "quarter", "month", "week", "day", "hour"],
  "pyspark:trunc:1": ["year", "quarter", "month", "week"],
  "pandas:rank:method": ["average", "min", "max", "first", "dense"],
  "pandas:drop_duplicates:keep": ["first", "last"],
  "pandas:pivot_table:aggfunc": ["sum", "mean", "count", "min", "max", "nunique", "first"],
  "pandas:to_period:0": ["M", "Q", "Y", "W", "D"],
  "pandas:floor:0": ["D", "h", "min"],
  "pandas:Grouper:freq": ["D", "W", "MS", "M", "QS", "YS"],
};
function valuesFor(engine: string, signature: Signature, call: CallAt): string[] | null {
  const at = activeParam(signature, call);
  const name = at >= 0 ? paramName(signature.params[at]) : "";
  const kind = engine === "pyspark" ? "pyspark" : "pandas";
  return (
    VALUES[`${kind}:${signature.label}:${name}`] ??
    VALUES[`${kind}:${signature.label}:${call.index}`] ??
    null
  );
}

/** Suggestions that depend on the call the cursor is in: a quoted argument's values, or at
 *  the start of an argument the keyword arguments not given yet. */
export function argumentCompletions(engine: string) {
  return (context: CompletionContext): CompletionResult | null => {
    const call = callAt(context.state, context.pos);
    if (!call) return null;
    const signature = signatureOf(engine, call);
    if (!signature) return null;
    const quoted = context.matchBefore(/["'][\w ]*$/);
    if (quoted) {
      const values = valuesFor(engine, signature, call);
      if (!values) return null;
      return {
        from: quoted.from + 1,
        options: values.map((value, index) => ({
          label: value,
          type: "enum",
          detail: `${signature.label}(${paramName(signature.params[activeParam(signature, call)] ?? "")})`,
          boost: 10 - index * 0.01,
        })),
        validFor: /^[\w ]*$/,
      };
    }
    // The start of an argument (after "(" or ","), a word or nothing typed yet.
    if (!/^\s*[A-Za-z_]*$/.test(call.arg)) return null;
    const word = context.matchBefore(/[A-Za-z_]\w*$/);
    const given = new Set(
      [
        ...context.state
          .sliceDoc(Math.max(0, context.pos - 3000), context.pos)
          .matchAll(/(\w+)\s*=(?!=)/g),
      ].map((m) => m[1]),
    );
    const keywords = signature.params
      .filter((param) => !param.startsWith("*") && param.includes("="))
      .map(paramName)
      .filter((name) => !given.has(name) || name === word?.text);
    if (!keywords.length) return null;
    return {
      from: word ? word.from : context.pos,
      options: keywords.map((name) => ({
        label: `${name}=`,
        type: "variable",
        detail: "argument",
        boost: 4,
      })),
      validFor: /^\w*$/,
    };
  };
}

/** The signature popup over the cursor while it is inside a known call's brackets. */
export function signatureHelp(engine: string): Extension {
  const tooltip = (state: EditorState): Tooltip | null => {
    const selection = state.selection.main;
    if (!selection.empty) return null;
    const call = callAt(state, selection.head);
    if (!call) return null;
    const signature = signatureOf(engine, call);
    if (!signature || !signature.params.length) return null;
    const active = activeParam(signature, call);
    return {
      pos: selection.head,
      above: true,
      strictSide: false,
      arrow: false,
      create: () => {
        const dom = document.createElement("div");
        dom.className = "cm-signature";
        const code = dom.appendChild(document.createElement("code"));
        code.append(`${signature.label}(`);
        signature.params.forEach((param, index) => {
          if (index) code.append(", ");
          const part =
            index === active ? document.createElement("strong") : document.createElement("span");
          part.textContent = param;
          code.append(part);
        });
        code.append(")");
        if (signature.note) {
          const note = dom.appendChild(document.createElement("span"));
          note.className = "cm-signature-note";
          note.textContent = signature.note;
        }
        return { dom };
      },
    };
  };
  return StateField.define<Tooltip | null>({
    create: tooltip,
    update: (value, transaction) =>
      transaction.docChanged || transaction.selection ? tooltip(transaction.state) : value,
    provide: (field) => showTooltip.from(field),
  });
}

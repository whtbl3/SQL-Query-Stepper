import { useEffect, useId, useMemo, useRef, useState } from "react";
import { Dialog } from "../../Dialog";
import { ErrorNote } from "../../ErrorNote";
import { PythonEditor } from "../../PythonEditor";
import { SqlEditor, type SqlSchema } from "../../SqlEditor";
import { ExerciseSteps } from "../../content/ExerciseSteps";
import { Instructions } from "../../content/Instructions";
import { EngineBadge } from "../../content/LessonRenderer";
import { PracticeStatusIcon } from "../../content/PracticeStatusIcon";
import {
  ExpectedOutputTable,
  ResultComparison,
  SampleRowsTable,
} from "../../content/ResultComparison";
import { Verdict } from "../../content/Verdict";
import type { ExpectedOutput, QueryResult } from "../../content/adapters";
import type { MarkdownNode } from "../../content/contract";
import { type ContentLang, useContentLang } from "../../content/lang";
import { cellKey, cellText } from "../../content/resultComparison";
import { speak, speaking } from "../../lang";
import { Celebrate } from "../Celebrate";
import { ChalkGate } from "../ChalkGate";
import { ChalkIcon } from "../Dashboard";
import { type Earned, announceEarned, earnedText } from "../rewards";
import "../../content/practice-editor.css";
import "../code-surface.css";
import { ResetButton } from "../../content/ResetButton";
import { FilterSelect } from "../FilterSelect";
import { SqlCode } from "../SqlCode";
import { PROGRESS_SYNCED, keepsProgress, progressChanged } from "../cloud";
import { PremiumGate } from "../premium/Premium";
import { hrefOf } from "../router";
import { type Brief, BriefView } from "./Brief";
import { type EngineInfo, EnginePicker } from "./EnginePicker";
import {
  LIBRARY_WORDS,
  LibraryIndex,
  STATUSES,
  STATUS_LABEL,
  SolvedSummary,
  type Status,
  StatusMark,
  TopicGroup,
  countLevels,
  countStatuses,
  startedSql,
  useFolded,
} from "./LibraryIndex";
import { Md } from "./Md";
import {
  PythonInterviewLibrary,
  PythonInterviewProblem,
  isPythonProblem,
} from "./PythonInterviews";
import { QueryPlan, planHint } from "./QueryPlan";
import { RunProgress } from "./RunProgress";
import { dfSuggestions, signatureHelp } from "./dfCompletions";
import { TOPICS_VI } from "./topicsVi";
import "./interviews.css";

type Lang = "vi" | "en";
type Text = Record<Lang, string>;
interface Case {
  id: string;
  title: Text;
  prompt: Text;
  difficulty: "Easy" | "Medium" | "Hard";
  topic: string;
  minutes: number;
  tables: string[];
  starter: string;
  ordered: boolean;
  expected: { columns: string[]; rows: QueryResult["rows"] };
  hints: Record<Lang, string[]>;
  reference: { provider: string; company: string; title: string; url: string };
  /** Where the problem comes from: "datalemur" (a copy of its question) or "sql-practice";
   *  absent for the committed catalogue's own variants. */
  source?: string;
  /** sql-practice: the problem's pattern, shown under its title in the library. */
  pattern?: string;
  /** The pattern line in Vietnamese (datasets/interview_cases/titles_vi.json). */
  pattern_vi?: string;
  prompt_blocks?: MarkdownNode[];
  /** The structured brief (datasets/interview_cases/briefs.json), shown in place of the prompt. */
  brief?: Brief;
  /** The engine the reference answer is written for. */
  reference_engine?: string;
  /** The function a pandas or PySpark answer defines. */
  entry?: string;
  /** Premium (spec 063); locked when the viewer has no Premium: only its name comes. */
  premium?: boolean;
  locked?: boolean;
  /** Column types per engine where they differ from the listed (DuckDB) ones. */
  engine_types?: Record<string, Record<string, string[]>>;
  hint_blocks?: MarkdownNode[][];
  table_data?: Record<string, Table>;
  runnable?: boolean;
  gradable?: boolean;
}
interface Table {
  columns: [string, string][];
  rows: QueryResult["rows"];
}
interface Catalog {
  schema_version: number;
  cases: Case[];
  tables: Record<string, Table>;
  /** What a problem can be answered with (2026-11-26); every one is graded the same. */
  engines?: EngineInfo[];
  /** Code suggestions in the workspace (Premium, spec 063). */
  suggestions?: boolean;
}
interface Solution {
  sql: string;
  explanation: Record<Lang, string[]>;
  blocks?: MarkdownNode[] | null;
}
interface RunResult extends QueryResult {
  elapsed_ms: number;
  /** A dataframe answer's own prints on the sample data. */
  stdout?: string;
  verdict?: "correct" | "incorrect";
  /** sql-practice: each hidden data set, run once the visible one passes. */
  /** Submit only: whether the sample data set matches. */
  sample_passed?: boolean;
  /** sql-practice: every hidden data set, with its rows so a miss can be read. */
  hidden?: HiddenCase[];
  /** Spec 065: the first correct submit's XP and chalk; false when it earned nothing. */
  earned?: Earned;
}
interface HiddenCase {
  name: string;
  passed: boolean;
  error?: string;
  /** Only the example case carries its data; a hidden one says its name (what it tries). */
  tables?: Record<string, Table>;
  expected?: { columns: string[]; rows: QueryResult["rows"] };
  columns?: string[];
  rows?: QueryResult["rows"];
}
type Cell = QueryResult["rows"][number][number];
/** Which rows of each side have no partner on the other: by position when the order is
 *  asked for, as a multiset otherwise. Different columns make every row a miss. */
function missRows(
  output: { columns: string[]; rows: QueryResult["rows"] },
  expected: { columns: string[]; rows: QueryResult["rows"] },
  ordered: boolean,
) {
  const sameColumns =
    output.columns.map((c) => c.toLowerCase()).join("\u0001") ===
    expected.columns.map((c) => c.toLowerCase()).join("\u0001");
  const key = (row: Cell[]) => row.map(cellKey).join("\u0001");
  if (!sameColumns)
    return { output: output.rows.map(() => true), expected: expected.rows.map(() => true) };
  if (ordered)
    return {
      output: output.rows.map((row, i) => !expected.rows[i] || key(row) !== key(expected.rows[i])),
      expected: expected.rows.map((row, i) => !output.rows[i] || key(row) !== key(output.rows[i])),
    };
  const left = new Map<string, number>();
  for (const row of expected.rows) left.set(key(row), (left.get(key(row)) ?? 0) + 1);
  const outputMiss = output.rows.map((row) => {
    const n = left.get(key(row)) ?? 0;
    if (n > 0) left.set(key(row), n - 1);
    return n === 0;
  });
  const right = new Map<string, number>();
  for (const row of output.rows) right.set(key(row), (right.get(key(row)) ?? 0) + 1);
  const expectedMiss = expected.rows.map((row) => {
    const n = right.get(key(row)) ?? 0;
    if (n > 0) right.set(key(row), n - 1);
    return n === 0;
  });
  return { output: outputMiss, expected: expectedMiss };
}
/** A small table of one data set; the rows with no partner on the other side are red. */
function CaseTable({
  title,
  columns,
  rows,
  miss,
  other,
}: {
  title: string;
  columns: string[];
  rows: QueryResult["rows"];
  miss?: boolean[];
  /** The other side's columns: a column it lacks is marked in the header. */
  other?: string[];
}) {
  const lacks = (column: string) =>
    other !== undefined && !other.some((o) => o.toLowerCase() === column.toLowerCase());
  // A column whose every value is a number reads right-aligned, so the digits line up.
  const numeric = columns.map(
    (_, at) =>
      rows.length > 0 && rows.every((row) => row[at] === null || typeof row[at] === "number"),
  );
  return (
    <section className="iv-case-table">
      <header>
        <span>{title}</span>
        <span>
          {rows.length} {rows.length === 1 ? "row" : "rows"}
        </span>
      </header>
      <div className="iv-case-scroll">
        <table>
          <thead>
            <tr>
              {columns.map((column) => (
                <th
                  key={column}
                  data-miss={lacks(column) || undefined}
                  className={numeric[columns.indexOf(column)] ? "num" : undefined}
                >
                  {column}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map((row, index) => (
              // biome-ignore lint/suspicious/noArrayIndexKey: rows of a fixed data set
              <tr key={index} data-miss={miss?.[index] || undefined}>
                {row.map((value, at) => {
                  const kind = value === null ? "null" : numeric[at] ? "num" : undefined;
                  return (
                    // biome-ignore lint/suspicious/noArrayIndexKey: cells of a fixed row
                    <td key={at} className={kind}>
                      {value === null ? "NULL" : cellText(value)}
                    </td>
                  );
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}
/** Why a case fails, in one line, as a judge would say it: the columns, the row count or
 *  which rows (2026-11-27; red rows alone did not say what was wrong). */
function caseWhy(
  output: { columns: string[]; rows: QueryResult["rows"] },
  expected: { columns: string[]; rows: QueryResult["rows"] },
  miss: { output: boolean[]; expected: boolean[] },
  ordered: boolean,
) {
  const lower = (columns: string[]) => columns.map((c) => c.toLowerCase());
  if (lower(output.columns).join("\u0001") !== lower(expected.columns).join("\u0001")) {
    const want = lower(expected.columns);
    const have = lower(output.columns);
    const missing = expected.columns.filter((c) => !have.includes(c.toLowerCase()));
    const extra = output.columns.filter((c) => !want.includes(c.toLowerCase()));
    if (!missing.length && !extra.length) return "Same columns, in another order.";
    return [
      missing.length
        ? `Missing column${missing.length > 1 ? "s" : ""}: ${missing.join(", ")}.`
        : "",
      extra.length ? `Extra column${extra.length > 1 ? "s" : ""}: ${extra.join(", ")}.` : "",
    ]
      .filter(Boolean)
      .join(" ");
  }
  if (output.rows.length !== expected.rows.length)
    return `Expected ${expected.rows.length} ${expected.rows.length === 1 ? "row" : "rows"}, your query returned ${output.rows.length}.`;
  const wrong = miss.output.filter(Boolean).length;
  if (wrong === 0) return "";
  if (ordered) {
    // The same rows in another order: say so, it is the sort that is missing.
    const key = (row: Cell[]) => row.map(cellKey).join("\u0001");
    const sorted = (rows: QueryResult["rows"]) => rows.map(key).sort().join("\u0002");
    if (sorted(output.rows) === sorted(expected.rows))
      return "The right rows, in another order: the problem asks for a sort (see the rules).";
  }
  return ordered
    ? `${wrong} ${wrong === 1 ? "row differs" : "rows differ"} (the order counts).`
    : `${wrong} ${wrong === 1 ? "row differs" : "rows differ"}.`;
}
function CaseDetail({
  test,
  ordered,
}: {
  test: HiddenCase & Required<Pick<HiddenCase, "tables" | "expected">>;
  ordered: boolean;
}) {
  const output = { columns: test.columns ?? [], rows: test.rows ?? [] };
  const miss = test.error ? null : missRows(output, test.expected, ordered);
  const lower = (columns: string[]) => columns.map((c) => c.toLowerCase());
  const sameColumns =
    lower(output.columns).join("\u0001") === lower(test.expected.columns).join("\u0001");
  const why = miss ? caseWhy(output, test.expected, miss, ordered) : "";
  const tables = Object.entries(test.tables);
  return (
    <div className="iv-case">
      {why && <p className="iv-case-why">{why}</p>}
      {/* Your output beside the expected, as LeetCode's Output and Expected. */}
      <div className="iv-case-compare">
        {test.error ? (
          <div className="iv-query-error" role="alert">
            <strong>Query error</strong>
            <p>{test.error}</p>
          </div>
        ) : (
          <CaseTable
            title="Your output"
            columns={output.columns}
            rows={output.rows}
            miss={sameColumns ? miss?.output : undefined}
            other={sameColumns ? undefined : test.expected.columns}
          />
        )}
        <CaseTable
          title="Expected"
          columns={test.expected.columns}
          rows={test.expected.rows}
          miss={sameColumns ? miss?.expected : undefined}
          other={sameColumns || test.error ? undefined : output.columns}
        />
      </div>
      {/* The input, folded: the comparison is what a learner reads first. */}
      <details className="iv-case-inputs">
        <summary>
          Input:{" "}
          {tables
            .map(
              ([name, table]) =>
                `${name} (${table.rows.length} ${table.rows.length === 1 ? "row" : "rows"})`,
            )
            .join(" · ")}
        </summary>
        <div className="iv-case-input-tables">
          {tables.map(([name, table]) => (
            <CaseTable
              key={name}
              title={name}
              columns={table.columns.map(([column]) => column)}
              rows={table.rows}
            />
          ))}
        </div>
      </details>
    </div>
  );
}
/** A submit that failed, as a judge shows it (2026-11-27): a tab per test case, ✓ or ✗, and
 *  the chosen one's input tables, the query's output and the expected rows side by side. */
function CaseResults({
  cases,
  ordered,
  onSteps,
  onPlan,
  planHint,
  item,
  onResubmit,
}: {
  cases: HiddenCase[];
  ordered: boolean;
  /** Opens the query's steps; absent for a dataframe answer, which has none. */
  onSteps?: () => void;
  /** Opens the engine's query plan; SQL engines only. */
  onPlan?: () => void;
  /** What the plan shows, as the button's tooltip. */
  planHint?: string;
  /** The problem, for opening its hidden tests with chalk (spec 065). */
  item?: string;
  onResubmit?: () => void;
}) {
  const firstFailed = cases.findIndex((test) => !test.passed);
  const [at, setAt] = useState(firstFailed < 0 ? 0 : firstFailed);
  return (
    <div className="result-comparison">
      <section className="lesson-result comparison-pane iv-cases" aria-label="Test cases">
        <header className="result-head">
          <h4>Test cases</h4>
          <div className="pyf-case-tabs iv-case-tabs" role="tablist" aria-label="Test cases">
            {cases.map((test, index) => (
              <button
                key={test.name}
                type="button"
                role="tab"
                aria-selected={index === at}
                className={test.passed ? "is-passed" : "is-failed"}
                onClick={() => setAt(index)}
              >
                <span className="pyf-case-mark" aria-hidden="true">
                  <PracticeStatusIcon state={test.passed ? "correct" : "incorrect"} />
                </span>
                {test.name === "sample" ? `Case ${index + 1}` : `Hidden ${index}`}
              </button>
            ))}
          </div>
          <span className="result-head-end">
            <span className="result-count">
              {cases.filter((test) => test.passed).length}/{cases.length} passed
            </span>
            {onPlan && (
              <button
                type="button"
                className="btn btn-quiet btn-small"
                onClick={onPlan}
                title={planHint}
              >
                Query plan
              </button>
            )}
            {onSteps && (
              <button type="button" className="btn btn-quiet btn-small" onClick={onSteps}>
                View steps
              </button>
            )}
          </span>
        </header>
        {/* Every case sits in one grid cell, only the chosen one shown, so the panel keeps
            the tallest case's height and the editor does not jump between tabs (2026-12-02).
            visibility: hidden keeps the others out of tab order and the accessibility tree. */}
        <div className="iv-case-stack">
          {cases.map((test, index) => (
            <div
              key={test.name}
              className="iv-case-slot"
              data-active={index === at ? "" : undefined}
            >
              {test.tables && test.expected ? (
                <>
                  {test.name !== "sample" && (
                    <p className="iv-hidden-opened meta">Hidden test “{test.name}”</p>
                  )}
                  <CaseDetail
                    test={{ ...test, tables: test.tables, expected: test.expected }}
                    ordered={ordered}
                  />
                </>
              ) : (
                // A hidden test: what it tries, never its data (2026-11-27).
                <div className="iv-case">
                  <p className={test.passed ? "iv-hidden-pass" : "iv-case-why"}>
                    Hidden test “{test.name}” {test.passed ? "passed." : "failed."}
                  </p>
                  {test.error && (
                    <div className="iv-query-error" role="alert">
                      <strong>Query error</strong>
                      <p>{test.error}</p>
                    </div>
                  )}
                  {!test.passed && (
                    <p className="iv-hidden-note">
                      Its data stays hidden, as in an interview: think about what “{test.name}”
                      means for your query, then submit again.
                    </p>
                  )}
                  {!test.passed && item && onResubmit && (
                    <ChalkGate
                      item={item}
                      what="hidden"
                      label="Show the hidden tests"
                      onOpen={onResubmit}
                    />
                  )}
                </div>
              )}
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}
let request: Promise<Catalog> | null = null;

/** A query that did not run: DuckDB's message, what kind it is and the line it points at. */
class QueryError extends Error {
  constructor(
    message: string,
    readonly kind: string,
    readonly line: number | null,
  ) {
    super(message);
  }
}
async function json<T>(url: string, init?: RequestInit): Promise<T> {
  const response = await fetch(url, { credentials: "same-origin", ...init });
  const value = await response.json();
  if (!response.ok) {
    const detail = value.detail;
    if (detail && typeof detail === "object" && typeof detail.message === "string")
      throw new QueryError(detail.message, detail.kind ?? "duckdb", detail.line ?? null);
    throw new Error(typeof detail === "string" ? detail : "Unable to load this request.");
  }
  return value as T;
}
/** Titles, pattern lines and skill names follow the content language (VI|EN, shared with
 *  lessons); the rest of the interface stays English. A problem without Vietnamese keeps
 *  its English words. */
const TOPIC_VI: Record<string, string> = TOPICS_VI;
const titleOf = (item: Case, lang: ContentLang) =>
  (lang === "vi" && item.title.vi) || item.title.en;
const patternOf = (item: Case, lang: ContentLang) =>
  lang === "vi" ? (item.pattern_vi ?? item.pattern) : item.pattern;
const topicOf = (topic: string, lang: ContentLang) => (lang === "vi" && TOPIC_VI[topic]) || topic;

function library() {
  request ??= json<Catalog>("/api/interviews").catch((error) => {
    request = null;
    throw error;
  });
  return request;
}
function stored(key: string, fallback: string) {
  try {
    return localStorage.getItem(key) ?? fallback;
  } catch {
    return fallback;
  }
}
function save(key: string, value: string) {
  try {
    localStorage.setItem(key, value);
  } catch {
    /* The workspace remains usable without storage. */
  }
}
function fold(text: string) {
  return text
    .normalize("NFD")
    .replace(/\p{Diacritic}/gu, "")
    .toLowerCase()
    .replaceAll("đ", "d");
}
function savedPasses(): string[] {
  // Passes are progress: kept and shown only for someone signed in.
  if (!keepsProgress()) return [];
  try {
    const value: unknown = JSON.parse(stored("chalkline.interviews.passed", "[]"));
    return Array.isArray(value)
      ? value.filter((item): item is string => typeof item === "string")
      : [];
  } catch {
    return [];
  }
}
/** The workspace's words, in English (spec 056). Problems are shown in English only; the
 *  VI / EN switch was removed (2026-11-12). */
const ENGLISH = {
  title: "SQL interviews.",
  lead: "Explain your query.",
  process: [
    "Read the problem and its tables",
    "Write the query and run it",
    "Submit it to the hidden tests",
  ],
  intro:
    "Practice the SQL patterns used in data interviews. Run queries against sample data, then work through an original explanation.",
  library: "Problem library",
  search: "Search problems, tags or patterns…",
  topic: "Skill",
  allTopics: "All skills",
  difficulty: "Difficulty",
  allLevels: "All levels",
  allTags: "All",
  problems: "problems",
  problemsShort: "problems",
  doneShort: "done",
  ungraded: "not graded",
  problem: "Problem",
  reference: "Reference",
  passed: "Sample checks passed",
  practice: "Practice",
  empty: "No matching problems. Try another search or filter.",
  back: "Library",
  crumb: "Interviews",
  choose: "Choose another problem",
  searchShort: "Search problems…",
  task: "Task",
  hint: "Hint",
  solution: "Show answer",
  loadingAnswer: "Loading answer…",
  answer: "Answer",
  explanation: "Explanation",
  done: "Solved",
  next: "Next problem →",
  time: "Time",
  loading: "Loading interview library…",
  retry: "Retry",
  notFound: "Problem not found.",
  table: "Table",
  column: "Column",
  type: "Type",
  sample: "Sample rows",
  levels: { Easy: "Easy", Medium: "Medium", Hard: "Hard" },
};
const COPY = { vi: ENGLISH, en: ENGLISH };

/** Whether the note "suggestions come with Premium" was dismissed (spec 063: said once). */
const SUGGEST_NOTE_KEY = "chalkline.interviews.suggest-note";
/** Engines whose answer is Python, not SQL. */
const PYTHON_ENGINES = new Set(["pandas", "pyspark"]);
/** What a dataframe answer starts from, as on LeetCode: a function named after the problem
 *  that takes each table as a DataFrame and returns the answer. */
function pythonStarter(engine: string, tables: string[], entry: string) {
  const spark = engine === "pyspark";
  const type = spark ? "DataFrame" : "pd.DataFrame";
  const parameters = tables.map((name) => `${name}: ${type}`).join(", ");
  const imports = spark
    ? ["from pyspark.sql import DataFrame", "from pyspark.sql import functions as F"]
    : ["import pandas as pd"];
  return [...imports, "", "", `def ${entry}(${parameters}) -> ${type}:`, "    "].join("\n");
}

/** The engine a learner answers with, remembered in this browser (2026-11-26). */
const ENGINE_KEY = "chalkline.interviews.engine";
/** Which library the Interviews page lists: SQL or Python, remembered in this browser. */
const LANGUAGE_KEY = "chalkline.interviews.language";
type Language = "sql" | "python";
function LanguageSwitch({ value, onChange }: { value: Language; onChange: (l: Language) => void }) {
  return (
    <fieldset className="iv-lang-switch">
      <legend className="visually-hidden">Language</legend>
      {(
        [
          ["sql", "SQL"],
          ["python", "Python"],
        ] as const
      ).map(([id, label]) => (
        <button key={id} type="button" aria-pressed={value === id} onClick={() => onChange(id)}>
          {label}
        </button>
      ))}
    </fieldset>
  );
}

export function InterviewPage({ caseId }: { caseId?: string }) {
  const lang: Lang = "en";
  const [contentLang] = useContentLang();
  const [catalog, setCatalog] = useState<Catalog | null>(null);
  const [error, setError] = useState("");
  const [revision, setRevision] = useState(0);
  const [query, setQuery] = useState("");
  const [topic, setTopic] = useState<string | null>(null);
  const [difficulty, setDifficulty] = useState<string | null>(null);
  const [status, setStatus] = useState<Status | null>(null);
  const [isFolded, fold_] = useFolded();
  const [passed, setPassed] = useState(savedPasses);
  // A Google account's passes merged in (spec 059).
  useEffect(() => {
    const reread = () => setPassed(savedPasses());
    window.addEventListener(PROGRESS_SYNCED, reread);
    return () => window.removeEventListener(PROGRESS_SYNCED, reread);
  }, []);
  const copy = COPY[lang];
  const [language, setLanguage] = useState<Language>(() =>
    stored(LANGUAGE_KEY, "sql") === "python" ? "python" : "sql",
  );
  const choose = (next: Language) => {
    save(LANGUAGE_KEY, next);
    setLanguage(next);
  };
  const switcher = <LanguageSwitch value={language} onChange={choose} />;
  // biome-ignore lint/correctness/useExhaustiveDependencies: revision explicitly retries a failed library request.
  useEffect(() => {
    let live = true;
    setError("");
    library().then(
      (value) => {
        if (live) setCatalog(value);
      },
      (reason: unknown) => {
        if (live) setError(reason instanceof Error ? reason.message : String(reason));
      },
    );
    return () => {
      live = false;
    };
  }, [revision]);
  if (caseId && isPythonProblem(caseId)) return <PythonInterviewProblem id={caseId} />;
  if (!caseId && language === "python") return <PythonInterviewLibrary switcher={switcher} />;
  if (!catalog)
    return (
      <main className="ui page iv-page">
        <div className="iv-loading">
          {error ? (
            <>
              <p role="alert">{error}</p>
              <button className="btn" type="button" onClick={() => setRevision(revision + 1)}>
                {copy.retry}
              </button>
            </>
          ) : (
            <p aria-busy="true">{copy.loading}</p>
          )}
        </div>
      </main>
    );
  const selected = caseId ? catalog.cases.find((item) => item.id === caseId) : null;
  // A Premium problem the viewer cannot open (spec 063): its name, then the gate.
  if (caseId && selected?.locked)
    return (
      <main className="ui page">
        <nav className="crumbs" aria-label="Breadcrumb">
          <a href={hrefOf({ name: "practice", area: "interviews" })}>{copy.crumb}</a>
          <span aria-hidden="true">/</span>
          <span>{topicOf(selected.topic, contentLang)}</span>
        </nav>
        <h1>{titleOf(selected, contentLang)}</h1>
        <PremiumGate what="problem" />
      </main>
    );
  if (caseId)
    return selected ? (
      <InterviewWorkspace
        key={caseId}
        exercise={selected}
        catalog={catalog}
        lang={lang}
        passed={passed.includes(caseId)}
        onPass={() => {
          setPassed((before) => {
            const next = [...new Set([...before, caseId])];
            if (keepsProgress()) {
              save("chalkline.interviews.passed", JSON.stringify(next));
              progressChanged();
            }
            return next;
          });
        }}
      />
    ) : (
      <main className="ui page iv-page">
        <h1>{copy.notFound}</h1>
        <a href={hrefOf({ name: "practice", area: "interviews" })}>{copy.back}</a>
      </main>
    );
  const statusOf = (item: { id: string }): Status =>
    passed.includes(item.id) ? "solved" : startedSql(item.id) ? "started" : "todo";
  const needle = fold(query.trim());
  const shown = catalog.cases.filter(
    (item) =>
      (!difficulty || item.difficulty === difficulty) &&
      (!status || statusOf(item) === status) &&
      fold(
        [
          item.title.vi,
          item.title.en,
          item.prompt?.[lang] ?? "",
          item.topic,
          item.pattern ?? "",
          item.pattern_vi ?? "",
          topicOf(item.topic, "vi"),
        ].join(" "),
      ).includes(needle),
  );
  // Sections by tag, in the order the tags first appear in the catalogue.
  const tags = [...new Set(catalog.cases.map((item) => item.topic))];
  const groups = tags
    .map((tag) => ({ tag, cases: shown.filter((item) => item.topic === tag) }))
    .filter((group) => group.cases.length > 0 && (!topic || group.tag === topic));
  const solved = (item: Case) => passed.includes(item.id);
  // The library speaks the content language; the workspace stays English (2026-12-02).
  const ui = contentLang;
  const words = LIBRARY_WORDS[ui];
  return (
    <LibraryIndex
      lang={ui}
      title={ui === "vi" ? "Phỏng vấn SQL." : copy.title}
      intro={
        ui === "vi"
          ? "Luyện các dạng SQL hay gặp khi phỏng vấn dữ liệu. Chạy truy vấn trên dữ liệu mẫu, rồi đọc lời giải thích riêng của từng bài."
          : copy.intro
      }
      label={words.library}
      tags={
        <nav className="iv-tags" aria-label="Tags">
          <button type="button" aria-pressed={!topic} onClick={() => setTopic(null)}>
            {words.all} <span>{shown.length}</span>
          </button>
          {tags.map((tag) => {
            const count = shown.filter((item) => item.topic === tag).length;
            return (
              <button
                key={tag}
                type="button"
                aria-pressed={topic === tag}
                disabled={count === 0}
                onClick={() => setTopic(topic === tag ? null : tag)}
              >
                {topicOf(tag, contentLang)} <span>{count}</span>
              </button>
            );
          })}
        </nav>
      }
      toolbar={
        <>
          <label className="iv-search">
            <svg viewBox="0 0 20 20" width="16" height="16" fill="none" aria-hidden="true">
              <circle cx="8.5" cy="8.5" r="5.5" stroke="currentColor" strokeWidth="1.5" />
              <path d="m13 13 4 4" stroke="currentColor" strokeWidth="1.5" />
            </svg>
            <span className="visually-hidden">{words.search}</span>
            <input
              type="search"
              value={query}
              placeholder={words.search}
              onChange={(event) => setQuery(event.target.value)}
            />
          </label>
          <FilterSelect
            locale={ui}
            label={words.difficulty}
            allLabel={words.allLevels}
            countWord={words.difficulty}
            options={(["Easy", "Medium", "Hard"] as const).map((id) => ({
              id,
              label: words.levels[id],
              tag: `exercise-tag level-${id.toLowerCase()}`,
            }))}
            value={difficulty}
            onChange={setDifficulty}
          />
          <FilterSelect
            locale={ui}
            label={words.status}
            allLabel={words.allStatuses}
            countWord={words.status}
            options={STATUSES.map((id) => ({ id, label: STATUS_LABEL[ui][id] }))}
            value={status}
            onChange={(value) => setStatus(value as Status | null)}
          />
          {switcher}
        </>
      }
      summary={
        <SolvedSummary
          counts={countStatuses(catalog.cases, statusOf)}
          total={catalog.cases.length}
          levels={countLevels(catalog.cases)}
          lang={ui}
        />
      }
    >
      {groups.map((group) => (
        <TopicGroup
          key={group.tag}
          id={`iv-tag-${fold(group.tag).replace(/\W+/g, "-")}`}
          title={topicOf(group.tag, contentLang)}
          open={!isFolded(group.tag)}
          onToggle={() => fold_(group.tag)}
          meta={
            <span className="iv-group-meta">
              <span>
                {group.cases.length} {words.problems}
              </span>
              <span>
                {group.cases.filter(solved).length}/{group.cases.length} {words.done}
              </span>
            </span>
          }
        >
          <ol className="iv-rows">
            {group.cases.map((item, index) => (
              <li
                key={item.id}
                data-passed={solved(item) || undefined}
                data-status={statusOf(item)}
              >
                <StatusMark status={statusOf(item)} lang={ui} />
                <span className="iv-number">{String(index + 1).padStart(2, "0")}</span>
                {/* The link covers the whole row: a click anywhere opens the problem. */}
                <a
                  className="iv-problem-title"
                  href={hrefOf({ name: "practice", area: "interviews", item: item.id })}
                >
                  {titleOf(item, contentLang)}
                </a>
                <span className="iv-pattern">
                  {[patternOf(item, contentLang), item.gradable === false && copy.ungraded]
                    .filter(Boolean)
                    .join(" · ")}
                </span>
                <span className={`exercise-tag level-${item.difficulty.toLowerCase()}`}>
                  {words.levels[item.difficulty]}
                </span>
                <span className="iv-duration">
                  {item.locked ? (
                    <span className="pm-lock" title="Premium">
                      Premium
                    </span>
                  ) : (
                    `${item.minutes} ${words.minutes}`
                  )}
                </span>
              </li>
            ))}
          </ol>
        </TopicGroup>
      ))}
      {groups.length === 0 && <p className="iv-empty">{words.empty}</p>}
    </LibraryIndex>
  );
}

const BRIEF_SHARE_KEY = "chalkline.exercise-brief-share";
function share(key: string, low: number, high: number, fallback: number) {
  const value = Number.parseFloat(stored(key, ""));
  return value >= low && value <= high ? value : fallback;
}

/** The title of the problem opens a list of every problem, by skill, as a lesson's practice
 *  title opens its topics (PracticeTopicPicker). */
function ProblemPicker({
  exercise,
  catalog,
  lang,
}: { exercise: Case; catalog: Catalog; lang: Lang }) {
  const copy = COPY[lang];
  const [contentLang] = useContentLang();
  const [open, setOpen] = useState(false);
  const [query, setQuery] = useState("");
  const root = useRef<HTMLDivElement>(null);
  const trigger = useRef<HTMLButtonElement>(null);
  const search = useRef<HTMLInputElement>(null);
  const menuId = useId();
  const needle = fold(query.trim());
  const groups = [...new Set(catalog.cases.map((item) => item.topic))]
    .map((topic) => ({
      topic,
      cases: catalog.cases.filter(
        (item) =>
          item.topic === topic &&
          fold(`${item.title.vi} ${item.title.en} ${item.topic}`).includes(needle),
      ),
    }))
    .filter((group) => group.cases.length > 0);
  useEffect(() => {
    if (!open) return;
    search.current?.focus();
    const outside = (event: PointerEvent) => {
      if (event.target instanceof Node && !root.current?.contains(event.target)) setOpen(false);
    };
    document.addEventListener("pointerdown", outside);
    return () => document.removeEventListener("pointerdown", outside);
  }, [open]);
  return (
    <div
      className="practice-topic-picker"
      ref={root}
      onBlur={(event) => {
        if (
          event.relatedTarget instanceof Node &&
          !event.currentTarget.contains(event.relatedTarget)
        )
          setOpen(false);
      }}
      onKeyDown={(event) => {
        if (!open) return;
        if (event.key === "Escape") {
          event.preventDefault();
          event.stopPropagation();
          setOpen(false);
          trigger.current?.focus();
          return;
        }
        const links = Array.from(
          root.current?.querySelectorAll<HTMLAnchorElement>(".practice-topic-option") ?? [],
        );
        const at = links.indexOf(document.activeElement as HTMLAnchorElement);
        if (event.key === "ArrowDown" || (event.key === "ArrowUp" && at >= 0)) {
          event.preventDefault();
          links[(at + (event.key === "ArrowDown" ? 1 : links.length - 1)) % links.length]?.focus();
        }
      }}
    >
      <h1 id="unit-title" aria-label={titleOf(exercise, contentLang)}>
        <button
          type="button"
          className="practice-topic-trigger"
          ref={trigger}
          aria-label={copy.choose}
          aria-haspopup="dialog"
          aria-expanded={open}
          aria-controls={menuId}
          onClick={() => {
            setQuery("");
            setOpen(!open);
          }}
        >
          {titleOf(exercise, contentLang)}
          <svg viewBox="0 0 20 20" width="18" height="18" fill="none" aria-hidden="true">
            <path d="m5 7 5 5 5-5" stroke="currentColor" strokeWidth="1.5" />
          </svg>
        </button>
      </h1>
      {open && (
        <dialog open id={menuId} className="practice-topic-menu" aria-label={copy.library}>
          <div className="practice-topic-search">
            <svg viewBox="0 0 20 20" width="16" height="16" fill="none" aria-hidden="true">
              <circle cx="8.5" cy="8.5" r="5.5" stroke="currentColor" strokeWidth="1.5" />
              <path d="m13 13 4 4" stroke="currentColor" strokeWidth="1.5" />
            </svg>
            <input
              ref={search}
              type="search"
              aria-label={copy.search}
              placeholder={copy.searchShort}
              value={query}
              onChange={(event) => setQuery(event.target.value)}
            />
          </div>
          <div className="practice-topic-options">
            {groups.map((group) => (
              <section key={group.topic} aria-label={group.topic}>
                <h2>{topicOf(group.topic, contentLang)}</h2>
                {group.cases.map((item) => (
                  <a
                    key={item.id}
                    href={hrefOf({ name: "practice", area: "interviews", item: item.id })}
                    className="practice-topic-option"
                    aria-current={item.id === exercise.id ? "page" : undefined}
                    onClick={() => setOpen(false)}
                  >
                    <span>{titleOf(item, contentLang)}</span>
                    {item.id === exercise.id && (
                      <svg
                        viewBox="0 0 20 20"
                        width="16"
                        height="16"
                        fill="none"
                        aria-hidden="true"
                      >
                        <path d="m4 10 4 4 8-8" stroke="currentColor" strokeWidth="1.5" />
                      </svg>
                    )}
                  </a>
                ))}
              </section>
            ))}
            {groups.length === 0 && <p className="practice-topic-empty">{copy.empty}</p>}
          </div>
        </dialog>
      )}
    </div>
  );
}

/** One problem, laid out as a lesson's practice step (UnitPage + ExerciseRenderer): the page
 *  head with the way back, then the card with the brief, the editor and the result. */
function InterviewWorkspace({
  exercise,
  catalog,
  lang,
  passed,
  onPass,
}: {
  exercise: Case;
  catalog: Catalog;
  lang: Lang;
  passed: boolean;
  onPass: () => void;
}) {
  const engines = (
    catalog.engines ?? [{ name: "duckdb", label: "DuckDB", available: true }]
  ).filter((item) => item.available);
  const [engine, setEngine] = useState(() => {
    const chosen = stored(ENGINE_KEY, "postgres");
    return engines.some((item) => item.name === chosen) ? chosen : (engines[0]?.name ?? "duckdb");
  });
  const chooseEngine = (next: string) => {
    save(ENGINE_KEY, next);
    setEngine(next);
  };
  // The workspace's own words (Run SQL, Results, errors) are English, as a judge's are; the
  // language the app spoke before comes back when the workspace closes.
  const spokeBefore = useRef(speaking());
  speak("en");
  useEffect(() => {
    const before = spokeBefore.current;
    return () => speak(before);
  }, []);
  const copy = COPY[lang];
  const [contentLang] = useContentLang();
  // SQL engines share one draft; each dataframe engine keeps its own (2026-11-26).
  const python = PYTHON_ENGINES.has(engine);
  const hasAnswer = engine === "postgres";
  const draftKey = python
    ? `chalkline.interviews.${engine}.${exercise.id}`
    : `chalkline.interviews.sql.${exercise.id}`;
  // SQL starts empty (2026-11-26); a dataframe answer starts from its function, as on LeetCode.
  const starter = python ? pythonStarter(engine, exercise.tables, exercise.entry ?? "solve") : "";
  // A blank draft is no draft: the function to fill in comes back (2026-12-02).
  const draftOr = (key: string) => {
    const draft = stored(key, "");
    return draft.trim() === "" ? starter : draft;
  };
  const [sql, setSql] = useState(() => draftOr(draftKey));
  const shownKey = useRef(draftKey);
  // biome-ignore lint/correctness/useExhaustiveDependencies: reload only when the draft changes
  useEffect(() => {
    if (shownKey.current === draftKey) return;
    shownKey.current = draftKey;
    setSql(draftOr(draftKey));
    setResult(null);
    setError(null);
  }, [draftKey]);
  const latest = useRef(sql);
  latest.current = sql;
  const [result, setResult] = useState<(RunResult & { sql: string; graded: boolean }) | null>(null);
  const [edited, setEdited] = useState(false);
  const [suggestNoted, setSuggestNoted] = useState(() => stored(SUGGEST_NOTE_KEY, "") === "1");
  const [busy, setBusy] = useState(false);
  // Each submission lands afresh, even when it gives the same verdict as the last.
  const [attempt, setAttempt] = useState(0);
  const [error, setError] = useState<{ message: string; kind: string; line: number | null } | null>(
    null,
  );
  // The code changed since the run that failed: the error is old, its line may have moved.
  const [errorEdited, setErrorEdited] = useState(false);
  const [solution, setSolution] = useState<Solution | null>(null);
  const [solutionError, setSolutionError] = useState("");
  const [loadingSolution, setLoadingSolution] = useState(false);
  const [answerOpen, setAnswerOpen] = useState(false);
  const controller = useRef<AbortController | null>(null);
  const toolbar = useRef<HTMLDivElement>(null);
  const card = useRef<HTMLElement>(null);
  const [briefShare, setBriefShare] = useState(() => share(BRIEF_SHARE_KEY, 0.2, 0.6, 0.3));
  useEffect(() => () => controller.current?.abort(), []);
  const tableOf = (name: string) => exercise.table_data?.[name] ?? catalog.tables[name];
  const runnable = exercise.runnable !== false;
  const gradable = runnable && exercise.gradable !== false;
  const at = catalog.cases.indexOf(exercise);
  const next = catalog.cases[at + 1];
  const schema = useMemo<SqlSchema>(
    () =>
      Object.fromEntries(
        exercise.tables.map((name) => [
          name,
          {
            self: { label: name, type: "class", detail: "Table" },
            children: (exercise.table_data?.[name] ?? catalog.tables[name]).columns.map(
              ([label, detail]) => ({
                label,
                detail,
                type: "property",
              }),
            ),
          },
        ]),
      ),
    [exercise.tables, exercise.table_data, catalog.tables],
  );
  const completions = useMemo(
    () =>
      dfSuggestions(
        engine,
        exercise.tables.map((name) => {
          const table = exercise.table_data?.[name] ?? catalog.tables[name];
          return {
            name,
            columns: table.columns.map(([column, type], index) => ({
              name: column,
              type: (exercise.engine_types?.[engine]?.[name]?.[index] ?? type).toLowerCase(),
            })),
          };
        }),
        exercise.entry,
      ),
    [
      engine,
      exercise.tables,
      exercise.table_data,
      exercise.engine_types,
      exercise.entry,
      catalog.tables,
    ],
  );
  const names = useMemo(
    () =>
      new Set([
        ...exercise.tables,
        ...exercise.tables.flatMap((name) =>
          (exercise.table_data?.[name] ?? catalog.tables[name]).columns.map(([column]) => column),
        ),
        ...exercise.expected.columns,
      ]),
    [exercise.tables, exercise.table_data, exercise.expected.columns, catalog.tables],
  );
  const brief = exercise.brief;
  const expected: ExpectedOutput = {
    ...exercise.expected,
    row_count: exercise.expected.rows.length,
    ordered: exercise.ordered,
  };
  const edit = (value: string) => {
    if (value !== latest.current) setEdited(true);
    latest.current = value;
    setSql(value);
    save(draftKey, value);
    // An error stays until the next run (2026-11-27): clearing it on a keystroke uncovered the
    // run before it, which read as if the edit had run by itself. Only its line mark goes.
    if (error) setErrorEdited(true);
  };
  const resizeWidth = (value: number) => {
    const clamped = Math.min(0.6, Math.max(0.2, value));
    setBriefShare(clamped);
    save(BRIEF_SHARE_KEY, String(clamped));
  };
  async function run(grade = false) {
    if (busy) return;
    controller.current?.abort();
    const abort = new AbortController();
    controller.current = abort;
    const submitted = sql;
    setBusy(true);
    setSubmitting(grade);
    setError(null);
    setErrorEdited(false);
    try {
      const value = await json<RunResult>(`/api/interviews/${exercise.id}/run`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ sql: submitted, grade, engine }),
        signal: abort.signal,
      });
      if (abort.signal.aborted) return;
      setResult({ ...value, sql: submitted, graded: grade });
      setEdited(latest.current !== submitted);
      if (grade) setAttempt((n) => n + 1);
      if (grade && value.verdict === "correct" && latest.current === submitted) onPass();
      announceEarned(value.earned);
    } catch (reason) {
      if (!abort.signal.aborted)
        setError(
          reason instanceof QueryError
            ? { message: reason.message, kind: reason.kind, line: reason.line }
            : {
                message: reason instanceof Error ? reason.message : String(reason),
                kind: "policy",
                line: null,
              },
        );
    } finally {
      if (!abort.signal.aborted) setBusy(false);
    }
  }
  async function reveal() {
    setLoadingSolution(true);
    setSolutionError("");
    try {
      setSolution(await json<Solution>(`/api/interviews/${exercise.id}/solution`));
      setAnswerOpen(true);
    } catch (reason) {
      setSolutionError(reason instanceof Error ? reason.message : String(reason));
    } finally {
      setLoadingSolution(false);
    }
  }
  const [stepsOpen, setStepsOpen] = useState(false);
  const [planOpen, setPlanOpen] = useState(false);
  // A plan comes from every SQL engine and from PySpark on Sail; pandas has none.
  const plannable = !python || engine === "pyspark";
  // Which button is working: only that one says so (2026-11-27).
  const [submitting, setSubmitting] = useState(false);

  // A result belongs to the text it ran: once the code is edited it stays old, even if the
  // edit is undone, so a verdict never comes back without a run (2026-11-26).
  const current = !edited && result?.sql === sql;
  const verdict = current && result?.graded ? result.verdict : undefined;
  // As a judge reports it: how many test cases pass, and only the first one that fails.
  const hiddenTests = (current && result?.graded && result.hidden) || [];
  // The cases of the last run stay on screen while the code is edited (2026-12-02, the
  // owner's ask): an edit marks them old, it does not swap them for the plain result.
  const lastHidden = (result?.graded && result.hidden) || [];
  const testsTotal = hiddenTests.length + 1;
  const testsPassed = (result?.sample_passed ? 1 : 0) + hiddenTests.filter((t) => t.passed).length;
  // Every case after a submit, passed or not (2026-12-02): the visible data set first, then
  // the hidden ones; the plain result table is left for problems that cannot be graded.
  // Run checks the example case, as LeetCode's Run: the same case view as a submit.
  const ranExample = Boolean(result && !result.graded && result.sample_passed !== undefined);
  const caseList: HiddenCase[] =
    (result?.graded || ranExample) && result
      ? [
          {
            name: "sample",
            passed: Boolean(result.sample_passed),
            tables: Object.fromEntries(
              exercise.tables.map((name) => [
                name,
                exercise.table_data?.[name] ?? catalog.tables[name],
              ]),
            ),
            expected: exercise.expected,
            columns: result.columns,
            rows: result.rows,
          },
          ...(ranExample ? [] : lastHidden),
        ]
      : [];
  // The case view already shows your output, so it has no separate whole-result view.
  const showCases = caseList.length > 0;
  return (
    <main className="unit step-practice file-lesson iv-unit" lang={lang}>
      <header className="unit-head ui">
        <div className="unit-title">
          <nav className="crumbs" aria-label={copy.back}>
            <a href={hrefOf({ name: "practice", area: "interviews" })}>{copy.crumb}</a>
            <span aria-hidden="true">/</span>
            <span>{topicOf(exercise.topic, contentLang)}</span>
          </nav>
          <ProblemPicker exercise={exercise} catalog={catalog} lang={lang} />
        </div>
        <nav className="unit-back" aria-label={copy.back}>
          <a
            className="btn btn-quiet btn-small"
            href={hrefOf({ name: "practice", area: "interviews" })}
          >
            ← {copy.back}
          </a>
        </nav>
      </header>
      <div className="unit-body">
        <section className="unit-column ui" aria-labelledby="unit-title">
          <div className="learn-body" data-content-system="v1" data-mode="practice">
            <div className="exercise-deck">
              <div className="exercise-panel">
                <section
                  className="exercise"
                  ref={card}
                  style={{ "--brief-share": `${briefShare * 100}%` } as React.CSSProperties}
                  aria-labelledby="iv-exercise-title"
                  data-solved={passed || undefined}
                >
                  <header className="exercise-layout-bar">
                    <div className="exercise-head">
                      <h3 id="iv-exercise-title">{titleOf(exercise, contentLang)}</h3>
                      <p className="exercise-tags">
                        <span className={`exercise-tag level-${exercise.difficulty.toLowerCase()}`}>
                          {copy.levels[exercise.difficulty]}
                        </span>
                        {passed && (
                          <span className="exercise-tag done">
                            <PracticeStatusIcon /> {copy.done}
                          </span>
                        )}
                      </p>
                    </div>
                    <div className="exercise-editor-tools">
                      {engines.length > 1 ? (
                        <EnginePicker engines={engines} value={engine} onChange={chooseEngine} />
                      ) : (
                        <EngineBadge engine={engine} />
                      )}
                      <ResetButton code={sql} starter={starter} onReset={edit} />
                      <div className="exercise-format-controls" ref={toolbar} />
                    </div>
                  </header>
                  <div className="exercise-brief">
                    <div className="exercise-task-panel">
                      {brief?.en ? (
                        <BriefView brief={brief} />
                      ) : exercise.prompt_blocks ? (
                        <div className="exercise-instructions">
                          <strong className="exercise-label">{copy.task}:</strong>
                          <Md nodes={exercise.prompt_blocks} />
                        </div>
                      ) : (
                        <Instructions
                          text={`${copy.task}: ${exercise.prompt[lang]}`}
                          names={names}
                        />
                      )}
                      {exercise.tables.length > 0 && (
                        <div className="exercise-schema">
                          {exercise.tables.map((name) => (
                            <details key={name} open={exercise.tables.length === 1}>
                              <summary>
                                <span>{copy.table}</span> <code>{name}</code>
                              </summary>
                              <div className="result-scroll">
                                <table>
                                  <thead>
                                    <tr>
                                      <th scope="col">{copy.column}</th>
                                      <th scope="col">{copy.type}</th>
                                    </tr>
                                  </thead>
                                  <tbody>
                                    {tableOf(name).columns.map(([column, type], index) => (
                                      <tr key={column}>
                                        <td>
                                          <code>{column}</code>
                                        </td>
                                        <td className="exercise-schema-type">
                                          {(
                                            exercise.engine_types?.[engine]?.[name]?.[index] ?? type
                                          ).toLowerCase()}
                                        </td>
                                      </tr>
                                    ))}
                                  </tbody>
                                </table>
                              </div>
                            </details>
                          ))}
                        </div>
                      )}
                      {/* The sample rows come first (the input, then what to produce) and stay
                          folded, as hints do: the data is a click away. */}
                      <div className="exercise-hints">
                        {exercise.tables.map((name) => (
                          <details key={name} className="iv-sample">
                            <summary>
                              {copy.sample} · {name}
                              <span className="iv-sample-count">
                                {tableOf(name).rows.length}{" "}
                                {tableOf(name).rows.length === 1 ? "row" : "rows"}
                              </span>
                            </summary>
                            <SampleRowsTable
                              title={name}
                              columns={tableOf(name).columns.map(([column]) => column)}
                              rows={tableOf(name).rows}
                            />
                          </details>
                        ))}
                      </div>
                      {expected.columns.length > 0 && (
                        // The brief's table never changes with a run: the comparison is in the cases.
                        <ExpectedOutputTable expected={expected} />
                      )}
                      <div className="exercise-hints">
                        {exercise.hint_blocks
                          ? exercise.hint_blocks.map((nodes, index) => (
                              <details key={String(index)}>
                                <summary>
                                  {exercise.hint_blocks?.length === 1
                                    ? copy.hint
                                    : `${copy.hint} ${index + 1}`}
                                </summary>
                                <Md nodes={nodes} />
                              </details>
                            ))
                          : exercise.hints[lang].length > 0 && (
                              <details>
                                <summary>{copy.hint}</summary>
                                {exercise.hints[lang].map((line) => (
                                  <p key={line}>{line}</p>
                                ))}
                              </details>
                            )}
                      </div>
                      {/* The answers are PostgreSQL (the committed ones run there too): other
                          engines have none to show (2026-11-26). */}
                      {hasAnswer && (
                        <div className="exercise-answer iv-solution">
                          {solution && answerOpen ? (
                            <>
                              <p className="exercise-answer-head">
                                <span>{copy.answer}</span>
                                <span className="iv-answer-actions">
                                  <button
                                    type="button"
                                    className="btn btn-quiet btn-small"
                                    onClick={() => {
                                      edit(solution.sql);
                                      // Straight back to the editor, ready to run or change it.
                                      card.current
                                        ?.querySelector<HTMLElement>(".cm-content")
                                        ?.focus();
                                    }}
                                  >
                                    Use in editor
                                  </button>
                                  <button
                                    type="button"
                                    className="btn btn-quiet btn-small"
                                    onClick={() => setAnswerOpen(false)}
                                  >
                                    Hide answer
                                  </button>
                                </span>
                              </p>
                              {solution.sql && <SqlCode code={solution.sql} />}
                              {solution.blocks ? (
                                <Md nodes={solution.blocks} />
                              ) : (
                                <div className="answer-explain">
                                  <p className="answer-explain-head">{copy.explanation}</p>
                                  {solution.explanation[lang].map((line) => {
                                    // "Ý tưởng: …", "Lỗi hay gặp: …": the label leads its paragraph.
                                    const label = /^([^:]{2,24}):\s+(.*)$/.exec(line);
                                    return (
                                      <p key={line}>
                                        {label ? (
                                          <>
                                            <strong>{label[1]}:</strong> {label[2]}
                                          </>
                                        ) : (
                                          line
                                        )}
                                      </p>
                                    );
                                  })}
                                </div>
                              )}
                            </>
                          ) : (
                            <ChalkGate
                              item={exercise.id}
                              what="solution"
                              label={loadingSolution ? copy.loadingAnswer : copy.solution}
                              busy={loadingSolution}
                              onOpen={() => (solution ? setAnswerOpen(true) : void reveal())}
                            />
                          )}
                          {solutionError && <p className="meta">{solutionError}</p>}
                        </div>
                      )}
                    </div>
                  </div>
                  <div
                    className="exercise-width-split"
                    role="separator"
                    aria-orientation="vertical"
                    aria-label="Resize problem and editor"
                    aria-valuemin={20}
                    aria-valuemax={60}
                    aria-valuenow={Math.round(briefShare * 100)}
                    tabIndex={0}
                    onPointerDown={(e) => {
                      // No focus(): a focus set from a pointer showed the keyboard ring (2026-12-02).
                      e.preventDefault();
                      e.currentTarget.setPointerCapture(e.pointerId);
                      e.currentTarget.dataset.dragging = "true";
                    }}
                    onLostPointerCapture={(e) => delete e.currentTarget.dataset.dragging}
                    onPointerMove={(e) => {
                      const box = card.current?.getBoundingClientRect();
                      if (!box || !e.currentTarget.hasPointerCapture(e.pointerId)) return;
                      resizeWidth((e.clientX - box.left) / box.width);
                    }}
                    onKeyDown={(e) => {
                      if (e.key === "ArrowLeft" || e.key === "ArrowRight") {
                        e.preventDefault();
                        resizeWidth(briefShare + (e.key === "ArrowLeft" ? -0.025 : 0.025));
                      }
                    }}
                  />
                  <div
                    className="exercise-work"
                    data-idle={!result && !error && !busy ? "" : undefined}
                  >
                    <div
                      className="exercise-editor"
                      aria-label={`${python ? "Python" : "SQL"} editor: ${titleOf(exercise, contentLang)}`}
                    >
                      {catalog.suggestions === false && !suggestNoted && (
                        <p className="iv-suggest-note">
                          Code suggestions come with{" "}
                          <a href={hrefOf({ name: "pricing" })}>Premium</a>.
                          <button
                            type="button"
                            aria-label="Dismiss"
                            onClick={() => {
                              save(SUGGEST_NOTE_KEY, "1");
                              setSuggestNoted(true);
                            }}
                          >
                            ×
                          </button>
                        </p>
                      )}
                      {python ? (
                        <div className="iv-python-editor">
                          <PythonEditor
                            key={draftKey}
                            value={sql}
                            onChange={edit}
                            onRun={() => void run()}
                            completions={catalog.suggestions === false ? undefined : completions}
                            extensions={
                              catalog.suggestions === false ? undefined : signatureHelp(engine)
                            }
                            wrap
                            label={`Python answer: ${titleOf(exercise, contentLang)}`}
                          />
                        </div>
                      ) : (
                        <SqlEditor
                          initialValue={sql}
                          value={sql}
                          onChange={edit}
                          onRun={() => void run()}
                          schema={catalog.suggestions === false ? undefined : schema}
                          formatToolbarRef={toolbar}
                          errorLine={errorEdited ? null : (error?.line ?? null)}
                        />
                      )}
                      <div className="exercise-toolbar">
                        {current && ranExample && !verdict && (
                          <Verdict
                            className="iv-verdict"
                            status={result?.sample_passed ? "correct" : "incorrect"}
                            label={result?.sample_passed ? "Passed" : "Not quite"}
                            detail={`${result?.sample_passed ? 1 : 0}/1 example case passed`}
                          />
                        )}
                        {verdict && (
                          <Verdict
                            key={attempt}
                            className="iv-verdict"
                            status={verdict}
                            label={verdict === "correct" ? "Passed" : "Not quite"}
                            detail={`${testsPassed}/${testsTotal} test cases passed`}
                          >
                            {verdict === "correct" && attempt > 0 && <Celebrate />}
                          </Verdict>
                        )}
                        {verdict === "correct" && result?.earned && (
                          <span className="chalk-earned">
                            <ChalkIcon size={14} /> {earnedText(result.earned)}
                          </span>
                        )}
                        {verdict !== "correct" && (
                          <>
                            <button
                              type="button"
                              className="btn btn-small"
                              disabled={busy || !runnable}
                              onClick={() => void run()}
                            >
                              {busy && !submitting ? "Running…" : python ? "Run" : "Run SQL"}
                            </button>
                            {gradable && (
                              <button
                                type="button"
                                className="btn btn-primary btn-small"
                                disabled={busy}
                                onClick={() => void run(true)}
                              >
                                {busy && submitting ? "Submitting…" : "Submit"}
                              </button>
                            )}
                          </>
                        )}
                        {next && (verdict === "correct" || passed) && (
                          <a
                            className="btn btn-primary btn-small"
                            href={hrefOf({ name: "practice", area: "interviews", item: next.id })}
                          >
                            {copy.next}
                          </a>
                        )}
                      </div>
                    </div>
                    {/* No editor/results splitter (2026-12-02): the results fit their content. */}
                    <div className="exercise-console" data-busy={busy ? "" : undefined}>
                      {busy && (
                        <RunProgress
                          key={attempt + (submitting ? "s" : "r")}
                          label={
                            submitting
                              ? "Submitting: running every test case…"
                              : "Running the example case…"
                          }
                        />
                      )}
                      {error ? (
                        <div className="iv-error">
                          {errorEdited && (
                            <p className="comparison-stale">
                              From your last run. Run again to check the edited code.
                            </p>
                          )}
                          {error.line && !errorEdited && (
                            <p className="iv-error-line">Error on line {error.line}</p>
                          )}
                          <ErrorNote kind={error.kind} message={error.message} review={false} />
                        </div>
                      ) : result ? (
                        <>
                          {result.stdout && (
                            <details className="iv-stdout" open>
                              <summary>Printed output</summary>
                              <pre>{result.stdout}</pre>
                            </details>
                          )}
                          {showCases && !current && (
                            <p className="comparison-stale">
                              From your last run. Run again to check the edited code.
                            </p>
                          )}
                          {showCases ? (
                            <CaseResults
                              key={result.sql + result.elapsed_ms}
                              cases={caseList}
                              ordered={exercise.ordered}
                              onSteps={python ? undefined : () => setStepsOpen(true)}
                              onPlan={plannable ? () => setPlanOpen(true) : undefined}
                              planHint={planHint(result.engine ?? engine)}
                              item={exercise.id}
                              onResubmit={() => void run(true)}
                            />
                          ) : (
                            <ResultComparison
                              actual={result}
                              // Plain rows: the comparison with the expected is in the cases.
                              stale={!current}
                              action={
                                <>
                                  {/* Query steps read SQL; a dataframe answer has none. */}
                                  {plannable && (
                                    <button
                                      type="button"
                                      className="btn btn-quiet btn-small"
                                      onClick={() => setPlanOpen(true)}
                                      title={planHint(result.engine ?? engine)}
                                    >
                                      Query plan
                                    </button>
                                  )}
                                  {!python && (
                                    <button
                                      type="button"
                                      className="btn btn-quiet btn-small"
                                      onClick={() => setStepsOpen(true)}
                                    >
                                      View steps
                                    </button>
                                  )}
                                </>
                              }
                            />
                          )}
                        </>
                      ) : (
                        !busy && (
                          <p className="exercise-empty">Run your query to see results here.</p>
                        )
                      )}
                    </div>
                    {result && plannable && (
                      <Dialog
                        open={planOpen}
                        wide
                        title={<>Query plan: {titleOf(exercise, contentLang)}</>}
                        onClose={() => setPlanOpen(false)}
                      >
                        {planOpen && (
                          <QueryPlan
                            problem={exercise.id}
                            sql={result.sql}
                            engine={result.engine ?? engine}
                          />
                        )}
                      </Dialog>
                    )}
                    {result && (
                      <Dialog
                        open={stepsOpen}
                        wide
                        title={
                          <>
                            Query steps: {titleOf(exercise, contentLang)}{" "}
                            <EngineBadge engine="duckdb" />
                          </>
                        }
                        onClose={() => setStepsOpen(false)}
                      >
                        {stepsOpen && (
                          <ExerciseSteps
                            sql={result.sql}
                            datasetId={{ interview: exercise.id }}
                            schema={schema}
                          />
                        )}
                      </Dialog>
                    )}
                  </div>
                </section>
              </div>
            </div>
          </div>
        </section>
      </div>
    </main>
  );
}

import { type CSSProperties, type ReactNode, useEffect, useMemo, useRef, useState } from "react";
import { ReadOnlyCodeEditor } from "../ReadOnlyCodeEditor";
import { PracticeStatusIcon } from "../content/PracticeStatusIcon";
import { Verdict } from "../content/Verdict";
import { useContentLang } from "../content/lang";
import { ChalkGate } from "./ChalkGate";
import { PageActions, PageTitleRow } from "./PageActions";
import { WorkspaceSkeleton } from "./Skeleton";
import { fetchJsonCached, invalidateCache } from "./apiCache";
import { Inline } from "./bits";
import { type CanvasApi, type PlacedTable, SchemaCanvas, layout } from "./modeling/SchemaCanvas";
import { generateSqlDdl } from "./modeling/ddl";
import {
  type ModelingExercise as Exercise,
  type Report,
  grade,
  inLanguage,
  referenceTables,
} from "./modeling/grade";
import { modeled } from "./rewards";
import { hrefOf, navigate } from "./router";
import { ScenarioModelingStage } from "./scenarios/ScenarioModelingStage";
import { ScenarioHeaderLinks, useScenarioLoop } from "./scenarios/ScenarioRibbon";

import { END_TO_END_SCENARIOS, type EndToEndScenario } from "./scenarios/scenariosData";
import "./system/system.css";
import "./scenarios/scenarios.css";
import { loadDesign, rememberScenarioStage } from "./scenarios/scenarioContext";
import { markPassedItem, useUnifiedProgress } from "./unifiedProgress";
// The resize bar between the brief and the diagram is styled with the lessons' one; a
// lesson's CSS loads only with a lesson, so the page brings it itself.
import "../content/practice-editor.css";
import practiceCatalog from "./practice-data.json";
import { PremiumGate } from "./premium/Premium";
import "./practice.css";

/** Each exercise comes from the API when its page opens: modeling is Premium (spec 063), so
 *  the build carries none of it. 402: the viewer has no Premium; 404: no such exercise. */
const load = async (slug: string, fresh = false): Promise<Exercise | "premium" | null> => {
  const url = `/api/premium/modeling/${encodeURIComponent(slug)}`;
  try {
    return await fetchJsonCached<Exercise>(url, { fresh });
  } catch (err) {
    if ((err as { status?: number })?.status === 402) return "premium";
    return null;
  }
};

const LEVEL_NAMES: Record<string, string> = { Easy: "Easy", Medium: "Medium", Hard: "Hard" };
const library = hrefOf({ name: "practice", area: "modeling" });

/** A Data Modeling exercise on a page of its own: the brief on the left, the schema
 *  draft and its check on the right (spec 052). */
export function ModelingExercise({ slug }: { slug: string }) {
  const [exercise, setExercise] = useState<Exercise | "premium" | null | undefined>(undefined);
  // The same choice as the lessons' VI | EN (spec 060).
  const [lang] = useContentLang();
  const scenarioLoop = useScenarioLoop();
  const scenario = END_TO_END_SCENARIOS.find((item) => item.modeling.slug === slug);
  const catalogItem = practiceCatalog.modeling.find((item) => item.slug === slug);
  const [freeDesign, setFreeDesign] = useState(false);
  const guided = Boolean(scenario && !freeDesign);
  const loadedExercise = exercise && exercise !== "premium" ? exercise : null;
  const pageTitle = loadedExercise
    ? (lang === "en" && loadedExercise.en?.title) || loadedExercise.title
    : (lang === "en" ? catalogItem?.title_en || catalogItem?.title : catalogItem?.title) ||
      scenario?.modeling.title[lang] ||
      "Data modeling";
  const pageTopic = loadedExercise?.topic ?? catalogItem?.topic ?? scenario?.domain.en ?? "";
  useEffect(() => {
    let live = true;
    load(slug)
      .then((ex) => live && setExercise(ex))
      .catch(() => live && setExercise(null));
    return () => {
      live = false;
    };
  }, [slug]);
  useEffect(() => {
    if (loadedExercise || guided) {
      document.title = `Chalkline | ${pageTitle}`;
    }
  }, [loadedExercise, guided, pageTitle]);

  if (exercise === undefined && !guided) return <WorkspaceSkeleton />;
  if (exercise === "premium" && !guided) {
    return (
      <main className="ui page modeling-page">
        <PageTitleRow>
          <h1>Data modeling</h1>
          {scenario && (
            <button
              type="button"
              className="btn btn-small btn-quiet"
              onClick={() => setFreeDesign(false)}
            >
              {lang === "vi" ? "Canvas 9 bước" : "Guided canvas"}
            </button>
          )}
        </PageTitleRow>
        <PremiumGate what="exercise" />
      </main>
    );
  }
  if (exercise === null && !guided) {
    return (
      <main className="ui page modeling-page">
        <div className="modeling-missing">
          <PageTitleRow>
            <h1>Exercise not found.</h1>
          </PageTitleRow>
          <a href={library}>Back to the exercise library</a>
        </div>
      </main>
    );
  }
  return (
    <main
      className={guided ? "ui page modeling-page sc-wb" : "ui page modeling-page"}
      data-stage={guided ? "modeling" : undefined}
    >
      {/* The head of a lesson's practice (and an interview problem): crumbs and title on
          the left; the brief's language and the way back on the right. */}
      <header
        className={guided ? "sc-wb-top flow-top ui modeling-head" : "unit-head ui modeling-head"}
      >
        <div className={guided ? "sc-wb-top-start" : "unit-title"}>
          <nav className="crumbs" aria-label="Breadcrumb">
            {scenarioLoop ? (
              <>
                <a
                  href={scenarioLoop.backHref}
                  onClick={() =>
                    rememberScenarioStage(scenarioLoop.scenario.id, scenarioLoop.backStage)
                  }
                >
                  {scenarioLoop.scenario.company}
                </a>
                <span aria-hidden="true">/</span>
                <span>{scenarioLoop.stageLabel[lang]}</span>
              </>
            ) : (
              <>
                <a href={library}>Data modeling</a>
                <span aria-hidden="true">/</span>
                <span>{pageTopic}</span>
              </>
            )}
          </nav>
          <div className="workspace-title-row">
            <PageActions placement="toolbar" />
            <h1>{pageTitle}</h1>
          </div>
        </div>
        <div className={guided ? "sc-wb-top-end" : "shell-heading-end"}>
          <nav className="unit-back" aria-label="Library">
            {scenario && (
              <button
                type="button"
                className="btn btn-small btn-quiet"
                onClick={() => setFreeDesign(!freeDesign)}
              >
                {freeDesign
                  ? lang === "vi"
                    ? "Canvas 9 bước"
                    : "Guided canvas"
                  : lang === "vi"
                    ? "Tự thiết kế"
                    : "Free design"}
              </button>
            )}
            {scenarioLoop && !guided ? (
              <ScenarioHeaderLinks match={scenarioLoop} />
            ) : (
              <a className="btn btn-quiet btn-small" href={library}>
                ← Library
              </a>
            )}
          </nav>
          <PageActions placement="account" />
        </div>
      </header>
      {guided && scenario ? (
        <GuidedWorkspace scenario={scenario} lang={lang} />
      ) : loadedExercise ? (
        <Workspace
          exercise={loadedExercise}
          lang={lang}
          key={loadedExercise.slug}
          onUnlocked={() => {
            invalidateCache(`/api/premium/modeling/${encodeURIComponent(slug)}`);
            void load(slug, true).then((ex) => ex && setExercise(ex));
          }}
        />
      ) : (
        <WorkspaceSkeleton />
      )}
    </main>
  );
}

function GuidedWorkspace({ scenario, lang }: { scenario: EndToEndScenario; lang: Lang }) {
  const { mark, isDone } = useUnifiedProgress();
  const [design] = useState(() => loadDesign(scenario));
  const openStage = (stage: "history" | "coding") => {
    rememberScenarioStage(scenario.id, stage);
    navigate(hrefOf({ name: "practice", area: "scenarios", item: scenario.id }));
  };
  return (
    <div className="sc-wb-main">
      <ScenarioModelingStage
        scenario={scenario}
        lang={lang}
        passedAlready={isDone("modeling", scenario.modeling.slug)}
        designAnswers={design.answers}
        onOpenDesignHistory={() => openStage("history")}
        onPass={() => mark("modeling", scenario.modeling.slug)}
        onNextStage={() => openStage("coding")}
      />
    </div>
  );
}

type Lang = "vi" | "en";
const SHARE_KEY = "chalkline_modeling_brief_share";
function readShare(): number {
  try {
    const value = Number(localStorage.getItem(SHARE_KEY));
    return value >= 0.2 && value <= 0.6 ? value : 0.3;
  } catch {
    return 0.3;
  }
}
const WORDS = {
  // The labels are English in both (spec 056); the switch changes only the brief's text.
  vi: {
    context: "Context",
    clarify: "To clarify",
    constraints: "Constraints",
    hint: "Hint",
    solution: "Solution",
    reference: "Reference schema",
    alternatives: "Alternative approaches",
  },
  en: {
    context: "Context",
    clarify: "To clarify",
    constraints: "Constraints",
    hint: "Hint",
    solution: "Solution",
    reference: "Reference schema",
    alternatives: "Alternative approaches",
  },
} as const;

const MODEL_SCORE_KEY = (slug: string) => `chalkline_modeling_score_${slug}`;

function saveRubricScore(
  slug: string,
  payload: {
    score: number;
    bonusEarned: number;
    passed: boolean;
    tables: number;
    links: number;
  } | null,
) {
  try {
    if (payload) localStorage.setItem(MODEL_SCORE_KEY(slug), JSON.stringify(payload));
    else localStorage.removeItem(MODEL_SCORE_KEY(slug));
  } catch {
    // Ignore storage errors.
  }
}

/** Embeddable Data Modeling Canvas + 100-point rubric for inline End-to-End Scenarios. */
export function EmbeddedModelingWorkspace({
  slug,
  extraBriefTop,
}: {
  slug: string;
  extraBriefTop?: ReactNode;
}) {
  const [exercise, setExercise] = useState<Exercise | "premium" | null | undefined>(undefined);
  const [lang] = useContentLang();
  useEffect(() => {
    let live = true;
    load(slug)
      .then((ex) => live && setExercise(ex))
      .catch(() => live && setExercise(null));
    return () => {
      live = false;
    };
  }, [slug]);
  if (exercise === undefined) return <WorkspaceSkeleton />;
  if (exercise === "premium") {
    return (
      <div className="sc-embed-state">
        <PremiumGate what="exercise" />
      </div>
    );
  }
  if (exercise === null) {
    return (
      <div className="sc-embed-state">
        <p>Exercise not found.</p>
      </div>
    );
  }
  return (
    <div className="modeling-page page sc-embedded-mw">
      <Workspace
        exercise={exercise}
        lang={lang}
        key={exercise.slug}
        extraBriefTop={extraBriefTop}
        onUnlocked={() => {
          invalidateCache(`/api/premium/modeling/${encodeURIComponent(slug)}`);
          void load(slug, true).then((ex) => ex && setExercise(ex));
        }}
      />
    </div>
  );
}

/** The brief, in the SQL exercises' manner (labelled parts, folded hints and answer), in
 *  Vietnamese or in LeetData's English. */
function Brief({
  exercise,
  lang,
  onUnlocked,
  extraBriefTop,
}: {
  exercise: Exercise;
  lang: Lang;
  onUnlocked: () => void;
  extraBriefTop?: ReactNode;
}) {
  const en = lang === "en" ? exercise.en : undefined;
  const w = WORDS[en ? "en" : "vi"];
  // The scenario and the editorial open with a heading the page already shows.
  const scenario = (en?.scenario ?? exercise.scenario).replace(/^## .*\n+/, "");
  const editorial = (en?.editorial ?? exercise.editorial ?? "").replace(/^## .*\n+/, "");
  const constraints = en?.constraints ?? exercise.constraints;
  const hints = en?.hints ?? exercise.hints;
  const alternatives = en?.alternatives ?? exercise.alternatives ?? [];
  return (
    <article className="mw-brief-body" lang={en ? "en" : "vi"}>
      {extraBriefTop}
      <section className="exercise-instructions">
        <strong className="exercise-label">{w.context}:</strong>
        <Markdown text={scenario} />
      </section>
      {!en && exercise.points.length > 0 && (
        <section className="exercise-instructions">
          <strong className="exercise-label">{w.clarify}:</strong>
          <ul>
            {exercise.points.map((p) => (
              <li key={p}>{p}</li>
            ))}
          </ul>
        </section>
      )}
      <section className="exercise-instructions">
        <strong className="exercise-label">{w.constraints}:</strong>
        <ul>
          {constraints.map((c) => (
            <li key={c}>
              <Inline text={c} />
            </li>
          ))}
        </ul>
      </section>
      <div className="exercise-hints">
        {hints.map((h, i) => (
          <details key={h}>
            <summary>
              {w.hint} {i + 1}
            </summary>
            <p>
              <Inline text={h} />
            </p>
          </details>
        ))}
        {exercise.solution_locked ? (
          // The answer stays on the server until chalk opens it (spec 065).
          <div className="mw-solution-gate">
            <ChalkGate
              item={`modeling-${exercise.slug}`}
              what="solution"
              label="Show solution"
              onOpen={onUnlocked}
            />
          </div>
        ) : (
          <details className="mw-solution">
            <summary>{w.solution}</summary>
            <Markdown text={editorial} />
            <strong className="exercise-label">{w.reference}:</strong>
            <div className="er-reference">
              <SchemaCanvas tables={layout(referenceTables(exercise), true)} readOnly />
            </div>
            {alternatives.length > 0 && (
              <>
                <strong className="exercise-label">{w.alternatives}:</strong>
                <dl className="modeling-alternatives">
                  {alternatives.map((alt) => (
                    <div key={alt.name}>
                      <dt>{alt.name}</dt>
                      <dd>
                        <Inline text={alt.description} />
                      </dd>
                      <dd className="modeling-tradeoff">
                        <Inline text={alt.tradeoff} />
                      </dd>
                    </div>
                  ))}
                </dl>
              </>
            )}
          </details>
        )}
      </div>
    </article>
  );
}

/** The exercises' Markdown: headings, lists, paragraphs, **bold**, `code` and fenced code. */
export function Markdown({ text }: { text: string }) {
  const out: ReactNode[] = [];
  const lines = text.split("\n");
  let para: string[] = [];
  let list: { ordered: boolean; items: string[] } | null = null;
  const flush = () => {
    if (para.length) {
      out.push(
        <p key={out.length}>
          <Inline text={para.join(" ")} />
        </p>,
      );
      para = [];
    }
    if (list) {
      const items = list.items.map((item) => (
        <li key={item}>
          <Inline text={item} />
        </li>
      ));
      out.push(
        list.ordered ? <ol key={out.length}>{items}</ol> : <ul key={out.length}>{items}</ul>,
      );
      list = null;
    }
  };
  for (let i = 0; i < lines.length; i++) {
    const line = lines[i];
    if (line.startsWith("```")) {
      flush();
      const code: string[] = [];
      for (i++; i < lines.length && !lines[i].startsWith("```"); i++) code.push(lines[i]);
      out.push(
        <pre key={out.length} className="modeling-code">
          <code>{code.join("\n")}</code>
        </pre>,
      );
      continue;
    }
    const heading = /^(#{2,4}) (.*)$/.exec(line);
    const item = /^\s*(-|\d+\.) (.*)$/.exec(line);
    if (heading) {
      flush();
      const Tag = heading[1].length === 2 ? "h3" : "h4";
      out.push(
        <Tag key={out.length}>
          <Inline text={heading[2]} />
        </Tag>,
      );
    } else if (item) {
      const ordered = item[1] !== "-";
      if (para.length || (list && list.ordered !== ordered)) flush();
      list ??= { ordered, items: [] };
      list.items.push(item[2]);
    } else if (line.trim() === "") {
      flush();
    } else {
      if (list) flush();
      para.push(line.trim());
    }
  }
  flush();
  return <div className="modeling-prose">{out}</div>;
}

const draftKey = (slug: string) => `chalkline_modeling_${slug}`;

function readDraft(slug: string): PlacedTable[] {
  try {
    const saved = JSON.parse(localStorage.getItem(draftKey(slug)) ?? "[]");
    return Array.isArray(saved) ? layout(saved) : [];
  } catch {
    return [];
  }
}

function saveDraft(slug: string, tables: PlacedTable[]) {
  try {
    if (tables.length) localStorage.setItem(draftKey(slug), JSON.stringify(tables));
    else localStorage.removeItem(draftKey(slug));
  } catch {
    // Not kept between visits when the browser refuses; the draft still works.
  }
}

/** The exercise as a workspace (spec 052), laid out as the SQL exercises are: one card,
 *  its bar with the diagram's tools, the brief on the left, the diagram on the right with
 *  its check and results under it. The draft is kept in this browser; a later edit marks
 *  the results old. */
function Workspace({
  exercise,
  lang,
  onUnlocked,
  extraBriefTop,
}: {
  exercise: Exercise;
  lang: Lang;
  onUnlocked: () => void;
  extraBriefTop?: ReactNode;
}) {
  const [tables, setTables] = useState<PlacedTable[]>(() => readDraft(exercise.slug));
  const [message, setMessage] = useState("");
  // The tables last checked; the report is drawn from them in the brief's language, so
  // switching VI | EN after a check rewords it without checking again.
  const [checked, setChecked] = useState<PlacedTable[] | null>(null);
  const worded = useMemo(() => inLanguage(exercise, lang), [exercise, lang]);
  const report = useMemo(
    () => (checked ? { report: grade(worded, checked), tables: checked } : null),
    [worded, checked],
  );
  const [open, setOpen] = useState(true);
  const [resultTab, setResultTab] = useState<"rubric" | "ddl">("rubric");
  const [ddlCopied, setDdlCopied] = useState(false);
  const [briefOpen, setBriefOpen] = useState(true);
  const api = useRef<CanvasApi | null>(null);
  const body = useRef<HTMLDivElement>(null);
  // The brief's share of the card's width, dragged as a lesson's is, and kept.
  const [briefShare, setBriefShare] = useState(readShare);
  const resize = (value: number) => {
    const clamped = Math.min(0.6, Math.max(0.2, value));
    setBriefShare(clamped);
    try {
      localStorage.setItem(SHARE_KEY, String(clamped));
    } catch {
      // Kept for this visit only.
    }
  };

  const change = (next: PlacedTable[], note?: string) => {
    setTables(next);
    saveDraft(exercise.slug, next);
    if (note) setMessage(note);
  };
  // Only what the schema is changes the check; moving a table does not.
  const shape = (list: PlacedTable[]) => JSON.stringify(list.map(({ x: _x, y: _y, ...t }) => t));
  const stale = report !== null && shape(report.tables) !== shape(tables);
  const status = useMemo(() => {
    const marks = new Map<string, "ok" | "partial">();
    if (!report || stale) return marks;
    for (const e of report.report.entities)
      if (e.table) marks.set(e.table, e.status === "ok" ? "ok" : "partial");
    return marks;
  }, [report, stale]);

  const links = tables.reduce((n, t) => n + t.columns.filter((c) => c.ref).length, 0);
  const rubric = report ? report.report.rubric : null;
  const ddlText = useMemo(() => generateSqlDdl(tables), [tables]);

  function check() {
    setChecked(tables);
    setOpen(true);
    setResultTab("rubric");
    const nextReport = grade(worded, tables);
    saveRubricScore(exercise.slug, {
      score: nextReport.rubric.score,
      bonusEarned: nextReport.rubric.bonusEarned,
      passed: nextReport.rubric.passed,
      tables: tables.length,
      links,
    });
  }
  function clearAll() {
    if (tables.length && !window.confirm("Delete every table of this draft?")) return;
    change([], "The draft is empty.");
    setChecked(null);
    saveRubricScore(exercise.slug, null);
  }
  // A draft that passes the 100-point rubric (>= 80, all entities matched, valid PKs/FKs) counts once.
  const told = useRef(false);
  useEffect(() => {
    if (told.current || !rubric || stale || !rubric.passed) return;
    told.current = true;
    markPassedItem(`modeling:${exercise.slug}`);
    void modeled(exercise.slug);
  }, [rubric, stale, exercise.slug]);

  return (
    <section className={`mw${briefOpen ? "" : " brief-closed"}`} aria-labelledby="mw-title">
      <header className="mw-bar">
        <div className="mw-head">
          <h2 id="mw-title" className="visually-hidden">
            {exercise.title}
          </h2>
          <strong className="mw-bar-title">Schema</strong>
          <span className={`exercise-tag level-${exercise.level.toLowerCase()}`}>
            {LEVEL_NAMES[exercise.level] ?? exercise.level}
          </span>
          <span className="mw-topic">{exercise.domain}</span>
        </div>
        <div className="mw-tools" role="toolbar" aria-label="Diagram tools">
          <span className="mw-count">
            {tables.length} {tables.length === 1 ? "table" : "tables"}, {links}{" "}
            {links === 1 ? "link" : "links"}
          </span>
          <button type="button" className="mw-tool" onClick={() => api.current?.addTable()}>
            Add table
          </button>
          <button
            type="button"
            className="mw-tool"
            onClick={() => api.current?.arrange()}
            disabled={tables.length < 2}
          >
            Auto layout
          </button>
          <button type="button" className="mw-tool" onClick={() => setBriefOpen(!briefOpen)}>
            {briefOpen ? "Hide brief" : "Show brief"}
          </button>
          {tables.length > 0 && (
            <button type="button" className="mw-tool" onClick={clearAll}>
              Clear
            </button>
          )}
        </div>
      </header>
      <div
        className="mw-body"
        ref={body}
        style={{ "--brief-share": `${briefShare * 100}%` } as CSSProperties}
      >
        <div className="mw-brief" hidden={!briefOpen}>
          <Brief
            exercise={exercise}
            lang={lang}
            onUnlocked={onUnlocked}
            extraBriefTop={extraBriefTop}
          />
        </div>
        {briefOpen && (
          <div
            className="exercise-width-split"
            role="separator"
            aria-orientation="vertical"
            aria-label="Resize brief and diagram"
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
              const box = body.current?.getBoundingClientRect();
              if (!box || !e.currentTarget.hasPointerCapture(e.pointerId)) return;
              resize((e.clientX - box.left) / box.width);
            }}
            onKeyDown={(e) => {
              if (e.key === "ArrowLeft" || e.key === "ArrowRight") {
                e.preventDefault();
                resize(briefShare + (e.key === "ArrowLeft" ? -0.025 : 0.025));
              }
            }}
          />
        )}
        <div className="mw-main">
          <div className="mw-canvas">
            <SchemaCanvas tables={tables} onChange={change} status={status} api={api} />
          </div>
          <div className="mw-run">
            <p className="mw-legend">
              <span>
                <b className="er-tag er-pk on">PK</b> click the tag to set the primary key
              </span>
              <span>
                <b className="er-tag er-fk">FK</b> name a column like another table's PK (e.g.
                customer_id) to link it, or pick the FK
              </span>
            </p>
            <output className="mw-message" aria-live="polite">
              {message}
            </output>
            <button
              type="button"
              className="btn btn-primary btn-small mw-check"
              onClick={check}
              disabled={tables.length === 0}
            >
              Check
            </button>
          </div>
          {report && rubric && (
            <section className={`mw-results${open ? " open" : ""}`} aria-label="Results">
              <div className="mw-results-head">
                <button
                  type="button"
                  className="mw-results-summary"
                  aria-expanded={open}
                  onClick={() => setOpen(!open)}
                >
                  <span>Results</span>
                  <Verdict
                    status={rubric.passed ? "correct" : "incorrect"}
                    label={
                      rubric.passed
                        ? `Passed · ${rubric.score}/100`
                        : `${rubric.score}/100 · Pass ≥ ${rubric.passScore}`
                    }
                  />
                  {rubric.bonusEarned > 0 && (
                    <span className="mw-bonus-pill">+{rubric.bonusEarned} bonus</span>
                  )}
                  {stale && <em>The diagram changed. Check again.</em>}
                </button>
                {open && (
                  <div className="mw-results-tabs" role="tablist" aria-label="Report views">
                    <button
                      type="button"
                      role="tab"
                      aria-selected={resultTab === "rubric"}
                      onClick={() => setResultTab("rubric")}
                    >
                      {lang === "vi" ? "Bảng điểm" : "Rubric"}
                    </button>
                    <button
                      type="button"
                      role="tab"
                      aria-selected={resultTab === "ddl"}
                      onClick={() => setResultTab("ddl")}
                    >
                      SQL DDL ({tables.length})
                    </button>
                  </div>
                )}
                <button type="button" className="mw-results-toggle" onClick={() => setOpen(!open)}>
                  {open ? "Hide" : "Show"}
                </button>
              </div>
              {open &&
                (resultTab === "rubric" ? (
                  <ReportView report={report.report} stale={stale} lang={lang} />
                ) : (
                  <div className="mw-ddl-view">
                    <div className="mw-ddl-bar">
                      <span className="meta">
                        {lang === "vi"
                          ? "DDL tự sinh theo thứ tự khóa ngoại (Dim trước Fact)."
                          : "Generated topologically (referenced tables before facts/links)."}
                      </span>
                      <button
                        type="button"
                        className="btn btn-small"
                        onClick={() => {
                          void navigator.clipboard?.writeText(ddlText).then(() => {
                            setDdlCopied(true);
                            window.setTimeout(() => setDdlCopied(false), 1800);
                          });
                        }}
                      >
                        {ddlCopied ? "Copied" : "Copy DDL"}
                      </button>
                    </div>
                    <ReadOnlyCodeEditor code={ddlText} language="sql" />
                  </div>
                ))}
            </section>
          )}
        </div>
      </div>
    </section>
  );
}

const STATUS = {
  ok: { icon: "correct", label: "Passed" },
  partial: { icon: "unavailable", label: "Partial" },
  missing: { icon: "incorrect", label: "Missing" },
} as const;

function Mark({ status }: { status: keyof typeof STATUS }) {
  return (
    <span className={`modeling-mark ${status}`}>
      <PracticeStatusIcon state={STATUS[status].icon} />
      {STATUS[status].label}
    </span>
  );
}

const RUBRIC_LABELS = {
  vi: {
    entities: "Bảng & cột cốt lõi",
    relationships: "Khóa chính & quan hệ FK",
    queries: "Đường nối câu hỏi nghiệp vụ",
    hygiene: "Kiểu dữ liệu & Anti-pattern",
  },
  en: {
    entities: "Entities & columns",
    relationships: "Keys & FK relationships",
    queries: "Business query join-paths",
    hygiene: "Data types & anti-patterns",
  },
} as const;

function ReportView({
  report,
  stale,
  lang,
}: {
  report: Report;
  stale: boolean;
  lang: Lang;
}) {
  const { rubric } = report;
  const [ticked, setTicked] = useState<Set<string>>(new Set());
  const autoBonuses = report.bonus.filter((b) => b.auto);
  const labels = RUBRIC_LABELS[lang];
  const checks = (title: string, items: Report["relationships"]) =>
    items.length > 0 && (
      <section>
        <h3>{title}</h3>
        <ul>
          {items.map((c) => (
            <li key={c.id}>
              <Mark status={c.ok ? "ok" : "missing"} />
              <span>
                <Inline text={c.text} />
                {c.detail && <small>{c.detail}</small>}
              </span>
            </li>
          ))}
        </ul>
      </section>
    );
  return (
    <div className={`modeling-report${stale ? " stale" : ""}`}>
      <table className="mw-rubric-table" aria-label="Rubric breakdown">
        <tbody>
          {rubric.breakdown.map((row) => (
            <tr key={row.id}>
              <th scope="row">{labels[row.id]}</th>
              <td className="mw-rubric-track-cell">
                <span className="mw-rubric-track">
                  <span
                    className={`mw-rubric-fill${row.earned === row.max ? " is-full" : ""}`}
                    style={{ width: `${row.max ? (100 * row.earned) / row.max : 0}%` }}
                  />
                </span>
              </td>
              <td className="mw-rubric-pts">
                {row.earned}/{row.max}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      <section>
        <h3>Expected tables</h3>
        <ul>
          {report.entities.map((e) => (
            <li key={e.role}>
              <Mark status={e.status} />
              <span>
                <code>{e.table ?? e.role}</code> <Inline text={e.description} />
                {e.status === "missing" && <small>No table plays the {e.role} role yet.</small>}
                {e.status === "partial" && (
                  <small>
                    {e.missingColumns.length > 0 &&
                      `Missing columns: ${e.missingColumns.join(", ")}. `}
                    {e.foreignKeys.have < e.foreignKeys.need &&
                      `Needs at least ${e.foreignKeys.need} foreign keys, has ${e.foreignKeys.have}.`}
                  </small>
                )}
              </span>
            </li>
          ))}
        </ul>
      </section>
      {checks("Relationships", report.relationships)}
      {checks("Business questions", report.questions)}
      {checks("Structure & Anti-patterns", report.automatic)}
      {rubric.typeWarnings.length > 0 && (
        <section>
          <h3>Data type warnings</h3>
          <ul>
            {rubric.typeWarnings.map((w) => (
              <li key={w}>
                <Mark status="partial" />
                <span>{w}</span>
              </li>
            ))}
          </ul>
        </section>
      )}
      {autoBonuses.length > 0 && (
        <section>
          <h3>Bonus points ({rubric.bonusEarned} earned)</h3>
          <ul>
            {autoBonuses.map((b) => (
              <li key={b.id}>
                <Mark status={b.earned ? "ok" : "partial"} />
                <span>
                  <Inline text={b.text} />
                  <small>
                    {b.earned ? `+${b.points} pts earned` : `Optional (+${b.points} pts)`}
                  </small>
                </span>
              </li>
            ))}
          </ul>
        </section>
      )}
      {report.selfCheck.length > 0 && (
        <fieldset className="modeling-self">
          <legend>Self-check (manual review)</legend>
          {report.selfCheck.map((s) => (
            <label key={s.id}>
              <input
                type="checkbox"
                checked={ticked.has(s.id)}
                onChange={() => {
                  const next = new Set(ticked);
                  if (!next.delete(s.id)) next.add(s.id);
                  setTicked(next);
                }}
              />
              <span>
                {s.kind === "anti" ? "Avoid: " : "Bonus: "}
                <Inline text={s.text} />
              </span>
            </label>
          ))}
        </fieldset>
      )}
    </div>
  );
}

import { useEffect, useState } from "react";
import { useContentLang } from "../../content/lang";
import { PageActions } from "../PageActions";
import { hrefOf } from "../router";
import { LEVEL_CLASS } from "../system/Notes";
import "../system/system.css";
import { useUnifiedProgress } from "../unifiedProgress";
import {
  type ScenarioStageId,
  consumeScenarioStage,
  rememberActiveScenario,
} from "./scenarioContext";
import { END_TO_END_SCENARIOS, type EndToEndScenario } from "./scenariosData";
import "./scenarios.css";

const RUBRIC_STORAGE_KEY = "chalkline.scenarioQaRubric";
const MODEL_DRAFT_STORAGE_KEY = "chalkline.scenarioModelDraft";

interface ModelDraft {
  grain: string;
  tables: string;
}

function readRubricScores(): Record<string, number[]> {
  try {
    const raw = localStorage.getItem(RUBRIC_STORAGE_KEY);
    if (!raw) return {};
    const parsed: unknown = JSON.parse(raw);
    return parsed && typeof parsed === "object" ? (parsed as Record<string, number[]>) : {};
  } catch {
    return {};
  }
}

function saveRubricScore(qaId: string, indices: number[]): Record<string, number[]> {
  const next = { ...readRubricScores(), [qaId]: indices };
  try {
    localStorage.setItem(RUBRIC_STORAGE_KEY, JSON.stringify(next));
  } catch {
    // Ignore storage errors.
  }
  return next;
}

function readModelDraft(scenarioId: string): ModelDraft {
  try {
    const raw = localStorage.getItem(MODEL_DRAFT_STORAGE_KEY);
    if (!raw) return { grain: "", tables: "" };
    const parsed = JSON.parse(raw) as Record<string, ModelDraft>;
    return parsed[scenarioId] ?? { grain: "", tables: "" };
  } catch {
    return { grain: "", tables: "" };
  }
}

function saveModelDraft(scenarioId: string, draft: ModelDraft): void {
  try {
    const raw = localStorage.getItem(MODEL_DRAFT_STORAGE_KEY);
    const prev = raw ? (JSON.parse(raw) as Record<string, ModelDraft>) : {};
    localStorage.setItem(MODEL_DRAFT_STORAGE_KEY, JSON.stringify({ ...prev, [scenarioId]: draft }));
  } catch {
    // Ignore storage errors.
  }
}

function sourceKindTag(tableName: string): string {
  if (tableName.startsWith("master_")) return "MASTER";
  if (tableName.startsWith("raw_")) return "RAW LOG";
  if (tableName.startsWith("app_")) return "APP DB";
  return "OLTP";
}

function scenarioStats(
  scenario: EndToEndScenario,
  isDone: ReturnType<typeof useUnifiedProgress>["isDone"],
) {
  const designDone = scenario.designDecisions.filter((d) => isDone("scenario-design", d.id)).length;
  const designTotal = scenario.designDecisions.length;

  const modelingDone = isDone("modeling", scenario.modeling.slug) ? 1 : 0;
  const modelingTotal = 1;

  const codingDone = scenario.queries.filter((q) => isDone("interview", q.id)).length;
  const codingTotal = scenario.queries.length;

  const qaDone = scenario.qa.filter((q) => isDone("qa", q.id)).length;
  const qaTotal = scenario.qa.length;

  return {
    done: designDone + modelingDone + codingDone + qaDone,
    total: designTotal + modelingTotal + codingTotal + qaTotal,
    stages: [
      { id: "design" as ScenarioStageId, done: designDone, total: designTotal },
      { id: "modeling" as ScenarioStageId, done: modelingDone, total: modelingTotal },
      { id: "coding" as ScenarioStageId, done: codingDone, total: codingTotal },
      { id: "qa" as ScenarioStageId, done: qaDone, total: qaTotal },
    ],
  };
}

export default function ScenariosPage({ scenarioId }: { scenarioId?: string }) {
  const [lang] = useContentLang();
  const { isDone, mark } = useUnifiedProgress();
  const selected = scenarioId ? END_TO_END_SCENARIOS.find((s) => s.id === scenarioId) : null;

  if (selected) {
    return <ScenarioWorkspace scenario={selected} isDone={isDone} mark={mark} />;
  }

  const allStats = END_TO_END_SCENARIOS.map((s) => ({
    scenario: s,
    stats: scenarioStats(s, isDone),
  }));
  const grandDone = allStats.reduce((sum, x) => sum + x.stats.done, 0);
  const grandTotal = allStats.reduce((sum, x) => sum + x.stats.total, 0);

  const stageShort: Record<ScenarioStageId, string> = {
    design: "Design",
    modeling: "Model",
    coding: "SQL",
    qa: "Q&A",
  };

  return (
    <main className="ui page sc-page">
      <header className="sc-top-bar">
        <div className="sc-title-wrap">
          <p className="sc-eyebrow">
            <span>FULL-LOOP · INTERVIEW SIMULATOR</span>
            <span className="sc-featured-pill">Featured</span>
          </p>
          <h1>End-to-End Scenarios</h1>
          <p className="sc-lead">
            {lang === "vi"
              ? "Mỗi bài toán mô phỏng trọn vẹn 1 vòng phỏng vấn Data Engineer thực tế: bắt đầu từ dữ liệu nguồn OLTP / Master Data → Chốt kiến trúc → Tự thiết kế Schema từ trang trắng → Viết SQL/PySpark → Phản biện nhanh."
              : "Each scenario simulates a real Data Engineer interview loop: start from raw OLTP / Master Data → System Design → Design the Schema from scratch → SQL/PySpark → Self-Check Q&A."}
          </p>
        </div>
        <PageActions />
      </header>

      <div className="sc-summary-strip">
        <div className="sc-summary-flow">
          <span>01 System Design</span>
          <span className="sc-summary-sep" aria-hidden="true">
            →
          </span>
          <span>02 Data Modeling</span>
          <span className="sc-summary-sep" aria-hidden="true">
            →
          </span>
          <span>03 SQL / PySpark</span>
          <span className="sc-summary-sep" aria-hidden="true">
            →
          </span>
          <span>04 {lang === "vi" ? "Phản biện" : "Defense Q&A"}</span>
        </div>
        <span className="sc-summary-progress">
          <span className="sc-bar" aria-hidden="true">
            <span style={{ width: `${grandTotal ? (100 * grandDone) / grandTotal : 0}%` }} />
          </span>
          <strong>
            {grandDone}/{grandTotal}
          </strong>{" "}
          {lang === "vi" ? "mục hoàn thành" : "tasks completed"}
        </span>
      </div>

      <section className="sc-grid" aria-label="End-to-End Scenarios">
        {allStats.map(({ scenario, stats }) => {
          const pct = stats.total ? Math.round((100 * stats.done) / stats.total) : 0;
          return (
            <a
              key={scenario.id}
              className="sc-card"
              href={hrefOf({ name: "practice", area: "scenarios", item: scenario.id })}
              onClick={() => rememberActiveScenario(scenario.id)}
            >
              <div className="sc-card-head">
                <span className="sc-domain">
                  {scenario.company} · {scenario.domain[lang]}
                </span>
                <span className="sc-meta">
                  <span className={`sys-q-level ${LEVEL_CLASS[scenario.level]}`}>
                    {scenario.level}
                  </span>
                  <span>
                    ~{scenario.minutes} {lang === "vi" ? "phút" : "min"}
                  </span>
                </span>
              </div>

              <h2>{scenario.title[lang]}</h2>
              <p className="sc-card-desc">{scenario.summary[lang]}</p>

              <div className="sc-source-strip">
                <span className="sc-source-strip-label">
                  {lang === "vi" ? "Bảng nguồn OLTP / Master:" : "Raw OLTP / Master sources:"}
                </span>
                <div className="sc-tags">
                  {scenario.sourceTables.map((t) => (
                    <span key={t.name} className="sc-tag">
                      {t.name}
                    </span>
                  ))}
                </div>
              </div>

              <div className="sc-card-pipe" aria-label="Stage progress">
                {stats.stages.map((s, idx) => {
                  const complete = s.total > 0 && s.done === s.total;
                  const started = s.done > 0 && !complete;
                  return (
                    <span
                      key={s.id}
                      className={`sc-pipe-cell${complete ? " is-done" : started ? " is-partial" : ""}`}
                    >
                      <span className="sc-pipe-idx">{complete ? "✓" : `0${idx + 1}`}</span>
                      <span className="sc-pipe-name">{stageShort[s.id]}</span>
                      <small>
                        {s.done}/{s.total}
                      </small>
                    </span>
                  );
                })}
              </div>

              <div className="sc-card-foot">
                <span className="sc-bar" aria-hidden="true">
                  <span style={{ width: `${pct}%` }} />
                </span>
                <span className="sc-card-count">
                  {stats.done}/{stats.total}
                </span>
                <span className="sc-card-go" aria-hidden="true">
                  {stats.done > 0
                    ? lang === "vi"
                      ? "Tiếp tục vòng →"
                      : "Continue loop →"
                    : lang === "vi"
                      ? "Bắt đầu vòng →"
                      : "Start loop →"}
                </span>
              </div>
            </a>
          );
        })}
      </section>
    </main>
  );
}

type LeftTab = "brief" | "sources";

/** Viewport-fitted 2-column Full-Loop Studio aligned with Chalkline's Midnight workspace. */
function ScenarioWorkspace({
  scenario,
  isDone,
  mark,
}: {
  scenario: EndToEndScenario;
  isDone: ReturnType<typeof useUnifiedProgress>["isDone"];
  mark: ReturnType<typeof useUnifiedProgress>["mark"];
}) {
  const [lang] = useContentLang();
  const [stage, setStage] = useState<ScenarioStageId>(
    () => consumeScenarioStage(scenario.id) ?? "design",
  );
  // Left pane switches automatically to OLTP/Master Source Explorer on Stage 2 (Modeling).
  const [leftTab, setLeftTab] = useState<LeftTab>(() =>
    stage === "modeling" ? "sources" : "brief",
  );
  const [sampleTab, setSampleTab] = useState<string>(scenario.sourceTables[0].name);

  // Stage 1 (System Design) single-decision stepper state.
  const [designAt, setDesignAt] = useState(0);
  const [designAnswers, setDesignAnswers] = useState<(number | null)[]>(() =>
    scenario.designDecisions.map(() => null),
  );
  const [designGraded, setDesignGraded] = useState(false);

  // Stage 2 (Data Modeling) freeform whiteboard scratchpad (persisted locally).
  const [modelDraft, setModelDraft] = useState<ModelDraft>(() => readModelDraft(scenario.id));

  // Stage 4 (Self-Check Q&A) single-question stepper state.
  const [qaAt, setQaAt] = useState(0);
  const [qaRevealed, setQaRevealed] = useState<Record<string, boolean>>({});
  const [qaDrafts, setQaDrafts] = useState<Record<string, string>>({});
  const [rubricScores, setRubricScores] = useState<Record<string, number[]>>(readRubricScores);

  const selectStage = (nextStage: ScenarioStageId) => {
    setStage(nextStage);
    setLeftTab(nextStage === "modeling" ? "sources" : "brief");
  };

  useEffect(() => {
    rememberActiveScenario(scenario.id);
    const staged = consumeScenarioStage(scenario.id);
    const initialStage = staged ?? "design";
    if (staged) setStage(staged);
    setLeftTab(initialStage === "modeling" ? "sources" : "brief");
    setSampleTab(scenario.sourceTables[0].name);
    setDesignAt(0);
    setDesignAnswers(scenario.designDecisions.map(() => null));
    setDesignGraded(false);
    setModelDraft(readModelDraft(scenario.id));
    setQaAt(0);
    setQaRevealed({});
    setQaDrafts({});
  }, [scenario.id, scenario.designDecisions, scenario.sourceTables]);

  const updateModelDraft = (patch: Partial<ModelDraft>) => {
    setModelDraft((prev) => {
      const next = { ...prev, ...patch };
      saveModelDraft(scenario.id, next);
      return next;
    });
  };

  const stats = scenarioStats(scenario, isDone);
  const scenarioIndex = END_TO_END_SCENARIOS.findIndex((s) => s.id === scenario.id);
  const nextScenario = END_TO_END_SCENARIOS[(scenarioIndex + 1) % END_TO_END_SCENARIOS.length];
  const activeTable =
    scenario.sourceTables.find((t) => t.name === sampleTab) ?? scenario.sourceTables[0];

  const designCorrectCount = scenario.designDecisions.filter(
    (d, i) => designAnswers[i] === d.correct,
  ).length;
  const designScorePct = Math.round(
    (100 * designCorrectCount) / Math.max(1, scenario.designDecisions.length),
  );

  const submitDesign = () => {
    setDesignGraded(true);
    setDesignAt(0);
    setLeftTab("brief");
    for (let i = 0; i < scenario.designDecisions.length; i++) {
      if (designAnswers[i] === scenario.designDecisions[i].correct) {
        mark("scenario-design", scenario.designDecisions[i].id);
      }
    }
  };

  const resetDesign = () => {
    setDesignGraded(false);
    setDesignAnswers(scenario.designDecisions.map(() => null));
    setDesignAt(0);
  };

  const currentDecision = scenario.designDecisions[designAt];
  const modelingPassed = isDone("modeling", scenario.modeling.slug);
  const hasDraft = Boolean(modelDraft.grain.trim() || modelDraft.tables.trim());

  const currentQa = scenario.qa[qaAt];
  const currentQaChecked = rubricScores[currentQa.id] ?? [];
  const currentQaDone = isDone("qa", currentQa.id);
  const currentQaRevealed = Boolean(qaRevealed[currentQa.id] || currentQaDone);

  const toggleQaPoint = (qaId: string, ptIdx: number) => {
    const prev = rubricScores[qaId] ?? [];
    const next = prev.includes(ptIdx) ? prev.filter((x) => x !== ptIdx) : [...prev, ptIdx];
    setRubricScores(saveRubricScore(qaId, next));
  };

  const confirmCurrentQa = () => {
    setRubricScores(saveRubricScore(currentQa.id, currentQaChecked));
    mark("qa", currentQa.id);
    if (qaAt < scenario.qa.length - 1) setQaAt(qaAt + 1);
  };

  const stageItems: { id: ScenarioStageId; label: string; sub: string }[] = [
    {
      id: "design",
      label: "System Design",
      sub: lang === "vi" ? "Kiến trúc & SLA" : "Architecture & SLA",
    },
    {
      id: "modeling",
      label: "Data Modeling",
      sub: lang === "vi" ? "Tự thiết kế Schema" : "Blank-Canvas Design",
    },
    {
      id: "coding",
      label: "SQL / PySpark",
      sub: lang === "vi" ? "Truy vấn thực chiến" : "Hands-on Queries",
    },
    {
      id: "qa",
      label: lang === "vi" ? "Phản biện nhanh" : "Self-Check Q&A",
      sub: lang === "vi" ? "Bảo vệ thiết kế" : "Defend Trade-offs",
    },
  ];

  const qaPointsTotal = scenario.qa.reduce((sum, item) => sum + item.keyPoints[lang].length, 0);
  const qaPointsHit = scenario.qa.reduce(
    (sum, item) => sum + (rubricScores[item.id]?.length ?? 0),
    0,
  );
  const allDone = stats.done === stats.total;

  return (
    <main className="ui page sys-page sx-workspace">
      <div className="sx-ws-top">
        <PageActions placement="toolbar" />
        <a className="sx-ws-back" href={hrefOf({ name: "practice", area: "scenarios" })}>
          <span className="sx-glyph" aria-hidden="true">
            ‹
          </span>{" "}
          End-to-End Scenarios
        </a>
        <span className="sx-ws-count">
          {scenario.company} · {stats.done}/{stats.total} {lang === "vi" ? "xong" : "done"}
        </span>
        <PageActions placement="account" />
      </div>

      <article className="sys-q sys-case sys-ws sys-cw sc-cw" aria-labelledby="sc-ws-title">
        {/* Compact Studio Header */}
        <header className="sc-ws-head">
          <div className="sc-ws-head-main">
            <p className="sys-ws-meta">
              <span className={`sys-q-level ${LEVEL_CLASS[scenario.level]}`}>{scenario.level}</span>
              <span>Full-Loop · {scenario.company}</span>
              <span aria-hidden="true">·</span>
              <span>
                ~{scenario.minutes} {lang === "vi" ? "phút" : "min"}
              </span>
            </p>
            <h1 className="sys-ws-title" id="sc-ws-title">
              {scenario.title[lang]}
            </h1>
            <ol className="sc-ws-stack" aria-label="Architecture stack">
              {scenario.stack.map((tech) => (
                <li key={tech}>{tech}</li>
              ))}
            </ol>
          </div>
          <div className="sc-ws-head-kpi">
            <span className="sc-ws-kpi-val">{scenario.requirement.metrics[0]?.value}</span>
            <span className="sc-ws-kpi-sub">
              {stats.done}/{stats.total} {lang === "vi" ? "mục hoàn thành" : "tasks done"}
            </span>
          </div>
        </header>

        {/* 4-Stage Interactive Rail */}
        <nav className="sc-rail" aria-label="Scenario stages">
          {stageItems.map((st, idx) => {
            const stStat = stats.stages[idx];
            const complete = stStat.total > 0 && stStat.done === stStat.total;
            const current = st.id === stage;
            const fillPct = stStat.total ? (100 * stStat.done) / stStat.total : 0;
            return (
              <button
                key={st.id}
                type="button"
                className={`sc-rail-tab${current ? " is-current" : ""}${complete ? " is-done" : ""}`}
                aria-current={current ? "step" : undefined}
                onClick={() => selectStage(st.id)}
              >
                <span className="sc-rail-badge" aria-hidden="true">
                  {complete ? "✓" : `0${idx + 1}`}
                </span>
                <span className="sc-rail-copy">
                  <strong>{st.label}</strong>
                  <small>{st.sub}</small>
                </span>
                <span className="sc-rail-count">
                  {stStat.done}/{stStat.total}
                </span>
                <span className="sc-rail-bar" aria-hidden="true">
                  <span style={{ width: `${fillPct}%` }} />
                </span>
              </button>
            );
          })}
        </nav>

        {/* Main 2-column Studio Body */}
        <div className="sys-cw-body sc-studio-body">
          {/* LEFT PANE: Segmented Brief / Raw OLTP Source Explorer */}
          <aside className="sys-cw-brief sc-left-pane">
            <div className="sc-left-tabs" role="tablist" aria-label="Workspace reference">
              <button
                type="button"
                role="tab"
                aria-selected={leftTab === "brief"}
                onClick={() => setLeftTab("brief")}
              >
                {lang === "vi" ? "Đề bài & SLA" : "Brief & SLA"}
              </button>
              <button
                type="button"
                role="tab"
                aria-selected={leftTab === "sources"}
                onClick={() => setLeftTab("sources")}
              >
                {lang === "vi"
                  ? `Bảng nguồn OLTP (${scenario.sourceTables.length})`
                  : `OLTP Sources (${scenario.sourceTables.length})`}
              </button>
            </div>

            {leftTab === "brief" ? (
              <div className="sc-left-content">
                <p className="sc-context-text">{scenario.requirement.context[lang]}</p>

                <div className="sc-kpi-grid">
                  {scenario.requirement.metrics.map((m) => (
                    <div key={m.value} className="sc-kpi-tile">
                      <small>{m.label[lang]}</small>
                      <strong>{m.value}</strong>
                    </div>
                  ))}
                </div>

                {/* Stage 1 graded rubric summary */}
                {stage === "design" && designGraded && (
                  <div className="sys-explained sc-left-block" aria-live="polite">
                    <p
                      className={`sys-verdict ${designCorrectCount === scenario.designDecisions.length ? "is-right" : "is-partly"}`}
                    >
                      <strong>
                        {designCorrectCount === scenario.designDecisions.length
                          ? lang === "vi"
                            ? "Đạt"
                            : "Passed"
                          : lang === "vi"
                            ? "Xem lại câu chưa đạt"
                            : "Review misses"}
                      </strong>
                      <span>{designScorePct}/100</span>
                    </p>
                    <table className="sys-rubric">
                      <tbody>
                        {scenario.designDecisions.map((d, i) => {
                          const ok = designAnswers[i] === d.correct;
                          return (
                            <tr key={d.id}>
                              <th scope="row">{d.stepLabel[lang]}</th>
                              <td>
                                <span
                                  className="sys-rubric-bar"
                                  style={{ width: ok ? "100%" : "0%" }}
                                />
                              </td>
                              <td className="sys-rubric-pts">{ok ? "1/1" : "0/1"}</td>
                            </tr>
                          );
                        })}
                      </tbody>
                    </table>
                    <div className="sc-left-note">
                      <h4>{lang === "vi" ? "Giải thích" : "Explanation"}</h4>
                      <p>{currentDecision.explanation[lang]}</p>
                      <h4>Trade-off</h4>
                      <p>{currentDecision.tradeoff[lang]}</p>
                    </div>
                  </div>
                )}

                {/* Overall 4-stage progress on Stage 4 */}
                {stage === "qa" && (
                  <div className="sc-left-block">
                    <h4 className="sc-mini-head">
                      {allDone
                        ? lang === "vi"
                          ? "✓ Hoàn thành trọn vòng"
                          : "✓ Full-Loop Complete"
                        : lang === "vi"
                          ? "Tiến độ 4 chặng"
                          : "4-Stage Progress"}
                    </h4>
                    <table className="sys-rubric">
                      <tbody>
                        {stageItems.map((st, i) => {
                          const s = stats.stages[i];
                          return (
                            <tr key={st.id}>
                              <th scope="row">{st.label}</th>
                              <td>
                                <span
                                  className="sys-rubric-bar"
                                  style={{ width: `${s.total ? (100 * s.done) / s.total : 0}%` }}
                                />
                              </td>
                              <td className="sys-rubric-pts">
                                {s.done}/{s.total}
                              </td>
                            </tr>
                          );
                        })}
                      </tbody>
                    </table>
                    {qaPointsTotal > 0 && (
                      <p className="sc-left-qa-pts">
                        {lang === "vi" ? "Ý chính phản biện đã đạt:" : "Rubric points hit:"}{" "}
                        <strong>
                          {qaPointsHit}/{qaPointsTotal}
                        </strong>
                      </p>
                    )}
                  </div>
                )}

                {/* Quick jump to raw OLTP source tables */}
                <button
                  type="button"
                  className="sc-source-peek-btn"
                  onClick={() => setLeftTab("sources")}
                >
                  <span>
                    {lang === "vi"
                      ? `Xem ${scenario.sourceTables.length} bảng nguồn OLTP / Master Data`
                      : `Inspect ${scenario.sourceTables.length} raw OLTP / Master tables`}
                  </span>
                  <span aria-hidden="true">→</span>
                </button>
              </div>
            ) : (
              <div className="sc-left-content sc-source-explorer">
                <p className="sc-source-hint">
                  {lang === "vi"
                    ? "Đây là dữ liệu gốc từ hệ thống nghiệp vụ (chưa chuẩn hóa thành Fact/Dim). Hãy soi các cột và mẫu dòng bên dưới để tự thiết kế mô hình."
                    : "Raw operational source tables (not yet modeled into Fact/Dim). Inspect columns and sample rows to design your own schema."}
                </p>

                <div className="sc-sample-tabs" role="tablist" aria-label="Source tables">
                  {scenario.sourceTables.map((t) => (
                    <button
                      key={t.name}
                      type="button"
                      role="tab"
                      aria-selected={activeTable.name === t.name}
                      onClick={() => setSampleTab(t.name)}
                    >
                      {t.name}
                    </button>
                  ))}
                </div>

                <div className="sc-table-card">
                  <div className="sc-table-card-head">
                    <code>{activeTable.name}</code>
                    <span className="sc-table-kind">{sourceKindTag(activeTable.name)}</span>
                  </div>
                  <p className="sc-sample-role">{activeTable.role[lang]}</p>

                  <div className="sc-col-chips" aria-label="Columns">
                    {activeTable.columns.map((c) => (
                      <span key={c} className="sc-col-chip">
                        {c}
                      </span>
                    ))}
                  </div>

                  <div className="sc-sample-table-wrap">
                    <table className="sc-sample-table">
                      <thead>
                        <tr>
                          {activeTable.columns.map((c) => (
                            <th key={c} scope="col">
                              {c}
                            </th>
                          ))}
                        </tr>
                      </thead>
                      <tbody>
                        {activeTable.rows.slice(0, 6).map((row, rIdx) => (
                          // biome-ignore lint/suspicious/noArrayIndexKey: static preview
                          <tr key={rIdx}>
                            {row.map((cell, cIdx) => (
                              // biome-ignore lint/suspicious/noArrayIndexKey: static preview
                              <td key={cIdx} className={cell === null ? "is-null" : undefined}>
                                {cell === null ? "NULL" : String(cell)}
                              </td>
                            ))}
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>
              </div>
            )}
          </aside>

          {/* RIGHT PANE: Stage-Specific Interactive Workbench */}
          <section className="sys-cw-decision sc-right-pane" aria-live="polite">
            {/* STAGE 1: SYSTEM DESIGN */}
            {stage === "design" && (
              <>
                <div className="sc-subpills" role="tablist" aria-label="Architecture decisions">
                  {scenario.designDecisions.map((d, idx) => {
                    const answered = designAnswers[idx] !== null;
                    const ok = designGraded && designAnswers[idx] === d.correct;
                    const miss = designGraded && designAnswers[idx] !== d.correct;
                    return (
                      <button
                        key={d.id}
                        type="button"
                        role="tab"
                        aria-selected={idx === designAt}
                        className={`sc-subpill${idx === designAt ? " is-active" : ""}${ok ? " is-ok" : miss ? " is-miss" : answered ? " is-picked" : ""}`}
                        onClick={() => setDesignAt(idx)}
                      >
                        {lang === "vi"
                          ? `Quyết định ${idx + 1}/${scenario.designDecisions.length}`
                          : `Decision ${idx + 1}/${scenario.designDecisions.length}`}
                      </button>
                    );
                  })}
                  {scenario.deepDesignLink && (
                    <a
                      className="sc-deep-link"
                      href={scenario.deepDesignLink.href}
                      onClick={() => rememberActiveScenario(scenario.id)}
                    >
                      {lang === "vi" ? "Case 5 bước mở rộng ↗" : "5-step deep case ↗"}
                    </a>
                  )}
                </div>

                <p className="sys-cw-kicker">
                  {currentDecision.stepLabel[lang]}
                  <span>{lang === "vi" ? "CHỌN MỘT PHƯƠNG ÁN" : "PICK ONE OPTION"}</span>
                </p>
                <p className="sys-cw-question">{currentDecision.prompt[lang]}</p>

                <ul className="sys-options">
                  {currentDecision.options.map((opt, optIdx) => {
                    const picked = designAnswers[designAt] === optIdx;
                    const isRight = optIdx === currentDecision.correct;
                    return (
                      <li key={opt.en}>
                        <button
                          type="button"
                          className={`sys-option${picked ? " is-picked" : ""}${designGraded ? (isRight ? " is-answer" : picked ? " is-miss" : "") : ""}`}
                          aria-pressed={picked}
                          disabled={designGraded}
                          onClick={() =>
                            setDesignAnswers((prev) =>
                              prev.map((v, i) => (i === designAt ? optIdx : v)),
                            )
                          }
                        >
                          <span className="sys-cw-mark" aria-hidden="true" />
                          <span className="sys-option-text">{opt[lang]}</span>
                        </button>
                        {designGraded && (picked || isRight) && (
                          <div className={`sys-why${isRight ? " is-answer" : ""}`}>
                            {picked && (
                              <span className="sys-why-pick">
                                {lang === "vi" ? "LỰA CHỌN CỦA BẠN" : "YOUR PICK"}
                              </span>
                            )}
                            <p>
                              {isRight
                                ? currentDecision.explanation[lang]
                                : lang === "vi"
                                  ? "Phương án này không đáp ứng đúng SLA/tính idempotent của bài toán."
                                  : "This option violates the scenario's SLA or idempotency requirements."}
                            </p>
                          </div>
                        )}
                      </li>
                    );
                  })}
                </ul>
              </>
            )}

            {/* STAGE 2: OPEN-ENDED DATA MODELING STUDIO (NO MULTIPLE CHOICE, NO SPOILERS) */}
            {stage === "modeling" && (
              <div className="sc-model-studio">
                <div className="sc-model-head">
                  <p className="sys-cw-kicker">
                    {lang === "vi"
                      ? "CHẶNG 2 / 4 · TỰ THIẾT KẾ DATA MODEL"
                      : "STAGE 2 / 4 · OPEN-ENDED DATA MODELING"}
                    <span className={modelingPassed ? "is-pass-text" : undefined}>
                      {modelingPassed
                        ? lang === "vi"
                          ? "✓ ĐÃ ĐẠT CANVAS"
                          : "✓ CANVAS PASSED"
                        : lang === "vi"
                          ? "TỰ TƯ DUY · TỪ TRANG TRẮNG"
                          : "BLANK-CANVAS DESIGN"}
                    </span>
                  </p>
                  <h2 className="sc-focused-title">{scenario.modeling.title[lang]}</h2>
                  <p className="sc-focused-desc">{scenario.modeling.note[lang]}</p>
                </div>

                {/* Business Questions & Source Constraints — zero table name spoilers */}
                <div className="sc-brief-split">
                  <div className="sc-brief-card">
                    <h3 className="sc-card-label">
                      {lang === "vi"
                        ? "Câu hỏi nghiệp vụ mô hình phải trả lời"
                        : "Business questions your schema must answer"}
                    </h3>
                    <ol className="sc-bq-list">
                      {scenario.modeling.businessQuestions[lang].map((q, i) => (
                        <li key={q}>
                          <span className="sc-bq-num">Q{i + 1}</span>
                          <span>{q}</span>
                        </li>
                      ))}
                    </ol>
                  </div>

                  <div className="sc-brief-card is-warn">
                    <h3 className="sc-card-label">
                      {lang === "vi"
                        ? "Ràng buộc thực tế từ bảng nguồn bên trái"
                        : "Real-world constraints in the raw tables"}
                    </h3>
                    <ul className="sc-constraint-list">
                      {scenario.modeling.constraints[lang].map((c) => (
                        <li key={c}>{c}</li>
                      ))}
                    </ul>
                  </div>
                </div>

                {/* Freeform Kimball Scratchpad — user thinks for themselves before drawing */}
                <div className="sc-scratchpad">
                  <div className="sc-scratchpad-head">
                    <h3>
                      {lang === "vi"
                        ? "Bảng phác thảo nhanh của bạn (tùy chọn)"
                        : "Your Design Scratchpad (optional)"}
                    </h3>
                    <span className="sc-autosave">
                      {hasDraft
                        ? lang === "vi"
                          ? "✓ Đã lưu nháp"
                          : "✓ Draft saved"
                        : lang === "vi"
                          ? "Tự nghĩ trước khi vẽ"
                          : "Think before drawing"}
                    </span>
                  </div>
                  <div className="sc-scratchpad-fields">
                    <label className="sc-field">
                      <span>
                        {lang === "vi"
                          ? "1. Grain của bảng Fact chính (1 dòng đại diện cho sự kiện / đối tượng nào?)"
                          : "1. Fact table grain (what does one row represent?)"}
                      </span>
                      <input
                        type="text"
                        value={modelDraft.grain}
                        placeholder={
                          lang === "vi"
                            ? "VD: 1 dòng = 1 ... (tự chốt từ bảng nguồn OLTP bên trái)"
                            : "e.g. 1 row = 1 ... (derive from the raw OLTP tables on the left)"
                        }
                        onChange={(e) => updateModelDraft({ grain: e.target.value })}
                      />
                    </label>
                    <label className="sc-field">
                      <span>
                        {lang === "vi"
                          ? "2. Các bảng Fact & Dimension bạn dự định tách + lưu ý SCD / khóa ngoại"
                          : "2. Proposed Fact & Dimension tables + SCD / FK notes"}
                      </span>
                      <textarea
                        rows={3}
                        value={modelDraft.tables}
                        placeholder={
                          lang === "vi"
                            ? "Tự liệt kê bảng Fact, các bảng Dim, thuộc tính cần theo dõi lịch sử hoặc cột cần tránh fanout…"
                            : "List the Fact and Dimension tables you plan to create, SCD strategy, or fanout risks…"
                        }
                        onChange={(e) => updateModelDraft({ tables: e.target.value })}
                      />
                    </label>
                  </div>
                </div>

                {/* Primary Canvas Launch Card */}
                <div className={`sc-canvas-launch${modelingPassed ? " is-done" : ""}`}>
                  <div className="sc-canvas-copy">
                    <strong>
                      {modelingPassed
                        ? lang === "vi"
                          ? "✓ Schema của bạn đã vượt qua bộ chấm tự động"
                          : "✓ Your schema passed automated grading"
                        : lang === "vi"
                          ? "Vẽ trực tiếp trên Schema Canvas từ trang trắng"
                          : "Build on the Blank Schema Canvas"}
                    </strong>
                    <div className="sc-canvas-pills">
                      <span>{lang === "vi" ? "Tự tạo bảng & cột" : "Freeform tables & cols"}</span>
                      <span>{lang === "vi" ? "Tự nối PK / FK" : "Draw PK / FK links"}</span>
                      <span>
                        {lang === "vi" ? "Chấm cấu trúc & Anti-pattern" : "Auto-grade structure"}
                      </span>
                    </div>
                    {modelingPassed && (
                      <div className="sc-unlocked-entities">
                        <small>
                          {lang === "vi" ? "Các thực thể đã đạt:" : "Verified entities:"}
                        </small>
                        {scenario.modeling.entities.map((ent) => (
                          <code key={ent}>{ent}</code>
                        ))}
                      </div>
                    )}
                  </div>
                  <a
                    className="sys-submit sc-canvas-cta"
                    href={scenario.modeling.href}
                    onClick={() => rememberActiveScenario(scenario.id)}
                  >
                    {modelingPassed
                      ? lang === "vi"
                        ? "Xem lại Schema Canvas →"
                        : "Review Schema Canvas →"
                      : lang === "vi"
                        ? "Mở Schema Canvas →"
                        : "Open Schema Canvas →"}
                  </a>
                </div>
              </div>
            )}

            {/* STAGE 3: SQL / PYSPARK MISSION BOARD */}
            {stage === "coding" && (
              <div className="sc-focused-panel">
                <p className="sys-cw-kicker">
                  {lang === "vi" ? "CHẶNG 3 / 4 · SQL / PYSPARK" : "STAGE 3 / 4 · SQL / PYSPARK"}
                  <span>
                    {stats.stages[2].done}/{stats.stages[2].total}{" "}
                    {lang === "vi" ? "ĐÃ ĐẠT" : "SOLVED"}
                  </span>
                </p>
                <h2 className="sc-focused-title">
                  {lang === "vi"
                    ? `Giải bài toán phân tích trên kho dữ liệu ${scenario.company}`
                    : `Solve analytical queries on ${scenario.company}'s warehouse`}
                </h2>
                <p className="sc-focused-desc">
                  {lang === "vi"
                    ? "Mỗi bài chạy và chấm thật trên PostgreSQL / DuckDB / pandas / PySpark. Thanh Full-Loop phía trên trình soạn thảo sẽ tự dẫn bạn qua bài 2 rồi sang Chặng 4."
                    : "Each problem runs and grades live on PostgreSQL / DuckDB / pandas / PySpark. The top Full-Loop bar guides you directly through Problem 2 and into Stage 4."}
                </p>

                <ul className="sc-mission-list">
                  {scenario.queries.map((q, idx) => {
                    const done = isDone("interview", q.id);
                    return (
                      <li key={q.id} className={done ? "is-done" : undefined}>
                        <a
                          className="sc-mission-card"
                          href={q.href}
                          onClick={() => rememberActiveScenario(scenario.id)}
                        >
                          <span className="sc-mission-num" aria-hidden="true">
                            {done ? "✓" : `0${idx + 1}`}
                          </span>
                          <div className="sc-mission-body">
                            <div className="sc-mission-top">
                              <strong>{q.title[lang]}</strong>
                              <span className="sc-mission-badge">{q.badge}</span>
                            </div>
                            <p>{q.note[lang]}</p>
                            <div className="sc-inline-tables">
                              {q.tablesUsed.map((t) => (
                                <code key={t}>{t}</code>
                              ))}
                            </div>
                          </div>
                          <span className="sc-mission-go">
                            {done
                              ? lang === "vi"
                                ? "Đã đạt ›"
                                : "Solved ›"
                              : lang === "vi"
                                ? "Viết query →"
                                : "Solve →"}
                          </span>
                        </a>
                      </li>
                    );
                  })}
                </ul>
              </div>
            )}

            {/* STAGE 4: BAR-RAISER SELF-CHECK Q&A */}
            {stage === "qa" && (
              <>
                <div className="sc-subpills" role="tablist" aria-label="Follow-up questions">
                  {scenario.qa.map((item, idx) => {
                    const done = isDone("qa", item.id);
                    return (
                      <button
                        key={item.id}
                        type="button"
                        role="tab"
                        aria-selected={idx === qaAt}
                        className={`sc-subpill${idx === qaAt ? " is-active" : ""}${done ? " is-ok" : ""}`}
                        onClick={() => setQaAt(idx)}
                      >
                        {lang === "vi"
                          ? `Phản biện ${idx + 1}/${scenario.qa.length}`
                          : `Follow-up ${idx + 1}/${scenario.qa.length}`}
                      </button>
                    );
                  })}
                </div>

                <p className="sys-cw-kicker">
                  {currentQa.stageRef[lang]}
                  <span>
                    {currentQaDone
                      ? `✓ ${currentQaChecked.length}/${currentQa.keyPoints[lang].length} ${lang === "vi" ? "Ý CHÍNH" : "POINTS"}`
                      : lang === "vi"
                        ? "TỰ TRẢ LỜI TRONG 30 GIÂY"
                        : "30-SEC SELF-CHECK"}
                  </span>
                </p>
                <p className="sys-cw-question">{currentQa.question[lang]}</p>

                {!currentQaRevealed ? (
                  <div className="sc-selfcheck-think">
                    <textarea
                      className="sc-selfcheck-note"
                      rows={4}
                      value={qaDrafts[currentQa.id] ?? ""}
                      placeholder={
                        lang === "vi"
                          ? "Tự nhẩm hoặc ghi nhanh 2–3 ý trả lời như khi phỏng vấn thật, rồi bấm Xem tiêu chí chấm…"
                          : "Jot down 2–3 bullet points like a real interview, then reveal the rubric…"
                      }
                      onChange={(e) =>
                        setQaDrafts((prev) => ({ ...prev, [currentQa.id]: e.target.value }))
                      }
                    />
                    <button
                      type="button"
                      className="sys-submit"
                      onClick={() => setQaRevealed((prev) => ({ ...prev, [currentQa.id]: true }))}
                    >
                      {lang === "vi" ? "Xem tiêu chí & đáp án mẫu" : "Reveal rubric & model answer"}
                    </button>
                  </div>
                ) : (
                  <div className="sc-selfcheck-rubric">
                    <p className="sc-rubric-title">
                      {lang === "vi"
                        ? "Tick những ý chính bạn đã nêu đúng:"
                        : "Tick the key points you nailed:"}
                    </p>
                    <div className="sc-rubric-checks">
                      {currentQa.keyPoints[lang].map((pt, ptIdx) => {
                        const checked = currentQaChecked.includes(ptIdx);
                        return (
                          <label
                            key={pt}
                            className={`sc-rubric-item${checked ? " is-checked" : ""}`}
                          >
                            <input
                              type="checkbox"
                              checked={checked}
                              onChange={() => toggleQaPoint(currentQa.id, ptIdx)}
                            />
                            <span>{pt}</span>
                          </label>
                        );
                      })}
                    </div>
                    <div className="sc-model-answer">
                      <strong>{lang === "vi" ? "Đáp án mẫu gợi ý:" : "Model answer:"}</strong>
                      {currentQa.answer[lang].map((p) => (
                        <p key={p}>{p}</p>
                      ))}
                    </div>
                  </div>
                )}
              </>
            )}
          </section>
        </div>

        {/* Single-row Footer Progression */}
        <footer className="sys-cw-foot">
          {stage === "design" &&
            (designGraded ? (
              <>
                <button type="button" className="sys-cw-link" onClick={resetDesign}>
                  {lang === "vi" ? "Làm lại" : "Try again"}
                </button>
                {designAt < scenario.designDecisions.length - 1 ? (
                  <button
                    type="button"
                    className="sys-submit"
                    onClick={() => setDesignAt(designAt + 1)}
                  >
                    {lang === "vi"
                      ? `Xem Quyết định ${designAt + 2}/${scenario.designDecisions.length} →`
                      : `Review Decision ${designAt + 2}/${scenario.designDecisions.length} →`}
                  </button>
                ) : (
                  <button
                    type="button"
                    className="sys-submit"
                    onClick={() => selectStage("modeling")}
                  >
                    {lang === "vi"
                      ? "Tiếp: Chặng 2 — Data Modeling →"
                      : "Next: Stage 2 — Data Modeling →"}
                  </button>
                )}
              </>
            ) : (
              <>
                {designAt > 0 && (
                  <button
                    type="button"
                    className="sys-cw-link"
                    onClick={() => setDesignAt(designAt - 1)}
                  >
                    ← {lang === "vi" ? "Quay lại" : "Back"}
                  </button>
                )}
                {designAt < scenario.designDecisions.length - 1 ? (
                  <button
                    type="button"
                    className="sys-submit"
                    disabled={designAnswers[designAt] === null}
                    onClick={() => setDesignAt(designAt + 1)}
                  >
                    {lang === "vi" ? "Tiếp tục →" : "Continue →"}
                  </button>
                ) : (
                  <button
                    type="button"
                    className="sys-submit"
                    disabled={designAnswers.some((v) => v === null)}
                    onClick={submitDesign}
                  >
                    {lang === "vi" ? "Nộp Chặng 1" : "Submit Stage 1"}
                  </button>
                )}
              </>
            ))}

          {stage === "modeling" && (
            <>
              <button type="button" className="sys-cw-link" onClick={() => selectStage("design")}>
                ← {lang === "vi" ? "Chặng 1: System Design" : "Stage 1: System Design"}
              </button>
              <button type="button" className="sys-submit" onClick={() => selectStage("coding")}>
                {lang === "vi"
                  ? "Tiếp: Chặng 3 — SQL / PySpark →"
                  : "Next: Stage 3 — SQL / PySpark →"}
              </button>
            </>
          )}

          {stage === "coding" && (
            <>
              <button type="button" className="sys-cw-link" onClick={() => selectStage("modeling")}>
                ← {lang === "vi" ? "Chặng 2: Data Modeling" : "Stage 2: Data Modeling"}
              </button>
              <button type="button" className="sys-submit" onClick={() => selectStage("qa")}>
                {lang === "vi"
                  ? "Tiếp: Chặng 4 — Phản biện nhanh →"
                  : "Next: Stage 4 — Self-Check Q&A →"}
              </button>
            </>
          )}

          {stage === "qa" && (
            <>
              <button
                type="button"
                className="sys-cw-link"
                onClick={() => (qaAt > 0 ? setQaAt(qaAt - 1) : selectStage("coding"))}
              >
                ← {qaAt > 0 ? (lang === "vi" ? "Câu trước" : "Previous") : "Chặng 3: SQL"}
              </button>
              {currentQaRevealed && (
                <button type="button" className="sys-submit" onClick={confirmCurrentQa}>
                  {qaAt < scenario.qa.length - 1
                    ? lang === "vi"
                      ? `Chốt & sang Câu ${qaAt + 2}/${scenario.qa.length} →`
                      : `Save & Next (${qaAt + 2}/${scenario.qa.length}) →`
                    : lang === "vi"
                      ? `Chốt câu cuối (${currentQaChecked.length}/${currentQa.keyPoints[lang].length} ý)`
                      : `Save Final (${currentQaChecked.length}/${currentQa.keyPoints[lang].length} pts)`}
                </button>
              )}
              {qaAt === scenario.qa.length - 1 && currentQaDone && nextScenario && (
                <a
                  className="sys-submit"
                  href={hrefOf({ name: "practice", area: "scenarios", item: nextScenario.id })}
                  onClick={() => rememberActiveScenario(nextScenario.id)}
                >
                  {lang === "vi"
                    ? `Sang Scenario tiếp: ${nextScenario.company} →`
                    : `Next Scenario: ${nextScenario.company} →`}
                </a>
              )}
            </>
          )}
        </footer>
      </article>
    </main>
  );
}

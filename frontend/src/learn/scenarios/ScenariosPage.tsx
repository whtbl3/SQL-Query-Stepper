import { useState } from "react";
import { useContentLang } from "../../content/lang";
import { PageActions } from "../PageActions";
import { hrefOf } from "../router";
import { useUnifiedProgress } from "../unifiedProgress";
import {
  type DesignDecision,
  END_TO_END_SCENARIOS,
  type EndToEndScenario,
  type ScenarioQaItem,
} from "./scenariosData";
import "./scenarios.css";

type StageId = "design" | "modeling" | "coding" | "qa";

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
      { id: "design" as StageId, done: designDone, total: designTotal },
      { id: "modeling" as StageId, done: modelingDone, total: modelingTotal },
      { id: "coding" as StageId, done: codingDone, total: codingTotal },
      { id: "qa" as StageId, done: qaDone, total: qaTotal },
    ],
  };
}

export default function ScenariosPage({ scenarioId }: { scenarioId?: string }) {
  const [lang] = useContentLang();
  const { isDone, mark, toggle } = useUnifiedProgress();
  const selected = scenarioId ? END_TO_END_SCENARIOS.find((s) => s.id === scenarioId) : null;

  if (selected) {
    return <ScenarioDetail scenario={selected} isDone={isDone} mark={mark} toggle={toggle} />;
  }

  const allStats = END_TO_END_SCENARIOS.map((s) => ({
    scenario: s,
    stats: scenarioStats(s, isDone),
  }));
  const grandDone = allStats.reduce((sum, x) => sum + x.stats.done, 0);
  const grandTotal = allStats.reduce((sum, x) => sum + x.stats.total, 0);

  const stageNames: Record<StageId, string> = {
    design: "System Design",
    modeling: "Data Modeling",
    coding: "SQL / PySpark",
    qa: "DE Q&A",
  };

  return (
    <main className="ui page sc-page">
      <header className="sc-top-bar">
        <div className="sc-title-wrap">
          <p className="sc-eyebrow">
            <span>FULL-LOOP</span>
            <span className="sc-featured-pill">Featured</span>
          </p>
          <h1>End-to-End Scenarios</h1>
          <p className="sc-lead">
            {lang === "vi"
              ? "Mỗi bài toán là một hồ sơ nghiệp vụ thống nhất: dùng chung 1 đề bài, 1 bộ bảng và 1 tập dữ liệu mẫu đi xuyên 4 chặng System Design → Data Modeling → SQL/PySpark → DE Q&A."
              : "Each scenario is one unified business case: one shared requirement, one schema, and one sample dataset flowing through System Design → Data Modeling → SQL/PySpark → DE Q&A."}
          </p>
        </div>
        <PageActions />
      </header>

      <div className="sc-summary-strip">
        <span>
          {END_TO_END_SCENARIOS.length}{" "}
          {lang === "vi" ? "bài toán trọn gói đồng nhất" : "unified full-loop scenarios"} · 4{" "}
          {lang === "vi" ? "chặng / 1 tập dữ liệu" : "stages / 1 shared dataset"}
        </span>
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
        {allStats.map(({ scenario, stats }) => (
          <a
            key={scenario.id}
            className="sc-card"
            href={hrefOf({ name: "practice", area: "scenarios", item: scenario.id })}
          >
            <div className="sc-card-head">
              <span className="sc-domain">
                {scenario.company} · {scenario.domain[lang]}
              </span>
              <span className="sc-meta">
                {scenario.level} · ~{scenario.minutes} {lang === "vi" ? "phút" : "min"}
              </span>
            </div>
            <h2>{scenario.title[lang]}</h2>
            <p className="sc-card-desc">{scenario.summary[lang]}</p>
            <div className="sc-tags">
              {scenario.sampleTables.map((t) => (
                <span key={t.name} className="sc-tag">
                  {t.name}
                </span>
              ))}
            </div>
            <div className="sc-stage-pills" aria-label="Stage progress">
              {stats.stages.map((s) => {
                const complete = s.total > 0 && s.done === s.total;
                return (
                  <span key={s.id} className={`sc-stage-pill${complete ? " is-done" : ""}`}>
                    <span>{stageNames[s.id]}</span>
                    <small>
                      {s.done}/{s.total}
                    </small>
                  </span>
                );
              })}
            </div>
            <div className="sc-card-foot">
              <span className="sc-bar" aria-hidden="true">
                <span style={{ width: `${stats.total ? (100 * stats.done) / stats.total : 0}%` }} />
              </span>
              <span className="sc-card-count">
                {stats.done}/{stats.total} {lang === "vi" ? "xong" : "done"}
              </span>
              <span className="sc-card-go" aria-hidden="true">
                {lang === "vi" ? "Vào luyện ›" : "Start ›"}
              </span>
            </div>
          </a>
        ))}
      </section>
    </main>
  );
}

function ScenarioDetail({
  scenario,
  isDone,
  mark,
  toggle,
}: {
  scenario: EndToEndScenario;
  isDone: ReturnType<typeof useUnifiedProgress>["isDone"];
  mark: ReturnType<typeof useUnifiedProgress>["mark"];
  toggle: ReturnType<typeof useUnifiedProgress>["toggle"];
}) {
  const [lang] = useContentLang();
  const [activeStage, setActiveStage] = useState<StageId>("design");
  const [sampleTab, setSampleTab] = useState<string>(scenario.sampleTables[0].name);
  const [dataOpen, setDataOpen] = useState(true);
  const [openQa, setOpenQa] = useState<string | null>(scenario.qa[0]?.id ?? null);

  const stats = scenarioStats(scenario, isDone);
  const activeTable =
    scenario.sampleTables.find((t) => t.name === sampleTab) ?? scenario.sampleTables[0];

  const stageMeta: { id: StageId; label: string }[] = [
    { id: "design", label: "System Design" },
    { id: "modeling", label: "Data Modeling" },
    { id: "coding", label: "SQL / PySpark" },
    { id: "qa", label: "DE Q&A" },
  ];

  return (
    <main className="ui page sc-page">
      <div className="sc-crumbs-row">
        <PageActions placement="toolbar" />
        <nav className="sc-crumbs" aria-label="Breadcrumb">
          <a href={hrefOf({ name: "practice", area: "scenarios" })}>End-to-End Scenarios</a>
          <span aria-hidden="true">/</span>
          <span aria-current="page">
            {scenario.company} · {scenario.domain[lang]}
          </span>
        </nav>
        <PageActions placement="account" />
      </div>

      <header className="sc-detail-head">
        <div>
          <p className="sc-eyebrow">
            <span>{scenario.company}</span>
            <span>·</span>
            <span>{scenario.domain[lang]}</span>
            <span>·</span>
            <span>{scenario.level}</span>
            <span>·</span>
            <span>
              ~{scenario.minutes} {lang === "vi" ? "phút" : "min"}
            </span>
          </p>
          <h1>{scenario.title[lang]}</h1>
        </div>
        <div className="sc-detail-progress">
          <span className="sc-detail-pct">
            <strong>{stats.done}</strong> / {stats.total}
          </span>
          <span className="sc-bar" aria-hidden="true">
            <span style={{ width: `${stats.total ? (100 * stats.done) / stats.total : 0}%` }} />
          </span>
          <small>
            {lang === "vi"
              ? "Đồng bộ với Practice & System Design"
              : "Synced with Practice & System Design"}
          </small>
        </div>
      </header>

      {/* Shared Requirement + Sample Data pinned across all 4 stages */}
      <section className="sc-brief-box" aria-label="Shared business requirement and sample data">
        <div className="sc-brief-main">
          <div className="sc-brief-head">
            <span className="sc-brief-label">
              {lang === "vi"
                ? "Đề bài & Yêu cầu dùng chung cho cả 4 chặng"
                : "Shared Requirement Across All 4 Stages"}
            </span>
            <div className="sc-metrics">
              {scenario.requirement.metrics.map((m) => (
                <span key={m.value} className="sc-metric-chip">
                  <small>{m.label[lang]}:</small> <strong>{m.value}</strong>
                </span>
              ))}
            </div>
          </div>
          <p className="sc-brief-context">{scenario.requirement.context[lang]}</p>
          <ul className="sc-brief-goals">
            {scenario.requirement.goals[lang].map((g) => (
              <li key={g}>{g}</li>
            ))}
          </ul>
        </div>

        <div className="sc-sample-box">
          <div className="sc-sample-head">
            <strong>
              {lang === "vi"
                ? `Dữ liệu mẫu dùng chung (${scenario.sampleTables.length} bảng)`
                : `Shared Sample Data (${scenario.sampleTables.length} tables)`}
            </strong>
            <button
              type="button"
              className="btn btn-quiet btn-small"
              onClick={() => setDataOpen((v) => !v)}
            >
              {dataOpen
                ? lang === "vi"
                  ? "Thu gọn mẫu"
                  : "Hide sample"
                : lang === "vi"
                  ? "Xem dữ liệu mẫu"
                  : "Show sample"}
            </button>
          </div>
          {dataOpen && (
            <>
              <div className="sc-sample-tabs" role="tablist" aria-label="Sample tables">
                {scenario.sampleTables.map((t) => (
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
              <p className="sc-sample-role">{activeTable.role[lang]}</p>
              <div className="sc-sample-table-wrap">
                <table className="sc-sample-table">
                  <thead>
                    <tr>
                      {activeTable.columns.map((col) => (
                        <th key={col} scope="col">
                          {col}
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {activeTable.rows.map((row, rIdx) => (
                      // biome-ignore lint/suspicious/noArrayIndexKey: static sample preview rows
                      <tr key={rIdx}>
                        {row.map((cell, cIdx) => (
                          // biome-ignore lint/suspicious/noArrayIndexKey: static sample preview cells
                          <td key={cIdx}>{cell === null ? "NULL" : String(cell)}</td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </>
          )}
        </div>
      </section>

      {/* 4-Stage Stepper */}
      <div className="sc-stepper" role="tablist" aria-label="Scenario stages">
        {stageMeta.map((stage, idx) => {
          const st = stats.stages[idx];
          const complete = st.total > 0 && st.done === st.total;
          const active = stage.id === activeStage;
          return (
            <button
              key={stage.id}
              type="button"
              role="tab"
              aria-selected={active}
              className={`sc-step${active ? " is-active" : ""}${complete ? " is-done" : ""}`}
              onClick={() => setActiveStage(stage.id)}
            >
              <span className="sc-step-top">
                <span className="sc-step-badge">{complete ? "✓" : idx + 1}</span>
                <span className="sc-step-count">
                  {st.done}/{st.total}
                </span>
              </span>
              <strong>{stage.label}</strong>
            </button>
          );
        })}
      </div>

      {/* Stage 1: System Design */}
      {activeStage === "design" && (
        <section className="sc-stage-panel" aria-label="System Design">
          <div className="sc-stage-panel-head">
            <div>
              <h2>1. System Design — {scenario.company}</h2>
              <p>
                {lang === "vi"
                  ? "Chốt 3 quyết định kiến trúc cốt lõi bám đúng lưu lượng, SLA và bộ bảng ở phần đề bài chung."
                  : "Make 3 core architecture decisions tailored directly to this scenario's throughput, SLA, and tables."}
              </p>
            </div>
            {scenario.deepDesignLink && (
              <a className="btn btn-quiet btn-small" href={scenario.deepDesignLink.href}>
                {scenario.deepDesignLink.label[lang]} →
              </a>
            )}
          </div>
          <div className="sc-design-list">
            {scenario.designDecisions.map((decision) => (
              <DesignDecisionCard
                key={decision.id}
                decision={decision}
                lang={lang}
                solved={isDone("scenario-design", decision.id)}
                onSolved={() => mark("scenario-design", decision.id)}
              />
            ))}
          </div>
        </section>
      )}

      {/* Stage 2: Data Modeling */}
      {activeStage === "modeling" && (
        <section className="sc-stage-panel" aria-label="Data Modeling">
          <div className="sc-stage-panel-head">
            <div>
              <h2>2. Data Modeling — {scenario.company}</h2>
              <p>
                {lang === "vi"
                  ? "Vẽ lược đồ trực tiếp trên canvas tự chấm với đúng các thực thể trong dữ liệu mẫu."
                  : "Build the schema on the auto-graded diagram canvas using the exact entities from the sample data."}
              </p>
            </div>
          </div>
          <div className="sc-modeling-card">
            <div className="sc-modeling-info">
              <div className="sc-modeling-status">
                <span
                  className={`sc-check${isDone("modeling", scenario.modeling.slug) ? " is-done-inline" : ""}`}
                >
                  {isDone("modeling", scenario.modeling.slug) ? "✓" : ""}
                </span>
                <h3>{scenario.modeling.title[lang]}</h3>
              </div>
              <p>{scenario.modeling.note[lang]}</p>
              <div className="sc-tags">
                {scenario.modeling.entities.map((ent) => (
                  <span key={ent} className="sc-tag">
                    {ent}
                  </span>
                ))}
              </div>
            </div>
            <a className="btn btn-primary btn-small" href={scenario.modeling.href}>
              {isDone("modeling", scenario.modeling.slug)
                ? lang === "vi"
                  ? "Xem lại lược đồ ›"
                  : "Review diagram ›"
                : lang === "vi"
                  ? "Mở canvas vẽ Schema ›"
                  : "Open Schema Canvas ›"}
            </a>
          </div>
        </section>
      )}

      {/* Stage 3: SQL / PySpark */}
      {activeStage === "coding" && (
        <section className="sc-stage-panel" aria-label="SQL / PySpark">
          <div className="sc-stage-panel-head">
            <div>
              <h2>3. SQL / PySpark — {scenario.company}</h2>
              <p>
                {lang === "vi"
                  ? "Chạy & chấm thật trên PostgreSQL / DuckDB / pandas / PySpark với đúng bộ bảng mẫu ở trên."
                  : "Run and submit on real PostgreSQL / DuckDB / pandas / PySpark using the exact shared sample tables above."}
              </p>
            </div>
          </div>
          <ul className="sc-task-list">
            {scenario.queries.map((q) => {
              const done = isDone("interview", q.id);
              return (
                <li key={q.id} className={`sc-task${done ? " is-done" : ""}`}>
                  <a className="sc-task-row" href={q.href}>
                    <span className="sc-check" aria-hidden="true">
                      {done ? "✓" : ""}
                    </span>
                    <span className="sc-task-text">
                      <strong>{q.title[lang]}</strong>
                      <small>{q.note[lang]}</small>
                      <span className="sc-inline-tables">
                        {q.tablesUsed.map((t) => (
                          <code key={t}>{t}</code>
                        ))}
                      </span>
                    </span>
                    <span className="sc-task-badge">{q.badge}</span>
                    <span className="sc-task-go" aria-hidden="true">
                      {done
                        ? lang === "vi"
                          ? "Đã đạt ›"
                          : "Solved ›"
                        : lang === "vi"
                          ? "Viết query ›"
                          : "Solve ›"}
                    </span>
                  </a>
                </li>
              );
            })}
          </ul>
        </section>
      )}

      {/* Stage 4: DE Q&A */}
      {activeStage === "qa" && (
        <section className="sc-stage-panel" aria-label="DE Q&A">
          <div className="sc-stage-panel-head">
            <div>
              <h2>4. DE Q&amp;A — {scenario.company}</h2>
              <p>
                {lang === "vi"
                  ? "Câu hỏi bảo vệ kiến trúc, grain schema và bẫy SQL xoay quanh chính hệ thống bạn vừa làm ở chặng 1–3."
                  : "Follow-up interview defense questions probing the exact architecture, schema grain, and SQL traps from Stages 1–3."}
              </p>
            </div>
          </div>
          <ul className="sc-task-list">
            {scenario.qa.map((item) => (
              <ScenarioQaRow
                key={item.id}
                item={item}
                lang={lang}
                expanded={openQa === item.id}
                done={isDone("qa", item.id)}
                onToggleOpen={() => setOpenQa(openQa === item.id ? null : item.id)}
                onToggleDone={() => toggle("qa", item.id)}
              />
            ))}
          </ul>
        </section>
      )}
    </main>
  );
}

function DesignDecisionCard({
  decision,
  lang,
  solved,
  onSolved,
}: {
  decision: DesignDecision;
  lang: "vi" | "en";
  solved: boolean;
  onSolved: () => void;
}) {
  const [picked, setPicked] = useState<number | null>(null);
  const [checked, setChecked] = useState(false);
  const isCorrect = checked && picked === decision.correct;

  const verify = () => {
    if (picked === null) return;
    setChecked(true);
    if (picked === decision.correct) onSolved();
  };

  return (
    <article className={`sc-decision${solved ? " is-done" : ""}`}>
      <div className="sc-decision-head">
        <span className="sc-decision-label">{decision.stepLabel[lang]}</span>
        {solved && (
          <span className="sc-solved-badge">{lang === "vi" ? "✓ Hoàn thành" : "✓ Completed"}</span>
        )}
      </div>
      <p className="sc-decision-prompt">{decision.prompt[lang]}</p>
      <div className="sc-decision-opts">
        {decision.options.map((opt, idx) => {
          const chosen = picked === idx;
          const state = checked
            ? idx === decision.correct
              ? "is-right"
              : chosen
                ? "is-wrong"
                : ""
            : chosen
              ? "is-picked"
              : "";
          return (
            <button
              key={opt.en}
              type="button"
              className={`sc-decision-opt ${state}`}
              onClick={() => {
                setPicked(idx);
                setChecked(false);
              }}
            >
              <span className="sc-opt-key">{String.fromCharCode(65 + idx)}</span>
              <span>{opt[lang]}</span>
            </button>
          );
        })}
      </div>
      <div className="sc-decision-actions">
        <button
          type="button"
          className="btn btn-primary btn-small"
          disabled={picked === null}
          onClick={verify}
        >
          {lang === "vi" ? "Chốt phương án" : "Check decision"}
        </button>
      </div>
      {checked && (
        <div className={`sc-decision-verdict ${isCorrect ? "is-right" : "is-wrong"}`}>
          <p className="sc-verdict-head">
            {isCorrect
              ? lang === "vi"
                ? "Chính xác!"
                : "Correct!"
              : lang === "vi"
                ? "Chưa tối ưu — xem phân tích bên dưới:"
                : "Not optimal — see analysis below:"}
          </p>
          <p>{decision.explanation[lang]}</p>
          <p className="sc-tradeoff">
            <strong>Trade-off:</strong> {decision.tradeoff[lang]}
          </p>
        </div>
      )}
    </article>
  );
}

function ScenarioQaRow({
  item,
  lang,
  expanded,
  done,
  onToggleOpen,
  onToggleDone,
}: {
  item: ScenarioQaItem;
  lang: "vi" | "en";
  expanded: boolean;
  done: boolean;
  onToggleOpen: () => void;
  onToggleDone: () => void;
}) {
  return (
    <li className={`sc-task${done ? " is-done" : ""}`}>
      <button type="button" className="sc-task-row" aria-expanded={expanded} onClick={onToggleOpen}>
        <span className="sc-check" aria-hidden="true">
          {done ? "✓" : ""}
        </span>
        <span className="sc-task-text">
          <strong>{item.question[lang]}</strong>
          <small>{item.stageRef[lang]}</small>
        </span>
        <span className="sc-task-badge">Q&amp;A</span>
        <span className="sc-task-go" aria-hidden="true">
          {expanded ? "⌄" : "›"}
        </span>
      </button>
      {expanded && (
        <div className="sc-qa-inline">
          <div className="sc-qa-body">
            {item.answer[lang].map((p) => (
              <p key={p}>{p}</p>
            ))}
            <ul className="sc-qa-points">
              {item.keyPoints[lang].map((pt) => (
                <li key={pt}>{pt}</li>
              ))}
            </ul>
            <button
              type="button"
              className={`btn btn-small qa-review-btn${done ? " is-done" : ""}`}
              aria-pressed={done}
              onClick={onToggleDone}
            >
              {done
                ? lang === "vi"
                  ? "✓ Đã nắm"
                  : "✓ Reviewed"
                : lang === "vi"
                  ? "Đánh dấu đã nắm"
                  : "Mark reviewed"}
            </button>
          </div>
        </div>
      )}
    </li>
  );
}

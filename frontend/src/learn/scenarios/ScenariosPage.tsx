import { useState } from "react";
import { useContentLang } from "../../content/lang";
import { PageActions } from "../PageActions";
import { ReportAnswer } from "../interviews/ReportAnswer";
import reportedQuestions from "../interviews/reported-prompts.json";
import { hrefOf } from "../router";
import { useCatalog } from "../system/content";
import { useUnifiedProgress } from "../unifiedProgress";
import { END_TO_END_SCENARIOS, type EndToEndScenario, type ScenarioStage } from "./scenariosData";
import "./scenarios.css";

const qaById = new Map(reportedQuestions.map((q) => [q.id, q]));

function scenarioStats(
  scenario: EndToEndScenario,
  isDone: ReturnType<typeof useUnifiedProgress>["isDone"],
) {
  let done = 0;
  let total = 0;
  const stages = scenario.stages.map((stage) => {
    const sDone = stage.tasks.filter((t) => isDone(t.kind, t.id)).length;
    done += sDone;
    total += stage.tasks.length;
    return { id: stage.id, done: sDone, total: stage.tasks.length };
  });
  return { done, total, stages };
}

export default function ScenariosPage({ scenarioId }: { scenarioId?: string }) {
  const [lang] = useContentLang();
  const { catalog } = useCatalog();
  const { isDone } = useUnifiedProgress(catalog?.solved);
  const selected = scenarioId ? END_TO_END_SCENARIOS.find((s) => s.id === scenarioId) : null;

  if (selected) {
    return <ScenarioDetail scenario={selected} isDone={isDone} />;
  }

  const allStats = END_TO_END_SCENARIOS.map((s) => ({
    scenario: s,
    stats: scenarioStats(s, isDone),
  }));
  const grandDone = allStats.reduce((sum, x) => sum + x.stats.done, 0);
  const grandTotal = allStats.reduce((sum, x) => sum + x.stats.total, 0);

  return (
    <main className="ui page sc-page">
      <header className="sc-top-bar">
        <div className="sc-title-wrap">
          <p className="sc-eyebrow">
            <span>FULL-LOOP</span>
            <span className="sc-featured-pill">Featured</span>
          </p>
          <h1>{lang === "vi" ? "End-to-End Scenarios" : "End-to-End Scenarios"}</h1>
          <p className="sc-lead">
            {lang === "vi"
              ? "Bài toán nghiệp vụ trọn gói đi xuyên 4 chặng phỏng vấn Data Engineer: System Design → Data Modeling → SQL/PySpark → DE Q&A. Tiến độ tự đồng bộ với mọi mục Practice và System Design."
              : "Full-loop Data Engineering business scenarios across all 4 interview stages: System Design → Data Modeling → SQL/PySpark → DE Q&A. Progress syncs automatically with Practice and System Design."}
          </p>
        </div>
        <PageActions />
      </header>

      <div className="sc-summary-strip">
        <span>
          {END_TO_END_SCENARIOS.length}{" "}
          {lang === "vi" ? "bài toán trọn gói" : "end-to-end scenarios"} · 4{" "}
          {lang === "vi" ? "chặng mỗi bài" : "stages each"}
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
              <span className="sc-domain">{scenario.domain[lang]}</span>
              <span className="sc-meta">
                {scenario.level} · ~{scenario.minutes} {lang === "vi" ? "phút" : "min"}
              </span>
            </div>
            <h2>{scenario.title[lang]}</h2>
            <p className="sc-card-desc">{scenario.summary[lang]}</p>
            <div className="sc-tags">
              {scenario.stack.map((tag) => (
                <span key={tag} className="sc-tag">
                  {tag}
                </span>
              ))}
            </div>
            <div className="sc-stage-pills" aria-label="Stage progress">
              {scenario.stages.map((st, idx) => {
                const s = stats.stages[idx];
                const complete = s.total > 0 && s.done === s.total;
                return (
                  <span key={st.id} className={`sc-stage-pill${complete ? " is-done" : ""}`}>
                    <span>{st.label[lang].replace(/^\d+\.\s*/, "")}</span>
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
}: {
  scenario: EndToEndScenario;
  isDone: ReturnType<typeof useUnifiedProgress>["isDone"];
}) {
  const [lang] = useContentLang();
  const [activeStage, setActiveStage] = useState<ScenarioStage["id"]>("design");
  const [openQa, setOpenQa] = useState<string | null>(null);
  const stats = scenarioStats(scenario, isDone);
  const current = scenario.stages.find((s) => s.id === activeStage) ?? scenario.stages[0];

  return (
    <main className="ui page sc-page">
      <div className="sc-crumbs-row">
        <PageActions placement="toolbar" />
        <nav className="sc-crumbs" aria-label="Breadcrumb">
          <a href={hrefOf({ name: "practice", area: "scenarios" })}>End-to-End Scenarios</a>
          <span aria-hidden="true">/</span>
          <span aria-current="page">{scenario.domain[lang]}</span>
        </nav>
        <PageActions placement="account" />
      </div>

      <header className="sc-detail-head">
        <div>
          <p className="sc-eyebrow">
            <span>{scenario.domain[lang]}</span>
            <span>·</span>
            <span>{scenario.level}</span>
            <span>·</span>
            <span>
              ~{scenario.minutes} {lang === "vi" ? "phút" : "min"}
            </span>
          </p>
          <h1>{scenario.title[lang]}</h1>
          <p className="sc-lead">{scenario.summary[lang]}</p>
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

      <div className="sc-stepper" role="tablist" aria-label="Scenario stages">
        {scenario.stages.map((stage, idx) => {
          const st = stats.stages[idx];
          const complete = st.total > 0 && st.done === st.total;
          const active = stage.id === current.id;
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
              <strong>{stage.label[lang].replace(/^\d+\.\s*/, "")}</strong>
            </button>
          );
        })}
      </div>

      <section className="sc-stage-panel" aria-label={current.label[lang]}>
        <div className="sc-stage-panel-head">
          <h2>{current.label[lang]}</h2>
          <p>{current.summary[lang]}</p>
        </div>
        <ul className="sc-task-list">
          {current.tasks.map((task) => {
            const done = isDone(task.kind, task.id);
            const qaItem = task.kind === "qa" ? qaById.get(task.id) : undefined;
            const expanded = qaItem && openQa === task.id;
            return (
              <li key={`${task.kind}:${task.id}`} className={`sc-task${done ? " is-done" : ""}`}>
                {qaItem ? (
                  <>
                    <button
                      type="button"
                      className="sc-task-row"
                      aria-expanded={Boolean(expanded)}
                      onClick={() => setOpenQa(expanded ? null : task.id)}
                    >
                      <span className="sc-check" aria-hidden="true">
                        {done ? "✓" : ""}
                      </span>
                      <span className="sc-task-text">
                        <strong>{qaItem.question}</strong>
                        <small>{task.note[lang]}</small>
                      </span>
                      {task.badge && <span className="sc-task-badge">{task.badge}</span>}
                      <span className="sc-task-go" aria-hidden="true">
                        {expanded ? "⌄" : "›"}
                      </span>
                    </button>
                    {expanded && (
                      <div className="sc-qa-inline">
                        <ReportAnswer question={qaItem} />
                      </div>
                    )}
                  </>
                ) : (
                  <a className="sc-task-row" href={task.href}>
                    <span className="sc-check" aria-hidden="true">
                      {done ? "✓" : ""}
                    </span>
                    <span className="sc-task-text">
                      <strong>{task.title[lang]}</strong>
                      <small>{task.note[lang]}</small>
                    </span>
                    {task.badge && <span className="sc-task-badge">{task.badge}</span>}
                    <span className="sc-task-go" aria-hidden="true">
                      {lang === "vi" ? "Mở bài ›" : "Open ›"}
                    </span>
                  </a>
                )}
              </li>
            );
          })}
        </ul>
      </section>
    </main>
  );
}

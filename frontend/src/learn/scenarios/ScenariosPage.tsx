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

function scenarioStats(
  scenario: EndToEndScenario,
  isDone: ReturnType<typeof useUnifiedProgress>["isDone"],
) {
  const designDone = scenario.designDecisions.filter((d) => isDone("scenario-design", d.id)).length;
  const designTotal = scenario.designDecisions.length;

  const modelingStepsDone = scenario.modeling.steps.filter((s) =>
    isDone("modeling-step", s.id),
  ).length;
  const modelingCanvasDone = isDone("modeling", scenario.modeling.slug) ? 1 : 0;
  const modelingDone = modelingStepsDone + modelingCanvasDone;
  const modelingTotal = scenario.modeling.steps.length + 1;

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

  const stageNames: Record<ScenarioStageId, string> = {
    design: "System Design",
    modeling: "Data Modeling",
    coding: "SQL / PySpark",
    qa: lang === "vi" ? "Phản biện nhanh" : "Self-Check Q&A",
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
              ? "Mỗi bài toán là một vòng phỏng vấn trọn gói bắt đầu từ dữ liệu nguồn OLTP / Master Data, đi xuyên 4 chặng: System Design → Data Modeling (Grain → Dim/Fact → Canvas) → SQL/PySpark → Phản biện nhanh."
              : "Each scenario is one complete interview loop starting from raw OLTP / Master Data across 4 stages: System Design → Data Modeling (Grain → Dim/Fact → Canvas) → SQL/PySpark → Self-Check Q&A."}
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
            onClick={() => rememberActiveScenario(scenario.id)}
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
              {scenario.sourceTables.map((t) => (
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

/** Single-card, viewport-fitted 2-column split-pane stepper matching Chalkline's CaseQuestion (.sys-cw). */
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
  // Stage 1 (System Design) single-decision stepper state, identical to CaseQuestion.
  const [designAt, setDesignAt] = useState(0);
  const [designAnswers, setDesignAnswers] = useState<(number | null)[]>(() =>
    scenario.designDecisions.map(() => null),
  );
  const [designGraded, setDesignGraded] = useState(false);

  // Stage 2 (Data Modeling) Kimball stepper: 2.1 Grain -> 2.2 Dim & SCD -> 2.3 Schema Canvas.
  const [modelAt, setModelAt] = useState(0);
  const [modelAnswers, setModelAnswers] = useState<(number | null)[]>(() =>
    scenario.modeling.steps.map(() => null),
  );
  const [modelChecked, setModelChecked] = useState<boolean[]>(() =>
    scenario.modeling.steps.map(() => false),
  );

  // Stage 4 (Self-Check Q&A) single-question stepper state.
  const [qaAt, setQaAt] = useState(0);
  const [qaRevealed, setQaRevealed] = useState<Record<string, boolean>>({});
  const [qaDrafts, setQaDrafts] = useState<Record<string, string>>({});
  const [rubricScores, setRubricScores] = useState<Record<string, number[]>>(readRubricScores);

  // Left-pane raw OLTP / Master Data table selector.
  const [sampleTab, setSampleTab] = useState<string>(scenario.sourceTables[0].name);
  const [sampleOpen, setSampleOpen] = useState(false);

  useEffect(() => {
    rememberActiveScenario(scenario.id);
    const staged = consumeScenarioStage(scenario.id);
    if (staged) setStage(staged);
    setDesignAt(0);
    setDesignAnswers(scenario.designDecisions.map(() => null));
    setDesignGraded(false);
    setModelAt(0);
    setModelAnswers(scenario.modeling.steps.map(() => null));
    setModelChecked(scenario.modeling.steps.map(() => false));
    setQaAt(0);
    setQaRevealed({});
    setQaDrafts({});
    setSampleTab(scenario.sourceTables[0].name);
    setSampleOpen(false);
  }, [scenario.id, scenario.designDecisions, scenario.modeling.steps, scenario.sourceTables]);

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
  const modelingCanvasIdx = scenario.modeling.steps.length;
  const currentModelingStep = modelAt < modelingCanvasIdx ? scenario.modeling.steps[modelAt] : null;
  const currentModelingChecked =
    modelAt < modelingCanvasIdx ? Boolean(modelChecked[modelAt]) : false;

  const checkCurrentModelingStep = () => {
    if (!currentModelingStep) return;
    const picked = modelAnswers[modelAt];
    if (picked === null) return;
    setModelChecked((prev) => prev.map((v, i) => (i === modelAt ? true : v)));
    if (picked === currentModelingStep.correct) {
      mark("modeling-step", currentModelingStep.id);
    }
  };

  const retryCurrentModelingStep = () => {
    if (!currentModelingStep) return;
    setModelChecked((prev) => prev.map((v, i) => (i === modelAt ? false : v)));
    setModelAnswers((prev) => prev.map((v, i) => (i === modelAt ? null : v)));
  };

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

  const stageItems: { id: ScenarioStageId; label: string }[] = [
    { id: "design", label: "System Design" },
    { id: "modeling", label: "Data Modeling" },
    { id: "coding", label: "SQL / PySpark" },
    { id: "qa", label: lang === "vi" ? "Phản biện nhanh" : "Self-Check Q&A" },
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
        <header className="sys-cw-head">
          <div>
            <p className="sys-ws-meta">
              <span className={`sys-q-level ${LEVEL_CLASS[scenario.level]}`}>{scenario.level}</span>
              <span>Full-Loop · {scenario.company}</span>
              <span aria-hidden="true">·</span>
              <span>
                {scenario.minutes} {lang === "vi" ? "phút" : "min"}
              </span>
            </p>
            <h1 className="sys-ws-title" id="sc-ws-title">
              {scenario.title[lang]}
            </h1>
          </div>
          <p className="sys-cw-metric">{scenario.requirement.metrics[0]?.value}</p>
        </header>

        <ol className="sys-cw-systems is-flow" aria-label="Architecture stack">
          {scenario.stack.map((tech) => (
            <li key={tech}>{tech}</li>
          ))}
        </ol>

        {/* Top 4-Stage Stepper using CaseQuestion's exact stepper dots */}
        <ol className="sys-cw-stepper" aria-label="Scenario stages">
          {stageItems.map((st, idx) => {
            const stStat = stats.stages[idx];
            const complete = stStat.total > 0 && stStat.done === stStat.total;
            const current = st.id === stage;
            const state = current ? "is-current" : complete ? "is-graded" : "is-answered";
            return (
              <li key={st.id} className={state}>
                <button
                  type="button"
                  aria-current={current ? "step" : undefined}
                  onClick={() => setStage(st.id)}
                >
                  <span className={`sys-cw-dot${complete ? " is-full" : ""}`}>
                    {complete ? "✓" : idx + 1}
                  </span>
                  <span className="sys-cw-name">
                    {st.label} ({stStat.done}/{stStat.total})
                  </span>
                </button>
              </li>
            );
          })}
        </ol>

        {/* Main 2-column split body: left brief/sample/rubric, right single focused step */}
        <div className="sys-cw-body">
          <aside className="sys-cw-brief">
            <h4>{lang === "vi" ? "Bối cảnh chung" : "Shared Context"}</h4>
            <p className="sys-cw-prompt">{scenario.requirement.context[lang]}</p>

            <h4>{lang === "vi" ? "Yêu cầu & SLA" : "Requirements & SLA"}</h4>
            <dl className="sys-cw-reqs">
              {scenario.requirement.metrics.map((m) => (
                <div key={m.value}>
                  <dt>{m.label[lang]}</dt>
                  <dd>{m.value}</dd>
                </div>
              ))}
            </dl>

            <div className="sc-left-sample">
              <button
                type="button"
                className="sc-left-sample-toggle"
                aria-expanded={sampleOpen}
                onClick={() => setSampleOpen((v) => !v)}
              >
                <span>
                  {lang === "vi"
                    ? `Dữ liệu nguồn / Master Data (${scenario.sourceTables.length} bảng)`
                    : `Source / Master Data (${scenario.sourceTables.length} tables)`}
                </span>
                <span aria-hidden="true">{sampleOpen ? "⌄" : "›"}</span>
              </button>
              {sampleOpen && (
                <div className="sc-left-sample-body">
                  <div className="sc-sample-tabs" role="tablist">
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
                  <p className="sc-sample-role">{activeTable.role[lang]}</p>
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
                        {activeTable.rows.slice(0, 5).map((row, rIdx) => (
                          // biome-ignore lint/suspicious/noArrayIndexKey: static preview
                          <tr key={rIdx}>
                            {row.map((cell, cIdx) => (
                              // biome-ignore lint/suspicious/noArrayIndexKey: static preview
                              <td key={cIdx}>{cell === null ? "NULL" : String(cell)}</td>
                            ))}
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>
              )}
            </div>

            {/* Stage 1 graded rubric summary right in the left pane, identical to CaseQuestion */}
            {stage === "design" && designGraded && (
              <div className="sys-explained" aria-live="polite">
                <p
                  className={`sys-verdict ${designCorrectCount === scenario.designDecisions.length ? "is-right" : "is-partly"}`}
                >
                  <strong>
                    {designCorrectCount === scenario.designDecisions.length
                      ? lang === "vi"
                        ? "Đạt"
                        : "Passed"
                      : lang === "vi"
                        ? "Chưa đạt tối đa"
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

            {/* Overall 4-stage summary in the left pane on Stage 4 */}
            {stage === "qa" && (
              <div className="sc-left-summary">
                <h4>
                  {allDone
                    ? lang === "vi"
                      ? "✓ Hoàn thành trọn vòng"
                      : "✓ Full-Loop Complete"
                    : lang === "vi"
                      ? "Tiến độ 4 kỹ năng"
                      : "4-Skill Progress"}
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
          </aside>

          {/* RIGHT PANE: ONE focused step at a time */}
          <section className="sys-cw-decision" aria-live="polite">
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

            {stage === "modeling" && (
              <>
                <div className="sc-subpills" role="tablist" aria-label="Kimball modeling steps">
                  {scenario.modeling.steps.map((step, idx) => {
                    const savedDone = isDone("modeling-step", step.id);
                    const checked = modelChecked[idx];
                    const ok = savedDone || (checked && modelAnswers[idx] === step.correct);
                    const miss = checked && modelAnswers[idx] !== step.correct;
                    const shortLabel =
                      idx === 0
                        ? lang === "vi"
                          ? "2.1 · Chốt Grain"
                          : "2.1 · Grain"
                        : lang === "vi"
                          ? "2.2 · Tách Dim & SCD"
                          : "2.2 · Dim & SCD";
                    return (
                      <button
                        key={step.id}
                        type="button"
                        role="tab"
                        aria-selected={modelAt === idx}
                        className={`sc-subpill${modelAt === idx ? " is-active" : ""}${ok ? " is-ok" : miss ? " is-miss" : ""}`}
                        onClick={() => setModelAt(idx)}
                      >
                        {shortLabel}
                      </button>
                    );
                  })}
                  <button
                    type="button"
                    role="tab"
                    aria-selected={modelAt === modelingCanvasIdx}
                    className={`sc-subpill${modelAt === modelingCanvasIdx ? " is-active" : ""}${isDone("modeling", scenario.modeling.slug) ? " is-ok" : ""}`}
                    onClick={() => setModelAt(modelingCanvasIdx)}
                  >
                    {lang === "vi" ? "2.3 · Vẽ Schema Canvas" : "2.3 · Schema Canvas"}
                  </button>
                </div>

                {currentModelingStep ? (
                  <>
                    <p className="sys-cw-kicker">
                      {currentModelingStep.stepLabel[lang]}
                      <span>
                        {isDone("modeling-step", currentModelingStep.id)
                          ? lang === "vi"
                            ? "✓ ĐÃ CHỐT"
                            : "✓ VERIFIED"
                          : lang === "vi"
                            ? "TỪ MASTER / OLTP → KIMBALL"
                            : "SOURCE → KIMBALL"}
                      </span>
                    </p>
                    <p className="sys-cw-question">{currentModelingStep.prompt[lang]}</p>

                    <ul className="sys-options">
                      {currentModelingStep.options.map((opt, optIdx) => {
                        const picked = modelAnswers[modelAt] === optIdx;
                        const isRight = optIdx === currentModelingStep.correct;
                        return (
                          <li key={opt.en}>
                            <button
                              type="button"
                              className={`sys-option${picked ? " is-picked" : ""}${currentModelingChecked ? (isRight ? " is-answer" : picked ? " is-miss" : "") : ""}`}
                              aria-pressed={picked}
                              disabled={currentModelingChecked}
                              onClick={() =>
                                setModelAnswers((prev) =>
                                  prev.map((v, i) => (i === modelAt ? optIdx : v)),
                                )
                              }
                            >
                              <span className="sys-cw-mark" aria-hidden="true" />
                              <span className="sys-option-text">{opt[lang]}</span>
                            </button>
                            {currentModelingChecked && (picked || isRight) && (
                              <div className={`sys-why${isRight ? " is-answer" : ""}`}>
                                {picked && (
                                  <span className="sys-why-pick">
                                    {lang === "vi" ? "LỰA CHỌN CỦA BẠN" : "YOUR PICK"}
                                  </span>
                                )}
                                <p>
                                  {isRight
                                    ? currentModelingStep.explanation[lang]
                                    : lang === "vi"
                                      ? "Phương án này làm mất chi tiết hoặc khó bảo trì khi nghiệp vụ thay đổi. Hãy xem lại bảng OLTP/Master bên trái."
                                      : "This choice loses required detail or breaks historical consistency. Inspect the OLTP/Master tables on the left."}
                                </p>
                              </div>
                            )}
                          </li>
                        );
                      })}
                    </ul>
                  </>
                ) : (
                  <div className="sc-focused-panel">
                    <p className="sys-cw-kicker">
                      {lang === "vi"
                        ? "BƯỚC 2.3 · VẼ SCHEMA TRÊN CANVAS"
                        : "STEP 2.3 · DRAW SCHEMA ON CANVAS"}
                      <span>
                        {isDone("modeling", scenario.modeling.slug)
                          ? lang === "vi"
                            ? "✓ ĐÃ ĐẠT"
                            : "✓ PASSED"
                          : lang === "vi"
                            ? "CANVAS TỰ CHẤM"
                            : "INTERACTIVE CANVAS"}
                      </span>
                    </p>
                    <h2 className="sc-focused-title">{scenario.modeling.title[lang]}</h2>
                    <p className="sc-focused-desc">{scenario.modeling.note[lang]}</p>

                    <div className="sc-entity-box">
                      <div className="sc-transform-row">
                        <div>
                          <small className="sc-transform-label">
                            {lang === "vi" ? "Nguồn OLTP / Master Data" : "OLTP / Master Sources"}
                          </small>
                          <div className="sc-tags">
                            {scenario.sourceTables.map((t) => (
                              <span key={t.name} className="sc-tag">
                                {t.name}
                              </span>
                            ))}
                          </div>
                        </div>
                        <span className="sc-transform-arrow" aria-hidden="true">
                          →
                        </span>
                        <div>
                          <small className="sc-transform-label">
                            {lang === "vi"
                              ? "Đích Warehouse (Fact & Dim cần vẽ)"
                              : "Target Warehouse (Fact & Dims)"}
                          </small>
                          <div className="sc-tags">
                            {scenario.modeling.entities.map((ent) => (
                              <span key={ent} className="sc-tag is-target">
                                {ent}
                              </span>
                            ))}
                          </div>
                        </div>
                      </div>
                    </div>

                    <div className="sc-focused-cta">
                      <a
                        className="sys-submit"
                        href={scenario.modeling.href}
                        onClick={() => rememberActiveScenario(scenario.id)}
                      >
                        {isDone("modeling", scenario.modeling.slug)
                          ? lang === "vi"
                            ? "Mở lại canvas xem sơ đồ →"
                            : "Review Schema Canvas →"
                          : lang === "vi"
                            ? "Mở canvas vẽ Schema ngay →"
                            : "Open Schema Canvas →"}
                      </a>
                    </div>
                  </div>
                )}
              </>
            )}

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
                    ? `Viết query trên đúng bộ bảng của ${scenario.company}`
                    : `Write queries on ${scenario.company}'s shared tables`}
                </h2>
                <p className="sc-focused-desc">
                  {lang === "vi"
                    ? "Viết query trên chính các bảng Fact & Dim bạn vừa thiết kế ở Chặng 2 — chạy và chấm thật trên PostgreSQL / DuckDB / pandas / PySpark. Thanh Full-Loop ở đầu trình soạn thảo sẽ dẫn bạn đi thẳng từ bài 1 → bài 2 → Chặng 4."
                    : "Query the exact Fact & Dimension tables modeled in Stage 2 — run and grade on PostgreSQL / DuckDB / pandas / PySpark. The top Full-Loop bar guides you from Problem 1 → Problem 2 → Stage 4."}
                </p>

                <ul className="sc-ws-query-list">
                  {scenario.queries.map((q, idx) => {
                    const done = isDone("interview", q.id);
                    return (
                      <li key={q.id} className={done ? "is-done" : undefined}>
                        <a href={q.href} onClick={() => rememberActiveScenario(scenario.id)}>
                          <span className="sc-check" aria-hidden="true">
                            {done ? "✓" : idx + 1}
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
                          <span className="sc-task-go">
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
              </div>
            )}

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
                      rows={3}
                      value={qaDrafts[currentQa.id] ?? ""}
                      placeholder={
                        lang === "vi"
                          ? "Tự nhẩm hoặc ghi nhanh 2–3 ý trả lời như khi phỏng vấn thật, rồi bấm Xem tiêu chí…"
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

        {/* Clean single-row footer matching CaseQuestion.tsx — always has a clear Next CTA */}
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
                  <button type="button" className="sys-submit" onClick={() => setStage("modeling")}>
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

          {stage === "modeling" &&
            (currentModelingStep ? (
              <>
                <button
                  type="button"
                  className="sys-cw-link"
                  onClick={() => (modelAt > 0 ? setModelAt(modelAt - 1) : setStage("design"))}
                >
                  ←{" "}
                  {modelAt > 0
                    ? lang === "vi"
                      ? `Bước 2.${modelAt}`
                      : `Step 2.${modelAt}`
                    : lang === "vi"
                      ? "Chặng 1: System Design"
                      : "Stage 1: System Design"}
                </button>
                {currentModelingChecked ? (
                  <>
                    {modelAnswers[modelAt] !== currentModelingStep.correct && (
                      <button
                        type="button"
                        className="sys-cw-link"
                        onClick={retryCurrentModelingStep}
                      >
                        {lang === "vi" ? "Chọn lại" : "Try again"}
                      </button>
                    )}
                    <button
                      type="button"
                      className="sys-submit"
                      onClick={() => setModelAt(modelAt + 1)}
                    >
                      {modelAt + 1 < modelingCanvasIdx
                        ? lang === "vi"
                          ? "Tiếp: Bước 2.2 — Tách Dim & SCD →"
                          : "Next: Step 2.2 — Dim & SCD →"
                        : lang === "vi"
                          ? "Tiếp: Bước 2.3 — Vẽ Schema Canvas →"
                          : "Next: Step 2.3 — Schema Canvas →"}
                    </button>
                  </>
                ) : (
                  <button
                    type="button"
                    className="sys-submit"
                    disabled={modelAnswers[modelAt] === null}
                    onClick={checkCurrentModelingStep}
                  >
                    {lang === "vi"
                      ? `Kiểm tra Bước 2.${modelAt + 1}`
                      : `Check Step 2.${modelAt + 1}`}
                  </button>
                )}
              </>
            ) : (
              <>
                <button
                  type="button"
                  className="sys-cw-link"
                  onClick={() => setModelAt(modelingCanvasIdx - 1)}
                >
                  ← {lang === "vi" ? "Bước 2.2: Dim & SCD" : "Step 2.2: Dim & SCD"}
                </button>
                <button type="button" className="sys-submit" onClick={() => setStage("coding")}>
                  {lang === "vi"
                    ? "Tiếp: Chặng 3 — SQL / PySpark →"
                    : "Next: Stage 3 — SQL / PySpark →"}
                </button>
              </>
            ))}

          {stage === "coding" && (
            <>
              <button type="button" className="sys-cw-link" onClick={() => setStage("modeling")}>
                ← {lang === "vi" ? "Chặng 2: Data Modeling" : "Stage 2: Data Modeling"}
              </button>
              <button type="button" className="sys-submit" onClick={() => setStage("qa")}>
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
                onClick={() => (qaAt > 0 ? setQaAt(qaAt - 1) : setStage("coding"))}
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

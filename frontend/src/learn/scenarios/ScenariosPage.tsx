import { type CSSProperties, type ReactNode, useEffect, useRef, useState } from "react";
import { ReadOnlyCodeEditor } from "../../ReadOnlyCodeEditor";
import { SampleRowsTable } from "../../content/ResultComparison";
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
const BRIEF_SHARE_STORAGE_KEY = "chalkline.scenarioBriefShare";

function readBriefShare(): number {
  try {
    const v = Number.parseFloat(localStorage.getItem(BRIEF_SHARE_STORAGE_KEY) ?? "");
    return v >= 0.24 && v <= 0.62 ? v : 0.36;
  } catch {
    return 0.36;
  }
}

interface ModelDraft {
  grain: string;
  tables: string;
}

interface SavedModelRubric {
  score: number;
  bonusEarned: number;
  passed: boolean;
  tables: number;
  links: number;
}

function readSavedModelRubric(slug: string): SavedModelRubric | null {
  try {
    const raw = localStorage.getItem(`chalkline_modeling_score_${slug}`);
    if (!raw) return null;
    const parsed = JSON.parse(raw) as SavedModelRubric;
    return typeof parsed?.score === "number" ? parsed : null;
  } catch {
    return null;
  }
}

const SQL_STATEMENT =
  /\b(SELECT|MERGE\s+INTO|INSERT\s+INTO|UPDATE|DELETE\s+FROM|CREATE|WITH|GROUP\s+BY|ORDER\s+BY|PARTITION\s+BY|COUNT\(|SUM\()\b/i;

/** Renders backticked prose cleanly: SQL statements open in a read-only CodeMirror editor,
 *  while short column/status/command identifiers render as crisp inline code spans. */
function ScenarioRich({ text }: { text: string }) {
  const parts: ReactNode[] = [];
  const pattern = /`([^`]+)`/g;
  let last = 0;
  for (let m = pattern.exec(text); m; m = pattern.exec(text)) {
    if (m.index > last) parts.push(text.slice(last, m.index));
    const snippet = m[1];
    if (snippet.length >= 20 && SQL_STATEMENT.test(snippet)) {
      parts.push(
        <ReadOnlyCodeEditor key={m.index} code={snippet} language="sql" autoFormat compact />,
      );
    } else {
      parts.push(
        <code key={m.index} className="sql-code sys-code">
          {snippet}
        </code>,
      );
    }
    last = m.index + m[0].length;
  }
  if (last < text.length) parts.push(text.slice(last));
  return <>{parts}</>;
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

  const stageNames: Record<ScenarioStageId, string> = {
    design: "Design",
    modeling: "Modeling",
    coding: "SQL",
    qa: "Q&A",
  };

  return (
    <main className="ui page sc-page">
      <header className="sc-top">
        <div>
          <h1>End-to-End Scenarios</h1>
          <p className="sc-lead">
            {lang === "vi"
              ? "Luyện trọn vòng phỏng vấn từ dữ liệu nguồn OLTP / Master Data qua 4 chặng: System Design, tự thiết kế Data Model, SQL/PySpark và phản biện."
              : "Practice a full interview loop from raw OLTP / Master Data across 4 stages: System Design, blank-canvas Data Modeling, SQL/PySpark, and defense Q&A."}
          </p>
        </div>
        <PageActions />
      </header>

      <div className="sc-meta-bar">
        <span>
          {END_TO_END_SCENARIOS.length} {lang === "vi" ? "bài toán" : "scenarios"}
        </span>
        <span className="sc-meta-progress">
          {grandDone}/{grandTotal} {lang === "vi" ? "hoàn thành" : "completed"}
        </span>
      </div>

      <ul className="sc-list" aria-label="End-to-End Scenarios">
        {allStats.map(({ scenario, stats }) => (
          <li key={scenario.id}>
            <a
              className="sc-row"
              href={hrefOf({ name: "practice", area: "scenarios", item: scenario.id })}
              onClick={() => rememberActiveScenario(scenario.id)}
            >
              <div className="sc-row-main">
                <p className="sc-row-kicker">
                  <span className={`sys-q-level ${LEVEL_CLASS[scenario.level]}`}>
                    {scenario.level}
                  </span>
                  <span>{scenario.company}</span>
                  <span aria-hidden="true">·</span>
                  <span>{scenario.domain[lang]}</span>
                  <span aria-hidden="true">·</span>
                  <span>
                    {scenario.minutes} {lang === "vi" ? "phút" : "min"}
                  </span>
                </p>
                <h2>{scenario.title[lang]}</h2>
                <p className="sc-row-desc">
                  <ScenarioRich text={scenario.summary[lang]} />
                </p>
                <p className="sc-row-sources">
                  {scenario.sourceTables.map((t) => t.name).join("  ·  ")}
                </p>
              </div>
              <div className="sc-row-side">
                <div className="sc-row-stages">
                  {stats.stages.map((s) => (
                    <span
                      key={s.id}
                      className={s.total > 0 && s.done === s.total ? "is-done" : undefined}
                    >
                      {stageNames[s.id]} {s.done}/{s.total}
                    </span>
                  ))}
                </div>
                <span className="sc-row-go" aria-hidden="true">
                  {stats.done > 0
                    ? lang === "vi"
                      ? "Tiếp tục →"
                      : "Continue →"
                    : lang === "vi"
                      ? "Mở bài →"
                      : "Open →"}
                </span>
              </div>
            </a>
          </li>
        ))}
      </ul>
    </main>
  );
}

/** Reuses Chalkline's native CaseQuestion (.sys-cw) structure verbatim — no extra chrome. */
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
  const bodyRef = useRef<HTMLDivElement>(null);
  const [briefShare, setBriefShare] = useState<number>(readBriefShare);
  const resizeBrief = (value: number) => {
    const clamped = Math.min(0.62, Math.max(0.24, value));
    setBriefShare(clamped);
    try {
      localStorage.setItem(BRIEF_SHARE_STORAGE_KEY, String(clamped));
    } catch {
      // Ignore storage errors.
    }
  };

  // Stage 1: System Design
  const [designAt, setDesignAt] = useState(0);
  const [designAnswers, setDesignAnswers] = useState<(number | null)[]>(() =>
    scenario.designDecisions.map(() => null),
  );
  const [designGraded, setDesignGraded] = useState(false);

  // Stage 2: Open-ended Data Modeling scratchpad
  const [modelDraft, setModelDraft] = useState<ModelDraft>(() => readModelDraft(scenario.id));

  // Stage 4: Self-Check Q&A
  const [qaAt, setQaAt] = useState(0);
  const [qaRevealed, setQaRevealed] = useState<Record<string, boolean>>({});
  const [qaDrafts, setQaDrafts] = useState<Record<string, string>>({});
  const [rubricScores, setRubricScores] = useState<Record<string, number[]>>(readRubricScores);

  useEffect(() => {
    rememberActiveScenario(scenario.id);
    const staged = consumeScenarioStage(scenario.id);
    if (staged) setStage(staged);
    setDesignAt(0);
    setDesignAnswers(scenario.designDecisions.map(() => null));
    setDesignGraded(false);
    setModelDraft(readModelDraft(scenario.id));
    setQaAt(0);
    setQaRevealed({});
    setQaDrafts({});
  }, [scenario.id, scenario.designDecisions]);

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
  const modelingPassed = isDone("modeling", scenario.modeling.slug);
  const modelingRubric = readSavedModelRubric(scenario.modeling.slug);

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
    { id: "qa", label: lang === "vi" ? "Phản biện" : "Self-Check" },
  ];

  const qaPointsTotal = scenario.qa.reduce((sum, item) => sum + item.keyPoints[lang].length, 0);
  const qaPointsHit = scenario.qa.reduce(
    (sum, item) => sum + (rubricScores[item.id]?.length ?? 0),
    0,
  );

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
              <span className={`sys-ws-level ${LEVEL_CLASS[scenario.level]}`}>
                {scenario.level}
              </span>
              <span>{scenario.company}</span>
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

        <ol className="sys-cw-systems is-flow" aria-label="Systems">
          {scenario.stack.map((tech) => (
            <li key={tech}>{tech}</li>
          ))}
        </ol>

        <ol className="sys-cw-stepper" aria-label="Stages">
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

        <div
          className="sys-cw-body sc-split-body"
          ref={bodyRef}
          style={{ "--sc-brief-share": `${briefShare * 100}%` } as CSSProperties}
        >
          {/* LEFT PANE: Context, SLA, and native collapsible SampleRowsTable disclosures (no tabs) */}
          <aside className="sys-cw-brief">
            <h4>{lang === "vi" ? "Bối cảnh" : "Context"}</h4>
            <p className="sys-cw-prompt">{scenario.requirement.context[lang]}</p>

            <h4>{lang === "vi" ? "Yêu cầu & SLA" : "Requirements"}</h4>
            <dl className="sys-cw-reqs">
              {scenario.requirement.metrics.map((m) => (
                <div key={m.value}>
                  <dt>{m.label[lang]}</dt>
                  <dd>{m.value}</dd>
                </div>
              ))}
            </dl>

            <h4>
              {lang === "vi"
                ? `Dữ liệu nguồn OLTP / Master (${scenario.sourceTables.length})`
                : `Raw OLTP / Master Data (${scenario.sourceTables.length})`}
            </h4>
            <div className="sc-sample-list">
              {scenario.sourceTables.map((t, idx) => (
                <details
                  key={`${scenario.id}-${stage}-${t.name}`}
                  className="sc-sample-item"
                  open={stage === "modeling" && idx === 0}
                >
                  <summary>
                    <code>{t.name}</code>
                    <span className="sc-sample-rows">
                      {t.rows.length} {t.rows.length === 1 ? "row" : "rows"}
                    </span>
                  </summary>
                  <p className="sc-table-role">{t.role[lang]}</p>
                  <SampleRowsTable title={t.name} columns={t.columns} rows={t.rows} />
                </details>
              ))}
            </div>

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
                <div className="sc-note-block">
                  <h4>{lang === "vi" ? "Giải thích" : "Explanation"}</h4>
                  <p>
                    <ScenarioRich text={currentDecision.explanation[lang]} />
                  </p>
                  <h4>Trade-off</h4>
                  <p>
                    <ScenarioRich text={currentDecision.tradeoff[lang]} />
                  </p>
                </div>
              </div>
            )}

            {stage === "qa" && (
              <div className="sc-note-block">
                <h4>{lang === "vi" ? "Tổng kết 4 chặng" : "4-Stage Progress"}</h4>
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
                  <p className="sc-muted-line">
                    {lang === "vi" ? "Ý chính phản biện:" : "Rubric points:"} {qaPointsHit}/
                    {qaPointsTotal}
                  </p>
                )}
              </div>
            )}
          </aside>

          <div
            className="sc-width-split"
            role="separator"
            aria-orientation="vertical"
            aria-label={lang === "vi" ? "Kéo chỉnh độ rộng cột trái" : "Resize brief panel"}
            aria-valuemin={24}
            aria-valuemax={62}
            aria-valuenow={Math.round(briefShare * 100)}
            tabIndex={0}
            onPointerDown={(e) => {
              e.preventDefault();
              e.currentTarget.setPointerCapture(e.pointerId);
              e.currentTarget.dataset.dragging = "true";
            }}
            onLostPointerCapture={(e) => delete e.currentTarget.dataset.dragging}
            onPointerMove={(e) => {
              const box = bodyRef.current?.getBoundingClientRect();
              if (!box || !e.currentTarget.hasPointerCapture(e.pointerId)) return;
              resizeBrief((e.clientX - box.left) / box.width);
            }}
            onKeyDown={(e) => {
              if (e.key === "ArrowLeft" || e.key === "ArrowRight") {
                e.preventDefault();
                resizeBrief(briefShare + (e.key === "ArrowLeft" ? -0.03 : 0.03));
              }
            }}
          />

          {/* RIGHT PANE: clean, unboxed content per stage */}
          <section className="sys-cw-decision" aria-live="polite">
            {stage === "design" && (
              <>
                <div className="sc-inline-nav" role="tablist" aria-label="Decisions">
                  {scenario.designDecisions.map((d, idx) => {
                    const ok = designGraded && designAnswers[idx] === d.correct;
                    const miss = designGraded && designAnswers[idx] !== d.correct;
                    return (
                      <button
                        key={d.id}
                        type="button"
                        role="tab"
                        aria-selected={idx === designAt}
                        className={ok ? "is-ok" : miss ? "is-miss" : undefined}
                        onClick={() => setDesignAt(idx)}
                      >
                        {lang === "vi" ? `Quyết định ${idx + 1}` : `Decision ${idx + 1}`}
                      </button>
                    );
                  })}
                  {scenario.deepDesignLink && (
                    <a
                      className="sc-inline-ext"
                      href={scenario.deepDesignLink.href}
                      onClick={() => rememberActiveScenario(scenario.id)}
                    >
                      {lang === "vi" ? "Case 5 bước mở rộng ↗" : "5-step deep case ↗"}
                    </a>
                  )}
                </div>

                <p className="sys-cw-kicker">
                  {currentDecision.stepLabel[lang]}
                  <span>{lang === "vi" ? "CHỌN MỘT PHƯƠNG ÁN" : "PICK ONE"}</span>
                </p>
                <p className="sys-cw-question">
                  <ScenarioRich text={currentDecision.prompt[lang]} />
                </p>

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
                          <span className="sys-option-text">
                            <ScenarioRich text={opt[lang]} />
                          </span>
                        </button>
                        {designGraded && (picked || isRight) && (
                          <div className={`sys-why${isRight ? " is-answer" : ""}`}>
                            {picked && (
                              <span className="sys-why-pick">
                                {lang === "vi" ? "LỰA CHỌN CỦA BẠN" : "YOUR PICK"}
                              </span>
                            )}
                            <p>
                              {isRight ? (
                                <ScenarioRich text={currentDecision.explanation[lang]} />
                              ) : lang === "vi" ? (
                                "Phương án này không đáp ứng đúng SLA hoặc tính idempotent của bài toán."
                              ) : (
                                "This option does not satisfy the scenario's SLA or idempotency constraints."
                              )}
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
              <div className="sc-editorial">
                <p className="sys-cw-kicker">
                  {lang === "vi" ? "CHẶNG 2 / 4 · DATA MODELING" : "STAGE 2 / 4 · DATA MODELING"}
                  <span>
                    {modelingPassed
                      ? lang === "vi"
                        ? "ĐÃ ĐẠT"
                        : "PASSED"
                      : lang === "vi"
                        ? "TỰ THIẾT KẾ TỪ TRANG TRẮNG"
                        : "OPEN-ENDED DESIGN"}
                  </span>
                </p>

                <h2 className="sc-h2">{scenario.modeling.title[lang]}</h2>
                <p className="sc-prose">
                  <ScenarioRich text={scenario.modeling.note[lang]} />
                </p>

                <div className="sc-section">
                  <h4>
                    {lang === "vi"
                      ? "Câu hỏi nghiệp vụ mô hình cần trả lời"
                      : "Business questions to support"}
                  </h4>
                  <ul className="sc-bullets">
                    {scenario.modeling.businessQuestions[lang].map((q) => (
                      <li key={q}>
                        <ScenarioRich text={q} />
                      </li>
                    ))}
                  </ul>
                </div>

                <div className="sc-section">
                  <h4>
                    {lang === "vi"
                      ? "Ràng buộc thực tế từ dữ liệu nguồn"
                      : "Constraints from raw source data"}
                  </h4>
                  <ul className="sc-bullets">
                    {scenario.modeling.constraints[lang].map((c) => (
                      <li key={c}>
                        <ScenarioRich text={c} />
                      </li>
                    ))}
                  </ul>
                </div>

                <hr className="sc-rule" />

                <div className="sc-section">
                  <h4>
                    {lang === "vi"
                      ? "Nháp Grain & Fact / Dimension (tự lưu, tùy chọn)"
                      : "Grain & Fact / Dimension notes (auto-saved, optional)"}
                  </h4>
                  <div className="sc-draft-stack">
                    <input
                      type="text"
                      className="sc-input"
                      value={modelDraft.grain}
                      placeholder={
                        lang === "vi"
                          ? "Grain bảng Fact: 1 dòng đại diện cho gì?"
                          : "Fact grain: what does one row represent?"
                      }
                      onChange={(e) => updateModelDraft({ grain: e.target.value })}
                    />
                    <textarea
                      className="sc-input"
                      rows={3}
                      value={modelDraft.tables}
                      placeholder={
                        lang === "vi"
                          ? "Tự ghi các bảng Fact, Dimension, khóa ngoại hoặc chiến lược SCD trước khi vẽ…"
                          : "Jot down your Fact/Dimension tables, FKs, and SCD choices before drawing…"
                      }
                      onChange={(e) => updateModelDraft({ tables: e.target.value })}
                    />
                  </div>
                </div>

                <div className="sc-action-row">
                  <a
                    className="sys-submit"
                    href={scenario.modeling.href}
                    onClick={() => rememberActiveScenario(scenario.id)}
                  >
                    {modelingPassed
                      ? lang === "vi"
                        ? "Xem lại Schema Canvas →"
                        : "Review Schema Canvas →"
                      : lang === "vi"
                        ? "Mở Schema Canvas tự vẽ →"
                        : "Open blank Schema Canvas →"}
                  </a>
                  <span className="sc-action-hint">
                    {modelingRubric
                      ? `Smart Rubric: ${modelingRubric.score}/100${modelingRubric.bonusEarned > 0 ? ` (+${modelingRubric.bonusEarned} bonus)` : ""} · ${modelingRubric.tables} ${modelingRubric.tables === 1 ? "table" : "tables"}, ${modelingRubric.links} ${modelingRubric.links === 1 ? "link" : "links"}`
                      : modelingPassed
                        ? `${lang === "vi" ? "Đã đạt:" : "Verified:"} ${scenario.modeling.entities.join(", ")}`
                        : lang === "vi"
                          ? "Tự tạo bảng, cột, PK/FK — chấm tự động theo Rubric 100đ."
                          : "Create tables, columns & FKs freely — auto-graded with a 100-point rubric."}
                  </span>
                </div>
              </div>
            )}

            {stage === "coding" && (
              <div className="sc-editorial">
                <p className="sys-cw-kicker">
                  {lang === "vi" ? "CHẶNG 3 / 4 · SQL / PYSPARK" : "STAGE 3 / 4 · SQL / PYSPARK"}
                  <span>
                    {stats.stages[2].done}/{stats.stages[2].total}{" "}
                    {lang === "vi" ? "ĐÃ ĐẠT" : "SOLVED"}
                  </span>
                </p>

                <h2 className="sc-h2">
                  {lang === "vi"
                    ? `Viết truy vấn trên kho dữ liệu ${scenario.company}`
                    : `Write queries on ${scenario.company}'s warehouse`}
                </h2>
                <p className="sc-prose">
                  {lang === "vi"
                    ? "Chấm thật trên PostgreSQL, DuckDB, pandas hoặc PySpark. Thanh điều hướng trên trình soạn thảo sẽ dẫn tiếp từ bài 1 sang bài 2 rồi Chặng 4."
                    : "Graded live on PostgreSQL, DuckDB, pandas, or PySpark. The top bar in the editor walks you through Problem 1 → Problem 2 → Stage 4."}
                </p>

                <ul className="sc-query-list">
                  {scenario.queries.map((q) => {
                    const done = isDone("interview", q.id);
                    return (
                      <li key={q.id}>
                        <a
                          className={`sc-query-row${done ? " is-done" : ""}`}
                          href={q.href}
                          onClick={() => rememberActiveScenario(scenario.id)}
                        >
                          <span className="sc-query-mark" aria-hidden="true">
                            {done ? "✓" : "○"}
                          </span>
                          <span className="sc-query-body">
                            <strong>{q.title[lang]}</strong>
                            <small>{q.note[lang]}</small>
                            <span className="sc-query-meta">
                              {q.badge} · {q.tablesUsed.join(", ")}
                            </span>
                          </span>
                          <span className="sc-query-go">
                            {done
                              ? lang === "vi"
                                ? "Đã đạt →"
                                : "Solved →"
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

            {stage === "qa" && (
              <>
                <div className="sc-inline-nav" role="tablist" aria-label="Follow-up questions">
                  {scenario.qa.map((item, idx) => {
                    const done = isDone("qa", item.id);
                    return (
                      <button
                        key={item.id}
                        type="button"
                        role="tab"
                        aria-selected={idx === qaAt}
                        className={done ? "is-ok" : undefined}
                        onClick={() => setQaAt(idx)}
                      >
                        {lang === "vi" ? `Câu ${idx + 1}` : `Q${idx + 1}`}
                        {done ? " ✓" : ""}
                      </button>
                    );
                  })}
                </div>

                <p className="sys-cw-kicker">
                  {currentQa.stageRef[lang]}
                  <span>
                    {currentQaDone
                      ? `${currentQaChecked.length}/${currentQa.keyPoints[lang].length} ${lang === "vi" ? "Ý CHÍNH" : "POINTS"}`
                      : lang === "vi"
                        ? "TỰ TRẢ LỜI TRƯỚC KHI MỞ ĐÁP ÁN"
                        : "ANSWER BEFORE REVEALING"}
                  </span>
                </p>
                <p className="sys-cw-question">
                  <ScenarioRich text={currentQa.question[lang]} />
                </p>

                {!currentQaRevealed ? (
                  <div className="sc-qa-think">
                    <textarea
                      className="sc-input"
                      rows={4}
                      value={qaDrafts[currentQa.id] ?? ""}
                      placeholder={
                        lang === "vi"
                          ? "Ghi nhanh 2–3 ý trả lời như khi phỏng vấn thật, rồi bấm Xem tiêu chí…"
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
                  <div className="sc-qa-review">
                    <h4 className="sc-subhead">
                      {lang === "vi" ? "Ý chính cần nêu" : "Key points to cover"}
                    </h4>
                    <div className="sc-checks">
                      {currentQa.keyPoints[lang].map((pt, ptIdx) => {
                        const checked = currentQaChecked.includes(ptIdx);
                        return (
                          <label key={pt} className={`sc-check-row${checked ? " is-checked" : ""}`}>
                            <input
                              type="checkbox"
                              checked={checked}
                              onChange={() => toggleQaPoint(currentQa.id, ptIdx)}
                            />
                            <span>
                              <ScenarioRich text={pt} />
                            </span>
                          </label>
                        );
                      })}
                    </div>

                    <div className="sc-answer-prose">
                      <h4>{lang === "vi" ? "Đáp án mẫu" : "Model answer"}</h4>
                      {currentQa.answer[lang].map((p) => (
                        <p key={p}>
                          <ScenarioRich text={p} />
                        </p>
                      ))}
                    </div>
                  </div>
                )}
              </>
            )}
          </section>
        </div>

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
                      ? `Quyết định ${designAt + 2}/${scenario.designDecisions.length} →`
                      : `Decision ${designAt + 2}/${scenario.designDecisions.length} →`}
                  </button>
                ) : (
                  <button type="button" className="sys-submit" onClick={() => setStage("modeling")}>
                    {lang === "vi" ? "Sang Data Modeling →" : "Next: Data Modeling →"}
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
              <button type="button" className="sys-cw-link" onClick={() => setStage("design")}>
                ← System Design
              </button>
              <button type="button" className="sys-submit" onClick={() => setStage("coding")}>
                {lang === "vi" ? "Sang SQL / PySpark →" : "Next: SQL / PySpark →"}
              </button>
            </>
          )}

          {stage === "coding" && (
            <>
              <button type="button" className="sys-cw-link" onClick={() => setStage("modeling")}>
                ← Data Modeling
              </button>
              <button type="button" className="sys-submit" onClick={() => setStage("qa")}>
                {lang === "vi" ? "Sang Phản biện →" : "Next: Self-Check →"}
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
                ← {qaAt > 0 ? (lang === "vi" ? "Câu trước" : "Previous") : "SQL / PySpark"}
              </button>
              {currentQaRevealed && (
                <button type="button" className="sys-submit" onClick={confirmCurrentQa}>
                  {qaAt < scenario.qa.length - 1
                    ? lang === "vi"
                      ? `Lưu & Câu ${qaAt + 2} →`
                      : `Save & Q${qaAt + 2} →`
                    : lang === "vi"
                      ? `Lưu kết quả (${currentQaChecked.length}/${currentQa.keyPoints[lang].length})`
                      : `Save (${currentQaChecked.length}/${currentQa.keyPoints[lang].length})`}
                </button>
              )}
              {qaAt === scenario.qa.length - 1 && currentQaDone && nextScenario && (
                <a
                  className="sys-submit"
                  href={hrefOf({ name: "practice", area: "scenarios", item: nextScenario.id })}
                  onClick={() => rememberActiveScenario(nextScenario.id)}
                >
                  {lang === "vi"
                    ? `Bài tiếp: ${nextScenario.company} →`
                    : `Next: ${nextScenario.company} →`}
                </a>
              )}
            </>
          )}
        </footer>
      </article>
    </main>
  );
}

import { type CSSProperties, type ReactNode, useEffect, useRef, useState } from "react";
import { ReadOnlyCodeEditor } from "../../ReadOnlyCodeEditor";
import { SampleRowsTable } from "../../content/ResultComparison";
import { useContentLang } from "../../content/lang";
import "../../content/practice-editor.css";
import { PageActions } from "../PageActions";
import { EmbeddedInterviewProblem } from "../interviews/InterviewPage";
import { hrefOf } from "../router";
import { LEVEL_CLASS } from "../system/Notes";
import "../system/system.css";
import { useUnifiedProgress } from "../unifiedProgress";
import { ScenarioModelingStage } from "./ScenarioModelingStage";
import {
  type ScenarioStageId,
  consumeScenarioStage,
  rememberActiveScenario,
} from "./scenarioContext";
import { END_TO_END_SCENARIOS, type EndToEndScenario, type SampleTable } from "./scenariosData";
import "./scenarios.css";

const DEFENSE_STORAGE_KEY = "chalkline.scenarioDefense";
const BRIEF_SHARE_STORAGE_KEY = "chalkline.scenarioBriefShare";
const GUIDE_SEEN_KEY = "chalkline.scenarioGuideSeen";

function readBriefShare(): number {
  try {
    const v = Number.parseFloat(localStorage.getItem(BRIEF_SHARE_STORAGE_KEY) ?? "");
    return v >= 0.24 && v <= 0.56 ? v : 0.36;
  } catch {
    return 0.36;
  }
}

function readJsonMap<T>(key: string): Record<string, T> {
  try {
    const raw = localStorage.getItem(key);
    if (!raw) return {};
    const parsed: unknown = JSON.parse(raw);
    return parsed && typeof parsed === "object" ? (parsed as Record<string, T>) : {};
  } catch {
    return {};
  }
}

function writeJsonMap<T>(key: string, value: Record<string, T>): void {
  try {
    localStorage.setItem(key, JSON.stringify(value));
  } catch {
    // Ignore storage errors.
  }
}

function hasSeenGuide(): boolean {
  try {
    return localStorage.getItem(GUIDE_SEEN_KEY) === "v1";
  } catch {
    return false;
  }
}

function markGuideSeen(): void {
  try {
    localStorage.setItem(GUIDE_SEEN_KEY, "v1");
  } catch {
    // Ignore storage errors.
  }
}

/** Only standalone full SQL statements open in a block CodeMirror editor; inline expressions
 *  like `COUNT(DISTINCT order_id)` always stay inline monospace spans. */
const SQL_STATEMENT =
  /^\s*(SELECT|WITH|MERGE\s+INTO|INSERT\s+INTO|UPDATE|DELETE\s+FROM|CREATE\s+(TABLE|VIEW|INDEX))\b/i;

function ScenarioRich({ text }: { text: string }) {
  const parts: ReactNode[] = [];
  const pattern = /(`[^`]+`|\*\*[^*]+\*\*)/g;
  let last = 0;
  for (let m = pattern.exec(text); m; m = pattern.exec(text)) {
    if (m.index > last) parts.push(text.slice(last, m.index));
    const token = m[0];
    if (token.startsWith("**")) {
      parts.push(<strong key={m.index}>{token.slice(2, -2)}</strong>);
    } else {
      const snippet = token.slice(1, -1);
      if (snippet.trim().length >= 32 && SQL_STATEMENT.test(snippet)) {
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
    }
    last = m.index + token.length;
  }
  if (last < text.length) parts.push(text.slice(last));
  return <>{parts}</>;
}

function SourceTablesAccordion({
  tables,
  lang,
  defaultOpenFirst = false,
}: {
  tables: SampleTable[];
  lang: "vi" | "en";
  defaultOpenFirst?: boolean;
}) {
  return (
    <div className="sc-sample-list">
      {tables.map((t, idx) => (
        <details key={t.name} className="sc-sample-item" open={defaultOpenFirst && idx === 0}>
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
  );
}

function BeforeYouStartModal({
  lang,
  onClose,
}: {
  lang: "vi" | "en";
  onClose: () => void;
}) {
  const [step, setStep] = useState<0 | 1>(0);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [onClose]);

  const finish = () => {
    markGuideSeen();
    onClose();
  };

  return (
    <div
      className="sc-modal-backdrop"
      role="presentation"
      onClick={(e) => {
        if (e.target === e.currentTarget) finish();
      }}
      onKeyDown={(e) => {
        if (e.key === "Escape") finish();
      }}
    >
      <dialog open className="sc-modal" aria-labelledby="sc-guide-title">
        <header className="sc-modal-head">
          <p className="sc-modal-kicker">BEFORE YOU START · {step + 1} / 2</p>
          <h2 id="sc-guide-title">
            {step === 0
              ? lang === "vi"
                ? "4 quyết định cốt lõi từ OLTP → Dashboard"
                : "The 4 core decisions from OLTP to Dashboard"
              : lang === "vi"
                ? "Cách hệ thống chấm bài bằng dữ liệu thật"
                : "How your decisions are checked on real data"}
          </h2>
        </header>

        {step === 0 ? (
          <ul className="sc-modal-list">
            <li>
              <strong>1. System Design</strong>
              <span>
                {lang === "vi"
                  ? "Chốt 4 lớp pipeline: Ingestion/CDC → Partitioning & Skew → Idempotent MERGE/Late Data → Cổng kiểm định WAP."
                  : "Lock 4 pipeline layers: Ingestion/CDC → Partitioning & Skew → Idempotent MERGE/Late Data → WAP quality gate."}
              </span>
            </li>
            <li>
              <strong>2. Data Modeling & Công thức Fact</strong>
              <span>
                {lang === "vi"
                  ? "Tự chốt Business Process, kiểm tra Grain trên dòng thật, gắn Dim + SCD2 và tự viết công thức SQL cho từng Measure trên Fact."
                  : "Declare Business Process, check Grain on real rows, map Dimensions + SCD2, and write real SQL formulas for each Fact measure."}
              </span>
            </li>
            <li>
              <strong>3. SQL / PySpark</strong>
              <span>
                {lang === "vi"
                  ? "Truy vấn trực tiếp trên mô hình phân tích ngay trong IDE cùng dữ liệu nguồn xuyên suốt."
                  : "Write analytical SQL/PySpark inside the inline IDE against the exact warehouse schema."}
              </span>
            </li>
            <li>
              <strong>4. Phản biện Production</strong>
              <span>
                {lang === "vi"
                  ? "Đối mặt 3 tình huống sau 6 tháng Go-Live: nghẽn quy mô 10×, đổi nghiệp vụ và bắt bệnh sai số liệu ngầm từ bảng diff."
                  : "Handle 3 post-launch curveballs: 10× scale bottleneck, schema evolution, and diagnosing a real OLTP-vs-BI diff."}
              </span>
            </li>
          </ul>
        ) : (
          <div className="sc-modal-body">
            <p className="sc-modal-lead">
              {lang === "vi"
                ? "Không chấm kiểu thuộc lòng đáp án cứng. Ở Chặng 2 (Data Modeling), mô hình và công thức của bạn được chạy thử trực tiếp trên dữ liệu mẫu OLTP và bản đột biến Time-2:"
                : "There is no rote answer key. In Stage 2, your schema and SQL formulas are executed live against the raw OLTP export plus a Time-2 mutation snapshot:"}
            </p>
            <ul className="sc-modal-list is-compact">
              <li>
                <strong>Grain</strong>
                <span>
                  {lang === "vi"
                    ? "Đếm dòng thật đối chiếu với dữ liệu gốc — phát hiện ngay dòng bị gộp thiếu hoặc nhân đôi."
                    : "Counts real rows vs the export — surfacing colliding or duplicated rows immediately."}
                </span>
              </li>
              <li>
                <strong>Keys &amp; Joins</strong>
                <span>
                  {lang === "vi"
                    ? "Đảm bảo Surrogate Key SCD2 chuẩn và nối 1:1 sạch, không NULL thưa hay fanout M:N."
                    : "Checks SCD2 surrogate keys, sparse-NULL traps, and 1:1 FK join safety."}
                </span>
              </li>
              <li>
                <strong>Formulas</strong>
                <span>
                  <ScenarioRich
                    text={
                      lang === "vi"
                        ? "Chạy công thức Fact của bạn từng dòng để bắt lỗi lấy `list_price`, quên lọc `refunded`, `ELSE 0` hoặc cộng lặp `shipping_fee`."
                        : "Evaluates your formula row-by-row to catch `list_price`, unfiltered refunds, `ELSE 0`, and `shipping_fee` double-counting."
                    }
                  />
                </span>
              </li>
              <li>
                <strong>History (Time-2)</strong>
                <span>
                  {lang === "vi"
                    ? "Giả lập Master Data đổi giá/danh mục tháng sau để kiểm chứng báo cáo tháng cũ đứng yên."
                    : "Simulates next-month price/category mutations to prove closed historical reports never drift."}
                </span>
              </li>
            </ul>
          </div>
        )}

        <footer className="sc-modal-foot">
          <button type="button" className="btn btn-quiet btn-small" onClick={finish}>
            {lang === "vi" ? "Bỏ qua" : "Skip"}
          </button>
          <div className="sc-work-foot-end">
            {step === 1 && (
              <button type="button" className="btn btn-small" onClick={() => setStep(0)}>
                ← {lang === "vi" ? "Quay lại" : "Back"}
              </button>
            )}
            {step === 0 ? (
              <button
                type="button"
                className="btn btn-primary btn-small"
                onClick={() => setStep(1)}
              >
                {lang === "vi" ? "Cách chấm bài →" : "How checks work →"}
              </button>
            ) : (
              <button type="button" className="btn btn-primary btn-small" onClick={finish}>
                {lang === "vi" ? "Bắt đầu làm bài" : "Start Scenario"}
              </button>
            )}
          </div>
        </footer>
      </dialog>
    </div>
  );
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
    qa: lang === "vi" ? "Phản biện" : "Defense",
  };

  return (
    <main className="ui page sc-page">
      <header className="sc-top">
        <div>
          <h1>End-to-End Scenarios</h1>
          <p className="sc-lead">
            {lang === "vi"
              ? "Luyện trọn vòng phỏng vấn từ dữ liệu nguồn OLTP / Master Data qua 4 chặng liền mạch trên 1 màn hình: 4 quyết định System Design, Modeling kiểm thử dữ liệu thật (kèm công thức Fact), SQL/PySpark và Phản biện sự cố."
              : "Practice a full interview loop across 4 inline stages in one workbench: 4 pipeline decisions, live-data Grain/SCD/Formula modeling, inline SQL/PySpark IDE, and post-go-live Defense."}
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

const STAGE_ORDER: ScenarioStageId[] = ["design", "modeling", "coding", "qa"];

/** Full-viewport 100dvh 4-stage inline IDE workbench. */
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
  const [guideOpen, setGuideOpen] = useState<boolean>(() => !hasSeenGuide());
  const splitRef = useRef<HTMLDivElement>(null);
  const [briefShare, setBriefShare] = useState<number>(readBriefShare);
  const resizeBrief = (value: number) => {
    const clamped = Math.min(0.56, Math.max(0.24, value));
    setBriefShare(clamped);
    try {
      localStorage.setItem(BRIEF_SHARE_STORAGE_KEY, String(clamped));
    } catch {
      // Ignore storage errors.
    }
  };

  // Stage 1: System Design (4 sequential decisions)
  const [designAt, setDesignAt] = useState(0);
  const [designAnswers, setDesignAnswers] = useState<(number | null)[]>(() =>
    scenario.designDecisions.map(() => null),
  );
  const [designGraded, setDesignGraded] = useState(false);

  // Stage 3: Active embedded SQL/PySpark problem
  const [activeQueryIdx, setActiveQueryIdx] = useState(0);
  const [showCodingContext, setShowCodingContext] = useState(false);

  // Stage 4: Auto-graded multi-select Bar-Raiser Production Defense
  const [qaAt, setQaAt] = useState(0);
  const [defensePicks, setDefensePicks] = useState<Record<string, number[]>>(() =>
    readJsonMap<number[]>(DEFENSE_STORAGE_KEY),
  );
  const [defenseGraded, setDefenseGraded] = useState<Record<string, boolean>>({});

  useEffect(() => {
    rememberActiveScenario(scenario.id);
    const staged = consumeScenarioStage(scenario.id);
    if (staged) setStage(staged);
    setDesignAt(0);
    setDesignAnswers(scenario.designDecisions.map(() => null));
    setDesignGraded(false);
    setActiveQueryIdx(0);
    setShowCodingContext(false);
    setQaAt(0);
    setDefenseGraded({});
  }, [scenario.id, scenario.designDecisions]);

  const stats = scenarioStats(scenario, isDone);
  const scenarioIndex = END_TO_END_SCENARIOS.findIndex((s) => s.id === scenario.id);
  const nextScenario = END_TO_END_SCENARIOS[(scenarioIndex + 1) % END_TO_END_SCENARIOS.length];
  const stageIdx = STAGE_ORDER.indexOf(stage);
  const prevStage = stageIdx > 0 ? STAGE_ORDER[stageIdx - 1] : null;
  const nextStage = stageIdx < STAGE_ORDER.length - 1 ? STAGE_ORDER[stageIdx + 1] : null;

  const stageItems: { id: ScenarioStageId; label: string }[] = [
    { id: "design", label: "System Design" },
    { id: "modeling", label: "Data Modeling" },
    { id: "coding", label: "SQL / PySpark" },
    { id: "qa", label: lang === "vi" ? "Phản biện" : "Defense" },
  ];

  // Stage 1 handlers
  const designCorrectCount = scenario.designDecisions.filter(
    (d, i) => designAnswers[i] === d.correct,
  ).length;
  const designScorePct = Math.round(
    (100 * designCorrectCount) / Math.max(1, scenario.designDecisions.length),
  );
  const currentDecision = scenario.designDecisions[designAt];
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

  // Stage 3 active problem
  const safeQueryIdx = Math.min(activeQueryIdx, Math.max(0, scenario.queries.length - 1));
  const activeQuery = scenario.queries[safeQueryIdx];

  // Stage 4 Defense handlers
  const currentQa = scenario.qa[qaAt];
  const currentPicks = defensePicks[currentQa.id] ?? [];
  const currentGraded = Boolean(defenseGraded[currentQa.id]);
  const currentQaDone = isDone("qa", currentQa.id);
  const currentValidCount = currentQa.defenseOptions.filter((o) => o.valid).length;
  const isPerfectDefense = currentQa.defenseOptions.every(
    (opt, idx) => currentPicks.includes(idx) === opt.valid,
  );

  const toggleDefenseOption = (qaId: string, optIdx: number) => {
    if (defenseGraded[qaId]) return;
    setDefensePicks((prev) => {
      const list = prev[qaId] ?? [];
      const updated = list.includes(optIdx) ? list.filter((x) => x !== optIdx) : [...list, optIdx];
      const next = { ...prev, [qaId]: updated };
      writeJsonMap(DEFENSE_STORAGE_KEY, next);
      return next;
    });
  };

  const gradeDefense = () => {
    setDefenseGraded((prev) => ({ ...prev, [currentQa.id]: true }));
    if (isPerfectDefense) {
      mark("qa", currentQa.id);
    }
  };

  const retryDefense = () => {
    setDefenseGraded((prev) => ({ ...prev, [currentQa.id]: false }));
    setDefensePicks((prev) => {
      const next = { ...prev, [currentQa.id]: [] };
      writeJsonMap(DEFENSE_STORAGE_KEY, next);
      return next;
    });
  };

  return (
    <main className="ui sc-wb">
      {guideOpen && <BeforeYouStartModal lang={lang} onClose={() => setGuideOpen(false)} />}

      {/* Row 1: Compact 46px Header */}
      <header className="sc-wb-top">
        <div className="sc-wb-top-start">
          <PageActions placement="toolbar" />
          <a className="sc-wb-back" href={hrefOf({ name: "practice", area: "scenarios" })}>
            <span aria-hidden="true">‹</span> Scenarios
          </a>
          <span className="sc-wb-sep" aria-hidden="true" />
          <span className={`sys-ws-level ${LEVEL_CLASS[scenario.level]}`}>{scenario.level}</span>
          <h1 id="sc-ws-title">{scenario.title[lang]}</h1>
        </div>
        <div className="sc-wb-top-end">
          <button type="button" className="sc-guide-btn" onClick={() => setGuideOpen(true)}>
            {lang === "vi" ? "? Hướng dẫn" : "? Guide"}
          </button>
          <div className="sc-sla-chips">
            {scenario.requirement.metrics.map((m) => (
              <span key={m.value} title={m.label[lang]}>
                {m.value}
              </span>
            ))}
          </div>
          <span className="sc-wb-progress">
            {stats.done}/{stats.total} {lang === "vi" ? "xong" : "done"}
          </span>
          <PageActions placement="account" />
        </div>
      </header>

      {/* Row 2: Compact 44px Stage Switcher Bar */}
      <nav className="sc-wb-stages" aria-label="Scenario stages">
        <ol className="sc-stage-bar">
          {stageItems.map((st, idx) => {
            const stStat = stats.stages[idx];
            const complete = stStat.total > 0 && stStat.done === stStat.total;
            const current = st.id === stage;
            return (
              <li key={st.id}>
                <button
                  type="button"
                  className={`sc-stage-btn${current ? " is-current" : ""}${complete ? " is-done" : ""}`}
                  aria-current={current ? "step" : undefined}
                  onClick={() => setStage(st.id)}
                >
                  <span className="sc-stage-num" aria-hidden="true">
                    {complete ? "✓" : idx + 1}
                  </span>
                  <span>{st.label}</span>
                  <small>
                    {stStat.done}/{stStat.total}
                  </small>
                </button>
              </li>
            );
          })}
        </ol>
        <div className="sc-stage-nav-btns">
          {prevStage && (
            <button
              type="button"
              className="btn btn-quiet btn-small"
              onClick={() => setStage(prevStage)}
            >
              ← {stageItems[stageIdx - 1].label}
            </button>
          )}
          {nextStage ? (
            <button type="button" className="btn btn-small" onClick={() => setStage(nextStage)}>
              {stageItems[stageIdx + 1].label} →
            </button>
          ) : (
            <a
              className="btn btn-small"
              href={hrefOf({ name: "practice", area: "scenarios", item: nextScenario.id })}
              onClick={() => rememberActiveScenario(nextScenario.id)}
            >
              {lang === "vi"
                ? `Bài tiếp: ${nextScenario.company} →`
                : `Next: ${nextScenario.company} →`}
            </a>
          )}
        </div>
      </nav>

      {/* Main Stage Body */}
      <div className="sc-wb-main">
        {stage === "design" && (
          <div
            className="sc-split-pane"
            ref={splitRef}
            style={{ "--sc-brief-share": `${briefShare * 100}%` } as CSSProperties}
          >
            <aside className="sc-context-pane">
              <h4>{lang === "vi" ? "Bối cảnh bài toán" : "Business context"}</h4>
              <p className="sc-context-copy">{scenario.requirement.context[lang]}</p>

              <h4>{lang === "vi" ? "Yêu cầu & SLA" : "Requirements & SLA"}</h4>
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
              <SourceTablesAccordion tables={scenario.sourceTables} lang={lang} defaultOpenFirst />

              {designGraded && (
                <div className="sys-explained sc-side-score" aria-live="polite">
                  <p
                    className={`sys-verdict ${designCorrectCount === scenario.designDecisions.length ? "is-right" : "is-partly"}`}
                  >
                    <strong>
                      {designCorrectCount === scenario.designDecisions.length
                        ? lang === "vi"
                          ? "Đạt"
                          : "Passed"
                        : lang === "vi"
                          ? "Xem lại câu sai"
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
                </div>
              )}
            </aside>

            <div
              className="sc-width-split"
              role="separator"
              aria-orientation="vertical"
              aria-label={lang === "vi" ? "Kéo chỉnh độ rộng cột trái" : "Resize brief panel"}
              aria-valuemin={24}
              aria-valuemax={56}
              aria-valuenow={Math.round(briefShare * 100)}
              tabIndex={0}
              onPointerDown={(e) => {
                e.preventDefault();
                e.currentTarget.setPointerCapture(e.pointerId);
                e.currentTarget.dataset.dragging = "true";
              }}
              onLostPointerCapture={(e) => delete e.currentTarget.dataset.dragging}
              onPointerMove={(e) => {
                const box = splitRef.current?.getBoundingClientRect();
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

            <section className="sc-work-pane" aria-live="polite">
              <div className="sc-work-scroll">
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
                      <li key={opt.text.en}>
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
                            <ScenarioRich text={opt.text[lang]} />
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
                              <ScenarioRich text={opt.why[lang]} />
                            </p>
                          </div>
                        )}
                      </li>
                    );
                  })}
                </ul>

                {designGraded && (
                  <div className="sc-tradeoff-box">
                    <strong>Trade-off</strong>
                    <p>
                      <ScenarioRich text={currentDecision.tradeoff[lang]} />
                    </p>
                  </div>
                )}
              </div>

              <footer className="sc-work-foot">
                {designGraded ? (
                  <>
                    <button type="button" className="btn btn-quiet btn-small" onClick={resetDesign}>
                      {lang === "vi" ? "Làm lại Chặng 1" : "Try again"}
                    </button>
                    {designAt < scenario.designDecisions.length - 1 ? (
                      <button
                        type="button"
                        className="btn btn-primary btn-small"
                        onClick={() => setDesignAt(designAt + 1)}
                      >
                        {lang === "vi"
                          ? `Quyết định ${designAt + 2}/${scenario.designDecisions.length} →`
                          : `Decision ${designAt + 2}/${scenario.designDecisions.length} →`}
                      </button>
                    ) : (
                      <button
                        type="button"
                        className="btn btn-primary btn-small"
                        onClick={() => setStage("modeling")}
                      >
                        {lang === "vi" ? "Sang Data Modeling →" : "Next: Data Modeling →"}
                      </button>
                    )}
                  </>
                ) : (
                  <>
                    <button
                      type="button"
                      className="btn btn-quiet btn-small"
                      disabled={designAt === 0}
                      onClick={() => setDesignAt(designAt - 1)}
                    >
                      ← {lang === "vi" ? "Quay lại" : "Back"}
                    </button>
                    {designAt < scenario.designDecisions.length - 1 ? (
                      <button
                        type="button"
                        className="btn btn-primary btn-small"
                        disabled={designAnswers[designAt] === null}
                        onClick={() => setDesignAt(designAt + 1)}
                      >
                        {lang === "vi" ? "Tiếp tục →" : "Continue →"}
                      </button>
                    ) : (
                      <button
                        type="button"
                        className="btn btn-primary btn-small"
                        disabled={designAnswers.some((v) => v === null)}
                        onClick={submitDesign}
                      >
                        {lang === "vi" ? "Nộp Chặng 1" : "Submit Stage 1"}
                      </button>
                    )}
                  </>
                )}
              </footer>
            </section>
          </div>
        )}

        {/* Stage 2: 4-step live-data Kimball Canvas + Formula Engine */}
        {stage === "modeling" && (
          <ScenarioModelingStage
            scenario={scenario}
            lang={lang}
            passedAlready={isDone("modeling", scenario.modeling.slug)}
            onPass={() => mark("modeling", scenario.modeling.slug)}
            onNextStage={() => setStage("coding")}
          />
        )}

        {/* Stage 3: Inline SQL / PySpark / pandas / DuckDB IDE */}
        {stage === "coding" && (
          <div className="sc-coding-stage">
            <div className="sc-query-tabs">
              <div className="sc-query-tab-list" role="tablist" aria-label="Scenario queries">
                {scenario.queries.map((q, idx) => {
                  const done = isDone("interview", q.id);
                  const active = idx === safeQueryIdx;
                  return (
                    <button
                      key={q.id}
                      type="button"
                      role="tab"
                      aria-selected={active}
                      className={`sc-query-tab${done ? " is-done" : ""}`}
                      onClick={() => setActiveQueryIdx(idx)}
                    >
                      <span className="sc-qt-mark" aria-hidden="true">
                        {done ? "✓" : idx + 1}
                      </span>
                      <span className="sc-qt-title">{q.title[lang]}</span>
                      <small>{q.badge}</small>
                    </button>
                  );
                })}
              </div>
              <button
                type="button"
                className="btn btn-quiet btn-small sc-ctx-toggle"
                aria-expanded={showCodingContext}
                onClick={() => setShowCodingContext((v) => !v)}
              >
                {showCodingContext
                  ? lang === "vi"
                    ? "Ẩn dữ liệu OLTP gốc"
                    : "Hide raw OLTP"
                  : lang === "vi"
                    ? `Xem ${scenario.sourceTables.length} bảng OLTP gốc`
                    : `Raw OLTP (${scenario.sourceTables.length})`}
              </button>
            </div>
            {showCodingContext && (
              <div className="sc-coding-drawer">
                <p className="sc-context-copy">{scenario.requirement.context[lang]}</p>
                <SourceTablesAccordion tables={scenario.sourceTables} lang={lang} />
              </div>
            )}
            <EmbeddedInterviewProblem key={activeQuery.id} caseId={activeQuery.id} />
          </div>
        )}

        {/* Stage 4: Post-Go-Live Bar-Raiser Defense with Evidence & Side-by-Side Diffs */}
        {stage === "qa" && (
          <div
            className="sc-split-pane"
            ref={splitRef}
            style={{ "--sc-brief-share": `${briefShare * 100}%` } as CSSProperties}
          >
            <aside className="sc-context-pane">
              <h4>{lang === "vi" ? "Tổng kết 4 chặng" : "4-Stage Scorecard"}</h4>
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

              <h4>{lang === "vi" ? "Bối cảnh bài toán" : "Business context"}</h4>
              <p className="sc-context-copy">{scenario.requirement.context[lang]}</p>

              <h4>
                {lang === "vi"
                  ? `Dữ liệu nguồn OLTP / Master (${scenario.sourceTables.length})`
                  : `Raw OLTP / Master Data (${scenario.sourceTables.length})`}
              </h4>
              <SourceTablesAccordion tables={scenario.sourceTables} lang={lang} />
            </aside>

            <div
              className="sc-width-split"
              role="separator"
              aria-orientation="vertical"
              aria-label={lang === "vi" ? "Kéo chỉnh độ rộng cột trái" : "Resize brief panel"}
              aria-valuemin={24}
              aria-valuemax={56}
              aria-valuenow={Math.round(briefShare * 100)}
              tabIndex={0}
              onPointerDown={(e) => {
                e.preventDefault();
                e.currentTarget.setPointerCapture(e.pointerId);
                e.currentTarget.dataset.dragging = "true";
              }}
              onLostPointerCapture={(e) => delete e.currentTarget.dataset.dragging}
              onPointerMove={(e) => {
                const box = splitRef.current?.getBoundingClientRect();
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

            <section className="sc-work-pane" aria-live="polite">
              <div className="sc-work-scroll">
                <div className="sc-inline-nav" role="tablist" aria-label="Defense scenarios">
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
                        {lang === "vi" ? `Tình huống ${idx + 1}` : `Case ${idx + 1}`}
                        {done ? " ✓" : ""}
                      </button>
                    );
                  })}
                </div>

                <p className="sys-cw-kicker">
                  {currentQa.stageRef[lang]}
                  <span>
                    {currentQaDone
                      ? lang === "vi"
                        ? "ĐÃ PHẢN BIỆN CHUẨN"
                        : "DEFENDED"
                      : lang === "vi"
                        ? `CHỌN TẤT CẢ LUẬN ĐIỂM ĐÚNG (${currentValidCount} Ý)`
                        : `SELECT ALL VALID DEFENSES (${currentValidCount})`}
                  </span>
                </p>
                <p className="sys-cw-question">
                  <ScenarioRich text={currentQa.question[lang]} />
                </p>

                {currentQa.evidence && (
                  <div className="sc-evidence-box">
                    <p className="sc-evidence-kicker">{currentQa.evidence.kicker[lang]}</p>
                    {currentQa.evidence.metrics && (
                      <dl className="sc-evidence-metrics">
                        {currentQa.evidence.metrics.map((m) => (
                          <div key={m.value}>
                            <dt>{m.label[lang]}</dt>
                            <dd>{m.value}</dd>
                          </div>
                        ))}
                      </dl>
                    )}
                    {currentQa.evidence.sqlSnippet && (
                      <div className="sc-evidence-sql">
                        <ReadOnlyCodeEditor code={currentQa.evidence.sqlSnippet} language="sql" />
                      </div>
                    )}
                    {currentQa.evidence.tables && currentQa.evidence.tables.length > 0 && (
                      <div className="sc-evidence-tables">
                        {currentQa.evidence.tables.map((tbl) => (
                          <div key={tbl.name} className="sc-evidence-tbl-card sc-sample-item">
                            <div className="sc-evidence-tbl-head">
                              <code>{tbl.name}</code>
                              <span>{tbl.role[lang]}</span>
                            </div>
                            <SampleRowsTable
                              title={tbl.name}
                              columns={tbl.columns}
                              rows={tbl.rows}
                            />
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                )}

                <ul className="sc-defense-list">
                  {currentQa.defenseOptions.map((opt, optIdx) => {
                    const picked = currentPicks.includes(optIdx);
                    const state = !currentGraded
                      ? picked
                        ? "is-picked"
                        : ""
                      : picked && opt.valid
                        ? "is-right"
                        : picked && !opt.valid
                          ? "is-trap"
                          : !picked && opt.valid
                            ? "is-missed"
                            : "is-neutral";
                    const tag = !currentGraded
                      ? null
                      : picked && opt.valid
                        ? lang === "vi"
                          ? "✓ Luận điểm chuẩn"
                          : "✓ Valid defense"
                        : picked && !opt.valid
                          ? lang === "vi"
                            ? "✕ Bẫy thiết kế"
                            : "✕ Anti-pattern trap"
                          : !picked && opt.valid
                            ? lang === "vi"
                              ? "⚑ Bỏ sót luận điểm đúng"
                              : "⚑ Missed valid defense"
                            : lang === "vi"
                              ? "Đã tránh bẫy"
                              : "Trap avoided";
                    return (
                      <li key={opt.text.en}>
                        <button
                          type="button"
                          className={`sc-defense-opt ${state}`.trim()}
                          aria-pressed={picked}
                          disabled={currentGraded}
                          onClick={() => toggleDefenseOption(currentQa.id, optIdx)}
                        >
                          <span className="sc-defense-box" aria-hidden="true">
                            {picked ? "✓" : null}
                          </span>
                          <span className="sc-defense-body">
                            <span className="sc-defense-text">
                              <ScenarioRich text={opt.text[lang]} />
                            </span>
                            {currentGraded && (
                              <span className="sc-defense-feedback">
                                {tag && <strong className="sc-defense-tag">{tag}</strong>}
                                <span>
                                  <ScenarioRich text={opt.why[lang]} />
                                </span>
                              </span>
                            )}
                          </span>
                        </button>
                      </li>
                    );
                  })}
                </ul>

                {currentGraded && (
                  <div className="sc-defense-summary">
                    <p className={`sc-defense-verdict ${isPerfectDefense ? "is-ok" : "is-bad"}`}>
                      {isPerfectDefense
                        ? lang === "vi"
                          ? "✓ Phản biện chính xác — đã ghi nhận hoàn thành tình huống này."
                          : "✓ Solid defense — scenario marked complete."
                        : lang === "vi"
                          ? "Chưa đạt tối đa: chọn đủ các luận điểm chuẩn và tránh toàn bộ bẫy thiết kế."
                          : "Not quite: select every valid defense and avoid all anti-pattern traps."}
                    </p>
                    <div className="sc-answer-prose">
                      <h4>
                        {lang === "vi" ? "Tóm tắt đáp án mẫu khi phỏng vấn" : "Model verbal answer"}
                      </h4>
                      {currentQa.answer[lang].map((p) => (
                        <p key={p}>
                          <ScenarioRich text={p} />
                        </p>
                      ))}
                    </div>
                  </div>
                )}
              </div>

              <footer className="sc-work-foot">
                <button
                  type="button"
                  className="btn btn-quiet btn-small"
                  onClick={() => (qaAt > 0 ? setQaAt(qaAt - 1) : setStage("coding"))}
                >
                  ← {qaAt > 0 ? (lang === "vi" ? "Tình huống trước" : "Previous") : "SQL / PySpark"}
                </button>
                <div className="sc-work-foot-end">
                  {currentGraded ? (
                    <>
                      <button type="button" className="btn btn-small" onClick={retryDefense}>
                        {lang === "vi" ? "Phản biện lại" : "Retry defense"}
                      </button>
                      {qaAt < scenario.qa.length - 1 ? (
                        <button
                          type="button"
                          className="btn btn-primary btn-small"
                          onClick={() => setQaAt(qaAt + 1)}
                        >
                          {lang === "vi" ? `Tình huống ${qaAt + 2} →` : `Case ${qaAt + 2} →`}
                        </button>
                      ) : (
                        <a
                          className="btn btn-primary btn-small"
                          href={hrefOf({
                            name: "practice",
                            area: "scenarios",
                            item: nextScenario.id,
                          })}
                          onClick={() => rememberActiveScenario(nextScenario.id)}
                        >
                          {lang === "vi"
                            ? `Bài tiếp: ${nextScenario.company} →`
                            : `Next: ${nextScenario.company} →`}
                        </a>
                      )}
                    </>
                  ) : (
                    <button
                      type="button"
                      className="btn btn-primary btn-small"
                      disabled={currentPicks.length === 0}
                      onClick={gradeDefense}
                    >
                      {lang === "vi" ? "Chấm phản biện" : "Verify defense"}
                    </button>
                  )}
                </div>
              </footer>
            </section>
          </div>
        )}
      </div>
    </main>
  );
}

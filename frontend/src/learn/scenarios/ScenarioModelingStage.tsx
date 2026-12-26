import { type CSSProperties, type ReactNode, useMemo, useRef, useState } from "react";
import { SampleRowsTable } from "../../content/ResultComparison";
import { GrainChoices } from "./GrainChoices";
import { HistoryExample } from "./HistoryExample";
import { type Inspect, ModelDiagram, processSources } from "./ModelDiagram";
import { columnOrigin } from "./columnOrigin";
import { decisionView } from "./designFlow";
import "../practice.css";
import { MetricChoices } from "./ModelCanvas";
import { ScenarioModelingPreview } from "./ScenarioModelingPreview";
import {
  HISTORY_LABELS,
  HISTORY_POLICIES,
  MODELING_DESIGNS,
  dimensionColumnSource,
} from "./scenarioModelingDesign";
import {
  type FactPlacement,
  type FullModelCheckResult,
  type GrainCheckResult,
  type MeasureAdditivity,
  type MissingPolicy,
  type ModelDimensionDraft,
  type ModelMeasureDraft,
  SCENARIO_MODELING_LABS,
  type ScenarioModelDraft,
  createEmptyModelDraft,
  evaluateScenarioModel,
  modelStepStatus,
  previewCanvasTables,
} from "./scenarioModelingLab";
import type { EndToEndScenario, SampleTable } from "./scenariosData";

const STEPS = [
  { id: "process", vi: "Quy trình nghiệp vụ", en: "Business process" },
  { id: "grain", vi: "Grain", en: "Grain" },
  { id: "measures", vi: "Số đo", en: "Facts & measures" },
  { id: "fact-tables", vi: "Bảng Fact", en: "Fact tables" },
  { id: "dimensions", vi: "Dimension & nguồn", en: "Dimensions & sources" },
  { id: "keys", vi: "Khóa dimension", en: "Dimension keys" },
  { id: "relationships", vi: "Quan hệ Fact–Dim", en: "Relationships" },
  { id: "history", vi: "Lịch sử SCD", en: "History (SCD)" },
  { id: "missing", vi: "Giá trị thiếu", en: "Missing values" },
] as const;

const DRAFT_KEY = (id: string) => `chalkline.scenarioModelLab.${id}`;

const BRIEF_KEY = "chalkline.scenarioBriefShare";

function readBriefShare(): number {
  try {
    const v = Number.parseFloat(localStorage.getItem(BRIEF_KEY) ?? "");
    return v >= 0.24 && v <= 0.56 ? v : 0.34;
  } catch {
    return 0.34;
  }
}

function loadDraft(scenarioId: string): ScenarioModelDraft {
  const spec = SCENARIO_MODELING_LABS[scenarioId];
  try {
    const raw = localStorage.getItem(DRAFT_KEY(scenarioId));
    if (!raw) return createEmptyModelDraft(spec);
    const parsed = JSON.parse(raw) as Partial<ScenarioModelDraft>;
    return {
      processPick: typeof parsed.processPick === "number" ? parsed.processPick : null,
      includeProductSku: Boolean(parsed.includeProductSku),
      factPlacement: parsed.factPlacement,
      missingPolicy: parsed.missingPolicy,
      factName:
        typeof parsed.factName === "string"
          ? parsed.factName
          : spec.grainStep.defaultFactPlaceholder,
      grainCols: Array.isArray(parsed.grainCols) ? parsed.grainCols : [],
      dedupeRetries: Boolean(parsed.dedupeRetries),
      dimensions: Array.isArray(parsed.dimensions) ? parsed.dimensions : [],
      measures:
        Array.isArray(parsed.measures) && parsed.measures.length > 0
          ? parsed.measures
          : createEmptyModelDraft(spec).measures,
    };
  } catch {
    return createEmptyModelDraft(spec);
  }
}

function saveDraft(scenarioId: string, draft: ScenarioModelDraft): void {
  try {
    localStorage.setItem(DRAFT_KEY(scenarioId), JSON.stringify(draft));
  } catch {
    // Ignore storage errors.
  }
}

function RichInline({ text }: { text: string }) {
  const parts: ReactNode[] = [];
  const pattern = /(`[^`]+`|\*\*[^*]+\*\*)/g;
  let last = 0;
  for (let m = pattern.exec(text); m; m = pattern.exec(text)) {
    if (m.index > last) parts.push(text.slice(last, m.index));
    const token = m[0];
    if (token.startsWith("**")) {
      parts.push(
        <strong key={m.index}>
          <RichInline text={token.slice(2, -2)} />
        </strong>,
      );
    } else {
      parts.push(
        <code key={m.index} className="sql-code sys-code">
          {token.slice(1, -1)}
        </code>,
      );
    }
    last = m.index + token.length;
  }
  if (last < text.length) parts.push(text.slice(last));
  return <>{parts}</>;
}

function SampleAccordion({ tables, lang }: { tables: SampleTable[]; lang: "vi" | "en" }) {
  return (
    <div className="sc-sample-list">
      {tables.map((t, idx) => (
        <details key={t.name} className="sc-sample-item" open={idx === 0}>
          <summary>
            <code>{t.name}</code>
            <span className="sc-sample-rows">
              {t.rows.length} {lang === "vi" ? "dòng" : t.rows.length === 1 ? "row" : "rows"}
            </span>
          </summary>
          <p className="sc-table-role">{t.role[lang]}</p>
          <SampleRowsTable title={t.name} columns={t.columns} rows={t.rows} />
        </details>
      ))}
    </div>
  );
}

export function ScenarioModelingStage({
  scenario,
  lang,
  passedAlready,
  designAnswers,
  onOpenDesignHistory,
  onPass,
  onNextStage,
}: {
  scenario: EndToEndScenario;
  lang: "vi" | "en";
  passedAlready: boolean;
  designAnswers: (number | null)[];
  onOpenDesignHistory: () => void;
  onPass: () => void;
  onNextStage: () => void;
}) {
  const spec = SCENARIO_MODELING_LABS[scenario.id];
  const design = MODELING_DESIGNS[scenario.id];
  const vi = lang === "vi";
  const designHistory = HISTORY_POLICIES[designAnswers.at(-1) ?? -1];
  const [view, setView] = useState<"canvas" | "design" | "checks">("canvas");
  const [tab, setTab] = useState<"er" | "source" | "ddl">("er");
  const [inspect, setInspect] = useState<Inspect | null>(null);
  const [creating, setCreating] = useState(false);
  const [addDimension, setAddDimension] = useState(false);
  const splitRef = useRef<HTMLDivElement>(null);
  const [briefShare, setBriefShare] = useState(readBriefShare);
  const resizeBrief = (val: number) => {
    const clamped = Math.min(0.56, Math.max(0.24, val));
    setBriefShare(clamped);
    try {
      localStorage.setItem(BRIEF_KEY, String(clamped));
    } catch {
      // Ignore storage errors.
    }
  };

  const stepKey = `${DRAFT_KEY(scenario.id)}.step`;
  const [stepIndex, setStepIndex] = useState(() => {
    try {
      const index = Number(localStorage.getItem(stepKey));
      return Number.isInteger(index) && STEPS[index] ? index : 0;
    } catch {
      return 0;
    }
  });
  const step = STEPS[stepIndex].id;
  const lastStep = STEPS.length - 1;
  const workRef = useRef<HTMLDivElement>(null);
  const goToStep = (index: number) => {
    setView("canvas");
    setConfirm(null);
    setInspect(null);
    setTab("er");
    setAddDimension(false);
    setStepIndex(index);
    try {
      localStorage.setItem(stepKey, String(index));
    } catch {
      // The canvas still works when storage is disabled.
    }
    workRef.current?.scrollTo({ top: 0 });
  };
  const [draft, setDraft] = useState<ScenarioModelDraft>(() => loadDraft(scenario.id));
  const status = useMemo(() => modelStepStatus(spec, draft), [spec, draft]);
  const [activeFeed, setActiveFeed] = useState("");
  const [metric, setMetric] = useState(spec.sampleSolution.measures[0].name);
  const preview = useRef<HTMLDialogElement>(null);
  const [grainCheck, setGrainCheck] = useState<GrainCheckResult | null>(() =>
    draft.grainCols.length
      ? spec.grainStep.evaluateGrain(draft.grainCols, draft.dedupeRetries, draft.factName)
      : null,
  );
  const grainOutput = useRef<HTMLOutputElement>(null);
  const [fullCheck, setFullCheck] = useState<FullModelCheckResult | null>(null);
  const [activeMeasureId, setActiveMeasureId] = useState<string>(
    () => loadDraft(scenario.id).measures[0]?.id ?? "m-init-1",
  );
  const updateDraft = (updater: (prev: ScenarioModelDraft) => ScenarioModelDraft) => {
    setFullCheck(null);
    setView("canvas");
    setDraft((prev) => {
      const next = updater(prev);
      saveDraft(scenario.id, next);
      return next;
    });
  };

  const runCheckGrain = () => {
    requestAnimationFrame(() => grainOutput.current?.scrollIntoView({ block: "nearest" }));
    setGrainCheck(
      spec.grainStep.evaluateGrain(draft.grainCols, draft.dedupeRetries, draft.factName),
    );
  };

  const runCheckModel = () => {
    const result = evaluateScenarioModel(spec, draft);
    workRef.current?.scrollTo({ top: 0 });
    setFullCheck(result);
    setView("checks");
    if (result.passed) {
      onPass();
    }
  };

  const changeGrain = (grainCols: string[], includeProductSku: boolean) => {
    setInspect(null);
    setTab("er");
    updateDraft((p) => ({ ...p, grainCols, includeProductSku }));
    setGrainCheck(spec.grainStep.evaluateGrain(grainCols, draft.dedupeRetries, draft.factName));
  };
  const hasFact =
    draft.grainCols.length > 0 ||
    draft.measures.some((m) => !!m.formula.trim()) ||
    draft.dimensions.length > 0;
  const showGrain = creating || hasFact;
  const startFact = () => {
    goToStep(1);
    setCreating(true);
  };
  const addDimensionFromFeed = (feedId: string, selectedColumns: string[] = []) => {
    const feed = spec.dimensionStep.feeds.find((f) => f.id === feedId);
    if (!feed) return;
    const id = `dim-${Date.now()}-${Math.random().toString(36).slice(2, 6)}`;
    setActiveFeed(feedId);
    setAddDimension(false);
    setTab("er");
    const businessKey = feed.columns.find((col) => col.pk);
    setInspect(
      businessKey ? { table: feed.defaultName, column: businessKey.name, source: false } : null,
    );
    const nextDim: ModelDimensionDraft = {
      id,
      name: feed.defaultName,
      feedId: feed.id,
      history: "static",
      useSurrogateKey: false,
      selectedColumns,
      lookup: null,
      dualFk: false,
    };
    updateDraft((prev) => ({
      ...prev,
      dimensions: [...prev.dimensions, nextDim],
    }));
  };

  const patchDimension = (id: string, patch: Partial<ModelDimensionDraft>) => {
    const next = {
      ...draft,
      dimensions: draft.dimensions.map((d) => (d.id === id ? { ...d, ...patch } : d)),
    };
    const idx = next.dimensions.findIndex((d) => d.id === id);
    if (idx >= 0 && (patch.useSurrogateKey !== undefined || patch.lookup !== undefined)) {
      const tables = previewCanvasTables(spec, next);
      const dim = tables[idx + 1];
      const key = dim?.columns.find((c) => c.pk);
      const fk =
        patch.lookup && tables[0].columns.find((c) => c.ref === `${dim?.name}.${key?.name}`);
      setTab("er");
      setInspect(
        fk
          ? { table: tables[0].name, column: fk.name, source: false }
          : key
            ? { table: dim.name, column: key.name, source: false }
            : null,
      );
    }
    updateDraft(() => next);
  };

  const removeDimension = (id: string) => {
    updateDraft((prev) => ({
      ...prev,
      dimensions: prev.dimensions.filter((d) => d.id !== id),
    }));
  };

  const addMeasure = () => {
    const id = `m-${Date.now()}-${Math.random().toString(36).slice(2, 6)}`;
    const nextMeasure: ModelMeasureDraft = {
      id,
      name: `measure_${draft.measures.length + 1}`,
      formula: "",
      additivity: "additive",
      purpose: "auto",
    };
    updateDraft((prev) => ({ ...prev, measures: [...prev.measures, nextMeasure] }));
    setActiveMeasureId(id);
  };

  const patchMeasure = (id: string, patch: Partial<ModelMeasureDraft>) => {
    updateDraft((prev) => ({
      ...prev,
      measures: prev.measures.map((m) => (m.id === id ? { ...m, ...patch } : m)),
    }));
  };

  const removeMeasure = (id: string) => {
    updateDraft((prev) => {
      const next = prev.measures.filter((m) => m.id !== id);
      return { ...prev, measures: next.length > 0 ? next : prev.measures };
    });
  };

  const toggleMetric = (measure: ModelMeasureDraft) => {
    setMetric(measure.name);
    setTab("er");
    setInspect(null);
    updateDraft((prev) => {
      const existing = prev.measures.find((m) => m.formula === measure.formula);
      const measures = prev.measures.filter(
        (m) => m.formula.trim() && m.formula !== measure.formula,
      );
      if (!existing) {
        const duplicate = measures.some((m) => m.name === measure.name);
        measures.push({
          ...measure,
          id: crypto.randomUUID(),
          name: duplicate ? `${measure.name}_mapped` : measure.name,
        });
      }
      return {
        ...prev,
        measures: measures.length ? measures : createEmptyModelDraft(spec).measures,
      };
    });
  };

  const toggleAttribute = (id: string, column: string) => {
    setTab("er");
    setInspect(null);
    const feed = spec.dimensionStep.feeds.find((f) => f.id === id);
    if (!feed) return;
    const dim = draft.dimensions.find((d) => d.feedId === id);
    const key = feed.columns.some((c) => c.name === column && c.pk);
    if (!dim) {
      addDimensionFromFeed(id, key ? [] : [column]);
      return;
    }
    if (key) {
      goToStep(5);
      return;
    }
    const selected = dim.selectedColumns ?? feed.columns.filter((c) => !c.pk).map((c) => c.name);
    patchDimension(dim.id, {
      selectedColumns: selected.includes(column)
        ? selected.filter((c) => c !== column)
        : [...selected, column],
    });
  };

  const loadSample = () => {
    const sample: ScenarioModelDraft = {
      ...structuredClone(spec.sampleSolution),
      factPlacement: "separate",
      missingPolicy: "unknown",
    };
    saveDraft(scenario.id, sample);
    setDraft(sample);
    if (step === "process") goToStep(1);
    setTab("er");
    setInspect(null);
    setActiveMeasureId(sample.measures[0]?.id ?? "m1");
    setGrainCheck(
      spec.grainStep.evaluateGrain(sample.grainCols, sample.dedupeRetries, sample.factName),
    );
    setFullCheck(null);
    setView("canvas");
  };

  const resetDraft = () => {
    const empty = createEmptyModelDraft(spec);
    saveDraft(scenario.id, empty);
    setDraft(empty);
    setCreating(false);
    setActiveFeed("");
    setMetric(spec.sampleSolution.measures[0].name);
    goToStep(0);
    setGrainCheck(null);
    setFullCheck(null);
    setView("canvas");
    setActiveMeasureId(empty.measures[0]?.id ?? "m-init-1");
  };

  const feedMap = new Map(spec.dimensionStep.feeds.map((f) => [f.id, f]));
  const activeDimension =
    draft.dimensions.find((dim) => dim.feedId === activeFeed) ?? draft.dimensions[0];
  const remainingFeeds = spec.dimensionStep.feeds.filter(
    (f) => !draft.dimensions.some((d) => d.feedId === f.id),
  );
  const dimensionPicker = (
    <div className="sc-table-picker">
      {draft.dimensions.map((dim) => (
        <button
          type="button"
          key={dim.id}
          aria-pressed={activeDimension === dim && !addDimension}
          onClick={() => {
            setActiveFeed(dim.feedId);
            setAddDimension(false);
            setInspect(null);
            setTab("er");
          }}
        >
          {dim.name || feedMap.get(dim.feedId)?.defaultName}
        </button>
      ))}
      {step === "dimensions" && remainingFeeds.length > 0 && (
        <button
          type="button"
          className="btn btn-small"
          onClick={() => setAddDimension(!addDimension)}
        >
          {addDimension ? (vi ? "Hủy" : "Cancel") : "Add table"}
        </button>
      )}
    </div>
  );
  const previewTables = previewCanvasTables(spec, draft);
  const other = design.otherFact;
  const [confirm, setConfirm] = useState<"reset" | "sample" | null>(null);
  const [savedDraft, setSavedDraft] = useState<ScenarioModelDraft | null>(null);
  const labels = vi
    ? [
        "Nghiệp vụ",
        "Grain",
        "Số đo",
        "Bảng fact",
        "Dimension",
        "Khóa",
        "Quan hệ",
        "Lịch sử",
        "Khóa thiếu",
      ]
    : [
        "Process",
        "Grain",
        "Measures",
        "Fact tables",
        "Dimensions",
        "Keys",
        "Relationships",
        "History",
        "Missing keys",
      ];
  const inspectSteps: Record<string, number> = {
    process: 0,
    grain: 1,
    formulas: 2,
    "fact-tables": 3,
    mapping: 4,
    keys: 5,
    joins: 6,
    lookups: 6,
    history: 7,
    missing: 8,
  };
  const decisionIndices = scenario.designDecisions
    .map((_, i) => i)
    .filter((i) => decisionView(scenario, i).step === stepIndex);
  const changeFeeds = draft.dimensions.filter((dim) => design.dimensions[dim.feedId]?.change);
  const historyApplied = changeFeeds.every(
    (d) =>
      d.history === designHistory &&
      (designHistory !== "scd2" || d.useSurrogateKey) &&
      (d.lookup === undefined || d.lookup === (designHistory === "scd2" ? "as-of" : "key")),
  );
  const applyHistory = () => {
    if (!designHistory) return;
    updateDraft((prev) => ({
      ...prev,
      dimensions: prev.dimensions.map((dim) =>
        design.dimensions[dim.feedId]?.change
          ? {
              ...dim,
              history: designHistory,
              useSurrogateKey: designHistory === "scd2" || dim.useSurrogateKey,
              lookup: designHistory === "scd2" ? "as-of" : "key",
            }
          : dim,
      ),
    }));
  };

  return (
    <div
      className="sc-split-pane sc-mod-split"
      ref={splitRef}
      style={{ "--sc-brief-share": `${briefShare * 100}%` } as CSSProperties}
    >
      {/* Left Pane: 9-step navigator + Your Model Must Answer + Raw OLTP tables */}
      <aside className="sc-context-pane">
        <div className="sc-mod-steps-head">
          <h4>{lang === "vi" ? "9 bước thiết kế" : "9 modeling steps"}</h4>
          <div className="sc-mod-util">
            <button type="button" className="sc-link-btn" onClick={() => setConfirm("sample")}>
              {lang === "vi" ? "Nạp mẫu" : "Sample"}
            </button>
            <button type="button" className="sc-link-btn" onClick={() => setConfirm("reset")}>
              {lang === "vi" ? "Làm mới" : "Reset"}
            </button>
          </div>
        </div>

        {confirm && (
          <div className="sc-mod-util">
            {vi ? "Thay thế bản nháp?" : "Replace draft?"}
            <button type="button" className="sc-link-btn" onClick={() => setConfirm(null)}>
              {vi ? "Hủy" : "Cancel"}
            </button>
            <button
              type="button"
              className="btn btn-small"
              onClick={() => {
                setSavedDraft(draft);
                if (confirm === "sample") loadSample();
                else resetDraft();
                setConfirm(null);
              }}
            >
              {vi ? "Xác nhận" : "Confirm"}
            </button>
          </div>
        )}
        {savedDraft && (
          <button
            type="button"
            className="sc-link-btn"
            onClick={() => {
              updateDraft(() => savedDraft);
              setSavedDraft(null);
              setGrainCheck(null);
              setCreating(false);
            }}
          >
            {vi ? "Khôi phục bản nháp" : "Restore draft"}
          </button>
        )}
        <ol className="sc-mod-stepper" aria-label="Modeling steps">
          {STEPS.map((item, i) => (
            <li key={item.id}>
              <button
                type="button"
                className={`sc-mod-step-btn${stepIndex === i ? " is-active" : ""}${status[i] ? " is-done" : ""}`}
                data-done={status[i]}
                aria-current={stepIndex === i ? "step" : undefined}
                onClick={() => goToStep(i)}
              >
                <span className="sc-mod-step-dot" aria-hidden="true">
                  {status[i] ? "✓" : i + 1}
                </span>
                <span>{item[lang]}</span>
              </button>
            </li>
          ))}
        </ol>

        <section className="sc-must-answer">
          <h4>{lang === "vi" ? "Mô hình phải trả lời được" : "Your Model Must Answer"}</h4>
          <ul>
            {scenario.modeling.businessQuestions[lang].map((q, idx) => (
              <li key={q} className={fullCheck?.passed ? "is-ok" : undefined}>
                <span className="sc-ma-mark" aria-hidden="true">
                  {fullCheck?.passed ? "✓" : `Q${idx + 1}`}
                </span>
                <span>
                  <RichInline text={q} />
                </span>
              </li>
            ))}
            <li className={status[7] ? "is-ok" : undefined}>
              <span className="sc-ma-mark" aria-hidden="true">
                {status[7] ? "✓" : "H"}
              </span>
              <span>
                {lang === "vi"
                  ? "Báo cáo kỳ cũ giữ nguyên khi Master Data thay đổi."
                  : "Keep historical totals unchanged after master data updates."}
              </span>
            </li>
          </ul>
        </section>

        <button
          type="button"
          className="sc-link-btn sc-design-link"
          onClick={() => {
            setView("design");
            workRef.current?.scrollTo({ top: 0 });
          }}
        >
          {vi ? "Xem quyết định System Design" : "Review System Design"} ↗
        </button>
        <h4>
          {lang === "vi"
            ? `Dữ liệu nguồn OLTP / Master (${scenario.sourceTables.length})`
            : `Raw OLTP / Master Data (${scenario.sourceTables.length})`}
        </h4>
        <SampleAccordion tables={scenario.sourceTables} lang={lang} />
      </aside>

      {/* Resize bar */}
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

      <section className="sc-mod-work">
        <ModelDiagram
          key={step}
          scenario={scenario}
          lang={lang}
          step={step}
          creating={creating}
          draft={draft}
          tab={tab}
          setTab={setTab}
          selected={inspect}
          select={setInspect}
          activeFeed={activeDimension?.feedId}
          add={startFact}
          expand={() => preview.current?.showModal()}
        />
        <div className="sc-work-scroll sc-mod-builder" ref={workRef}>
          {view === "design" ? (
            <div className="flow-handoff">
              <h2>
                {vi ? "Từ kiến trúc đến mô hình dữ liệu" : "From architecture to the data model"}
              </h2>
              {scenario.designDecisions.map((d, i) => {
                const decision = decisionView(scenario, i);
                const chosen = designAnswers[i];
                return (
                  <div className="flow-link" key={d.id}>
                    <strong>{decision.title[lang]}</strong>
                    <span>
                      {chosen == null
                        ? vi
                          ? "Chưa chọn"
                          : "Pending"
                        : decision.choices[chosen][lang]}
                    </span>
                    <p>{decision.impact[lang]}</p>
                    <button
                      type="button"
                      className="sc-link-btn"
                      onClick={() => goToStep(decision.step)}
                    >
                      {decision.step + 1}. {STEPS[decision.step][lang]} →
                    </button>
                  </div>
                );
              })}
              <button className="btn btn-small" type="button" onClick={() => goToStep(stepIndex)}>
                {vi ? "Quay lại" : "Back"}
              </button>
              <button className="btn btn-small" type="button" onClick={onOpenDesignHistory}>
                {vi ? "Mở quyết định lịch sử" : "Open history decision"}
              </button>
            </div>
          ) : view === "checks" && fullCheck ? (
            <div className="flow-handoff" aria-live="polite">
              <h2>
                {fullCheck.passed
                  ? vi
                    ? "Mô hình đạt yêu cầu"
                    : "Model validated"
                  : vi
                    ? "Các bước cần xem lại"
                    : "Steps to review"}
              </h2>
              <div className="sc-model-report">
                {fullCheck.checks
                  .filter(
                    (chk) =>
                      !chk.ok &&
                      chk.id !== "answers" &&
                      (chk.id !== "joins" ||
                        fullCheck.checks.some((c) => c.id === "lookups" && c.ok)),
                  )
                  .sort((a, b) => inspectSteps[a.id] - inspectSteps[b.id])
                  .map((chk) => (
                    <div className="flow-link" key={chk.id}>
                      <strong>{chk.label[lang]}</strong>
                      <button
                        type="button"
                        className="sc-link-btn"
                        onClick={() => goToStep(inspectSteps[chk.id] ?? 0)}
                      >
                        {vi ? "Sửa bước" : "Edit step"} {(inspectSteps[chk.id] ?? 0) + 1} →
                      </button>
                      <p>
                        <RichInline text={chk.detail[lang]} />
                      </p>
                    </div>
                  ))}
                {fullCheck.brokenTable && (
                  <SampleRowsTable
                    title={fullCheck.brokenTable.name}
                    columns={fullCheck.brokenTable.columns}
                    rows={fullCheck.brokenTable.rows}
                  />
                )}
                {fullCheck.answerPreviews.map((ans) => (
                  <section key={ans.table.name}>
                    <p>
                      <RichInline text={ans.question[lang]} />
                    </p>
                    <SampleRowsTable
                      title={ans.table.name}
                      columns={ans.table.columns}
                      rows={ans.table.rows}
                    />
                  </section>
                ))}
                <button type="button" className="btn btn-small" onClick={() => goToStep(stepIndex)}>
                  {vi ? "Về Canvas" : "Back to canvas"}
                </button>
              </div>
            </div>
          ) : stepIndex > 1 && !status[1] ? (
            <div className="sc-mod-panel">
              <h2 className="sc-mod-title">
                {vi ? "Xác định một dòng fact trước" : "Define a fact row first"}
              </h2>
              <p className="sc-model-note">
                {vi
                  ? "Grain quyết định khóa của bảng fact và cách tính các số đo. Về bước 2 để chọn và kiểm tra grain trên dữ liệu nguồn."
                  : "Grain determines the fact key and how measures are calculated. Choose and check a grain against the source data in step 2."}
              </p>
              <button
                type="button"
                className="btn btn-small"
                style={{ justifySelf: "start" }}
                onClick={() => goToStep(1)}
              >
                {vi ? "Về bước 2 · Grain" : "Back to step 2 · Grain"}
              </button>
            </div>
          ) : (
            <>
              <p className="sys-cw-kicker">
                {vi ? "Bước" : "Step"} {stepIndex + 1} / {STEPS.length} · {STEPS[stepIndex][lang]}
                {step === "process" && <span>{vi ? "Chọn một phương án" : "Pick one"}</span>}
                {step !== "history" &&
                  decisionIndices
                    .filter((i) => designAnswers[i] != null)
                    .map((i) => (
                      <button
                        type="button"
                        key={i}
                        className="sc-link-btn"
                        onClick={() => setView("design")}
                      >
                        {decisionView(scenario, i).choices[designAnswers[i] ?? 0][lang]} ↗
                      </button>
                    ))}
              </p>
              {/* STEP 1: Business Process */}
              {step === "process" && (
                <div className="sc-mod-panel">
                  <h2 className="sc-mod-title">{spec.processStep.prompt[lang]}</h2>
                  <ul className="sys-options">
                    {spec.processStep.options.map((opt, idx) => {
                      const picked = draft.processPick === idx;
                      return (
                        <li key={opt.shortTag.en}>
                          <button
                            type="button"
                            className={`sys-option${picked ? (opt.valid ? " is-answer" : " is-miss") : ""}`}
                            aria-pressed={picked}
                            onClick={() => {
                              setInspect(null);
                              setTab("er");
                              updateDraft((p) => ({ ...p, processPick: idx }));
                            }}
                          >
                            <span className="sys-cw-mark" aria-hidden="true" />
                            <span className="sys-option-text">
                              <RichInline text={opt.label[lang]} />
                              <small className="sc-option-sources">
                                {processSources(scenario, idx)
                                  .map((t) => t.name)
                                  .join(" · ")}
                              </small>
                            </span>
                          </button>
                          {picked && (
                            <div className={`sys-why${opt.valid ? " is-answer" : ""}`}>
                              <p>
                                <RichInline text={opt.why[lang]} />
                              </p>
                            </div>
                          )}
                        </li>
                      );
                    })}
                  </ul>
                </div>
              )}

              {/* STEP 2: Fact Table & Check Grain on real rows */}
              {step === "grain" && (
                <div className="sc-mod-panel">
                  {!showGrain ? (
                    <>
                      <h2 className="sc-mod-title">
                        {vi ? "Tạo bảng fact đầu tiên" : "Create the first fact table"}
                      </h2>
                      <p className="sc-model-note">
                        {vi
                          ? "Bấm Add table trên sơ đồ, sau đó chọn mỗi dòng đại diện cho điều gì dựa trên yêu cầu báo cáo."
                          : "Click Add table on the canvas, then use the reporting requirements to decide what a single row represents."}
                      </p>
                    </>
                  ) : (
                    <>
                      <label className="sc-field-row">
                        <span>{lang === "vi" ? "Tên bảng Fact" : "Fact table name"}</span>
                        <input
                          type="text"
                          className="sc-text-input"
                          value={draft.factName}
                          placeholder={spec.grainStep.defaultFactPlaceholder}
                          onChange={(e) => {
                            setGrainCheck(null);
                            updateDraft((p) => ({ ...p, factName: e.target.value }));
                          }}
                        />
                      </label>

                      <GrainChoices
                        draft={draft}
                        scenario={scenario}
                        lang={lang}
                        change={changeGrain}
                        inspect={(table, column) => {
                          setTab("er");
                          setInspect({ table, column, source: false });
                        }}
                      />
                      {spec.grainStep.supportsDedupeToggle && (
                        <label className="sc-check-toggle">
                          <input
                            type="checkbox"
                            checked={draft.dedupeRetries}
                            onChange={(e) => {
                              setGrainCheck(
                                spec.grainStep.evaluateGrain(
                                  draft.grainCols,
                                  e.target.checked,
                                  draft.factName,
                                ),
                              );
                              updateDraft((p) => ({ ...p, dedupeRetries: e.target.checked }));
                            }}
                          />
                          <span>
                            <strong>
                              <RichInline text={spec.grainStep.supportsDedupeToggle.label[lang]} />
                            </strong>
                            <small>
                              <RichInline text={spec.grainStep.supportsDedupeToggle.hint[lang]} />
                            </small>
                          </span>
                        </label>
                      )}

                      {grainCheck && (
                        <output
                          ref={grainOutput}
                          className={`sc-check-banner ${grainCheck.ok ? "is-ok" : "is-bad"}`}
                        >
                          <p className="sc-check-msg">
                            <RichInline text={grainCheck.message[lang]} />
                          </p>
                          <p className="sc-check-meta">
                            {grainCheck.rowCount} / {grainCheck.expectedCount}{" "}
                            {lang === "vi" ? "dòng khớp dữ liệu nguồn" : "rows vs source export"}
                          </p>
                          {grainCheck.sampleTable && (
                            <div className="sc-sample-item sc-diag-table">
                              <SampleRowsTable
                                title={grainCheck.sampleTable.name}
                                columns={grainCheck.sampleTable.columns}
                                rows={grainCheck.sampleTable.rows}
                              />
                            </div>
                          )}
                        </output>
                      )}
                    </>
                  )}
                </div>
              )}

              {step === "measures" && (
                <div className="sc-mod-panel">
                  <MetricChoices
                    spec={spec}
                    draft={draft}
                    lang={lang}
                    toggle={toggleMetric}
                    focus={metric}
                    setFocus={setMetric}
                  />
                  <details>
                    <summary>
                      {vi ? "Tùy chỉnh cột và công thức" : "Customize fields and formulas"}
                    </summary>
                    <div className="sc-measure-list">
                      {draft.measures.map((m) => {
                        const isFocused = m.id === activeMeasureId;
                        return (
                          <div
                            key={m.id}
                            className={`sc-measure-card${isFocused ? " is-focused" : ""}`}
                          >
                            <div className="sc-measure-head">
                              <input
                                type="text"
                                aria-label="Measure column name"
                                className="sc-text-input is-compact"
                                value={m.name}
                                placeholder="measure_name"
                                onFocus={() => setActiveMeasureId(m.id)}
                                onChange={(e) => patchMeasure(m.id, { name: e.target.value })}
                              />
                              <select
                                aria-label="Measure additivity"
                                value={m.additivity}
                                onChange={(e) =>
                                  patchMeasure(m.id, {
                                    additivity: e.target.value as MeasureAdditivity,
                                  })
                                }
                              >
                                <option value="additive">Additive (SUM)</option>
                                <option value="semi_additive">Semi-additive</option>
                                <option value="non_additive">Non-additive</option>
                              </select>
                              {draft.measures.length > 1 && (
                                <button
                                  type="button"
                                  className="sc-link-btn is-danger"
                                  onClick={() => removeMeasure(m.id)}
                                >
                                  {lang === "vi" ? "Xóa" : "Remove"}
                                </button>
                              )}
                            </div>
                            <textarea
                              rows={2}
                              className="sc-formula-input"
                              aria-label={`SQL formula for ${m.name}`}
                              placeholder={spec.factsStep.formulaPlaceholder}
                              value={m.formula}
                              onFocus={() => setActiveMeasureId(m.id)}
                              onChange={(e) => patchMeasure(m.id, { formula: e.target.value })}
                            />
                          </div>
                        );
                      })}
                      <button
                        type="button"
                        className="btn btn-quiet btn-small"
                        onClick={addMeasure}
                      >
                        + {lang === "vi" ? "Thêm Measure" : "Add Measure"}
                      </button>
                    </div>
                  </details>
                </div>
              )}

              {step === "fact-tables" && (
                <div className="sc-mod-panel">
                  <h2 className="sc-mod-title">
                    {vi
                      ? "Đặt số đo khác grain vào đâu?"
                      : "Where does a measure at another grain belong?"}
                  </h2>
                  <p className="sc-model-note">
                    <code>
                      {other.source}.{other.measure}
                    </code>{" "}
                    {vi ? "có một giá trị cho mỗi" : "has one value per"} <code>{other.key}</code>.
                  </p>
                  <fieldset className="sc-model-options">
                    <legend>{vi ? "Cách lưu số đo" : "Measure placement"}</legend>
                    {(
                      [
                        [
                          "separate",
                          vi ? "Tách thành bảng fact riêng" : "Create a separate fact table",
                        ],
                        [
                          "mixed",
                          vi ? "Thêm cột vào fact hiện tại" : "Add a column to the current fact",
                        ],
                        [
                          "exclude",
                          vi ? "Bỏ khỏi phạm vi mô hình này" : "Leave it outside this model",
                        ],
                      ] as [FactPlacement, string][]
                    ).map(([value, title]) => (
                      <label key={value}>
                        <input
                          type="radio"
                          name="fact-placement"
                          checked={draft.factPlacement === value}
                          onChange={() => updateDraft((p) => ({ ...p, factPlacement: value }))}
                        />
                        {title}
                      </label>
                    ))}
                  </fieldset>
                  {draft.factPlacement === "mixed" && (
                    <output className="sc-check-banner is-bad">{other.risk[lang]}</output>
                  )}
                  {draft.factPlacement === "separate" && (
                    <SampleRowsTable
                      title={other.name}
                      columns={[other.key, other.measure]}
                      rows={scenario.sourceTables
                        .filter((t) => t.name === other.source)
                        .flatMap((t) =>
                          t.rows.map((row) => [
                            row[t.columns.indexOf(other.key)],
                            row[t.columns.indexOf(other.measure)],
                          ]),
                        )}
                    />
                  )}
                </div>
              )}

              {step === "dimensions" && (
                <div className="sc-mod-panel">
                  <h2 className="sc-mod-title">
                    {vi
                      ? "Chọn nguồn và thuộc tính cho dimension"
                      : "Map source attributes into dimensions"}
                  </h2>
                  {dimensionPicker}
                  {!addDimension && !draft.dimensions.length && (
                    <p className="sc-model-note">
                      {vi
                        ? "Chọn Add table để tạo dimension từ bảng nguồn. Khóa nghiệp vụ sẽ được thêm trước, sau đó bạn chọn các thuộc tính cần cho báo cáo."
                        : "Choose Add table to build a dimension from a source. Start with the business key and select the attributes your reports need."}
                    </p>
                  )}
                  {remainingFeeds.length > 0 && addDimension && (
                    <div className="sc-feed-options">
                      {remainingFeeds.map((feed) => (
                        <button
                          type="button"
                          className="sys-option"
                          key={feed.id}
                          onClick={() => addDimensionFromFeed(feed.id)}
                        >
                          <span>
                            <strong>{feed.label[lang]}</strong> ·{" "}
                            <code>{design.dimensions[feed.id].source}</code> →{" "}
                            <code>{feed.defaultName}</code>
                            <small>
                              <RichInline text={feed.description[lang]} />
                            </small>
                          </span>
                        </button>
                      ))}
                    </div>
                  )}
                  {!addDimension && (
                    <div>
                      {draft.dimensions
                        .filter((dim) => dim === activeDimension)
                        .map((dim) => {
                          const feed = feedMap.get(dim.feedId);
                          if (!feed) return null;
                          const from = design.dimensions[feed.id];
                          return (
                            <section key={dim.id} className="sc-dim-card">
                              <div className="sc-dim-card-head">
                                <strong>{from.source}</strong>
                                <span aria-hidden="true">→</span>
                                <input
                                  type="text"
                                  aria-label={vi ? "Tên bảng dimension" : "Dimension table name"}
                                  className="sc-text-input is-compact"
                                  value={dim.name}
                                  onChange={(e) => patchDimension(dim.id, { name: e.target.value })}
                                />
                                <button
                                  type="button"
                                  className="sc-link-btn is-danger"
                                  onClick={() => removeDimension(dim.id)}
                                >
                                  {vi ? "Xóa" : "Remove"}
                                </button>
                              </div>
                              <p className="sc-model-note">
                                <RichInline text={feed.description[lang]} />
                              </p>
                              <div className="sc-column-options">
                                {feed.columns.map((col) => {
                                  const active =
                                    !!col.pk || (dim.selectedColumns?.includes(col.name) ?? true);
                                  const role = columnOrigin(
                                    scenario,
                                    draft,
                                    dim.name,
                                    col.name,
                                    lang,
                                  );
                                  return (
                                    <label key={col.name}>
                                      <input
                                        type="checkbox"
                                        checked={active}
                                        disabled={!!col.pk}
                                        onChange={() => toggleAttribute(feed.id, col.name)}
                                      />
                                      <code>{col.name}</code>
                                      <span>
                                        {col.pk
                                          ? vi
                                            ? "Khóa nghiệp vụ"
                                            : "Business key"
                                          : role.explanation}
                                        <small>{dimensionColumnSource(from, col.name)}</small>
                                      </span>
                                    </label>
                                  );
                                })}
                              </div>
                              <p className="sc-table-summary" aria-live="polite">
                                {
                                  feed.columns.filter(
                                    (col) =>
                                      col.pk || (dim.selectedColumns?.includes(col.name) ?? true),
                                  ).length
                                }{" "}
                                / {feed.columns.length} {vi ? "cột đã chọn" : "fields selected"}
                              </p>
                            </section>
                          );
                        })}
                    </div>
                  )}
                </div>
              )}

              {(step === "keys" || step === "relationships" || step === "history") && (
                <div className="sc-mod-panel">
                  <h2 className="sc-mod-title">
                    {step === "keys"
                      ? vi
                        ? "Khóa nào định danh một dòng dimension?"
                        : "What identifies one dimension row?"
                      : step === "relationships"
                        ? vi
                          ? "Fact tìm đúng một dòng dimension thế nào?"
                          : "How does the fact resolve exactly one dimension row?"
                        : vi
                          ? "Thuộc tính đổi thì dữ liệu cũ ra sao?"
                          : "What happens when an attribute changes?"}
                  </h2>
                  {step === "history" && (
                    <div className="sc-design-handoff">
                      <span>{vi ? "Quyết định ở System Design" : "System Design decision"}</span>
                      <strong>
                        {designHistory
                          ? HISTORY_LABELS[designHistory][lang]
                          : vi
                            ? "Chưa chọn cách lưu lịch sử"
                            : "History decision pending"}
                      </strong>
                      {designHistory && changeFeeds.length > 0 && !historyApplied && (
                        <button type="button" className="btn btn-small" onClick={applyHistory}>
                          {designHistory === "scd2"
                            ? vi
                              ? "Áp dụng SCD2, khóa thay thế và tra theo thời điểm"
                              : "Apply SCD2, surrogate keys and as-of lookups"
                            : vi
                              ? "Áp dụng cho thuộc tính thay đổi"
                              : "Apply to changing attributes"}
                          {" · "}
                          {changeFeeds.map((d) => d.name).join(", ")}
                        </button>
                      )}
                      <button type="button" className="sc-link-btn" onClick={onOpenDesignHistory}>
                        {vi ? "Mở quyết định" : "Open decision"}
                      </button>
                    </div>
                  )}
                  {draft.dimensions.length === 0 && (
                    <button type="button" className="sc-link-btn" onClick={() => goToStep(4)}>
                      {vi ? "Thêm dimension ở bước 5" : "Add dimensions in step 5"}
                    </button>
                  )}
                  {dimensionPicker}
                  {draft.dimensions
                    .filter((dim) => dim === activeDimension)
                    .map((dim) => {
                      const feed = feedMap.get(dim.feedId);
                      if (!feed) return null;
                      const from = design.dimensions[feed.id];
                      const naturalKey = feed.columns.find((col) => col.pk)?.name;
                      const change = from.change;
                      const keepsHistory = dim.history === "scd2";
                      const lookup =
                        dim.lookup === undefined ? (keepsHistory ? "as-of" : "key") : dim.lookup;
                      const target = previewTables[draft.dimensions.indexOf(dim) + 1];
                      const pk = target?.columns.find((c) => c.pk)?.name;
                      const references = previewTables[0].columns.filter(
                        (c) => c.ref === `${target?.name}.${pk}`,
                      );
                      return (
                        <section key={dim.id} className="sc-dim-card sc-decision-card">
                          {step !== "history" && (
                            <p className="sc-model-note">
                              <RichInline text={feed.description[lang]} />
                            </p>
                          )}
                          {step === "keys" && (
                            <fieldset className="sc-model-options">
                              <legend>
                                {vi ? "Khóa chính của dimension" : "Dimension primary key"}
                              </legend>
                              {[false, true].map((surrogate) => (
                                <label key={String(surrogate)}>
                                  <input
                                    type="radio"
                                    name="key-kind"
                                    checked={dim.useSurrogateKey === surrogate}
                                    onChange={() =>
                                      patchDimension(dim.id, { useSurrogateKey: surrogate })
                                    }
                                  />
                                  <span>
                                    <strong>
                                      {surrogate
                                        ? vi
                                          ? "Khóa thay thế (surrogate key)"
                                          : "Surrogate key"
                                        : vi
                                          ? "Khóa nghiệp vụ"
                                          : "Business key"}
                                    </strong>
                                    <small>
                                      {surrogate
                                        ? vi
                                          ? `Tạo khóa cho từng phiên bản. Giữ ${naturalKey} để tra từ nguồn.`
                                          : `Generate a new key per version. Keep ${naturalKey} for source lookups.`
                                        : vi
                                          ? `Dùng trực tiếp ${naturalKey}. Mỗi mã chỉ có một dòng.`
                                          : `Use ${naturalKey} directly. Each identifier can only appear once.`}
                                    </small>
                                  </span>
                                </label>
                              ))}
                            </fieldset>
                          )}
                          {step === "relationships" && (
                            <>
                              <fieldset className="sc-model-options">
                                <legend>
                                  {vi
                                    ? "Tra khóa khi nạp fact"
                                    : "Key lookup when loading the fact"}
                                </legend>
                                {(["key", "as-of"] as const).map((mode) => (
                                  <label key={mode}>
                                    <input
                                      type="radio"
                                      name="lookup-kind"
                                      checked={lookup === mode}
                                      onChange={() => patchDimension(dim.id, { lookup: mode })}
                                    />
                                    <span>
                                      <strong>
                                        {mode === "key"
                                          ? vi
                                            ? "Theo khóa nghiệp vụ"
                                            : "By business key"
                                          : vi
                                            ? "Theo khóa và thời điểm"
                                            : "By key and event time"}
                                      </strong>
                                      <small>
                                        {mode === "key"
                                          ? vi
                                            ? "Tra một dòng duy nhất cho mỗi mã."
                                            : "Look up a single row per identifier."
                                          : vi
                                            ? "Tra phiên bản có hiệu lực khi phát sinh giao dịch."
                                            : "Find the version in effect when the event occurred."}
                                      </small>
                                    </span>
                                  </label>
                                ))}
                                {lookup !== null && (
                                  <button
                                    type="button"
                                    className="sc-link-btn"
                                    onClick={() => patchDimension(dim.id, { lookup: null })}
                                  >
                                    {vi ? "Gỡ liên kết" : "Disconnect"}
                                  </button>
                                )}
                              </fieldset>
                              {feed.secondaryFkName && (
                                <label className="sc-inline-check">
                                  <input
                                    type="checkbox"
                                    checked={dim.dualFk !== false}
                                    onChange={(e) =>
                                      patchDimension(dim.id, { dualFk: e.target.checked })
                                    }
                                  />
                                  {vi ? "Nối cả vai trò điểm trả" : "Also link the drop-off role"}
                                </label>
                              )}
                              {dim.lookup !== null && (
                                <ul className="sc-lookup-example">
                                  {from.lookup
                                    .slice(0, dim.dualFk === false ? 1 : from.lookup.length)
                                    .map((expr) => (
                                      <li key={expr}>
                                        <code>{expr}</code>
                                      </li>
                                    ))}
                                  {(dim.lookup === "as-of" ||
                                    (dim.lookup === undefined && keepsHistory)) && (
                                    <li>
                                      <code>valid_from ≤ {design.eventTime} &lt; valid_to</code>
                                    </li>
                                  )}
                                </ul>
                              )}
                              {scenario.id === "ride-hailing" && change && (
                                <p className="sc-model-note">
                                  {vi
                                    ? "Lookup lịch sử cần thời điểm đặt chuyến từ hệ thống nguồn. Bản trích mẫu chưa có cột này."
                                    : "The historical lookup needs the booking timestamp from the source system. This sample extract omits it."}
                                </p>
                              )}
                            </>
                          )}
                          {step !== "history" && target && (
                            <div className="flow-reference" aria-live="polite">
                              <span>PK</span>
                              <code>
                                {target.name}.{pk}
                              </code>
                              {references.map((column) => (
                                <div key={column.name}>
                                  <span>FK</span>
                                  <code>
                                    {previewTables[0].name}.{column.name}
                                  </code>
                                </div>
                              ))}
                              {references.length === 0 && step === "keys" && (
                                <button
                                  type="button"
                                  className="sc-link-btn"
                                  onClick={() => goToStep(6)}
                                >
                                  {vi ? "Nối khóa này với fact" : "Link this key to the fact"} →
                                </button>
                              )}
                            </div>
                          )}
                          {step === "history" && (
                            <>
                              <div className="sc-policies">
                                {HISTORY_POLICIES.map((policy) => (
                                  <button
                                    key={policy}
                                    type="button"
                                    aria-pressed={dim.history === policy}
                                    onClick={() => patchDimension(dim.id, { history: policy })}
                                  >
                                    {HISTORY_LABELS[policy][lang]}
                                  </button>
                                ))}
                              </div>
                              {change && designHistory && designHistory !== dim.history && (
                                <p className="sc-model-note">
                                  {vi
                                    ? "Lựa chọn này khác quyết định ở System Design."
                                    : "This differs from the System Design decision."}
                                </p>
                              )}
                              <HistoryExample
                                scenario={scenario}
                                lang={lang}
                                feedId={dim.feedId}
                                policy={dim.history}
                                dimension={dim}
                              />
                              {keepsHistory &&
                                dim.lookup !== undefined &&
                                dim.lookup !== "as-of" && (
                                  <button
                                    type="button"
                                    className="sc-link-btn"
                                    onClick={() => goToStep(6)}
                                  >
                                    {vi
                                      ? "Bước 7 · Chọn tra theo thời điểm"
                                      : "Step 7 · Set an as-of lookup"}
                                  </button>
                                )}
                              {keepsHistory && !dim.useSurrogateKey && (
                                <p className="sc-model-note">
                                  {vi
                                    ? "Quay lại bước khóa để cấp surrogate key riêng cho mỗi phiên bản."
                                    : "Go to Dimension keys to give each version its own surrogate key."}
                                </p>
                              )}
                              {keepsHistory && (
                                <p className="sc-model-note">
                                  {vi
                                    ? "Fact cũ giữ khóa phiên bản cũ. Fact mới tra theo khoảng hiệu lực [valid_from, valid_to)."
                                    : "Old facts keep their original version key. New facts look up the validity interval [valid_from, valid_to)."}
                                </p>
                              )}
                            </>
                          )}
                        </section>
                      );
                    })}
                </div>
              )}

              {step === "missing" && (
                <div className="sc-mod-panel">
                  <h2 className="sc-mod-title">
                    {vi
                      ? "Fact sẽ trỏ đi đâu khi thiếu khóa nguồn?"
                      : "Where should a fact point when a source key is missing?"}
                  </h2>
                  <fieldset className="sc-model-options">
                    <legend>
                      {vi ? "Khi không tìm thấy dimension" : "When a dimension lookup misses"}
                    </legend>
                    {(
                      [
                        [
                          "unknown",
                          vi ? "Nối vào dòng mặc định Unknown" : "Use an Unknown dimension member",
                        ],
                        ["null", vi ? "Để khóa ngoại NULL" : "Leave the foreign key NULL"],
                        ["drop", vi ? "Loại dòng fact" : "Drop the fact row"],
                      ] as [MissingPolicy, string][]
                    ).map(([value, title]) => (
                      <label key={value}>
                        <input
                          type="radio"
                          name="missing-policy"
                          checked={draft.missingPolicy === value}
                          onChange={() => updateDraft((p) => ({ ...p, missingPolicy: value }))}
                        />
                        {title}
                      </label>
                    ))}
                  </fieldset>
                  {draft.missingPolicy === "unknown" &&
                    (() => {
                      const targets = new Set(
                        previewTables[0].columns.flatMap((col) => (col.ref ? [col.ref] : [])),
                      );
                      return (
                        <SampleRowsTable
                          title={
                            vi ? "Dòng mặc định và giá trị FK" : "Default rows and fact FK values"
                          }
                          columns={["dimension", "primary_key", "default_value", "fact_fk"]}
                          rows={previewTables.flatMap((table) =>
                            table.columns
                              .filter((col) => targets.has(`${table.name}.${col.name}`))
                              .map((col) => [
                                table.name,
                                col.name,
                                "Unknown",
                                col.type === "STRING" ? "__unknown__" : -1,
                              ]),
                          )}
                        />
                      );
                    })()}
                  {draft.missingPolicy === "null" && (
                    <output className="sc-check-banner is-bad">
                      {vi
                        ? "INNER JOIN bỏ qua các dòng có FK NULL."
                        : "An inner join drops fact rows with NULL foreign keys."}
                    </output>
                  )}
                  {draft.missingPolicy === "drop" && (
                    <output className="sc-check-banner is-bad">
                      {vi
                        ? "Loại fact làm giảm số đếm và tổng tiền."
                        : "Dropping facts understates counts and totals."}
                    </output>
                  )}
                </div>
              )}
            </>
          )}
        </div>
        <footer className="sc-work-foot">
          <button
            type="button"
            className="btn btn-quiet btn-small"
            disabled={stepIndex === 0}
            onClick={() => goToStep(stepIndex - 1)}
          >
            {vi ? "Bước trước" : "Previous"}
          </button>
          <div className="sc-work-foot-end">
            {stepIndex !== lastStep && hasFact && (
              <button className="sc-link-btn" type="button" onClick={runCheckModel}>
                {vi ? "Kiểm tra mô hình" : "Check model"}
              </button>
            )}
            {step === "grain" && draft.grainCols.length > 0 && (
              <button type="button" className="btn btn-small" onClick={runCheckGrain}>
                {vi ? "Kiểm tra grain" : "Check grain"}
              </button>
            )}
            {stepIndex < lastStep ? (
              <button
                type="button"
                className="btn btn-primary btn-small"
                disabled={step === "process" ? !status[0] : !status[1]}
                onClick={() => goToStep(stepIndex + 1)}
              >
                {vi ? "Tiếp" : "Next"} · {labels[stepIndex + 1]}
              </button>
            ) : fullCheck?.passed ? (
              <button type="button" className="btn btn-primary btn-small" onClick={onNextStage}>
                {vi ? "Sang SQL / PySpark" : "Continue to SQL / PySpark"}
              </button>
            ) : (
              <button type="button" className="btn btn-primary btn-small" onClick={runCheckModel}>
                {passedAlready
                  ? vi
                    ? "Kiểm tra lại mô hình"
                    : "Check model again"
                  : vi
                    ? "Kiểm tra mô hình"
                    : "Check model"}
              </button>
            )}
          </div>
        </footer>
      </section>
      <dialog
        ref={preview}
        className="sc-preview-dialog"
        aria-label={vi ? "Mô hình dữ liệu" : "Data model"}
      >
        <ScenarioModelingPreview
          key={`${step}:${tab}`}
          initialTab={tab === "er" ? (step === "process" ? "source" : "model") : tab}
          scenario={scenario}
          spec={spec}
          draft={draft}
          lang={lang}
          onClose={() => preview.current?.close()}
        />
      </dialog>
    </div>
  );
}

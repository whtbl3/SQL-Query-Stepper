import { type CSSProperties, type ReactNode, useEffect, useMemo, useRef, useState } from "react";
import { ReadOnlyCodeEditor } from "../../ReadOnlyCodeEditor";
import { SampleRowsTable } from "../../content/ResultComparison";
import { SchemaCanvas, layout } from "../modeling/SchemaCanvas";
import { generateSqlDdl } from "../modeling/ddl";
import "../practice.css";
import {
  type DimensionCheckResult,
  type FullModelCheckResult,
  type GrainCheckResult,
  type HistoryPolicy,
  type MeasureAdditivity,
  type ModelDimensionDraft,
  type ModelMeasureDraft,
  SCENARIO_MODELING_LABS,
  type ScenarioModelDraft,
  createEmptyModelDraft,
  previewCanvasTables,
} from "./scenarioModelingLab";
import type { EndToEndScenario, SampleTable } from "./scenariosData";

type ModelStep = 1 | 2 | 3 | 4;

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
      parts.push(<strong key={m.index}>{token.slice(2, -2)}</strong>);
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

export function ScenarioModelingStage({
  scenario,
  lang,
  passedAlready,
  onPass,
  onNextStage,
}: {
  scenario: EndToEndScenario;
  lang: "vi" | "en";
  passedAlready: boolean;
  onPass: () => void;
  onNextStage: () => void;
}) {
  const spec = SCENARIO_MODELING_LABS[scenario.id];
  const [step, setStep] = useState<ModelStep>(1);
  const [draft, setDraft] = useState<ScenarioModelDraft>(() => loadDraft(scenario.id));
  const [grainCheck, setGrainCheck] = useState<GrainCheckResult | null>(null);
  const [dimCheck, setDimCheck] = useState<DimensionCheckResult | null>(null);
  const [fullCheck, setFullCheck] = useState<FullModelCheckResult | null>(null);
  const [diagramTab, setDiagramTab] = useState<"er" | "ddl">("er");
  const [diagramOpen, setDiagramOpen] = useState(true);
  const [activeMeasureId, setActiveMeasureId] = useState<string>(
    () => loadDraft(scenario.id).measures[0]?.id ?? "m-init-1",
  );
  const splitRef = useRef<HTMLDivElement>(null);
  const [briefShare, setBriefShare] = useState(readBriefShare);

  useEffect(() => {
    const fresh = loadDraft(scenario.id);
    setDraft(fresh);
    setStep(1);
    setGrainCheck(null);
    setDimCheck(null);
    setFullCheck(null);
    setActiveMeasureId(fresh.measures[0]?.id ?? "m-init-1");
  }, [scenario.id]);

  const updateDraft = (updater: (prev: ScenarioModelDraft) => ScenarioModelDraft) => {
    setDraft((prev) => {
      const next = updater(prev);
      saveDraft(scenario.id, next);
      return next;
    });
  };

  const resizeBrief = (val: number) => {
    const clamped = Math.min(0.56, Math.max(0.24, val));
    setBriefShare(clamped);
    try {
      localStorage.setItem(BRIEF_KEY, String(clamped));
    } catch {
      // Ignore storage errors.
    }
  };

  // Step completion flags
  const step1Done =
    draft.processPick !== null && Boolean(spec.processStep.options[draft.processPick]?.valid);
  const liveGrain = useMemo(
    () =>
      grainCheck ??
      (draft.grainCols.length > 0
        ? spec.grainStep.evaluateGrain(draft.grainCols, draft.dedupeRetries, draft.factName)
        : null),
    [grainCheck, draft.grainCols, draft.dedupeRetries, draft.factName, spec],
  );
  const step2Done = Boolean(grainCheck?.ok || (draft.grainCols.length > 0 && liveGrain?.ok));
  const step3Done = Boolean(dimCheck?.ok);
  const step4Done = Boolean(fullCheck?.passed || passedAlready);

  const canvasTables = useMemo(() => previewCanvasTables(spec, draft), [spec, draft]);
  const laidOutTables = useMemo(() => layout(canvasTables, true), [canvasTables]);
  const ddlText = useMemo(() => generateSqlDdl(canvasTables), [canvasTables]);

  const canvasStatus = useMemo(() => {
    const marks = new Map<string, "ok" | "partial">();
    const factName = canvasTables[0]?.name;
    if (factName && grainCheck) marks.set(factName, grainCheck.ok ? "ok" : "partial");
    if (dimCheck) {
      for (const t of canvasTables.slice(1)) {
        marks.set(t.name, dimCheck.ok ? "ok" : "partial");
      }
    }
    return marks;
  }, [canvasTables, grainCheck, dimCheck]);

  const runCheckGrain = () => {
    setGrainCheck(
      spec.grainStep.evaluateGrain(draft.grainCols, draft.dedupeRetries, draft.factName),
    );
  };

  const runCheckDimensions = () => {
    setDimCheck(spec.dimensionStep.evaluateDimensions(draft.dimensions));
  };

  const runCheckModel = () => {
    const result = spec.factsStep.evaluateModel(draft);
    setFullCheck(result);
    if (result.passed) {
      onPass();
    }
  };

  const toggleGrainCol = (colId: string) => {
    setGrainCheck(null);
    updateDraft((prev) => ({
      ...prev,
      grainCols: prev.grainCols.includes(colId)
        ? prev.grainCols.filter((c) => c !== colId)
        : [...prev.grainCols, colId],
    }));
  };

  const addDimensionFromFeed = (feedId: string) => {
    const feed = spec.dimensionStep.feeds.find((f) => f.id === feedId);
    if (!feed) return;
    setDimCheck(null);
    const id = `dim-${Date.now()}-${Math.random().toString(36).slice(2, 6)}`;
    const nextDim: ModelDimensionDraft = {
      id,
      name: feed.defaultName,
      feedId: feed.id,
      history: feed.recommendedHistory,
      useSurrogateKey: feed.recommendedHistory === "scd2",
      dualFk: feed.dualFk,
    };
    updateDraft((prev) => ({
      ...prev,
      dimensions: [...prev.dimensions, nextDim],
    }));
  };

  const patchDimension = (id: string, patch: Partial<ModelDimensionDraft>) => {
    setDimCheck(null);
    updateDraft((prev) => ({
      ...prev,
      dimensions: prev.dimensions.map((d) => (d.id === id ? { ...d, ...patch } : d)),
    }));
  };

  const removeDimension = (id: string) => {
    setDimCheck(null);
    updateDraft((prev) => ({
      ...prev,
      dimensions: prev.dimensions.filter((d) => d.id !== id),
    }));
  };

  const addMeasure = () => {
    setFullCheck(null);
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
    setFullCheck(null);
    updateDraft((prev) => ({
      ...prev,
      measures: prev.measures.map((m) => (m.id === id ? { ...m, ...patch } : m)),
    }));
  };

  const removeMeasure = (id: string) => {
    setFullCheck(null);
    updateDraft((prev) => {
      const next = prev.measures.filter((m) => m.id !== id);
      return { ...prev, measures: next.length > 0 ? next : prev.measures };
    });
  };

  const insertToken = (token: string) => {
    const targetId =
      draft.measures.find((m) => m.id === activeMeasureId)?.id ?? draft.measures[0]?.id;
    if (!targetId) return;
    setFullCheck(null);
    updateDraft((prev) => ({
      ...prev,
      measures: prev.measures.map((m) => {
        if (m.id !== targetId) return m;
        const spacer =
          m.formula.length === 0 || m.formula.endsWith(" ") || token.startsWith(",") ? "" : " ";
        return { ...m, formula: `${m.formula}${spacer}${token}` };
      }),
    }));
  };

  const loadSample = () => {
    const sample = structuredClone(spec.sampleSolution);
    saveDraft(scenario.id, sample);
    setDraft(sample);
    setActiveMeasureId(sample.measures[0]?.id ?? "m1");
    setGrainCheck(
      spec.grainStep.evaluateGrain(sample.grainCols, sample.dedupeRetries, sample.factName),
    );
    setDimCheck(spec.dimensionStep.evaluateDimensions(sample.dimensions));
    setFullCheck(spec.factsStep.evaluateModel(sample));
  };

  const resetDraft = () => {
    const empty = createEmptyModelDraft(spec);
    saveDraft(scenario.id, empty);
    setDraft(empty);
    setStep(1);
    setGrainCheck(null);
    setDimCheck(null);
    setFullCheck(null);
    setActiveMeasureId(empty.measures[0]?.id ?? "m-init-1");
  };

  const stepMeta: { n: ModelStep; title: BiLabel; done: boolean }[] = [
    { n: 1, title: { vi: "Business Process", en: "Business Process" }, done: step1Done },
    { n: 2, title: { vi: "Fact & Check Grain", en: "Fact & Check Grain" }, done: step2Done },
    { n: 3, title: { vi: "Dimensions & SCD", en: "Dimensions & SCD" }, done: step3Done },
    { n: 4, title: { vi: "Fact & Công thức", en: "Facts & Formulas" }, done: step4Done },
  ];

  const feedMap = useMemo(() => new Map(spec.dimensionStep.feeds.map((f) => [f.id, f])), [spec]);
  const usedFeedIds = useMemo(
    () => new Set(draft.dimensions.map((d) => d.feedId)),
    [draft.dimensions],
  );

  return (
    <div
      className="sc-split-pane sc-mod-split"
      ref={splitRef}
      style={{ "--sc-brief-share": `${briefShare * 100}%` } as CSSProperties}
    >
      {/* Left Pane: 4-step navigator + Your Model Must Answer + Raw OLTP tables */}
      <aside className="sc-context-pane">
        <div className="sc-mod-steps-head">
          <h4>{lang === "vi" ? "4 bước thiết kế Kimball" : "4 Kimball Steps"}</h4>
          <div className="sc-mod-util">
            <button type="button" className="sc-link-btn" onClick={loadSample}>
              {lang === "vi" ? "Nạp mẫu" : "Sample"}
            </button>
            <button type="button" className="sc-link-btn" onClick={resetDraft}>
              {lang === "vi" ? "Làm mới" : "Reset"}
            </button>
          </div>
        </div>

        <ol className="sc-mod-stepper" aria-label="Modeling steps">
          {stepMeta.map((s) => (
            <li key={s.n}>
              <button
                type="button"
                className={`sc-mod-step-btn${step === s.n ? " is-active" : ""}${s.done ? " is-done" : ""}`}
                aria-current={step === s.n ? "step" : undefined}
                onClick={() => setStep(s.n)}
              >
                <span className="sc-mod-step-dot" aria-hidden="true">
                  {s.done ? "✓" : s.n}
                </span>
                <span>{s.title[lang]}</span>
              </button>
            </li>
          ))}
        </ol>

        <section className="sc-must-answer">
          <h4>{lang === "vi" ? "Mô hình phải trả lời được" : "Your Model Must Answer"}</h4>
          <ul>
            {scenario.modeling.businessQuestions[lang].map((q, idx) => (
              <li key={q} className={step4Done ? "is-ok" : undefined}>
                <span className="sc-ma-mark" aria-hidden="true">
                  {step4Done ? "✓" : `Q${idx + 1}`}
                </span>
                <span>
                  <RichInline text={q} />
                </span>
              </li>
            ))}
            <li className={dimCheck?.historyOk && step4Done ? "is-ok" : undefined}>
              <span className="sc-ma-mark" aria-hidden="true">
                {dimCheck?.historyOk && step4Done ? "✓" : "H"}
              </span>
              <span>
                {lang === "vi"
                  ? "Old reports never change: báo cáo kỳ cũ không đổi sau khi Master Data cập nhật."
                  : "Old reports never change: historical totals stay locked after master updates."}
              </span>
            </li>
          </ul>
        </section>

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

      {/* Right Pane: Live ER Diagram / SQL DDL + Interactive Step Workbench */}
      <section className="sc-mod-work" aria-live="polite">
        <div className={`sc-mod-canvas-wrap${diagramOpen ? "" : " is-collapsed"}`}>
          <div className="sc-mod-canvas-bar">
            <div className="sc-mod-canvas-tabs" role="tablist" aria-label="Schema preview">
              <button
                type="button"
                role="tab"
                aria-selected={diagramTab === "er"}
                onClick={() => setDiagramTab("er")}
              >
                ER Canvas ({canvasTables.length})
              </button>
              <button
                type="button"
                role="tab"
                aria-selected={diagramTab === "ddl"}
                onClick={() => setDiagramTab("ddl")}
              >
                SQL DDL
              </button>
            </div>
            <button type="button" className="sc-link-btn" onClick={() => setDiagramOpen((v) => !v)}>
              {diagramOpen
                ? lang === "vi"
                  ? "Thu gọn sơ đồ"
                  : "Collapse diagram"
                : lang === "vi"
                  ? "Mở sơ đồ"
                  : "Show diagram"}
            </button>
          </div>
          {diagramOpen && (
            <div className="sc-mod-canvas-body">
              {diagramTab === "er" ? (
                <SchemaCanvas tables={laidOutTables} readOnly status={canvasStatus} />
              ) : (
                <div className="sc-mod-ddl-scroll">
                  <ReadOnlyCodeEditor code={ddlText} language="sql" />
                </div>
              )}
            </div>
          )}
        </div>

        <div
          className="sc-work-scroll sc-mod-builder"
          onKeyDown={(e) => {
            if ((e.ctrlKey || e.metaKey) && e.key === "Enter") {
              e.preventDefault();
              if (step === 2) runCheckGrain();
              else if (step === 3) runCheckDimensions();
              else if (step === 4) runCheckModel();
            }
          }}
        >
          {/* STEP 1: Business Process */}
          {step === 1 && (
            <div className="sc-mod-panel">
              <p className="sys-cw-kicker">
                {lang === "vi" ? "BƯỚC 1 / 4 · BUSINESS PROCESS" : "STEP 1 OF 4 · BUSINESS PROCESS"}
                <span>{lang === "vi" ? "CHỌN MỘT PHƯƠNG ÁN" : "PICK ONE"}</span>
              </p>
              <h2 className="sc-mod-title">
                <RichInline text={spec.processStep.prompt[lang]} />
              </h2>
              <ul className="sys-options">
                {spec.processStep.options.map((opt, idx) => {
                  const picked = draft.processPick === idx;
                  return (
                    <li key={opt.shortTag.en}>
                      <button
                        type="button"
                        className={`sys-option${picked ? (opt.valid ? " is-answer" : " is-miss") : ""}`}
                        aria-pressed={picked}
                        onClick={() => updateDraft((p) => ({ ...p, processPick: idx }))}
                      >
                        <span className="sys-cw-mark" aria-hidden="true" />
                        <span className="sys-option-text">
                          <RichInline text={opt.label[lang]} />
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
          {step === 2 && (
            <div className="sc-mod-panel">
              <p className="sys-cw-kicker">
                {lang === "vi"
                  ? "BƯỚC 2 / 4 · FACT & CHECK GRAIN"
                  : "STEP 2 OF 4 · FACT & CHECK GRAIN"}
                <span>
                  {lang === "vi"
                    ? `ĐỐI CHIẾU ${spec.grainStep.expectedRowCount} DÒNG THẬT`
                    : `CHECKED VS ${spec.grainStep.expectedRowCount} REAL ROWS`}
                </span>
              </p>
              <h2 className="sc-mod-title">
                {lang === "vi"
                  ? "Đặt tên bảng Fact & chọn cột khóa định nghĩa 1 dòng đại diện cho gì"
                  : "Name your Fact table & pick the source columns defining one row"}
              </h2>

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

              <div className="sc-chip-group">
                <p className="sc-sub-label">
                  {lang === "vi"
                    ? "One row per (chọn tổ hợp cột nguồn tối giản):"
                    : "One row per (select minimal source key columns):"}
                </p>
                <div className="sc-grain-chips">
                  {spec.grainStep.availableColumns.map((col) => {
                    const active = draft.grainCols.includes(col.id);
                    return (
                      <button
                        key={col.id}
                        type="button"
                        className={`sc-grain-chip${active ? " is-selected" : ""}`}
                        aria-pressed={active}
                        onClick={() => toggleGrainCol(col.id)}
                      >
                        <code>{col.label}</code>
                        <small>{col.note[lang]}</small>
                      </button>
                    );
                  })}
                </div>
              </div>

              {spec.grainStep.supportsDedupeToggle && (
                <label className="sc-check-toggle">
                  <input
                    type="checkbox"
                    checked={draft.dedupeRetries}
                    onChange={(e) => {
                      setGrainCheck(null);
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
                <output className={`sc-check-banner ${grainCheck.ok ? "is-ok" : "is-bad"}`}>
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
            </div>
          )}

          {/* STEP 3: Dimensions, Foreign Keys & SCD History */}
          {step === 3 && (
            <div className="sc-mod-panel">
              <p className="sys-cw-kicker">
                {lang === "vi"
                  ? "BƯỚC 3 / 4 · DIMENSIONS, KHÓA NỐI & SCD"
                  : "STEP 3 OF 4 · DIMENSIONS, KEYS & SCD"}
                <span>{lang === "vi" ? "MÔ PHỎNG ĐỘT BIẾN TIME-2" : "TIME-2 MUTATION TEST"}</span>
              </p>
              <h2 className="sc-mod-title">
                {lang === "vi"
                  ? "Thêm các bảng Dimension và quyết định chính sách giữ lịch sử (SCD)"
                  : "Add Dimension tables and pick their history strategy (SCD)"}
              </h2>

              <div className="sc-add-dim-row">
                <span className="sc-sub-label">
                  {lang === "vi" ? "Thêm từ nguồn:" : "Add from source:"}
                </span>
                {spec.dimensionStep.feeds.map((feed) => {
                  const already = usedFeedIds.has(feed.id);
                  return (
                    <button
                      key={feed.id}
                      type="button"
                      className={`sc-feed-add-btn${feed.isTrap ? " is-trap-hint" : ""}`}
                      disabled={already}
                      onClick={() => addDimensionFromFeed(feed.id)}
                    >
                      + {feed.label[lang]}
                    </button>
                  );
                })}
              </div>

              {draft.dimensions.length === 0 ? (
                <p className="sc-empty-hint">
                  {lang === "vi"
                    ? "Bấm các nút nguồn phía trên để thêm bảng Dimension (sơ đồ ER phía trên sẽ tự vẽ nối FK)."
                    : "Click source feeds above to add Dimensions — the live ER diagram updates automatically."}
                </p>
              ) : (
                <div className="sc-dim-grid">
                  {draft.dimensions.map((dim) => {
                    const feed = feedMap.get(dim.feedId);
                    if (!feed) return null;
                    return (
                      <div key={dim.id} className="sc-dim-card">
                        <div className="sc-dim-card-head">
                          <span className="sc-dim-badge">DIM</span>
                          <input
                            type="text"
                            aria-label="Dimension table name"
                            className="sc-text-input is-compact"
                            value={dim.name}
                            onChange={(e) => patchDimension(dim.id, { name: e.target.value })}
                          />
                          <button
                            type="button"
                            className="sc-link-btn is-danger"
                            onClick={() => removeDimension(dim.id)}
                          >
                            {lang === "vi" ? "Xóa" : "Remove"}
                          </button>
                        </div>
                        <p className="sc-dim-desc">
                          <RichInline text={feed.description[lang]} />
                        </p>
                        <div className="sc-dim-controls">
                          <label>
                            <span>{lang === "vi" ? "Lịch sử" : "History"}</span>
                            <select
                              value={dim.history}
                              onChange={(e) => {
                                const h = e.target.value as HistoryPolicy;
                                patchDimension(dim.id, {
                                  history: h,
                                  useSurrogateKey: h === "scd2" ? true : dim.useSurrogateKey,
                                });
                              }}
                            >
                              <option value="scd1">SCD1 — Overwrite</option>
                              <option value="scd2">SCD2 — Keep History</option>
                              <option value="static">Static / Calendar</option>
                            </select>
                          </label>
                          <label className="sc-inline-check">
                            <input
                              type="checkbox"
                              checked={dim.useSurrogateKey}
                              onChange={(e) =>
                                patchDimension(dim.id, { useSurrogateKey: e.target.checked })
                              }
                            />
                            <span>Surrogate Key (`_sk`)</span>
                          </label>
                          {feed.secondaryFkName && (
                            <span className="sc-role-pill">
                              Dual FK: {feed.fkName} &amp; {feed.secondaryFkName}
                            </span>
                          )}
                        </div>
                      </div>
                    );
                  })}
                </div>
              )}

              {dimCheck && (
                <output className={`sc-check-banner ${dimCheck.ok ? "is-ok" : "is-bad"}`}>
                  <p className="sc-check-msg">
                    <RichInline text={dimCheck.message[lang]} />
                  </p>
                  {dimCheck.issues.length > 0 && (
                    <ul className="sc-issue-list">
                      {dimCheck.issues.map((issue) => (
                        <li key={issue.en}>
                          <RichInline text={issue[lang]} />
                        </li>
                      ))}
                    </ul>
                  )}
                  {dimCheck.diffTable && (
                    <div className="sc-sample-item sc-diag-table">
                      <SampleRowsTable
                        title={dimCheck.diffTable.name}
                        columns={dimCheck.diffTable.columns}
                        rows={dimCheck.diffTable.rows}
                      />
                    </div>
                  )}
                </output>
              )}
            </div>
          )}

          {/* STEP 4: Fact Measures with Real SQL Formulas */}
          {step === 4 && (
            <div className="sc-mod-panel">
              <p className="sys-cw-kicker">
                {lang === "vi"
                  ? "BƯỚC 4 / 4 · FACT MEASURES & CÔNG THỨC TÍNH"
                  : "STEP 4 OF 4 · FACT MEASURES & FORMULAS"}
                <span>{lang === "vi" ? "TỰ VIẾT BIỂU THỨC SQL" : "WRITE REAL SQL FORMULAS"}</span>
              </p>
              <h2 className="sc-mod-title">
                {lang === "vi"
                  ? "Khai báo công thức tính từng Measure từ cột nguồn (không chọn chip sẵn)"
                  : "Define each Fact Measure formula directly from raw source columns"}
              </h2>

              <ul className="sc-measure-goals">
                {spec.factsStep.requiredMeasures.map((rm) => (
                  <li key={rm.id}>
                    <strong>
                      <RichInline text={rm.label[lang]} />
                    </strong>
                    <span>
                      <RichInline text={rm.hint[lang]} />
                    </span>
                  </li>
                ))}
              </ul>

              <div className="sc-quick-tokens">
                <small>{lang === "vi" ? "Chèn nhanh vào ô đang chọn:" : "Quick-insert:"}</small>
                {spec.factsStep.quickTokens.map((tok) => (
                  <button
                    key={tok}
                    type="button"
                    className="sc-token-pill"
                    onClick={() => insertToken(tok)}
                  >
                    {tok}
                  </button>
                ))}
              </div>

              <div className="sc-measure-list">
                {draft.measures.map((m) => {
                  const isFocused = m.id === activeMeasureId;
                  return (
                    <div key={m.id} className={`sc-measure-card${isFocused ? " is-focused" : ""}`}>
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
                            patchMeasure(m.id, { additivity: e.target.value as MeasureAdditivity })
                          }
                        >
                          <option value="additive">Additive (SUM)</option>
                          <option value="semi_additive">Semi-additive / Non-additive</option>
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
                <button type="button" className="btn btn-quiet btn-small" onClick={addMeasure}>
                  + {lang === "vi" ? "Thêm Measure" : "Add Measure"}
                </button>
              </div>

              {fullCheck && (
                <div className="sc-model-report">
                  <output className={`sc-check-banner ${fullCheck.passed ? "is-ok" : "is-bad"}`}>
                    <p className="sc-check-msg">
                      <RichInline text={fullCheck.summary[lang]} />
                    </p>
                  </output>

                  <div className="sc-6check-grid">
                    {fullCheck.checks.map((chk) => (
                      <div
                        key={chk.id}
                        className={`sc-6check-card${chk.ok ? " is-ok" : " is-bad"}`}
                      >
                        <strong>
                          <span aria-hidden="true">{chk.ok ? "✓" : "✕"}</span> {chk.label[lang]}
                        </strong>
                        <p>
                          <RichInline text={chk.detail[lang]} />
                        </p>
                      </div>
                    ))}
                  </div>

                  {fullCheck.brokenTable && (
                    <div className="sc-sample-item sc-diag-table">
                      <p className="sc-table-role">{fullCheck.brokenTable.role[lang]}</p>
                      <SampleRowsTable
                        title={fullCheck.brokenTable.name}
                        columns={fullCheck.brokenTable.columns}
                        rows={fullCheck.brokenTable.rows}
                      />
                    </div>
                  )}

                  {fullCheck.passed && (
                    <div className="sc-answers-grid">
                      <h3>
                        {lang === "vi"
                          ? "Kết quả chạy thực tế từ mô hình của bạn (Q1–Q3)"
                          : "Live Query Answers from Your Model (Q1–Q3)"}
                      </h3>
                      {fullCheck.answerPreviews.map((ans) => (
                        <div key={ans.table.name} className="sc-answer-card">
                          <p className="sc-answer-q">
                            <RichInline text={ans.question[lang]} />
                          </p>
                          <div className="sc-sample-item sc-diag-table">
                            <SampleRowsTable
                              title={ans.table.name}
                              columns={ans.table.columns}
                              rows={ans.table.rows}
                            />
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              )}
            </div>
          )}
        </div>

        <footer className="sc-work-foot">
          <button
            type="button"
            className="btn btn-quiet btn-small"
            disabled={step === 1}
            onClick={() => setStep((s) => (s > 1 ? ((s - 1) as ModelStep) : s))}
          >
            ← {lang === "vi" ? "Bước trước" : "Previous"}
          </button>
          <div className="sc-work-foot-end">
            {step === 2 && (
              <button type="button" className="btn btn-small" onClick={runCheckGrain}>
                Check Grain
              </button>
            )}
            {step === 3 && (
              <button type="button" className="btn btn-small" onClick={runCheckDimensions}>
                {lang === "vi" ? "Check Dim & SCD" : "Check Dim & SCD"}
              </button>
            )}
            {step < 4 ? (
              <button
                type="button"
                className="btn btn-primary btn-small"
                onClick={() => setStep((s) => (s + 1) as ModelStep)}
              >
                {lang === "vi" ? `Bước ${step + 1} →` : `Step ${step + 1} →`}
              </button>
            ) : fullCheck?.passed ? (
              <button type="button" className="btn btn-primary btn-small" onClick={onNextStage}>
                {lang === "vi" ? "Sang SQL / PySpark →" : "Next: SQL / PySpark →"}
              </button>
            ) : (
              <button type="button" className="btn btn-primary btn-small" onClick={runCheckModel}>
                {lang === "vi" ? "Check Model & Preview Answers" : "Check Model & Preview Answers"}
              </button>
            )}
          </div>
        </footer>
      </section>
    </div>
  );
}

interface BiLabel {
  vi: string;
  en: string;
}

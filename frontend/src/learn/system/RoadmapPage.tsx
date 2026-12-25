import { useMemo, useRef, useState } from "react";
import { type ContentLang, useContentLang } from "../../content/lang";
import { PageActions } from "../PageActions";
import { hrefOf } from "../router";
import { useUnifiedProgress } from "../unifiedProgress";
import { Rich, type SysNode, pick, useCatalog } from "./content";
import { ReadingFigure } from "./readingFigures";
import {
  DE_MILESTONES,
  DE_STAGES,
  type RoadmapMilestone,
  type RoadmapStage,
  milestoneDeepHref,
} from "./roadmapData";
import "./overview.css";
import "./roadmap.css";

interface ParsedTab {
  label: string;
  body: string;
  figName: string | null;
}

const ROAD_WIDTH = 620;
const ROAD_CENTER = 310;
const ROAD_AMP = 128;
const ROAD_PERIOD = 152;
const START_Y = 64;
const STAGE_HEADER_GAP = 72;
const MILESTONE_GAP = 92;
const STAGE_END_GAP = 54;

const roadX = (y: number) => ROAD_CENTER + ROAD_AMP * Math.sin((y - 60) / ROAD_PERIOD);

/** Renders inline backtick spans inside short contrast titles/bodies cleanly. */
function InlineMini({ text }: { text: string }) {
  const parts = text.split(/(`[^`]+`)/g);
  return (
    <>
      {parts.map((part, i) =>
        part.startsWith("`") && part.endsWith("`") ? (
          // biome-ignore lint/suspicious/noArrayIndexKey: static inline segments
          <code key={i} className="rm2-code">
            {part.slice(1, -1)}
          </code>
        ) : (
          part
        ),
      )}
    </>
  );
}

/** Splits a SysNode markdown reading on `## ` headings into up to 5 crisp tabs. */
function parseReadingTabs(reading: string, lang: ContentLang): ParsedTab[] {
  const trimmed = reading.trim();
  if (!trimmed) {
    return [
      {
        label: lang === "vi" ? "Tổng quan" : "Overview",
        body: "",
        figName: null,
      },
    ];
  }
  const sections: { label: string; raw: string }[] = [];
  const parts = trimmed.split(/(?=^##\s+)/m);
  for (const part of parts) {
    const clean = part.trim();
    if (!clean) continue;
    const match = /^##\s+([^\n]+)\n*([\s\S]*)$/.exec(clean);
    if (match) {
      sections.push({ label: match[1].trim(), raw: match[2].trim() });
    } else {
      sections.push({ label: lang === "vi" ? "Tổng quan" : "Overview", raw: clean });
    }
  }
  const capped = sections.slice(0, 5);
  return capped.map((sec) => {
    const hasTable = /^\|.+\|$/m.test(sec.raw);
    const figs = [...sec.raw.matchAll(/^::fig\s+([a-z0-9-]+)\s*$/gm)];
    if (!hasTable && figs.length === 1) {
      const figName = figs[0][1];
      const body = sec.raw.replace(/^::fig\s+[a-z0-9-]+\s*$/gm, "").trim();
      return { label: sec.label, body, figName };
    }
    return { label: sec.label, body: sec.raw, figName: null };
  });
}

function StageIcon({ d, size = 16 }: { d: string; size?: number }) {
  return (
    <svg viewBox="0 0 24 24" width={size} height={size} aria-hidden="true">
      <path
        d={d}
        fill="none"
        stroke="currentColor"
        strokeWidth="1.75"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}

interface PlacedStage {
  stage: RoadmapStage;
  y: number;
  x: number;
}

interface PlacedMilestone {
  milestone: RoadmapMilestone;
  globalIdx: number;
  y: number;
  x: number;
  side: "left" | "right";
}

function computeLayout() {
  const placedStages: PlacedStage[] = [];
  const placedMilestones: PlacedMilestone[] = [];
  let y = START_Y;
  let globalIdx = 0;

  for (const stage of DE_STAGES) {
    placedStages.push({ stage, y, x: roadX(y) });
    y += STAGE_HEADER_GAP;
    const list = DE_MILESTONES.filter((m) => m.stageId === stage.id);
    for (const m of list) {
      const x = roadX(y);
      placedMilestones.push({
        milestone: m,
        globalIdx,
        y,
        x,
        side: x < ROAD_CENTER ? "right" : "left",
      });
      globalIdx += 1;
      y += MILESTONE_GAP;
    }
    y += STAGE_END_GAP;
  }

  const totalHeight = y + 36;
  const step = 12;
  const points: string[] = [];
  for (let py = 0; py <= totalHeight; py += step) {
    points.push(`${py === 0 ? "M" : "L"} ${roadX(py).toFixed(1)} ${py}`);
  }
  return { placedStages, placedMilestones, totalHeight, pathD: points.join(" ") };
}

function buildProgressPath(upToY: number): string {
  if (upToY <= 0) return "";
  const step = 12;
  const points: string[] = [];
  for (let py = 0; py <= upToY; py += step) {
    points.push(`${py === 0 ? "M" : "L"} ${roadX(py).toFixed(1)} ${py}`);
  }
  points.push(`L ${roadX(upToY).toFixed(1)} ${upToY.toFixed(1)}`);
  return points.join(" ");
}

/** Interactive Winding Data Engineer Roadmap (`ldeff.io` visual rhythm × `roadmap.sh/data-engineer`). */
export function RoadmapPage() {
  const [lang] = useContentLang();
  const { catalog } = useCatalog();
  const { isDone, toggle } = useUnifiedProgress(catalog?.solved);
  const [selectedId, setSelectedId] = useState<string>(DE_MILESTONES[0].id);
  const [view, setView] = useState<"road" | "card">("road");
  const [tabIdx, setTabIdx] = useState(0);
  const stageRefs = useRef<Map<string, HTMLDivElement>>(new Map());
  const cardTopRef = useRef<HTMLDivElement>(null);

  const layout = useMemo(() => computeLayout(), []);
  const nodeMap = useMemo(() => {
    const map = new Map<string, SysNode>();
    for (const node of catalog?.nodes ?? []) map.set(node.id, node);
    return map;
  }, [catalog]);

  const selectedIdx = Math.max(
    0,
    DE_MILESTONES.findIndex((m) => m.id === selectedId),
  );
  const selected = DE_MILESTONES[selectedIdx];
  const activeStage = DE_STAGES.find((s) => s.id === selected.stageId) ?? DE_STAGES[0];
  const sysNode = nodeMap.get(selected.nodeId);

  const questionCount = useMemo(() => {
    if (!catalog) return 0;
    return catalog.items.filter(
      (item) => item.node === selected.nodeId || item.node.startsWith(`${selected.nodeId}/`),
    ).length;
  }, [catalog, selected.nodeId]);

  const stageProgress = useMemo(() => {
    const map = new Map<string, { done: number; total: number }>();
    for (const stage of DE_STAGES) {
      const items = DE_MILESTONES.filter((m) => m.stageId === stage.id);
      const done = items.filter((m) => isDone("roadmap", m.id)).length;
      map.set(stage.id, { done, total: items.length });
    }
    return map;
  }, [isDone]);

  const totalDone = useMemo(
    () => DE_MILESTONES.filter((m) => isDone("roadmap", m.id)).length,
    [isDone],
  );

  const furthestDoneY = useMemo(() => {
    let maxY = 0;
    for (const pm of layout.placedMilestones) {
      if (isDone("roadmap", pm.milestone.id)) maxY = Math.max(maxY, pm.y);
    }
    return maxY;
  }, [layout.placedMilestones, isDone]);

  const progressPathD = useMemo(() => buildProgressPath(furthestDoneY), [furthestDoneY]);

  const tabs = useMemo(() => parseReadingTabs(pick(sysNode?.reading, lang), lang), [sysNode, lang]);
  const safeTabIdx = Math.min(tabIdx, Math.max(0, tabs.length - 1));
  const currentTab = tabs[safeTabIdx];

  const selectMilestone = (id: string, openCard = true) => {
    setSelectedId(id);
    setTabIdx(0);
    if (openCard) {
      setView("card");
      window.setTimeout(
        () => cardTopRef.current?.scrollIntoView({ behavior: "smooth", block: "start" }),
        30,
      );
    }
  };

  const focusStage = (stageId: string) => {
    const items = DE_MILESTONES.filter((m) => m.stageId === stageId);
    const next = items.find((m) => !isDone("roadmap", m.id)) ?? items[0];
    if (next) {
      setSelectedId(next.id);
      setTabIdx(0);
    }
    if (view === "road") {
      stageRefs.current.get(stageId)?.scrollIntoView({ behavior: "smooth", block: "center" });
    }
  };

  const selectedDone = isDone("roadmap", selected.id);
  const prevMilestone = selectedIdx > 0 ? DE_MILESTONES[selectedIdx - 1] : null;
  const nextMilestone =
    selectedIdx < DE_MILESTONES.length - 1 ? DE_MILESTONES[selectedIdx + 1] : null;

  return (
    <main className="ui rm2-page">
      <div className="rm2-topbar">
        <nav className="sx-crumbs" aria-label="Breadcrumb">
          <span>System Design</span>
          <span aria-hidden="true">/</span>
          <span aria-current="page">Data Engineer Roadmap</span>
        </nav>
        <PageActions placement="account" />
      </div>

      {/* Horizontal 8-Stage Pill Selector (ldeff.io top pill bar) */}
      <nav className="rm2-stage-pills" aria-label="Roadmap stages">
        {DE_STAGES.map((stage) => {
          const prog = stageProgress.get(stage.id) ?? { done: 0, total: 0 };
          const active = stage.id === activeStage.id;
          const complete = prog.total > 0 && prog.done === prog.total;
          return (
            <button
              key={stage.id}
              type="button"
              className={`rm2-pill${active ? " is-active" : ""}${complete ? " is-complete" : ""}`}
              aria-pressed={active}
              onClick={() => focusStage(stage.id)}
            >
              <StageIcon d={stage.iconPath} size={14} />
              <span>
                {stage.no} · {stage.shortLabel[lang]}
              </span>
              <small>{complete ? "✓" : `${prog.done}/${prog.total}`}</small>
            </button>
          );
        })}
      </nav>

      {/* Two-Column Workbench: Sticky Mission Control + Dot-Matrix Road Canvas */}
      <div className="rm2-grid">
        <aside className="rm2-mission">
          <h1 className="rm2-title">
            {lang === "vi" ? "Lộ trình Data Engineer" : "Data Engineer Roadmap"}
          </h1>
          <p className="rm2-subtitle">
            {lang === "vi"
              ? "Từ nền tảng SQL, Modeling, Lakehouse đến Spark, Streaming & Serving — bấm vào từng trạm để đọc lý thuyết và hình minh hoạ."
              : "From SQL, Modeling, and Lakehouse to Spark, Streaming, and Serving. Click any station for notes and architecture diagrams."}
          </p>

          <button
            type="button"
            className="btn btn-primary rm2-cta"
            onClick={() => setView(view === "road" ? "card" : "road")}
          >
            {view === "road"
              ? lang === "vi"
                ? "Mở bài học đang chọn →"
                : "Open Selected Lesson →"
              : lang === "vi"
                ? "← Xem bản đồ đường đi"
                : "← Back to Winding Road"}
          </button>

          <div className="rm2-counter">
            <span className="rm2-counter-label">{lang === "vi" ? "Cột mốc" : "Milestone"}</span>
            <strong className="rm2-counter-num">{selectedIdx + 1}</strong>
            <div className="rm2-counter-meta">
              <span>
                {lang === "vi" ? `trên ${DE_MILESTONES.length}` : `of ${DE_MILESTONES.length}`}
              </span>
              <span>
                {lang === "vi"
                  ? `8 chặng · ${totalDone}/${DE_MILESTONES.length} xong`
                  : `8 stages · ${totalDone}/${DE_MILESTONES.length} done`}
              </span>
            </div>
          </div>

          <div className="rm2-outline">
            {DE_STAGES.map((stage) => {
              const prog = stageProgress.get(stage.id) ?? { done: 0, total: 0 };
              const active = stage.id === activeStage.id;
              return (
                <button
                  key={stage.id}
                  type="button"
                  className={`rm2-outline-row${active ? " is-active" : ""}`}
                  onClick={() => focusStage(stage.id)}
                >
                  <StageIcon d={stage.iconPath} size={15} />
                  <span className="rm2-outline-name">{stage.title[lang]}</span>
                  <span className="rm2-outline-count">
                    {prog.done}/{prog.total}
                  </span>
                </button>
              );
            })}
          </div>

          <div className="rm2-practice-links">
            <a href={hrefOf({ name: "practice", area: "interviews" })}>
              <span>SQL &amp; PySpark Workbench</span>
              <small>251 {lang === "vi" ? "bài" : "problems"}</small>
            </a>
            <a href={hrefOf({ name: "practice", area: "modeling" })}>
              <span>Data Modeling Canvas</span>
              <small>66 labs</small>
            </a>
            <a href={hrefOf({ name: "practice", area: "scenarios" })}>
              <span>Full-Loop Capstones</span>
              <small>3 scenarios</small>
            </a>
          </div>

          <p className="rm2-caption">
            <strong>{selected.title[lang]}</strong> · {selected.minutes}{" "}
            {lang === "vi" ? "phút đọc" : "min read"}. {activeStage.summary[lang]}
          </p>
        </aside>

        {/* Right Dot-Matrix Canvas */}
        <section className="rm2-canvas" ref={cardTopRef} aria-label="Interactive roadmap canvas">
          <div className="rm2-view-bar">
            <div className="rm2-view-switch" role="tablist" aria-label="Roadmap view mode">
              <button
                type="button"
                role="tab"
                aria-selected={view === "road"}
                onClick={() => setView("road")}
              >
                {lang === "vi" ? "Bản đồ" : "Road Map"}
              </button>
              <button
                type="button"
                role="tab"
                aria-selected={view === "card"}
                onClick={() => setView("card")}
              >
                {lang === "vi" ? "Thẻ bài học" : "Lesson Card"}
              </button>
            </div>
          </div>

          {view === "road" ? (
            <div className="rm2-road-stage" style={{ height: layout.totalHeight }}>
              <svg
                className="rm2-road-svg"
                viewBox={`0 0 ${ROAD_WIDTH} ${layout.totalHeight}`}
                width={ROAD_WIDTH}
                height={layout.totalHeight}
                aria-hidden="true"
              >
                <path d={layout.pathD} className="rm2-road-curb" />
                <path d={layout.pathD} className="rm2-road-bed" />
                <path d={layout.pathD} className="rm2-road-dash" />
                {progressPathD && <path d={progressPathD} className="rm2-road-progress" />}
              </svg>

              {/* 8 Stage Hub Medallions */}
              {layout.placedStages.map(({ stage, x, y }) => {
                const prog = stageProgress.get(stage.id) ?? { done: 0, total: 0 };
                const active = stage.id === activeStage.id;
                return (
                  <div
                    key={stage.id}
                    ref={(el) => {
                      if (el) stageRefs.current.set(stage.id, el);
                    }}
                    className={`rm2-stage-hub${active ? " is-active" : ""}`}
                    style={{ left: x, top: y }}
                  >
                    <button
                      type="button"
                      className="rm2-medallion"
                      aria-label={`${stage.no} ${stage.title[lang]}`}
                      onClick={() => focusStage(stage.id)}
                    >
                      <StageIcon d={stage.iconPath} size={18} />
                    </button>
                    <span className="rm2-stage-banner">
                      {stage.no} · {stage.title[lang]}{" "}
                      <em>
                        {prog.done}/{prog.total}
                      </em>
                    </span>
                  </div>
                );
              })}

              {/* 39 Clickable Milestone Stations + Alternating Callouts */}
              {layout.placedMilestones.map(({ milestone: m, globalIdx, x, y, side }) => {
                const done = isDone("roadmap", m.id);
                const isSelected = m.id === selected.id;
                return (
                  <div
                    key={m.id}
                    className={`rm2-station rm2-side-${side}${isSelected ? " is-selected" : ""}${done ? " is-done" : ""}`}
                    style={{ left: x, top: y }}
                  >
                    <button
                      type="button"
                      className="rm2-dot"
                      aria-label={`${globalIdx + 1}. ${m.title[lang]}`}
                      onClick={() => selectMilestone(m.id, true)}
                    >
                      {done ? "✓" : null}
                    </button>
                    <button
                      type="button"
                      className="rm2-callout"
                      onClick={() => selectMilestone(m.id, true)}
                    >
                      <span className="rm2-callout-head">
                        <span className="rm2-callout-no">
                          {String(globalIdx + 1).padStart(2, "0")}
                        </span>
                        <strong>{m.title[lang]}</strong>
                      </span>
                      <span className="rm2-callout-skills">
                        {m.skills.map((sk) => (
                          <span key={sk}>{sk}</span>
                        ))}
                      </span>
                      <span className="rm2-callout-foot">
                        {m.minutes} {lang === "vi" ? "phút" : "min"} ·{" "}
                        {done
                          ? lang === "vi"
                            ? "Đã hoàn thành"
                            : "Completed"
                          : lang === "vi"
                            ? "Đọc →"
                            : "Read →"}
                      </span>
                    </button>
                  </div>
                );
              })}
            </div>
          ) : (
            <div className="rm2-card-mode">
              {/* Road peeking above the Lesson Card */}
              <svg
                className="rm2-peek-svg"
                viewBox="0 0 620 84"
                width="620"
                height="84"
                aria-hidden="true"
              >
                <path d="M 215 -6 C 245 34, 305 42, 310 88" className="rm2-road-curb" />
                <path d="M 215 -6 C 245 34, 305 42, 310 88" className="rm2-road-bed" />
                <path d="M 215 -6 C 245 34, 305 42, 310 88" className="rm2-road-dash" />
                <circle cx="268" cy="36" r="7" className="rm2-peek-dot" />
              </svg>

              {/* Inline Multi-Tab Lesson & Diagram Card */}
              <article className="rm2-lesson-card">
                <header className="rm2-card-tabs">
                  <span className="rm2-part-label">
                    {lang === "vi"
                      ? `Phần ${safeTabIdx + 1}/${tabs.length}`
                      : `Part ${safeTabIdx + 1} of ${tabs.length}`}
                  </span>
                  <div className="rm2-tab-list" role="tablist" aria-label="Lesson sections">
                    {tabs.map((t, i) => (
                      <button
                        key={t.label}
                        type="button"
                        role="tab"
                        aria-selected={i === safeTabIdx}
                        onClick={() => setTabIdx(i)}
                      >
                        {t.label}
                      </button>
                    ))}
                  </div>
                  <button type="button" className="rm2-card-close" onClick={() => setView("road")}>
                    × {lang === "vi" ? "Bản đồ" : "Map"}
                  </button>
                </header>

                <div className="rm2-card-body">
                  <p className="rm2-card-kicker">
                    {activeStage.no} · {activeStage.title[lang]} · Milestone {selectedIdx + 1} ·{" "}
                    {selected.minutes} min
                  </p>
                  <h2>{selected.title[lang]}</h2>

                  {/* Signature 2-column ① / ② Core Mental Model Box */}
                  <div className="rm2-contrast-box">
                    {selected.contrast.map((item, idx) => (
                      <div key={item.title.en} className="rm2-contrast-col">
                        <div className="rm2-contrast-head">
                          <span className="rm2-step-badge">{idx + 1}</span>
                          <strong>{item.title[lang]}</strong>
                        </div>
                        <p>
                          <InlineMini text={item.body[lang]} />
                        </p>
                      </div>
                    ))}
                  </div>

                  {/* Prose + Optional Inline Architectural Diagram (2-column like Screenshot 1) */}
                  {!catalog ? (
                    <p className="meta">
                      {lang === "vi" ? "Đang tải nội dung bài học…" : "Loading lesson content…"}
                    </p>
                  ) : currentTab?.figName ? (
                    <div className="rm2-split-body">
                      <Rich text={currentTab.body} className="rm2-rich" />
                      <div className="rm2-fig-pane">
                        <ReadingFigure name={currentTab.figName} n={1} />
                      </div>
                    </div>
                  ) : (
                    <Rich text={currentTab?.body ?? ""} className="rm2-rich" />
                  )}
                </div>

                <footer className="rm2-card-foot">
                  <button
                    type="button"
                    className={`btn btn-small${selectedDone ? " rm2-btn-done" : " btn-primary"}`}
                    onClick={() => toggle("roadmap", selected.id)}
                  >
                    {selectedDone
                      ? lang === "vi"
                        ? "✓ Đã hoàn thành"
                        : "✓ Completed"
                      : lang === "vi"
                        ? "Đánh dấu hoàn thành"
                        : "Mark Complete"}
                  </button>
                  <a
                    className="btn btn-small"
                    href={milestoneDeepHref(selected.nodeId, questionCount > 0)}
                  >
                    {questionCount > 0
                      ? lang === "vi"
                        ? `Luyện câu hỏi (${questionCount}) →`
                        : `Full Lesson & Quiz (${questionCount}) →`
                      : lang === "vi"
                        ? "Đọc bài đầy đủ →"
                        : "Full Lesson →"}
                  </a>
                  {selected.lab && (
                    <a className="btn btn-quiet btn-small" href={selected.lab.href}>
                      {selected.lab.label[lang]} →
                    </a>
                  )}
                  <div className="rm2-pager">
                    <button
                      type="button"
                      className="btn btn-quiet btn-small"
                      disabled={!prevMilestone}
                      onClick={() => prevMilestone && selectMilestone(prevMilestone.id, true)}
                    >
                      ← {lang === "vi" ? "Trước" : "Prev"}
                    </button>
                    <button
                      type="button"
                      className="btn btn-quiet btn-small"
                      disabled={!nextMilestone}
                      onClick={() => nextMilestone && selectMilestone(nextMilestone.id, true)}
                    >
                      {lang === "vi" ? "Tiếp" : "Next"} →
                    </button>
                  </div>
                </footer>
              </article>

              {/* Road exiting cleanly below the Lesson Card */}
              <svg
                className="rm2-peek-svg"
                viewBox="0 0 620 76"
                width="620"
                height="76"
                aria-hidden="true"
              >
                <path d="M 310 -4 L 310 80" className="rm2-road-curb" />
                <path d="M 310 -4 L 310 80" className="rm2-road-bed" />
                <path d="M 310 -4 L 310 80" className="rm2-road-dash" />
              </svg>
            </div>
          )}
        </section>
      </div>
    </main>
  );
}

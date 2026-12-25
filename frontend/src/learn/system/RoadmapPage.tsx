import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { useContentLang } from "../../content/lang";
import { PageActions } from "../PageActions";
import { useUnifiedProgress } from "../unifiedProgress";
import { DE_MILESTONES, DE_STAGES, type RoadmapStage, type RoadmapTopic } from "./roadmapData";
import "./roadmap.css";

interface Point {
  x: number;
  y: number;
}

interface CubicSeg {
  p0: Point;
  p1: Point;
  p2: Point;
  p3: Point;
}

interface PlacedDot {
  topic: RoadmapTopic;
  stageIdx: number;
  globalIdx: number;
  x: number;
  y: number;
}

interface PlacedStop {
  stage: RoadmapStage;
  stageIdx: number;
  x: number;
  y: number;
  cumulativeTopics: number;
}

const PLANE_W = 900;
const PLANE_H = 6200;
const STOP_STEP = 560;
const ANCHOR_Y = 5560;
const STOP_X = [345, 555, 332, 568, 338, 562, 342, 558, 358, 450];
const HANDLE_DY = 260;

const DWELL_HALF = 0.34;
const EXIT_HALF = 0.86;
const LERP_FACTOR = 0.16;
const EPSILON = 0.0006;

function clamp(v: number, lo: number, hi: number): number {
  return Math.max(lo, Math.min(hi, v));
}

function evalCubic(seg: CubicSeg, u: number): Point {
  const mu = 1 - u;
  const mu2 = mu * mu;
  const mu3 = mu2 * mu;
  const u2 = u * u;
  const u3 = u2 * u;
  return {
    x: mu3 * seg.p0.x + 3 * mu2 * u * seg.p1.x + 3 * mu * u2 * seg.p2.x + u3 * seg.p3.x,
    y: mu3 * seg.p0.y + 3 * mu2 * u * seg.p1.y + 3 * mu * u2 * seg.p2.y + u3 * seg.p3.y,
  };
}

function computeRoadGeometry() {
  const topicsByStage = new Map<string, RoadmapTopic[]>();
  for (const stage of DE_STAGES) {
    topicsByStage.set(
      stage.id,
      DE_MILESTONES.filter((t) => t.stageId === stage.id),
    );
  }

  let runningTopics = 0;
  const stops: PlacedStop[] = DE_STAGES.map((stage, i) => {
    runningTopics += (topicsByStage.get(stage.id) ?? []).length;
    return {
      stage,
      stageIdx: i,
      x: STOP_X[i] ?? 450,
      y: ANCHOR_Y - i * STOP_STEP,
      cumulativeTopics: runningTopics,
    };
  });

  const entrySeg: CubicSeg = {
    p0: { x: 450, y: 5840 },
    p1: { x: 450, y: 5700 },
    p2: { x: stops[0].x, y: 5700 },
    p3: { x: stops[0].x, y: stops[0].y },
  };

  const segments: CubicSeg[] = [];
  for (let i = 0; i < stops.length - 1; i += 1) {
    const a = stops[i];
    const b = stops[i + 1];
    segments.push({
      p0: { x: a.x, y: a.y },
      p1: { x: a.x, y: a.y - HANDLE_DY },
      p2: { x: b.x, y: b.y + HANDLE_DY },
      p3: { x: b.x, y: b.y },
    });
  }

  const last = stops[stops.length - 1];
  const tailSeg: CubicSeg = {
    p0: { x: last.x, y: last.y },
    p1: { x: 450, y: 320 },
    p2: { x: 450, y: 220 },
    p3: { x: 450, y: 60 },
  };

  const pathParts: string[] = [
    "M 450 6180 L 450 5840",
    `C ${entrySeg.p1.x} ${entrySeg.p1.y}, ${entrySeg.p2.x} ${entrySeg.p2.y}, ${entrySeg.p3.x} ${entrySeg.p3.y}`,
  ];
  for (const seg of segments) {
    pathParts.push(`C ${seg.p1.x} ${seg.p1.y}, ${seg.p2.x} ${seg.p2.y}, ${seg.p3.x} ${seg.p3.y}`);
  }
  pathParts.push(
    `C ${tailSeg.p1.x} ${tailSeg.p1.y}, ${tailSeg.p2.x} ${tailSeg.p2.y}, ${tailSeg.p3.x} ${tailSeg.p3.y}`,
  );

  // Place all 45 roadmap.sh topics as dots along their corresponding curve segments.
  const dots: PlacedDot[] = [];
  let globalIdx = 0;
  for (let i = 0; i < DE_STAGES.length; i += 1) {
    const list = topicsByStage.get(DE_STAGES[i].id) ?? [];
    if (i === 0) {
      const us = [0.22, 0.46, 0.7, 0.92];
      for (let k = 0; k < list.length; k += 1) {
        const pt = evalCubic(entrySeg, us[k] ?? (k + 1) / (list.length + 1));
        dots.push({ topic: list[k], stageIdx: i, globalIdx, x: pt.x, y: pt.y });
        globalIdx += 1;
      }
    } else {
      const seg = segments[i - 1];
      for (let k = 0; k < list.length; k += 1) {
        const u = (k + 1) / (list.length + 1);
        const pt = evalCubic(seg, u);
        dots.push({ topic: list[k], stageIdx: i, globalIdx, x: pt.x, y: pt.y });
        globalIdx += 1;
      }
    }
  }

  return {
    stops,
    segments,
    entrySeg,
    dots,
    pathD: pathParts.join(" "),
    topicsByStage,
  };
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

/** 3D Scroll-Camera Data Engineer Roadmap (`ldeff.io` scroll mechanics × `roadmap.sh/data-engineer`). */
export function RoadmapPage() {
  const [lang] = useContentLang();
  const { isDone, toggle } = useUnifiedProgress();

  const geometry = useMemo(() => computeRoadGeometry(), []);
  const totalStops = geometry.stops.length;

  const sceneRef = useRef<HTMLElement>(null);
  const planeRef = useRef<HTMLDivElement>(null);
  const peekRefs = useRef<(HTMLElement | null)[]>([]);
  const curSRef = useRef(0);
  const targetSRef = useRef(0);
  const rafRef = useRef<number | null>(null);
  const lastStopRef = useRef(0);
  const lastTopicCountRef = useRef(geometry.stops[0].cumulativeTopics);

  const [activeStopIdx, setActiveStopIdx] = useState(0);
  const [activeTopicCount, setActiveTopicCount] = useState(geometry.stops[0].cumulativeTopics);

  const stageProgress = useMemo(() => {
    const map = new Map<string, { done: number; total: number }>();
    for (const stage of DE_STAGES) {
      const items = geometry.topicsByStage.get(stage.id) ?? [];
      const done = items.filter((t) => isDone("roadmap", t.id)).length;
      map.set(stage.id, { done, total: items.length });
    }
    return map;
  }, [geometry.topicsByStage, isDone]);

  const totalDone = useMemo(
    () => DE_MILESTONES.filter((t) => isDone("roadmap", t.id)).length,
    [isDone],
  );

  const camPos = useCallback(
    (s: number): Point => {
      const clamped = clamp(s, 0, totalStops - 1);
      const idx = Math.min(Math.floor(clamped), totalStops - 2);
      const u = clamped - idx;
      return evalCubic(geometry.segments[idx], u);
    },
    [geometry.segments, totalStops],
  );

  const applyFrame = useCallback(
    (s: number) => {
      // 1. Move tilted 3D road plane to keep the active bend centered in the middle bay.
      const plane = planeRef.current;
      if (plane) {
        const cam = camPos(s);
        const tx = (450 - cam.x) * 0.68;
        const ty = ANCHOR_Y - cam.y;
        plane.style.transform = `rotateX(52deg) translate3d(${tx.toFixed(1)}px, ${ty.toFixed(1)}px, 0px)`;
      }

      // 2. Drive the 10 pre-mounted 3D hinged Peek Cards with dwell plateau.
      for (let i = 0; i < totalStops; i += 1) {
        const card = peekRefs.current[i];
        if (!card) continue;
        const diff = i - s;
        const dist = Math.abs(diff);

        if (dist >= EXIT_HALF) {
          const dir = diff > 0 ? 1 : -1;
          card.style.opacity = "0";
          card.style.visibility = "hidden";
          card.style.pointerEvents = "none";
          card.style.transform = `translate3d(0, ${dir * 52}px, 0) rotateX(${-dir * 30}deg) scale(0.83)`;
        } else if (dist <= DWELL_HALF) {
          card.style.opacity = "1";
          card.style.visibility = "visible";
          card.style.pointerEvents = "auto";
          card.style.transform = "translate3d(0, 0, 0) rotateX(0deg) scale(1)";
        } else {
          const raw = (dist - DWELL_HALF) / (EXIT_HALF - DWELL_HALF);
          const t = raw * raw * (3 - 2 * raw);
          const dir = diff > 0 ? 1 : -1;
          card.style.opacity = (1 - t).toFixed(3);
          card.style.visibility = "visible";
          card.style.pointerEvents = t < 0.5 ? "auto" : "none";
          card.style.transform = `translate3d(0, ${(dir * 52 * t).toFixed(1)}px, 0) rotateX(${(-dir * 30 * t).toFixed(2)}deg) scale(${(1 - 0.17 * t).toFixed(3)})`;
        }
      }

      // 3. Only notify React when integer milestone or topic count changes.
      const nextStop = clamp(Math.round(s), 0, totalStops - 1);
      if (nextStop !== lastStopRef.current) {
        lastStopRef.current = nextStop;
        setActiveStopIdx(nextStop);
      }

      const baseIdx = Math.min(Math.floor(clamp(s, 0, totalStops - 1)), totalStops - 2);
      const frac = clamp(s - baseIdx, 0, 1);
      const startCount = geometry.stops[baseIdx].cumulativeTopics;
      const endCount = geometry.stops[baseIdx + 1].cumulativeTopics;
      const interpolated = clamp(
        Math.round(startCount + (endCount - startCount) * frac),
        1,
        DE_MILESTONES.length,
      );
      if (interpolated !== lastTopicCountRef.current) {
        lastTopicCountRef.current = interpolated;
        setActiveTopicCount(interpolated);
      }
    },
    [camPos, geometry.stops, totalStops],
  );

  const scrollToStop = useCallback(
    (idx: number) => {
      const scene = sceneRef.current;
      if (!scene) return;
      const targetIdx = clamp(idx, 0, totalStops - 1);
      const sceneTop = window.scrollY + scene.getBoundingClientRect().top;
      const scrollable = Math.max(0, scene.offsetHeight - window.innerHeight);
      const top = sceneTop + (targetIdx / (totalStops - 1)) * scrollable;
      const reduce = window.matchMedia?.("(prefers-reduced-motion: reduce)").matches ?? false;
      window.scrollTo({ top, behavior: reduce ? "auto" : "smooth" });
    },
    [totalStops],
  );

  useEffect(() => {
    const reduceMotion = window.matchMedia?.("(prefers-reduced-motion: reduce)").matches ?? false;

    const readTarget = () => {
      const scene = sceneRef.current;
      if (!scene) return 0;
      const rect = scene.getBoundingClientRect();
      const scrollable = Math.max(1, rect.height - window.innerHeight);
      const scrolled = clamp(-rect.top, 0, scrollable);
      return (scrolled / scrollable) * (totalStops - 1);
    };

    const tick = () => {
      const target = targetSRef.current;
      const current = curSRef.current;
      const delta = target - current;

      if (reduceMotion || Math.abs(delta) < EPSILON) {
        curSRef.current = target;
        applyFrame(target);
        rafRef.current = null;
        return;
      }

      const next = current + delta * LERP_FACTOR;
      curSRef.current = next;
      applyFrame(next);
      rafRef.current = window.requestAnimationFrame(tick);
    };

    const schedule = () => {
      targetSRef.current = readTarget();
      if (reduceMotion) {
        curSRef.current = targetSRef.current;
        applyFrame(targetSRef.current);
        return;
      }
      if (rafRef.current === null) {
        rafRef.current = window.requestAnimationFrame(tick);
      }
    };

    // Initial paint aligned with current scroll offset.
    const initial = readTarget();
    curSRef.current = initial;
    targetSRef.current = initial;
    applyFrame(initial);

    window.addEventListener("scroll", schedule, { passive: true });
    window.addEventListener("resize", schedule, { passive: true });
    return () => {
      window.removeEventListener("scroll", schedule);
      window.removeEventListener("resize", schedule);
      if (rafRef.current !== null) {
        window.cancelAnimationFrame(rafRef.current);
        rafRef.current = null;
      }
    };
  }, [applyFrame, totalStops]);

  // Keyboard stepping between milestones (ArrowDown / ArrowUp).
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.metaKey || e.ctrlKey || e.altKey) return;
      const target = e.target as HTMLElement | null;
      if (target?.closest("input, textarea, select, dialog, [contenteditable]")) return;
      if (e.key === "ArrowDown") {
        e.preventDefault();
        scrollToStop(lastStopRef.current + 1);
      } else if (e.key === "ArrowUp") {
        e.preventDefault();
        scrollToStop(lastStopRef.current - 1);
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [scrollToStop]);

  const toggleStage = (stageId: string) => {
    const items = geometry.topicsByStage.get(stageId) ?? [];
    if (items.length === 0) return;
    const allDone = items.every((t) => isDone("roadmap", t.id));
    for (const item of items) {
      if (isDone("roadmap", item.id) === allDone) {
        toggle("roadmap", item.id);
      }
    }
  };

  // Highlighted progress ribbon along the SVG highway up to the active stop.
  const progressPathD = useMemo(() => {
    const parts: string[] = [
      "M 450 6180 L 450 5840",
      `C ${geometry.entrySeg.p1.x} ${geometry.entrySeg.p1.y}, ${geometry.entrySeg.p2.x} ${geometry.entrySeg.p2.y}, ${geometry.entrySeg.p3.x} ${geometry.entrySeg.p3.y}`,
    ];
    for (let i = 0; i < activeStopIdx; i += 1) {
      const seg = geometry.segments[i];
      parts.push(`C ${seg.p1.x} ${seg.p1.y}, ${seg.p2.x} ${seg.p2.y}, ${seg.p3.x} ${seg.p3.y}`);
    }
    return parts.join(" ");
  }, [activeStopIdx, geometry.entrySeg, geometry.segments]);

  return (
    <main className="ui rm3-page">
      <section className="rm3-scene" ref={sceneRef} aria-label="Data Engineer 3D Roadmap">
        <div className="rm3-pin">
          {/* Top Chrome: Breadcrumbs + 10-Stage Quick-Jump Pills */}
          <header className="rm3-chrome">
            <div className="rm3-topbar">
              <nav className="sx-crumbs" aria-label="Breadcrumb">
                <span>System Design</span>
                <span aria-hidden="true">/</span>
                <span aria-current="page">Data Engineer Roadmap</span>
              </nav>
              <div className="rm3-topbar-right">
                <span className="rm3-status-chip">
                  <i />
                  {lang === "vi" ? "Khung roadmap.sh · Đang chờ bài học" : "roadmap.sh blueprint"}
                </span>
                <PageActions placement="account" />
              </div>
            </div>

            <nav className="rm3-pills" aria-label="Roadmap stages">
              {DE_STAGES.map((stage, idx) => {
                const prog = stageProgress.get(stage.id) ?? { done: 0, total: 0 };
                const active = idx === activeStopIdx;
                const complete = prog.total > 0 && prog.done === prog.total;
                return (
                  <button
                    key={stage.id}
                    type="button"
                    className={`rm3-pill${active ? " is-active" : ""}${complete ? " is-complete" : ""}`}
                    aria-pressed={active}
                    onClick={() => scrollToStop(idx)}
                  >
                    <StageIcon d={stage.iconPath} size={13} />
                    <span>
                      {stage.no} · {stage.shortLabel[lang]}
                    </span>
                    <small>{complete ? "✓" : `${prog.done}/${prog.total}`}</small>
                  </button>
                );
              })}
            </nav>
          </header>

          {/* Main Pinned 3-Zone Stage */}
          <div className="rm3-stage">
            {/* 1. Center 3D Tilted Winding Road World */}
            <div className="rm3-world">
              <div className="rm3-plane" ref={planeRef}>
                <svg
                  className="rm3-road-svg"
                  viewBox={`0 0 ${PLANE_W} ${PLANE_H}`}
                  width={PLANE_W}
                  height={PLANE_H}
                  aria-hidden="true"
                >
                  <path d={geometry.pathD} className="rm3-road-edge" />
                  <path d={geometry.pathD} className="rm3-road-curb" />
                  <path d={geometry.pathD} className="rm3-road-bed" />
                  <path d={geometry.pathD} className="rm3-road-dash" />
                  <path d={progressPathD} className="rm3-road-progress" />

                  {geometry.dots.map((dot) => {
                    const done = isDone("roadmap", dot.topic.id);
                    const reached = dot.stageIdx <= activeStopIdx;
                    return (
                      <circle
                        key={dot.topic.id}
                        cx={dot.x}
                        cy={dot.y}
                        r={dot.stageIdx === activeStopIdx ? 12 : 10}
                        className={`rm3-dot-halo${done ? " is-done" : reached ? " is-reached" : ""}`}
                      />
                    );
                  })}
                </svg>

                {/* 10 Upright 3D Signposts */}
                {geometry.stops.map((stop) => {
                  const prog = stageProgress.get(stop.stage.id) ?? { done: 0, total: 0 };
                  const complete = prog.total > 0 && prog.done === prog.total;
                  const active = stop.stageIdx === activeStopIdx;
                  const reached = stop.stageIdx <= activeStopIdx;
                  return (
                    <div
                      key={stop.stage.id}
                      className={`rm3-post${active ? " is-active" : ""}${reached ? " is-reached" : ""}${complete ? " is-done" : ""}`}
                      style={{ left: stop.x, top: stop.y }}
                    >
                      <div className="rm3-post-pad" aria-hidden="true" />
                      <button
                        type="button"
                        className="rm3-post-up"
                        aria-label={`${stop.stage.no} ${stop.stage.title[lang]}`}
                        onClick={() => scrollToStop(stop.stageIdx)}
                      >
                        <span className="rm3-post-crest">
                          <StageIcon d={stop.stage.iconPath} size={24} />
                        </span>
                        <span className="rm3-post-stem" aria-hidden="true" />
                        <span className="rm3-post-lbl">
                          <em>{stop.stage.no}</em>
                          <span>{stop.stage.shortLabel[lang]}</span>
                        </span>
                      </button>
                    </div>
                  );
                })}
              </div>
            </div>

            {/* 2. Left Sticky Mission Control HUD */}
            <aside className="rm3-hud">
              <h1 className="rm3-title">
                {lang === "vi" ? "Lộ trình Data Engineer" : "Data Engineer Roadmap"}
              </h1>
              <p className="rm3-subtitle">
                {lang === "vi"
                  ? "Cuộn lên xuống để chạy dọc 10 chặng theo roadmap.sh/data-engineer."
                  : "Scroll to glide across 10 milestones mapped to roadmap.sh/data-engineer."}
              </p>

              <div className="rm3-counter">
                <span className="rm3-counter-label">{lang === "vi" ? "Chủ đề" : "Topic"}</span>
                <strong className="rm3-counter-num">{activeTopicCount}</strong>
                <div className="rm3-counter-meta">
                  <span>
                    {lang === "vi" ? `trên ${DE_MILESTONES.length}` : `of ${DE_MILESTONES.length}`}
                  </span>
                  <span>
                    {totalDone}/{DE_MILESTONES.length} {lang === "vi" ? "đã xong" : "checked"}
                  </span>
                </div>
              </div>

              <div className="rm3-outline">
                {DE_STAGES.map((stage, idx) => {
                  const prog = stageProgress.get(stage.id) ?? { done: 0, total: 0 };
                  const active = idx === activeStopIdx;
                  const complete = prog.total > 0 && prog.done === prog.total;
                  return (
                    <button
                      key={stage.id}
                      type="button"
                      className={`rm3-stop-btn${complete ? " is-done" : ""}`}
                      aria-current={active ? "step" : undefined}
                      onClick={() => scrollToStop(idx)}
                    >
                      <StageIcon d={stage.iconPath} size={14} />
                      <span className="rm3-stop-name">{stage.shortLabel[lang]}</span>
                      <span className="rm3-stop-count">
                        {complete ? "✓" : `${prog.done}/${prog.total}`}
                      </span>
                    </button>
                  );
                })}
              </div>

              {/* Rolling 58px Summary Caption Window */}
              <div className="rm3-roll" aria-live="polite">
                <div
                  className="rm3-caps"
                  style={{ transform: `translate3d(0, -${activeStopIdx * 58}px, 0)` }}
                >
                  {DE_STAGES.map((stage) => (
                    <p key={stage.id}>{stage.hudCaption[lang]}</p>
                  ))}
                </div>
              </div>
            </aside>

            {/* Bottom Scroll Cue at Stop 0 */}
            <div className={`rm3-guide${activeStopIdx > 0 ? " is-hidden" : ""}`} aria-hidden="true">
              {lang === "vi" ? "Cuộn xuống để khám phá ↓" : "Scroll to Explore ↓"}
            </div>

            {/* 3. Right Pre-Mounted 3D Hinged Milestone Peek Cards */}
            <div className="rm3-peeks" aria-label="Milestone preview cards">
              {DE_STAGES.map((stage, idx) => {
                const items = geometry.topicsByStage.get(stage.id) ?? [];
                const prog = stageProgress.get(stage.id) ?? { done: 0, total: 0 };
                const complete = prog.total > 0 && prog.done === prog.total;
                const prevIdx = idx > 0 ? idx - 1 : null;
                const nextIdx = idx < totalStops - 1 ? idx + 1 : null;

                return (
                  <article
                    key={stage.id}
                    ref={(el) => {
                      peekRefs.current[idx] = el;
                    }}
                    className="rm3-peek"
                  >
                    <header className="rm3-peek-head">
                      <div className="rm3-peek-kicker-row">
                        <span className="rm3-peek-kicker">
                          Stage {stage.no}/{totalStops} · {items.length}{" "}
                          {lang === "vi" ? "chủ đề" : "topics"} · {stage.duration[lang]}
                        </span>
                        <span className="rm3-soon-tag">
                          {lang === "vi" ? "Nội dung: sắp cập nhật" : "Lessons: soon"}
                        </span>
                      </div>
                      <h2>{stage.title[lang]}</h2>
                    </header>

                    <div className="rm3-peek-body">
                      <div className="rm3-takeaway">
                        <span className="rm3-step-num" aria-hidden="true">
                          1
                        </span>
                        <strong>{stage.takeawayTitle[lang]}</strong>
                      </div>
                      <p className="rm3-summary">{stage.summary[lang]}</p>

                      {/* 4-Step Architecture Flow Schematic */}
                      <div className="rm3-flow-box" aria-hidden="true">
                        <div className="rm3-flow">
                          {stage.flow.map((step, sIdx) => (
                            <div key={step.label} style={{ display: "contents" }}>
                              {sIdx > 0 && <span className="rm3-flow-arrow">→</span>}
                              <div className={`rm3-flow-node${step.accent ? " is-accent" : ""}`}>
                                <strong>{step.label}</strong>
                                <span>{step.sub}</span>
                              </div>
                            </div>
                          ))}
                        </div>
                      </div>

                      {/* Checkable roadmap.sh Topics */}
                      <div className="rm3-topics-wrap">
                        <div className="rm3-topics-label">
                          <span>roadmap.sh checklist</span>
                          <span>
                            {prog.done}/{prog.total}
                          </span>
                        </div>
                        <ul className="rm3-topics">
                          {items.map((topic) => {
                            const done = isDone("roadmap", topic.id);
                            return (
                              <li key={topic.id}>
                                <button
                                  type="button"
                                  className={`rm3-topic-btn${done ? " is-done" : ""}`}
                                  aria-pressed={done}
                                  onClick={() => toggle("roadmap", topic.id)}
                                >
                                  <span className="rm3-check" aria-hidden="true">
                                    {done ? "✓" : null}
                                  </span>
                                  <span className="rm3-topic-main">
                                    <span className="rm3-topic-title">{topic.title[lang]}</span>
                                    <span className="rm3-tools">
                                      {topic.tools.map((tool) => (
                                        <span key={tool}>{tool}</span>
                                      ))}
                                    </span>
                                  </span>
                                </button>
                              </li>
                            );
                          })}
                        </ul>
                      </div>

                      {stage.lab && (
                        <a className="rm3-lab-link" href={stage.lab.href}>
                          <span>{stage.lab.label[lang]}</span>
                          <span aria-hidden="true">→</span>
                        </a>
                      )}
                    </div>

                    <footer className="rm3-peek-foot">
                      <button
                        type="button"
                        className={`btn btn-small${complete ? " rm3-btn-done" : " btn-primary"}`}
                        onClick={() => toggleStage(stage.id)}
                      >
                        {complete
                          ? lang === "vi"
                            ? "✓ Hoàn thành chặng"
                            : "✓ Stage complete"
                          : lang === "vi"
                            ? "Đánh dấu cả chặng"
                            : "Complete stage"}
                      </button>

                      <div className="rm3-pager">
                        <button
                          type="button"
                          className="btn btn-quiet btn-small"
                          disabled={prevIdx === null}
                          onClick={() => prevIdx !== null && scrollToStop(prevIdx)}
                        >
                          ← {lang === "vi" ? "Trước" : "Prev"}
                        </button>
                        <button
                          type="button"
                          className="btn btn-quiet btn-small"
                          disabled={nextIdx === null}
                          onClick={() => nextIdx !== null && scrollToStop(nextIdx)}
                        >
                          {lang === "vi" ? "Tiếp" : "Next"} →
                        </button>
                      </div>
                    </footer>
                  </article>
                );
              })}
            </div>
          </div>
        </div>
      </section>
    </main>
  );
}

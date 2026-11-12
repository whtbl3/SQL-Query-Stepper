import {
  type CSSProperties,
  type PointerEvent,
  type ReactNode,
  useEffect,
  useRef,
  useState,
} from "react";
import type { Step } from "./api";
import { ClauseIcon } from "./icons";
import { t } from "./lang";
import { SPEEDS, type Speed, announcement, stepAt } from "./playback";
import { type Entry, barSegments } from "./timeline";

interface Props {
  steps: Step[];
  /** The play order (spec 015) and the position in it. */
  entries: Entry[];
  position: number;
  playing: boolean;
  speed: Speed;
  onGo: (position: number) => void;
  onPlayPause: () => void;
  onSpeed: (speed: Speed) => void;
  /** Inside a correlated subquery: leave its remaining rows. */
  onSkipRows?: () => void;
  /** A control after the speed switch (beside a lesson: the motion switch). */
  trailing?: ReactNode;
  learning?: boolean;
}

const ICONS = {
  first: "M5 4v12M16 4 8 10l8 6z",
  back: "M15 4 7 10l8 6z",
  play: "M6 4v12l10-6z",
  pause: "M6 4h3v12H6zM11 4h3v12h-3z",
  forward: "M5 4l8 6-8 6z",
  last: "M15 4v12M4 4l8 6-8 6z",
};

function Icon({ name }: { name: keyof typeof ICONS }) {
  return (
    <svg viewBox="0 0 20 20" width="16" height="16" aria-hidden="true">
      <path d={ICONS[name]} fill="currentColor" stroke="currentColor" strokeLinejoin="round" />
    </svg>
  );
}

const speedNames = (): Record<Speed, string> => ({
  slow: t("Chậm", "Slow"),
  normal: t("Vừa", "Normal"),
  fast: t("Nhanh", "Fast"),
});

/** Plays the steps like a recording (spec 014): play / pause, one step back or forward,
 *  first / last, a speed switch, and a progress bar with one segment per step that can
 *  be clicked or dragged. A correlated subquery plays once per outer row (spec 015). */
export function PlayerBar({
  steps,
  entries,
  position,
  playing,
  speed,
  onGo,
  onPlayPause,
  onSpeed,
  onSkipRows,
  trailing,
  learning = false,
}: Props) {
  const bar = useRef<HTMLDivElement>(null);
  // With dozens of steps a segment is a thin target: over the bar the wheel moves one step
  // at a time (a native listener, so the pane does not scroll as well).
  const wheel = useRef({ position, last: entries.length - 1, onGo });
  wheel.current = { position, last: entries.length - 1, onGo };
  useEffect(() => {
    const el = bar.current;
    if (!el) return;
    const onWheel = (e: WheelEvent) => {
      const delta = Math.abs(e.deltaY) >= Math.abs(e.deltaX) ? e.deltaY : e.deltaX;
      if (delta === 0) return;
      e.preventDefault();
      const { position: at, last: end, onGo: go } = wheel.current;
      go(Math.min(Math.max(at + (delta > 0 ? 1 : -1), 0), end));
    };
    el.addEventListener("wheel", onWheel, { passive: false });
    return () => el.removeEventListener("wheel", onWheel);
  }, []);
  const [pointed, setPointed] = useState<number | null>(null);
  const count = entries.length;
  const parts = barSegments(entries, steps);
  const last = count - 1;
  const here = parts.findIndex((p) => position >= p.from && position < p.to);
  const entry = entries[position];
  const rows = entry?.subquery !== undefined ? rowCount(steps, entry) : 0;
  // A recursive CTE's block: its rounds (the iterations step's last round).
  const rounds =
    entry?.cte !== undefined
      ? (steps.find((s) => s.kind === "iterations" && s.detail?.cte === entry.cte)?.detail?.rounds
          ?.length ?? 1) - 1
      : 0;

  // The segment under the pointer; a click goes to its first entry.
  const at = (e: PointerEvent<HTMLDivElement>) => {
    const box = bar.current?.getBoundingClientRect();
    if (!box || box.width === 0) return Math.max(here, 0);
    return stepAt((e.clientX - box.left) / box.width, parts.length);
  };
  const go = (segment: number) => {
    const target = parts[segment]?.from;
    if (target !== undefined && target !== position) onGo(target);
  };

  return (
    <div className="player" aria-label={t("Phát các bước", "Play the steps")}>
      <div className="player-buttons">
        <button
          type="button"
          className="icon-button"
          aria-label={t("Bước đầu", "First step")}
          title={t("Bước đầu (Home)", "First step (Home)")}
          disabled={position === 0}
          onClick={() => onGo(0)}
        >
          <Icon name="first" />
        </button>
        <button
          type="button"
          className="icon-button"
          aria-label={t("Bước trước", "Previous step")}
          title={t("Bước trước (←)", "Previous step (←)")}
          disabled={position === 0}
          onClick={() => onGo(position - 1)}
        >
          <Icon name="back" />
          {learning && <span>{t("Trước", "Back")}</span>}
        </button>
        <button
          type="button"
          className="icon-button play"
          aria-label={playing ? t("Tạm dừng", "Pause") : t("Phát", "Play")}
          title={
            playing ? t("Tạm dừng (Space)", "Pause (Space)") : t("Phát (Space)", "Play (Space)")
          }
          onClick={onPlayPause}
        >
          <Icon name={playing ? "pause" : "play"} />
          {learning && <span>{playing ? t("Tạm dừng", "Pause") : t("Phát", "Play")}</span>}
        </button>
        <button
          type="button"
          className="icon-button"
          aria-label={t("Bước sau", "Next step")}
          title={t("Bước sau (→)", "Next step (→)")}
          disabled={position === last}
          onClick={() => onGo(position + 1)}
        >
          <Icon name="forward" />
          {learning && <span>{t("Sau", "Next")}</span>}
        </button>
        <button
          type="button"
          className="icon-button"
          aria-label={t("Bước cuối", "Last step")}
          title={t("Bước cuối (End)", "Last step (End)")}
          disabled={position === last}
          onClick={() => onGo(last)}
        >
          <Icon name="last" />
        </button>
      </div>
      <span className="player-count">
        {learning
          ? t(`Bước ${position + 1}/${count}`, `Step ${position + 1}/${count}`)
          : `${position + 1} / ${count}`}
      </span>
      {entry?.row !== undefined && (
        <span className="player-row">
          {entry.cte !== undefined
            ? t(`vòng ${entry.row} / ${rounds}`, `round ${entry.row} / ${rounds}`)
            : t(`dòng ${entry.row + 1} / ${rows}`, `row ${entry.row + 1} / ${rows}`)}
          {onSkipRows && (
            <button type="button" className="link" onClick={onSkipRows}>
              {t("Bỏ qua các dòng", "Skip rows")}
            </button>
          )}
        </span>
      )}
      <div
        ref={bar}
        className="player-bar"
        role="slider"
        tabIndex={0}
        aria-label={t("Bước", "Step")}
        aria-valuemin={1}
        aria-valuemax={count}
        aria-valuenow={position + 1}
        aria-valuetext={parts[here]?.label}
        onPointerDown={(e) => {
          e.currentTarget.setPointerCapture(e.pointerId);
          go(at(e));
        }}
        onPointerMove={(e) => {
          setPointed(at(e));
          if (e.currentTarget.hasPointerCapture(e.pointerId)) {
            const segment = at(e);
            if (segment !== here) go(segment);
          }
        }}
        onPointerLeave={() => setPointed(null)}
        onKeyDown={(e) => {
          const moves: Record<string, number> = {
            ArrowLeft: position - 1,
            ArrowDown: position - 1,
            ArrowRight: position + 1,
            ArrowUp: position + 1,
          };
          if (e.key in moves) {
            e.preventDefault();
            e.stopPropagation();
            onGo(Math.min(Math.max(moves[e.key], 0), last));
          }
        }}
      >
        {parts.map((part, i) => (
          <span
            key={part.from}
            className={[
              "player-segment",
              i <= here ? "done" : "",
              i === here ? "current" : "",
              i === pointed ? "pointed" : "",
              part.groupStart ? "group-start" : "",
            ]
              .filter(Boolean)
              .join(" ")}
            style={{ "--clause": `var(${part.colorVar})` } as CSSProperties}
          />
        ))}
        {pointed !== null && parts[pointed] && (
          <span
            className="player-tip"
            aria-hidden="true"
            style={{ left: `${((pointed + 0.5) / parts.length) * 100}%` }}
          >
            <span style={{ color: `var(${parts[pointed].colorVar})` }}>
              <ClauseIcon kind={parts[pointed].kind} label={parts[pointed].stepLabel} size={13} />
            </span>{" "}
            {parts[pointed].label}
            <span className="player-tip-hint">
              {t("bấm, cuộn hoặc ← → để đi một bước", "click · scroll or ← → for one step")}
            </span>
          </span>
        )}
      </div>
      <fieldset className="player-speed">
        <legend className="visually-hidden">{t("Tốc độ", "Speed")}</legend>
        {(Object.keys(SPEEDS) as Speed[]).reverse().map((s) => (
          <button
            key={s}
            type="button"
            aria-pressed={s === speed}
            title={t(`${SPEEDS[s] / 1000} giây mỗi bước`, `${SPEEDS[s] / 1000} s per step`)}
            onClick={() => onSpeed(s)}
          >
            {speedNames()[s]}
          </button>
        ))}
      </fieldset>
      {trailing}
      <p className="visually-hidden" aria-live="polite">
        {entry && steps[entry.step]
          ? announcement(steps[entry.step], entry.step, steps.length) +
            (entry.cte !== undefined
              ? t(`, vòng ${entry.row}/${rounds}`, `, round ${entry.row} of ${rounds}`)
              : entry.row !== undefined
                ? t(
                    `, dòng ngoài ${entry.row + 1}/${rows}`,
                    `, outer row ${entry.row + 1} of ${rows}`,
                  )
                : "")
          : ""}
      </p>
    </div>
  );
}

/** Outer rows of the block `entry` is in: the rows of its EACH ROW step. */
function rowCount(steps: Step[], entry: Entry): number {
  for (let i = entry.step; i >= 0; i--) {
    if (steps[i].kind === "per_row") return steps[i].rows.length;
  }
  return 0;
}

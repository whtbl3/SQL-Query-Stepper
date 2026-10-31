import { type CSSProperties, type PointerEvent, useRef, useState } from "react";
import type { Step } from "./api";
import { SPEEDS, type Speed, announcement, segments, stepAt } from "./playback";

interface Props {
  steps: Step[];
  current: number;
  playing: boolean;
  speed: Speed;
  onSelect: (index: number) => void;
  onPlayPause: () => void;
  onSpeed: (speed: Speed) => void;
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

const SPEED_NAMES: Record<Speed, string> = { slow: "Slow", normal: "Normal", fast: "Fast" };

/** Plays the steps like a recording (spec 014): play / pause, one step back or forward,
 *  first / last, a speed switch, and a progress bar with one segment per step that can
 *  be clicked or dragged. */
export function PlayerBar({
  steps,
  current,
  playing,
  speed,
  onSelect,
  onPlayPause,
  onSpeed,
}: Props) {
  const bar = useRef<HTMLDivElement>(null);
  const [pointed, setPointed] = useState<number | null>(null);
  const count = steps.length;
  const parts = segments(steps);
  const last = count - 1;

  const at = (e: PointerEvent<HTMLDivElement>) => {
    const box = bar.current?.getBoundingClientRect();
    if (!box || box.width === 0) return current;
    return stepAt((e.clientX - box.left) / box.width, count);
  };

  return (
    <div className="player" aria-label="Play the steps">
      <div className="player-buttons">
        <button
          type="button"
          className="icon-button"
          aria-label="First step"
          title="First step (Home)"
          disabled={current === 0}
          onClick={() => onSelect(0)}
        >
          <Icon name="first" />
        </button>
        <button
          type="button"
          className="icon-button"
          aria-label="Previous step"
          title="Previous step (←)"
          disabled={current === 0}
          onClick={() => onSelect(current - 1)}
        >
          <Icon name="back" />
        </button>
        <button
          type="button"
          className="icon-button play"
          aria-label={playing ? "Pause" : "Play"}
          title={playing ? "Pause (Space)" : "Play (Space)"}
          onClick={onPlayPause}
        >
          <Icon name={playing ? "pause" : "play"} />
        </button>
        <button
          type="button"
          className="icon-button"
          aria-label="Next step"
          title="Next step (→)"
          disabled={current === last}
          onClick={() => onSelect(current + 1)}
        >
          <Icon name="forward" />
        </button>
        <button
          type="button"
          className="icon-button"
          aria-label="Last step"
          title="Last step (End)"
          disabled={current === last}
          onClick={() => onSelect(last)}
        >
          <Icon name="last" />
        </button>
      </div>
      <span className="player-count">
        {current + 1} / {count}
      </span>
      <div
        ref={bar}
        className="player-bar"
        role="slider"
        tabIndex={0}
        aria-label="Step"
        aria-valuemin={1}
        aria-valuemax={count}
        aria-valuenow={current + 1}
        aria-valuetext={parts[current]?.label}
        onPointerDown={(e) => {
          e.currentTarget.setPointerCapture(e.pointerId);
          onSelect(at(e));
        }}
        onPointerMove={(e) => {
          setPointed(at(e));
          if (e.currentTarget.hasPointerCapture(e.pointerId)) {
            const target = at(e);
            if (target !== current) onSelect(target);
          }
        }}
        onPointerLeave={() => setPointed(null)}
        onKeyDown={(e) => {
          const moves: Record<string, number> = {
            ArrowLeft: current - 1,
            ArrowDown: current - 1,
            ArrowRight: current + 1,
            ArrowUp: current + 1,
          };
          if (e.key in moves) {
            e.preventDefault();
            e.stopPropagation();
            onSelect(Math.min(Math.max(moves[e.key], 0), last));
          }
        }}
      >
        {parts.map((part, i) => (
          <span
            key={part.label}
            className={[
              "player-segment",
              i <= current ? "done" : "",
              i === current ? "current" : "",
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
            style={{ left: `${((pointed + 0.5) / count) * 100}%` }}
          >
            {parts[pointed].label}
          </span>
        )}
      </div>
      <fieldset className="player-speed">
        <legend className="visually-hidden">Speed</legend>
        {(Object.keys(SPEEDS) as Speed[]).reverse().map((s) => (
          <button
            key={s}
            type="button"
            aria-pressed={s === speed}
            title={`${SPEEDS[s] / 1000} s per step`}
            onClick={() => onSpeed(s)}
          >
            {SPEED_NAMES[s]}
          </button>
        ))}
      </fieldset>
      <p className="visually-hidden" aria-live="polite">
        {steps[current] ? announcement(steps[current], current, count) : ""}
      </p>
    </div>
  );
}

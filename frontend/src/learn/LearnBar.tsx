import { useState } from "react";
import { ThemeIcon } from "../icons";
import { type Theme, applyMotion, applyTheme, readMotion, readTheme } from "../theme";
import { Title } from "./bits";
import { continueTarget } from "./curriculum";
import { hasContent } from "./lesson";
import type { Progress } from "./progress";
import { type Route, hrefOf, unitHref } from "./router";

/** Motion between steps, for the Stepper beside a lesson (its own bar is not shown there). */
function MotionToggle() {
  const [on, setOn] = useState(readMotion);
  return (
    <button
      type="button"
      className={on ? "icon-btn on" : "icon-btn"}
      aria-pressed={on}
      aria-label="Motion between steps"
      title={on ? "Motion is on: click to turn it off" : "Motion is off: click to turn it on"}
      onClick={() => {
        applyMotion(!on, true);
        setOn(!on);
      }}
    >
      <svg viewBox="0 0 20 20" width="18" height="18" aria-hidden="true">
        <path
          d="M3 13h4M2 9.5h6M4 6h3M11 10a4 4 0 1 0 8 0a4 4 0 1 0-8 0"
          fill="none"
          stroke="currentColor"
          strokeWidth="1.6"
          strokeLinecap="round"
        />
      </svg>
    </button>
  );
}

/** The top bar of the learning screens (spec 040). */
export function LearnBar({ route, progress }: { route: Route; progress: Progress }) {
  const target = continueTarget(hasContent, progress);
  const here = route.name === "unit" && target?.unit.id === route.unit;
  const [theme, setTheme] = useState<Theme>(readTheme);
  const nextTheme = theme === "dark" ? "light" : "dark";

  return (
    <header className="learn-bar ui">
      <a className="wordmark" href={hrefOf({ name: "home" })} aria-label="SQL Stepper, home">
        <svg viewBox="0 0 20 20" width="22" height="22" aria-hidden="true">
          <rect x="2" y="3" width="16" height="3" rx="1.5" fill="var(--clause-from)" />
          <rect x="2" y="8.5" width="11" height="3" rx="1.5" fill="var(--clause-where)" />
          <rect x="2" y="14" width="6" height="3" rx="1.5" fill="var(--clause-select)" />
        </svg>
        SQL Stepper
      </a>
      <nav aria-label="Main">
        <a
          href={hrefOf({ name: "home" })}
          aria-current={route.name === "home" || route.name === "course" ? "page" : undefined}
        >
          Courses
        </a>
        <a href={hrefOf({ name: "sandbox" })}>Sandbox</a>
      </nav>
      <div className="learn-bar-end">
        {target && !here && route.name !== "home" && (
          <a className="btn btn-primary" href={unitHref(target.unit, target.step)}>
            <span className="btn-label">
              Continue:{" "}
              {target.unit.kind === "review" ? (
                "Chapter review"
              ) : (
                <Title text={target.unit.title} />
              )}
            </span>
          </a>
        )}
        {route.name === "unit" && <MotionToggle />}
        {
          <button
            type="button"
            className="icon-btn"
            aria-label={`Switch to ${nextTheme} theme`}
            title={`Switch to ${nextTheme} theme`}
            onClick={() => {
              applyTheme(nextTheme);
              setTheme(nextTheme);
            }}
          >
            <ThemeIcon theme={theme} />
          </button>
        }
      </div>
    </header>
  );
}

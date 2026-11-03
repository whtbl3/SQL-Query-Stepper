import { useState } from "react";
import { ThemeIcon } from "../icons";
import { type Theme, applyTheme, readTheme } from "../theme";
import { Title } from "./bits";
import { continueTarget } from "./curriculum";
import type { Progress } from "./progress";
import { type Route, hrefOf, lessonHref } from "./router";

/** The top bar of the learning screens (spec 040). */
export function LearnBar({ route, progress }: { route: Route; progress: Progress }) {
  const target = continueTarget(progress);
  const here = route.name === "lesson" && target?.id === route.lesson;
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
          <a className="btn btn-primary" href={lessonHref(target.id)}>
            <span className="btn-label">
              Continue: <Title text={target.title} />
            </span>
          </a>
        )}
        {route.name !== "lesson" && (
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
        )}
      </div>
    </header>
  );
}

import { useState } from "react";
import { type Theme, applyTheme, readTheme } from "../theme";
import { continueTarget, topicById } from "./curriculum";
import { LESSONS } from "./lesson";
import type { Progress } from "./progress";
import { type Route, hrefOf } from "./router";

/** The top bar of the learning screens (spec 040): where you are, and the way on. */
export function LearnBar({ route, progress }: { route: Route; progress: Progress }) {
  const target = continueTarget(LESSONS, progress);
  const here =
    route.name === "lesson" &&
    target !== null &&
    route.topic === target.topic &&
    route.part === target.part;
  const [theme, setTheme] = useState<Theme>(readTheme);
  const nextTheme = theme === "dark" ? "light" : "dark";
  function toggleTheme() {
    applyTheme(nextTheme);
    setTheme(nextTheme);
  }

  return (
    <header className="learn-bar wf">
      <a className="wordmark" href={hrefOf({ name: "map", topic: null })}>
        <svg viewBox="0 0 20 20" width="20" height="20" aria-hidden="true">
          <rect x="2" y="3" width="16" height="3" fill="var(--clause-from)" />
          <rect x="2" y="8.5" width="11" height="3" fill="var(--clause-where)" />
          <rect x="2" y="14" width="6" height="3" fill="var(--clause-select)" />
        </svg>
        SQL Stepper
      </a>
      <nav aria-label="Main">
        <a
          href={hrefOf({ name: "map", topic: null })}
          aria-current={route.name === "map" ? "page" : undefined}
        >
          Knowledge map
        </a>
        <a href={hrefOf({ name: "sandbox" })}>Sandbox</a>
      </nav>
      <div className="learn-bar-end">
        {target && !here && (
          <a className="btn btn-primary" href={hrefOf({ name: "lesson", ...target })}>
            Continue: {topicById(target.topic)?.title}
          </a>
        )}
        {route.name === "map" && (
          <button type="button" className="btn" onClick={toggleTheme}>
            {nextTheme === "light" ? "Light theme" : "Dark theme"}
          </button>
        )}
      </div>
    </header>
  );
}

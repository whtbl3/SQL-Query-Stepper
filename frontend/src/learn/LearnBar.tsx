import { useState } from "react";
import { applyMotion, readMotion } from "../theme";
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

/** The floating pill bar of the learning screens (spec 042): the wordmark, the two
 *  destinations, and Continue when the learner is elsewhere. */
export function LearnBar({ route, progress }: { route: Route; progress: Progress }) {
  const target = continueTarget(hasContent, progress);
  const here = route.name === "unit" && target?.unit.id === route.unit;

  return (
    <header className="learn-bar ui">
      <nav className="pill-nav" aria-label="Main">
        <a className="wordmark" href={hrefOf({ name: "home" })} aria-label="Stepwise, home">
          Stepwise
        </a>
        <a
          href={hrefOf({ name: "home" })}
          aria-current={route.name === "home" || route.name === "course" ? "page" : undefined}
        >
          Courses
        </a>
        <a href={hrefOf({ name: "sandbox" })}>Sandbox</a>
        {target && !here && route.name !== "home" && (
          // The lesson's name lives in the hero; the bar only offers to go back to it.
          <a
            className="nav-continue"
            href={unitHref(target.unit, target.step)}
            title={
              target.unit.kind === "review"
                ? "Chapter review"
                : target.unit.title.replaceAll("`", "")
            }
          >
            Continue learning
          </a>
        )}
        {route.name === "unit" && <MotionToggle />}
      </nav>
    </header>
  );
}

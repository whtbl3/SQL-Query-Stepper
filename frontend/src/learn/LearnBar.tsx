import { useEffect, useState } from "react";
import { MOTION_EVENT, applyMotion, readMotion } from "../theme";
import { BrandLockup } from "./Brand";
import { type Route, hrefOf } from "./router";

/** One switch for the page's effects: motion between steps and the cursor glow (spec 042);
 *  where a theme switch would sit. It follows the Stepper's own switch. */
function EffectsToggle() {
  const [on, setOn] = useState(readMotion);
  useEffect(() => {
    const follow = (e: Event) => setOn((e as CustomEvent<boolean>).detail);
    window.addEventListener(MOTION_EVENT, follow);
    return () => window.removeEventListener(MOTION_EVENT, follow);
  }, []);
  return (
    <button
      type="button"
      className={on ? "icon-btn effects on" : "icon-btn effects"}
      aria-pressed={on}
      aria-label="Motion and glow"
      title={
        on
          ? "Motion and glow are on: click to turn them off"
          : "Motion and glow are off: click to turn them on"
      }
      onClick={() => applyMotion(!on, true)}
    >
      <svg viewBox="0 0 20 20" width="18" height="18" aria-hidden="true">
        <path
          d="M10 2.5v2.2M10 15.3v2.2M2.5 10h2.2M15.3 10h2.2M4.7 4.7l1.5 1.5M13.8 13.8l1.5 1.5M4.7 15.3l1.5-1.5M13.8 6.2l1.5-1.5"
          fill="none"
          stroke="currentColor"
          strokeWidth="1.6"
          strokeLinecap="round"
        />
        <circle cx="10" cy="10" r="2.6" fill="currentColor" />
      </svg>
    </button>
  );
}

/** The floating pill bar of the learning screens (spec 042): the wordmark, the two
 *  destinations. Continuing lives on Home and the course page; motion lives with the Stepper. */
export function LearnBar({ route, onSignOut }: { route: Route; onSignOut: () => void }) {
  return (
    <header className="learn-bar ui">
      <nav className="pill-nav" aria-label="Main">
        <a className="wordmark" href={hrefOf({ name: "home" })} aria-label="Stepwise, home">
          <BrandLockup height={22} />
        </a>
        <a
          href={hrefOf({ name: "home" })}
          aria-current={route.name === "home" || route.name === "course" ? "page" : undefined}
        >
          Courses
        </a>
        <a href={hrefOf({ name: "sandbox" })}>Sandbox</a>
        <EffectsToggle />
        <button type="button" className="sign-out" onClick={onSignOut}>
          Sign out
        </button>
      </nav>
    </header>
  );
}

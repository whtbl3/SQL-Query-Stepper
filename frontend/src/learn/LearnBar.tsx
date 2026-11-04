import { continueTarget } from "./curriculum";
import { hasContent } from "./lesson";
import type { Progress } from "./progress";
import { type Route, hrefOf, unitHref } from "./router";

/** The floating pill bar of the learning screens (spec 042): the wordmark, the two
 *  destinations, and Continue when the learner is elsewhere. Motion lives with the Stepper. */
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
      </nav>
    </header>
  );
}

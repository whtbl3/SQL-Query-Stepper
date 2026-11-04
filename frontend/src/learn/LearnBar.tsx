import { BrandLockup } from "./Brand";
import { type Route, hrefOf } from "./router";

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
        <button type="button" className="sign-out" onClick={onSignOut}>
          Sign out
        </button>
      </nav>
    </header>
  );
}

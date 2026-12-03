import "@fontsource/geist/400.css";
import "@fontsource/geist/500.css";
import "@fontsource/geist/600.css";
import "@fontsource/geist/800.css";
import "@fontsource/geist-mono/400.css";
import "@fontsource/geist-mono/500.css";
import "@fontsource/geist-mono/600.css";
import "@fontsource/jetbrains-mono/400.css";
import "@fontsource/jetbrains-mono/500.css";
import "@fontsource/jetbrains-mono/700.css";
import "@fontsource/newsreader/400.css";
import "@fontsource/newsreader/500.css";
import "./learn/learn.css";
import { type ReactNode, Suspense, lazy, useEffect, useState } from "react";
import { CoursePage } from "./learn/CoursePage";
import { EarnedToast, ProfilePage } from "./learn/Dashboard";
import { Home } from "./learn/Home";
import { LearnBar } from "./learn/LearnBar";
import { PracticePage } from "./learn/PracticePage";
import { ScreenError } from "./learn/ScreenError";
import { SideNav } from "./learn/SideNav";
import { SignIn } from "./learn/SignIn";
import { needsSignIn, unitById } from "./learn/curriculum";
import { emptyProgress, useProgress } from "./learn/progress";
import { INTERVIEWS_ONLY, type Route, courseHref, useRoute } from "./learn/router";
import { useSession } from "./learn/session";
import { SystemPage } from "./learn/system/SystemPage";
import { applyMotion, readMotion } from "./theme";

// The Stepper (with the code editor) and the lessons that embed it are loaded when a screen
// needs them: Home's other parts, the course and Practice pages do not wait for them.
const Stepper = lazy(() => import("./App").then((m) => ({ default: m.Stepper })));
// A Data Modeling exercise brings the diagram editor (React Flow); it loads with its page.
const ModelingExercise = lazy(() =>
  import("./learn/ModelingExercise").then((m) => ({ default: m.ModelingExercise })),
);
// A draft is read only by authors; its renderer (and the editor) stays off the first load.
const DraftPreview = lazy(() =>
  import("./content/DraftPreview").then((m) => ({ default: m.DraftPreview })),
);
const UnitPage = lazy(() => import("./learn/UnitPage").then((m) => ({ default: m.UnitPage })));
const PricingPage = lazy(() =>
  import("./learn/premium/Premium").then((m) => ({ default: m.PricingPage })),
);
const DeTrackPage = lazy(() =>
  import("./learn/detrack/DeTrackPage").then((m) => ({ default: m.DeTrackPage })),
);
const InterviewPage = lazy(() =>
  import("./learn/interviews/InterviewPage").then((m) => ({ default: m.InterviewPage })),
);

const NO_PROGRESS = emptyProgress();

/** The screens by route (spec 040): Home, a course, a lesson, or the Stepper alone. Only
 *  Intermediate and Advanced lessons ask to sign in (spec 043, changed 2026-11-04). */
export function Shell() {
  const route = useRoute();
  const { session, enter, leave } = useSession();
  const signedIn = session.state === "in";
  // Progress is kept only for someone signed in (2026-11-13): signed out, lessons still
  // open and work, but nothing is marked done, saved or shown as done.
  const [stored, update] = useProgress(route.name === "draft-preview" || !signedIn);
  const progress = signedIn ? stored : NO_PROGRESS;
  // The bar's "Sign in": the sign-in screen over the page you are on, until you sign in.
  // Google sent the learner back without a sign-in (spec 059): say so on the sign-in screen.
  const [googleFailed] = useState(() => {
    const failed = new URLSearchParams(window.location.search).get("signin") === "failed";
    if (failed) {
      window.history.replaceState(null, "", window.location.pathname + window.location.hash);
    }
    return failed;
  });
  const [asked, setAsked] = useState(googleFailed);
  useEffect(() => {
    if (signedIn) setAsked(false);
  }, [signedIn]);

  // Motion follows the remembered choice, or the system (the Stepper applies it too).
  useEffect(() => {
    applyMotion(readMotion(), false);
  }, []);

  useEffect(() => {
    document.title =
      route.name === "sandbox"
        ? "Chalkline | Sandbox"
        : route.name === "practice"
          ? `Chalkline | ${route.area === "modeling" ? "Data modeling" : route.area === "data-engineer" ? "Data Engineer" : "Interviews"}`
          : route.name === "system"
            ? "Chalkline | System Design"
            : route.name === "profile"
              ? "Chalkline | Your profile"
              : "Chalkline | Learn data step by step";
  }, [route]);

  // A new screen starts at its top. The body is a statement: newer browsers return a
  // Promise from scrollTo, and an effect must return nothing or its cleanup function.
  // biome-ignore lint/correctness/useExhaustiveDependencies: scroll on every route change
  useEffect(() => {
    window.scrollTo(0, 0);
  }, [JSON.stringify(route)]);

  if (route.name === "sandbox") {
    return (
      <Suspense fallback={<main className="ui page" aria-busy="true" />}>
        <Stepper />
      </Suspense>
    );
  }
  const unit = route.name === "unit" ? unitById(route.unit) : undefined;
  const locked = !signedIn && unit !== undefined && needsSignIn(unit.course);
  // A locked lesson shows the sign-in box on its own; asked from the bar, it opens over the
  // page you are on, and closing it goes back to that page (redesigned 2026-11-13).
  if (locked) {
    // Nothing shows while the server is asked whether a session exists.
    if (session.state === "checking") return null;
    return (
      <div className="learn">
        <LearnBar
          route={route}
          signedIn={false}
          onSignIn={() => setAsked(true)}
          onSignOut={leave}
        />
        {/* The lesson's course behind, the sign-in box over it, as from the bar; closing it
            stays on the course (2026-11-13). */}
        <CoursePage courseId={unit.course} tab="outline" progress={progress} signedIn={false} />
        <SignIn
          onSignIn={enter}
          googleFailed={googleFailed}
          reason="Sign in to open the Intermediate and Advanced lessons."
          onCancel={() => window.location.assign(courseHref(unit.course))}
        />
      </div>
    );
  }
  return (
    <div className="learn">
      <LearnBar
        route={route}
        signedIn={signedIn}
        name={signedIn ? session.name : null}
        homeLanding={route.name === "home" && !signedIn}
        onSignIn={() => setAsked(true)}
        onSignOut={leave}
      />
      <EarnedToast />
      {/* Keyed by screen; a lesson's steps share one key, so its Stepper is kept between them. */}
      <WithSide route={route}>
        <ScreenError key={route.name === "unit" ? `unit:${route.unit}` : JSON.stringify(route)}>
          {route.name === "home" && (
            <Home
              progress={progress}
              name={signedIn ? session.name : null}
              personal={signedIn && Boolean(session.personal)}
              onSignIn={() => setAsked(true)}
            />
          )}
          {route.name === "practice" &&
            (route.area === "data-engineer" ? (
              <Suspense fallback={<main className="ui page" aria-busy="true" />}>
                <DeTrackPage itemId={route.item} />
              </Suspense>
            ) : route.area === "interviews" ? (
              <Suspense fallback={<main className="ui page" aria-busy="true" />}>
                <InterviewPage caseId={route.item} />
              </Suspense>
            ) : route.item ? (
              <Suspense fallback={<main className="ui page" aria-busy="true" />}>
                <ModelingExercise slug={route.item} />
              </Suspense>
            ) : (
              <PracticePage area={route.area} />
            ))}
          {route.name === "system" && (
            <SystemPage
              section={route.section}
              item={route.item}
              sub={route.sub}
              tab={route.tab}
              q={route.q}
            />
          )}
          {route.name === "profile" && (
            <ProfilePage
              progress={progress}
              name={signedIn ? session.name : null}
              onSignIn={() => setAsked(true)}
            />
          )}
          {route.name === "pricing" && (
            <Suspense fallback={<main className="ui page" aria-busy="true" />}>
              <PricingPage />
            </Suspense>
          )}
          {route.name === "draft-preview" && (
            <Suspense fallback={<main className="ui page" aria-busy="true" />}>
              <DraftPreview lessonId={route.lesson} routeStep={route.step} />
            </Suspense>
          )}
          {route.name === "course" && (
            <CoursePage
              courseId={route.course}
              tab={route.tab}
              progress={progress}
              signedIn={signedIn}
            />
          )}
          {route.name === "unit" && (
            <Suspense fallback={<main className="ui page" aria-busy="true" />}>
              <UnitPage
                key={route.unit}
                unitId={route.unit}
                routeStep={route.step}
                progress={progress}
                update={update}
              />
            </Suspense>
          )}
        </ScreenError>
      </WithSide>
      {asked && !signedIn && session.state !== "checking" && (
        <SignIn onSignIn={enter} googleFailed={googleFailed} onCancel={() => setAsked(false)} />
      )}
    </div>
  );
}

/** With only Interviews and Data modeling open, every screen has the left rail beside it. */
function WithSide({ route, children }: { route: Route; children: ReactNode }) {
  if (!INTERVIEWS_ONLY) return <>{children}</>;
  return (
    <div className="with-side">
      <SideNav route={route} />
      <div className="side-main">{children}</div>
    </div>
  );
}

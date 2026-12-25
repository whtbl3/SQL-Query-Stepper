import "@fontsource/geist/400.css";
import "@fontsource/geist/500.css";
import "@fontsource/geist/600.css";
import "@fontsource/geist/800.css";
import "@fontsource/geist-mono/400.css";
import "@fontsource/geist-mono/500.css";
import "@fontsource/geist-mono/600.css";
import "@fontsource/jetbrains-mono/400.css";
import "@fontsource/jetbrains-mono/500.css";
import "@fontsource/newsreader/400.css";
import "./learn/learn.css";
import { Suspense, lazy, useEffect, useState } from "react";
import { LoadingScreen } from "./LoadingScreen";
import { AppShell } from "./learn/AppShell";
import { EarnedToast } from "./learn/Dashboard";
import { ScreenError } from "./learn/ScreenError";
import { SignIn } from "./learn/SignIn";
import { CatalogSkeleton, LibrarySkeleton, WorkspaceSkeleton } from "./learn/Skeleton";

import { needsSignIn, unitById } from "./learn/curriculum";
import { emptyProgress, useProgress } from "./learn/progress";
import { courseHref, useRoute } from "./learn/router";
import { useSession } from "./learn/session";
import { applyMotion, readMotion } from "./theme";

// Split every major route into its own JS chunk so initial load stays lean.
const Home = lazy(() => import("./learn/Home").then((m) => ({ default: m.Home })));
const CoursePage = lazy(() =>
  import("./learn/CoursePage").then((m) => ({ default: m.CoursePage })),
);
const PracticePage = lazy(() =>
  import("./learn/PracticePage").then((m) => ({ default: m.PracticePage })),
);
const ProfilePage = lazy(() =>
  import("./learn/Dashboard").then((m) => ({ default: m.ProfilePage })),
);
const SystemPage = lazy(() =>
  import("./learn/system/SystemPage").then((m) => ({ default: m.SystemPage })),
);

// The Stepper (with the code editor) and the lessons that embed it are loaded when a screen
// needs them: Home's other parts, the course and Practice pages do not wait for them.
const AuthorSql = lazy(() =>
  import("./learn/author/AuthorSql").then((m) => ({ default: m.AuthorSql })),
);
const AuthorPython = lazy(() =>
  import("./learn/author/AuthorPython").then((m) => ({ default: m.AuthorPython })),
);
function AuthorWorkspace({ language }: { language: "sql" | "python" }) {
  const [visited, setVisited] = useState(() => new Set([language]));

  useEffect(() => {
    setVisited((current) => (current.has(language) ? current : new Set([...current, language])));
  }, [language]);

  return (
    <>
      {(language === "sql" || visited.has("sql")) && (
        <div hidden={language !== "sql"}>
          <Suspense fallback={<LoadingScreen />}>
            <AuthorSql />
          </Suspense>
        </div>
      )}
      {(language === "python" || visited.has("python")) && (
        <div hidden={language !== "python"}>
          <Suspense fallback={<LoadingScreen />}>
            <AuthorPython />
          </Suspense>
        </div>
      )}
    </>
  );
}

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
const PricingPage = lazy(() => import("./learn/premium/PricingPage"));
const DeTrackPage = lazy(() =>
  import("./learn/detrack/DeTrackPage").then((m) => ({ default: m.DeTrackPage })),
);
const InterviewReports = lazy(() => import("./learn/interviews/InterviewReports"));
const ScenariosPage = lazy(() => import("./learn/scenarios/ScenariosPage"));
const TroubleshootingPage = lazy(() => import("./learn/troubleshooting/TroubleshootingPage"));
const ComparePage = lazy(() => import("./learn/compare/ComparePage"));
const InterviewPage = lazy(() =>
  import("./learn/interviews/InterviewPage").then((m) => ({ default: m.InterviewPage })),
);

const practiceTitles = {
  scenarios: "End-to-End Scenarios",
  interviews: "SQL & Python / Spark",
  "interview-reports": "Interview Q&A",
  modeling: "Data Modeling",
  troubleshooting: "Troubleshooting",
  compare: "Compare & Trade-offs",
  "data-engineer": "Data Engineer",
};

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
          ? `Chalkline | ${practiceTitles[route.area]}`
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

  const shell = {
    route,
    name: signedIn ? session.name : null,
    author: signedIn && Boolean(session.author),
    onSignIn: () => setAsked(true),
    onSignOut: leave,
  };
  const unit = route.name === "unit" ? unitById(route.unit) : undefined;
  const hasInlineInterviewRewards =
    route.name === "practice" && route.area === "interviews" && Boolean(route.item);
  const locked = !signedIn && unit !== undefined && needsSignIn(unit.course);
  // A locked lesson shows the sign-in box on its own; asked from the bar, it opens over the
  // page you are on, and closing it goes back to that page (redesigned 2026-11-13).
  if (locked) {
    // Nothing shows while the server is asked whether a session exists.
    if (session.state === "checking") return <LoadingScreen />;
    return (
      <AppShell {...shell}>
        {/* The lesson's course behind, the sign-in box over it, as from the bar; closing it
            stays on the course (2026-11-13). */}
        <Suspense fallback={<CatalogSkeleton />}>
          <CoursePage courseId={unit.course} tab="outline" progress={progress} signedIn={false} />
        </Suspense>
        <SignIn
          onSignIn={enter}
          googleFailed={googleFailed}
          reason="Sign in to open the Intermediate and Advanced lessons."
          onCancel={() => window.location.assign(courseHref(unit.course))}
        />
      </AppShell>
    );
  }
  return (
    <AppShell {...shell}>
      {!hasInlineInterviewRewards && <EarnedToast />}
      {/* Keyed by screen; a lesson's steps share one key, so its Stepper is kept between them. */}
      <ScreenError
        key={
          route.name === "unit"
            ? `unit:${route.unit}`
            : route.name === "author"
              ? "author"
              : JSON.stringify(route)
        }
      >
        {route.name === "sandbox" && (
          <Suspense fallback={<LoadingScreen />}>
            <Stepper />
          </Suspense>
        )}
        {route.name === "author" && <AuthorWorkspace language={route.language ?? "sql"} />}
        {route.name === "home" && (
          <Suspense fallback={<CatalogSkeleton />}>
            <Home
              progress={progress}
              name={signedIn ? session.name : null}
              personal={signedIn && Boolean(session.personal)}
              onSignIn={() => setAsked(true)}
            />
          </Suspense>
        )}
        {route.name === "practice" &&
          (route.area === "scenarios" ? (
            <Suspense fallback={route.item ? <WorkspaceSkeleton /> : <CatalogSkeleton cards={3} />}>
              <ScenariosPage scenarioId={route.item} />
            </Suspense>
          ) : route.area === "troubleshooting" ? (
            <Suspense fallback={<CatalogSkeleton cards={4} />}>
              <TroubleshootingPage />
            </Suspense>
          ) : route.area === "compare" ? (
            <Suspense fallback={<LibrarySkeleton rows={8} />}>
              <ComparePage />
            </Suspense>
          ) : route.area === "data-engineer" ? (
            <Suspense fallback={<LibrarySkeleton />}>
              <DeTrackPage itemId={route.item} />
            </Suspense>
          ) : route.area === "interview-reports" ? (
            <Suspense fallback={<LibrarySkeleton />}>
              <InterviewReports />
            </Suspense>
          ) : route.area === "interviews" ? (
            <Suspense fallback={route.item ? <WorkspaceSkeleton /> : <LibrarySkeleton />}>
              <InterviewPage
                caseId={route.item}
                initialEngine={route.engine}
                topicContext={route.topic}
                notificationUser={signedIn ? session.name : null}
              />
            </Suspense>
          ) : route.item ? (
            <Suspense fallback={<WorkspaceSkeleton />}>
              <ModelingExercise slug={route.item} />
            </Suspense>
          ) : (
            <Suspense fallback={<CatalogSkeleton />}>
              <PracticePage area={route.area} />
            </Suspense>
          ))}
        {route.name === "system" && (
          <Suspense fallback={route.q ? <WorkspaceSkeleton /> : <CatalogSkeleton />}>
            <SystemPage
              section={route.section}
              item={route.item}
              sub={route.sub}
              tab={route.tab}
              q={route.q}
            />
          </Suspense>
        )}
        {route.name === "profile" && (
          <Suspense fallback={<CatalogSkeleton cards={4} />}>
            <ProfilePage
              progress={progress}
              name={signedIn ? session.name : null}
              onSignIn={() => setAsked(true)}
            />
          </Suspense>
        )}
        {route.name === "pricing" && (
          <Suspense fallback={<CatalogSkeleton cards={2} />}>
            <PricingPage />
          </Suspense>
        )}
        {route.name === "draft-preview" && (
          <Suspense fallback={<LoadingScreen />}>
            <DraftPreview lessonId={route.lesson} routeStep={route.step} />
          </Suspense>
        )}
        {route.name === "course" && (
          <Suspense fallback={<CatalogSkeleton />}>
            <CoursePage
              courseId={route.course}
              tab={route.tab}
              progress={progress}
              signedIn={signedIn}
            />
          </Suspense>
        )}
        {route.name === "unit" && (
          <Suspense fallback={<LoadingScreen />}>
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
      {asked && !signedIn && session.state !== "checking" && (
        <SignIn onSignIn={enter} googleFailed={googleFailed} onCancel={() => setAsked(false)} />
      )}
    </AppShell>
  );
}

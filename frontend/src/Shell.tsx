import "@fontsource/geist/400.css";
import "@fontsource/geist/500.css";
import "@fontsource/geist/600.css";
import "@fontsource/geist-mono/400.css";
import "@fontsource/geist-mono/500.css";
import "@fontsource/newsreader/400.css";
import "@fontsource/newsreader/500.css";
import "./learn/learn.css";
import { useEffect } from "react";
import { Stepper } from "./App";
import { CoursePage } from "./learn/CoursePage";
import { Home } from "./learn/Home";
import { LearnBar } from "./learn/LearnBar";
import { ScreenError } from "./learn/ScreenError";
import { SignIn } from "./learn/SignIn";
import { UnitPage } from "./learn/UnitPage";
import { useProgress } from "./learn/progress";
import { useRoute } from "./learn/router";
import { useSession } from "./learn/session";
import { installSpotlight } from "./learn/spotlight";
import { applyMotion, readMotion } from "./theme";

/** The screens by route (spec 040): Home, a course, a lesson, or the Stepper alone, all
 *  behind the sign-in (spec 043). */
export function Shell() {
  const route = useRoute();
  const [progress, update] = useProgress();
  const { session, enter, leave } = useSession();

  // Motion follows the remembered choice, or the system, from the first screen on (the
  // Stepper applies it too); then the cursor spotlight on cards and buttons, everywhere.
  useEffect(() => {
    applyMotion(readMotion(), false);
    return installSpotlight();
  }, []);

  useEffect(() => {
    document.title =
      route.name === "sandbox" ? "SQL Query Stepper, Stepwise" : "Stepwise: learn step by step";
  }, [route.name]);

  // A new screen starts at its top. The body is a statement: newer browsers return a
  // Promise from scrollTo, and an effect must return nothing or its cleanup function.
  // biome-ignore lint/correctness/useExhaustiveDependencies: scroll on every route change
  useEffect(() => {
    window.scrollTo(0, 0);
  }, [JSON.stringify(route)]);

  // One gate for the whole app, sandbox included (spec 043); nothing shows while it asks.
  if (session.state === "checking") return null;
  if (session.state === "out") {
    return (
      <div className="learn">
        <SignIn onSignIn={enter} />
      </div>
    );
  }
  if (route.name === "sandbox") return <Stepper />;
  return (
    <div className="learn">
      <LearnBar route={route} onSignOut={leave} />
      {/* Keyed by screen; a lesson's steps share one key, so its Stepper is kept between them. */}
      <ScreenError key={route.name === "unit" ? `unit:${route.unit}` : JSON.stringify(route)}>
        {route.name === "home" && <Home progress={progress} name={session.name} />}
        {route.name === "course" && (
          <CoursePage courseId={route.course} tab={route.tab} progress={progress} />
        )}
        {route.name === "unit" && (
          <UnitPage
            key={route.unit}
            unitId={route.unit}
            routeStep={route.step}
            progress={progress}
            update={update}
          />
        )}
      </ScreenError>
    </div>
  );
}

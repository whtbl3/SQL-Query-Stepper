import { useEffect, useRef, useState } from "react";
import { type ContentLang, useContentLang } from "../content/lang";
import { type Theme, applyTheme, currentTheme } from "../theme";
import { BrandLockup } from "./Brand";
import { Avatar, ChalkIcon, useRewards } from "./Dashboard";
import { untilDate, usePremium } from "./premium/Premium";
import { INTERVIEWS_ONLY, type Route, hrefOf } from "./router";

/** Sáng / tối: the choice is remembered; with none, the system's setting decides. */
function ThemeToggle() {
  const [theme, setTheme] = useState<Theme>(currentTheme);
  const next: Theme = theme === "dark" ? "light" : "dark";
  const label = next === "dark" ? "Switch to dark theme" : "Switch to light theme";
  return (
    <button
      type="button"
      className="theme-toggle"
      aria-label={label}
      title={label}
      onClick={() => {
        applyTheme(next, true);
        setTheme(next);
      }}
    >
      {theme === "dark" ? (
        <svg
          viewBox="0 0 20 20"
          aria-hidden="true"
          fill="none"
          stroke="currentColor"
          strokeWidth="1.6"
          strokeLinecap="round"
        >
          <circle cx="10" cy="10" r="3.6" />
          <path d="M10 2.5v2M10 15.5v2M2.5 10h2M15.5 10h2M4.7 4.7l1.4 1.4M13.9 13.9l1.4 1.4M4.7 15.3l1.4-1.4M13.9 6.1l1.4-1.4" />
        </svg>
      ) : (
        <svg
          viewBox="0 0 20 20"
          aria-hidden="true"
          fill="none"
          stroke="currentColor"
          strokeWidth="1.6"
          strokeLinecap="round"
          strokeLinejoin="round"
        >
          <path d="M16.5 11.6A6.6 6.6 0 0 1 8.4 3.5a6.6 6.6 0 1 0 8.1 8.1Z" />
        </svg>
      )}
    </button>
  );
}

/** Practice's two destinations, under one nav item. It closes on a click outside it and on
 *  Escape, which hands the focus back to the item. */
function PracticeMenu({ current }: { current: boolean }) {
  const ref = useRef<HTMLDetailsElement>(null);
  useEffect(() => {
    function outside(event: PointerEvent) {
      const menu = ref.current;
      if (menu?.open && !menu.contains(event.target as Node)) menu.open = false;
    }
    function onKey(event: KeyboardEvent) {
      const menu = ref.current;
      if (event.key !== "Escape" || !menu?.open) return;
      menu.open = false;
      menu.querySelector("summary")?.focus();
    }
    document.addEventListener("pointerdown", outside);
    document.addEventListener("keydown", onKey);
    return () => {
      document.removeEventListener("pointerdown", outside);
      document.removeEventListener("keydown", onKey);
    };
  }, []);
  return (
    <details className="practice-nav" ref={ref}>
      <summary aria-current={current ? "page" : undefined}>
        Practice
        <svg viewBox="0 0 12 12" width="12" height="12" aria-hidden="true">
          <path
            d="M2.5 4.5 6 8l3.5-3.5"
            fill="none"
            stroke="currentColor"
            strokeWidth="1.6"
            strokeLinecap="round"
            strokeLinejoin="round"
          />
        </svg>
      </summary>
      {/* A link here goes to a screen of the same page, so the menu closes itself. */}
      {/* biome-ignore lint/a11y/useKeyWithClickEvents: the links inside take the keys */}
      <div
        className="practice-menu"
        onClick={() => {
          if (ref.current) ref.current.open = false;
        }}
      >
        <a href={hrefOf({ name: "practice", area: "modeling" })}>
          <strong>Data modeling</strong>
          <small>Schemas and relationships</small>
        </a>
        <a href={hrefOf({ name: "practice", area: "interviews" })}>
          <strong>Interviews</strong>
          <small>SQL interview problems</small>
        </a>
        <a href={hrefOf({ name: "practice", area: "data-engineer" })}>
          <strong>Data Engineer</strong>
          <small>Batch, streaming and Spark, Junior to Senior</small>
        </a>
      </div>
    </details>
  );
}

/** The language lessons, quizzes, modeling briefs and titles are read in (spec 060), once for
 *  the whole site, beside the theme (2026-11-28; it was a switch on each lesson). Where a
 *  lesson has no text in the chosen language it shows the one it has. */
function ContentLangSwitch() {
  const [lang, setLang] = useContentLang();
  return (
    <fieldset className="lang-switch bar-lang">
      <legend className="visually-hidden">Content language</legend>
      {(["vi", "en"] as ContentLang[]).map((code) => (
        <button
          key={code}
          type="button"
          aria-pressed={lang === code}
          lang={code}
          title={code === "vi" ? "Tiếng Việt" : "English"}
          onClick={() => setLang(code)}
        >
          {code.toUpperCase()}
        </button>
      ))}
    </fieldset>
  );
}

/** The avatar at the bar's end (spec 065): a menu with who is signed in, their chalk, their
 *  profile and Sign out. It closes on a choice, Escape, a click elsewhere, or a new page. */
function AvatarMenu({
  name,
  current,
  route,
  onSignOut,
}: {
  name: string;
  current: boolean;
  route: Route;
  onSignOut: () => void;
}) {
  const menu = useRef<HTMLDetailsElement>(null);
  const rewards = useRewards();
  // biome-ignore lint/correctness/useExhaustiveDependencies: navigating closes the menu.
  useEffect(() => {
    if (menu.current) menu.current.open = false;
  }, [route]);
  useEffect(() => {
    const away = (event: MouseEvent) => {
      if (menu.current?.open && !menu.current.contains(event.target as Node))
        menu.current.open = false;
    };
    document.addEventListener("click", away);
    return () => document.removeEventListener("click", away);
  }, []);
  return (
    <details
      className="avatar-menu"
      ref={menu}
      onKeyDown={(event) => {
        if (event.key === "Escape" && menu.current) {
          menu.current.open = false;
          menu.current.querySelector("summary")?.focus();
        }
      }}
    >
      <summary aria-label={`Account: ${name}`} data-current={current || undefined}>
        <Avatar name={name} size={32} />
      </summary>
      <div className="avatar-panel">
        <div className="avatar-who">
          <Avatar name={name} size={40} />
          <span>
            <b>{name}</b>
            <span className="meta">
              <ChalkIcon size={13} />{" "}
              {rewards?.free ? "Opens everything" : `${rewards?.balance ?? 0} chalk`}
            </span>
          </span>
        </div>
        <a href={hrefOf({ name: "profile" })}>Profile</a>
        {!INTERVIEWS_ONLY && <a href={hrefOf({ name: "home" })}>My learning</a>}
        <button type="button" onClick={onSignOut}>
          Sign out
        </button>
      </div>
    </details>
  );
}

/** The floating pill bar of the learning screens (spec 042): the wordmark, the two
 *  destinations. Continuing lives on Home and the course page; motion lives with the Stepper. */
/** Premium in the bar (spec 063): the end date for an account that has it, else the way to
 *  the plans (where a code is redeemed too). */
function PremiumLink({ current }: { current: boolean }) {
  const state = usePremium();
  if (state && !state.enabled) return null;
  const label =
    state?.premium && state.until && !state.always
      ? `Premium · until ${untilDate(state.until)}`
      : state?.premium
        ? "Premium"
        : "Go Premium";
  return (
    <a
      className="premium-link"
      href={hrefOf({ name: "pricing" })}
      aria-current={current ? "page" : undefined}
      data-premium={state?.premium || undefined}
    >
      {label}
    </a>
  );
}

export function LearnBar({
  route,
  signedIn,
  homeLanding = false,
  onSignIn,
  onSignOut,
  name = null,
}: {
  route: Route;
  signedIn: boolean;
  /** Who is signed in, for the avatar (spec 065). */
  name?: string | null;
  homeLanding?: boolean;
  onSignIn: () => void;
  onSignOut: () => void;
}) {
  const compact =
    (route.name === "unit" || route.name === "draft-preview") && route.step === "practice";
  const mobileMenu = useRef<HTMLDetailsElement>(null);
  const premium = usePremium();
  // biome-ignore lint/correctness/useExhaustiveDependencies: navigating closes the menu while the bar stays mounted.
  useEffect(() => {
    if (mobileMenu.current) mobileMenu.current.open = false;
  }, [route]);
  return (
    <header
      className={`learn-bar ui${homeLanding ? " home-landing" : ""}${compact ? " compact-workspace" : ""}`}
    >
      <nav className="pill-nav" aria-label="Main">
        <a className="wordmark" href={hrefOf({ name: "home" })} aria-label="Chalkline, home">
          <BrandLockup height={28} />
        </a>
        {INTERVIEWS_ONLY ? (
          <>
            <a
              href={hrefOf({ name: "practice", area: "interviews" })}
              aria-current={
                route.name === "practice" && route.area === "interviews" ? "page" : undefined
              }
            >
              Interviews
            </a>
            <a
              href={hrefOf({ name: "practice", area: "modeling" })}
              aria-current={
                route.name === "practice" && route.area === "modeling" ? "page" : undefined
              }
            >
              Data modeling
            </a>
          </>
        ) : (
          <>
            <a
              href={homeLanding ? "#courses-title" : hrefOf({ name: "home" })}
              aria-current={route.name === "home" || route.name === "course" ? "page" : undefined}
            >
              {signedIn ? "My learning" : "Courses"}
            </a>
            <PracticeMenu current={route.name === "practice"} />
            <a href={hrefOf({ name: "sandbox" })}>Sandbox</a>
            <PremiumLink current={route.name === "pricing"} />
          </>
        )}
        <ContentLangSwitch />
        <ThemeToggle />
        {compact && (
          <details
            className="workspace-menu"
            ref={mobileMenu}
            onKeyDown={(event) => {
              if (event.key === "Escape" && mobileMenu.current) {
                mobileMenu.current.open = false;
                mobileMenu.current.querySelector("summary")?.focus();
              }
            }}
          >
            <summary>Menu</summary>
            <div>
              {(route.name === "unit" || route.name === "draft-preview") && (
                <>
                  <a href={hrefOf({ ...route, step: "learn" })}>View lesson</a>
                  <a href={hrefOf({ ...route, step: "quiz" })}>Xem quiz</a>
                </>
              )}
              <a href={hrefOf({ name: "home" })}>My learning</a>
              <a href={hrefOf({ name: "practice", area: "modeling" })}>Data modeling</a>
              <a href={hrefOf({ name: "practice", area: "interviews" })}>Interviews</a>
              <a href={hrefOf({ name: "practice", area: "data-engineer" })}>Data Engineer</a>
              <a href={hrefOf({ name: "sandbox" })}>Sandbox</a>
              {premium?.enabled !== false && <a href={hrefOf({ name: "pricing" })}>Premium</a>}
              {signedIn && <a href={hrefOf({ name: "profile" })}>Profile</a>}
              <button type="button" onClick={signedIn ? onSignOut : onSignIn}>
                {signedIn ? "Sign out" : "Sign in"}
              </button>
            </div>
          </details>
        )}
        {signedIn ? (
          <AvatarMenu
            name={name ?? ""}
            current={route.name === "profile"}
            route={route}
            onSignOut={onSignOut}
          />
        ) : (
          <button type="button" className="sign-out sign-in-link" onClick={onSignIn}>
            Sign in
          </button>
        )}
      </nav>
    </header>
  );
}

import { useEffect, useRef } from "react";
import { type ContentLang, useContentLang } from "../content/lang";
import { Avatar, ChalkIcon, useRewards } from "./Dashboard";
import { untilDate, usePremium } from "./premium/Premium";
import { INTERVIEWS_ONLY, type Route, hrefOf } from "./router";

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
  author = false,
  name,
  current,
  route,
  onSignOut,
}: {
  name: string;
  current: boolean;
  route: Route;
  author?: boolean;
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
        {author && <a href={hrefOf({ name: "author" })}>Tạo đề SQL</a>}
        {!INTERVIEWS_ONLY && <a href={hrefOf({ name: "home" })}>My learning</a>}
        <button type="button" onClick={onSignOut}>
          Sign out
        </button>
      </div>
    </details>
  );
}

/** Premium in the bar (spec 063): the end date for an account that has it, else the way to
 *  the plans (where a code is redeemed too). */
export function PremiumLink({ current }: { current: boolean }) {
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

export function AccountControls({
  route,
  name,
  author = false,
  onSignIn,
  onSignOut,
}: {
  route: Route;
  name: string | null;
  author?: boolean;
  onSignIn: () => void;
  onSignOut: () => void;
}) {
  return (
    <>
      <ContentLangSwitch />
      {name ? (
        <AvatarMenu
          name={name}
          current={route.name === "profile"}
          route={route}
          author={author}
          onSignOut={onSignOut}
        />
      ) : (
        <button type="button" className="shell-sign-in" onClick={onSignIn}>
          Sign in
        </button>
      )}
    </>
  );
}

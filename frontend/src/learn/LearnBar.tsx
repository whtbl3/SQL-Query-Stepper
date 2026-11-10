import { useEffect, useRef, useState } from "react";
import { type Theme, applyTheme, currentTheme } from "../theme";
import { BrandLockup } from "./Brand";
import { type Route, hrefOf } from "./router";

/** Sáng / tối: the choice is remembered; with none, the system's setting decides. */
function ThemeToggle() {
  const [theme, setTheme] = useState<Theme>(currentTheme);
  const next: Theme = theme === "dark" ? "light" : "dark";
  const label = next === "dark" ? "Chuyển sang giao diện tối" : "Chuyển sang giao diện sáng";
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
        Luyện tập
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
          <strong>Thiết kế dữ liệu</strong>
          <small>Thiết kế schema và quan hệ</small>
        </a>
        <a href={hrefOf({ name: "practice", area: "interviews" })}>
          <strong>Phỏng vấn</strong>
          <small>Lập trình, thiết kế hệ thống, gỡ lỗi</small>
        </a>
      </div>
    </details>
  );
}

/** The floating pill bar of the learning screens (spec 042): the wordmark, the two
 *  destinations. Continuing lives on Home and the course page; motion lives with the Stepper. */
export function LearnBar({
  route,
  signedIn,
  homeLanding = false,
  onSignIn,
  onSignOut,
}: {
  route: Route;
  signedIn: boolean;
  homeLanding?: boolean;
  onSignIn: () => void;
  onSignOut: () => void;
}) {
  return (
    <header className={`learn-bar ui${homeLanding ? " home-landing" : ""}`}>
      <nav className="pill-nav" aria-label="Chính">
        <a className="wordmark" href={hrefOf({ name: "home" })} aria-label="Chalkline, trang chủ">
          <BrandLockup height={28} />
        </a>
        <a
          href={homeLanding ? "#courses-title" : hrefOf({ name: "home" })}
          aria-current={
            !homeLanding && (route.name === "home" || route.name === "course") ? "page" : undefined
          }
        >
          {signedIn ? "Việc học của tôi" : "Khóa học"}
        </a>
        <PracticeMenu current={route.name === "practice"} />
        <a href={hrefOf({ name: "sandbox" })}>Sandbox</a>
        <ThemeToggle />
        {signedIn ? (
          <button type="button" className="sign-out" onClick={onSignOut}>
            Đăng xuất
          </button>
        ) : (
          <button type="button" className="sign-out sign-in-link" onClick={onSignIn}>
            Đăng nhập
          </button>
        )}
      </nav>
    </header>
  );
}

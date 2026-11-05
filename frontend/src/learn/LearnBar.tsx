import { useState } from "react";
import { applyGlow, readGlow } from "../theme";
import { BrandLockup } from "./Brand";
import { type Route, hrefOf } from "./router";

/** The cursor glow on Home, on or off (spec 042); where a theme switch would sit. Only
 *  Home has it: other screens do not glow. */
function GlowToggle() {
  const [on, setOn] = useState(readGlow);
  return (
    <button
      type="button"
      className={on ? "icon-btn effects on" : "icon-btn effects"}
      aria-pressed={on}
      aria-label="Hiệu ứng sáng"
      title={on ? "Hiệu ứng sáng đang bật: bấm để tắt" : "Hiệu ứng sáng đang tắt: bấm để bật"}
      onClick={() => {
        applyGlow(!on, true);
        setOn(!on);
      }}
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
export function LearnBar({
  route,
  signedIn,
  onSignIn,
  onSignOut,
}: {
  route: Route;
  signedIn: boolean;
  onSignIn: () => void;
  onSignOut: () => void;
}) {
  return (
    <header className="learn-bar ui">
      <nav className="pill-nav" aria-label="Chính">
        <a className="wordmark" href={hrefOf({ name: "home" })} aria-label="Stepwise, trang chủ">
          <BrandLockup height={22} />
        </a>
        <a
          href={hrefOf({ name: "home" })}
          aria-current={route.name === "home" || route.name === "course" ? "page" : undefined}
        >
          Khóa học
        </a>
        <a href={hrefOf({ name: "sandbox" })}>Sandbox</a>
        {route.name === "home" && <GlowToggle />}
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

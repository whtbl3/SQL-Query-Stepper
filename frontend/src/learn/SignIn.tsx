import { useEffect, useRef, useState } from "react";
import { googleSignInHref, googleSignInReady } from "../api";
import { useContentLang } from "../content/lang";
import { BrandMark } from "./Brand";
import "./sign-in.css";

/** Google-only sign-in modal/page: clean single action with Continue with Google.
 *  Asked for from the bar, it opens over the page as a dialog (closed by ×, Escape or a click
 *  outside); in front of a locked lesson it stands on its own. */
export function SignIn({
  reason = null,
  onCancel = null,
  googleFailed = false,
}: {
  reason?: string | null;
  /** Given, the box is a dialog over the page, and this closes it. */
  onCancel?: (() => void) | null;
  /** Google sent the learner back without a sign-in. */
  googleFailed?: boolean;
}) {
  const [lang] = useContentLang();
  const [google, setGoogle] = useState<boolean | null>(null);
  const googleBtnRef = useRef<HTMLAnchorElement>(null);

  useEffect(() => {
    let live = true;
    void googleSignInReady().then((ready) => {
      if (live) setGoogle(ready);
    });
    return () => {
      live = false;
    };
  }, []);

  // A dialog: focus the Google button, close on Escape, keep the page behind from scrolling.
  useEffect(() => {
    if (!onCancel) return;
    googleBtnRef.current?.focus();
    const key = (e: KeyboardEvent) => {
      if (e.key === "Escape") onCancel();
    };
    window.addEventListener("keydown", key);
    const overflow = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    return () => {
      window.removeEventListener("keydown", key);
      document.body.style.overflow = overflow;
    };
  }, [onCancel]);

  const title = lang === "vi" ? "Đăng nhập Chalkline" : "Sign in to Chalkline";
  const subtitle =
    reason ??
    (lang === "vi"
      ? "Đồng bộ tiến độ bài giải, sơ đồ Data Modeling, streak và chalk trên mọi thiết bị."
      : "Sync your solved problems, schema drafts, streak, and chalk across every device.");

  const box = (
    <section
      className="sign-in-box"
      aria-labelledby="sign-in-title"
      {...(onCancel ? { role: "dialog", "aria-modal": true } : {})}
    >
      {onCancel && (
        <button
          type="button"
          className="sign-in-close"
          aria-label={lang === "vi" ? "Đóng" : "Close"}
          onClick={onCancel}
        >
          <svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true">
            <path
              d="M6 6l12 12M18 6 6 18"
              fill="none"
              stroke="currentColor"
              strokeWidth="1.8"
              strokeLinecap="round"
            />
          </svg>
        </button>
      )}
      <div className="sign-in-brand">
        <BrandMark size={38} />
        <h1 id="sign-in-title">{title}</h1>
        <p className="sign-in-reason">{subtitle}</p>
      </div>

      {googleFailed && (
        <p className="sign-in-notice" role="alert">
          {lang === "vi"
            ? "Đăng nhập bằng Google chưa hoàn tất. Vui lòng thử lại."
            : "Google sign-in did not finish. Please try again."}
        </p>
      )}

      <a
        ref={googleBtnRef}
        className="sign-in-google"
        href={googleSignInHref(window.location.pathname + window.location.hash)}
      >
        <GoogleMark />
        <span>{lang === "vi" ? "Tiếp tục với Google" : "Continue with Google"}</span>
      </a>

      {google === false && (
        <p className="sign-in-fine">
          {lang === "vi"
            ? "Google OAuth chưa được cấu hình trên server local này."
            : "Google OAuth is not configured on this local server."}
        </p>
      )}
    </section>
  );

  if (!onCancel) return <main className="ui sign-in-page">{box}</main>;
  return (
    <div className="ui sign-in-backdrop">
      <button
        type="button"
        className="sign-in-scrim"
        tabIndex={-1}
        aria-hidden="true"
        onClick={onCancel}
      />
      {box}
    </div>
  );
}

/** Google's "G", in its own colours, as its sign-in guidelines ask. */
function GoogleMark() {
  return (
    <svg viewBox="0 0 48 48" width="18" height="18" aria-hidden="true">
      <path
        fill="#EA4335"
        d="M24 9.5c3.54 0 6.71 1.22 9.21 3.6l6.85-6.85C35.9 2.38 30.47 0 24 0 14.62 0 6.51 5.38 2.56 13.22l7.98 6.19C12.43 13.72 17.74 9.5 24 9.5z"
      />
      <path
        fill="#4285F4"
        d="M46.98 24.55c0-1.57-.15-3.09-.38-4.55H24v9.02h12.94c-.58 2.96-2.26 5.48-4.78 7.18l7.73 6c4.51-4.18 7.09-10.36 7.09-17.65z"
      />
      <path
        fill="#FBBC05"
        d="M10.53 28.59c-.48-1.45-.76-2.99-.76-4.59s.27-3.14.76-4.59l-7.98-6.19C.92 16.46 0 20.12 0 24c0 3.88.92 7.54 2.56 10.78l7.97-6.19z"
      />
      <path
        fill="#34A853"
        d="M24 48c6.48 0 11.93-2.13 15.89-5.81l-7.73-6c-2.15 1.45-4.92 2.3-8.16 2.3-6.26 0-11.57-4.22-13.47-9.91l-7.98 6.19C6.51 42.62 14.62 48 24 48z"
      />
    </svg>
  );
}

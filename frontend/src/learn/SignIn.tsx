import { type FormEvent, type ReactNode, useEffect, useState } from "react";
import { ApiError, googleSignInHref, googleSignInReady } from "../api";
import { BrandLockup, ChalkPlot } from "./Brand";
import "./sign-in.css";

const BOARD_LINE = [
  [0, 1],
  [3, 2],
  [5, 1],
  [8, 3],
  [11, 2],
  [14, 5],
] as const;

/** How this browser signed in last, so that way is marked "Last used". */
const LAST_KEY = "chalkline.last-sign-in";
function lastWay(): string | null {
  try {
    return localStorage.getItem(LAST_KEY);
  } catch {
    return null;
  }
}
function remember(way: "google" | "shared") {
  try {
    localStorage.setItem(LAST_KEY, way);
  } catch {
    /* Only the "Last used" mark is lost. */
  }
}

/** The sign-in screen (spec 043, spec 059, redesigned 2026-11-13): the green board with what
 *  Chalkline offers on one side; on the other, "Continue with Google" first, and the shared
 *  account's name and password folded below it (open when Google is not set up). */
export function SignIn({
  onSignIn,
  reason = null,
  onCancel = null,
  googleFailed = false,
}: {
  onSignIn: (name: string, password: string) => Promise<void>;
  reason?: string | null;
  onCancel?: (() => void) | null;
  /** Google sent the learner back without a sign-in. */
  googleFailed?: boolean;
}) {
  const [name, setName] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  // null while the server is asked whether Google is set up.
  const [google, setGoogle] = useState<boolean | null>(null);
  const [sharedOpen, setSharedOpen] = useState(false);
  const [last] = useState(lastWay);
  useEffect(() => {
    let live = true;
    void googleSignInReady().then((ready) => {
      if (!live) return;
      setGoogle(ready);
      if (!ready) setSharedOpen(true);
    });
    return () => {
      live = false;
    };
  }, []);

  async function submit(event: FormEvent) {
    event.preventDefault();
    setBusy(true);
    setError(null);
    try {
      await onSignIn(name, password);
      remember("shared");
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Could not reach the server. Try again.");
      setBusy(false);
    }
  }

  return (
    <main className="ui sign-in-page">
      <aside className="sign-in-side" aria-label="About Chalkline">
        <BrandLockup height={30} onDark />
        <div className="sign-in-pitch">
          <p className="sign-in-chip">Free to learn</p>
          <p className="sign-in-tagline">
            Learn data.
            <br />
            See how it <span>works.</span>
          </p>
          <ul className="sign-in-offers">
            <Offer icon={<CoursesIcon />} title="Courses">
              SQL from your first SELECT to window functions, with the table after every step.
            </Offer>
            <Offer icon={<PracticeIcon />} title="Practice">
              Interview problems and data modeling exercises, checked as you go.
            </Offer>
            <Offer icon={<SandboxIcon />} title="Sandbox">
              Load your own tables and watch a query run, clause by clause.
            </Offer>
          </ul>
        </div>
        <ChalkPlot points={BOARD_LINE} cell={34} lit={3} />
      </aside>

      <section className="sign-in-main" aria-labelledby="sign-in-title">
        <div className="sign-in-column">
          <h1 id="sign-in-title">Sign in to Chalkline</h1>
          <p className="sign-in-reason">
            {reason ??
              "Open the Intermediate and Advanced lessons and keep track of your learning."}
          </p>

          {googleFailed && (
            <p className="sign-in-notice" role="alert">
              Google sign-in did not finish. Try again.
            </p>
          )}

          {google && (
            <>
              <a
                className="sign-in-google"
                href={googleSignInHref(window.location.pathname + window.location.hash)}
                onClick={() => remember("google")}
              >
                <GoogleMark />
                <span>Continue with Google</span>
                {last === "google" && <span className="sign-in-last">Last used</span>}
              </a>
              <p className="sign-in-new">
                New here? Your account is made the first time you continue, and your progress goes
                with it to any device.
              </p>
            </>
          )}

          {google !== null && (
            <details
              className="sign-in-shared"
              open={sharedOpen}
              onToggle={(e) => setSharedOpen(e.currentTarget.open)}
            >
              {google && (
                <summary>
                  <span>Use the shared account</span>
                  {last === "shared" && <span className="sign-in-last">Last used</span>}
                </summary>
              )}
              <form onSubmit={submit} className="sign-in-form">
                <label className="field">
                  <span>Name</span>
                  <input
                    id="sign-in-name"
                    name="name"
                    autoComplete="username"
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                    required
                  />
                </label>
                <label className="field">
                  <span>Password</span>
                  <input
                    id="sign-in-password"
                    name="password"
                    type="password"
                    autoComplete="current-password"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    required
                  />
                </label>
                <p className="sign-in-error" role="alert">
                  {error}
                </p>
                <button type="submit" className="btn btn-primary btn-large" disabled={busy}>
                  {busy ? "Signing in" : "Sign in"}
                </button>
              </form>
              {google && (
                <p className="sign-in-fine">
                  The shared account keeps progress in this browser only.
                </p>
              )}
            </details>
          )}

          {onCancel && (
            <button type="button" className="btn btn-quiet sign-in-later" onClick={onCancel}>
              Later
            </button>
          )}
        </div>
      </section>
    </main>
  );
}

function Offer({ icon, title, children }: { icon: ReactNode; title: string; children: ReactNode }) {
  return (
    <li>
      <span className="sign-in-offer-icon" aria-hidden="true">
        {icon}
      </span>
      <span>
        <strong>{title}</strong>
        <span>{children}</span>
      </span>
    </li>
  );
}

const stroke = {
  fill: "none",
  stroke: "currentColor",
  strokeWidth: 1.6,
  strokeLinecap: "round",
  strokeLinejoin: "round",
} as const;

function CoursesIcon() {
  return (
    <svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" {...stroke}>
      <path d="M4 5.5A1.5 1.5 0 0 1 5.5 4H11v16H5.5A1.5 1.5 0 0 1 4 18.5z" />
      <path d="M20 5.5A1.5 1.5 0 0 0 18.5 4H13v16h5.5a1.5 1.5 0 0 0 1.5-1.5z" />
    </svg>
  );
}

function PracticeIcon() {
  return (
    <svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" {...stroke}>
      <rect x="4" y="4" width="16" height="16" rx="2" />
      <path d="m8.5 12.5 2.5 2.5 4.5-5.5" />
    </svg>
  );
}

function SandboxIcon() {
  return (
    <svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" {...stroke}>
      <rect x="3.5" y="4.5" width="17" height="15" rx="2" />
      <path d="m7.5 10 2.5 2-2.5 2M12.5 15h4" />
    </svg>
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

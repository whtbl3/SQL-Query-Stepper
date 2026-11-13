import { type FormEvent, useEffect, useState } from "react";
import { ApiError, googleSignInHref, googleSignInReady } from "../api";
import { BrandLockup, ChalkPlot } from "./Brand";

const BOARD_LINE = [
  [0, 1],
  [3, 2],
  [5, 1],
  [8, 3],
  [11, 2],
  [14, 5],
] as const;

/** The sign-in screen (spec 043, spec 059): "Continue with Google" when the server has it
 *  set up, then the shared account's name and password; why it is asked, and a way back
 *  when it was only offered. The green board beside the form carries the brand. */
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
  const [error, setError] = useState<string | null>(
    googleFailed ? "Google sign-in did not finish. Try again." : null,
  );
  const [busy, setBusy] = useState(false);
  const [google, setGoogle] = useState(false);
  useEffect(() => {
    let live = true;
    void googleSignInReady().then((ready) => {
      if (live) setGoogle(ready);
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
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Could not reach the server. Try again.");
      setBusy(false);
    }
  }

  return (
    <main className="ui page home sign-in">
      <section className="sign-in-card" aria-labelledby="sign-in-title">
        <div className="sign-in-board">
          <BrandLockup height={30} onDark />
          <p className="sign-in-tagline">
            Learn data.
            <br />
            See how it <span>works.</span>
          </p>
          <ChalkPlot points={BOARD_LINE} cell={34} lit={3} />
        </div>
        <div className="sign-in-panel">
          <h1 id="sign-in-title">Sign in to Chalkline</h1>
          <p className="sign-in-reason">
            {reason ??
              "Open the Intermediate and Advanced lessons and keep track of your learning."}
          </p>
          {google && (
            <>
              <a
                className="btn btn-large sign-in-google"
                href={googleSignInHref(window.location.pathname + window.location.hash)}
              >
                <GoogleMark />
                Continue with Google
              </a>
              <p className="sign-in-or">
                <span>or the shared account</span>
              </p>
            </>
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
            {onCancel && (
              <button type="button" className="btn btn-quiet" onClick={onCancel}>
                Later
              </button>
            )}
          </form>
        </div>
      </section>
    </main>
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

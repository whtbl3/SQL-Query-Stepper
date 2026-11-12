import { type FormEvent, useState } from "react";
import { ApiError } from "../api";
import { BrandLockup, ChalkPlot } from "./Brand";

const BOARD_LINE = [
  [0, 1],
  [3, 2],
  [5, 1],
  [8, 3],
  [11, 2],
  [14, 5],
] as const;

/** The sign-in screen (spec 043): one account, name and password; why it is asked, and a
 *  way back when it was only offered. The green board beside the form carries the brand. */
export function SignIn({
  onSignIn,
  reason = null,
  onCancel = null,
}: {
  onSignIn: (name: string, password: string) => Promise<void>;
  reason?: string | null;
  onCancel?: (() => void) | null;
}) {
  const [name, setName] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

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

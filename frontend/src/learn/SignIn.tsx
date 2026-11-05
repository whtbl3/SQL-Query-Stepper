import { type FormEvent, useState } from "react";
import { ApiError } from "../api";
import { BrandLockup } from "./Brand";

/** The sign-in screen (spec 043): one account, name and password, on the page's ground;
 *  why it is asked, and a way back when it was only offered. */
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
      setError(e instanceof ApiError ? e.message : "Không kết nối được tới máy chủ; thử lại nhé.");
      setBusy(false);
    }
  }

  return (
    <main className="ui page home sign-in">
      <section className="sign-in-card" aria-labelledby="sign-in-title">
        <p className="wordmark">
          <BrandLockup height={28} />
        </p>
        <h1 id="sign-in-title">Đăng nhập vào Stepwise</h1>
        {reason && <p className="sign-in-reason">{reason}</p>}
        <form onSubmit={submit} className="sign-in-form">
          <label className="field">
            <span>Tên</span>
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
            <span>Mật khẩu</span>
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
            {busy ? "Đang đăng nhập" : "Đăng nhập"}
          </button>
          {onCancel && (
            <button type="button" className="btn btn-quiet" onClick={onCancel}>
              Để sau
            </button>
          )}
        </form>
      </section>
    </main>
  );
}

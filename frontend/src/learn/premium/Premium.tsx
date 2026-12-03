import { type FormEvent, useEffect, useState } from "react";
import { googleSignInHref } from "../../api";
import { forgetLocks } from "../../content/index";
import { PageTitleRow } from "../PageActions";
import { hrefOf } from "../router";
import "./premium.css";

/** The viewer's Premium (spec 063), as GET /api/premium answers. */
export interface PremiumState {
  enabled: boolean;
  signed_in: boolean;
  personal: boolean;
  premium: boolean;
  always: boolean;
  until: string | null;
  offer: { price_vnd: number; months: number; places: number; left: number };
  /** Premium course levels by course ("sql": ["intermediate"…], "python": "all"). */
  courses?: Record<string, string[] | "all">;
}

/** Whether a course page (basic, intermediate, python-basic…) is Premium for this viewer. */
export function courseLocked(state: PremiumState | null | undefined, courseId: string): boolean {
  if (!state?.enabled || state.premium) return false;
  const [course, level] = courseId.startsWith("python-")
    ? ["python", courseId.slice("python-".length)]
    : ["sql", courseId];
  const levels = state.courses?.[course];
  return levels === "all" || (Array.isArray(levels) && levels.includes(level));
}

let shared: Promise<PremiumState | null> | null = null;
/** Asked once per page; a redeemed code reloads the page. */
export function fetchPremium(): Promise<PremiumState | null> {
  shared ??= fetch("/api/premium", { credentials: "same-origin" })
    .then((response) => (response.ok ? (response.json() as Promise<PremiumState>) : null))
    .catch(() => null);
  return shared;
}

export function usePremium(): PremiumState | null | undefined {
  const [state, setState] = useState<PremiumState | null | undefined>(undefined);
  useEffect(() => {
    let live = true;
    fetchPremium().then((found) => live && setState(found));
    return () => {
      live = false;
    };
  }, []);
  return state;
}

export const vnd = (amount: number) => `${amount.toLocaleString("vi-VN")}đ`;
export const untilDate = (iso: string) =>
  new Date(iso).toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric" });

/** Prices (spec 063): the monthly, three-month and yearly plans, for a person or a student. */
export const PLANS = [
  { months: 1, label: "1 month", person: 149_000, student: 89_000 },
  { months: 3, label: "3 months", person: 379_000, student: 229_000 },
  { months: 12, label: "12 months", person: 990_000, student: 590_000 },
] as const;

export const INCLUDED = [
  "SQL Intermediate and Advanced, 100 lessons",
  "The Python course, 63 lessons",
  "All data modeling exercises",
  "Advanced and popular interview problems, in PostgreSQL, SQLite, pandas or PySpark",
  "Code suggestions in the interview workspace",
];

export function Crown() {
  return (
    <svg className="pm-crown" viewBox="0 0 24 24" aria-hidden="true">
      <path d="M3 8l4.5 4L12 5l4.5 7L21 8l-2 11H5L3 8z" />
    </svg>
  );
}

/** Redeem a gift code; on success the page reloads, so everything asks again with Premium. */
export function RedeemForm({ state }: { state: PremiumState | null | undefined }) {
  const [code, setCode] = useState("");
  const [busy, setBusy] = useState(false);
  const [note, setNote] = useState<{ ok: boolean; text: string } | null>(null);
  if (state && !state.personal) {
    const next = `${location.pathname}${location.hash}`;
    return (
      <p className="pm-signin">
        <a className="btn btn-small" href={googleSignInHref(next)}>
          Sign in with Google
        </a>{" "}
        to redeem a code.
      </p>
    );
  }
  async function submit(event: FormEvent) {
    event.preventDefault();
    if (!code.trim() || busy) return;
    setBusy(true);
    setNote(null);
    try {
      const response = await fetch("/api/premium/redeem", {
        method: "POST",
        credentials: "same-origin",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ code: code.trim() }),
      });
      const body = await response.json().catch(() => ({}));
      if (!response.ok) {
        setNote({ ok: false, text: body?.detail?.message ?? "The code could not be redeemed." });
        return;
      }
      setNote({ ok: true, text: `Premium until ${untilDate(body.until)}. Opening it…` });
      forgetLocks();
      shared = null;
      setTimeout(() => location.reload(), 900);
    } finally {
      setBusy(false);
    }
  }
  return (
    <form className="pm-redeem" onSubmit={submit}>
      <label className="visually-hidden" htmlFor="pm-code">
        Gift code
      </label>
      <input
        id="pm-code"
        value={code}
        onChange={(event) => setCode(event.target.value)}
        placeholder="CHALK-XXXX-XXXX-XXXX"
        autoComplete="off"
        spellCheck={false}
        maxLength={64}
      />
      <button type="submit" className="btn btn-primary btn-small" disabled={busy || !code.trim()}>
        {busy ? "Checking…" : "Redeem"}
      </button>
      {note && <output className={note.ok ? "pm-note ok" : "pm-note"}>{note.text}</output>}
    </form>
  );
}

/** In front of a Premium lesson, exercise or problem the viewer cannot open (spec 063). */
export function PremiumGate({ what = "lesson" }: { what?: string }) {
  const state = usePremium();
  const offer = state?.offer;
  return (
    <section className="pm-gate" aria-labelledby="pm-gate-title">
      <Crown />
      <p className="pm-eyebrow">Chalkline Premium</p>
      <h2 id="pm-gate-title">This {what} is part of Premium</h2>
      <ul className="pm-list">
        {INCLUDED.map((item) => (
          <li key={item}>{item}</li>
        ))}
      </ul>
      <p className="pm-price">
        From <strong>{vnd(PLANS[0].person)}</strong> a month
        {offer && offer.left > 0 && (
          <>
            {" · "}early supporters <strong>{vnd(offer.price_vnd)}</strong> for {offer.months}{" "}
            months ({offer.left} of {offer.places} places left)
          </>
        )}
      </p>
      <div className="pm-actions">
        <a className="btn btn-primary" href={hrefOf({ name: "pricing" })}>
          See plans
        </a>
      </div>
      <div className="pm-redeem-box">
        <p className="pm-redeem-title">Have a gift code?</p>
        <RedeemForm state={state} />
      </div>
    </section>
  );
}

/** The pricing page (spec 063): Free and Premium, the early-supporter offer, Redeem. Paying
 *  arrives with spec 064. */
export function PricingPage() {
  const state = usePremium();
  const [student, setStudent] = useState(false);
  const offer = state?.offer;
  return (
    <main className="ui page pm-page">
      <header className="pm-head">
        <PageTitleRow>
          <h1>Learn free, go Premium when you are ready</h1>
        </PageTitleRow>
        <p>Start with the free part. Upgrade for the whole path to data interviews.</p>
      </header>
      {state?.premium && !state.always && state.until && (
        <output className="pm-have">You have Premium until {untilDate(state.until)}.</output>
      )}
      <div className="pm-plans">
        <article className="pm-card">
          <h2>Free</h2>
          <p className="pm-amount">0đ</p>
          <ul className="pm-list">
            <li>SQL Basic, 50 lessons</li>
            <li>Sandbox and query steps</li>
            <li>Over 100 interview problems on every engine</li>
          </ul>
          <a className="btn" href={hrefOf({ name: "home" })}>
            Start learning
          </a>
        </article>
        <article className="pm-card pm-premium">
          <h2>
            <Crown /> Premium
          </h2>
          <fieldset className="pm-toggle">
            <legend className="visually-hidden">Who pays</legend>
            <button type="button" aria-pressed={!student} onClick={() => setStudent(false)}>
              Personal
            </button>
            <button type="button" aria-pressed={student} onClick={() => setStudent(true)}>
              Student
            </button>
          </fieldset>
          <ul className="pm-rows">
            {PLANS.map((plan) => {
              const price = student ? plan.student : plan.person;
              return (
                <li key={plan.months}>
                  <span>{plan.label}</span>
                  <span className="pm-per">
                    {vnd(Math.round(price / plan.months / 1000) * 1000)}/month
                  </span>
                  <strong>{vnd(price)}</strong>
                </li>
              );
            })}
          </ul>
          {offer && offer.left > 0 && (
            <p className="pm-offer">
              Early supporters: <strong>{vnd(offer.price_vnd)}</strong> for {offer.months} months ·{" "}
              {offer.left} of {offer.places} places left
            </p>
          )}
          <ul className="pm-list">
            {INCLUDED.map((item) => (
              <li key={item}>{item}</li>
            ))}
          </ul>
          <button type="button" className="btn btn-primary" disabled>
            Payment coming soon
          </button>
          <div className="pm-redeem-box">
            <p className="pm-redeem-title">Have a gift code?</p>
            <RedeemForm state={state} />
          </div>
        </article>
      </div>
    </main>
  );
}

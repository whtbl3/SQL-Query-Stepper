import { useState } from "react";
import { PageTitleRow } from "../PageActions";
import { hrefOf } from "../router";
import { Crown, INCLUDED, PLANS, RedeemForm, untilDate, usePremium, vnd } from "./Premium";

/** The pricing page (spec 063): Free and Premium, the early-supporter offer, Redeem.
 *  Lives in its own module so lazy-loading it never overlaps static imports of Premium.tsx. */
export default function PricingPage() {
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

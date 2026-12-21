import { useState } from "react";
import { useContentLang } from "../../content/lang";
import { parseRoute } from "../router";
import {
  matchScenarioStep,
  readActiveScenario,
  rememberActiveScenario,
  rememberScenarioStage,
} from "../scenarios/scenarioContext";
import { Hints, LEVEL_CLASS, Notes } from "./Notes";
import { type QuestionLayout, WorkspaceMeta } from "./Question";
import { CASE_LAYOUT } from "./caseLayout";
import { Rich, type SysItem, type Text, type Verdict, check, pick } from "./content";
import { UI } from "./strings";

/** A Senior design case (spec 067): the requirements, then one decision at a time, as in an
 *  interview. Nothing is graded until the whole case is submitted; then each decision shows
 *  why, and the hidden rubric shows what each was worth. */
export function CaseQuestion({
  item,
  index,
  onRight,
  layout = "list",
}: {
  item: SysItem;
  index: number;
  onRight: (id: string) => void;
  layout?: QuestionLayout;
}) {
  const [lang] = useContentLang();
  const t = UI[lang];
  const p = (text: Text | undefined) => pick(text, lang);
  const steps = item.caseSteps ?? [];
  const [answers, setAnswers] = useState<number[][]>(() => steps.map(() => []));
  const [at, setAt] = useState(0);
  // The furthest decision reached: any decision up to it can be reopened before submitting.
  const [reached, setReached] = useState(0);
  const go = (s: number) => {
    setAt(s);
    setReached((r) => Math.max(r, s));
  };
  const [verdict, setVerdict] = useState<Verdict | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(false);

  const toggle = (step: number, option: number) =>
    setAnswers((list) =>
      list.map((chosen, i) => {
        if (i !== step) return chosen;
        if (steps[step].kind === "single") return [option];
        return chosen.includes(option) ? chosen.filter((c) => c !== option) : [...chosen, option];
      }),
    );

  async function submit() {
    setBusy(true);
    setError(false);
    try {
      const result = await check(item.id, { answers });
      setVerdict(result);
      // The review starts at the first decision.
      setAt(0);
      if (result.correct) onRight(item.id);
    } catch {
      setError(true);
    } finally {
      setBusy(false);
    }
  }

  function reset() {
    setVerdict(null);
    setAnswers(steps.map(() => []));
    setAt(0);
    setReached(0);
  }

  const rubric = verdict?.answer.steps ?? [];
  const total = verdict ? Math.round(verdict.score * 100) : 0;
  const shown = verdict ? steps.length : at + 1;

  const className = `sys-q sys-case${verdict ? (verdict.correct ? " is-right" : " is-partly") : ""}`;
  const parts = {
    head: (
      <>
        <header className="sys-q-head">
          <span className="sys-q-no">{String(index + 1).padStart(2, "0")}</span>
          <span className="sys-q-kind">{t.case}</span>
          <span className={`sys-q-level ${LEVEL_CLASS[item.level]}`}>{item.level}</span>
          <span className="sys-q-min">
            {item.minutes} {t.min}
          </span>
        </header>
      </>
    ),
    prompt: (
      <>
        <div id={`${item.id}-title`}>
          <Rich text={p(item.prompt)} className="sys-q-prompt" />
        </div>
      </>
    ),
    reqs: (
      <>
        {item.requirements && (
          <table className="sys-reqs">
            <caption>{t.requirements}</caption>
            <tbody>
              {item.requirements.map(([label, value]) => (
                <tr key={p(label)}>
                  <th scope="row">{p(label)}</th>
                  <td>{p(value)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </>
    ),
    hints: <>{!verdict && <Hints hints={item.hints} lang={lang} />}</>,
    steps: (
      <>
        <ol className="sys-case-steps">
          {steps.slice(0, shown).map((step, s) => {
            const current = !verdict && s === at;
            const right = rubric[s]?.correct ?? [];
            return (
              <li
                key={p(step.prompt)}
                id={`${item.id}-step-${s}`}
                className={current || verdict ? "is-current" : undefined}
              >
                <p className="sys-case-step-head">
                  <span>{t.stepOf(s + 1, steps.length)}</span>
                  {verdict && rubric[s] && (
                    <span className="sys-case-points">
                      {verdict.points?.[s] ?? 0}/{rubric[s].points}
                    </span>
                  )}
                </p>
                <Rich text={p(step.prompt)} className="sys-q-prompt" />
                <p className="sys-case-hint">{step.kind === "single" ? t.single : t.multi}</p>
                <ul className="sys-options">
                  {step.options.map((option, i) => {
                    const picked = answers[s].includes(i);
                    const isRight = right.includes(i);
                    const missed = Boolean(verdict) && isRight && !picked && step.kind !== "single";
                    return (
                      <li key={p(option)}>
                        <button
                          type="button"
                          className={`sys-option${picked ? " is-picked" : ""}${verdict ? (isRight ? " is-answer" : picked ? " is-miss" : "") : ""}${missed ? " is-missed" : ""}`}
                          aria-pressed={picked}
                          disabled={!current}
                          onClick={() => toggle(s, i)}
                        >
                          <span className="sys-letter">{String.fromCharCode(65 + i)}</span>
                          <Rich text={p(option)} className="sys-option-text" />
                        </button>
                        {verdict && rubric[s] && (
                          <div className={`sys-why${isRight ? " is-answer" : ""}`}>
                            {picked && <span className="sys-why-pick">{t.yourPick}</span>}
                            {missed && <span className="sys-why-pick is-missed">{t.missed}</span>}
                            <Rich text={p(rubric[s].why[i])} />
                          </div>
                        )}
                      </li>
                    );
                  })}
                </ul>
                {current && (
                  <div className="sys-actions">
                    {s < steps.length - 1 ? (
                      <button
                        type="button"
                        className="sys-submit"
                        disabled={answers[s].length === 0}
                        onClick={() => go(s + 1)}
                      >
                        {t.next}
                      </button>
                    ) : (
                      <button
                        type="button"
                        className="sys-submit"
                        disabled={answers[s].length === 0 || busy}
                        onClick={submit}
                      >
                        {t.submitCase}
                      </button>
                    )}
                    {error && <span className="sys-note">{t.failed}</span>}
                  </div>
                )}
              </li>
            );
          })}
        </ol>
      </>
    ),
    explained: (
      <>
        {verdict && (
          <div className="sys-explained" aria-live="polite">
            <p className={`sys-verdict ${verdict.correct ? "is-right" : "is-partly"}`}>
              <strong>{verdict.correct ? t.pass : t.fail}</strong>
              <span>{total}/100</span>
              <small className="sys-note">{t.passAt}</small>
              {verdict.earned && (
                <span className="sys-earned">
                  {t.earned(verdict.earned.xp, verdict.earned.chalk)}
                </span>
              )}
            </p>
            <section>
              <h4>{t.rubric}</h4>
              <table className="sys-rubric">
                <tbody>
                  {rubric.map((r, s) => (
                    <tr key={p(r.criterion)}>
                      <th scope="row">{p(r.criterion)}</th>
                      <td>
                        <span
                          className="sys-rubric-bar"
                          style={{ width: `${(100 * (verdict.points?.[s] ?? 0)) / r.points}%` }}
                        />
                      </td>
                      <td className="sys-rubric-pts">
                        {verdict.points?.[s] ?? 0}/{r.points}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </section>
            <Notes answer={verdict.answer} lang={lang} />
            <button type="button" className="sys-again" onClick={reset}>
              {t.again}
            </button>
          </div>
        )}
      </>
    ),
  };

  if (layout === "workspace") {
    // The owner's concept (2026-12-04): the case on one card. The systems and a stepper of
    // named decisions on top; the context and requirements on the left, the decision being
    // made on the right; hints and "Continue" in the footer. Once graded, the stepper shows
    // each decision's points and opens its reasoning.
    const shape = CASE_LAYOUT[item.id];
    const name = (s: number) =>
      shape?.steps[s] ? p(shape.steps[s]) : t.stepOf(s + 1, steps.length);
    const step = steps[at];
    const right = rubric[at]?.correct ?? [];
    const last = at === steps.length - 1;
    const scenarioNext =
      typeof window !== "undefined"
        ? matchScenarioStep(
            parseRoute(window.location.hash, window.location.pathname),
            readActiveScenario(),
          )
        : null;
    return (
      <article className={`${className} sys-ws sys-cw`} aria-labelledby={`${item.id}-title`}>
        <header className="sys-cw-head">
          <div>
            <WorkspaceMeta item={item} label={t.case} min={t.min} />
            <h1 className="sys-ws-title" id={`${item.id}-title`}>
              {p(item.title)}
            </h1>
          </div>
          {shape && <p className="sys-cw-metric">{p(shape.metric)}</p>}
        </header>
        {shape && (
          <ol className={`sys-cw-systems${shape.flow ? " is-flow" : ""}`} aria-label="Systems">
            {shape.systems.map((system) => (
              <li key={system}>{system}</li>
            ))}
          </ol>
        )}
        <ol className="sys-cw-stepper" aria-label={t.decisionsMap}>
          {steps.map((one, s) => {
            const answered = answers[s].length > 0;
            const state =
              s === at
                ? "is-current"
                : verdict
                  ? "is-graded"
                  : answered
                    ? "is-answered"
                    : "is-ahead";
            const open = Boolean(verdict) || s <= reached;
            const points = verdict?.points?.[s] ?? 0;
            const full = rubric[s]?.points ?? 0;
            return (
              <li key={p(one.prompt)} className={state}>
                <button
                  type="button"
                  disabled={!open}
                  aria-current={s === at ? "step" : undefined}
                  onClick={() => setAt(s)}
                >
                  <span
                    className={`sys-cw-dot${verdict ? (points >= full ? " is-full" : points > 0 ? " is-part" : " is-none") : ""}`}
                  >
                    {verdict ? points : answered && s !== at ? "✓" : s + 1}
                  </span>
                  <span className="sys-cw-name">{name(s)}</span>
                </button>
              </li>
            );
          })}
        </ol>
        {verdict && (
          <p className={`sys-cw-result ${verdict.correct ? "is-right" : "is-partly"}`}>
            <strong>{verdict.correct ? t.pass : t.fail}</strong>
            <span>{total}/100</span>
            <small>{t.passAt}</small>
            {verdict.earned && (
              <span className="sys-earned">
                {t.earned(verdict.earned.xp, verdict.earned.chalk)}
              </span>
            )}
          </p>
        )}
        <div className="sys-cw-body">
          <aside className="sys-cw-brief">
            <h4>{t.context}</h4>
            <Rich text={p(item.prompt)} className="sys-cw-prompt" />
            {item.requirements && (
              <>
                <h4>{t.requirements}</h4>
                <dl className="sys-cw-reqs">
                  {item.requirements.map(([label, value]) => (
                    <div key={p(label)}>
                      <dt>{p(label)}</dt>
                      <dd>{p(value)}</dd>
                    </div>
                  ))}
                </dl>
              </>
            )}
            {parts.explained}
          </aside>
          {step && (
            <section className="sys-cw-decision" key={at} aria-live="polite">
              <p className="sys-cw-kicker">
                {t.stepOf(at + 1, steps.length)}
                <span>{step.kind === "single" ? t.single : t.multi}</span>
                {verdict && rubric[at] && (
                  <span className="sys-cw-points">
                    {verdict.points?.[at] ?? 0}/{rubric[at].points}
                  </span>
                )}
              </p>
              <Rich text={p(step.prompt)} className="sys-cw-question" />
              <ul className="sys-options">
                {step.options.map((option, i) => {
                  const picked = answers[at].includes(i);
                  const isRight = right.includes(i);
                  const missed = Boolean(verdict) && isRight && !picked && step.kind !== "single";
                  return (
                    <li key={p(option)}>
                      <button
                        type="button"
                        className={`sys-option${picked ? " is-picked" : ""}${verdict ? (isRight ? " is-answer" : picked ? " is-miss" : "") : ""}${missed ? " is-missed" : ""}`}
                        aria-pressed={picked}
                        disabled={Boolean(verdict)}
                        onClick={() => toggle(at, i)}
                      >
                        <span
                          className={`sys-cw-mark${step.kind === "single" ? "" : " is-box"}`}
                          aria-hidden="true"
                        />
                        <Rich text={p(option)} className="sys-option-text" />
                      </button>
                      {verdict && rubric[at] && (
                        <div className={`sys-why${isRight ? " is-answer" : ""}`}>
                          {picked && <span className="sys-why-pick">{t.yourPick}</span>}
                          {missed && <span className="sys-why-pick is-missed">{t.missed}</span>}
                          <Rich text={p(rubric[at].why[i])} />
                        </div>
                      )}
                    </li>
                  );
                })}
              </ul>
            </section>
          )}
        </div>
        <footer className="sys-cw-foot">
          {verdict ? (
            <>
              <button type="button" className="sys-cw-link" onClick={reset}>
                {t.again}
              </button>
              {!last ? (
                <button type="button" className="sys-submit" onClick={() => setAt(at + 1)}>
                  {name(at + 1)} →
                </button>
              ) : (
                scenarioNext && (
                  <a
                    className="sys-submit"
                    href={scenarioNext.nextHref}
                    onClick={() => {
                      rememberActiveScenario(scenarioNext.scenario.id);
                      if (scenarioNext.nextStage)
                        rememberScenarioStage(scenarioNext.scenario.id, scenarioNext.nextStage);
                    }}
                  >
                    {scenarioNext.nextLabel[lang]}
                  </a>
                )
              )}
            </>
          ) : (
            <>
              {parts.hints}
              {at > 0 && (
                <button type="button" className="sys-cw-link" onClick={() => setAt(at - 1)}>
                  ← {t.back}
                </button>
              )}
              {error && <span className="sys-note">{t.failed}</span>}
              {last ? (
                <button
                  type="button"
                  className="sys-submit"
                  disabled={answers.some((x) => x.length === 0) || busy}
                  onClick={submit}
                >
                  {t.submitCase}
                </button>
              ) : (
                <button
                  type="button"
                  className="sys-submit"
                  disabled={answers[at].length === 0}
                  onClick={() => go(at + 1)}
                >
                  {t.proceed} →
                </button>
              )}
            </>
          )}
        </footer>
      </article>
    );
  }

  return (
    <article className={className} aria-labelledby={`${item.id}-title`}>
      {parts.head}
      {parts.prompt}
      {parts.reqs}
      {parts.hints}
      {parts.steps}
      {parts.explained}
    </article>
  );
}

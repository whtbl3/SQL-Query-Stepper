import { useState } from "react";
import { useContentLang } from "../../content/lang";
import { Hints, LEVEL_CLASS, Notes } from "./Notes";
import { type QuestionLayout, WorkspaceMeta } from "./Question";
import { Rich, type SysItem, type Text, type Verdict, check, pick } from "./content";
import { UI } from "./strings";

/** A decision's prompt as one plain line, for the case map. */
const plain = (text: string) => text.replace(/\*\*|`/g, "").split("\n")[0];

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
                    return (
                      <li key={p(option)}>
                        <button
                          type="button"
                          className={`sys-option${picked ? " is-picked" : ""}${verdict ? (isRight ? " is-answer" : picked ? " is-miss" : "") : ""}`}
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
    // The brief stays on the left with a map of the decisions; the right shows only the
    // decision being made, and every decision with its reasoning once the case is graded.
    const one = verdict ? null : steps[at];
    // On a narrow screen the answer sits below the map: bring it into view.
    const open_ = (s: number) => {
      setAt(s);
      const pane = document.getElementById(`${item.id}-answer`);
      if (pane && pane.getBoundingClientRect().top > window.innerHeight * 0.6)
        pane.scrollIntoView({ behavior: "smooth", block: "start" });
    };
    return (
      <article className={`${className} sys-ws`} aria-labelledby={`${item.id}-title`}>
        <div className="sys-ws-brief">
          <WorkspaceMeta item={item} label={t.case} min={t.min} />
          <h1 className="sys-ws-title">{p(item.title)}</h1>
          {parts.prompt}
          {parts.reqs}
          <nav className="sys-case-map" aria-label={t.decisionsMap}>
            <h4>{t.decisionsMap}</h4>
            <ol>
              {steps.map((step, s) => {
                const state = verdict
                  ? "is-graded"
                  : s === at
                    ? "is-current"
                    : answers[s].length > 0
                      ? "is-answered"
                      : "is-ahead";
                const open = verdict || s <= reached;
                return (
                  <li key={p(step.prompt)} className={state}>
                    <button
                      type="button"
                      disabled={!open}
                      aria-current={!verdict && s === at ? "step" : undefined}
                      onClick={() =>
                        verdict
                          ? document
                              .getElementById(`${item.id}-step-${s}`)
                              ?.scrollIntoView({ behavior: "smooth", block: "start" })
                          : open_(s)
                      }
                    >
                      <span className="sys-case-map-no">{s + 1}</span>
                      <span className="sys-case-map-text">{plain(p(step.prompt))}</span>
                      <span className="sys-case-map-state">
                        {verdict && rubric[s]
                          ? `${verdict.points?.[s] ?? 0}/${rubric[s].points}`
                          : answers[s].length > 0
                            ? "✓"
                            : ""}
                      </span>
                    </button>
                  </li>
                );
              })}
            </ol>
          </nav>
          {parts.explained}
        </div>
        <div className="sys-ws-answer" id={`${item.id}-answer`}>
          {one ? (
            <section className="sys-case-one" key={at}>
              <p className="sys-case-step-head">
                <span>{t.stepOf(at + 1, steps.length)}</span>
              </p>
              <Rich text={p(one.prompt)} className="sys-q-prompt" />
              <p className="sys-case-hint">{one.kind === "single" ? t.single : t.multi}</p>
              <ul className="sys-options">
                {one.options.map((option, i) => {
                  const picked = answers[at].includes(i);
                  return (
                    <li key={p(option)}>
                      <button
                        type="button"
                        className={`sys-option${picked ? " is-picked" : ""}`}
                        aria-pressed={picked}
                        onClick={() => toggle(at, i)}
                      >
                        <span className="sys-letter">{String.fromCharCode(65 + i)}</span>
                        <Rich text={p(option)} className="sys-option-text" />
                      </button>
                    </li>
                  );
                })}
              </ul>
              <div className="sys-actions">
                {at > 0 && (
                  <button type="button" className="sys-back" onClick={() => setAt(at - 1)}>
                    {t.back}
                  </button>
                )}
                {at < steps.length - 1 ? (
                  <button
                    type="button"
                    className="sys-submit"
                    disabled={answers[at].length === 0}
                    onClick={() => go(at + 1)}
                  >
                    {t.next}
                  </button>
                ) : (
                  <button
                    type="button"
                    className="sys-submit"
                    disabled={answers.some((a) => a.length === 0) || busy}
                    onClick={submit}
                  >
                    {t.submitCase}
                  </button>
                )}
                {error && <span className="sys-note">{t.failed}</span>}
              </div>
              {parts.hints}
            </section>
          ) : (
            <>
              <h3>{t.decisions}</h3>
              {parts.steps}
            </>
          )}
        </div>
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

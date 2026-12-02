import { useState } from "react";
import { useContentLang } from "../../content/lang";
import { Hints, LEVEL_CLASS, Notes } from "./Notes";
import { Rich, type SysItem, type Text, type Verdict, check, pick } from "./content";
import { UI } from "./strings";

/** A Senior design case (spec 067): the requirements, then one decision at a time, as in an
 *  interview. Nothing is graded until the whole case is submitted; then each decision shows
 *  why, and the hidden rubric shows what each was worth. */
export function CaseQuestion({
  item,
  index,
  onRight,
}: {
  item: SysItem;
  index: number;
  onRight: (id: string) => void;
}) {
  const [lang] = useContentLang();
  const t = UI[lang];
  const p = (text: Text | undefined) => pick(text, lang);
  const steps = item.caseSteps ?? [];
  const [answers, setAnswers] = useState<number[][]>(() => steps.map(() => []));
  const [at, setAt] = useState(0);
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
  }

  const rubric = verdict?.answer.steps ?? [];
  const total = verdict ? Math.round(verdict.score * 100) : 0;
  const shown = verdict ? steps.length : at + 1;

  return (
    <article
      className={`sys-q sys-case${verdict ? (verdict.correct ? " is-right" : " is-partly") : ""}`}
      aria-labelledby={`${item.id}-title`}
    >
      <header className="sys-q-head">
        <span className="sys-q-no">{String(index + 1).padStart(2, "0")}</span>
        <span className="sys-q-kind">{t.case}</span>
        <span className={`sys-q-level ${LEVEL_CLASS[item.level]}`}>{item.level}</span>
        <span className="sys-q-min">
          {item.minutes} {t.min}
        </span>
      </header>
      <div id={`${item.id}-title`}>
        <Rich text={p(item.prompt)} className="sys-q-prompt" />
      </div>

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

      {!verdict && <Hints hints={item.hints} lang={lang} />}

      <ol className="sys-case-steps">
        {steps.slice(0, shown).map((step, s) => {
          const current = !verdict && s === at;
          const right = rubric[s]?.correct ?? [];
          return (
            <li key={p(step.prompt)} className={current || verdict ? "is-current" : undefined}>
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
                      onClick={() => setAt(s + 1)}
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
    </article>
  );
}

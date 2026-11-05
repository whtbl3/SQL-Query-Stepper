import { useState } from "react";
import { Inline } from "./bits";
import type { ResultQuestion } from "./lesson";

/** A typed answer and the expected one, compared as the learner would mean them: case,
 *  spaces and thousands separators aside, and numbers by value. */
export function sameAnswer(given: string, expected: string): boolean {
  const norm = (s: string) => s.trim().toLowerCase().replace(/\s+/g, " ").replace(/`/g, "");
  const number = (s: string) => {
    const t = norm(s).replace(/[\s.,](?=\d{3}\b)/g, "");
    return /^-?\d+(\.\d+)?$/.test(t) ? Number(t) : null;
  };
  const a = number(given);
  const b = number(expected);
  if (a !== null && b !== null) return a === b;
  return norm(given) === norm(expected);
}

/** Questions about an exercise's result (2026-11-05), shown once its query is right: read
 *  the result beside, then type a value or pick an option. `onDone` once all are right. */
export function ResultQuestions({
  questions,
  done,
  onDone,
}: { questions: ResultQuestion[]; done: boolean; onDone: () => void }) {
  const [given, setGiven] = useState<(string | number | null)[]>(questions.map(() => null));
  const [checked, setChecked] = useState(false);
  const right = (q: ResultQuestion, g: string | number | null) =>
    q.fill !== undefined ? typeof g === "string" && sameAnswer(g, q.fill) : g === q.answer;
  const all = questions.every((q, i) => right(q, given[i]));
  return (
    <form
      className="result-questions"
      onSubmit={(e) => {
        e.preventDefault();
        setChecked(true);
        if (all) onDone();
      }}
    >
      <h3>{questions.length > 1 ? "Questions about the result" : "A question about the result"}</h3>
      <p className="meta">Read the result in the Stepper, then answer.</p>
      {questions.map((q, i) => {
        const ok = (checked || done) && (done || right(q, given[i]));
        const wrong = checked && !done && !right(q, given[i]);
        const set = (v: string | number) => {
          setChecked(false);
          setGiven(given.map((g, j) => (j === i ? v : g)));
        };
        return (
          <fieldset
            key={q.question}
            className={`result-question${ok ? " is-right" : ""}${wrong ? " is-wrong" : ""}`}
          >
            <legend>
              <Inline text={q.question} />
            </legend>
            {q.fill !== undefined ? (
              <input
                type="text"
                aria-label="Your answer"
                value={done ? q.fill : typeof given[i] === "string" ? (given[i] as string) : ""}
                disabled={done}
                onChange={(e) => set(e.target.value)}
              />
            ) : (
              <div className="options">
                {q.options?.map((option, k) => (
                  <label
                    // biome-ignore lint/suspicious/noArrayIndexKey: options keep their place
                    key={k}
                    className={(done ? k === q.answer : given[i] === k) ? "chosen" : undefined}
                  >
                    <input
                      type="radio"
                      name={`result-question-${i}`}
                      checked={done ? k === q.answer : given[i] === k}
                      disabled={done}
                      onChange={() => set(k)}
                    />
                    <span>
                      <Inline text={option} />
                    </span>
                  </label>
                ))}
              </div>
            )}
            {wrong && <p className="hint-line">Not quite: look at the result again.</p>}
          </fieldset>
        );
      })}
      {!done && (
        <div className="quiz-actions">
          <button
            type="submit"
            className="btn btn-primary"
            disabled={given.some((g) => g === null || g === "")}
          >
            Check my answers
          </button>
        </div>
      )}
    </form>
  );
}

import { useState } from "react";
import type { Cell, Step } from "./api";
import { stepKeyword } from "./clause";
import type { Answer, Question, Verdict } from "./predict";
import { previousInScope } from "./stepSummary";

const show = (v: Cell): string =>
  v === null ? "NULL" : Array.isArray(v) ? `[${v.map(show).join(", ")}]` : String(v);

interface Props {
  steps: Step[];
  current: number;
  question: Question;
  onAnswer: (answer: Answer) => void;
}

/** The question that hides a step's result in Predict mode (spec 027). */
export function PredictCard({ steps, current, question, onAnswer }: Props) {
  const step = steps[current];
  const keyword = stepKeyword(step);
  const [kept, setKept] = useState(() => new Set(question.kind === "keep" ? question.rows : []));
  const [count, setCount] = useState("");
  const [first, setFirst] = useState<number | null>(null);

  const ask =
    question.kind === "keep"
      ? `Which rows does ${keyword} keep? Untick the rows you think it removes.`
      : question.kind === "first"
        ? `Which row does ${keyword} put first? Pick it.`
        : question.what === "groups"
          ? `How many groups does ${keyword} make?`
          : question.what === "kept"
            ? `How many rows does ${keyword} keep?`
            : `How many rows does the ${keyword} make?`;
  const ready =
    question.kind === "keep" ||
    (question.kind === "first" && first !== null) ||
    (question.kind === "count" && /^\d+$/.test(count.trim()));
  const submit = () => {
    if (!ready) return;
    if (question.kind === "keep") onAnswer({ kind: "keep", kept });
    else if (question.kind === "first" && first !== null) onAnswer({ kind: "first", row: first });
    else onAnswer({ kind: "count", value: Number(count.trim()) });
  };

  // The rows to answer on: this step's rows for ticking, the step before for the rest
  // (and a join's other table).
  const before =
    question.kind === "first" ? steps[question.previous] : previousInScope(steps, current);
  const right = step.kind === "join" ? step.detail?.right : undefined;
  const table = question.kind === "keep" ? step : before;
  // Rows the step before removed do not go on (their numbers stay those of that step).
  const shown = table
    ? table.rows
        .map((_, r) => r)
        .filter((r) => question.kind === "keep" || table.row_status[r] !== "removed")
    : [];
  const toggle = (r: number) =>
    setKept((was) => {
      const next = new Set(was);
      if (next.has(r)) next.delete(r);
      else next.add(r);
      return next;
    });

  return (
    <div className="predict">
      <p className="predict-ask">{ask}</p>
      {question.kind === "count" && (
        <input
          className="predict-count"
          type="number"
          min={0}
          inputMode="numeric"
          aria-label="Your answer"
          value={count}
          onChange={(e) => setCount(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter") submit();
          }}
          // biome-ignore lint/a11y/noAutofocus: the question is what the step asks for now
          autoFocus
        />
      )}
      <div className="predict-actions">
        <button type="button" className="primary" disabled={!ready} onClick={submit}>
          Check
        </button>
        <button type="button" className="link" onClick={() => onAnswer({ kind: "skip" })}>
          Show me
        </button>
      </div>
      {table && (
        <div className="predict-table">
          {question.kind !== "keep" && (
            <p className="hint">
              {shown.length} rows go into {keyword}:
            </p>
          )}
          <table className="data">
            <thead>
              <tr>
                <th className="rownum">#</th>
                {table.columns.map((c) => (
                  <th key={c}>{breakable(c)}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {shown.map((r) => {
                const row = table.rows[r];
                const on =
                  question.kind === "keep" ? kept.has(r) : question.kind === "first" && first === r;
                const choose =
                  question.kind === "keep"
                    ? () => toggle(r)
                    : question.kind === "first"
                      ? () => setFirst(r)
                      : undefined;
                return (
                  // The row's checkbox / radio is the keyboard way; the row is a bigger target.
                  // biome-ignore lint/a11y/useKeyWithClickEvents: see above
                  <tr
                    key={r}
                    className={
                      [
                        choose ? "choosable" : "",
                        on ? "picked" : "",
                        question.kind === "keep" && !on ? "unticked" : "",
                      ]
                        .filter(Boolean)
                        .join(" ") || undefined
                    }
                    onClick={choose}
                  >
                    {/* The answer control shares the row number's cell. */}
                    <td className={question.kind === "count" ? "rownum" : "rownum predict-pick"}>
                      {question.kind !== "count" && (
                        <input
                          type={question.kind === "keep" ? "checkbox" : "radio"}
                          name="predict-first"
                          checked={on}
                          aria-label={`Row ${r + 1}`}
                          onChange={choose}
                          onClick={(e) => e.stopPropagation()}
                        />
                      )}
                      {r + 1}
                    </td>
                    {row.map((v, c) => (
                      // Columns are fixed per table; the index is their id.
                      // biome-ignore lint/suspicious/noArrayIndexKey: see above
                      <td key={c} className={v === null ? "null" : undefined}>
                        {show(v)}
                      </td>
                    ))}
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}
      {right && (
        <div className="predict-table">
          <p className="hint">joined with {right.rows.length} rows:</p>
          <table className="data">
            <thead>
              <tr>
                <th className="rownum">#</th>
                {right.columns.map((c) => (
                  <th key={c}>{breakable(c)}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {right.rows.map((row, r) => (
                // biome-ignore lint/suspicious/noArrayIndexKey: rows have no id; stable per step
                <tr key={r}>
                  <td className="rownum">{r + 1}</td>
                  {row.map((v, c) => (
                    // biome-ignore lint/suspicious/noArrayIndexKey: columns are fixed per table
                    <td key={c} className={v === null ? "null" : undefined}>
                      {show(v)}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

/** A column name that may wrap only after "." or "_" (o.customer_id → o. customer_ id). */
function breakable(name: string) {
  return name.split(/(?<=[._])/).map((part, i) => (
    // biome-ignore lint/suspicious/noArrayIndexKey: the parts of one fixed name
    <span key={i}>
      {i > 0 && <wbr />}
      {part}
    </span>
  ));
}

/** After the answer: how it went, above the revealed step. */
export function PredictVerdict({ verdict }: { verdict: Verdict }) {
  return (
    <output className={verdict.right ? "predict-verdict right" : "predict-verdict wrong"}>
      {verdict.text}
    </output>
  );
}

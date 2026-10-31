import type { CSSProperties } from "react";
import type { QueryMeaning, Step } from "./api";
import { clauseOf } from "./clause";

/** Text with `pieces of SQL` in backticks, the pieces shown as code. */
export function Words({ text }: { text: string }) {
  const parts = text.split(/`([^`]*)`/);
  return (
    <>
      {parts.map((part, i) =>
        // Odd parts are the SQL between backticks; the text is fixed, so is its order.
        // biome-ignore lint/suspicious/noArrayIndexKey: see above
        i % 2 ? <code key={i}>{part}</code> : <span key={i}>{part}</span>,
      )}
    </>
  );
}

interface Props {
  meaning: QueryMeaning | null;
  steps: Step[];
  current: number;
  /** The text in the editor is not the one that ran. */
  stale: boolean;
  onSelect: (step: number) => void;
  /** Pointing at a sentence (null: none) lights the SQL of the steps it tells. */
  onPoint: (steps: number[] | null) => void;
}

/** What the query means, in plain words: its purpose (or, for shapes the rules do not
 *  know, a summary), then the steps told in order (specs 028, 030). */
export function Meaning({ meaning, steps, current, stale, onSelect, onPoint }: Props) {
  if (!meaning) return null;
  const told = meaning.steps ?? [];
  return (
    <section className={stale ? "meaning stale" : "meaning"} aria-label="What the query means">
      <h2>
        Purpose
        {stale && (
          <span className="meaning-stale">for the query that ran; run again to update</span>
        )}
      </h2>
      <p className="meaning-summary">
        <Words text={meaning.purpose ?? meaning.summary} />
      </p>
      {told.length > 0 && <h2>Steps</h2>}
      <ol className="meaning-steps">
        {told.map((item) => {
          const first = item.steps[0] ?? 0;
          const here = item.steps.includes(current);
          return (
            <li
              key={item.text}
              className={here ? "current" : undefined}
              style={
                {
                  "--clause": `var(${clauseOf(steps[first]?.kind ?? "").colorVar})`,
                } as CSSProperties
              }
            >
              <button
                type="button"
                onClick={() => onSelect(first)}
                onMouseEnter={() => onPoint(item.steps)}
                onMouseLeave={() => onPoint(null)}
                onFocus={() => onPoint(item.steps)}
                onBlur={() => onPoint(null)}
                title={`Steps ${item.steps.map((i) => i + 1).join(", ")}`}
              >
                <span className="meaning-number">{first + 1}</span>
                <span className="meaning-text">
                  <Words text={item.text} />
                </span>
              </button>
            </li>
          );
        })}
      </ol>
    </section>
  );
}

import { type CSSProperties, useState } from "react";
import type { QueryMeaning, Step } from "./api";
import { clauseOf, stepKeyword } from "./clause";
import { useMedia } from "./theme";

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
  /** Pointing at a step's sentence (null: none) lights its part of the SQL. */
  onPoint: (step: number | null) => void;
}

/** What the query means, in plain words (specs 028, 030): its purpose (or what it
 *  returns), what each CTE holds, then one sentence per step in run order. */
export function Meaning({ meaning, steps, current, stale, onSelect, onPoint }: Props) {
  const said = steps.flatMap((step, i) => (step.meaning ? [i] : []));
  // On narrow screens the steps' sentences fold away, so the steps come sooner (spec 032).
  const narrow = useMedia("(max-width: 999px)");
  const [unfolded, setUnfolded] = useState(false);
  const listed = !narrow || unfolded;
  if (!meaning && said.length === 0) return null;
  return (
    <section className={stale ? "meaning stale" : "meaning"} aria-label="What the query means">
      <h2>
        Purpose
        {stale && (
          <span className="meaning-stale">for the query that ran; run again to update</span>
        )}
      </h2>
      {meaning && (
        <p className="meaning-summary">
          {/* What the query is for (spec 030), or what it returns for shapes the rules do
              not know. */}
          <Words text={meaning.purpose ?? meaning.summary} />
        </p>
      )}
      {meaning?.parts.map((part) => (
        <p key={part.name} className="meaning-part">
          <code className="meaning-name">{part.name}</code> <Words text={part.text} />
        </p>
      ))}
      {narrow && said.length > 0 && (
        <button
          type="button"
          className="link meaning-fold"
          aria-expanded={unfolded}
          onClick={() => setUnfolded(!unfolded)}
        >
          {unfolded ? "Hide the steps" : `What each step does (${said.length})`}
        </button>
      )}
      <ol className="meaning-steps" hidden={!listed}>
        {said.map((i) => (
          <li
            key={i}
            className={i === current ? "current" : undefined}
            style={{ "--clause": `var(${clauseOf(steps[i].kind).colorVar})` } as CSSProperties}
          >
            <button
              type="button"
              onClick={() => onSelect(i)}
              onMouseEnter={() => onPoint(i)}
              onMouseLeave={() => onPoint(null)}
              onFocus={() => onPoint(i)}
              onBlur={() => onPoint(null)}
            >
              <span className="meaning-number">{i + 1}</span>
              <span className="meaning-text">
                <span className="meaning-keyword">{stepKeyword(steps[i])}</span>{" "}
                <Words text={steps[i].meaning ?? ""} />
              </span>
            </button>
          </li>
        ))}
      </ol>
    </section>
  );
}

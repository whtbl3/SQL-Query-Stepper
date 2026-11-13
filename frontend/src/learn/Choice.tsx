import { useState } from "react";
import type { ChoiceFields } from "../content/contract";
import { sqlSpans } from "./SqlCode";
import { Ticks } from "./bits";

/** What a learner sends for a choice activity: the picked options, or each pair. */
export type ChoiceAnswer = { optionIds: string[] } | { matches: Record<string, string> };

/** The right column's order to start from: as the author listed it. */
export function startingAnswer(activity: { type: string } & ChoiceFields): ChoiceAnswer {
  if (activity.type === "matching")
    return {
      matches: pairsOf(
        activity,
        (activity.right ?? []).map((item) => item.id),
      ),
    };
  return { optionIds: [] };
}

function pairsOf(activity: ChoiceFields, order: string[]): Record<string, string> {
  return Object.fromEntries((activity.left ?? []).map((item, i) => [item.id, order[i]]));
}

export function answerIsComplete(answer: ChoiceAnswer): boolean {
  return "matches" in answer
    ? Object.values(answer.matches).every(Boolean)
    : answer.optionIds.length > 0;
}

/** The inputs of one choice activity: radio buttons for one answer, checkboxes for several,
 *  or two columns to pair (Hyperskill's way: the left column stays, the right one is put in
 *  order by dragging an item, or with its arrows from the keyboard). */
export function ChoiceInput({
  activity,
  answer,
  onChange,
  disabled,
  name,
}: {
  activity: { type: string } & ChoiceFields;
  answer: ChoiceAnswer;
  onChange: (answer: ChoiceAnswer) => void;
  disabled: boolean;
  name: string;
}) {
  if (activity.type === "matching" && "matches" in answer)
    return (
      <MatchingInput activity={activity} answer={answer} onChange={onChange} disabled={disabled} />
    );
  const picked = "optionIds" in answer ? answer.optionIds : [];
  const many = activity.type === "multiple_select";
  return (
    <fieldset className="options" disabled={disabled}>
      <legend className="visually-hidden">
        {many ? "Pick one or more options" : "Pick one option"}
      </legend>
      {many && <p className="choice-help">Pick every correct option.</p>}
      {activity.options.map((option) => (
        <label key={option.id} className={picked.includes(option.id) ? "chosen" : ""}>
          <input
            type={many ? "checkbox" : "radio"}
            name={name}
            checked={picked.includes(option.id)}
            onChange={(event) =>
              onChange({
                optionIds: many
                  ? event.target.checked
                    ? [...picked, option.id]
                    : picked.filter((id) => id !== option.id)
                  : [option.id],
              })
            }
          />
          <span>
            <Ticks text={option.text} />
          </span>
        </label>
      ))}
    </fieldset>
  );
}

function MatchingInput({
  activity,
  answer,
  onChange,
  disabled,
}: {
  activity: ChoiceFields;
  answer: { matches: Record<string, string> };
  onChange: (answer: ChoiceAnswer) => void;
  disabled: boolean;
}) {
  const left = activity.left ?? [];
  const right = activity.right ?? [];
  const byId = new Map(right.map((item) => [item.id, item]));
  // The right column in its current order: the paired items first, the spare ones after.
  const paired = left.map((item) => answer.matches[item.id]);
  const order = [...paired, ...right.map((item) => item.id).filter((id) => !paired.includes(id))];
  const [dragging, setDragging] = useState<number | null>(null);
  const move = (from: number, to: number) => {
    if (to < 0 || to >= order.length || from === to) return;
    const next = [...order];
    const [item] = next.splice(from, 1);
    next.splice(to, 0, item);
    onChange({ matches: pairsOf(activity, next) });
  };
  return (
    <div className="matching" aria-disabled={disabled || undefined}>
      <p className="choice-help">
        Drag the items on the right (or use the arrows) to match the left column.
      </p>
      <ol className="matching-rows">
        {order.map((id, i) => {
          const item = byId.get(id);
          const pair = left[i];
          return (
            <li key={id} className={pair ? "matching-row" : "matching-row spare"}>
              <span className="matching-left">{pair ? pair.text : "Unused"}</span>
              <span className="matching-link" aria-hidden="true">
                {pair ? "—" : ""}
              </span>
              <div
                className={dragging === i ? "matching-right dragging" : "matching-right"}
                draggable={!disabled}
                onDragStart={(event) => {
                  setDragging(i);
                  event.dataTransfer.effectAllowed = "move";
                }}
                onDragEnd={() => setDragging(null)}
                onDragOver={(event) => {
                  if (dragging !== null) event.preventDefault();
                }}
                onDrop={(event) => {
                  event.preventDefault();
                  if (dragging !== null) move(dragging, i);
                  setDragging(null);
                }}
              >
                <span className="matching-grip" aria-hidden="true">
                  ⋮⋮
                </span>
                <span className="matching-text">{item?.text}</span>
                <span className="matching-moves">
                  <button
                    type="button"
                    disabled={disabled || i === 0}
                    aria-label={`Move “${item?.text}” up`}
                    onClick={() => move(i, i - 1)}
                  >
                    ↑
                  </button>
                  <button
                    type="button"
                    disabled={disabled || i === order.length - 1}
                    aria-label={`Move “${item?.text}” down`}
                    onClick={() => move(i, i + 1)}
                  >
                    ↓
                  </button>
                </span>
              </div>
            </li>
          );
        })}
      </ol>
    </div>
  );
}

/** The prompt of a choice activity, with its SQL when it has one. */
export function ChoicePrompt({ activity }: { activity: ChoiceFields }) {
  return (
    <>
      <p className="question">
        <Ticks text={activity.prompt} />
      </p>
      {activity.sql && (
        <pre className="quiz-sql">
          <code>{sqlSpans(activity.sql)}</code>
        </pre>
      )}
    </>
  );
}

/** Hints shown one at a time, on request; never the answer. */
export function ChoiceHints({ hints }: { hints: string[] }) {
  const [shown, setShown] = useState(0);
  if (hints.length === 0) return null;
  return (
    <div className="choice-hints">
      {hints.slice(0, shown).map((hint, i) => (
        <p key={hint} className="hint-line">
          {hints.length > 1 ? `Hint ${i + 1}: ` : "Hint: "}
          {hint}
        </p>
      ))}
      {shown < hints.length && (
        <button
          type="button"
          className="btn btn-quiet btn-small"
          onClick={() => setShown(shown + 1)}
        >
          {shown === 0 ? "Show hint" : "Next hint"}
        </button>
      )}
    </div>
  );
}

export function toSubmission(answer: ChoiceAnswer) {
  return "matches" in answer ? { matches: answer.matches } : { optionIds: answer.optionIds };
}

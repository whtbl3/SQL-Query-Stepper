import type { ReactNode } from "react";

/** "Bối cảnh: …" and "Nhiệm vụ: …" lines read as labelled parts of the brief. */
const SQL_WORDS = new Set(
  "SELECT FROM WHERE AND OR NOT IN BETWEEN LIKE ILIKE IS NULL AS DISTINCT ORDER BY GROUP HAVING LIMIT OFFSET ASC DESC JOIN LEFT RIGHT INNER ON COUNT SUM AVG MIN MAX COALESCE CASE WHEN THEN ELSE END".split(
    " ",
  ),
);
/** Text with quoted values, SQL words written in capitals and the given names set as code. */
function marked(text: string, names: ReadonlySet<string>, key: string): ReactNode[] {
  return text.split(/('[^']*'|[A-Za-z_][A-Za-z0-9_]*)/).map((part, i) =>
    /^'.*'$/.test(part) || names.has(part) || SQL_WORDS.has(part) ? (
      // biome-ignore lint/suspicious/noArrayIndexKey: a fixed split of one sentence
      <code key={`${key}.${i}`}>{part}</code>
    ) : (
      part
    ),
  );
}

const NO_NAMES: ReadonlySet<string> = new Set();

/** The brief's text with what is SQL set as code, as in the answer's explanation: the tables
 *  and columns the exercise reads, quoted values, and SQL words written in capitals.
 *  A brief that marks its names in backticks (the English briefs, spec 060, where a table or
 *  column such as customers or name is also an everyday word) has only those set as code,
 *  besides quoted values and SQL words, on every line. */
function codeIn(text: string, names: ReadonlySet<string>, ticked: boolean): ReactNode[] {
  if (!ticked) return marked(text, names, "t");
  return text.split(/(`[^`]+`)/).flatMap((part, i): ReactNode[] =>
    /^`.+`$/.test(part)
      ? // biome-ignore lint/suspicious/noArrayIndexKey: a fixed split of one sentence
        [<code key={`m${i}`}>{part.slice(1, -1)}</code>]
      : marked(part, NO_NAMES, `p${i}`),
  );
}

export function Instructions({ text, names }: { text: string; names: ReadonlySet<string> }) {
  const ticked = text.includes("`");
  return (
    <div className="exercise-instructions">
      {text
        .split("\n")
        .filter((line) => line.trim())
        .map((line) => {
          const m = /^([^:]{2,20}):\s*(.*)$/.exec(line);
          return m ? (
            <p key={line}>
              <strong className="exercise-label">{m[1]}:</strong> {codeIn(m[2], names, ticked)}
            </p>
          ) : (
            <p key={line}>{codeIn(line, names, ticked)}</p>
          );
        })}
    </div>
  );
}

/** One line of a brief written with its names in backticks, set as code. */
export function Coded({ text }: { text: string }) {
  return <>{codeIn(text, NO_NAMES, true)}</>;
}

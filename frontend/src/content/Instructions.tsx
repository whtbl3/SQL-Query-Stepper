/** "Bối cảnh: …" and "Nhiệm vụ: …" lines read as labelled parts of the brief. */
const SQL_WORDS = new Set(
  "SELECT FROM WHERE AND OR NOT IN BETWEEN LIKE ILIKE IS NULL AS DISTINCT ORDER BY GROUP HAVING LIMIT OFFSET ASC DESC JOIN LEFT RIGHT INNER ON COUNT SUM AVG MIN MAX COALESCE CASE WHEN THEN ELSE END".split(
    " ",
  ),
);
/** The brief's text with what is SQL set as code, as in the answer's explanation: the tables
 *  and columns the exercise reads, quoted values, and SQL words written in capitals. */
function codeIn(text: string, names: ReadonlySet<string>) {
  return text.split(/('[^']*'|[A-Za-z_][A-Za-z0-9_]*)/).map((part, i) =>
    /^'.*'$/.test(part) || names.has(part) || SQL_WORDS.has(part) ? (
      // biome-ignore lint/suspicious/noArrayIndexKey: a fixed split of one sentence
      <code key={i}>{part}</code>
    ) : (
      part
    ),
  );
}
export function Instructions({ text, names }: { text: string; names: ReadonlySet<string> }) {
  return (
    <div className="exercise-instructions">
      {text
        .split("\n")
        .filter((line) => line.trim())
        .map((line) => {
          const m = /^([^:]{2,20}):\s*(.*)$/.exec(line);
          return m ? (
            <p key={line}>
              <strong className="exercise-label">{m[1]}:</strong> {codeIn(m[2], names)}
            </p>
          ) : (
            <p key={line}>{codeIn(line, names)}</p>
          );
        })}
    </div>
  );
}

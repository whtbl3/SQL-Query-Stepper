import type { AggregateUse } from "./api";
import { describeUse } from "./groupOutline";

/** "→ dept_avg, diff_from_avg, HAVING": where a computed column is used by the query.
 *  Output columns are mono chips so an alias is not read as a table; the full wording is
 *  in the tooltip and the accessible label. */
export function UsesLine({ uses }: { uses: AggregateUse[] | undefined }) {
  if (!uses?.length) return null;
  const full = `used in ${uses.map(describeUse).join(", ")}`;
  return (
    <span className="uses" title={full} aria-label={full}>
      →{" "}
      {uses.map((u, k) => (
        <span key={`${u.kind}-${u.name}`}>
          {k > 0 && ", "}
          {u.kind === "column" ? <code className="use-column">{u.name}</code> : u.name}
        </span>
      ))}
    </span>
  );
}

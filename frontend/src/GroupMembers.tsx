import type { Cell } from "./api";
import { formatCell } from "./format";

interface Props {
  columns: string[];
  members: { row: number; values: Cell[] }[];
}

/** The rows of the previous step that make up one group. */
export function GroupMembers({ columns, members }: Props) {
  if (members.length === 0) {
    return <p className="hint">No rows are in this group.</p>;
  }
  return (
    <table className="members">
      <caption>
        {members.length} {members.length === 1 ? "row" : "rows"} from the previous step
      </caption>
      <thead>
        <tr>
          <th scope="col">#</th>
          {columns.map((c, i) => (
            // biome-ignore lint/suspicious/noArrayIndexKey: columns may repeat a name
            <th key={i} scope="col">
              {c}
            </th>
          ))}
        </tr>
      </thead>
      <tbody>
        {members.map((m) => (
          <tr key={m.row}>
            <td className="rownum">{m.row}</td>
            {m.values.map((v, i) => (
              // biome-ignore lint/suspicious/noArrayIndexKey: cells follow column order
              <td key={i} className={v === null ? "null-text" : undefined}>
                {formatCell(v)}
              </td>
            ))}
          </tr>
        ))}
      </tbody>
    </table>
  );
}

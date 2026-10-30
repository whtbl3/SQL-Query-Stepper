import type { Cell, RowStatus } from "./api";
import { formatCell } from "./format";

interface Props {
  columns: string[];
  rows: Cell[][];
  types?: string[];
  rowStatus?: RowStatus[];
}

export function DataTable({ columns, rows, types, rowStatus }: Props) {
  return (
    <table>
      <thead>
        <tr>
          {columns.map((c, i) => (
            // Columns may repeat a name (SELECT a, a); position is the identity.
            // biome-ignore lint/suspicious/noArrayIndexKey: see above
            <th key={i}>
              {c}
              {types && <span className="type">{types[i]}</span>}
            </th>
          ))}
        </tr>
      </thead>
      <tbody>
        {rows.map((row, r) => (
          // Rows have no stable id in the API yet; order is stable per table.
          // biome-ignore lint/suspicious/noArrayIndexKey: see above
          <tr key={r} className={rowStatus?.[r] ?? ""}>
            {row.map((cell, c) => (
              // biome-ignore lint/suspicious/noArrayIndexKey: cells follow column order
              <td key={c} className={cell === null ? "null" : ""}>
                {formatCell(cell)}
              </td>
            ))}
          </tr>
        ))}
      </tbody>
    </table>
  );
}

import type { Cell, RowStatus } from "./api";
import { formatCell, isNumericColumn } from "./format";

interface Props {
  columns: string[];
  rows: Cell[][];
  types?: string[];
  rowStatus?: RowStatus[];
}

function CellView({ value }: { value: Cell }) {
  if (value === null) return <span className="null">NULL</span>;
  return <>{formatCell(value)}</>;
}

export function DataTable({ columns, rows, types, rowStatus }: Props) {
  // Numeric columns align right as a whole (header and NULLs too), so digits line up.
  const numeric = columns.map((_, i) => isNumericColumn(rows, i, types?.[i]));
  const cellClass = (value: Cell, column: number) =>
    numeric[column] ? "num" : typeof value === "boolean" ? "bool" : undefined;

  return (
    <table className="data">
      <thead>
        <tr>
          <th className="rownum" scope="col">
            #
          </th>
          {columns.map((c, i) => (
            // Columns may repeat a name (SELECT a, a); position is the identity.
            // biome-ignore lint/suspicious/noArrayIndexKey: see above
            <th key={i} scope="col" className={numeric[i] ? "num" : undefined}>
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
          <tr key={r} className={rowStatus ? `status-${rowStatus[r]}` : undefined}>
            <td className="rownum">{r + 1}</td>
            {row.map((cell, c) => (
              // biome-ignore lint/suspicious/noArrayIndexKey: cells follow column order
              <td key={c} className={cellClass(cell, c)}>
                <CellView value={cell} />
              </td>
            ))}
          </tr>
        ))}
      </tbody>
    </table>
  );
}

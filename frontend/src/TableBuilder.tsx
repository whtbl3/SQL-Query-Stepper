import { type ClipboardEvent, type KeyboardEvent, useRef, useState } from "react";
import {
  type ColumnType,
  type Grid,
  TYPE_NAMES,
  cellValue,
  gridPayload,
  gridProblems,
  inferType,
  splitPaste,
} from "./gridTypes";

const SHORT: Record<Exclude<ColumnType, "auto">, string> = {
  integer: "123",
  decimal: "1.5",
  text: "Abc",
  date: "date",
  timestamp: "time",
  boolean: "T/F",
};

const blankRow = (width: number) => Array.from({ length: width }, () => "");

function starting(): Grid {
  return {
    name: "",
    columns: ["column_1", "column_2", "column_3"].map((name) => ({ name, type: "auto" })),
    rows: [blankRow(3), blankRow(3), blankRow(3)],
  };
}

interface Props {
  onAdd: (payload: ReturnType<typeof gridPayload>) => Promise<boolean>;
}

/** A table typed in a small spreadsheet (spec 033): a name, columns with a name and a type
 *  ("Auto" shows what it will become), cells; empty cells are NULL. */
export function TableBuilder({ onAdd }: Props) {
  const [grid, setGrid] = useState<Grid>(starting);
  const [tried, setTried] = useState(false);
  const body = useRef<HTMLTableSectionElement>(null);
  const problems = gridProblems(grid);
  const width = grid.columns.length;
  const filled = grid.rows.some((row) => row.some((c) => c.trim() !== ""));
  const ok =
    problems.table === null &&
    problems.columns.every((p) => p === null) &&
    problems.cells.size === 0;

  const update = (change: (g: Grid) => Grid) => setGrid((g) => change(structuredClone(g)));
  const setCell = (r: number, c: number, value: string) =>
    update((g) => {
      g.rows[r][c] = value;
      return g;
    });
  const focusCell = (r: number, c: number) =>
    requestAnimationFrame(() =>
      body.current?.querySelector<HTMLInputElement>(`[data-cell="${r}:${c}"]`)?.focus(),
    );

  function addColumn() {
    update((g) => {
      g.columns.push({ name: `column_${g.columns.length + 1}`, type: "auto" });
      for (const row of g.rows) row.push("");
      return g;
    });
  }
  function removeColumn(c: number) {
    update((g) => {
      g.columns.splice(c, 1);
      for (const row of g.rows) row.splice(c, 1);
      return g;
    });
  }
  function addRow() {
    update((g) => {
      g.rows.push(blankRow(g.columns.length));
      return g;
    });
  }
  function removeRow(r: number) {
    update((g) => {
      g.rows.splice(r, 1);
      if (g.rows.length === 0) g.rows.push(blankRow(g.columns.length));
      return g;
    });
  }

  /** Cells copied from a spreadsheet fill the grid from the cell pasted into. */
  function onPaste(e: ClipboardEvent<HTMLInputElement>, r: number, c: number) {
    const text = e.clipboardData.getData("text/plain");
    if (!text.includes("\t") && !text.includes("\n")) return;
    e.preventDefault();
    const block = splitPaste(text);
    update((g) => {
      const needed = c + Math.max(...block.map((row) => row.length));
      while (g.columns.length < needed) {
        g.columns.push({ name: `column_${g.columns.length + 1}`, type: "auto" });
        for (const row of g.rows) row.push("");
      }
      while (g.rows.length < r + block.length) g.rows.push(blankRow(g.columns.length));
      block.forEach((cells, i) => {
        cells.forEach((value, j) => {
          g.rows[r + i][c + j] = value;
        });
      });
      return g;
    });
  }

  /** Enter goes down a row (adding one at the end). */
  function onKey(e: KeyboardEvent<HTMLInputElement>, r: number, c: number) {
    if (e.key !== "Enter") return;
    e.preventDefault();
    if (r === grid.rows.length - 1) addRow();
    focusCell(r + 1, c);
  }

  async function add() {
    setTried(true);
    if (!ok || !filled) return;
    if (await onAdd(gridPayload(grid))) setGrid(starting());
  }

  return (
    <div className="builder">
      <label className="field">
        <span>Table name</span>
        <input
          value={grid.name}
          placeholder="e.g. orders"
          aria-invalid={tried && problems.table !== null}
          onChange={(e) => {
            const name = e.target.value;
            update((g) => {
              g.name = name;
              return g;
            });
          }}
        />
        {tried && problems.table && <small className="field-problem">{problems.table}</small>}
      </label>

      <div className="builder-scroll">
        <table className="data builder-grid">
          <thead>
            <tr>
              <th className="rownum" />
              {grid.columns.map((col, c) => (
                // Columns are edited in place; their position is their identity here.
                // biome-ignore lint/suspicious/noArrayIndexKey: see above
                <th key={c}>
                  <div className="builder-head">
                    <input
                      className="builder-name"
                      value={col.name}
                      aria-label={`Name of column ${c + 1}`}
                      aria-invalid={problems.columns[c] !== null}
                      title={problems.columns[c] ?? undefined}
                      onChange={(e) => {
                        const name = e.target.value;
                        update((g) => {
                          g.columns[c].name = name;
                          return g;
                        });
                      }}
                    />
                    {width > 1 && (
                      <button
                        type="button"
                        className="builder-x"
                        aria-label={`Remove column ${col.name || c + 1}`}
                        title="Remove this column"
                        onClick={() => removeColumn(c)}
                      >
                        ×
                      </button>
                    )}
                  </div>
                  <select
                    className="builder-type"
                    value={col.type}
                    aria-label={`Type of column ${col.name || c + 1}`}
                    onChange={(e) => {
                      const type = e.target.value as ColumnType;
                      update((g) => {
                        g.columns[c].type = type;
                        return g;
                      });
                    }}
                  >
                    <option value="auto">
                      Auto · {SHORT[inferType(grid.rows.map((row) => cellValue(row[c] ?? "")))]}
                    </option>
                    {Object.entries(TYPE_NAMES).map(([value, label]) => (
                      <option key={value} value={value}>
                        {label}
                      </option>
                    ))}
                  </select>
                </th>
              ))}
              <th className="builder-add">
                <button
                  type="button"
                  title="Add a column"
                  aria-label="Add a column"
                  onClick={addColumn}
                >
                  +
                </button>
              </th>
            </tr>
          </thead>
          <tbody ref={body}>
            {grid.rows.map((row, r) => (
              // biome-ignore lint/suspicious/noArrayIndexKey: rows are edited in place
              <tr key={r}>
                <td className="rownum">
                  <span>{r + 1}</span>
                  <button
                    type="button"
                    className="builder-x"
                    aria-label={`Remove row ${r + 1}`}
                    title="Remove this row"
                    onClick={() => removeRow(r)}
                  >
                    ×
                  </button>
                </td>
                {row.map((value, c) => {
                  const problem = problems.cells.get(`${r}:${c}`);
                  return (
                    // biome-ignore lint/suspicious/noArrayIndexKey: cells are edited in place
                    <td key={c} className={problem ? "bad" : undefined}>
                      <input
                        data-cell={`${r}:${c}`}
                        value={value}
                        placeholder={value === "" ? "NULL" : undefined}
                        aria-label={`Row ${r + 1}, ${grid.columns[c]?.name || `column ${c + 1}`}`}
                        aria-invalid={problem !== undefined}
                        title={problem}
                        onChange={(e) => setCell(r, c, e.target.value)}
                        onPaste={(e) => onPaste(e, r, c)}
                        onKeyDown={(e) => onKey(e, r, c)}
                      />
                    </td>
                  );
                })}
                <td />
              </tr>
            ))}
            <tr>
              <td className="builder-add">
                <button type="button" title="Add a row" aria-label="Add a row" onClick={addRow}>
                  +
                </button>
              </td>
              <td colSpan={width + 1} />
            </tr>
          </tbody>
        </table>
      </div>

      {problems.cells.size > 0 && (
        <p className="field-problem" role="alert">
          {[...problems.cells.entries()]
            .slice(0, 3)
            .map(([at, p]) => `Row ${Number(at.split(":")[0]) + 1}: ${p}`)
            .join(" · ")}
          {problems.cells.size > 3 && ` (and ${problems.cells.size - 3} more)`}
        </p>
      )}
      {tried && !filled && <p className="field-problem">Type at least one row.</p>}

      <div className="form-row">
        <p className="hint">
          Empty cells are NULL; type <code>''</code> for empty text. Tab and Enter move between
          cells; paste cells from a spreadsheet.
        </p>
        <button type="button" className="primary" onClick={add}>
          Add table
        </button>
      </div>
    </div>
  );
}

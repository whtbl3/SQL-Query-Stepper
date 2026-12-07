import { ExpectedOutputTable, SampleRowsTable } from "../../content/ResultComparison";
import type { Cell, ExpectedOutput } from "../../content/adapters";
import type { MarkdownNode } from "../../content/contract";
import { Md } from "./Md";

export interface ProblemTable {
  columns: [string, string][];
  rows: Cell[][];
}
interface Props {
  exercise: {
    tables: string[];
    hints: Record<"vi" | "en", string[]>;
    hint_blocks?: MarkdownNode[][];
  };
  tableOf: (name: string) => ProblemTable;
  lang: "vi" | "en";
  copy: Record<"table" | "column" | "type" | "sample" | "hint", string>;
  types?: Record<string, string[]>;
  expected?: ExpectedOutput;
}
export function ProblemData({ exercise, tableOf, lang, copy, types, expected }: Props) {
  return (
    <>
      {exercise.tables.length > 0 && (
        <div className="exercise-schema">
          {exercise.tables.map((name) => (
            <details key={name} open={exercise.tables.length === 1}>
              <summary>
                <span>{copy.table}</span> <code>{name}</code>
              </summary>
              <div className="result-scroll">
                <table>
                  <thead>
                    <tr>
                      <th scope="col">{copy.column}</th>
                      <th scope="col">{copy.type}</th>
                    </tr>
                  </thead>
                  <tbody>
                    {tableOf(name).columns.map(([column, type], index) => (
                      <tr key={column}>
                        <td>
                          <code>{column}</code>
                        </td>
                        <td className="exercise-schema-type">
                          {(types?.[name]?.[index] ?? type).toLowerCase()}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </details>
          ))}
        </div>
      )}
      {/* The sample rows come first (the input, then what to produce) and stay
                          folded, as hints do: the data is a click away. */}
      <div className="exercise-hints">
        {exercise.tables.map((name) => (
          <details key={name} className="iv-sample">
            <summary>
              {copy.sample} · {name}
              <span className="iv-sample-count">
                {tableOf(name).rows.length} {tableOf(name).rows.length === 1 ? "row" : "rows"}
              </span>
            </summary>
            <SampleRowsTable
              title={name}
              columns={tableOf(name).columns.map(([column]) => column)}
              rows={tableOf(name).rows}
            />
          </details>
        ))}
      </div>
      {expected && expected.columns.length > 0 && (
        // The brief's table never changes with a run: the comparison is in the cases.
        <ExpectedOutputTable expected={expected} />
      )}
      <div className="exercise-hints">
        {exercise.hint_blocks
          ? exercise.hint_blocks.map((nodes, index) => (
              <details key={String(index)}>
                <summary>
                  {exercise.hint_blocks?.length === 1 ? copy.hint : `${copy.hint} ${index + 1}`}
                </summary>
                <Md nodes={nodes} />
              </details>
            ))
          : exercise.hints[lang].length > 0 && (
              <details>
                <summary>{copy.hint}</summary>
                {exercise.hints[lang].map((line) => (
                  <p key={line}>{line}</p>
                ))}
              </details>
            )}
      </div>
    </>
  );
}

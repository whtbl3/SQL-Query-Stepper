import { syntaxTree } from "@codemirror/language";
import type { EditorState } from "@codemirror/state";
import { Decoration, type DecorationSet, type EditorView, ViewPlugin } from "@codemirror/view";

// SQL's shallow grammar tags these function names as keywords. Only color them as
// functions when called, so a column named "count" still reads as a column.
const FUNCTIONS = new Set(
  "abs array_agg avg cast ceil ceiling coalesce concat count date_part date_trunc dense_rank exp extract first_value floor greatest lag last_value lead least length ln log lower ltrim max min mod now nth_value ntile nullif percentile_cont position power rank regexp_replace replace round row_number rtrim sqrt stddev string_agg substring sum to_char to_date to_timestamp trim trunc upper variance".split(
    " ",
  ),
);

export function sqlNameRanges(
  state: EditorState,
  tables: ReadonlySet<string>,
  columns: ReadonlySet<string> = new Set(),
) {
  const ranges: { from: number; to: number; kind: "function" | "table" | "column" }[] = [];
  syntaxTree(state).iterate({
    enter(node) {
      if (!["Identifier", "QuotedIdentifier", "Keyword", "Builtin"].includes(node.name)) return;
      const name = state.sliceDoc(node.from, node.to).replace(/^"|"$/g, "").toLowerCase();
      const called = /^\s*\(/.test(
        state.sliceDoc(node.to, Math.min(state.doc.length, node.to + 80)),
      );
      if (called && (node.name === "Identifier" || FUNCTIONS.has(name))) {
        ranges.push({ from: node.from, to: node.to, kind: "function" });
      } else if (tables.has(name)) {
        ranges.push({ from: node.from, to: node.to, kind: "table" });
      } else if (columns.has(name) || node.name.endsWith("Identifier") || FUNCTIONS.has(name)) {
        ranges.push({ from: node.from, to: node.to, kind: "column" });
      }
    },
  });
  return ranges;
}

export function sqlNames(tableNames: string[], columnNames: string[] = []) {
  const tables = new Set(tableNames.map((name) => name.toLowerCase()));
  const columns = new Set(columnNames.map((name) => name.toLowerCase()));
  const marks = (state: EditorState) =>
    Decoration.set(
      sqlNameRanges(state, tables, columns).map(({ from, to, kind }) =>
        Decoration.mark({ class: `cm-sql-${kind}` }).range(from, to),
      ),
      true,
    );
  return ViewPlugin.fromClass(
    class {
      decorations: DecorationSet;
      constructor(view: EditorView) {
        this.decorations = marks(view.state);
      }
      update(update: { state: EditorState; startState: EditorState; docChanged: boolean }) {
        if (update.docChanged || syntaxTree(update.state) !== syntaxTree(update.startState)) {
          this.decorations = marks(update.state);
        }
      }
    },
    { decorations: (plugin) => plugin.decorations },
  );
}

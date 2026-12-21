import { python } from "@codemirror/lang-python";
import { PostgreSQL, sql } from "@codemirror/lang-sql";
import { HighlightStyle, syntaxHighlighting } from "@codemirror/language";
import { EditorState } from "@codemirror/state";
import { EditorView, lineNumbers } from "@codemirror/view";
import { tags } from "@lezer/highlight";
import { useEffect, useRef, useState } from "react";
import "./sql-editor.css";

const sqlSyntaxStyle = HighlightStyle.define([
  { tag: tags.keyword, color: "var(--syntax-keyword)", fontWeight: "600" },
  { tag: [tags.string, tags.special(tags.string)], color: "var(--syntax-string)" },
  { tag: [tags.number, tags.bool, tags.null], color: "var(--syntax-number)" },
  { tag: [tags.operator, tags.punctuation], color: "var(--syntax-punct)" },
  { tag: [tags.comment, tags.lineComment, tags.blockComment], color: "var(--muted)" },
  { tag: [tags.function(tags.variableName), tags.standard(tags.name)], color: "var(--syntax-fn)" },
  { tag: tags.typeName, color: "var(--syntax-fn)" },
]);

const pythonSyntaxStyle = HighlightStyle.define([
  {
    tag: [tags.keyword, tags.definitionKeyword, tags.moduleKeyword, tags.operatorKeyword],
    color: "var(--syntax-keyword)",
    fontWeight: "600",
  },
  {
    tag: tags.controlKeyword,
    color: "var(--py-control, var(--syntax-keyword))",
    fontWeight: "600",
  },
  { tag: [tags.string, tags.special(tags.string)], color: "var(--syntax-string)" },
  { tag: [tags.number, tags.bool, tags.null], color: "var(--syntax-number)" },
  { tag: [tags.operator, tags.punctuation], color: "var(--syntax-punct)" },
  { tag: [tags.comment, tags.lineComment], color: "var(--muted)", fontStyle: "italic" },
  {
    tag: [
      tags.function(tags.variableName),
      tags.function(tags.definition(tags.variableName)),
      tags.function(tags.propertyName),
    ],
    color: "var(--py-call, var(--syntax-fn))",
  },
  {
    tag: [tags.propertyName, tags.className, tags.definition(tags.className)],
    color: "var(--py-attribute, var(--syntax-fn))",
  },
  { tag: tags.meta, color: "var(--py-control, var(--syntax-keyword))" },
]);

const readOnlyTheme = EditorView.theme({
  "&": { backgroundColor: "transparent", color: "var(--text)", fontSize: "13.5px" },
  ".cm-scroller": { overflow: "auto", fontFamily: "var(--font-sql, var(--font-mono))" },
  ".cm-content": {
    fontFamily: "var(--font-sql, var(--font-mono))",
    padding: "10px 8px 10px 2px",
  },
  ".cm-gutters": {
    backgroundColor: "transparent",
    color: "var(--faint)",
    border: "none",
    paddingLeft: "4px",
    fontFamily: "var(--font-sql, var(--font-mono))",
  },
  ".cm-lineNumbers .cm-gutterElement": {
    padding: "0 10px 0 6px",
    minWidth: "24px",
  },
  "&.cm-focused": { outline: "none" },
  ".cm-selectionBackground, ::selection": {
    backgroundColor: "var(--selection) !important",
  },
});

const compactTheme = EditorView.theme({
  "&": { backgroundColor: "transparent", color: "var(--text)", fontSize: "12.5px" },
  ".cm-scroller": { overflow: "auto", fontFamily: "var(--font-sql, var(--font-mono))" },
  ".cm-content": {
    fontFamily: "var(--font-sql, var(--font-mono))",
    padding: "7px 8px 7px 2px",
  },
  ".cm-gutters": {
    backgroundColor: "transparent",
    color: "var(--faint)",
    border: "none",
    paddingLeft: "2px",
    fontFamily: "var(--font-sql, var(--font-mono))",
  },
  ".cm-lineNumbers .cm-gutterElement": {
    padding: "0 8px 0 4px",
    minWidth: "20px",
  },
  "&.cm-focused": { outline: "none" },
});

/** Read-only CodeMirror editor used for Show Answer and SQL/Python snippets across the app.
 *  When `autoFormat` is set on single-line SQL, formats it cleanly on demand via `formatSql`. */
export function ReadOnlyCodeEditor({
  code,
  language = "sql",
  autoFormat = false,
  compact = false,
  className,
}: {
  code: string;
  language?: "sql" | "python";
  autoFormat?: boolean;
  compact?: boolean;
  className?: string;
}) {
  const host = useRef<HTMLSpanElement>(null);
  const viewRef = useRef<EditorView | null>(null);
  const [formatted, setFormatted] = useState(code);

  useEffect(() => {
    let live = true;
    const trimmed = code.trim();
    setFormatted(trimmed);
    if (autoFormat && language === "sql" && trimmed && !trimmed.includes("\n")) {
      void import("./formatSql")
        .then(({ formatSql }) => {
          if (!live) return;
          try {
            const nice = formatSql(trimmed).trim();
            if (nice) setFormatted(nice);
          } catch {
            // Keep original SQL if formatter rejects a dialect-specific statement.
          }
        })
        .catch(() => {});
    }
    return () => {
      live = false;
    };
  }, [code, language, autoFormat]);

  useEffect(() => {
    const parent = host.current;
    if (!parent) return;
    const langExt = language === "python" ? python() : sql({ dialect: PostgreSQL });
    const styleExt =
      language === "python"
        ? syntaxHighlighting(pythonSyntaxStyle)
        : syntaxHighlighting(sqlSyntaxStyle);
    const view = new EditorView({
      parent,
      state: EditorState.create({
        doc: formatted,
        extensions: [
          EditorState.readOnly.of(true),
          EditorView.editable.of(false),
          EditorView.lineWrapping,
          lineNumbers(),
          langExt,
          styleExt,
          compact ? compactTheme : readOnlyTheme,
        ],
      }),
    });
    viewRef.current = view;
    return () => {
      view.destroy();
      viewRef.current = null;
    };
  }, [formatted, language, compact]);

  return (
    <span
      ref={host}
      className={`sql-editor ro-code-editor${compact ? " is-compact" : ""}${className ? ` ${className}` : ""}`}
      data-lang={language}
    />
  );
}

import { type CompletionSource, acceptCompletion, autocompletion } from "@codemirror/autocomplete";
import { indentLess, indentMore } from "@codemirror/commands";
import { python } from "@codemirror/lang-python";
import { HighlightStyle, indentUnit, syntaxHighlighting } from "@codemirror/language";
import { EditorState, type Extension, Prec } from "@codemirror/state";
import { EditorView, keymap } from "@codemirror/view";
import { tags } from "@lezer/highlight";
import { basicSetup } from "codemirror";
import { useEffect, useRef } from "react";
import "./sql-editor.css";

// The SQL editor's palette, for Python (spec 061), with more kinds told apart (2026-12-02):
// declarations and flow keywords, calls, attributes and classes each have their colour.
const syntaxStyle = HighlightStyle.define([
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

const editorTheme = EditorView.theme({
  "&": { backgroundColor: "transparent", color: "var(--text)", fontSize: "15.5px", height: "100%" },
  ".cm-scroller": { overflow: "auto" },
  ".cm-content": {
    fontFamily: "var(--font-sql, var(--font-mono))",
    padding: "12px 0",
    caretColor: "var(--text)",
  },
  ".cm-gutters": {
    backgroundColor: "transparent",
    color: "var(--faint)",
    border: "none",
    fontFamily: "var(--font-sql, var(--font-mono))",
  },
  ".cm-activeLine, .cm-activeLineGutter": { backgroundColor: "var(--active-line)" },
  "&.cm-focused": { outline: "none" },
  ".cm-selectionBackground, &.cm-focused .cm-selectionBackground, ::selection": {
    backgroundColor: "var(--selection) !important",
  },
  ".cm-cursor": { borderLeftColor: "var(--text)" },
  ".cm-matchingBracket": { backgroundColor: "var(--selection)", outline: "none" },
});

/** A Python editor: four-space indents, Tab and Shift-Tab indent, Ctrl/Cmd-Enter runs. The
 *  text is the editor's own; `value` replaces it only when it differs (a reset). */
export function PythonEditor({
  value,
  onChange,
  onRun,
  label,
  completions,
  extensions,
  wrap = false,
}: {
  value: string;
  onChange: (value: string) => void;
  onRun?: () => void;
  label: string;
  /** Suggestions besides Python's own (the interview problems' tables and methods). */
  completions?: CompletionSource;
  /** More editor behaviour (the interview problems' signature popup). */
  extensions?: Extension;
  /** Long lines wrap instead of scrolling sideways, as the SQL editor's do. */
  wrap?: boolean;
}) {
  const host = useRef<HTMLDivElement>(null);
  const view = useRef<EditorView | null>(null);
  const callbacks = useRef({ onChange, onRun });
  callbacks.current = { onChange, onRun };
  // biome-ignore lint/correctness/useExhaustiveDependencies: the editor is created once; value is synced below.
  useEffect(() => {
    if (!host.current) return;
    const editor = new EditorView({
      parent: host.current,
      state: EditorState.create({
        doc: value,
        extensions: [
          Prec.highest(
            keymap.of([
              {
                key: "Mod-Enter",
                run: () => {
                  callbacks.current.onRun?.();
                  return Boolean(callbacks.current.onRun);
                },
              },
              // Tab takes an open suggestion first, else indents.
              {
                key: "Tab",
                run: (view) => acceptCompletion(view) || indentMore(view),
                shift: indentLess,
              },
            ]),
          ),
          basicSetup,
          python(),
          // Given suggestions replace the language's own: they already merge them, once each.
          completions ? Prec.highest(autocompletion({ override: [completions] })) : [],
          wrap ? EditorView.lineWrapping : [],
          extensions ?? [],
          indentUnit.of("    "),
          EditorState.tabSize.of(4),
          syntaxHighlighting(syntaxStyle),
          editorTheme,
          EditorView.contentAttributes.of({ "aria-label": label }),
          EditorView.updateListener.of((update) => {
            if (update.docChanged) callbacks.current.onChange(update.state.doc.toString());
          }),
        ],
      }),
    });
    view.current = editor;
    return () => {
      editor.destroy();
      view.current = null;
    };
  }, []);
  useEffect(() => {
    const editor = view.current;
    if (editor && editor.state.doc.toString() !== value)
      editor.dispatch({ changes: { from: 0, to: editor.state.doc.length, insert: value } });
  }, [value]);
  return <div className="sql-editor python-editor" ref={host} />;
}

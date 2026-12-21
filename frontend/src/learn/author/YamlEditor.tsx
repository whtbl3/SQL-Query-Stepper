import { indentWithTab } from "@codemirror/commands";
import { yaml } from "@codemirror/lang-yaml";
import { HighlightStyle, syntaxHighlighting } from "@codemirror/language";
import { lintGutter, setDiagnostics } from "@codemirror/lint";
import { Compartment, EditorState } from "@codemirror/state";
import { EditorView, keymap, placeholder } from "@codemirror/view";
import { tags } from "@lezer/highlight";
import { basicSetup } from "codemirror";
import { type MutableRefObject, useEffect, useRef } from "react";

export type Issue = { message: string; line?: number; column?: number; kind?: string };
const syntax = HighlightStyle.define([
  { tag: tags.propertyName, color: "var(--syntax-keyword, var(--color-accent-strong))" },
  { tag: [tags.string, tags.content], color: "var(--syntax-string, var(--color-success))" },
  { tag: [tags.number, tags.bool, tags.null], color: "var(--syntax-number, var(--color-text))" },
  { tag: tags.comment, color: "var(--syntax-comment, var(--color-muted))", fontStyle: "italic" },
  { tag: tags.punctuation, color: "var(--syntax-punct, var(--color-muted))" },
]);
export function YamlEditor({
  value,
  onEdit,
  editor,
  issues,
  locked,
}: {
  value: string;
  onEdit: (v: string) => void;
  editor: MutableRefObject<EditorView | null>;
  issues: Issue[];
  locked: boolean;
}) {
  const host = useRef<HTMLDivElement>(null);
  const mode = useRef(new Compartment());
  const replacing = useRef(false);
  const initial = useRef(value);
  const change = useRef(onEdit);
  change.current = onEdit;
  useEffect(() => {
    if (!host.current) return;
    const view = new EditorView({
      parent: host.current,
      doc: initial.current,
      extensions: [
        basicSetup,
        mode.current.of([]),
        yaml(),
        lintGutter(),
        keymap.of([indentWithTab]),
        syntaxHighlighting(syntax),
        EditorView.lineWrapping,
        EditorView.contentAttributes.of({ "aria-label": "Nội dung YAML" }),
        placeholder("Dán nội dung YAML hoặc kéo tệp vào đây…"),
        EditorView.updateListener.of((u) => {
          if (u.docChanged && !replacing.current) change.current(u.state.doc.toString());
        }),
      ],
    });
    editor.current = view;
    return () => {
      view.destroy();
      editor.current = null;
    };
  }, [editor]);
  useEffect(() => {
    editor.current?.dispatch({
      effects: mode.current.reconfigure([
        EditorState.readOnly.of(locked),
        EditorView.editable.of(!locked),
      ]),
    });
  }, [editor, locked]);
  useEffect(() => {
    const v = editor.current;
    if (v && v.state.doc.toString() !== value.replace(/\r\n/g, "\n")) {
      replacing.current = true;
      try {
        v.dispatch({ changes: { from: 0, to: v.state.doc.length, insert: value } });
      } finally {
        replacing.current = false;
      }
    }
  }, [editor, value]);
  useEffect(() => {
    const v = editor.current;
    if (!v) return;
    v.dispatch(
      setDiagnostics(
        v.state,
        issues.flatMap((i) => {
          if (!i.line) return [];
          const line = v.state.doc.line(Math.min(i.line, v.state.doc.lines));
          return [
            {
              from: Math.min(line.to, line.from + (i.column ?? 1) - 1),
              to: line.to,
              severity: "error" as const,
              message: i.message,
            },
          ];
        }),
      ),
    );
  }, [editor, issues]);
  return <div className="studio-code" ref={host} />;
}

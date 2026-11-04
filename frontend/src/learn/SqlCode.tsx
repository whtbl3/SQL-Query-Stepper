import { sql } from "@codemirror/lang-sql";
import { highlightCode, tagHighlighter, tags } from "@lezer/highlight";
import type { ReactNode } from "react";

// The editor's colours (SqlEditor), as classes for SQL shown in a lesson's text.
const classes = tagHighlighter([
  { tag: tags.keyword, class: "sx-keyword" },
  { tag: [tags.string, tags.special(tags.string)], class: "sx-string" },
  { tag: [tags.number, tags.bool, tags.null], class: "sx-number" },
  { tag: [tags.operator, tags.punctuation], class: "sx-punct" },
  { tag: [tags.comment, tags.lineComment, tags.blockComment], class: "sx-comment" },
  { tag: [tags.function(tags.variableName), tags.standard(tags.name)], class: "sx-fn" },
]);

const parser = sql().language.parser;

/** SQL coloured as in the editor: spans of text, each with the class of its kind. */
export function sqlSpans(code: string): ReactNode[] {
  const out: ReactNode[] = [];
  highlightCode(
    code,
    parser.parse(code),
    classes,
    (text, cls) => {
      out.push(
        cls ? (
          <span key={out.length} className={cls}>
            {text}
          </span>
        ) : (
          text
        ),
      );
    },
    () => out.push("\n"),
  );
  return out;
}

/** A query shown in a lesson, coloured, as a block of its own. */
export function SqlCode({ code }: { code: string }) {
  return (
    <pre className="lesson-sql">
      <code>{sqlSpans(code)}</code>
    </pre>
  );
}

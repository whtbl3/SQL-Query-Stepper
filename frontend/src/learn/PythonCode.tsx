import { python } from "@codemirror/lang-python";
import { highlightCode, tagHighlighter, tags } from "@lezer/highlight";
import type { ReactNode } from "react";

// The SQL editor's colours (SqlCode) for Python shown in a lesson's text (spec 061).
const classes = tagHighlighter([
  { tag: [tags.keyword, tags.controlKeyword, tags.definitionKeyword], class: "sx-keyword" },
  { tag: [tags.string, tags.special(tags.string)], class: "sx-string" },
  { tag: [tags.number, tags.bool, tags.null], class: "sx-number" },
  { tag: [tags.operator, tags.punctuation], class: "sx-punct" },
  { tag: [tags.comment, tags.lineComment], class: "sx-comment" },
  {
    tag: [tags.function(tags.variableName), tags.function(tags.definition(tags.variableName))],
    class: "sx-fn",
  },
  // The Python editor's own kinds: a method call and an attribute (PythonEditor syntaxStyle).
  { tag: tags.function(tags.propertyName), class: "sx-fn sx-call" },
  { tag: tags.propertyName, class: "sx-attr" },
  { tag: [tags.className, tags.definition(tags.className)], class: "sx-fn" },
]);

const parser = python().language.parser;

/** Python coloured as in the editor: spans of text, each with the class of its kind. */
export function pythonSpans(code: string): ReactNode[] {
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

/** A program shown in a lesson, coloured, as a block of its own. */
export function PythonCode({ code }: { code: string }) {
  return (
    <pre className="lesson-sql lesson-python">
      <code>{pythonSpans(code)}</code>
    </pre>
  );
}

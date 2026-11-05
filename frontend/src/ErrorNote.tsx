import { type ErrorHelp, duckdbText, errorHelp } from "./errorHelp";
import { unitById } from "./learn/curriculum";
import { unitHref } from "./learn/router";

/** A query's error (spec 049): the Vietnamese help when one is known, a link to the lesson
 *  that teaches the fix, and DuckDB's own words below. */
export function ErrorNote({
  kind,
  message,
  className = "",
}: {
  kind: string;
  message: string;
  className?: string;
}) {
  const help: ErrorHelp | null = errorHelp(kind, message);
  const lesson = help?.lesson ? unitById(help.lesson) : undefined;
  const original = duckdbText(message);
  return (
    <div className={`query-error ${className}`.trim()} role="alert">
      <h3 className="error-title">{codeSpans(help?.title ?? "Câu lệnh chưa chạy được")}</h3>
      {help?.lines.map((line) => (
        <p key={line}>{codeSpans(line)}</p>
      ))}
      {lesson && (
        <p className="error-lesson">
          Xem lại: <a href={unitHref(lesson)}>{lesson.title}</a>
        </p>
      )}
      {help ? (
        original !== help.lines[0] && (
          <details className="error-original">
            <summary>Thông báo gốc của DuckDB</summary>
            <pre>{original}</pre>
          </details>
        )
      ) : (
        <pre className="error-original-text">{original}</pre>
      )}
    </div>
  );
}

/** `name` in backticks as code, the rest as text. */
function codeSpans(text: string) {
  return text.split(/(`[^`]+`)/).map((part, i) =>
    part.startsWith("`") && part.endsWith("`") ? (
      // biome-ignore lint/suspicious/noArrayIndexKey: the split of a fixed text is fixed
      <code key={i}>{part.slice(1, -1)}</code>
    ) : (
      part
    ),
  );
}

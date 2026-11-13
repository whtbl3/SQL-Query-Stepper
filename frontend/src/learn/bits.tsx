import { durationLabel } from "./curriculum";

/** A title from the outline; text between backticks is SQL, set in the code face. */
export function Title({ text }: { text: string }) {
  const parts = text.split("`");
  return (
    <>
      {parts.map((part, i) =>
        i % 2 === 1 ? (
          // biome-ignore lint/suspicious/noArrayIndexKey: the split is fixed for a title
          <code key={i}>{part}</code>
        ) : (
          // biome-ignore lint/suspicious/noArrayIndexKey: the split is fixed for a title
          <span key={i}>{part}</span>
        ),
      )}
    </>
  );
}

/** How much of a course or section is done, as a native progress bar. A course's own
 *  progress fills in its level colour; a lesson's steps fill in lime (spec 042). */
export function ProgressBar({
  done,
  total,
  label,
  large = false,
  tone = "done",
}: {
  done: number;
  total: number;
  label: string;
  large?: boolean;
  tone?: "done" | "course";
}) {
  return (
    <progress
      className={`progress tone-${tone}${large ? " large" : ""}`}
      aria-label={label}
      value={done}
      max={Math.max(total, 1)}
    >
      {done}/{total}
    </progress>
  );
}

/** A padlock: the lesson opens after signing in (spec 043). */
/** A clock face, beside a unit's reading time (spec 047). */
export function Clock() {
  return (
    <svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true" className="clock-icon">
      <circle cx="8" cy="8" r="6" fill="none" stroke="currentColor" strokeWidth="1.5" />
      <path
        d="M8 4.75V8l2.25 1.5"
        fill="none"
        stroke="currentColor"
        strokeWidth="1.5"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}

/** Estimated lesson duration; legacy reading estimates retain their original meaning. */
export function ReadingTime({
  minutes,
  label = "study",
}: { minutes: number; label?: "study" | "read" }) {
  return (
    <span className="reading-time">
      <Clock /> {durationLabel(minutes)}
      {label === "read" ? " read" : ""}
    </span>
  );
}

export function Lock() {
  return (
    <svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true" className="lock-icon">
      <rect
        x="3.5"
        y="7"
        width="9"
        height="6.5"
        rx="1.5"
        fill="none"
        stroke="currentColor"
        strokeWidth="1.5"
      />
      <path
        d="M5.5 7V5a2.5 2.5 0 0 1 5 0v2"
        fill="none"
        stroke="currentColor"
        strokeWidth="1.5"
        strokeLinecap="round"
      />
    </svg>
  );
}

export function Check() {
  return (
    <svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true" className="check-icon">
      <path
        d="M3.5 8.5l3 3 6-7"
        fill="none"
        stroke="currentColor"
        strokeWidth="2"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}

/** Text with `code` in backticks set as code, nothing else (a quiz's prompt, options and
 *  feedback: the Python course writes names that way, spec 061; SQL ones have none). */
export function Ticks({ text }: { text: string }) {
  const parts = text.split(/(`[^`]+`)/);
  return (
    <>
      {parts.map((part, i) =>
        part.startsWith("`") && part.endsWith("`") && part.length > 2 ? (
          // biome-ignore lint/suspicious/noArrayIndexKey: a fixed split of one text
          <code key={i}>{part.slice(1, -1)}</code>
        ) : (
          part
        ),
      )}
    </>
  );
}

/** Lesson text (spec 044): **bold** and `code` inside a line. */
export function Inline({ text }: { text: string }) {
  const parts = text.split(/(\*\*[^*]+\*\*|`[^`]+`|\*[^*\s](?:[^*]*[^*\s])?\*)/);
  return (
    <>
      {parts.map((part, i) => {
        // The split of a fixed text is fixed, so is its order.
        if (part.startsWith("**") && part.endsWith("**") && part.length > 4) {
          // biome-ignore lint/suspicious/noArrayIndexKey: see above
          return <strong key={i}>{part.slice(2, -2)}</strong>;
        }
        if (part.startsWith("`") && part.endsWith("`") && part.length > 2) {
          // biome-ignore lint/suspicious/noArrayIndexKey: see above
          return <code key={i}>{part.slice(1, -1)}</code>;
        }
        if (/^\*[^*\s]/.test(part) && part.endsWith("*") && part.length > 2) {
          // biome-ignore lint/suspicious/noArrayIndexKey: see above
          return <em key={i}>{part.slice(1, -1)}</em>;
        }
        // biome-ignore lint/suspicious/noArrayIndexKey: see above
        return part && <span key={i}>{part}</span>;
      })}
    </>
  );
}

/** A paragraph of lesson text, or a list when every line starts with "- ". */
export function TextBlock({ text }: { text: string }) {
  const lines = text.split("\n").filter((l) => l.trim());
  if (lines.length > 0 && lines.every((l) => /^\s*- /.test(l))) {
    return (
      <ul className="lesson-list">
        {lines.map((l) => (
          <li key={l}>
            <Inline text={l.replace(/^\s*- /, "")} />
          </li>
        ))}
      </ul>
    );
  }
  return (
    <p>
      <Inline text={lines.join(" ")} />
    </p>
  );
}

/** A table written in a lesson's text (2026-11-04): its header row, then its rows. It
 *  scrolls inside its own box when wider than the column. */
export function LessonTable({ rows }: { rows: string[][] }) {
  const [head, ...body] = rows;
  return (
    <div className="lesson-table">
      <table>
        <thead>
          <tr>
            {head.map((cell, i) => (
              // biome-ignore lint/suspicious/noArrayIndexKey: a table's columns keep their place
              <th key={i} scope="col">
                <Inline text={cell} />
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {body.map((row, r) => (
            // biome-ignore lint/suspicious/noArrayIndexKey: the rows are the author's, in order
            <tr key={r}>
              {row.map((cell, i) => (
                // biome-ignore lint/suspicious/noArrayIndexKey: a table's columns keep their place
                <td key={i} className={cell === "NULL" ? "is-null" : undefined}>
                  <Inline text={cell} />
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

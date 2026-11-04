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
      {done} of {total}
    </progress>
  );
}

/** A padlock: the lesson opens after signing in (spec 043). */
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

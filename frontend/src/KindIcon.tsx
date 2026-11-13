import type { ColumnKind } from "./format";

const KIND_TITLE: Record<ColumnKind, string> = {
  number: "number",
  text: "text",
  date: "date",
  time: "date and time",
  bool: "true / false",
  list: "list",
};

/** A column's kind as a small icon before its name (spec 023). */
export function KindIcon({ kind }: { kind: ColumnKind }) {
  // Letters where they read well; drawn icons for a date (calendar), a timestamp (clock)
  // and true / false ("1|0").
  const glyph =
    kind === "date" ? (
      <svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true">
        <path
          d="M2.5 4h11v9.5h-11z M2.5 7h11 M5.5 2.5v3 M10.5 2.5v3"
          fill="none"
          stroke="currentColor"
          strokeWidth="1.5"
          strokeLinecap="round"
          strokeLinejoin="round"
        />
      </svg>
    ) : kind === "time" ? (
      <svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true">
        <circle cx="8" cy="8" r="5.6" fill="none" stroke="currentColor" strokeWidth="1.5" />
        <path
          d="M8 5v3.2l2.2 1.4"
          fill="none"
          stroke="currentColor"
          strokeWidth="1.5"
          strokeLinecap="round"
          strokeLinejoin="round"
        />
      </svg>
    ) : (
      { number: "#", text: "A", bool: "1|0", list: "[]" }[kind]
    );
  return (
    <span className={`col-kind kind-${kind}`} title={KIND_TITLE[kind]} aria-hidden="true">
      {glyph}
    </span>
  );
}

import type { SubjectId } from "./catalog";
import { SPARK_LOGO } from "./sparkLogo";

/** One icon per subject, in the text colour and no other. Python is the project's own mark,
 *  single-colour, from Simple Icons (simple-icons 13.21.0, CC0); Spark is its full logo
 *  (sparkLogo.ts). The marks belong to their owners and only name the subject here. SQL has no mark of its own,
 *  so it is a database drum, drawn as a line. */
const PYTHON =
  "M14.25.18l.9.2.73.26.59.3.45.32.34.34.25.34.16.33.1.3.04.26.02.2-.01.13V8.5l-.05.63-.13.55-.21.46-.26.38-.3.31-.33.25-.35.19-.35.14-.33.1-.3.07-.26.04-.21.02H8.77l-.69.05-.59.14-.5.22-.41.27-.33.32-.27.35-.2.36-.15.37-.1.35-.07.32-.04.27-.02.21v3.06H3.17l-.21-.03-.28-.07-.32-.12-.35-.18-.36-.26-.36-.36-.35-.46-.32-.59-.28-.73-.21-.88-.14-1.05-.05-1.23.06-1.22.16-1.04.24-.87.32-.71.36-.57.4-.44.42-.33.42-.24.4-.16.36-.1.32-.05.24-.01h.16l.06.01h8.16v-.83H6.18l-.01-2.75-.02-.37.05-.34.11-.31.17-.28.25-.26.31-.23.38-.2.44-.18.51-.15.58-.12.64-.1.71-.06.77-.04.84-.02 1.27.05zm-6.3 1.98l-.23.33-.08.41.08.41.23.34.33.22.41.09.41-.09.33-.22.23-.34.08-.41-.08-.41-.23-.33-.33-.22-.41-.09-.41.09zm13.09 3.95l.28.06.32.12.35.18.36.27.36.35.35.47.32.59.28.73.21.88.14 1.04.05 1.23-.06 1.23-.16 1.04-.24.86-.32.71-.36.57-.4.45-.42.33-.42.24-.4.16-.36.09-.32.05-.24.02-.16-.01h-8.22v.82h5.84l.01 2.76.02.36-.05.34-.11.31-.17.29-.25.25-.31.24-.38.2-.44.17-.51.15-.58.13-.64.09-.71.07-.77.04-.84.01-1.27-.04-1.07-.14-.9-.2-.73-.25-.59-.3-.45-.33-.34-.34-.25-.34-.16-.33-.1-.3-.04-.25-.02-.2.01-.13v-5.34l.05-.64.13-.54.21-.46.26-.38.3-.32.33-.24.35-.2.35-.14.33-.1.3-.06.26-.04.21-.02.13-.01h5.84l.69-.05.59-.14.5-.21.41-.28.33-.32.27-.35.2-.36.15-.36.1-.35.07-.32.04-.28.02-.21V6.07h2.09l.14.01zm-6.47 14.25l-.23.33-.08.41.08.41.23.33.33.23.41.08.41-.08.33-.23.23-.33.08-.41-.08-.41-.23-.33-.33-.23-.41-.08-.41.08z";

export function SubjectIcon({ subject }: { subject: SubjectId }) {
  if (subject === "spark") {
    return (
      <span className="subject-icon wide" role="img" aria-label="Apache Spark">
        <svg viewBox={SPARK_LOGO.viewBox} fill="currentColor" aria-hidden="true">
          <g transform={SPARK_LOGO.transform}>
            {SPARK_LOGO.paths.map((p) => (
              <path key={p.d} d={p.d} fillRule={p.evenodd ? "evenodd" : undefined} />
            ))}
          </g>
        </svg>
      </span>
    );
  }
  return (
    <span className="subject-icon" aria-hidden="true">
      {subject === "sql" ? (
        <svg
          aria-hidden="true"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          strokeWidth="1.6"
          strokeLinecap="round"
          strokeLinejoin="round"
        >
          <path d="M4 6c0-1.7 3.6-3 8-3s8 1.3 8 3-3.6 3-8 3-8-1.3-8-3Z" />
          <path d="M4 6v12c0 1.7 3.6 3 8 3s8-1.3 8-3V6" />
          <path d="M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3" />
        </svg>
      ) : (
        <svg aria-hidden="true" viewBox="0 0 24 24" fill="currentColor">
          <path d={PYTHON} />
        </svg>
      )}
    </span>
  );
}

/** The three areas of Home, as plain line icons in the same quiet tile. */
export function AreaIcon({ name }: { name: "courses" | "modeling" | "interviews" }) {
  return (
    <span className="subject-icon area-icon" aria-hidden="true">
      <svg
        aria-hidden="true"
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        strokeWidth="1.6"
        strokeLinecap="round"
        strokeLinejoin="round"
      >
        {name === "courses" && (
          <>
            <path d="M4 5.5A1.5 1.5 0 0 1 5.5 4H11v15H5.5A1.5 1.5 0 0 0 4 20.5v-15Z" />
            <path d="M20 5.5A1.5 1.5 0 0 0 18.5 4H13v15h5.5a1.5 1.5 0 0 1 1.5 1.5v-15Z" />
          </>
        )}
        {name === "modeling" && (
          <>
            <rect x="3.5" y="4" width="7" height="6" rx="1" />
            <rect x="13.5" y="14" width="7" height="6" rx="1" />
            <path d="M7 10v4.5a1.5 1.5 0 0 0 1.5 1.5h5" />
          </>
        )}
        {name === "interviews" && (
          <>
            <path d="M4 5.5A1.5 1.5 0 0 1 5.5 4h9A1.5 1.5 0 0 1 16 5.5v6A1.5 1.5 0 0 1 14.5 13H9l-3.5 3v-3A1.5 1.5 0 0 1 4 11.5v-6Z" />
            <path d="M19 9.5A1.5 1.5 0 0 1 20.5 11v5a1.5 1.5 0 0 1-1.5 1.5v2.5L16 17.5h-4" />
          </>
        )}
      </svg>
    </span>
  );
}

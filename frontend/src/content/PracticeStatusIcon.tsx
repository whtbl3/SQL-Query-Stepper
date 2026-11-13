/** Spec 051: one outline icon family for real completion/grading states. */
export function PracticeStatusIcon({
  state = "correct",
}: { state?: "correct" | "incorrect" | "unavailable" }) {
  return (
    <svg
      className="practice-status-icon"
      viewBox="0 0 16 16"
      width="16"
      height="16"
      aria-hidden="true"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.7"
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      {state === "correct" ? (
        <path d="m3.5 8 3 3 6-6" />
      ) : state === "incorrect" ? (
        <path d="m4.5 4.5 7 7m0-7-7 7" />
      ) : (
        <>
          <circle cx="8" cy="8" r="5.5" />
          <path d="M8 5v3.5M8 11h.01" />
        </>
      )}
    </svg>
  );
}

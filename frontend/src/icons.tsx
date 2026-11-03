import { useId } from "react";
import { vennRegion } from "./stepSummary";

/** Line icons for the step kinds (spec 018): 20×20, one colour (the current text colour,
 *  set to the clause colour by the caller), decorative: the keyword is always shown too. */
const PATHS: Record<string, string> = {
  from: "M3.5 4.5h13v11h-13z M3.5 8.5h13 M8 8.5v7",
  join: "M8.5 11.5l3-3 M7.2 9.3 5.6 10.9a2.6 2.6 0 0 0 3.6 3.6l1.6-1.6 M12.8 10.7l1.6-1.6a2.6 2.6 0 0 0-3.6-3.6L9.2 7.1",
  where: "M3 4.5h14l-5.5 6.2v5l-3-1.5v-3.5z",
  group: "M3.5 4.5h5v11h-5z M11.5 4.5h5v7h-5z M3.5 8h5 M3.5 11.5h5 M11.5 8h5",
  window: "M3.5 3.5h13v13h-13z M5.5 7.5h9v5h-9z",
  select: "M3.5 4.5h13v11h-13z M7.8 4.5v11 M12.2 4.5v11",
  distinct: "M6.5 6.5h10v10h-10z M3.5 13V3.5H13",
  order: "M6 4v12 M3 13l3 3 3-3 M14 16V4 M11 7l3-3 3 3",
  limit:
    "M7.5 12.5 15.5 4 M12.5 12.5 4.5 4 M8.6 14.5a2.1 2.1 0 1 1-4.2 0a2.1 2.1 0 1 1 4.2 0 M15.6 14.5a2.1 2.1 0 1 1-4.2 0a2.1 2.1 0 1 1 4.2 0",
  per_row: "M15.5 9.5a5.5 5.5 0 1 1-1.6-3.9 M15.5 3.5v3.2h-3.2",
  nested: "M3.5 3.5h13v13h-13z M7.5 7.5h5v5h-5z",
};

const ALIASES: Record<string, string> = {
  having: "where",
  iterations: "per_row",
  qualify: "where",
  cte: "nested",
  subquery: "nested",
};

/** The icon of a step kind; a set operation's icon is the Venn diagram of `label`. */
export function ClauseIcon({
  kind,
  label = "",
  size = 16,
}: { kind: string; label?: string; size?: number }) {
  if (kind === "setop") return <VennIcon operator={label} size={size} />;
  const d = PATHS[ALIASES[kind] ?? kind] ?? PATHS.nested;
  return (
    <svg className="clause-icon" viewBox="0 0 20 20" width={size} height={size} aria-hidden="true">
      <path
        d={d}
        fill="none"
        stroke="currentColor"
        strokeWidth="1.6"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}

/** Two circles; the part the operator keeps is filled: both (UNION), the overlap
 *  (INTERSECT), the left part only (EXCEPT). */
function VennIcon({ operator, size }: { operator: string; size: number }) {
  const id = useId();
  const region = vennRegion(operator);
  return (
    <svg className="clause-icon" viewBox="0 0 20 20" width={size} height={size} aria-hidden="true">
      <defs>
        <clipPath id={`${id}-right`}>
          <circle cx="12.5" cy="10" r="5.5" />
        </clipPath>
        <mask id={`${id}-not-right`}>
          <rect width="20" height="20" fill="white" />
          <circle cx="12.5" cy="10" r="5.5" fill="black" />
        </mask>
      </defs>
      {region === "both" && (
        <>
          <circle cx="7.5" cy="10" r="5.5" fill="currentColor" opacity="0.45" />
          <circle cx="12.5" cy="10" r="5.5" fill="currentColor" opacity="0.45" />
        </>
      )}
      {region === "overlap" && (
        <circle
          cx="7.5"
          cy="10"
          r="5.5"
          fill="currentColor"
          opacity="0.6"
          clipPath={`url(#${id}-right)`}
        />
      )}
      {region === "left" && (
        <circle
          cx="7.5"
          cy="10"
          r="5.5"
          fill="currentColor"
          opacity="0.6"
          mask={`url(#${id}-not-right)`}
        />
      )}
      <circle cx="7.5" cy="10" r="5.5" fill="none" stroke="currentColor" strokeWidth="1.4" />
      <circle cx="12.5" cy="10" r="5.5" fill="none" stroke="currentColor" strokeWidth="1.4" />
    </svg>
  );
}

/** The theme switch's icon: the theme a click switches to (a sun for light, a moon for dark). */
export function ThemeIcon({ theme }: { theme: "dark" | "light" }) {
  return theme === "dark" ? (
    <svg viewBox="0 0 20 20" width="18" height="18" aria-hidden="true">
      <circle cx="10" cy="10" r="3.5" fill="none" stroke="currentColor" strokeWidth="1.6" />
      <path
        d="M10 2.5v2M10 15.5v2M2.5 10h2M15.5 10h2M4.7 4.7l1.4 1.4M13.9 13.9l1.4 1.4M4.7 15.3l1.4-1.4M13.9 6.1l1.4-1.4"
        stroke="currentColor"
        strokeWidth="1.6"
        strokeLinecap="round"
      />
    </svg>
  ) : (
    <svg viewBox="0 0 20 20" width="18" height="18" aria-hidden="true">
      <path
        d="M15.5 12.5A6.5 6.5 0 0 1 7.5 4.5a6.5 6.5 0 1 0 8 8z"
        fill="none"
        stroke="currentColor"
        strokeWidth="1.6"
        strokeLinejoin="round"
      />
    </svg>
  );
}

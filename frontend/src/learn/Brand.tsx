/** The Chalkline brand (logo): the letters L and C drawn as a chart on a green board. The
 *  L is the chart's axes, in chalk white; the C is a donut chart in yellow chalk, with a pink
 *  slice in its opening. The wordmark is "chalkline" in Geist 800, which the app already
 *  loads. Colours come from CSS (.brand-board, .brand-rim, .brand-axis, .brand-ring,
 *  .brand-slice, .brand-word); the board keeps its green on dark grounds and the rim
 *  outlines it. The tab icon (public/favicon.svg) carries it in the Midnight palette. */

/** The mark alone (decorative: the link or heading around it names it). */
export function BrandMark({ size = 24 }: { size?: number }) {
  return (
    <svg className="brand-mark" viewBox="0 0 48 48" width={size} height={size} aria-hidden="true">
      <rect className="brand-board" width="48" height="48" rx="11" />
      <rect
        className="brand-rim"
        x="1.25"
        y="1.25"
        width="45.5"
        height="45.5"
        rx="10"
        fill="none"
        strokeWidth="1.5"
      />
      {/* L: the axes. */}
      <path
        className="brand-axis"
        d="M11 9V38H39"
        fill="none"
        strokeWidth="4.2"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      {/* C: a donut chart open to the right, one slice filling part of the opening. */}
      <path
        className="brand-ring"
        d="M33.01 16.99A8.5 8.5 0 1 0 33.01 29.01"
        fill="none"
        strokeWidth="5"
      />
      <path
        className="brand-slice"
        d="M35.21 25.2A8.5 8.5 0 0 0 34.36 18.75"
        fill="none"
        strokeWidth="5"
      />
    </svg>
  );
}

/** The wordmark alone: since 2026-12-02 the bar shows the name, not the mark (the mark stays
 *  as the old favicon). */
export function BrandLockup({
  height = 28,
  onDark = false,
}: {
  height?: number;
  onDark?: boolean;
}) {
  return (
    <span
      className={onDark ? "brand-lockup on-dark" : "brand-lockup"}
      style={{ fontSize: height * 0.82 }}
      aria-hidden="true"
    >
      <span className="brand-word">chalkline</span>
    </span>
  );
}

/** The brand's backdrop: the mark's chalk line plotted large on a ruled ground, a point at
 *  each turn and one of them lit. `points` are grid cells counted from the lower left
 *  corner, and `cell` is the ground's ruling in pixels, so every turn sits on a crossing.
 *  It is still: nothing here moves. */
export function ChalkPlot({
  points,
  cell,
  lit,
}: {
  points: readonly (readonly [number, number])[];
  cell: number;
  lit: number;
}) {
  const rows = Math.max(...points.map(([, y]) => y)) + 1;
  const height = rows * cell;
  const at = points.map(([x, y]) => [x * cell, height - y * cell] as const);
  return (
    <svg className="chalk-plot" height={height} aria-hidden="true">
      <polyline
        points={at.map(([x, y]) => `${x},${y}`).join(" ")}
        fill="none"
        strokeWidth="2"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      {at.map(([x, y], i) => (
        <circle key={`${x},${y}`} className={i === lit ? "lit" : undefined} cx={x} cy={y} r="4" />
      ))}
    </svg>
  );
}

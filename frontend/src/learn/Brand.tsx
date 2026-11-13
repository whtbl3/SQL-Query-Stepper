/** The Chalkline brand (logo): a small green board with one chalk line drawn across it,
 *  rising like a plotted series; the wordmark is "chalkline" in Geist 800, which the app
 *  already loads. Colours come from CSS (.brand-board, .brand-line, .brand-word); `onDark`
 *  swaps them for a dark ground. The same mark is in public/favicon.svg. */

/** The mark alone (decorative: the link or heading around it names it). */
export function BrandMark({ size = 24 }: { size?: number }) {
  return (
    <svg className="brand-mark" viewBox="0 0 48 48" width={size} height={size} aria-hidden="true">
      <rect className="brand-board" width="48" height="48" rx="10" />
      <path
        className="brand-line"
        d="M11 33 20 24 27 29 37 15"
        fill="none"
        strokeWidth="4.6"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}

/** The mark and the wordmark side by side. */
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
      <BrandMark size={height} />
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

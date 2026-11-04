/** The Stepwise brand (logo): a block S of three steps and the lowercase wordmark.
 *  The S is drawn on a 16-pixel grid (here at three times it, on a 48 grid): three bars 3
 *  thick and 3 apart, each side dropping 2 of those 3 so a 1-pixel cut parts the steps; only
 *  the last step takes the accent. The wordmark is drawn as monoline paths, no font needed.
 *  Colours come from CSS (.brand-ink, .brand-step), so one shape serves dark, light and one
 *  colour. The same shapes are in public/favicon.svg. */

const BLOCKS = [
  { x: 6, y: 3, w: 36, h: 9, step: false },
  { x: 6, y: 3, w: 9, h: 15, step: false },
  { x: 6, y: 21, w: 36, h: 9, step: false },
  { x: 33, y: 21, w: 9, h: 15, step: false },
  { x: 6, y: 39, w: 36, h: 9, step: true },
];

const WORD =
  "M10.9 11.6 C9.9 10.5 8.3 10 6.3 10 C3.6 10 1.7 11.4 1.7 13.6 C1.7 15.9 3.7 16.6 6.3 17 C9.2 17.4 11.1 18.2 11.1 20.5 C11.1 22.7 9.1 24 6.3 24 C4.1 24 2.4 23.4 1.5 22.3 M17.7 5.5 V20.2 C17.7 22.8 19 24 21.5 24 M15.1 10 H22.1 M26.2 17 H37.9 C37.9 13 35.5 10 32.05 10 C28.5 10 26.2 13 26.2 17 C26.2 21 28.5 24 32.05 24 C34.5 24 36.5 22.9 37.5 21.1 M41.6 10 V30.5 M41.6 17 C41.6 13 44.3 10 47.8 10 C51.3 10 53.9 13 53.9 17 C53.9 21 51.3 24 47.8 24 C44.3 24 41.6 21 41.6 17 M56.9 10 L60.9 24 L65 12.6 L69.1 24 L73.1 10 M76.7 10 V24 M89.9 11.6 C88.9 10.5 87.3 10 85.3 10 C82.6 10 80.7 11.4 80.7 13.6 C80.7 15.9 82.7 16.6 85.3 17 C88.2 17.4 90.1 18.2 90.1 20.5 C90.1 22.7 88.1 24 85.3 24 C83.1 24 81.4 23.4 80.5 22.3 M94.2 17 H105.9 C105.9 13 103.5 10 100.05 10 C96.5 10 94.2 13 94.2 17 C94.2 21 96.5 24 100.05 24 C102.5 24 104.5 22.9 105.5 21.1";
const DOT = { cx: 76.7, cy: 5.6 };

function blocks() {
  return BLOCKS.map((b) => (
    <rect
      key={`${b.x}-${b.y}-${b.w}`}
      x={b.x}
      y={b.y}
      width={b.w}
      height={b.h}
      rx={3}
      className={b.step ? "brand-step" : "brand-ink"}
    />
  ));
}

/** The mark alone (decorative: the link or heading around it names it). */
export function BrandMark({ size = 24 }: { size?: number }) {
  return (
    <svg className="brand-mark" viewBox="0 0 48 48" width={size} height={size} aria-hidden="true">
      {blocks()}
    </svg>
  );
}

/** The mark and the wordmark side by side. */
export function BrandLockup({ height = 24 }: { height?: number }) {
  return (
    <svg
      className="brand-lockup"
      viewBox="0 0 209.25 48"
      height={height}
      width={(height * 209.25) / 48}
      aria-hidden="true"
    >
      <g transform="translate(0 2) scale(0.9167)">{blocks()}</g>
      <g transform="translate(46 -0.5) scale(1.5)" className="brand-word">
        <path d={WORD} />
        <circle cx={DOT.cx} cy={DOT.cy} r={1.85} />
      </g>
    </svg>
  );
}

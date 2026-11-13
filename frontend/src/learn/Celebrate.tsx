import { type CSSProperties, useLayoutEffect, useRef, useState } from "react";
import { createPortal } from "react-dom";
import { motionOn } from "../theme";

/** A short burst of paper shapes for a moment worth marking (2026-11-13): an interview
 *  problem passed, a practice finished, a lesson or a course completed. It starts from the
 *  middle of the element it is placed in, but flies above the page, so no clipped panel cuts
 *  it short. It plays once, never takes a click, and stays away entirely with the app's
 *  Motion setting off (spec 022). */
export function Celebrate({ size = "small" }: { size?: "small" | "large" }) {
  const marker = useRef<HTMLSpanElement>(null);
  const [at, setAt] = useState<{ x: number; y: number } | null>(null);
  const [still] = useState(() => typeof document === "undefined" || !motionOn());
  useLayoutEffect(() => {
    if (still) return;
    const box = marker.current?.parentElement?.getBoundingClientRect();
    if (box) setAt({ x: box.left + box.width / 2, y: box.top + box.height / 2 });
    const timer = window.setTimeout(() => setAt(null), size === "large" ? 2200 : 1400);
    return () => window.clearTimeout(timer);
  }, [size, still]);
  if (still) return null;
  const count = size === "large" ? 34 : 18;
  return (
    <>
      <span ref={marker} hidden />
      {at &&
        createPortal(
          <span
            className={`celebrate celebrate-${size}`}
            style={{ left: at.x, top: at.y }}
            aria-hidden="true"
          >
            {Array.from({ length: count }, (_, i) => {
              // Spread evenly round the circle, with a little scatter so it never looks drawn.
              const angle = (i / count) * 360 + ((i * 37) % 23) - 11;
              const reach = (size === "large" ? 150 : 80) + ((i * 53) % 40);
              const style = {
                "--angle": `${angle}deg`,
                "--reach": `${reach}px`,
                "--spin": `${((i * 71) % 300) - 150}deg`,
                "--delay": `${(i % 5) * 18}ms`,
              } as CSSProperties;
              // biome-ignore lint/suspicious/noArrayIndexKey: a fixed set of shapes that never reorders
              return <i key={i} className={`bit bit-${i % 4}`} style={style} />;
            })}
          </span>,
          document.body,
        )}
    </>
  );
}

import { motionOn } from "../theme";

/** The elements that carry the cursor spotlight (spec 042): course cards and buttons. */
export const SPOTLIGHT =
  ".course-card, .ui .btn, .pills button, .pill-nav a, .tabs a, .app .primary";

/** One listener for the whole page: a mouse over a spotlight element moves its glow to the
 *  cursor (as --mx and --my, inside the element). Touch and pen are ignored, and with motion
 *  off the glow stays still in the middle. CSS draws it; nothing changes size or layout. */
export function installSpotlight(): () => void {
  let frame = 0;
  let last: PointerEvent | null = null;

  const paint = () => {
    frame = 0;
    const event = last;
    if (!event) return;
    const target = event.target instanceof Element ? event.target : null;
    const el = target?.closest<HTMLElement>(SPOTLIGHT);
    if (!el) return;
    const box = el.getBoundingClientRect();
    el.style.setProperty("--mx", `${Math.round(event.clientX - box.left)}px`);
    el.style.setProperty("--my", `${Math.round(event.clientY - box.top)}px`);
  };

  const move = (event: PointerEvent) => {
    if (event.pointerType !== "mouse" || !motionOn()) return;
    last = event;
    if (!frame) frame = requestAnimationFrame(paint);
  };

  document.addEventListener("pointermove", move, { passive: true });
  return () => {
    document.removeEventListener("pointermove", move);
    if (frame) cancelAnimationFrame(frame);
  };
}

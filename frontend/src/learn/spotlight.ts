import { glowOn } from "../theme";

/** The elements that carry a local spotlight on Home (spec 042): course cards and buttons. */
export const SPOTLIGHT =
  ".course-card, .ui .btn, .pills button, .pill-nav a, .tabs a, .app .primary";

/** The cursor spotlight on Home: one listener for the whole page, idle on other screens.
 *
 *  - A page-wide lens (fixed, under no pointer events) that sits at the mouse, moved
 *    on every pointermove (one paint per frame), shown while the mouse is on the page and
 *    faded out when it leaves.
 *  - A local glow on the spotlight element under the mouse, at the mouse's position inside
 *    that element (--mx, --my in px).
 *
 *  Only a mouse drives it: touch and pen are ignored. The glow follows the user's own hand,
 *  and the glow switch in Home's bar turns it on or off; with the system's reduced-motion
 *  setting and no choice, it starts off. CSS draws everything as backgrounds, so no layout changes. */
export function installSpotlight(): () => void {
  const layer = document.createElement("div");
  layer.className = "page-spot";
  layer.setAttribute("aria-hidden", "true");
  document.body.append(layer);
  const root = document.documentElement;

  let frame = 0;
  let last: PointerEvent | null = null;

  const paint = () => {
    frame = 0;
    const event = last;
    if (!event) return;
    root.style.setProperty("--px", `${Math.round(event.clientX)}px`);
    root.style.setProperty("--py", `${Math.round(event.clientY)}px`);
    layer.classList.add("is-on");
    const target = event.target instanceof Element ? event.target : null;
    const el = target?.closest<HTMLElement>(SPOTLIGHT);
    if (!el) return;
    const box = el.getBoundingClientRect();
    el.style.setProperty("--mx", `${Math.round(event.clientX - box.left)}px`);
    el.style.setProperty("--my", `${Math.round(event.clientY - box.top)}px`);
  };

  const move = (event: PointerEvent) => {
    if (event.pointerType !== "mouse") return;
    // Only Home glows, and only while its switch is on.
    if (!glowOn() || !document.querySelector(".home:not(.sign-in)")) {
      layer.classList.remove("is-on");
      return;
    }
    last = event;
    if (!frame) frame = requestAnimationFrame(paint);
  };
  // The mouse left the window (no element to go to), or the window lost focus.
  const out = (event: PointerEvent) => {
    if (event.relatedTarget === null) layer.classList.remove("is-on");
  };
  const blur = () => layer.classList.remove("is-on");

  // The lens's grid lines up with the page's own grid as the page scrolls.
  const scroll = () => root.style.setProperty("--sy", `${Math.round(window.scrollY)}px`);
  scroll();
  window.addEventListener("scroll", scroll, { passive: true });
  document.addEventListener("pointermove", move, { passive: true });
  document.addEventListener("pointerout", out, { passive: true });
  window.addEventListener("blur", blur);
  return () => {
    document.removeEventListener("pointermove", move);
    document.removeEventListener("pointerout", out);
    window.removeEventListener("blur", blur);
    window.removeEventListener("scroll", scroll);
    if (frame) cancelAnimationFrame(frame);
    layer.remove();
  };
}

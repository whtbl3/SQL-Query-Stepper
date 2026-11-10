import { readMotion } from "../theme";

/** What rises into place inside a section of Home, in reading order. */
const ITEMS =
  ".home-section-label, .area-heading, .area-grid > a, .catalog-head, .course-card, .planned-head, .planned-card, .practice-head, .practice-filters, .practice-card";

/** Later items start a little after earlier ones; from the seventh on they start together. */
const LAST_STEP = 6;

/** The reveal on Home: when a section scrolls into view, its label, heading and cards fade
 *  in and rise 16px, one after another, once. Parts already above the fold are left as they
 *  are, and with motion off (the user's switch or the system's setting) nothing is hidden,
 *  so the page reads the same without it. Returns the cleanup. */
export function installReveal(root: HTMLElement): () => void {
  if (!readMotion() || !("IntersectionObserver" in window)) return () => {};
  const waiting = new Map<Element, HTMLElement[]>();
  for (const section of root.querySelectorAll("[data-reveal]")) {
    if (section.getBoundingClientRect().top < window.innerHeight * 0.6) continue;
    const items = [...section.querySelectorAll<HTMLElement>(ITEMS)];
    items.forEach((item, i) => {
      item.style.setProperty("--reveal-i", String(Math.min(i, LAST_STEP)));
      item.dataset.revealItem = "wait";
    });
    waiting.set(section, items);
  }
  const show = (section: Element) => {
    for (const item of waiting.get(section) ?? []) item.dataset.revealItem = "in";
    waiting.delete(section);
  };
  const observer = new IntersectionObserver(
    (entries) => {
      for (const entry of entries) {
        if (!entry.isIntersecting) continue;
        show(entry.target);
        observer.unobserve(entry.target);
      }
    },
    { rootMargin: "0px 0px -12% 0px" },
  );
  for (const section of waiting.keys()) observer.observe(section);
  return () => {
    observer.disconnect();
    for (const section of [...waiting.keys()]) show(section);
  };
}

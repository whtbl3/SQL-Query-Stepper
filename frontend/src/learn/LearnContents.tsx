import { useEffect, useState } from "react";
import { motionOn } from "../theme";
import { Inline } from "./bits";
import type { Block, HeadingBlock } from "./lesson";

export interface Section {
  id: string;
  title: string;
}

/** The id of a section heading: its place among the lesson's headings. */
export function sectionId(blocks: Block[], heading: HeadingBlock): string {
  return `sec-${blocks.filter((b) => "heading" in b).indexOf(heading) + 1}`;
}

/** The Learn step's sections, in order (spec 044). */
export function sectionsOf(blocks: Block[]): Section[] {
  return blocks
    .filter((b): b is HeadingBlock => "heading" in b)
    .map((b, i) => ({ id: `sec-${i + 1}`, title: b.heading }));
}

/** The section being read: the last whose heading has passed the top third of the screen;
 *  none while the lesson's opening, before its first section, is read. */
function useCurrent(sections: Section[]): [string | null, (id: string) => void] {
  const [current, setCurrent] = useState<string | null>(null);
  const ids = sections.map((s) => s.id).join(" ");
  useEffect(() => {
    const list = ids.split(" ").filter(Boolean);
    let frame = 0;
    let box: Element = document.scrollingElement ?? document.documentElement;
    const read = () => {
      frame = 0;
      // At the end of the scroll a short last section never reaches the line: the last
      // heading on screen is the one being read.
      const atEnd = box.scrollTop > 0 && box.scrollTop + box.clientHeight >= box.scrollHeight - 2;
      const line = atEnd ? window.innerHeight : window.innerHeight / 3;
      let found: string | null = null;
      for (const id of list) {
        const el = document.getElementById(id);
        if (el && el.getBoundingClientRect().top <= line) found = id;
      }
      setCurrent(found);
    };
    const onScroll = (event: Event) => {
      if (event.target instanceof Element) box = event.target;
      else if (event.target === document) box = document.scrollingElement ?? box;
      if (!frame) frame = requestAnimationFrame(read);
    };
    read();
    // The lesson scrolls inside its own column: listen to every scroll on the page.
    document.addEventListener("scroll", onScroll, { capture: true, passive: true });
    return () => {
      document.removeEventListener("scroll", onScroll, { capture: true });
      if (frame) cancelAnimationFrame(frame);
    };
  }, [ids]);
  return [current, setCurrent];
}

function List({
  sections,
  current,
  go,
}: { sections: Section[]; current: string | null; go: (id: string) => void }) {
  return (
    <ol className="contents-list">
      {sections.map((s) => (
        <li key={s.id}>
          <button
            type="button"
            aria-current={s.id === current ? "location" : undefined}
            onClick={() => go(s.id)}
          >
            <Inline text={s.title} />
          </button>
        </li>
      ))}
    </ol>
  );
}

/** The lesson's contents (spec 044): a rail beside the text while the Stepper is closed, a
 *  "Contents" button over the text while it is open. Buttons, not hash links: the hash is the
 *  page's route. */
export function LearnContents({ sections, rail }: { sections: Section[]; rail: boolean }) {
  const [current, setCurrent] = useCurrent(sections);
  const [open, setOpen] = useState(false);
  if (sections.length < 2) return null;
  const go = (id: string) => {
    document.getElementById(id)?.scrollIntoView({
      behavior: motionOn() ? "smooth" : "auto",
      block: "start",
    });
    setCurrent(id);
    setOpen(false);
  };
  if (rail) {
    return (
      <nav className="learn-contents rail ui" aria-label="Contents">
        <p className="contents-title">Contents</p>
        <List sections={sections} current={current} go={go} />
      </nav>
    );
  }
  return (
    <nav className="learn-contents folded" aria-label="Contents">
      <button
        type="button"
        className="btn btn-small"
        aria-expanded={open}
        onClick={() => setOpen(!open)}
      >
        Contents
      </button>
      {open && <List sections={sections} current={current} go={go} />}
    </nav>
  );
}

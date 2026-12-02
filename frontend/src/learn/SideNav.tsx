import { useEffect, useRef, useState } from "react";
import { useContentLang } from "../content/lang";
import { type Route, hrefOf } from "./router";
import { SECTION_TEXT, SYSTEM_SECTIONS, type SystemSection, itemsOf } from "./system/sections";
import "./side-nav.css";

/** The open areas, on a rail at the left (2026-12-02; they were links in the top bar), then
 *  System Design (spec 067), whose Patterns and Tools open into their items. On a narrow
 *  screen the rail becomes a row under the bar. */
const PRACTICE = [
  {
    area: "interviews",
    label: "Interviews",
    hint: "SQL interview problems",
    icon: "M4 5h16v11H8l-4 4z",
  },
  {
    area: "modeling",
    label: "Data modeling",
    hint: "Schemas and relationships",
    icon: "M4 4h7v7H4zM13 13h7v7h-7zM7.5 11v5.5H13",
  },
] as const;

const SYSTEM_ICONS: Record<SystemSection, string> = {
  roadmap: "M9 4 3 6v14l6-2 6 2 6-2V4l-6 2zM9 4v14M15 6v14",
  pattern: "M4 4h6v6H4zM14 4h6v6h-6zM4 14h6v6H4zM14 14h6v6h-6z",
  tool: "M14.5 5.5a4 4 0 0 0-5 5L4 16v4h4l5.5-5.5a4 4 0 0 0 5-5l-2.5 2.5-3-3z",
  cases: "M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM12 8a4 4 0 1 0 0 8 4 4 0 0 0 0-8z",
  mock: "M12 7v5l3 2M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18z",
};

const OPEN_KEY = "chalkline.sideNav.open";

function Icon({ d }: { d: string }) {
  return (
    <svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true">
      <path
        d={d}
        fill="none"
        stroke="currentColor"
        strokeWidth="1.7"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}

function readOpen(): SystemSection[] {
  try {
    return JSON.parse(localStorage.getItem(OPEN_KEY) ?? "[]");
  } catch {
    return [];
  }
}

export function SideNav({ route }: { route: Route }) {
  const [lang] = useContentLang();
  const [open, setOpen] = useState<SystemSection[]>(readOpen);
  const here = route.name === "system" ? route : null;
  // The section of the page you are on is open.
  const hereSection = here?.section;
  useEffect(() => {
    if (hereSection && itemsOf(hereSection).length > 0)
      setOpen((list) => (list.includes(hereSection) ? list : [...list, hereSection]));
  }, [hereSection]);
  // On a narrow screen the rail is a row that scrolls: bring the current page into view.
  const rail = useRef<HTMLElement>(null);
  const routeKey = JSON.stringify(route);
  // biome-ignore lint/correctness/useExhaustiveDependencies: runs again on every new page.
  useEffect(() => {
    if (!window.matchMedia("(max-width: 900px)").matches) return;
    const link = rail.current?.querySelector<HTMLElement>('[aria-current="page"], a.is-within');
    if (link && rail.current)
      rail.current.scrollLeft = link.offsetLeft - (rail.current.clientWidth - link.offsetWidth) / 2;
  }, [routeKey]);
  useEffect(() => localStorage.setItem(OPEN_KEY, JSON.stringify(open)), [open]);
  const toggle = (section: SystemSection) =>
    setOpen((list) =>
      list.includes(section) ? list.filter((s) => s !== section) : [...list, section],
    );

  return (
    <aside className="side-nav ui" ref={rail}>
      <nav aria-label="Practice">
        <p className="side-nav-label">Practice</p>
        {PRACTICE.map((item) => (
          <a
            key={item.area}
            href={hrefOf({ name: "practice", area: item.area })}
            aria-current={
              route.name === "practice" && route.area === item.area ? "page" : undefined
            }
          >
            <Icon d={item.icon} />
            <span>
              <strong>{item.label}</strong>
              <small>{item.hint}</small>
            </span>
          </a>
        ))}
      </nav>

      <nav aria-label="System Design">
        <p className="side-nav-label">System Design</p>
        {SYSTEM_SECTIONS.map((section) => {
          const items = itemsOf(section);
          const isOpen = open.includes(section);
          const onSection = here?.section === section;
          return (
            <div key={section} className="side-group">
              <div className="side-row">
                <a
                  href={hrefOf({ name: "system", section })}
                  aria-current={onSection && !here?.item ? "page" : undefined}
                  className={onSection ? "is-within" : undefined}
                >
                  <Icon d={SYSTEM_ICONS[section]} />
                  <span>
                    <strong>{SECTION_TEXT[section].label[lang]}</strong>
                  </span>
                </a>
                {items.length > 0 && (
                  <button
                    type="button"
                    className="side-toggle"
                    aria-expanded={isOpen}
                    aria-label={`${SECTION_TEXT[section].label[lang]}: ${isOpen ? "collapse" : "expand"}`}
                    onClick={() => toggle(section)}
                  >
                    <svg viewBox="0 0 12 12" width="12" height="12" aria-hidden="true">
                      <path
                        d="M4.5 2.5 8 6l-3.5 3.5"
                        fill="none"
                        stroke="currentColor"
                        strokeWidth="1.6"
                        strokeLinecap="round"
                        strokeLinejoin="round"
                      />
                    </svg>
                  </button>
                )}
              </div>
              {items.length > 0 && isOpen && (
                <ul className="side-sub">
                  {items.map((item) => (
                    <li key={item.id}>
                      <a
                        href={hrefOf({ name: "system", section, item: item.id })}
                        aria-current={onSection && here?.item === item.id ? "page" : undefined}
                      >
                        {item.label[lang]}
                      </a>
                    </li>
                  ))}
                </ul>
              )}
            </div>
          );
        })}
      </nav>
    </aside>
  );
}

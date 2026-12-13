import { useEffect, useState } from "react";
import { useContentLang } from "../content/lang";
import { PremiumLink } from "./AccountControls";
import { BrandLockup } from "./Brand";
import { INTERVIEWS_ONLY, type Route, hrefOf } from "./router";
import { SECTION_TEXT, SYSTEM_SECTIONS, type SystemSection, itemsOf } from "./system/sections";

const PRACTICE = [
  {
    area: "interviews",
    label: "Interviews",
    icon: "M4 5h16v11H8l-4 4z",
  },
  {
    area: "interview-reports",
    label: "Interview Q&A",
    icon: "M4 4h12l4 4v12H4zM8 10h8M8 14h8",
  },
  {
    area: "modeling",
    label: "Data modeling",
    icon: "M4 4h7v7H4zM13 13h7v7h-7zM7.5 11v5.5H13",
  },
  {
    area: "data-engineer",
    label: "Data Engineer",
    icon: "M4 6h16M4 12h16M4 18h16M7 4v4M12 10v4M17 16v4",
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

export function SideNav({
  route,
  signedIn,
  onClose,
  workspaceMenu,
}: { route: Route; signedIn: boolean; onClose?: () => void; workspaceMenu: boolean }) {
  const [lang] = useContentLang();
  const [open, setOpen] = useState<SystemSection[]>(readOpen);
  const closeText = route.name === "author" || lang === "vi" ? "Thu gọn" : "Collapse";
  const here = route.name === "system" ? route : null;
  // The section of the page you are on is open.
  const hereSection = here?.section;
  useEffect(() => {
    if (hereSection && itemsOf(hereSection).length > 0)
      setOpen((list) => (list.includes(hereSection) ? list : [...list, hereSection]));
  }, [hereSection]);
  useEffect(() => localStorage.setItem(OPEN_KEY, JSON.stringify(open)), [open]);
  const toggle = (section: SystemSection) =>
    setOpen((list) =>
      list.includes(section) ? list.filter((s) => s !== section) : [...list, section],
    );

  return (
    <aside className="side-nav ui">
      <div className="side-brand">
        <a href={hrefOf({ name: "home" })} aria-label="Chalkline, home">
          <BrandLockup height={28} onDark />
        </a>
        {onClose && (
          <button
            type="button"
            className={workspaceMenu ? "workspace-menu-toggle" : "side-close"}
            aria-label={workspaceMenu ? `${closeText} menu` : "Close navigation"}
            onClick={onClose}
          >
            {workspaceMenu ? <Icon d="M4 5h16v14H4zM9 5v14m7-10-3 3 3 3" /> : "×"}
          </button>
        )}
      </div>
      <div className="side-links">
        {!INTERVIEWS_ONLY && (
          <nav aria-label="Learning">
            <p className="side-nav-label">Learning</p>
            <a
              href={
                route.name === "home" && !signedIn ? "#courses-title" : hrefOf({ name: "home" })
              }
              aria-current={route.name === "home" || route.name === "course" ? "page" : undefined}
            >
              <Icon d="M12 5 3 8l9 3 9-3-9-3zM6 10v7l6 2 6-2v-7" />
              {signedIn && route.name !== "sandbox" ? "My learning" : "Courses"}
            </a>
            {onClose &&
              (route.name === "unit" || route.name === "draft-preview") &&
              route.step === "practice" && (
                <div className="side-sub">
                  <a href={hrefOf({ ...route, step: "learn" })}>View lesson</a>
                  <a href={hrefOf({ ...route, step: "quiz" })}>Xem quiz</a>
                </div>
              )}
          </nav>
        )}
        <nav aria-label="Practice">
          <p className="side-nav-label">Practice</p>
          {PRACTICE.filter((item) => !INTERVIEWS_ONLY || item.area !== "data-engineer").map(
            (item) => (
              <a
                key={item.area}
                href={hrefOf({ name: "practice", area: item.area })}
                aria-current={
                  route.name === "practice" && route.area === item.area ? "page" : undefined
                }
              >
                <Icon d={item.icon} />
                {item.area === "interview-reports" && lang === "vi"
                  ? "Câu hỏi phỏng vấn"
                  : item.label}
              </a>
            ),
          )}
          <a
            href={hrefOf({ name: "sandbox" })}
            aria-current={route.name === "sandbox" ? "page" : undefined}
          >
            <Icon d="M4 5h16v14H4zM8 9l3 3-3 3M13 15h3" />
            Sandbox
          </a>
        </nav>
        <nav aria-label="System Design">
          <p className="side-nav-label">System Design</p>
          {SYSTEM_SECTIONS.map((section) => {
            const items = itemsOf(section);
            const isOpen = open.includes(section);
            const onSection = here?.section === section;
            return (
              <div key={section} className="side-group">
                <a
                  href={hrefOf({ name: "system", section })}
                  aria-current={onSection && !here?.item ? "page" : undefined}
                  aria-expanded={items.length > 0 ? isOpen : undefined}
                  className={`side-row${onSection ? " is-within" : ""}`}
                  onClick={() => {
                    if (items.length === 0) return;
                    // On the section's own page the row folds and unfolds its list;
                    // from anywhere else it opens the page with the list unfolded.
                    if (onSection && !here?.item) toggle(section);
                    else setOpen((list) => (list.includes(section) ? list : [...list, section]));
                  }}
                >
                  <Icon d={SYSTEM_ICONS[section]} />
                  <span className="side-row-label">{SECTION_TEXT[section].label[lang]}</span>
                  {items.length > 0 && (
                    <svg
                      className="side-chevron"
                      viewBox="0 0 12 12"
                      width="12"
                      height="12"
                      aria-hidden="true"
                    >
                      <path
                        d="M4.5 2.5 8 6l-3.5 3.5"
                        fill="none"
                        stroke="currentColor"
                        strokeWidth="1.6"
                        strokeLinecap="round"
                        strokeLinejoin="round"
                      />
                    </svg>
                  )}
                </a>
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
        {!INTERVIEWS_ONLY && <PremiumLink current={route.name === "pricing"} />}
      </div>
    </aside>
  );
}

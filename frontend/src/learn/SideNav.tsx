import { type Route, hrefOf } from "./router";
import "./side-nav.css";

/** The open areas, on a rail at the left (2026-12-02; they were links in the top bar).
 *  On a narrow screen the rail becomes a row under the bar. */
const ITEMS = [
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

export function SideNav({ route }: { route: Route }) {
  return (
    <aside className="side-nav ui">
      <nav aria-label="Practice">
        <p className="side-nav-label">Practice</p>
        {ITEMS.map((item) => (
          <a
            key={item.area}
            href={hrefOf({ name: "practice", area: item.area })}
            aria-current={
              route.name === "practice" && route.area === item.area ? "page" : undefined
            }
          >
            <svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true">
              <path
                d={item.icon}
                fill="none"
                stroke="currentColor"
                strokeWidth="1.7"
                strokeLinecap="round"
                strokeLinejoin="round"
              />
            </svg>
            <span>
              <strong>{item.label}</strong>
              <small>{item.hint}</small>
            </span>
          </a>
        ))}
      </nav>
    </aside>
  );
}

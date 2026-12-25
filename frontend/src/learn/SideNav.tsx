import { useContentLang } from "../content/lang";
import { PremiumLink } from "./AccountControls";
import { BrandLockup } from "./Brand";
import { INTERVIEWS_ONLY, type Route, hrefOf } from "./router";

function Icon({ d, size = 18 }: { d: string; size?: number }) {
  return (
    <svg viewBox="0 0 24 24" width={size} height={size} aria-hidden="true">
      <path
        d={d}
        fill="none"
        stroke="currentColor"
        strokeWidth="1.65"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}

/** Unified Pin-Push & Intent-Hover Expanding Rail Sidebar (Supabase Studio / Linear pattern).
 *  Flat 4-group, <=10-item directory with constant (X, Y) icon coordinates between 56px rail
 *  and 240px expanded panel so icons never shift when hovering or pinning. */
export function SideNav({
  route,
  signedIn,
  expanded,
  pinned = false,
  floating = false,
  mobile = false,
  onTogglePin,
  onClose,
  onNavigate,
  onOpenPalette,
  onPointerEnter,
  onPointerLeave,
}: {
  route: Route;
  signedIn: boolean;
  expanded: boolean;
  pinned?: boolean;
  floating?: boolean;
  mobile?: boolean;
  onTogglePin?: () => void;
  onClose?: () => void;
  onNavigate?: () => void;
  onOpenPalette: () => void;
  onPointerEnter?: (event: React.PointerEvent<HTMLElement>) => void;
  onPointerLeave?: () => void;
}) {
  const [lang] = useContentLang();
  const hereSystem = route.name === "system" ? route : null;
  const inScenarios =
    (route.name === "practice" && route.area === "scenarios") || hereSystem?.section === "cases";

  const pinLabel = pinned
    ? lang === "vi"
      ? "Thu gọn thành thanh icon ([)"
      : "Collapse to rail ([)"
    : lang === "vi"
      ? "Ghim menu mở rộng ([)"
      : "Pin sidebar open ([)";

  const navClick = () => {
    onNavigate?.();
    if (mobile && onClose) onClose();
  };

  return (
    <aside
      className="side-nav ui"
      aria-label="Primary navigation"
      data-collapsed={expanded ? undefined : ""}
      data-floating={floating ? "" : undefined}
      data-mobile={mobile ? "" : undefined}
      onPointerEnter={onPointerEnter}
      onPointerLeave={onPointerLeave}
    >
      <div className="side-brand">
        <a
          href={hrefOf({ name: "home" })}
          className="side-brand-link"
          aria-label="Chalkline, home"
          onClick={navClick}
        >
          {expanded ? (
            <BrandLockup height={23} onDark />
          ) : (
            <span className="side-brand-mono" aria-hidden="true">
              c<span className="side-brand-dot">.</span>
            </span>
          )}
        </a>
        {expanded && mobile && onClose && (
          <button
            type="button"
            className="side-icon-toggle"
            aria-label={lang === "vi" ? "Đóng menu" : "Close menu"}
            onClick={onClose}
          >
            <Icon d="M6 6l12 12M18 6 6 18" size={16} />
          </button>
        )}
        {expanded && !mobile && onTogglePin && (
          <button
            type="button"
            className="side-icon-toggle"
            aria-label={pinLabel}
            title={pinLabel}
            onClick={onTogglePin}
          >
            <Icon
              d={pinned ? "M4 5h16v14H4zM9 5v14m6-9-2 2 2 2" : "M4 5h16v14H4zM9 5v14m4-5 2-2-2-2"}
              size={16}
            />
          </button>
        )}
      </div>

      <div className="side-search-wrap">
        <button
          type="button"
          className="side-search-btn"
          aria-label={lang === "vi" ? "Tìm nhanh (Ctrl+K)" : "Quick jump (Ctrl+K)"}
          onClick={() => {
            onNavigate?.();
            if (mobile && onClose) onClose();
            onOpenPalette();
          }}
        >
          <Icon d="M11 4a7 7 0 1 0 0 14 7 7 0 0 0 0-14zM20 20l-3.5-3.5" size={18} />
          <span className="side-search-rest">
            <span className="side-search-label">{lang === "vi" ? "Tìm nhanh…" : "Jump to…"}</span>
            <kbd className="side-kbd">Ctrl K</kbd>
          </span>
        </button>
      </div>

      <div className="side-links">
        {!INTERVIEWS_ONLY && (
          <nav aria-label="Learning">
            <p className="side-group-head">
              <span>Learning</span>
            </p>
            <a
              href={
                route.name === "home" && !signedIn ? "#courses-title" : hrefOf({ name: "home" })
              }
              aria-current={route.name === "home" || route.name === "course" ? "page" : undefined}
              onClick={navClick}
            >
              <Icon d="M12 5 3 8l9 3 9-3-9-3zM6 10v7l6 2 6-2v-7" />
              <span className="side-row-label">
                {signedIn && route.name !== "sandbox" ? "My learning" : "Courses"}
              </span>
            </a>
          </nav>
        )}

        <nav aria-label="Full-Loop">
          <p className="side-group-head">
            <span>Full-Loop</span>
          </p>
          <a
            href={hrefOf({ name: "practice", area: "scenarios" })}
            aria-current={inScenarios ? "page" : undefined}
            className="side-featured-link"
            onClick={navClick}
          >
            <Icon d="M4 7h4v4H4zM16 7h4v4h-4zM10 15h4v4h-4zM8 9h8M18 11v2a4 4 0 0 1-4 4M6 11v2a4 4 0 0 0 4 4" />
            <span className="side-row-label">End-to-End Scenarios</span>
          </a>
        </nav>

        <nav aria-label="Practice">
          <p className="side-group-head">
            <span>Practice</span>
          </p>
          <a
            href={hrefOf({ name: "practice", area: "interviews" })}
            aria-current={
              route.name === "practice" && route.area === "interviews" ? "page" : undefined
            }
            onClick={navClick}
          >
            <Icon d="M4 5h16v11H8l-4 4z" />
            <span className="side-row-label">SQL &amp; Python / Spark</span>
          </a>
          <a
            href={hrefOf({ name: "practice", area: "modeling" })}
            aria-current={
              route.name === "practice" && route.area === "modeling" ? "page" : undefined
            }
            onClick={navClick}
          >
            <Icon d="M4 4h7v7H4zM13 13h7v7h-7zM7.5 11v5.5H13" />
            <span className="side-row-label">Data Modeling</span>
          </a>
          <a
            href={hrefOf({ name: "practice", area: "troubleshooting" })}
            aria-current={
              route.name === "practice" && route.area === "troubleshooting" ? "page" : undefined
            }
            onClick={navClick}
          >
            <Icon d="M12 9v4m0 4h.01M10.3 3.9 2.6 17.5A2 2 0 0 0 4.3 20.5h15.4a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z" />
            <span className="side-row-label">Troubleshooting</span>
          </a>
          {!INTERVIEWS_ONLY && (
            <a
              href={hrefOf({ name: "practice", area: "data-engineer" })}
              aria-current={
                route.name === "practice" && route.area === "data-engineer" ? "page" : undefined
              }
              onClick={navClick}
            >
              <Icon d="M4 6h16M4 12h16M4 18h16M7 4v4M12 10v4M17 16v4" />
              <span className="side-row-label">Data Engineer</span>
            </a>
          )}
          <a
            href={hrefOf({ name: "sandbox" })}
            aria-current={route.name === "sandbox" ? "page" : undefined}
            onClick={navClick}
          >
            <Icon d="M4 5h16v14H4zM8 9l3 3-3 3M13 15h3" />
            <span className="side-row-label">Sandbox</span>
          </a>
        </nav>

        <nav aria-label="System Design">
          <p className="side-group-head">
            <span>System Design</span>
          </p>
          <a
            href={hrefOf({ name: "system", section: "roadmap" })}
            aria-current={hereSystem?.section === "roadmap" ? "page" : undefined}
            onClick={navClick}
          >
            <Icon d="M9 4 3 6v14l6-2 6 2 6-2V4l-6 2zM9 4v14M15 6v14" />
            <span className="side-row-label">Roadmap</span>
          </a>
          <a
            href={hrefOf({ name: "system", section: "pattern" })}
            aria-current={hereSystem?.section === "pattern" ? "page" : undefined}
            onClick={navClick}
          >
            <Icon d="M4 4h6v6H4zM14 4h6v6h-6zM4 14h6v6H4zM14 14h6v6h-6z" />
            <span className="side-row-label">Patterns &amp; Principles</span>
          </a>
          <a
            href={hrefOf({ name: "system", section: "tool" })}
            aria-current={hereSystem?.section === "tool" ? "page" : undefined}
            onClick={navClick}
          >
            <Icon d="M14.5 5.5a4 4 0 0 0-5 5L4 16v4h4l5.5-5.5a4 4 0 0 0 5-5l-2.5 2.5-3-3z" />
            <span className="side-row-label">Tools</span>
          </a>
        </nav>

        <nav aria-label="Interview Hub">
          <p className="side-group-head">
            <span>Interview Hub</span>
          </p>
          <a
            href={hrefOf({ name: "practice", area: "interview-reports" })}
            aria-current={
              route.name === "practice" && route.area === "interview-reports" ? "page" : undefined
            }
            onClick={navClick}
          >
            <Icon d="M4 4h12l4 4v12H4zM8 10h8M8 14h8" />
            <span className="side-row-label">Interview Q&amp;A</span>
          </a>
          <a
            href={hrefOf({ name: "practice", area: "compare" })}
            aria-current={
              route.name === "practice" && route.area === "compare" ? "page" : undefined
            }
            onClick={navClick}
          >
            <Icon d="M8 6H4v12h4M16 6h4v12h-4M12 4v16" />
            <span className="side-row-label">Compare &amp; Trade-offs</span>
          </a>
        </nav>
      </div>

      {!INTERVIEWS_ONLY && expanded && (
        <div className="side-footer">
          <PremiumLink current={route.name === "pricing"} />
        </div>
      )}
    </aside>
  );
}

import { useState } from "react";
import { useContentLang } from "../content/lang";
import { PremiumLink } from "./AccountControls";
import { BrandLockup } from "./Brand";
import { INTERVIEWS_ONLY, type Route, hrefOf } from "./router";

function Icon({ d, size = 17 }: { d: string; size?: number }) {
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

const SCENARIO_ITEMS = [
  { id: "ecommerce-platform", label: { vi: "ShopFlow · E-Commerce", en: "ShopFlow · E-Commerce" } },
  {
    id: "clickstream-analytics",
    label: { vi: "PulseWeb · Clickstream", en: "PulseWeb · Clickstream" },
  },
  { id: "ride-hailing", label: { vi: "VeloRide · Ride-Hailing", en: "VeloRide · Ride-Hailing" } },
] as const;

const TOOL_ITEMS = [
  { id: "lakehouse", label: "Iceberg / Delta" },
  { id: "kafka", label: "Kafka" },
  { id: "spark", label: "Spark" },
  { id: "dbt", label: "dbt" },
  { id: "airflow", label: "Airflow" },
  { id: "warehouse", label: "Snowflake / BigQuery" },
] as const;

/** Hybrid Icon Rail + Two-Level Accordion Sidebar aligned with the Data Engineering journey.
 *  In `rail` mode (56px), items show centered icons with instant right-side tooltips.
 *  In `expanded` mode (248px), groups expand cleanly with optional 2nd-level accordions. */
export function SideNav({
  route,
  signedIn,
  rail = false,
  overlay = false,
  onToggleRail,
  onClose,
  onOpenPalette,
}: {
  route: Route;
  signedIn: boolean;
  rail?: boolean;
  overlay?: boolean;
  onToggleRail?: () => void;
  onClose?: () => void;
  onOpenPalette: () => void;
}) {
  const [lang] = useContentLang();
  const hereSystem = route.name === "system" ? route : null;
  const inScenarios =
    (route.name === "practice" && route.area === "scenarios") || hereSystem?.section === "cases";
  const inTools = hereSystem?.section === "tool";

  const [openScenarios, setOpenScenarios] = useState(inScenarios);
  const [openTools, setOpenTools] = useState(inTools);

  const toggleLabel = rail
    ? lang === "vi"
      ? "Mở rộng menu ([)"
      : "Expand sidebar ([)"
    : overlay
      ? lang === "vi"
        ? "Đóng menu (Esc)"
        : "Close menu (Esc)"
      : lang === "vi"
        ? "Thu gọn menu ([)"
        : "Collapse sidebar ([)";

  const navLinkClick = () => {
    if (overlay && onClose) onClose();
  };

  return (
    <aside
      className={`side-nav ui${rail ? " is-rail" : ""}${overlay ? " is-overlay" : ""}`}
      aria-label="Primary navigation"
    >
      <div className="side-brand">
        {rail ? (
          onToggleRail && (
            <button
              type="button"
              className="side-rail-expand"
              data-tip={toggleLabel}
              aria-label={toggleLabel}
              onClick={onToggleRail}
            >
              <Icon d="M4 5h16v14H4zM9 5v14m4-5 2-2-2-2" size={16} />
            </button>
          )
        ) : (
          <>
            <a
              href={hrefOf({ name: "home" })}
              className="side-brand-link"
              aria-label="Chalkline, home"
              onClick={navLinkClick}
            >
              <BrandLockup height={24} onDark />
            </a>
            {(onClose || onToggleRail) && (
              <button
                type="button"
                className="side-icon-toggle"
                aria-label={toggleLabel}
                title={toggleLabel}
                onClick={overlay && onClose ? onClose : onToggleRail}
              >
                <Icon
                  d={overlay ? "M6 6l12 12M18 6 6 18" : "M4 5h16v14H4zM9 5v14m6-9-2 2 2 2"}
                  size={16}
                />
              </button>
            )}
          </>
        )}
      </div>

      <div className="side-search-wrap">
        <button
          type="button"
          className="side-search-btn"
          data-tip={lang === "vi" ? "Tìm nhanh (Ctrl+K)" : "Quick jump (Ctrl+K)"}
          aria-label={lang === "vi" ? "Tìm nhanh" : "Quick jump"}
          onClick={() => {
            if (overlay && onClose) onClose();
            onOpenPalette();
          }}
        >
          <Icon d="M11 4a7 7 0 1 0 0 14 7 7 0 0 0 0-14zM20 20l-3.5-3.5" size={15} />
          {!rail && (
            <>
              <span className="side-search-label">{lang === "vi" ? "Tìm nhanh…" : "Jump to…"}</span>
              <kbd className="side-kbd">Ctrl K</kbd>
            </>
          )}
        </button>
      </div>

      <div className="side-links">
        {!INTERVIEWS_ONLY && (
          <nav aria-label="Learning">
            {!rail && <p className="side-nav-label">Learning</p>}
            <a
              href={
                route.name === "home" && !signedIn ? "#courses-title" : hrefOf({ name: "home" })
              }
              aria-current={route.name === "home" || route.name === "course" ? "page" : undefined}
              data-tip={signedIn && route.name !== "sandbox" ? "My learning" : "Courses"}
              onClick={navLinkClick}
            >
              <Icon d="M12 5 3 8l9 3 9-3-9-3zM6 10v7l6 2 6-2v-7" />
              {!rail && (
                <span className="side-row-label">
                  {signedIn && route.name !== "sandbox" ? "My learning" : "Courses"}
                </span>
              )}
            </a>
          </nav>
        )}

        <nav aria-label="Full-Loop">
          {!rail && <p className="side-nav-label">Full-Loop</p>}
          <div className="side-item-row">
            <a
              href={hrefOf({ name: "practice", area: "scenarios" })}
              aria-current={
                inScenarios && !(route.name === "practice" && route.item) ? "page" : undefined
              }
              className={inScenarios ? "side-featured-link is-within" : "side-featured-link"}
              data-tip="End-to-End Scenarios"
              onClick={navLinkClick}
            >
              <Icon d="M4 7h4v4H4zM16 7h4v4h-4zM10 15h4v4h-4zM8 9h8M18 11v2a4 4 0 0 1-4 4M6 11v2a4 4 0 0 0 4 4" />
              {!rail && <span className="side-row-label">End-to-End Scenarios</span>}
            </a>
            {!rail && (
              <button
                type="button"
                className="side-acc-btn"
                aria-expanded={openScenarios}
                aria-label="Toggle scenarios list"
                onClick={() => setOpenScenarios((v) => !v)}
              >
                <Icon d="m9 6 6 6-6 6" size={14} />
              </button>
            )}
          </div>
          {!rail && openScenarios && (
            <ul className="side-sub">
              {SCENARIO_ITEMS.map((sc) => (
                <li key={sc.id}>
                  <a
                    href={hrefOf({ name: "practice", area: "scenarios", item: sc.id })}
                    aria-current={
                      route.name === "practice" &&
                      route.area === "scenarios" &&
                      route.item === sc.id
                        ? "page"
                        : undefined
                    }
                    onClick={navLinkClick}
                  >
                    {sc.label[lang]}
                  </a>
                </li>
              ))}
            </ul>
          )}
        </nav>

        <nav aria-label="Practice">
          {!rail && <p className="side-nav-label">Practice</p>}
          <a
            href={hrefOf({ name: "practice", area: "interviews" })}
            aria-current={
              route.name === "practice" && route.area === "interviews" ? "page" : undefined
            }
            data-tip="SQL & Python / Spark"
            onClick={navLinkClick}
          >
            <Icon d="M4 5h16v11H8l-4 4z" />
            {!rail && <span className="side-row-label">SQL &amp; Python / Spark</span>}
          </a>
          <a
            href={hrefOf({ name: "practice", area: "modeling" })}
            aria-current={
              route.name === "practice" && route.area === "modeling" ? "page" : undefined
            }
            data-tip="Data Modeling"
            onClick={navLinkClick}
          >
            <Icon d="M4 4h7v7H4zM13 13h7v7h-7zM7.5 11v5.5H13" />
            {!rail && <span className="side-row-label">Data Modeling</span>}
          </a>
          <a
            href={hrefOf({ name: "practice", area: "troubleshooting" })}
            aria-current={
              route.name === "practice" && route.area === "troubleshooting" ? "page" : undefined
            }
            data-tip="Troubleshooting"
            onClick={navLinkClick}
          >
            <Icon d="M12 9v4m0 4h.01M10.3 3.9 2.6 17.5A2 2 0 0 0 4.3 20.5h15.4a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z" />
            {!rail && <span className="side-row-label">Troubleshooting</span>}
          </a>
          {!INTERVIEWS_ONLY && (
            <a
              href={hrefOf({ name: "practice", area: "data-engineer" })}
              aria-current={
                route.name === "practice" && route.area === "data-engineer" ? "page" : undefined
              }
              data-tip="Data Engineer"
              onClick={navLinkClick}
            >
              <Icon d="M4 6h16M4 12h16M4 18h16M7 4v4M12 10v4M17 16v4" />
              {!rail && <span className="side-row-label">Data Engineer</span>}
            </a>
          )}
          <a
            href={hrefOf({ name: "sandbox" })}
            aria-current={route.name === "sandbox" ? "page" : undefined}
            data-tip="SQL Sandbox"
            onClick={navLinkClick}
          >
            <Icon d="M4 5h16v14H4zM8 9l3 3-3 3M13 15h3" />
            {!rail && <span className="side-row-label">Sandbox</span>}
          </a>
        </nav>

        <nav aria-label="System Design">
          {!rail && <p className="side-nav-label">System Design</p>}
          <a
            href={hrefOf({ name: "system", section: "roadmap" })}
            aria-current={hereSystem?.section === "roadmap" ? "page" : undefined}
            data-tip="Roadmap"
            onClick={navLinkClick}
          >
            <Icon d="M9 4 3 6v14l6-2 6 2 6-2V4l-6 2zM9 4v14M15 6v14" />
            {!rail && <span className="side-row-label">Roadmap</span>}
          </a>
          <a
            href={hrefOf({ name: "system", section: "pattern" })}
            aria-current={hereSystem?.section === "pattern" ? "page" : undefined}
            data-tip="Patterns & Principles"
            onClick={navLinkClick}
          >
            <Icon d="M4 4h6v6H4zM14 4h6v6h-6zM4 14h6v6H4zM14 14h6v6h-6z" />
            {!rail && <span className="side-row-label">Patterns &amp; Principles</span>}
          </a>
          <div className="side-item-row">
            <a
              href={hrefOf({ name: "system", section: "tool" })}
              aria-current={inTools && !hereSystem?.item ? "page" : undefined}
              className={inTools ? "is-within" : undefined}
              data-tip="Tools"
              onClick={navLinkClick}
            >
              <Icon d="M14.5 5.5a4 4 0 0 0-5 5L4 16v4h4l5.5-5.5a4 4 0 0 0 5-5l-2.5 2.5-3-3z" />
              {!rail && <span className="side-row-label">Tools</span>}
            </a>
            {!rail && (
              <button
                type="button"
                className="side-acc-btn"
                aria-expanded={openTools}
                aria-label="Toggle tools list"
                onClick={() => setOpenTools((v) => !v)}
              >
                <Icon d="m9 6 6 6-6 6" size={14} />
              </button>
            )}
          </div>
          {!rail && openTools && (
            <ul className="side-sub">
              {TOOL_ITEMS.map((t) => (
                <li key={t.id}>
                  <a
                    href={hrefOf({ name: "system", section: "tool", item: t.id })}
                    aria-current={
                      hereSystem?.section === "tool" && hereSystem?.item === t.id
                        ? "page"
                        : undefined
                    }
                    onClick={navLinkClick}
                  >
                    {t.label}
                  </a>
                </li>
              ))}
            </ul>
          )}
        </nav>

        <nav aria-label="Interview Hub">
          {!rail && <p className="side-nav-label">Interview Hub</p>}
          <a
            href={hrefOf({ name: "practice", area: "interview-reports" })}
            aria-current={
              route.name === "practice" && route.area === "interview-reports" ? "page" : undefined
            }
            data-tip="Interview Q&A"
            onClick={navLinkClick}
          >
            <Icon d="M4 4h12l4 4v12H4zM8 10h8M8 14h8" />
            {!rail && <span className="side-row-label">Interview Q&amp;A</span>}
          </a>
          <a
            href={hrefOf({ name: "practice", area: "compare" })}
            aria-current={
              route.name === "practice" && route.area === "compare" ? "page" : undefined
            }
            data-tip="Compare & Trade-offs"
            onClick={navLinkClick}
          >
            <Icon d="M8 6H4v12h4M16 6h4v12h-4M12 4v16" />
            {!rail && <span className="side-row-label">Compare &amp; Trade-offs</span>}
          </a>
        </nav>
      </div>

      <div className="side-footer">
        {!INTERVIEWS_ONLY && !rail && <PremiumLink current={route.name === "pricing"} />}
      </div>
    </aside>
  );
}

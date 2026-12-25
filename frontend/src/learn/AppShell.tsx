import { type ReactNode, useEffect, useState } from "react";
import { useMedia } from "../theme";
import { AccountControls } from "./AccountControls";
import { CommandPalette } from "./CommandPalette";
import { PageActionsContext } from "./PageActions";
import { SideNav } from "./SideNav";
import type { Route } from "./router";
import "./app-shell.css";

const COLLAPSE_KEY = "chalkline.navCollapsed";

function readCollapsed(): boolean {
  try {
    return localStorage.getItem(COLLAPSE_KEY) === "1";
  } catch {
    return false;
  }
}

export function AppShell({
  route,
  name,
  author = false,
  onSignIn,
  onSignOut,
  children,
}: {
  route: Route;
  name: string | null;
  /** Shows the authoring link in the account menu (spec 068). */
  author?: boolean;
  onSignIn: () => void;
  onSignOut: () => void;
  children: ReactNode;
}) {
  const small = useMedia("(max-width: 860px)");
  // Workspace screens lock the sidebar column to a slim 56px icon rail so editors get maximum width.
  const practiceProblem =
    route.name === "practice" &&
    (route.area === "interviews" || route.area === "modeling" || route.area === "scenarios") &&
    Boolean(route.item);
  const studio = route.name === "author";
  const systemDetail =
    route.name === "system" &&
    Boolean(route.item || route.q) &&
    !(route.section === "pattern" && route.item === "library");
  const workspace = studio || practiceProblem || route.name === "sandbox" || systemDetail;

  const [collapsed, setCollapsed] = useState<boolean>(readCollapsed);
  const [overlayOpen, setOverlayOpen] = useState(false);
  const [paletteOpen, setPaletteOpen] = useState(false);

  const toggleRail = () => {
    if (small || workspace) {
      setOverlayOpen((open) => !open);
      return;
    }
    setCollapsed((prev) => {
      const next = !prev;
      try {
        localStorage.setItem(COLLAPSE_KEY, next ? "1" : "0");
      } catch {
        // ignore storage errors
      }
      return next;
    });
  };

  // Close overlays when navigating.
  // biome-ignore lint/correctness/useExhaustiveDependencies: close overlay on every route change.
  useEffect(() => {
    setOverlayOpen(false);
  }, [route]);

  // Global keyboard shortcuts: Ctrl/Cmd+K for quick jump, "[" to toggle sidebar rail.
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        setOverlayOpen(false);
        setPaletteOpen((open) => !open);
        return;
      }
      if (e.key === "Escape" && overlayOpen) {
        e.preventDefault();
        setOverlayOpen(false);
        return;
      }
      if (e.key !== "[" || e.ctrlKey || e.metaKey || e.altKey) return;
      const target = e.target as HTMLElement | null;
      if (target?.closest("input, textarea, select, dialog, .cm-editor, [contenteditable]")) {
        return;
      }
      e.preventDefault();
      if (small || workspace) {
        setOverlayOpen((open) => !open);
      } else {
        setCollapsed((prev) => {
          const next = !prev;
          try {
            localStorage.setItem(COLLAPSE_KEY, next ? "1" : "0");
          } catch {
            // ignore
          }
          return next;
        });
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [overlayOpen, small, workspace]);

  const showRail = !small && (workspace || collapsed);

  const headerMenu = small && !studio && (
    <button
      type="button"
      className="shell-menu-button"
      aria-label="Open menu"
      aria-expanded={overlayOpen}
      onClick={() => setOverlayOpen(true)}
    >
      <svg
        viewBox="0 0 16 16"
        width="16"
        height="16"
        aria-hidden="true"
        fill="none"
        stroke="currentColor"
        strokeWidth="1.5"
      >
        <path d="M2 4h12M2 8h12M2 12h12" />
      </svg>
    </button>
  );

  const account = (
    <AccountControls
      route={route}
      name={name}
      author={author}
      onSignIn={onSignIn}
      onSignOut={onSignOut}
    />
  );

  return (
    <div
      className="learn app-shell"
      data-rail={showRail || undefined}
      data-workspace={workspace || undefined}
    >
      {!small && (
        <SideNav
          route={route}
          signedIn={name !== null}
          rail={showRail}
          onToggleRail={toggleRail}
          onOpenPalette={() => setPaletteOpen(true)}
        />
      )}

      {overlayOpen && (
        <div className="side-overlay-root">
          <button
            type="button"
            className="side-overlay-scrim"
            tabIndex={-1}
            aria-hidden="true"
            onClick={() => setOverlayOpen(false)}
          />
          <SideNav
            route={route}
            signedIn={name !== null}
            overlay
            onClose={() => setOverlayOpen(false)}
            onOpenPalette={() => setPaletteOpen(true)}
          />
        </div>
      )}

      <div className="app-shell-main">
        <PageActionsContext.Provider value={{ headerMenu, toolbar: null, account }}>
          {children}
        </PageActionsContext.Provider>
      </div>

      <CommandPalette open={paletteOpen} onClose={() => setPaletteOpen(false)} />
    </div>
  );
}

import { type PointerEvent, type ReactNode, useCallback, useEffect, useRef, useState } from "react";
import { useMedia } from "../theme";
import { AccountControls } from "./AccountControls";
import { CommandPalette } from "./CommandPalette";
import { PageActionsContext } from "./PageActions";
import { SideNav } from "./SideNav";
import type { Route } from "./router";
import "./app-shell.css";

const COLLAPSE_KEY = "chalkline.navCollapsed";
const HOVER_DELAY_MS = 110;

function readCollapsed(): boolean {
  try {
    return localStorage.getItem(COLLAPSE_KEY) === "1";
  } catch {
    return false;
  }
}

/** Unified Pin-Push & Intent-Hover Expanding Rail shell:
 *  - Library/Overview screens: pinned 240px push sidebar by default (unpin to 56px rail with `[`).
 *  - Workspace screens: 56px rail slot; hovering (110ms intent delay) or pressing `[` floats
 *    the 240px panel over the left edge with zero icon shift and no dark scrim. */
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
  const [hoverOpen, setHoverOpen] = useState(false);
  const [keyOpen, setKeyOpen] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);
  const [paletteOpen, setPaletteOpen] = useState(false);
  const hoverTimer = useRef<number | null>(null);

  const clearHoverTimer = useCallback(() => {
    if (hoverTimer.current !== null) {
      window.clearTimeout(hoverTimer.current);
      hoverTimer.current = null;
    }
  }, []);

  const collapseFloating = useCallback(() => {
    clearHoverTimer();
    setHoverOpen(false);
    setKeyOpen(false);
  }, [clearHoverTimer]);

  useEffect(() => clearHoverTimer, [clearHoverTimer]);

  // Collapse floating expansion on every route change.
  // biome-ignore lint/correctness/useExhaustiveDependencies: reset floating menu on navigation.
  useEffect(() => {
    collapseFloating();
    setMobileOpen(false);
  }, [route, collapseFloating]);

  const pinned = !small && !workspace && !collapsed;
  const expanded = pinned || hoverOpen || keyOpen;
  const floating = !small && !pinned && expanded;

  const togglePin = useCallback(() => {
    if (small || workspace) {
      setKeyOpen((open) => !open);
      return;
    }
    collapseFloating();
    setCollapsed((prev) => {
      const next = !prev;
      try {
        localStorage.setItem(COLLAPSE_KEY, next ? "1" : "0");
      } catch {
        // ignore storage errors
      }
      return next;
    });
  }, [small, workspace, collapseFloating]);

  const handlePointerEnter = useCallback(
    (event: PointerEvent<HTMLElement>) => {
      if (small || pinned || event.pointerType === "touch") return;
      clearHoverTimer();
      hoverTimer.current = window.setTimeout(() => {
        setHoverOpen(true);
        hoverTimer.current = null;
      }, HOVER_DELAY_MS);
    },
    [small, pinned, clearHoverTimer],
  );

  const handlePointerLeave = useCallback(() => {
    clearHoverTimer();
    setHoverOpen(false);
  }, [clearHoverTimer]);

  // Global keyboard shortcuts: Ctrl/Cmd+K for Quick Jump, "[" to toggle/peek sidebar, Esc to close.
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        collapseFloating();
        setMobileOpen(false);
        setPaletteOpen((open) => !open);
        return;
      }
      if (e.key === "Escape" && (keyOpen || mobileOpen)) {
        e.preventDefault();
        collapseFloating();
        setMobileOpen(false);
        return;
      }
      if (e.key !== "[" || e.ctrlKey || e.metaKey || e.altKey) return;
      const target = e.target as HTMLElement | null;
      if (target?.closest("input, textarea, select, dialog, .cm-editor, [contenteditable]")) {
        return;
      }
      e.preventDefault();
      if (small) {
        setMobileOpen((open) => !open);
      } else {
        togglePin();
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [keyOpen, mobileOpen, small, togglePin, collapseFloating]);

  const headerMenu = small && !studio && (
    <button
      type="button"
      className="shell-menu-button"
      aria-label="Open menu"
      aria-expanded={mobileOpen}
      onClick={() => setMobileOpen(true)}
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
      data-rail={!small && !pinned ? "" : undefined}
      data-workspace={workspace || undefined}
    >
      {!small && (
        <div className="side-rail-slot" data-pinned={pinned ? "" : undefined}>
          <SideNav
            route={route}
            signedIn={name !== null}
            expanded={expanded}
            pinned={pinned}
            floating={floating}
            onTogglePin={!workspace ? togglePin : undefined}
            onNavigate={collapseFloating}
            onOpenPalette={() => setPaletteOpen(true)}
            onPointerEnter={handlePointerEnter}
            onPointerLeave={handlePointerLeave}
          />
        </div>
      )}

      {small && mobileOpen && (
        <div className="side-overlay-root">
          <button
            type="button"
            className="side-overlay-scrim"
            tabIndex={-1}
            aria-hidden="true"
            onClick={() => setMobileOpen(false)}
          />
          <SideNav
            route={route}
            signedIn={name !== null}
            expanded
            mobile
            onClose={() => setMobileOpen(false)}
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

export type Theme = "dark" | "light";

const KEY = "sqlstepper.theme";

export function readTheme(): Theme {
  try {
    return localStorage.getItem(KEY) === "light" ? "light" : "dark";
  } catch {
    return "dark";
  }
}

const SIDEBAR_KEY = "sqlstepper.sidebar";

export function readSidebarOpen(): boolean {
  try {
    return localStorage.getItem(SIDEBAR_KEY) !== "closed";
  } catch {
    return true;
  }
}

export function writeSidebarOpen(open: boolean): void {
  try {
    localStorage.setItem(SIDEBAR_KEY, open ? "open" : "closed");
  } catch {
    // Not remembered; the panel still toggles for this visit.
  }
}

export function applyTheme(theme: Theme): void {
  document.documentElement.dataset.theme = theme;
  try {
    localStorage.setItem(KEY, theme);
  } catch {
    // Not remembered; the theme still applies for this visit.
  }
}

const EDITOR_SHARE_KEY = "sqlstepper.editor-share";

/** The editor's share of the work area when it sits on the right (spec 017). */
export function clampEditorShare(share: number): number {
  return Math.min(Math.max(share, 0.25), 0.6);
}

export function readEditorShare(): number {
  try {
    const stored = Number.parseFloat(localStorage.getItem(EDITOR_SHARE_KEY) ?? "");
    return Number.isFinite(stored) ? clampEditorShare(stored) : 0.35;
  } catch {
    return 0.35;
  }
}

export function writeEditorShare(share: number): void {
  try {
    localStorage.setItem(EDITOR_SHARE_KEY, String(clampEditorShare(share)));
  } catch {
    // Not remembered; the width still applies for this visit.
  }
}

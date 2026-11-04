import { useEffect, useState } from "react";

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

const MOTION_KEY = "sqlstepper.motion";

/** Motion (spec 022): on or off. Without a choice of the user, the system's reduced-motion
 *  setting decides (Windows "Animation effects" off counts as reduced). */
export function readMotion(): boolean {
  try {
    const stored = localStorage.getItem(MOTION_KEY);
    if (stored === "on" || stored === "off") return stored === "on";
  } catch {
    // No storage: follow the system.
  }
  return !window.matchMedia?.("(prefers-reduced-motion: reduce)").matches;
}

/** Sent on window when motion is switched; every motion switch on the page follows it. */
export const MOTION_EVENT = "stepwise:motion";

/** Motion also governs the cursor glow (spec 042): one switch for every effect. */
export function applyMotion(on: boolean, remember: boolean): void {
  if (on) document.documentElement.dataset.motion = "on";
  else delete document.documentElement.dataset.motion;
  window.dispatchEvent(new CustomEvent(MOTION_EVENT, { detail: on }));
  if (!remember) return;
  try {
    localStorage.setItem(MOTION_KEY, on ? "on" : "off");
  } catch {
    // Not remembered; the setting still applies for this visit.
  }
}

export function motionOn(): boolean {
  return document.documentElement.dataset.motion === "on";
}

const DIAGRAMS_KEY = "sqlstepper.diagrams";

/** Step diagrams (spec 024): on unless the user hid them. */
export function readDiagrams(): boolean {
  try {
    return localStorage.getItem(DIAGRAMS_KEY) !== "off";
  } catch {
    return true;
  }
}

export function writeDiagrams(on: boolean): void {
  try {
    localStorage.setItem(DIAGRAMS_KEY, on ? "on" : "off");
  } catch {
    // Not remembered; the choice still applies for this visit.
  }
}

const ORDER_KEY = "sqlstepper.order";

/** Execution order badges in the editor (spec 026): on unless turned off. */
export function readOrderBadges(): boolean {
  try {
    // Off until the learner turns them on.
    return localStorage.getItem(ORDER_KEY) === "on";
  } catch {
    return true;
  }
}

export function writeOrderBadges(on: boolean): void {
  try {
    localStorage.setItem(ORDER_KEY, on ? "on" : "off");
  } catch {
    // No storage: the choice lasts until the page closes.
  }
}

/** Whether a media query matches, kept up to date (responsive layout, spec 032). */
export function useMedia(query: string): boolean {
  const [matches, setMatches] = useState(() => window.matchMedia?.(query).matches ?? false);
  useEffect(() => {
    const list = window.matchMedia?.(query);
    if (!list) return;
    const update = () => setMatches(list.matches);
    update();
    list.addEventListener("change", update);
    return () => list.removeEventListener("change", update);
  }, [query]);
  return matches;
}

const NATURAL_KEY = "sqlstepper.natural";

/** The purpose worded by a local model (spec 034): on unless turned off. */
export function readNatural(): boolean {
  try {
    return localStorage.getItem(NATURAL_KEY) !== "off";
  } catch {
    return true;
  }
}

export function writeNatural(on: boolean): void {
  try {
    localStorage.setItem(NATURAL_KEY, on ? "on" : "off");
  } catch {
    // No storage: the choice lasts until the page closes.
  }
}

const LANGUAGE_KEY = "sqlstepper.naturalLanguage";

/** The language the local model writes the purpose in (spec 035). */
export function readNaturalLanguage(): "en" | "vi" {
  try {
    return localStorage.getItem(LANGUAGE_KEY) === "vi" ? "vi" : "en";
  } catch {
    return "en";
  }
}

export function writeNaturalLanguage(language: "en" | "vi"): void {
  try {
    localStorage.setItem(LANGUAGE_KEY, language);
  } catch {
    // No storage: the choice lasts until the page closes.
  }
}

const EDITOR_HEIGHT_KEY = "sqlstepper.editor-height";

/** The editor's share of the right pane's height, above the meaning (spec 037). */
export function clampEditorHeight(share: number): number {
  return Math.min(Math.max(share, 0.2), 0.85);
}

export function readEditorHeight(): number {
  try {
    const stored = Number.parseFloat(localStorage.getItem(EDITOR_HEIGHT_KEY) ?? "");
    return Number.isFinite(stored) ? clampEditorHeight(stored) : 0.55;
  } catch {
    return 0.55;
  }
}

export function writeEditorHeight(share: number): void {
  try {
    localStorage.setItem(EDITOR_HEIGHT_KEY, String(clampEditorHeight(share)));
  } catch {
    // Not remembered; the height still applies for this visit.
  }
}

const DROPPED_KEY = "sqlstepper.dropped-columns";

/** SELECT (spec 041): show the columns it did not keep beside the kept ones; off unless on. */
export function readDroppedColumns(): boolean {
  try {
    return localStorage.getItem(DROPPED_KEY) === "on";
  } catch {
    return false;
  }
}

export function writeDroppedColumns(on: boolean): void {
  try {
    localStorage.setItem(DROPPED_KEY, on ? "on" : "off");
  } catch {
    // No storage: the choice lasts until the page closes.
  }
}

const LESSON_STEPPER_KEY = "sqlstepper.lesson-stepper";

/** Whether the Stepper shows beside a lesson's Learn step (spec 042); shown unless hidden. */
export function readLessonStepper(): boolean {
  try {
    return localStorage.getItem(LESSON_STEPPER_KEY) !== "hidden";
  } catch {
    return true;
  }
}

export function writeLessonStepper(shown: boolean): void {
  try {
    localStorage.setItem(LESSON_STEPPER_KEY, shown ? "shown" : "hidden");
  } catch {
    // Not remembered; the choice still holds for this visit.
  }
}

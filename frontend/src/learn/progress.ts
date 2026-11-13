import { useCallback, useEffect, useRef, useState } from "react";
import { dayOf, readDays, recordDays, writeDays } from "./activity";
import { PROGRESS_SYNCED, progressChanged } from "./cloud";
import { moveExerciseKeys } from "./exerciseKeys";
import { moveDays, moveKeys, moveLast } from "./migrate";

/** What the learner has done (spec 040), kept in this browser only. */
export interface Progress {
  /** Steps done, as "<unit>/<step>" (e.g. "basic-09/quiz"). */
  done: string[];
  /** Steps skipped (a quiz the learner chose to skip). */
  skipped: string[];
  /** The step opened last, "<unit>/<step>", where "Continue" goes. */
  last: string | null;
}

const KEY = "sqlstepper.progress";
/** The numbering progress is stored in: 2 since every unit is numbered 01–50 (spec 045). */
const VERSION = 2;

export function emptyProgress(): Progress {
  return { done: [], skipped: [], last: null };
}

const isStepKey = (v: unknown): v is string => typeof v === "string" && /^[\w-]+\/[\w-]+$/.test(v);

/** Whether stored progress predates spec 045's numbering, so its keys must be moved. */
export function isOldNumbering(text: string | null): boolean {
  try {
    const value = text ? JSON.parse(text) : null;
    return Boolean(value && typeof value === "object" && value.v !== VERSION);
  } catch {
    return false;
  }
}

/** Reads stored progress; anything of another shape (such as an earlier build's) is none.
 *  Progress in the numbering before spec 045 is moved to the units it was made on. */
export function parseProgress(text: string | null): Progress {
  const read = parseShape(text);
  // A file lesson's exercises are kept by ID; keys saved by position move to theirs.
  const progress = { ...read, done: moveExerciseKeys(read.done) };
  if (!isOldNumbering(text)) return progress;
  const done = moveKeys(progress.done);
  return {
    done,
    skipped: moveKeys(progress.skipped).filter((k) => !done.includes(k)),
    last: moveLast(progress.last),
  };
}

function parseShape(text: string | null): Progress {
  if (!text) return emptyProgress();
  try {
    const value = JSON.parse(text);
    if (!value || !Array.isArray(value.done) || !Array.isArray(value.skipped)) {
      return emptyProgress();
    }
    const done = [...new Set(value.done.filter(isStepKey))] as string[];
    const skipped = [...new Set(value.skipped.filter(isStepKey))].filter(
      (k) => !done.includes(k as string),
    ) as string[];
    const last = isStepKey(value.last) ? value.last : null;
    return { done, skipped, last };
  } catch {
    return emptyProgress();
  }
}

/** A step done; doing a skipped step later turns it into done. */
export function markDone(progress: Progress, key: string): Progress {
  if (progress.done.includes(key)) return progress;
  return {
    ...progress,
    done: [...progress.done, key],
    skipped: progress.skipped.filter((k) => k !== key),
  };
}

/** A step skipped; a step already done stays done. */
export function markSkipped(progress: Progress, key: string): Progress {
  if (progress.done.includes(key) || progress.skipped.includes(key)) return progress;
  return { ...progress, skipped: [...progress.skipped, key] };
}

export function visit(progress: Progress, key: string): Progress {
  if (progress.last === key) return progress;
  return { ...progress, last: key };
}

export function loadProgress(readOnly = false): Progress {
  try {
    const text = localStorage.getItem(KEY);
    const progress = parseProgress(text);
    if (!readOnly && isOldNumbering(text)) {
      // Moved once: the days of the steps move with them, and both are stored anew.
      writeDays(moveDays(readDays()));
      write(progress);
    }
    return progress;
  } catch {
    return emptyProgress();
  }
}

function write(progress: Progress): void {
  try {
    localStorage.setItem(KEY, JSON.stringify({ v: VERSION, ...progress }));
    progressChanged();
  } catch {
    // Not remembered; progress still counts for this visit.
  }
}

/** The stored progress and a way to change it; every change is written at once. */
export function useProgress(
  readOnly = false,
): [Progress, (change: (p: Progress) => Progress) => void] {
  const [progress, setProgress] = useState(() => loadProgress(readOnly));
  const wasReadOnly = useRef(readOnly);
  useEffect(() => {
    if (wasReadOnly.current && !readOnly) setProgress(loadProgress(false));
    wasReadOnly.current = readOnly;
  }, [readOnly]);
  // A Google account's progress merged in (spec 059): read it again.
  useEffect(() => {
    const reread = () => setProgress(loadProgress(readOnly));
    window.addEventListener(PROGRESS_SYNCED, reread);
    return () => window.removeEventListener(PROGRESS_SYNCED, reread);
  }, [readOnly]);
  const update = useCallback(
    (change: (p: Progress) => Progress) => {
      if (readOnly) return;
      setProgress((was) => {
        const next = change(was);
        if (next !== was) {
          write(next);
          // The day of each newly finished step, for the streak (spec 043).
          const days = readDays();
          const dated = recordDays(days, was, next, dayOf(new Date()));
          if (dated !== days) writeDays(dated);
        }
        return next;
      });
    },
    [readOnly],
  );
  return [progress, update];
}

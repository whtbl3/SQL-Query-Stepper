import { useCallback, useState } from "react";
import { dayOf, readDays, recordDays, writeDays } from "./activity";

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

export function emptyProgress(): Progress {
  return { done: [], skipped: [], last: null };
}

const isStepKey = (v: unknown): v is string => typeof v === "string" && /^[\w-]+\/[\w-]+$/.test(v);

/** Reads stored progress; anything of another shape (such as an earlier build's) is none. */
export function parseProgress(text: string | null): Progress {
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

function read(): Progress {
  try {
    return parseProgress(localStorage.getItem(KEY));
  } catch {
    return emptyProgress();
  }
}

function write(progress: Progress): void {
  try {
    localStorage.setItem(KEY, JSON.stringify(progress));
  } catch {
    // Not remembered; progress still counts for this visit.
  }
}

/** The stored progress and a way to change it; every change is written at once. */
export function useProgress(): [Progress, (change: (p: Progress) => Progress) => void] {
  const [progress, setProgress] = useState(read);
  const update = useCallback((change: (p: Progress) => Progress) => {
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
  }, []);
  return [progress, update];
}

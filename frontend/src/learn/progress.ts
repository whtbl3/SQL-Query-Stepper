import { useCallback, useState } from "react";

/** What the learner has done (spec 040), kept in this browser only. */
export interface Progress {
  /** Ids of the lessons done. */
  done: string[];
  /** The lesson opened last, where "Continue" goes. */
  last: string | null;
}

const KEY = "sqlstepper.progress";

export function emptyProgress(): Progress {
  return { done: [], last: null };
}

/** Reads stored progress; anything of another shape (such as the first build's) is none. */
export function parseProgress(text: string | null): Progress {
  if (!text) return emptyProgress();
  try {
    const value = JSON.parse(text);
    if (!value || !Array.isArray(value.done)) return emptyProgress();
    const done = [
      ...new Set(value.done.filter((id: unknown) => typeof id === "string")),
    ] as string[];
    const last = typeof value.last === "string" ? value.last : null;
    return { done, last };
  } catch {
    return emptyProgress();
  }
}

export function markDone(progress: Progress, lesson: string): Progress {
  if (progress.done.includes(lesson)) return progress;
  return { ...progress, done: [...progress.done, lesson] };
}

export function visit(progress: Progress, lesson: string): Progress {
  if (progress.last === lesson) return progress;
  return { ...progress, last: lesson };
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
      if (next !== was) write(next);
      return next;
    });
  }, []);
  return [progress, update];
}

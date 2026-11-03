import { useCallback, useState } from "react";

/** What the learner has done (spec 040), kept in this browser only. */
export interface Progress {
  /** Per topic, the indexes of the parts done. */
  done: Record<string, number[]>;
  /** The part opened last, where "continue" goes. */
  last: { topic: string; part: number } | null;
}

const KEY = "sqlstepper.progress";

export function emptyProgress(): Progress {
  return { done: {}, last: null };
}

export function parseProgress(text: string | null): Progress {
  if (!text) return emptyProgress();
  try {
    const value = JSON.parse(text);
    const done: Record<string, number[]> = {};
    if (value && typeof value.done === "object" && value.done !== null) {
      for (const [topic, parts] of Object.entries(value.done)) {
        if (Array.isArray(parts)) done[topic] = parts.filter((p) => Number.isInteger(p));
      }
    }
    const last =
      value?.last && typeof value.last.topic === "string" && Number.isInteger(value.last.part)
        ? { topic: value.last.topic, part: value.last.part }
        : null;
    return { done, last };
  } catch {
    return emptyProgress();
  }
}

export function markDone(progress: Progress, topic: string, part: number): Progress {
  const done = progress.done[topic] ?? [];
  if (done.includes(part)) return progress;
  return {
    ...progress,
    done: { ...progress.done, [topic]: [...done, part].sort((a, b) => a - b) },
  };
}

export function visit(progress: Progress, topic: string, part: number): Progress {
  if (progress.last?.topic === topic && progress.last.part === part) return progress;
  return { ...progress, last: { topic, part } };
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

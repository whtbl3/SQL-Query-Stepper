import { useCallback, useEffect, useMemo, useState } from "react";
import { PASSED_KEY, PROGRESS_SYNCED, progressChanged } from "./cloud";
import { REWARDS_CHANGED, type Rewards, fetchRewards } from "./rewards";

/** Broadcast whenever any unified completion item changes in this tab. */
export const UNIFIED_PROGRESS_EVENT = "chalkline:unified-progress";

export function readPassedList(): string[] {
  try {
    const raw = localStorage.getItem(PASSED_KEY);
    if (!raw) return [];
    const parsed: unknown = JSON.parse(raw);
    return Array.isArray(parsed)
      ? parsed.filter((item): item is string => typeof item === "string")
      : [];
  } catch {
    return [];
  }
}

function writePassedList(list: string[]): void {
  try {
    localStorage.setItem(PASSED_KEY, JSON.stringify(list));
    progressChanged();
    window.dispatchEvent(new Event(UNIFIED_PROGRESS_EVENT));
  } catch {
    // Storage unavailable; keep working in memory.
  }
}

/** Record an item completed (shared across Practice, Scenarios, System Design & Q&A). */
export function markPassedItem(key: string): void {
  const current = readPassedList();
  if (current.includes(key)) return;
  writePassedList([...current, key]);
}

/** Toggle a self-tracked completion item (such as a DE Q&A review). Returns the new state. */
export function togglePassedItem(key: string): boolean {
  const current = readPassedList();
  if (current.includes(key)) {
    writePassedList(current.filter((item) => item !== key));
    return false;
  }
  writePassedList([...current, key]);
  return true;
}

export type UnifiedKind =
  | "system"
  | "scenario-design"
  | "modeling-step"
  | "modeling"
  | "interview"
  | "qa"
  | "troubleshooting";

export function keyFor(kind: UnifiedKind, id: string): string {
  switch (kind) {
    case "interview":
      return id;
    case "modeling":
      return `modeling:${id}`;
    case "modeling-step":
      return `sc-model:${id}`;
    case "system":
      return `sys:${id}`;
    case "scenario-design":
      return `sc-design:${id}`;
    case "qa":
      return `qa:${id}`;
    case "troubleshooting":
      return `trouble:${id}`;
  }
}

/** Reads unified completion across local cloud-synced progress, server rewards, and System Design. */
export function useUnifiedProgress(systemSolved?: string[]) {
  const [localList, setLocalList] = useState<string[]>(readPassedList);
  const [rewards, setRewards] = useState<Rewards | null>(null);

  useEffect(() => {
    let live = true;
    const loadRewards = () => {
      void fetchRewards().then((r) => {
        if (live) setRewards(r);
      });
    };
    const refreshLocal = () => setLocalList(readPassedList());
    loadRewards();
    window.addEventListener(UNIFIED_PROGRESS_EVENT, refreshLocal);
    window.addEventListener(PROGRESS_SYNCED, refreshLocal);
    window.addEventListener(REWARDS_CHANGED, loadRewards);
    return () => {
      live = false;
      window.removeEventListener(UNIFIED_PROGRESS_EVENT, refreshLocal);
      window.removeEventListener(PROGRESS_SYNCED, refreshLocal);
      window.removeEventListener(REWARDS_CHANGED, loadRewards);
    };
  }, []);

  const doneSet = useMemo(() => {
    const set = new Set<string>(localList);
    if (systemSolved) {
      for (const id of systemSolved) set.add(`sys:${id}`);
    }
    if (rewards?.events) {
      for (const ev of rewards.events) {
        if (ev.kind === "modeling") set.add(`modeling:${ev.item}`);
        else if (ev.kind === "sql-interview" || ev.kind === "python-interview") set.add(ev.item);
      }
    }
    return set;
  }, [localList, systemSolved, rewards]);

  const isDone = useCallback(
    (kind: UnifiedKind, id: string) => doneSet.has(keyFor(kind, id)),
    [doneSet],
  );

  const mark = useCallback((kind: UnifiedKind, id: string) => {
    markPassedItem(keyFor(kind, id));
  }, []);

  const toggle = useCallback((kind: UnifiedKind, id: string) => {
    return togglePassedItem(keyFor(kind, id));
  }, []);

  return { doneSet, isDone, mark, toggle };
}

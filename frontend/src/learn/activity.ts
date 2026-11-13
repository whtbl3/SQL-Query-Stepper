import { progressChanged } from "./cloud";
import { unitById } from "./curriculum";
import type { Progress } from "./progress";

/** My Activity (spec 043): XP and the daily streak, from finished steps only.
 *
 *  XP: 10 for each finished lesson step (Learn, Quiz, Practice) and 30 for the step of a
 *  chapter quiz or practice (spec 045). A practice step counts once, however many
 *  exercises it holds; a skipped quiz earns nothing. The streak: the days in a row, ending today (or yesterday,
 *  before today's first step), on which at least one step was finished. The day a step was
 *  finished is kept beside the progress, in this browser; steps finished before this existed
 *  have no day, so they earn XP but start no streak. */

const STEPS = new Set(["learn", "quiz", "practice"]);
const DAYS_KEY = "sqlstepper.days";

/** "<unit>/<step>" → the local day ("YYYY-MM-DD") it was finished. */
export type Days = Record<string, string>;

const stepOf = (key: string) => {
  const [unit, step] = key.split("/");
  return STEPS.has(step) ? { unit, step } : null;
};

export function xpOf(progress: Progress): number {
  let xp = 0;
  for (const key of progress.done) {
    const step = stepOf(key);
    const unit = step && unitById(step.unit);
    if (unit) xp += unit.kind === "lesson" ? 10 : 30;
  }
  return xp;
}

/** The local calendar day of a moment, as "YYYY-MM-DD". */
export function dayOf(moment: Date): string {
  const pad = (n: number) => String(n).padStart(2, "0");
  return `${moment.getFullYear()}-${pad(moment.getMonth() + 1)}-${pad(moment.getDate())}`;
}

function dayBefore(day: string): string {
  const [y, m, d] = day.split("-").map(Number);
  return dayOf(new Date(y, m - 1, d - 1));
}

export function streakOf(days: Days, today: string): number {
  const active = new Set(Object.values(days));
  let day = active.has(today) ? today : dayBefore(today);
  let streak = 0;
  while (active.has(day)) {
    streak += 1;
    day = dayBefore(day);
  }
  return streak;
}

/** The days with today added for each step done in `after` but not in `before` (and not
 *  dated yet); the same object when nothing is new. */
export function recordDays(days: Days, before: Progress, after: Progress, today: string): Days {
  const fresh = after.done.filter((k) => stepOf(k) && !before.done.includes(k) && !(k in days));
  if (fresh.length === 0) return days;
  return { ...days, ...Object.fromEntries(fresh.map((k) => [k, today])) };
}

export function readDays(): Days {
  try {
    const value = JSON.parse(localStorage.getItem(DAYS_KEY) ?? "{}");
    if (!value || typeof value !== "object" || Array.isArray(value)) return {};
    return Object.fromEntries(
      Object.entries(value).filter(
        (e): e is [string, string] => typeof e[1] === "string" && /^\d{4}-\d\d-\d\d$/.test(e[1]),
      ),
    );
  } catch {
    return {};
  }
}

export function writeDays(days: Days): void {
  try {
    localStorage.setItem(DAYS_KEY, JSON.stringify(days));
    progressChanged();
  } catch {
    // Not remembered; the streak simply does not grow on this visit.
  }
}

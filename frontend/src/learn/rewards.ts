/** Chalk (spec 065): the wallet the server keeps for a Google account. It is earned by
 *  submits the server graded correct and spent to open an interview's hidden tests or answer.
 *  Nothing here decides a balance: the page only shows what /api/rewards says. */

export interface RewardEvent {
  kind:
    | "sql-interview"
    | "python-interview"
    | "sql-exercise"
    | "python-exercise"
    | "welcome"
    /** "pandas:<problem>": the tool a SQL problem was solved with (the skills chart only). */
    | "skill"
    | "modeling"
    /** A Data Engineer track question answered right (spec 066). */
    | "de-quiz";
  item: string;
  /** Unix seconds. */
  at: number;
  xp: number;
  chalk: number;
}

export interface Rewards {
  signed_in: boolean;
  personal: boolean;
  /** The shared account and the owner: everything opens without chalk. */
  free: boolean;
  balance: number;
  earned: number;
  spent: number;
  prices: { hidden: number; solution: number; question?: number };
  rates: {
    interview: Record<"Easy" | "Medium" | "Hard", { xp: number; chalk: number }>;
    exercise: number;
    welcome: number;
  };
  /** The viewer's own name, email and first sign-in (unix seconds); a Google account only. */
  profile: { name: string; email: string | null; since: number } | null;
  events: RewardEvent[];
  /** By skill and level: the library's size and what this viewer solved. */
  skills?: Partial<
    Record<SkillArea, { total: Record<string, number>; solved: Record<string, number> }>
  >;
  unlocks: { item: string; what: "hidden" | "solution"; cost: number; at: number }[];
}

export type SkillArea = "sql" | "pandas" | "pyspark" | "python" | "modeling";

/** The browser's check found a modeling draft complete: XP and the chart, once. */
export async function modeled(slug: string): Promise<void> {
  const response = await fetch("/api/rewards/modeling", {
    method: "POST",
    credentials: "same-origin",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ slug }),
  }).catch(() => null);
  const body = response?.ok ? await response.json().catch(() => null) : null;
  announceEarned(body?.earned);
}

export const REWARDS_CHANGED = "chalkline:rewards";

let shared: Promise<Rewards | null> | null = null;

export function fetchRewards(fresh = false): Promise<Rewards | null> {
  if (fresh || !shared)
    shared = fetch("/api/rewards", { credentials: "same-origin" })
      .then((response) => (response.ok ? (response.json() as Promise<Rewards>) : null))
      .catch(() => null);
  return shared;
}

/** Ask the wallet again (after a solve or an unlock) and tell whoever shows it. */
export function rewardsChanged(): void {
  void fetchRewards(true).then(() => window.dispatchEvent(new Event(REWARDS_CHANGED)));
}

/** What one grade earned (the server's `earned`), or false when it earned nothing. */
export type Earned = { xp: number; chalk: number } | false | undefined;
export const CHALK_EARNED = "chalkline:earned";

/** A grade earned something: the wallet is asked again and the toast says how much. */
export function announceEarned(earned: Earned): void {
  if (!earned || typeof earned !== "object") return;
  window.dispatchEvent(new CustomEvent(CHALK_EARNED, { detail: earned }));
  rewardsChanged();
}

export function earnedText(earned: { xp: number; chalk: number }): string {
  return [earned.chalk ? `+${earned.chalk} chalk` : "", earned.xp ? `+${earned.xp} XP` : ""]
    .filter(Boolean)
    .join(" · ");
}

export class ChalkRefused extends Error {}

export async function unlock(item: string, what: "hidden" | "solution"): Promise<number> {
  const response = await fetch("/api/rewards/unlock", {
    method: "POST",
    credentials: "same-origin",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ item, what }),
  });
  const body = await response.json().catch(() => null);
  if (!response.ok) throw new ChalkRefused(body?.detail?.message ?? "The unlock failed.");
  rewardsChanged();
  return body.balance as number;
}

/** Whether this viewer already sees an item's hidden tests or answer. */
export function isOpen(rewards: Rewards | null, item: string, what: "hidden" | "solution") {
  if (!rewards) return false;
  if (rewards.free) return true;
  return (
    rewards.unlocks.some((u) => u.item === item && u.what === what) ||
    rewards.events.some(
      (e) =>
        e.item === item &&
        (e.kind === "sql-interview" || e.kind === "python-interview" || e.kind === "de-quiz"),
    )
  );
}

/** XP levels: level n begins at 25·(n−1)² XP (0, 25, 100, 225, 400, 625…). */
export function levelOf(xp: number): { level: number; from: number; to: number } {
  const level = Math.floor(Math.sqrt(Math.max(xp, 0) / 25)) + 1;
  return { level, from: 25 * (level - 1) ** 2, to: 25 * level ** 2 };
}

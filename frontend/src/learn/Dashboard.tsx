import { useEffect, useMemo, useState } from "react";
import { PageActions, PageTitleRow } from "./PageActions";
import { SkillRadar, skillsOf } from "./SkillRadar";
import { dayOf, readDays, streakOf, xpOf } from "./activity";
import { ProgressBar } from "./bits";
import type { Progress } from "./progress";
import {
  CHALK_EARNED,
  REWARDS_CHANGED,
  type RewardEvent,
  type Rewards,
  earnedText,
  fetchRewards,
  levelOf,
} from "./rewards";
import { hrefOf } from "./router";
import "./dashboard.css";

/** The learner's dashboard (spec 065): the streak, XP and its level, chalk, and a year of
 *  activity as a grid of days. Lesson steps are dated in this browser (activity.ts); solves
 *  and graded exercises are dated by the server. */

export function useRewards(): Rewards | null | undefined {
  const [rewards, setRewards] = useState<Rewards | null | undefined>(undefined);
  useEffect(() => {
    let live = true;
    const read = () => void fetchRewards().then((value) => live && setRewards(value));
    read();
    window.addEventListener(REWARDS_CHANGED, read);
    return () => {
      live = false;
      window.removeEventListener(REWARDS_CHANGED, read);
    };
  }, []);
  return rewards;
}

/** "+3 chalk · +30 XP", for a few seconds, whenever a grade earned something (spec 065):
 *  lesson exercises have no other place that says so. */
export function EarnedToast() {
  const [shown, setShown] = useState<{ xp: number; chalk: number; key: number } | null>(null);
  useEffect(() => {
    let timer = 0;
    const earned = (event: Event) => {
      const detail = (event as CustomEvent<{ xp: number; chalk: number }>).detail;
      setShown({ ...detail, key: Date.now() });
      window.clearTimeout(timer);
      timer = window.setTimeout(() => setShown(null), 3500);
    };
    window.addEventListener(CHALK_EARNED, earned);
    return () => {
      window.removeEventListener(CHALK_EARNED, earned);
      window.clearTimeout(timer);
    };
  }, []);
  return (
    <output className="earned-toast" aria-live="polite">
      {shown && (
        <span key={shown.key} className="earned-toast-body">
          <ChalkIcon size={18} /> {earnedText(shown)}
        </span>
      )}
    </output>
  );
}

/** A stick of chalk: Chalkline's own coin, not a gem. */
export function ChalkIcon({ size = 16 }: { size?: number }) {
  return (
    <svg
      className="chalk-icon"
      viewBox="0 0 16 16"
      width={size}
      height={size}
      aria-hidden="true"
      focusable="false"
    >
      <g transform="rotate(-35 8 8)">
        <rect x="2" y="5.5" width="12" height="5" rx="1.6" fill="currentColor" opacity="0.92" />
        <rect x="11" y="5.5" width="3" height="5" rx="1.4" fill="currentColor" opacity="0.55" />
        <path d="M4 7.2h5" stroke="var(--color-bg)" strokeWidth="0.8" strokeLinecap="round" />
      </g>
    </svg>
  );
}

const WEEKS = 53;
const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];

function shift(day: string, by: number): string {
  const [y, m, d] = day.split("-").map(Number);
  return dayOf(new Date(y, m - 1, d + by));
}

/** Activities per local day: finished lesson steps and the server's dated events. */
export function countDays(steps: Record<string, string>, events: RewardEvent[]) {
  const counts = new Map<string, number>();
  const add = (day: string) => counts.set(day, (counts.get(day) ?? 0) + 1);
  for (const day of Object.values(steps)) add(day);
  // The welcome chalk is a gift and a tool mark repeats its solve: neither is an activity.
  for (const event of events)
    if (event.kind !== "welcome" && event.kind !== "skill") add(dayOf(new Date(event.at * 1000)));
  return counts;
}

export function bestStreak(days: Iterable<string>): number {
  const sorted = [...new Set(days)].sort();
  let best = 0;
  let run = 0;
  let previous = "";
  for (const day of sorted) {
    run = previous && shift(previous, 1) === day ? run + 1 : 1;
    best = Math.max(best, run);
    previous = day;
  }
  return best;
}

export const heat = (n: number) => (n === 0 ? 0 : n <= 2 ? 1 : n <= 5 ? 2 : n <= 9 ? 3 : 4);

function longDate(day: string) {
  const [y, m, d] = day.split("-").map(Number);
  return `${MONTHS[m - 1]} ${d}, ${y}`;
}

/** 53 weeks of days, Monday first, ending with this week. */
function Heatmap({ counts, today }: { counts: Map<string, number>; today: string }) {
  const [y, m, d] = today.split("-").map(Number);
  const monday = (new Date(y, m - 1, d).getDay() + 6) % 7;
  const start = shift(today, -monday - (WEEKS - 1) * 7);
  const weeks = Array.from({ length: WEEKS }, (_, w) =>
    Array.from({ length: 7 }, (_, i) => shift(start, w * 7 + i)),
  );
  const [shown, setShown] = useState<string | null>(null);
  const total = weeks.flat().reduce((n, day) => n + (day <= today ? (counts.get(day) ?? 0) : 0), 0);
  const describe = (day: string) => {
    const n = counts.get(day) ?? 0;
    return `${n === 0 ? "No" : n} ${n === 1 ? "activity" : "activities"} on ${longDate(day)}`;
  };
  return (
    <section className="dash-card dash-heatmap" aria-labelledby="heatmap-title">
      <header className="dash-card-head">
        <h2 id="heatmap-title">
          {total.toLocaleString("en")} {total === 1 ? "activity" : "activities"} in the last year
        </h2>
        <p className="dash-hover" aria-live="polite">
          {shown ? describe(shown) : "Lessons, quizzes, practice and solved problems"}
        </p>
      </header>
      <div className="heat-scroll">
        <div className="heat-frame" style={{ "--weeks": WEEKS } as React.CSSProperties}>
          <div className="heat-months" aria-hidden="true">
            {weeks.map((week) => {
              // A month's name over the week that holds its 1st, as GitHub's.
              const first = week.find((day) => day.endsWith("-01"));
              return (
                <span key={week[0]}>{first ? MONTHS[Number(first.slice(5, 7)) - 1] : ""}</span>
              );
            })}
          </div>
          <div className="heat-days" aria-hidden="true">
            <span />
            <span>Mon</span>
            <span />
            <span>Wed</span>
            <span />
            <span>Fri</span>
            <span />
          </div>
          <div className="heat-grid" role="img" aria-label={`${total} activities in the last year`}>
            {weeks
              .flat()
              .map((day) =>
                day > today ? (
                  <span key={day} className="heat-cell is-future" />
                ) : (
                  <span
                    key={day}
                    className="heat-cell"
                    data-heat={heat(counts.get(day) ?? 0)}
                    data-today={day === today || undefined}
                    title={describe(day)}
                    onMouseEnter={() => setShown(day)}
                    onMouseLeave={() => setShown(null)}
                  />
                ),
              )}
          </div>
        </div>
      </div>
      <div className="heat-legend" aria-hidden="true">
        <span>Less</span>
        {[0, 1, 2, 3, 4].map((n) => (
          <span key={n} className="heat-cell" data-heat={n} />
        ))}
        <span>More</span>
      </div>
    </section>
  );
}

/** The four figures beside the course card: streak, XP and level, chalk, solved problems. */
export function StatTiles({
  progress,
  rewards,
  wide = false,
}: {
  progress: Progress;
  rewards?: Rewards | null;
  wide?: boolean;
}) {
  const today = dayOf(new Date());
  const steps = readDays();
  const events = rewards?.events ?? [];
  const counts = countDays(steps, events);
  const streak = streakOf(Object.fromEntries([...counts.keys()].map((d) => [d, d])), today);
  const best = Math.max(bestStreak(counts.keys()), streak);
  const xp = xpOf(progress) + events.reduce((n, e) => n + e.xp, 0);
  const { level, from, to } = levelOf(xp);
  const solved = events.filter((e) => e.kind === "sql-interview" || e.kind === "python-interview");
  const activeToday = (counts.get(today) ?? 0) > 0;
  return (
    <div className={`dash-tiles${wide ? " is-wide" : ""}`}>
      <div className="dash-tile tile-streak" data-on={activeToday || undefined}>
        <span className="tile-label">Day streak</span>
        <span className="tile-value">
          {streak}
          <small>{streak === 1 ? "day" : "days"}</small>
        </span>
        <span className="tile-note">
          {activeToday ? "Done for today" : streak ? "Learn today to keep it" : "Start one today"}
          {best > 1 && ` · best ${best}`}
        </span>
      </div>
      <div className="dash-tile tile-xp">
        <span className="tile-label">Level {level}</span>
        <span className="tile-value">
          {xp.toLocaleString("en")}
          <small>XP</small>
        </span>
        <ProgressBar done={xp - from} total={to - from} label={`Progress to level ${level + 1}`} />
        <span className="tile-note">
          {to - xp} XP to level {level + 1}
        </span>
      </div>
      <a className="dash-tile tile-chalk" href={hrefOf({ name: "profile" })}>
        <span className="tile-label">Chalk</span>
        <span className="tile-value">
          <ChalkIcon size={22} />
          {rewards?.free ? "∞" : (rewards?.balance ?? 0)}
        </span>
        <span className="tile-note">
          {rewards?.personal || rewards?.free
            ? "Opens hidden tests and answers"
            : "Sign in with Google to earn"}
        </span>
      </a>
      <a className="dash-tile tile-solved" href={hrefOf({ name: "practice", area: "interviews" })}>
        <span className="tile-label">Problems solved</span>
        <span className="tile-value">{solved.length}</span>
        <span className="tile-note">
          {solved.filter((e) => e.kind === "sql-interview").length} SQL ·{" "}
          {solved.filter((e) => e.kind === "python-interview").length} Python
        </span>
      </a>
    </div>
  );
}

const KIND_LABEL: Record<RewardEvent["kind"], string> = {
  "sql-interview": "Solved SQL problem",
  "python-interview": "Solved Python problem",
  "sql-exercise": "SQL exercise",
  "python-exercise": "Python exercise",
  welcome: "Welcome chalk",
  skill: "Solved with a tool",
  modeling: "Data model",
  "de-quiz": "Data Engineer question",
};

function itemName(item: string): string {
  // A lesson exercise is "<lesson>/<exercise>": the lesson says more than the exercise's id.
  const id = item.split("/")[0];
  const words = id.replace(/^(pyi|cl|dl)-/, "").replace(/[-_]+/g, " ");
  return words.charAt(0).toUpperCase() + words.slice(1);
}

function ago(at: number): string {
  const seconds = Date.now() / 1000 - at;
  if (seconds < 3600) return `${Math.max(1, Math.round(seconds / 60))} min ago`;
  if (seconds < 86400) return `${Math.round(seconds / 3600)} h ago`;
  const days = Math.round(seconds / 86400);
  return days === 1 ? "yesterday" : `${days} days ago`;
}

function ChalkPanel({ rewards }: { rewards: Rewards | null | undefined }) {
  const recent = useMemo(
    () =>
      [...(rewards?.events ?? [])]
        .filter((e) => e.kind !== "skill")
        .reverse()
        .slice(0, 6),
    [rewards],
  );
  const rates = rewards?.rates;
  return (
    <section className="dash-card dash-chalk" aria-labelledby="chalk-title">
      <header className="dash-card-head">
        <h2 id="chalk-title">
          <ChalkIcon size={18} /> Chalk
        </h2>
        <p className="dash-hover">
          {rewards?.free
            ? "This account opens everything without chalk."
            : rewards?.personal
              ? `${rewards.earned} earned · ${rewards.spent} spent`
              : "Chalk is kept with a Google account."}
        </p>
      </header>
      <div className="chalk-cols">
        <div>
          <h3>Earn</h3>
          <ul className="chalk-rates">
            <li>
              <span>Solve an interview problem</span>
              <b>
                +{rates?.interview.Easy.chalk ?? 2} / +{rates?.interview.Medium.chalk ?? 3} / +
                {rates?.interview.Hard.chalk ?? 5}
              </b>
            </li>
            <li>
              <span>Pass a lesson exercise</span>
              <b>+{rates?.exercise ?? 1}</b>
            </li>
          </ul>
          <h3>Spend</h3>
          <ul className="chalk-rates">
            <li>
              <span>See a problem's hidden tests</span>
              <b>{rewards?.prices.hidden ?? 3}</b>
            </li>
            <li>
              <span>See a problem's answer</span>
              <b>{rewards?.prices.solution ?? 5}</b>
            </li>
          </ul>
          <p className="meta">Solving a problem opens its tests and answer for free.</p>
        </div>
        <div>
          <h3>Recent</h3>
          {recent.length ? (
            <ol className="chalk-recent">
              {recent.map((event) => (
                <li key={`${event.kind}/${event.item}`}>
                  <span className="recent-what">
                    <b>{event.kind === "welcome" ? "To start you off" : itemName(event.item)}</b>
                    <span className="meta">
                      {KIND_LABEL[event.kind]} · {ago(event.at)}
                    </span>
                  </span>
                  <span className="recent-gain">
                    {event.chalk > 0 && `+${event.chalk}`}
                    {event.xp > 0 && <small> +{event.xp} XP</small>}
                  </span>
                </li>
              ))}
            </ol>
          ) : (
            <p className="meta">
              Nothing yet.{" "}
              <a href={hrefOf({ name: "practice", area: "interviews" })}>Solve a problem</a> to earn
              your first chalk.
            </p>
          )}
        </div>
      </div>
    </section>
  );
}

/** The round mark of a learner: their initial, in the bar and on their page. */
export function Avatar({ name, size = 32 }: { name: string; size?: number }) {
  return (
    <span
      className="avatar-mark"
      aria-hidden="true"
      style={{ width: size, height: size, fontSize: size * 0.45 }}
    >
      {name.trim().charAt(0).toUpperCase() || "?"}
    </span>
  );
}

function memberSince(seconds: number) {
  const day = new Date(seconds * 1000);
  return `${MONTHS[day.getMonth()]} ${day.getFullYear()}`;
}

/** What chalk opened, newest first, each a link back to its problem. */
function Opened({ rewards }: { rewards: Rewards }) {
  if (!rewards.unlocks.length) return null;
  return (
    <section className="dash-card" aria-labelledby="opened-title">
      <header className="dash-card-head">
        <h2 id="opened-title">Opened with chalk</h2>
      </header>
      <ul className="chalk-recent">
        {[...rewards.unlocks].reverse().map((unlock) => (
          <li key={`${unlock.item}/${unlock.what}`}>
            <span className="recent-what">
              <a href={hrefOf({ name: "practice", area: "interviews", item: unlock.item })}>
                <b>{itemName(unlock.item)}</b>
              </a>
              <span className="meta">
                {unlock.what === "solution" ? "Answer" : "Hidden tests"} · {ago(unlock.at)}
              </span>
            </span>
            <span className="recent-gain">−{unlock.cost}</span>
          </li>
        ))}
      </ul>
    </section>
  );
}

/** The learner's own page (#/profile): who, the four figures, a year of days, chalk. */
export function ProfilePage({
  progress,
  name,
  onSignIn,
}: {
  progress: Progress;
  name: string | null;
  onSignIn: () => void;
}) {
  const rewards = useRewards();
  const today = dayOf(new Date());
  const counts = countDays(readDays(), rewards?.events ?? []);
  if (!name)
    return (
      <main className="ui page profile">
        <section className="profile-empty">
          <PageTitleRow>
            <h1>Your profile</h1>
          </PageTitleRow>
          <p className="lead">Sign in to see your streak, XP and chalk.</p>
          <button type="button" className="btn btn-primary" onClick={onSignIn}>
            Sign in
          </button>
        </section>
      </main>
    );
  const profile = rewards?.profile;
  return (
    <main className="ui page profile">
      <header className="profile-head">
        <Avatar name={profile?.name ?? name} size={72} />
        <div className="profile-who">
          <h1>{profile?.name ?? name}</h1>
          <p className="meta">
            {profile?.email && <span>{profile.email}</span>}
            {profile?.since ? <span>Learning since {memberSince(profile.since)}</span> : null}
            {!rewards?.personal && <span>The shared account keeps no chalk.</span>}
          </p>
        </div>
        <span className="profile-balance" title="Chalk">
          <ChalkIcon size={22} />
          {rewards?.free ? "∞" : (rewards?.balance ?? 0)}
        </span>
        <PageActions />
      </header>
      <div className="dashboard">
        <SkillRadar skills={skillsOf(progress, rewards, new Set(counts.keys()), today)} />
        <StatTiles progress={progress} rewards={rewards} wide />
        <Heatmap counts={counts} today={today} />
        <ChalkPanel rewards={rewards} />
        {rewards && <Opened rewards={rewards} />}
      </div>
    </main>
  );
}

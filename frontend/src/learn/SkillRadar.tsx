import { useState } from "react";
import { dayOf } from "./activity";
import { type CourseId, canBeDone, courseUnits } from "./curriculum";
import { hasContent, stepProgress } from "./lesson";
import type { Progress } from "./progress";
import type { Rewards, SkillArea } from "./rewards";

/** The learner's skills as a player's attributes (spec 065, owner: "like in football"): six
 *  skills, each rated 0–99, and the overall rating their mean.
 *
 *  - SQL: the SQL courses (half) and SQL interview problems solved in a SQL engine (half).
 *  - Python: the Python courses (half) and the Python interview problems (half).
 *  - pandas, PySpark: SQL interview problems solved with that tool.
 *  - Data modeling: modeling exercises whose draft passed every check.
 *  - Consistency: active days in the last four weeks; 20 is full marks.
 *
 *  Problems weigh Easy 1, Medium 2, Hard 3 against the whole library, under a square root
 *  so the first solves move the needle. */

export interface Skill {
  id: string;
  label: string;
  value: number;
  /** What the rating is made of, for the tooltip and the list. */
  detail: string;
}

const WEIGHT = { Easy: 1, Medium: 2, Hard: 3 } as const;

function courseShare(ids: CourseId[], progress: Progress) {
  const units = ids.flatMap((id) => courseUnits(id)).filter((u) => canBeDone(u, hasContent));
  if (!units.length) return { share: 0, done: 0, total: 0 };
  let finished = 0;
  let done = 0;
  for (const unit of units) {
    const p = stepProgress(unit, progress);
    if (p.total) finished += p.finished / p.total;
    if (p.total && p.finished === p.total) done += 1;
  }
  return { share: finished / units.length, done, total: units.length };
}

function solvedShare(
  rewards: Rewards | null | undefined,
  area: SkillArea,
): { share: number; solved: number } {
  const counts = rewards?.skills?.[area];
  if (!counts) return { share: 0, solved: 0 };
  let got = 0;
  let all = 0;
  let solved = 0;
  for (const level of ["Easy", "Medium", "Hard"] as const) {
    got += (counts.solved[level] ?? 0) * WEIGHT[level];
    all += (counts.total[level] ?? 0) * WEIGHT[level];
    solved += counts.solved[level] ?? 0;
  }
  return { share: all ? Math.sqrt(got / all) : 0, solved };
}

const rate = (share: number) => Math.round(Math.min(1, Math.max(0, share)) * 99);
const plural = (n: number, one: string, many = `${one}s`) => `${n} ${n === 1 ? one : many}`;

export function skillsOf(
  progress: Progress,
  rewards: Rewards | null | undefined,
  activeDays: Set<string>,
  today: string,
): Skill[] {
  const sqlCourses = courseShare(["basic", "intermediate", "advanced"], progress);
  const pyCourses = courseShare(
    ["python-basic", "python-intermediate", "python-advanced"],
    progress,
  );
  const sql = solvedShare(rewards, "sql");
  const python = solvedShare(rewards, "python");
  const pandas = solvedShare(rewards, "pandas");
  const pyspark = solvedShare(rewards, "pyspark");
  const modeling = solvedShare(rewards, "modeling");
  const [y, m, d] = today.split("-").map(Number);
  let days = 0;
  for (let i = 0; i < 28; i++) if (activeDays.has(dayOf(new Date(y, m - 1, d - i)))) days += 1;
  return [
    {
      id: "sql",
      label: "SQL",
      value: rate((sqlCourses.share + sql.share) / 2),
      detail: `${sqlCourses.done} of ${sqlCourses.total} lessons, ${plural(sql.solved, "problem")} in SQL`,
    },
    {
      id: "python",
      label: "Python",
      value: rate((pyCourses.share + python.share) / 2),
      detail: `${pyCourses.done} of ${pyCourses.total} lessons, ${plural(python.solved, "Python problem")}`,
    },
    {
      id: "pandas",
      label: "pandas",
      value: rate(pandas.share),
      detail: `${plural(pandas.solved, "interview problem")} solved with pandas`,
    },
    {
      id: "pyspark",
      label: "PySpark",
      value: rate(pyspark.share),
      detail: `${plural(pyspark.solved, "interview problem")} solved with PySpark`,
    },
    {
      id: "modeling",
      label: "Data modeling",
      value: rate(modeling.share),
      detail: `${plural(modeling.solved, "exercise")} with every check passed`,
    },
    {
      id: "consistency",
      label: "Consistency",
      value: rate(days / 20),
      detail: `${plural(days, "active day")} in the last 4 weeks (20 is full marks)`,
    },
  ];
}

export const overall = (skills: Skill[]) =>
  Math.round(skills.reduce((n, s) => n + s.value, 0) / Math.max(skills.length, 1));

const SIZE = 400;
const CENTER = SIZE / 2;
const RADIUS = 112;

function point(index: number, count: number, scale: number) {
  const angle = -Math.PI / 2 + (index * 2 * Math.PI) / count;
  return [CENTER + Math.cos(angle) * RADIUS * scale, CENTER + Math.sin(angle) * RADIUS * scale];
}

export function SkillRadar({ skills }: { skills: Skill[] }) {
  const [hover, setHover] = useState<string | null>(null);
  const n = skills.length;
  const ring = (scale: number) => skills.map((_, i) => point(i, n, scale).join(",")).join(" ");
  const shape = skills.map((s, i) => point(i, n, Math.max(s.value, 2) / 99).join(",")).join(" ");
  const shown = skills.find((s) => s.id === hover);
  const ovr = overall(skills);
  return (
    <section className="dash-card skill-card" aria-labelledby="skills-title">
      <header className="dash-card-head">
        <h2 id="skills-title">Skills</h2>
        <p className="dash-hover" aria-live="polite">
          {shown
            ? `${shown.label} ${shown.value}: ${shown.detail}`
            : "Hover an area to see what it counts"}
        </p>
      </header>
      <div className="skill-body">
        <div className="skill-overall">
          <span className="skill-ovr">{ovr}</span>
          <span className="skill-ovr-label">Overall</span>
        </div>
        <svg
          className="skill-radar"
          viewBox={`0 0 ${SIZE} ${SIZE}`}
          role="img"
          aria-label={`Skills: ${skills.map((s) => `${s.label} ${s.value}`).join(", ")}; overall ${ovr}`}
        >
          {[0.25, 0.5, 0.75, 1].map((scale) => (
            <polygon key={scale} className="radar-ring" points={ring(scale)} />
          ))}
          {skills.map((s, i) => {
            const [x, y] = point(i, n, 1);
            return <line key={s.id} className="radar-axis" x1={CENTER} y1={CENTER} x2={x} y2={y} />;
          })}
          <polygon className="radar-shape" points={shape} />
          {skills.map((s, i) => {
            const [x, y] = point(i, n, Math.max(s.value, 2) / 99);
            return (
              <circle key={s.id} className="radar-dot" cx={x} cy={y} r={hover === s.id ? 5.5 : 4} />
            );
          })}
          {skills.map((s, i) => {
            const [x, y] = point(i, n, 1.24);
            const anchor = Math.abs(x - CENTER) < 8 ? "middle" : x > CENTER ? "start" : "end";
            return (
              <g
                key={s.id}
                className="radar-label"
                data-on={hover === s.id || undefined}
                onMouseEnter={() => setHover(s.id)}
                onMouseLeave={() => setHover(null)}
              >
                {/* A wide, invisible target: the label is small. */}
                <circle
                  cx={point(i, n, 1.1)[0]}
                  cy={point(i, n, 1.1)[1]}
                  r={34}
                  fill="transparent"
                />
                <text x={x} y={y - 6} textAnchor={anchor} className="radar-value">
                  {s.value}
                </text>
                <text x={x} y={y + 10} textAnchor={anchor} className="radar-name">
                  {s.label}
                </text>
              </g>
            );
          })}
        </svg>
        <ul className="skill-list">
          {skills.map((s) => (
            <li key={s.id} data-on={hover === s.id || undefined}>
              <span>
                <b>{s.label}</b>
                <span className="meta">{s.detail}</span>
              </span>
              <span className="skill-value">{s.value}</span>
            </li>
          ))}
        </ul>
      </div>
    </section>
  );
}

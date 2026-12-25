import { type CSSProperties, Suspense, lazy, useEffect, useRef, useState } from "react";
import { unitTitleIn, useContentLang } from "../content/lang";
import { ChalkPlot } from "./Brand";
import { StatTiles, useRewards } from "./Dashboard";
import { PageActions, PageTitleRow } from "./PageActions";
import { AreaIcon, SubjectIcon } from "./SubjectIcon";
import { Lock, ProgressBar } from "./bits";
import {
  LEVELS,
  type Level,
  type LevelFilter,
  SUBJECTS,
  type ShelfCourse,
  type SubjectFilter,
  filterShelf,
} from "./catalog";
import {
  type Counts,
  type Course,
  canBeDone,
  continueTarget,
  courseById,
  courseCounts,
  courseFacts,
  courseMinutes,
  courseName,
  courseUnits,
  durationLabel,
  levelOf,
  needsSignIn,
  subjectOf,
  unitsLine,
} from "./curriculum";
import { STEP_NAMES, hasContent, stepProgress } from "./lesson";
import practiceData from "./practice-data.json";
import type { Progress } from "./progress";
import { installReveal } from "./reveal";
import type { Rewards } from "./rewards";
import { courseHref, hrefOf, unitHref } from "./router";

// The hero's Sandbox preview carries the code editor; it arrives after the page's text.
const HomeSandbox = lazy(() => import("./HomeSandbox").then((m) => ({ default: m.HomeSandbox })));

// What the learning area holds, counted from the catalog itself.
const COURSE_STAT = (() => {
  const courses = SUBJECTS.flatMap((s) => s.courses).filter((c) => c.course);
  const units = courses.reduce((n, c) => n + (c.course ? courseUnits(c.course.id).length : 0), 0);
  return `${courses.length} courses, ${units} items`;
})();

const levelStyle = (level: Level) => ({ "--level": `var(--level-${level})` }) as CSSProperties;
const levelName = (level: Level) => LEVELS.find((l) => l.id === level)?.name ?? level;

/** The chalk line behind the public hero, in cells of its 68px ruling from the lower left. */
const HERO_LINE = [
  [-1, 1],
  [4, 1],
  [7, 0],
  [11, 2],
  [15, 1],
  [20, 3],
  [25, 2],
  [31, 4],
  [40, 4],
] as const;

/** Whether a learner has done anything the server dated (the welcome chalk is a gift, not
 *  an activity): a fresh start shows an invitation, not empty statistics. */
const active = (rewards: Rewards | null | undefined) =>
  Boolean(rewards?.events.some((event) => event.kind !== "welcome"));

/** Public catalog, a first-course invitation, or the learner's actual next step. */
/** Where progress is kept (Google-only accounts). */
const savedWhere = () => "Your progress is synced to your Google account.";

function Hero({
  progress,
  name,
  rewards,
}: {
  progress: Progress;
  name: string | null;
  rewards: Rewards | null | undefined;
}) {
  const [lang] = useContentLang();
  const target = continueTarget(hasContent, progress);
  const unit = target?.unit;
  const course = unit ? courseById(unit.course) : undefined;
  if (!name)
    return (
      <div className="home-landing-content">
        <div className="home-top-actions">
          <PageActions />
        </div>
        <ChalkPlot points={HERO_LINE} cell={68} lit={3} />
        <section className="home-introduction" aria-labelledby="home-title">
          <h1 id="home-title">
            Learn data.
            <br />
            See how it works.
          </h1>
          <p className="lead">
            Learn SQL, Python, Spark and other data tools step by step. Practice data modeling and
            work through real-world problems.
          </p>
          <div className="actions">
            <a className="btn btn-primary" href="#courses-title">
              Explore the courses
            </a>
            <a className="btn btn-quiet" href="/sandbox">
              Try the Sandbox
            </a>
          </div>
          {target && unit && (
            <a className="guest-resume" href={unitHref(unit, target.step)}>
              Continue where you left off: {unitTitleIn(unit, lang)}
            </a>
          )}
        </section>
        <Suspense
          fallback={
            <section className="home-sandbox" aria-label="Sandbox" aria-busy="true">
              <output className="home-sandbox-message">Loading…</output>
            </section>
          }
        >
          <HomeSandbox />
        </Suspense>
      </div>
    );
  if (!target || !unit || !course) {
    return (
      <section className="hero member-start" aria-labelledby="continue-title">
        <div className="welcome-copy">
          <p className="home-intro">Hi, {name}</p>
          <PageTitleRow>
            <h1 id="continue-title">Pick a course to start</h1>
          </PageTitleRow>
          <p className="lead">
            You have not started a course yet. Basic is where you meet SQL, from your first SELECT.
          </p>
          <a className="btn btn-primary btn-large" href={courseHref("basic")}>
            Start with Basic
          </a>
          <p className="meta welcome-note">{savedWhere()}</p>
        </div>
        <div className="first-course-note">
          <span className="subject-tag">SQL Basic</span>
          <h2>From reading data to grouping it</h2>
          <p>SELECT, WHERE, sorting, functions and GROUP BY.</p>
          <p className="meta">{courseUnits("basic").length} items: lessons, quizzes and practice</p>
        </div>
        {active(rewards) && <StatTiles progress={progress} rewards={rewards} />}
      </section>
    );
  }
  const lessons = courseUnits(course.id).filter((u) => canBeDone(u, hasContent));
  const finished = lessons.reduce((sum, lesson) => {
    const p = stepProgress(lesson, progress);
    return sum + (p.total ? p.finished / p.total : 0);
  }, 0);
  const share = lessons.length ? Math.round((finished / lessons.length) * 100) : 0;
  return (
    <section
      className="hero continue member-continue"
      aria-labelledby="continue-title"
      style={levelStyle(levelOf(course.id))}
    >
      <div className="member-heading">
        <p className="home-intro">Hi, {name}</p>
        <PageTitleRow>
          <h1 id="continue-title">Continue learning</h1>
        </PageTitleRow>
        <p className="meta">{savedWhere()}</p>
      </div>
      <div className="continue-row">
        <div className="continue-card">
          <p className="level">{courseName(course)}</p>
          <h2>{unitTitleIn(unit, lang)}</h2>
          <p className="resume-step">
            Lesson {unit.number}, {STEP_NAMES[target.step]}
          </p>
          <div className="continue-progress">
            <ProgressBar
              done={Math.round(finished * 100)}
              total={lessons.length * 100}
              label={`Progress in ${course.title}`}
              tone="course"
            />
            <span className="meta">{share}%</span>
          </div>
          <div className="actions">
            <a className="btn btn-primary btn-large" href={unitHref(unit, target.step)}>
              Continue learning
            </a>
            <a className="btn" href={courseHref(course.id)}>
              View the path
            </a>
          </div>
        </div>
        <StatTiles progress={progress} rewards={rewards} />
      </div>
    </section>
  );
}

/** A course's size at a glance (2026-11-13): its lessons, the time they take, and what there
 *  is to practise. A count the course does not have is left out. */
function CourseFactsList({ course, n }: { course: Course; n: Counts }) {
  const minutes = courseMinutes(course);
  const { questions, exercises } = courseFacts(course);
  const facts: [string, string | number][] = [["Lessons", n.lessons]];
  if (n.quizzes) facts.push(["Chapter quizzes", n.quizzes]);
  if (n.practices) facts.push(["Practices", n.practices]);
  if (minutes) facts.push(["Study time", durationLabel(minutes, true)]);
  if (questions) facts.push(["Quiz questions", questions]);
  if (exercises)
    facts.push([`${subjectOf(course.id) === "python" ? "Python" : "SQL"} exercises`, exercises]);
  return (
    <dl className="course-facts" aria-label={unitsLine(n)}>
      {facts.slice(0, 4).map(([term, value]) => (
        <div key={term}>
          <dt>{term}</dt>
          <dd>{value}</dd>
        </div>
      ))}
    </dl>
  );
}

/** One real course: its level, name, what it covers, its size and where the learner is. */
function CourseCard({
  entry,
  progress,
  signedIn,
}: { entry: ShelfCourse; progress: Progress; signedIn: boolean }) {
  const course = entry.course;
  if (!course) return null;
  const n = courseCounts(course, hasContent, progress);
  const started = n.done > 0 || progress.done.some((k) => k.startsWith(`${course.id}-`));
  return (
    <li className="course-card" style={levelStyle(entry.level)}>
      <div className="card-top">
        <span className="level">{levelName(entry.level)}</span>
        {!signedIn && needsSignIn(course.id) && (
          <span className="card-lock" title="Sign in to open the lessons">
            <Lock />
            <span>Sign-in needed</span>
          </span>
        )}
      </div>
      <div className="card-title">
        <SubjectIcon subject={subjectOf(course.id)} />
        <h3>
          <a href={courseHref(course.id)}>{entry.title}</a>
        </h3>
      </div>
      <p className="desc">{entry.description}</p>
      <CourseFactsList course={course} n={n} />
      {started && (
        <ProgressBar
          done={n.done}
          total={n.units}
          label={`Progress in ${course.title}`}
          tone="course"
        />
      )}
      <div className="card-foot">
        {started ? (
          <>
            <span className="status in-progress">In progress</span>
            <span className="meta">
              {n.done}/{n.units} done
            </span>
          </>
        ) : (
          <span className="status">{n.withContent ? "Not started" : "Coming soon"}</span>
        )}
        <a className="course-action" href={courseHref(course.id)}>
          {!signedIn && needsSignIn(course.id)
            ? "View contents"
            : started
              ? "View the path"
              : n.withContent
                ? "Start the course"
                : "View course"}
        </a>
      </div>
    </li>
  );
}

/** Home (spec 042): the hero to continue, then the catalog to browse. */
/** The number of interview problems the server serves (/api/interviews/count); null until known. */
function useInterviewCount() {
  const [count, setCount] = useState<number | null>(null);
  useEffect(() => {
    let live = true;
    fetch("/api/interviews/count", { credentials: "same-origin" })
      .then((response) => (response.ok ? response.json() : null))
      .then((value: { count?: unknown } | null) => {
        if (live && typeof value?.count === "number") setCount(value.count);
      })
      .catch(() => {});
    return () => {
      live = false;
    };
  }, []);
  return count;
}

export function Home({
  progress,
  name,
}: { progress: Progress; name: string | null; personal?: boolean; onSignIn: () => void }) {
  const [lang] = useContentLang();
  const page = useRef<HTMLElement>(null);
  const interviewCount = useInterviewCount();
  const rewards = useRewards();
  // The sections below the hero rise into place as they scroll into view (reveal.ts).
  // biome-ignore lint/correctness/useExhaustiveDependencies: the page differs once signed in
  useEffect(() => (page.current ? installReveal(page.current) : undefined), [name]);
  const [subject, setSubject] = useState<SubjectFilter>("all");
  const [level, setLevel] = useState<LevelFilter>("all");
  const shelf = filterShelf(SUBJECTS, subject, level);
  const real = shelf.filter((s) => !s.planned).flatMap((s) => s.courses);
  const planned = shelf
    .filter((s) => s.planned)
    .flatMap((s) => s.courses.map((c) => ({ ...c, subject: s.id })));

  return (
    <main className={`ui page home ${name ? "home-member" : "home-public"}`} ref={page}>
      <Hero progress={progress} name={name} rewards={rewards} />
      <section className="home-tracks" aria-label="Core Data Engineering tracks">
        <ul className="home-tracks-grid">
          <li>
            <a className="home-track-card" href={hrefOf({ name: "practice", area: "scenarios" })}>
              <span className="home-track-kicker">Full-Loop</span>
              <span className="home-track-title">End-to-End Scenarios</span>
              <span className="home-track-desc">
                {lang === "vi"
                  ? "ShopFlow, PulseWeb, VeloRide qua đủ 4 chặng."
                  : "4-stage interview loops across real domains."}
              </span>
            </a>
          </li>
          <li>
            <a className="home-track-card" href={hrefOf({ name: "practice", area: "interviews" })}>
              <span className="home-track-kicker">Practice</span>
              <span className="home-track-title">SQL &amp; Python / Spark</span>
              <span className="home-track-desc">
                {interviewCount === null
                  ? lang === "vi"
                    ? "Kho bài tập chạy trên PostgreSQL & DuckDB."
                    : "Graded live on PostgreSQL, DuckDB & PySpark."
                  : lang === "vi"
                    ? `${interviewCount} bài chấm live kèm query plan.`
                    : `${interviewCount} live-graded problems with query plans.`}
              </span>
            </a>
          </li>
          <li>
            <a className="home-track-card" href={hrefOf({ name: "practice", area: "modeling" })}>
              <span className="home-track-kicker">Schema</span>
              <span className="home-track-title">Data Modeling</span>
              <span className="home-track-desc">
                {lang === "vi"
                  ? `${practiceData.modeling.length} bài thiết kế Star Schema, grain và SCD.`
                  : `${practiceData.modeling.length} hands-on ERD, Star Schema & SCD labs.`}
              </span>
            </a>
          </li>
          <li>
            <a
              className="home-track-card"
              href={hrefOf({ name: "practice", area: "troubleshooting" })}
            >
              <span className="home-track-kicker">Production</span>
              <span className="home-track-title">Troubleshooting</span>
              <span className="home-track-desc">
                {lang === "vi"
                  ? "Xử lý Spark OOM, Data Skew, Kafka Lag."
                  : "Diagnose Spark OOM, skew, and Kafka lag."}
              </span>
            </a>
          </li>
        </ul>
      </section>
      <section className="explore-areas" aria-labelledby="areas-title" data-reveal>
        <div className="area-heading">
          <h2 id="areas-title">Learn with a path. Practice with a goal.</h2>
          <p>
            The SQL, Python and Spark courses share one library. Data modeling and Interviews are
            where you apply what you learn.
          </p>
        </div>
        <div className="area-grid">
          <a href="#courses-title">
            <div className="area-title">
              <AreaIcon name="courses" />
              <h3>Follow a learning path</h3>
            </div>
            <p>Learn SQL, Python and Spark through lessons, quizzes and practice.</p>
            <span className="area-foot">
              <span className="area-stat">{COURSE_STAT}</span>
              <span className="area-action">Explore the courses</span>
            </span>
          </a>
          <a href={hrefOf({ name: "practice", area: "modeling" })}>
            <div className="area-title">
              <AreaIcon name="modeling" />
              <h3>Data modeling</h3>
            </div>
            <p>Practice designing schemas, relationships and models for real data.</p>
            <span className="area-foot">
              <span className="area-stat">{practiceData.modeling.length} exercises</span>
              <span className="area-action">Try a modeling exercise</span>
            </span>
          </a>
          <a href={hrefOf({ name: "practice", area: "interviews" })}>
            <div className="area-title">
              <AreaIcon name="interviews" />
              <h3>Interviews</h3>
            </div>
            <p>Practice SQL interview problems, run on sample data and checked on edge cases.</p>
            <span className="area-foot">
              <span className="area-stat">
                {interviewCount === null ? "SQL problems" : `${interviewCount} problems`}
              </span>
              <span className="area-action">See the interview problems</span>
            </span>
          </a>
        </div>
      </section>
      <section className="catalog" aria-labelledby="courses-title" data-reveal>
        <div className="catalog-head">
          <h2 id="courses-title">Courses</h2>
          <div className="filters">
            <fieldset className="pills">
              <legend>subject</legend>
              {(["all", ...SUBJECTS.map((s) => s.id)] as SubjectFilter[]).map((id) => (
                <button
                  key={id}
                  type="button"
                  aria-pressed={subject === id}
                  onClick={() => setSubject(id)}
                >
                  {id === "all" ? "All" : SUBJECTS.find((s) => s.id === id)?.name}
                </button>
              ))}
            </fieldset>
            <fieldset className="pills">
              <legend>level</legend>
              <button type="button" aria-pressed={level === "all"} onClick={() => setLevel("all")}>
                All
              </button>
              {LEVELS.map((l) => (
                <button
                  key={l.id}
                  type="button"
                  className="level"
                  style={levelStyle(l.id)}
                  aria-pressed={level === l.id}
                  onClick={() => setLevel(l.id)}
                >
                  {l.name}
                </button>
              ))}
            </fieldset>
          </div>
        </div>
        {real.length > 0 && (
          <ul className="cards">
            {real.map((entry) => (
              <CourseCard
                key={entry.key}
                entry={entry}
                progress={progress}
                signedIn={name !== null}
              />
            ))}
          </ul>
        )}
        {planned.length > 0 && (
          <div className="planned">
            <h3 className="planned-head">Coming soon</h3>
            <ul className="cards">
              {planned.map((entry) => (
                <li key={entry.key} className="planned-card" style={levelStyle(entry.level)}>
                  <div className="card-top">
                    <span className="level">{levelName(entry.level)}</span>
                  </div>
                  <div className="card-title">
                    <SubjectIcon subject={entry.subject} />
                    <h3>{entry.title}</h3>
                  </div>
                </li>
              ))}
            </ul>
          </div>
        )}
        {shelf.length === 0 && (
          <p className="catalog-empty">
            No courses match the filters.{" "}
            <button
              type="button"
              className="btn btn-small"
              onClick={() => {
                setSubject("all");
                setLevel("all");
              }}
            >
              See all courses
            </button>
          </p>
        )}
      </section>
      <footer className="datacravio-footer">
        <span>Chalkline.</span>
        <p>Stay curious. Build with data.</p>
        <a href="/sandbox">Open the Sandbox</a>
      </footer>
    </main>
  );
}

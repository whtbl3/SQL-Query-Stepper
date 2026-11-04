import { type CSSProperties, useState } from "react";
import { ProgressBar, Title } from "./bits";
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
  continueTarget,
  courseById,
  courseCounts,
  courseLessons,
  sectionOf,
  stepState,
} from "./curriculum";
import { STEP_NAMES, hasContent } from "./lesson";
import type { Progress } from "./progress";
import { courseHref, unitHref } from "./router";

const levelStyle = (level: Level) => ({ "--level": `var(--level-${level})` }) as CSSProperties;
const percent = (done: number, total: number) => (total ? Math.round((done / total) * 100) : 0);
const levelName = (level: Level) => LEVELS.find((l) => l.id === level)?.name ?? level;

/** The hero (spec 042) has two states in one place. Before any lesson has been opened it
 *  welcomes the learner to SQL; once one has (progress.last, set when a lesson opens), it is
 *  "Continue learning" for the most recent lesson. Opening a lesson completes nothing: the
 *  steps and the course's count only move when a step is done or skipped. */
function Hero({ progress }: { progress: Progress }) {
  const target = continueTarget(hasContent, progress);
  const unit = target?.unit;
  const course = unit ? courseById(unit.course) : undefined;
  if (!target || !unit || !course) {
    return (
      <section key="welcome" className="hero" aria-labelledby="continue-title">
        <h1 id="continue-title">Learn SQL one clause at a time</h1>
        <p className="lead">
          Each lesson is Learn, Quiz and Practice, and every query runs in the Stepper.
        </p>
        <div className="actions">
          <a className="btn btn-primary btn-large" href={courseHref("basic")}>
            Start learning
          </a>
        </div>
      </section>
    );
  }
  const counts = courseCounts(course, hasContent, progress);
  const section = sectionOf(unit);
  return (
    <section
      key="continue"
      className="hero"
      aria-labelledby="continue-title"
      style={levelStyle(course.id)}
    >
      <p className="hero-label">
        <span className="now">Continue learning</span>
        <span className="sep" aria-hidden="true" />
        <span className="level">SQL {course.title}</span>
        <span>
          {unit.kind === "review"
            ? `${section?.title}, chapter review`
            : `${section?.title}, lesson ${unit.number} of ${courseLessons(unit.course).length}`}
        </span>
      </p>
      <h1 id="continue-title">
        {unit.kind === "review" ? "Chapter review" : <Title text={unit.title} />}
      </h1>
      <ol className="steps-line" aria-label="This lesson">
        {unit.steps.map((step, i) => {
          const state = stepState(unit, step, hasContent, progress);
          const next = step === target.step;
          const done = !next && (state === "done" || state === "skipped");
          return (
            <li key={step} className={next ? "is-next" : done ? "is-done" : undefined}>
              <span className="step-no">{i + 1}</span>
              {STEP_NAMES[step]}
              {done && <span className="step-word">done</span>}
            </li>
          );
        })}
      </ol>
      <div className="actions">
        <a className="btn btn-primary btn-large" href={unitHref(unit, target.step)}>
          Continue: {STEP_NAMES[target.step]}
        </a>
        <a className="btn btn-large" href={courseHref(course.id)}>
          Course page
        </a>
      </div>
      <div className="course-progress-line">
        <ProgressBar
          done={counts.done}
          total={counts.lessons}
          label={`${course.title} progress`}
          tone="course"
        />
        <span className="meta">
          {counts.done} of {counts.lessons} lessons, {percent(counts.done, counts.lessons)}%
        </span>
      </div>
    </section>
  );
}

/** One real course: its level, name, what it covers, its size and where the learner is. */
function CourseCard({ entry, progress }: { entry: ShelfCourse; progress: Progress }) {
  const course = entry.course;
  if (!course) return null;
  const n = courseCounts(course, hasContent, progress);
  const started = n.done > 0 || progress.done.some((k) => k.startsWith(`${course.id}-`));
  return (
    <li className="course-card" style={levelStyle(entry.level)}>
      <div className="card-top">
        <span className="level">{levelName(entry.level)}</span>
        <span className="subject-tag">sql</span>
      </div>
      <h3>
        <a href={courseHref(course.id)}>{entry.title}</a>
      </h3>
      <p className="desc">{entry.description}</p>
      <p className="meta counts">
        {n.lessons} lessons and {n.reviews} chapter reviews,{" "}
        {n.withContent === 0 ? "none written yet" : `${n.withContent} written so far`}
      </p>
      {started && (
        <ProgressBar
          done={n.done}
          total={n.lessons}
          label={`${course.title} progress`}
          tone="course"
        />
      )}
      <div className="card-foot">
        <span className={started ? "status in-progress" : "status"}>
          {started ? "In progress" : "Not started"}
        </span>
        {started && <span className="meta">{percent(n.done, n.lessons)}%</span>}
      </div>
    </li>
  );
}

/** Home (spec 042): the hero to continue, then the catalog to browse. */
export function Home({ progress }: { progress: Progress }) {
  const [subject, setSubject] = useState<SubjectFilter>("all");
  const [level, setLevel] = useState<LevelFilter>("all");
  const shelf = filterShelf(SUBJECTS, subject, level);
  const real = shelf.filter((s) => !s.planned).flatMap((s) => s.courses);
  const planned = shelf
    .filter((s) => s.planned)
    .flatMap((s) => s.courses.map((c) => ({ ...c, subject: s.id })));

  return (
    <main className="ui page home">
      <Hero progress={progress} />
      <section className="catalog" aria-labelledby="courses-title">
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
              <CourseCard key={entry.key} entry={entry} progress={progress} />
            ))}
          </ul>
        )}
        {planned.length > 0 && (
          <div className="planned">
            <h3 className="planned-head">Planned</h3>
            <ul className="cards">
              {planned.map((entry) => (
                <li key={entry.key} className="planned-card" style={levelStyle(entry.level)}>
                  <div className="card-top">
                    <span className="level">{levelName(entry.level)}</span>
                    <span className="subject-tag">{entry.subject}</span>
                  </div>
                  <h3>{entry.title}</h3>
                  <p>{entry.description}</p>
                </li>
              ))}
            </ul>
          </div>
        )}
        {shelf.length === 0 && (
          <p className="catalog-empty">
            No courses match these filters.{" "}
            <button
              type="button"
              className="btn btn-small"
              onClick={() => {
                setSubject("all");
                setLevel("all");
              }}
            >
              Show all courses
            </button>
          </p>
        )}
      </section>
    </main>
  );
}

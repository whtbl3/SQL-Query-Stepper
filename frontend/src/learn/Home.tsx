import { type CSSProperties, useState } from "react";
import { Strata } from "./Strata";
import { ProgressBar, Title } from "./bits";
import {
  LEVELS,
  type Level,
  type LevelFilter,
  SUBJECTS,
  type Subject,
  type SubjectFilter,
  filterShelf,
} from "./catalog";
import {
  continueTarget,
  courseById,
  courseCounts,
  courseLessons,
  nextUnit,
  sectionOf,
  stepState,
} from "./curriculum";
import { STEP_NAMES, hasContent } from "./lesson";
import type { Progress } from "./progress";
import { courseHref, unitHref } from "./router";

const levelStyle = (level: Level) => ({ "--level": `var(--level-${level})` }) as CSSProperties;
const percent = (done: number, total: number) => (total ? Math.round((done / total) * 100) : 0);

/** A few lines in each subject's own language, to show what it is about (spec 042). The SQL
 *  keywords take their clause colours; the other languages stay in ink. */
function Snippet({ subject }: { subject: Subject["id"] }) {
  if (subject === "sql")
    return (
      <pre className="snippet" aria-hidden="true">
        <span className="k-select">SELECT</span> city, COUNT(*){"\n"}
        <span className="k-from">FROM</span> customers{"\n"}
        <span className="k-where">WHERE</span> city <span className="k-where">IS NOT NULL</span>
        {"\n"}
        <span className="k-group">GROUP BY</span> city
      </pre>
    );
  if (subject === "python")
    return (
      <pre className="snippet" aria-hidden="true">
        <b>for</b> row <b>in</b> rows:{"\n"}
        {"    "}
        <b>if</b> row["city"] <b>is None</b>:{"\n"}
        {"        "}missing += 1
      </pre>
    );
  return (
    <pre className="snippet" aria-hidden="true">
      df.<b>dropna</b>(subset=["city"]){"\n"}
      {"  "}.<b>groupBy</b>("city"){"\n"}
      {"  "}.count()
    </pre>
  );
}

/** What the learner is on: the lesson, its three steps, Continue, the course's progress. */
function Feature({ progress }: { progress: Progress }) {
  const target = continueTarget(hasContent, progress);
  const unit = target?.unit;
  const course = unit ? courseById(unit.course) : undefined;
  if (!target || !unit || !course) {
    return (
      <section className="spread feature" aria-labelledby="continue-title">
        <div className="margin grid-motif">
          <p className="margin-head">
            Start <span className="accent-word">learning</span>
          </p>
          <p className="note">Begin with the first SQL course.</p>
        </div>
        <div className="body">
          <h1 id="continue-title">Learn SQL one clause at a time</h1>
          <p className="lead">
            Each lesson is Learn, Quiz and Practice, and every query runs in the Stepper.
          </p>
          <div className="actions">
            <a className="btn btn-primary btn-large" href={courseHref("basic")}>
              Open the Basic course
            </a>
          </div>
        </div>
      </section>
    );
  }
  const counts = courseCounts(course, hasContent, progress);
  const after = nextUnit(unit.course, hasContent, progress, unit.id);
  const section = sectionOf(unit);
  return (
    <section
      className="spread feature"
      aria-labelledby="continue-title"
      style={levelStyle(course.id)}
    >
      <div className="margin grid-motif">
        <p className="margin-head">
          Continue <span className="accent-word">learning</span>
        </p>
        <p className="note">Pick up the step you left.</p>
      </div>
      <div className="body">
        <p className="tagline">
          <span className="subject-tag">sql</span>
          <span className="level">{course.title}</span>
          <span className="meta">
            {unit.kind === "review"
              ? `${section?.title}, chapter review`
              : `${section?.title}, lesson ${unit.number} of ${courseLessons(unit.course).length}`}
          </span>
        </p>
        <h1 id="continue-title">
          {unit.kind === "review" ? "Chapter review" : <Title text={unit.title} />}
        </h1>
        <div className="feature-row">
          <ol className="steps-line" aria-label="This lesson">
            {unit.steps.map((step, i) => {
              const state = stepState(unit, step, hasContent, progress);
              const next = step === target.step;
              const done = state === "done" || state === "skipped";
              return (
                <li key={step} className={next ? "is-next" : done ? "is-done" : undefined}>
                  <span className="step-no">{i + 1}</span>
                  {STEP_NAMES[step]}
                  {(next || done) && <span className="step-word">{next ? "next" : "done"}</span>}
                </li>
              );
            })}
          </ol>
          <div className="actions">
            <a className="btn btn-primary btn-large" href={unitHref(unit, target.step)}>
              Continue: {STEP_NAMES[target.step]}
            </a>
            <a className="btn" href={courseHref(course.id)}>
              Course page
            </a>
          </div>
        </div>
        <div className="feature-foot">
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
          {after && (
            <a className="after" href={unitHref(after)}>
              <span className="meta">After this</span>
              <span className="after-title">
                {after.kind === "review" ? "Chapter review" : <Title text={after.title} />}
              </span>
            </a>
          )}
        </div>
      </div>
    </section>
  );
}

function SubjectPanel({ subject, progress }: { subject: Subject; progress: Progress }) {
  return (
    <article
      className={subject.planned ? "subject planned" : "subject"}
      aria-labelledby={`subject-${subject.id}`}
    >
      <header className="subject-head">
        <div>
          <p className="tagline">
            <span className="subject-tag">{subject.id}</span>
            <span className="meta">
              {subject.planned
                ? "planned"
                : `${subject.courses.length} ${subject.courses.length === 1 ? "course" : "courses"}`}
            </span>
          </p>
          <h3 id={`subject-${subject.id}`}>{subject.name}</h3>
        </div>
        <Snippet subject={subject.id} />
      </header>
      <ul className="levels">
        {subject.courses.map((entry) => {
          const course = entry.course;
          const n = course ? courseCounts(course, hasContent, progress) : null;
          return (
            <li
              key={entry.key}
              className={course ? "course-card" : "planned-row"}
              style={levelStyle(entry.level)}
            >
              <span className="level">{LEVELS.find((l) => l.id === entry.level)?.name}</span>
              <span className="row-state meta">
                {!n ? "planned" : n.done > 0 ? "" : "Not started"}
              </span>
              <div className="row-text">
                <h4>{course ? <a href={courseHref(course.id)}>{entry.title}</a> : entry.title}</h4>
                <p>{entry.description}</p>
                {n && (
                  <p className="meta">
                    {n.lessons} lessons and {n.reviews} chapter reviews,{" "}
                    {n.withContent === 0
                      ? "no lessons written yet"
                      : `${n.withContent} written so far`}
                  </p>
                )}
              </div>
              {n && n.done > 0 && course && (
                <div className="course-progress-line">
                  <ProgressBar
                    done={n.done}
                    total={n.lessons}
                    label={`${course.title} progress`}
                    tone="course"
                  />
                  <span className="meta">
                    {n.done} of {n.lessons} lessons, {percent(n.done, n.lessons)}%
                  </span>
                </div>
              )}
            </li>
          );
        })}
      </ul>
    </article>
  );
}

/** Home (spec 042): the lesson to continue, a seam, then the subjects on a shelf. */
export function Home({ progress }: { progress: Progress }) {
  const [subject, setSubject] = useState<SubjectFilter>("all");
  const [level, setLevel] = useState<LevelFilter>("all");
  const shelf = filterShelf(SUBJECTS, subject, level);

  return (
    <main className="ui page home">
      <Feature progress={progress} />
      <div className="seam">
        <Strata layers={5} seed={2} />
      </div>
      <section className="spread shelf" aria-labelledby="courses-title">
        <div className="margin">
          <h2 id="courses-title">Courses</h2>
          <p className="note">By subject and level.</p>
          <div className="quiet-filters">
            <label htmlFor="filter-subject" className="meta">
              Subject
            </label>
            <select
              id="filter-subject"
              value={subject}
              onChange={(e) => setSubject(e.target.value as SubjectFilter)}
            >
              <option value="all">All subjects</option>
              {SUBJECTS.map((s) => (
                <option key={s.id} value={s.id}>
                  {s.name}
                </option>
              ))}
            </select>
            <label htmlFor="filter-level" className="meta">
              Level
            </label>
            <select
              id="filter-level"
              value={level}
              onChange={(e) => setLevel(e.target.value as LevelFilter)}
            >
              <option value="all">All levels</option>
              {LEVELS.map((l) => (
                <option key={l.id} value={l.id}>
                  {l.name}
                </option>
              ))}
            </select>
          </div>
        </div>
        <div className="body subjects">
          {shelf.map((s) => (
            <SubjectPanel key={s.id} subject={s} progress={progress} />
          ))}
          {shelf.length === 0 && (
            <p className="shelf-empty">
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
        </div>
      </section>
    </main>
  );
}

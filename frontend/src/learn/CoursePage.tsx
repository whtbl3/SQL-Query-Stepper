import type { CSSProperties } from "react";
import { clauseOf } from "../clause";
import { Check, Lock, ProgressBar, Title } from "./bits";
import {
  type Course,
  STATIONS,
  type Unit,
  continueTarget,
  courseById,
  courseCounts,
  needsSignIn,
  nextUnit,
  sectionCounts,
  unitState,
} from "./curriculum";
import { hasContent, stepProgress } from "./lesson";
import type { Progress } from "./progress";
import { courseHref, hrefOf, unitHref } from "./router";

interface Marks {
  current: Unit | null;
  next: Unit | null;
  /** Signed out on a course that needs a sign-in: its rows show a lock (spec 043). */
  locked: boolean;
}

function marksFor(course: Course, progress: Progress, locked: boolean): Marks {
  const target = continueTarget(hasContent, progress, course.id);
  const current = target?.unit ?? null;
  return {
    current,
    next: current ? nextUnit(course.id, hasContent, progress, current.id) : null,
    locked,
  };
}

function stateWord(unit: Unit, progress: Progress, marks: Marks) {
  if (marks.locked) {
    return (
      <span className="state locked">
        <Lock /> Sign in to open
      </span>
    );
  }
  const state = unitState(unit, hasContent, progress);
  if (state === "done") {
    return (
      <span className="state done">
        <Check /> Done
      </span>
    );
  }
  if (state === "skipped") return <span className="state skipped">Done, quiz skipped</span>;
  if (unit.id === marks.current?.id) {
    return (
      <span className="state current">
        {state === "in-progress" ? "In progress" : "Start here"}
      </span>
    );
  }
  if (unit.id === marks.next?.id) return <span className="state next">Next up</span>;
  if (state === "in-progress") return <span className="state">In progress</span>;
  if (state === "no-content") return <span className="state">No content yet</span>;
  return <span className="state">Not started</span>;
}

function rowClass(unit: Unit, progress: Progress, marks: Marks, base: string): string {
  return [
    base,
    `is-${unitState(unit, hasContent, progress)}`,
    unit.id === marks.current?.id ? "is-current" : "",
    unit.id === marks.next?.id ? "is-next" : "",
    marks.locked ? "is-locked" : "",
  ]
    .filter(Boolean)
    .join(" ");
}

/** How far a lesson or review is: one bar and its percentage. */
function UnitBar({ unit, progress }: { unit: Unit; progress: Progress }) {
  const { finished, total, percent } = stepProgress(unit, progress);
  return (
    <span className="unit-bar">
      <ProgressBar done={finished} total={total} label={`${finished} of ${total} steps done`} />
      <span className="unit-percent">{percent}%</span>
    </span>
  );
}

function Outline({
  course,
  progress,
  marks,
}: { course: Course; progress: Progress; marks: Marks }) {
  return (
    <div className="outline">
      {course.sections.map((section) => {
        const n = sectionCounts(section, hasContent, progress);
        return (
          <section
            key={section.id}
            className="section-card"
            aria-labelledby={`${section.id}-title`}
          >
            <header className="section-head">
              <h2 id={`${section.id}-title`}>{section.title}</h2>
              <div className="section-progress">
                <span className="meta">
                  {n.done} of {n.lessons} lessons done
                </span>
                <ProgressBar done={n.done} total={n.lessons} label={`${section.title} progress`} />
              </div>
            </header>
            <ol className="lesson-rows">
              {section.lessons.map((lesson) => (
                <li key={lesson.id}>
                  <a
                    className={rowClass(lesson, progress, marks, "lesson-row")}
                    href={unitHref(lesson)}
                  >
                    <span className="lesson-no">{String(lesson.number).padStart(2, "0")}</span>
                    <span className="lesson-title">
                      <Title text={lesson.title} />
                    </span>
                    <UnitBar unit={lesson} progress={progress} />
                    {stateWord(lesson, progress, marks)}
                  </a>
                </li>
              ))}
              {section.review && (
                <li>
                  <a
                    className={rowClass(section.review, progress, marks, "lesson-row review-row")}
                    href={unitHref(section.review)}
                  >
                    <span className="lesson-no" />
                    <span className="lesson-title">
                      Chapter review
                      <span className="meta"> {reviewSummary(section.review)}</span>
                    </span>
                    <UnitBar unit={section.review} progress={progress} />
                    {stateWord(section.review, progress, marks)}
                  </a>
                </li>
              )}
            </ol>
          </section>
        );
      })}
    </div>
  );
}

function reviewSummary(review: Unit): string {
  const items = review.items ?? [];
  const quiz = items.filter((i) => i.kind === "quiz").length;
  const practice = items.filter((i) => i.kind === "practice").length;
  const parts = [
    quiz ? `${quiz} quiz` : "",
    practice ? `${practice} practice ${practice === 1 ? "task" : "tasks"}` : "",
  ].filter(Boolean);
  return parts.join(" and ");
}

function MapChip({ lesson, progress, marks }: { lesson: Unit; progress: Progress; marks: Marks }) {
  const state = unitState(lesson, hasContent, progress);
  return (
    <a className={rowClass(lesson, progress, marks, "map-chip")} href={unitHref(lesson)}>
      <span className="lesson-no">{String(lesson.number).padStart(2, "0")}</span>
      <span className="chip-title">
        <Title text={lesson.title} />
      </span>
      {marks.locked && (
        <span className="chip-lock">
          <Lock />
          <span className="visually-hidden">Sign in to open</span>
        </span>
      )}
      {(state === "done" || state === "skipped") && (
        <span className="chip-mark">
          <Check />
          <span className="visually-hidden">Done</span>
        </span>
      )}
      {lesson.id === marks.current?.id && <span className="chip-tag">Continue here</span>}
      {lesson.id === marks.next?.id && <span className="chip-tag">Next up</span>}
    </a>
  );
}

function CourseMap({
  course,
  progress,
  marks,
}: { course: Course; progress: Progress; marks: Marks }) {
  const lessons = course.sections.flatMap((s) => s.lessons);
  const beyond = course.sections
    .map((s) => ({ section: s, lessons: s.lessons.filter((l) => l.clause === "beyond") }))
    .filter((g) => g.lessons.length > 0);
  return (
    <div className="course-map">
      <p className="lead">
        The course’s lessons on the clause they teach, in the order a SELECT runs. Chapter reviews
        are in the outline.
      </p>
      <ol className="stations">
        {STATIONS.map((station, i) => {
          const clause = clauseOf(station);
          const here = lessons.filter((l) => l.clause === station);
          return (
            <li
              key={station}
              className="station"
              style={{ "--clause": `var(${clause.colorVar})` } as CSSProperties}
            >
              <div className="station-head">
                <span className="station-no">{i + 1}</span>
                <code className="station-name">{clause.keyword}</code>
              </div>
              <div className="station-lessons">
                {here.map((l) => (
                  <MapChip key={l.id} lesson={l} progress={progress} marks={marks} />
                ))}
              </div>
            </li>
          );
        })}
      </ol>
      {beyond.length > 0 && (
        <section className="beyond" aria-labelledby="beyond-title">
          <h2 id="beyond-title">Beyond SELECT</h2>
          <p className="meta">These statements are taught here but do not run in the Stepper.</p>
          <div className="beyond-groups">
            {beyond.map((g) => (
              <div key={g.section.id} className="beyond-group">
                <h3>{g.section.title}</h3>
                <div className="beyond-lessons">
                  {g.lessons.map((l) => (
                    <MapChip key={l.id} lesson={l} progress={progress} marks={marks} />
                  ))}
                </div>
              </div>
            ))}
          </div>
        </section>
      )}
    </div>
  );
}

/** A course (spec 040): its progress, Continue, and the outline or the knowledge map. */
export function CoursePage({
  courseId,
  tab,
  progress,
  signedIn,
}: { courseId: string; tab: "outline" | "map"; progress: Progress; signedIn: boolean }) {
  const course = courseById(courseId);
  if (!course) {
    return (
      <main className="ui page">
        <h1>No such course</h1>
        <p>
          <a href={hrefOf({ name: "home" })}>All courses</a>
        </p>
      </main>
    );
  }
  const n = courseCounts(course, hasContent, progress);
  const marks = marksFor(course, progress, !signedIn && needsSignIn(course.id));
  const target = continueTarget(hasContent, progress, course.id);
  return (
    <main
      className="ui page course"
      style={{ "--level": `var(--level-${course.id})` } as CSSProperties}
    >
      <header className="course-head">
        <div className="course-title">
          <a className="back" href={hrefOf({ name: "home" })}>
            All courses
          </a>
          <p className="tagline">
            <span className="subject-tag">sql</span>
            <span className="level">{course.title}</span>
            {marks.locked && (
              <span className="locked-note">
                <Lock /> Sign in to open its lessons
              </span>
            )}
          </p>
          <h1>{course.title}</h1>
          <p className="meta">
            {n.lessons} lessons and {n.reviews} chapter reviews in {course.sections.length}{" "}
            chapters, {n.withContent === 0 ? "none written yet" : `${n.withContent} written so far`}
          </p>
        </div>
        <div className="course-progress">
          <ProgressBar
            done={n.done}
            total={n.lessons}
            label={`${course.title} progress`}
            tone="course"
          />
          <p className="meta">
            {n.done} of {n.lessons} lessons done
          </p>
          {target && (
            <a className="btn btn-primary btn-large" href={unitHref(target.unit, target.step)}>
              {n.done === 0 && !progress.last ? "Start the course" : "Continue"}
            </a>
          )}
        </div>
      </header>
      <nav className="tabs" aria-label="Course views">
        <a href={courseHref(course.id)} aria-current={tab === "outline" ? "page" : undefined}>
          Outline
        </a>
        <a href={courseHref(course.id, "map")} aria-current={tab === "map" ? "page" : undefined}>
          Knowledge map
        </a>
      </nav>
      {tab === "outline" ? (
        <Outline course={course} progress={progress} marks={marks} />
      ) : (
        <CourseMap course={course} progress={progress} marks={marks} />
      )}
    </main>
  );
}

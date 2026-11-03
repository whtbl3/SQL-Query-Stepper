import { type CSSProperties, useState } from "react";
import { clauseOf } from "../clause";
import { Check, ProgressBar, Title } from "./bits";
import {
  type Course,
  type Lesson,
  type LessonKind,
  STATIONS,
  continueTarget,
  courseById,
  courseCounts,
  lessonState,
  nextLesson,
  sectionCounts,
} from "./curriculum";
import { KIND_NAMES, hasContent } from "./lesson";
import type { Progress } from "./progress";
import { courseHref, hrefOf, lessonHref } from "./router";

type Filter = "all" | LessonKind;

const FILTERS: { id: Filter; label: string }[] = [
  { id: "all", label: "All" },
  { id: "lesson", label: "Lessons" },
  { id: "quiz", label: "Quizzes" },
  { id: "practice", label: "Practice" },
];

interface Marks {
  current: Lesson | null;
  next: Lesson | null;
}

function marksFor(course: Course, progress: Progress): Marks {
  const current = continueTarget(progress, course.id);
  return { current, next: current ? nextLesson(course.id, progress, current.id) : null };
}

function stateWord(lesson: Lesson, progress: Progress, marks: Marks) {
  const state = lessonState(lesson, hasContent, progress);
  if (state === "done") {
    return (
      <span className="state done">
        <Check /> Done
      </span>
    );
  }
  if (lesson.id === marks.current?.id) {
    return (
      <span className="state current">
        {state === "in-progress" ? "In progress" : "Start here"}
      </span>
    );
  }
  if (lesson.id === marks.next?.id) return <span className="state next">Next up</span>;
  if (state === "no-content") return <span className="state">No content yet</span>;
  return <span className="state">Not started</span>;
}

function rowClass(lesson: Lesson, progress: Progress, marks: Marks, base: string): string {
  const state = lessonState(lesson, hasContent, progress);
  return [
    base,
    `is-${state}`,
    lesson.id === marks.current?.id ? "is-current" : "",
    lesson.id === marks.next?.id ? "is-next" : "",
  ]
    .filter(Boolean)
    .join(" ");
}

function Outline({
  course,
  progress,
  marks,
}: { course: Course; progress: Progress; marks: Marks }) {
  const [filter, setFilter] = useState<Filter>("all");
  return (
    <div className="outline">
      <fieldset className="segmented" aria-label="Lesson type">
        {FILTERS.map((f) => (
          <label key={f.id} className={filter === f.id ? "chosen" : undefined}>
            <input
              type="radio"
              name="lesson-type"
              value={f.id}
              checked={filter === f.id}
              onChange={() => setFilter(f.id)}
            />
            {f.label}
          </label>
        ))}
      </fieldset>
      {course.sections.map((section) => {
        const lessons = section.lessons.filter((l) => filter === "all" || l.kind === filter);
        if (lessons.length === 0) return null;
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
                  {n.done} of {n.lessons} done
                </span>
                <ProgressBar done={n.done} total={n.lessons} label={`${section.title} progress`} />
              </div>
            </header>
            <ol className="lesson-rows">
              {lessons.map((lesson) => (
                <li key={lesson.id}>
                  <a
                    className={rowClass(lesson, progress, marks, "lesson-row")}
                    href={lessonHref(lesson.id)}
                  >
                    <span className="lesson-no">{String(lesson.number).padStart(2, "0")}</span>
                    <span className="lesson-title">
                      <Title text={lesson.title} />
                    </span>
                    <span className="lesson-kind">
                      {lesson.kind === "lesson" ? "" : KIND_NAMES[lesson.kind]}
                    </span>
                    {stateWord(lesson, progress, marks)}
                  </a>
                </li>
              ))}
            </ol>
          </section>
        );
      })}
    </div>
  );
}

function MapChip({
  lesson,
  progress,
  marks,
}: { lesson: Lesson; progress: Progress; marks: Marks }) {
  const state = lessonState(lesson, hasContent, progress);
  return (
    <a className={rowClass(lesson, progress, marks, "map-chip")} href={lessonHref(lesson.id)}>
      <span className="lesson-no">{String(lesson.number).padStart(2, "0")}</span>
      <span className="chip-title">
        <Title text={lesson.title} />
      </span>
      {state === "done" && (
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
        The course’s lessons on the clause they teach, in the order a SELECT runs. Quizzes and
        practice are in the outline.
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
}: { courseId: string; tab: "outline" | "map"; progress: Progress }) {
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
  const marks = marksFor(course, progress);
  return (
    <main className="ui page course">
      <header className="course-head">
        <div className="course-title">
          <a className="back" href={hrefOf({ name: "home" })}>
            All courses
          </a>
          <h1>{course.title}</h1>
          <p className="meta">
            {n.lessons} lessons in {course.sections.length} sections,{" "}
            {n.withContent === 0 ? "none written yet" : `${n.withContent} written so far`}
          </p>
        </div>
        <div className="course-progress">
          <ProgressBar done={n.done} total={n.lessons} label={`${course.title} progress`} large />
          <p className="meta">
            {n.done} of {n.lessons} lessons done
          </p>
          {marks.current && (
            <a className="btn btn-primary btn-large" href={lessonHref(marks.current.id)}>
              {n.done === 0 && marks.current.number === 1 ? "Start the course" : "Continue"}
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

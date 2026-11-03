import { clauseOf } from "../clause";
import { ProgressBar, Title } from "./bits";
import {
  COURSES,
  continueTarget,
  courseById,
  courseCounts,
  courseLessons,
  nextUnit,
  sectionOf,
} from "./curriculum";
import { STEP_NAMES, hasContent } from "./lesson";
import type { Progress } from "./progress";
import { courseHref, unitHref } from "./router";

/** Home (spec 040): the step to continue, then the three courses. */
export function Home({ progress }: { progress: Progress }) {
  const target = continueTarget(hasContent, progress);
  const unit = target?.unit;
  const course = unit ? courseById(unit.course) : undefined;
  const counts = course ? courseCounts(course, hasContent, progress) : null;
  const after = unit ? nextUnit(unit.course, hasContent, progress, unit.id) : null;

  return (
    <main className="ui page home">
      {target && unit && course && counts ? (
        <section className="continue-card" aria-labelledby="continue-title">
          <div className="continue-main">
            <h1 id="continue-title">
              {unit.kind === "review" ? "Chapter review" : <Title text={unit.title} />}
            </h1>
            <p className="meta">
              {course.title}, {sectionOf(unit)?.title}
            </p>
            <p className="meta">
              {unit.kind === "review"
                ? `${STEP_NAMES[target.step]} of the chapter review`
                : `${STEP_NAMES[target.step]}, lesson ${unit.number} of ${courseLessons(unit.course).length}`}
            </p>
            <div className="actions">
              <a className="btn btn-primary btn-large" href={unitHref(unit, target.step)}>
                Continue: {STEP_NAMES[target.step]}
              </a>
              {after && (
                <a className="btn btn-quiet" href={unitHref(after)}>
                  <span className="btn-label">
                    Then:{" "}
                    {after.kind === "review" ? "Chapter review" : <Title text={after.title} />}
                  </span>
                </a>
              )}
            </div>
          </div>
          <div className="continue-side">
            {unit.clause && unit.clause !== "beyond" && (
              <p className="clause-big">
                <code style={{ color: `var(${clauseOf(unit.clause).colorVar})` }}>
                  {clauseOf(unit.clause).keyword}
                </code>
              </p>
            )}
            <ProgressBar
              done={counts.done}
              total={counts.lessons}
              label={`${course.title} progress`}
              large
            />
            <p className="meta">
              {counts.done} of {counts.lessons} lessons done
            </p>
          </div>
        </section>
      ) : (
        <section className="continue-card" aria-labelledby="continue-title">
          <div className="continue-main">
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
      )}

      <section aria-labelledby="courses-title">
        <h2 id="courses-title" className="section-title">
          Courses
        </h2>
        <ul className="course-cards">
          {COURSES.map((c) => {
            const n = courseCounts(c, hasContent, progress);
            return (
              <li key={c.id} className="course-card">
                <h3>
                  <a href={courseHref(c.id)}>{c.title}</a>
                </h3>
                <p className="meta">
                  {n.lessons} lessons and {n.reviews} chapter reviews
                </p>
                <p className="meta">
                  {n.withContent === 0
                    ? "No lessons written yet"
                    : `${n.withContent} ${n.withContent === 1 ? "lesson" : "lessons"} written so far`}
                </p>
                <ProgressBar done={n.done} total={n.lessons} label={`${c.title} progress`} />
                <p className="meta">
                  {n.done} of {n.lessons} done
                </p>
              </li>
            );
          })}
        </ul>
      </section>
    </main>
  );
}

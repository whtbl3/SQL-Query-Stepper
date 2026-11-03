import { clauseOf } from "../clause";
import { ProgressBar, Title } from "./bits";
import {
  COURSES,
  continueTarget,
  courseById,
  courseCounts,
  nextLesson,
  sectionOf,
} from "./curriculum";
import { KIND_NAMES, hasContent } from "./lesson";
import type { Progress } from "./progress";
import { courseHref, lessonHref } from "./router";

/** Home (spec 040): the lesson to continue, then the three courses. */
export function Home({ progress }: { progress: Progress }) {
  const target = continueTarget(progress);
  const course = target ? courseById(target.course) : undefined;
  const counts = course ? courseCounts(course, hasContent, progress) : null;
  const after = target ? nextLesson(target.course, progress, target.id) : null;

  return (
    <main className="ui page home">
      {target && course && counts ? (
        <section className="continue-card" aria-labelledby="continue-title">
          <div className="continue-main">
            <h1 id="continue-title">
              <Title text={target.title} />
            </h1>
            <p className="meta">
              {course.title}, {sectionOf(target)?.title}
            </p>
            <p className="meta">
              {KIND_NAMES[target.kind]} {target.number} of {counts.lessons}
              {hasContent(target.id) ? "" : ", no content yet"}
            </p>
            <div className="actions">
              <a className="btn btn-primary btn-large" href={lessonHref(target.id)}>
                Continue lesson
              </a>
              {after && (
                <a className="btn btn-quiet" href={lessonHref(after.id)}>
                  <span className="btn-label">
                    Then: <Title text={after.title} />
                  </span>
                </a>
              )}
            </div>
          </div>
          <div className="continue-side">
            {target.clause && target.clause !== "beyond" && (
              <p className="clause-big">
                <code style={{ color: `var(${clauseOf(target.clause).colorVar})` }}>
                  {clauseOf(target.clause).keyword}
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
              Every query in a lesson runs in the Stepper, step by step, on real tables.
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
                  {n.lessons} lessons in {c.sections.length} sections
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

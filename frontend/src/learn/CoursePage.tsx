import type { CSSProperties } from "react";
import { clauseOf } from "../clause";
import { resolveContent } from "../content/index";
import { pythonIndex } from "../content/index";
import {
  sectionIntroIn,
  sectionTitleIn,
  unitAimIn,
  unitTitleIn,
  useContentLang,
} from "../content/lang";
import { Check, Lock, ProgressBar, ReadingTime, Title } from "./bits";
import {
  type Course,
  STATIONS,
  type Unit,
  continueTarget,
  courseById,
  courseCounts,
  courseFacts,
  courseMinutes,
  courseName,
  levelOf,
  needsSignIn,
  nextUnit,
  sectionCounts,
  sectionMinutes,
  subjectOf,
  unitState,
  unitsLine,
} from "./curriculum";
import { hasContent, isLegacy, stepProgress } from "./lesson";
import { Crown, courseLocked, usePremium } from "./premium/Premium";
import type { Progress } from "./progress";
import { courseHref, hrefOf, unitHref } from "./router";

interface Marks {
  current: Unit | null;
  next: Unit | null;
  /** The knowledge map's next lesson: the map holds lessons only. */
  nextLesson: Unit | null;
  /** Signed out on a course that needs a sign-in: its rows show a lock (spec 043). */
  locked: boolean;
}

function marksFor(course: Course, progress: Progress, locked: boolean): Marks {
  const target = continueTarget(hasContent, progress, course.id);
  const current = target?.unit ?? null;
  const lessons = course.sections.flatMap((s) => s.lessons);
  const from = current ? lessons.findIndex((l) => l.number > current.number) : 0;
  const nextLesson =
    (from < 0 ? [] : lessons.slice(from)).find(
      (l) =>
        l.id !== current?.id && !["done", "skipped"].includes(unitState(l, hasContent, progress)),
    ) ?? null;
  return {
    current,
    next: current ? nextUnit(course.id, hasContent, progress, current.id) : null,
    nextLesson,
    locked,
  };
}

/** A pencil: this lesson is still being written. */
function Pencil() {
  return (
    <svg
      viewBox="0 0 16 16"
      width="12"
      height="12"
      aria-hidden="true"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.5"
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      <path d="m10.5 2.5 3 3L5 14H2v-3l8.5-8.5Z" />
    </svg>
  );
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
        <Check /> Xong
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
  if (unit.id === marks.next?.id) return <span className="state next">Next</span>;
  if (state === "in-progress") return <span className="state active">In progress</span>;
  if (state === "no-content")
    return (
      <span className="state unwritten">
        <Pencil /> {isLegacy(unit.id) ? "Being rewritten" : "No content yet"}
      </span>
    );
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

/** How far a unit is: one bar and its percentage. */
function UnitBar({ unit, progress }: { unit: Unit; progress: Progress }) {
  const { finished, total, percent } = stepProgress(unit, progress);
  if (finished === 0) return <span className="unit-bar none" aria-hidden="true" />;
  return (
    <span className="unit-bar">
      <ProgressBar done={finished} total={total} label={`${finished}/${total} steps done`} />
      <span className="unit-percent">{percent}%</span>
    </span>
  );
}

function Outline({
  course,
  progress,
  marks,
}: { course: Course; progress: Progress; marks: Marks }) {
  const [lang] = useContentLang();
  // The Python course's contents (spec 061) introduce each chapter and give each lesson's aim.
  const python = subjectOf(course.id) === "python";
  const sections = course.supplement ? [...course.sections, course.supplement] : course.sections;
  return (
    <div className="outline">
      {sections.map((section, chapterAt) => {
        const supplemental = section === course.supplement;
        const n = sectionCounts(section, hasContent, progress);
        const minutes = sectionMinutes(section);
        // Signed out, every row carries its lock, so none are folded away.
        const soon =
          !marks.locked &&
          section.units.every((u) => unitState(u, hasContent, progress) === "no-content");
        const rows = (
          <ol key="rows" className="lesson-rows">
            {section.units.map((unit) => (
              <li key={unit.id}>
                <a
                  className={rowClass(
                    unit,
                    progress,
                    marks,
                    unit.kind === "lesson" ? "lesson-row" : `lesson-row ${unit.kind}-row`,
                  )}
                  href={unitHref(unit)}
                >
                  <span className="lesson-no">{String(unit.number).padStart(2, "0")}</span>
                  <span className="lesson-title">
                    <Title text={unitTitleIn(unit, lang)} />
                    {python && <span className="lesson-aim">{unitAimIn(unit, lang)}</span>}
                    {unit.kind !== "lesson" && (
                      <span className="unit-kind">
                        {unit.kind === "quiz" ? "Chapter quiz" : "Chapter practice"}
                      </span>
                    )}
                  </span>
                  {unit.kind === "lesson" && resolveContent(unit.id)?.estimated_minutes ? (
                    <ReadingTime minutes={resolveContent(unit.id)?.estimated_minutes ?? 0} />
                  ) : (
                    <span aria-hidden="true" />
                  )}
                  <UnitBar unit={unit} progress={progress} />
                  {stateWord(unit, progress, marks)}
                </a>
              </li>
            ))}
          </ol>
        );
        const head = (
          <>
            <h2 key="title" id={`${section.id}-title`}>
              {python && <span className="chapter-no">Chapter {chapterAt + 1}</span>}
              {sectionTitleIn(section, lang)}
            </h2>
            {python && (
              <p key="intro" className="section-intro">
                {sectionIntroIn(section, lang)}
              </p>
            )}
            <span key="count" className="meta section-count">
              {supplemental ? (
                lang === "vi" ? (
                  `${n.units} mục tự chọn`
                ) : (
                  `${n.units} optional items`
                )
              ) : soon ? (
                <span className="soon-badge">Coming soon: {n.units} lessons</span>
              ) : (
                <>
                  {n.done}/{n.units} done
                </>
              )}
            </span>
            {!supplemental && minutes !== null && (
              <span className="meta section-time">
                <ReadingTime minutes={minutes} />
              </span>
            )}
            {!supplemental && !soon && (
              <ProgressBar
                done={n.done}
                total={n.units}
                label={`Progress in ${sectionTitleIn(section, lang)}`}
              />
            )}
          </>
        );
        return supplemental || soon ? (
          <details key={section.id} className="section-card section-soon">
            <summary className="section-head" aria-labelledby={`${section.id}-title`}>
              {head}
            </summary>
            {rows}
          </details>
        ) : (
          <section
            key={section.id}
            className="section-card"
            aria-labelledby={`${section.id}-title`}
          >
            <header className="section-head">{head}</header>
            {rows}
          </section>
        );
      })}
    </div>
  );
}

function MapChip({ lesson, progress, marks }: { lesson: Unit; progress: Progress; marks: Marks }) {
  const [lang] = useContentLang();
  const state = unitState(lesson, hasContent, progress);
  return (
    <a
      className={rowClass(lesson, progress, { ...marks, next: marks.nextLesson }, "map-chip")}
      href={unitHref(lesson)}
    >
      <span className="lesson-no">{String(lesson.number).padStart(2, "0")}</span>
      <span className="chip-title">
        <Title text={unitTitleIn(lesson, lang)} />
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
          <span className="visually-hidden">Xong</span>
        </span>
      )}
      {lesson.id === marks.current?.id && <span className="chip-tag">Continue here</span>}
      {lesson.id === marks.nextLesson?.id && <span className="chip-tag">Next</span>}
    </a>
  );
}

function CourseMap({
  course,
  progress,
  marks,
}: { course: Course; progress: Progress; marks: Marks }) {
  const [lang] = useContentLang();
  const lessons = course.sections.flatMap((s) => s.lessons);
  const beyond = course.sections
    .map((s) => ({ section: s, lessons: s.lessons.filter((l) => l.clause === "beyond") }))
    .filter((g) => g.lessons.length > 0);
  return (
    <div className="course-map">
      <p className="lead">
        The course's lessons are placed by the clause they teach, in the order a SELECT runs.
        Chapter quizzes and practices are in the contents.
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
                <h3>{sectionTitleIn(g.section, lang)}</h3>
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

/** The Python course's introduction (spec 061): what the course is, what this level leads
 *  to, and what to have done first (the first lesson's prerequisite, the level before's
 *  closing project). */
function CourseIntro({ course, lang }: { course: Course; lang: "vi" | "en" }) {
  const first = course.sections[0]?.units[0];
  const lesson = first ? resolveContent(first.id) : undefined;
  const needed = lesson?.prerequisites[0] ? resolveContent(lesson.prerequisites[0]) : undefined;
  const neededCourse = needed?.course ? courseById(needed.course) : undefined;
  const about = pythonIndex
    ? (lang === "en" && pythonIndex.description_en) || pythonIndex.description
    : "";
  return (
    <div className="course-intro">
      <p className="lead">{about}</p>
      <p className="meta">
        {needed && neededCourse ? (
          <>
            Start after{" "}
            <a href={unitHref({ id: needed.id })}>
              {(lang === "en" && needed.en?.title) || needed.title}
            </a>{" "}
            ({courseName(neededCourse)}).
          </>
        ) : (
          "No programming experience needed."
        )}{" "}
        {course.sections.length} chapters, in learning order; each lesson is read, then a quiz, then
        a program to write. Examples use CPython 3.12.
      </p>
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
        <h1>Course not found</h1>
        <p>
          <a href={hrefOf({ name: "home" })}>All courses</a>
        </p>
      </main>
    );
  }
  const n = courseCounts(course, hasContent, progress);
  const facts = courseFacts(course);
  const marks = marksFor(course, progress, !signedIn && needsSignIn(course.id));
  const premiumState = usePremium();
  const target = continueTarget(hasContent, progress, course.id);
  const python = subjectOf(course.id) === "python";
  const level = levelOf(course.id);
  const [lang] = useContentLang();
  return (
    <main
      className={`ui page course${python ? " course-python" : ""}`}
      style={{ "--level": `var(--level-${level})` } as CSSProperties}
    >
      <header className="course-head">
        <div className="course-title">
          <a className="back" href={hrefOf({ name: "home" })}>
            All courses
          </a>
          <p className="tagline">
            <span className="subject-tag">{subjectOf(course.id)}</span>
            <span className="level">{course.title}</span>
            {marks.locked && (
              <span className="locked-note">
                <Lock /> Sign in to open the lessons
              </span>
            )}
            {!marks.locked && courseLocked(premiumState, course.id) && (
              <span className="locked-note premium-note">
                <Crown /> Premium · <a href={hrefOf({ name: "pricing" })}>See plans</a>
              </span>
            )}
          </p>
          <h1>{python ? courseName(course) : course.title}</h1>
          {python && <CourseIntro course={course} lang={lang} />}
          <p className="meta">
            {unitsLine(n)} in {course.sections.length} chapters
          </p>
          <p className="meta course-meta-line">
            {courseMinutes(course) !== null && <ReadingTime minutes={courseMinutes(course) ?? 0} />}
            {facts.questions > 0 && <span>{facts.questions} quiz questions</span>}
            {facts.exercises > 0 && (
              <span>
                {facts.exercises} {python ? "Python" : "SQL"} exercises
              </span>
            )}
          </p>
        </div>
        <div className="course-progress">
          <ProgressBar
            done={n.done}
            total={n.units}
            label={`Progress in ${course.title}`}
            tone="course"
          />
          <p className="meta">
            {n.done}/{n.units} items
          </p>
          {target && (
            <a className="btn btn-primary btn-large" href={unitHref(target.unit, target.step)}>
              {n.done === 0 && !progress.last ? "Start the course" : "Continue"}
            </a>
          )}
        </div>
      </header>
      {/* The knowledge map places SQL lessons on a SELECT's clauses; Python has contents only. */}
      {!python && (
        <nav className="tabs" aria-label="Course views">
          <a href={courseHref(course.id)} aria-current={tab === "outline" ? "page" : undefined}>
            Contents
          </a>
          <a href={courseHref(course.id, "map")} aria-current={tab === "map" ? "page" : undefined}>
            Knowledge map
          </a>
        </nav>
      )}
      {tab === "outline" || python ? (
        <Outline course={course} progress={progress} marks={marks} />
      ) : (
        <CourseMap course={course} progress={progress} marks={marks} />
      )}
    </main>
  );
}

import { type CSSProperties, useState } from "react";
import { dayOf, readDays, streakOf, xpOf } from "./activity";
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
  canBeDone,
  continueTarget,
  courseById,
  courseCounts,
  courseUnits,
  needsSignIn,
  unitsLine,
} from "./curriculum";
import { hasContent, stepProgress } from "./lesson";
import type { Progress } from "./progress";
import { courseHref } from "./router";

const levelStyle = (level: Level) => ({ "--level": `var(--level-${level})` }) as CSSProperties;
const percent = (done: number, total: number) => (total ? Math.round((done / total) * 100) : 0);
const levelName = (level: Level) => LEVELS.find((l) => l.id === level)?.name ?? level;

/** The hero (spec 042) has three states in one place.
 *  - Signed out, before any lesson has been opened: a welcome to the platform, all its
 *    subjects, not SQL alone.
 *  - Signed in, before any lesson: a quiet invitation to start, beside My Activity, which
 *    shows from the sign-in on (spec 043).
 *  - Once a lesson has been opened (progress.last): a small card for that lesson's course,
 *    its progress and "Continue learning", which opens the course page. Opening a lesson
 *    completes nothing: progress only moves when a step is done or skipped. */
function Hero({ progress, name }: { progress: Progress; name: string | null }) {
  const target = continueTarget(hasContent, progress);
  const unit = target?.unit;
  const course = unit ? courseById(unit.course) : undefined;
  if ((!target || !unit || !course) && name) {
    return (
      <section key="start" className="hero continue" aria-labelledby="continue-title">
        <div className="continue-row">
          <div className="start-card">
            <div>
              <h1 id="continue-title">Bắt đầu học hôm nay</h1>
              <p className="meta">Bạn chưa bắt đầu khóa học nào.</p>
            </div>
            <a className="btn btn-primary" href={courseHref("basic")}>
              Bắt đầu
            </a>
          </div>
          <ActivityCard progress={progress} name={name} />
        </div>
      </section>
    );
  }
  if (!target || !unit || !course) {
    return (
      <section key="welcome" className="hero" aria-labelledby="continue-title">
        <h1 id="continue-title">Học dữ liệu từng bước một</h1>
        <p className="lead">Mỗi bài có Bài học, Quiz và Thực hành, bắt đầu với SQL.</p>
        <div className="actions">
          <a className="btn btn-primary btn-large" href={courseHref("basic")}>
            Bắt đầu học
          </a>
        </div>
      </section>
    );
  }
  // The course's progress, step by step: a lesson two thirds through counts two thirds.
  const lessons = courseUnits(course.id).filter((u) => canBeDone(u, hasContent));
  const finished = lessons.reduce((sum, lesson) => {
    const p = stepProgress(lesson, progress);
    return sum + (p.total ? p.finished / p.total : 0);
  }, 0);
  const share = lessons.length ? Math.round((finished / lessons.length) * 100) : 0;
  return (
    <section
      key="continue"
      className="hero continue"
      aria-labelledby="continue-title"
      style={levelStyle(course.id)}
    >
      <div className="continue-row">
        <div className="continue-card">
          <h1 id="continue-title" className="level">
            SQL {course.title}
          </h1>
          <div className="continue-progress">
            <ProgressBar
              done={Math.round(finished * 100)}
              total={lessons.length * 100}
              label={`Tiến độ ${course.title}`}
              tone="course"
            />
            <span className="meta">{share}%</span>
          </div>
          <div className="actions">
            <a className="btn btn-primary btn-large" href={courseHref(course.id)}>
              Học tiếp
            </a>
          </div>
        </div>
        {name && <ActivityCard progress={progress} name={name} />}
      </div>
    </section>
  );
}

/** My Activity (spec 043): who is learning, their daily streak and their XP, all from
 *  finished steps (see activity.ts); nothing here is shown unless it was earned. */
function ActivityCard({ progress, name }: { progress: Progress; name: string }) {
  const streak = streakOf(readDays(), dayOf(new Date()));
  const xp = xpOf(progress);
  return (
    <aside className="activity-card" aria-labelledby="activity-title">
      <h2 id="activity-title" className="activity-head">
        Hoạt động của tôi
      </h2>
      <div className="activity-body">
        <div className="who">
          <span className="avatar" aria-hidden="true">
            {name.trim().charAt(0).toUpperCase() || "?"}
          </span>
          <span className="who-name">{name}</span>
        </div>
        <dl className="activity-figures">
          <div>
            <dt>Chuỗi ngày học</dt>
            <dd>{streak} ngày</dd>
          </div>
          <div>
            <dt>Tổng XP</dt>
            <dd>{xp.toLocaleString("vi")} XP</dd>
          </div>
        </dl>
      </div>
    </aside>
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
          <span className="card-lock" title="Đăng nhập để mở các bài học">
            <Lock />
            <span className="visually-hidden">Đăng nhập để mở các bài học</span>
          </span>
        )}
        <span className="subject-tag">sql</span>
      </div>
      <h3>
        <a href={courseHref(course.id)}>{entry.title}</a>
      </h3>
      <p className="desc">{entry.description}</p>
      <p className="meta counts">{unitsLine(n)}</p>
      {started && (
        <ProgressBar
          done={n.done}
          total={n.units}
          label={`Tiến độ ${course.title}`}
          tone="course"
        />
      )}
      <div className="card-foot">
        <span className={started ? "status in-progress" : "status"}>
          {started ? "Đang học" : "Chưa học"}
        </span>
        {started && <span className="meta">{percent(n.done, n.units)}%</span>}
      </div>
    </li>
  );
}

/** Home (spec 042): the hero to continue, then the catalog to browse. */
export function Home({ progress, name }: { progress: Progress; name: string | null }) {
  const [subject, setSubject] = useState<SubjectFilter>("all");
  const [level, setLevel] = useState<LevelFilter>("all");
  const shelf = filterShelf(SUBJECTS, subject, level);
  const real = shelf.filter((s) => !s.planned).flatMap((s) => s.courses);
  const planned = shelf
    .filter((s) => s.planned)
    .flatMap((s) => s.courses.map((c) => ({ ...c, subject: s.id })));

  return (
    <main className="ui page home">
      <Hero progress={progress} name={name} />
      <section className="catalog" aria-labelledby="courses-title">
        <div className="catalog-head">
          <h2 id="courses-title">Khóa học</h2>
          <div className="filters">
            <fieldset className="pills">
              <legend>môn</legend>
              {(["all", ...SUBJECTS.map((s) => s.id)] as SubjectFilter[]).map((id) => (
                <button
                  key={id}
                  type="button"
                  aria-pressed={subject === id}
                  onClick={() => setSubject(id)}
                >
                  {id === "all" ? "Tất cả" : SUBJECTS.find((s) => s.id === id)?.name}
                </button>
              ))}
            </fieldset>
            <fieldset className="pills">
              <legend>cấp độ</legend>
              <button type="button" aria-pressed={level === "all"} onClick={() => setLevel("all")}>
                Tất cả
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
            <h3 className="planned-head">Sắp có</h3>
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
              Xem tất cả khóa học
            </button>
          </p>
        )}
      </section>
    </main>
  );
}

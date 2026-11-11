import { type CSSProperties, Suspense, lazy, useEffect, useRef, useState } from "react";
import { ChalkPlot } from "./Brand";
import { AreaIcon, SubjectIcon } from "./SubjectIcon";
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
import { STEP_NAMES, hasContent, stepProgress } from "./lesson";
import practiceData from "./practice-data.json";
import type { Progress } from "./progress";
import { installReveal } from "./reveal";
import { courseHref, hrefOf, unitHref } from "./router";

// The hero's Sandbox preview carries the code editor; it arrives after the page's text.
const HomeSandbox = lazy(() => import("./HomeSandbox").then((m) => ({ default: m.HomeSandbox })));

// What the learning area holds, counted from the catalog itself.
const COURSE_STAT = (() => {
  const courses = SUBJECTS.flatMap((s) => s.courses).filter((c) => c.course);
  const units = courses.reduce((n, c) => n + (c.course ? courseUnits(c.course.id).length : 0), 0);
  return `${courses.length} khóa, ${units} mục`;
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

/** Public catalog, a first-course invitation, or the learner's actual next step. */
function Hero({ progress, name }: { progress: Progress; name: string | null }) {
  const target = continueTarget(hasContent, progress);
  const unit = target?.unit;
  const course = unit ? courseById(unit.course) : undefined;
  if (!name)
    return (
      <div className="home-landing-content">
        <ChalkPlot points={HERO_LINE} cell={68} lit={3} />
        <section className="home-introduction" aria-labelledby="home-title">
          <h1 id="home-title">
            Học dữ liệu.
            <br />
            Hiểu cách nó <span>vận hành.</span>
          </h1>
          <p className="lead">
            Học SQL, Python, Spark và các công nghệ dữ liệu theo từng bước. Thực hành thiết kế mô
            hình và giải quyết các tình huống thực tế.
          </p>
          <div className="actions">
            <a className="btn btn-primary" href="#courses-title">
              Khám phá khóa học
            </a>
            <a className="btn btn-quiet" href="/sandbox">
              Thử Sandbox
            </a>
          </div>
          {target && unit && (
            <a className="guest-resume" href={unitHref(unit, target.step)}>
              Tiếp tục bài đã mở: {unit.title}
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
          <p className="home-intro">Xin chào, {name}</p>
          <h1 id="continue-title">Chọn khóa để bắt đầu</h1>
          <p className="lead">
            Bạn chưa bắt đầu khóa học nào. Basic là nơi làm quen với SQL, từ câu SELECT đầu tiên.
          </p>
          <a className="btn btn-primary btn-large" href={courseHref("basic")}>
            Bắt đầu với Basic
          </a>
          <p className="meta welcome-note">Tiến độ hiện được lưu trong trình duyệt này.</p>
        </div>
        <div className="first-course-note">
          <span className="subject-tag">SQL Basic</span>
          <h2>Từ đọc dữ liệu đến gom nhóm</h2>
          <p>SELECT, WHERE, sắp xếp, hàm và GROUP BY.</p>
          <p className="meta">{courseUnits("basic").length} bài, gồm bài học, quiz và thực hành</p>
        </div>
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
      style={levelStyle(course.id)}
    >
      <div className="member-heading">
        <p className="home-intro">Xin chào, {name}</p>
        <h1 id="continue-title">Tiếp tục học</h1>
        <p className="meta">Bài học và tiến độ của bạn trong trình duyệt này.</p>
      </div>
      <div className="continue-row">
        <div className="continue-card">
          <p className="level">SQL {course.title}</p>
          <h2>{unit.title}</h2>
          <p className="resume-step">
            Bài {unit.number}, {STEP_NAMES[target.step]}
          </p>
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
            <a className="btn btn-primary btn-large" href={unitHref(unit, target.step)}>
              Tiếp tục học
            </a>
            <a className="btn" href={courseHref(course.id)}>
              Xem lộ trình
            </a>
          </div>
        </div>
        <ActivityCard progress={progress} name={name} />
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
            <span>Cần đăng nhập</span>
          </span>
        )}
      </div>
      <div className="card-title">
        <SubjectIcon subject="sql" />
        <h3>
          <a href={courseHref(course.id)}>{entry.title}</a>
        </h3>
      </div>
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
        {started && <span className="status in-progress">Đang học</span>}
        {started && (
          <span className="meta">
            {n.done}/{n.units} mục xong
          </span>
        )}
        <a className="course-action" href={courseHref(course.id)}>
          {signedIn ? "Xem lộ trình" : needsSignIn(course.id) ? "Xem nội dung" : "Xem khóa học"}
        </a>
      </div>
    </li>
  );
}

/** Home (spec 042): the hero to continue, then the catalog to browse. */
export function Home({
  progress,
  name,
}: { progress: Progress; name: string | null; onSignIn: () => void }) {
  const page = useRef<HTMLElement>(null);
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
      <Hero progress={progress} name={name} />
      <section className="explore-areas" aria-labelledby="areas-title" data-reveal>
        <div className="area-heading">
          <h2 id="areas-title">
            Học có lộ trình. <span className="accent">Luyện tập có mục tiêu.</span>
          </h2>
          <p>
            Khóa học SQL, Python và Spark nằm chung một thư viện. Thiết kế dữ liệu và Phỏng vấn là
            nơi áp dụng kiến thức.
          </p>
        </div>
        <div className="area-grid">
          <a href="#courses-title">
            <AreaIcon name="courses" />
            <h3>Học theo lộ trình</h3>
            <p>Học SQL, Python và Spark qua bài học, quiz và thực hành.</p>
            <span className="area-foot">
              <span className="area-stat">{COURSE_STAT}</span>
              <span className="area-action">Khám phá khóa học</span>
            </span>
          </a>
          <a href={hrefOf({ name: "practice", area: "modeling" })}>
            <AreaIcon name="modeling" />
            <h3>Thiết kế dữ liệu</h3>
            <p>Luyện thiết kế schema, quan hệ và mô hình cho dữ liệu thực tế.</p>
            <span className="area-foot">
              <span className="area-stat">{practiceData.modeling.length} bài tập</span>
              <span className="area-action">Thử bài thiết kế</span>
            </span>
          </a>
          <a href={hrefOf({ name: "practice", area: "interviews" })}>
            <AreaIcon name="interviews" />
            <h3>Phỏng vấn</h3>
            <p>Luyện lập trình, thiết kế hệ thống và gỡ lỗi qua từng tình huống.</p>
            <span className="area-foot">
              <span className="area-stat">{practiceData.interviews.length} tình huống</span>
              <span className="area-action">Xem bài phỏng vấn</span>
            </span>
          </a>
        </div>
      </section>
      <section className="catalog" aria-labelledby="courses-title" data-reveal>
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
            Không có khóa học phù hợp với bộ lọc.{" "}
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
      <footer className="datacravio-footer">
        <span>Chalkline.</span>
        <p>Luôn tò mò. Xây dựng cùng dữ liệu.</p>
        <a href="/sandbox">Mở Sandbox</a>
      </footer>
    </main>
  );
}

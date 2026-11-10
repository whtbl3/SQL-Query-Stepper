import { type CSSProperties, useCallback, useEffect, useRef, useState } from "react";
import { Stepper, type StepperRan, type StepperRequest } from "../App";
import { checkAnswer } from "../api";
import { clauseOf } from "../clause";
import { LessonRenderer } from "../content/LessonRenderer";
import { resolveContent } from "../content/index";
import { LearnContents, sectionsOf } from "./LearnContents";
import { LessonBlocks } from "./LessonBlocks";
import { type CheckState, Practice } from "./Practice";
import { Quiz } from "./Quiz";
import { StepBar } from "./StepBar";
import { UnitComplete } from "./UnitComplete";
import { ProgressBar, ReadingTime, Title } from "./bits";
import {
  type StepId,
  type Unit,
  courseById,
  courseCounts,
  courseUnits,
  firstOpenStep,
  sectionOf,
  stepKey,
  unitById,
  unitState,
} from "./curriculum";
import { feedbackFor } from "./feedback";
import { CONTENT, type Exercise, STEP_NAMES, hasContent, isLegacy, stepProgress } from "./lesson";
import { type Progress, markDone, markSkipped, visit } from "./progress";
import { courseHref, hrefOf, navigate, unitHref } from "./router";

type Update = (change: (p: Progress) => Progress) => void;

const NEXT_LABEL: Record<Unit["kind"], string> = {
  lesson: "Bài tiếp theo",
  quiz: "Tiếp: quiz chương",
  practice: "Tiếp: thực hành chương",
};

const KIND_NAME: Record<Unit["kind"], string> = {
  lesson: "Bài học",
  quiz: "Quiz chương",
  practice: "Thực hành chương",
};

/** The key under which one exercise of a practice step is remembered as solved. */
const exerciseKey = (unit: string, i: number) => `${unit}/practice-${i + 1}`;

function NoContent({
  unit,
  step,
  next,
}: { unit: Unit; step: StepId; next: { href: string; label: string } | null }) {
  // A unit still on the old data is being rewritten (spec 048).
  if (isLegacy(unit.id)) {
    return (
      <div className="empty-note">
        <h2>Bài này đang được viết lại</h2>
        <p>Bài đang được viết lại theo dữ liệu mới của khóa học. Bạn quay lại sau nhé.</p>
        {next && (
          <div className="quiz-actions">
            <a className="btn btn-primary" href={next.href}>
              {next.label}
            </a>
          </div>
        )}
      </div>
    );
  }
  return (
    <div className="empty-note">
      <h2>Chưa có nội dung</h2>
      <p>
        {unit.kind === "lesson"
          ? `Phần ${STEP_NAMES[step].toLowerCase()} của bài này chưa được viết.`
          : "Bài này chưa được viết."}
      </p>
      <div className="quiz-actions">
        {next && (
          <a className="btn btn-primary" href={next.href}>
            {next.label}
          </a>
        )}
        {unit.runnable && (
          <a className="btn btn-quiet" href={hrefOf({ name: "sandbox" })}>
            Thử câu lệnh trong Sandbox
          </a>
        )}
      </div>
    </div>
  );
}

/** A unit (a lesson's Learn, Quiz and Practice, or a chapter quiz or practice), one step at a
 *  time on one page (spec 040, revision 3). The Stepper stays mounted across steps. */
export function UnitPage({
  unitId,
  routeStep,
  progress,
  update,
}: { unitId: string; routeStep: StepId | null; progress: Progress; update: Update }) {
  const unit = unitById(unitId);
  const content = unit ? CONTENT[unit.id] : undefined;
  const fileLesson = resolveContent(unitId);
  // Opened without a step, a unit opens at its first step not done, and stays there: when
  // progress changes (the last exercise solved) the page must not move to another step.
  const opened = useRef<{ unit: string; step: StepId } | null>(null);
  if (unit && !(routeStep && unit.steps.includes(routeStep)) && opened.current?.unit !== unit.id) {
    opened.current = { unit: unit.id, step: firstOpenStep(unit, hasContent, progress) };
  }
  const step: StepId | null = unit
    ? routeStep && unit.steps.includes(routeStep)
      ? routeStep
      : (opened.current?.step ?? firstOpenStep(unit, hasContent, progress))
    : null;
  // The address says the step too, so a reload or a link keeps it.
  useEffect(() => {
    if (unit && step && routeStep !== step) {
      history.replaceState(history.state, "", unitHref(unit, step));
    }
  }, [unit, step, routeStep]);

  const [request, setRequest] = useState<StepperRequest | null>(null);
  // The Stepper beside Learn opens only when asked (spec 044, changed 2026-11-04): Show
  // Stepper, or running an example. Every lesson starts with the text alone; Practice always
  // shows it, since its editor is where you answer.
  const [stepperShown, setStepperShown] = useState(false);
  // Beside a lesson a run shows its result; the steps open when asked and stay open for
  // the rest of the unit (spec 049).
  const [stepsOpen, setStepsOpen] = useState(false);
  // biome-ignore lint/correctness/useExhaustiveDependencies: a new unit closes the steps
  useEffect(() => {
    setStepsOpen(false);
  }, [unitId]);
  const showStepper = setStepperShown;
  const nonce = useRef(0);
  const sql = useRef("");
  const ranOnce = useRef(false);
  const [exercise, setExercise] = useState(0);
  const [check, setCheck] = useState<CheckState>({ state: "idle" });
  const awaiting = useRef<{ exercise: Exercise; index: number } | null>(null);
  // Whether each unit was already finished when this page first showed it: finishing it
  // here plays the completion mark once (review of spec 048).
  const finishedAtOpen = useRef<Record<string, boolean>>({});

  const ask = useCallback((query: string, run: boolean) => {
    nonce.current += 1;
    if (run) ranOnce.current = true;
    setRequest({ sql: query, run, nonce: nonce.current });
  }, []);

  useEffect(() => {
    if (unit && step) update((p) => visit(p, stepKey(unit.id, step)));
  }, [unit, step, update]);

  // Shown without an example of its own, the Stepper runs the lesson's first one, so it is
  // never blank.
  useEffect(() => {
    if (step !== "learn" || ranOnce.current || !stepperShown) return;
    // The first example that runs: a syntax pattern (`SELECT cột FROM tên_bảng`) does not.
    const first = content?.learn?.blocks.find((b) => "sql" in b && b.run !== false);
    if (first && "sql" in first) ask(first.sql, true);
  }, [step, content, ask, stepperShown]);

  // Practice puts the exercise's starting query in the editor; nothing runs yet.
  const exercises = content?.practice?.exercises ?? [];
  const current = exercises[exercise];
  useEffect(() => {
    setCheck({ state: "idle" });
    awaiting.current = null;
    // Without a starter the editor starts empty, so no other query looks like a hint.
    if (step === "practice" && current) ask(current.starter ?? "", false);
  }, [step, current, ask]);

  /** An exercise solved (or a worked example read); the step is done once all are. */
  const markSolved = useCallback(
    (index: number) => {
      if (!unit) return;
      update((p) => {
        let next = markDone(p, exerciseKey(unit.id, index));
        if (exercises.every((_, i) => next.done.includes(exerciseKey(unit.id, i)))) {
          next = markDone(next, stepKey(unit.id, "practice"));
        }
        return next;
      });
    },
    [unit, exercises, update],
  );

  const onRan = useCallback(
    (ran: StepperRan) => {
      const waiting = awaiting.current;
      if (!waiting || !unit) return;
      awaiting.current = null;
      if (!ran.ok) {
        setCheck({ state: "error", message: ran.error?.message ?? "", kind: ran.error?.kind });
        return;
      }
      checkAnswer(
        ran.sql,
        waiting.exercise.reference ?? "",
        waiting.exercise.ordered ?? false,
        waiting.exercise.names,
      )
        .then((result) => {
          setCheck({ state: "done", feedback: feedbackFor(result) });
          if (!result.correct) return;
          markSolved(waiting.index);
        })
        .catch((e: unknown) =>
          setCheck({ state: "error", message: e instanceof Error ? e.message : String(e) }),
        );
    },
    [unit, markSolved],
  );

  if (!unit || !step) {
    return (
      <main className="ui page">
        <h1>Không có bài này</h1>
        <p>
          <a href={hrefOf({ name: "home" })}>Tất cả khóa học</a>
        </p>
      </main>
    );
  }

  const course = courseById(unit.course);
  const section = sectionOf(unit);
  const counts = course ? courseCounts(course, hasContent, progress) : null;
  const units = courseUnits(unit.course);
  const at = units.findIndex((u) => u.id === unit.id);
  const nextUnit = units[at + 1] ?? null;
  const stepAt = unit.steps.indexOf(step);
  const nextStep = unit.steps[stepAt + 1] as StepId | undefined;
  const onward = nextStep
    ? { href: unitHref(unit, nextStep), label: `Sang ${STEP_NAMES[nextStep].toLowerCase()}` }
    : nextUnit
      ? {
          href: unitHref(nextUnit),
          label: NEXT_LABEL[nextUnit.kind],
        }
      : { href: courseHref(unit.course), label: "Về trang khóa học" };
  const written = unit.steps.some((s) => hasContent(unit, s));
  const steps = stepProgress(unit, progress);
  const withStepper = unit.runnable && written;
  const solved = exercises
    .map((_, i) => i)
    .filter((i) => progress.done.includes(exerciseKey(unit.id, i)));
  const run = withStepper
    ? (query: string) => {
        showStepper(true);
        ask(query, true);
      }
    : undefined;
  const stepperHidden = withStepper && step === "learn" && !stepperShown;
  // The contents rail sits beside the text while no Stepper is open (spec 044).
  const sections = step === "learn" ? sectionsOf(content?.learn?.blocks ?? []) : [];
  const withRail = sections.length >= 2 && (!withStepper || !stepperShown);
  const key = (s: StepId) => stepKey(unit.id, s);
  const state = unitState(unit, hasContent, progress);
  const finished = state === "done" || state === "skipped";
  if (!(unit.id in finishedAtOpen.current)) finishedAtOpen.current[unit.id] = finished;
  const complete = finished ? (
    <UnitComplete unit={unit} fresh={!finishedAtOpen.current[unit.id]} next={onward} />
  ) : null;

  let body: JSX.Element;
  if (step === "practice" && !unit.runnable && !hasContent(unit, "practice")) {
    body = (
      <div className="empty-note">
        <h2>Chưa có phần thực hành</h2>
        <p>Ở đây chỉ chạy được câu lệnh SELECT, nên bài này tạm chưa có phần thực hành.</p>
        <div className="quiz-actions">
          <a className="btn btn-primary" href={onward.href}>
            {onward.label}
          </a>
        </div>
      </div>
    );
  } else if (fileLesson && step === "learn") {
    body = (
      <>
        <LessonRenderer lesson={fileLesson} />
        <div className="step-end">
          <a
            className="btn btn-primary btn-large"
            href={onward.href}
            onClick={() => update((p) => markDone(p, key("learn")))}
          >
            Đã đọc bài học · {onward.label}
          </a>
        </div>
      </>
    );
  } else if (!hasContent(unit, step)) {
    body = <NoContent unit={unit} step={step} next={onward} />;
  } else if (step === "learn") {
    const blocks = content?.learn?.blocks ?? [];
    body = (
      <div className="learn-body">
        {withStepper && (
          <div className="learn-tools">
            {stepperShown && <LearnContents sections={sectionsOf(blocks)} rail={false} />}
            <button
              type="button"
              className="btn btn-small"
              aria-pressed={stepperShown}
              onClick={() => showStepper(!stepperShown)}
            >
              {stepperShown ? "Ẩn Sandbox" : "Mở Sandbox"}
            </button>
          </div>
        )}
        <LessonBlocks blocks={blocks} run={run} />
        <div className="step-end">
          <a
            className="btn btn-primary btn-large"
            href={onward.href}
            onClick={() => update((p) => markDone(p, key("learn")))}
          >
            {nextStep === "quiz" ? "Làm quiz" : onward.label}
          </a>
        </div>
      </div>
    );
  } else if (step === "quiz") {
    body = (
      <Quiz
        key={unit.id}
        questions={content?.quiz?.questions ?? []}
        intro={content?.quiz?.intro}
        done={progress.done.includes(key("quiz"))}
        onFinish={() => update((p) => markDone(p, key("quiz")))}
        onSkip={() => {
          update((p) => markSkipped(p, key("quiz")));
          navigate(onward.href);
        }}
        after={onward}
        complete={nextStep ? null : complete}
      />
    );
  } else {
    body = (
      <>
        <Practice
          exercises={exercises}
          intro={content?.practice?.intro}
          outro={content?.practice?.outro}
          index={exercise}
          solved={solved}
          check={check}
          onPick={setExercise}
          onCheck={() => {
            if (!current) return;
            awaiting.current = { exercise: current, index: exercise };
            setCheck({ state: "running" });
            ask(sql.current, true);
          }}
          onRead={() => markSolved(exercise)}
        />
        {/* On to the next unit from the last exercise; the others lead to the next one. */}
        {progress.done.includes(key("practice")) &&
          exercise === exercises.length - 1 &&
          (complete ?? (
            <div className="step-end">
              <a className="btn btn-primary btn-large" href={onward.href}>
                {onward.label}
              </a>
            </div>
          ))}
      </>
    );
  }

  return (
    <main
      className={`unit step-${step}${withStepper ? " with-stepper" : ""}${stepperHidden ? " stepper-hidden" : ""}${withRail ? " with-rail" : ""}`}
      style={{ "--level": `var(--level-${unit.course})` } as CSSProperties}
    >
      <header className="unit-head ui">
        <div className="unit-title">
          <nav className="crumbs" aria-label="Đường dẫn">
            <a href={courseHref(unit.course)}>{course?.title}</a>
            <span aria-hidden="true">/</span>
            <span>{section?.title}</span>
          </nav>
          <h1 id="unit-title">
            <Title text={unit.title} />
          </h1>
          <p className="meta">
            {content?.draft && <span className="draft-tag">Bản nháp</span>}
            {`${KIND_NAME[unit.kind]} ${unit.number}/${units.length}`}
            {(fileLesson?.estimated_minutes ?? content?.minutes) ? (
              <ReadingTime
                minutes={fileLesson?.estimated_minutes ?? content?.minutes ?? 0}
                label={fileLesson ? "học" : "đọc"}
              />
            ) : null}
            {unit.clause && unit.clause !== "beyond" && (
              <>
                {", về "}
                <code style={{ color: `var(${clauseOf(unit.clause).colorVar})` }}>
                  {clauseOf(unit.clause).keyword}
                </code>
              </>
            )}
          </p>
        </div>
        {counts && course && (
          <div className="unit-course-progress">
            <span className="level">{course.title}</span>
            <ProgressBar
              done={counts.done}
              total={counts.units}
              label={`Tiến độ ${course.title}`}
              tone="course"
            />
            <span className="meta">
              Xong {counts.done}/{counts.units},{" "}
              {counts.units ? Math.round((counts.done / counts.units) * 100) : 0}%
            </span>
          </div>
        )}
        <div className="unit-steps">
          <StepBar unit={unit} current={step} hasContent={hasContent} progress={progress} />
          <div className="unit-course">
            <ProgressBar
              done={steps.finished}
              total={steps.total}
              label={`Xong ${steps.finished}/${steps.total} bước`}
            />
            <span className="meta">
              Xong {steps.finished}/{steps.total} bước, {steps.percent}%
            </span>
          </div>
        </div>
      </header>

      <div className="unit-body">
        {withRail && <LearnContents sections={sections} rail />}
        <section className="unit-column ui" aria-labelledby="unit-title">
          {body}
        </section>
        {/* The Stepper sits on the right of the text (spec 042). */}
        {withStepper && (
          <div className="unit-stepper">
            <Stepper
              embedded
              stepsOpen={stepsOpen}
              showErrors={step !== "practice"}
              onOpenSteps={() => setStepsOpen(true)}
              request={request}
              onSqlChange={(value) => {
                sql.current = value;
              }}
              onRan={onRan}
            />
          </div>
        )}
      </div>
    </main>
  );
}

import { type CSSProperties, useCallback, useEffect, useRef, useState } from "react";
import "./code-surface.css";
import { Stepper, type StepperRan, type StepperRequest } from "../App";
import { checkAnswer } from "../api";
import { clauseOf } from "../clause";
import { LessonRenderer, lessonBlocksForMode, plainText } from "../content/LessonRenderer";
import { mockRunner, serverGrading } from "../content/adapters";
import type { FileLesson, Quiz as FileQuiz } from "../content/contract";
import { contentIndex, resolveContent } from "../content/index";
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
import {
  type Content,
  type Exercise,
  META,
  STEP_NAMES,
  hasContent,
  isLegacy,
  loadContent,
  stepProgress,
} from "./lesson";
import { type Progress, markDone, markSkipped, visit } from "./progress";
import { courseHref, hrefOf, navigate, previewNextHref, unitHref } from "./router";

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

/** Draft reading must never mutate the official progress record. */
export function finishReading(update: Update, unitId: string, preview: boolean): void {
  if (!preview) update((progress) => markDone(progress, stepKey(unitId, "learn")));
}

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
  previewLesson,
  previewNext,
  previewPrevious,
  previewChapterTitle,
}: {
  unitId: string;
  routeStep: StepId | null;
  progress: Progress;
  update: Update;
  previewLesson?: FileLesson;
  previewNext?: {
    id: string;
    title: string;
    status: "draft" | "published";
    replaces_legacy_id?: string | null;
  } | null;
  previewPrevious?: {
    id: string;
    title: string;
    status: "draft" | "published";
    replaces_legacy_id?: string | null;
  } | null;
  previewChapterTitle?: string;
}) {
  const baseUnit = unitById(unitId);
  const unit =
    previewLesson && baseUnit
      ? {
          ...baseUnit,
          title: previewLesson.title,
          steps: ["learn", "quiz", "practice"] as StepId[],
          runnable: false,
        }
      : baseUnit;
  // The lesson's body arrives as its own file; until then the page shows only its frame.
  const [loaded, setLoaded] = useState<{ unit: string; content: Content | undefined } | null>(null);
  const content = !previewLesson && loaded?.unit === unitId ? loaded.content : undefined;
  const loading =
    !previewLesson &&
    unit !== undefined &&
    loaded?.unit !== unitId &&
    unitId in META &&
    !META[unitId].legacy;
  useEffect(() => {
    if (previewLesson) return;
    let live = true;
    loadContent(unitId).then((c) => live && setLoaded({ unit: unitId, content: c }));
    return () => {
      live = false;
    };
  }, [unitId, previewLesson]);
  const fileLesson = previewLesson ?? resolveContent(unitId);
  const available = (candidate: Unit, candidateStep: StepId) =>
    previewLesson && candidate.id === unitId
      ? candidateStep === "learn" ||
        (candidateStep === "quiz" && previewLesson.quizzes.length > 0) ||
        (candidateStep === "practice" && previewLesson.exercises.length > 0)
      : hasContent(candidate, candidateStep);
  // Opened without a step, a unit opens at its first step not done, and stays there: when
  // progress changes (the last exercise solved) the page must not move to another step.
  const opened = useRef<{ unit: string; step: StepId } | null>(null);
  if (unit && !(routeStep && unit.steps.includes(routeStep)) && opened.current?.unit !== unit.id) {
    opened.current = { unit: unit.id, step: firstOpenStep(unit, available, progress) };
  }
  const step: StepId | null = unit
    ? routeStep && unit.steps.includes(routeStep)
      ? routeStep
      : (opened.current?.step ?? firstOpenStep(unit, available, progress))
    : null;
  // The address says the step too, so a reload or a link keeps it.
  useEffect(() => {
    if (unit && step && routeStep !== step) {
      history.replaceState(
        history.state,
        "",
        previewLesson
          ? hrefOf({ name: "draft-preview", lesson: previewLesson.id, step })
          : unitHref(unit, step),
      );
    }
  }, [unit, step, routeStep, previewLesson]);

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
    if (unit && step && !previewLesson) update((p) => visit(p, stepKey(unit.id, step)));
  }, [unit, step, update, previewLesson]);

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
  if (loading) return <main className="ui page" aria-busy="true" />;

  const course = courseById(unit.course);
  const section = sectionOf(unit);
  const chapterTitle =
    previewChapterTitle ??
    (fileLesson
      ? contentIndex.chapters.find((item) => item.id === fileLesson.chapter_id)?.title
      : undefined) ??
    section?.title;
  const counts = course ? courseCounts(course, hasContent, progress) : null;
  const units = courseUnits(unit.course);
  const at = units.findIndex((u) => u.id === unit.id);
  const nextUnit = units[at + 1] ?? null;
  // Quiz is a separate step; quizzes.json is its ordered manifest even when Markdown has no markers.
  const fileQuestions: FileQuiz[] = fileLesson?.quizzes ?? [];
  const previousUnit = units[at - 1] ?? null;
  const stepAt = unit.steps.indexOf(step);
  const nextStep = fileLesson
    ? unit.steps.slice(stepAt + 1).find((candidate) => available(unit, candidate))
    : (unit.steps[stepAt + 1] as StepId | undefined);
  const onward = nextStep
    ? {
        href: previewLesson
          ? hrefOf({ name: "draft-preview", lesson: previewLesson.id, step: nextStep })
          : unitHref(unit, nextStep),
        label: `Sang ${STEP_NAMES[nextStep].toLowerCase()}`,
      }
    : previewLesson && previewNext
      ? { href: previewNextHref(previewNext), label: `Bài tiếp theo: ${previewNext.title}` }
      : nextUnit
        ? {
            href: unitHref(nextUnit),
            label: NEXT_LABEL[nextUnit.kind],
          }
        : { href: courseHref(unit.course), label: "Về trang khóa học" };
  const previousStep = unit.steps
    .slice(0, stepAt)
    .reverse()
    .find((candidate) => available(unit, candidate));
  const backward = previousStep
    ? {
        href: previewLesson
          ? hrefOf({ name: "draft-preview", lesson: previewLesson.id, step: previousStep })
          : unitHref(unit, previousStep),
        label: `Về ${STEP_NAMES[previousStep].toLowerCase()}`,
      }
    : previewLesson && previewPrevious
      ? { href: previewNextHref(previewPrevious), label: `Bài trước: ${previewPrevious.title}` }
      : previousUnit
        ? { href: unitHref(previousUnit), label: `Bài trước: ${previousUnit.title}` }
        : null;
  const written = unit.steps.some((s) => available(unit, s));
  const steps = previewLesson
    ? { finished: 0, total: unit.steps.filter((s) => available(unit, s)).length, percent: 0 }
    : stepProgress(unit, progress);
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
  const sections =
    step !== "learn"
      ? []
      : fileLesson
        ? lessonBlocksForMode(fileLesson, "learn")
            .filter((block) => block.type === "heading")
            .map((block, index) => ({
              id: `sec-${index + 1}`,
              title: plainText(block.children ?? []),
            }))
        : sectionsOf(content?.learn?.blocks ?? []);
  const withRail = sections.length >= 2 && (!withStepper || !stepperShown);
  const key = (s: StepId) => stepKey(unit.id, s);
  const state = previewLesson ? "open" : unitState(unit, hasContent, progress);
  const finished = state === "done" || state === "skipped";
  if (!(unit.id in finishedAtOpen.current)) finishedAtOpen.current[unit.id] = finished;
  const complete = finished ? (
    <UnitComplete unit={unit} fresh={!finishedAtOpen.current[unit.id]} next={onward} />
  ) : null;

  let body: JSX.Element;
  if (step === "practice" && !unit.runnable && !available(unit, "practice")) {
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
        {previewLesson && <p className="lesson-note">Bản xem trước · Không lưu tiến độ học tập.</p>}
        <LessonRenderer lesson={fileLesson} runner={previewLesson ? mockRunner : undefined} />
        <div className="step-end">
          <a
            className="btn btn-primary btn-large"
            href={onward.href}
            onClick={() => finishReading(update, unit.id, Boolean(previewLesson))}
          >
            Đã đọc bài học, {onward.label.toLowerCase()}
          </a>
        </div>
      </>
    );
  } else if (fileLesson && step === "quiz" && fileQuestions.length) {
    body = (
      <Quiz
        key={fileLesson.id}
        questions={[]}
        fileQuestions={fileQuestions}
        grade={(question, optionIds) =>
          serverGrading.validateSubmission({
            lessonId: fileLesson.id,
            activityId: question.id,
            optionIds,
            preview: Boolean(previewLesson),
          })
        }
        done={!previewLesson && progress.done.includes(key("quiz"))}
        onFinish={() => {
          if (!previewLesson) update((p) => markDone(p, key("quiz")));
        }}
        onSkip={() => {
          if (!previewLesson) update((p) => markSkipped(p, key("quiz")));
          navigate(onward.href);
        }}
        after={onward}
      />
    );
  } else if (fileLesson && step === "practice") {
    body = (
      <>
        <LessonRenderer
          lesson={fileLesson}
          mode="practice"
          runner={previewLesson ? mockRunner : undefined}
        />
        <div className="step-end">
          <a className="btn btn-primary btn-large" href={onward.href}>
            {onward.label}
          </a>
        </div>
      </>
    );
  } else if (!available(unit, step)) {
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
      className={`unit step-${step}${fileLesson ? " file-lesson" : ""}${withStepper ? " with-stepper" : ""}${stepperHidden ? " stepper-hidden" : ""}${withRail ? " with-rail" : ""}`}
      style={{ "--level": `var(--level-${unit.course})` } as CSSProperties}
    >
      <header className="unit-head ui">
        <div className="unit-title">
          <nav className="crumbs" aria-label="Đường dẫn">
            <a href={courseHref(unit.course)}>{course?.title}</a>
            <span aria-hidden="true">/</span>
            <span>{chapterTitle}</span>
          </nav>
          <h1 id="unit-title">
            <Title text={unit.title} />
          </h1>
          <p className="meta">
            {(content?.draft || previewLesson) && <span className="draft-tag">Bản nháp</span>}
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
          <StepBar
            unit={unit}
            current={step}
            hasContent={available}
            progress={progress}
            hrefForStep={
              previewLesson
                ? (candidate) =>
                    hrefOf({ name: "draft-preview", lesson: previewLesson.id, step: candidate })
                : undefined
            }
          />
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
          {backward && (
            <nav className="quiz-actions" aria-label="Bài trước">
              <a className="btn btn-quiet" href={backward.href}>
                {backward.label}
              </a>
            </nav>
          )}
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

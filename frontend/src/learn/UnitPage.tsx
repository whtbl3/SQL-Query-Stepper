import { type CSSProperties, useCallback, useEffect, useRef, useState } from "react";
import { PageActions, PageTitleRow } from "./PageActions";
import "./code-surface.css";
import { Stepper, type StepperRan, type StepperRequest } from "../App";
import { checkAnswer } from "../api";
import { clauseOf } from "../clause";
import { LessonRenderer, lessonBlocksForMode, plainText } from "../content/LessonRenderer";
import { mockRunner, serverGrading } from "../content/adapters";
import type { FileLesson, Quiz as FileQuiz } from "../content/contract";
import {
  PremiumRequired,
  contentIndex,
  lessonLocked,
  pythonIndex,
  resolveContent,
  useLessonBody,
} from "../content/index";
import {
  chapterTitle as chapterTitleIn,
  localizeLesson,
  sectionTitleIn,
  useContentLang,
} from "../content/lang";
import { LearnContents, sectionsOf } from "./LearnContents";
import { LessonBlocks } from "./LessonBlocks";
import { type CheckState, Practice } from "./Practice";
import { PracticeTopicPicker } from "./PracticeTopicPicker";
import { Quiz } from "./Quiz";
import { StepBar } from "./StepBar";
import { UnitComplete } from "./UnitComplete";
import { ProgressBar, ReadingTime, Title } from "./bits";
import {
  type StepId,
  type Unit,
  courseById,
  courseName,
  courseUnits,
  firstOpenStep,
  levelOf,
  sectionOf,
  stepKey,
  subjectOf,
  unitById,
  unitState,
} from "./curriculum";
import { fileExerciseKey } from "./exerciseKeys";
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
import { PremiumGate } from "./premium/Premium";
import { type Progress, markDone, markSkipped, visit } from "./progress";
import { courseHref, hrefOf, navigate, previewNextHref, unitHref } from "./router";

type Update = (change: (p: Progress) => Progress) => void;

const NEXT_LABEL: Record<Unit["kind"], string> = {
  lesson: "Next lesson",
  quiz: "Next: chapter quiz",
  practice: "Next: chapter practice",
};

const KIND_NAME: Record<Unit["kind"], string> = {
  lesson: "Lesson",
  quiz: "Chapter quiz",
  practice: "Chapter practice",
};

/** The key under which one exercise of a legacy practice step is remembered as solved (a
 *  file lesson's exercise is kept by its ID: `fileExerciseKey`). */
const exerciseKey = (unit: string, i: number) => `${unit}/practice-${i + 1}`;

/** Draft reading must never mutate the official progress record. */
export function finishReading(update: Update, unitId: string, preview: boolean): void {
  if (!preview) update((progress) => markDone(progress, stepKey(unitId, "learn")));
}

function NoContent({
  unit,
  step,
  next,
}: {
  unit: Unit;
  step: StepId;
  next: { href: string; label: string } | null;
}) {
  // A unit still on the old data is being rewritten (spec 048).
  if (isLegacy(unit.id)) {
    return (
      <div className="empty-note">
        <h2>This lesson is being rewritten</h2>
        <p>The lesson is being rewritten for the course's new data. Come back later.</p>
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
      <h2>No content yet</h2>
      <p>
        {unit.kind === "lesson"
          ? `This lesson's ${STEP_NAMES[step].toLowerCase()} is not written yet.`
          : "This lesson is not written yet."}
      </p>
      <div className="quiz-actions">
        {next && (
          <a className="btn btn-primary" href={next.href}>
            {next.label}
          </a>
        )}
        {unit.runnable && (
          <a className="btn btn-quiet" href={hrefOf({ name: "sandbox" })}>
            Try the query in the Sandbox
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
  const [loaded, setLoaded] = useState<{
    unit: string;
    content: Content | undefined;
  } | null>(null);
  const content = !previewLesson && loaded?.unit === unitId ? loaded.content : undefined;
  const [lockedUnit, setLocked] = useState<string | null>(null);
  const loading =
    !previewLesson &&
    unit !== undefined &&
    loaded?.unit !== unitId &&
    unitId in META &&
    !META[unitId].legacy &&
    !resolveContent(unitId);
  useEffect(() => {
    if (previewLesson) return;
    let live = true;
    loadContent(unitId).then(
      (c) => live && setLoaded({ unit: unitId, content: c }),
      (error) => {
        if (!live) return;
        // A Premium lesson the viewer cannot open (spec 063) shows the gate, not an error.
        if (error instanceof PremiumRequired) setLocked(unitId);
        setLoaded({ unit: unitId, content: undefined });
      },
    );
    return () => {
      live = false;
    };
  }, [unitId, previewLesson]);
  const sourceLesson = previewLesson ?? resolveContent(unitId);
  // Read in Vietnamese or English (spec 060); an untranslated lesson stays as written.
  const [lang] = useContentLang();
  // The lesson's text arrives on its own when it opens (2026-11-13).
  const bodyHere = useLessonBody(previewLesson ? undefined : sourceLesson);
  const fileLesson = sourceLesson ? localizeLesson(sourceLesson, lang) : undefined;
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
    opened.current = {
      unit: unit.id,
      step: firstOpenStep(unit, available, progress),
    };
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
        setCheck({
          state: "error",
          message: ran.error?.message ?? "",
          kind: ran.error?.kind,
        });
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
          setCheck({
            state: "error",
            message: e instanceof Error ? e.message : String(e),
          }),
        );
    },
    [unit, markSolved],
  );

  if (!unit || !step) {
    return (
      <main className="ui page">
        <PageTitleRow>
          <h1>Lesson not found</h1>
        </PageTitleRow>
        <p>
          <a href={hrefOf({ name: "home" })}>All courses</a>
        </p>
      </main>
    );
  }
  if (loading) return <main className="ui page" aria-busy="true" />;

  const course = courseById(unit.course);
  const section = sectionOf(unit);
  const chapterTitle =
    previewChapterTitle ??
    (section?.titleEn ? sectionTitleIn(section, lang) : undefined) ??
    (fileLesson
      ? chapterTitleIn(
          contentIndex.chapters.find((item) => item.id === fileLesson.chapter_id) ??
            pythonIndex?.chapters.find((item) => item.id === fileLesson.chapter_id),
          lang,
        )
      : undefined) ??
    section?.title;
  const requiredUnits = courseUnits(unit.course);
  const units = requiredUnits;
  const at = units.findIndex((u) => u.id === unit.id);
  const nextUnit = units[at + 1] ?? null;
  // Quiz is a separate step; quizzes.json is its ordered manifest even when Markdown has no markers.
  const fileQuestions: FileQuiz[] = fileLesson?.quizzes ?? [];
  const previousUnit = units[at - 1] ?? null;
  const stepAt = unit.steps.indexOf(step);
  const nextStep = fileLesson
    ? unit.steps.slice(stepAt + 1).find((candidate) => available(unit, candidate))
    : (unit.steps[stepAt + 1] as StepId | undefined);
  const backToCourse = { href: courseHref(unit.course), label: "Back to the course" };
  const onward = nextStep
    ? {
        href: previewLesson
          ? hrefOf({
              name: "draft-preview",
              lesson: previewLesson.id,
              step: nextStep,
            })
          : unitHref(unit, nextStep),
        label:
          nextStep === "quiz" ? "Take the quiz" : `Go to ${STEP_NAMES[nextStep].toLowerCase()}`,
      }
    : previewLesson && previewNext
      ? {
          href: previewNextHref(previewNext),
          label: `Next lesson: ${previewNext.title}`,
        }
      : nextUnit
        ? {
            href: unitHref(nextUnit),
            label: NEXT_LABEL[nextUnit.kind],
          }
        : backToCourse;
  const previousStep = unit.steps
    .slice(0, stepAt)
    .reverse()
    .find((candidate) => available(unit, candidate));
  const backward = previousStep
    ? {
        href: previewLesson
          ? hrefOf({
              name: "draft-preview",
              lesson: previewLesson.id,
              step: previousStep,
            })
          : unitHref(unit, previousStep),
        label: `Back to the ${STEP_NAMES[previousStep].toLowerCase()}`,
      }
    : previewLesson && previewPrevious
      ? {
          href: previewNextHref(previewPrevious),
          label: `Previous lesson: ${previewPrevious.title}`,
        }
      : previousUnit
        ? {
            href: unitHref(previousUnit),
            label: `Previous lesson: ${previousUnit.title}`,
          }
        : null;
  const written = unit.steps.some((s) => available(unit, s));
  const steps = previewLesson
    ? {
        finished: 0,
        total: unit.steps.filter((s) => available(unit, s)).length,
        percent: 0,
      }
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
  const completedCourse =
    finished &&
    course &&
    requiredUnits.some((candidate) => candidate.id === unit.id) &&
    requiredUnits.every((candidate) => {
      const state = unitState(candidate, hasContent, progress);
      return state === "done" || state === "skipped";
    })
      ? courseName(course)
      : undefined;
  const advancedCompletion = unit.course === "advanced" ? completedCourse : undefined;
  if (!(unit.id in finishedAtOpen.current)) finishedAtOpen.current[unit.id] = finished;
  const complete = finished ? (
    <UnitComplete
      unit={fileLesson ? { ...unit, title: fileLesson.title } : unit}
      fresh={!finishedAtOpen.current[unit.id]}
      next={advancedCompletion ? backToCourse : onward}
      course={completedCourse}
    />
  ) : null;

  let body: JSX.Element;
  if (step === "practice" && !unit.runnable && !available(unit, "practice")) {
    body = (
      <div className="empty-note">
        <h2>No practice yet</h2>
        <p>Only SELECT queries run here, so this lesson has no practice for now.</p>
        <div className="quiz-actions">
          <a className="btn btn-primary" href={onward.href}>
            {onward.label}
          </a>
        </div>
      </div>
    );
  } else if (
    lockedUnit === unitId ||
    (!previewLesson && sourceLesson && lessonLocked(sourceLesson))
  ) {
    body = <PremiumGate />;
  } else if (fileLesson && !bodyHere && (step !== "quiz" || fileLesson.premium)) {
    body = (
      <output className="lesson-skeleton" aria-label="Loading the lesson">
        <span className="sk sk-title" />
        <span className="sk" />
        <span className="sk" />
        <span className="sk sk-short" />
        <span className="sk sk-block" />
        <span className="sk" />
        <span className="sk sk-short" />
      </output>
    );
  } else if (fileLesson && step === "learn") {
    body = (
      <>
        {previewLesson && <p className="lesson-note">Preview · Progress is not saved.</p>}
        <LessonRenderer lesson={fileLesson} runner={previewLesson ? mockRunner : undefined} />
        <div className="step-end">
          <a
            className="btn btn-primary btn-large"
            href={onward.href}
            onClick={() => finishReading(update, unit.id, Boolean(previewLesson))}
          >
            Done reading, {onward.label.toLowerCase()}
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
        grade={(question, answer) =>
          serverGrading.validateSubmission({
            lessonId: fileLesson.id,
            activityId: question.id,
            ...answer,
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
        complete={advancedCompletion ? complete : null}
      />
    );
  } else if (
    fileLesson &&
    step === "practice" &&
    unit.kind === "practice" &&
    !fileLesson.exercises.length
  ) {
    body = (
      <>
        <LessonRenderer lesson={fileLesson} />
        <div className="step-end">
          <a
            className="btn btn-primary btn-large"
            href={onward.href}
            onClick={() => {
              if (!previewLesson) update((p) => markDone(p, key("practice")));
            }}
          >
            {lang === "vi" ? "Đã làm xong phần thực hành" : "Finish this lab"}
          </a>
        </div>
      </>
    );
  } else if (fileLesson && step === "practice") {
    body = (
      <LessonRenderer
        lesson={fileLesson}
        mode="practice"
        runner={previewLesson ? mockRunner : undefined}
        grading={previewLesson ? undefined : serverGrading}
        solved={
          new Set(
            fileLesson.exercises
              .filter((e) => progress.done.includes(fileExerciseKey(unit.id, e.id)))
              .map((e) => e.id),
          )
        }
        onSolved={(exerciseId) => {
          if (previewLesson) return;
          if (!fileLesson.exercises.some((e) => e.id === exerciseId)) return;
          update((p) => {
            let next = markDone(p, fileExerciseKey(unit.id, exerciseId));
            if (
              fileLesson.exercises.every((e) => next.done.includes(fileExerciseKey(unit.id, e.id)))
            )
              next = markDone(next, stepKey(unit.id, "practice"));
            return next;
          });
        }}
        onward={advancedCompletion ? backToCourse : onward}
        completedCourse={advancedCompletion}
        revisit={
          previewLesson
            ? undefined
            : [
                { href: unitHref(unit, "learn"), label: "Review the lesson" },
                ...(fileQuestions.length
                  ? [{ href: unitHref(unit, "quiz"), label: "Retake the quiz" }]
                  : []),
              ]
        }
      />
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
              {stepperShown ? "Hide Sandbox" : "Open Sandbox"}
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
            {nextStep === "quiz" ? "Take the quiz" : onward.label}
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
      style={{ "--level": `var(--level-${levelOf(unit.course)})` } as CSSProperties}
    >
      <header className="unit-head ui">
        <div className="unit-title">
          <nav className="crumbs" aria-label="Breadcrumb">
            <a href={courseHref(unit.course)}>
              {course && subjectOf(course.id) === "python" ? courseName(course) : course?.title}
            </a>
            <span aria-hidden="true">/</span>
            <span>{chapterTitle}</span>
          </nav>
          {fileLesson && step === "practice" && !previewLesson && course ? (
            <PracticeTopicPicker unit={unit} course={course} />
          ) : (
            <h1 id="unit-title">
              <Title text={fileLesson?.title ?? unit.title} />
            </h1>
          )}
          <p className="meta">
            {(content?.draft || previewLesson) && <span className="draft-tag">Draft</span>}
            {`${KIND_NAME[unit.kind]} ${unit.number}/${units.length}`}
            {(fileLesson?.estimated_minutes ?? content?.minutes) ? (
              <ReadingTime
                minutes={fileLesson?.estimated_minutes ?? content?.minutes ?? 0}
                label={fileLesson ? "study" : "read"}
              />
            ) : null}
            {unit.clause && unit.clause !== "beyond" && (
              <>
                {", on "}
                <code style={{ color: `var(${clauseOf(unit.clause).colorVar})` }}>
                  {clauseOf(unit.clause).keyword}
                </code>
              </>
            )}
          </p>
          <div className="unit-steps">
            <StepBar
              unit={unit}
              current={step}
              hasContent={available}
              progress={progress}
              hrefForStep={
                previewLesson
                  ? (candidate) =>
                      hrefOf({
                        name: "draft-preview",
                        lesson: previewLesson.id,
                        step: candidate,
                      })
                  : undefined
              }
            />
            <div className="unit-course">
              <ProgressBar
                done={steps.finished}
                total={steps.total}
                label={`${steps.finished}/${steps.total} steps done`}
              />
              <span className="meta">
                {steps.finished}/{steps.total} steps done, {steps.percent}%
              </span>
            </div>
          </div>
        </div>
        <div className="shell-heading-end">
          {/* The head's right side: instead of the course's progress, the way back to the steps
            before this one. The lesson's language is the bar's VI | EN (2026-11-28). */}
          {fileLesson && step !== "learn" && (
            <nav className="unit-back" aria-label="Back">
              {unit.steps
                .slice(0, unit.steps.indexOf(step))
                .filter((s) => s !== "practice")
                .map((s) => (
                  <a
                    key={s}
                    className="btn btn-quiet btn-small"
                    href={
                      previewLesson
                        ? hrefOf({ name: "draft-preview", lesson: previewLesson.id, step: s })
                        : unitHref(unit, s)
                    }
                  >
                    ← {s === "learn" ? "Lesson" : "Quiz"}
                  </a>
                ))}
            </nav>
          )}
          <PageActions />
        </div>
      </header>

      <div className="unit-body">
        {withRail && <LearnContents sections={sections} rail />}
        <section className="unit-column ui" aria-labelledby="unit-title">
          {body}
          {/* A file lesson leads back from the head's own links. */}
          {backward && !fileLesson && (
            <nav className="quiz-actions" aria-label="Previous">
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

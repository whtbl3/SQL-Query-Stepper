import { type CSSProperties, useCallback, useEffect, useRef, useState } from "react";
import { Stepper, type StepperRan, type StepperRequest } from "../App";
import { checkAnswer } from "../api";
import { clauseOf } from "../clause";
import { LearnContents, sectionId, sectionsOf } from "./LearnContents";
import { LessonFigure } from "./LessonFigure";
import { type CheckState, Practice } from "./Practice";
import { Quiz } from "./Quiz";
import { sqlSpans } from "./SqlCode";
import { StepBar } from "./StepBar";
import { Inline, LessonTable, ProgressBar, TextBlock, Title } from "./bits";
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
} from "./curriculum";
import { feedbackFor } from "./feedback";
import { CONTENT, type Exercise, STEP_NAMES, hasContent, stepProgress } from "./lesson";
import { type Progress, markDone, markSkipped, visit } from "./progress";
import { courseHref, hrefOf, navigate, unitHref } from "./router";

type Update = (change: (p: Progress) => Progress) => void;

const NEXT_LABEL: Record<Unit["kind"], string> = {
  lesson: "Next lesson",
  quiz: "Next: chapter quiz",
  practice: "Next: practice",
};

const KIND_NAME: Record<Unit["kind"], string> = {
  lesson: "Lesson",
  quiz: "Chapter quiz",
  practice: "Practice",
};

/** The key under which one exercise of a practice step is remembered as solved. */
const exerciseKey = (unit: string, i: number) => `${unit}/practice-${i + 1}`;

function NoContent({
  unit,
  step,
  next,
}: { unit: Unit; step: StepId; next: { href: string; label: string } | null }) {
  return (
    <div className="empty-note">
      <h2>No content yet</h2>
      <p>
        {unit.kind === "lesson"
          ? `This lesson's ${STEP_NAMES[step].toLowerCase()} has not been written yet.`
          : "This unit has not been written yet."}
      </p>
      <div className="quiz-actions">
        {next && (
          <a className="btn btn-primary" href={next.href}>
            {next.label}
          </a>
        )}
        {unit.runnable && (
          <a className="btn btn-quiet" href={hrefOf({ name: "sandbox" })}>
            Try queries in the Sandbox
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
  const step: StepId | null = unit
    ? routeStep && unit.steps.includes(routeStep)
      ? routeStep
      : firstOpenStep(unit, hasContent, progress)
    : null;

  const [request, setRequest] = useState<StepperRequest | null>(null);
  // The Stepper beside Learn opens only when asked (spec 044, changed 2026-11-04): Show
  // Stepper, or running an example. Every lesson starts with the text alone; Practice always
  // shows it, since its editor is where you answer.
  const [stepperShown, setStepperShown] = useState(false);
  const showStepper = setStepperShown;
  const nonce = useRef(0);
  const sql = useRef("");
  const ranOnce = useRef(false);
  const [exercise, setExercise] = useState(0);
  const [check, setCheck] = useState<CheckState>({ state: "idle" });
  const awaiting = useRef<{ exercise: Exercise; index: number } | null>(null);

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
    const first = content?.learn?.blocks.find((b) => "sql" in b);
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

  const onRan = useCallback(
    (ran: StepperRan) => {
      const waiting = awaiting.current;
      if (!waiting || !unit) return;
      awaiting.current = null;
      if (!ran.ok) {
        setCheck({ state: "error", message: ran.error?.message ?? "" });
        return;
      }
      checkAnswer(ran.sql, waiting.exercise.reference, waiting.exercise.ordered ?? false)
        .then((result) => {
          setCheck({ state: "done", feedback: feedbackFor(result) });
          if (!result.correct) return;
          update((p) => {
            let next = markDone(p, exerciseKey(unit.id, waiting.index));
            if (exercises.every((_, i) => next.done.includes(exerciseKey(unit.id, i)))) {
              next = markDone(next, stepKey(unit.id, "practice"));
            }
            return next;
          });
        })
        .catch((e: unknown) =>
          setCheck({ state: "error", message: e instanceof Error ? e.message : String(e) }),
        );
    },
    [unit, exercises, update],
  );

  if (!unit || !step) {
    return (
      <main className="ui page">
        <h1>No such lesson</h1>
        <p>
          <a href={hrefOf({ name: "home" })}>All courses</a>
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
    ? { href: unitHref(unit, nextStep), label: `Go to ${STEP_NAMES[nextStep].toLowerCase()}` }
    : nextUnit
      ? {
          href: unitHref(nextUnit),
          label: NEXT_LABEL[nextUnit.kind],
        }
      : { href: courseHref(unit.course), label: "Back to the course" };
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

  let body: JSX.Element;
  if (step === "practice" && !unit.runnable) {
    body = (
      <div className="empty-note">
        <h2>Practice is not available yet</h2>
        <p>
          Only SELECT queries run here, so this {unit.kind === "lesson" ? "lesson" : "unit"} has no
          practice for now.
        </p>
        <div className="quiz-actions">
          <a className="btn btn-primary" href={onward.href}>
            {onward.label}
          </a>
        </div>
      </div>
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
              {stepperShown ? "Hide Stepper" : "Show Stepper"}
            </button>
          </div>
        )}
        {blocks.map((block) =>
          "sql" in block ? (
            <figure key={block.sql} className="sql-block">
              <pre>
                <code>{sqlSpans(block.sql)}</code>
              </pre>
              <figcaption>
                {block.caption && (
                  <span>
                    <Inline text={block.caption} />
                  </span>
                )}
                {run && (
                  <button type="button" className="btn btn-small" onClick={() => run(block.sql)}>
                    Run in Stepper
                  </button>
                )}
              </figcaption>
            </figure>
          ) : "heading" in block ? (
            <h2 key={block.heading} id={sectionId(blocks, block)} className="learn-heading">
              <Inline text={block.heading} />
            </h2>
          ) : "figure" in block ? (
            <LessonFigure key={block.figure} block={block} />
          ) : "note" in block ? (
            <aside key={block.note} className="lesson-note">
              {block.note.split("\n\n").map((part) => (
                <TextBlock key={part} text={part} />
              ))}
            </aside>
          ) : "table" in block ? (
            <LessonTable key={block.table.flat().join("|")} rows={block.table} />
          ) : "plain" in block ? (
            <pre key={block.plain} className="lesson-plain">
              {block.plain}
            </pre>
          ) : (
            <TextBlock key={block.text} text={block.text} />
          ),
        )}
        <div className="step-end">
          <a
            className="btn btn-primary btn-large"
            href={onward.href}
            onClick={() => update((p) => markDone(p, key("learn")))}
          >
            {nextStep === "quiz" ? "Start the quiz" : onward.label}
          </a>
        </div>
      </div>
    );
  } else if (step === "quiz") {
    body = (
      <Quiz
        key={unit.id}
        questions={content?.quiz?.questions ?? []}
        done={progress.done.includes(key("quiz"))}
        onFinish={() => update((p) => markDone(p, key("quiz")))}
        onSkip={() => {
          update((p) => markSkipped(p, key("quiz")));
          navigate(onward.href);
        }}
        after={onward}
      />
    );
  } else {
    body = (
      <>
        <Practice
          exercises={exercises}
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
        />
        {progress.done.includes(key("practice")) && (
          <div className="step-end">
            <a className="btn btn-primary btn-large" href={onward.href}>
              {onward.label}
            </a>
          </div>
        )}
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
          <nav className="crumbs" aria-label="Breadcrumb">
            <a href={courseHref(unit.course)}>{course?.title}</a>
            <span aria-hidden="true">/</span>
            <span>{section?.title}</span>
          </nav>
          <h1 id="unit-title">
            <Title text={unit.title} />
          </h1>
          <p className="meta">
            {content?.draft && <span className="draft-tag">Draft content</span>}
            {`${KIND_NAME[unit.kind]}, ${unit.number} of ${units.length}`}
            {unit.clause && unit.clause !== "beyond" && (
              <>
                {", on "}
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
              label={`${course.title} progress`}
              tone="course"
            />
            <span className="meta">
              {counts.done} of {counts.units} done,{" "}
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
              label={`${steps.finished} of ${steps.total} ${steps.total === 1 ? "step" : "steps"} done`}
            />
            <span className="meta">
              {steps.finished} of {steps.total} {steps.total === 1 ? "step" : "steps"} done,{" "}
              {steps.percent}%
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

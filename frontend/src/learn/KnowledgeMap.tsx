import type { CSSProperties } from "react";
import { useState } from "react";
import { clauseOf } from "../clause";
import {
  COURSES,
  type CourseId,
  STATIONS,
  TOPICS,
  type Topic,
  type TopicState,
  continueTarget,
  courseCounts,
  firstOpenPart,
  hasPractice,
  leadsTo,
  missingPrerequisites,
  topicById,
  topicState,
} from "./curriculum";
import { LESSONS, PART_NAMES } from "./lesson";
import type { Progress } from "./progress";
import { hrefOf } from "./router";

export const STATE_NAMES: Record<TopicState, string> = {
  "no-content": "No content yet",
  "not-started": "Not started",
  "in-progress": "In progress",
  learned: "Learned",
};

function stateText(topic: Topic, progress: Progress): string {
  const state = topicState(topic, LESSONS, progress);
  const lesson = LESSONS[topic.id];
  if (state === "in-progress" && lesson) {
    const done = progress.done[topic.id]?.length ?? 0;
    return `${done} of ${lesson.parts.length} parts done`;
  }
  return STATE_NAMES[state];
}

type Relation = "needed" | "next" | null;

function relationTo(selected: Topic, other: Topic): Relation {
  if (selected.prerequisites.includes(other.id)) return "needed";
  if (other.prerequisites.includes(selected.id)) return "next";
  return null;
}

const RELATION_NAMES: Record<Exclude<Relation, null>, string> = {
  needed: "Learn first",
  next: "Comes next",
};

function TopicPlate({
  topic,
  selected,
  progress,
  course,
}: { topic: Topic; selected: Topic; progress: Progress; course: CourseId | "all" }) {
  const state = topicState(topic, LESSONS, progress);
  const relation = relationTo(selected, topic);
  const outside = course !== "all" && topic.course !== course;
  return (
    <a
      className={`plate state-${state}${outside ? " outside" : ""}${relation ? ` rel-${relation}` : ""}`}
      href={hrefOf({ name: "map", topic: topic.id })}
      aria-current={topic.id === selected.id ? "true" : undefined}
    >
      {relation && <span className="plate-rel">{RELATION_NAMES[relation]}</span>}
      <span className="plate-title">{topic.title}</span>
      <span className="plate-state">{stateText(topic, progress)}</span>
    </a>
  );
}

function TopicLinks({
  label,
  topics,
  progress,
}: { label: string; topics: Topic[]; progress: Progress }) {
  if (topics.length === 0) return null;
  return (
    <div className="topic-links">
      <h3>{label}</h3>
      <ul>
        {topics.map((t) => (
          <li key={t.id}>
            <a href={hrefOf({ name: "map", topic: t.id })}>{t.title}</a>
            <span className="muted">{STATE_NAMES[topicState(t, LESSONS, progress)]}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}

function TopicPanel({ topic, progress }: { topic: Topic; progress: Progress }) {
  const state = topicState(topic, LESSONS, progress);
  const lesson = LESSONS[topic.id];
  const done = progress.done[topic.id] ?? [];
  const missing = missingPrerequisites(topic, LESSONS, progress);
  const course = COURSES.find((c) => c.id === topic.course)?.title;
  const station =
    topic.station === "beyond"
      ? "beyond SELECT"
      : `on the ${clauseOf(topic.station).keyword} clause`;
  const start = lesson
    ? state === "in-progress" && progress.last?.topic === topic.id
      ? progress.last.part
      : firstOpenPart(lesson, done)
    : 0;
  return (
    <aside className="topic-panel" aria-label={`Topic: ${topic.title}`}>
      <p className="muted">
        {course} course, {station}
      </p>
      <h2>{topic.title}</h2>
      <p className={`topic-state state-${state}`}>{stateText(topic, progress)}</p>

      {lesson ? (
        <ol className="part-list">
          {lesson.parts.map((part, i) => (
            <li key={part.title} className={done.includes(i) ? "done" : undefined}>
              <a href={hrefOf({ name: "lesson", topic: topic.id, part: i })}>
                <span className="part-kind">{PART_NAMES[part.kind]}</span>
                <span>{part.title}</span>
              </a>
              <span className="part-done">{done.includes(i) ? "Done" : ""}</span>
            </li>
          ))}
        </ol>
      ) : (
        <p>There is no lesson for this topic yet.</p>
      )}

      {!hasPractice(topic) && (
        <p className="note">
          Practice is not available yet: only SELECT queries run here, so this topic will have
          theory and quizzes.
        </p>
      )}
      {lesson && missing.length > 0 && (
        <p className="note">
          Not learned yet: {missing.map((t) => t.title).join(", ")}. You can still start.
        </p>
      )}
      {lesson && (
        <a
          className="btn btn-primary"
          href={hrefOf({ name: "lesson", topic: topic.id, part: start })}
        >
          {state === "learned" ? "Review" : state === "in-progress" ? "Continue" : "Start"}
        </a>
      )}

      <TopicLinks
        label="Learn first"
        topics={topic.prerequisites.map(topicById).filter((t): t is Topic => t !== undefined)}
        progress={progress}
      />
      <TopicLinks label="Comes next" topics={leadsTo(topic.id)} progress={progress} />
    </aside>
  );
}

/** The knowledge map (spec 040): topics on the clause they teach, in the order a SELECT
 *  runs, and the topics beyond SELECT below. */
export function KnowledgeMap({
  selected,
  progress,
}: { selected: string | null; progress: Progress }) {
  const [course, setCourse] = useState<CourseId | "all">("all");
  const target = continueTarget(LESSONS, progress);
  const topic = topicById(selected ?? target?.topic ?? "") ?? TOPICS[0];
  const beyond = TOPICS.filter((t) => t.station === "beyond");

  return (
    <main className="map wf">
      <div className="map-head">
        <div>
          <h1>Knowledge map</h1>
          <p className="lead">
            Each topic sits on the clause it teaches, in the order a SELECT runs.
          </p>
        </div>
        <fieldset className="choice" aria-label="Course">
          {[{ id: "all" as const, title: "All" }, ...COURSES].map((c) => {
            const counts = c.id === "all" ? null : courseCounts(c.id, LESSONS, progress);
            return (
              <label key={c.id} className={course === c.id ? "chosen" : undefined}>
                <input
                  type="radio"
                  name="course"
                  value={c.id}
                  checked={course === c.id}
                  onChange={() => setCourse(c.id)}
                />
                <span>{c.title}</span>
                {counts && (
                  <span
                    className="figure"
                    title={`${counts.learned} of ${counts.topics} topics learned`}
                  >
                    {counts.learned}/{counts.topics}
                  </span>
                )}
              </label>
            );
          })}
        </fieldset>
      </div>

      <section className="line" aria-label="Topics on the SELECT line">
        <ol className="stations">
          {STATIONS.map((station, i) => {
            const clause = clauseOf(station);
            const here = TOPICS.filter((t) => t.station === station);
            return (
              <li
                key={station}
                className={here.some((t) => t.id === topic.id) ? "station current" : "station"}
                style={{ "--line-color": `var(${clause.colorVar})` } as CSSProperties}
              >
                <div className="station-sign">
                  <span className="station-no">{i + 1}</span>
                  <span className="station-mark" aria-hidden="true" />
                  <span className="station-name">{clause.keyword}</span>
                </div>
                <div className="station-topics">
                  {here.map((t) => (
                    <TopicPlate
                      key={t.id}
                      topic={t}
                      selected={topic}
                      progress={progress}
                      course={course}
                    />
                  ))}
                </div>
              </li>
            );
          })}
        </ol>
      </section>

      <div className="map-lower">
        <section className="beyond" aria-labelledby="beyond-head">
          <h2 id="beyond-head">Beyond SELECT</h2>
          <p className="muted">
            Advanced topics. Theory and quizzes only: these statements do not run here.
          </p>
          <ul className="beyond-rows">
            {beyond.map((t) => {
              const relation = relationTo(topic, t);
              const outside = course !== "all" && t.course !== course;
              return (
                <li key={t.id}>
                  <a
                    className={`beyond-row state-${topicState(t, LESSONS, progress)}${outside ? " outside" : ""}`}
                    href={hrefOf({ name: "map", topic: t.id })}
                    aria-current={t.id === topic.id ? "true" : undefined}
                  >
                    <span className="beyond-title">{t.title}</span>
                    <span className="muted">{relation ? RELATION_NAMES[relation] : ""}</span>
                    <span className="beyond-state">{stateText(t, progress)}</span>
                  </a>
                </li>
              );
            })}
          </ul>
        </section>
        <TopicPanel topic={topic} progress={progress} />
      </div>
    </main>
  );
}

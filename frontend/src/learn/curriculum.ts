import type { Lesson } from "./lesson";
import type { Progress } from "./progress";

/** The ten clauses of a SELECT in logical order: the line the knowledge map is drawn on.
 *  Each id is a step kind, so it takes the Stepper's own name and colour (`clauseOf`). */
export const STATIONS = [
  "from",
  "join",
  "where",
  "group",
  "having",
  "window",
  "select",
  "distinct",
  "order",
  "limit",
] as const;

export type Station = (typeof STATIONS)[number];

export type CourseId = "basic" | "intermediate" | "advanced";

export const COURSES: { id: CourseId; title: string }[] = [
  { id: "basic", title: "Basic" },
  { id: "intermediate", title: "Intermediate" },
  { id: "advanced", title: "Advanced" },
];

export interface Topic {
  id: string;
  title: string;
  course: CourseId;
  /** The clause the topic teaches or is used in; "beyond" for topics outside SELECT. */
  station: Station | "beyond";
  prerequisites: string[];
}

const t = (
  id: string,
  title: string,
  course: CourseId,
  station: Topic["station"],
  prerequisites: string[] = [],
): Topic => ({ id, title, course, station, prerequisites });

export const TOPICS: Topic[] = [
  t("select-columns", "SELECT and columns", "basic", "select"),
  t("where-null", "WHERE and NULL", "basic", "where", ["select-columns"]),
  t("order-limit", "ORDER BY and LIMIT", "basic", "order", ["select-columns"]),
  t("functions", "Functions on data", "basic", "select", ["select-columns"]),
  t("aggregates", "Aggregate functions", "basic", "group", ["select-columns"]),
  t("group-by", "GROUP BY", "basic", "group", ["aggregates"]),
  t("having", "HAVING", "basic", "having", ["group-by", "where-null"]),

  t("joins", "JOIN", "intermediate", "join", ["where-null"]),
  t("set-operators", "UNION, INTERSECT, EXCEPT", "intermediate", "distinct", ["select-columns"]),
  t("subqueries", "Subqueries", "intermediate", "where", ["where-null", "aggregates"]),
  t("ctes", "CTEs", "intermediate", "from", ["subqueries"]),
  t("case-when", "CASE WHEN", "intermediate", "select", ["where-null"]),
  t("window-functions", "Window functions", "intermediate", "window", ["group-by", "order-limit"]),

  t("table-design", "Table design", "advanced", "beyond", ["joins"]),
  t("ddl", "DDL: CREATE, ALTER, DROP", "advanced", "beyond", ["table-design"]),
  t("constraints", "Constraints", "advanced", "beyond", ["ddl"]),
  t("dml", "DML: INSERT, UPDATE, DELETE", "advanced", "beyond", ["ddl"]),
  t("transactions", "Transactions", "advanced", "beyond", ["dml"]),
  t("indexes", "Indexes", "advanced", "beyond", ["ddl", "where-null"]),
  t("explain", "EXPLAIN", "advanced", "beyond", ["indexes", "joins"]),
  t("views", "Views", "advanced", "beyond", ["ctes", "ddl"]),
  t("metadata", "Metadata and the catalog", "advanced", "beyond", ["ddl"]),
  t("more-topics", "More topics", "advanced", "beyond", []),
];

export function topicById(id: string): Topic | undefined {
  return TOPICS.find((topic) => topic.id === id);
}

/** The topics that list `id` among their prerequisites. */
export function leadsTo(id: string): Topic[] {
  return TOPICS.filter((topic) => topic.prerequisites.includes(id));
}

/** Practice runs queries, and only SELECT runs here: topics beyond SELECT have none yet. */
export function hasPractice(topic: Topic): boolean {
  return topic.station !== "beyond";
}

export type TopicState = "no-content" | "not-started" | "in-progress" | "learned";

export function topicState(
  topic: Topic,
  lessons: Record<string, Lesson>,
  progress: Progress,
): TopicState {
  const lesson = lessons[topic.id];
  if (!lesson || lesson.parts.length === 0) return "no-content";
  const done = progress.done[topic.id] ?? [];
  if (lesson.parts.every((_, i) => done.includes(i))) return "learned";
  if (done.length > 0 || progress.last?.topic === topic.id) return "in-progress";
  return "not-started";
}

/** The prerequisites of a topic that are not learned yet (advice, never a lock). */
export function missingPrerequisites(
  topic: Topic,
  lessons: Record<string, Lesson>,
  progress: Progress,
): Topic[] {
  return topic.prerequisites
    .map(topicById)
    .filter((p): p is Topic => p !== undefined && topicState(p, lessons, progress) !== "learned");
}

/** The first part of a lesson not done yet (0 when all are done). */
export function firstOpenPart(lesson: Lesson, done: number[]): number {
  const open = lesson.parts.findIndex((_, i) => !done.includes(i));
  return open < 0 ? 0 : open;
}

/** Where "continue" goes: the part last opened, unless its topic is learned. */
export function continueTarget(
  lessons: Record<string, Lesson>,
  progress: Progress,
): { topic: string; part: number } | null {
  const last = progress.last;
  if (!last) return null;
  const topic = topicById(last.topic);
  const lesson = lessons[last.topic];
  if (!topic || !lesson) return null;
  if (topicState(topic, lessons, progress) === "learned") return null;
  const part = last.part < lesson.parts.length ? last.part : 0;
  return { topic: last.topic, part };
}

/** A course's topics, how many have content, and how many are learned. */
export function courseCounts(
  course: CourseId,
  lessons: Record<string, Lesson>,
  progress: Progress,
): { topics: number; withContent: number; learned: number } {
  const topics = TOPICS.filter((topic) => topic.course === course);
  const states = topics.map((topic) => topicState(topic, lessons, progress));
  return {
    topics: topics.length,
    withContent: states.filter((s) => s !== "no-content").length,
    learned: states.filter((s) => s === "learned").length,
  };
}

import { COURSES, type Course, type CourseId } from "./curriculum";

/** The subjects Home shows (spec 042). SQL's courses are the real ones from the outline;
 *  a planned subject has a place on the shelf and no lessons, counts or progress yet. */
export type SubjectId = "sql" | "python" | "spark";
export type Level = CourseId;

export const LEVELS: { id: Level; name: string }[] = [
  { id: "basic", name: "Basic" },
  { id: "intermediate", name: "Intermediate" },
  { id: "advanced", name: "Advanced" },
];

export interface ShelfCourse {
  key: string;
  level: Level;
  title: string;
  description: string;
  /** The course itself; absent while the subject is only planned. */
  course?: Course;
}

export interface Subject {
  id: SubjectId;
  name: string;
  planned: boolean;
  courses: ShelfCourse[];
}

const SQL_DESCRIPTIONS: Record<CourseId, string> = {
  basic: "SELECT and WHERE, sorting, functions, aggregates and GROUP BY.",
  intermediate: "JOINs, set operators, subqueries and CTEs, CASE WHEN, window functions.",
  advanced: "Table design, changing data, constraints, transactions, indexes, views.",
};

export const SUBJECTS: Subject[] = [
  {
    id: "sql",
    name: "SQL",
    planned: false,
    courses: COURSES.map((course) => ({
      key: `sql-${course.id}`,
      level: course.id,
      title: `SQL ${course.title}`,
      description: SQL_DESCRIPTIONS[course.id],
      course,
    })),
  },
  {
    id: "python",
    name: "Python",
    planned: true,
    courses: [
      {
        key: "python-basic",
        level: "basic",
        title: "Python Basic",
        description: "No Python course yet.",
      },
    ],
  },
  {
    id: "spark",
    name: "Spark",
    planned: true,
    courses: [
      {
        key: "spark-intermediate",
        level: "intermediate",
        title: "Spark Intermediate",
        description: "No Spark course yet.",
      },
    ],
  },
];

export type SubjectFilter = SubjectId | "all";
export type LevelFilter = Level | "all";

/** The shelf for a subject and a level: each subject keeps only its courses at that level,
 *  and a subject with none left is not shown. */
export function filterShelf(
  subjects: Subject[],
  subject: SubjectFilter,
  level: LevelFilter,
): Subject[] {
  return subjects
    .filter((s) => subject === "all" || s.id === subject)
    .map((s) => ({
      ...s,
      courses: s.courses.filter((c) => level === "all" || c.level === level),
    }))
    .filter((s) => s.courses.length > 0);
}

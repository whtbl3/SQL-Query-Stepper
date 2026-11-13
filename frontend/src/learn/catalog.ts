import { COURSES, type Course, PYTHON_COURSES, type SqlCourseId } from "./curriculum";

/** The subjects Home shows (spec 042). SQL's courses are the real ones from the outline;
 *  a planned subject has a place on the shelf and no lessons, counts or progress yet. */
export type SubjectId = "sql" | "python" | "spark";
export type Level = SqlCourseId;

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

const SQL_DESCRIPTIONS: Record<SqlCourseId, string> = {
  basic: "SELECT and WHERE, sorting, functions, aggregates and GROUP BY.",
  intermediate: "JOINs, set operators, subqueries and CTEs, CASE WHEN, window functions.",
  advanced: "Table design, changing data, constraints, transactions, indexes, views.",
};

const PYTHON_DESCRIPTIONS: Record<SqlCourseId, string> = {
  basic:
    "Values and types, lists and dicts, conditions, loops and functions, up to an order report.",
  intermediate: "Scope, modules, files, CSV and JSON, classes, tests and a command-line tool.",
  advanced: "The object model, iterators and generators, context managers, decorators, asyncio.",
};

export const SUBJECTS: Subject[] = [
  {
    id: "sql",
    name: "SQL",
    planned: false,
    courses: COURSES.map((course) => ({
      key: `sql-${course.id}`,
      level: course.id as SqlCourseId,
      title: `SQL ${course.title}`,
      description: SQL_DESCRIPTIONS[course.id as SqlCourseId],
      course,
    })),
  },
  {
    id: "python",
    name: "Python",
    // The Python course (spec 061): its three levels, each a course on the shelf.
    planned: PYTHON_COURSES.length === 0,
    courses: PYTHON_COURSES.length
      ? PYTHON_COURSES.map((course) => {
          const level = course.id.replace(/^python-/, "") as SqlCourseId;
          return {
            key: course.id,
            level,
            title: `Python ${course.title}`,
            description: PYTHON_DESCRIPTIONS[level],
            course,
          };
        })
      : [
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

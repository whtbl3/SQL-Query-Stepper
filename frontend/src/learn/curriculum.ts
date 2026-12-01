import { isPythonExercise, isSqlExercise } from "../content/contract";
import { contentIndex, pythonIndex, resolveContent } from "../content/index";
import type { Progress } from "./progress";
import { SQL_ADVANCED_PATH } from "./sql-advanced-path";

/** The ten clauses of a SELECT in logical order: the line a course's knowledge map is drawn
 *  on. Each id is a step kind, so it takes the Stepper's own name and colour (`clauseOf`). */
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
export type Clause = Station | "beyond";
export type SqlCourseId = "basic" | "intermediate" | "advanced";
/** The Python course's levels (spec 061), each a course of its own on the shelf. */
export type PythonCourseId = "python-basic" | "python-intermediate" | "python-advanced";
export type CourseId = SqlCourseId | PythonCourseId;
export type StepId = "learn" | "quiz" | "practice";

/** One of a course's fifty numbered units (spec 045): a teaching lesson (Learn, Quiz,
 *  Practice), a chapter quiz (Quiz only) or a chapter practice (Practice only). */
export type UnitKind = "lesson" | "quiz" | "practice";

export interface Unit {
  id: string;
  kind: UnitKind;
  course: CourseId;
  section: string;
  /** 1..50 within the course, the outline's number (B17 is basic-17). */
  number: number;
  title: string;
  /** Lessons only: the clause the lesson is about, for the knowledge map. */
  clause?: Clause;
  steps: StepId[];
  /** Only SELECT runs here: false for units beyond SELECT (no Stepper, no practice). */
  runnable: boolean;
}

export interface Section {
  id: string;
  title: string;
  titleEn?: string;
  /** The chapter's units in order: its lessons, then its quiz and practices. */
  units: Unit[];
  /** The chapter's teaching lessons, for the knowledge map. */
  lessons: Unit[];
}

export interface Course {
  id: CourseId;
  title: string;
  sections: Section[];
  supplement?: Section;
}

/** null means at least one unit has no published learning-time estimate. */
export function sectionMinutes(section: Section): number | null {
  if (!section.units.length) return null;
  let total = 0;
  for (const unit of section.units) {
    const lesson = resolveContent(unit.id);
    if (
      !lesson ||
      lesson.status !== "published" ||
      !Number.isInteger(lesson.estimated_minutes) ||
      lesson.estimated_minutes <= 0
    )
      return null;
    total += lesson.estimated_minutes;
  }
  return total;
}

export function courseMinutes(course: Course): number | null {
  if (!course.sections.length) return null;
  let total = 0;
  for (const section of course.sections) {
    const minutes = sectionMinutes(section);
    if (minutes === null) return null;
    total += minutes;
  }
  return total;
}

/** One outline row: a title, and a mark: for a lesson its clause ("theory" marks a lesson
 *  with no SQL to write, so no practice; "beyond" one beyond SELECT); "runs" marks an
 *  Advanced chapter practice whose SQL is a SELECT. A title starting with "Quiz" is a
 *  chapter quiz; "Thực hành:", "Bài tổng hợp" or "Dự án cuối" a chapter practice. */
type Row = string | [string, Clause | "theory" | "runs"];

/** The author's outline (2026-11-04, docs/syllabus.md), titles as written without the
 *  outline's marks; a test keeps the two the same. */
const OUTLINE: Record<SqlCourseId, { title: string; sections: [string, Row[]][] }> = {
  basic: {
    title: "Basic",
    sections: [
      [
        "Dữ liệu & database",
        [
          "Database là gì?",
          ["Các bảng dữ liệu trong khóa học", "from"],
          "Kiểu dữ liệu: chuỗi, số, ngày giờ",
        ],
      ],
      [
        "SELECT & WHERE",
        [
          ["SELECT lấy cột và dòng", "select"],
          ["Biểu thức và alias trong SELECT", "select"],
          ["WHERE lọc dữ liệu", "where"],
          ["AND, OR, NOT", "where"],
          ["Thứ tự ưu tiên và dấu ngoặc", "where"],
          ["IN, BETWEEN, LIKE, IS NULL", "where"],
          ["NULL và logic ba giá trị: vì sao `= NULL` không đúng", "where"],
          "Quiz: SELECT & WHERE",
          "Thực hành: Truy vấn đầu tiên",
          "Thực hành: Lọc nhân viên",
          "Thực hành: Tìm sản phẩm",
          "Thực hành: Tìm dữ liệu NULL",
        ],
      ],
      [
        "Sắp xếp & giới hạn",
        [
          ["ORDER BY", "order"],
          ["Sắp xếp nhiều cột, theo biểu thức; vị trí của NULL", "order"],
          ["LIMIT", "limit"],
          ["OFFSET và phân trang ổn định bằng ORDER BY", "limit"],
          ["DISTINCT", "distinct"],
          "Quiz: Sắp xếp & giới hạn",
          "Thực hành: Top sản phẩm đắt nhất",
          "Thực hành: Danh sách thành phố",
          "Thực hành: Tìm kiếm sản phẩm",
        ],
      ],
      [
        "Hàm xử lý dữ liệu",
        [
          ["Hàm chuỗi: CONCAT, `||`, UPPER, LOWER, SUBSTRING, TRIM, REPLACE", "select"],
          ["Hàm số: phép chia, ROUND, ABS", "select"],
          ["Hàm ngày tháng: EXTRACT, DATE_TRUNC, INTERVAL, DATE_DIFF", "select"],
          ["CAST và lỗi chuyển kiểu", "select"],
          "Quiz: Hàm xử lý dữ liệu",
          "Thực hành: Chuẩn hóa tên khách hàng",
          "Thực hành: Tính số ngày giao hàng",
        ],
      ],
      [
        "Hàm tổng hợp",
        [
          ["COUNT", "group"],
          ["COUNT(*), COUNT(cột), COUNT(DISTINCT cột)", "group"],
          ["SUM, AVG", "group"],
          ["MIN, MAX", "group"],
          ["Hàm tổng hợp và NULL", "group"],
          "Quiz: Hàm tổng hợp",
          "Thực hành: Thống kê nhân viên",
          "Thực hành: Đếm sản phẩm",
          "Thực hành: Giá trị tồn kho",
        ],
      ],
      [
        "GROUP BY & HAVING",
        [
          ["GROUP BY", "group"],
          ["Nhóm theo nhiều cột và biểu thức", "group"],
          ["HAVING", "having"],
          ["WHERE so với HAVING; thứ tự xử lý logic của SELECT", "having"],
          "Câu SELECT hoàn chỉnh",
          "Quiz: GROUP BY & HAVING",
          "Thực hành: Thống kê phòng ban",
          "Thực hành: Đơn hàng theo trạng thái",
          "Thực hành: Phòng ban lương cao",
          "Thực hành: Doanh thu theo tháng",
        ],
      ],
    ],
  },
  intermediate: {
    title: "Intermediate",
    sections: [
      [
        "JOIN",
        [
          ["Quan hệ một–nhiều, nhiều–nhiều; khóa nối", "join"],
          ["INNER JOIN", "join"],
          ["LEFT JOIN", "join"],
          ["RIGHT JOIN và khi nào đổi chiều thành LEFT JOIN", "join"],
          ["Bẫy LEFT JOIN: ON so với WHERE", "join"],
          ["JOIN nhiều bảng", "join"],
          ["SELF JOIN: nhân viên–quản lý", "join"],
          ["CROSS JOIN: tháng × sản phẩm", "join"],
          ["Bẫy nhân dòng khi JOIN một–nhiều rồi SUM", "join"],
          "Quiz: JOIN",
          "Thực hành: Đơn hàng và khách hàng",
          "Thực hành: Sản phẩm theo danh mục",
          "Thực hành: Khách hàng chưa mua",
          "Thực hành: Ai quản lý ai",
        ],
      ],
      [
        "Toán tử tập hợp",
        [
          ["UNION so với UNION ALL", "distinct"],
          ["INTERSECT và EXCEPT", "distinct"],
          ["FULL OUTER JOIN: hàng không khớp hai phía, phân biệt với UNION", "join"],
          "Quiz: Toán tử tập hợp",
          "Thực hành: Gộp danh sách khách hàng và nhà cung cấp",
        ],
      ],
      [
        "Subquery & CTE",
        [
          ["Subquery trả về một giá trị", "where"],
          ["Subquery nhiều dòng: IN, ANY, ALL; bẫy NOT IN gặp NULL", "where"],
          ["Subquery trong FROM", "from"],
          ["Correlated subquery", "where"],
          ["EXISTS và NOT EXISTS", "where"],
          ["CTE với WITH", "from"],
          ["Nhiều CTE nối tiếp", "from"],
          "Quiz: Subquery & CTE",
          "Thực hành: Lương trên trung bình",
          "Thực hành: Sản phẩm chưa có đánh giá",
          "Thực hành: Viết lại subquery bằng CTE và sửa bẫy nhân dòng",
        ],
      ],
      [
        "CASE & NULL",
        [
          ["CASE WHEN", "select"],
          ["CASE trong hàm tổng hợp: đếm có điều kiện và pivot", "group"],
          ["COALESCE, NULLIF; tránh chia cho 0", "select"],
          "Quiz: CASE & NULL",
          "Thực hành: Phân loại đơn hàng",
          "Thực hành: Phân tích theo tháng",
          "Thực hành: Pivot doanh thu theo quý",
        ],
      ],
      [
        "Window functions",
        [
          ["OVER, PARTITION BY, ORDER BY", "window"],
          ["ROW_NUMBER, RANK, DENSE_RANK", "window"],
          ["Tổng lũy kế và window frame: ROWS so với RANGE", "window"],
          ["LAG, LEAD", "window"],
          "Quiz: Window functions",
          "Thực hành: Top 3 sản phẩm mỗi danh mục",
          "Thực hành: Tăng trưởng doanh thu theo tháng",
        ],
      ],
      [
        "Ứng dụng thực tế",
        [
          "Kết hợp các kỹ năng",
          "Quiz tổng hợp",
          "Thực hành: Top sản phẩm bán chạy",
          "Thực hành: Phân loại khách hàng",
          "Thực hành: Dashboard doanh thu",
          "Bài tổng hợp cuối khóa",
        ],
      ],
    ],
  },
  advanced: {
    title: "Advanced",
    sections: [
      [
        "Thiết kế & tạo bảng",
        [
          ["Từ yêu cầu đến schema: tách bảng, tránh lặp dữ liệu", "beyond"],
          ["CREATE TABLE và kiểu dữ liệu", "beyond"],
          ["PRIMARY KEY, FOREIGN KEY và quan hệ", "beyond"],
          ["ALTER TABLE, DROP TABLE an toàn", "beyond"],
          "Quiz: Thiết kế bảng",
          "Thực hành: Thiết kế dữ liệu cửa hàng",
        ],
      ],
      [
        "Ghi và thay đổi dữ liệu",
        [
          ["INSERT một/nhiều dòng, INSERT … SELECT", "beyond"],
          ["UPDATE với WHERE", "beyond"],
          ["DELETE và TRUNCATE", "beyond"],
          ["UPDATE/DELETE dựa trên bảng khác", "beyond"],
          ["UPDATE có điều kiện với CASE", "beyond"],
          ["UPSERT: INSERT … ON CONFLICT", "beyond"],
          ["Đọc lỗi dữ liệu: trùng khóa, sai kiểu, vi phạm CHECK và khóa ngoại", "beyond"],
          "Quiz: DML",
          "Thực hành: Nhập đơn hàng",
          "Thực hành: Cập nhật giá hàng loạt",
        ],
      ],
      [
        "Chất lượng dữ liệu & ràng buộc",
        [
          ["NOT NULL, UNIQUE, DEFAULT, CHECK", "beyond"],
          ["Xóa dữ liệu liên quan: hành vi chặn mặc định, CASCADE, SET NULL", "beyond"],
          ["Tìm và khử trùng lặp bằng ROW_NUMBER", "window"],
          "Quiz: Ràng buộc & chất lượng dữ liệu",
          "Thực hành: Bảo vệ và làm sạch dữ liệu khách hàng",
        ],
      ],
      [
        "Transactions",
        [
          ["Transaction và ACID", "beyond"],
          ["BEGIN TRANSACTION, COMMIT, ROLLBACK; chuyện gì xảy ra khi một lệnh lỗi", "beyond"],
          ["SAVEPOINT, locking và giao dịch đồng thời", "beyond"],
          "Quiz: Transactions",
          "Thực hành: Chuyển tiền nguyên tử, kiểm tra cả trường hợp lỗi",
        ],
      ],
      [
        "Hiệu năng & index",
        [
          ["Index là gì; hệ cho ứng dụng và hệ cho phân tích; chi phí của index", "beyond"],
          ["Đọc EXPLAIN và EXPLAIN ANALYZE", "beyond"],
          ["Viết truy vấn hiệu quả: chỉ lấy cột cần, lọc sớm, tránh nhân dòng", "where"],
          "Quiz: Hiệu năng",
          "Thực hành: So sánh hai cách viết bằng EXPLAIN ANALYZE",
        ],
      ],
      [
        "Views",
        [
          ["CREATE VIEW", "beyond"],
          ["View để tái sử dụng truy vấn; phân quyền và updatable view", "beyond"],
          "Quiz: Views",
          "Thực hành: View báo cáo kinh doanh",
        ],
      ],
      [
        "Metadata & SQL an toàn",
        [
          ["information_schema và các bảng hệ thống", "from"],
          ["Truy vấn cấu trúc bảng/cột", "from"],
          ["Truy vấn tham số hóa và SQL injection", "beyond"],
          "Quiz: Metadata & SQL an toàn",
          "Thực hành: Kiểm kê bảng, cột và ràng buộc",
        ],
      ],
      [
        "Chuyên đề mở rộng",
        [
          ["Dòng tổng cộng với ROLLUP", "group"],
          ["GROUPING SETS, CUBE và phân biệt dòng tổng với NULL dữ liệu", "group"],
          ["CTE đệ quy và điểm dừng", "from"],
          ["Duyệt cây phân cấp", "from"],
          ["Chuỗi liên tiếp và khoảng trống (gaps & islands)", "window"],
          ["Chọn kỹ thuật cho bài toán: CTE, subquery, window, bảng tạm", "from"],
          "Quiz: Chuyên đề mở rộng",
          ["Thực hành: Sơ đồ tổ chức", "runs"],
          ["Thực hành: Báo cáo tổng nhiều cấp", "runs"],
          "Dự án cuối: phía ứng dụng và phía báo cáo",
        ],
      ],
    ],
  },
};

export function kindOf(title: string): UnitKind {
  if (title.startsWith("Quiz")) return "quiz";
  if (/^(Thực hành:|Bài tổng hợp|Dự án cuối)/.test(title)) return "practice";
  return "lesson";
}

const STEPS_OF: Record<UnitKind, StepId[]> = {
  lesson: ["learn", "quiz", "practice"],
  quiz: ["quiz"],
  practice: ["practice"],
};

function build(id: SqlCourseId): Course {
  const outline = OUTLINE[id];
  let number = 0;
  return {
    id,
    title: outline.title,
    sections: outline.sections.map(([title, rows], s) => {
      const section = `${id}-s${s + 1}`;
      const units = rows.map((row): Unit => {
        const [rowTitle, mark] = typeof row === "string" ? [row, undefined] : row;
        number += 1;
        const kind = kindOf(rowTitle);
        const clause =
          kind === "lesson" && mark && mark !== "theory" && mark !== "runs" ? mark : undefined;
        // Basic and Intermediate are SELECT throughout; in Advanced only a lesson on a
        // clause, or a practice marked "runs", is a SELECT.
        const runnable =
          id !== "advanced" ||
          (kind === "lesson" && clause !== undefined && clause !== "beyond") ||
          (kind === "practice" && mark === "runs");
        return {
          id: `${id}-${String(number).padStart(2, "0")}`,
          kind,
          course: id,
          section,
          number,
          title: rowTitle,
          ...(clause ? { clause } : {}),
          steps: mark === "theory" ? ["learn", "quiz"] : STEPS_OF[kind],
          runnable,
        };
      });
      return {
        id: section,
        title,
        units,
        lessons: units.filter((u) => u.kind === "lesson"),
      };
    }),
  };
}

/** Replacements keep their legacy ID (and progress) but follow the file chapters' order,
 *  not the legacy outline's scattered positions, so the path reads Bài 01 → 11. The legacy
 *  lessons a replacement overlaps (basic-05, 07, 08, 10, …) are written lessons with their
 *  own progress: they stay where they were, after the new path. Units are numbered by
 *  position; IDs and progress keys never change. */
/** The knowledge-map clause of file lessons that replace no legacy unit (a replacement keeps
 *  its unit's). Taken from the legacy unit on the same topic; index and plans are "beyond";
 *  a closing practice has none, as legacy practices do. */
const FILE_CLAUSE: Record<string, Clause> = {
  "sql-basic-case-when": "select",
  "sql-intermediate-inner-join": "join",
  "sql-intermediate-left-join": "join",
  "sql-intermediate-join-nhieu-bang": "join",
  "sql-intermediate-right-full-join": "join",
  "sql-intermediate-self-join": "join",
  "sql-intermediate-cross-join": "join",
  "sql-intermediate-set-operations": "distinct",
  "sql-intermediate-subquery": "where",
  "sql-intermediate-cte": "from",
  "sql-intermediate-conditional-aggregation": "group",
  "sql-intermediate-ranking-window": "window",
  "sql-intermediate-aggregate-window": "window",
  "sql-intermediate-value-offset-window": "window",
  "sql-intermediate-distribution-window": "window",
  "sql-intermediate-advanced-grouping": "group",
  "sql-intermediate-index-sargable": "beyond",
  "sql-intermediate-explain-plan": "beyond",
};

function newUnit(course: CourseId, lesson: (typeof contentIndex.lessons)[number]): Unit {
  const clause = FILE_CLAUSE[lesson.id];
  return {
    id: lesson.id,
    kind: "lesson",
    course,
    section: lesson.chapter_id,
    number: 0,
    title: lesson.title,
    ...(clause ? { clause } : {}),
    // A reading-only lesson (Python's orientation) has no quiz to finish; a practice with no
    // exercises is already left out of its progress (stepState: "unavailable").
    steps:
      course === "advanced"
        ? advancedLessonSteps(lesson)
        : lesson.quizzes.length
          ? ["learn", "quiz", "practice"]
          : ["learn", "practice"],
    runnable: false,
  };
}

function advancedLessonSteps(lesson: (typeof contentIndex.lessons)[number]): StepId[] {
  const steps: StepId[] = ["learn"];
  if (lesson.quizzes.length) steps.push("quiz");
  if (lesson.exercises.length) steps.push("practice");
  return steps;
}

function orderByChapters(
  course: Course,
  published: typeof contentIndex.lessons,
  superseded: Set<string>,
): Section[] {
  const chapterSections: Section[] = [];
  for (const chapter of contentIndex.chapters.filter((c) => c.level_id === course.id)) {
    const lessons = published
      .filter((l) => l.chapter_id === chapter.id && !superseded.has(l.id))
      .sort((a, b) => a.order - b.order);
    // A chapter joins the path when it replaces a legacy unit; its new lessons (no legacy
    // ID) then sit at their own order inside it, under their stable ID.
    if (!lessons.some((l) => l.replaces_legacy_id)) continue;
    const byId = new Map(course.sections.flatMap((s) => s.units).map((u) => [u.id, u] as const));
    const units = lessons.map((l) =>
      l.replaces_legacy_id ? (byId.get(l.replaces_legacy_id) as Unit) : newUnit(course.id, l),
    );
    const home = course.sections.find((s) => s.units.some((u) => u.id === units[0].id));
    const reuse =
      home && home.units.length === units.length && home.units.every((u, i) => u === units[i]);
    chapterSections.push(
      reuse ? home : { id: chapter.id, title: chapter.title, units, lessons: units },
    );
  }
  const taken = new Set(chapterSections.flatMap((s) => s.units.map((u) => u.id)));
  const rest = course.sections
    .filter((s) => !chapterSections.includes(s))
    .map((s) => {
      const units = s.units.filter((u) => !taken.has(u.id));
      return { ...s, units, lessons: units.filter((u) => u.kind === "lesson") };
    })
    .filter((s) => s.units.length > 0);
  let number = 0;
  return [...chapterSections, ...rest].map((s) => {
    const units = s.units.map((u) => ({
      ...u,
      section: s.id,
      number: ++number,
    }));
    return { ...s, units, lessons: units.filter((u) => u.kind === "lesson") };
  });
}

/** Courses whose path is their file lessons alone (Bài 01–18); Advanced keeps its legacy units. */
const FILE_ONLY = new Set<SqlCourseId>(["basic", "intermediate"]);

/** Legacy replacements keep the outline ID/position and thus the existing progress key.
 * Other file chapters append after the syllabus; superseded pilots leave the outline. */
const publishedSqlCourses: Course[] = (["basic", "intermediate", "advanced"] as const).map((id) => {
  const course = build(id);
  const published = contentIndex.lessons.filter((lesson) => lesson.level_id === id);
  const superseded = new Set(published.flatMap((lesson) => lesson.supersedes_pilot_ids ?? []));
  for (const lesson of published.filter((item) => item.replaces_legacy_id)) {
    const section = course.sections.find((candidate) =>
      candidate.units.some((unit) => unit.id === lesson.replaces_legacy_id),
    );
    const old = section?.units.find((unit) => unit.id === lesson.replaces_legacy_id);
    // A full lesson may also take a legacy practice's place (basic-50): the unit becomes a
    // lesson, and the practice progress saved under that ID is kept.
    if (!section || !old || (old.kind === "quiz" && lesson.level_id !== "advanced"))
      throw new Error(`Invalid legacy lesson replacement: ${lesson.replaces_legacy_id}`);
    const kind = lesson.level_id === "advanced" ? old.kind : "lesson";
    const steps: StepId[] =
      kind !== "lesson"
        ? [kind]
        : lesson.level_id === "advanced"
          ? advancedLessonSteps(lesson)
          : lesson.quizzes.length || lesson.exercises.length
            ? ["learn", "quiz", "practice"]
            : ["learn"];
    const replacement: Unit = {
      ...old,
      kind,
      title: lesson.title,
      steps,
      runnable: false,
    };
    section.units = section.units.map((unit) => (unit.id === old.id ? replacement : unit));
    section.lessons = section.lessons.map((unit) => (unit.id === old.id ? replacement : unit));
  }
  // Advanced chapters keep their original activity positions and progress IDs.
  if (id !== "advanced") course.sections = orderByChapters(course, published, superseded);
  if (FILE_ONLY.has(id)) {
    // Only the file lessons are on the path; the rest of the legacy outline is gone from it
    // (its JSON and saved progress stay). Replacements still keep their legacy ID.
    const kept = new Set(published.map((l) => l.replaces_legacy_id ?? l.id));
    course.sections = course.sections
      .map((s) => {
        const units = s.units.filter((u) => kept.has(u.id));
        return {
          ...s,
          units,
          lessons: units.filter((u) => u.kind === "lesson"),
        };
      })
      .filter((s) => s.units.length > 0);
  }
  let number = course.sections.flatMap((s) => s.units).length;
  for (const chapter of contentIndex.chapters.filter((c) => c.level_id === id)) {
    const lessons = published
      .filter((l) => l.chapter_id === chapter.id && !superseded.has(l.id))
      .sort((a, b) => a.order - b.order);
    // Chapters with a legacy replacement are already on the path (orderByChapters).
    if (!lessons.length || lessons.some((l) => l.replaces_legacy_id)) continue;
    const units: Unit[] = lessons.map((lesson) => ({
      ...newUnit(id, lesson),
      section: chapter.id,
      number: ++number,
    }));
    course.sections.push({
      id: chapter.id,
      title: chapter.title,
      units,
      lessons: units,
    });
  }
  const ids = course.sections.flatMap((s) => s.units.map((u) => u.id));
  if (new Set(ids).size !== ids.length)
    throw new Error(`File content conflicts with legacy unit ID in ${id}`);
  return course;
});

function advancedLearningPath(course: Course): Course {
  const all = course.sections.flatMap((section) => section.units);
  const byId = new Map(all.map((unit) => [unit.id, unit]));
  let number = 0;
  const sections = SQL_ADVANCED_PATH.map(({ id, title, titleEn, lessons }) => {
    const units = lessons.map((lessonId) => {
      const unit = byId.get(lessonId);
      if (unit?.kind !== "lesson") throw new Error(`Unknown SQL Advanced core lesson: ${lessonId}`);
      byId.delete(lessonId);
      return { ...unit, section: id, number: ++number };
    });
    return { id, title, titleEn, units, lessons: units };
  });
  const supplementId = "advanced-supplement";
  const supplementalUnits = [...byId.values()].map((unit, index) => ({
    ...unit,
    section: supplementId,
    number: index + 1,
  }));
  return {
    ...course,
    sections,
    supplement: {
      id: supplementId,
      title: "Bài học và hoạt động bổ sung",
      titleEn: "Supplementary Lessons and Activities",
      units: supplementalUnits,
      lessons: supplementalUnits.filter((unit) => unit.kind === "lesson"),
    },
  };
}

export const COURSES = publishedSqlCourses.map((course) =>
  course.id === "advanced" ? advancedLearningPath(course) : course,
);

/** The practice topic picker keeps the published chapters and their exercises. */
export function practiceSections(course: Course): Section[] {
  return (
    publishedSqlCourses.find((published) => published.id === course.id)?.sections ?? course.sections
  );
}

/** The Python courses (spec 061): Basic, Intermediate, Advanced, each its chapters (the
 *  course's topics) in order and their lessons in learning order. Every lesson is a unit
 *  with Learn, Quiz and Practice, under its stable ID. */
export const PYTHON_COURSES: Course[] = (pythonIndex?.levels ?? []).map((level) => {
  const id = `python-${level.id}` as PythonCourseId;
  let number = 0;
  const sections = (pythonIndex?.chapters ?? [])
    .filter((chapter) => chapter.level_id === level.id)
    .sort((a, b) => a.order - b.order)
    .map((chapter): Section => {
      const units = (pythonIndex?.lessons ?? [])
        .filter((lesson) => lesson.chapter_id === chapter.id)
        .sort((a, b) => a.order - b.order)
        .map((lesson): Unit => ({ ...newUnit(id, lesson), number: ++number }));
      return { id: chapter.id, title: chapter.title, units, lessons: units };
    })
    .filter((section) => section.units.length > 0);
  return { id, title: level.title_en, sections };
});

/** Every addressable SQL unit, including supplementary lessons and activities. */
export const UNITS: Unit[] = COURSES.flatMap((course) => [
  ...course.sections.flatMap((section) => section.units),
  ...(course.supplement?.units ?? []),
]);

export const LESSONS: Unit[] = UNITS.filter((u) => u.kind === "lesson");

/** Every course, SQL's then Python's, and every unit in them: what an address resolves. */
export const ALL_COURSES: Course[] = [...COURSES, ...PYTHON_COURSES];
const ALL_UNITS: Unit[] = [
  ...UNITS,
  ...PYTHON_COURSES.flatMap((c) => c.sections.flatMap((s) => s.units)),
];
if (new Set(ALL_UNITS.map((u) => u.id)).size !== ALL_UNITS.length)
  throw new Error("A Python unit ID collides with another unit");

/** Intermediate and Advanced open after signing in; Basic is open to everyone (spec 043,
 *  changed 2026-11-04). A learning-flow gate: the lessons ship with the page. */
/** A course's level: python-basic is Basic, as basic is. */
export const levelOf = (course: CourseId): SqlCourseId =>
  course.replace(/^python-/, "") as SqlCourseId;
/** The subject a course is in. */
export const subjectOf = (course: CourseId): "sql" | "python" =>
  course.startsWith("python-") ? "python" : "sql";
/** "SQL Basic", "Python Advanced". */
export const courseName = (course: Course): string =>
  `${subjectOf(course.id) === "python" ? "Python" : "SQL"} ${course.title}`;

export function needsSignIn(course: string): boolean {
  // Python's levels follow SQL's: Basic is open, the others open after signing in.
  return /^(?:python-)?(?:intermediate|advanced)$/.test(course);
}

export function courseById(id: string): Course | undefined {
  return ALL_COURSES.find((c) => c.id === id);
}

export function unitById(id: string): Unit | undefined {
  return ALL_UNITS.find((u) => u.id === id);
}

export function sectionOf(unit: Unit): Section | undefined {
  const course = courseById(unit.course);
  if (course?.supplement?.id === unit.section) return course.supplement;
  return course?.sections.find((s) => s.id === unit.section);
}

export function courseUnits(course: CourseId): Unit[] {
  return courseById(course)?.sections.flatMap((s) => s.units) ?? [];
}

export function courseLessons(course: CourseId): Unit[] {
  return courseUnits(course).filter((u) => u.kind === "lesson");
}

export const stepKey = (unit: string, step: StepId) => `${unit}/${step}`;

/** Whether a step has written content (a callback, so tests can choose). */
export type HasContent = (unit: Unit, step: StepId) => boolean;

export type StepState = "unavailable" | "done" | "skipped" | "no-content" | "open";

export function stepState(
  unit: Unit,
  step: StepId,
  hasContent: HasContent,
  progress: Progress,
): StepState {
  if (step === "practice" && !practiceOpen(unit, hasContent)) return "unavailable";
  const key = stepKey(unit.id, step);
  if (progress.done.includes(key)) return "done";
  if (progress.skipped.includes(key)) return "skipped";
  return hasContent(unit, step) ? "open" : "no-content";
}

export type UnitState = "no-content" | "not-started" | "in-progress" | "skipped" | "done";

export function unitState(unit: Unit, hasContent: HasContent, progress: Progress): UnitState {
  const states = unit.steps.map((s) => stepState(unit, s, hasContent, progress));
  const needed = states.filter((s) => s !== "unavailable");
  if (needed.length > 0 && needed.every((s) => s === "done" || s === "skipped")) {
    return needed.includes("skipped") ? "skipped" : "done";
  }
  if (needed.some((s) => s === "done" || s === "skipped")) return "in-progress";
  if (progress.last?.split("/")[0] === unit.id) return "in-progress";
  if (unit.steps.every((s) => !hasContent(unit, s))) return "no-content";
  return "not-started";
}

const finished = (state: UnitState) => state === "done" || state === "skipped";

/** Whether a unit's Practice can be done here: it runs, or it is written as worked
 *  examples to read (an Advanced practice beyond SELECT, spec 047). */
export function practiceOpen(unit: Unit, hasContent: HasContent): boolean {
  return hasContent(unit, "practice") || (unit.runnable && !hasContent(unit, "learn"));
}

/** Whether a unit has a step that can be done here: an Advanced practice beyond SELECT with
 *  nothing written has none, so it is passed over and left out of the counts (spec 045). */
export function canBeDone(unit: Unit, hasContent: HasContent = () => false): boolean {
  return unit.steps.some((s) => s !== "practice" || practiceOpen(unit, hasContent));
}

/** The first step not done or skipped (the first step when all are). */
export function firstOpenStep(unit: Unit, hasContent: HasContent, progress: Progress): StepId {
  return (
    unit.steps.find((s) => {
      const state = stepState(unit, s, hasContent, progress);
      return state === "open" || state === "no-content";
    }) ?? unit.steps[0]
  );
}

/** The first unit after `after` (in course order, wrapping) that is not finished; with no
 *  `after`, the course's first unit not finished. */
export function nextUnit(
  course: CourseId,
  hasContent: HasContent,
  progress: Progress,
  after?: string,
): Unit | null {
  const units = courseUnits(course);
  const from = after ? units.findIndex((u) => u.id === after) + 1 : 0;
  const ordered = [...units.slice(from), ...units.slice(0, from)];
  return (
    ordered.find(
      (u) =>
        u.id !== after && canBeDone(u, hasContent) && !finished(unitState(u, hasContent, progress)),
    ) ?? null
  );
}

export interface Target {
  unit: Unit;
  step: StepId;
}

/** Resume the last required unit, or continue at the first open step on the course path. */
export function continueTarget(
  hasContent: HasContent,
  progress: Progress,
  course?: CourseId,
): Target | null {
  const [lastId, lastStep] = progress.last?.split("/") ?? [];
  const last = lastId ? unitById(lastId) : undefined;
  if (last && (!course || last.course === course)) {
    const onPath = courseUnits(last.course).some((unit) => unit.id === last.id);
    if (onPath && !finished(unitState(last, hasContent, progress))) {
      const step = last.steps.includes(lastStep as StepId)
        ? (lastStep as StepId)
        : firstOpenStep(last, hasContent, progress);
      return { unit: last, step };
    }
    const next = nextUnit(last.course, hasContent, progress, last.id);
    return next ? { unit: next, step: firstOpenStep(next, hasContent, progress) } : null;
  }
  if (!course) return null;
  const next = nextUnit(course, hasContent, progress);
  return next ? { unit: next, step: firstOpenStep(next, hasContent, progress) } : null;
}

export interface Counts {
  /** Units that can be done here (all but Advanced practices beyond SELECT). */
  units: number;
  done: number;
  withContent: number;
  lessons: number;
  quizzes: number;
  practices: number;
}

function counts(all: Unit[], hasContent: HasContent, progress: Progress): Counts {
  const units = all.filter((u) => canBeDone(u, hasContent));
  const of = (kind: Unit["kind"]) => all.filter((u) => u.kind === kind).length;
  return {
    units: units.length,
    done: units.filter((u) => finished(unitState(u, hasContent, progress))).length,
    withContent: units.filter((u) => u.steps.some((s) => hasContent(u, s))).length,
    lessons: of("lesson"),
    quizzes: of("quiz"),
    practices: of("practice"),
  };
}

/** "29 lessons, 5 chapter quizzes and 16 practices". */
export function unitsLine(n: Counts): string {
  // A kind the course does not have is left out, never shown as "0 quizzes" (2026-11-13).
  return [
    `${n.lessons} lessons`,
    n.quizzes ? `${n.quizzes} quizzes` : "",
    n.practices ? `${n.practices} practices` : "",
  ]
    .filter(Boolean)
    .join(", ");
}

/** What a course holds beyond its units: its quiz questions and SQL exercises, counted from
 *  the published lessons (2026-11-13). */
export function courseFacts(course: Course): {
  questions: number;
  exercises: number;
} {
  let questions = 0;
  let exercises = 0;
  for (const unit of courseUnits(course.id)) {
    const lesson = resolveContent(unit.id);
    if (!lesson) continue;
    questions += lesson.quizzes.length;
    exercises += lesson.exercises.filter((e) => isSqlExercise(e) || isPythonExercise(e)).length;
  }
  return { questions, exercises };
}

/** "35 min", "1 h", "12 h 45 min"; short, for a figure in a tight row: "12h 45m". */
export function durationLabel(minutes: number, short = false): string {
  if (minutes < 60) return short ? `${minutes}m` : `${minutes} min`;
  const hours = Math.floor(minutes / 60);
  const rest = minutes % 60;
  if (short) return rest ? `${hours}h ${rest}m` : `${hours}h`;
  return rest ? `${hours} h ${rest} min` : `${hours} h`;
}

export function courseCounts(course: Course, hasContent: HasContent, progress: Progress): Counts {
  return counts(courseUnits(course.id), hasContent, progress);
}

export function sectionCounts(
  section: Section,
  hasContent: HasContent,
  progress: Progress,
): Counts {
  return counts(section.units, hasContent, progress);
}

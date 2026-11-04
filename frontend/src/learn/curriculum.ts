import type { Progress } from "./progress";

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
export type CourseId = "basic" | "intermediate" | "advanced";
export type StepId = "learn" | "quiz" | "practice";

/** A teaching lesson (Learn, Quiz, Practice) or a chapter's review (Quiz, Practice). */
export interface Unit {
  id: string;
  kind: "lesson" | "review";
  course: CourseId;
  section: string;
  /** Lessons: 1..n within the course. Reviews take no number (0). */
  number: number;
  title: string;
  /** Lessons only: the clause the lesson is about, for the knowledge map. */
  clause?: Clause;
  steps: StepId[];
  /** Only SELECT runs here: false for lessons beyond SELECT (no Stepper, no practice). */
  runnable: boolean;
  /** Reviews: the outline's chapter quiz and practice items, in order. */
  items?: { kind: "quiz" | "practice"; title: string }[];
}

export interface Section {
  id: string;
  title: string;
  lessons: Unit[];
  review: Unit | null;
}

export interface Course {
  id: CourseId;
  title: string;
  sections: Section[];
}

/** One outline row: a title, and for a teaching lesson its clause ("theory" marks a lesson
 *  with no SQL to write, so no practice). A title starting with "Quiz:" is the chapter's
 *  quiz, one starting with "Thực hành:" (or marked "practice") a chapter practice item:
 *  both belong to the chapter's review (spec 040, revision 3). */
type Row = string | [string, Clause | "theory" | "practice"];

/** The author's outline (2026-11-03), titles as written; book references and
 *  author notes are left out. */
const OUTLINE: Record<CourseId, { title: string; sections: [string, Row[]][] }> = {
  basic: {
    title: "Basic",
    sections: [
      [
        "Giới thiệu – Dữ liệu & Database",
        [
          ["Database là gì?", "theory"],
          ["Các bảng dữ liệu trong khóa học", "from"],
          "Kiểu dữ liệu: chuỗi, số, ngày giờ",
        ],
      ],
      [
        "SELECT & WHERE – Truy vấn cơ bản",
        [
          ["Lấy dữ liệu với SELECT", "select"],
          ["Lọc dữ liệu với WHERE", "where"],
          ["Kết hợp điều kiện với AND, OR, NOT", "where"],
          ["Thứ tự ưu tiên và dấu ngoặc", "where"],
          ["Toán tử nâng cao: IN, BETWEEN, LIKE, IS NULL", "where"],
          ["NULL: vì sao `= NULL` không chạy", "where"],
          ["Biểu thức và Alias trong SELECT", "select"],
          "Quiz: SELECT & WHERE",
          "Thực hành: Truy vấn đầu tiên",
          "Thực hành: Lọc nhân viên",
          "Thực hành: Tìm sản phẩm",
          "Thực hành: Tìm dữ liệu NULL",
        ],
      ],
      [
        "Sắp xếp & Tìm kiếm",
        [
          ["Sắp xếp với ORDER BY", "order"],
          ["Sắp xếp theo nhiều cột và theo biểu thức", "order"],
          ["Giới hạn số dòng với LIMIT", "limit"],
          ["Phân trang với OFFSET", "limit"],
          ["Loại bỏ trùng lặp với DISTINCT", "distinct"],
          "Quiz: Sắp xếp & Tìm kiếm",
          "Thực hành: Top sản phẩm đắt nhất",
          "Thực hành: Danh sách thành phố",
          "Thực hành: Tìm kiếm sản phẩm",
        ],
      ],
      [
        "Hàm xử lý dữ liệu",
        [
          ["Hàm chuỗi: CONCAT, UPPER, SUBSTRING, TRIM, REPLACE", "select"],
          ["Hàm số: phép chia, ROUND, ABS", "select"],
          ["Hàm ngày tháng: YEAR, MONTH, DATE_FORMAT, DATEDIFF, DATE_ADD", "select"],
          ["Chuyển kiểu với CAST", "select"],
          "Quiz: Hàm xử lý dữ liệu",
          "Thực hành: Chuẩn hóa tên khách hàng",
          "Thực hành: Tính số ngày giao hàng",
        ],
      ],
      [
        "Hàm tổng hợp (Aggregate)",
        [
          ["Đếm dữ liệu với COUNT", "group"],
          ["COUNT(*), COUNT(cột) và COUNT(DISTINCT cột)", "group"],
          ["Tính tổng và trung bình với SUM, AVG", "group"],
          ["Tìm giá trị nhỏ nhất, lớn nhất với MIN, MAX", "group"],
          ["Hàm tổng hợp xử lý NULL thế nào", "group"],
          "Quiz: Hàm tổng hợp",
          "Thực hành: Thống kê nhân viên",
          "Thực hành: Đếm sản phẩm",
          "Thực hành: Giá trị tồn kho",
        ],
      ],
      [
        "GROUP BY & HAVING – Tổng hợp dữ liệu",
        [
          ["Nhóm dữ liệu với GROUP BY", "group"],
          ["Nhóm theo nhiều cột và theo biểu thức", "group"],
          ["Lọc sau khi nhóm với HAVING", "having"],
          ["WHERE và HAVING, thứ tự thực thi của câu SELECT", "having"],
          "Câu SELECT hoàn chỉnh",
          "Quiz: GROUP BY & HAVING",
          "Thực hành: Thống kê theo phòng ban",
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
        "JOIN – Kết hợp nhiều bảng",
        [
          ["Quan hệ giữa các bảng: một-nhiều, nhiều-nhiều", "join"],
          ["Ghép các dòng khớp bằng INNER JOIN", "join"],
          ["Giữ trọn bảng trái với LEFT JOIN", "join"],
          ["RIGHT JOIN", "join"],
          ["Bẫy LEFT JOIN: điều kiện ở ON hay ở WHERE", "join"],
          ["JOIN nhiều bảng", "join"],
          ["SELF JOIN: nhân viên và quản lý", "join"],
          ["CROSS JOIN: tạo đủ tổ hợp tháng × sản phẩm", "join"],
          ["Bẫy nhân dòng: JOIN một-nhiều rồi SUM", "join"],
          "Quiz: JOIN",
          "Thực hành: Ghép đơn hàng với khách hàng",
          "Thực hành: Sản phẩm theo danh mục",
          "Thực hành: Khách hàng chưa mua hàng",
          "Thực hành: Ai quản lý ai",
        ],
      ],
      [
        "Toán tử tập hợp",
        [
          ["UNION và UNION ALL", "distinct"],
          ["INTERSECT và EXCEPT", "distinct"],
          ["Giả lập FULL OUTER JOIN bằng UNION", "distinct"],
          "Quiz: Toán tử tập hợp",
          "Thực hành: Gộp danh sách khách hàng và nhà cung cấp",
        ],
      ],
      [
        "Subquery & CTE",
        [
          ["Subquery trả về một giá trị", "where"],
          ["Subquery nhiều dòng: IN, ANY, ALL và bẫy NOT IN khi có NULL", "where"],
          ["Subquery trong FROM (bảng dẫn xuất)", "from"],
          ["Correlated subquery", "where"],
          ["Kiểm tra tồn tại với EXISTS và NOT EXISTS", "where"],
          ["CTE với WITH", "from"],
          ["Nhiều CTE nối tiếp nhau", "from"],
          "Quiz: Subquery & CTE",
          "Thực hành: Nhân viên lương trên trung bình",
          "Thực hành: Sản phẩm chưa có đánh giá",
          "Thực hành: Viết lại subquery lồng nhau bằng CTE",
        ],
      ],
      [
        "CASE WHEN & Xử lý NULL",
        [
          ["Phân nhánh điều kiện với CASE WHEN", "select"],
          ["CASE bên trong hàm tổng hợp: đếm có điều kiện, pivot", "group"],
          ["COALESCE, IFNULL và NULLIF để tránh chia cho 0", "select"],
          "Quiz: CASE WHEN",
          "Thực hành: Phân loại đơn hàng",
          "Thực hành: Phân tích theo tháng",
          "Thực hành: Bảng pivot doanh thu theo quý",
        ],
      ],
      [
        "Window Functions",
        [
          ["OVER và PARTITION BY", "window"],
          ["Xếp hạng: ROW_NUMBER, RANK, DENSE_RANK", "window"],
          ["Tổng lũy kế và window frame", "window"],
          ["So sánh với kỳ trước bằng LAG, LEAD", "window"],
          "Quiz: Window Functions",
          "Thực hành: Top 3 sản phẩm mỗi danh mục",
          "Thực hành: Tăng trưởng doanh thu theo tháng",
        ],
      ],
      [
        "Tổng hợp & Ứng dụng thực tế",
        [
          "Kết hợp tất cả kỹ năng",
          "Quiz: Tổng hợp",
          "Thực hành: Top sản phẩm bán chạy",
          "Thực hành: Phân loại khách hàng",
          "Thực hành: Dashboard doanh thu",
          "Thực hành: Bài tổng hợp cuối khóa",
        ],
      ],
    ],
  },
  advanced: {
    title: "Advanced",
    sections: [
      [
        "Thiết kế & Tạo bảng",
        [
          ["Thiết kế bảng: từ yêu cầu đến schema", "beyond"],
          ["CREATE TABLE và chọn kiểu dữ liệu", "beyond"],
          ["PRIMARY KEY và FOREIGN KEY", "beyond"],
          ["Sửa và xóa bảng: ALTER TABLE, DROP TABLE", "beyond"],
          "Quiz: Thiết kế bảng",
          "Thực hành: Thiết kế database cửa hàng",
        ],
      ],
      [
        "Thêm, sửa, xóa dữ liệu",
        [
          ["INSERT: một dòng, nhiều dòng, INSERT … SELECT", "beyond"],
          ["UPDATE", "beyond"],
          ["DELETE và TRUNCATE", "beyond"],
          ["UPDATE và DELETE dùng subquery hoặc JOIN", "beyond"],
          ["Cập nhật có điều kiện với CASE", "beyond"],
          [
            "Khi câu lệnh lỗi: trùng khóa, khóa ngoại không tồn tại, sai kiểu, sai định dạng ngày",
            "beyond",
          ],
          "Quiz: INSERT, UPDATE, DELETE",
          "Thực hành: Nhập đơn hàng mới",
          "Thực hành: Cập nhật giá hàng loạt",
        ],
      ],
      [
        "Ràng buộc dữ liệu (Constraints)",
        [
          ["NOT NULL, UNIQUE, DEFAULT, CHECK", "beyond"],
          ["Khóa ngoại với ON DELETE CASCADE và SET NULL", "beyond"],
          "Quiz: Constraints",
          "Thực hành: Bảo vệ dữ liệu bằng ràng buộc",
        ],
      ],
      [
        "Transactions",
        [
          ["Transaction là gì? Tính chất ACID", "beyond"],
          ["START TRANSACTION, COMMIT, ROLLBACK", "beyond"],
          ["Điểm lưu với SAVEPOINT", "beyond"],
          ["Khóa (locking) khi nhiều người dùng cùng lúc", "beyond"],
          "Quiz: Transactions",
          "Thực hành: Chuyển tiền giữa hai tài khoản",
        ],
      ],
      [
        "Index & Hiệu năng",
        [
          ["Index là gì? CREATE INDEX", "beyond"],
          ["Các loại index: unique, nhiều cột", "beyond"],
          ["Đọc kế hoạch truy vấn với EXPLAIN", "beyond"],
          ["Cái giá của index: khi nào không nên tạo", "beyond"],
          "Quiz: Index",
          "Thực hành: Tăng tốc một truy vấn chậm",
        ],
      ],
      [
        "Views",
        [
          ["Tạo view với CREATE VIEW", "beyond"],
          ["Dùng view để bảo mật, gom số liệu, che độ phức tạp", "beyond"],
          ["View cập nhật được (updatable views)", "beyond"],
          "Quiz: Views",
          "Thực hành: Bộ view báo cáo cho phòng kinh doanh",
        ],
      ],
      [
        "Metadata",
        [
          ["information_schema", "beyond"],
          ["Kiểm tra cấu trúc database bằng truy vấn", "beyond"],
          ["Dynamic SQL với PREPARE và EXECUTE", "beyond"],
          "Quiz: Metadata",
          "Thực hành: Kiểm kê bảng, cột và index",
        ],
      ],
      [
        "Chuyên đề mở rộng",
        [
          ["Dòng tổng cộng với ROLLUP", "group"],
          ["CUBE và GROUPING SETS", "group"],
          ["CTE đệ quy: cơ bản và cách tránh lặp vô hạn", "from"],
          ["Duyệt cây phân cấp bằng CTE đệ quy", "from"],
          ["CTE kết hợp INSERT, UPDATE, DELETE", "beyond"],
          "Quiz: Chuyên đề mở rộng",
          "Thực hành: Sơ đồ tổ chức công ty",
          "Thực hành: Báo cáo tổng nhiều cấp",
          ["Dự án cuối: Xây database từ thiết kế đến dashboard", "practice"],
        ],
      ],
    ],
  },
};

function build(id: CourseId): Course {
  const outline = OUTLINE[id];
  let number = 0;
  return {
    id,
    title: outline.title,
    sections: outline.sections.map(([title, rows], s) => {
      const section = `${id}-s${s + 1}`;
      const lessons: Unit[] = [];
      const items: NonNullable<Unit["items"]> = [];
      for (const row of rows) {
        const [rowTitle, mark] = typeof row === "string" ? [row, undefined] : row;
        if (rowTitle.startsWith("Quiz:")) {
          items.push({ kind: "quiz", title: rowTitle });
          continue;
        }
        if (mark === "practice" || rowTitle.startsWith("Thực hành:")) {
          items.push({ kind: "practice", title: rowTitle });
          continue;
        }
        number += 1;
        const clause = mark && mark !== "theory" ? (mark as Clause) : undefined;
        const runnable = id !== "advanced" || (clause !== undefined && clause !== "beyond");
        lessons.push({
          id: `${id}-${String(number).padStart(2, "0")}`,
          kind: "lesson",
          course: id,
          section,
          number,
          title: rowTitle,
          ...(clause ? { clause } : {}),
          steps: mark === "theory" ? ["learn", "quiz"] : ["learn", "quiz", "practice"],
          runnable,
        });
      }
      const steps: StepId[] = [];
      if (items.some((i) => i.kind === "quiz")) steps.push("quiz");
      if (items.some((i) => i.kind === "practice")) steps.push("practice");
      const review: Unit | null =
        items.length === 0
          ? null
          : {
              id: `${id}-r${s + 1}`,
              kind: "review",
              course: id,
              section,
              number: 0,
              title: "Chapter review",
              steps,
              runnable: id !== "advanced",
              items,
            };
      return { id: section, title, lessons, review };
    }),
  };
}

export const COURSES: Course[] = (["basic", "intermediate", "advanced"] as const).map(build);

/** Every lesson and review, in course order (a chapter's lessons, then its review). */
export const UNITS: Unit[] = COURSES.flatMap((c) =>
  c.sections.flatMap((s) => (s.review ? [...s.lessons, s.review] : s.lessons)),
);

export const LESSONS: Unit[] = UNITS.filter((u) => u.kind === "lesson");

/** Intermediate and Advanced open after signing in; Basic is open to everyone (spec 043,
 *  changed 2026-11-04). A learning-flow gate: the lessons ship with the page. */
export function needsSignIn(course: string): boolean {
  return course === "intermediate" || course === "advanced";
}

export function courseById(id: string): Course | undefined {
  return COURSES.find((c) => c.id === id);
}

export function unitById(id: string): Unit | undefined {
  return UNITS.find((u) => u.id === id);
}

export function sectionOf(unit: Unit): Section | undefined {
  return courseById(unit.course)?.sections.find((s) => s.id === unit.section);
}

export function courseUnits(course: CourseId): Unit[] {
  return UNITS.filter((u) => u.course === course);
}

export function courseLessons(course: CourseId): Unit[] {
  return LESSONS.filter((u) => u.course === course);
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
  if (step === "practice" && !unit.runnable) return "unavailable";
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
    ordered.find((u) => u.id !== after && !finished(unitState(u, hasContent, progress))) ?? null
  );
}

export interface Target {
  unit: Unit;
  step: StepId;
}

/** Where "Continue" goes: the step opened last, unless its unit is finished, then the next
 *  unit at its first open step. Inside a course, that course's own place. */
export function continueTarget(
  hasContent: HasContent,
  progress: Progress,
  course?: CourseId,
): Target | null {
  const [lastId, lastStep] = progress.last?.split("/") ?? [];
  const last = lastId ? unitById(lastId) : undefined;
  if (last && (!course || last.course === course)) {
    if (!finished(unitState(last, hasContent, progress))) {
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
  lessons: number;
  done: number;
  withContent: number;
  reviews: number;
}

function counts(units: Unit[], hasContent: HasContent, progress: Progress): Counts {
  const lessons = units.filter((u) => u.kind === "lesson");
  return {
    lessons: lessons.length,
    done: lessons.filter((u) => finished(unitState(u, hasContent, progress))).length,
    withContent: lessons.filter((u) => u.steps.some((s) => hasContent(u, s))).length,
    reviews: units.length - lessons.length,
  };
}

export function courseCounts(course: Course, hasContent: HasContent, progress: Progress): Counts {
  return counts(courseUnits(course.id), hasContent, progress);
}

export function sectionCounts(
  section: Section,
  hasContent: HasContent,
  progress: Progress,
): Counts {
  return counts(
    section.review ? [...section.lessons, section.review] : section.lessons,
    hasContent,
    progress,
  );
}

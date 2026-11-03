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
export type LessonKind = "lesson" | "quiz" | "practice";

export interface Lesson {
  id: string;
  course: CourseId;
  section: string;
  /** 1..50 within the course, as in the outline. */
  number: number;
  title: string;
  kind: LessonKind;
  /** Teaching lessons only: the clause the lesson is about, for the knowledge map. */
  clause?: Clause;
}

export interface Section {
  id: string;
  title: string;
  lessons: Lesson[];
}

export interface Course {
  id: CourseId;
  title: string;
  sections: Section[];
}

/** One outline row: the title, and for a teaching lesson its clause. A title starting with
 *  "Quiz:" is a quiz and one starting with "Thực hành:" a practice; `practice` marks the
 *  rest of the practice lessons. */
type Row = string | [string, Clause] | [string, "practice"];

/** The author's outline (revision 2, 2026-11-03), titles as written; book references and
 *  author notes are left out. */
const OUTLINE: Record<CourseId, { title: string; sections: [string, Row[]][] }> = {
  basic: {
    title: "Basic",
    sections: [
      [
        "Giới thiệu – Dữ liệu & Database",
        [
          "Database là gì?",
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

function kindOf(title: string, mark?: string): LessonKind {
  if (mark === "practice" || title.startsWith("Thực hành:")) return "practice";
  if (title.startsWith("Quiz:")) return "quiz";
  return "lesson";
}

function build(id: CourseId): Course {
  const outline = OUTLINE[id];
  let number = 0;
  return {
    id,
    title: outline.title,
    sections: outline.sections.map(([title, rows], s) => {
      const section = `${id}-s${s + 1}`;
      return {
        id: section,
        title,
        lessons: rows.map((row) => {
          number += 1;
          const [lessonTitle, mark] = typeof row === "string" ? [row, undefined] : row;
          const kind = kindOf(lessonTitle, mark);
          const clause = mark && mark !== "practice" ? (mark as Clause) : undefined;
          return {
            id: `${id}-${String(number).padStart(2, "0")}`,
            course: id,
            section,
            number,
            title: lessonTitle,
            kind,
            ...(clause ? { clause } : {}),
          };
        }),
      };
    }),
  };
}

export const COURSES: Course[] = (["basic", "intermediate", "advanced"] as const).map(build);

export const LESSONS: Lesson[] = COURSES.flatMap((c) => c.sections.flatMap((s) => s.lessons));

export function courseById(id: string): Course | undefined {
  return COURSES.find((c) => c.id === id);
}

export function lessonById(id: string): Lesson | undefined {
  return LESSONS.find((l) => l.id === id);
}

export function sectionOf(lesson: Lesson): Section | undefined {
  return courseById(lesson.course)?.sections.find((s) => s.id === lesson.section);
}

export function courseLessons(course: CourseId): Lesson[] {
  return LESSONS.filter((l) => l.course === course);
}

/** Only SELECT runs here: lessons beyond SELECT get no Stepper. */
export function isRunnable(lesson: Lesson): boolean {
  if (lesson.course !== "advanced") return true;
  return lesson.clause !== undefined && lesson.clause !== "beyond";
}

export type LessonState = "no-content" | "not-started" | "in-progress" | "done";

export function lessonState(
  lesson: Lesson,
  hasContent: (id: string) => boolean,
  progress: Progress,
): LessonState {
  if (progress.done.includes(lesson.id)) return "done";
  if (!hasContent(lesson.id)) return "no-content";
  if (progress.last === lesson.id) return "in-progress";
  return "not-started";
}

/** The first lesson after `after` (in course order, wrapping to the course start) that is
 *  not done; with no `after`, the course's first lesson not done. */
export function nextLesson(course: CourseId, progress: Progress, after?: string): Lesson | null {
  const lessons = courseLessons(course);
  const from = after ? lessons.findIndex((l) => l.id === after) + 1 : 0;
  const ordered = [...lessons.slice(from), ...lessons.slice(0, from)];
  return ordered.find((l) => l.id !== after && !progress.done.includes(l.id)) ?? null;
}

/** Where "Continue" goes: the lesson opened last unless it is done, then the next one. */
export function continueTarget(progress: Progress, course?: CourseId): Lesson | null {
  const last = progress.last ? lessonById(progress.last) : undefined;
  if (last && (!course || last.course === course)) {
    if (!progress.done.includes(last.id)) return last;
    return nextLesson(last.course, progress, last.id);
  }
  return course ? nextLesson(course, progress) : null;
}

export interface Counts {
  lessons: number;
  done: number;
  withContent: number;
}

function counts(
  lessons: Lesson[],
  hasContent: (id: string) => boolean,
  progress: Progress,
): Counts {
  return {
    lessons: lessons.length,
    done: lessons.filter((l) => progress.done.includes(l.id)).length,
    withContent: lessons.filter((l) => hasContent(l.id)).length,
  };
}

export function courseCounts(
  course: Course,
  hasContent: (id: string) => boolean,
  progress: Progress,
): Counts {
  return counts(
    course.sections.flatMap((s) => s.lessons),
    hasContent,
    progress,
  );
}

export function sectionCounts(
  section: Section,
  hasContent: (id: string) => boolean,
  progress: Progress,
): Counts {
  return counts(section.lessons, hasContent, progress);
}

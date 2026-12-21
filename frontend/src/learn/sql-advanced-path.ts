// The published files and their legacy route IDs stay in the content index.
// This outline only selects and orders the required SQL Advanced lessons.
export const SQL_ADVANCED_PATH = [
  {
    id: "advanced-data-manipulation",
    title: "Thao tác dữ liệu",
    titleEn: "Data Manipulation",
    lessons: [
      "advanced-02",
      "advanced-08",
      "advanced-10",
      "advanced-23",
      "advanced-12",
      "advanced-32",
    ],
  },
  {
    id: "advanced-query-patterns",
    title: "Mẫu truy vấn nâng cao",
    titleEn: "Advanced Query Patterns",
    lessons: ["advanced-19", "advanced-46", "advanced-29", "advanced-43", "advanced-44"],
  },
  {
    id: "advanced-time-series",
    title: "Phân tích chuỗi thời gian",
    titleEn: "Time Series Analysis",
    lessons: ["sql-advanced-calendar-metrics", "advanced-45", "sql-advanced-sessions"],
  },
  {
    id: "advanced-business-analytics",
    title: "Phân tích kinh doanh",
    titleEn: "Business Analytics",
    lessons: [
      "sql-advanced-ordered-funnel",
      "sql-advanced-cohort-retention",
      "sql-advanced-growth-value",
      "sql-advanced-rfm",
    ],
  },
] as const;

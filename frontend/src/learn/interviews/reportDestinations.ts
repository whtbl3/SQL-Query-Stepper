import { hrefOf } from "../router";

type Destination = {
  exercise?: string;
  engine?: "pyspark";
  tools?: string[];
  patterns?: string[];
};

export const destinations: Record<string, Destination> = {
  "department-salaries": { exercise: "qa-department-salaries" },
  "login-streak": { exercise: "qa-login-streak" },
  "top-selling-product": { exercise: "qa-top-selling-product" },
  "longest-trip": { exercise: "qa-longest-trip" },
  "trip-distance-change": { exercise: "qa-trip-distance-change" },
  "first-time-booker": { exercise: "qa-first-time-booker" },
  "resort-cancellations": { exercise: "qa-resort-cancellations" },
  "resort-peak-season": { exercise: "qa-resort-peak-season" },
  "rank-row-number": { exercise: "latest-order" },
  "join-fanout": { exercise: "qa-join-fanout" },
  "odd-even-measurements": { exercise: "qa-odd-even-measurements" },
  "trip-duration-udf": { tools: ["spark"], exercise: "qa-trip-duration-udf", engine: "pyspark" },
  "spark-join": { tools: ["spark"] },
  "balanced-brackets": { exercise: "pyi-valid-parentheses" },
  "graph-reachability": { exercise: "pyi-graph-reachability" },
  "wishlist-recommendations": { exercise: "pyi-wishlist-recommendations" },
  "merge-intervals": { exercise: "pyi-merge-intervals" },
  "triangle-count": { exercise: "pyi-triangle-count" },
  "longest-increasing-subsequence": { exercise: "pyi-longest-increasing-subsequence" },
  "next-greater-element": { exercise: "pyi-next-greater-element" },
  "binary-tree-path": { exercise: "pyi-binary-tree-path" },
  "warehouse-lake-lakehouse": { tools: ["lakehouse", "warehouse"] },
  "s3-oracle": { tools: ["s3", "oracle"] },
  reconciliation: { patterns: ["data-quality"] },
  "batch-event-ingestion": { tools: ["cdc"] },
  "hotel-batch-stream": { tools: ["cdc"] },
  "distributed-scheduler": { tools: ["airflow"] },
  clickstream: { tools: ["kafka", "flink"] },
};

export function exerciseLink(id: string) {
  const dest = destinations[id];
  if (!dest?.exercise) return null;
  const engine =
    dest.engine === "pyspark" ? "PySpark" : dest.exercise.startsWith("pyi-") ? "Python" : "SQL";
  return {
    label: `Làm bài ${engine}`,
    href: hrefOf({
      name: "practice",
      area: "interviews",
      item: dest.exercise,
      engine: dest.engine,
    }),
  };
}

export const toolInterviewHref = (tool: string, id?: string) =>
  hrefOf({ name: "system", section: "tool", item: tool, tab: "interview", q: id });

export const patternInterviewHref = (pattern: string, id?: string) =>
  hrefOf({ name: "system", section: "pattern", item: pattern, tab: "interview", q: id });

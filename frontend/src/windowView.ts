import type { Step } from "./api";
import { t } from "./lang";

/** Per row of a window step: the chosen row ("current"), other rows of its frame
 *  ("in-frame"), or neither. A hovered row wins over the pinned one. */
export function frameState(
  step: Step,
  pinned: number | null,
  hovered: number | null,
): ("current" | "in-frame" | "")[] {
  const chosen = hovered ?? pinned;
  const frame = chosen === null ? [] : (step.detail?.frames?.[chosen] ?? []);
  return step.rows.map((_, r) => (r === chosen ? "current" : frame.includes(r) ? "in-frame" : ""));
}

/** Per row: which of two alternating bands its partition gets, and whether it is the
 *  partition's first row (where the partition is named). */
export function partitionBands(step: Step): { band: 0 | 1; first: boolean }[] {
  const bands = step.rows.map(() => ({ band: 0 as 0 | 1, first: false }));
  (step.detail?.partitions ?? []).forEach((p, k) => {
    p.rows.forEach((r, i) => {
      bands[r] = { band: (k % 2) as 0 | 1, first: i === 0 };
    });
  });
  return bands;
}

/** The point of a window step in one sentence: every row stays, columns are added. */
export function windowSummary(step: Step): string {
  const n = step.rows.length;
  const added = step.detail?.result_columns?.length ?? 1;
  const keys = (step.detail?.partition_columns ?? []).map((i) => step.columns[i]);
  const partitions = step.detail?.partitions?.length ?? 1;
  const rows = t(`${n} dòng`, `${n} ${n === 1 ? "row" : "rows"}`);
  const columns = t(`${added} cột`, `${added} ${added === 1 ? "column" : "columns"}`);
  const split =
    keys.length > 0
      ? t(
          `${partitions} phân vùng theo ${keys.join(", ")}.`,
          `${partitions} ${partitions === 1 ? "partition" : "partitions"} by ${keys.join(", ")}.`,
        )
      : t("Mọi dòng thuộc một phân vùng.", "All rows form one partition.");
  const resultColumns = step.detail?.result_columns ?? [];
  const used = (step.detail?.uses ?? [])
    .map((uses, j) => ({ column: step.columns[resultColumns[j]], names: uses.map((u) => u.name) }))
    .filter((u) => u.column !== undefined && u.names.length > 0)
    .map((u) =>
      t(
        `${u.column} được dùng bởi ${andList(u.names)}`,
        `${u.column} is used by ${andList(u.names)}`,
      ),
    );
  const usage = used.length > 0 ? ` ${used.join("; ")}.` : "";
  return t(
    `${rows} vào, ${rows} ra: window thêm ${columns} vào mỗi dòng và không gộp dòng nào. ${split}${usage}`,
    `${rows} in, ${rows} out: the window adds ${columns} to every row and groups nothing. ${split}${usage}`,
  );
}

/** "a", "a and b", "a, b and c". */
function andList(items: string[]): string {
  return items.length < 2
    ? (items[0] ?? "")
    : t(
        `${items.slice(0, -1).join(", ")} và ${items[items.length - 1]}`,
        `${items.slice(0, -1).join(", ")} and ${items[items.length - 1]}`,
      );
}

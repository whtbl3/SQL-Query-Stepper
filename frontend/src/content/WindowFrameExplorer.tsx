import { useId, useState } from "react";
import { SqlCode } from "../learn/SqlCode";
import type { ContentLang } from "./lang";
import rows from "./window-orders.json";
import "./sql-diagram-tokens.css";
import "./sql-mental-models.css";

export const windowFrameExplorerImage = "/images/lessons/sql-window-frame-explorer.svg";

const modes = ["rows", "moving", "range", "default", "partition"] as const;
export type FrameMode = (typeof modes)[number];

type FrameRow = (typeof rows)[number];

export function windowFrame(mode: FrameMode, orderId: number) {
  const selected = rows.find((row) => row.orderId === orderId);
  if (!selected) return [];
  const partition = rows.filter((row) => row.customerId === selected.customerId);
  const index = partition.indexOf(selected);
  switch (mode) {
    case "rows":
      return partition.slice(0, index + 1);
    case "moving":
      return partition.slice(Math.max(0, index - 2), index + 1);
    case "range":
    case "default":
      return partition.filter((row) => row.day <= selected.day);
    case "partition":
      return partition;
  }
}

const rangeToCurrent = "RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW";
const specifications: Record<FrameMode, { orderBy?: string; frame?: string }> = {
  rows: {
    orderBy: "order_date, order_id",
    frame: "ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW",
  },
  moving: { orderBy: "order_date, order_id", frame: "ROWS BETWEEN 2 PRECEDING AND CURRENT ROW" },
  range: { orderBy: "order_date", frame: rangeToCurrent },
  default: { orderBy: "order_date" },
  partition: {},
};
const labels = {
  vi: {
    mode: "Chọn cách tính cửa sổ",
    order: "Thứ tự trong OVER",
    unordered: "Không có ORDER BY",
    bounds: "Window frame",
    implicit: "mặc định",
    row: "Dòng đang xét",
    frame: "Trong frame",
    amount: "Số tiền",
    result: "Tổng tại dòng đang xét",
    modes: {
      rows: "ROWS lũy kế",
      moving: "ROWS 3 dòng",
      range: "RANGE lũy kế",
      default: "Frame mặc định",
      partition: "Toàn partition",
    },
    core: "Trong ví dụ này, hai chế độ ROWS dùng thêm mã đơn để phá hòa thứ tự. RANGE và frame mặc định chỉ sắp theo ngày, nên hai đơn cùng ngày là peer.",
  },
  en: {
    mode: "Choose a window calculation",
    order: "Ordering inside OVER",
    unordered: "No ORDER BY",
    bounds: "Window frame",
    implicit: "implicit",
    row: "Current row",
    frame: "In the frame",
    amount: "Amount",
    result: "Sum for the current row",
    modes: {
      rows: "Running ROWS",
      moving: "Three ROWS",
      range: "Running RANGE",
      default: "Default frame",
      partition: "Entire partition",
    },
    core: "In this example, both ROWS modes use order ID to break date ties. RANGE and the default frame order by date alone, so same-date orders are peers.",
  },
};

export function WindowFrameExplorer({
  lang,
  description,
}: { lang: ContentLang; description: string }) {
  const [mode, setMode] = useState<FrameMode>("rows");
  const [selected, setSelected] = useState<FrameRow>(rows[1]);
  const name = useId();
  const label = labels[lang];
  const frame = windowFrame(mode, selected.orderId);
  const total = frame.reduce((sum, row) => sum + row.amount, 0);
  const { orderBy, frame: explicitFrame } = specifications[mode];
  const sql = [
    "SUM(amount) OVER (",
    "  PARTITION BY customer_id",
    orderBy && `  ORDER BY ${orderBy}`,
    explicitFrame && `  ${explicitFrame}`,
    ")",
  ]
    .filter(Boolean)
    .join("\n");
  return (
    <figure className="sql-model window-explorer" aria-label={description} lang={lang}>
      <fieldset className="sql-window-modes" aria-label={label.mode}>
        {modes.map((value) => (
          <label key={value}>
            <input
              type="radio"
              name={name}
              checked={mode === value}
              onChange={() => setMode(value)}
            />
            <span>{label.modes[value]}</span>
          </label>
        ))}
      </fieldset>
      <p className="sql-model-note">{label.core}</p>
      <dl className="sql-window-spec">
        <div>
          <dt>{label.order}</dt>
          <dd>{orderBy ? <code>{orderBy}</code> : label.unordered}</dd>
        </div>
        <div>
          <dt>{label.bounds}</dt>
          <dd>
            {mode === "partition" ? (
              label.modes.partition
            ) : (
              <code>{explicitFrame ?? rangeToCurrent}</code>
            )}
            {mode === "default" ? ` (${label.implicit})` : null}
          </dd>
        </div>
      </dl>
      <ul className="sql-model-key">
        <li className="sql-window-frame-key">{label.frame}</li>
        <li className="sql-window-current-key">{label.row}</li>
      </ul>
      <div className="sql-window-heading" aria-hidden="true">
        <span>order_date</span>
        <span>order_id</span>
        <span>{label.amount}</span>
      </div>
      {(["A", "B"] as const).map((customer) => (
        <section
          className="sql-window-partition"
          key={customer}
          aria-label={`customer_id = ${customer}`}
        >
          <span className="sql-window-partition-label">
            <code>customer_id = {customer}</code>
          </span>
          {rows
            .filter((row) => row.customerId === customer)
            .map((row) => (
              <button
                type="button"
                key={row.orderId}
                aria-pressed={row === selected}
                data-frame={frame.includes(row)}
                onClick={() => setSelected(row)}
              >
                <time dateTime={row.day}>{row.day}</time>
                <span>{row.orderId}</span>
                <span>{row.amount}</span>
                {frame.includes(row) && <span className="visually-hidden">{label.frame}</span>}
              </button>
            ))}
        </section>
      ))}
      <SqlCode code={sql} />
      <p className="sql-window-total" aria-live="polite">
        <span>
          {label.result} <code>{selected.orderId}</code>
        </span>
        <strong>{total}</strong>
        <span>{frame.map((row) => row.amount).join(" + ")}</span>
      </p>
    </figure>
  );
}

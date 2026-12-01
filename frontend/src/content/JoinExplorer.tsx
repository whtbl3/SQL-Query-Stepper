import { useId, useState } from "react";
import { SqlCode } from "../learn/SqlCode";
import type { ContentLang } from "./lang";
import "./sql-diagram-tokens.css";
import "./sql-mental-models.css";

export const joinExplorerImage = "/images/lessons/sql-join-explorer.svg";
const joins = ["INNER", "LEFT", "RIGHT", "FULL"] as const;
export type JoinKind = (typeof joins)[number];

const customers = [
  { customerId: 1, name: "Alex" },
  { customerId: 2, name: "Maya" },
  { customerId: 3, name: "John" },
];
const orders = [
  { orderId: 101, customerId: 1 },
  { orderId: 102, customerId: 1 },
  { orderId: 103, customerId: null },
  { orderId: 104, customerId: 3 },
];
const pairs = customers.flatMap((customer, left) =>
  orders.flatMap((order, right) =>
    customer.customerId === order.customerId ? [{ left, right }] : [],
  ),
);
const keepLeft = (kind: JoinKind) => kind === "LEFT" || kind === "FULL";
const keepRight = (kind: JoinKind) => kind === "RIGHT" || kind === "FULL";
const sqlJoin = (kind: JoinKind) => (kind === "FULL" ? "FULL OUTER JOIN" : `${kind} JOIN`);

export function joinExampleSql(kind: JoinKind): string {
  const customerValues = customers
    .map(({ customerId, name }) => `(${customerId}, '${name.replaceAll("'", "''")}')`)
    .join(", ");
  const orderValues = orders
    .map(({ orderId, customerId }) => `(${orderId}, ${customerId ?? "NULL"})`)
    .join(", ");
  return `WITH customers(customer_id, name) AS (
  VALUES ${customerValues}
), orders(order_id, customer_id) AS (
  VALUES ${orderValues}
)
SELECT c.customer_id, c.name, o.order_id
FROM customers AS c
${sqlJoin(kind)} orders AS o
  ON c.customer_id = o.customer_id
ORDER BY c.customer_id NULLS LAST, o.order_id;`;
}

type JoinedRow = { customerId: number | null; name: string | null; orderId: number | null };

export function joinRows(kind: JoinKind) {
  const rows = customers.flatMap<JoinedRow>(({ customerId, name }, left) => {
    const matches = pairs.filter((pair) => pair.left === left);
    return matches.length
      ? matches.map(({ right }) => ({ customerId, name, orderId: orders[right].orderId }))
      : keepLeft(kind)
        ? [{ customerId, name, orderId: null }]
        : [];
  });
  const rightOnly = keepRight(kind)
    ? orders.flatMap(({ orderId }, right) =>
        pairs.some((pair) => pair.right === right)
          ? []
          : [{ customerId: null, name: null, orderId }],
      )
    : [];
  return [...rows, ...rightOnly];
}

const labels = {
  vi: {
    region: "Các vùng được giữ",
    left: "Chỉ A",
    matched: "Khớp",
    right: "Chỉ B",
    choose: "Chọn loại JOIN",
    match: "Ghép dòng theo customer_id",
    sql: "SQL với dữ liệu mẫu đang hiển thị",
    copy: "Sao chép SQL",
    copied: "Đã sao chép SQL.",
    copyFailed: "Hãy chọn và sao chép trực tiếp đoạn SQL bên dưới.",
    outcome: {
      matched: "Có cặp khớp",
      padded: "Được giữ, phía đối diện là NULL",
      dropped: "Bị loại",
    },
    rows: "dòng",
    cases: {
      INNER: "Chỉ giữ các cặp khớp.",
      LEFT: "Giữ các cặp khớp và những dòng chỉ có ở A.",
      RIGHT: "Giữ các cặp khớp và những dòng chỉ có ở B.",
      FULL: "Giữ các cặp khớp và các dòng còn lại ở cả hai phía.",
    },
  },
  en: {
    region: "Regions kept",
    left: "A only",
    matched: "Match",
    right: "B only",
    choose: "Choose a JOIN type",
    match: "Match rows by customer_id",
    sql: "SQL using the displayed sample rows",
    copy: "Copy SQL",
    copied: "SQL copied.",
    copyFailed: "Select and copy the SQL below.",
    outcome: {
      matched: "Matched",
      padded: "Kept with NULLs on the other side",
      dropped: "Dropped",
    },
    rows: "rows",
    cases: {
      INNER: "Keep matching pairs.",
      LEFT: "Keep matching pairs and rows found only in A.",
      RIGHT: "Keep matching pairs and rows found only in B.",
      FULL: "Keep matching pairs and the remaining rows on both sides.",
    },
  },
};

function Venn({ kind }: { kind: JoinKind }) {
  const clipId = useId();
  return (
    <svg className="sql-venn" viewBox="0 0 176 93" aria-hidden="true">
      <defs>
        <clipPath id={clipId}>
          <circle cx="66" cy="46" r="37" />
        </clipPath>
      </defs>
      {keepLeft(kind) && <circle cx="66" cy="46" r="37" className="kept" />}
      {keepRight(kind) && <circle cx="110" cy="46" r="37" className="kept" />}
      <circle cx="110" cy="46" r="37" className="overlap" clipPath={`url(#${clipId})`} />
      <circle cx="66" cy="46" r="37" className="outline" />
      <circle cx="110" cy="46" r="37" className="outline" />
      <text x="54" y="51">
        A
      </text>
      <text x="122" y="51">
        B
      </text>
    </svg>
  );
}

function JoinMatching({ kind, lang }: { kind: JoinKind; lang: ContentLang }) {
  const label = labels[lang];
  const rowState = (side: "left" | "right", index: number) =>
    pairs.some((pair) => pair[side] === index)
      ? "matched"
      : (side === "left" ? keepLeft(kind) : keepRight(kind))
        ? "padded"
        : "dropped";

  return (
    <div className="sql-match" aria-label={label.match}>
      <div className="sql-match-name">
        <span>A</span> <code>customers</code>
      </div>
      <div className="sql-match-name">
        <span>B</span> <code>orders</code>
      </div>
      <ul aria-label="customers">
        {customers.map(({ customerId, name }, index) => {
          const state = rowState("left", index);
          return (
            <li key={customerId} data-state={state}>
              <span>{name}</span>
              <code>{customerId}</code>
              <span className="visually-hidden">{label.outcome[state]}</span>
            </li>
          );
        })}
      </ul>
      <svg viewBox="0 0 100 144" preserveAspectRatio="none" aria-hidden="true">
        {pairs.map(({ left, right }) => {
          const y1 = 18 + 36 * left;
          const y2 = 18 + 36 * right;
          return <path key={`${left}-${right}`} d={`M0 ${y1} C48 ${y1} 52 ${y2} 100 ${y2}`} />;
        })}
      </svg>
      <ul aria-label="orders">
        {orders.map(({ orderId, customerId }, index) => {
          const state = rowState("right", index);
          return (
            <li key={orderId} data-state={state}>
              <code>{customerId ?? "NULL"}</code>
              <span>{orderId}</span>
              <span className="visually-hidden">{label.outcome[state]}</span>
            </li>
          );
        })}
      </ul>
    </div>
  );
}

export function JoinExplorer({
  lang,
  description,
  initial,
}: {
  lang: ContentLang;
  description: string;
  initial: JoinKind;
}) {
  const [kind, setKind] = useState(initial);
  const [copy, setCopy] = useState<{ kind: JoinKind; ok: boolean } | null>(null);
  const group = useId();
  const label = labels[lang];
  const rows = joinRows(kind);
  const sql = joinExampleSql(kind);
  async function copySql() {
    try {
      await navigator.clipboard.writeText(sql);
      setCopy({ kind, ok: true });
    } catch {
      setCopy({ kind, ok: false });
    }
  }
  const regions = [
    { key: "left", kept: keepLeft(kind), label: label.left },
    { key: "matched", kept: true, label: label.matched },
    { key: "right", kept: keepRight(kind), label: label.right },
  ];
  return (
    <figure className="sql-model join-explorer" aria-label={description} lang={lang}>
      <fieldset className="sql-join-modes" aria-label={label.choose}>
        {joins.map((value) => (
          <label key={value}>
            <input
              type="radio"
              name={group}
              checked={value === kind}
              onChange={() => {
                setKind(value);
                setCopy(null);
              }}
            />
            <span>{sqlJoin(value)}</span>
            <Venn kind={value} />
          </label>
        ))}
      </fieldset>
      <p className="sql-model-note" aria-live="polite">
        {label.cases[kind]}
      </p>
      <ul className="sql-model-key" aria-label={label.region}>
        {regions
          .filter(({ kept }) => kept)
          .map((region) => (
            <li key={region.key}>{region.label}</li>
          ))}
      </ul>
      <JoinMatching kind={kind} lang={lang} />
      <ul className="sql-model-key sql-match-key">
        {(["matched", "padded", "dropped"] as const).map((state) => (
          <li key={state} data-state={state}>
            {label.outcome[state]}
          </li>
        ))}
      </ul>
      <div className="sql-model-toolbar">
        <span>{label.sql}</span>
        <button type="button" className="btn btn-quiet btn-small" onClick={copySql}>
          {label.copy}
        </button>
        <output>{copy?.kind === kind ? (copy.ok ? label.copied : label.copyFailed) : ""}</output>
      </div>
      <SqlCode code={sql} />
      <div className="sql-model-result">
        <p aria-live="polite">
          <strong>{rows.length}</strong> {label.rows}
        </p>
        <div className="sql-model-table">
          <table>
            <thead>
              <tr>
                <th scope="col">customer_id</th>
                <th scope="col">name</th>
                <th scope="col">order_id</th>
              </tr>
            </thead>
            <tbody>
              {rows.map(({ customerId, name, orderId }) => (
                <tr key={orderId ?? `customer-${customerId}`}>
                  <td data-null={customerId === null || undefined}>{customerId ?? "NULL"}</td>
                  <td data-null={name === null || undefined}>{name ?? "NULL"}</td>
                  <td data-null={orderId === null || undefined}>{orderId ?? "NULL"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </figure>
  );
}

import type { ReactNode } from "react";
import { useContentLang } from "../../content/lang";
import { Figure } from "./figures";
import "./overview.css";

/** Figures a pattern reading places with a "::fig <name>" line (2026-12-03). Labels are
 *  English in both languages and kept short; the reading carries the detail. */

type Caption = { vi: string; en: string };

function Fig({ n, caption, children }: { n: number; caption: Caption; children: ReactNode }) {
  const [lang] = useContentLang();
  return (
    <Figure n={n} lang={lang} caption={lang === "vi" ? caption.vi : caption.en}>
      {children}
    </Figure>
  );
}

const Files = ({ n = 3 }: { n?: number }) => (
  <span className="rf-files" aria-hidden="true">
    {Array.from({ length: n }, (_, i) => (
      // biome-ignore lint/suspicious/noArrayIndexKey: identical glyphs
      <i key={i} />
    ))}
  </span>
);

/** Steps left to right, each with a label above its box. */
function Stages({ items }: { items: { label: string; box: ReactNode; tone?: string }[] }) {
  return (
    <div className="rf-stages" style={{ gridTemplateColumns: `repeat(${items.length}, 1fr)` }}>
      {items.map((s) => (
        <div key={s.label} className="rf-stage">
          <span className="rf-stage-label">{s.label}</span>
          <div className={`px-box rf-stage-box${s.tone ? ` ${s.tone}` : ""}`}>{s.box}</div>
        </div>
      ))}
    </div>
  );
}

/** Small tables side by side with arrows between them. */
function Tables({
  panels,
}: {
  panels: { label: string; head: string[]; rows: { cells: string[]; mark?: string }[] }[];
}) {
  return (
    <div className="rf-tables">
      {panels.map((p, i) => (
        <div key={p.label} className="rf-table">
          {i > 0 && (
            <span className="rf-table-arrow" aria-hidden="true">
              →
            </span>
          )}
          <span className="rf-stage-label">{p.label}</span>
          <table>
            <thead>
              <tr>
                {p.head.map((h) => (
                  <th key={h}>{h}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {p.rows.map((r) => (
                <tr key={r.cells.join("|")} className={r.mark ? `is-${r.mark}` : undefined}>
                  {r.cells.map((c, j) => (
                    // biome-ignore lint/suspicious/noArrayIndexKey: fixed cells
                    <td key={j}>{c}</td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ))}
    </div>
  );
}

const FIGURES: Record<string, (props: { n: number }) => ReactNode> = {
  "fmc-mechanism": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Bỏ cả phạm vi bằng một thao tác metadata, rồi dựng lại nó.",
        en: "Drop the whole scope with a metadata operation, then rebuild it.",
      }}
    >
      <Stages
        items={[
          {
            label: "Before",
            box: (
              <>
                <Files />
                <small>Existing partition</small>
              </>
            ),
          },
          {
            label: "Remove",
            box: (
              <>
                <span className="rf-empty">∅</span>
                <small>Metadata operation</small>
              </>
            ),
            tone: "is-side",
          },
          {
            label: "Rebuild",
            box: (
              <>
                <Files />
                <small>Reprocessed data</small>
              </>
            ),
            tone: "is-ok",
          },
        ]}
      />
    </Fig>
  ),
  "do-scope": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Job ghi dữ liệu của ngày 15/11. Cùng một DataFrame, hai cách ghi thay hai phạm vi khác nhau.",
        en: "The job writes data for 15 November. Same DataFrame, two write modes, two different scopes replaced.",
      }}
    >
      <div className="rf-scope">
        <span />
        {["11-13", "11-14", "11-15", "11-16"].map((d) => (
          <span key={d} className="rf-scope-head">
            {d}
          </span>
        ))}
        <code>overwritePartitions()</code>
        {["keep", "keep", "replace", "keep"].map((s, i) => (
          // biome-ignore lint/suspicious/noArrayIndexKey: fixed cells
          <span key={i} className={`rf-cell is-${s}`}>
            {s}
          </span>
        ))}
        <code>INSERT OVERWRITE (static)</code>
        {["drop", "drop", "replace", "drop"].map((s, i) => (
          // biome-ignore lint/suspicious/noArrayIndexKey: fixed cells
          <span key={i} className={`rf-cell is-${s}`}>
            {s}
          </span>
        ))}
      </div>
    </Fig>
  ),
  "merger-merge": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "MERGE theo customer_id: khóa khớp thì cập nhật, khóa mới thì chèn, phần còn lại giữ nguyên.",
        en: "MERGE on customer_id: matching keys are updated, new keys inserted, everything else kept.",
      }}
    >
      <Tables
        panels={[
          {
            label: "customers",
            head: ["customer_id", "email"],
            rows: [{ cells: ["87", "a@ex.com"] }, { cells: ["88", "b@ex.com"] }],
          },
          {
            label: "changes",
            head: ["customer_id", "email"],
            rows: [{ cells: ["88", "b2@ex.com"] }, { cells: ["91", "c@ex.com"] }],
          },
          {
            label: "customers (after)",
            head: ["customer_id", "email"],
            rows: [
              { cells: ["87", "a@ex.com"] },
              { cells: ["88", "b2@ex.com"], mark: "update" },
              { cells: ["91", "c@ex.com"], mark: "insert" },
            ],
          },
        ]}
      />
    </Fig>
  ),
  "smerge-order": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Thay đổi của đơn 1042 đến sai thứ tự. Chỉ khi so lsn, trạng thái cuối mới đúng.",
        en: "Order 1042's changes arrive out of order. Only the lsn check leaves the right final state.",
      }}
    >
      <table className="rf-grid">
        <thead>
          <tr>
            <th>Arrives</th>
            <th>SET status = src.status</th>
            <th>WHEN src.lsn &gt; tgt.lsn</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>
              <code>lsn 120</code> delivered
            </td>
            <td>delivered</td>
            <td>delivered</td>
          </tr>
          <tr>
            <td>
              <code>lsn 100</code> shipping
            </td>
            <td className="is-bad">shipping</td>
            <td className="is-good">delivered (skipped)</td>
          </tr>
        </tbody>
      </table>
    </Fig>
  ),
  "keyed-boundary": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Ghi khóa và tác động trong cùng một transaction: hoặc cả hai, hoặc không gì cả.",
        en: "The key and the effect in one transaction: both happen, or neither does.",
      }}
    >
      <div className="rf-keyed">
        <span className="px-box">
          Event
          <code>event_id</code>
        </span>
        <span className="rf-arrow" aria-hidden="true">
          →
        </span>
        <div className="rf-boundary">
          <span className="rf-boundary-label">One transaction</span>
          <span className="px-box">
            Insert key
            <code>processed_events</code>
          </span>
          <span className="px-box">Apply effect</span>
        </div>
        <span className="rf-arrow" aria-hidden="true">
          →
        </span>
        <span className="px-box is-ok">Commit</span>
      </div>
      <p className="rf-branch">
        <span aria-hidden="true">↳</span> key already exists → skip
      </p>
    </Fig>
  ),
  "tx-commit": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Các file được ghi nhưng chưa ai thấy; một commit làm chúng hiện ra cùng lúc.",
        en: "Files are written but invisible; one commit makes them all visible at once.",
      }}
    >
      <Stages
        items={[
          {
            label: "Tasks write",
            box: (
              <>
                <Files n={5} />
                <small>200 files, not visible</small>
              </>
            ),
            tone: "is-side",
          },
          {
            label: "Driver commits",
            box: (
              <>
                <strong>Snapshot N+1</strong>
                <small>one metadata swap</small>
              </>
            ),
          },
          {
            label: "Readers see",
            box: (
              <>
                <small>before: snapshot N</small>
                <small>after: snapshot N+1</small>
              </>
            ),
            tone: "is-ok",
          },
        ]}
      />
    </Fig>
  ),
  "proxy-swap": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Dựng bản mới bên cạnh, rồi đổi trỏ. Bản cũ được giữ để quay lại.",
        en: "Build the new copy alongside, then switch the pointer. The old copy stays for rollback.",
      }}
    >
      <div className="rf-proxy">
        {[
          {
            label: "Before the swap",
            on: "leaderboard_20261114",
            off: "leaderboard_20261115",
            offNote: "building",
          },
          {
            label: "After the swap",
            on: "leaderboard_20261115",
            off: "leaderboard_20261114",
            offNote: "kept for rollback",
          },
        ].map((s) => (
          <div key={s.label} className="rf-proxy-panel">
            <span className="rf-stage-label">{s.label}</span>
            <span className="px-box rf-proxy-view">
              <code>leaderboard</code>
              <small>view</small>
            </span>
            <span className="rf-proxy-link" aria-hidden="true">
              ↓
            </span>
            <span className="px-box is-ok">
              <code>{s.on}</code>
            </span>
            <span className="px-box is-side">
              <code>{s.off}</code>
              <small>{s.offNote}</small>
            </span>
          </div>
        ))}
      </div>
    </Fig>
  ),
  // ---- Error Management (2026-12-03) ----------------------------------------------
  "dlq-flow": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Message hợp lệ đi tiếp; message lỗi sang một đường riêng để sửa rồi phát lại.",
        en: "Valid messages keep flowing; failed ones take a separate route to repair and replay.",
      }}
    >
      <Stages
        items={[
          { label: "Input", box: <strong>10,000</strong> },
          { label: "Converter", box: <small>decode + schema</small> },
          { label: "Valid", box: <strong>9,980</strong>, tone: "is-ok" },
          { label: "Sink", box: <code>orders</code> },
        ]}
      />
      <div className="rf-gap" />
      <Stages
        items={[
          { label: "Error", box: <strong>20</strong>, tone: "is-risk" },
          { label: "Exception topic", box: <code>orders_dlq</code>, tone: "is-side" },
          { label: "Repair", box: <small>fix converter</small> },
          {
            label: "Replay",
            box: (
              <>
                <code>orders</code>
                <small>by source identity</small>
              </>
            ),
            tone: "is-ok",
          },
        ]}
      />
    </Fig>
  ),
  "dedup-state": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "State nhớ event_id nên bản gửi lại bị chặn, còn p18 cùng amount vẫn được tính. Khi state đã bị dọn, một bản phát lại có thể lọt qua.",
        en: "State remembers event_id, so the resend is suppressed while p18, with the same amount, still counts. Once the state is cleaned up, a replay can get through.",
      }}
    >
      <table className="rf-grid">
        <thead>
          <tr>
            <th>Arrives</th>
            <th>Event</th>
            <th>State keys</th>
            <th>Total</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>09:01</td>
            <td>
              <code>p17</code> 50, event 09:00
            </td>
            <td>{"{p17}"}</td>
            <td>50</td>
          </tr>
          <tr>
            <td>09:05</td>
            <td>
              <code>p17</code> resend, event 09:04
            </td>
            <td>{"{p17}"}</td>
            <td className="is-good">50 (suppressed)</td>
          </tr>
          <tr>
            <td>09:06</td>
            <td>
              <code>p18</code> 50
            </td>
            <td>{"{p17, p18}"}</td>
            <td>100</td>
          </tr>
          <tr>
            <td colSpan={4} className="rf-grid-note">
              Watermark advances; p17 evicted (test assumption)
            </td>
          </tr>
          <tr>
            <td>09:40</td>
            <td>
              <code>p17</code> replay, new event time
            </td>
            <td>{"{p18, p17}"}</td>
            <td className="is-bad">150 (if appended)</td>
          </tr>
        </tbody>
      </table>
    </Fig>
  ),
  "late-window-route": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "d3 thuộc cửa sổ theo event time, không theo giờ nhận. Phát hiện chỉ chuyển nó sang luồng late; sửa count là bước sau.",
        en: "d3 belongs to its event-time window, not its arrival time. Detection only routes it to the late stream; fixing the count is a later step.",
      }}
    >
      <Stages
        items={[
          {
            label: "Window 09:00–09:05",
            box: (
              <>
                <small>d1, d2</small>
                <strong>count 2</strong>
                <small>closed: watermark past end</small>
              </>
            ),
          },
          {
            label: "Arrives 09:12",
            box: (
              <>
                <code>d3</code>
                <small>event time 09:03</small>
              </>
            ),
            tone: "is-risk",
          },
          {
            label: "Late stream",
            box: (
              <>
                <code>late_deliveries</code>
                <small>main count stays 2</small>
              </>
            ),
            tone: "is-side",
          },
          {
            label: "After repair",
            box: <strong>count 3</strong>,
            tone: "is-ok",
          },
        ]}
      />
    </Fig>
  ),
  "fixed-lookback": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Job chạy ngày 12/11 cho ngày 11/11 và tính lại trọn ba ngày 09–11/11, không chỉ các dòng đến muộn.",
        en: "The 12 November run targets 11 November and recomputes all of 9–11 November, not just the late rows.",
      }}
    >
      <div className="rf-scope" style={{ gridTemplateColumns: "auto repeat(5, minmax(0, 1fr))" }}>
        <span />
        {["11-08", "11-09", "11-10", "11-11", "11-12"].map((d) => (
          <span key={d} className="rf-scope-head">
            {d}
          </span>
        ))}
        <code>scope</code>
        {[
          ["outside", ""],
          ["lookback", "is-replace"],
          ["lookback", "is-replace"],
          ["target", "is-replace"],
          ["run date", ""],
        ].map(([s, tone], i) => (
          // biome-ignore lint/suspicious/noArrayIndexKey: fixed cells
          <span key={i} className={`rf-cell ${tone}`}>
            {s}
          </span>
        ))}
        <code>revenue</code>
        {["—", "+20", "1,000 → 1,080", "recomputed", "—"].map((s, i) => (
          // biome-ignore lint/suspicious/noArrayIndexKey: fixed cells
          <span key={i} className="rf-cell">
            {s}
          </span>
        ))}
      </div>
      <p className="rf-branch">
        <span aria-hidden="true">↳</span> 3 days × 10 GB = 30 GB read on every run
      </p>
    </Fig>
  ),
  "dirty-partitions": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Chỉ ngày có source_version lớn hơn applied_version được sửa. Sau khi ghi, applied_version tiến đúng tới version đã đọc.",
        en: "Only dates whose source_version is ahead of applied_version are repaired. After the write, applied_version moves to the version actually read.",
      }}
    >
      <table className="rf-grid">
        <thead>
          <tr>
            <th>order_date</th>
            <th>source_version</th>
            <th>applied_version</th>
            <th>action</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>2026-10-03</td>
            <td>7</td>
            <td>6</td>
            <td className="is-bad">repair</td>
          </tr>
          <tr>
            <td>2026-11-10</td>
            <td>12</td>
            <td>11</td>
            <td className="is-bad">repair</td>
          </tr>
          <tr>
            <td>2026-11-11</td>
            <td>9</td>
            <td>9</td>
            <td className="is-good">skip</td>
          </tr>
        </tbody>
      </table>
      <p className="rf-branch">
        <span aria-hidden="true">↳</span> pin v7 → source moves to v8 → publish v7 → applied = 7,
        still dirty
      </p>
    </Fig>
  ),
  "filter-reasons": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Mỗi bản ghi nhận đúng một reason_code theo thứ tự của rule v1, nên 920 + 80 khớp với 1.000 đầu vào.",
        en: "Each record gets exactly one reason_code in rule v1's order, so 920 + 80 reconciles with the 1,000 inputs.",
      }}
    >
      <div className="rf-filter">
        <Stages
          items={[
            { label: "Input", box: <strong>1,000</strong> },
            { label: "Classify", box: <code>CASE … rule v1</code> },
          ]}
        />
        <table className="rf-grid">
          <thead>
            <tr>
              <th>reason_code</th>
              <th>rows</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td className="is-good">ACCEPTED</td>
              <td>920</td>
            </tr>
            <tr>
              <td>NOT_PAID</td>
              <td>50</td>
            </tr>
            <tr>
              <td>INVALID_AMOUNT</td>
              <td>20</td>
            </tr>
            <tr>
              <td>MISSING_STATUS</td>
              <td>10</td>
            </tr>
            <tr>
              <td>MISSING_AMOUNT</td>
              <td>0</td>
            </tr>
          </tbody>
        </table>
      </div>
    </Fig>
  ),
  "checkpoint-replay": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Khôi phục C1 đưa state về đúng 5.500, nhưng không hoàn tác các dòng đã commit ở đích. Chỉ khóa event_id giữ đích ở 10 dòng.",
        en: "Restoring C1 brings state back to 5,500 but does not undo rows already committed in the sink. Only an event_id key keeps the sink at 10 rows.",
      }}
    >
      <table className="rf-grid">
        <thead>
          <tr>
            <th>Time</th>
            <th>Step</th>
            <th>State sum</th>
            <th>Sink, append</th>
            <th>Sink, event_id key</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>09:00</td>
            <td>C1: next offset 100</td>
            <td>5,000</td>
            <td>—</td>
            <td>—</td>
          </tr>
          <tr>
            <td>09:01</td>
            <td>process 100–109</td>
            <td>5,500</td>
            <td>10 rows</td>
            <td>10 rows</td>
          </tr>
          <tr>
            <td>09:02</td>
            <td>crash before C2</td>
            <td>lost</td>
            <td>10 rows</td>
            <td>10 rows</td>
          </tr>
          <tr>
            <td>09:03</td>
            <td>restore C1, replay</td>
            <td className="is-good">5,500</td>
            <td className="is-bad">20 rows</td>
            <td className="is-good">10 rows</td>
          </tr>
        </tbody>
      </table>
    </Fig>
  ),
};

/** The figure a reading names, or nothing for a name that does not exist. */
export function ReadingFigure({ name, n }: { name: string; n: number }) {
  const render = FIGURES[name];
  return render ? <>{render({ n })}</> : null;
}

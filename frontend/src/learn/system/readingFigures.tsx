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
  "full-load-publish": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Bản chuẩn bị được kiểm tra xong mới thay bản đang phục vụ, trong một transaction. Nếu job lỗi trước COMMIT, người đọc vẫn thấy 100.200 dòng của hôm qua.",
        en: "The candidate replaces the published table only after validation, in one transaction. If the load fails before COMMIT, readers still see yesterday's 100,200 rows.",
      }}
    >
      <Stages
        items={[
          {
            label: "Source snapshot",
            box: (
              <>
                <strong>100,000 rows</strong>
                <small>200 MB · REPEATABLE READ</small>
              </>
            ),
          },
          {
            label: "Staging",
            box: (
              <>
                <code>products_stage</code>
                <small>count, key, schema checked</small>
              </>
            ),
          },
          {
            label: "Published table",
            box: (
              <>
                <code>products_current</code>
                <small>100,200 → 100,000 at COMMIT</small>
              </>
            ),
            tone: "is-ok",
          },
        ]}
      />
      <p className="rf-branch">
        <span aria-hidden="true">↳</span> failed load → previous version stays: 100,200 rows
      </p>
    </Fig>
  ),
  "incremental-boundary": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Item 81 mang timestamp 05:58 nhưng commit lúc 06:03. Đọc nghiêm ngặt sau 06:00 bỏ sót nó; đoạn chồng lấn từ 05:50 lấy lại được.",
        en: "Item 81 carries timestamp 05:58 but commits at 06:03. A strict read after 06:00 misses it; the overlap from 05:50 picks it up.",
      }}
    >
      <table className="rf-grid">
        <thead>
          <tr>
            <th>Time</th>
            <th>Item 81</th>
            <th>Read range</th>
            <th>Result</th>
            <th>Cursor</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>06:00</td>
            <td>updated 05:58, uncommitted</td>
            <td>up to 06:00</td>
            <td>not visible</td>
            <td>06:00</td>
          </tr>
          <tr>
            <td>06:03</td>
            <td>commits</td>
            <td>—</td>
            <td>—</td>
            <td>06:00</td>
          </tr>
          <tr>
            <td>07:00</td>
            <td>—</td>
            <td>
              <code>updated_at &gt; 06:00</code>
            </td>
            <td className="is-bad">missed</td>
            <td>07:00</td>
          </tr>
          <tr>
            <td>07:00</td>
            <td>—</td>
            <td>
              <code>[05:50, 07:00)</code> overlap
            </td>
            <td className="is-good">read, version-checked</td>
            <td>07:00 after write</td>
          </tr>
        </tbody>
      </table>
    </Fig>
  ),
  "cdc-bootstrap": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Hàng trên: snapshot và log nối đúng ranh giới, nên đơn 42 bị xóa ở đích. Hàng dưới: log bắt đầu sau lần xóa, đơn 42 còn lại sai.",
        en: "Top: snapshot and log meet at one boundary, so order 42 is removed downstream. Bottom: the log starts after the delete, and order 42 wrongly survives.",
      }}
    >
      <Stages
        items={[
          {
            label: "Initial snapshot",
            box: (
              <>
                <code>order 42 = NEW</code>
                <small>ends at log boundary</small>
              </>
            ),
          },
          {
            label: "Change log",
            box: (
              <>
                <small>06:01 UPDATE PAID</small>
                <small>06:02 DELETE</small>
              </>
            ),
          },
          {
            label: "Apply in order",
            box: (
              <>
                <small>NEW → PAID</small>
                <strong>removed</strong>
              </>
            ),
            tone: "is-ok",
          },
        ]}
      />
      <div className="rf-gap" />
      <Stages
        items={[
          {
            label: "Export at 06:00",
            box: <code>order 42 = NEW</code>,
          },
          {
            label: "Late log start",
            box: (
              <>
                <small>from 06:03</small>
                <small>missing changes</small>
              </>
            ),
            tone: "is-risk",
          },
          {
            label: "Destination",
            box: (
              <>
                <code>order 42 = NEW</code>
                <small>should be gone</small>
              </>
            ),
            tone: "is-risk",
          },
        ]}
      />
    </Fig>
  ),
  "passthrough-version": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Sao chép theo manifest r17, không theo prefix. Khi job dừng ở 8/12, lần chạy lại chỉ lấy 4 file còn thiếu; r18 xuất hiện lúc 06:20 không bao giờ lọt vào.",
        en: "Copy by the r17 manifest, not the prefix. When the job stops at 8 of 12, the retry fetches only the 4 missing files; r18, which appears at 06:20, never gets in.",
      }}
    >
      <Stages
        items={[
          {
            label: "Manifest r17",
            box: (
              <>
                <Files n={4} />
                <small>12 files · 600 MB</small>
              </>
            ),
          },
          {
            label: "Copy by manifest",
            box: (
              <>
                <small>8 confirmed, 4 pending</small>
                <strong>12 / 12</strong>
              </>
            ),
          },
          {
            label: "Verify checksums",
            box: <small>every member vs manifest</small>,
          },
          {
            label: "Publish r17",
            box: <code>staging r17</code>,
            tone: "is-ok",
          },
        ]}
      />
      <p className="rf-branch">
        <span aria-hidden="true">↳</span> 06:20 <code>r18</code> lands in the same prefix, not in
        the r17 manifest → not copied
      </p>
    </Fig>
  ),
  "transformed-replica": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Phép chiếu và thay khóa chạy trong production. Chỉ token, region và status vượt ranh giới; orders dùng cùng mapping nên vẫn join được.",
        en: "Projection and key replacement run inside production. Only token, region and status cross the boundary; orders use the same mapping, so joins still work.",
      }}
    >
      <span className="rf-stage-label">Production: customers</span>
      <table className="rf-grid">
        <thead>
          <tr>
            <th>customer_id</th>
            <th>email</th>
            <th>phone</th>
            <th>region</th>
            <th>status</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td className="is-bad">10042</td>
            <td className="is-bad">a@example.com</td>
            <td className="is-bad">0901…</td>
            <td>North</td>
            <td>active</td>
          </tr>
        </tbody>
      </table>
      <p className="rf-branch">
        <span aria-hidden="true">↓</span> project + join <code>customer_tokens</code> inside
        production, validate, then cross the trust boundary
      </p>
      <span className="rf-stage-label">Staging: customers replica</span>
      <table className="rf-grid">
        <thead>
          <tr>
            <th>customer_token</th>
            <th>region</th>
            <th>status</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td className="is-good">tk_7f3a</td>
            <td>North</td>
            <td>active</td>
          </tr>
        </tbody>
      </table>
      <p className="rf-branch">
        <span aria-hidden="true">↳</span> checks: 1,000,000 rows · unique tokens · allowed columns
        only; the mapping never leaves production
      </p>
    </Fig>
  ),
  "compact-files": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Rewrite thay tham chiếu file trong một commit metadata. Snapshot cũ vẫn trỏ tới file cũ; chỉ chính sách retention mới xóa chúng.",
        en: "A rewrite swaps file references in one metadata commit. The old snapshot still points at the old files; only the retention policy removes them.",
      }}
    >
      <Stages
        items={[
          {
            label: "Snapshot A",
            box: (
              <>
                <Files n={8} />
                <small>2,048 files · 2 MiB avg · ≈4 GiB</small>
              </>
            ),
          },
          {
            label: "Rewrite files",
            box: (
              <>
                <code>rewrite_data_files</code>
                <small>target 256 MiB</small>
              </>
            ),
          },
          {
            label: "Snapshot B",
            box: (
              <>
                <Files n={2} />
                <small>≈16 files (estimate)</small>
              </>
            ),
            tone: "is-ok",
          },
        ]}
      />
      <p className="rf-branch">
        <span aria-hidden="true">↳</span> retained snapshot A keeps the old files → removed later by{" "}
        <code>expire_snapshots</code>, not at the rewrite commit
      </p>
    </Fig>
  ),
  "readiness-gate": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Consumer bắt đầu khi có marker của đúng lô và revision, không theo giờ chạy hay việc thấy file. 06:40 là mốc cảnh báo cuối để còn đủ 20 phút xử lý.",
        en: "The consumer starts on the marker for the right batch and revision, not on a clock time or the sight of files. 06:40 is the last alert point that still leaves 20 minutes to process.",
      }}
    >
      <table className="rf-grid">
        <thead>
          <tr>
            <th>Time</th>
            <th>Delivery</th>
            <th>Consumer</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>06:00</td>
            <td>23 of 24 files</td>
            <td className="is-bad">waits (not ready)</td>
          </tr>
          <tr>
            <td>06:18</td>
            <td>24 of 24 files</td>
            <td>waits for marker</td>
          </tr>
          <tr>
            <td>06:20</td>
            <td>
              <code>ready.json</code>: batch_id, revision, file list, checksums
            </td>
            <td className="is-good">may start</td>
          </tr>
          <tr>
            <td>06:22</td>
            <td>—</td>
            <td>starts, verifies members</td>
          </tr>
          <tr>
            <td>06:42</td>
            <td>—</td>
            <td className="is-good">report published</td>
          </tr>
          <tr>
            <td className="rf-grid-note" colSpan={3}>
              06:40 no time buffer left · 07:00 deadline
            </td>
          </tr>
        </tbody>
      </table>
    </Fig>
  ),
  "event-trigger-ledger": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Hai thông báo cho cùng r31 revision 1 gộp thành một dòng trong ledger. Gửi run chưa phải hoàn tất: SUCCEEDED chỉ được ghi sau khi kiểm tra kết quả đã công bố.",
        en: "Two notifications for r31 revision 1 collapse into one ledger row. Submitting a run is not completion: SUCCEEDED is written only after the published result is checked.",
      }}
    >
      <Stages
        items={[
          {
            label: "Notifications",
            box: (
              <>
                <small>06:01 ready r31 v1</small>
                <small>06:02 same, again</small>
              </>
            ),
          },
          {
            label: "Request ledger",
            box: (
              <>
                <code>r31 / 1</code>
                <small>one row · PENDING</small>
              </>
            ),
          },
          {
            label: "Airflow run",
            box: (
              <>
                <small>stable run id</small>
                <small>SUBMITTED</small>
              </>
            ),
          },
          {
            label: "Verify publication",
            box: <strong>SUCCEEDED</strong>,
            tone: "is-ok",
          },
        ]}
      />
      <p className="rf-branch">
        <span aria-hidden="true">↳</span> response lost after submit → look up the run by its id
        before submitting again; periodic reconciliation compares markers with the ledger
      </p>
    </Fig>
  ),
  "static-join-versions": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Join chỉ theo khóa khớp cả hai phiên bản nên o17 thành hai dòng. Thêm khoảng hiệu lực nửa mở thì o17 đặt lúc 09:00 chỉ khớp v1 (Basic).",
        en: "A key-only join matches both versions, so o17 becomes two rows. With a half-open validity interval, o17 placed at 09:00 matches only v1 (Basic).",
      }}
    >
      <table className="rf-grid">
        <thead>
          <tr>
            <th>Version</th>
            <th>category</th>
            <th>valid</th>
            <th>Key only</th>
            <th>Time bound</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>
              <code>p7 v1</code>
            </td>
            <td>Basic</td>
            <td>[00:00, 10:00)</td>
            <td>o17 matched</td>
            <td className="is-good">o17 matched</td>
          </tr>
          <tr>
            <td>
              <code>p7 v2</code>
            </td>
            <td>Plus</td>
            <td>[10:00, ∞)</td>
            <td className="is-bad">o17 matched again</td>
            <td>no match</td>
          </tr>
          <tr>
            <td className="rf-grid-note" colSpan={5}>
              full batch: 1,240 rows (key only) vs 1,200 rows (time bound)
            </td>
          </tr>
        </tbody>
      </table>
    </Fig>
  ),
  "dynamic-join-state": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "p17 xảy ra lúc 09:06 nhưng tới lúc 09:14. State giữ o17 nên cặp vẫn được ghép. Khoảng 10 phút là quy tắc nghiệp vụ; watermark 20 phút là chính sách tiến độ, không phải đồng hồ đếm ngược.",
        en: "p17 happens at 09:06 but arrives at 09:14. State still holds o17, so the pair is matched. The 10-minute window is the business rule; the 20-minute watermark is a progress policy, not a countdown.",
      }}
    >
      <table className="rf-grid">
        <thead>
          <tr>
            <th>Arrival</th>
            <th>Order stream</th>
            <th>Payment stream</th>
            <th>Join state</th>
            <th>Output</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>09:01</td>
            <td>o17, event 09:00</td>
            <td>—</td>
            <td>o17 kept</td>
            <td>—</td>
          </tr>
          <tr>
            <td>09:02</td>
            <td>—</td>
            <td>—</td>
            <td>o17 kept</td>
            <td>pending, not "unpaid"</td>
          </tr>
          <tr>
            <td>09:14</td>
            <td>—</td>
            <td>p17, event 09:06</td>
            <td>09:06 in [09:00, 09:10]</td>
            <td className="is-good">o17 + p17 matched</td>
          </tr>
          <tr>
            <td className="rf-grid-note" colSpan={5}>
              match horizon 10 min (business) · watermark delay 20 min (progress policy)
            </td>
          </tr>
        </tbody>
      </table>
    </Fig>
  ),
  "wrapper-envelope": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Pipeline sở hữu phần context, nguồn sở hữu payload. status=paid giữ nguyên giá trị logic; đây không phải cam kết giữ từng byte của JSON gốc.",
        en: "The pipeline owns the context, the source owns the payload. status=paid keeps its logical value; this does not promise the original JSON bytes.",
      }}
    >
      <Stages
        items={[
          {
            label: "Source payload",
            box: (
              <>
                <code>event_id: e17</code>
                <code>status: paid</code>
              </>
            ),
          },
          {
            label: "Envelope: context",
            box: (
              <>
                <small>source = checkout</small>
                <small>received_at = 09:01</small>
                <small>schema_version = 2</small>
              </>
            ),
            tone: "is-side",
          },
          {
            label: "Envelope: payload",
            box: (
              <>
                <code>event_id: e17</code>
                <code>status: paid</code>
              </>
            ),
            tone: "is-ok",
          },
        ]}
      />
    </Fig>
  ),
  "metadata-path": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Headers đi cùng Kafka record, nhưng một job xuất chỉ value sẽ bỏ chúng dù value không đổi. Adapter đầy đủ ghi context thành cột riêng ở archive.",
        en: "Headers travel with the Kafka record, but a value-only export drops them even though the value is unchanged. A full adapter writes the context to explicit archive columns.",
      }}
    >
      <Stages
        items={[
          {
            label: "Kafka record",
            box: (
              <>
                <small>key e17 · value bytes</small>
                <small>headers: source, schema_version</small>
              </>
            ),
          },
          {
            label: "Full adapter",
            box: <small>reads key, value, headers</small>,
          },
          {
            label: "Archive record",
            box: <small>value + context columns</small>,
            tone: "is-ok",
          },
        ]}
      />
      <div className="rf-gap" />
      <Stages
        items={[
          {
            label: "Same record",
            box: <small>key e17 · value bytes · headers</small>,
          },
          {
            label: "Value-only export",
            box: <small>reads value only</small>,
          },
          {
            label: "JSON file",
            box: (
              <>
                <small>value unchanged</small>
                <small>headers missing</small>
              </>
            ),
            tone: "is-risk",
          },
        ]}
      />
    </Fig>
  ),
  "distributed-partials": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Mỗi partition gửi cặp (count, sum), không gửi trung bình. Hợp nhất 110 đơn và 1.500 cho trung bình 13,64; trung bình của hai trung bình cục bộ cho 30.",
        en: "Each partition sends a (count, sum) pair, not a mean. Merging 110 orders and 1,500 gives a mean of 13.64; averaging the two local means gives 30.",
      }}
    >
      <Stages
        items={[
          {
            label: "Partition A",
            box: (
              <>
                <code>s7 (100, 1,000)</code>
                <small>local mean 10</small>
              </>
            ),
          },
          {
            label: "Partition B",
            box: (
              <>
                <code>s7 (10, 500)</code>
                <small>local mean 50</small>
              </>
            ),
          },
          {
            label: "Shuffle by store",
            box: <small>partial states meet</small>,
          },
          {
            label: "Merge state",
            box: (
              <>
                <code>(110, 1,500)</code>
                <strong>mean 13.64</strong>
              </>
            ),
            tone: "is-ok",
          },
        ]}
      />
      <p className="rf-branch">
        <span aria-hidden="true">↳</span> wrong mean: (10 + 50) / 2 = 30
      </p>
    </Fig>
  ),
  "local-key-layout": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Khi định tuyến ổn định, mỗi cửa hàng nằm trọn ở một partition và kết quả cục bộ đã là kết quả cuối. Đổi định tuyến giữa giờ tách s7 thành hai phần, phải hợp nhất thành 120.",
        en: "With stable routing each store lives in one partition, so the local result is final. Changing routing mid-hour splits s7 into two contributions that must be merged into 120.",
      }}
    >
      <table className="rf-grid">
        <thead>
          <tr>
            <th>Hour 09:00–10:00</th>
            <th>Partition</th>
            <th>Contribution</th>
            <th>Result</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>Stable routing</td>
            <td>P0</td>
            <td>s7 = 100</td>
            <td className="is-good">final s7 = 100</td>
          </tr>
          <tr>
            <td>Stable routing</td>
            <td>P1</td>
            <td>s9 = 60</td>
            <td className="is-good">final s9 = 60</td>
          </tr>
          <tr>
            <td>Changed routing</td>
            <td>P0 + P2</td>
            <td>s7 = 100, s7 = 20</td>
            <td className="is-bad">partial, merge by store → 120</td>
          </tr>
        </tbody>
      </table>
    </Fig>
  ),
  "batch-session-carry": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Ranh giới 10:00 của lô không phải ranh giới phiên. Phiên mở lúc 09:50 được mang sang lô sau; 10:05 nối vào (cách 15 phút), 10:40 mở phiên mới (cách 35 phút).",
        en: "The 10:00 batch boundary is not a session boundary. The session opened at 09:50 carries into the next batch; 10:05 joins it (15 min gap), 10:40 starts a new one (35 min gap).",
      }}
    >
      <table className="rf-grid">
        <thead>
          <tr>
            <th>Run</th>
            <th>New events (u7)</th>
            <th>Pending state</th>
            <th>Final output</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>Batch 09</td>
            <td>09:50</td>
            <td>session [09:50], 1 event</td>
            <td>—</td>
          </tr>
          <tr>
            <td>Batch 10</td>
            <td>10:05 (+15 min), 10:40 (+35 min)</td>
            <td>[09:50–10:05] · [10:40]</td>
            <td>—</td>
          </tr>
          <tr>
            <td>Complete before 11:00</td>
            <td>—</td>
            <td>—</td>
            <td className="is-good">2 sessions</td>
          </tr>
        </tbody>
      </table>
      <p className="rf-branch">
        <span aria-hidden="true">↳</span> closing each hour on its own gives 3 sessions
      </p>
    </Fig>
  ),
  "stream-session-merge": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "e2 (09:16) đến sau e3, khi watermark mới ở 09:10. Khoảng của nó giao với cả hai khoảng đang giữ trong state, nên ba sự kiện thành một phiên [09:00, 09:52).",
        en: "e2 (09:16) arrives after e3, while the watermark is still 09:10. Its interval overlaps both intervals held in state, so the three events become one session [09:00, 09:52).",
      }}
    >
      <table className="rf-grid">
        <thead>
          <tr>
            <th>Arrival</th>
            <th>Event time</th>
            <th>Interval</th>
            <th>Sessions in state</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>e1</td>
            <td>09:00</td>
            <td>[09:00, 09:20)</td>
            <td>1</td>
          </tr>
          <tr>
            <td>e3</td>
            <td>09:32</td>
            <td>[09:32, 09:52)</td>
            <td>2</td>
          </tr>
          <tr>
            <td>e2 · watermark 09:10</td>
            <td>09:16</td>
            <td>[09:16, 09:36) overlaps both</td>
            <td className="is-good">1 merged: [09:00, 09:52), count 3</td>
          </tr>
          <tr>
            <td className="rf-grid-note" colSpan={4}>
              last event 09:32 ≠ session end 09:52 · closes when event-time progress passes the end,
              not on a wall clock
            </td>
          </tr>
        </tbody>
      </table>
    </Fig>
  ),
  "ordered-bins": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Mỗi lượt có tối đa một record mỗi khóa, nên chấp nhận một phần không thể đảo thứ tự trong cùng khóa. Lượt sau chỉ mở khi B1 được xác nhận; timeout thì giữ khóa lại.",
        en: "Each round holds at most one record per key, so partial acceptance cannot reorder a key. The next round opens only after B1 is confirmed; a timeout holds the key.",
      }}
    >
      <Stages
        items={[
          {
            label: "Round one",
            box: (
              <>
                <small>A1 accepted · C1 accepted</small>
                <small>B1 rejected → retry B1 → accepted</small>
              </>
            ),
          },
          {
            label: "Round gate",
            box: <small>all of round one confirmed</small>,
            tone: "is-ok",
          },
          {
            label: "Round two",
            box: <code>A2, B2</code>,
          },
          {
            label: "Round three",
            box: <code>A3</code>,
          },
        ]}
      />
      <p className="rf-branch">
        <span aria-hidden="true">↳</span> B1 times out (unknown outcome) → hold key B, do not send
        B2
      </p>
    </Fig>
  ),
  "fifo-ack-gate": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Với một khóa trên cùng partition, chờ ack trước khi gửi record kế tiếp giữ được thứ tự. Nhưng crash giữa ack A2 và lúc lưu tiến độ vẫn khiến A2 bị gửi lại.",
        en: "For one key on one partition, waiting for the ack before the next send keeps the order. A crash between ack A2 and saving progress still replays A2.",
      }}
    >
      <Stages
        items={[
          { label: "Send A1", box: <small>wait</small> },
          { label: "Ack A1", box: <small>advance</small>, tone: "is-ok" },
          { label: "Send A2", box: <small>retry once</small> },
          { label: "Ack A2", box: <small>advance</small>, tone: "is-ok" },
          { label: "Send A3", box: <small>wait</small> },
        ]}
      />
      <p className="rf-branch">
        <span aria-hidden="true">↳</span> crash after ack A2, before save progress → restart replays
        A2; the consumer skips it by sequence
      </p>
    </Fig>
  ),
  "local-sequence-retry": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Mốc giờ minh họa. Khi ba bước nằm trong một task, retry lúc 06:25 phải nạp và kiểm tra lại, xong 06:50. Khi tách thành chuỗi task, r15 và kết quả kiểm tra của r15 được giữ, chỉ retry phần công bố và xong 06:28.",
        en: "Times are illustrative. With all three steps in one task, the 06:25 retry reloads and revalidates, ending at 06:50. As a task sequence, r15 and its validation result are kept, only publication retries, and it ends at 06:28.",
      }}
    >
      <table className="rf-grid">
        <thead>
          <tr>
            <th>Design</th>
            <th>Load stage (18 min)</th>
            <th>Validate stage (4 min)</th>
            <th>Publish orders (3 min)</th>
            <th>Retry from 06:25</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>Whole task</td>
            <td>06:00–06:18</td>
            <td>06:18–06:22</td>
            <td>fails 06:23, before commit</td>
            <td className="is-bad">reruns all three → ends 06:50</td>
          </tr>
          <tr>
            <td>Task sequence</td>
            <td>
              <code>r15</code> kept
            </td>
            <td>
              validated <code>r15</code> kept
            </td>
            <td>fails 06:23, before commit</td>
            <td className="is-good">publish only → ends 06:28</td>
          </tr>
          <tr>
            <td className="rf-grid-note" colSpan={5}>
              deadline 06:35 · the publish step itself is no faster
            </td>
          </tr>
        </tbody>
      </table>
    </Fig>
  ),
  "isolated-version-handoff": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Consumer chạy theo lịch đọc r14 lúc 07:00 rồi gắn nhãn ngày 15/11. Consumer chờ bản ghi bàn giao chỉ đọc r15 khi producer đã commit lúc 07:12, và công bố lúc 07:24.",
        en: "A schedule-only consumer reads r14 at 07:00 and labels it November 15. A consumer that waits for the handoff record reads r15 only after the producer commits at 07:12, and publishes at 07:24.",
      }}
    >
      <table className="rf-grid">
        <thead>
          <tr>
            <th>Time</th>
            <th>Public pointer</th>
            <th>Producer DAG</th>
            <th>Consumer DAG (handoff)</th>
            <th>Schedule only</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>07:00</td>
            <td>
              <code>r14</code>
            </td>
            <td>still running</td>
            <td>waiting</td>
            <td className="is-bad">
              reads <code>r14</code>
            </td>
          </tr>
          <tr>
            <td>07:12</td>
            <td>
              <code>r15</code>
            </td>
            <td>
              commit <code>r15</code> → handoff record
            </td>
            <td>
              reads <code>r15</code>, builds segments (12 min)
            </td>
            <td className="is-bad">publishes r14 as 2026-11-15</td>
          </tr>
          <tr>
            <td>07:24</td>
            <td>
              <code>r15</code>
            </td>
            <td>—</td>
            <td className="is-good">published from r15</td>
            <td>—</td>
          </tr>
          <tr>
            <td className="rf-grid-note" colSpan={5}>
              handoff record: business_date = 2026-11-15 · revision = r15 · row_count = 4,000,000
            </td>
          </tr>
        </tbody>
      </table>
    </Fig>
  ),
  "aligned-region-barrier": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Cổng hợp nhất chỉ mở khi cả bốn vùng thành công và manifest khớp ngày, revision, vùng. Dòng West còn sót của ngày 14/11 bị loại dù số tiền cũng là 50 M VND.",
        en: "The merge gate opens only when all four regions succeed and the manifest matches date, revision and region. The leftover West row from November 14 is rejected even though its amount is also 50 M VND.",
      }}
    >
      <table className="rf-grid">
        <thead>
          <tr>
            <th>Region</th>
            <th>Amount</th>
            <th>Task status</th>
            <th>Manifest date</th>
            <th>At the gate</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>North</td>
            <td>120 M VND</td>
            <td>success 06:08</td>
            <td>2026-11-15</td>
            <td className="is-good">accepted</td>
          </tr>
          <tr>
            <td>South</td>
            <td>80 M VND</td>
            <td>success 06:08</td>
            <td>2026-11-15</td>
            <td className="is-good">accepted</td>
          </tr>
          <tr>
            <td>East</td>
            <td>50 M VND</td>
            <td>success 06:08</td>
            <td>2026-11-15</td>
            <td className="is-good">accepted</td>
          </tr>
          <tr>
            <td>West (leftover)</td>
            <td>50 M VND</td>
            <td>—</td>
            <td>2026-11-14</td>
            <td className="is-bad">rejected</td>
          </tr>
          <tr>
            <td>West</td>
            <td>50 M VND</td>
            <td>retry → success 06:24</td>
            <td>2026-11-15</td>
            <td className="is-good">accepted</td>
          </tr>
          <tr>
            <td className="rf-grid-note" colSpan={5}>
              all successful → validate manifest → merge revenue → official total 300 M VND at 06:26
            </td>
          </tr>
        </tbody>
      </table>
      <p className="rf-branch">
        <span aria-hidden="true">↳</span> 06:10: gate blocked · incomplete total 250 M VND is not
        published
      </p>
    </Fig>
  ),
  "unaligned-coverage": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "all_done chỉ cho bước kiểm tra được chạy; ngưỡng sáu hub do task tự kiểm. Bản p1 ghi rõ là tạm, độ phủ 75% và hub thiếu. Khi hai hub phục hồi, p2 thay thế p1 chứ không cộng thêm vào.",
        en: "all_done only lets the check run; the task itself enforces the six-hub minimum. p1 is marked provisional with 75% hub coverage and the missing hubs named. When both hubs recover, p2 replaces p1 instead of adding to it.",
      }}
    >
      <table className="rf-grid">
        <thead>
          <tr>
            <th>Time</th>
            <th>Hubs</th>
            <th>Decision</th>
            <th>Publication</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>09:08</td>
            <td>H1–H6 success · H7 failed · H8 timed out</td>
            <td>all_done → check coverage: 6 / 8, minimum 6</td>
            <td>—</td>
          </tr>
          <tr>
            <td>09:10</td>
            <td>—</td>
            <td>publish provisional</td>
            <td>
              <code>p1</code> PROVISIONAL · orders 6,000 · hub coverage 75% · missing H7, H8
            </td>
          </tr>
          <tr>
            <td>09:18</td>
            <td>H7, H8 recovered</td>
            <td>replace revision</td>
            <td className="is-good">
              <code>p2</code> FINAL · orders 8,000 · hub coverage 100% · missing none
            </td>
          </tr>
        </tbody>
      </table>
      <p className="rf-branch">
        <span aria-hidden="true">↳</span> append instead of replace → 6,000 + 8,000 = 14,000 orders
      </p>
    </Fig>
  ),
  "parallel-shared-input": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Cả hai cách đều chuẩn bị s15 một lần. Bỏ cạnh giả giữa sales và fraud thì đường găng còn 20 + 18 = 38 phút, với giả định có đủ hai slot. Mỗi nhánh ghi đích riêng, không có commit chung.",
        en: "Both designs prepare s15 once. Removing the false edge between sales and fraud cuts the critical path to 20 + 18 = 38 minutes, assuming two slots are available. Each branch writes its own output; there is no common commit.",
      }}
    >
      <table className="rf-grid">
        <thead>
          <tr>
            <th>Flow</th>
            <th>Prepare s15 (20 min)</th>
            <th>Build sales (12 min)</th>
            <th>Build fraud (18 min)</th>
            <th>Ideal runtime</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>Serial flow</td>
            <td>06:00–06:20</td>
            <td>06:20–06:32</td>
            <td>06:32–06:50</td>
            <td className="is-bad">50 min, ends 06:50</td>
          </tr>
          <tr>
            <td>Parallel flow (two slots)</td>
            <td>06:00–06:20 · shared artifact 5,000,000 rows</td>
            <td>06:20–06:32 → sales output</td>
            <td>06:20–06:38 → fraud output</td>
            <td className="is-good">38 min, ends 06:38</td>
          </tr>
          <tr>
            <td className="rf-grid-note" colSpan={5}>
              deadline 06:45 · 200 GB raw read once · both branches still read the artifact
            </td>
          </tr>
        </tbody>
      </table>
    </Fig>
  ),
  "exclusive-date-route": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Hai lần chạy riêng, cùng chạy ngày 15/11. Ngày nghiệp vụ quyết định nhánh, ngày chạy thì không. Nhánh không được chọn bị bỏ qua có chủ đích, không phải đầu vào bắt buộc bị lỗi.",
        en: "Two separate runs, both executed on November 15. The business date selects the branch; the run date does not. The unselected branch is skipped on purpose; it is not a failed required input.",
      }}
    >
      <table className="rf-grid">
        <thead>
          <tr>
            <th>Run</th>
            <th>Business date</th>
            <th>calc_v1</th>
            <th>calc_v2</th>
            <th>Publish billing</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>Backfill · run Nov 15</td>
            <td>Nov 14</td>
            <td className="is-good">selected: before Nov 15</td>
            <td>skipped</td>
            <td>one valid output · policy v1 · 100,000 invoices</td>
          </tr>
          <tr>
            <td>Scheduled · run Nov 15</td>
            <td>Nov 15</td>
            <td>skipped</td>
            <td className="is-good">selected: from Nov 15</td>
            <td>one valid output · policy v2 · 100,000 invoices</td>
          </tr>
          <tr>
            <td className="rf-grid-note" colSpan={5}>
              each run publishes its own date; the two dates are never merged into one output
            </td>
          </tr>
        </tbody>
      </table>
    </Fig>
  ),
  "single-run-state": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Số dư tính bằng triệu đồng. Hai lần chạy chồng nhau cùng đọc checkpoint 08 nên lô 10 xóa mất +20 của lô 09. Chạy tuần tự và kiểm tra checkpoint tiền nhiệm trước mỗi lần chuyển trạng thái cho 115.",
        en: "Balance in M VND. Two overlapping runs both read checkpoint 08, so batch 10 erases batch 09's +20. Running in order and checking the predecessor checkpoint before each transition gives 115.",
      }}
    >
      <table className="rf-grid">
        <thead>
          <tr>
            <th>Design</th>
            <th>Batch 09</th>
            <th>Batch 10</th>
            <th>Final</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>Overlapping runs</td>
            <td>reads 08 / 100 → writes 09 / 120 at 10:18</td>
            <td>reads 08 / 100 → writes 10 / 95 at 10:19</td>
            <td className="is-bad">95 · lost update</td>
          </tr>
          <tr>
            <td>Ordered runs</td>
            <td>check predecessor 08 → apply +20 → 09 / 120</td>
            <td>check predecessor 09 → apply −5 → 10 / 115</td>
            <td className="is-good">115</td>
          </tr>
          <tr>
            <td className="rf-grid-note" colSpan={4}>
              each transition is one conditional commit · both runs requested at 10:00
            </td>
          </tr>
        </tbody>
      </table>
    </Fig>
  ),
  "concurrent-day-lanes": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Ba slot, mỗi ngày 20 phút: 12 ngày cần bốn lượt, xong lý tưởng 07:20. Thời gian thực có thể khác và retry kéo dài lịch. Riêng ngày 03/11, hai attempt phải qua khóa ngày và kiểm tra revision; revision 7 cũ hơn bị từ chối.",
        en: "Three slots, 20 minutes per date: twelve dates take four waves, ideally finishing at 07:20. Real durations vary and retries extend the schedule. Within November 3, both attempts pass a day lock and a revision check; the older revision 7 is rejected.",
      }}
    >
      <table className="rf-grid">
        <thead>
          <tr>
            <th>Slot</th>
            <th>06:00–06:20</th>
            <th>06:20–06:40</th>
            <th>06:40–07:00</th>
            <th>07:00–07:20</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>Slot 1</td>
            <td>Nov 01</td>
            <td>Nov 04</td>
            <td>Nov 07</td>
            <td>Nov 10</td>
          </tr>
          <tr>
            <td>Slot 2</td>
            <td>Nov 02</td>
            <td>Nov 05</td>
            <td>Nov 08</td>
            <td>Nov 11</td>
          </tr>
          <tr>
            <td>Slot 3</td>
            <td>Nov 03</td>
            <td>Nov 06</td>
            <td>Nov 09</td>
            <td>Nov 12</td>
          </tr>
          <tr>
            <td className="rf-grid-note" colSpan={5}>
              ideal finish 07:20 · deadline 08:00 · per-day progress, no ordering between dates
            </td>
          </tr>
        </tbody>
      </table>
      <div className="rf-gap" />
      <Stages
        items={[
          {
            label: "Nov 03 · two attempts",
            box: (
              <>
                <code>attempt 7 · revision 7</code>
                <code>attempt 8 · revision 8</code>
              </>
            ),
          },
          {
            label: "Publish",
            box: (
              <>
                <small>day lock</small>
                <small>check revision</small>
              </>
            ),
          },
          {
            label: "Nov 03 output",
            box: (
              <>
                <strong>revision 8 published</strong>
                <small>revision 7 rejected</small>
              </>
            ),
            tone: "is-ok",
          },
        ]}
      />
    </Fig>
  ),
  "security-vertical-split": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Sau khi tách, email và số điện thoại của c17 chỉ còn trong một dòng hồ sơ thay vì lặp trên 240 đơn; xóa hồ sơ vẫn giữ đủ 240 fact. Replay raw cũ cần một bước kiểm tra sổ xóa riêng.",
        en: "After the split, c17's email and phone live in one profile row instead of repeating on 240 orders; deleting the profile keeps all 240 facts. Replaying old raw input needs its own erasure-register check.",
      }}
    >
      <table className="rf-grid">
        <thead>
          <tr>
            <th>Layout</th>
            <th>Where contact details live</th>
            <th>To change for c17</th>
            <th>Orders after removal</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>order_history</td>
            <td>email, phone on every order</td>
            <td className="is-bad">240 rows</td>
            <td>240</td>
          </tr>
          <tr>
            <td>order_fact + customer_private</td>
            <td>one profile row per customer</td>
            <td className="is-good">1 profile row</td>
            <td>240</td>
          </tr>
          <tr>
            <td className="rf-grid-note" colSpan={4}>
              join on a random customer_key, never on email · erasure_registry holds c17
            </td>
          </tr>
        </tbody>
      </table>
      <div className="rf-gap" />
      <Stages
        items={[
          { label: "Old raw", box: <code>c17 · email · phone</code>, tone: "is-risk" },
          { label: "Registry check", box: <code>erasure_registry: c17</code> },
          {
            label: "Profile",
            box: (
              <>
                <strong>blocked</strong>
                <small>fact count unchanged</small>
              </>
            ),
            tone: "is-ok",
          },
        ]}
      />
    </Fig>
  ),
  "security-overwrite-history": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "S11 không còn 18 sự kiện của c42, nhưng S10 còn giữ thì các file cũ vẫn còn. Xóa logic và hủy đã xác minh là hai mốc riêng; phiên bản object S3 là một phạm vi bằng chứng khác.",
        en: "S11 no longer has c42's 18 events, but while S10 is retained the old files remain. Logical removal and verified purge are separate milestones; S3 object versions are separate evidence.",
      }}
    >
      <table className="rf-grid">
        <thead>
          <tr>
            <th>Snapshot</th>
            <th>c42 events (6 days)</th>
            <th>Other events</th>
            <th>Files referenced</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>S10 (retained)</td>
            <td className="is-bad">18 events</td>
            <td>present</td>
            <td>old files</td>
          </tr>
          <tr>
            <td>S11 (current)</td>
            <td className="is-good">none</td>
            <td>present</td>
            <td>new files</td>
          </tr>
        </tbody>
      </table>
      <div className="rf-gap" />
      <Stages
        items={[
          { label: "Logical removal", box: <code>logical_removed</code>, tone: "is-ok" },
          {
            label: "Retire history",
            box: (
              <>
                <small>expire S10</small>
                <small>unreferenced files removed</small>
              </>
            ),
          },
          { label: "Versioned objects", box: <small>old versions checked</small> },
          { label: "Verified purge", box: <code>purged</code>, tone: "is-ok" },
        ]}
      />
    </Fig>
  ),
  "security-access-boundary": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Grant theo cột và policy theo dòng là hai kiểm tra độc lập. Thêm SELECT cấp bảng làm lộ email trên các dòng miền Bắc dù policy dòng vẫn còn hiệu lực.",
        en: "The column grant and the row policy are independent checks. Adding table-level SELECT exposes email on northern rows even though the row policy still holds.",
      }}
    >
      <Stages
        items={[
          { label: "Principal", box: <code>analyst_north</code> },
          {
            label: "Column grant",
            box: (
              <>
                <small>order_id, branch_id, amount</small>
                <small>email denied</small>
              </>
            ),
          },
          {
            label: "Row policy",
            box: (
              <>
                <small>north: 200,000</small>
                <small>central, south excluded</small>
              </>
            ),
          },
          {
            label: "Allowed result",
            box: <strong>200,000 rows · 3 columns</strong>,
            tone: "is-ok",
          },
        ]}
      />
      <p className="rf-branch">
        <span aria-hidden="true">↳</span> broad grant: table-level SELECT → email visible on north
        rows; the row policy still holds
      </p>
    </Fig>
  ),
  "security-encryption-gates": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Với 100 object SSE-KMS, tải về cần cả quyền S3 lẫn kms:Decrypt trên finance-key, nên grant S3 cấp nhầm cho inventory vẫn bị chặn. 300 object SSE-S3 cũ không có cổng thứ hai đó cho tới khi được chuyển.",
        en: "For the 100 SSE-KMS objects a download needs both S3 access and kms:Decrypt on finance-key, so inventory's mistaken S3 grant is still blocked. The 300 older SSE-S3 objects have no such second gate until they are migrated.",
      }}
    >
      <table className="rf-grid">
        <thead>
          <tr>
            <th>Role</th>
            <th>Objects</th>
            <th>Object access (S3)</th>
            <th>kms:Decrypt</th>
            <th>Result</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>Finance</td>
            <td>100 SSE-KMS</td>
            <td>allowed</td>
            <td>allowed</td>
            <td className="is-good">plaintext</td>
          </tr>
          <tr>
            <td>Inventory</td>
            <td>100 SSE-KMS</td>
            <td>allowed by mistake</td>
            <td>denied</td>
            <td className="is-good">blocked</td>
          </tr>
          <tr>
            <td>Inventory</td>
            <td>300 SSE-S3</td>
            <td>allowed by mistake</td>
            <td>not involved</td>
            <td className="is-bad">readable</td>
          </tr>
          <tr>
            <td className="rf-grid-note" colSpan={5}>
              config change at 08:30 applies to new uploads only · the old group still needs
              migration
            </td>
          </tr>
        </tbody>
      </table>
    </Fig>
  ),
  "security-anon-release": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Ngưỡng đếm người chứ không đếm lượt: nhóm A có 25 lượt nhưng chỉ một khách. Đạt 20 khách chỉ là điều kiện để sang bước đánh giá rủi ro, chưa phải được phát hành.",
        en: "The threshold counts people, not visits: group A has 25 visits from one customer. Reaching 20 customers only qualifies a group for disclosure review; it does not release it.",
      }}
    >
      <Stages
        items={[
          { label: "Visit detail", box: <small>80,000 visits · internal only</small> },
          {
            label: "Group statistics",
            box: (
              <>
                <small>store · week · age band</small>
                <small>no identifiers</small>
              </>
            ),
          },
          { label: "Disclosure review", box: <small>linkage · overlap · dominance</small> },
          { label: "Release", box: <strong>approved groups</strong>, tone: "is-ok" },
        ]}
      />
      <div className="rf-gap" />
      <table className="rf-grid">
        <thead>
          <tr>
            <th>Group</th>
            <th>Visits</th>
            <th>Distinct customers</th>
            <th>Decision</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>Group A</td>
            <td>25</td>
            <td>1</td>
            <td className="is-bad">hold</td>
          </tr>
          <tr>
            <td>Group B</td>
            <td>—</td>
            <td>19</td>
            <td className="is-bad">hold</td>
          </tr>
          <tr>
            <td>Group C</td>
            <td>—</td>
            <td>20</td>
            <td>review</td>
          </tr>
        </tbody>
      </table>
    </Fig>
  ),
  "security-token-scope": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Token ổn định trong phạm vi một đối tác, không ổn định giữa các đối tác: c17 là a7 ở A trong cả hai tuần và b9 ở B. Bảng mapping nằm trong vault hạn chế, không bản xuất nào mang customer_id.",
        en: "Tokens are stable within a recipient, not across recipients: c17 is a7 for A in both weeks and b9 for B. The mapping stays in a restricted vault; no export carries customer_id.",
      }}
    >
      <table className="rf-grid">
        <thead>
          <tr>
            <th>Recipient</th>
            <th>Week 1</th>
            <th>Week 2 (retry)</th>
            <th>Linkage</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>Partner A</td>
            <td>
              <code>a7</code>
            </td>
            <td>
              retry looks up <code>a7</code>
            </td>
            <td className="is-good">weeks link within A</td>
          </tr>
          <tr>
            <td>Partner B</td>
            <td>
              <code>b9</code>
            </td>
            <td>
              <code>b9</code>
            </td>
            <td className="is-good">no shared key with A</td>
          </tr>
          <tr>
            <td className="rf-grid-note" colSpan={4}>
              token_map: (partner_id, customer_id) → token · restricted, never exported
            </td>
          </tr>
        </tbody>
      </table>
      <p className="rf-branch">
        <span aria-hidden="true">↳</span> retry mints a new token a8 → c17 is counted as two people
      </p>
    </Fig>
  ),
  "security-secret-rotation": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Lấy giá trị theo tham chiếu và làm mới cache đang chạy là hai trách nhiệm riêng. Cache hai phút cộng với làm mới khi lỗi xác thực đưa job về K2; không làm mới thì tồn đọng tăng tới 10:05.",
        en: "Resolving a reference and refreshing a running cache are separate responsibilities. A two-minute cache plus refresh on authentication failure brings the job to K2; without refresh, backlog grows until 10:05.",
      }}
    >
      <table className="rf-grid">
        <thead>
          <tr>
            <th>Time</th>
            <th>Secret store</th>
            <th>Partner API</th>
            <th>Job cache</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>09:58</td>
            <td>K1 = AWSCURRENT</td>
            <td>K1 active</td>
            <td>K1 fetched</td>
          </tr>
          <tr>
            <td>10:00</td>
            <td>K2 = AWSCURRENT</td>
            <td>K1 revoked · K2 active</td>
            <td className="is-bad">K1 stale → auth error</td>
          </tr>
          <tr>
            <td>10:00+</td>
            <td>—</td>
            <td>—</td>
            <td className="is-good">invalidate → fetch K2 → retry pending events</td>
          </tr>
        </tbody>
      </table>
      <p className="rf-branch">
        <span aria-hidden="true">↳</span> no refresh: K1 kept until restart → backlog at 10:05
      </p>
    </Fig>
  ),
  "security-workload-identity": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Role cung cấp credential tạm thời, nhưng ứng dụng phải xác minh nguồn credential thực sự được dùng: key trong biến môi trường đứng trước role trong chuỗi tìm kiếm nên phải gỡ khi chuyển đổi.",
        en: "The role supplies temporary credentials, but the application must verify which provider is actually used: an environment key sits ahead of the role in the chain, so it is removed during migration.",
      }}
    >
      <Stages
        items={[
          { label: "12 workers", box: <code>boto3</code> },
          {
            label: "Credential chain",
            box: (
              <>
                <small>environment key (old, removed)</small>
                <small>instance role (target)</small>
              </>
            ),
          },
          { label: "Instance role", box: <small>temporary credentials</small> },
          {
            label: "Scoped S3 read",
            box: (
              <>
                <code>curated/metrics/</code>
                <small>other prefixes excluded</small>
              </>
            ),
            tone: "is-ok",
          },
        ]}
      />
      <p className="rf-branch">
        <span aria-hidden="true">↳</span> environment key left in place → the worker keeps the old
        IAM user identity
      </p>
    </Fig>
  ),
  "storage-horizontal-pruning": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Predicate theo ngày trên cột gốc loại 29 nhóm ngày trước khi mở file. 40 GB là dung lượng file ứng viên của ngày được chọn, không phải số byte I/O đo được.",
        en: "A date predicate on the source column rules out 29 day groups before any file is opened. 40 GB is the candidate-file volume of the selected day, not measured I/O.",
      }}
    >
      <Stages
        items={[
          { label: "All days", box: <small>30 × 40 GB = 1,200 GB</small> },
          {
            label: "Date predicate",
            box: <code>event_time in [Nov 15, Nov 16)</code>,
          },
          { label: "Selected day", box: <strong>40 GB candidates</strong>, tone: "is-ok" },
        ]}
      />
      <div className="rf-gap" />
      <table className="rf-grid">
        <thead>
          <tr>
            <th>Day group</th>
            <th>Candidate size</th>
            <th>Planner decision</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>Nov 15</td>
            <td>40 GB</td>
            <td className="is-good">kept, rows filtered</td>
          </tr>
          <tr>
            <td>29 other days</td>
            <td>1,160 GB</td>
            <td>excluded by partition metadata</td>
          </tr>
          <tr>
            <td className="rf-grid-note" colSpan={3}>
              projection, file statistics, compression and delete files change the bytes actually
              read
            </td>
          </tr>
        </tbody>
      </table>
    </Fig>
  ),
  "storage-vertical-columns": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Tách bản ghi rộng thành bảng lõi và bảng chi tiết nối bằng sample_id. Giám sát chỉ đọc khoảng 1 GB lõi; người đọc phải lấy một cặp revision đã xác minh, không lấy bản mới nhất của từng bảng.",
        en: "The wide record splits into a core table and a detail table joined by sample_id. Monitoring reads about 1 GB of core data; readers take a verified revision pair, not the latest version of each table.",
      }}
    >
      <table className="rf-grid">
        <thead>
          <tr>
            <th>Table</th>
            <th>Per row</th>
            <th>10M rows (raw)</th>
            <th>Read by</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>Wide record</td>
            <td>100 B core + 900 B diagnostics</td>
            <td>10 GB</td>
            <td>every query</td>
          </tr>
          <tr>
            <td>Core table</td>
            <td>100 B</td>
            <td>1 GB</td>
            <td className="is-good">monitoring (95%)</td>
          </tr>
          <tr>
            <td>Detail table</td>
            <td>900 B + 8 B key</td>
            <td>9.08 GB</td>
            <td>incidents (5%)</td>
          </tr>
          <tr>
            <td className="rf-grid-note" colSpan={4}>
              join key: <code>sample_id</code> · at most one detail row per sample per revision
            </td>
          </tr>
        </tbody>
      </table>
      <div className="rf-gap" />
      <table className="rf-grid">
        <thead>
          <tr>
            <th>Revision pair (core / detail)</th>
            <th>Reader result</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>4 / 4 · published pointer</td>
            <td className="is-good">matching record</td>
          </tr>
          <tr>
            <td>5 / 4 · latest of each table</td>
            <td className="is-bad">mixed revision record</td>
          </tr>
        </tbody>
      </table>
    </Fig>
  ),
  "storage-bucket-routing": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Transform hash ánh xạ khóa khách hàng vào số bucket hữu hạn. Sau khi đổi từ 32 sang 64 bucket, file cũ giữ spec cũ; reader đúng lập kế hoạch trên cả hai spec rồi vẫn lọc customer_id.",
        en: "The hash transform maps a customer key into a bounded number of buckets. After moving from 32 to 64 buckets, old files keep their old spec; a correct reader plans both specs and still filters customer_id.",
      }}
    >
      <Stages
        items={[
          { label: "Customer key", box: <code>customer_id = …</code> },
          { label: "Hash transform", box: <code>bucket(N, customer_id)</code> },
          {
            label: "Candidate buckets",
            box: <small>one per spec · row filter still applied</small>,
            tone: "is-ok",
          },
        ]}
      />
      <div className="rf-gap" />
      <table className="rf-grid">
        <thead>
          <tr>
            <th>Spec</th>
            <th>Files</th>
            <th>Custom reader</th>
            <th>Iceberg reader</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>Old · 32 buckets</td>
            <td>history</td>
            <td className="is-bad">skipped (opens new path only)</td>
            <td className="is-good">planned</td>
          </tr>
          <tr>
            <td>New · 64 buckets</td>
            <td>new writes</td>
            <td>read</td>
            <td className="is-good">planned</td>
          </tr>
          <tr>
            <td className="rf-grid-note" colSpan={4}>
              balanced estimate: 600 GB / 64 = 9.375 GB per bucket · a hot key stays in one bucket
            </td>
          </tr>
        </tbody>
      </table>
    </Fig>
  ),
  "storage-sort-ranges": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Bộ lọc 10:00–11:00 giao với cả 24 file có khoảng thời gian rộng. Chỉ đổi sort order trong metadata hoặc sort bên trong từng file không đổi bounds; rewrite nhóm file mới thu hẹp khoảng (mô hình lý tưởng).",
        en: "A 10:00–11:00 filter overlaps all 24 files with broad time ranges. A metadata-only sort order change or sorting inside each file leaves the bounds unchanged; rewriting the file group narrows them (ideal layout).",
      }}
    >
      <table className="rf-grid">
        <thead>
          <tr>
            <th>Layout</th>
            <th>Range per file</th>
            <th>Candidates 10:00–11:00</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>Mixed files</td>
            <td>00:00–24:00</td>
            <td className="is-bad">24</td>
          </tr>
          <tr>
            <td>Sort order metadata only</td>
            <td>00:00–24:00 (old files untouched)</td>
            <td className="is-bad">24</td>
          </tr>
          <tr>
            <td>Each file sorted in place</td>
            <td>00:00–24:00 (same rows)</td>
            <td className="is-bad">24</td>
          </tr>
          <tr>
            <td>Rewritten · ideal layout</td>
            <td>one hour each</td>
            <td className="is-good">1</td>
          </tr>
        </tbody>
      </table>
    </Fig>
  ),
  "storage-metadata-bounds": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Bounds chỉ chứng minh một file không thể khớp. Tìm 6.000: F1 bị loại, F2 có thể khớp, F3 thiếu thống kê nên phải giữ; predicate vẫn được áp dụng trên các dòng của file còn lại.",
        en: "Bounds only prove that a file cannot match. Searching for 6,000: F1 is excluded, F2 may match, F3 lacks statistics and is kept; the predicate is still applied to the rows of retained files.",
      }}
    >
      <table className="rf-grid">
        <thead>
          <tr>
            <th>File</th>
            <th>Lower bound</th>
            <th>Upper bound</th>
            <th>Candidate for amount_cents = 6000</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>F1</td>
            <td>100</td>
            <td>2000</td>
            <td>excluded · upper bound below filter</td>
          </tr>
          <tr>
            <td>F2</td>
            <td>5000</td>
            <td>9000</td>
            <td className="is-good">retained · range covers filter</td>
          </tr>
          <tr>
            <td>F3</td>
            <td>unknown</td>
            <td>unknown</td>
            <td className="is-good">retained · no evidence to exclude</td>
          </tr>
        </tbody>
      </table>
      <p className="rf-branch">
        <span aria-hidden="true">↳</span> row filter on F2 and F3 · F2 may still return no rows
      </p>
    </Fig>
  ),
  "storage-materialized-refresh": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Sáu lần refresh mỗi giờ thay 60 lần tính lại. Độ mới tính theo mốc nguồn của bản đã công bố: refresh 08:10 lỗi nên lúc 08:16 kết quả vẫn là mốc 08:00 và đã quá 15 phút.",
        en: "Six refreshes an hour replace 60 recomputations. Freshness follows the source cutoff of the published result: the 08:10 refresh fails, so at 08:16 the result still has the 08:00 cutoff and is past 15 minutes.",
      }}
    >
      <Stages
        items={[
          { label: "Source sales", box: <code>sales</code> },
          { label: "Refresh", box: <small>every 10 min · 40 s full rebuild</small> },
          {
            label: "Materialized result",
            box: <small>60 reads/hour · source cutoff stored</small>,
            tone: "is-ok",
          },
        ]}
      />
      <div className="rf-gap" />
      <table className="rf-grid">
        <thead>
          <tr>
            <th>Time</th>
            <th>Refresh</th>
            <th>Source cutoff served</th>
            <th>Reader status</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>08:00</td>
            <td>succeeds after 40 s</td>
            <td>08:00</td>
            <td className="is-good">fresh</td>
          </tr>
          <tr>
            <td>08:10</td>
            <td className="is-bad">fails</td>
            <td>08:00</td>
            <td>fresh (10 min old)</td>
          </tr>
          <tr>
            <td>08:16</td>
            <td>—</td>
            <td>08:00</td>
            <td className="is-bad">stale · warning shown</td>
          </tr>
          <tr>
            <td>08:20</td>
            <td>succeeds</td>
            <td>08:20 after publish</td>
            <td className="is-good">fresh</td>
          </tr>
        </tbody>
      </table>
    </Fig>
  ),
  "storage-manifest-replay": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Listing lại prefix lúc retry trả 122 file của hai revision; manifest đóng băng giữ đúng 120 file revision 7. Manifest chỉ xác định tập file đầu vào, không chống ghi lặp ở bảng đích.",
        en: "Listing the prefix again at retry returns 122 files from two revisions; the frozen manifest keeps exactly the 120 revision 7 files. The manifest defines input membership only; it does not prevent duplicate writes at the destination.",
      }}
    >
      <table className="rf-grid">
        <thead>
          <tr>
            <th>Retry input</th>
            <th>r7 · 120 files</th>
            <th>r8 · 2 corrections</th>
            <th>Total</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>Prefix listing</td>
            <td>included</td>
            <td className="is-bad">included</td>
            <td className="is-bad">122 · mixed</td>
          </tr>
          <tr>
            <td>Manifest r7</td>
            <td>included · mandatory: true</td>
            <td>not listed</td>
            <td className="is-good">120 · approved set</td>
          </tr>
          <tr>
            <td className="rf-grid-note" colSpan={4}>
              duplicate-load protection: batch ledger committed with the data, outside the manifest
            </td>
          </tr>
        </tbody>
      </table>
    </Fig>
  ),
  "storage-normalized-entities": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Tên cửa hàng lặp trên 12.000 dòng hàng chuyển về một dòng trong stores. Đổi tên chỉ sửa dòng đó; giá giao dịch vẫn nằm ở dòng hàng nên giá danh mục đổi không làm sai doanh thu cũ.",
        en: "The store name repeated on 12,000 order lines moves to one row in stores. A rename touches only that row; the transaction price stays on the line, so a catalog price change does not alter past revenue.",
      }}
    >
      <table className="rf-grid">
        <thead>
          <tr>
            <th>Model</th>
            <th>Where store_name lives</th>
            <th>Rename touches</th>
            <th>Transaction price</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>Repeated store</td>
            <td>every order line</td>
            <td className="is-bad">12,000</td>
            <td>on the line</td>
          </tr>
          <tr>
            <td>Store entity</td>
            <td>
              <code>stores</code> · store_id 17
            </td>
            <td className="is-good">1</td>
            <td className="is-good">
              on <code>order_lines</code>, unchanged
            </td>
          </tr>
          <tr>
            <td className="rf-grid-note" colSpan={4}>
              foreign key: <code>order_lines.store_id</code> → <code>stores.store_id</code> (primary
              key)
            </td>
          </tr>
        </tbody>
      </table>
    </Fig>
  ),
  "storage-denormalized-revisions": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Cửa hàng 17 đổi vùng North → Central. Bản sửa dở 30.000/50.000 dòng không được công bố; người đọc giữ revision cũ nhất quán tới khi đủ 50.000 dòng. Category At Sale không đổi.",
        en: "Store 17 moves from North to Central. A partial update of 30,000 of 50,000 lines is never published; readers keep the old consistent revision until all 50,000 are done. Category At Sale stays unchanged.",
      }}
    >
      <Stages
        items={[
          { label: "Source tables", box: <small>stores · products · categories</small> },
          { label: "Staging", box: <small>rebuild all 50,000 lines of store 17</small> },
          {
            label: "Serving lines",
            box: <code>sales_enriched</code>,
            tone: "is-ok",
          },
        ]}
      />
      <div className="rf-gap" />
      <table className="rf-grid">
        <thead>
          <tr>
            <th>Time</th>
            <th>Store 17 lines</th>
            <th>store_region_current</th>
            <th>Readers see</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>08:00</td>
            <td>region change in stores</td>
            <td>North (published)</td>
            <td className="is-good">consistent, old</td>
          </tr>
          <tr>
            <td>08:10</td>
            <td>partial update 30,000 / 50,000</td>
            <td>North + Central in staging</td>
            <td>not published</td>
          </tr>
          <tr>
            <td>08:20</td>
            <td>published revision 50,000</td>
            <td>Central</td>
            <td className="is-good">consistent, new</td>
          </tr>
          <tr>
            <td className="rf-grid-note" colSpan={4}>
              category_at_sale keeps its value in every revision
            </td>
          </tr>
        </tbody>
      </table>
    </Fig>
  ),
  "dq-awap-gate": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Ứng viên và bản công bố có ranh giới riêng. Kiểm tra đầu vào chờ đủ bốn vùng; kiểm tra đầu ra từ chối S1 vì join nhân 500 đơn. Chỉ S2 đã kiểm tra mới được đưa lên main, trong lúc đó người đọc vẫn thấy S0.",
        en: "The candidate and the published revision have separate boundaries. The input audit waits for all four regions; the output audit rejects S1 because a join duplicated 500 orders. Only the audited S2 reaches main; until then readers keep S0.",
      }}
    >
      <Stages
        items={[
          {
            label: "Expected inputs",
            box: <small>4 regions · 100k orders</small>,
          },
          { label: "Input audit", box: <small>4 manifests complete</small> },
          { label: "Candidate", box: <code>audit_1511</code> },
          { label: "Output audit", box: <small>keys · ledger total</small> },
          { label: "Main", box: <strong>fast_forward to S2</strong>, tone: "is-ok" },
        ]}
      />
      <div className="rf-gap" />
      <table className="rf-grid">
        <thead>
          <tr>
            <th>Snapshot</th>
            <th>Rows</th>
            <th>Distinct order_id</th>
            <th>Verdict</th>
            <th>Readers see</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>Main S0</td>
            <td>—</td>
            <td>—</td>
            <td>previous release</td>
            <td>S0 (dated)</td>
          </tr>
          <tr>
            <td>Candidate S1</td>
            <td>100,500</td>
            <td>100,000</td>
            <td className="is-bad">rejected · join fan-out</td>
            <td>S0</td>
          </tr>
          <tr>
            <td>Candidate S2</td>
            <td>100,000</td>
            <td>100,000</td>
            <td className="is-good">approved · total matches</td>
            <td className="is-good">S2 after publish</td>
          </tr>
        </tbody>
      </table>
    </Fig>
  ),
  "dq-constraints-boundary": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "CHECK NOT VALID kiểm soát mọi lần ghi tiếp theo từ cả ba đường ghi, dù 80 dòng lịch sử chưa được xác thực. Lịch sử chỉ được báo đạt sau khi đối soát và VALIDATE CONSTRAINT thành công.",
        en: "A NOT VALID check guards every subsequent write from all three writers, even though 80 historical rows are not yet validated. History is reported clean only after reconciliation and a successful VALIDATE CONSTRAINT.",
      }}
    >
      <Stages
        items={[
          { label: "Writers", box: <small>App A · App B · Backfill</small> },
          {
            label: "Write gate",
            box: <code>amount IS NOT NULL AND amount &gt;= 0</code>,
          },
          { label: "Valid rows", box: <small>accepted</small>, tone: "is-ok" },
        ]}
      />
      <p className="rf-branch">
        <span aria-hidden="true">↳</span> NULL or negative amount → rejected at write
      </p>
      <div className="rf-gap" />
      <table className="rf-grid">
        <thead>
          <tr>
            <th>Time</th>
            <th>History (80 invalid rows)</th>
            <th>New writes</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>08:05</td>
            <td>check added NOT VALID · not scanned</td>
            <td className="is-good">enforced</td>
          </tr>
          <tr>
            <td>before 11:00</td>
            <td>reconciled against the payment ledger</td>
            <td className="is-good">enforced</td>
          </tr>
          <tr>
            <td>11:00</td>
            <td className="is-good">VALIDATE CONSTRAINT succeeds · validated</td>
            <td className="is-good">enforced</td>
          </tr>
        </tbody>
      </table>
    </Fig>
  ),
  "dq-schema-matrix": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "V3 bỏ default của zone vẫn qua kiểm tra liền kề với V2, nhưng không đọc được V1 còn trong log. Kiểm tra toàn lịch sử (BACKWARD_TRANSITIVE) phát hiện cặp V3 với V1.",
        en: "V3 drops the zone default and still passes the adjacent check against V2, but cannot read the V1 records still in the log. A historical check (BACKWARD_TRANSITIVE) catches the V3–V1 pair.",
      }}
    >
      <table className="rf-grid">
        <thead>
          <tr>
            <th>Reader \ Writer</th>
            <th>V1 · shipment_id</th>
            <th>V2 · + zone</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>Reader V2 · zone default UNKNOWN</td>
            <td className="is-good">yes · default fills zone</td>
            <td className="is-good">yes</td>
          </tr>
          <tr>
            <td>Reader V3 · zone, no default</td>
            <td className="is-bad">no · zone missing</td>
            <td className="is-good">yes</td>
          </tr>
          <tr>
            <td className="rf-grid-note" colSpan={3}>
              BACKWARD (adjacent): V3 checked against V2 only → passes
            </td>
          </tr>
          <tr>
            <td className="rf-grid-note" colSpan={3}>
              BACKWARD_TRANSITIVE (historical): V3 checked against V2 and V1 → rejected
            </td>
          </tr>
        </tbody>
      </table>
    </Fig>
  ),
  "dq-schema-transition": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Mở rộng trước, thu hẹp sau: hai biểu diễn cùng tồn tại tới khi dữ liệu đã đối soát và mọi consumer, replay đã xác nhận. Ngày 30/11 là mốc sớm nhất, không phải bằng chứng.",
        en: "Expand first, contract last: both representations coexist until the data is reconciled and every consumer and replay job has confirmed. November 30 is the earliest date, not evidence.",
      }}
    >
      <table className="rf-grid">
        <thead>
          <tr>
            <th>Phase</th>
            <th>amount_cents</th>
            <th>amount_usd</th>
            <th>Readers</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>Legacy</td>
            <td>authoritative</td>
            <td>—</td>
            <td>cents</td>
          </tr>
          <tr>
            <td>Expand</td>
            <td>authoritative</td>
            <td>added, nullable</td>
            <td>cents</td>
          </tr>
          <tr>
            <td>Dual write</td>
            <td>written</td>
            <td>written, same transaction</td>
            <td>cents</td>
          </tr>
          <tr>
            <td>Backfill · reconcile</td>
            <td>source of UPDATE</td>
            <td>filled where NULL · 4M rows checked</td>
            <td>cents</td>
          </tr>
          <tr>
            <td>Consumer cutover</td>
            <td>kept</td>
            <td>kept</td>
            <td>one consumer at a time</td>
          </tr>
          <tr>
            <td>Retire legacy</td>
            <td className="is-good">dropped only when consumers, replay and rollback confirm</td>
            <td>kept</td>
            <td>USD</td>
          </tr>
        </tbody>
      </table>
      <p className="rf-branch">
        <span aria-hidden="true">↳</span> a writer that updates only amount_cents → the two columns
        disagree
      </p>
    </Fig>
  ),
  "dq-offline-segments": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Tỷ lệ tổng 1,95% dưới ngưỡng 3% che khuất partner ở 20% so với baseline 2%. Observer chạy độc lập sau khi công bố, lưu tử số và mẫu số theo kênh và revision, rồi cảnh báo theo kênh.",
        en: "An overall rate of 1.95%, under the 3% threshold, hides partner at 20% against a 2% baseline. The observer runs independently after publication, stores numerator and denominator per channel and revision, and alerts per channel.",
      }}
    >
      <Stages
        items={[
          { label: "Publish", box: <small>revision 7 · Nov 15</small> },
          { label: "Independent profile", box: <small>02:00 · not a release gate</small> },
          { label: "Channel alert", box: <strong>partner 20%</strong>, tone: "is-risk" },
        ]}
      />
      <div className="rf-gap" />
      <table className="rf-grid">
        <thead>
          <tr>
            <th>Channel</th>
            <th>Rows</th>
            <th>Null zone</th>
            <th>Rate</th>
            <th>Baseline</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>Web</td>
            <td>190,000</td>
            <td>1,900</td>
            <td>1%</td>
            <td>—</td>
          </tr>
          <tr>
            <td>Partner</td>
            <td>10,000</td>
            <td>2,000</td>
            <td className="is-bad">20%</td>
            <td>2%</td>
          </tr>
          <tr>
            <td>Overall</td>
            <td>200,000</td>
            <td>3,900</td>
            <td>1.95%</td>
            <td>alert at 3% · no alert</td>
          </tr>
        </tbody>
      </table>
    </Fig>
  ),
  "dq-online-epoch": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Phép đo gắn sau transform, trước sink, báo theo từng epoch hoàn tất. Metric đi đường riêng tới collector, không chung transaction với sink: bản gửi lại cùng identity không được cộng, metric chưa đến là thiếu quan sát chứ không phải 0%.",
        en: "The measurement sits after the transform and before the sink, reported per completed epoch. Metrics travel separately to the collector, outside the sink's transaction: a resend with the same identity is not added, and a missing metric is an unavailable observation, not 0%.",
      }}
    >
      <Stages
        items={[
          { label: "Transform", box: <code>scans</code> },
          { label: "Observe", box: <code>observe("hub_quality", …)</code> },
          { label: "Existing sink", box: <small>writes continue</small>, tone: "is-ok" },
        ]}
      />
      <p className="rf-branch">
        <span aria-hidden="true">↳</span> query progress → metric collector → alert above 2%
      </p>
      <div className="rf-gap" />
      <table className="rf-grid">
        <thead>
          <tr>
            <th>Batch B42</th>
            <th>Rows</th>
            <th>Null hub_code</th>
            <th>Collector state</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>First delivery</td>
            <td>60,000</td>
            <td>3,000 (5%)</td>
            <td className="is-good">stored · alert sent</td>
          </tr>
          <tr>
            <td>Duplicate delivery</td>
            <td>60,000</td>
            <td>3,000</td>
            <td className="is-good">same identity · not added</td>
          </tr>
          <tr>
            <td>Not received by 10:03</td>
            <td>—</td>
            <td>—</td>
            <td className="is-bad">unknown · missing observation</td>
          </tr>
        </tbody>
      </table>
    </Fig>
  ),
  "obs-flow-progress": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Nguồn vẫn tiến nhưng mốc công bố đứng ở 09:00; lúc 09:08 tuổi mốc là tám phút, vượt ngưỡng hai phút. Metric không còn mẫu là trạng thái riêng: thiếu quan sát, chưa phải bằng chứng đích ngừng.",
        en: "The source keeps advancing while the publish milestone stays at 09:00; at 09:08 it is eight minutes old, past the two-minute threshold. A metric with no samples is a separate state: missing telemetry, not proof that the destination stopped.",
      }}
    >
      <table className="rf-grid">
        <thead>
          <tr>
            <th>Time</th>
            <th>Source progress</th>
            <th>Last publish</th>
            <th>Age vs 2 min interval</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>09:00</td>
            <td>advancing</td>
            <td>09:00</td>
            <td className="is-good">0 min · ok</td>
          </tr>
          <tr>
            <td>09:03</td>
            <td>advancing</td>
            <td>09:00</td>
            <td className="is-bad">3 min · frozen destination</td>
          </tr>
          <tr>
            <td>09:08</td>
            <td>advancing</td>
            <td>09:00</td>
            <td className="is-bad">8 min · frozen destination</td>
          </tr>
          <tr>
            <td className="rf-grid-note" colSpan={4}>
              metric missing (no samples for 2 min) → unknown: check the destination directly
            </td>
          </tr>
        </tbody>
      </table>
    </Fig>
  ),
  "obs-skew-distribution": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Tổng vẫn 100k vì A tăng và D giảm triệt tiêu nhau; so từng vùng với baseline mới thấy A và D lệch 60%. Lệch tải thực thi là tín hiệu riêng: task lớn nhất đọc shuffle gấp chín lần trung vị.",
        en: "The total stays at 100k because A's rise and D's fall cancel out; comparing each region with its baseline shows A and D off by 60%. Execution skew is a separate signal: the largest task reads nine times the median shuffle.",
      }}
    >
      <table className="rf-grid">
        <thead>
          <tr>
            <th>Region</th>
            <th>Baseline</th>
            <th>Observed</th>
            <th>Deviation</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>Region A</td>
            <td>25,000</td>
            <td>40,000</td>
            <td className="is-bad">+60% · investigate</td>
          </tr>
          <tr>
            <td>Region B</td>
            <td>25,000</td>
            <td>25,000</td>
            <td className="is-good">0%</td>
          </tr>
          <tr>
            <td>Region C</td>
            <td>25,000</td>
            <td>25,000</td>
            <td className="is-good">0%</td>
          </tr>
          <tr>
            <td>Region D</td>
            <td>25,000</td>
            <td>10,000</td>
            <td className="is-bad">−60% · investigate</td>
          </tr>
          <tr>
            <td>Total</td>
            <td>100,000</td>
            <td>100,000</td>
            <td>0% · total-only alert stays quiet</td>
          </tr>
        </tbody>
      </table>
      <div className="rf-gap" />
      <table className="rf-grid">
        <thead>
          <tr>
            <th>Spark stage</th>
            <th>Shuffle read</th>
            <th>Next step</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>Median task</td>
            <td>100 MB</td>
            <td>—</td>
          </tr>
          <tr>
            <td>Largest task</td>
            <td className="is-bad">900 MB (9×)</td>
            <td>compare duration, GC, spill and key distribution</td>
          </tr>
        </tbody>
      </table>
    </Fig>
  ),
  "obs-lag-offsets": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Lag là khoảng cách giữa end offset và offset đã commit, tính bằng đơn vị offset chứ không phải giây. P0 giữ khoảng cách 100; P1 tăng từ 3.000 lên 3.500 dù consumer vẫn đang chạy.",
        en: "Lag is the distance between the end offset and the committed offset, in offset units, not seconds. P0 holds a gap of 100; P1 grows from 3,000 to 3,500 even though its consumer is running.",
      }}
    >
      <table className="rf-grid">
        <thead>
          <tr>
            <th>Time</th>
            <th>End offset</th>
            <th>P0 committed</th>
            <th>P0 gap</th>
            <th>P1 committed</th>
            <th>P1 gap</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>09:00</td>
            <td>10,000</td>
            <td>9,900</td>
            <td className="is-good">100</td>
            <td>7,000</td>
            <td>3,000</td>
          </tr>
          <tr>
            <td>09:05</td>
            <td>11,000</td>
            <td>10,900</td>
            <td className="is-good">100</td>
            <td>7,500</td>
            <td className="is-bad">3,500 · growing</td>
          </tr>
          <tr>
            <td className="rf-grid-note" colSpan={6}>
              source +1,000 per 5 min · P1 commits +500 per 5 min · total gap at 09:05 = 3,600
            </td>
          </tr>
        </tbody>
      </table>
    </Fig>
  ),
  "obs-sla-clock": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Xử lý chỉ mất 20 phút nhưng báo cáo trễ năm phút: 35 phút chờ, 20 phút xử lý, 10 phút xác thực và công bố. SLA được đo tại ranh giới người đọc nhìn thấy bản mới, không phải lúc tính toán xong.",
        en: "Processing takes only 20 minutes, yet the report is five minutes late: 35 minutes waiting, 20 computing, 10 validating and publishing. The SLA is measured where readers see the new revision, not where computation ends.",
      }}
    >
      <table className="rf-grid">
        <thead>
          <tr>
            <th>Milestone</th>
            <th>Time</th>
            <th>Segment</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>Scheduled start</td>
            <td>06:00</td>
            <td>—</td>
          </tr>
          <tr>
            <td>Actual start</td>
            <td>06:35</td>
            <td>35 min waiting for resources</td>
          </tr>
          <tr>
            <td>Compute done</td>
            <td>06:55</td>
            <td className="is-good">20 min compute · within 30 min target</td>
          </tr>
          <tr>
            <td>Deadline</td>
            <td>07:00</td>
            <td className="is-bad">no publication yet → miss recorded</td>
          </tr>
          <tr>
            <td>Published</td>
            <td>07:05</td>
            <td className="is-bad">10 min validation and publish · 5 min overdue</td>
          </tr>
        </tbody>
      </table>
    </Fig>
  ),
  "obs-dataset-graph": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Quan hệ dataset đi qua job, định danh bằng namespace và name để không gộp bảng test với production. Nhánh carrier chỉ có quan hệ khai báo, chưa có sự kiện runtime nên được đánh dấu thiếu bằng chứng.",
        en: "Dataset relationships run through jobs and are identified by namespace and name, so test and production tables are not merged. The carrier branch has only a declared relationship and no runtime events, so it is marked as missing evidence.",
      }}
    >
      <Stages
        items={[
          { label: "Raw orders", box: <code>raw.orders_cdc</code> },
          { label: "normalize_orders", box: <small>runtime events</small> },
          { label: "Silver orders", box: <code>prod · silver.orders</code> },
        ]}
      />
      <div className="rf-gap" />
      <Stages
        items={[
          { label: "Carrier API", box: <code>carrier_api</code> },
          {
            label: "sync_shipments",
            box: <small>declared only · no runtime events</small>,
            tone: "is-risk",
          },
          { label: "Silver shipments", box: <code>prod · silver.shipments</code> },
        ]}
      />
      <div className="rf-gap" />
      <Stages
        items={[
          { label: "Build summary", box: <small>reads both silver tables</small> },
          { label: "Gold summary", box: <code>gold.delivery_summary</code> },
          {
            label: "Dashboards",
            box: <small>revision 42 · registered consumers</small>,
            tone: "is-ok",
          },
        ]}
      />
      <p className="rf-branch">
        <span aria-hidden="true">↳</span> test · silver.shipments is a different dataset (other
        namespace), never an input here
      </p>
    </Fig>
  ),
  "obs-field-row-lineage": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Lineage theo cột cho biết amount và rate tạo giá trị trực tiếp, status ảnh hưởng gián tiếp qua bộ lọc. Bằng chứng theo dòng của revision 42 mới giải thích được con số 180 = L1 100 + L2 80.",
        en: "Column lineage shows that amount and rate derive the value directly while status influences it indirectly through the filter. Row evidence for revision 42 is what explains 180 = L1 100 + L2 80.",
      }}
    >
      <table className="rf-grid">
        <thead>
          <tr>
            <th>Input field</th>
            <th>Relationship to net_revenue</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>
              <code>order_lines.amount</code>
            </td>
            <td className="is-good">direct input</td>
          </tr>
          <tr>
            <td>
              <code>fx_rates.rate</code>
            </td>
            <td className="is-good">direct input</td>
          </tr>
          <tr>
            <td>
              <code>order_lines.status</code>
            </td>
            <td>indirect · filter status = PAID</td>
          </tr>
        </tbody>
      </table>
      <div className="rf-gap" />
      <table className="rf-grid">
        <thead>
          <tr>
            <th>Output (S1, revision 42)</th>
            <th>Line</th>
            <th>amount × rate</th>
            <th>Contribution</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>net_revenue = 180</td>
            <td>Line L1</td>
            <td>100 × 1</td>
            <td>100</td>
          </tr>
          <tr>
            <td>net_revenue = 180</td>
            <td>Line L2</td>
            <td>80 × 1</td>
            <td>80</td>
          </tr>
          <tr>
            <td className="rf-grid-note" colSpan={4}>
              kept per revision with source and rule versions · revision 43 does not overwrite it
            </td>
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

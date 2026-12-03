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
};

/** The figure a reading names, or nothing for a name that does not exist. */
export function ReadingFigure({ name, n }: { name: string; n: number }) {
  const render = FIGURES[name];
  return render ? <>{render({ n })}</> : null;
}

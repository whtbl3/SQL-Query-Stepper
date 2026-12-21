import type { ReactNode } from "react";
import { useContentLang } from "../../content/lang";
import { Figure } from "./figures";

/** Platform (pl-*) and Cases (cs-*) reading figures (2026-12-05). Each follows the teaching
 *  order of the source named in specs/067-system-interview/incoming/<unit>/<unit>-figures.md. */

type Caption = { vi: string; en: string };
type Tone = "ok" | "bad" | "warn" | "mute" | "hot";

function Fig({ n, caption, children }: { n: number; caption: Caption; children: ReactNode }) {
  const [lang] = useContentLang();
  return (
    <Figure n={n} lang={lang} caption={lang === "vi" ? caption.vi : caption.en}>
      <div className="rf-k">{children}</div>
    </Figure>
  );
}

function Sec({ title, children }: { title: string; children: ReactNode }) {
  return (
    <section>
      <strong className="rf-k-title">{title}</strong>
      {children}
    </section>
  );
}

type Cell = string | { v: string; t: Tone | "strike" };
const cv = (c: Cell) => (typeof c === "string" ? c : c.v);

/** A data table; `keys` underlines key columns. */
function T({
  cap,
  head,
  rows,
  keys = [],
}: {
  cap?: string;
  head: string[];
  rows: Cell[][];
  keys?: number[];
}) {
  return (
    <table className="rf-grid rf-k-table">
      {cap && <caption>{cap}</caption>}
      <thead>
        <tr>
          {head.map((h, i) => (
            <th key={h} scope="col" className={keys.includes(i) ? "is-key" : undefined}>
              {h}
            </th>
          ))}
        </tr>
      </thead>
      <tbody>
        {rows.map((r) => (
          <tr key={r.map(cv).join("|")}>
            {r.map((c, j) => (
              <td
                // biome-ignore lint/suspicious/noArrayIndexKey: fixed cells
                key={j}
                className={typeof c === "string" ? undefined : `is-${c.t}`}
              >
                {cv(c)}
              </td>
            ))}
          </tr>
        ))}
      </tbody>
    </table>
  );
}

/** A box in an HTML flow. */
function N({ children, t }: { children: ReactNode; t?: Tone }) {
  return <div className={`rf-k-node${t ? ` is-${t}` : ""}`}>{children}</div>;
}

/** Items left to right joined by drawn arrows. */
function Flow({ items, k }: { items: ReactNode[]; k: string }) {
  return (
    <div className="rf-k-flow">
      {items.map((it, i) => (
        // biome-ignore lint/suspicious/noArrayIndexKey: fixed order, never reordered
        <div key={`${k}-${i}`} className="rf-k-flow-item">
          {i > 0 && <span className="rf-k-arrow" aria-hidden="true" />}
          {it}
        </div>
      ))}
    </div>
  );
}

const Down = () => <span className="rf-k-down" aria-hidden="true" />;

function Svg({
  h,
  title,
  id,
  children,
}: {
  h: number;
  title: string;
  id: string;
  children: ReactNode;
}) {
  return (
    <svg className="rf-k-svg" viewBox={`0 0 660 ${h}`} role="img">
      <title>{title}</title>
      <defs>
        <marker
          id={id}
          viewBox="0 0 8 8"
          refX="7"
          refY="4"
          orient="auto"
          markerWidth="5"
          markerHeight="5"
        >
          <path d="M0 0L8 4L0 8Z" fill="currentColor" />
        </marker>
      </defs>
      {children}
    </svg>
  );
}

function Box({
  x,
  y,
  w,
  h,
  t,
  lines,
  mono,
}: {
  x: number;
  y: number;
  w: number;
  h: number;
  t?: Tone;
  lines: string[];
  mono?: boolean;
}) {
  const top = y + h / 2 - ((lines.length - 1) * 15) / 2 + 4;
  return (
    <g>
      <rect x={x} y={y} width={w} height={h} rx="4" className={`rf-k-box is-${t ?? "plain"}`} />
      {lines.map((l, i) => (
        <text
          key={l}
          x={x + w / 2}
          y={top + i * 15}
          textAnchor="middle"
          className={`${mono ? "rf-k-mono" : ""}${i > 0 ? " rf-k-sub" : ""}`}
        >
          {l}
        </text>
      ))}
    </g>
  );
}

function Ln({ d, m, dash, t }: { d: string; m?: string; dash?: boolean; t?: Tone }) {
  return (
    <path
      d={d}
      className={`rf-k-wire${dash ? " is-dash" : ""}${t ? ` is-${t}` : ""}`}
      markerEnd={m ? `url(#${m})` : undefined}
    />
  );
}

function Tx({
  x,
  y,
  a = "start",
  t,
  s,
  mono,
  children,
}: {
  x: number;
  y: number;
  a?: "start" | "middle" | "end";
  t?: Tone;
  s?: boolean;
  mono?: boolean;
  children: ReactNode;
}) {
  const cls = [t ? `is-${t}` : "", s ? "rf-k-sub" : "", mono ? "rf-k-mono" : ""]
    .filter(Boolean)
    .join(" ");
  return (
    <text x={x} y={y} textAnchor={a} className={cls || undefined}>
      {children}
    </text>
  );
}

const Hl = ({ t, children }: { t: Tone; children: ReactNode }) => (
  <span className={`rf-k-hl is-${t}`}>{children}</span>
);

/** 10 daily partitions × 8 columns for the BigQuery scan grids. */
const BQ_CELLS = Array.from({ length: 80 }, (_, i) => ({
  id: `r${Math.floor(i / 8)}c${i % 8}`,
  r: Math.floor(i / 8),
  c: i % 8,
}));

export const PL_CS_FIGURES: Record<string, (props: { n: number }) => ReactNode> = {
  /* ------------------------------------------------------------------ platform */
  "pl-environments": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Chạy thường thì model sửa tìm model cha trong schema dev đang trống; chạy với defer thì đọc model cha từ production, nên sửa 2 model chỉ build 2 model.",
        en: "A plain run looks for the parent in the empty dev schema; a deferred run reads it from production, so editing 2 models builds 2.",
      }}
    >
      <Sec title="Targets">
        <Svg h={160} id="pl-env-a" title="profiles.yml targets point to two schemas.">
          <rect x="0" y="6" width="300" height="146" rx="5" className="rf-k-box is-plain" />
          <Tx x={12} y={28} mono>
            profiles.yml
          </Tx>
          <Tx x={12} y={48} mono>
            shop:
          </Tx>
          <Tx x={26} y={64} mono>
            target: dev
          </Tx>
          <Tx x={26} y={80} mono>
            outputs:
          </Tx>
          <Tx x={40} y={96} mono>
            dev:
          </Tx>
          <Tx x={54} y={112} mono t="hot">
            schema: dbt_lan
          </Tx>
          <Tx x={40} y={128} mono>
            prod:
          </Tx>
          <Tx x={54} y={144} mono t="hot">
            schema: analytics
          </Tx>
          <Ln d="M180 108 C 290 108, 300 52, 396 52" m="pl-env-a" />
          <Ln d="M196 140 C 300 140, 300 118, 396 118" m="pl-env-a" />
          <Box x={400} y={30} w={258} h={44} lines={["dbt_lan", "Lan's laptop · target dev"]} />
          <Box
            x={400}
            y={92}
            w={258}
            h={58}
            t="ok"
            lines={[
              "analytics",
              "deploy job only · target prod",
              "prod credentials live only here",
            ]}
          />
        </Svg>
      </Sec>
      <Sec title="Standard run">
        <Flow
          k="pl-env-b"
          items={[
            <N key="a">stg_orders</N>,
            <N key="b" t="hot">
              fct_orders · edited
            </N>,
          ]}
        />
        <pre>
          <code>$ dbt run --select fct_orders</code>
        </pre>
        <pre>
          <code>
            {"-- compiled\ncreate view dbt_lan.fct_orders as\nselect … from "}
            <Hl t="bad">dbt_lan.stg_orders</Hl>
          </code>
        </pre>
        <small className="is-bad">
          stg_orders was never built in dev → relation does not exist
        </small>
      </Sec>
      <Sec title="Deferred run">
        <pre>
          <code>$ dbt run --select fct_orders --defer --state prod-artifacts/</code>
        </pre>
        <pre>
          <code>
            {"-- compiled\ncreate view dbt_lan.fct_orders as\nselect … from "}
            <Hl t="ok">analytics.stg_orders</Hl>
          </code>
        </pre>
        <Svg h={120} id="pl-env-c" title="The edited model in dev reads its parent from prod.">
          <rect x="0" y="8" width="250" height="104" rx="5" className="rf-k-box is-plain" />
          <Tx x={12} y={28} s>
            schema dbt_lan
          </Tx>
          <Box x={20} y={46} w={210} h={36} t="hot" lines={["fct_orders · built"]} />
          <rect x="380" y="8" width="280" height="104" rx="5" className="rf-k-box is-plain" />
          <Tx x={392} y={28} s>
            schema analytics
          </Tx>
          <Box x={396} y={40} w={118} h={30} t="ok" lines={["stg_orders"]} />
          <Box x={526} y={40} w={122} h={30} t="mute" lines={["stg_customers"]} />
          <Box x={396} y={76} w={118} h={28} t="mute" lines={["fct_orders"]} />
          <Box x={526} y={76} w={122} h={28} t="mute" lines={["dim_customer"]} />
          <Ln d="M232 60 H392" m="pl-env-c" dash />
          <Tx x={312} y={82} a="middle" s>
            unchanged parent
          </Tx>
          <Tx x={312} y={97} a="middle" s>
            read from prod
          </Tx>
        </Svg>
        <small>300 models in the project; edit 2, build 2.</small>
        <small>Staging: a zero-copy clone of prod, refreshed nightly.</small>
      </Sec>
    </Fig>
  ),

  "pl-slim-ci": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "PR chỉ build model bị sửa và các model phía sau trong schema tạm; test unique bắt lỗi nhân dòng và chặn merge.",
        en: "The pull request builds only the edited model and its children in a temporary schema; the unique test catches the doubled rows and blocks the merge.",
      }}
    >
      <Sec title="1 · Pull request opened">
        <div className="rf-k-card">
          <b>PR #123 · fct_orders: join payments</b>
          <pre>
            <code>
              <Hl t="ok">+ left join payments p on p.order_id = o.order_id</Hl>
            </code>
          </pre>
          <small>PR number and schema pr_123 · illustrative</small>
        </div>
      </Sec>
      <Sec title="2 · Select what changed: state:modified+">
        <Svg h={200} id="pl-ci-dag" title="Nine models; one modified, two downstream built.">
          <Ln d="M150 26 C 200 26, 205 48, 251 48" m="pl-ci-dag" />
          <Ln d="M150 71 C 200 71, 205 48, 251 48" m="pl-ci-dag" />
          <Ln d="M150 116 H251" m="pl-ci-dag" />
          <Ln d="M150 161 H251" m="pl-ci-dag" />
          <Ln d="M405 48 C 455 48, 460 56, 506 56" m="pl-ci-dag" />
          <Ln d="M405 48 C 460 48, 455 136, 506 136" m="pl-ci-dag" />
          <Ln d="M405 116 C 455 116, 460 56, 506 56" m="pl-ci-dag" />
          <Ln d="M405 161 C 455 161, 460 136, 506 136" m="pl-ci-dag" />
          <Box x={0} y={10} w={150} h={32} t="mute" lines={["stg_orders"]} />
          <Box x={0} y={55} w={150} h={32} t="mute" lines={["stg_payments"]} />
          <Box x={0} y={100} w={150} h={32} t="mute" lines={["stg_customers"]} />
          <Box x={0} y={145} w={150} h={32} t="mute" lines={["stg_products"]} />
          <Box x={255} y={32} w={150} h={32} t="hot" lines={["fct_orders"]} />
          <Box x={255} y={100} w={150} h={32} t="mute" lines={["dim_customer"]} />
          <Box x={255} y={145} w={150} h={32} t="mute" lines={["dim_product"]} />
          <Box x={510} y={40} w={150} h={32} t="ok" lines={["rpt_revenue"]} />
          <Box x={510} y={120} w={150} h={32} t="ok" lines={["rpt_returns"]} />
        </Svg>
        <div className="rf-k-legend">
          <span className="is-hot">modified</span>
          <span className="is-ok">built (+ downstream)</span>
          <span className="is-mute">read from prod (defer)</span>
        </div>
        <small>Compared with the production manifest.</small>
      </Sec>
      <Sec title="3 · Build and test in a temporary schema">
        <div className="rf-k-pair">
          <div className="rf-k-card">
            <b>schema pr_123</b>
            <code>fct_orders</code>
            <code>rpt_revenue</code>
            <code>rpt_returns</code>
          </div>
          <div className="rf-k-stack">
            <T
              cap="test unique(order_id) · failed"
              head={["order_id", "payment"]}
              rows={[
                [
                  { v: "1001", t: "bad" },
                  { v: "payment 1", t: "bad" },
                ],
                [
                  { v: "1001", t: "bad" },
                  { v: "payment 2", t: "bad" },
                ],
              ]}
            />
            <small>Order paid twice → two rows · illustrative</small>
          </div>
        </div>
      </Sec>
      <Sec title="4 · Status back on the pull request">
        <div className="rf-k-card">
          <span className="rf-k-pill is-bad">✗ CI failed: unique(order_id)</span>
          <div className="rf-k-row">
            <span className="rf-k-pill is-mute">Merge</span>
            <small>Required check: merge blocked</small>
          </div>
        </div>
        <small>Without CI: found when accounting asked why revenue rose 4%.</small>
      </Sec>
    </Fig>
  ),

  "pl-terraform-flow": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Viết thay đổi trong Git, plan cho người duyệt xem trước, apply đổi tài nguyên và ghi vào state chung có khóa; thứ tạo tay thì Terraform không biết.",
        en: "Write the change in Git, let reviewers read the plan, apply changes the resource and the shared locked state; anything made by hand is invisible to Terraform.",
      }}
    >
      <div className="rf-k-tf">
        <div className="rf-k-tf-step" style={{ gridRow: 1 }}>
          <strong className="rf-k-title">1 · Write</strong>
          <pre>
            <code>
              {
                'resource "snowflake_warehouse" "transform" {\n  name           = "TRANSFORM_WH"\n  warehouse_size = "SMALL"\n'
              }
              <Hl t="hot">{"  auto_suspend   = 60"}</Hl>
              {"\n}"}
            </code>
          </pre>
          <small>Changed in a pull request.</small>
        </div>
        <div className="rf-k-tf-down" style={{ gridRow: 2 }}>
          <Down />
        </div>
        <div className="rf-k-tf-step" style={{ gridRow: 3 }}>
          <strong className="rf-k-title">2 · Plan</strong>
          <pre>
            <code>
              {
                "~ snowflake_warehouse.transform\n    auto_suspend: 600 → 60\nPlan: 0 to add, 1 to change, 0 to destroy."
              }
            </code>
          </pre>
          <small>Reviewers read this before apply · 600 illustrative.</small>
          <small>Refreshed against the real resources first.</small>
        </div>
        <div className="rf-k-tf-conn" style={{ gridRow: 3 }}>
          <span className="rf-k-arrow is-left" aria-hidden="true" />
          <small>reads</small>
        </div>
        <div className="rf-k-node rf-k-tf-state is-ok" style={{ gridRow: "3 / 6" }}>
          <b>remote state</b>
          <span>shared · locked</span>
          <small>One operation at a time. A local terraform.tfstate breaks team use.</small>
        </div>
        <div className="rf-k-tf-down" style={{ gridRow: 4 }}>
          <Down />
        </div>
        <div className="rf-k-tf-step" style={{ gridRow: 5 }}>
          <strong className="rf-k-title">3 · Apply</strong>
          <div className="rf-k-node is-ok">
            <code>TRANSFORM_WH</code>
            <span>auto_suspend = 60</span>
          </div>
        </div>
        <div className="rf-k-tf-conn" style={{ gridRow: 5 }}>
          <span className="rf-k-arrow" aria-hidden="true" />
          <small>writes</small>
        </div>
      </div>
      <div className="rf-k-node is-bad rf-k-aside">
        <code>TEST_BIG (created by hand)</code>
        <small>
          Not in config or state: Terraform does not know it exists. It ran for 3 weeks.
        </small>
      </div>
    </Fig>
  ),

  "pl-billing-models": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Trả theo thời gian chạy thì tắt khi rảnh; trả theo byte quét thì chọn ít cột, lọc partition và đặt giới hạn byte, vì LIMIT không làm rẻ hơn.",
        en: "Paying for run time: suspend when idle. Paying for bytes: select fewer columns, filter partitions, cap bytes billed, because LIMIT does not make it cheaper.",
      }}
    >
      <Sec title="Billed by run time (Snowflake)">
        <T
          cap="Each start: 60-second minimum, then per second · run lengths illustrative"
          head={["warehouse ran", "billed"]}
          rows={[
            ["20 s", { v: "60 s (minimum)", t: "warn" }],
            ["61 s", "61 s"],
            ["10 min", "600 s"],
          ]}
        />
        <Svg h={118} id="pl-bill-night" title="One night: an idle warehouse versus auto-suspend.">
          <Tx x={0} y={14} s>
            TEST_WH · no auto-suspend
          </Tx>
          <rect x="0" y="20" width="660" height="18" rx="3" className="rf-k-box is-bad" />
          <Tx x={330} y={33} a="middle">
            idle but billed all night
          </Tx>
          <Tx x={0} y={58} s>
            TRANSFORM_WH · auto_suspend = 60 · auto-resume on query
          </Tx>
          <rect x="66" y="64" width="20" height="18" rx="3" className="rf-k-box is-ok" />
          <rect x="264" y="64" width="46" height="18" rx="3" className="rf-k-box is-ok" />
          <rect x="495" y="64" width="16" height="18" rx="3" className="rf-k-box is-ok" />
          <Ln d="M0 96 H656" m="pl-bill-night" />
          <Tx x={0} y={112} s>
            22:00
          </Tx>
          <Tx x={264} y={112} a="middle" s>
            02:00
          </Tx>
          <Tx x={528} y={112} a="middle" s>
            06:00
          </Tx>
          <Tx x={656} y={112} a="end" s>
            08:00
          </Tx>
        </Svg>
        <small>Resource monitor: suspends the warehouse at the credit limit.</small>
      </Sec>
      <Sec title="Billed by bytes scanned (BigQuery on-demand)">
        <Svg h={232} id="pl-bill-bq" title="Columns and partitions each query scans.">
          <Tx x={0} y={14} mono>
            SELECT * FROM events LIMIT 100
          </Tx>
          <Tx x={360} y={14} mono>
            SELECT order_id, amount FROM events
          </Tx>
          <Tx x={360} y={30} mono>
            WHERE event_date = '2026-01-15'
          </Tx>
          {BQ_CELLS.map((g) => (
            <rect
              key={`a-${g.id}`}
              x={g.c * 37}
              y={44 + g.r * 12}
              width="35"
              height="10"
              className="rf-k-cell is-bad"
            />
          ))}
          {BQ_CELLS.map((g) => (
            <rect
              key={`b-${g.id}`}
              x={360 + g.c * 37}
              y={44 + g.r * 12}
              width="35"
              height="10"
              className={`rf-k-cell ${g.r === 5 && (g.c === 3 || g.c === 4) ? "is-ok" : "is-empty"}`}
            />
          ))}
          <Tx x={0} y={180} s>
            8 columns × daily partitions (2 years)
          </Tx>
          <Tx x={0} y={200} t="bad">
            dry run: 1.2 TB · illustrative
          </Tx>
          <Tx x={0} y={218} s>
            LIMIT does not reduce bytes read
          </Tx>
          <Tx x={360} y={180} s>
            2 columns in 1 partition
          </Tx>
          <Tx x={360} y={200} t="ok">
            dry run: 3 GB · illustrative
          </Tx>
        </Svg>
        <div className="rf-k-node is-ok">
          <code>SELECT * … with maximum bytes billed = 100 GB</code>
          <span>fails before running, no charge</span>
        </div>
        <small>
          January bill ×3: an idle test warehouse, a dashboard refreshing every 5 minutes all night,
          SELECT * with LIMIT.
        </small>
      </Sec>
    </Fig>
  ),

  "pl-storage-lifecycle": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Mỗi prefix một rule: file tạm xóa sau 7 ngày, raw xuống lớp lưu trữ sau 30 ngày, Parquet cũ hơn 1 năm sang Standard-IA.",
        en: "One rule per prefix: temp files expire after 7 days, raw moves to archive after 30, Parquet older than a year moves to Standard-IA.",
      }}
    >
      <Sec title="Three lifecycle rules">
        <div className="rf-k-three">
          {[
            ["_tmp/", "—", "7 days"],
            ["raw/", "30 days → Glacier Deep Archive", "after the agreed retention"],
            ["clean/", "365 days → Standard-IA", "—"],
          ].map(([p, tr, ex]) => (
            <div key={p} className="rf-k-card">
              <code>Filter: {p}</code>
              <span className="rf-k-field">
                <small>Transition</small>
                <span>{tr}</span>
              </span>
              <span className="rf-k-field">
                <small>Expiration</small>
                <span>{ex}</span>
              </span>
            </div>
          ))}
        </div>
        <small>
          Archive class name illustrative; the reading says "a long-term archive class".
        </small>
      </Sec>
      <Sec title="Where an object sits over time">
        <Svg h={150} id="pl-life" title="Storage class of each prefix by object age.">
          <Tx x={0} y={33} mono>
            _tmp/
          </Tx>
          <rect x="140" y="18" width="90" height="22" rx="3" className="rf-k-box is-plain" />
          <Tx x={185} y={33} a="middle" s>
            Standard
          </Tx>
          <path d="M236 22 L250 36 M250 22 L236 36" className="rf-k-wire is-bad" />
          <Tx x={258} y={33} t="bad" s>
            deleted at day 7
          </Tx>
          <Tx x={0} y={73} mono>
            raw/
          </Tx>
          <rect x="140" y="58" width="200" height="22" rx="3" className="rf-k-box is-plain" />
          <Tx x={240} y={73} a="middle" s>
            Standard
          </Tx>
          <rect x="342" y="58" width="316" height="22" rx="3" className="rf-k-box is-mute" />
          <Tx x={500} y={73} a="middle" s>
            Deep Archive · retrieval takes hours
          </Tx>
          <Tx x={0} y={113} mono>
            clean/
          </Tx>
          <rect x="140" y="98" width="420" height="22" rx="3" className="rf-k-box is-plain" />
          <Tx x={350} y={113} a="middle" s>
            Standard
          </Tx>
          <rect x="562" y="98" width="96" height="22" rx="3" className="rf-k-box is-ok" />
          <Tx x={610} y={113} a="middle" s>
            Standard-IA
          </Tx>
          <Ln d="M140 132 H656" m="pl-life" />
          <Tx x={140} y={147} s>
            day 0
          </Tx>
          <Tx x={230} y={147} a="middle" s>
            7
          </Tx>
          <Tx x={341} y={147} a="middle" s>
            30
          </Tx>
          <Tx x={561} y={147} a="middle" s>
            365
          </Tx>
        </Svg>
      </Sec>
      <Sec title="Warehouse tables keep old versions too">
        <div className="rf-k-versions">
          <span className="is-v4" />
          <span className="is-v3" />
          <span className="is-v2" />
          <span className="is-v1">dim_customer · overwritten every night</span>
        </div>
        <small>Time Travel 90 days → up to 90 old copies kept; the default is 1 day.</small>
        <small>After 3 years: over 70% of the lake was raw data nobody read.</small>
      </Sec>
    </Fig>
  ),

  /* --------------------------------------------------------------------- cases */
  "cs-order-pipeline": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Mỗi run đọc đúng cửa sổ updated_at của nó, merge theo order_id nên đơn 1042 chỉ còn một dòng, và test phải qua thì dashboard mới thấy bản mới.",
        en: "Each run reads its own updated_at window, a merge on order_id keeps order 1042 as one row, and the dashboard sees a new version only after the tests pass.",
      }}
    >
      <Sec title="One window per run">
        <Svg h={112} id="cs-op-axis" title="Hourly runs with contiguous data intervals.">
          <Tx x={0} y={14} s>
            orders · 20M rows · index on updated_at
          </Tx>
          {[
            [200, "run 13:00–14:00", "plain"],
            [350, "run 14:00–15:00", "hot"],
            [500, "run 15:00–16:00", "plain"],
          ].map(([x, l, t]) => (
            <g key={l as string}>
              <rect
                x={(x as number) - 14}
                y="28"
                width="14"
                height="26"
                className="rf-k-box is-warn"
              />
              <Box x={x as number} y={28} w={150} h={26} t={t as Tone} lines={[l as string]} />
            </g>
          ))}
          <Tx x={186} y={70} t="warn" s>
            small overlap: late commits
          </Tx>
          <Ln d="M40 84 H656" m="cs-op-axis" />
          {["12:00", "13:00", "14:00", "15:00", "16:00"].map((h, i) => (
            <Tx key={h} x={50 + i * 150} y={102} a={i === 4 ? "end" : "middle"} s>
              {h}
            </Tx>
          ))}
        </Svg>
        <pre>
          <code>
            {"WHERE updated_at >= data_interval_start\n  AND updated_at <  data_interval_end"}
          </code>
        </pre>
        <small>Never now(); re-running 14:00 pulls 14:00 again.</small>
        <small>CronDataIntervalTimetable: start &lt; end.</small>
      </Sec>
      <Sec title="Order 1042 across two runs">
        <T
          cap="Source rows seen by each run · times illustrative"
          head={["run", "order_id", "status", "updated_at"]}
          rows={[
            ["14:00", "1042", "placed", "14:20"],
            ["20 days later", "1042", "returned", "day 20 · 10:05"],
          ]}
        />
        <div className="rf-k-pair">
          <div className="rf-k-stack">
            <T
              cap="merge on order_id"
              head={["order_id", "status"]}
              keys={[0]}
              rows={[
                [
                  { v: "1042", t: "ok" },
                  { v: "returned", t: "ok" },
                ],
              ]}
            />
            <small>Updated in place.</small>
          </div>
          <div className="rf-k-stack">
            <T
              cap="append (INSERT)"
              head={["order_id", "status"]}
              rows={[
                [
                  { v: "1042", t: "bad" },
                  { v: "placed", t: "bad" },
                ],
                [
                  { v: "1042", t: "bad" },
                  { v: "returned", t: "bad" },
                ],
              ]}
            />
            <small>Returned order still counted.</small>
          </div>
        </div>
      </Sec>
      <Sec title="Test, then publish">
        <Flow
          k="cs-op-gate"
          items={[
            <N key="a">fct_orders · new version</N>,
            <N key="b" t="warn">
              <code>unique(order_id)</code>
              <code>not_null(order_id)</code>
              <code>accepted_values(status)</code>
              <code>relationships(dim_customer)</code>
            </N>,
            <N key="c" t="ok">
              dashboard
            </N>,
          ]}
        />
        <div className="rf-k-node is-bad">
          fail → not published; dashboard keeps the previous hour
        </div>
        <small>Source freshness: warn after 2 h, error after 3 h.</small>
      </Sec>
    </Fig>
  ),

  "cs-clickstream": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Sự kiện được xếp theo event time, bản gửi lại bị bỏ theo event_id, khoảng lặng hơn 30 phút cắt session; trễ quá watermark 2 giờ thì vào bảng riêng để batch tính lại.",
        en: "Events are placed by event time, resends are dropped by event_id, a gap over 30 minutes splits the session; anything past the 2-hour watermark goes to a table the nightly batch recomputes.",
      }}
    >
      <Sec title="The path">
        <Flow
          k="cs-cl-path"
          items={[
            <N key="a">web / app</N>,
            <N key="b">collector</N>,
            <N key="c">
              Kafka web_events
              <small>key: user_id</small>
            </N>,
            <N key="d">Spark Structured Streaming</N>,
            <N key="e">Iceberg sessions</N>,
          ]}
        />
        <small>Same user → same partition, read in order · ≈ 3,000 events/s at peak.</small>
      </Sec>
      <Sec title="One user's events on event time">
        <Svg
          h={150}
          id="cs-cl-time"
          title="One user's events, a duplicate, a late arrival and two sessions."
        >
          <Tx x={40} y={18} s>
            resent, same event_id → dropped
          </Tx>
          <path d="M60 22 L58 62" className="rf-k-wire is-thin" />
          <Tx x={116} y={40} s>
            arrived 11:00, still placed at 09:12
          </Tx>
          <path d="M114 44 L105 63" className="rf-k-wire is-thin" />
          <circle cx="20" cy="70" r="5" className="rf-k-dot" />
          <circle cx="55" cy="70" r="5" className="rf-k-dot" />
          <circle cx="60" cy="65" r="5" className="rf-k-dot is-mute" />
          <circle cx="104" cy="70" r="5" className="rf-k-dot is-warn" />
          <circle cx="405" cy="70" r="5" className="rf-k-dot" />
          <circle cx="454" cy="70" r="5" className="rf-k-dot" />
          <path d="M112 70 H397" className="rf-k-wire is-dash" />
          <Tx x={255} y={63} a="middle" s>
            gap &gt; 30 min
          </Tx>
          <path d="M20 88 V94 H314 V88" className="rf-k-wire is-ok" />
          <Tx x={167} y={108} a="middle" t="ok" s>
            session 1 · closes 09:42
          </Tx>
          <path d="M405 88 V94 H654 V88" className="rf-k-wire is-ok" />
          <Tx x={530} y={108} a="middle" t="ok" s>
            session 2
          </Tx>
          <Ln d="M10 122 H656" m="cs-cl-time" />
          {["09:00", "09:30", "10:00", "10:30"].map((h, i) => (
            <Tx key={h} x={20 + i * 210} y={140} a={i === 3 ? "end" : "middle"} s>
              {h}
            </Tx>
          ))}
        </Svg>
        <small>Event times illustrative.</small>
      </Sec>
      <Sec title="Watermark: how long to wait">
        <Svg h={206} id="cs-cl-wm" title="Events above the watermark line update their window.">
          <Ln d="M60 180 V12" m="cs-cl-wm" />
          <Ln d="M60 180 H654" m="cs-cl-wm" />
          <Tx x={68} y={14} s>
            event time
          </Tx>
          <Tx x={654} y={198} a="end" s>
            arrival time
          </Tx>
          {["08:00", "10:00", "12:00"].map((h, i) => (
            <Tx key={h} x={56} y={184 - i * 75} a="end" s>
              {h}
            </Tx>
          ))}
          <Tx x={64} y={198} s>
            10:00
          </Tx>
          <Tx x={355} y={198} a="middle" s>
            11:00
          </Tx>
          <path d="M60 105 L650 30" className="rf-k-wire is-thin" />
          <Tx x={560} y={34} a="end" s>
            max event time
          </Tx>
          <path d="M60 180 L650 105" className="rf-k-wire is-warn" />
          <Tx x={648} y={98} a="end" t="warn" s>
            watermark = max − 2 h
          </Tx>
          <circle cx="200" cy="90" r="4.5" className="rf-k-dot" />
          <circle cx="300" cy="78" r="4.5" className="rf-k-dot" />
          <circle cx="355" cy="125" r="4.5" className="rf-k-dot is-ok" />
          <Tx x={344} y={122} a="end" t="ok" s>
            09:12 at 11:00: within 2 h, updates its window
          </Tx>
          <circle cx="502" cy="139" r="4.5" className="rf-k-dot is-bad" />
          <Tx x={514} y={140} t="bad" s>
            08:50 at 11:30
          </Tx>
          <Tx x={514} y={154} t="bad" s>
            past the watermark
          </Tx>
          <Tx x={514} y={168} t="bad" s>
            → separate table
          </Tx>
        </Svg>
        <small>Late table → the nightly batch recomputes yesterday's sessions.</small>
        <small>State older than the watermark is dropped, so memory stays bounded.</small>
        <small>
          Micro-batches write small files → rewriteDataFiles nightly, then expire snapshots.
        </small>
      </Sec>
    </Fig>
  ),

  "cs-cdc-lakehouse": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Theo khách 77 qua ba sự kiện c, u, d; giữ sự kiện cuối theo khóa rồi MERGE, nên lệnh xóa ở nguồn cũng xóa dòng trong Iceberg.",
        en: "Follow customer 77 through c, u and d events; keep the last event per key and MERGE, so a delete at the source removes the Iceberg row.",
      }}
    >
      <Sec title="Three change events for one customer">
        <Flow
          k="cs-cdc-ev"
          items={[
            ["c", "null", "{status: active}"],
            ["u", "{status: active}", "{status: flagged}"],
            ["d", "{status: flagged}", "null"],
          ].map(([op, before, after]) => (
            <div key={op} className={`rf-k-card${op === "d" ? " is-bad" : ""}`}>
              <b>op: {op}</b>
              <small>key: id = 77</small>
              <span className="rf-k-kv">
                <small>before</small>
                <code>{before}</code>
              </span>
              <span className="rf-k-kv">
                <small>after</small>
                <code>{after}</code>
              </span>
            </div>
          ))}
        />
        <small>
          Kafka topic per table · key = primary key → same partition, in order · id 77 illustrative.
        </small>
      </Sec>
      <Sec title="Keep the last event per key">
        <Flow
          k="cs-cdc-last"
          items={[
            <T
              key="a"
              cap="micro-batch from Kafka"
              head={["id", "op"]}
              rows={[
                ["77", "c"],
                ["77", "u"],
                ["77", "d"],
                ["81", "u"],
              ]}
            />,
            <T
              key="b"
              cap="latest_changes"
              head={["id", "op"]}
              keys={[0]}
              rows={[
                [
                  { v: "77", t: "ok" },
                  { v: "d", t: "ok" },
                ],
                [
                  { v: "81", t: "ok" },
                  { v: "u", t: "ok" },
                ],
              ]}
            />,
          ]}
        />
        <small>Several rows for one key make MERGE fail.</small>
      </Sec>
      <Sec title="MERGE INTO the Iceberg table">
        <pre>
          <code>
            {
              "MERGE INTO lake.customers t\nUSING latest_changes s ON t.id = s.id\nWHEN MATCHED AND s.op = 'd' THEN DELETE\nWHEN MATCHED THEN UPDATE SET *\nWHEN NOT MATCHED AND s.op != 'd' THEN INSERT *"
            }
          </code>
        </pre>
        <Flow
          k="cs-cdc-merge"
          items={[
            <T
              key="a"
              cap="lake.customers before"
              head={["id", "status"]}
              rows={[
                [
                  { v: "77", t: "bad" },
                  { v: "flagged", t: "bad" },
                ],
                ["81", "active"],
              ]}
            />,
            <T
              key="c"
              cap="lake.customers after"
              head={["id", "status"]}
              rows={[
                [
                  { v: "81", t: "ok" },
                  { v: "closed", t: "ok" },
                ],
              ]}
            />,
          ]}
        />
        <div className="rf-k-three">
          <span className="rf-k-pill is-bad">matched, op = d → DELETE · 77</span>
          <span className="rf-k-pill is-ok">matched → UPDATE · 81</span>
          <span className="rf-k-pill is-mute">not matched → INSERT · none</span>
        </div>
        <small>
          Connector crash → resume from the last offset → duplicates; a merge by key is idempotent.
        </small>
        <small>Connector down all weekend → the slot keeps WAL → alert on slot lag.</small>
      </Sec>
    </Fig>
  ),

  "cs-stock-alerts": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Watermark đi sau 30 giây; qua cuối cửa sổ thì tính và báo, trễ trong 1 phút thì phát lại, trễ hơn vào side output; sink theo giao dịch và checkpoint 20–30 giây giữ một lần báo.",
        en: "The watermark trails by 30 s; past the window end the count fires, events up to 1 min late refire it, later ones go to a side output; a transactional sink with 20–30 s checkpoints sends each alert once.",
      }}
    >
      <Sec title="Out-of-order events and watermarks">
        <div className="rf-k-strip">
          {[
            ["10:04:10", "W 10:03:40", ""],
            ["10:04:50", "W 10:04:20", ""],
            ["10:04:35", "W 10:04:20", "mute"],
            ["10:05:40", "W 10:05:10", ""],
            ["10:04:30", "late", "warn"],
            ["10:06:20", "W 10:05:50", ""],
            ["10:07:00", "W 10:06:30", ""],
            ["10:04:45", "late", "warn"],
          ].map(([e, w, t]) => (
            <div key={e} className={`rf-k-tick${t ? ` is-${t}` : ""}`}>
              <code>{e}</code>
              <small>{w}</small>
            </div>
          ))}
        </div>
        <Svg h={22} id="cs-st-arr" title="Arrival order, left to right.">
          <Ln d="M0 8 H656" m="cs-st-arr" />
          <Tx x={0} y={21} s>
            arrival order · SKU-A event times illustrative
          </Tx>
        </Svg>
        <small>
          W = max event time seen − 30 s. Late = event time ≤ watermark when it arrives.
        </small>
        <small>10:04:35 is out of order but on time: it is above the watermark of 10:04:20.</small>
      </Sec>
      <Sec title="Window 10:00–10:05 for SKU-A">
        <Svg
          h={190}
          id="cs-st-win"
          title="The window fires at 10:05, refires within one minute, then sends late data aside."
        >
          <Tx x={466} y={14} a="end" s>
            watermark passes 10:05 → fire: 212 units &gt; 200 → alert
          </Tx>
          <rect x="20" y="24" width="450" height="40" rx="4" className="rf-k-box is-plain" />
          <Tx x={245} y={48} a="middle">
            window 10:00–10:05
          </Tx>
          <rect x="470" y="24" width="90" height="40" rx="4" className="rf-k-box is-warn" />
          <Tx x={515} y={42} a="middle" s>
            allowed
          </Tx>
          <Tx x={515} y={56} a="middle" s>
            lateness 1 min
          </Tx>
          <path d="M470 18 V70" className="rf-k-wire is-hot" />
          <Ln d="M10 78 H656" m="cs-st-win" />
          {["10:00", "10:05", "10:06", "10:07"].map((h, i) => (
            <Tx key={h} x={[20, 470, 560, 650][i]} y={94} a={i === 3 ? "end" : "middle"} s>
              {h}
            </Tx>
          ))}
          <Tx x={0} y={116} s>
            late events, placed at the watermark when they arrived:
          </Tx>
          <circle cx="485" cy="134" r="5" className="rf-k-dot is-warn" />
          <Tx x={476} y={138} a="end" t="warn" s>
            10:04:30 at W 10:05:10 → window fires again
          </Tx>
          <circle cx="605" cy="134" r="5" className="rf-k-dot is-bad" />
          <Ln d="M605 140 V152" m="cs-st-win" t="bad" />
          <Box x={520} y={156} w={136} h={28} t="bad" lines={["side output"]} />
          <Tx x={512} y={175} a="end" t="bad" s>
            10:04:45 at W 10:06:30 → count and investigate
          </Tx>
        </Svg>
        <small>212 units illustrative.</small>
      </Sec>
      <Sec title="Deliver once">
        <Flow
          k="cs-st-sink"
          items={[
            <N key="a">Flink job</N>,
            <N key="b">
              KafkaSink
              <small>EXACTLY_ONCE</small>
            </N>,
            <N key="c">stock_alerts</N>,
            <N key="d">
              consumer
              <small>read_committed</small>
            </N>,
            <N key="e" t="ok">
              pager
            </N>,
          ]}
        />
        <Svg h={40} id="cs-st-ck" title="Checkpoints every 20 to 30 seconds.">
          <Ln d="M0 14 H656" m="cs-st-ck" />
          {[40, 150, 260, 370, 480, 590].map((x) => (
            <path key={x} d={`M${x} 6 V22`} className="rf-k-wire is-ok" />
          ))}
          <Tx x={0} y={36} s>
            checkpoint every 20–30 s: messages become visible when the checkpoint commits
          </Tx>
        </Svg>
        <small>Checkpoints every 5 minutes would break the 1-minute target.</small>
        <small>Refires: the consumer dedupes on (sku_id, window_end).</small>
      </Sec>
    </Fig>
  ),

  "cs-erasure": ({ n }) => (
    <Fig
      n={n}
      caption={{
        vi: "Xóa một dòng định danh thay cho viết lại bảng sự kiện; nhưng mỗi hệ thống còn giữ bản lịch sử, và Snowflake với 30 ngày Time Travel cộng 7 ngày Fail-safe vượt hạn một tháng nếu không lên kế hoạch.",
        en: "Delete one identity row instead of rewriting event tables; but each system keeps history, and Snowflake's 30-day Time Travel plus 7-day Fail-safe outlasts the one-month deadline unless planned for.",
      }}
    >
      <Sec title="Identity in one table">
        <T
          cap="identity · values illustrative"
          head={["customer_key", "name", "email", "phone"]}
          keys={[0]}
          rows={[
            [
              { v: "4821", t: "strike" },
              { v: "Lan", t: "strike" },
              { v: "lan@…", t: "strike" },
              { v: "0901 333 444", t: "strike" },
            ],
          ]}
        />
        <div className="rf-k-three">
          <T head={["order_id", "customer_key"]} cap="orders" rows={[["1001", "4821"]]} />
          <T head={["session_id", "customer_key"]} cap="sessions" rows={[["s-88", "4821"]]} />
          <T head={["order_line", "customer_key"]} cap="fct_orders" rows={[["1001-1", "4821"]]} />
        </div>
        <small>
          No rewrite: these rows no longer tie to a person. Still personal data, so delete the rest
          too.
        </small>
        <div className="rf-k-pair">
          <div className="rf-k-node is-mute">invoices · kept: tax law</div>
          <div className="rf-k-node is-mute">erasure_log · no personal data</div>
        </div>
      </Sec>
      <Sec title="When does the last copy disappear?">
        <Svg h={196} id="cs-er-days" title="Days until each system's history copy is gone.">
          <path d="M525 10 V160" className="rf-k-wire is-hot" />
          <Tx x={520} y={14} a="end" t="hot" s>
            one month (Art. 12)
          </Tx>
          {[
            ["Kafka", 7, "retention 7 days"],
            ["Iceberg", 3, "expire snapshots + remove orphan files · day 3 illustrative"],
            ["Delta", 7, "VACUUM 7-day threshold"],
            ["Snowflake", 37, ""],
          ].map(([name, end, label], i) => {
            const y = 26 + i * 32;
            const x2 = 150 + (end as number) * 12.5;
            return (
              <g key={name as string}>
                <Tx x={0} y={y + 14} mono>
                  {name as string}
                </Tx>
                <rect x="150" y={y} width="25" height="20" className="rf-k-box is-hot" />
                <rect
                  x="175"
                  y={y}
                  width={Math.min(x2, 525) - 175}
                  height="20"
                  className="rf-k-box is-mute"
                />
                {x2 > 525 && (
                  <rect x="525" y={y} width={x2 - 525} height="20" className="rf-k-box is-bad" />
                )}
                {label ? (
                  <Tx x={x2 + 8} y={y + 14} s>
                    {label as string}
                  </Tx>
                ) : (
                  <Tx x={190} y={y + 14} s>
                    Time Travel 30 days + Fail-safe 7 days → day 37
                  </Tx>
                )}
              </g>
            );
          })}
          <Ln d="M150 166 H656" m="cs-er-days" />
          {[0, 10, 20, 30, 40].map((d) => (
            <Tx key={d} x={150 + d * 12.5} y={182} a={d === 40 ? "end" : "middle"} s>
              {d === 0 ? "day 0" : String(d)}
            </Tx>
          ))}
        </Svg>
        <div className="rf-k-legend">
          <span className="is-hot">current table deleted</span>
          <span className="is-mute">history still kept</span>
          <span className="is-bad">past the deadline</span>
        </div>
        <small>Snowflake dim_customer keeps 30-day Time Travel: plan for it.</small>
      </Sec>
    </Fig>
  ),
};

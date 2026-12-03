import type { ContentLang } from "../../content/lang";
import { hrefOf } from "../router";
import { words } from "./PatternsHome";
import { Code, Compare, Figure, Flow, Note, References, StateChange, Timeline } from "./figures";
import { PATTERN_GROUPS, type SystemItem } from "./sections";

/** Pattern names and code identifiers are shared across the two editions. */

const fam = (id: string) => hrefOf({ name: "system", section: "pattern", item: id });
const pat = (group: string, id: string) =>
  hrefOf({ name: "system", section: "pattern", item: group, sub: id });
const group = (id: string) => PATTERN_GROUPS.find((g) => g.id === id) as SystemItem;
const overwriteExercise = hrefOf({
  name: "system",
  section: "pattern",
  item: "idempotency",
  sub: "data-overwrite",
  tab: "questions",
  q: "sys-ow-late-rows-wipe",
});

const ANALYSIS_PARTS = {
  problem: { vi: "Bối cảnh và vấn đề", en: "Context and problem" },
  constraints: { vi: "Ràng buộc", en: "Constraints" },
  mechanism: { vi: "Cách hoạt động", en: "Mechanism" },
  applicability: { vi: "Điều kiện áp dụng", en: "When it fits" },
  tradeOffs: { vi: "Đánh đổi", en: "Trade-offs" },
  implementation: { vi: "Cách triển khai", en: "Implementation" },
};

const SECTIONS = [
  { id: "sec-why", vi: "Vì sao cần design pattern", en: "Why design patterns matter" },
  { id: "sec-what", vi: "Design pattern là gì", en: "What is a design pattern?" },
  {
    id: "sec-traits",
    vi: "Điều gì làm nên một design pattern",
    en: "What makes a design pattern?",
  },
  {
    id: "sec-beyond",
    vi: "Từ software đến data engineering",
    en: "From software to data engineering",
  },
  {
    id: "sec-analysis",
    vi: "Phân tích một pattern",
    en: "Analyzing a pattern",
  },
  { id: "sec-landscape", vi: "Bản đồ pattern", en: "The pattern landscape" },
  { id: "sec-interview", vi: "Dùng pattern khi phỏng vấn", en: "Patterns in interviews" },
  { id: "sec-references", vi: "Tài liệu tham khảo", en: "References" },
];

const jumpTo = (id: string) => (event: { preventDefault: () => void }) => {
  event.preventDefault();
  document.getElementById(id)?.scrollIntoView({ behavior: "smooth", block: "start" });
};

/** Figure 1: three stages, and under each the failure that shows up there. */
function PipelineRisks({ lang }: { lang: ContentLang }) {
  const cols = [
    {
      stage: { vi: "Nguồn", en: "Source" },
      risk: { vi: "Bản ghi lỗi", en: "Invalid records" },
      family: "error-management",
    },
    {
      stage: { vi: "Xử lý", en: "Processing" },
      risk: { vi: "Ghi trùng", en: "Duplicate writes" },
      family: "idempotency",
    },
    {
      stage: { vi: "Đích", en: "Destination" },
      risk: { vi: "Dữ liệu cũ", en: "Stale data" },
      family: "observability",
    },
  ];
  return (
    <div className="px-risks">
      {cols.map((c) => (
        <div key={c.family} className="px-risks-col">
          <span className="px-box">{c.stage[lang]}</span>
          <span className="px-risks-link" aria-hidden="true" />
          <a className="px-box is-risk" href={fam(c.family)}>
            <strong>{c.risk[lang]}</strong>
            <small>{group(c.family).label[lang]}</small>
          </a>
        </div>
      ))}
    </div>
  );
}

/** Figure 4: the main flow on top, the dead-letter loop below it. */
function DeadLetter({ lang }: { lang: ContentLang }) {
  const vi = lang === "vi";
  return (
    <div className="px-dl">
      <span className="px-box">Kafka</span>
      <span className="px-dl-h" aria-hidden="true">
        →
      </span>
      <span className="px-box">{vi ? "Đọc và kiểm tra" : "Parse and validate"}</span>
      <span className="px-dl-h" aria-hidden="true">
        →
      </span>
      <span className="px-box is-ok">
        <code>orders_clean</code>
      </span>

      <span className="px-dl-v">
        <span className="px-dl-arrow">↑</span> {vi ? "xử lý lại" : "replay"}
      </span>
      <span />
      <span className="px-dl-v is-risk">
        <span className="px-dl-arrow">↓</span> {vi ? "lỗi" : "invalid"}
      </span>
      <span />
      <span />

      <span className="px-box is-side">{vi ? "Sửa rồi xử lý lại" : "Fix and replay"}</span>
      <span className="px-dl-h" aria-hidden="true">
        ←
      </span>
      <span className="px-box is-side">
        {vi ? "Hàng đợi lỗi" : "Dead-letter queue"}
        <code>orders_dlq</code>
      </span>
      <span className="px-dl-h" aria-hidden="true">
        →
      </span>
      <span className="px-box is-side">{vi ? "Cảnh báo" : "Alerting"}</span>
    </div>
  );
}

/** Figure 3: fixed row heights keep the lines connected to the boxes at any width. */
function Anatomy({ lang }: { lang: ContentLang }) {
  const part = (name: keyof typeof ANALYSIS_PARTS) => (
    <span className="px-box">
      <strong>{ANALYSIS_PARTS[name][lang]}</strong>
    </span>
  );
  return (
    <div className="px-anatomy">
      <svg viewBox="0 0 600 312" preserveAspectRatio="none" aria-hidden="true">
        {[
          [100, 64, 240, 120],
          [300, 64, 300, 120],
          [500, 64, 360, 120],
          [240, 192, 100, 248],
          [300, 192, 300, 248],
          [360, 192, 500, 248],
        ].map(([x1, y1, x2, y2]) => (
          <line
            key={`${x1}-${y1}`}
            x1={x1}
            y1={y1}
            x2={x2}
            y2={y2}
            vectorEffect="non-scaling-stroke"
          />
        ))}
      </svg>
      <div className="px-anatomy-row">
        {part("problem")}
        {part("constraints")}
        {part("mechanism")}
      </div>
      <div className="px-anatomy-core px-box">
        <strong>{lang === "vi" ? "Phân tích pattern" : "Pattern analysis"}</strong>
      </div>
      <div className="px-anatomy-row">
        {part("applicability")}
        {part("tradeOffs")}
        {part("implementation")}
      </div>
    </div>
  );
}

/** Figure 5: three families along the flow of data, six across it. */
function Landscape({ lang }: { lang: ContentLang }) {
  const link = (id: string) => (
    <li key={id}>
      <a href={fam(id)}>{group(id).label[lang]}</a>
    </li>
  );
  return (
    <div className="px-map">
      <p className="px-map-label">{lang === "vi" ? "Theo luồng dữ liệu" : "Along the data flow"}</p>
      <ol className="px-map-stages">{["ingestion", "data-value", "storage"].map(link)}</ol>
      <p className="px-map-label">
        {lang === "vi" ? "Xuyên suốt các chặng" : "Across every stage"}
      </p>
      <ul className="px-map-bands">
        {[
          "error-management",
          "idempotency",
          "data-flow",
          "data-quality",
          "observability",
          "security",
        ].map(link)}
      </ul>
    </div>
  );
}

export function Overview({ lang, libraryHref }: { lang: ContentLang; libraryHref: string }) {
  const w = words(lang);
  const vi = lang === "vi";
  const L = <T,>(v: T, e: T): T => (vi ? v : e);
  const h2 = (i: number) => <h2 id={SECTIONS[i].id}>{vi ? SECTIONS[i].vi : SECTIONS[i].en}</h2>;
  return (
    <div className="sx-article-layout px-layout">
      <article className="sx-article px-article" lang={lang}>
        <p className="px-kicker">{L("Giới thiệu", "Introduction")}</p>
        <div className="sx-prose">
          {h2(0)}
          {L(
            <p>
              Một pipeline dữ liệu gần như luôn chạy đúng ở lần đầu tiên. Dữ liệu thử sạch, cluster
              rảnh, không ai chạy lại thứ gì. Production thì khác: pipeline chạy mỗi đêm trong nhiều
              năm, và trong ngần ấy thời gian, mọi thứ có thể hỏng rồi sẽ hỏng ít nhất một lần.
            </p>,
            <p>
              A data pipeline almost always works on its first run. The test data is clean, the
              cluster is idle and nothing gets re-run. Production is different: the pipeline runs
              every night for years, and over that time everything that can break will break at
              least once.
            </p>,
          )}
          {L(
            <p>
              Lấy một job tính doanh thu theo ngày. Nó đọc đơn hàng của hôm qua, tổng hợp và ghi vào
              bảng <code>daily_revenue</code>. Logic chỉ vài chục dòng. Cái khó không nằm ở logic mà
              ở những gì xảy ra quanh nó: một record có <code>amount</code> là chuỗi{" "}
              <code>"12,5"</code> làm job dừng giữa chừng; một lần retry ghi lại dữ liệu đã ghi; một
              nguồn ngừng gửi dữ liệu mà dashboard vẫn hiện số của hôm kia.
            </p>,
            <p>
              Take a job that computes daily revenue. It reads yesterday's orders, aggregates them
              and writes to <code>daily_revenue</code>. The logic is a few dozen lines. What makes
              the job hard is not the logic but what happens around it: a record whose{" "}
              <code>amount</code> is the string <code>"12,5"</code> stops the job halfway; a retry
              writes data that was already written; a source stops sending and the dashboard keeps
              showing the day before yesterday.
            </p>,
          )}
          <Figure
            n={1}
            lang={lang}
            caption={L(
              "Mỗi chặng của pipeline có một kiểu sự cố quen thuộc, và mỗi kiểu là đối tượng của một nhóm pattern.",
              "Each stage of a pipeline has a familiar failure, and each failure is what one pattern family addresses.",
            )}
          >
            <PipelineRisks lang={lang} />
          </Figure>
          {L(
            <p>
              Thử đi chậm qua sự cố ở giữa, vì nó cho thấy vì sao những vấn đề này khó nhận ra.
              Không có dòng code nào sai. Job tính đúng, retry cũng tính đúng. Vấn đề nằm ở thứ tự
              các sự kiện:
            </p>,
            <p>
              Walk slowly through the middle failure, because it shows why these problems are hard
              to spot. No line of code is wrong. The job computes the right number and so does the
              retry. The problem is the order of events:
            </p>,
          )}
          <Figure
            n={2}
            lang={lang}
            caption={L(
              "Một lần retry hợp lệ làm doanh thu ngày 15/11 gấp đôi, và không lần chạy nào báo lỗi.",
              "A legitimate retry doubles revenue for 15 November, and neither run reports an error.",
            )}
          >
            <Timeline
              label={L("Dòng thời gian", "Timeline")}
              events={[
                {
                  at: "02:00",
                  what: L(
                    "Airflow chạy task cho ngày 2026-11-15.",
                    "Airflow starts the task for 2026-11-15.",
                  ),
                },
                {
                  at: "02:31",
                  what: L(
                    <>
                      Spark commit kết quả vào <code>daily_revenue</code>.
                    </>,
                    <>
                      Spark commits the result to <code>daily_revenue</code>.
                    </>,
                  ),
                },
                {
                  at: "02:32",
                  tone: "risk",
                  what: L(
                    "Worker bị thu hồi trước khi task báo thành công. Airflow ghi nhận thất bại.",
                    "The worker is reclaimed before the task reports success. Airflow marks it failed.",
                  ),
                },
                {
                  at: "02:37",
                  tone: "risk",
                  what: L(
                    <>
                      Airflow retry. Lần chạy hai tính ra đúng con số cũ và <em>append</em> thêm lần
                      nữa.
                    </>,
                    <>
                      Airflow retries. The second run computes the same number and <em>appends</em>{" "}
                      it again.
                    </>,
                  ),
                },
                {
                  at: "08:00",
                  what: L(
                    "Dashboard báo doanh thu gấp đôi. Log của cả hai lần chạy đều sạch.",
                    "The dashboard shows double revenue. Both runs have clean logs.",
                  ),
                },
              ]}
            />
          </Figure>
          <StateChange
            columns={["order_date", "revenue"]}
            labels={L(
              ["Sau lần chạy đầu", "Sau khi chạy lại (append)"],
              ["After run 1", "After the retry (append)"],
            )}
            before={[{ cells: ["2026-11-15", "820,400,000"] }]}
            after={[
              { cells: ["2026-11-15", "820,400,000"] },
              { cells: ["2026-11-15", "820,400,000"], mark: true },
            ]}
            footer={[
              <span key="a">
                <code>SUM(revenue)</code> = 820,400,000
              </span>,
              <span key="b">
                <code>SUM(revenue)</code> = 1,640,800,000
              </span>,
            ]}
          />
          {L(
            <p>
              Scheduler không thể biết lần chạy đầu đã commit hay chưa; nó chỉ thấy task không báo
              về. Retry là hành vi đúng của scheduler, nên job phải được thiết kế để chạy lại không
              làm sai dữ liệu. Câu hỏi "chạy lại thì sao?" không thuộc riêng công ty nào. Đội nào có
              job theo lịch cũng gặp nó, và qua nhiều năm, ngành đã đúc kết được vài cách trả lời ổn
              định. Một cách trả lời như thế, có tên, có điều kiện áp dụng và có cái giá rõ ràng,
              chính là một design pattern.
            </p>,
            <p>
              The scheduler cannot know whether the first run committed; it only sees a task that
              never reported back. Retrying is the right behaviour for a scheduler, so the job has
              to be designed so that a re-run cannot corrupt the data. "What happens if it runs
              again?" is not one company's question. Every team with scheduled jobs meets it, and
              over the years the industry has settled on a few stable answers. An answer like that,
              with a name, conditions for use and a known cost, is a design pattern.
            </p>,
          )}

          {h2(1)}
          {L(
            <p>
              Design pattern là một lời giải có thể tái sử dụng cho một vấn đề lặp lại trong một bối
              cảnh nhất định. Nó không phải đoạn code để chép hay thư viện để cài. Nó mô tả cách
              tiếp cận: cần đảm bảo điều gì, bằng cơ chế nào, và phải trả giá gì. Cùng một pattern
              có thể hiện thực bằng Spark hay SQL, trên Iceberg hay Delta, vì thứ được tái sử dụng
              là cách suy nghĩ chứ không phải công cụ.
            </p>,
            <p>
              A design pattern is a reusable solution to a recurring problem in a given context. It
              is not code to copy or a library to install. It describes an approach: what must hold,
              by what mechanism, and at what cost. The same pattern can be built with Spark or SQL,
              on Iceberg or Delta, because what gets reused is the reasoning, not the tool.
            </p>,
          )}
          {L(
            <p>
              Ý tưởng này đến từ kiến trúc. Năm 1977, Christopher Alexander và cộng sự mô tả mỗi
              pattern như một vấn đề xuất hiện lặp đi lặp lại cùng phần cốt lõi của lời giải, đủ
              tổng quát để dùng vô số lần mà không lần nào giống hệt lần nào. Năm 1994, bốn tác giả
              của cuốn <em>Design Patterns</em>, thường gọi là "Gang of Four", đưa cách nhìn đó vào
              lập trình hướng đối tượng với 23 pattern như Observer, Factory Method hay Adapter.
            </p>,
            <p>
              The idea comes from architecture. In 1977 Christopher Alexander and his co-authors
              described each pattern as a problem that keeps recurring together with the core of its
              solution, general enough to be used countless times without ever being done the same
              way twice. In 1994 the four authors of <em>Design Patterns</em>, the "Gang of Four",
              brought that view to object-oriented programming with 23 patterns such as Observer,
              Factory Method and Adapter.
            </p>,
          )}
          <p>
            {L(
              "Pattern dễ bị nhầm với vài thứ gần nó. Đặt cạnh nhau thì ranh giới rõ hơn:",
              "A pattern is easy to confuse with its neighbours. Side by side, the lines are clearer:",
            )}
          </p>
          <Compare
            head={vi ? ["", "Nó cho bạn", "Ví dụ"] : ["", "What it gives you", "Example"]}
            rows={[
              [
                L("Thuật toán", "Algorithm"),
                L(
                  "Các bước chính xác, có thể chứng minh đúng",
                  "Exact steps that can be proven correct",
                ),
                "Sort-merge join",
              ],
              [
                L("Công cụ", "Tool"),
                L("Phần mềm để hiện thực một cách làm", "Software that implements an approach"),
                "Spark, Airflow",
              ],
              [
                "Best practice",
                L("Một quy tắc, thường không kèm bối cảnh", "A rule, usually without its context"),
                L('"Luôn partition theo ngày"', '"Always partition by date"'),
              ],
              [
                "Design pattern",
                L(
                  "Vấn đề, bối cảnh, cơ chế và trade-off, độc lập với công cụ",
                  "Problem, context, mechanism and trade-off, independent of tools",
                ),
                L(
                  "Ghi đè trọn partition để retry không tạo bản trùng",
                  "Overwrite whole partitions so a retry adds no duplicates",
                ),
              ],
            ]}
          />
          {h2(2)}
          {L(
            <dl className="px-traits">
              <div>
                <dt>Có nguyên tắc chung, linh hoạt khi triển khai</dt>
                <dd>
                  Với Data Overwrite, mỗi lần chạy thay toàn bộ dữ liệu trong phạm vi cần ghi. Bạn
                  chọn phạm vi theo bài toán, chẳng hạn một ngày hoặc một giờ, rồi chọn cách ghi phù
                  hợp với bảng đích, như <code>overwritePartitions()</code> trên Iceberg hoặc{" "}
                  <code>replaceWhere</code> trên Delta.
                </dd>
              </div>
              <div>
                <dt>Gắn với bối cảnh</dt>
                <dd>
                  Pattern chỉ đúng trong bối cảnh của nó. Thay trọn partition hợp với job tính lại
                  cả ngày. Với bảng 50 triệu khách mà mỗi ngày chỉ 20 nghìn dòng đổi, cùng ý tưởng
                  đó buộc đọc và ghi lại cả bảng, và một pattern khác như Merger hợp hơn.
                </dd>
              </div>
              <div>
                <dt>Tái sử dụng được</dt>
                <dd>
                  Cùng một pattern xuất hiện ở nhiều công cụ và nhiều đội. Dead-Letter có thể là một
                  topic Kafka riêng cho một consumer, một bảng cách ly cho job Spark batch, hay một
                  side output trong Flink. Hiểu nó một lần là nhận ra nó ở mọi nơi.
                </dd>
              </div>
              <div>
                <dt>Có đánh đổi</dt>
                <dd>
                  Pattern nào cũng có giá. Data Overwrite tính lại cả phạm vi dù chỉ vài dòng đổi;
                  Dead-Letter để lại một hàng đợi cần theo dõi và replay. Biết hệ quả trước là biết
                  trước việc phải làm tiếp.
                </dd>
              </div>
              <div>
                <dt>Giúp trao đổi nhanh hơn</dt>
                <dd>
                  Bạn không phải nghĩ lại lời giải cho một vấn đề đã được giải nhiều lần. Và khi một
                  kỹ sư nói "record lỗi đi vào dead-letter", cả đội hiểu ngay một thiết kế nhiều
                  phần: pipeline không dừng, record lỗi được giữ lại kèm lý do, và có người theo dõi
                  hàng đợi đó.
                </dd>
              </div>
            </dl>,
            <dl className="px-traits">
              <div>
                <dt>A common approach with flexible implementation</dt>
                <dd>
                  With Data Overwrite, each run replaces all data in its write scope. You choose the
                  scope, such as a day or an hour, and a write method that suits the target table,
                  such as <code>overwritePartitions()</code> on Iceberg or <code>replaceWhere</code>{" "}
                  on Delta.
                </dd>
              </div>
              <div>
                <dt>Depends on context</dt>
                <dd>
                  A pattern is right only in its context. Replacing a whole partition suits a job
                  that recomputes a full day. For a table of 50 million customers where 20 thousand
                  rows change a day, the same idea means rereading and rewriting the whole table,
                  and another pattern such as Merger fits better.
                </dd>
              </div>
              <div>
                <dt>Reusable across tools</dt>
                <dd>
                  The same pattern turns up across tools and teams. Dead-Letter can be a separate
                  Kafka topic for a consumer, a quarantine table for a Spark batch job, or a side
                  output in Flink. Understand it once and you recognise it everywhere.
                </dd>
              </div>
              <div>
                <dt>Comes with trade-offs</dt>
                <dd>
                  Every pattern has a cost. Data Overwrite recomputes the whole scope even when only
                  a few rows change; Dead-Letter leaves a queue that someone must watch and replay.
                  Knowing the consequences up front tells you the work that comes next.
                </dd>
              </div>
              <div>
                <dt>Gives teams a shared vocabulary</dt>
                <dd>
                  You do not have to rethink a solution to a problem that has been solved many
                  times. And when an engineer says "bad records go to a dead-letter queue", the team
                  hears a design with several parts: the pipeline keeps going, bad records are kept
                  with a reason, and someone watches that queue.
                </dd>
              </div>
            </dl>,
          )}
          {L(
            <p>
              Các đặc điểm này mô tả bản chất của một pattern. Chúng chưa cho bạn biết cách đem một
              pattern vào một bài toán cụ thể; phần sau của bài đi vào việc đó, bắt đầu từ chỗ data
              engineering khác software engineering.
            </p>,
            <p>
              These traits describe what a pattern is. They do not yet tell you how to bring one to
              a specific problem; the rest of this article does that, starting with where data
              engineering differs from software engineering.
            </p>,
          )}

          {h2(3)}
          {L(
            <p>
              Các pattern của Gang of Four vẫn có ích bên trong code của một job, nhưng chúng trả
              lời câu hỏi về cách tổ chức object trong một process. Data engineering đặt ra những
              câu hỏi khác, vì đơn vị thiết kế khác và trạng thái sống lâu hơn nhiều:
            </p>,
            <p>
              The Gang of Four patterns still help inside a job's code, but they answer questions
              about organising objects within a process. Data engineering asks different questions,
              because the unit of design is different and state lives much longer:
            </p>,
          )}
          <Compare
            head={["", "Software pattern (GoF)", "Data engineering pattern"]}
            rows={[
              [
                L("Đơn vị thiết kế", "Unit of design"),
                L("Class, object, lời gọi hàm", "Classes, objects, calls"),
                L("Dataset, partition, job, lần chạy", "Datasets, partitions, jobs, runs"),
              ],
              [
                L("Trạng thái", "State"),
                L("Chủ yếu là object trong một process", "Mostly objects in one process"),
                L(
                  "Nằm trong storage, sống lâu hơn job tạo ra nó",
                  "In storage, outliving the job that wrote it",
                ),
              ],
              [
                L("Lỗi điển hình", "Typical failure"),
                L("Exception trong một lời gọi", "An exception in a call"),
                L(
                  "Ghi dở dang, retry, record lỗi, dữ liệu trễ",
                  "Partial writes, retries, bad records, late data",
                ),
              ],
              [
                L("Thời gian", "Time"),
                L("Một request từ đầu đến cuối", "One request, start to finish"),
                L(
                  "Dữ liệu trễ hàng giờ, backfill lùi nhiều tháng",
                  "Data hours late, backfills months back",
                ),
              ],
              [
                L('"Đúng" nghĩa là', '"Correct" means'),
                L("Hàm trả về giá trị đúng", "The function returns the right value"),
                L(
                  "Bảng đúng sau bất kỳ số lần chạy nào",
                  "The table is right after any number of runs",
                ),
              ],
            ]}
          />
          {L(
            <p>
              Dòng cuối là khác biệt lớn nhất. Trong một ứng dụng, gọi một hàm hai lần thường chỉ
              tốn thêm thời gian. Trong một pipeline, chạy một job hai lần có thể để lại dữ liệu
              sai, và dữ liệu sai đó sống tiếp sau khi job kết thúc. Quay lại job doanh thu: logic
              giữ nguyên, chỉ đổi cách ghi, mà hành vi khi chạy lại đã khác hẳn.
            </p>,
            <p>
              The last row is the biggest difference. In an application, calling a function twice
              usually just costs time. In a pipeline, running a job twice can leave wrong data
              behind, and that data outlives the job. Back to the revenue job: the logic stays the
              same, only the write changes, and the re-run behaviour is completely different.
            </p>,
          )}
          <Code lang="python · PySpark">{`
# Each run adds another copy: a retry doubles revenue
daily.write.mode("append").saveAsTable("daily_revenue")

# Each run replaces exactly that day's partition: any number of runs, one result
daily.writeTo("daily_revenue").overwritePartitions()
`}</Code>
          {L(
            <p>
              Dòng thứ hai là một hiện thực của{" "}
              <a href={pat("idempotency", "data-overwrite")}>Data Overwrite</a>. Pattern này đúng
              khi mỗi lần chạy tái tạo trọn vẹn phạm vi nó ghi, ở đây là cả ngày. Điều kiện đó mới
              là phần cần nhớ, vì nó cho biết khi nào đoạn code trên không còn an toàn.
            </p>,
            <p>
              The second line is one implementation of{" "}
              <a href={pat("idempotency", "data-overwrite")}>Data Overwrite</a>. The pattern holds
              when every run rebuilds the whole scope it writes, here the whole day. That condition
              is the part worth remembering, because it tells you when the code above stops being
              safe.
            </p>,
          )}
          <Note
            title={L("Ghi đè phân vùng trong Spark", "Overwriting partitions in Spark")}
            icon="⚙️"
          >
            {L(
              <>
                <code>overwritePartitions()</code> là API DataFrameWriterV2, dùng được với bảng
                Iceberg. <code>INSERT OVERWRITE</code> không có mệnh đề <code>PARTITION</code> thì
                phụ thuộc <code>spark.sql.sources.partitionOverwriteMode</code>: ở chế độ mặc định{" "}
                <code>static</code>, nó có thể thay cả bảng thay vì một partition.
              </>,
              <>
                <code>overwritePartitions()</code> is a DataFrameWriterV2 API that works with
                Iceberg tables. <code>INSERT OVERWRITE</code> without a <code>PARTITION</code>{" "}
                clause depends on <code>spark.sql.sources.partitionOverwriteMode</code>: in the
                default <code>static</code> mode it can replace the whole table instead of one
                partition.
              </>,
            )}
          </Note>

          {h2(4)}
          <p>
            {L(
              "Để chọn một pattern, hãy bắt đầu từ vấn đề và ràng buộc của hệ thống. Sau đó xem cơ chế giải quyết vấn đề ra sao, áp dụng được khi nào, phải đánh đổi gì và triển khai thế nào.",
              "To choose a pattern, start with the problem and the system's constraints. Then work through how the mechanism solves the problem, when it fits, what it costs, and how to implement it.",
            )}
          </p>
          <Figure
            n={3}
            lang={lang}
            caption={L("Sáu phần để phân tích một pattern.", "Six parts of a pattern analysis.")}
          >
            <Anatomy lang={lang} />
          </Figure>
          {L(
            <p>
              Lấy một pattern của nhóm <a href={fam("error-management")}>Error Management</a> làm ví
              dụ: Dead-Letter. Một pipeline streaming đọc event đơn hàng từ Kafka, và thỉnh thoảng
              có một event sai định dạng. Nếu job dừng ở event đó, khởi động lại cũng vô ích:
              consumer đọc lại từ offset cuối cùng đã commit và gặp đúng event ấy. Một record hỏng
              chặn cả luồng. Dead-Letter tách record đó sang một hàng đợi riêng, cảnh báo khi hàng
              đợi phình lên, và sau khi sửa thì đưa record trở lại luồng chính.
            </p>,
            <p>
              Take a pattern from <a href={fam("error-management")}>Error Management</a> as an
              example: Dead-Letter. A streaming pipeline reads order events from Kafka, and now and
              then one is malformed. If the job stops on it, restarting does not help: the consumer
              resumes from the last committed offset and meets the same event. One bad record blocks
              the whole stream. Dead-Letter moves that record to a separate queue, alerts when the
              queue grows, and once the record is fixed, puts it back into the main flow.
            </p>,
          )}
          <Figure
            n={4}
            lang={lang}
            caption={L(
              "Dead-Letter: record hợp lệ đi tiếp; record lỗi vào hàng đợi riêng, được sửa rồi replay.",
              "Dead-Letter: valid records flow on; bad ones go to their own queue, get fixed and are replayed.",
            )}
          >
            <DeadLetter lang={lang} />
          </Figure>
          <p>{L("Phân tích Dead-Letter theo khung đó:", "Dead-Letter through that framework:")}</p>
          <Compare
            head={vi ? ["Phần", "Dead-Letter"] : ["Part", "Dead-Letter"]}
            rows={[
              [
                ANALYSIS_PARTS.problem[lang],
                L(
                  <span key="c">
                    Pipeline streaming đọc topic <code>orders</code>, ghi vào{" "}
                    <code>orders_clean</code>. Một record như <code>amount = "12,5"</code> làm job
                    dừng, và mỗi lần khởi động lại job dừng ở đúng record đó.
                  </span>,
                  <span key="c">
                    A streaming job reads the <code>orders</code> topic into{" "}
                    <code>orders_clean</code>. A record such as <code>amount = "12,5"</code> stops
                    the job, and every restart stops on the same record.
                  </span>,
                ),
              ],
              [
                ANALYSIS_PARTS.constraints[lang],
                L(
                  "Dashboard cần dữ liệu trong 5 phút. Tạm bỏ qua một record là chấp nhận được, nhưng không được mất dấu nó.",
                  "The dashboard needs data within 5 minutes. Skipping a record for a while is acceptable; losing track of it is not.",
                ),
              ],
              [
                ANALYSIS_PARTS.mechanism[lang],
                L(
                  <span key="m">
                    Bắt lỗi theo từng record; ghi record gốc kèm lý do vào <code>orders_dlq</code>,
                    còn record hợp lệ đi tiếp.
                  </span>,
                  <span key="m">
                    Catch errors per record; write the original record and the reason to{" "}
                    <code>orders_dlq</code>, while valid records carry on.
                  </span>,
                ),
              ],
              [
                ANALYSIS_PARTS.applicability[lang],
                L(
                  "Khi các record độc lập với nhau và có thể xử lý muộn.",
                  "When records are independent and can be processed late.",
                ),
              ],
              [
                ANALYSIS_PARTS.tradeOffs[lang],
                L(
                  "Đổi lại việc pipeline không dừng: cần cảnh báo theo tỷ lệ lỗi và quy trình sửa, replay; bảng đích thiếu những record đang nằm trong hàng đợi.",
                  "In exchange for a pipeline that keeps going: you need alerting on the error rate and a fix-and-replay process, and the target lacks whatever sits in the queue.",
                ),
              ],
              [
                ANALYSIS_PARTS.implementation[lang],
                L(
                  <span key="i">
                    Spark Structured Streaming: validate trong <code>foreachBatch</code>, ghi dòng
                    hợp lệ vào <code>orders_clean</code> và dòng lỗi kèm lý do vào{" "}
                    <code>orders_dlq</code>. Consumer Kafka tự viết: gửi record lỗi sang một topic
                    riêng như <code>orders.dlq</code> rồi mới commit offset.
                  </span>,
                  <span key="i">
                    Spark Structured Streaming: validate inside <code>foreachBatch</code>, write
                    valid rows to <code>orders_clean</code> and failed rows with their reason to{" "}
                    <code>orders_dlq</code>. A hand-written Kafka consumer: send the bad record to
                    its own topic such as <code>orders.dlq</code> before committing the offset.
                  </span>,
                ),
              ],
            ]}
          />
          {L(
            <p>
              Điều kiện áp dụng quyết định có nên dùng Dead-Letter. Với sổ cái giao dịch, thiếu một
              bút toán có thể làm sai số dư. Nếu cần giữ số dư chính xác, có thể phải dừng pipeline
              để xử lý bút toán lỗi trước khi ghi tiếp.
            </p>,
            <p>
              Whether to use Dead-Letter depends on the system's requirements. In a transaction
              ledger, a missing entry can leave the balance wrong. If the balance must stay correct,
              you may need to stop the pipeline and fix the bad entry before writing any more data.
            </p>,
          )}
          <Note title={L("Pattern hiếm khi đứng một mình", "Patterns rarely stand alone")}>
            {L(
              <>
                Khi replay, một record có thể được xử lý hai lần, chẳng hạn nếu job replay dừng giữa
                chừng rồi chạy lại. Vì vậy đường replay phải ghi theo cách idempotent: hệ quả của
                pattern này dẫn thẳng sang nhóm <a href={fam("idempotency")}>Idempotency</a>.
              </>,
              <>
                During a replay a record can be processed twice, for example when the replay job
                stops halfway and runs again. So the replay path must write idempotently: this
                pattern's consequence leads straight to <a href={fam("idempotency")}>Idempotency</a>
                .
              </>,
            )}
          </Note>

          {h2(5)}
          {L(
            <p>
              Thư viện chia pattern thành chín nhóm theo vấn đề chúng giải quyết. Ba nhóm đi theo
              luồng dữ liệu từ lúc đưa vào đến lúc lưu trữ. Sáu nhóm còn lại xử lý những vấn đề có
              thể xuất hiện ở bất kỳ chặng nào.
            </p>,
            <p>
              The library groups patterns into nine families by the problems they solve. Three
              follow the flow of data from intake to storage. The other six address problems that
              can arise at any stage.
            </p>,
          )}
          <Figure n={5} lang={lang} caption={L("Chín nhóm pattern.", "The nine pattern families.")}>
            <Landscape lang={lang} />
          </Figure>
          {L(
            <p>
              Nhìn một pipeline CDC đơn hàng qua tấm bản đồ này. Thay đổi từ cơ sở dữ liệu đi vào
              bằng Change Data Capture, thuộc <a href={fam("ingestion")}>Ingestion</a>. Event sai
              định dạng vào dead-letter, thuộc{" "}
              <a href={fam("error-management")}>Error Management</a>. Bảng trạng thái mới nhất được
              cập nhật bằng MERGE có so phiên bản để chạy lại vẫn đúng, thuộc{" "}
              <a href={fam("idempotency")}>Idempotency</a>. Trước khi dashboard đọc, dữ liệu được
              kiểm tra, thuộc <a href={fam("data-quality")}>Data Quality</a>. Và hệ thống cần cảnh
              báo khi độ trễ vượt ngưỡng, thuộc <a href={fam("observability")}>Observability</a>.
              Năm nhóm cho một pipeline. Vì vậy biết pattern của từng nhóm chưa đủ; cần biết chúng
              ghép với nhau ở đâu, và hệ quả của pattern này trở thành vấn đề của pattern kia ra
              sao.
            </p>,
            <p>
              Look at a CDC pipeline for orders through this map. Database changes come in through
              Change Data Capture, from <a href={fam("ingestion")}>Ingestion</a>. Malformed events
              go to a dead-letter queue, from <a href={fam("error-management")}>Error Management</a>
              . The latest-state table is updated with a version-checked MERGE so that re-runs stay
              correct, from <a href={fam("idempotency")}>Idempotency</a>. Data is checked before the
              dashboard reads it, from <a href={fam("data-quality")}>Data Quality</a>. And the
              system alerts when lag crosses a threshold, from{" "}
              <a href={fam("observability")}>Observability</a>. Five families for one pipeline. So
              knowing each family's patterns is not enough; you need to know where they join, and
              how one pattern's consequence becomes another pattern's problem.
            </p>,
          )}

          {h2(6)}
          <p>
            {L(
              "Một hệ thống có thể dùng nhiều pattern. Khi phỏng vấn, hãy bắt đầu từ vấn đề đang được hỏi và giải thích vì sao bạn chọn cách xử lý đó.",
              "A system can use several patterns. In an interview, start with the problem you've been asked about and explain why your approach fits.",
            )}
          </p>
          <Figure
            n={6}
            lang={lang}
            caption={L("Bốn bước lập luận khi chọn pattern.", "Four steps for choosing a pattern.")}
          >
            <Flow
              label={L("Bốn bước chọn pattern", "Four steps for choosing a pattern")}
              steps={[
                {
                  title: ANALYSIS_PARTS.constraints[lang],
                  detail: L(
                    "Hệ thống phải đáp ứng những yêu cầu nào?",
                    "What requirements must the system meet?",
                  ),
                },
                {
                  title: L("Nguy cơ", "Failure mode"),
                  detail: L(
                    "Điều gì có thể sai và trong tình huống nào?",
                    "What can go wrong, and under what conditions?",
                  ),
                },
                {
                  title: ANALYSIS_PARTS.mechanism[lang],
                  detail: L(
                    "Giải pháp xử lý sự cố đó bằng cách nào?",
                    "How does the solution address that failure?",
                  ),
                },
                {
                  title: ANALYSIS_PARTS.tradeOffs[lang],
                  detail: L(
                    "Giải pháp tốn gì và khi nào cần đổi cách làm?",
                    "What does it cost, and when would you change your approach?",
                  ),
                },
              ]}
            />
          </Figure>
          <p>
            {L(
              "Áp dụng vào tác vụ tính doanh thu ở đầu bài. Người phỏng vấn hỏi: “Nếu Airflow chạy lại tác vụ sau khi kết quả đã được ghi thì sao?”",
              "Apply the same steps to the daily revenue job from the start of the article. The interviewer asks, “What if Airflow retries the job after it has written the result?”",
            )}
          </p>
          <p>
            {L(
              "“Em giả sử nguồn còn đủ đơn hàng của ngày cần xử lý. Nếu lần chạy lại ghi thêm một dòng, dashboard sẽ cộng doanh thu ngày đó hai lần. Em sẽ tính lại doanh thu rồi thay đúng phân vùng của ngày đó để bảng chỉ còn một kết quả. Đổi lại, mỗi lần chạy phải đọc và tính lại cả ngày.”",
              "“I’m assuming the source still has all the orders for that day. If a retry appends another row, the dashboard will count the day's revenue twice. I'd recompute revenue and replace that day's partition so the table has a single result for the day. That means reading and recomputing the whole day on every run.”",
            )}
          </p>
          {L(
            <p>
              Cách ghi này gọi là <a href={pat("idempotency", "data-overwrite")}>Data Overwrite</a>,
              thuộc nhóm <a href={fam("idempotency")}>Idempotency</a>. Nếu đầu vào chỉ có các bản
              ghi mới đến trong giờ vừa qua, ghi đè cả ngày sẽ ra sao?{" "}
              <a href={overwriteExercise}>Luyện với tình huống này</a>.
            </p>,
            <p>
              This approach is called{" "}
              <a href={pat("idempotency", "data-overwrite")}>Data Overwrite</a>, a pattern in the{" "}
              <a href={fam("idempotency")}>Idempotency</a> family. What happens if the input
              contains only the records that arrived in the last hour and you overwrite the whole
              day? <a href={overwriteExercise}>Try this practice question</a>.
            </p>,
          )}
        </div>
        <References
          id="sec-references"
          title={L("Tài liệu tham khảo", "References")}
          items={[
            {
              text: (
                <>
                  Bartosz Konieczny, <em>Data Engineering Design Patterns</em>, O'Reilly, 2025.
                </>
              ),
              url: "https://www.oreilly.com/library/view/data-engineering-design/9781098165826/",
              note: L(
                'Chương 1, "Introducing Data Engineering Design Patterns", trình bày đặc điểm và các nhóm pattern. Ví dụ trong bài do Chalkline xây dựng.',
                'Chapter 1, "Introducing Data Engineering Design Patterns", covers pattern traits and families. The examples in this article are Chalkline\'s own.',
              ),
            },
            {
              text: (
                <>
                  Christopher Alexander et al., <em>A Pattern Language</em>, Oxford University
                  Press, 1977.
                </>
              ),
              note: L(
                "Nguồn gốc khái niệm pattern trong kiến trúc. Ý được diễn giải, không trích nguyên văn.",
                "Where the pattern idea began, in architecture. Paraphrased, not quoted.",
              ),
            },
            {
              text: (
                <>
                  Erich Gamma, Richard Helm, Ralph Johnson, John Vlissides,{" "}
                  <em>Design Patterns: Elements of Reusable Object-Oriented Software</em>,
                  Addison-Wesley, 1994.
                </>
              ),
            },
            {
              text: "Apache Iceberg: Spark Writes",
              url: "https://iceberg.apache.org/docs/nightly/spark-writes/",
              note: L(
                "overwritePartitions, chế độ overwrite static và dynamic.",
                "overwritePartitions, static and dynamic overwrite.",
              ),
            },
          ]}
        />
      </article>
      <aside className="sx-aside px-aside">
        <nav aria-label={w.onPage}>
          <h2 className="sx-eyebrow">{w.onPage}</h2>
          <ul className="sx-toc">
            {SECTIONS.map((s) => (
              <li key={s.id}>
                <a href={`#${s.id}`} onClick={jumpTo(s.id)}>
                  {vi ? s.vi : s.en}
                </a>
              </li>
            ))}
          </ul>
        </nav>
        <div className="px-aside-lib">
          <h2 className="sx-eyebrow">{w.library}</h2>
          <p>{w.libraryHint}</p>
          <a href={libraryHref}>
            {w.explore}{" "}
            <span className="sx-glyph" aria-hidden="true">
              ›
            </span>
          </a>
        </div>
      </aside>
    </div>
  );
}

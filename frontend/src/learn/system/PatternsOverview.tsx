import type { ContentLang } from "../../content/lang";
import { hrefOf } from "../router";
import { statsOf, words } from "./PatternsHome";
import type { Catalog } from "./content";
import { Code, Compare, Figure, Flow, Note, References, StateChange, Timeline } from "./figures";
import { PATTERN_GROUPS, type SystemItem } from "./sections";

/** "Introducing Data Engineering Design Patterns" (2026-12-03): one continuous article, written
 *  Vietnamese first with English beside it. Figure labels and code are English in both
 *  languages, and figures stay terse: the specifics live in the prose. Original text;
 *  Konieczny's Chapter 1 is the conceptual reference (see References). */

const fam = (id: string) => hrefOf({ name: "system", section: "pattern", item: id });
const pat = (group: string, id: string) =>
  hrefOf({ name: "system", section: "pattern", item: group, sub: id });
const group = (id: string) => PATTERN_GROUPS.find((g) => g.id === id) as SystemItem;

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
    vi: "Chalkline phân tích một pattern thế nào",
    en: "How Chalkline analyzes a pattern",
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
function PipelineRisks() {
  const cols = [
    { stage: "Source", risk: "Invalid records", family: "error-management" },
    { stage: "Processing", risk: "Duplicate writes", family: "idempotency" },
    { stage: "Destination", risk: "Stale data", family: "observability" },
  ];
  return (
    <div className="px-risks">
      {cols.map((c) => (
        <div key={c.stage} className="px-risks-col">
          <span className="px-box">{c.stage}</span>
          <span className="px-risks-link" aria-hidden="true" />
          <a className="px-box is-risk" href={fam(c.family)}>
            <strong>{c.risk}</strong>
            <small>{group(c.family).label.en}</small>
          </a>
        </div>
      ))}
    </div>
  );
}

/** Figure 4: the main flow on top, the dead-letter loop below it. */
function DeadLetter() {
  return (
    <div className="px-dl">
      <span className="px-box">Kafka</span>
      <span className="px-dl-h" aria-hidden="true">
        →
      </span>
      <span className="px-box">Parse &amp; validate</span>
      <span className="px-dl-h" aria-hidden="true">
        →
      </span>
      <span className="px-box is-ok">
        <code>orders_clean</code>
      </span>

      <span className="px-dl-v">
        <span className="px-dl-arrow">↑</span> replay
      </span>
      <span />
      <span className="px-dl-v is-risk">
        <span className="px-dl-arrow">↓</span> invalid
      </span>
      <span />
      <span />

      <span className="px-box is-side">Fix &amp; replay</span>
      <span className="px-dl-h" aria-hidden="true">
        ←
      </span>
      <span className="px-box is-side">
        Dead-letter queue
        <code>orders_dlq</code>
      </span>
      <span className="px-dl-h" aria-hidden="true">
        →
      </span>
      <span className="px-box is-side">Alerting</span>
    </div>
  );
}

/** Figure 3: Chalkline's six-part analysis framework (not the book's), laid out as the owner's
 *  mockup: each part joined to the pattern in the middle. The
 *  rows have fixed heights so the SVG lines meet the boxes at any width. */
function Anatomy({ lang }: { lang: ContentLang }) {
  const part = (en: string, vi: string, enGloss: string) => (
    <span key={en} className="px-box">
      <strong>{en}</strong>
      <small>{lang === "vi" ? vi : enGloss}</small>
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
        {part("Context & Problem", "Bối cảnh và vấn đề", "What goes wrong, where")}
        {part("Constraints", "Ràng buộc", "What can't give")}
        {part("Solution & Mechanism", "Lời giải và cơ chế", "How it works")}
      </div>
      <div className="px-anatomy-core px-box">
        <strong>Design Pattern</strong>
        <small>Chalkline's analysis</small>
      </div>
      <div className="px-anatomy-row">
        {part("Applicability", "Điều kiện áp dụng", "When it fits")}
        {part("Consequences & Trade\u2011offs", "Hệ quả và đánh đổi", "What it costs")}
        {part("Implementation", "Hiện thực", "How it is built")}
      </div>
    </div>
  );
}

/** Figure 5: three families along the flow of data, six across it. */
function Landscape() {
  const link = (id: string) => (
    <li key={id}>
      <a href={fam(id)}>{group(id).label.en}</a>
    </li>
  );
  return (
    <div className="px-map">
      <p className="px-map-label">Along the data flow</p>
      <ol className="px-map-stages">{["ingestion", "data-value", "storage"].map(link)}</ol>
      <p className="px-map-label">Across every stage</p>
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

export function Overview({
  lang,
  catalog,
  libraryHref,
}: {
  lang: ContentLang;
  catalog: Catalog | null;
  libraryHref: string;
}) {
  const w = words(lang);
  const vi = lang === "vi";
  const L = <T,>(v: T, e: T): T => (vi ? v : e);
  const idem = statsOf(catalog, PATTERN_GROUPS[0]);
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
            <PipelineRisks />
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
            labels={["After run 1", "After the retry (append)"]}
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
            <p>
              Định nghĩa ở trên còn rộng. Trong chương mở đầu của cuốn{" "}
              <em>Data Engineering Design Patterns</em>, Bartosz Konieczny nêu những đặc điểm khiến
              một lời giải trở thành pattern. Dưới đây là các đặc điểm đó, minh họa bằng ví dụ của
              Chalkline.
            </p>,
            <p>
              The definition above is broad. In the opening chapter of{" "}
              <em>Data Engineering Design Patterns</em>, Bartosz Konieczny lists the traits that
              turn a solution into a pattern. Here they are, illustrated with Chalkline's own
              examples.
            </p>,
          )}
          {L(
            <dl className="px-traits">
              <div>
                <dt>
                  Khuôn mẫu định sẵn, tùy biến được{" "}
                  <span>Predefined and customizable template</span>
                </dt>
                <dd>
                  Pattern cố định hình dạng của lời giải và để phần chi tiết cho bạn. Data Overwrite
                  luôn là "mỗi lần chạy thay trọn phạm vi của nó"; phạm vi là một ngày hay một giờ,
                  ghi bằng <code>overwritePartitions()</code> trên Iceberg hay{" "}
                  <code>replaceWhere</code> trên Delta là phần bạn quyết định.
                </dd>
              </div>
              <div>
                <dt>
                  Gắn với bối cảnh <span>Contextualization</span>
                </dt>
                <dd>
                  Pattern chỉ đúng trong bối cảnh của nó. Thay trọn partition hợp với job tính lại
                  cả ngày. Với bảng 50 triệu khách mà mỗi ngày chỉ 20 nghìn dòng đổi, cùng ý tưởng
                  đó buộc đọc và ghi lại cả bảng, và một pattern khác như Merger hợp hơn.
                </dd>
              </div>
              <div>
                <dt>
                  Tái sử dụng được <span>Reusability</span>
                </dt>
                <dd>
                  Cùng một pattern xuất hiện ở nhiều công cụ và nhiều đội. Dead-Letter có thể là một
                  topic Kafka riêng cho một consumer, một bảng cách ly cho job Spark batch, hay một
                  side output trong Flink. Hiểu nó một lần là nhận ra nó ở mọi nơi.
                </dd>
              </div>
              <div>
                <dt>
                  Hệ quả <span>Consequences</span>
                </dt>
                <dd>
                  Pattern nào cũng có giá. Data Overwrite tính lại cả phạm vi dù chỉ vài dòng đổi;
                  Dead-Letter để lại một hàng đợi cần theo dõi và replay. Biết hệ quả trước là biết
                  trước việc phải làm tiếp.
                </dd>
              </div>
              <div>
                <dt>
                  Tiết kiệm thời gian, ngôn ngữ chung <span>Time saving and common vocabulary</span>
                </dt>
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
                <dt>Predefined and customizable template</dt>
                <dd>
                  A pattern fixes the shape of the solution and leaves the details to you. Data
                  Overwrite is always "each run replaces its whole scope"; whether the scope is a
                  day or an hour, and whether you write with <code>overwritePartitions()</code> on
                  Iceberg or <code>replaceWhere</code> on Delta, is yours to decide.
                </dd>
              </div>
              <div>
                <dt>Contextualization</dt>
                <dd>
                  A pattern is right only in its context. Replacing a whole partition suits a job
                  that recomputes a full day. For a table of 50 million customers where 20 thousand
                  rows change a day, the same idea means rereading and rewriting the whole table,
                  and another pattern such as Merger fits better.
                </dd>
              </div>
              <div>
                <dt>Reusability</dt>
                <dd>
                  The same pattern turns up across tools and teams. Dead-Letter can be a separate
                  Kafka topic for a consumer, a quarantine table for a Spark batch job, or a side
                  output in Flink. Understand it once and you recognise it everywhere.
                </dd>
              </div>
              <div>
                <dt>Consequences</dt>
                <dd>
                  Every pattern has a cost. Data Overwrite recomputes the whole scope even when only
                  a few rows change; Dead-Letter leaves a queue that someone must watch and replay.
                  Knowing the consequences up front tells you the work that comes next.
                </dd>
              </div>
              <div>
                <dt>Time saving and common vocabulary</dt>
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
          <Note title={L("Ghi chú kỹ thuật", "Technical note")}>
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
          {L(
            <p>
              Các đặc điểm ở phần trước cho biết pattern là gì. Khi luyện System Design, bạn cần
              thêm một cách đặt câu hỏi để biết một pattern có hợp với bài toán trước mặt hay không.
              Chalkline dùng khung sáu phần dưới đây cho mọi bài đọc và câu hỏi. Đây là khung do
              Chalkline đề ra cho bối cảnh phỏng vấn, không phải cấu trúc của cuốn sách. Hai phần
              đầu mô tả tình huống, hai phần giữa mô tả lời giải và giới hạn của nó, hai phần cuối
              mô tả cái giá và cách hiện thực.
            </p>,
            <p>
              The traits above say what a pattern is. In system design practice you also need a way
              of asking whether a pattern fits the problem in front of you. Chalkline uses the
              six-part framework below for every reading and question. It is Chalkline's framework,
              built for the interview setting, not the book's structure. The first two parts
              describe the situation, the middle two the solution and its limits, the last two its
              cost and how it is built.
            </p>,
          )}
          <Figure
            n={3}
            lang={lang}
            caption={L(
              "Khung Chalkline dùng để phân tích một pattern.",
              "The framework Chalkline uses to analyze a pattern.",
            )}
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
            <DeadLetter />
          </Figure>
          <p>{L("Phân tích Dead-Letter theo khung đó:", "Dead-Letter through that framework:")}</p>
          <Compare
            head={vi ? ["Phần", "Dead-Letter"] : ["Part", "Dead-Letter"]}
            rows={[
              [
                "Context & Problem",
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
                "Constraints",
                L(
                  "Dashboard cần dữ liệu trong 5 phút. Tạm bỏ qua một record là chấp nhận được, nhưng không được mất dấu nó.",
                  "The dashboard needs data within 5 minutes. Skipping a record for a while is acceptable; losing track of it is not.",
                ),
              ],
              [
                "Solution & Mechanism",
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
                "Applicability",
                L(
                  "Khi các record độc lập với nhau và có thể xử lý muộn.",
                  "When records are independent and can be processed late.",
                ),
              ],
              [
                "Consequences & Trade-offs",
                L(
                  "Đổi lại việc pipeline không dừng: cần cảnh báo theo tỷ lệ lỗi và quy trình sửa, replay; bảng đích thiếu những record đang nằm trong hàng đợi.",
                  "In exchange for a pipeline that keeps going: you need alerting on the error rate and a fix-and-replay process, and the target lacks whatever sits in the queue.",
                ),
              ],
              [
                "Implementation",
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
              Dòng Applicability là dòng quan trọng nhất. Dead-Letter giả định rằng tạm bỏ qua một
              record không làm sai kết quả. Với sổ cái giao dịch, giả định này không đúng: thiếu một
              bút toán thì số dư sai ngay, và dừng pipeline có khi lại là lựa chọn đúng. Cùng một
              vấn đề kỹ thuật, khác ràng buộc thì lời giải khác.
            </p>,
            <p>
              The Applicability row matters most. Dead-Letter assumes that setting a record aside
              does not make the result wrong. For a transaction ledger that assumption fails: one
              missing entry and the balance is wrong at once, so stopping the pipeline may be the
              right call. Same technical problem, different constraints, different solution.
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
              Chalkline chia pattern thành chín nhóm theo loại vấn đề chúng giải quyết; cách chia
              này tham khảo cuốn sách của Bartosz Konieczny. Các nhóm không phải các bước nối tiếp
              nhau của pipeline. Ba nhóm đi theo dòng chảy của dữ liệu, từ lúc đưa vào tới lúc lưu
              trữ; sáu nhóm còn lại là những mối quan tâm cắt ngang, áp lên mọi bước.
            </p>,
            <p>
              Chalkline groups patterns into nine families by the kind of problem they solve; the
              grouping follows Bartosz Konieczny's book. The families are not consecutive steps of a
              pipeline. Three follow the flow of data, from intake to storage; the other six are
              concerns that cut across every step.
            </p>,
          )}
          <Figure n={5} lang={lang} caption={L("Chín nhóm pattern.", "The nine pattern families.")}>
            <Landscape />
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
          {L(
            <p>
              Trong vòng System Design cho Data Engineer, người phỏng vấn thường không hỏi thẳng tên
              pattern. Họ mô tả một hệ thống rồi hỏi tiếp: "job chạy lại thì sao?", "dữ liệu đến trễ
              hai ngày thì sao?", "backfill có đè lên dữ liệu mới không?". Thứ họ chấm là cách bạn
              suy luận từ ràng buộc tới lời giải. Một câu trả lời tốt thường đi qua bốn bước: làm rõ
              ràng buộc như khối lượng, độ trễ và việc chạy lại; chỉ ra failure mode; chọn cơ chế và
              gọi tên pattern; rồi nói cái giá và khi nào bạn sẽ đổi lời giải.
            </p>,
            <p>
              In a Data Engineering system design round, interviewers rarely ask for a pattern by
              name. They describe a system and follow up: "what if the job re-runs?", "what if data
              arrives two days late?", "will the backfill overwrite newer data?". What they assess
              is how you reason from constraints to a solution. A good answer usually takes four
              steps: clarify the constraints such as volume, latency and re-runs; name the failure
              mode; choose a mechanism and name the pattern; then state the cost and when you would
              change the solution.
            </p>,
          )}
          <Figure
            n={6}
            lang={lang}
            caption={L(
              "Tên pattern xuất hiện ở bước ba, sau khi vấn đề đã rõ.",
              "The pattern's name comes at step three, once the problem is clear.",
            )}
          >
            <Flow
              label="Answer steps"
              steps={[
                { title: "Constraints" },
                { title: "Failure mode" },
                { title: "Mechanism" },
                { title: "Trade-off" },
              ]}
            />
          </Figure>
          <p>
            {L(
              "Cùng một câu hỏi, hai câu trả lời cho thấy khác biệt đó:",
              "Two answers to the same question show the difference:",
            )}
          </p>
          <Compare
            head={vi ? ["", "Câu trả lời"] : ["", "Answer"]}
            rows={[
              [
                L("Câu hỏi", "Question"),
                L(
                  '"Nếu job doanh thu bị Airflow retry thì sao?"',
                  '"What if Airflow retries the revenue job?"',
                ),
              ],
              [
                L("Yếu", "Weak"),
                L(
                  '"Em làm job idempotent nên retry không sao ạ." Đúng từ khóa nhưng không có cơ chế, nên người phỏng vấn không biết bạn có hiểu không.',
                  '"The job is idempotent, so retries are fine." The right keyword with no mechanism, so the interviewer cannot tell whether you understand it.',
                ),
              ],
              [
                L("Tốt", "Strong"),
                L(
                  '"Job ghi theo partition ngày. Mỗi lần chạy tính lại cả ngày từ nguồn rồi thay đúng partition đó, nên retry ra cùng kết quả. Cái giá là luôn phải tính lại cả ngày. Nếu nguồn chỉ cho thay đổi chứ không cho cả ngày, em sẽ chuyển sang MERGE theo khóa."',
                  '"The job writes by date partition. Each run recomputes the whole day from the source and replaces that partition, so a retry gives the same result. The cost is always recomputing the day. If the source only gave changes rather than the full day, I\'d switch to a MERGE on the key."',
                ),
              ],
            ]}
          />
          {L(
            <p>
              Câu trả lời thứ hai đi đủ bốn bước mà không cần nói "Data Overwrite". Tên pattern là
              lối tắt để hai người hiểu nhau nhanh, không phải bản thân câu trả lời. Mỗi nhóm trong
              thư viện được tổ chức theo tinh thần đó: bài đọc giải thích cơ chế và trade-off, câu
              hỏi phỏng vấn tập nhận ra failure mode, còn case thiết kế buộc bạn ghép nhiều quyết
              định trong cùng một hệ thống.
              {idem && (
                <>
                  {" "}
                  Nhóm <a href={fam("idempotency")}>Idempotency</a> hiện có {idem.patterns} pattern
                  và {idem.questions} câu hỏi, là điểm bắt đầu tốt nhất.
                </>
              )}
            </p>,
            <p>
              The second answer covers all four steps without saying "Data Overwrite". A pattern's
              name is a shortcut for two people to understand each other quickly, not the answer
              itself. Each family in the library is built the same way: the reading explains the
              mechanism and trade-offs, the interview questions train you to spot failure modes, and
              the design cases make you combine several decisions in one system.
              {idem && (
                <>
                  {" "}
                  <a href={fam("idempotency")}>Idempotency</a> currently has {idem.patterns}{" "}
                  patterns and {idem.questions} questions, and is the best place to start.
                </>
              )}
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
                'Chương 1, "Introducing Data Engineering Design Patterns", là tài liệu tham khảo về khái niệm. Ví dụ và diễn giải là của Chalkline.',
                'Chapter 1, "Introducing Data Engineering Design Patterns", is the conceptual reference. Examples and explanations are Chalkline\'s own.',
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

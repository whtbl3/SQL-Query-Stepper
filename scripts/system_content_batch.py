"""Copied from specs/067-system-interview/incoming/batch/ for local review (2026-12-05).
Figures without a component yet are left out here; the incoming file keeps the ::fig lines.
"""

"""System Design content (spec 067): the Batch area.

Written 2026-12-05 by Claude Opus 5.5 from official docs (Spark 4.3, Hadoop, the MapReduce paper,
Flink 2.3, Parquet, ORC, Avro, Trino, DuckDB). Running example: the home-goods shop from the
Modeling area keeps web events (clickstream) and order lines as Parquet in a data lake, about
40 GB of events a day. Numbers are illustrative.
"""

from system_content import J, M, S, bilingual, opt, vi

G = "area:batch"


def P(slug: str) -> str:
    return f"{G}/{slug}"


def src(title: str, url: str, note: str) -> dict:
    return {"title": title, "url": url, "note": note}


SPARK = "https://spark.apache.org/docs/latest"
SRC_FLINK_LEARN = src("Learn Flink: overview (Apache Flink 2.3)", "https://nightlies.apache.org/flink/flink-docs-release-2.3/docs/learn-flink/overview/", "Bounded and unbounded streams; what batch can do that streaming cannot.")
SRC_SPARK_SS = src("Structured Streaming Programming Guide (Spark)", f"{SPARK}/streaming/index.html", "Write streaming like batch; micro-batch by default, latency down to about 100 ms.")
SRC_MR_PAPER = src("MapReduce: Simplified Data Processing on Large Clusters (Google Research)", "https://research.google/pubs/mapreduce-simplified-data-processing-on-large-clusters/", "The original map and reduce model.")
SRC_HADOOP_MR = src("MapReduce Tutorial (Apache Hadoop)", "https://hadoop.apache.org/docs/stable/hadoop-mapreduce-client/hadoop-mapreduce-client-core/MapReduceTutorial.html", "Job input and output live on the file system; chaining jobs.")
SRC_SPARK_RDD = src("RDD Programming Guide (Spark)", f"{SPARK}/rdd-programming-guide.html", "Lazy transformations, actions, persisting in memory.")
SRC_SPARK_SHUFFLE = src("Shuffle operations (Spark)", f"{SPARK}/rdd-programming-guide.html#shuffle-operations", "What a shuffle is, which operations cause one and why it is costly.")
SRC_SPARK_CLUSTER = src("Cluster Mode Overview (Spark)", f"{SPARK}/cluster-overview.html", "Driver, executors and tasks.")
SRC_SPARK_TUNING = src("Performance Tuning (Spark SQL)", f"{SPARK}/sql-performance-tuning.html", "Shuffle partitions, file partition size, broadcast joins, AQE and skew joins.")
SRC_SPARK_PARQUET = src("Parquet Files (Spark SQL)", f"{SPARK}/sql-data-sources-parquet.html", "Partition discovery from col=value directories; schema merging.")
SRC_PARQUET_CONCEPTS = src("Parquet concepts (Apache Parquet)", "https://parquet.apache.org/docs/concepts/", "Row groups, column chunks and pages.")
SRC_PARQUET_FORMAT = src("Parquet file format (Apache Parquet)", "https://parquet.apache.org/docs/file-format/", "Metadata is written after the data; readers read it first.")
SRC_ORC = src("ORC documentation (Apache ORC)", "https://orc.apache.org/docs/", "Type-aware columnar format with indexes for predicate pushdown.")
SRC_AVRO = src("Apache Avro documentation", "https://avro.apache.org/docs/", "Row-oriented binary format; the writer's schema always travels with the data.")
SRC_AVRO_SPEC = src("Avro specification: schema resolution", "https://avro.apache.org/docs/1.12.0/specification/", "Reading data with a different but compatible schema.")
SRC_TRINO_CONCEPTS = src("Trino concepts", "https://trino.io/docs/current/overview/concepts.html", "Coordinator, workers, connectors, catalogs, splits.")
SRC_TRINO_USE = src("Trino use cases", "https://trino.io/docs/current/overview/use-cases.html", "What Trino is and is not: not an OLTP database.")
SRC_TRINO_FTE = src("Fault-tolerant execution (Trino)", "https://trino.io/docs/current/admin/fault-tolerant-execution.html", "By default a node failure fails the query; retries are opt-in.")
SRC_DUCKDB_WHY = src("Why DuckDB", "https://duckdb.org/why_duckdb", "In-process, no server, built for analytical queries.")
SRC_DUCKDB_PARQUET = src("Reading and writing Parquet files (DuckDB)", "https://duckdb.org/docs/stable/data/parquet/overview", "Filter and projection pushdown into Parquet scans.")


NODES = [
    {
        "id": G,
        "kind": "group",
        "title": vi("Batch"),
        "summary": bilingual(
            "Xử lý dữ liệu theo từng mẻ lớn: khi nào batch là đủ, Spark chia việc thế nào, vì sao shuffle đắt, chọn định dạng file nào, và khi nào một engine nhỏ là đủ.",
            "Processing data in large chunks: when batch is enough, how Spark splits work, why shuffles are costly, which file format to pick, and when a small engine will do.",
        ),
        "reading": bilingual(
            """
## Vì sao cần học phần này

Cửa hàng đồ gia dụng ghi lại mọi sự kiện trên web: xem sản phẩm, thêm vào giỏ, thanh toán. Mỗi ngày khoảng 40 GB, lưu thành file Parquet trong data lake. Mỗi đêm một job Spark đọc sự kiện của hôm qua, ghép với đơn hàng, và dựng bảng phễu chuyển đổi cho team marketing.

Job từng chạy 25 phút. Sau đợt khuyến mãi, nó chạy 4 tiếng rồi hỏng vì một executor hết bộ nhớ. Không có dòng code nào sai. Lỗi nằm ở cách dữ liệu được chia và di chuyển giữa các máy. Phần lớn câu hỏi về batch trong phỏng vấn xoay quanh đúng loại vấn đề này.

## Các chủ đề

1. **Batch và streaming**: khác nhau ở đâu, và khi nào dữ liệu trễ vài giờ là chấp nhận được.
2. **Từ MapReduce tới Spark**: ý tưởng map và reduce, và vì sao Spark nhanh hơn khi pipeline có nhiều bước.
3. **Shuffle và partition**: việc tốn kém nhất trong một job phân tán, cách chia partition, và dữ liệu lệch.
4. **Định dạng file**: Parquet, ORC, Avro, và vì sao CSV không hợp cho phân tích.
5. **Trino và DuckDB**: khi nào cần cả một cluster, khi nào một engine chạy trong process là đủ.

## Nên học theo thứ tự nào

Bắt đầu bằng batch và streaming, vì đó là quyết định đầu tiên khi thiết kế pipeline. Sau đó học MapReduce và Spark để hiểu một job được chia thành task thế nào. Shuffle là bài khó nhất, nên đọc sau khi đã nắm Spark. Định dạng file và engine truy vấn đi cuối. Chúng quyết định job đọc bao nhiêu dữ liệu và chạy ở đâu. Case cuối mảng ghép cả năm phần vào một job clickstream hằng đêm.

Mọi bài dùng chung dữ liệu clickstream của cửa hàng. Các con số là minh họa.

Liên quan: trang công cụ Spark có link tài liệu chi tiết. Mảng Streaming nói kỹ về xử lý theo thời gian thực. Trang công cụ Lakehouse nói về Iceberg và Delta, hai lớp bảng nằm trên file Parquet.
""",
            """
## Why this matters

The home-goods shop records every web event: product views, add-to-cart, checkout. About 40 GB a day, stored as Parquet files in a data lake. Every night a Spark job reads yesterday's events, joins them with orders and builds a conversion funnel table for marketing.

The job used to take 25 minutes. After a sale it ran for 4 hours and then failed when an executor ran out of memory. No line of code was wrong. The problem was how data was split and moved between machines. Most batch interview questions are about exactly this kind of problem.

## The topics

1. **Batch and streaming**: how they differ, and when data a few hours late is acceptable.
2. **From MapReduce to Spark**: the map and reduce idea, and why Spark is faster when a pipeline has many steps.
3. **Shuffles and partitions**: the most expensive part of a distributed job, how partitions are sized, and skewed data.
4. **File formats**: Parquet, ORC, Avro, and why CSV is a poor fit for analytics.
5. **Trino and DuckDB**: when you need a whole cluster and when an in-process engine is enough.

## Suggested order

Start with batch versus streaming, the first decision in any pipeline design. Then MapReduce and Spark, to see how a job becomes tasks. Shuffles are the hardest topic, so read them once Spark is clear. File formats and query engines come last; they decide how much data a job reads and where it runs. The case at the end puts all five into one nightly clickstream job.

Every topic uses the shop's clickstream data. Numbers are illustrative.

Related: the Spark tool page has detailed doc links. The Streaming area covers real-time processing in depth. The Lakehouse tool page covers Iceberg and Delta, the table layers on top of Parquet files.
""",
        ),
        "subgroups": [
            {"label": bilingual("Mô hình xử lý", "Processing models"), "items": ["batch-vs-streaming", "mapreduce-to-spark"]},
            {"label": bilingual("Hiệu năng", "Performance"), "items": ["shuffle-partition", "file-formats", "trino-duckdb"]},
        ],
        "sources": [SRC_FLINK_LEARN, SRC_SPARK_RDD, SRC_SPARK_TUNING, SRC_PARQUET_CONCEPTS, SRC_TRINO_USE],
    },
    {
        "id": P("batch-vs-streaming"),
        "kind": "pattern",
        "group": G,
        "title": vi("Batch và streaming"),
        "summary": bilingual(
            "Batch xử lý một tập dữ liệu đã đủ, streaming xử lý dữ liệu không bao giờ kết thúc. Chọn theo độ trễ mà người dùng thật sự cần, không theo công nghệ.",
            "Batch processes a complete dataset; streaming processes data that never ends. Choose by the latency users actually need, not by the technology.",
        ),
        "reading": bilingual(
            """
## Vấn đề: marketing muốn số "real-time"

Team marketing xem phễu chuyển đổi mỗi sáng, từ một job batch chạy lúc 2 giờ. Một hôm trưởng nhóm yêu cầu dashboard "real-time". Một kỹ sư đề xuất dựng Kafka và Flink, ước tính 3 tháng. Khi hỏi kỹ, hóa ra marketing chỉ cần số mới mỗi giờ để chỉnh ngân sách quảng cáo trong ngày, chứ không cần từng giây.

## Bounded và unbounded

Tài liệu Flink chia dữ liệu thành hai loại. **Bounded**: có điểm bắt đầu và kết thúc, như sự kiện của ngày hôm qua. **Unbounded**: về liên tục, về lý thuyết không bao giờ kết thúc, như sự kiện đang xảy ra trên web.

**Batch** xử lý dữ liệu bounded. Vì đã có đủ dữ liệu, job có thể đọc hết rồi mới tính: sắp xếp toàn bộ, tính thống kê trên cả tập, hay dựng một báo cáo tổng kết. **Streaming** xử lý dữ liệu unbounded. Nó phải tính liên tục khi dữ liệu tới, và không bao giờ có lúc "đã đủ" để sắp xếp toàn bộ.

Ranh giới không cứng. Spark Structured Streaming cho viết code streaming giống hệt code batch trên DataFrame. Mặc định nó chạy theo **micro-batch**: chia dòng dữ liệu thành các mẻ nhỏ liên tiếp, độ trễ thấp nhất khoảng 100 mili giây. Một job batch chạy mỗi giờ thì cũng là micro-batch, chỉ có mẻ lớn hơn.

::fig bt-latency-spectrum

## Chọn thế nào

Câu hỏi đầu tiên là: **người dùng hành động trên con số sau bao lâu?**

- Báo cáo tài chính cuối ngày, phễu xem mỗi sáng: batch hằng đêm là đủ.
- Chỉnh ngân sách quảng cáo vài lần trong ngày: batch mỗi giờ, hoặc micro-batch mỗi 15 phút.
- Chặn giao dịch gian lận trước khi duyệt: phải streaming, độ trễ tính bằng giây.

Batch dễ hơn ở mọi mặt. Chạy lại một ngày chỉ là chạy lại job với ngày đó. Dữ liệu đến trễ thì lần chạy sau sẽ có. Kiểm tra chất lượng trên một tập đã đủ cũng đơn giản. Streaming phải lo trạng thái, dữ liệu đến trễ, và chạy liên tục không được dừng.

## Sai ở đâu

| Thời điểm | Việc xảy ra | Người dùng thấy gì |
|---|---|---|
| Tháng 1 | Dựng Kafka + Flink cho dashboard "real-time" | Marketing chờ 3 tháng |
| Tháng 4 | Dashboard cập nhật từng giây | Marketing vẫn chỉ xem mỗi giờ |
| Tháng 5 | Sự kiện từ app di động đến trễ vài giờ, job stream đã đóng cửa sổ | Số của hôm qua thấp hơn job batch cũ 3% |
| Tháng 6 | Chuyển về batch mỗi giờ, đọc lại 3 giờ gần nhất mỗi lần | Số khớp, chi phí vận hành giảm nhiều |

## Trade-off và khi nào chọn cách khác

Batch có độ trễ bằng chu kỳ chạy cộng thời gian chạy. Streaming có độ trễ thấp nhưng tốn công vận hành hơn nhiều. Nếu cần cả hai, ví dụ số gần đúng trong ngày và số chốt cuối ngày, có thể chạy streaming cho dashboard và batch để chốt số. Đổi lại phải giữ logic ở hai nơi cho khớp nhau.

## Phỏng vấn hay hỏi gì

- *"Khi nào chọn streaming thay batch?"* Khi có người hoặc hệ thống hành động trên dữ liệu trong vài giây hoặc vài phút. Hỏi lại yêu cầu độ trễ thật trước khi chọn.
- *"Batch mỗi giờ có phải streaming không?"* Không. Đó là batch với chu kỳ ngắn. Ranh giới nằm ở chỗ dữ liệu được coi là có giới hạn hay không.
- *"Dữ liệu đến trễ xử lý thế nào trong batch?"* Mỗi lần chạy đọc lại một khoảng thời gian gần đây và ghi đè kết quả của khoảng đó.
""",
            """
## The problem: marketing wants "real-time" numbers

Marketing reads the conversion funnel every morning from a batch job that runs at 2 a.m. One day the team lead asks for a "real-time" dashboard. An engineer proposes Kafka and Flink, estimated at 3 months. On closer questioning, marketing only needs fresh numbers every hour to adjust ad budgets during the day, not every second.

## Bounded and unbounded

The Flink docs split data into two kinds. **Bounded** data has a start and an end, like yesterday's events. **Unbounded** data keeps arriving and in principle never ends, like events happening on the site right now.

**Batch** processes bounded data. Because all the data is there, the job can read everything before computing: sort it all, compute statistics over the whole set, or produce a summary report. **Streaming** processes unbounded data. It must compute continuously as data arrives, and there is never a moment when the data is "complete" enough to sort it all.

The line is not hard. Spark Structured Streaming lets you write streaming code exactly like batch code on DataFrames. By default it runs as **micro-batches**: the stream is cut into small consecutive batches, with latency as low as about 100 milliseconds. An hourly batch job is also a micro-batch, just a bigger one.

::fig bt-latency-spectrum

## How to choose

The first question is: **how soon do users act on the number?**

- End-of-day financial reports, a funnel read each morning: nightly batch is enough.
- Adjusting ad budgets a few times a day: hourly batch, or micro-batches every 15 minutes.
- Blocking fraudulent payments before approval: streaming, with latency in seconds.

Batch is easier in every way. Rerunning a day means running the job for that day again. Late data shows up in the next run. Checking quality on a complete set is simple. Streaming has to handle state, late data and running without stopping.

## What goes wrong

| When | What happens | What users see |
|---|---|---|
| January | Build Kafka + Flink for a "real-time" dashboard | Marketing waits 3 months |
| April | Dashboard updates every second | Marketing still looks once an hour |
| May | App events arrive hours late, the stream job has closed its windows | Yesterday's numbers 3% below the old batch job |
| June | Switch to hourly batch, rereading the last 3 hours each run | Numbers match, operating cost drops sharply |

## Trade-offs and alternatives

Batch latency is the run interval plus the run time. Streaming has low latency but costs much more to operate. If you need both, such as approximate numbers during the day and final numbers at night, run streaming for the dashboard and batch to finalise, at the cost of keeping logic in two places in sync.

## What interviews ask

- *"When do you choose streaming over batch?"* When a person or system acts on the data within seconds or minutes. Ask for the real latency requirement first.
- *"Is hourly batch streaming?"* No, it is batch on a short cycle. The line is whether the data is treated as bounded.
- *"How does batch handle late data?"* Each run rereads a recent window and overwrites the results for that window.
""",
        ),
        "sources": [SRC_FLINK_LEARN, SRC_SPARK_SS],
    },
    {
        "id": P("mapreduce-to-spark"),
        "kind": "pattern",
        "group": G,
        "title": vi("Từ MapReduce tới Spark"),
        "summary": bilingual(
            "MapReduce chia việc thành map và reduce chạy song song trên nhiều máy. Spark giữ ý tưởng đó, nhưng giữ dữ liệu trung gian trong bộ nhớ và lập kế hoạch cho cả pipeline trước khi chạy.",
            "MapReduce splits work into parallel map and reduce steps across many machines. Spark keeps the idea but holds intermediate data in memory and plans the whole pipeline before running it.",
        ),
        "reading": bilingual(
            """
## Vấn đề: năm bước, năm lần ghi đĩa

Hệ thống cũ của cửa hàng dựng phễu chuyển đổi bằng năm job Hadoop MapReduce nối nhau: lọc sự kiện, gộp theo phiên, ghép với đơn hàng, tính phễu, xếp hạng sản phẩm. Mỗi job đọc input từ HDFS và ghi output ra HDFS cho job sau. Cả chuỗi mất gần 2 tiếng, phần lớn là đọc và ghi đĩa. Khi job thứ ba hỏng, script điều phối phải tự biết chạy lại từ đâu.

## MapReduce

Bài báo MapReduce của Google mô tả một mô hình đơn giản. Người viết chỉ cần hai hàm:

- **map**: nhận một cặp key/value và sinh ra các cặp key/value trung gian. Ví dụ, mỗi sự kiện sinh ra `(product_id, 1)`.
- **reduce**: nhận tất cả giá trị của cùng một key và gộp lại. Ví dụ, cộng các số 1 của mỗi `product_id` để ra lượt xem.

Hệ thống tự chia dữ liệu cho nhiều máy, tự chạy lại task hỏng, và tự chuyển các cặp cùng key về cùng một máy để reduce. Bước chuyển đó chính là **shuffle**. Theo tài liệu Hadoop, input và output của job thường nằm trên file system. Việc nào cần nhiều bước thì nối nhiều job, output của job trước làm input của job sau, và client phải tự lo job nào xong hay hỏng.

## Spark làm khác ở đâu

Spark giữ ý tưởng chia dữ liệu và chạy song song, nhưng đổi ba điểm:

1. **Lazy evaluation.** Theo tài liệu Spark, mọi transformation như `filter`, `join`, `groupBy` đều lazy. Spark chỉ ghi nhớ chúng. Khi gặp một action như `write` hay `count`, nó mới lập kế hoạch cho cả chuỗi rồi chạy. Năm bước trên thành một job, và Spark tự quyết bước nào gộp chung được.
2. **Giữ dữ liệu trong bộ nhớ.** Kết quả trung gian giữa các bước nằm trong bộ nhớ của executor khi có thể, không phải ghi ra HDFS. Dữ liệu dùng lại nhiều lần có thể `cache()`. Tài liệu Spark nói các action sau thường nhanh hơn trên 10 lần.
3. **Executor sống suốt application.** Mỗi application có executor riêng, chạy từ đầu tới cuối, nhận nhiều task. Không phải khởi động lại tiến trình cho mỗi bước.

Shuffle vẫn còn. Bất kỳ phép `groupBy` hay `join` nào cần gom dữ liệu cùng key về một chỗ vẫn phải chuyển dữ liệu qua mạng. Bài sau nói kỹ về chuyện này.

::fig bt-mr-vs-spark

## Sai ở đâu

| Thời điểm | Việc xảy ra | Người dùng thấy gì |
|---|---|---|
| Năm đầu | Năm job MapReduce nối nhau, mỗi job ghi HDFS | Phễu có lúc 9 giờ sáng |
| Chuyển Spark | Viết lại thành một job DataFrame | Chạy 25 phút |
| Tuần sau | Gọi `count()` sau mỗi bước để in log số dòng | Job lên 70 phút vì mỗi action chạy lại chuỗi từ đầu |
| Sửa | Bỏ các `count()` thừa, `cache()` bảng phiên được dùng hai lần | Về lại khoảng 25 phút |

## Trade-off và khi nào chọn cách khác

Giữ dữ liệu trong bộ nhớ cần executor có đủ RAM. Khi không đủ, Spark ghi tràn ra đĩa và chậm đi. `cache()` không miễn phí: nó chiếm bộ nhớ mà các bước khác có thể cần, nên chỉ cache thứ được dùng lại nhiều lần. MapReduce ít được viết mới ngày nay, nhưng hiểu nó giúp hiểu vì sao shuffle tồn tại.

## Phỏng vấn hay hỏi gì

- *"Vì sao Spark nhanh hơn MapReduce?"* Giữ dữ liệu trung gian trong bộ nhớ thay vì ghi đĩa giữa các job, lập kế hoạch cho cả chuỗi nhờ lazy evaluation, và executor sống lâu.
- *"Transformation khác action thế nào?"* Transformation chỉ được ghi nhớ. Action mới làm Spark thật sự chạy.
- *"Khi nào nên cache?"* Khi một DataFrame được dùng lại bởi nhiều action, và có đủ bộ nhớ.
""",
            """
## The problem: five steps, five disk writes

The shop's old system built the funnel with five chained Hadoop MapReduce jobs: filter events, group by session, join with orders, compute the funnel, rank products. Each job read its input from HDFS and wrote its output to HDFS for the next one. The whole chain took nearly 2 hours, mostly reading and writing disk. When the third job failed, the orchestration script had to work out where to restart.

## MapReduce

Google's MapReduce paper describes a simple model. You write two functions:

- **map** takes a key/value pair and emits intermediate key/value pairs. For example, each event emits `(product_id, 1)`.
- **reduce** takes all values for one key and combines them. For example, it sums the ones for each `product_id` to get view counts.

The system splits the data across machines, reruns failed tasks, and moves all pairs with the same key to the same machine for the reduce. That move is the **shuffle**. Per the Hadoop docs, job input and output usually live on the file system. Multi-step work means chaining jobs, each job's output becoming the next one's input, and the client has to track which jobs succeeded or failed.

## What Spark does differently

Spark keeps the split-and-parallelise idea but changes three things:

1. **Lazy evaluation.** Per the Spark docs, all transformations such as `filter`, `join` and `groupBy` are lazy; Spark just remembers them. Only an action such as `write` or `count` makes it plan the whole chain and run it. The five steps become one job, and Spark decides which steps can run together.
2. **Data stays in memory.** Intermediate results between steps stay in executor memory where possible instead of going to HDFS. Data used many times can be `cache()`d; the Spark docs say later actions are often more than 10 times faster.
3. **Executors live for the whole application.** Each application gets its own executors that run from start to finish and take many tasks. No process restarts per step.

The shuffle remains. Any `groupBy` or `join` that has to bring rows with the same key together still moves data over the network. The next topic covers this.

::fig bt-mr-vs-spark

## What goes wrong

| When | What happens | What users see |
|---|---|---|
| Year one | Five chained MapReduce jobs, each writing HDFS | Funnel sometimes ready at 9 a.m. |
| Move to Spark | Rewritten as one DataFrame job | Runs in 25 minutes |
| Next week | `count()` after every step to log row counts | Job goes to 70 minutes; each action reruns the chain |
| Fix | Drop the extra `count()` calls, `cache()` the session table used twice | Back to about 25 minutes |

## Trade-offs and alternatives

Keeping data in memory needs executors with enough RAM; when it runs out, Spark spills to disk and slows down. `cache()` is not free: it takes memory other steps may need, so cache only what is reused. MapReduce is rarely written new today, but understanding it explains why the shuffle exists.

## What interviews ask

- *"Why is Spark faster than MapReduce?"* Intermediate data stays in memory instead of disk between jobs, lazy evaluation plans the whole chain, and executors are long-lived.
- *"How do transformations differ from actions?"* Transformations are only recorded; actions make Spark actually run.
- *"When should you cache?"* When a DataFrame is reused by several actions and there is memory to spare.
""",
        ),
        "sources": [SRC_MR_PAPER, SRC_HADOOP_MR, SRC_SPARK_RDD, SRC_SPARK_CLUSTER],
    },
    {
        "id": P("shuffle-partition"),
        "kind": "pattern",
        "group": G,
        "title": vi("Shuffle và partition"),
        "summary": bilingual(
            "Shuffle là lúc dữ liệu được chia lại và chuyển qua mạng, phần đắt nhất của một job phân tán. Hiểu partition, broadcast join và dữ liệu lệch là hiểu phần lớn chuyện hiệu năng Spark.",
            "A shuffle redistributes data over the network and is the most expensive part of a distributed job. Understanding partitions, broadcast joins and skew covers most of Spark performance.",
        ),
        "reading": bilingual(
            """
## Vấn đề: một task chạy 4 tiếng

Đêm sau đợt khuyến mãi, job phễu chạy 4 tiếng rồi hỏng. Spark UI cho thấy 199 task của bước join xong trong vài phút, còn một task chạy mãi rồi executor hết bộ nhớ. Task đó nhận toàn bộ sự kiện có `user_id` rỗng: khoảng 30% lượng sự kiện, từ khách chưa đăng nhập.

## Partition và shuffle

Spark chia dữ liệu thành **partition**. Mỗi partition được một task xử lý trên một executor. Khi đọc file, Spark gom file thành partition tối đa khoảng 128 MB (`spark.sql.files.maxPartitionBytes`).

Nhiều phép tính như `filter` hay `select` làm được trên từng partition riêng. Nhưng `groupBy`, `join` hay `repartition` cần mọi dòng cùng key nằm cùng một chỗ. Spark phải chia lại dữ liệu theo key và chuyển giữa các máy. Đó là **shuffle**. Tài liệu Spark nói shuffle đắt vì tốn đọc ghi đĩa, serialize dữ liệu, và truyền qua mạng.

Sau shuffle, số partition mặc định là 200 (`spark.sql.shuffle.partitions`). Với 40 GB, 200 partition là khoảng 200 MB mỗi partition. Với 40 MB thì 200 partition nhỏ xíu, phần lớn thời gian là chi phí quản lý task. **Adaptive Query Execution** (AQE), bật mặc định từ Spark 3.2.0, dùng số liệu lúc chạy để gộp các partition nhỏ sau shuffle lại với nhau.

## Tránh shuffle khi có thể: broadcast join

Join sự kiện 40 GB với bảng sản phẩm 8.000 dòng không cần chia lại cả hai bên. Spark có thể gửi nguyên bảng nhỏ tới mọi executor, rồi mỗi partition sự kiện join tại chỗ. Đó là **broadcast join**. Spark tự làm khi một bên nhỏ hơn `spark.sql.autoBroadcastJoinThreshold`, mặc định 10 MB. Có thể ép bằng hint `BROADCAST`. AQE cũng có thể đổi sang broadcast join lúc chạy nếu thấy một bên thực tế nhỏ.

## Dữ liệu lệch

Shuffle theo key gửi mọi dòng cùng key về cùng một partition. Nếu một key chiếm 30% dữ liệu, một task phải làm 30% công việc. Đó là **skew**. Cách xử lý:

- **Lọc hoặc tách key đặc biệt.** Sự kiện có `user_id` rỗng không join được với bảng khách. Tách chúng ra xử lý riêng, không cho vào join.
- **AQE skew join.** Spark tự tách partition lệch quá lớn thành nhiều task nhỏ hơn trong sort-merge join. Tính năng này bật mặc định cùng AQE.
- **Salting.** Thêm một số ngẫu nhiên vào key nóng để rải nó ra nhiều partition, rồi gộp lại sau. Cách này làm tay, chỉ dùng khi các cách trên chưa đủ.

::fig bt-skewed-shuffle

## Partition khi ghi

Khi ghi bảng, `partitionBy("event_date")` tạo thư mục `event_date=2026-03-01/`. Lần đọc sau lọc theo ngày thì chỉ đọc đúng thư mục đó. Chọn cột có quá nhiều giá trị, như `user_id`, sẽ tạo hàng triệu thư mục với file rất nhỏ.

## Sai ở đâu

| Thời điểm | Việc xảy ra | Người dùng thấy gì |
|---|---|---|
| 02:00 | Join sự kiện với khách theo `user_id`; 30% sự kiện có `user_id` rỗng | 199 task xong nhanh |
| 02:10 → 06:00 | Một task nhận mọi dòng rỗng, ghi tràn ra đĩa | Job chưa xong |
| 06:00 | Executor hết bộ nhớ, job hỏng | Phễu không có số |
| Sửa | Tách sự kiện khách vãng lai ra trước join, broadcast bảng sản phẩm | Job 22 phút |

## Trade-off và khi nào chọn cách khác

Broadcast tiết kiệm shuffle nhưng mọi executor phải giữ bảng nhỏ trong bộ nhớ. Broadcast bảng vài GB có thể làm hỏng job. Tăng số partition làm mỗi task nhỏ đi nhưng thêm chi phí quản lý. Không có con số đúng cho mọi job. Hãy xem Spark UI: thời gian các task có đều nhau không, có ghi tràn ra đĩa không.

## Phỏng vấn hay hỏi gì

- *"Shuffle là gì, vì sao đắt?"* Chia lại dữ liệu theo key giữa các máy. Tốn đĩa, serialize và mạng.
- *"Một task chạy lâu hơn hẳn các task khác, bạn làm gì?"* Nghi skew. Tìm key nóng, tách riêng hoặc dùng AQE skew join, salting nếu cần.
- *"Khi nào Spark dùng broadcast join?"* Khi một bên nhỏ hơn ngưỡng, mặc định 10 MB, hoặc có hint. AQE có thể đổi lúc chạy.
""",
            """
## The problem: one task runs for 4 hours

The night after a sale, the funnel job runs for 4 hours and fails. The Spark UI shows 199 tasks of the join stage finishing in minutes while one task runs on and on until its executor runs out of memory. That task received every event with an empty `user_id`: about 30% of events, from shoppers who were not logged in.

## Partitions and shuffles

Spark splits data into **partitions**; each partition is processed by one task on an executor. When reading files, Spark packs them into partitions of up to about 128 MB (`spark.sql.files.maxPartitionBytes`).

Many operations such as `filter` or `select` work on each partition independently. But `groupBy`, `join` and `repartition` need all rows with the same key in one place, so Spark redistributes the data by key and moves it between machines. That is a **shuffle**. The Spark docs call it expensive because it involves disk I/O, serialisation and network I/O.

After a shuffle the default number of partitions is 200 (`spark.sql.shuffle.partitions`). For 40 GB that is about 200 MB each; for 40 MB, 200 partitions are tiny and most of the time goes to task overhead. **Adaptive Query Execution** (AQE), on by default since Spark 3.2.0, uses runtime statistics to coalesce small post-shuffle partitions.

## Avoid the shuffle when you can: broadcast joins

Joining 40 GB of events with an 8,000-row product table does not need to redistribute both sides. Spark can send the whole small table to every executor and join each event partition in place. That is a **broadcast join**. Spark does it automatically when one side is below `spark.sql.autoBroadcastJoinThreshold`, 10 MB by default; the `BROADCAST` hint forces it. AQE can also switch to a broadcast join at run time when one side turns out to be small.

## Skewed data

A shuffle by key sends all rows with the same key to the same partition. If one key holds 30% of the data, one task does 30% of the work. That is **skew**. Ways to handle it:

- **Filter or split off the special key.** Events with an empty `user_id` cannot join the customer table anyway. Process them separately instead of putting them through the join.
- **AQE skew join.** Spark automatically splits oversized partitions in a sort-merge join into several smaller tasks. It is on by default with AQE.
- **Salting.** Add a random number to the hot key to spread it across partitions, then combine afterwards. It is manual; use it only when the options above are not enough.

::fig bt-skewed-shuffle

## Partitioning on write

When writing a table, `partitionBy("event_date")` creates directories such as `event_date=2026-03-01/`. Later reads that filter by date read only that directory. A column with too many values, such as `user_id`, creates millions of directories of tiny files.

## What goes wrong

| When | What happens | What users see |
|---|---|---|
| 02:00 | Join events to customers on `user_id`; 30% of events have an empty `user_id` | 199 tasks finish quickly |
| 02:10 → 06:00 | One task gets every empty row and spills to disk | Job not done |
| 06:00 | Executor runs out of memory, job fails | No funnel numbers |
| Fix | Split guest events off before the join, broadcast the product table | Job takes 22 minutes |

## Trade-offs and alternatives

Broadcasting saves a shuffle, but every executor must hold the small table in memory; broadcasting a table of several GB can break the job. More partitions make each task smaller but add overhead. No number is right for every job. Read the Spark UI: are task times even, is anything spilling to disk?

## What interviews ask

- *"What is a shuffle and why is it expensive?"* Redistributing data by key across machines; it costs disk, serialisation and network.
- *"One task runs far longer than the rest. What do you do?"* Suspect skew. Find the hot key, split it off or rely on AQE skew join, salt if needed.
- *"When does Spark use a broadcast join?"* When one side is under the threshold, 10 MB by default, or with a hint; AQE can switch at run time.
""",
        ),
        "sources": [SRC_SPARK_SHUFFLE, SRC_SPARK_TUNING, SRC_SPARK_PARQUET],
    },
    {
        "id": P("file-formats"),
        "kind": "pattern",
        "group": G,
        "title": vi("Định dạng file: Parquet, ORC, Avro"),
        "summary": bilingual(
            "Parquet và ORC lưu theo cột, hợp cho phân tích vì chỉ đọc cột cần và bỏ qua khối dữ liệu không khớp. Avro lưu theo dòng kèm schema, hợp cho việc ghi từng bản ghi và trao đổi dữ liệu.",
            "Parquet and ORC are columnar and suit analytics because readers fetch only needed columns and skip blocks that cannot match. Avro is row-based with its schema attached and suits record-by-record writes and data exchange.",
        ),
        "reading": bilingual(
            """
## Vấn đề: đọc 40 GB để lấy hai cột

Lúc đầu, sự kiện web được lưu thành CSV nén gzip. Báo cáo "lượt xem theo sản phẩm hôm qua" chỉ cần hai cột, `event_type` và `product_id`. Nhưng engine phải đọc cả 40 GB của ngày, giải nén, và tách từng dòng thành 30 cột rồi mới bỏ đi 28 cột. Cột `price` lúc là số, lúc là chuỗi rỗng, nên mỗi lần đọc lại phải đoán kiểu.

## Lưu theo dòng và lưu theo cột

**Lưu theo dòng** (CSV, JSON, Avro) đặt mọi cột của một bản ghi cạnh nhau. Ghi thêm một bản ghi rất nhanh. Đọc vài cột của hàng triệu bản ghi thì chậm, vì phải đi qua mọi cột khác.

**Lưu theo cột** (Parquet, ORC) đặt các giá trị của cùng một cột cạnh nhau. Query chỉ cần hai cột thì chỉ đọc hai cột. Các giá trị cùng kiểu đứng cạnh nhau cũng nén tốt hơn nhiều.

## Parquet

Tài liệu Parquet mô tả cấu trúc ba tầng. Một file có một hoặc nhiều **row group**, mỗi row group là một khúc dòng. Trong mỗi row group, mỗi cột có một **column chunk** nằm liền nhau trong file. Mỗi column chunk chia thành **page**, đơn vị nén và mã hóa. **Metadata** được ghi sau dữ liệu. Người đọc đọc metadata trước để biết cột nào nằm ở đâu, rồi chỉ đọc những column chunk cần.

Metadata cũng có thống kê như giá trị nhỏ nhất và lớn nhất của từng cột trong row group. Engine dùng nó để bỏ qua cả row group: nếu query lọc `event_date = '2026-03-01'` mà row group chỉ có tháng 2, khỏi đọc. Đó là **predicate pushdown**. DuckDB, Spark, Trino đều đẩy được bộ lọc và danh sách cột xuống lúc đọc Parquet.

## ORC

ORC cũng lưu theo cột và biết kiểu dữ liệu. Tài liệu ORC nói file ORC có index được dựng lúc ghi, và predicate pushdown dùng index đó để chọn stripe nào cần đọc, thu hẹp tới từng nhóm 10.000 dòng. ORC phổ biến trong hệ sinh thái Hive. Ngày nay Parquet được nhiều engine và định dạng bảng hỗ trợ hơn, nên là lựa chọn mặc định thường gặp hơn.

## Avro

Avro lưu theo dòng, dạng nhị phân gọn. Điểm mạnh là **schema**: tài liệu Avro nói khi đọc dữ liệu Avro, schema lúc ghi luôn có mặt, và file Avro lưu schema cùng dữ liệu. Người đọc có thể dùng một schema khác nhưng tương thích, ví dụ có thêm cột mới với giá trị mặc định. Avro hợp cho việc ghi từng bản ghi, như message trên Kafka, và cho trao đổi dữ liệu giữa các hệ thống. Avro không hợp làm định dạng cuối cho phân tích.

::fig bt-row-vs-column

## Sai ở đâu

| Thời điểm | Việc xảy ra | Người dùng thấy gì |
|---|---|---|
| Ban đầu | Sự kiện lưu CSV gzip, 40 GB mỗi ngày | Báo cáo 2 cột chạy 18 phút |
| Đổi Parquet | Chỉ đọc 2 cột, nén tốt hơn | Cùng báo cáo chạy dưới 1 phút |
| Tuần sau | Job streaming ghi một file Parquet mỗi 10 giây | Hàng chục nghìn file rất nhỏ, đọc chậm lại |
| Sửa | Gộp file nhỏ hằng giờ thành file vài trăm MB | Tốc độ trở lại |

## Trade-off và khi nào chọn cách khác

Parquet không sửa được tại chỗ. Muốn đổi một dòng phải ghi lại cả file, nên cập nhật và xóa thường dùng thêm định dạng bảng như Iceberg hay Delta. File quá nhỏ làm mất lợi thế, vì mỗi file đều tốn chi phí mở và đọc metadata. CSV vẫn hợp để trao đổi với người, hay với hệ thống chỉ hiểu CSV.

## Phỏng vấn hay hỏi gì

- *"Vì sao Parquet nhanh hơn CSV cho phân tích?"* Lưu theo cột, chỉ đọc cột cần. Nén tốt. Có thống kê để bỏ qua row group không khớp.
- *"Khi nào dùng Avro thay Parquet?"* Ghi từng bản ghi, message streaming, cần schema đi kèm và đổi schema an toàn.
- *"Vấn đề file nhỏ là gì?"* Quá nhiều file nhỏ làm engine mất thời gian mở file và đọc metadata. Gộp file định kỳ.
""",
            """
## The problem: reading 40 GB for two columns

At first, web events were stored as gzipped CSV. The "product views yesterday" report needs only two columns, `event_type` and `product_id`. But the engine has to read the day's full 40 GB, decompress it and split every line into 30 columns before throwing 28 away. The `price` column is sometimes a number and sometimes an empty string, so every read has to guess types again.

## Row storage and column storage

**Row storage** (CSV, JSON, Avro) keeps all columns of one record together. Appending a record is fast. Reading a few columns of millions of records is slow, because every other column is in the way.

**Column storage** (Parquet, ORC) keeps the values of one column together. A query that needs two columns reads two columns. Values of the same type side by side also compress much better.

## Parquet

The Parquet docs describe three levels. A file has one or more **row groups**, each a slice of rows. Inside each row group, each column has one **column chunk** stored contiguously. Each column chunk is split into **pages**, the unit of compression and encoding. **Metadata** is written after the data; readers read it first to find the columns they need, then read only those column chunks.

The metadata also holds statistics such as each column's minimum and maximum per row group. Engines use them to skip whole row groups: if a query filters `event_date = '2026-03-01'` and a row group only holds February, it is not read. That is **predicate pushdown**. DuckDB, Spark and Trino all push filters and column lists down into Parquet reads.

## ORC

ORC is also columnar and type-aware. The ORC docs say files carry indexes built at write time, and predicate pushdown uses them to choose which stripes to read, narrowing down to groups of 10,000 rows. ORC is common in the Hive ecosystem. Today Parquet is supported by more engines and table formats, so it is the more common default.

## Avro

Avro is row-based and compact binary. Its strength is the **schema**: the Avro docs say the schema used to write data is always present when it is read, and Avro files store the schema with the data. Readers can use a different but compatible schema, such as one with a new column that has a default. Avro suits record-at-a-time writes, such as Kafka messages, and data exchange between systems. It is not a good final format for analytics.

::fig bt-row-vs-column

## What goes wrong

| When | What happens | What users see |
|---|---|---|
| Start | Events stored as gzipped CSV, 40 GB a day | Two-column report takes 18 minutes |
| Switch to Parquet | Only 2 columns read, better compression | Same report under 1 minute |
| Next week | A streaming job writes one Parquet file every 10 seconds | Tens of thousands of tiny files, reads slow down |
| Fix | Compact small files hourly into files of a few hundred MB | Speed returns |

## Trade-offs and alternatives

Parquet cannot be edited in place; changing one row means rewriting the file, so updates and deletes usually add a table format such as Iceberg or Delta. Files that are too small lose the advantage, because each file costs an open and a metadata read. CSV still suits exchange with people or with systems that only understand CSV.

## What interviews ask

- *"Why is Parquet faster than CSV for analytics?"* Columnar, so only needed columns are read; good compression; statistics to skip row groups that cannot match.
- *"When would you use Avro instead of Parquet?"* Record-at-a-time writes, streaming messages, when the schema must travel with the data and change safely.
- *"What is the small files problem?"* Too many small files make engines spend their time opening files and reading metadata. Compact them regularly.
""",
        ),
        "sources": [SRC_PARQUET_CONCEPTS, SRC_PARQUET_FORMAT, SRC_ORC, SRC_AVRO, SRC_AVRO_SPEC, SRC_DUCKDB_PARQUET],
    },
    {
        "id": P("trino-duckdb"),
        "kind": "pattern",
        "group": G,
        "title": vi("Trino và DuckDB: khi nào dùng"),
        "summary": bilingual(
            "Trino là engine SQL phân tán chạy trên cluster, truy vấn dữ liệu nằm sẵn ở nhiều nơi. DuckDB chạy ngay trong process của bạn, không cần server. Chọn theo lượng dữ liệu và số người dùng chung.",
            "Trino is a distributed SQL engine on a cluster that queries data where it already lives. DuckDB runs inside your own process with no server. Choose by data size and how many people share it.",
        ),
        "reading": bilingual(
            """
## Vấn đề: dựng cluster để đọc 3 GB

Một analyst cần tính tỷ lệ bỏ giỏ hàng theo tuần trong 3 tháng gần nhất. Dữ liệu là file Parquet, sau khi lọc khoảng 3 GB. Cách quen thuộc là xin một cluster Spark, chờ 10 phút cho cluster khởi động, rồi chạy job 2 phút. Một đồng nghiệp chạy cùng câu SQL bằng DuckDB trên laptop, đọc thẳng từ object storage, xong trong khoảng nửa phút.

Cùng lúc đó, team BI cần một nơi để 50 người cùng chạy SQL trên toàn bộ data lake, vài chục TB, kết hợp với bảng khách hàng trong PostgreSQL. Laptop không làm được việc này.

## Trino

Tài liệu Trino mô tả nó là **engine truy vấn phân tán**, xử lý song song trên nhiều server. Một cluster có một **coordinator** nhận câu SQL, lập kế hoạch, và chia việc cho nhiều **worker**. Trino truy cập dữ liệu qua **connector**, giống driver của database. Có connector cho data lake (Hive, Iceberg, Delta Lake) và cho database như PostgreSQL. Mỗi nguồn được khai báo thành một **catalog**, nên tên bảng đầy đủ có dạng `catalog.schema.table`.

Trino không lưu dữ liệu của riêng nó. Tài liệu ghi rõ: Trino không phải database quan hệ đa dụng, không thay PostgreSQL hay MySQL, và không được thiết kế cho OLTP. Nó hợp khi nhiều người cần SQL tương tác trên dữ liệu lớn nằm sẵn ở nhiều nơi.

## DuckDB

DuckDB là database quan hệ **chạy trong process**. Không có server để cài hay bảo trì. Bạn `pip install duckdb` rồi gọi nó từ Python, hoặc dùng file chạy dòng lệnh. Tài liệu DuckDB nói nó nhắm tới truy vấn phân tích: query phức tạp, chạy lâu, quét phần lớn dữ liệu, như tổng hợp trên cả bảng hay join nhiều bảng lớn. DuckDB đọc thẳng Parquet và đẩy bộ lọc cùng danh sách cột xuống lúc đọc. Gói Python còn chạy được query trực tiếp trên DataFrame pandas mà không cần copy.

DuckDB rất hợp cho: analyst khám phá vài GB tới vài chục GB, bước biến đổi trong pipeline nhỏ, test logic SQL trong CI, hay thay pandas khi dữ liệu lớn hơn bộ nhớ thoải mái.

::fig bt-engine-choice

## Chọn thế nào

| Câu hỏi | Nghiêng về DuckDB | Nghiêng về Trino hoặc Spark |
|---|---|---|
| Dữ liệu một lần query | Vài GB tới vài chục GB | Hàng trăm GB tới TB |
| Ai dùng | Một người, một job | Nhiều người dùng chung |
| Nguồn | File Parquet, CSV, một database | Nhiều catalog, data lake lớn |
| Vận hành | Không có gì để vận hành | Cần cluster, giám sát, phân quyền |

Spark vẫn là lựa chọn khi job batch lớn cần biến đổi phức tạp, chạy lâu và cần chịu lỗi tốt. Trino mạnh ở SQL tương tác cho nhiều người.

## Sai ở đâu

| Thời điểm | Việc xảy ra | Người dùng thấy gì |
|---|---|---|
| Tháng 1 | Mọi phân tích nhỏ đều xin cluster Spark | Analyst chờ 10 phút mỗi lần |
| Tháng 2 | Chuyển phân tích nhỏ sang DuckDB trên laptop | Câu trả lời trong vài giây đến vài chục giây |
| Tháng 3 | Có người dùng DuckDB chạy job nặng 2 TB trên một VM nhỏ | Job chạy cả đêm, VM hết đĩa |
| Sửa | Đặt ngưỡng: lớn hơn vài chục GB hay nhiều người dùng chung thì dùng Trino hoặc Spark | Mỗi việc đúng công cụ |

## Trade-off và khi nào chọn cách khác

DuckDB bị giới hạn bởi một máy. Trino cần cluster và người vận hành. Theo tài liệu Trino, mặc định một node hỏng giữa chừng làm cả query thất bại và phải chạy lại bằng tay; có thể bật fault-tolerant execution để retry, nhưng không phải connector nào cũng hỗ trợ. Kho phân tích có quản lý như Snowflake hay BigQuery là lựa chọn thứ ba, khi muốn có SQL cho nhiều người mà không tự vận hành.

## Phỏng vấn hay hỏi gì

- *"Trino khác database thường thế nào?"* Không lưu dữ liệu, truy vấn qua connector tới nơi dữ liệu đang nằm. Không dành cho OLTP.
- *"Khi nào dùng DuckDB thay Spark?"* Dữ liệu vừa một máy, một người dùng, cần nhanh và không muốn vận hành cluster.
- *"Analyst cần SQL trên data lake cho 50 người, bạn chọn gì?"* Trino, hoặc một kho phân tích có quản lý, kèm phân quyền theo catalog.
""",
            """
## The problem: a cluster to read 3 GB

An analyst needs the weekly cart abandonment rate for the last 3 months. The data is Parquet, about 3 GB after filtering. The usual route is to request a Spark cluster, wait 10 minutes for it to start, then run a 2-minute job. A colleague runs the same SQL in DuckDB on a laptop, reading straight from object storage, and finishes in about half a minute.

Meanwhile the BI team needs a place where 50 people can run SQL over the whole data lake, tens of TB, combined with the customer table in PostgreSQL. A laptop cannot do that.

## Trino

The Trino docs describe it as a **distributed query engine** that processes data in parallel across many servers. A cluster has one **coordinator** that receives SQL, plans it and splits the work across **workers**. Trino reaches data through **connectors**, like database drivers: there are connectors for data lakes (Hive, Iceberg, Delta Lake) and for databases such as PostgreSQL. Each source is declared as a **catalog**, so full table names look like `catalog.schema.table`.

Trino stores no data of its own. The docs are explicit: Trino is not a general-purpose relational database, not a replacement for PostgreSQL or MySQL, and not designed for OLTP. It fits when many people need interactive SQL over large data that already lives in several places.

## DuckDB

DuckDB is a relational database that runs **in-process**. There is no server to install or maintain: `pip install duckdb` and call it from Python, or use the command-line binary. The DuckDB docs say it targets analytical queries: complex, long-running queries over large parts of the data, such as aggregations over whole tables or joins between large tables. DuckDB reads Parquet directly and pushes filters and column lists into the scan. Its Python package can even query pandas DataFrames directly without copying.

DuckDB fits: analysts exploring a few GB to a few tens of GB, transformation steps in small pipelines, testing SQL logic in CI, or replacing pandas when data is comfortably larger than memory.

::fig bt-engine-choice

## How to choose

| Question | Leans DuckDB | Leans Trino or Spark |
|---|---|---|
| Data per query | A few GB to a few tens of GB | Hundreds of GB to TB |
| Who uses it | One person, one job | Many people sharing |
| Sources | Parquet, CSV, one database | Many catalogs, a large lake |
| Operations | Nothing to operate | A cluster, monitoring, access control |

Spark remains the choice for large batch jobs with complex transformations that run long and need good fault tolerance. Trino is strong at interactive SQL for many users.

## What goes wrong

| When | What happens | What users see |
|---|---|---|
| January | Every small analysis requests a Spark cluster | Analysts wait 10 minutes each time |
| February | Small analyses move to DuckDB on laptops | Answers in seconds to tens of seconds |
| March | Someone runs a heavy 2 TB job in DuckDB on a small VM | Runs all night, the VM runs out of disk |
| Fix | Set a rule: above a few tens of GB or shared by many, use Trino or Spark | Each job on the right tool |

## Trade-offs and alternatives

DuckDB is limited to one machine. Trino needs a cluster and people to run it. Per the Trino docs, by default a node failing midway fails the whole query, which must be rerun by hand; fault-tolerant execution adds retries, but not every connector supports it. A managed warehouse such as Snowflake or BigQuery is a third option when you want SQL for many people without running anything yourself.

## What interviews ask

- *"How does Trino differ from a normal database?"* It stores no data and queries sources through connectors where the data lives. Not for OLTP.
- *"When would you use DuckDB instead of Spark?"* The data fits one machine, one user, you want speed and no cluster to run.
- *"Analysts need SQL on the data lake for 50 people. What do you pick?"* Trino, or a managed warehouse, with access control by catalog.
""",
        ),
        "sources": [SRC_TRINO_CONCEPTS, SRC_TRINO_USE, SRC_TRINO_FTE, SRC_DUCKDB_WHY, SRC_DUCKDB_PARQUET],
    },
]


QUESTIONS = [
    {
        "id": "sys-bt-bs-1",
        "title": vi("Dashboard cần mới mỗi giờ"),
        "kind": "single",
        "node": P("batch-vs-streaming"),
        "level": J,
        "skill": "tradeoff",
        "minutes": 3,
        "objective": vi("Chọn batch hay streaming theo độ trễ người dùng thật sự cần."),
        "tags": ["topic:batch", "topic:streaming"],
        "prompt": vi(
            "Marketing chỉnh ngân sách quảng cáo vài lần mỗi ngày và muốn số phễu chuyển đổi không cũ quá 1 giờ. Hiện có job Spark batch chạy mỗi đêm, mất 20 phút. Team không có ai từng vận hành hệ thống streaming. Bạn đề xuất gì?"
        ),
        "hints": [
            vi("Người dùng hành động trên con số sau bao lâu?"),
            vi("Cách nào đáp ứng 1 giờ mà ít phải vận hành nhất?"),
        ],
        "options": [
            opt(
                "Dựng Kafka và Flink để dashboard cập nhật từng giây.",
                "Độ trễ từng giây vượt xa yêu cầu 1 giờ, trong khi team phải học và vận hành một hệ thống mới.",
            ),
            opt(
                "Giữ job hằng đêm, nhắc marketing rằng số của hôm qua là đủ.",
                "Không đáp ứng yêu cầu đã nói rõ: số không cũ quá 1 giờ.",
            ),
            opt(
                "Chạy job batch mỗi giờ trên dữ liệu của giờ vừa qua, đọc lại vài giờ gần nhất để bắt dữ liệu đến trễ.",
                "Đáp ứng độ trễ 1 giờ bằng công cụ team đã quen. Đọc lại vài giờ gần nhất giúp số liệu đúng khi sự kiện đến trễ.",
            ),
            opt(
                "Cho marketing query thẳng vào database bán hàng production.",
                "Tải phân tích đè lên database phục vụ khách hàng, và dữ liệu sự kiện web không nằm ở đó.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Yêu cầu là số không cũ quá 1 giờ, nên batch mỗi giờ là đủ. Batch dễ chạy lại, dễ xử lý dữ liệu trễ và team đã quen. "
            "Streaming chỉ đáng khi có người hoặc hệ thống hành động trong vài giây hay vài phút."
        ),
        "tradeoff": vi("Chạy mỗi giờ thì chi phí tính toán cao hơn chạy mỗi đêm, và phải chắc mỗi lần chạy xong trước lần sau."),
        "changes_when": vi("Nếu yêu cầu đổi thành vài phút, như chặn gian lận, thì micro-batch ngắn hoặc streaming mới hợp."),
        "follow_up": vi("Mỗi lần chạy nên đọc lại bao nhiêu giờ để bắt dữ liệu trễ, và bạn quyết định con số đó thế nào?"),
        "spoken": vi(
            "Marketing cần số không cũ quá một giờ, nên em chạy batch mỗi giờ, đọc lại vài giờ gần nhất để bắt dữ liệu trễ. "
            "Team đã quen Spark, không cần vận hành streaming. "
            "Nếu yêu cầu xuống vài phút thì mới tính tới streaming."
        ),
    },
    {
        "id": "sys-bt-bs-2",
        "title": vi("Số của streaming thấp hơn batch"),
        "kind": "single",
        "node": P("batch-vs-streaming"),
        "level": M,
        "skill": "diagnosis",
        "minutes": 5,
        "objective": vi("Hiểu vì sao streaming và batch lệch nhau khi dữ liệu đến trễ."),
        "tags": ["topic:streaming", "topic:late-data"],
        "prompt": vi(
            "Team chạy song song hai job: một job streaming đếm sự kiện theo ngày, đóng cửa sổ của mỗi ngày lúc 00:30 hôm sau; và job batch cũ chạy lúc 06:00 đọc toàn bộ file của ngày hôm qua. Số của streaming luôn thấp hơn khoảng 3%. "
            "App di động gửi sự kiện theo lô khi điện thoại có mạng lại. Nguyên nhân khả dĩ nhất là gì?"
        ),
        "hints": [
            vi("Sự kiện của ngày hôm qua có thể đến sau 00:30 không?"),
            vi("Job batch lúc 06:00 có thấy những sự kiện đó không?"),
        ],
        "options": [
            opt(
                "Một phần sự kiện của ngày đến sau 00:30, khi cửa sổ streaming đã đóng; job batch lúc 06:00 vẫn đọc được chúng.",
                "App gửi theo lô khi có mạng, nên có sự kiện đến trễ hàng giờ. Streaming đã chốt số, còn batch đọc sau nên thấy đủ hơn.",
            ),
            opt(
                "Streaming luôn mất khoảng 3% dữ liệu, đó là giới hạn của công nghệ.",
                "Không đúng. Spark Structured Streaming hỗ trợ exactly-once. Mất dữ liệu có nguyên nhân cụ thể.",
            ),
            opt(
                "Job batch đếm trùng 3% sự kiện.",
                "Có thể, nhưng mô tả app gửi theo lô khi có mạng chỉ thẳng tới dữ liệu đến trễ. Cần kiểm tra trùng, nhưng đó không phải giải thích khả dĩ nhất.",
            ),
            opt(
                "Hai job dùng múi giờ khác nhau.",
                "Lệch múi giờ thường làm dời số giữa các ngày, không làm số của streaming thấp hơn đều đặn mỗi ngày.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Streaming phải chốt kết quả tại một thời điểm, nên sự kiện đến sau lúc đóng cửa sổ bị bỏ lỡ hoặc phải xử lý riêng. "
            "Batch đọc sau khi dữ liệu đã về gần đủ, nên thấy được các sự kiện trễ. Dữ liệu từ app di động hay đến trễ là chuyện thường."
        ),
        "tradeoff": vi("Giữ cửa sổ mở lâu hơn thì bắt thêm sự kiện trễ, nhưng số chốt muộn hơn và job phải giữ trạng thái lâu hơn."),
        "changes_when": vi("Nếu sự kiện đến đúng giờ, như từ server thay vì điện thoại, khoảng lệch này sẽ nhỏ hơn nhiều."),
        "follow_up": vi("Bạn đo thế nào để biết bao nhiêu phần trăm sự kiện đến trễ hơn 30 phút, 3 giờ, 24 giờ?"),
        "spoken": vi(
            "App gửi sự kiện theo lô khi có mạng, nên có sự kiện của hôm qua đến sau 00:30. "
            "Streaming đã đóng cửa sổ nên bỏ lỡ, còn batch lúc 6 giờ vẫn đọc được. "
            "Em sẽ đo phân bố độ trễ để chọn thời điểm đóng cửa sổ."
        ),
    },
    {
        "id": "sys-bt-bs-3",
        "title": vi("Vừa cần nhanh vừa cần chốt đúng"),
        "kind": "single",
        "node": P("batch-vs-streaming"),
        "level": S,
        "skill": "tradeoff",
        "minutes": 7,
        "objective": vi("Thiết kế khi một hệ thống cần cả số gần đúng nhanh và số chốt chính xác."),
        "tags": ["topic:batch", "topic:streaming", "topic:late-data"],
        "prompt": vi(
            "Hai yêu cầu cùng lúc. Team vận hành cần biết số đơn trong 5 phút gần nhất để phát hiện sự cố thanh toán. Team tài chính cần số doanh thu theo ngày khớp tới từng đồng với hóa đơn, chấp nhận chờ tới sáng hôm sau. Sự kiện từ app có thể đến trễ tới 24 giờ. "
            "Bạn thiết kế thế nào?"
        ),
        "hints": [
            vi("Hai yêu cầu có cùng độ trễ và cùng độ chính xác không?"),
            vi("Một hệ thống có thể vừa trả lời trong 5 phút vừa chờ dữ liệu trễ 24 giờ không?"),
            vi("Nếu tách hai đường, cái gì phải giữ cho khớp nhau?"),
        ],
        "options": [
            opt(
                "Chỉ dùng streaming, đặt cửa sổ ngày mở thêm 24 giờ cho dữ liệu trễ.",
                "Số ngày chốt sau 48 giờ, quá trễ cho tài chính. Job phải giữ trạng thái cả ngày, và vận hành không có số 5 phút.",
            ),
            opt(
                "Chỉ dùng batch mỗi 5 phút cho cả hai.",
                "Mỗi lần chạy phải đọc và tính lại rất nhiều, trong khi tài chính vẫn cần đọc lại cả ngày sau khi dữ liệu trễ về đủ.",
            ),
            opt(
                "Dùng streaming cho cả hai, tài chính tự cộng thêm 3% cho dữ liệu trễ.",
                "Số ước lượng không khớp hóa đơn tới từng đồng.",
            ),
            opt(
                "Hai đường: streaming đếm đơn theo cửa sổ 5 phút cho vận hành, chấp nhận gần đúng; batch hằng đêm đọc lại ngày hôm qua và hôm kia để chốt doanh thu cho tài chính. Định nghĩa chỉ số viết ở một chỗ dùng chung.",
                "Mỗi đường đáp ứng đúng yêu cầu của nó. Batch đọc lại hai ngày nên bắt được sự kiện trễ tới 24 giờ. Định nghĩa dùng chung giữ hai đường không lệch logic.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "Hai yêu cầu khác nhau về độ trễ và độ chính xác, nên khó có một hệ thống làm tốt cả hai. "
            "Streaming cho số nhanh, chấp nhận thiếu dữ liệu trễ. Batch chạy sau khi dữ liệu đã về đủ để chốt số. "
            "Rủi ro lớn nhất là hai đường dùng logic khác nhau, nên định nghĩa phải nằm ở một chỗ."
        ),
        "tradeoff": vi("Hai đường nghĩa là hai thứ phải vận hành và giám sát, và người dùng phải hiểu vì sao số trong ngày khác số chốt."),
        "changes_when": vi("Nếu dữ liệu không bao giờ đến trễ quá vài phút, một job streaming duy nhất có thể đáp ứng cả hai."),
        "follow_up": vi("Làm sao để định nghĩa \"doanh thu\" giống hệt nhau ở job streaming và job batch?"),
        "spoken": vi(
            "Hai yêu cầu khác nhau, nên em tách hai đường. Streaming cửa sổ 5 phút cho vận hành, chấp nhận gần đúng. "
            "Batch hằng đêm đọc lại hai ngày gần nhất để chốt doanh thu cho tài chính. "
            "Định nghĩa chỉ số để ở một chỗ dùng chung, để hai đường không lệch logic."
        ),
    },
    {
        "id": "sys-bt-mr-1",
        "title": vi("Map và reduce đếm lượt xem"),
        "kind": "single",
        "node": P("mapreduce-to-spark"),
        "level": J,
        "skill": "modeling",
        "minutes": 3,
        "objective": vi("Hiểu map, reduce và vị trí của shuffle trong MapReduce."),
        "tags": ["topic:mapreduce", "tool:spark"],
        "prompt": vi(
            "Bạn đếm lượt xem mỗi sản phẩm từ hàng tỷ sự kiện bằng mô hình MapReduce. Hàm map nhận một sự kiện. Mô tả nào đúng?"
        ),
        "hints": [
            vi("Map sinh ra gì từ mỗi sự kiện?"),
            vi("Bước nào đưa mọi giá trị cùng key về một chỗ?"),
        ],
        "options": [
            opt(
                "Map đếm tổng lượt xem của mọi sản phẩm, reduce sắp xếp kết quả.",
                "Một hàm map chỉ thấy một phần dữ liệu, không đếm được tổng của mọi sản phẩm.",
            ),
            opt(
                "Map sinh `(product_id, 1)` cho mỗi lượt xem; hệ thống gom các cặp cùng `product_id` về một chỗ; reduce cộng các số 1 của mỗi `product_id`.",
                "Đúng mô hình: map sinh cặp key/value trung gian, shuffle gom theo key, reduce gộp mọi giá trị của một key.",
            ),
            opt(
                "Map đọc cả file vào bộ nhớ, reduce ghi kết quả ra đĩa.",
                "Mô tả việc đọc ghi, không phải mô hình map và reduce. Đọc cả file vào bộ nhớ cũng không chạy được với hàng tỷ sự kiện.",
            ),
            opt(
                "Map và reduce chạy trên cùng một máy để tránh chuyển dữ liệu.",
                "Mục đích của MapReduce là chạy song song trên nhiều máy. Chuyển dữ liệu cùng key về một chỗ là bắt buộc.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Bài báo MapReduce: map xử lý một cặp key/value và sinh các cặp trung gian; reduce gộp mọi giá trị của cùng một key. "
            "Ở giữa, hệ thống chuyển mọi cặp cùng key về cùng một máy. Bước đó gọi là shuffle, và Spark vẫn giữ tên gọi này."
        ),
        "tradeoff": vi("Gửi mọi số 1 qua mạng thì tốn. Có thể cộng sơ bộ ngay trên mỗi máy trước khi shuffle để gửi ít dữ liệu hơn."),
        "changes_when": vi("Nếu chỉ cần lượt xem của một sản phẩm, lọc trước rồi đếm, không cần shuffle cả tập."),
        "follow_up": vi("Spark làm gì để giảm lượng dữ liệu shuffle khi đếm như thế này?"),
        "spoken": vi(
            "Map sinh cặp product_id và số 1 cho mỗi lượt xem. Hệ thống shuffle để gom các cặp cùng product_id về một chỗ. "
            "Reduce cộng các số 1 đó lại thành lượt xem của mỗi sản phẩm."
        ),
    },
    {
        "id": "sys-bt-mr-2",
        "title": vi("Thêm count() làm job chậm gấp ba"),
        "kind": "single",
        "node": P("mapreduce-to-spark"),
        "level": M,
        "skill": "diagnosis",
        "minutes": 5,
        "objective": vi("Hiểu lazy evaluation và khi nào cache có ích."),
        "tags": ["tool:spark", "topic:lazy-evaluation"],
        "prompt": vi(
            "Job Spark dựng phễu từ 40 GB sự kiện qua năm bước, chạy 25 phút. Để có log, một bạn thêm `df.count()` sau mỗi bước. Job lên 70 phút. Bảng phiên ở bước 2 được dùng cho cả bước 3 và bước 5. "
            "Vì sao chậm, và sửa thế nào?"
        ),
        "hints": [
            vi("`count()` là transformation hay action?"),
            vi("Mỗi action có tính lại từ đầu không, nếu không có gì được cache?"),
        ],
        "options": [
            opt(
                "`count()` tốn vì phải đếm từng dòng. Thay bằng `df.rdd.count()`.",
                "Vẫn là một action, vẫn chạy lại cả chuỗi từ đầu.",
            ),
            opt(
                "Tăng số executor lên gấp ba để bù.",
                "Tốn gấp ba tiền mà không bỏ được phần tính lại thừa.",
            ),
            opt(
                "Đổi sang ghi mỗi bước ra Parquet rồi đọc lại.",
                "Biến job thành chuỗi ghi đọc đĩa như MapReduce, không giải quyết gốc vấn đề.",
            ),
            opt(
                "Mỗi `count()` là một action, làm Spark chạy lại chuỗi từ đầu. Bỏ các `count()` không cần, và `cache()` bảng phiên được dùng hai lần.",
                "Transformation là lazy, chỉ action mới chạy. Không cache thì mỗi action tính lại từ nguồn. Cache bảng phiên giúp hai bước dùng chung kết quả.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "Tài liệu Spark: transformation là lazy, chỉ được tính khi một action cần kết quả. Mặc định, mỗi action có thể tính lại toàn bộ chuỗi. "
            "Năm `count()` là năm lần chạy thêm. Cache phần được dùng lại giữ nó trong bộ nhớ, và tài liệu nói các action sau thường nhanh hơn trên 10 lần."
        ),
        "tradeoff": vi("Cache chiếm bộ nhớ executor. Cache thứ không dùng lại chỉ làm job tốn bộ nhớ hơn."),
        "changes_when": vi("Nếu thật sự cần số dòng mỗi bước để kiểm tra chất lượng, lấy từ metric của Spark UI hoặc đếm trên bảng đã cache."),
        "follow_up": vi("Làm sao biết một DataFrame đã cache có thật sự nằm trong bộ nhớ hay đã bị đẩy ra?"),
        "spoken": vi(
            "count là action, mà transformation thì lazy, nên mỗi count làm Spark chạy lại chuỗi từ đầu. "
            "Em bỏ các count không cần, và cache bảng phiên vì nó được dùng ở hai bước."
        ),
    },
    {
        "id": "sys-bt-mr-3",
        "title": vi("Viết lại chuỗi năm job MapReduce"),
        "kind": "single",
        "node": P("mapreduce-to-spark"),
        "level": S,
        "skill": "reliability",
        "minutes": 7,
        "objective": vi("Chuyển chuỗi MapReduce sang Spark mà vẫn giữ được khả năng chạy lại an toàn."),
        "tags": ["topic:mapreduce", "tool:spark", "topic:idempotency"],
        "prompt": vi(
            "Pipeline cũ có năm job MapReduce nối nhau, mỗi job ghi kết quả ra HDFS. Chạy mất 2 tiếng. Ưu điểm duy nhất: khi job 4 hỏng, chỉ cần chạy lại từ job 4 vì output của job 3 vẫn còn. "
            "Bạn viết lại bằng Spark. Job 2 (gộp theo phiên) tốn 40 phút và ít khi đổi logic; các bước sau hay đổi. Bạn chia job Spark thế nào?"
        ),
        "hints": [
            vi("Một job Spark hỏng ở bước cuối thì phải chạy lại từ đâu?"),
            vi("Bước nào đáng giữ lại kết quả trên đĩa?"),
            vi("Ghi mọi bước ra đĩa thì mất lợi thế gì của Spark?"),
        ],
        "options": [
            opt(
                "Hai job Spark: job đầu dựng bảng phiên và ghi ra Parquet theo ngày; job sau đọc bảng phiên và làm các bước còn lại trong bộ nhớ. Mỗi job ghi đè đúng phân vùng ngày của nó.",
                "Bước đắt và ổn định được lưu lại, nên sửa hay chạy lại các bước sau không phải tính lại 40 phút. Các bước sau vẫn chạy trong bộ nhớ. Ghi đè theo ngày giúp chạy lại an toàn.",
            ),
            opt(
                "Một job Spark duy nhất cho cả năm bước, không ghi gì giữa chừng.",
                "Nhanh nhất khi mọi thứ ổn, nhưng hỏng ở bước cuối hay sửa logic bước sau đều phải tính lại 40 phút gộp phiên.",
            ),
            opt(
                "Năm job Spark, mỗi job ghi ra Parquet như cũ.",
                "Giữ nguyên chuỗi ghi đọc đĩa của MapReduce. Spark chỉ thay engine mà không bỏ được phần tốn nhất.",
            ),
            opt(
                "Một job Spark, `cache()` bảng phiên để nếu hỏng thì dùng lại.",
                "Cache nằm trong bộ nhớ của application. Job hỏng và kết thúc thì cache mất theo.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Chia job tại bước đắt và ổn định: lưu nó ra đĩa để chạy lại hay sửa bước sau không phải tính lại. Các bước còn lại giữ trong bộ nhớ để lấy lợi thế của Spark. "
            "Theo tài liệu Spark, dữ liệu không chia sẻ được giữa các application nếu không ghi ra bộ nhớ ngoài, nên cache không thay được bước ghi này."
        ),
        "tradeoff": vi("Thêm một lần ghi và đọc bảng phiên, và phải điều phối hai job theo thứ tự."),
        "changes_when": vi("Nếu cả chuỗi chỉ mất vài phút, một job duy nhất đơn giản hơn và chạy lại cả chuỗi cũng không sao."),
        "follow_up": vi("Bảng phiên ghi theo ngày nhưng một phiên có thể kéo qua nửa đêm. Bạn xử lý thế nào?"),
        "spoken": vi(
            "Em chia hai job. Job đầu dựng bảng phiên, bước đắt và ít đổi, ghi ra Parquet theo ngày. "
            "Job sau đọc bảng phiên và làm phần còn lại trong bộ nhớ. "
            "Cache không thay được vì nó mất khi application kết thúc. Mỗi job ghi đè đúng ngày của nó để chạy lại an toàn."
        ),
    },
    {
        "id": "sys-bt-sh-1",
        "title": vi("Join với bảng sản phẩm nhỏ"),
        "kind": "single",
        "node": P("shuffle-partition"),
        "level": J,
        "skill": "cost",
        "minutes": 3,
        "objective": vi("Nhận ra khi nào broadcast join tránh được shuffle."),
        "tags": ["tool:spark", "topic:join", "topic:shuffle"],
        "prompt": vi(
            "Job join 40 GB sự kiện với bảng `products` 8.000 dòng, khoảng 2 MB. Spark UI cho thấy cả hai bên đều bị shuffle, vì `spark.sql.autoBroadcastJoinThreshold` đã bị ai đó đặt thành `-1`. Bạn làm gì?"
        ),
        "hints": [
            vi("Giá trị `-1` của ngưỡng này nghĩa là gì?"),
            vi("Có cần chia lại 40 GB chỉ để join với 2 MB không?"),
        ],
        "options": [
            opt(
                "Tăng `spark.sql.shuffle.partitions` lên 2.000 để shuffle nhanh hơn.",
                "Vẫn shuffle 40 GB, chỉ chia nhỏ hơn. Không bỏ được phần chuyển dữ liệu qua mạng.",
            ),
            opt(
                "Repartition bảng sự kiện theo `product_id` trước khi join.",
                "Repartition chính là một lần shuffle 40 GB.",
            ),
            opt(
                "Bỏ cấu hình `-1` để Spark tự broadcast bảng nhỏ dưới 10 MB, hoặc dùng hint `BROADCAST(products)`.",
                "Bảng 2 MB được gửi tới mọi executor, mỗi partition sự kiện join tại chỗ. Bảng sự kiện không phải shuffle.",
            ),
            opt(
                "Chuyển bảng `products` sang định dạng CSV để đọc nhanh hơn.",
                "Định dạng của bảng nhỏ không phải vấn đề. Shuffle 40 GB vẫn còn.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Tài liệu Spark: `spark.sql.autoBroadcastJoinThreshold` mặc định 10 MB, đặt `-1` là tắt broadcast. "
            "Broadcast gửi bảng nhỏ tới mọi executor, nên bảng lớn join tại chỗ mà không phải shuffle."
        ),
        "tradeoff": vi("Mỗi executor phải giữ bảng nhỏ trong bộ nhớ. Với 2 MB thì không đáng kể."),
        "changes_when": vi("Nếu bảng bên kia lớn vài GB, broadcast có thể làm executor hết bộ nhớ. Khi đó sort-merge join là lựa chọn an toàn hơn."),
        "follow_up": vi("Vì sao có người lại đặt ngưỡng broadcast thành -1?"),
        "spoken": vi(
            "Ngưỡng -1 là tắt broadcast, nên Spark phải shuffle cả 40 GB. "
            "Em bỏ cấu hình đó để Spark tự broadcast bảng 2 MB, hoặc dùng hint BROADCAST. "
            "Bảng nhỏ được gửi tới mọi executor nên bảng sự kiện không phải shuffle."
        ),
    },
    {
        "id": "sys-bt-sh-2",
        "title": vi("Một task chạy mãi không xong"),
        "kind": "single",
        "node": P("shuffle-partition"),
        "level": M,
        "skill": "diagnosis",
        "minutes": 5,
        "objective": vi("Nhận ra skew và xử lý key nóng."),
        "tags": ["tool:spark", "topic:skew", "topic:shuffle"],
        "prompt": vi(
            "Bước join sự kiện với bảng khách theo `user_id` có 200 task. 199 task xong trong 2 phút, một task chạy 3 tiếng rồi executor hết bộ nhớ. Khoảng 30% sự kiện có `user_id` rỗng, là khách chưa đăng nhập. "
            "Bạn sửa thế nào?"
        ),
        "hints": [
            vi("Mọi dòng có `user_id` rỗng đi về partition nào?"),
            vi("Sự kiện không có `user_id` có join được với bảng khách không?"),
        ],
        "options": [
            opt(
                "Tăng bộ nhớ executor lên gấp bốn.",
                "Có thể qua được đêm nay, nhưng một task vẫn làm 30% việc trong khi 199 task kia ngồi chờ. Lượng khách vãng lai tăng thì lại hỏng.",
            ),
            opt(
                "Tách sự kiện có `user_id` rỗng ra trước join, xử lý riêng, rồi gộp kết quả; phần còn lại join bình thường.",
                "Dòng rỗng không join được với bảng khách. Tách chúng ra làm mất key nóng, nên các task đều nhau.",
            ),
            opt(
                "Tăng `spark.sql.shuffle.partitions` lên 2.000.",
                "Mọi dòng cùng key vẫn về cùng một partition. Có thêm partition không làm key rỗng nhỏ đi.",
            ),
            opt(
                "Sắp xếp bảng sự kiện theo `user_id` trước khi join.",
                "Sắp xếp toàn bộ cũng cần shuffle, và key rỗng vẫn dồn về một chỗ.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Shuffle theo key gửi mọi dòng cùng key về một partition. Key rỗng chiếm 30% nên một task phải làm 30% việc. Đó là skew. "
            "Dòng rỗng không có khách nào để join, nên tách ra là cách đơn giản và đúng nhất."
        ),
        "tradeoff": vi("Logic của job có hai nhánh, phải nhớ gộp lại cho đủ khi tính phễu."),
        "changes_when": vi("Nếu key nóng là một khách thật có rất nhiều sự kiện, không tách bỏ được. Khi đó dựa vào AQE skew join hoặc salting."),
        "follow_up": vi("Làm sao phát hiện skew sớm, trước khi job hỏng giữa đêm?"),
        "spoken": vi(
            "Đây là skew: mọi dòng user_id rỗng dồn về một task. "
            "Dòng rỗng không join được với bảng khách, nên em tách chúng ra xử lý riêng rồi gộp lại sau. "
            "Phần còn lại join bình thường, các task sẽ đều nhau."
        ),
    },
    {
        "id": "sys-bt-sh-3",
        "title": vi("Partition theo cột nào"),
        "kind": "single",
        "node": P("shuffle-partition"),
        "level": S,
        "skill": "modeling",
        "minutes": 7,
        "objective": vi("Chọn cột partition khi ghi bảng để đọc nhanh mà không sinh quá nhiều file nhỏ."),
        "tags": ["tool:spark", "topic:partitioning", "topic:small-files"],
        "prompt": vi(
            "Bảng sự kiện 40 GB mỗi ngày, giữ 2 năm. Query phổ biến nhất lọc theo khoảng ngày, đôi khi thêm `country` (12 giá trị) hay `user_id` (5 triệu giá trị). Một bạn đề xuất `partitionBy(\"event_date\", \"user_id\")` để query theo khách nhanh hơn. "
            "Bạn chọn thế nào?"
        ),
        "hints": [
            vi("`partitionBy` tạo bao nhiêu thư mục với 5 triệu `user_id` mỗi ngày?"),
            vi("Mỗi thư mục chứa bao nhiêu dữ liệu?"),
            vi("Có cách nào khác để bỏ qua dữ liệu theo `user_id` mà không cần thư mục?"),
        ],
        "options": [
            opt(
                "Chỉ partition theo `event_date`, và sắp xếp dữ liệu theo `user_id` trong mỗi ngày khi ghi để thống kê min/max của Parquet giúp bỏ qua row group.",
                "Mỗi ngày một thư mục 40 GB, file kích thước tốt. Lọc theo ngày chỉ đọc đúng thư mục, còn sắp theo `user_id` giúp predicate pushdown bỏ qua phần lớn row group khi lọc theo khách.",
            ),
            opt(
                "Partition theo `event_date` và `user_id` như đề xuất.",
                "Khoảng 5 triệu thư mục mỗi ngày, mỗi thư mục chỉ vài KB. Engine mất phần lớn thời gian liệt kê và mở file.",
            ),
            opt(
                "Không partition, để engine tự quét.",
                "Mọi query theo ngày phải quét 2 năm dữ liệu, dù chỉ cần một ngày.",
            ),
            opt(
                "Partition theo `user_id`, bỏ `event_date`.",
                "Query phổ biến nhất lọc theo ngày sẽ phải đọc mọi thư mục. Số thư mục cũng quá lớn.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Partition discovery của Spark tạo một thư mục cho mỗi giá trị. Cột có quá nhiều giá trị sinh ra rất nhiều file nhỏ. "
            "Ngày có ít giá trị và là bộ lọc chính, nên hợp làm partition. Với `user_id`, Parquet lưu min/max mỗi row group, nên sắp dữ liệu theo nó giúp engine bỏ qua row group không chứa khách cần tìm."
        ),
        "tradeoff": vi("Sắp xếp khi ghi làm job ghi chậm hơn vì cần thêm một lần shuffle trong mỗi ngày."),
        "changes_when": vi("Nếu dùng Iceberg, có thể dùng hidden partitioning và sắp xếp theo nhiều cột mà không phải tự quản lý thư mục."),
        "follow_up": vi("Thêm `country` vào partition có đáng không, với 12 giá trị và dữ liệu lệch nhiều về một nước?"),
        "spoken": vi(
            "Em chỉ partition theo event_date, vì đó là bộ lọc chính và có ít giá trị. "
            "Partition thêm user_id sẽ sinh hàng triệu thư mục nhỏ mỗi ngày. "
            "Em sắp xếp theo user_id trong mỗi ngày khi ghi, để thống kê min max của Parquet giúp bỏ qua row group khi lọc theo khách."
        ),
    },
    {
        "id": "sys-bt-ff-1",
        "title": vi("Báo cáo hai cột chạy 18 phút"),
        "kind": "single",
        "node": P("file-formats"),
        "level": J,
        "skill": "cost",
        "minutes": 3,
        "objective": vi("Hiểu vì sao định dạng cột nhanh hơn CSV cho phân tích."),
        "tags": ["topic:file-format", "tool:parquet"],
        "prompt": vi(
            "Sự kiện lưu thành CSV nén gzip, 30 cột, 40 GB mỗi ngày. Báo cáo chỉ cần `event_type` và `product_id` nhưng chạy 18 phút. Đổi sang định dạng nào giúp nhiều nhất, và vì sao?"
        ),
        "hints": [
            vi("Định dạng nào cho phép đọc chỉ hai cột?"),
            vi("Nén gzip có giúp engine bỏ qua 28 cột không?"),
        ],
        "options": [
            opt(
                "JSON, vì có tên cột trên mỗi dòng nên dễ đọc hơn.",
                "Vẫn lưu theo dòng, còn lặp tên cột trên mỗi dòng nên to hơn CSV.",
            ),
            opt(
                "CSV không nén, để khỏi tốn thời gian giải nén.",
                "Vẫn phải đọc cả 30 cột, mà dung lượng đọc từ đĩa còn tăng lên nhiều lần.",
            ),
            opt(
                "Avro, vì có schema đi kèm.",
                "Avro lưu theo dòng, nên vẫn phải đọc qua mọi cột. Schema giúp đọc đúng kiểu, nhưng không bỏ qua cột được.",
            ),
            opt(
                "Parquet, vì lưu theo cột: chỉ đọc hai column chunk cần, nén tốt, và có kiểu dữ liệu cố định.",
                "Engine đọc metadata để biết cột nằm đâu, rồi chỉ đọc hai cột. Giá trị cùng kiểu đứng cạnh nhau nén tốt hơn.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "Parquet chia mỗi row group thành column chunk cho từng cột, và metadata cho biết mỗi chunk nằm ở đâu. "
            "Query hai cột chỉ đọc hai cột. CSV, JSON hay Avro lưu theo dòng nên phải đi qua mọi cột."
        ),
        "tradeoff": vi("Parquet không ghi thêm từng dòng tiện như CSV, và cần job chuyển đổi khi dữ liệu về."),
        "changes_when": vi("Nếu file chỉ để gửi cho người xem bằng Excel, CSV vẫn hợp hơn."),
        "follow_up": vi("Ngoài việc chọn cột, Parquet còn giúp bỏ qua dữ liệu theo điều kiện lọc thế nào?"),
        "spoken": vi(
            "Em đổi sang Parquet, vì nó lưu theo cột. Báo cáo cần hai cột thì chỉ đọc hai column chunk đó. "
            "Dữ liệu cùng kiểu nằm cạnh nhau nên nén tốt, và kiểu cột cố định nên không phải đoán lại."
        ),
    },
    {
        "id": "sys-bt-ff-2",
        "title": vi("Định dạng cho message Kafka"),
        "kind": "single",
        "node": P("file-formats"),
        "level": M,
        "skill": "tradeoff",
        "minutes": 5,
        "objective": vi("Chọn Avro cho dữ liệu ghi từng bản ghi và cần đổi schema an toàn."),
        "tags": ["topic:file-format", "tool:avro", "tool:kafka"],
        "prompt": vi(
            "App bán hàng gửi mỗi đơn hàng thành một message lên Kafka, vài trăm message mỗi giây. Nhiều team đọc các message này, và schema đơn hàng thỉnh thoảng có thêm cột. Hiện dùng JSON, và đã hai lần một team bên đọc bị hỏng vì cột đổi kiểu mà không ai báo. "
            "Bạn chọn định dạng message nào?"
        ),
        "hints": [
            vi("Mỗi message là một bản ghi hay một khối nhiều dòng?"),
            vi("Định dạng nào đi kèm schema và có luật đọc bằng schema mới hơn?"),
        ],
        "options": [
            opt(
                "Parquet, vì nhanh nhất cho phân tích.",
                "Parquet hợp cho file lớn nhiều dòng để đọc theo cột. Một message một đơn hàng không tận dụng được gì, mà còn tốn metadata.",
            ),
            opt(
                "CSV, vì nhỏ gọn hơn JSON.",
                "Không có kiểu dữ liệu, không có schema, thêm cột là dễ lệch vị trí.",
            ),
            opt(
                "Avro, với schema được quản lý tập trung và luật tương thích khi thêm cột.",
                "Avro lưu theo dòng, nhị phân gọn, và luôn đọc kèm schema lúc ghi. Người đọc dùng schema mới hơn vẫn đọc được dữ liệu cũ theo luật schema resolution.",
            ),
            opt(
                "Giữ JSON, thêm một trang wiki mô tả các cột.",
                "Wiki không ngăn được ai đó đổi kiểu cột. Lỗi vẫn chỉ được phát hiện khi bên đọc hỏng.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Message là từng bản ghi, nên định dạng theo dòng hợp hơn. Tài liệu Avro: schema lúc ghi luôn có mặt khi đọc, và có thể đọc bằng một schema khác nhưng tương thích. "
            "Quản lý schema tập trung cho phép từ chối thay đổi phá vỡ tương thích trước khi nó tới bên đọc."
        ),
        "tradeoff": vi("Cần thêm một nơi quản lý schema, và message nhị phân không đọc bằng mắt được như JSON."),
        "changes_when": vi("Nếu chỉ có một bên đọc và schema rất ổn định, JSON có thể đủ đơn giản."),
        "follow_up": vi("Khi các message Avro này được nạp vào data lake để phân tích, bạn lưu chúng ở định dạng nào?"),
        "spoken": vi(
            "Mỗi message là một bản ghi, nên em chọn Avro, lưu theo dòng và nhị phân gọn. "
            "Avro luôn đọc kèm schema, và bên đọc dùng schema mới hơn vẫn đọc được dữ liệu cũ. "
            "Em thêm quản lý schema tập trung để chặn thay đổi phá tương thích."
        ),
    },
    {
        "id": "sys-bt-ff-3",
        "title": vi("Hàng chục nghìn file Parquet nhỏ"),
        "kind": "single",
        "node": P("file-formats"),
        "level": S,
        "skill": "operations",
        "minutes": 7,
        "objective": vi("Xử lý vấn đề file nhỏ mà không làm hỏng dữ liệu đang được đọc."),
        "tags": ["topic:file-format", "topic:small-files", "tool:parquet"],
        "prompt": vi(
            "Một job streaming ghi một file Parquet mỗi 10 giây vào thư mục ngày, khoảng 8.600 file mỗi ngày, mỗi file vài MB. Query của analyst trên một tuần dữ liệu từ 40 giây lên 6 phút, phần lớn thời gian là liệt kê và mở file. Analyst đọc bảng suốt ngày. "
            "Bạn sửa thế nào?"
        ),
        "hints": [
            vi("Thời gian đi vào đâu: đọc dữ liệu hay mở file và đọc metadata?"),
            vi("Gộp file trong lúc có người đang đọc thì có rủi ro gì?"),
            vi("Có cách nào đổi tập file của bảng trong một bước duy nhất không?"),
        ],
        "options": [
            opt(
                "Giảm job streaming xuống ghi một file mỗi giây để mỗi file nhỏ hơn.",
                "Làm số file tăng gấp mười. Vấn đề nằm ở số lượng file, không phải kích thước mỗi file.",
            ),
            opt(
                "Dùng định dạng bảng như Iceberg hay Delta, chạy compaction định kỳ gộp file nhỏ thành file vài trăm MB; mỗi lần gộp được commit thành một snapshot mới nên người đọc luôn thấy bảng đầy đủ.",
                "Ít file thì ít lần mở file và đọc metadata. Commit nguyên tử nghĩa là query đang chạy đọc snapshot cũ, query mới đọc snapshot mới, không ai thấy trạng thái nửa vời.",
            ),
            opt(
                "Viết script gộp file trong thư mục rồi xóa file cũ, chạy mỗi giờ.",
                "Trong lúc script chạy, query có thể đọc cả file gộp lẫn file cũ chưa xóa, ra số trùng. Hoặc file bị xóa giữa lúc đang đọc.",
            ),
            opt(
                "Chuyển sang CSV để không phải đọc metadata Parquet.",
                "Mất mọi lợi thế của định dạng cột, mà số file vẫn y nguyên.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Mỗi file Parquet tốn một lần mở và đọc metadata, nên hàng chục nghìn file nhỏ làm query chậm dù dữ liệu không nhiều. "
            "Gộp file là đúng hướng, nhưng gộp bằng tay trên thư mục đang được đọc dễ làm người đọc thấy dữ liệu trùng hoặc thiếu. "
            "Định dạng bảng commit thay đổi thành snapshot mới, nên compaction an toàn khi có người đang đọc."
        ),
        "tradeoff": vi("Compaction tốn tính toán, và file cũ phải được dọn sau khi không còn snapshot nào trỏ tới."),
        "changes_when": vi("Nếu bảng chỉ được đọc sau khi ngày kết thúc, có thể gộp một lần vào cuối ngày mà không cần định dạng bảng."),
        "follow_up": vi("Job streaming có thể tự ghi file lớn hơn không, và đổi lại mất gì?"),
        "spoken": vi(
            "Vấn đề là số lượng file: mỗi file tốn một lần mở và đọc metadata. "
            "Em dùng Iceberg hoặc Delta và chạy compaction định kỳ gộp thành file vài trăm MB. "
            "Mỗi lần gộp là một snapshot mới, nên analyst đang đọc không bao giờ thấy dữ liệu trùng hay thiếu."
        ),
    },
    {
        "id": "sys-bt-tq-1",
        "title": vi("Phân tích 3 GB không cần cluster"),
        "kind": "single",
        "node": P("trino-duckdb"),
        "level": J,
        "skill": "cost",
        "minutes": 3,
        "objective": vi("Biết khi nào một engine chạy trong process là đủ."),
        "tags": ["tool:duckdb", "tool:spark"],
        "prompt": vi(
            "Analyst cần tính tỷ lệ bỏ giỏ hàng theo tuần trong 3 tháng. Dữ liệu là file Parquet, sau khi lọc khoảng 3 GB. Hiện mỗi lần phải xin cluster Spark, chờ 10 phút khởi động. Laptop của analyst có 16 GB RAM. Bạn gợi ý gì?"
        ),
        "hints": [
            vi("3 GB có vừa một máy không?"),
            vi("Có engine SQL nào không cần cài server không?"),
        ],
        "options": [
            opt(
                "Dùng DuckDB trên laptop, đọc thẳng file Parquet bằng SQL.",
                "DuckDB chạy trong process, không có server, nhắm tới truy vấn phân tích và đẩy bộ lọc cùng danh sách cột xuống lúc đọc Parquet. 3 GB vừa sức một laptop.",
            ),
            opt(
                "Giữ cluster Spark chạy suốt ngày để khỏi chờ khởi động.",
                "Hết chờ, nhưng trả tiền cluster cả ngày cho vài query 3 GB.",
            ),
            opt(
                "Dựng một cluster Trino riêng cho analyst.",
                "Một cluster cần vận hành, giám sát, phân quyền, quá nặng cho một người với 3 GB.",
            ),
            opt(
                "Tải dữ liệu vào PostgreSQL trên laptop rồi query.",
                "Phải nạp dữ liệu trước, và PostgreSQL lưu theo dòng nên chậm hơn cho truy vấn quét nhiều dòng.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Tài liệu DuckDB: không có server để cài, chạy ngay trong process, nhắm tới truy vấn phân tích, và đẩy bộ lọc cùng danh sách cột vào lúc đọc Parquet. "
            "Với vài GB và một người dùng, không cần cluster."
        ),
        "tradeoff": vi("Giới hạn ở một máy. Dữ liệu lớn hẳn lên hay cần chia sẻ cho nhiều người thì phải chuyển sang công cụ khác."),
        "changes_when": vi("Nếu dữ liệu là vài trăm GB, hay cả team cùng cần query, Trino, Spark hoặc kho phân tích có quản lý hợp hơn."),
        "follow_up": vi("Analyst muốn chia sẻ kết quả với team mỗi tuần. Bạn đưa query này vào đâu?"),
        "spoken": vi(
            "3 GB vừa một laptop, nên em gợi ý DuckDB, đọc thẳng Parquet bằng SQL. "
            "Không cần server, không chờ cluster, và DuckDB chỉ đọc cột và row group cần. "
            "Lớn hơn nhiều hay nhiều người dùng chung thì mới cần cluster."
        ),
    },
    {
        "id": "sys-bt-tq-2",
        "title": vi("SQL cho 50 người trên data lake"),
        "kind": "single",
        "node": P("trino-duckdb"),
        "level": M,
        "skill": "tradeoff",
        "minutes": 5,
        "objective": vi("Chọn engine cho nhiều người query tương tác trên dữ liệu lớn ở nhiều nơi."),
        "tags": ["tool:trino", "tool:duckdb", "tool:postgresql"],
        "prompt": vi(
            "Team BI có 50 người cần chạy SQL tương tác trên data lake vài chục TB (bảng Iceberg), đôi khi cần thêm bảng khách hàng trong PostgreSQL. Không muốn chép dữ liệu sang chỗ mới. Bạn chọn gì?"
        ),
        "hints": [
            vi("Có cần cluster không, với vài chục TB và 50 người?"),
            vi("Engine nào truy cập được cả Iceberg và PostgreSQL mà không cần chép dữ liệu?"),
        ],
        "options": [
            opt(
                "Cho mỗi người một bản DuckDB trên laptop.",
                "Vài chục TB không vừa một máy, và 50 người mỗi người kéo dữ liệu về riêng thì tốn băng thông và khó phân quyền.",
            ),
            opt(
                "Chép toàn bộ data lake vào PostgreSQL.",
                "PostgreSQL là database OLTP lưu theo dòng, không hợp cho phân tích vài chục TB. Lại phải chép dữ liệu.",
            ),
            opt(
                "Một cluster Trino, khai báo catalog cho Iceberg và PostgreSQL, phân quyền theo catalog.",
                "Trino là engine truy vấn phân tán, truy cập dữ liệu qua connector, có connector cho Iceberg và PostgreSQL. Không cần chép dữ liệu.",
            ),
            opt(
                "Viết job Spark batch cho mỗi câu hỏi của BI.",
                "Mỗi câu hỏi phải chờ viết và chạy job, không phải SQL tương tác.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Tài liệu Trino: engine truy vấn phân tán, coordinator chia việc cho worker, truy cập nguồn qua connector như Iceberg hay PostgreSQL. Mỗi nguồn là một catalog. "
            "Trino không lưu dữ liệu nên không cần chép, và hợp cho nhiều người query tương tác."
        ),
        "tradeoff": vi("Phải vận hành cluster. Mặc định một node hỏng làm query thất bại, nên query rất dài cần bật fault-tolerant execution hoặc chạy bằng Spark."),
        "changes_when": vi("Nếu không muốn vận hành cluster, một kho phân tích có quản lý đọc được Iceberg cũng là lựa chọn."),
        "follow_up": vi("Query kết hợp Iceberg với PostgreSQL có thể làm chậm database production thế nào, và bạn bảo vệ nó ra sao?"),
        "spoken": vi(
            "Em chọn một cluster Trino. Trino là engine phân tán, đọc qua connector, nên khai báo một catalog cho Iceberg và một cho PostgreSQL mà không cần chép dữ liệu. "
            "Phân quyền theo catalog. Đổi lại phải vận hành cluster."
        ),
    },
    {
        "id": "sys-bt-tq-3",
        "title": vi("Job 2 TB chạy cả đêm trên DuckDB"),
        "kind": "single",
        "node": P("trino-duckdb"),
        "level": S,
        "skill": "reliability",
        "minutes": 7,
        "objective": vi("Chọn engine cho job batch lớn, chạy lâu, cần chịu lỗi."),
        "tags": ["tool:duckdb", "tool:trino", "tool:spark"],
        "prompt": vi(
            "Một job hằng đêm dựng lại bảng phiên cho 2 năm sự kiện, khoảng 2 TB, với nhiều join và window function. Có người viết nó bằng DuckDB trên một VM 64 GB RAM. Job chạy 9 tiếng, đêm qua VM hết đĩa vì ghi tràn và job hỏng ở giờ thứ 8. Có hai đề xuất: chuyển sang Trino hoặc sang Spark. "
            "Bạn chọn gì?"
        ),
        "hints": [
            vi("Job chạy lâu bị hỏng giữa chừng thì phải làm lại từ đâu?"),
            vi("Trino mặc định xử lý node hỏng thế nào?"),
            vi("Có cần dựng lại cả 2 năm mỗi đêm không?"),
        ],
        "options": [
            opt(
                "Giữ DuckDB, gắn thêm đĩa lớn hơn cho VM.",
                "Qua được lỗi hết đĩa, nhưng vẫn một máy chạy 9 tiếng, hỏng giờ thứ 8 là mất cả đêm.",
            ),
            opt(
                "Chuyển sang Spark trên cluster, và đổi job sang chỉ dựng lại vài ngày gần nhất thay vì cả 2 năm.",
                "Spark chạy task song song, task hỏng được chạy lại riêng. Chỉ xử lý vài ngày gần nhất làm job nhỏ đi rất nhiều, nên hỏng cũng mất ít.",
            ),
            opt(
                "Chuyển sang Trino với cấu hình mặc định.",
                "Trino nhanh cho query tương tác, nhưng theo tài liệu, mặc định một node hỏng làm cả query thất bại và phải chạy lại bằng tay. Với job 2 TB chạy lâu, rủi ro vẫn cao.",
            ),
            opt(
                "Chạy DuckDB song song trên 10 VM, mỗi VM một phần dữ liệu, rồi tự ghép kết quả.",
                "Tự viết lại phần chia việc, chuyển dữ liệu giữa các máy và chạy lại khi hỏng, tức là tự làm lại một engine phân tán.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Job batch lớn, chạy lâu, nhiều join cần engine phân tán biết chạy lại task hỏng: Spark hợp với việc này. "
            "Trino mặc định làm cả query thất bại khi một node hỏng. Nhưng thay đổi lớn nhất là bỏ việc dựng lại 2 năm mỗi đêm, chỉ xử lý phần dữ liệu mới."
        ),
        "tradeoff": vi("Spark cần cluster và người vận hành. Xử lý tăng dần phải lo các phiên kéo qua ranh giới ngày."),
        "changes_when": vi("Nếu thật sự phải dựng lại toàn bộ hiếm khi, như khi đổi logic, có thể chạy một lần lớn trên Spark, còn hằng đêm chỉ chạy phần mới."),
        "follow_up": vi("Khi đổi logic phiên, bạn dựng lại 2 năm dữ liệu thế nào mà không làm gián đoạn người đang dùng bảng?"),
        "spoken": vi(
            "Em chuyển sang Spark trên cluster, vì Spark chạy lại được từng task hỏng thay vì cả job. "
            "Trino mặc định làm cả query thất bại khi một node hỏng, không hợp cho job dài. "
            "Quan trọng hơn, em đổi job sang chỉ xử lý vài ngày gần nhất thay vì dựng lại 2 năm mỗi đêm."
        ),
    },
    {
        "id": "sys-bt-multi-slow-job",
        "title": vi("Vì sao job Spark chậm"),
        "kind": "multi",
        "node": G,
        "level": M,
        "skill": "diagnosis",
        "minutes": 5,
        "objective": vi("Nhận ra các nguyên nhân phổ biến làm job batch chậm."),
        "tags": ["tool:spark", "topic:shuffle", "topic:file-format"],
        "prompt": vi(
            "Job Spark hằng đêm đọc sự kiện và dựng phễu, gần đây chậm từ 25 phút lên 3 tiếng. Những quan sát nào dưới đây **có thể là nguyên nhân** làm job chậm? Chọn tất cả đáp án đúng."
        ),
        "hints": [
            vi("Với mỗi quan sát, hỏi: nó làm job đọc nhiều hơn, chuyển nhiều hơn, hay tính lại nhiều hơn?"),
            vi("Có quan sát chỉ là cấu hình bình thường."),
        ],
        "options": [
            opt(
                "Một task của bước join chạy lâu gấp 50 lần các task khác.",
                "Đúng: dấu hiệu skew, một key nóng dồn về một task.",
            ),
            opt(
                "Thư mục sự kiện có 8.600 file Parquet vài MB mỗi ngày.",
                "Đúng: vấn đề file nhỏ, mất thời gian mở file và đọc metadata.",
            ),
            opt(
                "Code gọi `count()` sau mỗi bước mà không cache.",
                "Đúng: mỗi action làm Spark tính lại chuỗi từ đầu.",
            ),
            opt(
                "AQE đang bật.",
                "Không: AQE bật mặc định từ Spark 3.2.0 và giúp gộp partition nhỏ, xử lý skew.",
            ),
            opt(
                "Bảng sản phẩm 2 MB được broadcast.",
                "Không: broadcast bảng nhỏ giúp tránh shuffle bảng lớn.",
            ),
        ],
        "correct": [0, 1, 2],
        "explain": vi(
            "Ba nguyên nhân phổ biến: skew làm một task gánh phần lớn việc, file nhỏ làm engine tốn thời gian mở file, và action thừa làm tính lại chuỗi. "
            "AQE và broadcast join là những thứ giúp job nhanh hơn, không phải nguyên nhân làm chậm."
        ),
        "tradeoff": vi("Mỗi nguyên nhân có cách sửa riêng. Spark UI là nơi đầu tiên để xem thời gian đi vào đâu."),
        "pitfalls": [
            vi("Tăng tài nguyên cluster trước khi xem Spark UI. Thêm máy không sửa được skew hay file nhỏ."),
        ],
    },
    {
        "id": "sys-bt-case-clickstream",
        "title": vi("Thiết kế job clickstream hằng đêm"),
        "kind": "case",
        "node": G,
        "level": S,
        "skill": "tradeoff",
        "minutes": 15,
        "objective": vi(
            "Thiết kế job batch từ sự kiện thô tới bảng phễu: chọn chu kỳ, định dạng, partition, cách join và engine cho người dùng."
        ),
        "tags": ["tool:spark", "tool:parquet", "tool:duckdb", "tool:trino", "topic:shuffle"],
        "prompt": vi(
            """
**Thiết kế job clickstream cho cửa hàng đồ gia dụng.** Web và app gửi sự kiện (xem sản phẩm, thêm giỏ, thanh toán) vào object storage dưới dạng file JSON nhỏ.
Bạn thiết kế pipeline dựng bảng phễu chuyển đổi theo ngày, theo sản phẩm và theo nguồn quảng cáo. Trả lời từng quyết định như khi đứng trước người phỏng vấn.
"""
        ),
        "hints": [
            vi("Đọc kỹ yêu cầu về độ trễ, dữ liệu đến trễ và người dùng."),
            vi("Mỗi bước loại bớt một lỗi hiệu năng hay gặp."),
        ],
        "requirements": [
            [vi("Khối lượng"), vi("Khoảng 40 GB sự kiện mỗi ngày, giữ 2 năm")],
            [vi("Độ trễ"), vi("Marketing xem phễu mỗi sáng lúc 8 giờ")],
            [vi("Dữ liệu trễ"), vi("Sự kiện từ app có thể đến trễ tới 48 giờ")],
            [vi("Khách vãng lai"), vi("Khoảng 30% sự kiện không có `user_id`")],
            [vi("Bảng phụ"), vi("`products` 8.000 dòng; `customers` 300.000 dòng")],
            [vi("Người dùng"), vi("Analyst khám phá vài tuần dữ liệu; team BI 50 người cần SQL trên cả 2 năm")],
        ],
        "steps": [
            {
                "kind": "single",
                "criterion": vi("Chu kỳ xử lý"),
                "points": 15,
                "prompt": vi("Bạn chạy pipeline theo chu kỳ nào?"),
                "options": [
                    opt(
                        "Streaming liên tục với Flink, cập nhật phễu từng giây.",
                        "Vượt xa yêu cầu xem mỗi sáng, và tốn công vận hành cùng xử lý dữ liệu trễ 48 giờ.",
                    ),
                    opt(
                        "Batch hằng đêm, mỗi lần xử lý lại 3 ngày gần nhất và ghi đè các ngày đó.",
                        "Đủ cho việc xem lúc 8 giờ. Xử lý lại 3 ngày bắt được sự kiện trễ tới 48 giờ. Ghi đè theo ngày giúp chạy lại an toàn.",
                    ),
                    opt(
                        "Batch hằng đêm, chỉ xử lý đúng ngày hôm qua.",
                        "Sự kiện đến trễ sau khi ngày đã chạy sẽ không bao giờ được tính.",
                    ),
                    opt(
                        "Batch mỗi tuần để tiết kiệm.",
                        "Marketing cần số mỗi sáng.",
                    ),
                ],
                "correct": [1],
            },
            {
                "kind": "single",
                "criterion": vi("Định dạng lưu"),
                "points": 15,
                "prompt": vi("Sự kiện đến dạng JSON nhỏ. Bạn lưu lớp dữ liệu đã làm sạch thế nào?"),
                "options": [
                    opt(
                        "Giữ JSON như lúc đến cho đơn giản.",
                        "Lưu theo dòng, không có kiểu cố định, và hàng nghìn file nhỏ mỗi ngày.",
                    ),
                    opt(
                        "Gộp thành CSV lớn theo ngày.",
                        "Ít file hơn nhưng vẫn lưu theo dòng, phải đọc mọi cột.",
                    ),
                    opt(
                        "Parquet, file vài trăm MB, trong một bảng Iceberg hay Delta để ghi đè theo ngày và compaction an toàn.",
                        "Lưu theo cột, kiểu cố định, file đủ lớn. Định dạng bảng cho phép ghi đè ba ngày gần nhất mà người đọc không thấy trạng thái nửa vời.",
                    ),
                    opt(
                        "Avro, vì có schema.",
                        "Avro hợp cho message từng bản ghi, nhưng lưu theo dòng nên chậm cho phân tích quét vài cột.",
                    ),
                ],
                "correct": [2],
            },
            {
                "kind": "single",
                "criterion": vi("Partition"),
                "points": 15,
                "prompt": vi("Bảng sự kiện đã làm sạch partition theo gì?"),
                "options": [
                    opt(
                        "`event_date`, sắp theo `user_id` trong mỗi ngày.",
                        "Lọc theo ngày chỉ đọc đúng thư mục. Sắp theo `user_id` giúp thống kê min/max bỏ qua row group khi lọc theo khách.",
                    ),
                    opt(
                        "`event_date` và `user_id`.",
                        "Hàng triệu thư mục nhỏ mỗi ngày.",
                    ),
                    opt(
                        "`product_id`.",
                        "8.000 thư mục, và query theo ngày phải đọc mọi thư mục.",
                    ),
                    opt(
                        "Không partition.",
                        "Mỗi lần xử lý 3 ngày phải quét cả 2 năm.",
                    ),
                ],
                "correct": [0],
            },
            {
                "kind": "multi",
                "criterion": vi("Join và skew"),
                "points": 20,
                "prompt": vi("Những cách nào đúng khi join sự kiện với `products` và `customers`? Chọn tất cả."),
                "options": [
                    opt("Broadcast `products` (8.000 dòng).", "Bảng nhỏ, gửi tới mọi executor, bảng sự kiện không phải shuffle."),
                    opt("Tách 30% sự kiện không có `user_id` ra trước khi join với `customers`.", "Bỏ key nóng, các task đều nhau."),
                    opt("Tắt AQE để kế hoạch chạy ổn định.", "AQE giúp gộp partition nhỏ và tách partition lệch. Tắt đi là mất hai thứ đó."),
                    opt("Repartition sự kiện thành 1 partition trước khi ghi cho gọn.", "Một task phải ghi cả 40 GB, mất hết song song."),
                    opt("Giữ AQE bật để Spark tự xử lý skew còn lại trong sort-merge join.", "AQE skew join tách partition quá lớn thành nhiều task."),
                ],
                "correct": [0, 1, 4],
            },
            {
                "kind": "single",
                "criterion": vi("Engine cho analyst"),
                "points": 15,
                "prompt": vi("Analyst khám phá vài tuần dữ liệu, khoảng vài GB sau khi lọc. Họ dùng gì?"),
                "options": [
                    opt(
                        "Xin cluster Spark cho mỗi lần phân tích.",
                        "Chờ khởi động lâu hơn thời gian chạy query.",
                    ),
                    opt(
                        "Query thẳng file JSON thô.",
                        "Chậm, và bỏ qua mọi bước làm sạch.",
                    ),
                    opt(
                        "Tải về Excel.",
                        "Vài GB vượt giới hạn của bảng tính.",
                    ),
                    opt(
                        "DuckDB đọc bảng Parquet đã làm sạch.",
                        "Không cần server, đọc thẳng Parquet với pushdown. Vài GB vừa một máy.",
                    ),
                ],
                "correct": [3],
            },
            {
                "kind": "single",
                "criterion": vi("Engine cho team BI"),
                "points": 20,
                "prompt": vi("50 người cần SQL tương tác trên cả 2 năm. Bạn chọn gì?"),
                "options": [
                    opt(
                        "Mỗi người một DuckDB.",
                        "2 năm dữ liệu không vừa một máy, và mỗi người tự kéo dữ liệu về.",
                    ),
                    opt(
                        "Một cluster Trino với catalog trỏ tới bảng Iceberg/Delta, hoặc một kho phân tích có quản lý.",
                        "Engine phân tán cho nhiều người query tương tác, đọc dữ liệu tại chỗ, phân quyền tập trung.",
                    ),
                    opt(
                        "Chép bảng sang PostgreSQL production.",
                        "Database OLTP, lưu theo dòng, và tải phân tích đè lên hệ thống bán hàng.",
                    ),
                    opt(
                        "Job Spark batch cho mỗi câu hỏi.",
                        "Không phải SQL tương tác.",
                    ),
                ],
                "correct": [1],
            },
        ],
        "explain": vi(
            "Yêu cầu xem mỗi sáng nên batch hằng đêm là đủ, xử lý lại 3 ngày để bắt dữ liệu trễ. Dữ liệu sạch lưu Parquet trong định dạng bảng, partition theo ngày. "
            "Join dùng broadcast cho bảng nhỏ, tách khách vãng lai để tránh skew, và giữ AQE. "
            "Analyst dùng DuckDB cho phần nhỏ. Team BI dùng Trino hoặc kho phân tích có quản lý cho cả 2 năm."
        ),
        "tradeoff": vi(
            "Xử lý lại 3 ngày mỗi đêm tốn gấp ba so với chỉ một ngày, đổi lại số liệu đúng khi có dữ liệu trễ. "
            "Hai engine cho hai nhóm người dùng nghĩa là phải giữ cả hai đọc cùng một bảng và cùng định nghĩa."
        ),
        "pitfalls": [
            vi("Chỉ xử lý ngày hôm qua: sự kiện trễ không bao giờ được tính."),
            vi("Partition theo cột có quá nhiều giá trị: hàng triệu file nhỏ."),
        ],
    },
]

# Spec hình: area:batch (bản 2, 2026-12-05)

Viết lại theo cách đã duyệt cho Modeling và Foundations: mỗi hình đi theo **thứ tự dẫn dắt của
nguồn uy tín** (thứ tự bước, cấu trúc hình), dùng dữ liệu và lời của Chalkline, không chép chữ hay
ảnh của nguồn. Mỗi mục ghi "Dẫn dắt theo".

Luật chung: nhãn trong hình bằng tiếng Anh; số lấy từ bài đọc (`system_content_batch.py`); số thêm
vào gắn nhãn nhỏ "illustrative". Bảng hiện dòng dữ liệu thật. Mũi tên là đường nối thật. Desktop
only, vùng hình khoảng 712px, các bước xếp dọc. Giá trị trong ô không xuống dòng. Khi tích hợp:
thêm 5 tên vào `FIGURES` trong `scripts/build_system.py`.

## bt-latency-spectrum

- Chủ đề: batch-vs-streaming.
- Dẫn dắt theo: Apache Flink "Architecture", mục Process Unbounded and Bounded Data
  (https://flink.apache.org/what-is-flink/flink-architecture/): một trục thời gian sự kiện có
  "start of the stream", "now", "future"; unbounded stream chạy từ lúc bắt đầu qua "now" không có
  điểm cuối, bounded stream là một đoạn có đầu có cuối. Spark Structured Streaming "Basic Concepts"
  (https://spark.apache.org/docs/latest/streaming/getting-started.html): luồng là một Input Table
  cứ thêm dòng; mỗi trigger (ví dụ mỗi 1 giây) query chạy trên dữ liệu tới lúc đó và cập nhật Result
  Table, vẽ thành các cột time 1, 2, 3.
- Ý chính: batch và streaming khác ở chỗ dữ liệu có giới hạn hay không; micro-batch và batch mỗi giờ
  là cùng một ý, chỉ khác độ dài đoạn cắt.
- Bố cục: hai khối xếp dọc.
  1. **Bounded and unbounded.** Một trục thời gian ngang với các chấm sự kiện web. Mốc "start",
     "yesterday 00:00", "yesterday 24:00", "now (10:00)", vùng "future" để trống bên phải.
     Một ngoặc dưới trục ôm đoạn hôm qua: "bounded: yesterday's events → nightly batch at 02:00".
     Một mũi tên trên trục chạy từ "start" qua "now" và tiếp tục ra vùng future, nét đứt sau "now":
     "unbounded: events still arriving → streaming".
  2. **Same stream, cut into batches.** Ba hàng cùng trục từ 07:00 tới 10:00 (illustrative), mỗi
     hàng cắt luồng thành các đoạn liên tiếp, theo kiểu các cột trigger của Spark:
     - "micro-batch (Structured Streaming): from ≈ 100 ms": rất nhiều vạch cắt dày.
     - "hourly batch": 3 đoạn 07–08, 08–09, 09–10, mỗi đoạn có nhãn nhỏ "run at 08:00"…;
       hàng này tô màu nhấn, nhãn bên phải "what marketing needs: adjust ad budget each hour".
     - "nightly batch": không có vạch trong khoảng này, nhãn "next run 02:00".
     Một dòng nhỏ dưới cùng: "late mobile events: each hourly run re-reads the last 3 hours"
     (bài đọc), với một chấm sự kiện đến trễ rơi vào đoạn 07–08 khi đang ở 10:00.
- Caption vi: "Hôm qua là dữ liệu có giới hạn, còn sự kiện đang tới thì không; micro-batch và batch mỗi giờ chỉ khác độ dài đoạn cắt."
- Caption en: "Yesterday is bounded, today's arriving events are not; a micro-batch and an hourly batch differ only in how long each cut is."

## bt-mr-vs-spark

- Chủ đề: mapreduce-to-spark.
- Dẫn dắt theo: Hadoop "MapReduce Tutorial", ví dụ WordCount
  (https://hadoop.apache.org/docs/stable/hadoop-mapreduce-client/hadoop-mapreduce-client-core/MapReduceTutorial.html):
  lần theo dữ liệu thật qua từng bước, "the first map emits …, the second map emits …", rồi kết quả
  reduce; Spark "RDD Programming Guide", mục Basics
  (https://spark.apache.org/docs/latest/rdd-programming-guide.html): đi từng dòng code, dòng nào
  là transformation thì "not computed yet", tới action thì Spark mới chia việc thành task và chạy.
- Ý chính: MapReduce là một cặp map/reduce mỗi job, chuỗi 5 job ghi HDFS 5 lần; Spark nhận cả chuỗi
  rồi mới chạy một lần, chỉ dừng lại ở các chỗ shuffle.
- Bố cục: ba khối xếp dọc.
  1. **One MapReduce job: count views per product.** Hai map task, mỗi task một cột cặp
     key/value như WordCount: map 1 emits (P01, 1) (P02, 1) (P01, 1); map 2 emits (P03, 1) (P01, 1)
     (P03, 1) (product_id illustrative). Đường nối chéo nhãn "shuffle: same key → same reducer".
     Reduce: P01 → 3, P02 → 1, P03 → 2. Ở hai đầu: "input on HDFS", "output on HDFS".
  2. **Five chained jobs.** Một hàng 5 hộp job: filter events → group by session → join orders →
     funnel → rank products (bài đọc). Giữa mỗi cặp là một hình trụ "HDFS" (ghi rồi đọc lại). Hộp
     thứ 3 viền cảnh báo, nhãn "fails: script decides where to restart". Cuối hàng: "≈ 2 h".
  3. **Same steps in Spark: lazy until an action.** Bên trái khối code 6 dòng (filter, groupBy
     session, join orders, funnel, rank, `.write…`). Bên phải mỗi dòng một nhãn ngắn thẳng hàng:
     năm dòng đầu "recorded, not run (transformation)"; dòng `write` tô nhấn "action → plan the
     whole chain, run one job". Dưới khối code: một dải "one application, executors live the whole
     run" chia thành 3 stage, ranh giới stage đánh dấu "shuffle" tại groupBy session và join
     (bài đọc: shuffle vẫn còn ở groupBy và join); giữa các bước trong cùng stage ghi "in memory".
     Một bước có nhãn `cache()` với dòng nhỏ "reused by several actions".
- Caption vi: "MapReduce ghi HDFS sau mỗi job; Spark ghi nhớ các transformation, tới action mới lập kế hoạch cả chuỗi và chỉ dừng ở chỗ shuffle."
- Caption en: "MapReduce writes HDFS after every job; Spark records the transformations, plans the whole chain at the action and only stops at shuffles."

## bt-skewed-shuffle

- Chủ đề: shuffle-partition.
- Dẫn dắt theo: Spark "RDD Programming Guide", mục Shuffle operations → Background
  (https://spark.apache.org/docs/latest/rdd-programming-guide.html#shuffle-operations): lấy một phép
  theo key, chỉ ra các giá trị của một key nằm rải ở nhiều partition, phải gom về một chỗ, nên mỗi
  task đọc từ mọi partition (all-to-all); Spark SQL "Performance Tuning", mục Optimizing Skew Join
  (https://spark.apache.org/docs/latest/sql-performance-tuning.html): partition lệch được tách
  thành các task cỡ gần bằng nhau.
- Ý chính: shuffle dồn mọi dòng cùng key về một task; key `NULL` chiếm 30% nên một task chạy 4 giờ.
  Bảng nhỏ thì broadcast, key đặc biệt thì tách riêng.
- Bố cục: ba khối xếp dọc, theo thứ tự bài đọc.
  1. **Shuffle by user_id.** Trái: 3 partition đầu vào, mỗi partition 4 dòng sự kiện với user_id
     trộn lẫn (U1, U2, NULL, U3…, illustrative). Phải: 3 partition sau shuffle, mỗi partition chỉ
     chứa một nhóm key. Đường nối từ mọi partition trái tới mọi partition phải (all-to-all), nhãn
     "every output task reads from every input partition: disk, serialisation, network".
     Nhãn nhỏ: "default 200 shuffle partitions".
  2. **Broadcast instead of shuffle.** `products` 8,000 rows (bài đọc) được chép tới 3 executor,
     mỗi executor giữ một partition `events` (40 GB tổng). Nhãn "below 10 MB → broadcast; events
     do not move".
  3. **Skew.** Biểu đồ thời gian task kiểu Spark UI: 199 thanh ngắn "minutes", một thanh rất dài
     tô cảnh báo "user_id = NULL · 30% of events · 4 h, then out of memory" (số trong bài). Vẽ đại
     diện khoảng 12 thanh ngắn với nhãn "199 tasks". Dưới, hai cách sửa cạnh nhau:
     - "Split off NULL": NULL đi đường riêng không qua join; các thanh còn lại đều.
     - "AQE skew join": thanh dài được cắt thành 4 thanh ngắn ngang nhau (số 4 illustrative).
- Caption vi: "Shuffle gom mọi dòng cùng key về một task, nên key NULL chiếm 30% làm một task chạy 4 giờ; bảng nhỏ thì broadcast, key đặc biệt thì tách riêng."
- Caption en: "A shuffle sends every row of a key to one task, so a NULL key with 30% of rows runs for 4 hours; broadcast small tables and split off special keys."

## bt-row-vs-column

- Chủ đề: file-formats.
- Dẫn dắt theo: Wikipedia "Column-oriented DBMS", mục Description
  (https://en.wikipedia.org/wiki/Column-oriented_DBMS): một bảng nhỏ hai chiều, rồi cùng bảng đó
  xếp thành một dải tuyến tính theo dòng, rồi theo cột; Apache Parquet "File Format"
  (https://parquet.apache.org/docs/file-format/): bố cục file "PAR1", column chunk theo từng row
  group, File Metadata ở cuối; reader đọc metadata trước, rồi chỉ đọc column chunk cần.
- Ý chính: lưu theo cột thì query hai cột chỉ đọc hai đoạn liền nhau; footer có min/max nên bỏ qua
  được cả row group.
- Bố cục: ba khối xếp dọc.
  1. **One table, two ways to lay it on disk.** Bảng 3 dòng × 4 cột: event_date | event_type |
     product_id | price (giá trị illustrative; một ô price rỗng như bài đọc nói). Dưới, hai dải
     ô tuyến tính:
     - "row-oriented (CSV, Avro)": dòng 1 đủ 4 giá trị, rồi dòng 2, rồi dòng 3. Các ô event_type và
       product_id tô nhấn nằm rải rác, nhãn "reads every value to reach 2 columns".
     - "column-oriented (Parquet, ORC)": mọi event_date, rồi mọi event_type, rồi mọi product_id,
       rồi mọi price. Hai đoạn event_type và product_id tô nhấn liền nhau, nhãn "reads 2 runs".
     Dòng nhỏ: "real file: 30 columns, 2 needed, 40 GB per day" (bài đọc).
  2. **Parquet file layout.** Một dải dọc theo đúng thứ tự trong tài liệu Parquet: `PAR1` ·
     row group 1 (4 column chunk) · row group 2 (4 column chunk) · File Metadata · length · `PAR1`.
     Hai mũi tên đánh số bên cạnh: "1 read the metadata first", "2 read only event_type and
     product_id chunks" (các chunk đó tô nhấn). Nhãn nhỏ trong một chunk: "pages: unit of
     compression".
  3. **Skip row groups with min/max.** Query `WHERE event_date = '2026-03-01'`. Bảng metadata 2
     dòng: row group 1 · min 2026-02-01 · max 2026-02-28 → "skipped" (tô mờ); row group 2 ·
     min 2026-03-01 · max 2026-03-01 → "read" (tô màu đúng). Nhãn "predicate pushdown". Ngày
     2026-03-01 và tháng 2 theo bài đọc; min/max cụ thể illustrative.
- Caption vi: "Cùng một bảng: lưu theo dòng phải đọc mọi giá trị, lưu theo cột chỉ đọc hai đoạn; footer Parquet có min/max nên row group tháng 2 bị bỏ qua."
- Caption en: "The same table: row storage reads every value, column storage reads two runs; Parquet's footer min/max lets the February row group be skipped."

## bt-engine-choice

- Chủ đề: trino-duckdb.
- Dẫn dắt theo: DuckDB "Why DuckDB", mục Simple (https://duckdb.org/why_duckdb): không có server,
  DuckDB nằm trong process của ứng dụng như SQLite; Trino docs "Trino concepts"
  (https://trino.io/docs/current/overview/concepts.html): client gửi SQL tới coordinator,
  coordinator chia việc cho workers, workers lấy dữ liệu qua connector của từng catalog, coordinator
  trả kết quả cho client. Thay lưới 2×2 tự nghĩ của bản cũ.
- Ý chính: cùng câu hỏi 3 GB, DuckDB trong process xong trước khi cluster Spark kịp khởi động; 50
  người hỏi trên hàng chục TB và PostgreSQL thì cần Trino (hoặc kho có quản lý).
- Bố cục: hai khối xếp dọc.
  1. **3 GB, one analyst.** Hai thanh thời gian cùng thang:
     - "Spark cluster": đoạn "wait for cluster 10 min" (xám) + đoạn "job 2 min" → "≈ 12 min".
     - "DuckDB on a laptop": đoạn "≈ 0.5 min" (tô màu đúng).
     Bên phải: một khung "Python process" chứa hộp `duckdb` (in-process, "no server"), mũi tên tới
     hình trụ "object storage · Parquet", nhãn "reads only the needed columns and row groups".
     Số 10 min, 2 min, nửa phút, 3 GB theo bài đọc.
  2. **50 people, tens of TB.** Sơ đồ theo thứ tự của Trino concepts: "50 BI users (clients)" →
     `coordinator` ("parse, plan, split work") → 3 `worker` → hai catalog: `iceberg` ("data lake,
     tens of TB") và `postgresql` ("customers"). Mũi tên kết quả quay về coordinator rồi về client.
     Một dòng nhỏ: "stores no data; not for OLTP". Số worker illustrative.
- Caption vi: "Vài GB cho một người: DuckDB chạy trong process, không phải chờ cluster; nhiều người trên nhiều nguồn: Trino chia việc cho workers qua connector."
- Caption en: "A few GB for one person: DuckDB runs in-process, no cluster to wait for; many people over many sources: Trino splits work across workers through connectors."

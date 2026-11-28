"""The Data Engineer track's questions (spec 066, phase 1), in English and Vietnamese.

Written for Chalkline from the owner's crawl of common interview ideas: own wording, own
names. Each item says which options are right; the build shuffles matching and ordering
items so the browser never sees them in the answer's order.

    MCQ(id, level, topic, title, question, options, correct, explain)
    MATCH(id, level, topic, title, prompt, pairs, explain)
    ORDER(id, level, topic, title, prompt, steps, explain)

Every text is a pair (English, Vietnamese).
"""


def MCQ(id, level, topic, title, question, options, correct, explain):
    return dict(
        id=id,
        kind="mcq",
        level=level,
        topic=topic,
        title=title,
        prompt=question,
        options=options,
        correct=correct,
        explain=explain,
    )


def MATCH(id, level, topic, title, prompt, pairs, explain):
    return dict(
        id=id,
        kind="matching",
        level=level,
        topic=topic,
        title=title,
        prompt=prompt,
        pairs=pairs,
        explain=explain,
    )


def ORDER(id, level, topic, title, prompt, steps, explain):
    return dict(
        id=id,
        kind="ordering",
        level=level,
        topic=topic,
        title=title,
        prompt=prompt,
        steps=steps,
        explain=explain,
    )


J, M, S = "Junior", "Middle", "Senior"

QUESTIONS = [
    # ---------------------------------------------------------------- Junior
    MCQ(
        "de-child-join-fanout",
        J,
        "Join cardinality",
        ("Two child tables, one total", "Hai bảng con, một tổng"),
        (
            "A shipment has three parcel rows and two invoice rows. Joining both child tables to "
            "the shipment and then summing invoice amounts counts each invoice three times. "
            "Which change gives correct parcel and invoice totals?",
            "Một lô hàng có ba dòng kiện hàng và hai dòng hóa đơn. Join cả hai bảng con vào lô "
            "hàng rồi cộng tiền hóa đơn thì mỗi hóa đơn bị đếm ba lần. Cách nào cho tổng kiện "
            "hàng và tổng hóa đơn đúng?",
        ),
        [
            ("Add DISTINCT to the final totals", "Thêm DISTINCT vào các tổng cuối"),
            (
                "Aggregate each child table to shipment_id first, then join",
                "Gộp từng bảng con theo shipment_id trước, rồi mới join",
            ),
            ("Make both joins inner joins", "Đổi cả hai phép join thành inner join"),
            (
                "Sort the invoice rows before joining",
                "Sắp xếp các dòng hóa đơn trước khi join",
            ),
        ],
        [1],
        (
            "Two independent child tables multiply each other's rows. Bring each one to the "
            "parent's grain (one row per shipment) before the join. DISTINCT would also merge "
            "two invoices that happen to have the same amount.",
            "Hai bảng con độc lập nhân số dòng của nhau. Hãy đưa từng bảng về đúng grain của "
            "bảng cha (một dòng mỗi lô hàng) trước khi join. DISTINCT còn gộp nhầm hai hóa đơn "
            "tình cờ có cùng số tiền.",
        ),
    ),
    MCQ(
        "de-columnar-projection",
        J,
        "File formats",
        ("Reading four columns of two hundred", "Đọc bốn cột trong hai trăm cột"),
        (
            "A dashboard reads 4 numeric columns from a 200-column table that is written once and "
            "never updated. Which storage format lets the reader skip the other 196 columns?",
            "Một dashboard đọc 4 cột số từ một bảng 200 cột, ghi một lần và không bao giờ cập "
            "nhật. Định dạng lưu trữ nào cho phép bỏ qua 196 cột còn lại khi đọc?",
        ),
        [
            (
                "One gzip-compressed JSON document per row",
                "Mỗi dòng một tài liệu JSON nén gzip",
            ),
            ("CSV with shorter column headers", "CSV với tên cột ngắn hơn"),
            (
                "Parquet with sensibly sized row groups",
                "Parquet với row group có kích thước hợp lý",
            ),
            (
                "A text file sorted by row number",
                "Một file text sắp theo số thứ tự dòng",
            ),
        ],
        [2],
        (
            "Parquet stores each column in its own chunks, so a reader fetches only the columns "
            "it asks for. Compression makes row formats smaller but still makes you read every "
            "column.",
            "Parquet lưu mỗi cột thành các khối riêng, nên chỉ cần đọc những cột được hỏi. Nén "
            "làm định dạng theo dòng nhỏ đi nhưng vẫn phải đọc mọi cột.",
        ),
    ),
    MCQ(
        "de-pruning-wrong-date",
        J,
        "Partitioning",
        (
            "Partitioned by one date, filtered by another",
            "Partition theo ngày này, lọc theo ngày kia",
        ),
        (
            "A table is partitioned by ingest_day, but queries filter on event_day, and events "
            "can arrive up to a week late. Which statement is safe?",
            "Một bảng được partition theo ingest_day nhưng các truy vấn lại lọc theo event_day, và "
            "sự kiện có thể đến trễ tới một tuần. Nhận định nào an toàn?",
        ),
        [
            (
                "A filter on event_day always prunes ingest_day partitions",
                "Lọc theo event_day luôn loại bớt được partition ingest_day",
            ),
            (
                "Event day and ingest day are interchangeable",
                "Ngày xảy ra và ngày nạp là như nhau",
            ),
            (
                "Partitioning removes the need to think about late data",
                "Đã partition thì không cần lo dữ liệu đến trễ",
            ),
            (
                "Skipping ingest partitions needs a known arrival bound or an extra filter on "
                "ingest_day",
                "Muốn bỏ qua partition ingest_day thì cần biết giới hạn độ trễ hoặc thêm điều kiện "
                "lọc trên ingest_day",
            ),
        ],
        [3],
        (
            "A condition on event_day says nothing about which ingest partitions hold the rows. "
            "With a known one-week bound you can add ingest_day BETWEEN event_day AND event_day "
            "+ 7, and only then do the extra partitions get skipped.",
            "Điều kiện trên event_day không cho biết dòng nằm ở partition ingest_day nào. Khi biết "
            "độ trễ tối đa một tuần, bạn thêm ingest_day BETWEEN event_day AND event_day + 7, lúc "
            "đó mới bỏ qua được các partition thừa.",
        ),
    ),
    MCQ(
        "de-builtins-over-udf",
        J,
        "DataFrames",
        ("Built-in expressions or a Python UDF", "Hàm có sẵn hay Python UDF"),
        (
            "A per-row label can be written with when, coalesce and arithmetic. Why prefer those "
            "over a Python UDF?",
            "Một nhãn cho từng dòng có thể viết bằng when, coalesce và phép tính. Vì sao nên dùng "
            "chúng thay vì một Python UDF?",
        ),
        [
            (
                "The optimizer can see them, and no row has to cross into a Python process",
                "Bộ tối ưu nhìn thấy được chúng, và không dòng nào phải chuyển sang tiến trình "
                "Python",
            ),
            (
                "They deduplicate business keys automatically",
                "Chúng tự loại trùng khóa nghiệp vụ",
            ),
            (
                "They guarantee the whole pipeline has no shuffle",
                "Chúng đảm bảo cả pipeline không shuffle",
            ),
            (
                "They make all nulls compare equal",
                "Chúng làm mọi giá trị null so sánh bằng nhau",
            ),
        ],
        [0],
        (
            "Built-in expressions stay inside the engine, where the planner can optimise them. A "
            "Python UDF is a black box and pays to move every row to Python and back. Neither "
            "changes joins, shuffles or null rules.",
            "Hàm có sẵn chạy ngay trong engine, nơi bộ lập kế hoạch tối ưu được. Python UDF là hộp "
            "đen và tốn chi phí đưa từng dòng sang Python rồi trả về. Cả hai đều không thay đổi "
            "join, shuffle hay quy tắc null.",
        ),
    ),
    MCQ(
        "de-groupby-exchange",
        J,
        "Execution",
        (
            "Which step moves data between machines",
            "Bước nào chuyển dữ liệu giữa các máy",
        ),
        (
            "A job filters out invalid rows, then groups by customer_code to sum charges. Which "
            "step normally redistributes rows by key across the cluster?",
            "Một job lọc bỏ dòng không hợp lệ, rồi group by customer_code để cộng tiền. Bước nào "
            "thường phân phối lại các dòng theo khóa trên toàn cụm?",
        ),
        [
            ("The row filter", "Bước lọc dòng"),
            ("The groupBy aggregation", "Bước groupBy gộp nhóm"),
            ("Renaming the output column", "Đổi tên cột kết quả"),
            ("Selecting a subset of columns", "Chọn một số cột"),
        ],
        [1],
        (
            "All rows of one customer must meet in one place to be summed, so Spark does a "
            "partial sum per partition and then exchanges (shuffles) by key. Filters, renames "
            "and selects work on each partition alone.",
            "Mọi dòng của một khách hàng phải gặp nhau ở một chỗ mới cộng được, nên Spark cộng "
            "một phần ở từng partition rồi trao đổi (shuffle) theo khóa. Lọc, đổi tên và chọn cột "
            "chạy riêng trên từng partition.",
        ),
    ),
    MCQ(
        "de-left-join-filter",
        J,
        "Null semantics",
        (
            "Where the filter goes in a left join",
            "Đặt điều kiện lọc ở đâu trong left join",
        ),
        (
            "A left join must keep every delivery and attach only active depots. Where should "
            "active = true go?",
            "Một left join phải giữ mọi lần giao hàng và chỉ gắn các kho đang hoạt động. Nên đặt "
            "active = true ở đâu?",
        ),
        [
            (
                "In a final WHERE on the depot columns",
                "Trong WHERE cuối cùng, trên cột của kho",
            ),
            ("Turn the join into an inner join", "Đổi phép join thành inner join"),
            (
                "In the join condition, or in a subquery that filters depots first",
                "Trong điều kiện join, hoặc trong subquery lọc kho trước",
            ),
            (
                "Replace null depot_id values with a made-up key first",
                "Thay depot_id null bằng một khóa bịa ra trước",
            ),
        ],
        [2],
        (
            "Filtering the right side (in ON or before the join) keeps deliveries without an "
            "active depot, with nulls. A WHERE on the right side's columns drops those rows, "
            "which silently turns the left join into an inner one.",
            "Lọc phía bên phải (trong ON hoặc trước khi join) vẫn giữ các lần giao không có kho "
            "hoạt động, với giá trị null. WHERE trên cột bên phải sẽ loại các dòng đó, âm thầm "
            "biến left join thành inner join.",
        ),
    ),
    MCQ(
        "de-explode-outer",
        J,
        "Arrays",
        ("Keeping parents with no children", "Giữ dòng cha không có con"),
        (
            "When flattening an array column, parents whose array is empty or null must still "
            "appear. Which approach fits?",
            "Khi làm phẳng một cột mảng, các dòng cha có mảng rỗng hoặc null vẫn phải xuất hiện. "
            "Cách nào phù hợp?",
        ),
        [
            (
                "explode_outer, then decide what a null child means",
                "explode_outer, rồi quy định ý nghĩa của dòng con null",
            ),
            ("explode, then DISTINCT", "explode, rồi DISTINCT"),
            (
                "Cross join with every known child id",
                "Cross join với mọi id con đã biết",
            ),
            (
                "dropDuplicates on parent_id before explode",
                "dropDuplicates theo parent_id trước khi explode",
            ),
        ],
        [0],
        (
            "explode returns no row for an empty or null array, so the parent disappears. "
            "explode_outer keeps one row with a null child, which you then handle on purpose.",
            "explode không trả dòng nào cho mảng rỗng hoặc null, nên dòng cha biến mất. "
            "explode_outer giữ một dòng với phần tử con null, rồi bạn xử lý dòng đó một cách có "
            "chủ đích.",
        ),
    ),
    MCQ(
        "de-logical-interval",
        J,
        "Orchestration",
        ("Rerunning last month's day", "Chạy lại một ngày của tháng trước"),
        (
            "A daily task is rerun today for a date last month. Which way of choosing its input "
            "gives the same result as the original run?",
            "Một task chạy hằng ngày được chạy lại hôm nay cho một ngày của tháng trước. Cách chọn "
            "dữ liệu đầu vào nào cho cùng kết quả với lần chạy gốc?",
        ),
        [
            ("Take today's newest file", "Lấy file mới nhất của hôm nay"),
            (
                "Pick files by the machine's current date",
                "Chọn file theo ngày hiện tại của máy",
            ),
            (
                "Read the partition with the most rows",
                "Đọc partition có nhiều dòng nhất",
            ),
            (
                "Read the data interval the run was assigned",
                "Đọc đúng khoảng dữ liệu (data interval) được giao cho lần chạy đó",
            ),
        ],
        [3],
        (
            "The scheduler gives each run a logical data interval. Using it, not the clock, "
            "fixes the input slice whenever the run happens.",
            "Bộ lập lịch giao cho mỗi lần chạy một khoảng dữ liệu logic. Dùng khoảng đó thay vì "
            "đồng hồ thì dữ liệu đầu vào cố định, bất kể chạy lúc nào.",
        ),
    ),
    MCQ(
        "de-batch-or-stream",
        J,
        "Batch versus streaming",
        ("A report read once a day", "Báo cáo đọc mỗi ngày một lần"),
        (
            "A billing report is read once a day, its source lands once a night, and no alert "
            "depends on it. What is the best starting design?",
            "Một báo cáo thanh toán được đọc mỗi ngày một lần, dữ liệu nguồn về mỗi đêm một lần, "
            "và không có cảnh báo nào dựa vào nó. Thiết kế khởi đầu nào hợp lý nhất?",
        ),
        [
            (
                "Continuous streaming, because it scales better",
                "Streaming liên tục, vì dễ mở rộng hơn",
            ),
            (
                "A scheduled batch with validation and safe reruns",
                "Batch chạy theo lịch, có kiểm tra dữ liệu và chạy lại an toàn",
            ),
            ("Drop the raw data to cut latency", "Bỏ dữ liệu thô để giảm độ trễ"),
            (
                "One HTTP call per row from the dashboard",
                "Mỗi dòng một lệnh gọi HTTP từ dashboard",
            ),
        ],
        [1],
        (
            "The data arrives daily and is read daily, so a batch matches both ends and keeps "
            "operations simple. Streaming would add state, monitoring and cost for no gain.",
            "Dữ liệu về mỗi ngày và được đọc mỗi ngày, nên batch khớp cả hai đầu và vận hành đơn "
            "giản. Streaming chỉ thêm state, giám sát và chi phí mà không được gì.",
        ),
    ),
    MCQ(
        "de-union-by-name",
        J,
        "Schema alignment",
        ("Same columns, different order", "Cùng cột, khác thứ tự"),
        (
            "Two DataFrames have the same column names, in opposite order, with compatible "
            "types. What stops values landing in the wrong columns when you stack them?",
            "Hai DataFrame có cùng tên cột nhưng thứ tự ngược nhau, kiểu dữ liệu tương thích. Điều "
            "gì ngăn giá trị rơi nhầm cột khi ghép chồng chúng?",
        ),
        [
            ("union, then sort the rows", "union, rồi sắp xếp các dòng"),
            ("dropDuplicates before the union", "dropDuplicates trước khi union"),
            (
                "unionByName, against an explicit target schema",
                "unionByName, theo một schema đích khai báo rõ",
            ),
            ("Join on every column", "Join trên mọi cột"),
        ],
        [2],
        (
            "union matches columns by position, so swapped columns swap values without an "
            "error. unionByName matches by name; an explicit schema also fixes types and "
            "missing fields.",
            "union ghép cột theo vị trí, nên cột bị đảo thì giá trị cũng bị đảo mà không báo lỗi. "
            "unionByName ghép theo tên; schema khai báo rõ còn cố định kiểu và cột thiếu.",
        ),
    ),
    MCQ(
        "de-green-but-incomplete",
        J,
        "Data quality",
        ("A green run with half the rows", "Chạy xanh mà thiếu nửa dữ liệu"),
        (
            "Every task in the DAG succeeded, but today's table has half its usual rows. Which "
            "addition catches this kind of failure?",
            "Mọi task trong DAG đều thành công, nhưng bảng hôm nay chỉ có một nửa số dòng thường "
            "ngày. Bổ sung nào phát hiện được loại lỗi này?",
        ),
        [
            ("Remove retries", "Bỏ cơ chế retry"),
            ("Rename the success state", "Đổi tên trạng thái success"),
            ("Log more task start times", "Ghi log thêm thời điểm bắt đầu task"),
            (
                "Check completeness against source control totals and alert on unusual volume",
                "Kiểm tra độ đầy đủ so với tổng kiểm soát của nguồn và cảnh báo khi khối lượng bất "
                "thường",
            ),
        ],
        [3],
        (
            "A task succeeding means the code ran, not that the data is complete. Compare what "
            "landed with what the source says it sent, and watch volumes.",
            "Task thành công nghĩa là code đã chạy, không có nghĩa dữ liệu đầy đủ. Hãy so dữ liệu "
            "đã nạp với số nguồn báo đã gửi, và theo dõi khối lượng.",
        ),
    ),
    MCQ(
        "de-surrogate-key-rename",
        J,
        "Keys",
        ("A depot changes its name", "Kho đổi tên"),
        (
            "A depot changes its display name. Facts join to depot_key. What keeps a simple Type 1 "
            "correction simple?",
            "Một kho đổi tên hiển thị. Bảng fact join tới depot_key. Điều gì giữ cho việc sửa theo "
            "kiểu Type 1 đơn giản?",
        ),
        [
            (
                "Update the name in the dimension row and keep depot_key",
                "Cập nhật tên trong dòng dimension và giữ nguyên depot_key",
            ),
            (
                "Give every old shipment a new fact id",
                "Cấp id fact mới cho mọi lô hàng cũ",
            ),
            (
                "Use the name itself as the facts' foreign key",
                "Dùng chính tên làm khóa ngoại của fact",
            ),
            ("Delete the depot's old facts", "Xóa các fact cũ của kho"),
        ],
        [0],
        (
            "A stable key lets a descriptive change touch one dimension row while every fact "
            "stays linked. Keying facts on the name would mean rewriting all of them.",
            "Khóa ổn định cho phép thay đổi mô tả chỉ chạm vào một dòng dimension, mọi fact vẫn "
            "liên kết. Nếu fact dùng tên làm khóa thì phải viết lại toàn bộ.",
        ),
    ),
    MCQ(
        "de-count-nonnull-child",
        J,
        "Aggregation",
        ("Counting children after explode_outer", "Đếm phần tử con sau explode_outer"),
        (
            "After explode_outer, a parent with no children has one row whose child_id is null. "
            "How do you count real children per parent?",
            "Sau explode_outer, dòng cha không có con còn một dòng với child_id null. Đếm số con "
            "thật của mỗi dòng cha thế nào?",
        ),
        [
            ("count(*)", "count(*)"),
            (
                "count(child_id), since real child ids are never null",
                "count(child_id), vì id con thật không bao giờ null",
            ),
            ("sum(parent_id)", "sum(parent_id)"),
            ("countDistinct(parent_id)", "countDistinct(parent_id)"),
        ],
        [1],
        (
            "count(column) skips nulls, so the placeholder row counts as 0. count(*) counts it "
            "and reports 1 child for a parent that has none.",
            "count(cột) bỏ qua null, nên dòng giữ chỗ được tính là 0. count(*) vẫn đếm nó và báo "
            "1 con cho dòng cha không có con nào.",
        ),
    ),
    MCQ(
        "de-kafka-partition-order",
        J,
        "Kafka ordering",
        ("Order across Kafka partitions", "Thứ tự giữa các partition Kafka"),
        (
            "A topic has six partitions. A consumer receives a later event from partition 2 "
            "before an earlier event from partition 1. What does this tell you?",
            "Một topic có sáu partition. Consumer nhận một sự kiện muộn hơn từ partition 2 trước "
            "một sự kiện sớm hơn từ partition 1. Điều này cho biết gì?",
        ),
        [
            (
                "Kafka lost the order within partition 2",
                "Kafka đã làm mất thứ tự trong partition 2",
            ),
            (
                "Offsets can be compared across partitions",
                "Offset so sánh được giữa các partition",
            ),
            (
                "Nothing is wrong: Kafka only orders events within a partition",
                "Không có gì sai: Kafka chỉ giữ thứ tự trong từng partition",
            ),
            (
                "Adding consumers would sort events globally",
                "Thêm consumer sẽ sắp xếp sự kiện toàn cục",
            ),
        ],
        [2],
        (
            "Kafka keeps order inside a partition only. Events in different partitions can "
            "arrive in any order relative to each other; event-time order needs event time.",
            "Kafka chỉ giữ thứ tự bên trong một partition. Sự kiện ở các partition khác nhau có "
            "thể đến theo bất kỳ thứ tự nào; muốn theo thời gian sự kiện thì phải dùng event "
            "time.",
        ),
    ),
    # ---------------------------------------------------------------- Middle
    MCQ(
        "de-broadcast-small-side",
        M,
        "Join strategy",
        ("A 2 TiB fact and a 3 MiB lookup", "Fact 2 TiB và bảng tra 3 MiB"),
        (
            "A 2 TiB fact table equi-joins a lookup measured at 3 MiB, which fits comfortably on "
            "every executor. Which change can avoid shuffling the fact?",
            "Một bảng fact 2 TiB equi-join với bảng tra cứu đo được 3 MiB, vừa thoải mái trên mọi "
            "executor. Thay đổi nào tránh được việc shuffle bảng fact?",
        ),
        [
            (
                "Broadcast the lookup, after checking the plan and memory headroom",
                "Broadcast bảng tra cứu, sau khi kiểm tra plan và dư địa bộ nhớ",
            ),
            ("Broadcast the 2 TiB fact", "Broadcast bảng fact 2 TiB"),
            ("Add duplicates to the lookup", "Thêm dòng trùng vào bảng tra cứu"),
            ("Force a Cartesian join", "Ép dùng Cartesian join"),
        ],
        [0],
        (
            "A broadcast hash join copies the small side to every executor, so the large side "
            "stays where it is. Check the physical plan and memory: a lookup that grows later "
            "can stop fitting.",
            "Broadcast hash join sao chép bảng nhỏ tới mọi executor, nên bảng lớn giữ nguyên chỗ. "
            "Hãy kiểm tra physical plan và bộ nhớ: bảng tra cứu lớn dần có thể không còn vừa.",
        ),
    ),
    MCQ(
        "de-hot-key-skew",
        M,
        "Skew",
        ("One key holds 70% of the rows", "Một khóa chiếm 70% số dòng"),
        (
            "One key holds 70% of a join's rows. Doubling shuffle partitions still leaves one "
            "slow task. Which measures address the hot key? Select all that apply.",
            "Một khóa chiếm 70% số dòng của phép join. Tăng gấp đôi số partition shuffle vẫn còn "
            "một task chậm. Biện pháp nào xử lý được khóa nóng này? Chọn tất cả đáp án đúng.",
        ),
        [
            (
                "Add partitions and expect the key to split",
                "Thêm partition và chờ khóa tự tách ra",
            ),
            ("Turn on AQE skew join splitting", "Bật tính năng tách skew join của AQE"),
            (
                "Salt the hot key and replicate its lookup rows",
                "Thêm salt cho khóa nóng và nhân bản dòng tra cứu của nó",
            ),
            ("Cache every input", "Cache mọi đầu vào"),
        ],
        [1, 2],
        (
            "Hashing sends all rows of one key to one partition however many partitions there "
            "are. Adaptive skew splitting, or salting done carefully, divides that key's work.",
            "Hàm băm luôn gửi mọi dòng của một khóa vào một partition, dù có bao nhiêu partition. "
            "Tách skew tự động, hoặc thêm salt cẩn thận, mới chia được công việc của khóa đó.",
        ),
    ),
    MCQ(
        "de-coalesce-one",
        M,
        "Partitioning",
        ("Why coalesce(1) is slow", "Vì sao coalesce(1) chậm"),
        (
            "A large DataFrame has 300 balanced partitions. Adding coalesce(1) makes the final "
            "write slow. What is the most direct explanation?",
            "Một DataFrame lớn có 300 partition cân bằng. Thêm coalesce(1) làm bước ghi cuối chậm. "
            "Giải thích trực tiếp nhất là gì?",
        ),
        [
            (
                "Parquet cannot be written in parallel",
                "Parquet không ghi song song được",
            ),
            (
                "coalesce rebalances partitions by bytes",
                "coalesce cân bằng lại partition theo dung lượng",
            ),
            (
                "All the final work now runs in a single task",
                "Toàn bộ công việc cuối giờ chạy trong một task duy nhất",
            ),
            (
                "One output file always finishes sooner",
                "Một file kết quả luôn xong nhanh hơn",
            ),
        ],
        [2],
        (
            "coalesce(1) merges everything into one partition, so one task does the whole write "
            "(and often the stage before it). Fewer files cost parallelism.",
            "coalesce(1) gộp mọi thứ vào một partition, nên một task phải làm toàn bộ việc ghi "
            "(thường cả stage trước đó). Ít file hơn thì mất tính song song.",
        ),
    ),
    MCQ(
        "de-retry-safe-replace",
        M,
        "Idempotency",
        ("A daily load that can be retried", "Lần nạp hằng ngày có thể chạy lại"),
        (
            "A daily load writes all rows for one date and may be retried after a lost "
            "acknowledgement. How should it publish so a retry never duplicates rows?",
            "Một lần nạp hằng ngày ghi mọi dòng của một ngày và có thể bị chạy lại khi mất xác "
            "nhận. Nên ghi kết quả thế nào để chạy lại không bao giờ nhân đôi dòng?",
        ),
        [
            (
                "Append each attempt with a fresh random run_id",
                "Append mỗi lần chạy với một run_id ngẫu nhiên mới",
            ),
            ("Turn off retries", "Tắt retry"),
            (
                "Drop the whole table before each attempt",
                "Xóa cả bảng trước mỗi lần chạy",
            ),
            (
                "Atomically replace that date's slice from fixed, validated input",
                "Thay thế nguyên tử phần dữ liệu của ngày đó, từ đầu vào cố định đã kiểm tra",
            ),
        ],
        [3],
        (
            "Replacing exactly that date's slice gives the same visible result however many "
            "times it runs, and atomic publication means readers never see a half-written day.",
            "Thay đúng phần dữ liệu của ngày đó cho cùng một kết quả dù chạy bao nhiêu lần, và "
            "ghi nguyên tử nghĩa là người đọc không bao giờ thấy một ngày ghi dở.",
        ),
    ),
    MCQ(
        "de-cursor-misses-updates",
        M,
        "Incremental loads",
        ("A cursor on event date", "Con trỏ theo ngày sự kiện"),
        (
            "An incremental model loads rows where event_day > max(target.event_day). Old "
            "transactions can be corrected today. What goes wrong?",
            "Một model incremental nạp các dòng có event_day > max(target.event_day). Giao dịch cũ "
            "có thể được sửa vào hôm nay. Điều gì sai?",
        ),
        [
            (
                "Corrections to older dates are never picked up",
                "Các bản sửa của ngày cũ không bao giờ được lấy",
            ),
            (
                "Late corrections update the target by themselves",
                "Bản sửa đến muộn tự cập nhật bảng đích",
            ),
            (
                "A unique_key means changed rows need not be extracted",
                "Có unique_key thì không cần trích các dòng đã đổi",
            ),
            (
                "Changing Parquet compression fixes it",
                "Đổi kiểu nén Parquet sẽ sửa được",
            ),
        ],
        [0],
        (
            "The filter never reads rows from old dates, so their changes are lost. A merge key "
            "can only apply changes that were extracted; use an updated_at cursor or a lookback "
            "window.",
            "Điều kiện lọc không bao giờ đọc dòng của ngày cũ, nên thay đổi của chúng bị mất. Khóa "
            "merge chỉ áp dụng được thay đổi đã được trích; hãy dùng con trỏ updated_at hoặc cửa "
            "sổ nhìn lại.",
        ),
    ),
    MCQ(
        "de-merge-duplicate-source",
        M,
        "MERGE",
        (
            "Two updates for one key in one batch",
            "Hai bản cập nhật cho một khóa trong một batch",
        ),
        (
            "A MERGE source holds two different updates for the same target key in one batch. "
            "What should happen before a merge that keeps the latest image?",
            "Nguồn của MERGE có hai bản cập nhật khác nhau cho cùng một khóa đích trong một batch. "
            "Cần làm gì trước khi merge để giữ bản mới nhất?",
        ),
        [
            ("Let partition order decide", "Để thứ tự partition quyết định"),
            (
                "Keep one row per key by an explicit ordering, and fail on unresolved ties",
                "Giữ một dòng mỗi khóa theo một thứ tự rõ ràng, và báo lỗi khi hòa không phân xử "
                "được",
            ),
            ("Take the max of each column separately", "Lấy max của từng cột riêng rẽ"),
            ("Drop a random row per key", "Bỏ ngẫu nhiên một dòng mỗi khóa"),
        ],
        [1],
        (
            "Choose the whole latest row by a declared order (a sequence number or change time). "
            "Mixing columns from different rows creates a record that never existed.",
            "Chọn nguyên dòng mới nhất theo một thứ tự đã khai báo (số thứ tự hoặc thời điểm thay "
            "đổi). Ghép cột từ nhiều dòng tạo ra một bản ghi chưa từng tồn tại.",
        ),
    ),
    MCQ(
        "de-scd2-half-open",
        M,
        "SCD2",
        ("The 10:00 boundary", "Ranh giới 10:00"),
        (
            "A customer's region changes at 10:00. The old version ends at 10:00 and the new one "
            "starts at 10:00. Which predicate matches an event to exactly one version?",
            "Vùng của một khách hàng đổi lúc 10:00. Phiên bản cũ kết thúc lúc 10:00 và phiên bản "
            "mới bắt đầu lúc 10:00. Điều kiện nào ghép một sự kiện với đúng một phiên bản?",
        ),
        [
            (
                "event_at BETWEEN valid_from AND valid_to",
                "event_at BETWEEN valid_from AND valid_to",
            ),
            ("event_at <= valid_from", "event_at <= valid_from"),
            (
                "valid_from <= event_at AND (event_at < valid_to OR valid_to IS NULL)",
                "valid_from <= event_at AND (event_at < valid_to OR valid_to IS NULL)",
            ),
            (
                "current_flag = true for every event",
                "current_flag = true cho mọi sự kiện",
            ),
        ],
        [2],
        (
            "Half-open intervals [from, to) put an event at exactly 10:00 in the new version "
            "only. BETWEEN includes both ends, so that event matches both versions.",
            "Khoảng nửa mở [from, to) đặt sự kiện đúng 10:00 vào riêng phiên bản mới. BETWEEN bao "
            "gồm cả hai đầu, nên sự kiện đó khớp cả hai phiên bản.",
        ),
    ),
    MCQ(
        "de-watermark-policy",
        M,
        "Watermarks",
        ("What a ten-minute watermark promises", "Watermark mười phút hứa hẹn điều gì"),
        (
            "A query uses a ten-minute event-time watermark. Without knowing the operator or "
            "output mode, which statement holds?",
            "Một truy vấn dùng watermark mười phút theo event time. Khi chưa biết toán tử hay "
            "output mode, nhận định nào đúng?",
        ),
        [
            (
                "Every event is delayed exactly ten minutes",
                "Mọi sự kiện bị trễ đúng mười phút",
            ),
            (
                "No earlier event can ever arrive",
                "Không sự kiện sớm hơn nào có thể đến nữa",
            ),
            (
                "Events older than ten minutes are always accepted",
                "Sự kiện cũ hơn mười phút luôn được nhận",
            ),
            (
                "It bounds state and finalization; what happens to a late row depends on the "
                "operator and engine",
                "Nó giới hạn state và thời điểm chốt kết quả; dòng đến trễ được xử lý ra sao tùy "
                "toán tử và engine",
            ),
        ],
        [3],
        (
            "A watermark tracks event-time progress so stateful operators know when to finalize "
            "and drop state. It does not delay events, and late-row handling varies by operator.",
            "Watermark theo dõi tiến độ event time để các toán tử có state biết khi nào chốt kết "
            "quả và bỏ state. Nó không làm trễ sự kiện, và cách xử lý dòng trễ khác nhau tùy toán "
            "tử.",
        ),
    ),
    MCQ(
        "de-dedupe-event-id",
        M,
        "Deduplication",
        ("Packed, loaded, delivered", "Đóng gói, xếp xe, đã giao"),
        (
            "A parcel legitimately emits packed, loaded and delivered events, and retries resend "
            "the same event_id. Which dedupe key keeps all three transitions?",
            "Một kiện hàng phát ra các sự kiện đóng gói, xếp xe, đã giao, và khi retry thì gửi lại "
            "cùng event_id. Khóa loại trùng nào giữ được cả ba bước?",
        ),
        [
            (
                "event_id (with the tenant, if ids are only unique per tenant)",
                "event_id (kèm tenant, nếu id chỉ duy nhất trong từng tenant)",
            ),
            ("parcel_id alone", "Chỉ parcel_id"),
            ("status alone", "Chỉ status"),
            (
                "A processing timestamp set on each retry",
                "Thời điểm xử lý gán ở mỗi lần retry",
            ),
        ],
        [0],
        (
            "The event's own id identifies one logical event, so retries collapse while the "
            "three different events of one parcel survive. parcel_id would keep only one.",
            "Id của chính sự kiện xác định một sự kiện logic, nên các lần retry gộp lại còn ba sự "
            "kiện khác nhau của một kiện hàng vẫn được giữ. Dùng parcel_id thì chỉ còn một.",
        ),
    ),
    MCQ(
        "de-watermark-before-agg",
        M,
        "State",
        ("State that never shrinks", "State không bao giờ giảm"),
        (
            "A streaming aggregation groups by an event-time window and its state keeps growing. "
            "The watermark is declared on a different column, after the aggregation. What is "
            "needed?",
            "Một phép gộp streaming nhóm theo cửa sổ event time và state cứ tăng mãi. Watermark lại "
            "khai báo trên một cột khác, sau bước gộp. Cần làm gì?",
        ),
        [
            ("Only more executor memory", "Chỉ cần thêm bộ nhớ executor"),
            (
                "A watermark on the grouping event-time column, before the aggregation, with a "
                "compatible output mode",
                "Watermark trên đúng cột event time dùng để nhóm, đặt trước bước gộp, với output "
                "mode tương thích",
            ),
            ("Sort the output before writing", "Sắp xếp kết quả trước khi ghi"),
            ("DISTINCT on every emitted total", "DISTINCT trên mọi tổng được phát ra"),
        ],
        [1],
        (
            "The aggregation can only drop old windows if it sees event-time progress on the "
            "column it groups by. More memory just postpones the failure.",
            "Bước gộp chỉ bỏ được cửa sổ cũ khi thấy tiến độ event time trên đúng cột nó dùng để "
            "nhóm. Thêm bộ nhớ chỉ làm lỗi đến chậm hơn.",
        ),
    ),
    MCQ(
        "de-cdc-current-state",
        M,
        "CDC",
        ("Before images in a change feed", "Ảnh trước trong luồng thay đổi"),
        (
            "A change feed sends insert, update-before, update-after and delete records. The "
            "target holds the current state. How should they be applied?",
            "Một luồng thay đổi gửi bản ghi insert, update-before, update-after và delete. Bảng "
            "đích lưu trạng thái hiện tại. Nên áp dụng chúng thế nào?",
        ),
        [
            (
                "Append all four kinds as current rows",
                "Append cả bốn loại như dòng hiện tại",
            ),
            (
                "Ignore deletes, since they have no after image",
                "Bỏ qua delete vì chúng không có ảnh sau",
            ),
            (
                "Apply after images and deletes in source order; never treat a before image as "
                "a new current row",
                "Áp dụng ảnh sau và delete theo đúng thứ tự nguồn; không bao giờ coi ảnh trước là "
                "dòng hiện tại mới",
            ),
            (
                "Apply update-before last, to keep an audit",
                "Áp dụng update-before sau cùng để lưu vết",
            ),
        ],
        [2],
        (
            "Before images describe what a row used to be; they serve audits and retractions. "
            "The current state comes from inserts and after images, and deletes must remove (or "
            "tombstone) the key.",
            "Ảnh trước mô tả dòng trước khi đổi, dùng cho kiểm toán và rút lại. Trạng thái hiện "
            "tại đến từ insert và ảnh sau, còn delete phải xóa (hoặc đánh dấu xóa) khóa đó.",
        ),
    ),
    MCQ(
        "de-backfill-capacity",
        M,
        "Backfills",
        ("A backfill beside hourly loads", "Backfill chạy cạnh các lần nạp hằng giờ"),
        (
            "A 90-day backfill shares fixed compute with hourly production loads. What protects "
            "the hourly data's freshness first?",
            "Một đợt backfill 90 ngày dùng chung tài nguyên cố định với các lần nạp production "
            "hằng giờ. Điều gì bảo vệ độ tươi của dữ liệu hằng giờ trước tiên?",
        ),
        [
            (
                "Let the backfill run with unlimited concurrency",
                "Cho backfill chạy song song không giới hạn",
            ),
            (
                "Stop production without telling anyone",
                "Dừng production mà không báo ai",
            ),
            (
                "Trust the scheduler to deprioritise old runs",
                "Tin rằng scheduler tự hạ ưu tiên lần chạy cũ",
            ),
            (
                "Cap the backfill's concurrency and reserve capacity for scheduled runs",
                "Giới hạn mức song song của backfill và giữ sẵn tài nguyên cho các lần chạy theo "
                "lịch",
            ),
        ],
        [3],
        (
            "Explicit limits (pools, concurrency caps, a separate queue) keep historical work "
            "from taking every slot. Schedulers do not assume old runs matter less.",
            "Giới hạn rõ ràng (pool, trần song song, hàng đợi riêng) giữ cho việc chạy lại dữ liệu "
            "cũ không chiếm hết slot. Scheduler không tự cho rằng lần chạy cũ kém quan trọng hơn.",
        ),
    ),
    MCQ(
        "de-unenforced-pk",
        M,
        "Data quality",
        ("A primary key nobody enforces", "Khóa chính không ai kiểm tra"),
        (
            "The warehouse accepts primary key declarations but does not enforce them. What "
            "protects a one-row-per-invoice model?",
            "Kho dữ liệu chấp nhận khai báo khóa chính nhưng không kiểm tra chúng. Điều gì bảo vệ "
            "model mỗi hóa đơn một dòng?",
        ),
        [
            (
                "Not-null and uniqueness tests that block publishing on failure",
                "Kiểm tra not null và duy nhất, chặn việc publish khi thất bại",
            ),
            ("The declared primary key alone", "Chỉ cần khóa chính đã khai báo"),
            ("Sorting by invoice id", "Sắp xếp theo id hóa đơn"),
            (
                "Changing the key from string to bigint",
                "Đổi kiểu khóa từ string sang bigint",
            ),
        ],
        [0],
        (
            "Informational constraints are hints for the optimizer. Only a test that runs and "
            "stops the release proves the grain.",
            "Ràng buộc chỉ mang tính thông tin là gợi ý cho bộ tối ưu. Chỉ có bài kiểm tra thực sự "
            "chạy và chặn việc phát hành mới chứng minh được grain.",
        ),
    ),
    MCQ(
        "de-small-files",
        M,
        "File sizing",
        ("Millions of tiny files", "Hàng triệu file nhỏ"),
        (
            "A table has millions of 40 KiB files but only a few terabytes. CPUs sit idle while "
            "queries plan and open files. Which actions address this? Select all that apply.",
            "Một bảng có hàng triệu file 40 KiB nhưng chỉ vài terabyte dữ liệu. CPU gần như rảnh "
            "trong khi truy vấn lập kế hoạch và mở file. Biện pháp nào xử lý được? Chọn tất cả đáp "
            "án đúng.",
        ),
        [
            (
                "Duplicate records to make files bigger",
                "Nhân bản bản ghi cho file to hơn",
            ),
            (
                "Compact the small files with table-aware operations",
                "Gộp file nhỏ bằng thao tác hiểu cấu trúc bảng",
            ),
            (
                "Change how and how often writers write, so fewer tiny files appear",
                "Đổi cách và tần suất ghi để ít sinh file nhỏ hơn",
            ),
            (
                "Delete random files in the object store console",
                "Xóa ngẫu nhiên file trong giao diện object store",
            ),
        ],
        [1, 2],
        (
            "Compaction fixes the files you have; a better write pattern stops new ones. Both "
            "must go through the table format so its metadata stays correct.",
            "Gộp file sửa những file đang có; cách ghi tốt hơn ngăn file nhỏ mới. Cả hai phải đi "
            "qua định dạng bảng để metadata luôn đúng.",
        ),
    ),
    MCQ(
        "de-one-heavy-task",
        M,
        "Spark diagnostics",
        ("One task reads 60 times the median", "Một task đọc gấp 60 lần trung vị"),
        (
            "In one stage, a single task reads 60 times the median shuffle bytes, and the others "
            "finish quickly. What is the strongest first hypothesis?",
            "Trong một stage, một task đọc lượng dữ liệu shuffle gấp 60 lần trung vị, các task khác "
            "xong nhanh. Giả thuyết đầu tiên mạnh nhất là gì?",
        ),
        [
            ("Every executor is short of memory", "Mọi executor đều thiếu bộ nhớ"),
            ("The driver logs too much", "Driver ghi log quá nhiều"),
            (
                "Key or partition skew in that stage",
                "Lệch dữ liệu theo khóa hoặc partition ở stage đó",
            ),
            ("CSV header parsing", "Việc đọc header CSV"),
        ],
        [2],
        (
            "Uneven data per task points straight at uneven distribution. Look at the key's "
            "frequency and at what the adaptive plan did with that stage.",
            "Lượng dữ liệu mỗi task chênh lệch chỉ thẳng vào việc phân phối không đều. Hãy xem tần "
            "suất của khóa và adaptive plan đã làm gì với stage đó.",
        ),
    ),
    MCQ(
        "de-when-to-cache",
        M,
        "Caching",
        ("When caching pays", "Khi nào cache có lợi"),
        (
            "An expensive cleaned DataFrame feeds three actions. What evidence supports caching "
            "it?",
            "Một DataFrame đã làm sạch, tốn nhiều công tính, được dùng cho ba action. Bằng chứng "
            "nào ủng hộ việc cache nó?",
        ),
        [
            (
                "Every DataFrame benefits from caching",
                "DataFrame nào cũng có lợi khi cache",
            ),
            (
                "Caching removes join shuffles forever",
                "Cache xóa bỏ shuffle của join mãi mãi",
            ),
            (
                "Cached data survives any application failure",
                "Dữ liệu đã cache sống sót qua mọi lỗi ứng dụng",
            ),
            (
                "Recomputing it dominates the runtime, and the cache fits (or spills acceptably)",
                "Việc tính lại chiếm phần lớn thời gian chạy, và cache vừa bộ nhớ (hoặc tràn ra đĩa "
                "ở mức chấp nhận được)",
            ),
        ],
        [3],
        (
            "Caching trades memory and a one-time materialisation for avoided recomputation. It "
            "helps only when the same expensive lineage is reused, and it should be released "
            "after.",
            "Cache đổi bộ nhớ và một lần tính sẵn lấy việc không phải tính lại. Nó chỉ có lợi khi "
            "cùng một chuỗi tính toán đắt được dùng lại, và nên giải phóng sau khi dùng.",
        ),
    ),
    MCQ(
        "de-xcom-reference",
        M,
        "Orchestration",
        ("Passing 5 GiB between tasks", "Truyền 5 GiB giữa các task"),
        (
            "An upstream task produces a 5 GiB extract that a task on another worker needs. What "
            "should it pass through XCom?",
            "Một task phía trước tạo ra bản trích 5 GiB mà một task trên worker khác cần dùng. Nên "
            "truyền gì qua XCom?",
        ),
        [
            (
                "A reference to durable storage, plus small control metadata",
                "Một tham chiếu tới nơi lưu trữ bền vững, kèm ít metadata điều khiển",
            ),
            (
                "The whole DataFrame, serialized into the metadata database",
                "Cả DataFrame, tuần tự hóa vào database metadata",
            ),
            (
                "A local temp path on its own worker",
                "Một đường dẫn tạm trên chính worker của nó",
            ),
            ("Its process memory address", "Địa chỉ bộ nhớ của tiến trình"),
        ],
        [0],
        (
            "XCom is for small coordination values. The data lives in object storage or a table "
            "every worker can reach, and XCom carries where to find it.",
            "XCom dành cho giá trị điều phối nhỏ. Dữ liệu nằm ở object storage hoặc một bảng mà "
            "mọi worker truy cập được, còn XCom chỉ mang thông tin để tìm tới nó.",
        ),
    ),
    MCQ(
        "de-timezone-days",
        M,
        "Timezones",
        ("Local business days from UTC", "Ngày làm việc địa phương từ giờ UTC"),
        (
            "UTC timestamps near midnight must be grouped into each tenant's local business "
            "day. What must be specified?",
            "Các mốc thời gian UTC gần nửa đêm phải được nhóm theo ngày làm việc địa phương của "
            "từng tenant. Cần chỉ định rõ điều gì?",
        ),
        [
            ("Only the server's locale", "Chỉ locale của máy chủ"),
            (
                "The tenant's time zone, and that the timestamps are instants, before deriving "
                "the date",
                "Múi giờ của tenant, và việc các mốc thời gian là thời điểm tuyệt đối, trước khi "
                "suy ra ngày",
            ),
            ("The order executors start in", "Thứ tự khởi động executor"),
            ("One fixed offset valid everywhere", "Một độ lệch cố định đúng ở mọi nơi"),
        ],
        [1],
        (
            "The local date depends on the zone, and daylight saving can change the offset "
            "through the year. A named zone, not a fixed offset, gives the right day.",
            "Ngày địa phương phụ thuộc múi giờ, và giờ mùa hè có thể làm độ lệch thay đổi trong "
            "năm. Dùng tên múi giờ, không dùng độ lệch cố định, mới ra đúng ngày.",
        ),
    ),
    MCQ(
        "de-new-column-history",
        M,
        "Schema evolution",
        ("A new column on old rows", "Cột mới trên các dòng cũ"),
        (
            "A nullable loyalty_band column is added to an incremental model, and historical rows "
            "stay null. Which statement is correct?",
            "Cột loyalty_band (cho phép null) được thêm vào một model incremental, và các dòng cũ "
            "vẫn null. Nhận định nào đúng?",
        ),
        [
            (
                "Adding the column reruns all historical logic",
                "Thêm cột sẽ chạy lại toàn bộ logic cho dữ liệu cũ",
            ),
            (
                "Null means those customers had no band",
                "Null nghĩa là các khách hàng đó không có hạng",
            ),
            (
                "Old rows need an explicit backfill, with a decided meaning for the past",
                "Các dòng cũ cần backfill rõ ràng, với ý nghĩa đã thống nhất cho quá khứ",
            ),
            (
                "Dropping the contract computes the old values",
                "Bỏ data contract sẽ tính ra giá trị cũ",
            ),
        ],
        [2],
        (
            "Changing the schema and recomputing history are separate steps. Until you backfill, "
            "null means 'not computed', not 'no band'.",
            "Đổi schema và tính lại lịch sử là hai bước riêng. Chưa backfill thì null nghĩa là "
            "'chưa tính', không phải 'không có hạng'.",
        ),
    ),
    MCQ(
        "de-trigger-not-latency",
        M,
        "Streaming triggers",
        ("A 5-second trigger, 18-second batches", "Trigger 5 giây, batch chạy 18 giây"),
        (
            "A micro-batch trigger is set to five seconds, but each batch takes 18 seconds. What "
            "follows?",
            "Trigger micro-batch đặt năm giây nhưng mỗi batch mất 18 giây. Điều gì xảy ra?",
        ),
        [
            (
                "Events still finish within five seconds",
                "Sự kiện vẫn xong trong năm giây",
            ),
            ("The watermark delay becomes zero", "Độ trễ watermark tự thành 0"),
            (
                "A higher input rate clears the backlog",
                "Tăng tốc độ đầu vào sẽ giải quyết tồn đọng",
            ),
            (
                "The trigger alone cannot meet a five-second freshness target",
                "Riêng trigger không thể đạt mục tiêu độ tươi năm giây",
            ),
        ],
        [3],
        (
            "A trigger says when to start a batch, not how fast data gets through. Processing "
            "time, queueing, source delay and the sink all add to freshness.",
            "Trigger cho biết khi nào bắt đầu một batch, không cho biết dữ liệu đi qua nhanh thế "
            "nào. Thời gian xử lý, hàng đợi, độ trễ nguồn và đích ghi đều cộng vào độ tươi.",
        ),
    ),
    # ---------------------------------------------------------------- Senior
    MCQ(
        "de-external-side-effect",
        S,
        "Exactly once",
        (
            "Exactly-once state, one HTTP charge",
            "State exactly-once, một lệnh trừ tiền HTTP",
        ),
        (
            "A streaming job checkpoints its state exactly once but calls an ordinary HTTP "
            "payment API. It fails after the API succeeded and before the checkpoint completed. "
            "What prevents a second charge on replay?",
            "Một job streaming checkpoint state theo kiểu exactly once nhưng gọi một API thanh "
            "toán HTTP thông thường. Job lỗi sau khi API đã thành công và trước khi checkpoint "
            "hoàn tất. Điều gì ngăn việc trừ tiền lần hai khi chạy lại?",
        ),
        [
            (
                "A stable idempotency key the API enforces durably, or a transactional protocol "
                "for the effect",
                "Một khóa idempotency ổn định được API kiểm tra bền vững, hoặc một giao thức giao "
                "dịch cho tác động đó",
            ),
            ("The exactly-once state alone", "Chỉ cần state exactly-once"),
            ("A bigger checkpoint directory", "Thư mục checkpoint lớn hơn"),
            (
                "A fresh random request id on each retry",
                "Một request id ngẫu nhiên mới mỗi lần retry",
            ),
        ],
        [0],
        (
            "Consistent internal state cannot undo a charge that already happened outside. The "
            "external call needs its own replay-safe boundary, such as an idempotency key that "
            "stays the same across retries.",
            "State nội bộ nhất quán không thể hoàn tác một lần trừ tiền đã xảy ra bên ngoài. Lệnh "
            "gọi ra ngoài cần ranh giới an toàn khi chạy lại riêng, như một khóa idempotency giữ "
            "nguyên qua các lần retry.",
        ),
    ),
    MCQ(
        "de-partition-evolution",
        S,
        "Table formats",
        ("Monthly to daily partitions", "Từ partition tháng sang partition ngày"),
        (
            "An Iceberg table changes from monthly to daily partitioning. What should a correct "
            "plan assume?",
            "Một bảng Iceberg đổi từ partition theo tháng sang theo ngày. Kế hoạch đúng nên giả "
            "định điều gì?",
        ),
        [
            (
                "The change rewrites every old file at once",
                "Thay đổi này ghi lại mọi file cũ ngay lập tức",
            ),
            (
                "Old and new partition specs coexist, and metadata tells readers which is which",
                "Spec partition cũ và mới cùng tồn tại, và metadata cho người đọc biết file nào "
                "theo spec nào",
            ),
            (
                "Queries must union the two directory layouts by hand",
                "Truy vấn phải tự union hai kiểu thư mục",
            ),
            (
                "Rows vanish unless copied into the new layout",
                "Dòng sẽ biến mất nếu không chép sang bố cục mới",
            ),
        ],
        [1],
        (
            "Partition evolution changes how future data is laid out; old files keep their old "
            "spec and stay readable through table metadata. Rewriting them is optional.",
            "Partition evolution thay đổi cách sắp xếp dữ liệu từ nay về sau; file cũ giữ spec cũ "
            "và vẫn đọc được qua metadata của bảng. Ghi lại chúng là tùy chọn.",
        ),
    ),
    MCQ(
        "de-time-travel-retention",
        S,
        "Retention",
        ("30-day reproducibility, 2-day retention", "Tái lập 30 ngày, giữ lại 2 ngày"),
        (
            "A team promises results reproducible for 30 days, but it expires snapshots and "
            "deletes unreferenced files after two days. What must change?",
            "Một nhóm cam kết tái lập được kết quả trong 30 ngày, nhưng lại hết hạn snapshot và "
            "xóa file không còn tham chiếu sau hai ngày. Cần thay đổi điều gì?",
        ),
        [
            (
                "Nothing: snapshot ids rebuild deleted bytes",
                "Không gì cả: id snapshot dựng lại được dữ liệu đã xóa",
            ),
            ("Only add executors", "Chỉ cần thêm executor"),
            (
                "Make snapshot and file retention, and protected references, match the promise",
                "Làm cho thời hạn giữ snapshot, giữ file và các tham chiếu được bảo vệ khớp với "
                "cam kết",
            ),
            (
                "Delete objects from storage faster",
                "Xóa object trong storage nhanh hơn",
            ),
        ],
        [2],
        (
            "Reading the past needs both the snapshot metadata and the data files it points to. "
            "Retention for both must cover the 30 days.",
            "Đọc dữ liệu quá khứ cần cả metadata của snapshot lẫn các file dữ liệu nó trỏ tới. "
            "Thời hạn giữ của cả hai phải phủ đủ 30 ngày.",
        ),
    ),
    MCQ(
        "de-compaction-storage",
        S,
        "Table formats",
        ("Storage grows after compaction", "Dung lượng tăng sau khi gộp file"),
        (
            "Compacting an Iceberg table speeds up scans, but storage briefly goes up. Why?",
            "Gộp file một bảng Iceberg làm truy vấn nhanh hơn, nhưng dung lượng lưu trữ tạm thời "
            "tăng lên. Vì sao?",
        ),
        [
            (
                "Compaction duplicates rows permanently",
                "Gộp file nhân bản dòng vĩnh viễn",
            ),
            (
                "Readers always read every historical file",
                "Người đọc luôn đọc mọi file lịch sử",
            ),
            (
                "Compaction turns metadata tracking off",
                "Gộp file tắt việc theo dõi metadata",
            ),
            (
                "The new files sit beside old files that retained snapshots still reference, "
                "until retention allows cleanup",
                "File mới nằm cạnh file cũ mà các snapshot còn giữ vẫn tham chiếu, cho tới khi hết "
                "hạn giữ mới dọn được",
            ),
        ],
        [3],
        (
            "Compaction writes replacement files and commits them atomically. Older snapshots "
            "still point at the originals, which stay until those snapshots expire.",
            "Gộp file ghi các file thay thế và commit một cách nguyên tử. Các snapshot cũ vẫn trỏ "
            "tới file gốc, nên chúng còn đó cho tới khi snapshot hết hạn.",
        ),
    ),
    MCQ(
        "de-erasure-copies",
        S,
        "Privacy",
        (
            "Deleted from the table, still in the copies",
            "Đã xóa khỏi bảng, vẫn còn trong bản sao",
        ),
        (
            "A GDPR request removes a person from the current table, but old snapshots, raw "
            "copies and serving caches still hold their data. What is missing?",
            "Một yêu cầu GDPR đã xóa một người khỏi bảng hiện tại, nhưng snapshot cũ, bản sao dữ "
            "liệu thô và cache phục vụ vẫn còn dữ liệu của họ. Còn thiếu gì?",
        ),
        [
            (
                "An erasure workflow across copies, retained versions and replay paths, with "
                "verification",
                "Một quy trình xóa trên mọi bản sao, phiên bản đang giữ và đường chạy lại, có kiểm "
                "chứng",
            ),
            ("A dashboard refresh", "Làm mới dashboard"),
            ("A new index on person_id", "Một index mới trên person_id"),
            (
                "Nothing: ACID means the bytes are erased",
                "Không gì cả: ACID nghĩa là dữ liệu đã bị xóa vật lý",
            ),
        ],
        [0],
        (
            "Deleting from the current state is one step. Erasure has to find every retained "
            "copy and version, handle replays so the data does not return, and prove it was "
            "done.",
            "Xóa khỏi trạng thái hiện tại chỉ là một bước. Việc xóa phải tìm mọi bản sao và phiên "
            "bản còn giữ, xử lý việc chạy lại để dữ liệu không quay về, và chứng minh đã làm xong.",
        ),
    ),
    MCQ(
        "de-commit-conflict",
        S,
        "Concurrency",
        (
            "A compactor loses the commit race",
            "Tiến trình gộp file thua cuộc đua commit",
        ),
        (
            "A compactor and an updater both change the same files, and the compactor loses the "
            "optimistic commit. What is the sound response?",
            "Một tiến trình gộp file và một tiến trình cập nhật cùng sửa các file giống nhau, và "
            "tiến trình gộp file thua lượt commit lạc quan. Phản ứng đúng là gì?",
        ),
        [
            (
                "Publish its old file list anyway",
                "Vẫn publish danh sách file cũ của nó",
            ),
            (
                "Revalidate against the current snapshot, then retry or give up",
                "Kiểm tra lại với snapshot hiện tại, rồi thử lại hoặc bỏ cuộc",
            ),
            ("Delete the updater's files", "Xóa các file của tiến trình cập nhật"),
            (
                "Treat the conflict as proof of corruption",
                "Coi xung đột là bằng chứng dữ liệu hỏng",
            ),
        ],
        [1],
        (
            "Optimistic concurrency expects conflicts. A retry must keep the change that "
            "committed and recheck that its own rewrite still makes sense.",
            "Cơ chế đồng thời lạc quan vốn chấp nhận xung đột. Lần thử lại phải giữ thay đổi đã "
            "commit và kiểm tra lại việc ghi lại của chính nó còn hợp lệ không.",
        ),
    ),
    MCQ(
        "de-cost-per-success",
        S,
        "Cost",
        ("30% faster, but at what cost", "Nhanh hơn 30%, nhưng đổi lại gì"),
        (
            "A change cuts runtime by 30% by doubling compute, and it also adds failures and "
            "misses freshness targets. Which evaluation is most useful?",
            "Một thay đổi giảm 30% thời gian chạy bằng cách tăng gấp đôi tài nguyên, đồng thời "
            "tăng lỗi và trễ mục tiêu độ tươi. Cách đánh giá nào hữu ích nhất?",
        ),
        [
            ("Runtime alone", "Chỉ thời gian chạy"),
            ("Executor count alone", "Chỉ số executor"),
            (
                "Cost per successful run, with freshness, correctness and failure rate",
                "Chi phí cho mỗi lần chạy thành công, cùng độ tươi, độ đúng và tỉ lệ lỗi",
            ),
            ("Total bytes stored", "Tổng dung lượng lưu trữ"),
        ],
        [2],
        (
            "A pipeline is judged by the service it delivers for what it costs. A faster run "
            "that fails more and arrives late is not an improvement.",
            "Pipeline được đánh giá bằng dịch vụ nó mang lại so với chi phí. Chạy nhanh hơn mà lỗi "
            "nhiều hơn và đến trễ thì không phải cải thiện.",
        ),
    ),
    MCQ(
        "de-join-state-size",
        S,
        "State",
        ("Sizing a one-hour join state", "Ước lượng state của phép join một giờ"),
        (
            "A stream-stream join keeps each row for one hour of event time at 50,000 rows a "
            "second. What do you need to know before sizing its state?",
            "Một phép join giữa hai luồng giữ mỗi dòng trong một giờ event time, với 50.000 dòng "
            "mỗi giây. Cần biết gì trước khi ước lượng state của nó?",
        ),
        [
            ("Only the number of source topics", "Chỉ số topic nguồn"),
            ("Only the JVM heap limit", "Chỉ giới hạn heap của JVM"),
            (
                "Nothing: the watermark equals wall-clock time",
                "Không gì cả: watermark luôn bằng giờ thực",
            ),
            (
                "Row sizes, both input rates, watermark lag and what happens when an input goes "
                "idle",
                "Kích thước dòng, tốc độ của cả hai đầu vào, độ trễ watermark và điều gì xảy ra khi "
                "một đầu vào ngừng gửi",
            ),
        ],
        [3],
        (
            "State holds every row still inside the horizon, so its size follows rates, row "
            "size and how far the watermark lags. An idle input can hold the watermark back and "
            "let state grow.",
            "State giữ mọi dòng còn nằm trong khoảng thời gian đó, nên kích thước phụ thuộc tốc độ, "
            "kích thước dòng và độ trễ của watermark. Một đầu vào ngừng gửi có thể giữ watermark "
            "đứng yên và làm state phình ra.",
        ),
    ),
    MCQ(
        "de-migration-reconcile",
        S,
        "Migration",
        ("Same row counts after a migration", "Cùng số dòng sau khi chuyển đổi"),
        (
            "The old and new pipelines produce the same row counts, so the migration is called "
            "done. Which checks would actually test correctness? Select all that apply.",
            "Pipeline cũ và mới cho cùng số dòng, nên việc chuyển đổi được coi là xong. Kiểm tra "
            "nào thực sự kiểm chứng độ đúng? Chọn tất cả đáp án đúng.",
        ),
        [
            (
                "Reconcile values and duplicates key by key, at matching source cutoffs",
                "Đối chiếu giá trị và số bản sao theo từng khóa, ở cùng mốc cắt dữ liệu nguồn",
            ),
            (
                "Test deletes, late updates and replays, with a rollback point",
                "Kiểm thử delete, cập nhật trễ và chạy lại, kèm một điểm rollback",
            ),
            ("Compare table names", "So sánh tên bảng"),
            ("Compare average CPU per task", "So sánh CPU trung bình mỗi task"),
        ],
        [0, 1],
        (
            "Counts can match while values, keys and update or delete behaviour differ. Compare "
            "at the same cutoff, and prove the new pipeline handles changes and recovery.",
            "Số dòng có thể khớp trong khi giá trị, khóa và cách xử lý cập nhật hoặc xóa khác "
            "nhau. Hãy so ở cùng mốc cắt, và chứng minh pipeline mới xử lý đúng thay đổi và khôi "
            "phục.",
        ),
    ),
    MCQ(
        "de-semantic-contract",
        S,
        "Contracts",
        ("Same type, different meaning", "Cùng kiểu, khác ý nghĩa"),
        (
            "An amount column stays decimal(12,2) but changes from gross to net revenue. What "
            "protects the consumers?",
            "Cột amount vẫn là decimal(12,2) nhưng đổi từ doanh thu gộp sang doanh thu thuần. Điều "
            "gì bảo vệ những bên dùng dữ liệu?",
        ),
        [
            ("Nothing needed: the types match", "Không cần gì: kiểu dữ liệu vẫn khớp"),
            (
                "Treat it as a contract change: review impact, version it, plan the migration",
                "Coi đó là thay đổi hợp đồng dữ liệu: đánh giá ảnh hưởng, đánh phiên bản, lên kế "
                "hoạch chuyển đổi",
            ),
            ("Rename the source file", "Đổi tên file nguồn"),
            ("Turn off quality checks", "Tắt các kiểm tra chất lượng"),
        ],
        [1],
        (
            "A compatible type says nothing about meaning. Every report that summed gross "
            "revenue changes silently unless the change is announced and versioned.",
            "Kiểu tương thích không nói gì về ý nghĩa. Mọi báo cáo đang cộng doanh thu gộp sẽ âm "
            "thầm thay đổi nếu thay đổi không được thông báo và đánh phiên bản.",
        ),
    ),
    MCQ(
        "de-kafka-txn-scope",
        S,
        "Kafka transactions",
        ("What a Kafka transaction covers", "Giao dịch Kafka bao phủ những gì"),
        (
            "A Kafka read-process-write transaction commits output topics and consumed offsets "
            "atomically. The job also writes to a separate database. Which claim holds?",
            "Một giao dịch Kafka đọc-xử lý-ghi commit nguyên tử cả topic đầu ra và offset đã đọc. "
            "Job còn ghi vào một database riêng. Nhận định nào đúng?",
        ),
        [
            (
                "The database write is covered too",
                "Lệnh ghi database cũng được bao phủ",
            ),
            (
                "Consumers see aborted records as committed",
                "Consumer thấy bản ghi bị hủy như đã commit",
            ),
            (
                "The database needs its own idempotent or transactional integration",
                "Database cần cơ chế idempotent hoặc giao dịch riêng của nó",
            ),
            (
                "Deleting checkpoints makes the database exactly once",
                "Xóa checkpoint sẽ làm database thành exactly once",
            ),
        ],
        [2],
        (
            "Kafka's transaction covers Kafka topics and offsets only. Any other store needs "
            "idempotent writes keyed by a stable id, or its own transaction tied to the same "
            "progress.",
            "Giao dịch Kafka chỉ bao phủ topic và offset của Kafka. Bất kỳ nơi lưu trữ nào khác đều "
            "cần ghi idempotent theo một id ổn định, hoặc giao dịch riêng gắn với cùng tiến độ.",
        ),
    ),
    # ---------------------------------------------------------------- Matching
    MATCH(
        "de-match-file-formats",
        J,
        "File formats",
        ("File formats and their strengths", "Định dạng file và điểm mạnh"),
        (
            "Match each storage format to what it does best.",
            "Nối mỗi định dạng lưu trữ với điều nó làm tốt nhất.",
        ),
        [
            (
                ("Parquet", "Parquet"),
                (
                    "Reading only some columns, with typed column chunks",
                    "Chỉ đọc một số cột, với các khối cột có kiểu",
                ),
            ),
            (
                ("Avro container file", "File container Avro"),
                (
                    "Row records carrying the schema they were written with",
                    "Bản ghi theo dòng mang theo schema lúc ghi",
                ),
            ),
            (
                ("JSON Lines", "JSON Lines"),
                (
                    "Text records, one per line, each readable on its own",
                    "Bản ghi dạng text, mỗi dòng một bản ghi đọc độc lập được",
                ),
            ),
            (
                ("CSV", "CSV"),
                (
                    "Simple flat text whose types are agreed outside the file",
                    "Text phẳng đơn giản, kiểu dữ liệu được thống nhất bên ngoài file",
                ),
            ),
        ],
        (
            "Pick the format by how it is read: columnar for analytics, row formats with a schema for pipelines, plain text for exchange.",
            "Chọn định dạng theo cách dữ liệu được đọc: dạng cột cho phân tích, dạng dòng có schema cho pipeline, text thuần cho trao đổi.",
        ),
    ),
    MATCH(
        "de-match-operations",
        J,
        "DataFrames",
        ("Operations and data movement", "Thao tác và việc di chuyển dữ liệu"),
        (
            "Match each operation to how it usually runs across the cluster.",
            "Nối mỗi thao tác với cách nó thường chạy trên cụm máy.",
        ),
        [
            (
                ("filter on a row's own columns", "filter trên cột của chính dòng đó"),
                ("Stays inside each partition", "Chạy ngay trong từng partition"),
            ),
            (
                ("groupBy a key, then sum", "groupBy theo một khóa rồi sum"),
                (
                    "Partial sums, then rows move by key",
                    "Cộng một phần, rồi dữ liệu chuyển theo khóa",
                ),
            ),
            (
                (
                    "Join with a small broadcast side",
                    "Join với bảng nhỏ được broadcast",
                ),
                (
                    "The small table is copied to every worker",
                    "Bảng nhỏ được sao chép tới mọi worker",
                ),
            ),
            (
                ("Global orderBy without a limit", "orderBy toàn cục không có limit"),
                (
                    "Range exchange and a distributed sort",
                    "Phân phối theo khoảng và sắp xếp phân tán",
                ),
            ),
        ],
        (
            "Knowing which steps move data tells you where a job spends its time.",
            "Biết bước nào di chuyển dữ liệu cho bạn biết job tốn thời gian ở đâu.",
        ),
    ),
    MATCH(
        "de-match-orchestration",
        J,
        "Orchestration",
        (
            "Orchestration words and what they settle",
            "Khái niệm điều phối và điều chúng giải quyết",
        ),
        (
            "Match each orchestration idea to the question it answers.",
            "Nối mỗi khái niệm điều phối với câu hỏi nó trả lời.",
        ),
        [
            (
                ("Logical data interval", "Khoảng dữ liệu logic"),
                (
                    "Which slice of history this run is for",
                    "Lần chạy này dành cho phần dữ liệu lịch sử nào",
                ),
            ),
            (
                ("Retry attempt", "Lần retry"),
                (
                    "Running the same unit again after a failure",
                    "Chạy lại cùng một đơn vị công việc sau khi lỗi",
                ),
            ),
            (
                ("Dependency edge", "Cạnh phụ thuộc"),
                (
                    "Which upstream task must finish first",
                    "Task phía trước nào phải xong trước",
                ),
            ),
            (
                ("Durable artifact reference", "Tham chiếu tới dữ liệu lưu bền"),
                (
                    "How another worker finds a task's output",
                    "Cách worker khác tìm thấy kết quả của một task",
                ),
            ),
        ],
        (
            "Each of these removes one ambiguity from a scheduled pipeline.",
            "Mỗi khái niệm loại bỏ một điểm mơ hồ trong pipeline chạy theo lịch.",
        ),
    ),
    MATCH(
        "de-match-scd",
        M,
        "SCD",
        ("History patterns", "Các kiểu lưu lịch sử"),
        (
            "Match each dimensional pattern to how it behaves.",
            "Nối mỗi kiểu dimension với cách nó hoạt động.",
        ),
        [
            (
                ("Type 1", "Type 1"),
                (
                    "Overwrite the attributes in the same row",
                    "Ghi đè thuộc tính ngay trên dòng cũ",
                ),
            ),
            (
                ("Type 2", "Type 2"),
                (
                    "Add a new keyed version with a validity interval",
                    "Thêm phiên bản mới có khóa riêng và khoảng hiệu lực",
                ),
            ),
            (
                ("Type 3", "Type 3"),
                (
                    "Keep one previous value beside the current one",
                    "Giữ một giá trị trước đó bên cạnh giá trị hiện tại",
                ),
            ),
            (
                ("Inferred member", "Inferred member"),
                (
                    "Reserve the key before its attributes arrive",
                    "Giữ chỗ khóa trước khi thuộc tính của nó đến",
                ),
            ),
            (
                ("Periodic snapshot", "Periodic snapshot"),
                (
                    "Store a balance or status for every period",
                    "Lưu số dư hoặc trạng thái cho từng kỳ",
                ),
            ),
        ],
        (
            "Choose by what the reports must answer about the past.",
            "Chọn theo những gì báo cáo cần trả lời về quá khứ.",
        ),
    ),
    MATCH(
        "de-match-join-strategies",
        M,
        "Join strategy",
        ("Join strategies and when they fit", "Chiến lược join và khi nào phù hợp"),
        (
            "Match each join strategy to the situation that makes it possible.",
            "Nối mỗi chiến lược join với tình huống cho phép dùng nó.",
        ),
        [
            (
                ("Broadcast hash join", "Broadcast hash join"),
                (
                    "Equi-join whose build side fits in each worker's memory",
                    "Equi-join có bảng build vừa bộ nhớ mỗi worker",
                ),
            ),
            (
                ("Sort-merge join", "Sort-merge join"),
                (
                    "Two large inputs, shuffled and sorted by the key",
                    "Hai đầu vào lớn, được shuffle và sắp xếp theo khóa",
                ),
            ),
            (
                ("Broadcast nested-loop join", "Broadcast nested-loop join"),
                (
                    "A small side with a non-equality condition",
                    "Bảng nhỏ với điều kiện không phải phép bằng",
                ),
            ),
            (
                ("Shuffle hash join", "Shuffle hash join"),
                (
                    "Equi-join with a small build side per partition",
                    "Equi-join có phần build nhỏ trên mỗi partition",
                ),
            ),
        ],
        (
            "These are conditions under which the optimizer may choose a strategy, not promises that it will.",
            "Đây là điều kiện để bộ tối ưu có thể chọn một chiến lược, không phải cam kết rằng nó sẽ chọn.",
        ),
    ),
    MATCH(
        "de-match-progress",
        M,
        "Streaming semantics",
        ("What each progress marker tracks", "Mỗi dấu tiến độ theo dõi điều gì"),
        (
            "Match each streaming mechanism to what it records.",
            "Nối mỗi cơ chế streaming với điều nó ghi nhận.",
        ),
        [
            (
                ("Event-time watermark", "Watermark theo event time"),
                (
                    "How far event time has progressed, for state and finalization",
                    "Event time đã tiến tới đâu, dùng cho state và chốt kết quả",
                ),
            ),
            (
                ("Checkpoint", "Checkpoint"),
                (
                    "A recoverable snapshot of operator and source progress",
                    "Ảnh chụp khôi phục được của tiến độ toán tử và nguồn",
                ),
            ),
            (
                ("Committed source offset", "Offset nguồn đã commit"),
                (
                    "A consumer group's position in a partition",
                    "Vị trí của một consumer group trong một partition",
                ),
            ),
            (
                ("Sink idempotency token", "Token idempotency ở đích ghi"),
                (
                    "Whether one logical write already took effect",
                    "Một lệnh ghi logic đã có hiệu lực hay chưa",
                ),
            ),
            (
                ("Processing-time trigger", "Trigger theo processing time"),
                (
                    "When the engine starts its next batch of work",
                    "Khi nào engine bắt đầu đợt xử lý tiếp theo",
                ),
            ),
        ],
        (
            "These are often confused; each answers a different recovery question.",
            "Các cơ chế này hay bị nhầm; mỗi cái trả lời một câu hỏi khôi phục khác nhau.",
        ),
    ),
    MATCH(
        "de-match-quality",
        M,
        "Data quality",
        (
            "Symptoms and the check that finds them",
            "Triệu chứng và bài kiểm tra phát hiện nó",
        ),
        (
            "Match each symptom to the most direct check.",
            "Nối mỗi triệu chứng với bài kiểm tra trực tiếp nhất.",
        ),
        [
            (
                ("Duplicate business rows", "Dòng nghiệp vụ bị trùng"),
                (
                    "Uniqueness on the declared grain",
                    "Kiểm tra duy nhất trên grain đã khai báo",
                ),
            ),
            (
                (
                    "Yesterday's data after a green run",
                    "Dữ liệu hôm qua sau một lần chạy xanh",
                ),
                (
                    "Freshness against expected source progress",
                    "Độ tươi so với tiến độ nguồn mong đợi",
                ),
            ),
            (
                (
                    "A partial batch accepted silently",
                    "Một batch thiếu được nhận âm thầm",
                ),
                (
                    "Landed counts against source control totals",
                    "Số dòng đã nạp so với tổng kiểm soát của nguồn",
                ),
            ),
            (
                ("Foreign keys with no master row", "Khóa ngoại không có dòng gốc"),
                ("A referential anti-join", "Một anti-join kiểm tra tham chiếu"),
            ),
            (
                (
                    "Revenue doubled after enrichment",
                    "Doanh thu gấp đôi sau khi bổ sung dữ liệu",
                ),
                (
                    "Row counts and totals before and after the join",
                    "Số dòng và tổng trước và sau phép join",
                ),
            ),
        ],
        (
            "Name the failure first; the check follows from it.",
            "Gọi đúng tên lỗi trước; bài kiểm tra sẽ suy ra từ đó.",
        ),
    ),
    MATCH(
        "de-match-table-maintenance",
        S,
        "Table formats",
        ("Table maintenance actions", "Các thao tác bảo trì bảng"),
        (
            "Match each maintenance action to its main purpose.",
            "Nối mỗi thao tác bảo trì với mục đích chính của nó.",
        ),
        [
            (
                ("Rewrite small data files", "Ghi lại các file dữ liệu nhỏ"),
                (
                    "Fewer files to open, same logical rows",
                    "Ít file phải mở hơn, dữ liệu logic không đổi",
                ),
            ),
            (
                ("Expire snapshots", "Hết hạn snapshot"),
                (
                    "End old history references under the retention policy",
                    "Chấm dứt tham chiếu lịch sử cũ theo chính sách lưu giữ",
                ),
            ),
            (
                ("Remove orphan files", "Xóa file mồ côi"),
                (
                    "Reclaim files no table metadata points to",
                    "Thu hồi file không metadata nào trỏ tới",
                ),
            ),
            (
                ("Evolve the partition spec", "Thay đổi partition spec"),
                (
                    "Change future layout while old layouts stay readable",
                    "Đổi bố cục cho dữ liệu mới, bố cục cũ vẫn đọc được",
                ),
            ),
            (
                ("Rewrite manifests", "Ghi lại manifest"),
                (
                    "Better-organised metadata for query planning",
                    "Metadata gọn hơn cho việc lập kế hoạch truy vấn",
                ),
            ),
        ],
        (
            "Each action protects a different property of the table; none of them changes the rows.",
            "Mỗi thao tác bảo vệ một đặc tính khác của bảng; không thao tác nào thay đổi dữ liệu.",
        ),
    ),
    MATCH(
        "de-match-failure-windows",
        S,
        "Reliability",
        ("Failure windows and safeguards", "Kẽ hở lỗi và biện pháp bảo vệ"),
        (
            "Match each failure to the safeguard that covers it.",
            "Nối mỗi tình huống lỗi với biện pháp bảo vệ nó.",
        ),
        [
            (
                (
                    "The sink succeeded but the ack was lost",
                    "Đích ghi đã thành công nhưng mất xác nhận",
                ),
                (
                    "A replay-safe write keyed by a stable operation id",
                    "Lệnh ghi an toàn khi chạy lại, theo id thao tác ổn định",
                ),
            ),
            (
                (
                    "Two writers propose conflicting rewrites",
                    "Hai tiến trình đề xuất ghi lại xung đột nhau",
                ),
                (
                    "Optimistic conflict detection and revalidation",
                    "Phát hiện xung đột lạc quan và kiểm tra lại",
                ),
            ),
            (
                (
                    "A deploy changes the state format",
                    "Bản triển khai đổi định dạng state",
                ),
                (
                    "An explicit state migration, or state rebuilt separately",
                    "Chuyển đổi state rõ ràng, hoặc dựng lại state riêng",
                ),
            ),
            (
                (
                    "A replay runs after a privacy erasure",
                    "Chạy lại dữ liệu sau khi đã xóa vì quyền riêng tư",
                ),
                (
                    "An erasure barrier that covers derived outputs",
                    "Rào chắn xóa bao phủ cả dữ liệu dẫn xuất",
                ),
            ),
            (
                (
                    "Input expired before recovery finished",
                    "Dữ liệu đầu vào hết hạn trước khi khôi phục xong",
                ),
                (
                    "Retention sized for outage plus replay time",
                    "Thời hạn giữ đủ cho thời gian sự cố cộng thời gian chạy lại",
                ),
            ),
        ],
        (
            "Reliability is a list of specific windows, each closed by a specific mechanism.",
            "Độ tin cậy là danh sách các kẽ hở cụ thể, mỗi kẽ hở được bịt bằng một cơ chế cụ thể.",
        ),
    ),
    MATCH(
        "de-match-governance",
        S,
        "Governance",
        (
            "Governance records and their questions",
            "Hồ sơ quản trị và câu hỏi của chúng",
        ),
        (
            "Match each governance record to the question it answers.",
            "Nối mỗi hồ sơ quản trị với câu hỏi nó trả lời.",
        ),
        [
            (
                ("Column lineage", "Lineage theo cột"),
                (
                    "Which upstream fields can affect this field?",
                    "Những trường nào phía trước ảnh hưởng tới trường này?",
                ),
            ),
            (
                ("Data contract", "Data contract"),
                (
                    "What schema, meaning and quality do both sides agree on?",
                    "Hai bên thống nhất schema, ý nghĩa và chất lượng nào?",
                ),
            ),
            (
                ("Access policy", "Chính sách truy cập"),
                (
                    "Who may use which data, and for what?",
                    "Ai được dùng dữ liệu nào, cho mục đích gì?",
                ),
            ),
            (
                ("Erasure ledger", "Sổ theo dõi việc xóa"),
                (
                    "Which copies have verified deletions?",
                    "Những bản sao nào đã được xác nhận xóa?",
                ),
            ),
            (
                ("Owner and escalation record", "Hồ sơ chủ sở hữu và leo thang"),
                (
                    "Who resolves incidents and approves breaking changes?",
                    "Ai xử lý sự cố và duyệt thay đổi gây vỡ?",
                ),
            ),
        ],
        (
            "Each record answers one operational question quickly when something goes wrong.",
            "Mỗi hồ sơ giúp trả lời nhanh một câu hỏi vận hành khi có sự cố.",
        ),
    ),
    # ---------------------------------------------------------------- Ordering
    ORDER(
        "de-order-daily-release",
        J,
        "Orchestration",
        ("Releasing a daily table", "Phát hành một bảng hằng ngày"),
        (
            "Put the steps of a daily batch release in order. Each step depends on the one before.",
            "Sắp xếp các bước phát hành một batch hằng ngày theo thứ tự. Mỗi bước phụ thuộc bước trước.",
        ),
        [
            (
                "Fix the run's input interval and source version",
                "Cố định khoảng dữ liệu đầu vào và phiên bản nguồn của lần chạy",
            ),
            (
                "Build the output in a staging location for this run",
                "Dựng kết quả ở một vùng staging riêng cho lần chạy này",
            ),
            (
                "Run completeness and key checks on the staged result",
                "Chạy kiểm tra độ đầy đủ và khóa trên kết quả ở staging",
            ),
            (
                "Atomically point consumers at the validated result",
                "Chuyển người dùng sang kết quả đã kiểm tra một cách nguyên tử",
            ),
        ],
        (
            "Inputs are fixed before building, checks need the built result, and only checked data is published.",
            "Đầu vào phải cố định trước khi dựng, kiểm tra cần kết quả đã dựng, và chỉ dữ liệu đã kiểm tra mới được phát hành.",
        ),
    ),
    ORDER(
        "de-order-bad-records",
        J,
        "Data quality",
        ("Recovering rejected records", "Khôi phục bản ghi bị từ chối"),
        (
            "A parser bug rejected records and the source cannot resend them. Order the recovery.",
            "Một lỗi parser đã từ chối nhiều bản ghi và nguồn không gửi lại được. Sắp xếp các bước khôi phục.",
        ),
        [
            (
                "Find the parser version and the retained raw delivery ids affected",
                "Tìm phiên bản parser và id các lần nhận dữ liệu thô bị ảnh hưởng",
            ),
            (
                "Reparse exactly those raw payloads with the fixed parser into staging",
                "Phân tích lại đúng những dữ liệu thô đó bằng parser đã sửa, vào staging",
            ),
            (
                "Reconcile recovered and still-invalid records against the chosen raw ids",
                "Đối chiếu bản ghi đã khôi phục và bản ghi vẫn lỗi với các id thô đã chọn",
            ),
            (
                "Publish the recovered records with their original event ids",
                "Phát hành bản ghi đã khôi phục với event id gốc",
            ),
        ],
        (
            "Keeping raw data is what makes this possible; original ids keep the recovery from creating duplicates.",
            "Giữ dữ liệu thô mới làm được việc này; giữ id gốc giúp khôi phục không sinh bản trùng.",
        ),
    ),
    ORDER(
        "de-order-cdc-bootstrap",
        J,
        "CDC",
        ("Starting a CDC pipeline", "Khởi động một pipeline CDC"),
        (
            "Order the first load of a table that will then follow the change log.",
            "Sắp xếp lần nạp đầu tiên của một bảng mà sau đó sẽ theo dõi log thay đổi.",
        ),
        [
            (
                "Take a consistent snapshot and record the matching log position",
                "Chụp snapshot nhất quán và ghi lại vị trí log tương ứng",
            ),
            (
                "Load the snapshot while keeping log changes after that position",
                "Nạp snapshot, đồng thời giữ lại thay đổi trong log sau vị trí đó",
            ),
            (
                "Validate the snapshot and publish it as the baseline",
                "Kiểm tra snapshot và phát hành nó làm mốc ban đầu",
            ),
            (
                "Apply the kept log changes after the position, in source order",
                "Áp dụng các thay đổi đã giữ sau vị trí đó, theo thứ tự nguồn",
            ),
        ],
        (
            "The log position ties the snapshot to the changes, so nothing is lost or applied twice.",
            "Vị trí log gắn snapshot với các thay đổi, nên không mất gì và không áp dụng hai lần.",
        ),
    ),
    ORDER(
        "de-order-scoped-backfill",
        M,
        "Backfills",
        ("A scoped historical repair", "Sửa dữ liệu lịch sử trong phạm vi"),
        (
            "Order a repair of past dates that must not disturb current production data.",
            "Sắp xếp việc sửa dữ liệu các ngày cũ mà không được ảnh hưởng dữ liệu production hiện tại.",
        ),
        [
            (
                "Freeze the date range, source versions and code version",
                "Chốt khoảng ngày, phiên bản nguồn và phiên bản code",
            ),
            (
                "Build replacement partitions in an isolated staging target",
                "Dựng các partition thay thế ở một đích staging riêng biệt",
            ),
            (
                "Compare staged keys, totals and checks with independent controls",
                "So khóa, tổng và các kiểm tra ở staging với số liệu kiểm soát độc lập",
            ),
            (
                "Atomically replace only the approved dates",
                "Thay thế nguyên tử chỉ những ngày đã được duyệt",
            ),
            (
                "Check downstream freshness and keep the old version for rollback",
                "Kiểm tra độ tươi phía sau và giữ phiên bản cũ để rollback",
            ),
        ],
        (
            "Approval needs the comparison, and the old version stays until the repair is proven.",
            "Việc duyệt cần kết quả so sánh, và phiên bản cũ được giữ cho tới khi bản sửa được chứng minh.",
        ),
    ),
    ORDER(
        "de-order-rename-field",
        M,
        "Schema migration",
        (
            "Renaming a field without breaking anyone",
            "Đổi tên một trường mà không làm hỏng ai",
        ),
        (
            "A required field must be renamed while old consumers are still running. Order the migration.",
            "Một trường bắt buộc phải đổi tên trong khi các bên dùng cũ vẫn đang chạy. Sắp xếp việc chuyển đổi.",
        ),
        [
            (
                "Add the new field beside the old one, with the same meaning",
                "Thêm trường mới bên cạnh trường cũ, cùng ý nghĩa",
            ),
            (
                "Write both fields, and backfill the new one with checks",
                "Ghi cả hai trường, và backfill trường mới có kiểm tra",
            ),
            (
                "Move every registered consumer to the new field and verify",
                "Chuyển mọi bên dùng đã đăng ký sang trường mới và kiểm chứng",
            ),
            (
                "Stop writing the old field once all consumers have moved",
                "Ngừng ghi trường cũ khi mọi bên dùng đã chuyển",
            ),
            (
                "Drop the old field after the rollback window ends",
                "Xóa trường cũ khi hết thời hạn rollback",
            ),
        ],
        (
            "Expand, migrate, then contract: nobody ever reads a field that is gone.",
            "Mở rộng, chuyển đổi, rồi thu hẹp: không ai phải đọc một trường đã biến mất.",
        ),
    ),
    ORDER(
        "de-order-incident",
        M,
        "Incident response",
        ("A bad run is already visible", "Một lần chạy lỗi đã hiển thị cho người dùng"),
        (
            "A faulty incremental run is already published. Order the response.",
            "Một lần chạy incremental bị lỗi đã được phát hành. Sắp xếp các bước xử lý.",
        ),
        [
            (
                "Pause downstream publishing and keep the failed run's evidence",
                "Tạm dừng phát hành phía sau và giữ lại dấu vết lần chạy lỗi",
            ),
            (
                "Find the last good version and the exact keys or partitions affected",
                "Tìm phiên bản tốt gần nhất và đúng các khóa hoặc partition bị ảnh hưởng",
            ),
            (
                "Build a repaired result in staging from the retained input",
                "Dựng kết quả đã sửa ở staging từ dữ liệu đầu vào còn giữ",
            ),
            (
                "Validate the repair against source controls for that scope",
                "Kiểm tra bản sửa với số liệu kiểm soát của nguồn trong phạm vi đó",
            ),
            (
                "Publish the repair and resume consumers with monitoring",
                "Phát hành bản sửa và cho các bên dùng chạy lại, có giám sát",
            ),
        ],
        (
            "Contain first, then understand the scope, then repair, prove and release.",
            "Khoanh vùng trước, rồi xác định phạm vi, rồi sửa, chứng minh và phát hành.",
        ),
    ),
    ORDER(
        "de-order-scd2-rollover",
        M,
        "SCD2",
        ("Rolling over an SCD2 row", "Chuyển phiên bản một dòng SCD2"),
        (
            "A tracked attribute changes for one key at a known time. Order the update.",
            "Một thuộc tính được theo dõi của một khóa thay đổi tại một thời điểm đã biết. Sắp xếp các bước cập nhật.",
        ),
        [
            (
                "Read the current version and confirm this is a real tracked change",
                "Đọc phiên bản hiện tại và xác nhận đây là thay đổi thật cần theo dõi",
            ),
            (
                "Stage the old version, ending at the change time",
                "Chuẩn bị phiên bản cũ, kết thúc tại thời điểm thay đổi",
            ),
            (
                "Stage the new version, starting at that same time",
                "Chuẩn bị phiên bản mới, bắt đầu đúng thời điểm đó",
            ),
            (
                "Check there is no overlap and exactly one current version",
                "Kiểm tra không chồng lấn và có đúng một phiên bản hiện tại",
            ),
            (
                "Commit the expiry and the insert together",
                "Commit việc kết thúc phiên bản cũ và thêm phiên bản mới cùng lúc",
            ),
        ],
        (
            "Both halves of the change land in one transaction, so readers never see zero or two current rows.",
            "Hai nửa của thay đổi được ghi trong một giao dịch, nên người đọc không bao giờ thấy không có hoặc có hai dòng hiện tại.",
        ),
    ),
    ORDER(
        "de-order-cursor",
        M,
        "Incremental loads",
        ("Moving an extraction cursor safely", "Dịch con trỏ trích xuất an toàn"),
        (
            "Order one incremental extraction run. A retry must reuse the same frozen range.",
            "Sắp xếp một lần trích xuất incremental. Nếu chạy lại phải dùng đúng khoảng đã chốt.",
        ),
        [
            (
                "Read the last cursor that was successfully published",
                "Đọc con trỏ gần nhất đã phát hành thành công",
            ),
            (
                "Freeze an upper cursor and record the intended range",
                "Chốt con trỏ trên và ghi lại khoảng dự định",
            ),
            (
                "Extract and transform exactly that range into staging",
                "Trích và biến đổi đúng khoảng đó vào staging",
            ),
            (
                "Publish the changes with replay-safe writes and validate",
                "Phát hành thay đổi bằng lệnh ghi an toàn khi chạy lại và kiểm tra",
            ),
            (
                "Advance the success cursor only after that succeeds",
                "Chỉ dịch con trỏ thành công sau khi bước trên thành công",
            ),
        ],
        (
            "Moving the cursor last means a failure anywhere earlier simply repeats the same range.",
            "Dịch con trỏ sau cùng nghĩa là lỗi ở bất kỳ bước nào trước đó chỉ cần chạy lại đúng khoảng cũ.",
        ),
    ),
    ORDER(
        "de-order-orphan-cleanup",
        S,
        "Table formats",
        ("Cleaning up orphan files safely", "Dọn file mồ côi an toàn"),
        (
            "Order a storage cleanup that must not race active writers or protected history.",
            "Sắp xếp việc dọn dung lượng mà không được tranh chấp với tiến trình đang ghi hay lịch sử được bảo vệ.",
        ),
        [
            (
                "List active writers, their longest write time and protected snapshots",
                "Liệt kê tiến trình đang ghi, thời gian ghi dài nhất và các snapshot được bảo vệ",
            ),
            (
                "Choose a cutoff older than any in-flight work and protection window",
                "Chọn mốc cắt cũ hơn mọi công việc đang chạy và mọi thời hạn bảo vệ",
            ),
            (
                "Dry-run orphan detection through the table format, with normalised paths",
                "Chạy thử việc tìm file mồ côi qua định dạng bảng, với đường dẫn đã chuẩn hóa",
            ),
            (
                "Review the candidates against current metadata and writer evidence",
                "Rà soát danh sách ứng viên với metadata hiện tại và dấu vết của tiến trình ghi",
            ),
            (
                "Delete only the confirmed orphans and record the outcome",
                "Chỉ xóa những file mồ côi đã xác nhận và ghi lại kết quả",
            ),
        ],
        (
            "A file written seconds ago looks like an orphan until its commit lands; the cutoff protects it.",
            "Một file vừa ghi vài giây trông như file mồ côi cho tới khi commit xong; mốc cắt bảo vệ nó.",
        ),
    ),
    ORDER(
        "de-order-stateful-upgrade",
        S,
        "Streaming migration",
        ("Upgrading a stateful streaming job", "Nâng cấp một job streaming có state"),
        (
            "Replace a stateful job with a compatible new version. Order the steps.",
            "Thay một job có state bằng phiên bản mới tương thích. Sắp xếp các bước.",
        ),
        [
            (
                "Rehearse a restore to check state and operator compatibility",
                "Diễn tập khôi phục để kiểm tra state và toán tử có tương thích",
            ),
            (
                "Stop the old job at a savepoint, so no two jobs write the sink",
                "Dừng job cũ tại một savepoint, để không có hai job cùng ghi vào đích",
            ),
            (
                "Start the new version from that savepoint with the same safe sink",
                "Khởi động phiên bản mới từ savepoint đó với cùng cơ chế ghi an toàn",
            ),
            (
                "Check restored state, source progress and output before switching consumers",
                "Kiểm tra state đã khôi phục, tiến độ nguồn và đầu ra trước khi chuyển người dùng",
            ),
            (
                "Retire the old deployment after the rollback window",
                "Gỡ bản triển khai cũ khi hết thời hạn rollback",
            ),
        ],
        (
            "Prove compatibility before stopping anything, and keep a way back until the new job is trusted.",
            "Chứng minh tương thích trước khi dừng bất cứ thứ gì, và giữ đường lui cho tới khi job mới đáng tin.",
        ),
    ),
]

"""System Design content (spec 067): the Observability family."""

from system_content import J, M, S, bilingual, opt, vi

G = "pattern:observability"


def P(slug: str) -> str:
    return f"{G}/{slug}"


NODES = [
    {
        "id": G,
        "kind": "group",
        "title": vi("Observability"),
        "summary": bilingual(
            "Phát hiện bất thường và truy vết nguồn gốc dữ liệu.",
            "Detect abnormal progress and trace data dependencies.",
        ),
        "reading": bilingual(
            "Ngày 15/11/2026, một hệ thống giao hàng giả định vẫn báo các job đang hoạt động nhưng bảng vị trí xe không đổi trong tám phút. Sau khi khôi phục, nhóm vận hành phát hiện thêm một partition bị tồn đọng và báo cáo doanh thu giao trễ. Không có một phép kiểm tra duy nhất giải thích cả ba sự cố. Một pipeline có thể chạy đúng mã, xử lý đúng schema và vẫn không mang lại dữ liệu đúng lúc cho người dùng.\n\n## Chọn tín hiệu theo vấn đề\n\nNhóm phát hiện bất thường dữ liệu gồm Flow Interruption Detector và Skew Detector. Nếu nguồn hoặc đích đáng lẽ tiến triển đều mà ngừng cập nhật, hãy quan sát mốc tiến độ thực tế và lịch kỳ vọng. Nếu dữ liệu vẫn đến nhưng lượng dữ liệu khác thường giữa các kỳ hoặc các partition, hãy so sánh với đường cơ sở phù hợp. Không có bản ghi mới chưa chắc là lỗi nếu nguồn được phép im lặng; một partition lớn chưa chắc bất thường nếu cách phân phối đã được chủ hệ thống chấp nhận.\n\nNhóm phát hiện độ trễ gồm Lag Detector và SLA Misses Detector. Lag đo khoảng cách giữa tiến độ nguồn và consumer, còn SLA đo việc hoàn thành cam kết đã định nghĩa. Consumer có thể xử lý mỗi lô rất nhanh nhưng vẫn tụt lại nếu tốc độ đến cao hơn tốc độ xử lý. Ngược lại, một batch có đủ đầu vào ngay từ đầu vẫn có thể công bố trễ do chờ tài nguyên. Cần định nghĩa mốc bắt đầu, mốc kết thúc và phạm vi trách nhiệm trước khi đặt ngưỡng.\n\nNhóm truy vết gồm Dataset Tracker và Fine-Grained Tracker. Chọn cấp dataset khi cần tìm các hệ thống phụ thuộc hoặc chủ sở hữu để phối hợp xử lý. Khi thay đổi một cột hoặc cần giải thích một dòng kết quả, cần thêm quan hệ ở cấp trường hoặc bằng chứng theo từng bản ghi. Một đồ thị thiếu cạnh không chứng minh rằng phụ thuộc không tồn tại.\n\nCác tín hiệu này bổ sung cho Data Quality: kiểm tra chất lượng có thể chặn bản công bố sai, nhưng không tự phát hiện việc bản công bố không bao giờ xuất hiện. Data Flow cung cấp các mốc điều phối; Observability phải nối chúng với bằng chứng dữ liệu thực sự được ghi và người dùng thực sự đọc được.",
            "On 15 November 2026, a hypothetical delivery platform reports healthy jobs while its vehicle-position table has not advanced for eight minutes. Once ingestion recovers, operators discover a backlog concentrated in one partition and a revenue report that missed its deadline. These are not interchangeable symptoms. A pipeline can execute its code correctly and accept every schema yet fail to deliver useful data when consumers need it.\n\n## Choose the signal before choosing the tool\n\nData Detectors cover the Flow Interruption Detector and Skew Detector. When a normally active source or destination stops advancing, monitor actual progress against an explicit arrival expectation. When data continues to arrive but its volume is unusual across comparable periods or partitions, investigate the distribution rather than relying on an overall total. Silence can be legitimate for an intermittent source, and an uneven partition layout can be intentional. Both detectors need a defensible baseline and a clear definition of the population being observed.\n\nTime Detectors answer different questions. A Lag Detector compares producer progress with consumer progress. An SLA Misses Detector measures whether an agreed completion or latency commitment has been met. A consumer may process each batch within its execution budget while accumulating a backlog because arrivals exceed capacity. A scheduled batch may start with all its input available but publish late after waiting for resources. Define the start and end of the measurement, its scope, and the party accountable before selecting thresholds.\n\nData Lineage covers the Dataset Tracker and Fine-Grained Tracker. Dataset-level relationships support impact analysis and coordination between owners. Column dependencies reveal which upstream fields influence a result; row-level evidence is required for a more precise account of a particular output record. An incomplete lineage graph should communicate its coverage rather than imply that undocumented dependencies cannot exist.\n\nThese patterns complement Data Quality, where an audit may reject an invalid publication but cannot detect a publication that never happens. Data Flow provides orchestration milestones; observability connects those milestones to evidence of durable writes and consumer-visible results. Keeping these distinctions explicit makes alerts actionable and helps teams select a response instead of merely adding another dashboard.",
        ),
        "subgroups": [
            {
                "label": bilingual("Phát hiện bất thường dữ liệu", "Data Detectors"),
                "items": ["flow-interruption-detector", "skew-detector"],
            },
            {
                "label": bilingual("Phát hiện độ trễ", "Time Detectors"),
                "items": ["lag-detector", "sla-misses-detector"],
            },
            {
                "label": bilingual("Truy vết dữ liệu", "Data Lineage"),
                "items": ["dataset-tracker", "fine-grained-tracker"],
            },
        ],
        "sources": [
            {
                "title": "Prometheus — Query functions",
                "url": "https://prometheus.io/docs/prometheus/latest/querying/functions/",
                "note": "time(), absent_over_time() and counter rate semantics.",
            },
            {
                "title": "Spark 3.5.6 — Web UI",
                "url": "https://spark.apache.org/docs/3.5.6/web-ui.html",
                "note": "Stage task metrics including duration, shuffle read, spill and GC.",
            },
            {
                "title": "Kafka 3.9.2 — KafkaConsumer API",
                "url": "https://kafka.apache.org/39/javadoc/org/apache/kafka/clients/consumer/KafkaConsumer.html",
                "note": "Position, committed offsets and endOffsets isolation semantics.",
            },
            {
                "title": "Airflow 2.10.5 — Tasks",
                "url": "https://airflow.apache.org/docs/apache-airflow/2.10.5/core-concepts/tasks.html",
                "note": "Task SLA semantics, execution timeout and exceptions to SLA checking.",
            },
            {
                "title": "OpenLineage 1.55.0 — Object Model",
                "url": "https://openlineage.io/docs/spec/object-model/",
                "note": "Job, Run, Dataset, namespaces and runtime/design events.",
            },
            {
                "title": "OpenLineage 1.55.0 — Column Level Lineage Dataset Facet",
                "url": "https://openlineage.io/docs/spec/facets/dataset-facets/column_lineage_facet/",
                "note": "Input fields and DIRECT/INDIRECT transformation types; column lineage representation.",
            },
        ],
    },
    {
        "id": P("flow-interruption-detector"),
        "kind": "pattern",
        "group": G,
        "title": vi("Flow Interruption Detector"),
        "summary": bilingual(
            "Phát hiện mất tiến độ tại ranh giới dữ liệu.",
            "Detect stalled data progress at a defined boundary.",
        ),
        "reading": bilingual(
            '## Bài toán: tiến trình còn sống nhưng đích đứng yên\n\nTrong ví dụ ngày 15/11/2026, luồng `gps_pings` nhận khoảng 2.400 bản ghi mỗi phút và ghi vào `vehicle_positions`. Hợp đồng vận hành yêu cầu có lô dữ liệu mới được công bố ít nhất mỗi hai phút trong giờ hoạt động. Lần công bố cuối diễn ra lúc 09:00. Đến 09:08, nguồn vẫn nhận dữ liệu, tiến trình còn sống và dashboard giám sát CPU không có bất thường. Bảng đích không tiến triển vì nhánh ghi đang gặp lỗi. Một phép kiểm tra chỉ dựa trên trạng thái tiến trình sẽ bỏ sót sự cố này.\n\n## Cơ chế: theo dõi bằng chứng tiến độ\n\nĐặt hai mốc độc lập: thời điểm nguồn nhận dữ liệu mới và thời điểm đích công bố dữ liệu mới thành công. Mốc thứ hai lấy từ bằng chứng ghi bền vững của lô có dữ liệu, không cập nhật khi bắt đầu ghi hoặc khi xử lý một lô rỗng. Nếu lần ghi cuối là 09:00 thì lúc 09:08 tuổi của mốc đã là tám phút. Khi nguồn vẫn tiến và tuổi của mốc đích vượt hai phút, người trực có lý do điều tra đoạn giữa nguồn và đích. Nếu cả hai mốc đều đứng yên, cần kiểm tra lịch hoạt động và phía cung cấp trước khi quy trách nhiệm cho writer.\n\n::fig obs-flow-progress\n\nCó thể xuất `last_publish_timestamp_seconds` dưới dạng gauge chứa thời gian Unix tính bằng giây. Một biểu thức PromQL như `time() - last_publish_timestamp_seconds{dataset="vehicle_positions"} > 120` kiểm tra tuổi dữ liệu; chỉ áp dụng trong khoảng thời gian có kỳ vọng dữ liệu. Nếu series biến mất, phép so sánh không còn phần tử để cảnh báo. Hàm `time()` trả về thời điểm đánh giá biểu thức; ví dụ dùng một series có thẩm quyền cho dataset. Một quy tắc riêng dùng `absent_over_time(last_publish_timestamp_seconds{dataset="vehicle_positions"}[2m])` nhận biết thiếu mẫu trong khoảng đó. Nó không tự chứng minh mất dữ liệu, vì hệ thống thu thập metric cũng có thể hỏng.\n\n## Điều kiện để tín hiệu có ý nghĩa\n\nĐồng hồ phải được đồng bộ đủ tốt so với ngưỡng hai phút. Metric phải mang danh tính dataset nhất quán; nếu nhiều writer cùng xuất metric cần quy tắc tổng hợp theo phạm vi đã cam kết, chẳng hạn từng vùng bắt buộc. Một vùng khỏe không được che vùng ngừng gửi. Người trực cần phân biệt ba trạng thái: tiến độ bình thường, tiến độ đứng yên đã quan sát được và không đủ bằng chứng quan sát. Quy tắc Prometheus có thể dùng `for` để đợi điều kiện duy trì qua các lần đánh giá, nhưng thời gian này cộng thêm vào độ trễ phát hiện. Không đặt `for` hai phút nếu mục tiêu là gửi cảnh báo ngay sau khi tuổi vượt hai phút.\n\n## Khi cơ chế sai\n\n| Thời điểm | Trạng thái | Người đọc thấy gì |\n|---|---|---|\n| 09:00 | Lô cuối được công bố | Vị trí xe cập nhật |\n| 09:03 | Nguồn tiếp tục, đích không tiến | Bảng cũ, tiến trình vẫn khỏe |\n| 09:08 | Metric bị cập nhật nhầm mỗi lần thử ghi | Dashboard báo mới dù bảng vẫn cũ |\n\n## Đánh đổi\n\nVới nguồn không có lịch đều, dùng lịch dự kiến hoặc tín hiệu hoàn tất nghiệp vụ thay vì ép ngưỡng im lặng cố định. Detector không sửa dữ liệu và không xác nhận đầy đủ từng bản ghi; một lô chỉ có một dòng vẫn có thể làm mốc tiến lên. Nếu cần phát hiện thiếu một phần dữ liệu, bổ sung Skew Detector hoặc kiểm tra manifest theo Data Quality. Việc đối chiếu mốc đích từ kho lưu trữ độc lập tốn thêm truy vấn nhưng giúp phát hiện cả lỗi metric. Khi thông báo đến, runbook phải chỉ rõ mốc nguồn, mốc đích và lần quan sát cuối để người trực không phải suy luận từ một đèn đỏ chung.',
            '## A live process with a frozen destination\n\nConsider a fictional delivery feed on 15 November 2026. `gps_pings` normally delivers approximately 2,400 records per minute to `vehicle_positions`. During operating hours, the data contract requires a new nonempty publication at least every two minutes. The most recent publication occurred at 09:00. At 09:08 the source is still receiving events, the process is alive, and CPU monitoring looks unremarkable. The write path has stopped making progress. A process health check alone therefore misses the incident that matters to consumers.\n\n## Measure the boundary consumers depend on\n\nRecord two independent milestones: the latest arrival at the source and the latest successful publication at the destination. The publication milestone must be backed by durable evidence of a nonempty output batch. Starting a write, retrying it, or completing an empty iteration does not count under this contract. At 09:08, the last publication is eight minutes old. Continued source progress alongside an aging destination identifies the segment that warrants investigation. If neither milestone advances, first examine the expected operating schedule and the source rather than assuming a broken writer.\n\n::fig obs-flow-progress\n\nA gauge named `last_publish_timestamp_seconds` can expose the Unix timestamp of that milestone. The PromQL expression `time() - last_publish_timestamp_seconds{dataset="vehicle_positions"} > 120` measures its age while the arrival contract is active. The `time()` function uses the expression evaluation timestamp. This example assumes one authoritative series for the dataset. A separate expression, `absent_over_time(last_publish_timestamp_seconds{dataset="vehicle_positions"}[2m])`, identifies an absence of samples during the specified interval. An absent series does not itself prove an ingestion outage: the monitoring path may have failed. Treat these as distinct diagnostic outcomes rather than turning missing telemetry into a zero-age value.\n\n## Preconditions and alert timing\n\nClock disagreement must be small relative to the two-minute threshold. Label the metric consistently and define the required reporting scope. If every region must advance, one healthy region must not conceal a frozen one. The monitoring design should distinguish normal progress, observed stagnation, and an unknown state caused by unavailable telemetry. A Prometheus rule can require a sustained condition using its optional `for` clause. This adds detection delay, so choose it against the notification budget, not simply against the data freshness threshold. An independent query of published metadata provides a useful cross-check when application instrumentation is suspect.\n\n## A misleading timeline\n\n| Time | State | Consumer view |\n|---|---|---|\n| 09:00 | Last successful publication | Current positions |\n| 09:03 | Source advances; sink stalls | Old positions despite healthy process |\n| 09:08 | Incorrect metric refreshed on write attempts | Green dashboard, unchanged table |\n\n## Trade-offs and operational boundaries\n\nFor an irregular feed, use a business calendar, a completion manifest, or a defined maximum expected silence rather than a blanket interval. This detector identifies lack of progress; it cannot establish completeness. A publication containing just one record can advance the timestamp even if the rest of the batch is missing. Combine it with a Skew Detector or an explicit completeness audit when consumers require a full population. Polling durable destination metadata adds cost, but it helps distinguish an instrumentation failure from a real delivery failure. The runbook should name the source, destination, last confirmed publication, and last observation time so that operators can begin with evidence instead of a generic red status. A recovered metric should also be reconciled with the publication identity before the incident is closed.',
        ),
        "sources": [
            {
                "title": "Prometheus — Query functions",
                "url": "https://prometheus.io/docs/prometheus/latest/querying/functions/",
                "note": "time(), absent_over_time() and counter rate semantics.",
            },
            {
                "title": "Prometheus — Alerting rules",
                "url": "https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/",
                "note": "Evaluation and optional for duration; pending versus firing.",
            },
            {
                "title": "Prometheus — Querying basics",
                "url": "https://prometheus.io/docs/prometheus/latest/querying/basics/",
                "note": "Instant selectors, evaluation timestamps and staleness.",
            },
        ],
    },
    {
        "id": P("skew-detector"),
        "kind": "pattern",
        "group": G,
        "title": vi("Skew Detector"),
        "summary": bilingual(
            "So sánh phân bố dữ liệu với kỳ vọng và phân bố công việc.",
            "Detect abnormal volume or partition imbalance.",
        ),
        "reading": bilingual(
            '## Bài toán: tổng dữ liệu không kể hết câu chuyện\n\nNgày 15/11/2026, `orders_hourly` trong ví dụ nhận dữ liệu từ bốn vùng. Cùng khung giờ của các Chủ nhật trước, mỗi vùng thường có 25.000 dòng, tổng 100.000. Giờ 09:00–10:00 hôm nay có A=40.000, B=25.000, C=25.000 và D=10.000. Tổng vẫn đúng 100.000 nên phép kiểm tra chỉ so tổng không phát hiện vùng D giảm 60%. Một bài kiểm tra khác trên Spark cũng cho thấy phân bố công việc không đều: một task đọc shuffle 900 MB, còn trung vị các task là 100 MB. Hai dấu hiệu đều là lệch phân bố nhưng không nhất thiết có cùng nguyên nhân.\n\n## Cơ chế: chọn đối tượng và đường cơ sở\n\nĐối với volume, chia số liệu theo vùng và khung giờ nghiệp vụ, sau đó so với đường cơ sở của cùng vùng và cùng loại ngày. Trong kịch bản này dùng 25.000 dòng cho mỗi vùng và ngưỡng sai lệch tuyệt đối lớn hơn 30%. Vùng A tăng 60%, vùng D giảm 60%; B và C không đổi. Cả A và D đáng được điều tra mặc dù tổng không đổi. Ngưỡng là quy tắc vận hành giả định, không phải chứng minh thiếu dữ liệu. Vùng A có thể thực sự tăng đơn, vùng D có thể có sự kiện chưa đến hoặc lỗi nguồn.\n\n::fig obs-skew-distribution\n\nPhép tính minh họa khi tất cả bốn vùng đều đã báo số đếm:\n\n```python\nbaseline = 25000\nobserved = {"A": 40000, "B": 25000, "C": 25000, "D": 10000}\nflagged = [r for r, n in observed.items() if abs(n - baseline) / baseline > 0.30]\nassert flagged == ["A", "D"]\n```\n\nTrong Spark 3.5.6, trang chi tiết stage cho phép xem thời gian task, shuffle read, thời gian GC và spill. Tỷ số 900/100 bằng 9 là dấu hiệu cần kiểm tra phân bố công việc. Phải xem nó cùng thời gian chạy và các chỉ số khác: một task chậm vì GC hoặc chờ mạng không nhất thiết có dữ liệu lệch. Ngược lại, một partition có nhiều bản ghi nhỏ có thể không gây cùng chi phí như số ít bản ghi lớn. Không suy luận tự động rằng thêm executor hay salting sẽ sửa mọi loại skew.\n\n## Điều kiện: so sánh những tập thực sự tương đương\n\nĐường cơ sở cần ghi phiên bản, khung giờ, múi giờ nghiệp vụ và danh sách vùng bắt buộc. Nếu một vùng không gửi metric, không thay giá trị thiếu bằng 0 một cách vô điều kiện. Nếu baseline bằng 0, tỷ lệ phần trăm không xác định; dùng quy tắc tuyệt đối hoặc trạng thái chưa đủ lịch sử. Chỉ so các cửa sổ đã kết thúc theo hợp đồng dữ liệu, hoặc đánh dấu cửa sổ đang mở. Nếu nguồn có chiến dịch tăng trưởng đã biết, điều chỉnh kỳ vọng trước khi dùng cảnh báo. Giữ bằng chứng số đếm và manifest để phân biệt biến động hợp lệ với mất dữ liệu.\n\n## Khi cơ chế sai\n\n| Thời điểm | Trạng thái | Người đọc thấy gì |\n|---|---|---|\n| 09:00 | Mở cửa sổ bốn vùng | Số liệu đang hình thành |\n| 10:00 | A tăng, D giảm, tổng 100.000 | Cảnh báo tổng không kích hoạt |\n| 10:05 | Báo cáo theo vùng được công bố | D thấp bất thường nhưng chưa được giải thích |\n\n## Đánh đổi\n\nĐo theo từng vùng giúp tìm vấn đề nhanh hơn nhưng tăng số series và yêu cầu quản lý đường cơ sở. Với nhiều triệu khóa, không tạo một metric cho mọi khóa; thu thập nhóm quan trọng, phân vị hoặc bảng chẩn đoán riêng. Nếu mục tiêu là biết một vùng hoàn toàn ngừng gửi, Flow Interruption Detector thường đơn giản hơn. Nếu mục tiêu là backlog của consumer, Lag Detector đo trực tiếp hơn. Skew Detector là tín hiệu để đặt câu hỏi, không phải quy tắc tự động loại dữ liệu hay bằng chứng đầy đủ rằng job đã sai. Hành động sửa partition phải dựa trên số liệu xử lý và kiểm tra tính đúng của kết quả.',
            '## A normal total can hide an abnormal distribution\n\nIn a fictional run on 15 November 2026, `orders_hourly` receives orders from four regions. During the equivalent hour on previous Sundays, each region normally contributes 25,000 rows, producing a total of 100,000. Today\'s 09:00–10:00 window contains A=40,000, B=25,000, C=25,000 and D=10,000. The total remains 100,000. A total-only volume alert therefore misses a 60% decline in region D. Separately, the Spark stage processing these orders has one task reading 900 MB of shuffle data against a median of 100 MB. These are both distribution anomalies, but they need different diagnostic evidence.\n\n## Choose a comparison population\n\nFor volume monitoring, group counts by region and business hour, then compare each group against its matching historical expectation. In this example the baseline is 25,000 rows per region and the operating rule flags absolute relative deviations greater than 30%. Region A is 60% above baseline and D is 60% below; the other two are unchanged. The threshold is an illustrative policy rather than proof of incomplete data. An actual increase in orders can explain A, while delayed arrival or a source failure might explain D. An operator needs the source\'s expected population or a reconciliation to distinguish those possibilities.\n\n::fig obs-skew-distribution\n\nThe arithmetic can be checked independently once all four counts are available:\n\n```python\nbaseline = 25000\nobserved = {"A": 40000, "B": 25000, "C": 25000, "D": 10000}\nflagged = [r for r, n in observed.items() if abs(n - baseline) / baseline > 0.30]\nassert flagged == ["A", "D"]\n```\n\nFor execution imbalance, Spark 3.5.6 exposes stage task measurements in its Web UI, including durations, shuffle reads, GC time and spill. Here the largest observed shuffle read is nine times the median. This ratio justifies inspecting the stage, not automatically changing partitioning. A slow task with ordinary input volume may be suffering from GC or network waits; a large input need not have a proportionally long duration. Record counts, bytes and elapsed time capture different dimensions of work. Adding executors or salting keys is a remediation hypothesis, not the definition of the detector.\n\n## Conditions for meaningful comparisons\n\nStore the baseline version, business timezone, hour and required regional membership. Missing telemetry should be represented as unknown unless independent evidence establishes that the count is zero. A zero baseline makes a relative percentage undefined, so use an absolute rule or an insufficient-history state. Compare windows only after their agreed completion boundary, or explicitly mark a window as still open. Known promotions or seasonal changes may require a revised baseline. Retain the observed counts and completeness evidence so the response can distinguish a genuine business change from an upstream incident.\n\n## A missed anomaly\n\n| Time | State | Consumer view |\n|---|---|---|\n| 09:00 | Four-region window opens | Counts are incomplete |\n| 10:00 | A rises, D falls; total is 100,000 | Total-only alert remains quiet |\n| 10:05 | Regional report is published | Region D appears unusually low |\n\n## Trade-offs\n\nRegional monitoring increases diagnostic precision but creates more series and baseline maintenance. For a dataset with millions of distinct keys, consider a limited set of important groups, distribution summaries, or a separate diagnostic table instead of creating one metric series per key. A Flow Interruption Detector is simpler when the question is whether a region has stopped delivering anything. A Lag Detector is better for measuring a consumer\'s backlog. Skew detection should trigger an investigation, not automatically discard records or declare a failed audit. Any change to the partitioning or execution plan should be justified by measured workload behavior and checked for correctness afterward.',
        ),
        "sources": [
            {
                "title": "Spark 3.5.6 — Web UI",
                "url": "https://spark.apache.org/docs/3.5.6/web-ui.html",
                "note": "Stage task metrics including duration, shuffle read, spill and GC.",
            }
        ],
    },
    {
        "id": P("lag-detector"),
        "kind": "pattern",
        "group": G,
        "title": vi("Lag Detector"),
        "summary": bilingual(
            "Đo khoảng cách giữa tiến độ nguồn và tiến độ consumer.",
            "Measure the distance between source and consumer progress.",
        ),
        "reading": bilingual(
            '## Bài toán: xử lý đều nhưng hàng đợi vẫn dài\n\nTrong ví dụ ngày 15/11/2026, nhóm consumer `delivery-indexer` đọc topic `delivery_events` và ghi vào kho phục vụ truy vấn. Lúc 09:00, hai partition P0 và P1 đều có end offset 10.000. Offset đã commit của P0 là 9.900, của P1 là 7.000. Lúc 09:05, end offset đều là 11.000; offset commit lần lượt là 10.900 và 7.500. P0 giữ khoảng cách 100, P1 tăng từ 3.000 lên 3.500. Worker P1 vẫn đang làm việc, nhưng mỗi năm phút chỉ tiến thêm 500 đơn vị offset trong khi nguồn tiến thêm 1.000.\n\n## Cơ chế: đặt các mốc trên cùng một trục\n\nVới từng partition, lấy end offset trừ offset commit của đúng group. Cả hai biểu diễn vị trí tiếp theo theo quy ước của Kafka, vì vậy không cộng thêm một đơn vị. Theo giả định hai lần đo có cùng isolation level và không có reset, kết quả tổng lúc 09:05 là 3.600; lớn nhất là 3.500. Tổng giúp tính mức tồn đọng chung theo đơn vị offset, còn số lớn nhất và danh tính partition giúp định vị nơi bị kẹt.\n\n::fig obs-lag-offsets\n\nKafka 3.9.2 phân biệt vị trí đọc của consumer với vị trí đã commit dùng để phục hồi. Một consumer có thể đã đọc xa hơn vị trí commit. `endOffsets()` mặc định với `read_uncommitted` trả về high watermark; khi dùng `read_committed`, nó trả về last stable offset. Do đó cần đo mốc cuối tương ứng với isolation level thực tế. Không so hai mốc khác loại rồi kết luận consumer chậm. Khoảng cách offset cũng không nhất thiết là số record nghiệp vụ đang chờ: có thể có khoảng trống offset, bản ghi giao dịch bị bỏ qua hoặc bản ghi đã đọc nhưng chưa commit.\n\nTrong một biến thể của lần đo P1 lúc 09:05, giả sử high watermark là 11.000 nhưng giao dịch còn mở làm last stable offset là 10.000. Nếu group dùng `read_committed`, lag tới mốc ổn định là 10.000 − 7.500 = 2.500; phần chênh giữa hai mốc cuối là 1.000 đơn vị offset. Không gộp phần chênh này vào lag chính. Ví dụ Python sau chỉ tính các giá trị minh họa, không gọi broker.\n\n```python\nend_offsets = {"P0": 11000, "P1": 11000}\ncommitted = {"P0": 10900, "P1": 7500}\nlag = {p: end_offsets[p] - committed[p] for p in committed}\nassert sum(lag.values()) == 3600\n```\n\n## Điều kiện: tiến độ phải có nghĩa với đích\n\nHợp đồng trong ví dụ yêu cầu commit sau khi dữ liệu tương ứng đã được ghi bền vững; đây là giả định thiết kế chứ không phải tính chất tự động của Kafka. Nếu consumer commit trước khi ghi, lag nhỏ không chứng minh đích mới. Ngược lại, commit thưa có thể làm lag theo commit cao ngay cả khi đích đã tiến. Đo thêm mốc ghi đích và tuổi của lần công bố. Khi group chưa có offset commit, không tùy tiện coi bằng 0; cần biết chính sách khởi tạo và biểu diễn trạng thái chưa xác định. Offset reset hoặc thay đổi partition phải được ghi như một sự kiện điều phối, không trộn với tốc độ xử lý bình thường.\n\n## Khi cơ chế sai\n\n| Thời điểm | Trạng thái | Người đọc thấy gì |\n|---|---|---|\n| 09:00 | P0 cách 100, P1 cách 3.000 | P1 chậm hơn |\n| 09:05 | P1 cách 3.500 | Dữ liệu vùng P1 ngày càng cũ |\n| 09:06 | Dashboard chỉ lấy lag P0 | Hệ thống trông ổn định |\n\n## Đánh đổi\n\nNếu P1 bị giới hạn bởi một khóa nóng, thêm consumer không nhất thiết giải quyết được điểm nghẽn. Hãy đo tốc độ đến và tốc độ ghi đích, kiểm tra phân bố tải, sau đó thử thay đổi phù hợp. Tỷ số lag chia cho tốc độ tiêu thụ chỉ là ước lượng thời gian bắt kịp khi giả định về tốc độ và lượng đến đã được nêu rõ. Nếu dữ liệu đến không ngừng, phải tính tốc độ giảm backlog ròng, không chỉ tốc độ xử lý. Khi cần đo thời gian từ sự kiện đến đích hoặc deadline nghiệp vụ, chuyển sang SLA Misses Detector. Hai detector có thể cùng phát cảnh báo, nhưng không thể thay thế nhau.',
            '## A busy consumer can still fall behind\n\nOn 15 November 2026, the fictional consumer group `delivery-indexer` reads `delivery_events` and writes to a serving store. At 09:00, partitions P0 and P1 both have an end offset of 10,000. Their committed offsets are 9,900 and 7,000, respectively. Five minutes later the end offsets are both 11,000, while the committed offsets are 10,900 and 7,500. P0 holds a gap of 100. P1 grows from a gap of 3,000 to 3,500. The second worker remains active, but its committed progress advances by only 500 offset units while the source advances by 1,000 over the same interval.\n\n## Compare like-for-like positions\n\nFor each partition, subtract the group\'s committed offset from the relevant end offset. Both represent next positions in this example, so there is no extra plus one. Assuming consistent isolation semantics and no offset reset, the total gap at 09:05 is 3,600 and the largest partition gap is 3,500. A total is useful for understanding overall pressure; the partition breakdown identifies where progress is falling behind.\n\n::fig obs-lag-offsets\n\nKafka 3.9.2 distinguishes the consumer\'s current read position from its committed recovery position. A process may have fetched records beyond its last commit. The `endOffsets()` API reports the high watermark for the default `read_uncommitted` isolation level and the last stable offset for `read_committed`. Monitoring should match the isolation semantics of the actual consumer. A gap in offset units is not necessarily an exact count of pending business records: there may be gaps in the sequence, transactional records that are not delivered, or records already fetched but not committed. Be explicit about which kind of progress the dashboard reports.\n\nAs a variation on the 09:05 observation, suppose an open transaction makes P1\'s last stable offset 10,000 while its high watermark remains 11,000. For a `read_committed` group, the gap to the stable boundary is 2,500 and the difference between the two end positions is 1,000 offset units. Keep these measurements separate. The following Python example evaluates the original arithmetic without contacting a broker.\n\n```python\nend_offsets = {"P0": 11000, "P1": 11000}\ncommitted = {"P0": 10900, "P1": 7500}\nlag = {p: end_offsets[p] - committed[p] for p in committed}\nassert sum(lag.values()) == 3600\n```\n\n## Commit semantics and missing observations\n\nThe example assumes that the application commits only after the corresponding output has been durably written. Kafka does not impose that external-sink contract automatically. An early commit can make lag appear low despite stale output; infrequent commits can make the committed gap large even when the sink has advanced. Collect an independent output milestone alongside the broker-side metric. When a group has no committed position, represent the observation as unknown until its starting policy is established. Treat offset resets, changed assignments and partition changes as operational events rather than interpreting every discontinuity as ordinary consumption.\n\n## A misleading dashboard\n\n| Time | State | Consumer view |\n|---|---|---|\n| 09:00 | P0 gap 100; P1 gap 3,000 | P1 is behind |\n| 09:05 | P1 gap reaches 3,500 | P1 output ages further |\n| 09:06 | Dashboard monitors P0 only | System appears stable |\n\n## Trade-offs and recovery\n\nIf a hot key dominates P1, increasing the number of consumers may not address the bottleneck. Inspect arrival rates, durable output rates and workload distribution before choosing a remedy. Dividing backlog by a consumption rate yields a catch-up estimate only under stated assumptions. For a continuing stream, the relevant rate is the net decrease in backlog, not consumption alone. If the gap is growing, current capacity cannot catch up under unchanged conditions. Monitor event-to-publication time or a business deadline with an SLA Misses Detector rather than treating an offset count as a number of seconds. The two signals often fire together but answer different questions. A recovery check should confirm that the affected partition\'s progress and the serving store have both returned to their expected operating range.',
        ),
        "sources": [
            {
                "title": "Kafka 3.9.2 — KafkaConsumer API",
                "url": "https://kafka.apache.org/39/javadoc/org/apache/kafka/clients/consumer/KafkaConsumer.html",
                "note": "Position, committed offsets and endOffsets isolation semantics.",
            }
        ],
    },
    {
        "id": P("sla-misses-detector"),
        "kind": "pattern",
        "group": G,
        "title": vi("SLA Misses Detector"),
        "summary": bilingual(
            "Đo việc hoàn thành cam kết thời gian tại đúng ranh giới.",
            "Detect breaches of a defined latency or publication commitment.",
        ),
        "reading": bilingual(
            "## Bài toán: chạy nhanh nhưng giao trễ\n\nNgày 15/11/2026, báo cáo `daily_revenue` trong ví dụ phải được công bố trước hoặc đúng 07:00. Lịch yêu cầu bắt đầu lúc 06:00; đầu vào đã sẵn sàng. Job chờ tài nguyên đến 06:35, xử lý 20 phút rồi mất 10 phút để xác thực và công bố. Mốc cuối là 07:05. Dashboard hiện chỉ đo thời gian xử lý 20 phút, thấp hơn mục tiêu kỹ thuật 30 phút, nên không cảnh báo. Người dùng vẫn nhận báo cáo trễ năm phút. Cam kết công bố và mục tiêu thời gian xử lý là hai điều kiện khác nhau.\n\n## Cơ chế: định nghĩa đồng hồ nghiệp vụ\n\nLưu thời điểm dự kiến, thời điểm bắt đầu thực tế, thời điểm hoàn tất xử lý và thời điểm bản công bố có thể đọc được. Với ví dụ này, thời gian chờ là 35 phút, thời gian xử lý là 20 phút, thời gian xác thực và công bố là 10 phút; tổng từ mốc 06:00 đến 07:05 là 65 phút. SLA được đánh giá tại 07:00 bằng việc tìm bằng chứng công bố đúng ngày và revision yêu cầu. Nếu chưa có bằng chứng thì ghi nhận vi phạm ngay sau deadline, không đợi job kết thúc. Sau khi hoàn tất, giữ cả thời gian thực tế và độ trễ năm phút để phục vụ phân tích.\n\n::fig obs-sla-clock\n\nMột job streaming cũng cần định nghĩa hai mốc. Độ trễ từ lúc nguồn nhận tới lúc đích ghi khác độ trễ từ event time tới lúc đích ghi. Ví dụ một thiết bị lưu sự kiện ở bộ đệm do mất mạng, sau đó mới gửi, có thể làm tăng độ trễ đầu cuối dù công đoạn xử lý nhanh. Cần đo cả hai nếu hai cam kết tồn tại. Nếu báo cáo p95 theo nhiều worker, dùng histogram có bucket tương thích và tổng hợp số quan sát thích hợp trước khi ước lượng phân vị; không lấy trung bình các p95 riêng như thể đó là p95 chung. Histogram vẫn có sai số phụ thuộc độ rộng bucket.\n\n## Điều kiện: deadline và bằng chứng phải độc lập với job\n\nSử dụng múi giờ nghiệp vụ thống nhất, định nghĩa trường hợp ngày nghỉ và dữ liệu được phép công bố muộn. Với Airflow 2.10.5, cơ chế SLA task và `execution_timeout` là hai cấu hình khác nhau: SLA dùng để thông báo, timeout giới hạn thời gian mỗi lần thực thi task. SLA của phiên bản này không kiểm tra task trong run kích hoạt thủ công hoặc theo event; vì vậy không dựa riêng vào nó nếu hợp đồng bao gồm các run đó. Một kiểm tra độc lập theo lịch nghiệp vụ có thể phát hiện cả tình huống scheduler không tạo run.\n\n## Khi cơ chế sai\n\n| Thời điểm | Trạng thái | Người đọc thấy gì |\n|---|---|---|\n| 06:00 | Dữ liệu sẵn sàng, job đang chờ | Chưa có báo cáo mới |\n| 06:55 | Xử lý xong trong 20 phút | Báo cáo chưa công bố |\n| 07:00 | Quá hạn nếu chưa có bản mới | Dashboard chỉ đo xử lý vẫn xanh |\n| 07:05 | Bản công bố xuất hiện | Người dùng nhận trễ năm phút |\n\n## Đánh đổi\n\nCảnh báo quá sớm có thể gây nhiều thông báo, nhưng chỉ cảnh báo sau khi hoàn thành bỏ sót job treo. Tách cảnh báo dự báo nguy cơ trước hạn khỏi sự kiện vi phạm thực tế. Lưu ngày nghiệp vụ, deadline và revision để gộp thông báo trùng, nhưng không xóa lịch sử khi job phục hồi. Nếu cần xác định consumer có bị tụt lại so với nguồn không, dùng Lag Detector. Nếu đầu vào chưa tới, Flow Interruption Detector giúp tìm phạm vi sự cố. Cam kết với người dùng không được thay đổi chỉ để một dashboard có màu xanh.",
            "## Fast execution is not the same as on-time delivery\n\nThe fictional `daily_revenue` report for 15 November 2026 must be published by 07:00. Its scheduled start is 06:00, and the input is already available. Resource contention delays execution until 06:35. Processing lasts twenty minutes, followed by ten minutes of validation and publication. The final report becomes available at 07:05. The existing dashboard reports a twenty-minute execution, comfortably within a thirty-minute engineering target. Consumers nevertheless receive the report five minutes late. A processing-duration target and a publication deadline protect different outcomes.\n\n## Define the clock around the commitment\n\nCapture the scheduled milestone, actual start, processing completion and consumer-visible publication. This run waits thirty-five minutes, computes for twenty minutes, and validates and publishes for ten minutes. Its scheduled-start-to-publication duration is sixty-five minutes. At the contractual boundary, an independent check looks for the required business date and revision. If there is no confirmed publication when the deadline has passed, register a miss without waiting for a terminal job state. Once the report arrives, record the actual publication time and the five-minute overrun. Keeping both the breach and recovery times supports later incident analysis.\n\n::fig obs-sla-clock\n\nStreaming commitments require equally explicit endpoints. Source-receipt-to-destination latency is distinct from event-time-to-destination latency. A disconnected device might buffer an event for several minutes, increasing end-to-end latency even though downstream processing remains fast. Measure both when both commitments exist. To estimate a combined p95 across workers, aggregate compatible histogram observations before calculating the quantile. Averaging individual worker p95 values is not a valid global percentile calculation. A histogram estimate still depends on bucket resolution and on the observed population. Neither method makes events that were never delivered appear in the latency distribution.\n\n## Preconditions: independent deadlines and durable evidence\n\nAgree on a business timezone, holiday rules and any explicitly permitted exceptions. In Airflow 2.10.5, task SLA notification and `execution_timeout` are different controls. The latter limits each execution attempt; it is not the end-to-end business deadline. That version also excludes manually triggered and event-driven runs from task SLA checking. An independent calendar-based publication check can cover obligations that those task mechanisms do not, including a scheduler that never creates the expected run. Evidence must refer to the correct business date and revision; a stale but successful report is not a timely new delivery.\n\n## Failure timeline\n\n| Time | State | Consumer view |\n|---|---|---|\n| 06:00 | Input ready; job waiting | No new report |\n| 06:55 | Processing completed in 20 minutes | Publication still pending |\n| 07:00 | Deadline reached without publication | Processing-only dashboard looks healthy |\n| 07:05 | Report published | Five minutes late |\n\n## Trade-offs\n\nA prediction that a job may miss its deadline can be useful but is not itself a confirmed breach. Keep forecast warnings separate from actual misses. Waiting for completion before alerting conceals hanging jobs; firing every minute creates noise. Deduplicate notifications by business obligation and deadline while retaining the incident's history after recovery. A Lag Detector answers whether consumers are keeping pace with their source. A Flow Interruption Detector can reveal missing input or output progress. Those signals assist diagnosis, but they do not replace an explicit deadline check. The consumer contract should remain the reference point even when internal metrics are easier to collect.",
        ),
        "sources": [
            {
                "title": "Airflow 2.10.5 — Tasks",
                "url": "https://airflow.apache.org/docs/apache-airflow/2.10.5/core-concepts/tasks.html",
                "note": "Task SLA semantics, execution timeout and exceptions to SLA checking.",
            },
            {
                "title": "Prometheus — Histograms and summaries",
                "url": "https://prometheus.io/docs/practices/histograms/",
                "note": "Histogram aggregation and quantile estimation limitations.",
            },
        ],
    },
    {
        "id": P("dataset-tracker"),
        "kind": "pattern",
        "group": G,
        "title": vi("Dataset Tracker"),
        "summary": bilingual(
            "Theo dõi quan hệ giữa dataset qua job và run.",
            "Track dataset dependencies through jobs and runs.",
        ),
        "reading": bilingual(
            "## Bài toán: lỗi upstream nhưng không biết hỏi ai\n\nTrong ví dụ ngày 15/11/2026, `gold.delivery_summary` phục vụ ba dashboard vận hành. Nó đọc `silver.orders` và `silver.shipments`; `silver.orders` được tạo từ `raw.orders_cdc`, còn `silver.shipments` nhận từ một API qua job riêng. Bản công bố revision 42 lúc 08:00 chứa thời điểm giao sai. Nhóm BI biết bảng gold nhưng không biết nhóm nào tạo dữ liệu gốc. Họ tìm trong sơ đồ điều phối của mình, nơi chỉ có tên task nội bộ, và mất thêm thời gian vì hai môi trường test và production đều có bảng tên `silver.shipments`.\n\n## Cơ chế: nối các lần biến đổi qua danh tính nhất quán\n\nMỗi job khai báo dataset đọc và dataset ghi, kèm danh tính của lần chạy. Tạo cạnh từ input qua job đến output, không chỉ nối các tên bảng giống nhau. OpenLineage 1.55.0 mô tả Job, Run và Dataset trong object model. Dataset được xác định theo cặp namespace và name; job cũng có namespace và name, còn run có run ID. Một backend có thể kết hợp sự kiện qua nhiều hệ thống để hình thành đồ thị phụ thuộc. Dùng namespace đủ phân biệt môi trường và hệ thống lưu trữ, cùng một quy ước giữa các connector.\n\n::fig obs-dataset-graph\n\nĐồ thị mẫu nối `raw.orders_cdc` qua `normalize_orders` tới `silver.orders`; nhánh khác nối `carrier_api` qua `sync_shipments` tới `silver.shipments`. Hai bảng đi vào `build_summary`, tạo `gold.delivery_summary`. Dashboard là consumer được đăng ký riêng trong catalog của ví dụ; không giả định mọi dashboard tự phát OpenLineage event. Lưu thêm owner và revision dữ liệu hoặc tham chiếu bằng chứng commit theo thiết kế của hệ thống. Khi điều tra revision 42, ưu tiên những lần chạy thực sự góp phần tạo revision đó thay vì chỉ xem DAG hiện tại. Cạnh ở cấp dataset chỉ cho biết quan hệ, chưa chứng minh nguồn nào gây lỗi.\n\n## Điều kiện: phân biệt thiết kế, thực thi và công bố\n\nOpenLineage có sự kiện về thiết kế và runtime. Một quan hệ được khai báo lúc thiết kế không chứng minh rằng lần chạy cụ thể đã đọc dữ liệu. Một run đã bắt đầu có thể thất bại; trạng thái hoàn tất do producer báo cũng không tự tạo giao dịch trong kho đích. Với đầu ra quan trọng, đối chiếu run ID, input revision và output commit đã xác nhận. Event đến muộn hoặc lặp cần được xử lý theo danh tính sự kiện và trạng thái run; không dùng thứ tự nhận mạng làm thứ tự nghiệp vụ. Nếu một script API tùy chỉnh không được instrument, đánh dấu nhánh đó thiếu bằng chứng, không coi nó là nguồn độc lập đã được xác minh.\n\n## Khi cơ chế sai\n\n| Thời điểm | Trạng thái | Người đọc thấy gì |\n|---|---|---|\n| 08:00 | Revision 42 được công bố | Dashboard đọc số liệu sai |\n| 08:10 | Hai bảng test và production bị gộp tên | Danh sách phụ thuộc lẫn môi trường |\n| 08:25 | Script API không phát sự kiện | Đồ thị thiếu nhánh nguồn giao hàng |\n\n## Đánh đổi\n\nTích hợp có sẵn giúp giảm chi phí triển khai nhưng phạm vi thu thập phụ thuộc connector và loại phép biến đổi. Dùng kiểm kê job quan trọng để đo độ bao phủ, không đo bằng số cạnh đơn thuần. Một catalog có thể giữ đồ thị thiết kế song song với lịch sử run, giới hạn thời gian lưu theo yêu cầu điều tra. Nếu người dùng hỏi cột nào ảnh hưởng `delivered_at` hoặc bản ghi nào tạo ra một kết quả cụ thể, Dataset Tracker chưa đủ; dùng Fine-Grained Tracker. Truy vết hỗ trợ khoanh vùng và tìm chủ sở hữu, không thay thế kiểm tra chất lượng hay xác minh nguyên nhân.",
            "## An upstream incident without an obvious owner\n\nIn a fictional delivery platform on 15 November 2026, `gold.delivery_summary` supplies three operational dashboards. It reads `silver.orders` and `silver.shipments`. The first silver table is derived from `raw.orders_cdc`; the second is populated from a carrier API by a separate job. Revision 42, published at 08:00, contains incorrect delivery timestamps. The BI team recognizes the gold table but cannot identify the original provider. Its local orchestration diagram contains internal task names, not the external dataset relationships. A further complication is that test and production both contain a table named `silver.shipments`.\n\n## Link transformations through stable identities\n\nEach processing job reports its input and output datasets and the identity of its execution. Build relationships from inputs through a job to outputs instead of connecting matching table names. OpenLineage 1.55.0 defines Job, Run and Dataset objects. Datasets use a namespace and name; jobs likewise have a namespace and name, while a run has a run ID. A lineage backend can assemble observations across jobs and platforms. Choose a namespace convention that distinguishes storage systems and environments, and make producers follow it consistently.\n\n::fig obs-dataset-graph\n\nIn this example, `normalize_orders` connects `raw.orders_cdc` to `silver.orders`. A separate path connects `carrier_api` through `sync_shipments` to `silver.shipments`. Both silver datasets feed `build_summary`, which creates `gold.delivery_summary`. The dashboards are registered consumers in the example catalog, not assumed to emit OpenLineage events automatically. Associate owners and relevant dataset revisions or commit evidence with the relationships. When investigating revision 42, prioritize the executions that contributed to that publication rather than relying only on the current job definition. Dataset lineage narrows the investigation; it does not prove which source caused the incorrect timestamp.\n\n## Separate design, execution and publication\n\nOpenLineage represents both design and runtime information. A declared dependency is not evidence that a particular run actually read that dataset. A started run can fail, and a completion event reported by an integration does not itself perform a storage transaction. Correlate important publications with their run IDs, input revisions and confirmed output commits. An ingestion pipeline for lineage events should tolerate retries and late delivery without letting arrival order overwrite the actual lifecycle. If a custom carrier API script emits no lineage, represent the missing evidence explicitly. An incomplete graph cannot establish that a dataset has no upstream dependencies.\n\n## A failure in the lineage system itself\n\n| Time | State | Consumer view |\n|---|---|---|\n| 08:00 | Revision 42 published | Incorrect dashboard values |\n| 08:10 | Test and production identities merged | Misleading impact graph |\n| 08:25 | Custom API script emits no events | Carrier source is absent from lineage |\n\n## Trade-offs and scope\n\nExisting integrations reduce implementation effort, but their coverage depends on the connector, operation and deployed version. Maintain an inventory of critical jobs and check observed coverage against that inventory rather than celebrating a large edge count. A catalog may retain design relationships separately from historical runs, with retention chosen for investigation needs. If consumers need to know which input fields influence `delivered_at`, or exactly which records contributed to one output, dataset-level evidence is insufficient. Extend it with a Fine-Grained Tracker. The graph makes it easier to identify responsible teams and potential impact; root cause still requires inspecting the relevant data and transformations.",
        ),
        "sources": [
            {
                "title": "OpenLineage 1.55.0 — Object Model",
                "url": "https://openlineage.io/docs/spec/object-model/",
                "note": "Job, Run, Dataset, namespaces and runtime/design events.",
            },
            {
                "title": "OpenLineage 1.55.0 — The Run Cycle",
                "url": "https://openlineage.io/docs/spec/run-cycle/",
                "note": "Run lifecycle events and correlation by run identity.",
            },
        ],
    },
    {
        "id": P("fine-grained-tracker"),
        "kind": "pattern",
        "group": G,
        "title": vi("Fine-Grained Tracker"),
        "summary": bilingual(
            "Truy vết nguồn cột và bằng chứng đóng góp theo dòng.",
            "Trace column dependencies and record-level evidence.",
        ),
        "reading": bilingual(
            "## Bài toán: biết bảng nguồn nhưng chưa biết cột nào tác động\n\nNgày 15/11/2026, `daily_revenue` trong ví dụ công bố revision 42. Bảng được tính từ `order_lines` và `fx_rates`; dòng của cửa hàng S1 ngày 15/11 có `net_revenue=180`. Hai dòng đầu vào L1 và L2 có `amount=100` và `80`, đều dùng `rate=1` và `status=PAID`. Job chỉ lấy dòng PAID rồi cộng `amount * rate`. Nhóm phân tích dự định đổi nghĩa `status`. Đồ thị cấp bảng cho thấy hai nguồn nhưng chưa nói `status` tác động ra sao. Nhóm kiểm toán cũng muốn biết chính xác hai dòng nào góp vào số 180.\n\n## Cơ chế: tách phụ thuộc giá trị và phụ thuộc lựa chọn\n\nCột `net_revenue` phụ thuộc trực tiếp vào `order_lines.amount` và `fx_rates.rate`. Cột `order_lines.status` ảnh hưởng gián tiếp vì điều kiện lọc quyết định dòng nào đi vào tổng. Các khóa join và khóa nhóm cũng có thể ảnh hưởng đến tập dòng hoặc phạm vi tổng hợp. Trong đặc tả column lineage của OpenLineage 1.55.0, quan hệ DIRECT biểu diễn nguồn tạo giá trị, INDIRECT biểu diễn ảnh hưởng không phải nguồn tạo giá trị trực tiếp. Facet có thể khai báo trường input và kiểu transformation. Dùng mô hình này để biểu diễn phụ thuộc, không coi tên kiểu transformation là bằng chứng rằng một connector luôn trích xuất đủ mọi biểu thức.\n\n::fig obs-field-row-lineage\n\nMuốn giải thích dòng 180, cần thêm bằng chứng theo từng bản ghi. Trong thiết kế minh họa, job ghi bảng `revenue_contributions` với khóa output gồm ngày, `store_id`, revision và khóa dòng nguồn; lưu version nguồn và phiên bản quy tắc tính. Bảng có hai quan hệ cho output S1 revision 42: L1 và L2 cùng version tỷ giá đã đọc. Dùng giá trị nguồn tương ứng để tính lại 100 + 80 = 180. Đây là thiết kế ứng dụng, không phải tính năng tự động của column lineage facet. Nếu phép join nhân dòng hoặc phép tổng hợp dùng nhiều nguồn, phải lưu grain của đóng góp đủ để phân biệt các lần xuất hiện; một danh sách ID không có multiplicity có thể không đủ.\n\n## Điều kiện: lineage phải theo đúng revision\n\nGiữ input identity ổn định, lưu phiên bản code hoặc rule và tham chiếu dữ liệu lịch sử có thể phục hồi. Bằng chứng đóng góp phải thuộc cùng lần công bố, hoặc có trạng thái riêng cho biết chưa đối soát xong. Nếu revision 43 sửa tỷ giá, không ghi đè quan hệ revision 42 rồi dùng chúng để giải thích số cũ. Với UDF hoặc script ngoài engine, khai báo những phần đã xác minh và đánh dấu thiếu độ bao phủ nếu chưa biết nguồn cột. Hạn chế quyền xem bằng chứng vì khóa nguồn có thể là dữ liệu nhạy cảm hoặc có thể nối với hệ thống khác.\n\n## Khi cơ chế sai\n\n| Thời điểm | Trạng thái | Người đọc thấy gì |\n|---|---|---|\n| 08:00 | Revision 42 bằng 180 | Hai dòng L1, L2 đóng góp |\n| 09:00 | Đồ thị chỉ ghi `amount` và `rate` | Bỏ sót ảnh hưởng của `status` |\n| 10:00 | Quan hệ bị thay bằng revision 43 | Không giải thích được số 180 cũ |\n\n## Đánh đổi\n\nLineage theo cột gọn hơn bằng chứng theo dòng và phù hợp cho đánh giá tác động schema. Lineage theo dòng có thể rất lớn khi một kết quả tổng hợp nhận hàng triệu đóng góp. Chỉ thu thập chi tiết cho phạm vi có yêu cầu kiểm toán, hoặc giữ manifest và dữ liệu phiên bản đủ để tái dựng theo hợp đồng. Nếu chỉ cần tìm owner và phụ thuộc giữa bảng, Dataset Tracker tiết kiệm hơn. Lineage là bằng chứng hỗ trợ giải thích; nó không chứng minh công thức nghiệp vụ đúng, nên vẫn cần kiểm tra Data Quality.",
            "## A table relationship is not enough to explain a value\n\nOn 15 November 2026, a fictional `daily_revenue` publication has revision 42. It is derived from `order_lines` and `fx_rates`. For store S1 on that business date, the reported `net_revenue` is 180. The two contributing lines L1 and L2 have amounts of 100 and 80, a rate of 1, and status PAID. The job filters paid lines and sums `amount * rate`. Analysts are planning to change the meaning of `status`. The existing dataset graph names both tables but cannot explain how that field affects the result. Auditors also want the identities of the exact records that contributed to 180.\n\n## Model value derivation and selection separately\n\n`net_revenue` is directly derived from `order_lines.amount` and `fx_rates.rate`. `order_lines.status` influences the result indirectly because the filter controls which lines contribute to the total. Join and grouping keys can also affect membership or aggregation scope. The OpenLineage 1.55.0 column lineage specification distinguishes DIRECT derivation from INDIRECT influence and allows input fields and transformation information to be represented. This is a useful vocabulary for expressing dependencies, not a guarantee that every deployed integration can recover every expression. In particular, custom code may require explicit instrumentation or an independently verified declaration.\n\n::fig obs-field-row-lineage\n\nTo explain the particular value 180, the illustrative application also writes `revenue_contributions`. Its identity includes the business date, store, output revision and source contribution identity; it records source versions and the calculation rule version. For S1 in revision 42 there are two contributions, L1 and L2, with the relevant exchange-rate version. Using those versions reproduces 100 + 80 = 180. This is an application design, not a row-provenance feature automatically provided by the column lineage facet. A join that produces multiple occurrences of the same source line may require an additional contribution key or multiplicity. A bare set of source identifiers is not necessarily enough to reconstruct a sum.\n\n## Conditions for reproducible evidence\n\nMaintain stable input identities, a rule or code version and recoverable historical data references. The contribution evidence should correspond to the same publication, or carry an explicit status indicating that reconciliation is incomplete. If revision 43 changes an exchange rate, it must not overwrite the evidence used to explain revision 42. Where a UDF or an external script cannot be analyzed, expose the limits of the observed dependencies rather than presenting an empty graph as proof of independence. Access to row evidence also needs its own policy: stable source identifiers may reveal sensitive information when joined with other systems.\n\n## Failure timeline\n\n| Time | State | Consumer view |\n|---|---|---|\n| 08:00 | Revision 42 reports 180 | L1 and L2 contribute |\n| 09:00 | Graph records only amount and rate | Status influence is missing |\n| 10:00 | Evidence replaced by revision 43 | Historical value cannot be explained |\n\n## Trade-offs\n\nColumn lineage is relatively compact and useful for schema impact analysis. Row-level provenance may be very large when aggregates have millions of contributing records. Collect detailed evidence for the outputs that require it, or retain versioned manifests and source data sufficient for reconstruction under the stated audit contract. If the only requirement is to identify dataset owners and dependencies, a Dataset Tracker is more economical. Fine-grained evidence supports explanation but cannot establish that the business formula is correct. Combine it with data quality checks and restrict access to the evidence itself.",
        ),
        "sources": [
            {
                "title": "OpenLineage 1.55.0 — Column Level Lineage Dataset Facet",
                "url": "https://openlineage.io/docs/spec/facets/dataset-facets/column_lineage_facet/",
                "note": "Input fields and DIRECT/INDIRECT transformation types; column lineage representation.",
            },
            {
                "title": "OpenLineage 1.55.0 — Object Model",
                "url": "https://openlineage.io/docs/spec/object-model/",
                "note": "Job, Run, Dataset, namespaces and runtime/design events.",
            },
        ],
    },
]

QUESTIONS = [
    {
        "id": "sys-obs-flow-boundary",
        "title": vi("Tiến trình khỏe, bảng đứng yên"),
        "kind": "single",
        "node": P("flow-interruption-detector"),
        "level": J,
        "skill": "diagnosis",
        "minutes": 3,
        "objective": vi("Chọn mốc tiến độ phản ánh dữ liệu công bố."),
        "tags": ["pattern:flow-interruption-detector", "tool:prometheus"],
        "prompt": vi(
            "Ngày 15/11/2026, `gps_pings` nhận khoảng 2.400 bản ghi mỗi phút. Lần công bố dữ liệu mới vào `vehicle_positions` cuối cùng là 09:00. Đến 09:08, tiến trình còn hoạt động và số bản ghi nguồn tiếp tục tăng. Trong giờ hoạt động, người dùng cần ít nhất một lô có dữ liệu mới mỗi hai phút. Hệ thống đã có metric sức khỏe tiến trình và chỉ được bổ sung một metric tại đích. Bạn sẽ chọn mốc nào?"
        ),
        "hints": [
            vi("Mục tiêu của người dùng là đọc được dữ liệu mới."),
            vi("Thời điểm thử ghi có thể khác thời điểm ghi thành công."),
        ],
        "options": [
            opt(
                "Thời điểm gần nhất tiến trình đọc một lô có dữ liệu, kết hợp trạng thái khỏe của tiến trình.",
                "Đọc nguồn không chứng minh đích đã tiến.",
            ),
            opt(
                "Thời điểm gần nhất công bố thành công lô có dữ liệu mới, dựa trên bằng chứng ghi bền vững.",
                "Mốc chỉ tiến khi điều kiện người dùng quan tâm thực sự đạt được.",
            ),
            opt(
                "Thời điểm gần nhất bắt đầu một lần ghi lô có dữ liệu, kể cả khi lần ghi đó đang retry.",
                "Mỗi lần thử ghi có thể làm mới metric dù đích chưa có dữ liệu.",
            ),
            opt(
                "Thời điểm gần nhất hoàn tất một vòng xử lý, kể cả vòng không có dữ liệu mới ở đích.",
                "Vòng rỗng không đáp ứng hợp đồng công bố mới.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Tiến trình vẫn khỏe vì nó chưa dừng, nhưng đó không phải là bằng chứng dữ liệu đã đến đích. Mốc công bố chỉ tiến khi một lô mới được ghi thành công theo hợp đồng. Lúc 09:08, tuổi mốc là tám phút, vượt ngưỡng hai phút. So cùng tiến độ nguồn, người trực có thể khoanh vùng nhánh ghi thay vì chỉ kiểm tra tình trạng máy."
        ),
        "tradeoff": vi("Xác minh bằng chứng công bố có thể cần thêm truy vấn metadata."),
        "changes_when": vi("Nếu hợp đồng chấp nhận lô rỗng, cần định nghĩa lại mốc tiến độ."),
        "follow_up": vi("Bạn sẽ kiểm tra độc lập mốc công bố từ kho đích như thế nào?"),
    },
    {
        "id": "sys-obs-flow-missing",
        "title": vi("Metric không còn mẫu"),
        "kind": "single",
        "node": P("flow-interruption-detector"),
        "level": M,
        "skill": "operations",
        "minutes": 5,
        "objective": vi("Phân biệt thiếu telemetry với mất tiến độ thực tế."),
        "tags": ["pattern:flow-interruption-detector", "tool:prometheus"],
        "prompt": vi(
            "Trong sự cố `vehicle_positions` ngày 15/11/2026, mốc công bố cuối là 09:00. Lúc 09:08, exporter cũng ngừng gửi mẫu của dataset này, trong khi các exporter khác vẫn hoạt động. Prometheus đang so tuổi mốc với 120 giây. Người trực cần nhận được cảnh báo khi không có mẫu trong hai phút, nhưng không được kết luận đích chắc chắn ngừng chỉ vì exporter mất kết nối. Bạn sẽ bổ sung quy tắc nào?"
        ),
        "hints": [
            vi("Phép so sánh cần có phần tử metric để đánh giá."),
            vi("Một exporter có thể lỗi độc lập với writer."),
            vi("Cảnh báo cần mô tả đúng bằng chứng đang có."),
        ],
        "options": [
            opt(
                "Điền timestamp hiện tại khi thiếu mẫu, giữ quy tắc tuổi mốc và cảnh báo nếu exporter của hệ thống đồng loạt mất.",
                "Dataset riêng lẻ có thể mất quan sát mà không cảnh báo.",
            ),
            opt(
                "Thêm quy tắc `absent_over_time` theo dataset, phân loại mất công bố và xác nhận bằng chính metric khi exporter trở lại.",
                "Gán kết luận mất công bố trước khi có bằng chứng.",
            ),
            opt(
                "Thêm quy tắc `absent_over_time` theo dataset, phân loại thiếu quan sát và xác minh tiến độ trực tiếp ở kho đích.",
                "Phân biệt được mất telemetry với đích đứng yên.",
            ),
            opt(
                "Điền timestamp bằng 0 khi thiếu mẫu, giữ quy tắc tuổi mốc và phân loại mọi trường hợp thành công bố trễ.",
                "Giá trị giả biến thiếu bằng chứng thành một vi phạm đã xác nhận.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Khi không có series phù hợp, phép so tuổi mốc không tạo ra phần tử cảnh báo cho dataset. Quy tắc kiểm tra thiếu mẫu bổ sung một tín hiệu độc lập. Tuy nhiên, sự vắng mặt của metric có thể bắt nguồn từ exporter hoặc đường thu thập, không nhất thiết từ writer. Kiểm tra metadata của đích sẽ giúp phân biệt công bố đã dừng với tình huống chỉ mất khả năng quan sát."
        ),
        "tradeoff": vi(
            "Thêm trạng thái thiếu quan sát làm runbook phức tạp hơn nhưng tránh quy trách nhiệm nhầm."
        ),
        "changes_when": vi(
            "Nếu có nguồn quan sát độc lập đáng tin cậy, có thể tự động đối chiếu trước khi thông báo."
        ),
        "follow_up": vi("Bạn sẽ xử lý nhãn dataset mới chưa từng xuất metric như thế nào?"),
    },
    {
        "id": "sys-obs-flow-alert-budget",
        "title": vi("Ngân sách thời gian cảnh báo"),
        "kind": "single",
        "node": P("flow-interruption-detector"),
        "level": S,
        "skill": "tradeoff",
        "minutes": 8,
        "objective": vi("Tính độ trễ phát hiện theo tuổi mốc và thời gian duy trì."),
        "tags": ["pattern:flow-interruption-detector", "tool:prometheus"],
        "prompt": vi(
            "Đội vận hành `vehicle_positions` ngày 15/11/2026 chốt rằng tuổi công bố vượt 120 giây phải được phát hiện trong vòng 30 giây tiếp theo. Prometheus đánh giá quy tắc mỗi 15 giây, mẫu metric sẵn có đúng lúc đánh giá và chưa tính thời gian chuyển thông báo. Nguồn GPS hoạt động đều. Đội muốn giảm báo động do thiếu mẫu bằng quy tắc riêng, không được kéo dài ngân sách phát hiện. Bạn chọn cấu hình nào?"
        ),
        "hints": [
            vi("Ngân sách bắt đầu khi tuổi vượt 120 giây."),
            vi("Lần đánh giá đầu có thể đến muộn 15 giây."),
            vi("Thiếu mẫu là một trạng thái khác."),
        ],
        "options": [
            opt(
                "So tuổi mốc với 120 giây và đặt `for: 30s`; dùng quy tắc thiếu mẫu riêng theo phạm vi dataset.",
                "Có thể mất thêm 15 giây để bắt đầu điều kiện rồi mới chờ 30 giây.",
            ),
            opt(
                "So tuổi mốc với 150 giây, bỏ `for`; dùng quy tắc thiếu mẫu riêng theo phạm vi dataset.",
                "Ngưỡng mới cộng thêm 30 giây và còn độ trễ đánh giá.",
            ),
            opt(
                "So tuổi mốc với 120 giây, bỏ `for`; dùng quy tắc thiếu mẫu riêng theo phạm vi dataset.",
                "Lần đánh giá tiếp theo nằm trong ngân sách giả định.",
            ),
            opt(
                "So tuổi mốc với 120 giây và đặt `for: 2m`; dùng quy tắc thiếu mẫu riêng theo phạm vi dataset.",
                "Thời gian duy trì 120 giây vượt ngân sách 30 giây.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Tuổi mốc vượt ngưỡng trước khi Prometheus đánh giá biểu thức. Với chu kỳ 15 giây, độ trễ tới lần đánh giá đầu tối đa khoảng 15 giây theo giả định đề bài. Điều kiện duy trì thêm 30 giây có thể làm tổng vượt 30 giây. Bỏ thời gian duy trì đáp ứng ngân sách phát hiện đã nêu; xử lý thiếu mẫu bằng quy tắc độc lập thay vì kéo dài ngưỡng."
        ),
        "tradeoff": vi("Bỏ `for` làm cảnh báo nhạy hơn với lỗi nhất thời của dữ liệu quan sát."),
        "changes_when": vi(
            "Nếu ngân sách tăng, có thể dùng thời gian duy trì phù hợp với chu kỳ đánh giá."
        ),
        "follow_up": vi(
            "Bạn sẽ cộng thêm độ trễ scrape và chuyển thông báo vào ngân sách thế nào?"
        ),
        "spoken": vi(
            "Tôi sẽ giữ ngưỡng hai phút theo hợp đồng dữ liệu. Tôi không cộng thêm hai phút chờ để giảm nhiễu. Với lịch đánh giá 15 giây, tôi còn phần ngân sách cho các công đoạn khác. Tôi sẽ tách mất metric thành một sự cố quan sát riêng."
        ),
    },
    {
        "id": "sys-obs-skew-regions",
        "title": vi("Tổng đúng, vùng bất thường"),
        "kind": "single",
        "node": P("skew-detector"),
        "level": J,
        "skill": "diagnosis",
        "minutes": 3,
        "objective": vi("Nhận diện biến động trái chiều bị tổng che khuất."),
        "tags": ["pattern:skew-detector", "tool:spark"],
        "prompt": vi(
            "Bảng `orders_hourly` ngày 15/11/2026 nhận dữ liệu từ bốn vùng. Khung 09:00–10:00 của các Chủ nhật trước có baseline 25.000 dòng mỗi vùng. Hôm nay A có 40.000, B và C mỗi vùng 25.000, D có 10.000; tổng vẫn 100.000. Chủ dữ liệu yêu cầu phát hiện sai lệch tương đối tuyệt đối lớn hơn 30% ở từng vùng sau khi cửa sổ hoàn tất. Chưa có bằng chứng thiếu dữ liệu. Bạn chọn phép đánh giá nào?"
        ),
        "hints": [
            vi("Tổng 100.000 không đổi dù hai vùng biến động."),
            vi("Ngưỡng áp dụng theo từng vùng."),
        ],
        "options": [
            opt(
                "So từng vùng với baseline lịch sử và chỉ mở sự cố khi cả bốn vùng cùng vượt ngưỡng.",
                "Điều kiện từng vùng không yêu cầu tất cả cùng bất thường.",
            ),
            opt(
                "So số dòng của mỗi vùng với mức trung bình các vùng hôm nay; coi vùng lớn nhất là baseline mới.",
                "Baseline của hợp đồng là lịch sử từng vùng, không phải vùng lớn nhất.",
            ),
            opt(
                "So từng vùng với baseline cùng giờ; điều tra A và D, giữ B và C bình thường.",
                "A và D lần lượt lệch +60% và -60%.",
            ),
            opt(
                "So tổng hôm nay với tổng lịch sử; chỉ mở sự cố khi cả tổng vượt ngưỡng 30%.",
                "Biến động A và D triệt tiêu nhau ở cấp tổng.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Tổng 100.000 chỉ cho biết tổng thể không thay đổi. A tăng 15.000 còn D giảm 15.000 nên hai biến động triệt tiêu ở mức tổng. So từng vùng với 25.000 cho thấy A và D cùng lệch tuyệt đối 60%, vượt 30%. Điều này chỉ xác định khu vực cần điều tra, chưa chứng minh số đơn của vùng D bị mất hay vùng A có lỗi."
        ),
        "tradeoff": vi("Theo dõi từng vùng làm tăng số metric và chi phí quản lý đường cơ sở."),
        "changes_when": vi(
            "Nếu các vùng có baseline khác nhau, cần giữ baseline riêng thay vì dùng cùng một giá trị."
        ),
        "follow_up": vi("Bạn sẽ kiểm tra manifest nguồn của vùng D như thế nào?"),
    },
    {
        "id": "sys-obs-skew-missing",
        "title": vi("Thiếu số liệu vùng"),
        "kind": "single",
        "node": P("skew-detector"),
        "level": M,
        "skill": "reliability",
        "minutes": 5,
        "objective": vi("Xử lý quan sát thiếu và baseline trước khi xác định skew."),
        "tags": ["pattern:skew-detector", "tool:spark"],
        "prompt": vi(
            "Sau khi `orders_hourly` ngày 15/11/2026 đóng cửa sổ 10:00, A, B và C đã báo lần lượt 40.000, 25.000 và 25.000 dòng. Metric vùng D chưa xuất hiện; bình thường vùng này có 25.000 dòng. Quy tắc chất lượng không cho phép tuyên bố mất dữ liệu nếu chưa kiểm tra manifest. Nhóm vận hành vẫn cần phát hiện lệch của A ngay và ghi nhận rõ độ bao phủ vùng D. Bạn chọn cách đánh giá nào?"
        ),
        "hints": [
            vi("Metric D chưa xuất hiện không phải số đếm 0."),
            vi("A có đủ quan sát để so baseline."),
            vi("Manifest và metric là hai loại bằng chứng."),
        ],
        "options": [
            opt(
                "Ước lượng D từ tổng các vùng lịch sử; tính lệch cả bốn vùng rồi gắn cờ khi tổng vượt 30%.",
                "Giá trị nội suy che trạng thái chưa quan sát và đổi phạm vi quy tắc.",
            ),
            opt(
                "Tính lệch A, B, C theo baseline; đánh dấu D chưa đủ quan sát và kiểm tra manifest vùng D.",
                "Tận dụng bằng chứng sẵn có và không gán số 0 giả.",
            ),
            opt(
                "Đợi đủ bốn metric rồi tính mọi sai lệch, không ghi trạng thái riêng cho vùng chưa báo số liệu.",
                "Che khuất biến động đã quan sát ở A và thiếu độ bao phủ D.",
            ),
            opt(
                "Tính lệch A, B, C theo baseline; gán D bằng 0 và công bố mức thiếu 100% trước khi kiểm tra manifest.",
                "Thiếu metric chưa chứng minh số dòng bằng 0.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "A đã có số đếm thực tế nên có thể đánh giá mức tăng 60% mà không cần đợi D. Trạng thái của D khác: chưa có bằng chứng số đếm, do đó không thể tính phần trăm giảm một cách đáng tin cậy. Ghi nhận thiếu quan sát và đối chiếu manifest giúp điều tra mà không tạo ra số 0 giả. Kết quả vẫn phải chỉ rõ phạm vi ba vùng được đo."
        ),
        "tradeoff": vi("Trạng thái chưa đủ quan sát cần được lưu riêng và có thời hạn xử lý."),
        "changes_when": vi(
            "Nếu manifest xác nhận vùng D thực sự có 0 dòng, có thể tính lệch -100%."
        ),
        "follow_up": vi("Bạn sẽ biểu diễn số vùng đã quan sát và số vùng kỳ vọng ra sao?"),
    },
    {
        "id": "sys-obs-skew-stage",
        "title": vi("Đọc dấu hiệu lệch tải Spark"),
        "kind": "single",
        "node": P("skew-detector"),
        "level": S,
        "skill": "diagnosis",
        "minutes": 8,
        "objective": vi("Phân biệt volume skew và nguyên nhân task chậm."),
        "tags": ["pattern:skew-detector", "tool:spark"],
        "prompt": vi(
            "Job Spark 3.5.6 xử lý `orders_hourly` ngày 15/11/2026 có một task đọc shuffle 900 MB, trung vị các task là 100 MB. Chủ hệ thống cho hai giờ điều tra trước khi thay đổi code, không được đổi kết quả nghiệp vụ hoặc bỏ dòng. Chưa có thống kê thời gian, GC hay spill từng task. Một đồng nghiệp muốn tăng executor ngay vì tổng input vẫn 100.000 dòng. Bạn chọn bước chẩn đoán nào?"
        ),
        "hints": [
            vi("900 MB lớn gấp chín lần trung vị."),
            vi("Task chậm có thể do nhiều loại chi phí."),
            vi("Cần xác minh trước khi đổi layout."),
        ],
        "options": [
            opt(
                "So shuffle read và thời gian task, GC, spill trong stage; đối chiếu khóa phân phối trước khi thử phương án thay đổi.",
                "Tách bằng chứng lệch tải khỏi các nguyên nhân khác.",
            ),
            opt(
                "So số dòng toàn bảng với lịch sử; nếu tổng không đổi thì ưu tiên thay đổi memory trước khi xem phân bố khóa.",
                "Tổng ổn định không loại trừ skew tại shuffle.",
            ),
            opt(
                "So thời gian toàn job giữa các ngày; tăng executor nếu vượt mục tiêu và chỉ phân tích từng task khi vẫn chậm.",
                "Chưa tận dụng được bằng chứng lệch theo task hiện có.",
            ),
            opt(
                "So shuffle read và thời gian task, GC, spill trong stage; nếu tỷ số byte cao thì mặc định tăng executor trước khi phân tích khóa.",
                "Tăng executor chưa chắc chia được tải của task lớn.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Tỷ số chín lần cho thấy phân bố shuffle read bất thường, nhưng chưa đủ để xác định nguyên nhân thời gian chạy. Trang stage cung cấp số byte, thời gian task và các chỉ số liên quan. Đối chiếu chúng với khóa phân phối giúp phân biệt một partition nặng với chờ mạng hoặc áp lực bộ nhớ. Sau đó mới thử thay đổi có thể đo được và kiểm tra kết quả nghiệp vụ."
        ),
        "tradeoff": vi(
            "Chẩn đoán từng task cần thêm thời gian nhưng tránh thay đổi tài nguyên thiếu căn cứ."
        ),
        "changes_when": vi(
            "Nếu nhiều task có byte tương đương nhưng cùng chậm, ưu tiên kiểm tra tài nguyên chung."
        ),
        "follow_up": vi(
            "Bạn sẽ kiểm chứng tác dụng của salting mà không thay đổi tổng doanh thu như thế nào?"
        ),
        "spoken": vi(
            "Tôi sẽ mở stage chứa shuffle trước. Tỷ số chín lần là dấu hiệu đáng xem xét, không phải nguyên nhân đã được chứng minh. Tôi đối chiếu thời gian task, GC, spill và phân bố khóa. Sau đó tôi mới chọn cách chia tải và đo lại kết quả."
        ),
    },
    {
        "id": "sys-obs-lag-partitions",
        "title": vi("Khoảng cách offset theo partition"),
        "kind": "single",
        "node": P("lag-detector"),
        "level": J,
        "skill": "diagnosis",
        "minutes": 3,
        "objective": vi("Tính lag theo đúng mốc next offset và phạm vi group."),
        "tags": ["pattern:lag-detector", "tool:kafka"],
        "prompt": vi(
            "Lúc 09:05 ngày 15/11/2026, `delivery-indexer` đọc `delivery_events` có hai partition P0 và P1. End offset của cả hai là 11.000; offset commit lần lượt là 10.900 và 7.500. Cả hai mốc dùng cùng isolation level và không có reset. Người trực cần báo tổng khoảng cách theo đơn vị offset và partition có khoảng cách lớn nhất, không được diễn giải đó là số giây. Bạn báo cáo kết quả nào?"
        ),
        "hints": [
            vi("Mỗi offset commit là vị trí tiếp theo."),
            vi("Tính riêng từng partition rồi mới tổng hợp."),
        ],
        "options": [
            opt(
                "Báo tổng 3.600 đơn vị offset và P1 có khoảng cách lớn nhất; giữ cả hai giá trị riêng.",
                "P0=100, P1=3.500; tổng bằng 3.600.",
            ),
            opt(
                "Báo tổng 3.500 đơn vị offset và P1 có khoảng cách lớn nhất; bỏ P0 vì nó vẫn tiến đều.",
                "Bỏ 100 đơn vị của P0 khỏi tổng.",
            ),
            opt(
                "Báo tổng 3.602 đơn vị offset và P1 có khoảng cách lớn nhất; cộng một cho mỗi partition.",
                "Cả hai mốc đã là vị trí tiếp theo.",
            ),
            opt(
                "Báo tổng 1.800 đơn vị offset và P1 có khoảng cách lớn nhất; dùng trung bình hai partition.",
                "1.800 là trung bình, không phải tổng.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Với cùng quy ước vị trí tiếp theo, P0 có khoảng cách 11.000 trừ 10.900 bằng 100; P1 có 11.000 trừ 7.500 bằng 3.500. Cộng hai giá trị được 3.600 đơn vị offset. P1 chiếm phần lớn tồn đọng. Khoảng cách này không trực tiếp biểu diễn số giây hay số bản ghi nghiệp vụ chính xác vì có thể có khoảng trống offset và khác biệt giữa đọc với commit."
        ),
        "tradeoff": vi(
            "Tổng hợp toàn group thuận tiện nhưng cần giữ chi tiết từng partition để điều tra."
        ),
        "changes_when": vi(
            "Nếu group chưa có offset commit, cần biểu diễn trạng thái chưa xác định thay vì tự chọn 0."
        ),
        "follow_up": vi("Bạn sẽ bổ sung mốc thời gian nào để đo độ cũ của dữ liệu ở đích?"),
    },
    {
        "id": "sys-obs-lag-commit",
        "title": vi("Commit không phản ánh đích"),
        "kind": "single",
        "node": P("lag-detector"),
        "level": M,
        "skill": "reliability",
        "minutes": 5,
        "objective": vi("Phân biệt progress đọc, progress commit và ghi bền vững."),
        "tags": ["pattern:lag-detector", "tool:kafka"],
        "prompt": vi(
            "Trong `delivery-indexer` ngày 15/11/2026, P1 có end offset 11.000 và commit 7.500 lúc 09:05. Khi điều tra, nhóm phát hiện một bản cập nhật consumer đã chuyển commit sang trước khi ghi đích. Chủ hệ thống vẫn cần giữ metric lag theo group để theo dõi broker, nhưng không được dùng nó làm bằng chứng rằng các vị trí tương ứng đã xuất hiện trong kho phục vụ. Bạn chọn thay đổi giám sát nào?"
        ),
        "hints": [
            vi("Kafka không áp đặt thứ tự commit với sink ngoài."),
            vi("Commit có thể đi trước dữ liệu đọc được."),
            vi("Hai phạm vi tiến độ phục vụ mục đích khác nhau."),
        ],
        "options": [
            opt(
                "Giữ lag theo commit và thêm mốc bắt đầu ghi; dùng mốc bắt đầu ghi để xác định dữ liệu mới nhất ở đích.",
                "Bắt đầu ghi không chứng minh công bố bền vững.",
            ),
            opt(
                "Giữ lag theo commit và thêm mốc ghi đích đã xác nhận; cảnh báo sai lệch giữa hai tiến độ theo phạm vi partition.",
                "Giữ metric broker nhưng xác minh đầu ra độc lập.",
            ),
            opt(
                "Thay lag theo commit bằng lag theo vị trí đọc; dùng vị trí đọc làm bằng chứng rằng kết quả đã xuất hiện ở đích.",
                "Đọc cũng không đảm bảo ghi thành công.",
            ),
            opt(
                "Giữ lag theo commit và coi offset commit là mốc ghi đích; cảnh báo khi lag tăng trong hai lần đo liên tiếp.",
                "Commit sớm làm mốc này không phản ánh đích.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Offset commit cho biết vị trí phục hồi của consumer theo group. Khi ứng dụng commit trước khi ghi, tiến độ đó có thể vượt xa kết quả đã công bố. Vị trí đọc hoặc thời điểm bắt đầu ghi cũng không khắc phục được sự khác biệt này. Giữ metric broker để đo khoảng cách offset và bổ sung bằng chứng ghi thành công ở đích giúp nhận biết tình huống lag nhỏ nhưng dữ liệu vẫn cũ."
        ),
        "tradeoff": vi(
            "Theo dõi mốc đích riêng cần thiết kế mapping giữa phạm vi ghi và partition."
        ),
        "changes_when": vi(
            "Nếu commit luôn diễn ra sau ghi bền vững, hai tín hiệu có thể gần nhau nhưng vẫn cần kiểm tra độ trễ commit."
        ),
        "follow_up": vi("Bạn sẽ xử lý sự cố crash sau ghi nhưng trước commit thế nào?"),
    },
    {
        "id": "sys-obs-lag-isolation",
        "title": vi("So sánh đúng isolation level"),
        "kind": "single",
        "node": P("lag-detector"),
        "level": S,
        "skill": "operations",
        "minutes": 8,
        "objective": vi("Chọn end offset phù hợp với consumer và cam kết đo."),
        "tags": ["pattern:lag-detector", "tool:kafka"],
        "prompt": vi(
            "Trong đợt kiểm tra `delivery-indexer` ngày 15/11/2026, P1 có high watermark 11.000 và last stable offset 10.000 vì một giao dịch còn mở. Group sử dụng `read_committed` và commit 7.500. Dashboard phải báo khoảng cách tới mốc đọc được theo isolation level của consumer, đồng thời người trực vẫn muốn nhìn riêng phần chênh lệch do giao dịch chưa ổn định. Chưa được đổi cấu hình consumer. Bạn chọn cách báo cáo nào?"
        ),
        "hints": [
            vi("Hai loại end offset có nghĩa khác nhau."),
            vi("Consumer dùng `read_committed`."),
            vi("Chênh lệch giao dịch là tín hiệu riêng."),
        ],
        "options": [
            opt(
                "Báo 2.500 đơn vị là lag tới last stable offset; bỏ high watermark khỏi mọi chỉ số giám sát của partition.",
                "Không đáp ứng yêu cầu theo dõi riêng phần giao dịch.",
            ),
            opt(
                "Báo 2.500 đơn vị là lag tới last stable offset; báo 3.500 đơn vị là phần chưa ổn định của giao dịch.",
                "3.500 gồm cả khoảng cách từ commit tới mốc ổn định.",
            ),
            opt(
                "Báo 3.500 đơn vị là lag chính tới high watermark; báo 1.000 đơn vị riêng là phần chưa ổn định của giao dịch.",
                "Mốc chính không khớp isolation level yêu cầu.",
            ),
            opt(
                "Báo 2.500 đơn vị là lag tới last stable offset; báo riêng chênh lệch 1.000 đơn vị tới high watermark.",
                "Đo đúng mốc của consumer và giữ tín hiệu giao dịch riêng.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "Với `read_committed`, end offset theo API là last stable offset. Khoảng cách từ 7.500 đến 10.000 bằng 2.500 đơn vị offset, phù hợp với phạm vi cần đo. Phần 11.000 trừ 10.000 bằng 1.000 đơn vị là chênh lệch giữa hai mốc cuối, không phải số record giao dịch chắc chắn chưa xử lý. Báo riêng hai giá trị tránh quy phần chưa ổn định cho tốc độ consumer."
        ),
        "tradeoff": vi(
            "Theo dõi hai mốc tăng độ phức tạp nhưng giúp phân biệt nguyên nhân tồn đọng."
        ),
        "changes_when": vi(
            "Nếu consumer chuyển sang `read_uncommitted`, mốc lag chính sẽ thay đổi theo cấu hình đó."
        ),
        "follow_up": vi(
            "Bạn sẽ bảo đảm hai lần lấy offset có thời điểm quan sát đủ gần nhau thế nào?"
        ),
        "spoken": vi(
            "Tôi sẽ xác nhận isolation level trước khi tính lag. Group này chỉ đọc theo mốc ổn định nên tôi dùng 10.000 để so với commit. Tôi giữ thêm phần chênh tới high watermark cho việc điều tra giao dịch. Tôi không gọi chênh lệch offset là số bản ghi chính xác."
        ),
    },
    {
        "id": "sys-obs-sla-deadline",
        "title": vi("Thời gian xử lý và thời hạn giao"),
        "kind": "single",
        "node": P("sla-misses-detector"),
        "level": J,
        "skill": "diagnosis",
        "minutes": 3,
        "objective": vi("Phân biệt processing duration với deadline công bố."),
        "tags": ["pattern:sla-misses-detector", "tool:airflow"],
        "prompt": vi(
            "Ngày 15/11/2026, `daily_revenue` phải có bản công bố đúng ngày trước hoặc đúng 07:00. Đầu vào sẵn từ 06:00, job chờ tới 06:35, xử lý đến 06:55 rồi xác thực và công bố lúc 07:05. Mục tiêu kỹ thuật cho thời gian xử lý là 30 phút. Người trực phải báo riêng mục tiêu kỹ thuật và cam kết với người đọc; không tính thời gian chờ vào thời gian xử lý. Bạn ghi nhận trạng thái nào?"
        ),
        "hints": [
            vi("Mốc xử lý và mốc công bố khác nhau."),
            vi("Deadline đã được định nghĩa bằng giờ nghiệp vụ."),
        ],
        "options": [
            opt(
                "Xử lý đạt mục tiêu 20 phút; công bố trễ năm phút vì bản mới xuất hiện lúc 07:05.",
                "Hai điều kiện được đánh giá ở hai ranh giới khác nhau.",
            ),
            opt(
                "Xử lý đạt mục tiêu 30 phút; công bố trễ năm phút vì thời gian xác thực thuộc thời gian xử lý.",
                "Đề quy định xử lý đến 06:55, không bao gồm xác thực.",
            ),
            opt(
                "Xử lý vượt mục tiêu 35 phút; công bố trễ năm phút vì tổng thời gian từ 06:00 là 65 phút.",
                "65 phút là thời gian từ lịch tới công bố, không phải thời gian xử lý.",
            ),
            opt(
                "Xử lý đạt mục tiêu 20 phút; công bố đúng hạn vì job kết thúc xử lý trước 07:00.",
                "Kết thúc xử lý chưa phải công bố.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Job xử lý từ 06:35 đến 06:55 nên thời gian xử lý là 20 phút, đạt mục tiêu 30 phút. Nhưng người đọc chỉ có bản mới lúc 07:05, sau deadline 07:00 năm phút. Mốc bắt đầu dự kiến 06:00 giúp tách 35 phút chờ, 20 phút xử lý và 10 phút xác thực, công bố. Chỉ nhìn thời gian tính toán sẽ không thấy nguyên nhân giao trễ."
        ),
        "tradeoff": vi(
            "Thu thập nhiều mốc tăng lượng metadata nhưng hỗ trợ phân tích nguyên nhân."
        ),
        "changes_when": vi(
            "Nếu hợp đồng chỉ yêu cầu thời gian xử lý, kết quả đánh giá cam kết sẽ khác."
        ),
        "follow_up": vi("Bạn sẽ xử lý ngày nghỉ không có nghĩa vụ công bố như thế nào?"),
    },
    {
        "id": "sys-obs-sla-no-run",
        "title": vi("Scheduler không tạo lần chạy"),
        "kind": "single",
        "node": P("sla-misses-detector"),
        "level": M,
        "skill": "reliability",
        "minutes": 5,
        "objective": vi("Phát hiện nghĩa vụ bị bỏ lỡ ngay cả khi không có task."),
        "tags": ["pattern:sla-misses-detector", "tool:airflow"],
        "prompt": vi(
            "Trong lịch `daily_revenue` ngày 15/11/2026, deadline vẫn là 07:00 và người dùng cần đúng revision của ngày nghiệp vụ. Giả sử scheduler gặp sự cố từ 06:00 và chưa tạo DAG run đến 07:01. Airflow 2.10.5 đang được dùng cho các task; nhóm đã có cảnh báo thời gian thực thi. Yêu cầu bổ sung là phát hiện thiếu bản công bố kể cả khi scheduler không chạy, không cần thay orchestrator. Bạn chọn giải pháp nào?"
        ),
        "hints": [
            vi("Không có task thì không có thời gian thực thi."),
            vi("Lịch nghĩa vụ có thể tồn tại độc lập với lịch run."),
            vi("Cần đúng ngày và revision."),
        ],
        "options": [
            opt(
                "Đặt `execution_timeout` 60 phút cho task cuối, theo dõi trạng thái timeout và đối soát báo cáo sau khi task dừng.",
                "Không có task để timeout khi scheduler không tạo run.",
            ),
            opt(
                "Kiểm tra lịch nghĩa vụ từ tiến trình độc lập, đối chiếu bản công bố đúng ngày và revision sau deadline.",
                "Có thể phát hiện thiếu dữ liệu ngay cả khi DAG không tồn tại.",
            ),
            opt(
                "Đặt task SLA theo lịch DAG và ghi revision khi callback chạy; chỉ đối soát những run đã được scheduler tạo.",
                "Bỏ sót trường hợp không có run theo yêu cầu.",
            ),
            opt(
                "Tạo sensor kiểm tra bản công bố trong chính DAG, đặt thời hạn 07:00 và báo lỗi nếu sensor chưa thấy bản mới.",
                "Sensor cũng không tồn tại khi DAG không được tạo.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Các cơ chế timeout hoặc kiểm tra bên trong DAG đều cần một lần chạy đã tồn tại. Sự cố scheduler làm điều kiện đó không được thỏa mãn. Một tiến trình độc lập có lịch nghĩa vụ và quyền đọc bằng chứng công bố sẽ phát hiện deadline bị bỏ lỡ mà không phụ thuộc vào trạng thái task. Việc kiểm tra đúng revision còn tránh nhầm báo cáo ngày trước với bản mới."
        ),
        "tradeoff": vi("Tiến trình độc lập cần giám sát riêng và quản lý lịch nghiệp vụ."),
        "changes_when": vi(
            "Nếu chỉ có cam kết thời lượng của task đang chạy, timeout có thể đủ cho mục tiêu đó."
        ),
        "follow_up": vi(
            "Bạn sẽ phát hiện trường hợp chính tiến trình kiểm tra deadline bị dừng thế nào?"
        ),
    },
    {
        "id": "sys-obs-sla-histogram",
        "title": vi("Phân vị toàn hệ thống"),
        "kind": "single",
        "node": P("sla-misses-detector"),
        "level": S,
        "skill": "modeling",
        "minutes": 8,
        "objective": vi("Thiết kế p95 toàn hệ thống đúng theo population."),
        "tags": ["pattern:sla-misses-detector", "tool:prometheus"],
        "prompt": vi(
            "Bên cạnh báo cáo `daily_revenue` ngày 15/11/2026, nhóm đo độ trễ từ lúc nguồn nhận đến lúc đích ghi của nhiều worker xử lý dữ liệu phục vụ báo cáo. Hai worker có lưu lượng khác nhau; mỗi worker xuất p95 riêng và histogram classic với cùng bucket. Chủ hệ thống cần p95 chung theo tất cả bản ghi được ghi trong một cửa sổ, chấp nhận sai số bucket nhưng không chấp nhận mỗi worker có trọng số bằng nhau. Bạn chọn phép tổng hợp nào?"
        ),
        "hints": [
            vi("Worker có số bản ghi khác nhau."),
            vi("p95 là phân vị, không phải trung bình."),
            vi("Các histogram có ranh giới bucket giống nhau."),
        ],
        "options": [
            opt(
                "Cộng số quan sát theo từng bucket trong cùng cửa sổ, giữ ranh giới bucket rồi ước lượng p95 chung.",
                "Giữ phân bố tổng hợp và trọng số theo số quan sát.",
            ),
            opt(
                "Lấy p95 lớn nhất giữa các worker trong cửa sổ và dùng làm p95 chung cho mọi bản ghi.",
                "Là chỉ số bảo thủ khác, không phải phân vị toàn population.",
            ),
            opt(
                "Tính trung bình các p95 worker, rồi đối chiếu số bản ghi từng worker để giải thích khác biệt.",
                "Trọng số worker bằng nhau, không tái tạo phân bố chung.",
            ),
            opt(
                "Tính trung bình có trọng số số bản ghi của các p95 worker, giữ cùng cửa sổ rồi dùng làm p95 chung.",
                "Phân vị không cộng tuyến tính, kể cả khi có trọng số.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Phân vị phụ thuộc vào toàn bộ thứ tự của các quan sát. Hai p95 riêng không giữ đủ thông tin để tính p95 của hợp hai tập, kể cả có trọng số số bản ghi. Các histogram cùng bucket cho phép cộng số quan sát trong từng bucket rồi ước lượng phân vị chung. Cần giới hạn cùng cửa sổ và cùng ranh giới đo; sai số còn phụ thuộc độ rộng bucket."
        ),
        "tradeoff": vi("Histogram cần thêm series và có sai số do bucket."),
        "changes_when": vi(
            "Nếu cần phân vị chính xác, phải giữ dữ liệu quan sát hoặc cấu trúc có bảo đảm thích hợp."
        ),
        "follow_up": vi(
            "Bạn sẽ bổ sung tín hiệu gì để các bản ghi không bao giờ được ghi không biến mất khỏi giám sát?"
        ),
        "spoken": vi(
            "Tôi sẽ không lấy trung bình các p95 riêng. Tôi gom số quan sát theo bucket trước rồi mới ước lượng phân vị. Cách này giữ trọng số theo từng bản ghi. Tôi cũng giữ một metric riêng cho dữ liệu chưa được ghi vì histogram chỉ phản ánh các quan sát đã có."
        ),
    },
    {
        "id": "sys-obs-dataset-identity",
        "title": vi("Trùng tên bảng khác môi trường"),
        "kind": "single",
        "node": P("dataset-tracker"),
        "level": J,
        "skill": "governance",
        "minutes": 3,
        "objective": vi("Chọn định danh dataset không gộp nhầm môi trường."),
        "tags": ["pattern:dataset-tracker", "tool:openlineage"],
        "prompt": vi(
            "Khi điều tra revision 42 của `gold.delivery_summary` ngày 15/11/2026, catalog hiện chỉ dùng tên `silver.shipments` để nối các cạnh. Cả môi trường test và production có bảng tên này, cùng schema và cùng loại storage nhưng thuộc hai hệ thống tách biệt. Nhóm BI muốn dùng OpenLineage để nối đồ thị giữa các job, không đổi tên bảng và không coi hai bản sao là một dataset. Bạn chọn quy ước định danh nào?"
        ),
        "hints": [
            vi("Tên bảng hiện không phân biệt hai môi trường."),
            vi("Danh tính cần được các producer dùng nhất quán."),
        ],
        "options": [
            opt(
                "Dùng name là tên bảng, namespace là ID từng run; tạo một dataset mới cho mọi lần thực thi.",
                "Mất danh tính dataset ổn định giữa các run.",
            ),
            opt(
                "Dùng name là tên bảng, namespace là tên loại storage chung cho cả test và production.",
                "Hai dataset vẫn có cùng cặp định danh.",
            ),
            opt(
                "Dùng name là tên bảng, namespace là owner team; dùng cùng owner cho test và production.",
                "Owner có thể giống nhau ở hai môi trường.",
            ),
            opt(
                "Dùng name là tên bảng, namespace phân biệt hệ thống và môi trường; thống nhất quy ước giữa connector.",
                "Cặp namespace và name phân biệt hai dataset.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "OpenLineage xác định dataset bằng namespace và name. Tên bảng giống nhau không đủ để kết luận cùng một đối tượng lưu trữ. Namespace phải phân biệt hai hệ thống trong kịch bản này, nhưng vẫn ổn định qua các run của cùng dataset. Quy ước thống nhất giữa connector giúp ghép các cạnh đúng. ID run nên dùng để truy vết lần thực thi, không thay namespace mỗi lần chạy."
        ),
        "tradeoff": vi(
            "Một quy ước namespace chung đòi hỏi phối hợp nhiều đội và kiểm tra cấu hình."
        ),
        "changes_when": vi(
            "Nếu hai connector thật sự đọc cùng dataset, cần chuẩn hóa namespace để không tạo hai node giả."
        ),
        "follow_up": vi(
            "Bạn sẽ kiểm tra trường hợp cùng dataset được gọi bằng URI và tên catalog khác nhau như thế nào?"
        ),
    },
    {
        "id": "sys-obs-dataset-run",
        "title": vi("Điều tra bản công bố cũ"),
        "kind": "single",
        "node": P("dataset-tracker"),
        "level": M,
        "skill": "diagnosis",
        "minutes": 5,
        "objective": vi("Phân biệt đồ thị hiện tại và bằng chứng lần chạy lịch sử."),
        "tags": ["pattern:dataset-tracker", "tool:openlineage"],
        "prompt": vi(
            "Bản `gold.delivery_summary` revision 42 công bố lúc 08:00 ngày 15/11/2026 có thời điểm giao hàng sai. Đến 10:00, `build_summary` được sửa để đọc thêm bảng mới và đồ thị thiết kế trong catalog đã cập nhật. Nhóm BI cần xác định các nguồn thực sự góp vào bản 08:00; catalog có lưu run ID và tham chiếu commit của output. Không được lấy DAG hiện tại làm bằng chứng cho dữ liệu cũ. Bạn chọn cách điều tra nào?"
        ),
        "hints": [
            vi("Bản 08:00 có revision cụ thể."),
            vi("Đồ thị thiết kế có thể thay đổi sau công bố."),
            vi("Run ID cần đối chiếu với commit."),
        ],
        "options": [
            opt(
                "Đi từ commit revision 42 tới run tương ứng, nhưng thay input bằng tập dataset của đồ thị thiết kế hiện tại.",
                "Giữ đúng run nhưng dùng sai quan hệ đầu vào.",
            ),
            opt(
                "Đi từ tất cả run bắt đầu trước 08:00, ghép các input đã khai báo và bỏ qua tham chiếu commit.",
                "Không xác định được run thực sự tạo revision 42.",
            ),
            opt(
                "Đi từ commit revision 42 tới run tương ứng, truy input revision đã ghi nhận và đánh dấu phần thiếu bằng chứng.",
                "Gắn quan hệ lịch sử với bản công bố cụ thể.",
            ),
            opt(
                "Đi từ đồ thị thiết kế mới nhất, giữ mọi cạnh hiện có và dùng thời điểm 08:00 làm nhãn điều tra.",
                "Cạnh mới chưa chắc tồn tại ở lần tạo revision 42.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Đồ thị hiện tại mô tả thiết kế đã thay đổi lúc 10:00, không tự phản ánh lần công bố trước đó. Tham chiếu commit giúp xác định run tạo revision 42. Từ run đó, truy các input đã ghi nhận và revision tương ứng sẽ thu hẹp phạm vi điều tra. Nếu có nhánh chưa được thu thập lineage, cần thể hiện thiếu bằng chứng thay vì tự điền theo DAG mới."
        ),
        "tradeoff": vi(
            "Lưu lịch sử run và revision tốn thêm dung lượng nhưng cần cho điều tra lịch sử."
        ),
        "changes_when": vi(
            "Nếu mục tiêu chỉ là đánh giá tác động của thay đổi sắp tới, đồ thị thiết kế hiện tại có thể phù hợp."
        ),
        "follow_up": vi(
            "Bạn sẽ xử lý run báo hoàn tất nhưng không tìm thấy commit đích như thế nào?"
        ),
    },
    {
        "id": "sys-obs-dataset-coverage",
        "title": vi("Nhánh không có lineage"),
        "kind": "single",
        "node": P("dataset-tracker"),
        "level": S,
        "skill": "governance",
        "minutes": 8,
        "objective": vi("Thiết kế coverage và xử lý bằng chứng runtime thiếu."),
        "tags": ["pattern:dataset-tracker", "tool:openlineage"],
        "prompt": vi(
            "Trong đồ thị `gold.delivery_summary` ngày 15/11/2026, nhánh từ `raw.orders_cdc` được instrument đầy đủ. Script `sync_shipments` gọi `carrier_api` chưa phát sự kiện runtime, dù đội giao hàng đã đăng ký quan hệ thiết kế. Revision 42 vẫn cần điều tra trong ngày và chưa thể thay script. Chủ catalog yêu cầu không đánh đồng cạnh khai báo với lần đọc đã quan sát, đồng thời không làm biến mất phụ thuộc đã biết. Bạn chọn biểu diễn nào?"
        ),
        "hints": [
            vi("Quan hệ thiết kế đã được khai báo."),
            vi("Chưa có sự kiện thực thi của script."),
            vi("Đồ thị thiếu không chứng minh độc lập."),
        ],
        "options": [
            opt(
                "Giữ cạnh khai báo như runtime dự kiến, gắn timestamp công bố gold cho lần đọc API chưa được quan sát.",
                "Timestamp đầu ra không phải bằng chứng lần đọc API.",
            ),
            opt(
                "Giữ cạnh thiết kế, đánh dấu runtime chưa quan sát và giao owner xác minh revision 42.",
                "Giữ tri thức có sẵn và thể hiện giới hạn bằng chứng.",
            ),
            opt(
                "Giữ cạnh khai báo và gắn trạng thái runtime đã xác nhận nếu run downstream có báo hoàn tất.",
                "Run downstream không chứng minh script đã đọc API.",
            ),
            opt(
                "Bỏ cạnh API khỏi catalog cho đến khi có runtime event, giữ riêng danh sách owner của bảng silver.",
                "Mất phụ thuộc thiết kế đã biết, trái yêu cầu.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Quan hệ thiết kế cung cấp hướng điều tra dù script chưa được instrument. Tuy nhiên, nó không chứng minh lần chạy tạo revision 42 đã đọc API. Giữ cạnh với loại bằng chứng rõ ràng và đánh dấu runtime chưa quan sát đáp ứng cả hai yêu cầu. Chủ sở hữu có thể đối chiếu log hoặc metadata bên ngoài, sau đó mới bổ sung bằng chứng tương ứng mà không làm giả lịch sử."
        ),
        "tradeoff": vi(
            "Catalog phải hỗ trợ trạng thái coverage thay vì chỉ lưu cạnh có hoặc không."
        ),
        "changes_when": vi(
            "Nếu script đã phát sự kiện đầy đủ và liên kết được commit, có thể xác minh quan hệ runtime."
        ),
        "follow_up": vi("Bạn sẽ tính tỷ lệ coverage theo danh sách job quan trọng như thế nào?"),
        "spoken": vi(
            "Tôi giữ quan hệ API vì đó là phụ thuộc đã biết. Nhưng tôi phân biệt nguồn khai báo với bằng chứng thực thi. Với revision 42, tôi sẽ nhờ owner đối chiếu log và phiên bản dữ liệu. Tôi không cho rằng không thấy cạnh nghĩa là không có phụ thuộc."
        ),
    },
    {
        "id": "sys-obs-field-filter",
        "title": vi("Cột lọc không nằm trong phép tính"),
        "kind": "single",
        "node": P("fine-grained-tracker"),
        "level": J,
        "skill": "modeling",
        "minutes": 3,
        "objective": vi("Nhận diện phụ thuộc trực tiếp và gián tiếp."),
        "tags": ["pattern:fine-grained-tracker", "tool:openlineage"],
        "prompt": vi(
            "Bảng `daily_revenue` revision 42 ngày 15/11/2026 tính `net_revenue` bằng tổng `order_lines.amount * fx_rates.rate` của các dòng có `status=PAID`. Hai dòng L1 và L2 đóng góp 100 và 80. Nhóm chuẩn bị thay đổi nghĩa của `status` và muốn ghi lineage theo cột để tìm tác động, không cần lưu thêm ID từng dòng ở bước này. Họ dùng mô hình DIRECT và INDIRECT của OpenLineage. Bạn chọn quan hệ nào?"
        ),
        "hints": [
            vi("Cột trong điều kiện lọc quyết định tập dòng."),
            vi("Cột tạo giá trị khác cột ảnh hưởng gián tiếp."),
        ],
        "options": [
            opt(
                "Ghi amount, rate và status đều là DIRECT vì cả ba đều xuất hiện trong logic tạo bảng.",
                "Status chọn dòng chứ không trực tiếp tạo giá trị tổng.",
            ),
            opt(
                "Ghi amount và rate là INDIRECT, status là DIRECT vì status quyết định dòng nào xuất hiện.",
                "Đảo nghĩa nguồn tạo giá trị và nguồn ảnh hưởng.",
            ),
            opt(
                "Ghi amount và rate là DIRECT, bỏ status vì nó không nằm trong biểu thức nhân và cộng.",
                "Bỏ sót ảnh hưởng của điều kiện lọc.",
            ),
            opt(
                "Ghi amount và rate là DIRECT, status là INDIRECT vì nó quyết định tập dòng đóng góp.",
                "Phân biệt đúng nguồn tạo giá trị và điều kiện lựa chọn.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "Giá trị 180 được tính từ amount và rate nên hai trường đó có quan hệ tạo giá trị trực tiếp. Status không phải toán hạng của phép nhân, nhưng nếu đổi nghĩa PAID thì tập dòng đi vào tổng có thể thay đổi. Vì vậy, nó có ảnh hưởng gián tiếp cần được ghi nhận. Chỉ lưu các trường xuất hiện trong biểu thức SELECT sẽ bỏ sót tác động của điều kiện lọc."
        ),
        "tradeoff": vi(
            "Theo dõi cả phụ thuộc gián tiếp làm đồ thị lớn hơn nhưng giúp phân tích tác động chính xác hơn."
        ),
        "changes_when": vi(
            "Nếu câu hỏi chỉ cần nguồn của một giá trị không có điều kiện lọc, phạm vi quan hệ có thể nhỏ hơn."
        ),
        "follow_up": vi(
            "Bạn sẽ biểu diễn khóa join có ảnh hưởng tới số dòng được chọn như thế nào?"
        ),
    },
    {
        "id": "sys-obs-field-row-evidence",
        "title": vi("Giải thích số 180"),
        "kind": "single",
        "node": P("fine-grained-tracker"),
        "level": M,
        "skill": "reliability",
        "minutes": 5,
        "objective": vi("Xác định dữ liệu cần thiết để tái dựng một output row."),
        "tags": ["pattern:fine-grained-tracker", "tool:openlineage"],
        "prompt": vi(
            "Kiểm toán viên yêu cầu giải thích `net_revenue=180` của cửa hàng S1 trong revision 42 ngày 15/11/2026. Hai dòng L1 và L2 có amount 100 và 80, rate bằng 1. Sau đó revision 43 sửa tỷ giá và bảng nguồn có thể thay đổi. Catalog đã có column lineage. Yêu cầu là tính lại được con số lịch sử, với chính sách cho phép giữ version nguồn và bằng chứng đóng góp. Bạn chọn cách lưu nào?"
        ),
        "hints": [
            vi("Đồ thị cột không chứa danh tính bản ghi cụ thể."),
            vi("Revision 43 có thể khác revision 42."),
            vi("Cần giữ phiên bản của cả dữ liệu và quy tắc."),
        ],
        "options": [
            opt(
                "Giữ L1, L2 và version nguồn, tỷ giá, quy tắc tính theo khóa output S1 và revision 42.",
                "Bảo toàn bằng chứng để tái dựng đúng bản lịch sử.",
            ),
            opt(
                "Giữ đồ thị cột, danh sách L1 và L2 theo revision 42; khi cần tính lại, đọc phiên bản tỷ giá hiện tại.",
                "Tỷ giá hiện tại có thể khác tỷ giá đã dùng.",
            ),
            opt(
                "Giữ tổng 180 và phiên bản code của revision 42; khi kiểm toán, tìm các dòng có status PAID ở nguồn hiện tại.",
                "Không giữ population lịch sử đã góp vào kết quả.",
            ),
            opt(
                "Giữ L1, L2 và version nguồn, tỷ giá, quy tắc tính theo S1; thay thế khi revision 43 được công bố.",
                "Mất quan hệ revision 42 khi có bản mới.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Column lineage mô tả những trường có ảnh hưởng, không xác định hai bản ghi đóng góp vào một dòng cụ thể. Khi dữ liệu nguồn thay đổi, danh tính L1 và L2 cũng chưa đủ nếu không biết version đã dùng. Lưu đóng góp theo khóa output và revision, kèm version nguồn và quy tắc, giúp tái dựng phép tính 100 cộng 80 thay vì vô tình tính theo bản mới."
        ),
        "tradeoff": vi(
            "Giữ version và bằng chứng dòng làm tăng dung lượng và yêu cầu kiểm soát truy cập."
        ),
        "changes_when": vi(
            "Nếu nguồn bất biến và luôn có thể tái dựng, manifest theo revision có thể thay cho lưu giá trị từng dòng."
        ),
        "follow_up": vi(
            "Bạn sẽ kiểm tra trường hợp một dòng nguồn góp nhiều lần do join như thế nào?"
        ),
    },
    {
        "id": "sys-obs-field-multiplicity",
        "title": vi("Một khóa nguồn, nhiều đóng góp"),
        "kind": "single",
        "node": P("fine-grained-tracker"),
        "level": S,
        "skill": "modeling",
        "minutes": 8,
        "objective": vi("Thiết kế grain lineage khi join tạo nhiều occurrence."),
        "tags": ["pattern:fine-grained-tracker", "tool:openlineage"],
        "prompt": vi(
            "Trong kiểm tra `daily_revenue` ngày 15/11/2026, nhóm mở rộng phép đối soát revision 42 để tìm nguyên nhân một join có thể nhân dòng L1. Kết quả cũ của S1 là 180 từ L1=100 và L2=80. Hệ thống cần bằng chứng cho cả trường hợp một line xuất hiện nhiều lần sau join, không được coi ID nguồn duy nhất là số lần đóng góp. Mỗi dòng join có thể được định danh bằng khóa hai phía. Bạn chọn grain lưu quan hệ nào?"
        ),
        "hints": [
            vi("Một ID có thể xuất hiện nhiều lần trong kết quả join."),
            vi("Output revision phải giữ nguyên."),
            vi("Khóa hai phía giúp phân biệt đóng góp."),
        ],
        "options": [
            opt(
                "Một dòng cho mỗi output revision và source line, lưu khóa line và version rồi loại trùng mọi occurrence.",
                "Loại trùng làm mất multiplicity của các lần đóng góp.",
            ),
            opt(
                "Một dòng cho mỗi output revision và source line, giữ số occurrence nhưng bỏ version của nguồn tỷ giá.",
                "Có multiplicity nhưng chưa đủ tái dựng giá trị lịch sử.",
            ),
            opt(
                "Một dòng cho mỗi occurrence với khóa hai phía và version, nhưng chỉ giữ quan hệ của revision mới nhất.",
                "Không thể kiểm toán bản revision 42 sau khi có bản mới.",
            ),
            opt(
                "Một dòng cho mỗi output revision và occurrence đóng góp, giữ khóa hai phía join cùng version nguồn.",
                "Phân biệt được từng đóng góp kể cả line lặp lại.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "Tập ID duy nhất cho biết nguồn nào có tham gia nhưng không thể hiện số lần mỗi nguồn đóng góp. Nếu join làm L1 xuất hiện hai lần, việc loại trùng ID sẽ mất bằng chứng giải thích tổng. Grain theo occurrence và output revision giữ được sự khác biệt đó, đồng thời liên kết version của hai nguồn. Đây là cách lưu bằng chứng kiểm toán, không phải lý do chấp nhận phép join sai."
        ),
        "tradeoff": vi("Grain chi tiết có thể làm bảng đóng góp tăng nhanh theo số dòng join."),
        "changes_when": vi(
            "Nếu cần chỉ phân tích tác động theo cột, không cần lưu occurrence chi tiết."
        ),
        "follow_up": vi(
            "Bạn sẽ xác định khi nào có thể nén bằng chứng thành số lần xuất hiện mà vẫn tái dựng được?"
        ),
        "spoken": vi(
            "Tôi sẽ định nghĩa khóa đóng góp theo từng occurrence của join. Tôi giữ revision đầu ra và phiên bản nguồn để phân biệt lịch sử. Nếu chỉ giữ ID line duy nhất, tôi không giải thích được trường hợp nhân dòng. Sau khi tìm được nguyên nhân, tôi vẫn phải sửa và kiểm tra logic join."
        ),
    },
    {
        "id": "sys-obs-mixed",
        "title": vi("Phân biệt các tín hiệu vận hành"),
        "kind": "multi",
        "node": G,
        "level": M,
        "skill": "diagnosis",
        "minutes": 6,
        "objective": vi("Chọn tín hiệu theo đúng ranh giới và không suy diễn quá mức."),
        "tags": [
            "pattern:flow-interruption-detector",
            "pattern:skew-detector",
            "pattern:lag-detector",
            "pattern:sla-misses-detector",
            "tool:kafka",
            "tool:prometheus",
        ],
        "prompt": vi(
            "Ngày 15/11/2026, nhóm trực thấy `vehicle_positions` dừng công bố từ 09:00 dù GPS vẫn tới; P1 của `delivery_events` có khoảng cách offset tăng từ 3.000 lên 3.500. Báo cáo `daily_revenue` xuất hiện lúc 07:05 thay vì 07:00, dù xử lý chỉ 20 phút. Nhóm đã kiểm tra metric còn đủ mẫu và các mốc offset dùng cùng isolation level. Chưa có bằng chứng xác định nguyên nhân của từng sự cố. Những kết luận nào được hỗ trợ bởi các quan sát trên?"
        ),
        "hints": [
            vi("Mốc công bố và trạng thái process khác nhau."),
            vi("Offset đo khoảng cách vị trí, không phải giây."),
            vi("Deadline không đồng nhất với thời gian tính toán."),
        ],
        "options": [
            opt(
                "Có dấu hiệu gián đoạn tiến độ ở đích GPS dù trạng thái nguồn và tiến trình vẫn bình thường.",
                "Đích không tiến theo hợp đồng.",
            ),
            opt(
                "P1 đang tụt lại theo vị trí commit, cần đối chiếu với tiến độ ghi đích và phân bố tải.",
                "Khoảng cách tăng là bằng chứng tụt lại theo commit.",
            ),
            opt(
                "P1 đang chậm thêm đúng 500 giây; có thể quy nguyên nhân trực tiếp cho một task xử lý skew.",
                "Chênh lệch offset không phải giây và không chứng minh nguyên nhân.",
            ),
            opt(
                "Báo cáo vi phạm deadline năm phút dù thời gian xử lý vẫn nằm trong mục tiêu kỹ thuật.",
                "Hai ranh giới đo khác nhau.",
            ),
            opt(
                "Có thể loại trừ mất dữ liệu từng vùng vì ba hệ thống đều đã từng phát sinh bản ghi trong ngày.",
                "Có tiến độ không chứng minh tính đầy đủ từng vùng.",
            ),
        ],
        "correct": [0, 1, 3],
        "explain": vi(
            "Các quan sát cho biết ba triệu chứng độc lập: đích GPS không có công bố mới, tiến độ commit P1 tụt lại và báo cáo giao muộn. Chúng không xác định nguyên nhân gốc. Khoảng cách offset không đổi trực tiếp thành giây và một lô được công bố không bảo đảm đủ mọi vùng. Tách từng tín hiệu giúp chọn nơi kiểm tra, sau đó mới đối chiếu dữ liệu và lineage để điều tra."
        ),
        "tradeoff": vi(
            "Nhiều tín hiệu giúp khoanh vùng nhưng cần quản lý thông báo để không mở nhiều sự cố cho cùng một nguyên nhân."
        ),
        "changes_when": vi(
            "Nếu hợp đồng cho phép GPS im lặng, cần điều chỉnh điều kiện gián đoạn theo lịch."
        ),
        "follow_up": vi(
            "Bạn sẽ liên kết ba cảnh báo thành một incident nếu phát hiện chúng cùng phụ thuộc một nguồn như thế nào?"
        ),
    },
    {
        "id": "sys-obs-case",
        "title": vi("Thiết kế giám sát hệ thống giao hàng"),
        "kind": "case",
        "node": G,
        "level": S,
        "skill": "tradeoff",
        "minutes": 18,
        "objective": vi(
            "Kết hợp detector và tracker để phát hiện, khoanh vùng và giải thích sự cố."
        ),
        "tags": [
            "pattern:flow-interruption-detector",
            "pattern:skew-detector",
            "pattern:lag-detector",
            "pattern:sla-misses-detector",
            "pattern:dataset-tracker",
            "pattern:fine-grained-tracker",
            "tool:kafka",
            "tool:prometheus",
            "tool:openlineage",
            "tool:airflow",
        ],
        "prompt": vi(
            "Ngày 15/11/2026, bạn phụ trách nền tảng giao hàng có luồng GPS, đơn theo vùng, consumer Kafka và báo cáo doanh thu. Một số tiến trình vẫn khỏe nhưng dữ liệu cũ; nhóm BI không tìm được nguồn của một revision báo cáo. Ban vận hành muốn bổ sung tín hiệu độc lập trong tuần này, giữ nguyên các engine và không biến mọi cảnh báo thành kết luận mất dữ liệu. Thiết kế phải hỗ trợ cả điều tra hiện tại và kiểm toán lịch sử. Bạn sẽ phối hợp các cơ chế như thế nào?"
        ),
        "hints": [
            vi("Định nghĩa đúng ranh giới quan sát trước khi chọn metric."),
            vi("Tiến độ, phân bố và deadline không thay thế nhau."),
            vi("Đồ thị lịch sử cần gắn với bằng chứng công bố."),
        ],
        "requirements": [
            [vi("GPS"), vi("2.400 bản ghi/phút; công bố mới mỗi 2 phút trong giờ hoạt động.")],
            [vi("Đơn hàng"), vi("Bốn vùng; baseline 25.000 mỗi vùng; lệch tuyệt đối >30%.")],
            [vi("Kafka"), vi("P1 read_committed; commit 7.500; LSO 10.000; HW 11.000.")],
            [vi("Báo cáo"), vi("Deadline 07:00; phải phát hiện cả khi không có DAG run.")],
            [vi("Kiểm toán"), vi("Revision 42 cần bằng chứng theo dòng và ảnh hưởng của status.")],
        ],
        "steps": [
            {
                "kind": "single",
                "criterion": vi("Mốc tiến độ"),
                "points": 20,
                "prompt": vi(
                    "Hệ thống giao hàng ngày 15/11/2026 yêu cầu `vehicle_positions` có dữ liệu mới mỗi hai phút trong giờ hoạt động. GPS vẫn nhận 2.400 bản ghi mỗi phút, nhưng writer không tiến sau 09:00. Exporter có thể mất kết nối độc lập; nhóm chỉ được bổ sung một mốc tiến độ đích và một quy tắc thiếu mẫu. Không được cập nhật mốc ở vòng rỗng hoặc khi mới thử ghi. Bạn chọn thiết kế nào?"
                ),
                "options": [
                    opt(
                        "Cập nhật mốc sau mỗi lần ghi được gửi tới đích; cảnh báo tuổi mốc và kiểm tra thiếu mẫu theo dataset.",
                        "Lần thử ghi chưa chứng minh công bố.",
                    ),
                    opt(
                        "Cập nhật mốc sau khi công bố lô mới thành công; cảnh báo tuổi mốc và kiểm tra thiếu mẫu riêng.",
                        "Đo đúng ranh giới và phân biệt thiếu telemetry.",
                    ),
                    opt(
                        "Cập nhật mốc sau khi đọc nguồn thành công; cảnh báo tuổi mốc và kiểm tra thiếu mẫu riêng theo dataset.",
                        "Đọc nguồn không chứng minh đích đã tiến.",
                    ),
                    opt(
                        "Cập nhật mốc sau khi công bố lô mới thành công; coi metric thiếu là timestamp hiện tại để tránh báo động.",
                        "Làm mất tín hiệu thiếu quan sát.",
                    ),
                ],
                "correct": [1],
            },
            {
                "kind": "single",
                "criterion": vi("Phân bố tải"),
                "points": 20,
                "prompt": vi(
                    "Trong giờ 09:00–10:00, `orders_hourly` có tổng 100.000 dòng nhưng các vùng A, B, C, D có 40.000, 25.000, 25.000 và 10.000. Baseline của cùng khung giờ là 25.000 mỗi vùng. Cửa sổ đã đóng và bốn metric đủ mẫu. Chủ nghiệp vụ yêu cầu điều tra vùng lệch tuyệt đối trên 30%, không chặn công bố chỉ vì cảnh báo chưa có bằng chứng mất dữ liệu. Bạn chọn quy tắc nào?"
                ),
                "options": [
                    opt(
                        "So từng vùng với baseline cùng giờ; đánh dấu A và D để điều tra, không tự chặn công bố.",
                        "Đúng phạm vi và ngưỡng, không suy diễn mất dữ liệu.",
                    ),
                    opt(
                        "So từng vùng với baseline cùng giờ; đánh dấu A và D rồi chặn mọi công bố cho đến khi số đếm trở về baseline.",
                        "Vi phạm yêu cầu không chặn chỉ vì cảnh báo.",
                    ),
                    opt(
                        "So tổng với baseline toàn hệ thống; mở điều tra từng vùng khi tổng lệch tuyệt đối trên 30%.",
                        "Tổng không đổi che khuất A và D.",
                    ),
                    opt(
                        "So từng vùng với baseline cùng giờ; chỉ điều tra D vì giảm volume, giữ A bình thường do tăng đơn.",
                        "Ngưỡng tuyệt đối áp dụng cả tăng và giảm.",
                    ),
                ],
                "correct": [0],
            },
            {
                "kind": "single",
                "criterion": vi("Tiến độ consumer"),
                "points": 20,
                "prompt": vi(
                    "Lúc 09:05, P1 của `delivery_events` có high watermark 11.000, last stable offset 10.000 và commit 7.500. Consumer đang dùng `read_committed`. Chủ dịch vụ cần khoảng cách tới mốc đọc ổn định, đồng thời muốn theo dõi tuổi dữ liệu đã công bố độc lập vì commit có thể đi trước ghi đích. Không thay isolation level hoặc cách commit trong đợt triển khai giám sát này. Bạn chọn bộ tín hiệu nào?"
                ),
                "options": [
                    opt(
                        "Báo lag 3.500 đơn vị theo high watermark và tuổi bản công bố dựa trên bằng chứng ghi đích.",
                        "Mốc lag không khớp consumer read_committed.",
                    ),
                    opt(
                        "Báo lag 2.500 đơn vị theo last stable offset và tuổi bản công bố suy từ thời điểm commit.",
                        "Commit không chứng minh đích đã tiến.",
                    ),
                    opt(
                        "Báo lag 2.500 đơn vị theo last stable offset và tuổi bản công bố dựa trên bằng chứng ghi đích.",
                        "Cả hai tín hiệu đáp ứng đúng phạm vi.",
                    ),
                    opt(
                        "Báo lag 1.000 đơn vị theo chênh lệch hai end offset và tuổi bản công bố từ bằng chứng ghi đích.",
                        "Chênh giữa hai mốc cuối không phải lag của group.",
                    ),
                ],
                "correct": [2],
            },
            {
                "kind": "single",
                "criterion": vi("Deadline nghiệp vụ"),
                "points": 20,
                "prompt": vi(
                    "Báo cáo `daily_revenue` phải công bố trước hoặc đúng 07:00 ngày 15/11/2026. Đầu vào đã sẵn lúc 06:00, job bắt đầu 06:35 và xử lý xong 06:55; bản mới được đọc lúc 07:05. Sự cố scheduler cũng có thể làm không có DAG run nào. Chủ hệ thống cần lưu sự kiện vi phạm deadline kể cả khi báo cáo xuất hiện muộn, và không muốn thay Airflow 2.10.5. Bạn chọn cơ chế nào?"
                ),
                "options": [
                    opt(
                        "Dùng timeout 60 phút tính từ lúc task bắt đầu; lưu sự kiện vi phạm nếu timeout xảy ra.",
                        "Không đo deadline và không thấy run chưa tạo.",
                    ),
                    opt(
                        "Kiểm tra lịch độc lập sau deadline, lưu bản ghi vi phạm theo ngày; xóa bản ghi khi báo cáo xuất hiện.",
                        "Xóa lịch sử vi phạm trái yêu cầu.",
                    ),
                    opt(
                        "Kiểm tra thời gian xử lý khi DAG kết thúc, lưu vi phạm nếu xử lý vượt 30 phút và bản công bố chưa có.",
                        "Không phát hiện deadline độc lập hoặc run không tồn tại.",
                    ),
                    opt(
                        "Kiểm tra lịch độc lập sau deadline, xác minh revision ngày nghiệp vụ; lưu vi phạm và mốc khôi phục.",
                        "Phát hiện thiếu run và giữ lịch sử sau phục hồi.",
                    ),
                ],
                "correct": [3],
            },
            {
                "kind": "single",
                "criterion": vi("Truy vết revision"),
                "points": 20,
                "prompt": vi(
                    "Kiểm toán viên yêu cầu vừa xác định nguồn góp vào `daily_revenue` revision 42 của S1 ngày 15/11/2026, vừa đánh giá tác động nếu đổi nghĩa `status`. L1 và L2 đóng góp 100 và 80 qua tỷ giá bằng 1. Revision 43 sẽ sửa tỷ giá; dữ liệu lịch sử và code được phép lưu theo policy. Catalog hỗ trợ quan hệ thiết kế và runtime, nhưng một script có thể thiếu telemetry. Bạn chọn gói bằng chứng nào?"
                ),
                "options": [
                    opt(
                        "Giữ run và commit revision 42, quan hệ cột amount/rate và status, đóng góp L1/L2 kèm version nguồn.",
                        "Bao phủ quan hệ giá trị, điều kiện lọc và bản công bố cụ thể.",
                    ),
                    opt(
                        "Giữ run và commit revision 42, quan hệ cột amount/rate, đóng góp L1/L2 kèm version nguồn.",
                        "Thiếu ảnh hưởng của status tới tập đóng góp.",
                    ),
                    opt(
                        "Giữ run và commit revision 42, quan hệ cột amount/rate/status, đóng góp L1/L2 đọc từ version nguồn mới nhất.",
                        "Không bảo toàn dữ liệu lịch sử.",
                    ),
                    opt(
                        "Giữ đồ thị thiết kế hiện tại, quan hệ cột amount/rate/status và đóng góp L1/L2 kèm version nguồn.",
                        "Thiếu tương quan run và commit của revision 42.",
                    ),
                ],
                "correct": [0],
            },
        ],
        "explain": vi(
            "Thiết kế phải có mốc công bố GPS, phân bố đơn theo vùng, lag theo đúng isolation level và lịch kiểm tra deadline độc lập. Mỗi tín hiệu chỉ hỗ trợ kết luận trong phạm vi đã đo, không tự chứng minh nguyên nhân. Để giải thích kết quả lịch sử, cần gắn commit với run và revision, ghi cả phụ thuộc trực tiếp lẫn gián tiếp cùng bằng chứng đóng góp theo dòng. Các phần phối hợp nhưng không thay thế nhau."
        ),
        "tradeoff": vi(
            "Thu thập bằng chứng nhiều tầng tăng chi phí lưu trữ và vận hành; ưu tiên phạm vi có cam kết hoặc nhu cầu kiểm toán rõ."
        ),
        "changes_when": vi(
            "Nếu nguồn không có kỳ vọng liên tục hoặc không cần kiểm toán theo dòng, có thể giảm tần suất và độ chi tiết phù hợp."
        ),
        "follow_up": vi(
            "Bạn sẽ thiết kế runbook để tránh mở năm incident cho cùng một sự cố upstream như thế nào?"
        ),
    },
]

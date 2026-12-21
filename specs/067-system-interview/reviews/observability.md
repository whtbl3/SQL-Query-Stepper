# Review: Observability family

**Status: not published.** Content written outside the repo from `../authoring-prompt.md`
(commit da24035), integrated locally for the owner's review. The author's own score is 3.84/5
(3.8438), below the 4.2 gate, with conceptual accuracy 4 (gate: 5). Nothing here is PASS.

## Integration notes (in the repo, 2026-12-04)

- Content: `scripts/system_content_observability.py`, added to `FAMILY_MODULES`. Built on the
  first run with no edits (78 nodes, 223 questions in total). 6 patterns in 3 subgroups,
  20 questions (18 single, 1 multi with 5 options, 1 case with 5 steps of 4 options).
- No edits to the content; the case had no top-level `options` / `correct`. Ruff reformatted
  quotes and the one-line lists only.
- 6 figures built in `readingFigures.tsx` from the spec, checked at 1440px in vi and en.
  Simplified from the spec: tables instead of drawn timelines and bars; `obs-dataset-graph` is
  three stage rows (orders branch, carrier branch, summary) with the undeclared-runtime carrier
  job flagged, and the test namespace as a note line.

## Integrator's notes for the owner (not part of the author's self-review)

- Correct answers sit at A/B/C/D 5/5/4/4 (+ multi [0, 1, 3]). Every question has
  `changes_when` and `follow_up`; `spoken` on the 6 Senior questions only (the case has none);
  no `pitfalls`.
- The case is 18 minutes (other families' cases are 25).
- The file was written as a few very long lines (readings on one line each); ruff expanded the
  lists but the reading strings stay as single long literals. They render normally.
- I opened all 10 source URLs (all 200). Checked against the pages: Airflow 2.10.5 "Manually-
  triggered tasks and tasks in event-driven DAGs will not be checked for an SLA miss"; Kafka
  3.9 javadoc: for `read_committed` the end offset is the first offset of an open transaction,
  the Last Stable Offset; OpenLineage dataset identity is namespace plus name, column lineage
  has DIRECT / INDIRECT transformation types; Prometheus `absent_over_time` returns 1 when the
  range has no samples, rules without `for` fire on first evaluation, and summaries' quantiles
  "cannot be aggregated" while histograms can; Spark 3.5.6 Web UI shows task GC time and
  shuffle spill. Other claims (`time()` as evaluation timestamp, `endOffsets()` high watermark
  under `read_uncommitted`, OpenLineage run cycle) match what I know; I did not reread those.
- Still open, for you to decide: questions are Vietnamese only (as in every family).

---

# Observability — Self-review (Spec 067)

**self-review, chờ owner review** — 2026-12-04.

## A. Phạm vi và nguồn gốc

Đã đối chiếu Chapter 10 (tr. 305–329) và bảng tóm tắt tr. 338 của *Data Engineering Design Patterns*, Bartosz Konieczny, O’Reilly 2025, trong bản sách người dùng cung cấp ở Library. Ba subgroup bám theo chương: Data Detectors, Time Detectors, Data Lineage. Tất cả các bảng, mốc giờ, con số, quy tắc SLA và kịch bản trong bài đều do Chalkline xây dựng, không phải sự cố có thật hay benchmark. Bài SLA mở rộng từ thời gian xử lý sang deadline công bố theo hợp đồng minh họa. Dataset Tracker phân biệt đồ thị thiết kế và runtime; Fine-Grained Tracker bao gồm cả column và row lineage, nhưng không gán hỗ trợ row lineage tự động cho OpenLineage.

Nguồn dưới đây là các URL chính thức đã mở trong phiên. Tài liệu Prometheus là nhánh `latest`; OpenLineage hiển thị 1.55.0 tại thời điểm đọc nhưng đường dẫn không pin phiên bản. Không suy diễn hành vi của các bản triển khai khác.

| Mã | Nguồn đã mở | Phạm vi |
|---|---|---|
| prom | [Prometheus — Query functions](https://prometheus.io/docs/prometheus/latest/querying/functions/) | time(), absent_over_time() and counter rate semantics. |
| alert | [Prometheus — Alerting rules](https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/) | Evaluation and optional for duration; pending versus firing. |
| spark | [Spark 3.5.6 — Web UI](https://spark.apache.org/docs/3.5.6/web-ui.html) | Stage task metrics including duration, shuffle read, spill and GC. |
| kafka | [Kafka 3.9.2 — KafkaConsumer API](https://kafka.apache.org/39/javadoc/org/apache/kafka/clients/consumer/KafkaConsumer.html) | Position, committed offsets and endOffsets isolation semantics. |
| airflow | [Airflow 2.10.5 — Tasks](https://airflow.apache.org/docs/apache-airflow/2.10.5/core-concepts/tasks.html) | Task SLA semantics, execution timeout and exceptions to SLA checking. |
| hist | [Prometheus — Histograms and summaries](https://prometheus.io/docs/practices/histograms/) | Histogram aggregation and quantile estimation limitations. |
| obj | [OpenLineage 1.55.0 — Object Model](https://openlineage.io/docs/spec/object-model/) | Job, Run, Dataset, namespaces and runtime/design events. |
| cycle | [OpenLineage 1.55.0 — The Run Cycle](https://openlineage.io/docs/spec/run-cycle/) | Run lifecycle events and correlation by run identity. |
| col | [OpenLineage 1.55.0 — Column Level Lineage Dataset Facet](https://openlineage.io/docs/spec/facets/dataset-facets/column_lineage_facet/) | Input fields and DIRECT/INDIRECT transformation types; column lineage representation. |
| prombasics | [Prometheus — Querying basics](https://prometheus.io/docs/prometheus/latest/querying/basics/) | Instant selectors, evaluation timestamps and staleness. |

## B. Accuracy matrix

Verified = đối chiếu nội dung tài liệu đã mở, không đồng nghĩa đã chạy hệ thống. Các dòng Suy luận là thiết kế hoặc hệ quả logic, không gán là guarantee của công cụ.

| Pattern / khẳng định | Nguồn / bằng chứng | Trạng thái |
|---|---|---|
| Flow — `time()` dùng thời điểm đánh giá và đơn vị giây Unix. | prom, mục time() | Verified |
| Flow — biểu thức so tuổi mốc không tạo alert element nếu selector không có series; selector chịu quy tắc staleness/lookback. | prombasics; prom; alert | Verified |
| Flow — `absent_over_time` phát hiện thiếu mẫu trong khoảng; selector ví dụ giả định một series có thẩm quyền. | prom, mục absent_over_time() | Verified |
| Flow — `for` yêu cầu điều kiện tiếp tục active qua evaluation; không có `for` thì không chờ thêm. | alert | Verified |
| Flow — cadence 15 giây, không tính scrape/notification, cấu hình không for đạt ngân sách 30 giây. | alert + mô hình thời gian đề bài | Suy luận, đã nói rõ trong bài |
| Flow — mốc công bố 09:00, nguồn 2.400/phút, kỳ vọng 120 giây; 09:08 tuổi 480 giây. | Kịch bản gốc; phép tính Python | Minh họa |
| Flow — mất telemetry không đồng nghĩa đích dừng, lô mới không đồng nghĩa đầy đủ. | Ranh giới quan sát theo hợp đồng minh họa | Suy luận, đã nói rõ trong bài |
| Skew — Spark 3.5.6 stage detail có duration, shuffle bytes, GC và spill. | spark, Stage detail | Verified |
| Skew — baseline theo vùng 25.000; A +60%, D −60%, tổng 100.000; shuffle 900/100=9. | Kịch bản và snippet Python | Minh họa |
| Skew — thiếu metric không phải zero; baseline zero không có tỷ lệ tương đối xác định; anomaly chưa chứng minh thiếu dữ liệu. | Định nghĩa phép đo và số học | Suy luận, đã nói rõ trong bài |
| Skew — task chậm có thể do GC, network wait hoặc input lớn; không mặc định salting/tăng executor là giải pháp. | spark, Stage detail + suy luận chẩn đoán | Suy luận, đã nói rõ trong bài |
| Lag — consumer position khác committed position; committed offset theo quy ước next record. | kafka, Offsets and Consumer Position; commitSync(Map) | Verified |
| Lag — endOffsets mặc định read_uncommitted dùng high watermark, read_committed dùng LSO. | kafka, endOffsets(Collection) | Verified |
| Lag — transaction markers và aborted records tạo gaps; offset distance không nhất thiết bằng số record nghiệp vụ. | kafka, Reading Transactional Messages | Verified |
| Lag — commit không tự chứng minh ghi sink bên ngoài; cần mốc output. | kafka, Manual Offset Control + giả định ứng dụng | Suy luận, đã nói rõ trong bài |
| Lag — P0=100, P1=3500, tổng 3600; biến thể LSO=10000 cho lag 2500, chênh HW/LSO=1000. | Kịch bản, phép tính Python | Minh họa |
| Lag — backlog chỉ giảm nếu tiến độ xử lý ròng vượt tiến độ đến; không ước lượng ETA bằng offset/giây tiêu thụ khi nguồn còn tăng. | Suy luận từ cân bằng tiến độ | Suy luận, đã nói rõ trong bài |
| SLA — Airflow 2.10.5 task SLA tương đối với Dag Run start, không hủy task chỉ vì SLA miss; execution_timeout giới hạn lần thực thi; manual/event-driven tasks không được kiểm tra SLA. | airflow, Timeouts và SLAs | Verified |
| SLA — 35 phút chờ, 20 phút xử lý, 10 phút xác thực/công bố, deadline 07:00 và công bố 07:05. | Kịch bản, phép tính Python | Minh họa |
| SLA — deadline độc lập có thể thấy nghĩa vụ bị bỏ lỡ khi không có run; detector cũng cần được giám sát. | Thiết kế ứng dụng, không phải guarantee scheduler | Suy luận, đã nói rõ trong bài |
| SLA — classic histogram có bucket tương thích có thể tổng hợp trước khi ước lượng quantile; p95 riêng không thể lấy trung bình để ra p95 chung. | hist, Aggregation | Verified |
| SLA — phân biệt event-to-output và receipt-to-output; các event không xuất hiện ở output không nằm trong tập đo latency thành công. | Định nghĩa phép đo | Suy luận, đã nói rõ trong bài |
| Dataset — OpenLineage Job và Dataset định danh bằng namespace/name, Run có runId; static và runtime event có ngữ nghĩa khác. | obj, Event Payload Structure; cycle | Verified |
| Dataset — sự kiện do producer báo không tạo transaction tại storage; kiểm tra liên kết run/commit/revision, phân biệt khai báo với quan sát. | obj, cycle + đề xuất lưu evidence | Suy luận, đã nói rõ trong bài |
| Dataset — revision 42 và các cạnh trong hệ thống giao hàng là ví dụ; dashboard registration và owner mapping là thiết kế riêng. | Kịch bản gốc | Minh họa |
| Dataset — khả năng connector tự nhận biết các job cụ thể trong stack Chalkline. | Không có môi trường hoặc phiên bản connector thực tế; không khẳng định coverage tự động trong bài. | Chưa kiểm chứng |
| Fine-Grained — DIRECT và INDIRECT phân biệt tạo giá trị với ảnh hưởng; facet biểu diễn inputFields và transformation. | col, Transformation Types | Verified |
| Fine-Grained — L1 100 + L2 80 = 180; nhân L1 thêm một lần thành 280 trong biến thể kiểm tra. | Mô hình đóng góp Python | Minh họa |
| Fine-Grained — column lineage không tự chứa evidence từng occurrence; lưu revision, version, rule và khóa hai phía để tái dựng có điều kiện. | col + thiết kế bảng đóng góp riêng | Suy luận, đã nói rõ trong bài |
| Fine-Grained — phạm vi extraction UDF hoặc custom script, row-level storage và retention trên repo thực tế. | Chưa có tích hợp hoặc thử nghiệm; bài nêu giới hạn. | Chưa kiểm chứng |
| Tất cả — triển khai Prometheus rules, runtime Kafka/Airflow/Spark, ingestion OpenLineage và renderer Chalkline. | Không chạy các engine hoặc build thật trong phiên. | Chưa kiểm chứng |

## C. Competency objectives và chất lượng phương án

| ID | Level / skill | Competency objective | Đáp án | Prompt / Explain (từ) |
|---|---|---|---|---|
| `sys-obs-flow-boundary` | J / diagnosis | Chọn mốc tiến độ phản ánh dữ liệu công bố. | B | 78 / 68 |
| `sys-obs-flow-missing` | M / operations | Phân biệt thiếu telemetry với mất tiến độ thực tế. | C | 74 / 76 |
| `sys-obs-flow-alert-budget` | S / tradeoff | Tính độ trễ phát hiện theo tuổi mốc và thời gian duy trì. | C | 78 / 74 |
| `sys-obs-skew-regions` | J / diagnosis | Nhận diện biến động trái chiều bị tổng che khuất. | C | 78 / 68 |
| `sys-obs-skew-missing` | M / reliability | Xử lý quan sát thiếu và baseline trước khi xác định skew. | B | 78 / 75 |
| `sys-obs-skew-stage` | S / diagnosis | Phân biệt volume skew và nguyên nhân task chậm. | A | 75 / 76 |
| `sys-obs-lag-partitions` | J / diagnosis | Tính lag theo đúng mốc next offset và phạm vi group. | A | 71 / 71 |
| `sys-obs-lag-commit` | M / reliability | Phân biệt progress đọc, progress commit và ghi bền vững. | B | 75 / 79 |
| `sys-obs-lag-isolation` | S / operations | Chọn end offset phù hợp với consumer và cam kết đo. | D | 73 / 69 |
| `sys-obs-sla-deadline` | J / diagnosis | Phân biệt processing duration với deadline công bố. | A | 78 / 69 |
| `sys-obs-sla-no-run` | M / reliability | Phát hiện nghĩa vụ bị bỏ lỡ ngay cả khi không có task. | B | 77 / 75 |
| `sys-obs-sla-histogram` | S / modeling | Thiết kế p95 toàn hệ thống đúng theo population. | A | 87 / 74 |
| `sys-obs-dataset-identity` | J / governance | Chọn định danh dataset không gộp nhầm môi trường. | D | 74 / 71 |
| `sys-obs-dataset-run` | M / diagnosis | Phân biệt đồ thị hiện tại và bằng chứng lần chạy lịch sử. | C | 79 / 73 |
| `sys-obs-dataset-coverage` | S / governance | Thiết kế coverage và xử lý bằng chứng runtime thiếu. | B | 77 / 76 |
| `sys-obs-field-filter` | J / modeling | Nhận diện phụ thuộc trực tiếp và gián tiếp. | D | 70 / 75 |
| `sys-obs-field-row-evidence` | M / reliability | Xác định dữ liệu cần thiết để tái dựng một output row. | A | 77 / 72 |
| `sys-obs-field-multiplicity` | S / modeling | Thiết kế grain lineage khi join tạo nhiều occurrence. | D | 84 / 77 |
| `sys-obs-mixed` | M / diagnosis | Chọn tín hiệu theo đúng ranh giới và không suy diễn quá mức. | A / B / D | 83 / 77 |
| `sys-obs-case` | S / tradeoff | Kết hợp detector và tracker để phát hiện, khoanh vùng và giải thích sự cố. | B · A · C · D · A | 97 / 83 |

### Distractor gần đúng và điểm yếu

| ID | Phương án gần đúng nhất: điều kiện còn sai |
|---|---|
| `sys-obs-flow-boundary` | Dùng mốc bắt đầu ghi có thể theo dõi writer nhưng chưa có xác nhận commit. |
| `sys-obs-flow-missing` | Dùng absent_over_time đúng nhưng gọi ngay đó là mất công bố. |
| `sys-obs-flow-alert-budget` | Giữ đúng ngưỡng và thêm for 30s làm vượt ngân sách. |
| `sys-obs-skew-regions` | So đúng baseline nhưng yêu cầu cả bốn vùng cùng vượt ngưỡng. |
| `sys-obs-skew-missing` | So được A/B/C nhưng tự điền 0 cho D. |
| `sys-obs-skew-stage` | Thu thập đúng chỉ số nhưng tăng executor trước khi hiểu khóa. |
| `sys-obs-lag-partitions` | Tính lag đúng theo từng partition nhưng bỏ P0 khỏi tổng. |
| `sys-obs-lag-commit` | Thêm mốc bắt đầu ghi thay cho mốc hoàn tất ở đích. |
| `sys-obs-lag-isolation` | Báo riêng khoảng giao dịch nhưng chọn high watermark làm lag chính. |
| `sys-obs-sla-deadline` | Đo đúng 20 phút nhưng dùng mốc hoàn tất compute thay cho publication. |
| `sys-obs-sla-no-run` | Kiểm tra bản công bố trong DAG đúng nội dung nhưng không tồn tại khi scheduler lỗi. |
| `sys-obs-sla-histogram` | Trung bình p95 có trọng số không tái tạo phân bố. |
| `sys-obs-dataset-identity` | Namespace theo owner không phân biệt môi trường. |
| `sys-obs-dataset-run` | Chọn commit đúng nhưng thay input lịch sử bằng đồ thị hiện tại. |
| `sys-obs-dataset-coverage` | Giữ cạnh thiết kế nhưng coi downstream complete là chứng minh API đã đọc. |
| `sys-obs-field-filter` | Ghi đúng hai cột trực tiếp nhưng bỏ status khỏi quan hệ. |
| `sys-obs-field-row-evidence` | Lưu nguồn đúng version nhưng overwrite theo S1 làm mất revision cũ. |
| `sys-obs-field-multiplicity` | Lưu occurrence và version nhưng chỉ giữ revision mới nhất. |

Multi: kiểm tra kết luận được hỗ trợ, không khẳng định root cause. Case 5 bước: mỗi step có 4 phương án, 20 điểm; gần đúng lần lượt là thử ghi thay vì commit, chặn output vì anomaly, dùng timestamp commit thay cho publication, xóa lịch sử khi recovery và bỏ status gián tiếp. Các phương án vẫn chưa được thử nghiệm với ứng viên; các câu tính toán Junior và namespace có distractor dễ hơn. Không dùng độ dài hoặc cân bằng A/B/C/D như chứng minh độ khó.

## D. Validation thực tế

| Bài đọc | VI | EN |
|---|---:|---:|
| Observability | 417 | 352 |
| Flow Interruption Detector | 675 | 563 |
| Skew Detector | 704 | 602 |
| Lag Detector | 729 | 648 |
| SLA Misses Detector | 671 | 550 |
| Dataset Tracker | 649 | 547 |
| Fine-Grained Tracker | 657 | 567 |

Cách đếm: `str.split()`; code, heading và token bảng được tính, đây không phải word segmentation ngôn ngữ học.

| Kiểm tra | Kết quả |
|---|---|
| Python compile và thực thi mock `vi/bilingual/opt/J/M/S` | Đã chạy; đối chiếu cấu trúc với dữ liệu nguồn tạo file. |
| Schema node/question | 7 nodes; 20 questions; trường bắt buộc và whitelist theo spec; 3 subgroup; 3 câu J/M/S mỗi pattern; case không có options/correct cấp ngoài. |
| ID và references | 7 node ID, 20 question ID không lặp trong file; mọi node reference hợp lệ; chưa kiểm tra trùng với các module repo khác. |
| Prompt / explain | 20/20 prompt 70–97 từ, 20/20 explain 68–83 từ; 5/5 case step prompt 72–79 từ; câu cuối tất cả là câu hỏi. |
| Hints | 2 cho Junior, 3 cho Middle/Senior; mọi question đúng số lượng. |
| Options | 18 single × 4, 1 multi × 5, 5 case steps × 4; correct là danh sách zero-based; không có scoring; không có why mở đầu Đúng/Sai. |
| Đáp án single | A=5, B=5, C=4, D=4, xáo vị trí bằng seed cố định; không có đáp án đúng dài nhất duy nhất trong 18 single và 5 case steps. |
| Case | 5 bước × 20 điểm = 100; requirements dạng cặp. |
| Figure | 12/12 markers VI/EN; 6 ID khớp spec; chưa dựng component. |
| Ngôn ngữ | EN: quét ký tự có dấu tiếng Việt bằng regex, không phát hiện; VI: đọc lại các timeline và heading, tiếng Anh chỉ dùng thuật ngữ/identifier chủ đích. Không phải kiểm định bản dịch chuyên nghiệp. |
| Mô hình Python | Đã chạy 4 snippet (2 nội dung lặp ở VI/EN) và 7 assertion nhóm số liệu: tuổi, skew, lag, LSO, SLA, doanh thu, multiplicity. |
| PromQL và engine runtime | Đã đối chiếu tài liệu, chưa chạy promtool, broker Kafka, Airflow, Spark, backend OpenLineage. |
| Build Chalkline | Chưa có repo, schema thực tế và file reviews/fast-metadata-cleaner.md; chưa xác minh helper hoặc renderer. |

## E. Rubric 1–5

| Nhóm | Tiêu chí | Điểm | Bằng chứng / hạn chế |
|---|---|---:|---|
| Academic | Độ chính xác khái niệm | 4 | Phân biệt lag, SLA, flow; column vs row evidence. Cần owner xác nhận phạm vi pattern và edge cases runtime. |
| Academic | Độ sâu | 4 | Có isolation level, absence, revision và multiplicity; chưa mô phỏng nhiều topology. |
| Academic | Lập luận cơ chế | 4 | Timeline và phép tính đối chiếu. |
| Academic | Tính chặt chẽ kỹ thuật | 4 | Tài liệu pin Spark/Kafka/Airflow; Prometheus latest và chưa chạy rule. |
| Academic | Tính thực tế production | 4 | Hợp đồng và recovery evidence; chưa có benchmark. |
| Academic | Trade-off | 4 | Phân biệt chi phí series, cadence, lưu evidence. |
| Academic | Khả năng chuyển giao | 3 | Ví dụ tập trung một stack, chưa so nhiều engine tương đương. |
| Academic | Bằng chứng | 4 | 10 URL đã mở, kiểm tra Python; thiếu kiểm chứng runtime. |
| Editorial | Cấu trúc | 4 | Đủ family/pattern, headings, timeline và hình. |
| Editorial | Ngôn ngữ | 4 | VI tự nhiên tương đối, EN độc lập; chưa có biên tập song ngữ độc lập. |
| Editorial | Nhất quán kịch bản | 4 | Ngày 2026 và số liệu được kiểm tra; biến thể được nêu rõ. |
| Editorial | Tính gọn và dễ đọc | 4 | Đạt độ dài, một số đoạn còn nhiều thuật ngữ. |
| Assessment | Competency và level | 4 | Đủ J/M/S cho mỗi pattern, 1 multi, 1 case. |
| Assessment | Distractors | 3 | Các câu tính toán và scope đơn giản còn dễ loại, chưa có ứng viên thử. |
| Assessment | Hints và explain | 4 | Đủ số, độ dài; có lý do từng lựa chọn. |
| Assessment | Case và scoring | 4 | 5 bước có 4 lựa chọn, 100 điểm; renderer chưa kiểm tra. |
| Learning | Khả năng hiểu và áp dụng | 4 | Số liệu, timeline, ví dụ Python chạy độc lập. |
| Learning | Chuyển giao thực hành | 3 | Chưa có lab triển khai Prometheus và lineage collector. |

| Nhóm | Điểm trung bình | Trọng số | Đóng góp |
|---|---:|---:|---:|
| Academic | 3.875 | 35% | 1.3562 |
| Editorial | 4.000 | 30% | 1.2000 |
| Assessment | 3.750 | 25% | 0.9375 |
| Learning | 3.500 | 10% | 0.3500 |
| **Tổng** | | **100%** | **3.8438/5** |

**Chưa đạt ngưỡng owner duyệt.** Điểm trọng số dưới 4.2, độ chính xác khái niệm 4/5 thay vì 5/5; không có tiêu chí dưới 3. Không phải review độc lập. Không nâng điểm để vượt ngưỡng.

## F. Câu hỏi mở cho owner

1. Kiểm tra schema thực tế, đặc biệt kiểu trả về của `vi`, `bilingual`, `opt`, cách map level, renderer case và scoring multi. Kiểm tra ID với tất cả family.
2. Xác nhận scope Skew Detector theo sách: volume giữa window và partition skew; Spark task metrics chỉ là phần mở rộng chẩn đoán.
3. Xác nhận tên `SLA Misses Detector` khi bài mở rộng từ runtime duration sang deadline publication; nếu muốn tách thành hai mục phụ, giữ ranh giới rõ.
4. Chạy promtool test rules với missing series, scrape lag, nhiều region; xác minh bộ phân loại trạng thái unknown, alert timing và notification budget.
5. Dùng Kafka test cluster với giao dịch mở/abort, offset commit sớm và reset để kiểm tra lag. Dùng Airflow để test run không được tạo, retry, run thủ công và deadline độc lập.
6. Kiểm tra connector OpenLineage đúng phiên bản repo; mapping namespace thực tế, run/commit/revision, event trễ/lặp; bổ sung coverage test cho UDF và script custom. Chốt retention, khóa occurrence và quyền truy cập row evidence.
7. Thử các câu với ứng viên, phân tích lựa chọn sai và thời gian trả lời; viết lại distractor nếu loại được mà không cần hiểu ràng buộc.
8. Owner xác nhận figure spec và dựng component trong readingFigures.tsx. Chưa có renderer, chưa có mẫu FMC thực tế để so chất lượng văn phong.

---

# Observability — Figure specifications

All labels are English; all quantities and timelines are fictional. Render as accessible components in `readingFigures.tsx`; preserve labels and units in text alternatives.

## `obs-flow-progress` — Flow Interruption Detector

Timeline; labels `Source Progress`, `Last Publish`, `Expected Interval`, `Metric Missing`; source continues 09:00–09:08, last publish 09:00, threshold 2 min; distinguishes a frozen destination from missing telemetry.

## `obs-skew-distribution` — Skew Detector

Grouped bars; labels `Baseline`, `Observed`, `Region A`, `Region B`, `Region C`, `Region D`; 25k each versus 40k/25k/25k/10k, total 100k; separate panel `Median Task` 100 MB and `Largest Task` 900 MB. Shows cancellation in totals and separate execution skew.

## `obs-lag-offsets` — Lag Detector

Two timelines; labels `End Offset`, `Committed Offset`, `P0 Gap`, `P1 Gap`; 09:00 (100,3000), 09:05 (100,3500); show both offset rulers and the growing gap, not a time latency.

## `obs-sla-clock` — SLA Misses Detector

Timeline; labels `Scheduled Start`, `Actual Start`, `Compute Done`, `Deadline`, `Published`; 06:00,06:35,06:55,07:00,07:05; show 35m wait,20m compute,10m validation/publication and 5m overdue.

## `obs-dataset-graph` — Dataset Tracker

Directed graph; labels `Raw Orders`, `Carrier API`, `Silver Orders`, `Silver Shipments`, `Build Summary`, `Gold Summary`, `Dashboards`; show distinct prod/test namespace and missing carrier edge dashed; revision 42 at output.

## `obs-field-row-lineage` — Fine-Grained Tracker

Two panels; labels `Direct Input`, `Indirect Filter`, `Net Revenue`, `Revision 42`, `Line L1`, `Line L2`, `Contribution`; amount/rate direct, status indirect, L1=100 and L2=80 yield 180; distinguishes field relationships from revision-specific row evidence.

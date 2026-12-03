# Review: Data Flow family

**Status: not published.** Content written outside the repo from `../authoring-prompt.md`
(commit f99cede), integrated locally for the owner's review. The author's own score is 3.94/5,
below the 4.2 gate, with conceptual accuracy 4 (gate: 5). Nothing here is PASS.

## Integration notes (in the repo, 2026-12-03)

- Content: `scripts/system_content_data_flow.py`, added to `FAMILY_MODULES`. Built on the first
  run with no conversion (45 nodes, 128 questions in total). 8 patterns, 26 questions
  (24 single, 1 multi, 1 case with 5 steps of 4 options).
- Only edit: removed the case's top-level `options` / `correct` (empty; the build ignores them).
- 8 figures built in `readingFigures.tsx` from the spec (B), checked at 1440px in vi and en.
  Simplified from the spec: tables instead of drawn lanes and diamonds. `exclusive-date-route`
  puts the run date in the Run column; the Nov 03 inset in `concurrent-day-lanes` shows both
  attempts in one box, so the arrow does not read as attempt 7 → attempt 8.

## Integrator's notes for the owner (not part of the author's self-review)

- The Data Value lessons landed: the "Hỏng ra sao" and per-system tables in the Vietnamese
  readings are now in Vietnamese, and each prompt tells its own scenario instead of repeating
  the same opening word for word. Correct answers sit at A/B/C/D 8/7/7/7 (+ multi [0, 1]).
- I opened all 13 source URLs (all load) and checked the Airflow 2.10.5 configuration page:
  `max_active_runs_per_dag` default 16 is right. The other main claims match what I know
  (`all_done` counts skipped parents, `one_success` does not wait for all parents,
  `none_failed_min_one_success` after a branch, DAG run state from leaf tasks, Dataset updates
  coalesced into one consumer run, `execution_delta` offset, Step Functions `Parallel` failing on
  an unhandled branch failure and `Choice` failing with no match and no `Default`, PostgreSQL Read
  Committed re-evaluating `WHERE` after a concurrent update). I did not reread every source page.
- Still open, for you to decide:
  - Correct options' `why` still start with "Đúng:" (31) and two wrong ones in the multi with
    "Sai:". Harmless after submission, different from Idempotency.
  - `sys-af-capacity` ends with "Hãy chọn phương án … ?", an instruction with a question mark.
  - Questions are Vietnamese only.

---

# Data Flow — self-review

**Trạng thái: self-review, chờ owner review. Chưa đạt ngưỡng publish.**

Spec 067 · 8 patterns · 2026-12-03 · A: Python module, B: figure specs, C: report. Tất cả kịch bản mang ngày 15/11/2026 là minh họa tự xây dựng, không phải incident có thật.

## 1. Phạm vi và cách kiểm chứng

Đã đối chiếu tên và nghĩa của tám pattern với Chapter 6 (Data Flow Design Patterns, tr. 165–195) của *Data Engineering Design Patterns* (Bartosz Konieczny, O’Reilly, 2025), bản sách đã có trong Library của owner. Các mục Sequence, Fan-In, Fan-Out và Orchestration được giữ thành bốn subgroup tương ứng. Local Sequencer áp dụng trong cùng pipeline/job; Isolated Sequencer qua đơn vị độc lập; Fan-In theo điều kiện cha; Fan-Out theo tất cả hoặc một nhánh; Runner theo số instance của pipeline. Các tình huống, số liệu, hợp đồng dữ liệu và các giao thức kiểm tra revision là nội dung tự xây dựng, không gán cho tác giả sách. Không sao chép code hay ví dụ trong sách.

Nguồn engine được khóa ở Airflow 2.10.5, PostgreSQL 16, Spark 3.5.6 (RDD) và tài liệu dịch vụ AWS Step Functions không có phiên bản cố định. Các URL bên dưới đã mở và đọc trong phiên này. Hai URL Airflow thử ban đầu không mở được (`core-concepts/datasets.html`, `_api/airflow/sensors/external_task/index.html`); đã thay bằng hai trang chính thức đúng đường dẫn `authoring-and-scheduling/datasets.html` và `howto/operator/external_task_sensor.html`. Không dùng hai URL không mở được trong module. Không tự suy rộng sang Airflow 3.x hoặc Spark DataFrame caching.

Chữ **Verified** chỉ có nghĩa là hành vi nêu trong cột khẳng định được tài liệu đã mở hỗ trợ, không có nghĩa là đã chạy thử trên engine. **Suy luận, đã nói rõ trong bài** dành cho thiết kế ứng dụng, với các giả định và ranh giới đã nêu. **Minh họa** dành cho số liệu hoặc diễn biến giả định. **Chưa kiểm chứng** dành cho hành vi hoặc môi trường chưa kiểm tra; không được xem như cam kết production.

## 2. Accuracy matrix

| Phạm vi / ID | Khẳng định hoặc điều cần kiểm tra | Nguồn đã mở / bằng chứng | Trạng thái |
|---|---|---|---|
| Family | DAG mô tả quan hệ giữa task; DAG run là một lần thực thi riêng, có thể tồn tại nhiều run của cùng DAG. | [Airflow 2.10.5 — DAGs](https://airflow.apache.org/docs/apache-airflow/2.10.5/core-concepts/dags.html); [Airflow 2.10.5 — DAG Runs](https://airflow.apache.org/docs/apache-airflow/2.10.5/core-concepts/dag-run.html) | Verified |
| Family | Phân tách orchestration status, business status và transaction; chọn pattern theo hợp đồng dữ liệu. | [Airflow 2.10.5 — DAGs](https://airflow.apache.org/docs/apache-airflow/2.10.5/core-concepts/dags.html); [Airflow 2.10.5 — DAG Runs](https://airflow.apache.org/docs/apache-airflow/2.10.5/core-concepts/dag-run.html); [PostgreSQL 16 — Transactions](https://www.postgresql.org/docs/16/tutorial-transactions.html) | Suy luận, đã nói rõ trong bài |
| Local Sequencer | Airflow biểu diễn phụ thuộc trong một DAG bằng upstream/downstream và mặc định `all_success`. | [Airflow 2.10.5 — DAGs](https://airflow.apache.org/docs/apache-airflow/2.10.5/core-concepts/dags.html) | Verified |
| Local Sequencer | Task có thể retry; đọc cùng partition và ghi idempotent là khuyến nghị. Artifact dùng giữa task cần lưu bên ngoài worker nếu không chia sẻ bộ nhớ/đĩa. | [Airflow 2.10.5 — Best Practices](https://airflow.apache.org/docs/apache-airflow/2.10.5/best-practices.html) | Verified |
| Local Sequencer | PostgreSQL có thể gộp delete/insert và log vào một transaction nguyên tử; các task khác không tự thuộc transaction này. | [PostgreSQL 16 — Transactions](https://www.postgresql.org/docs/16/tutorial-transactions.html) | Verified |
| Local Sequencer / sys-ls-commit-gap | Sau mất xác nhận, trạng thái commit chưa biết đối với worker; giao thức khóa/định danh theo ngày và revision với log duy nhất trong cùng transaction là phương án ứng dụng, không phải tính năng Airflow. | [PostgreSQL 16 — Transactions](https://www.postgresql.org/docs/16/tutorial-transactions.html); [PostgreSQL 16 — Explicit Locking](https://www.postgresql.org/docs/16/explicit-locking.html); [Airflow 2.10.5 — Best Practices](https://airflow.apache.org/docs/apache-airflow/2.10.5/best-practices.html) | Suy luận, đã nói rõ trong bài |
| Local Sequencer | 18 + 4 + 3 = 25 phút; từ 06:25, retry toàn task xong 06:50, retry công bố xong 06:28 khi không chờ. | Mô hình số học Python đã thực thi. | Minh họa |
| Local Sequencer / sys-ls-revision | Validation phải gắn với artifact cụ thể; ngày hoặc con trỏ latest không đủ khi có nhiều revision. | [Airflow 2.10.5 — Best Practices](https://airflow.apache.org/docs/apache-airflow/2.10.5/best-practices.html) | Suy luận, đã nói rõ trong bài |
| Isolated Sequencer | ExternalTaskSensor đợi task/DAG khác ở execution_date phù hợp; `execution_delta` dùng cho lịch lệch cố định; `allowed_states`, `failed_states` có thể đặt. | [Airflow 2.10.5 — Cross-DAG Dependencies](https://airflow.apache.org/docs/apache-airflow/2.10.5/howto/operator/external_task_sensor.html) | Verified |
| Isolated Sequencer / sys-is-logical-date | Logical date thông thường là điểm bắt đầu data interval, không phải giờ thực thi thực tế. Ánh xạ 07:00 sang 06:00 trong tình huống cho trước. | [Airflow 2.10.5 — DAG Runs](https://airflow.apache.org/docs/apache-airflow/2.10.5/core-concepts/dag-run.html); [Airflow 2.10.5 — Cross-DAG Dependencies](https://airflow.apache.org/docs/apache-airflow/2.10.5/howto/operator/external_task_sensor.html) | Verified |
| Isolated Sequencer | Một task outlet thành công tạo cập nhật Dataset; task failed/skipped không tạo cập nhật đó. | [Airflow 2.10.5 — Data-aware scheduling](https://airflow.apache.org/docs/apache-airflow/2.10.5/authoring-and-scheduling/datasets.html) | Verified |
| Isolated Sequencer / sys-is-revisions / case 1 | Nếu consumer đợi nhiều Dataset, nhiều cập nhật một Dataset trước khi đủ các Dataset còn lại có thể dẫn tới một lần chạy consumer. Không đảm bảo một event = một run. | [Airflow 2.10.5 — Data-aware scheduling](https://airflow.apache.org/docs/apache-airflow/2.10.5/authoring-and-scheduling/datasets.html) | Verified |
| Isolated Sequencer | Ledger từng revision, thông báo đánh thức, xác nhận sau commit, tái tạo hoặc sửa revision là giao thức đề xuất; không khẳng định có transaction xuyên hệ thống. | [Airflow 2.10.5 — Data-aware scheduling](https://airflow.apache.org/docs/apache-airflow/2.10.5/authoring-and-scheduling/datasets.html); [Airflow 2.10.5 — Best Practices](https://airflow.apache.org/docs/apache-airflow/2.10.5/best-practices.html); [PostgreSQL 16 — Transactions](https://www.postgresql.org/docs/16/tutorial-transactions.html) | Suy luận, đã nói rõ trong bài |
| Isolated Sequencer | r14 cũ, r15 commit 07:12, thêm 12 phút = 07:24; lịch cố định 07:00 có thể đọc r14. | Kịch bản và số học minh họa. | Minh họa |
| Aligned Fan-In | `all_success` đánh giá cha trực tiếp; thiếu cạnh làm tập cha không đầy đủ. | [Airflow 2.10.5 — DAGs](https://airflow.apache.org/docs/apache-airflow/2.10.5/core-concepts/dags.html) | Verified |
| Aligned Fan-In | AWS Step Functions Parallel chạy các nhánh đồng thời trong khả năng dịch vụ, đợi hoàn tất trước Next; lỗi không xử lý làm state thất bại. | [AWS Step Functions — Parallel workflow state](https://docs.aws.amazon.com/step-functions/latest/dg/state-parallel.html) | Verified |
| Aligned Fan-In / sys-af-manifest | Phải đối chiếu tập khóa ngày/revision/vùng; đủ bốn dòng hoặc tổng đúng tình cờ không chứng minh đúng ngày. | [Airflow 2.10.5 — Best Practices](https://airflow.apache.org/docs/apache-airflow/2.10.5/best-practices.html) | Suy luận, đã nói rõ trong bài |
| Aligned Fan-In | Tổng doanh thu cộng được khi mỗi đơn thuộc đúng một vùng; distinct trên tập giao nhau không cộng trực tiếp được. | Định nghĩa tổng và lực lượng tập hợp; suy luận có điều kiện trong bài. | Suy luận, đã nói rõ trong bài |
| Aligned Fan-In / sys-af-capacity | 250 và 300 triệu; West thành công 06:24, hợp nhất 2 phút tới 06:26; slot ưu tiên có thể giảm thời gian chờ nhưng không chắc làm nguồn nhanh hơn. | [Airflow 2.10.5 — Pools](https://airflow.apache.org/docs/apache-airflow/2.10.5/administration-and-deployment/pools.html) | Minh họa |
| Unaligned Fan-In | `all_done` chờ tất cả cha hoàn thành kể cả failed/skipped; `one_success` có thể mở task trước khi mọi cha hoàn thành. | [Airflow 2.10.5 — DAGs](https://airflow.apache.org/docs/apache-airflow/2.10.5/core-concepts/dags.html) | Verified |
| Unaligned Fan-In / sys-uf-quorum | Quorum sáu artifact hợp lệ là logic ứng dụng; trigger rule không tạo deadline hoặc timeout cho cha. | [Airflow 2.10.5 — DAGs](https://airflow.apache.org/docs/apache-airflow/2.10.5/core-concepts/dags.html) | Suy luận, đã nói rõ trong bài |
| Unaligned Fan-In / sys-uf-status | DAG run được đánh giá theo trạng thái task lá; một leaf all_done thành công có thể làm DAG success dù có lỗi ở giữa. | [Airflow 2.10.5 — DAG Runs](https://airflow.apache.org/docs/apache-airflow/2.10.5/core-concepts/dag-run.html) | Verified |
| Unaligned Fan-In / sys-uf-status | Giữ trạng thái nghiệp vụ và cảnh báo độ phủ tách khỏi DAG success; khóa chống gửi lặp là lựa chọn ứng dụng. | [Airflow 2.10.5 — DAG Runs](https://airflow.apache.org/docs/apache-airflow/2.10.5/core-concepts/dag-run.html); [Airflow 2.10.5 — Best Practices](https://airflow.apache.org/docs/apache-airflow/2.10.5/best-practices.html) | Suy luận, đã nói rõ trong bài |
| Unaligned Fan-In / sys-uf-repair | 6/8 hub = 75% hub; với đúng 1.000 đơn/hub, order coverage cũng 75%; không suy thành KPI accuracy. 6.000 + 8.000 = 14.000 nếu cộng lặp. | Mô hình số học Python đã thực thi. | Minh họa |
| Unaligned Fan-In | Tính tỷ lệ từ tổng tử/mẫu, không lấy trung bình tỷ lệ không trọng số khi mẫu khác; revision p2 thay p1. | Định nghĩa tỷ lệ; giả định output theo ngày. | Suy luận, đã nói rõ trong bài |
| Parallel Split | Một task cha có thể nối nhiều task con; điều kiện task đủ chạy khác với năng lực executor/pool. | [Airflow 2.10.5 — DAGs](https://airflow.apache.org/docs/apache-airflow/2.10.5/core-concepts/dags.html); [Airflow 2.10.5 — Pools](https://airflow.apache.org/docs/apache-airflow/2.10.5/administration-and-deployment/pools.html) | Verified |
| Parallel Split | Airflow pool có slot; `pool_slots` quy định số slot task chiếm; hết slot thì task đủ điều kiện xếp hàng. | [Airflow 2.10.5 — Pools](https://airflow.apache.org/docs/apache-airflow/2.10.5/administration-and-deployment/pools.html) | Verified |
| Parallel Split | Spark RDD chưa persist có thể tính lại khi chạy nhiều action; dữ liệu đã cache mất partition có thể recompute. Không suy rộng cache sang lưu trữ bền vững. | [Spark 3.5.6 — RDD Programming Guide](https://spark.apache.org/docs/3.5.6/rdd-programming-guide.html) | Verified |
| Parallel Split / sys-ps-critical-path | 20+12+18=50; 20+max(12,18)=38 phút khi đủ tài nguyên, không có chờ; nguồn thô 200 GB đọc một lần, không nói các branch không có I/O. | Mô hình số học Python đã thực thi. | Minh họa |
| Parallel Split / sys-ps-retry-branch | Cùng artifact, đích độc lập, retry riêng nhánh lỗi; công bố độc lập không tạo transaction chung. | [Airflow 2.10.5 — Best Practices](https://airflow.apache.org/docs/apache-airflow/2.10.5/best-practices.html); [PostgreSQL 16 — Transactions](https://www.postgresql.org/docs/16/tutorial-transactions.html) | Suy luận, đã nói rõ trong bài |
| Exclusive Choice | Airflow branch có thể trả task ID hoặc danh sách ID; các đường không chọn bị skipped. Độc quyền đúng một là invariant ứng dụng. | [Airflow 2.10.5 — DAGs](https://airflow.apache.org/docs/apache-airflow/2.10.5/core-concepts/dags.html) | Verified |
| Exclusive Choice / sys-ec-join-rule | `all_success` có thể lan skip; `none_failed_min_one_success` đòi không failed/upstream_failed và ít nhất một success. | [Airflow 2.10.5 — DAGs](https://airflow.apache.org/docs/apache-airflow/2.10.5/core-concepts/dags.html) | Verified |
| Exclusive Choice | AWS Choice có điều kiện và Default; nếu không match và không Default thì lỗi. | [AWS Step Functions — Choice workflow state](https://docs.aws.amazon.com/step-functions/latest/dg/state-choice.html) | Verified |
| Exclusive Choice / sys-ec-policy-replay | Pin business_date và version policy theo revision; replay và correction phải có hợp đồng khác nhau. | [Airflow 2.10.5 — DAG Runs](https://airflow.apache.org/docs/apache-airflow/2.10.5/core-concepts/dag-run.html); [Airflow 2.10.5 — Best Practices](https://airflow.apache.org/docs/apache-airflow/2.10.5/best-practices.html) | Suy luận, đã nói rõ trong bài |
| Exclusive Choice | Ngày 14 chọn v1, ngày 15 chọn v2 theo cutover 15/11/2026; 100.000 hóa đơn và 10 phút mỗi nhánh là minh họa. | Mô hình date comparison Python đã thực thi. | Minh họa |
| Single Runner | Airflow 2.10.5 `[core] max_active_runs_per_dag` mặc định 16, cấu hình DAG `max_active_runs` ghi đè; `max_active_tasks` khác active runs. | [Airflow 2.10.5 — Configuration Reference](https://airflow.apache.org/docs/apache-airflow/2.10.5/configurations-ref.html) | Verified |
| Single Runner | `depends_on_past=True` yêu cầu task lần chạy trước thành công (có ngoại lệ lần đầu); không đồng nghĩa business checkpoint đúng. | [Airflow 2.10.5 — DAGs](https://airflow.apache.org/docs/apache-airflow/2.10.5/core-concepts/dags.html) | Verified |
| Single Runner | PostgreSQL 16 Read Committed mặc định; UPDATE cùng dòng có thể chờ và đánh giá lại điều kiện WHERE sau cập nhật cạnh tranh. | [PostgreSQL 16 — Transaction Isolation](https://www.postgresql.org/docs/16/transaction-iso.html) | Verified |
| Single Runner / sys-sr-checkpoint | Cập nhật có điều kiện, delta và checkpoint cùng transaction; zero rows phải kiểm tra. Với lô bất biến, một dòng, mọi writer tham gia, có thể chống lặp lô. | [PostgreSQL 16 — Transaction Isolation](https://www.postgresql.org/docs/16/transaction-iso.html); [PostgreSQL 16 — Transactions](https://www.postgresql.org/docs/16/tutorial-transactions.html) | Suy luận, đã nói rõ trong bài |
| Single Runner / sys-sr-external-writer | Giới hạn DAG không khóa writer ngoài DAG; advisory lock chỉ hiệu quả với bên cùng tham gia, transaction lock giải phóng khi transaction kết thúc. | [Airflow 2.10.5 — Configuration Reference](https://airflow.apache.org/docs/apache-airflow/2.10.5/configurations-ref.html); [PostgreSQL 16 — Explicit Locking](https://www.postgresql.org/docs/16/explicit-locking.html) | Verified |
| Single Runner | 100+20−5=115, ghi tuyệt đối từ cùng 100 có thể ra 95; 2 × 18=36 phút. SLA tính từ data readiness, gồm cả queue. | SQLite mô hình chuyển trạng thái tuần tự và số học Python; không mô phỏng PostgreSQL MVCC. | Minh họa |
| Concurrent Runner | Giới hạn active runs và pool slots khác nhau; pool là giới hạn điều phối task, không cấp phát CPU ở remote cluster. | [Airflow 2.10.5 — Configuration Reference](https://airflow.apache.org/docs/apache-airflow/2.10.5/configurations-ref.html); [Airflow 2.10.5 — Pools](https://airflow.apache.org/docs/apache-airflow/2.10.5/administration-and-deployment/pools.html) | Verified |
| Concurrent Runner / sys-cr-budget | 12 ngày độc lập x 20 phút, ba slot = 4 lượt = 80 phút; hai slot = 120 phút; một slot = 240 phút. | Mô hình số học Python đã thực thi. | Minh họa |
| Concurrent Runner / sys-cr-revision-race | `SELECT ... FOR UPDATE` khóa dòng được chọn; khóa dòng giữ đến cuối transaction. Mọi writer phải tuân thủ giao thức. | [PostgreSQL 16 — Explicit Locking](https://www.postgresql.org/docs/16/explicit-locking.html); [PostgreSQL 16 — Transactions](https://www.postgresql.org/docs/16/tutorial-transactions.html) | Verified |
| Concurrent Runner | Control row đã tồn tại, kiểm tra revision và thay đúng ngày trong một transaction PostgreSQL; revision 7 không được đè 8. Đây là thiết kế ứng dụng có điều kiện, không bảo đảm của Airflow. | [PostgreSQL 16 — Explicit Locking](https://www.postgresql.org/docs/16/explicit-locking.html); [PostgreSQL 16 — Transaction Isolation](https://www.postgresql.org/docs/16/transaction-iso.html); [PostgreSQL 16 — Transactions](https://www.postgresql.org/docs/16/tutorial-transactions.html) | Suy luận, đã nói rõ trong bài |
| Concurrent Runner / sys-cr-progress | Max completed date không chứng minh đầy đủ nếu có hoàn thành ngoài thứ tự; ledger theo ngày/revision giữ khoảng trống. | Suy luận từ phạm vi độc lập, đã minh họa trong bài. | Suy luận, đã nói rõ trong bài |
| Tất cả | Độ trễ thực tế, khả năng đạt SLA, runtime branch rule/pool trong executor thật, cross-DAG scheduling và lock contention trên PostgreSQL. | Chưa có môi trường Airflow/Spark/PostgreSQL; các kịch bản không khẳng định là benchmark. | Chưa kiểm chứng |
| Tích hợp | Helper thực, schema validator, renderer, partial-credit và case rubric trong repo. | Chỉ có schema do owner cung cấp và file của family trước; chưa có repo/build. | Chưa kiểm chứng |

### Danh mục nguồn kỹ thuật thực sự sử dụng (13 URL duy nhất)

- [AWS Step Functions — Choice workflow state](https://docs.aws.amazon.com/step-functions/latest/dg/state-choice.html) — Conditional transition; Default if no rule matches, otherwise failure.
- [AWS Step Functions — Parallel workflow state](https://docs.aws.amazon.com/step-functions/latest/dg/state-parallel.html) — Parallel branch execution and completion barrier; unhandled branch failure fails state.
- [Airflow 2.10.5 — Best Practices](https://airflow.apache.org/docs/apache-airflow/2.10.5/best-practices.html) — Task retry, deterministic input partitions, idempotent writes, remote storage for cross-task data.
- [Airflow 2.10.5 — Configuration Reference](https://airflow.apache.org/docs/apache-airflow/2.10.5/configurations-ref.html) — core.max_active_runs_per_dag defaults to 16; override with max_active_runs; max_active_tasks_per_dag is a separate task limit.
- [Airflow 2.10.5 — Cross-DAG Dependencies](https://airflow.apache.org/docs/apache-airflow/2.10.5/howto/operator/external_task_sensor.html) — ExternalTaskSensor, execution date, execution_delta, allowed_states/failed_states, recursive clear via ExternalTaskMarker.
- [Airflow 2.10.5 — DAGs](https://airflow.apache.org/docs/apache-airflow/2.10.5/core-concepts/dags.html) — Dependencies within a DAG, default all_success, trigger rules, branching, depends_on_past.
- [Airflow 2.10.5 — Data-aware scheduling](https://airflow.apache.org/docs/apache-airflow/2.10.5/authoring-and-scheduling/datasets.html) — Outlet update on task success, event metadata, repeated updates can be coalesced before consumer run.
- [PostgreSQL 16 — Transaction Isolation](https://www.postgresql.org/docs/16/transaction-iso.html) — Read Committed default; row update waits and rechecks WHERE; Serializable may require retry.
- [PostgreSQL 16 — Explicit Locking](https://www.postgresql.org/docs/16/explicit-locking.html) — Transaction-scoped row and advisory locks; advisory locks require cooperating applications.
- [Airflow 2.10.5 — Pools](https://airflow.apache.org/docs/apache-airflow/2.10.5/administration-and-deployment/pools.html) — Pool capacity, pool_slots, queueing when slots are occupied.
- [Airflow 2.10.5 — DAG Runs](https://airflow.apache.org/docs/apache-airflow/2.10.5/core-concepts/dag-run.html) — Data interval, logical date, separate runs and leaf-based DAG run status.
- [Spark 3.5.6 — RDD Programming Guide](https://spark.apache.org/docs/3.5.6/rdd-programming-guide.html) — Lazy transformations, actions and persistence/recomputation in Spark.
- [PostgreSQL 16 — Transactions](https://www.postgresql.org/docs/16/tutorial-transactions.html) — Transaction atomicity and visibility of committed changes within one database.

## 3. Competency objectives và audit câu hỏi

Đếm từ bằng `str.split()` (bao gồm chữ trong code/table và identifier; tiếng Việt đếm theo đơn vị cách trắng, không phải tách từ ngôn ngữ học). Các prompt độc lập, không sao chép nguyên văn mở đầu giữa ba cấp. Câu hỏi kết thúc bằng dấu hỏi. Bảng option lengths theo thứ tự A/B/C/D để owner kiểm tra không có đáp án đúng dài nhất duy nhất. Phân tích distractor là đánh giá biên tập, chưa phải dữ liệu ứng viên.

| ID | Cấp / skill | Competency objective | Prompt / Explain (từ) | A/B/C/D (từ) | Đáp án |
|---|---|---|---:|---|---|
| `sys-ls-retry-scope` | J / diagnosis | Nhận diện ranh giới retry giúp tái sử dụng kết quả đã hoàn thành. | 89 / 80 | 19 / 17 / 19 / 19 | A |
| `sys-ls-revision` | M / reliability | Ràng buộc validation và publication với cùng artifact. | 93 / 82 | 23 / 22 / 21 / 23 | B |
| `sys-ls-commit-gap` | S / reliability | Phân biệt transaction đích với trạng thái task và thiết kế retry an toàn. | 95 / 81 | 22 / 23 / 20 / 22 | C |
| `sys-is-handoff` | J / diagnosis | Chọn phụ thuộc theo artifact thay cho lịch cố định. | 85 / 77 | 20 / 18 / 25 / 21 | D |
| `sys-is-logical-date` | M / operations | Phân biệt logical date, thời gian thực thi và business_date. | 96 / 73 | 21 / 19 / 21 / 18 | A |
| `sys-is-revisions` | S / reliability | Thiết kế bàn giao bền vững khi thông báo có thể gộp. | 96 / 80 | 23 / 24 / 24 / 23 | B |
| `sys-af-wait` | J / diagnosis | Nhận diện khi phải chờ đủ cha bắt buộc. | 99 / 81 | 21 / 21 / 19 / 21 | C |
| `sys-af-manifest` | M / reliability | Kiểm tra tập artifact theo khóa thay vì đếm số dòng. | 85 / 84 | 21 / 19 / 21 / 18 | D |
| `sys-af-capacity` | S / cost | Thiết kế tài nguyên cho hội tụ đầy đủ dưới SLA. | 93 / 77 | 22 / 22 / 19 / 18 | A |
| `sys-uf-quorum` | J / diagnosis | Chọn điều kiện đánh giá kết quả thiếu theo hợp đồng độ phủ. | 85 / 72 | 20 / 19 / 20 / 22 | B |
| `sys-uf-repair` | M / reliability | Sửa partial result theo phạm vi revision, không cộng lặp. | 96 / 76 | 22 / 23 / 22 / 22 | C |
| `sys-uf-status` | S / operations | Tách trạng thái điều phối khỏi tình trạng nghiệp vụ và bảo vệ cảnh báo. | 96 / 81 | 19 / 21 / 19 / 19 | D |
| `sys-ps-critical-path` | J / cost | Tính đường găng và chọn cấu trúc chia nhánh độc lập. | 92 / 75 | 22 / 19 / 20 / 23 | A |
| `sys-ps-retry-branch` | M / reliability | Giữ cô lập lỗi của từng consumer và phiên bản chung. | 94 / 79 | 23 / 19 / 18 / 19 | B |
| `sys-ps-pool` | S / operations | Phân biệt dependency graph và năng lực thực thi thực tế. | 93 / 81 | 18 / 20 / 23 / 23 | C |
| `sys-ec-cutover` | J / diagnosis | Chọn nhánh theo business date chứ không theo đồng hồ máy. | 89 / 76 | 23 / 19 / 23 / 21 | D |
| `sys-ec-join-rule` | M / operations | Chọn trigger rule đúng sau phân nhánh độc quyền. | 100 / 79 | 17 / 19 / 17 / 20 | A |
| `sys-ec-policy-replay` | S / governance | Giữ định danh chính sách để phân biệt replay và correction. | 96 / 79 | 22 / 21 / 23 / 21 | B |
| `sys-sr-overlap` | J / diagnosis | Nhận diện mất cập nhật khi các lần chạy chia sẻ trạng thái trước. | 90 / 80 | 21 / 18 / 19 / 22 | C |
| `sys-sr-checkpoint` | M / reliability | Thiết kế chuyển trạng thái có điều kiện và xử lý zero rows. | 92 / 78 | 21 / 20 / 23 / 23 | D |
| `sys-sr-external-writer` | S / reliability | Phân biệt giới hạn scheduler với bảo vệ trạng thái tại sink. | 97 / 81 | 23 / 21 / 24 / 22 | A |
| `sys-cr-budget` | J / cost | Tính makespan dưới giới hạn năng lực và chọn số run. | 90 / 79 | 19 / 19 / 19 / 19 | B |
| `sys-cr-revision-race` | M / reliability | Bảo vệ phạm vi công bố cùng transaction với kiểm tra revision. | 93 / 76 | 21 / 21 / 23 / 24 | C |
| `sys-cr-progress` | S / operations | Quản lý tiến độ theo phạm vi độc lập và bảo vệ ngân sách tài nguyên. | 107 / 74 | 26 / 26 / 21 / 24 | D |
| `sys-df-mixed` | M / tradeoff | Phân biệt hội tụ nhánh, trạng thái công bố và giới hạn run. | 104 / 77 | 20 / 18 / 21 / 22 | A, B |
| `sys-df-case` | S / reliability | Phối hợp thứ tự, điều kiện hội tụ, phân nhánh và quyền ghi trong cùng thiết kế. | 108 / 80 | Theo step | Trong từng step |

### Kiểm tra distractor gần đúng nhất

| ID | Phương án gần đúng | Điều kiện làm phương án không đúng |
|---|---|---|
| `sys-ls-retry-scope` | B | Lặp validation dù ngân sách chỉ cho một lần công bố. |
| `sys-ls-revision` | D | Cố định artifact nhưng không cố định revision của validation. |
| `sys-ls-commit-gap` | A | Transaction dữ liệu và log tách riêng, tạo khoảng trống crash. |
| `sys-is-handoff` | C | Producer success gần nhất không nhất thiết đúng ngày/revision. |
| `sys-is-logical-date` | C | Backfill khác ngày có thể là lần thành công gần nhất. |
| `sys-is-revisions` | D | Ledger theo ngày làm mất revision cũ dù có ghi bền vững. |
| `sys-af-wait` | D | Giữ đầy đủ nhưng đợi lịch cố định trái yêu cầu mở ngay. |
| `sys-af-manifest` | B | Đủ vùng và revision nhưng cho phép West sai business date. |
| `sys-af-capacity` | D | Giữ đủ nguồn nhưng cấp slot cho merge thay vì nhánh chậm. |
| `sys-uf-quorum` | C | Có quorum và nhãn đúng nhưng one_success có thể đánh giá quá sớm. |
| `sys-uf-repair` | D | Tính lại đúng nhưng giữ nhãn PROVISIONAL trái yêu cầu FINAL. |
| `sys-uf-status` | C | Metadata đúng nhưng chỉ cảnh báo nếu không đạt quorum. |
| `sys-ps-critical-path` | C | Đạt thời gian nhưng đọc/chuẩn bị raw hai lần. |
| `sys-ps-retry-branch` | C | Giữ revision đúng nhưng chạy lại sản phẩm đã công bố. |
| `sys-ps-pool` | A | Giữ graph đúng nhưng tăng run thay vì giải quyết pool. |
| `sys-ec-cutover` | B | Định tuyến theo loại run tình cờ đúng hai ví dụ nhưng sai backfill ngày sau cutover. |
| `sys-ec-join-rule` | D | Có artifact hợp lệ nhưng không chờ trạng thái kết thúc mọi cha. |
| `sys-ec-policy-replay` | C | Pin v1 đúng replay nhưng không cho phép correction được phê duyệt. |
| `sys-sr-overlap` | B | Cap một run nhưng không kiểm tra checkpoint tiền nhiệm. |
| `sys-sr-checkpoint` | C | Conditional update đúng nhưng coi mọi zero rows là thành công. |
| `sys-sr-external-writer` | C | Mọi writer lấy khóa nhưng vẫn có thể áp dụng sai thứ tự. |
| `sys-cr-budget` | C | Hai slot đạt hạn lý tưởng nhưng không hoàn tất sớm nhất theo yêu cầu. |
| `sys-cr-revision-race` | A | Khóa kiểm tra trước rồi nhả trước commit, tạo race. |
| `sys-cr-progress` | B | Không bỏ sót nhưng vi phạm ngân sách không tính lại ngày đã commit. |
| `sys-df-mixed` | C | Giới hạn tài nguyên đúng nhưng suy ra tiến độ từ ngày lớn nhất. |

### Senior case: `sys-df-case`

| Criterion | Điểm | Prompt (từ) | Option A/B/C/D (từ) | Đáp án | Distractor gần đúng và lý do |
|---|---:|---:|---|---|---|
| Bàn giao liên DAG | 20 | 95 | 22 / 20 / 23 / 21 | A | B: đúng ledger/event/replay nhưng gộp revision theo ngày. |
| Hội tụ báo cáo chính thức | 20 | 91 | 20 / 21 / 20 / 21 | B | C: chờ đúng cha nhưng đếm artifact thay vì xác định tập khóa. |
| Hội tụ dashboard tạm | 20 | 83 | 21 / 20 / 22 / 22 | C | D: quorum, nhãn đúng nhưng cảnh báo theo DAG state. |
| Chia nhánh dùng chung dữ liệu | 20 | 80 | 20 / 21 / 21 / 21 | D | C: chung snapshot và nhánh độc lập nhưng retry cả hai. |
| Điều phối lần chạy | 20 | 89 | 24 / 22 / 24 / 24 | A | D: runner đúng, pool đúng nhưng dùng max date làm progress. |
| **Tổng** | **100** | | | | |

## 4. Validation log

### Reading lengths

| Node | VI | EN |
|---|---:|---:|
| `pattern:data-flow` | 465 | 392 |
| `pattern:data-flow/local-sequencer` | 659 | 616 |
| `pattern:data-flow/isolated-sequencer` | 673 | 607 |
| `pattern:data-flow/aligned-fan-in` | 713 | 616 |
| `pattern:data-flow/unaligned-fan-in` | 658 | 586 |
| `pattern:data-flow/parallel-split` | 724 | 639 |
| `pattern:data-flow/exclusive-choice` | 704 | 605 |
| `pattern:data-flow/single-runner` | 720 | 573 |
| `pattern:data-flow/concurrent-runner` | 784 | 619 |

### Các kiểm tra đã thực thi

| Kiểm tra | Kết quả |
|---|---|
| Python syntax (`py_compile`) | Đã thực thi không lỗi. |
| Import với module `system_content` giả lập | Đã thực thi; helper giả lập `J/M/S`, `vi`, `bilingual`, `opt`. |
| Spec 067 | 9 node, 1 group + 8 pattern; 4 subgroup `label/items` không trùng; 26 QUESTIONS, mọi node reference và ID nội bộ hợp lệ; khóa cho phép đúng tập đã mô tả; correct là list, index zero-based; case 5 step, mỗi step 4 options, tổng 100; không có scoring. |
| Coverage | 24 single (8 mỗi cấp); 1 multi Middle, 1 case Senior; cấp tổng J=8, M=9, S=9. |
| Độ dài | 18/18 bài đọc trong khoảng; 26/26 prompt và explain trong khoảng; 5/5 prompt case step trong khoảng. |
| Hints | 26/26 đúng số lượng, Junior 2, Middle/Senior 3. |
| Vị trí đáp án | 24 single: A/B/C/D = 6/6/6/6. |
| Option length | 24/24 single và 5/5 case step không có đáp án đúng dài nhất duy nhất; length check chỉ là proxy, không chứng minh distractor đủ mạnh. |
| Figures | 8 ID duy nhất; 16 marker VI/EN khớp với 8 specs. |
| Ngôn ngữ | Quét dấu tiếng Việt trong 9 bài EN không phát hiện; kiểm tra thủ công VI giữ thuật ngữ kỹ thuật được phép, không có đoạn EN nguyên văn; timeline VI đủ tiêu đề tiếng Việt. Không có detector ngôn ngữ đáng tin cậy để chứng minh tuyệt đối. |
| Python code trong bài | 6 occurrence đoạn Python (3 đoạn × 2 ngôn ngữ) đã parse AST; là fragment Airflow giả định task object đã khai báo, chưa chạy Airflow. |
| SQL example | SQLite sequential model chạy đúng conditional update: từ chối lô 10 trước lô 09, áp dụng 09, từ chối lặp 09, áp dụng 10; cuối 115/10. Không chứng minh hành vi MVCC/lock PostgreSQL. |
| Mô hình số liệu | Python xác nhận thời gian retry, tổng vùng, độ phủ hub, path song song, cutover, 12 ngày × 20 phút, revision cũ không được công bố. |
| Integration | Không có `airflow`, `pyspark`, `psycopg` hoặc `psql` trong môi trường; chưa chạy DAG, SQL PostgreSQL thật, UI hay build repo. |

## 5. Rubric tự đánh giá

Điểm 1–5 là tự đánh giá thận trọng. 5 đòi hỏi bằng chứng đầy đủ, không mặc định vì cấu trúc hợp lệ. Các subcriteria trong mỗi nhóm có trọng số bằng nhau; nhóm theo trọng số Spec 067. Điểm làm tròn ở tổng cuối.

| Nhóm | Tiêu chí | Điểm | Bằng chứng / lý do |
|---|---|---:|---|
| Academic | Độ chính xác khái niệm | 4 | Đối chiếu Chapter 6, phân biệt run, task, trạng thái nghiệp vụ, commit và phiên bản; còn cần xác nhận cơ chế deadline và hành vi thực tế khi clear/retry. |
| Academic | Độ sâu | 4 | Bao phủ crash gap, version drift, quorum, skip, conditional update và ownership. Chưa có log/trace engine thật. |
| Academic | Lập luận cơ chế | 4 | 8 timeline, đường găng và mô hình state rõ; chưa có fault injection thực. |
| Academic | Tính chặt chẽ kỹ thuật | 4 | Cố định version engine, default và scope; protocol commit được giới hạn một database, nhưng chưa kiểm thử lock contention. |
| Academic | Tính thực tế production | 4 | Deadline, ownership, pool, retry, revision và cảnh báo; con số minh họa chưa phải benchmark. |
| Academic | Trade-off | 4 | Có tình huống nên chọn pattern khác; chưa lượng hóa chi phí lưu trữ/scheduler. |
| Academic | Khả năng chuyển giao | 4 | Phân biệt cơ chế điều phối và logic dữ liệu; so sánh Airflow/AWS/Spark có giới hạn. |
| Academic | Bằng chứng | 4 | 13 URL chính thức sử dụng, accuracy matrix, mô hình số liệu; thiếu runtime verification. |
| Editorial | Giọng và ngôn ngữ | 4 | Bản EN viết lại tự nhiên, timeline VI bằng tiếng Việt; vẫn có thuật ngữ như coverage, revision cần owner đọc lại. |
| Editorial | Cấu trúc | 4 | Family 4 nhóm, bài theo chuỗi cơ chế/điều kiện/hỏng/trade-off, 18/18 đạt độ dài. |
| Editorial | Nhất quán | 4 | Giữ ngày 2026, artifact và số liệu; case là tình huống tổng hợp. |
| Editorial | Tính rõ và súc tích | 4 | Tách điều kiện công bố với task success; vài đoạn về lock và sensor dày với Junior. |
| Assessment | Coverage/competency | 4 | 24 câu riêng phủ J/M/S, một multi, một case 100 điểm, objective từng câu. |
| Assessment | Ràng buộc và tính duy nhất đáp án | 4 | Đã sửa các phương án cũng đúng theo ràng buộc, bảng gần đúng; chưa có review độc lập. |
| Assessment | Chất lượng distractor | 3 | Có near-correct ở từng câu, vị trí và độ dài cân bằng; vẫn có lựa chọn sai dễ nhận diện (ví dụ công bố FINAL khi thiếu hub); chưa thử với ứng viên. |
| Assessment | Hint, explanation, feedback | 4 | Độ dài theo spec, why từng option, spoken, follow-up; một số hint có thể hơi trực tiếp. |
| Learning | Hình và ví dụ | 4 | 8 spec khớp bài, có trạng thái và số liệu; chưa dựng component hay kiểm tra khả năng đọc. |
| Learning | Tiến trình và ứng dụng | 4 | Từ nhận diện đến failure recovery và thiết kế; chưa đo khả năng giải quyết case mới. |

| Nhóm | Trung bình | Trọng số | Điểm trọng số |
|---|---:|---:|---:|
| Academic | 4.00 | 35% | 1.4000 |
| Editorial | 4.00 | 30% | 1.2000 |
| Assessment | 3.75 | 25% | 0.9375 |
| Learning | 4.00 | 10% | 0.4000 |
| **Tổng** | | **100%** | **3.9375 ≈ 3.94 / 5** |

Ngưỡng: điểm ≥ 4.2, conceptual accuracy = 5, mọi tiêu chí ≥ 3. Điểm 3.94 và conceptual accuracy 4 nên chưa đạt hai điều kiện đầu. Tiêu chí thấp nhất 3. Không tự nhận đã được review hay duyệt.

## 6. Câu hỏi mở và việc cần làm trước publish

1. Schema thực tế có chấp nhận `options=[]` và `correct=[]` ở cấp case, với correct và criterion nằm trong từng step không? Đã làm theo spec trường bắt buộc và mẫu của family trước, nhưng cần chạy build thực. Kiểm tra tag `pattern:data-flow` cho mixed/case có đúng convention hiện tại và không trùng ID giữa tất cả families.
2. Owner có muốn phạm vi Local Sequencer nhấn mạnh processing-layer sequence hơn không? Sách hỗ trợ cả trong một pipeline và trong cùng job; bài chọn Airflow làm minh họa chính.
3. Aligned Fan-In: owner xác nhận mọi cha bắt buộc phải success, kể cả khi artifact từ attempt lỗi có thể đã commit; đó là điều kiện hợp đồng của ví dụ, không phải quy luật chung của mọi pipeline.
4. Unaligned Fan-In: xác nhận policy timeout H8 là giả định ứng dụng, không phải `all_done` tự timeout. Cần kiểm thử một hub vẫn running quá hạn, fail/retry, skipped, leaf status và cảnh báo coverage.
5. Isolated Sequencer: chạy Airflow 2.10.5 với lịch lệch và backfill; kiểm tra coalescing của Dataset ở đúng topology nhiều dataset; kiểm tra crash giữa artifact commit và emission, giữa consumer commit và acknowledgement.
6. Single Runner: kiểm thử PostgreSQL 16 với hai connection cạnh tranh, conditional update zero rows, crash trước/sau commit; kiểm tra manual writer cùng giao thức. Lô bất biến là điều kiện; correction có thể cần ledger theo revision, chưa triển khai đầy đủ ở bài này.
7. Concurrent Runner: kiểm thử stale attempt, rollback trong transaction thay dữ liệu, row lock contention và task submit bất đồng bộ có giữ slot đúng vòng đời không. Xác nhận control row được tạo trước và các writer đều tham gia; không suy rộng sang sink khác.
8. Dựng 8 figure trong `readingFigures.tsx` và kiểm thử responsive, localization, case grading và partial credit theo engine hiện có.
9. Review độc lập nội dung VI/EN, đặc biệt distractor mạnh nhất; đưa 24 single và 5 case step cho ứng viên thử không nhìn tags/giải thích. Điều chỉnh nếu còn nhiều lựa chọn sai quá rõ hoặc phương án khác đúng dưới cách hiểu hợp lý.
10. File mẫu `reviews/fast-metadata-cleaner.md` và repo thực chưa có trong môi trường; bố cục report theo các mục Spec 067 thay vì khẳng định đã khớp mẫu chính xác. Không chạy integration test, không ghi commit repository.

---

# Data Flow — Figure specifications (Spec 067)

8 component specifications. Use the exact IDs from `::fig`. All dates and data are fictional, referring to the readings dated 2026-11-15. Labels in the rendered component are English in both locales. The descriptions below are for the developer, not additional article content. Layouts are responsive; preserve reading order on mobile, do not encode success/failure through color alone, and show numeric labels directly. Avoid implying automatic transactions or scheduler guarantees.

## `local-sequence-retry`

**Type:** Before/after flow + timeline.

Two rows sharing a left-to-right time axis, starting 06:00. Top `Whole Task`: one enclosure with three blocks `Load Stage` (18 min), `Validate Stage` (4 min), `Publish Orders` (3 min); failure marker `Before Commit` at 06:23. Retry arrow from 06:25 back to `Load Stage`; label `Ends 06:50`. Bottom `Task Sequence`: same blocks with separate boundaries. Show `r15` between first and second and `Validated r15` between second and third. From 06:25 an arrow enters only `Publish Orders`; label `Ends 06:28`. Vertical deadline `Deadline 06:35`. Keep earlier completed work intact in the second row; use icons/text for error and success. Label times as illustrative, not exact scheduling promises.

**Shows:** Preserving revision-specific intermediate output changes the retry scope; it does not speed up the actual publication.

## `isolated-version-handoff`

**Type:** Two-lane timeline.

Lanes `Producer DAG` and `Consumer DAG`, with a third small lane `Public Pointer`. Use marks 07:00, 07:12 and 07:24. Pointer holds `r14` until 07:12. At 07:12 producer `Commit r15` → `Handoff Record` with compact key/value rows `Business Date` = 2026-11-15, `Revision` = r15, `Row Count` = 4,000,000. Consumer has `Waiting` from 07:00 to 07:12, then `Read r15` → `Build Segments` (12 min) → `Published` at 07:24. Optional dashed alternative labelled `Schedule Only`: 07:00 `Read r14`, 07:12 `Wrong Date`. The alternative is visually distinct and not on the valid path.

**Shows:** A versioned handoff establishes the dependency between independently owned workflows instead of guessing readiness from the schedule.

## `aligned-region-barrier`

**Type:** Fan-in flow and state table.

Four branches `North` (120 M VND), `South` (80 M VND), `East` (50 M VND), `West` (50 M VND). First three marked `Success 06:08`, West `Retry` then `Success 06:24`. Arrows converge at `All Successful` → `Validate Manifest` → `Merge Revenue` → `Official Total` (300 M VND, 06:26). At 06:10 show `Blocked` at the gate. A dashed rejected output `Incomplete Total` (250 M VND) is labelled `Not Published`. A small manifest inset shows `Date`, `Revision`, `Region`; West of 2026-11-14 is `Rejected` even if the amount equals 50 M VND.

**Shows:** Both a complete parent-success barrier and matching artifact identities are necessary for this official report.

## `unaligned-coverage`

**Type:** Status table + revision timeline.

At 09:08 draw eight tiles `H1`–`H8`: first six `Success`, H7 `Failed`, H8 `Timed Out`. Connect all eight to `All Done` → `Check Coverage`. `Minimum 6` label; valid count `6 / 8`. Next card at 09:10 labelled `PROVISIONAL`, `p1`, `Orders` 6,000, `Hub Coverage` 75%, `Missing Hubs` H7, H8. At 09:18 show two recovered tiles and a replacement arrow to card `FINAL`, `p2`, `Orders` 8,000, `Hub Coverage` 100%, `Missing Hubs` None. Label the arrow `Replace Revision`, not append. Do not use 75% to represent any unspecified KPI accuracy.

**Shows:** Relaxed scheduling conditions can publish useful incomplete data without hiding missing inputs; recovery replaces the provisional result.

## `parallel-shared-input`

**Type:** Before/after DAG with critical-path durations.

Top `Serial Flow`: `Prepare s15` (20 min) → `Build Sales` (12 min) → `Build Fraud` (18 min) → `06:50`. Bottom `Parallel Flow`: `Prepare s15` (20 min, 200 GB raw) → `Shared Artifact` (5,000,000 rows) → two lanes `Build Sales` (12 min, 06:32) and `Build Fraud` (18 min, 06:38). Separate destinations `Sales Output`, `Fraud Output`; no join or common commit arrow. Add `Two Slots` to parallel lanes and `Deadline 06:45` beside end times. Under both, annotate `Ideal Runtime` = 50 min versus 38 min. No claim that separate branches perform zero I/O.

**Shows:** The parallel graph removes a false dependency while sharing a fixed prepared input; runtime improvement assumes sufficient capacity.

## `exclusive-date-route`

**Type:** Branch flow for two separate runs.

Two input cards `Business Date` 2026-11-14 and 2026-11-15, both with `Run Date` 2026-11-15. Each has its own `Choose Rules` diamond; show `Before Nov 15` → `calc_v1` for the former and `From Nov 15` → `calc_v2` for the latter. Dim and label alternative branch `Skipped`. Within each run, merge at `Publish Billing`, labelled `One Valid Output`; display `Policy Version` v1 or v2 and `Invoices` 100,000. Do not merge the two independent dates into one output. A small caption `Business Date` determines selection; `Run Date` does not.

**Shows:** Each run selects exactly one applicable policy; a deliberately skipped branch is not a failed required input.

## `single-run-state`

**Type:** Two-lane before/after state timeline.

Top `Overlapping Runs`: both Batch 09 and Batch 10 read `Checkpoint 08`, `Balance 100`. Separate arrows write `Checkpoint 09`, `Balance 120` (10:18) then `Checkpoint 10`, `Balance 95` (10:19); annotate `Lost Update`. Bottom `Ordered Runs`: one chain `08 / 100` → `09 / 120` → `10 / 115`, with arrows `Apply +20` and `Apply -5`; bracket each arrow `Conditional Commit`. Caption `Balance (M VND)`. Both requested at 10:00; lower chain represents business order after recovery from correct checkpoint 08, not a new claimed recovery timestamp. Optional gate `Check Predecessor` before each transition.

**Shows:** Serialization plus checking the predecessor prevents two calculations from being based on the same outdated state.

## `concurrent-day-lanes`

**Type:** Scheduling lanes + publication conflict inset.

Three rows `Slot 1`, `Slot 2`, `Slot 3`; four twenty-minute columns 06:00–06:20, 06:20–06:40, 06:40–07:00, 07:00–07:20. Place 12 cards `Nov 01` to `Nov 12` in any consistent order (one per slot per wave). Label `Ideal Finish` 07:20, `Deadline` 08:00. Separate inset for `Nov 03`: two `Attempt 7`/`Attempt 8` staging cards, arrow to `Day Lock` + `Check Revision`; `Revision 8` published, `Revision 7` rejected if older. No ordering arrows between different days; label `Per-day Progress`. Note that real durations can differ and retries may extend the schedule.

**Shows:** Bounded parallelism across independent days and serialized, version-checked publication within a single conflicting day are different constraints.

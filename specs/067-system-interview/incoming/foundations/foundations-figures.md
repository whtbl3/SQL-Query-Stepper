# Spec hình: area:foundations (bản 2, 2026-12-05)

Viết lại theo cách đã duyệt cho Modeling: mỗi hình đi theo **thứ tự dẫn dắt của một nguồn uy tín**
(thứ tự bước, cấu trúc hình), dùng dữ liệu và lời của Chalkline, không chép chữ hay ảnh của nguồn.
Mỗi mục ghi "Dẫn dắt theo".

Luật chung: nhãn trong hình bằng tiếng Anh; số lấy từ bài đọc (`system_content_foundations.py`);
số thêm vào gắn nhãn nhỏ "illustrative". Bảng hiện dòng dữ liệu thật. Mũi tên là đường nối thật.
Desktop only, vùng hình rộng khoảng 712px, các bước xếp dọc. Giá trị trong ô không xuống dòng.

## fd-window-partition

- Chủ đề: sql-for-de.
- Dẫn dắt theo: PostgreSQL Tutorial "3.5. Window Functions"
  (https://www.postgresql.org/docs/current/tutorial-window.html): hiện câu query, rồi bảng kết
  quả đủ mọi dòng của bảng gốc cộng thêm một cột; các dòng nhóm theo partition, trong mỗi
  partition xếp theo ORDER BY; ghi rằng dòng trùng giá trị sắp xếp thì thứ tự không xác định.
- Ý chính: window function giữ mọi dòng và chỉ thêm cột; khi trùng `updated_at`, chỉ
  `ROW_NUMBER` cho đúng một dòng số 1.
- Bố cục: ba khối xếp dọc.
  1. **Query.** Khối SQL: `ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY updated_at DESC) AS rn`
     trên `raw_orders`, kèm `RANK()` và `DENSE_RANK()` cùng OVER (ba cột kết quả).
  2. **Result: every input row is kept, three columns are added.** Bảng 5 dòng, xếp như kết
     quả PostgreSQL (theo order_id, rồi updated_at giảm dần). Một đường kẻ dày giữa hai partition,
     nhãn bên lề "partition order_id = 1001" / "partition order_id = 1002".
     Cột: order_id | status | updated_at | rn | rank | dense_rank.
     - 1001 | shipped | 2026-03-02 10:00 | 1 | 1 | 1
     - 1001 | shipped | 2026-03-02 10:00 | 2 | 1 | 1
     - 1001 | paid | 2026-03-01 09:00 | 3 | 3 | 2
     - 1002 | paid | 2026-03-01 09:30 | 1 | 1 | 1
     - 1002 | created | 2026-03-01 08:00 | 2 | 2 | 2
     (status và thời điểm illustrative.) Hai ô updated_at trùng của 1001 tô nhạt, nhãn sát bên
     "tie: resent copy". Hai ô rank = 1 tô cảnh báo. Dưới bảng một dòng nhỏ: "rn order inside a
     tie is not guaranteed; add a unique tie-breaker column to ORDER BY" (order_id không phân xử
     được vì nó cố định trong partition; Codex phát hiện 2026-12-05).
  3. **Filter rn = 1.** Bảng 2 dòng: 1001 shipped, 1002 paid (tô màu đúng), nhãn "one row per
     order". Cạnh đó một bảng nhỏ "rank = 1" có 3 dòng (hai dòng 1001, tô cảnh báo), nhãn
     "rank keeps both copies".
- Caption vi: "Window function giữ đủ 5 dòng và thêm cột; lọc rn = 1 còn mỗi đơn một dòng, lọc rank = 1 vẫn còn bản trùng."
- Caption en: "The window function keeps all 5 rows and adds columns; rn = 1 leaves one row per order, rank = 1 keeps the duplicate."

## fd-chunked-read

- Chủ đề: python-for-de.
- Dẫn dắt theo: pandas User Guide "Scaling to large datasets"
  (https://pandas.pydata.org/docs/user_guide/scale.html): ba cách theo đúng thứ tự Load less data
  → Use efficient datatypes → Use chunking. Ở cách đầu, nguồn so "Option 1: đọc hết rồi lọc cột"
  với "Option 2: chỉ đọc cột cần" và đo bộ nhớ của hai cách; cách cuối chia dữ liệu thành nhiều
  phần và xử lý từng phần một.
- Ý chính: cùng file 6 GB, máy 4 GB RAM: đọc hết thì bị kill; đọc ít cột, kiểu gọn, từng khúc
  thì chỉ một khúc nằm trong RAM.
- Bố cục: một thanh "RAM 4 GB" cố định ở mép phải mỗi khối để so; ba khối xếp dọc, đánh số như nguồn.
  1. **Load less data.** Trên cùng: file `deliveries.csv` 6 GB, 40 columns (số trong bài).
     Hai làn:
     - "Option 1: `pd.read_csv(path)[cols]`": thanh bộ nhớ dài hơn thanh RAM 4 GB, phần vượt tô
       cảnh báo, nhãn "loads all 40 columns first → Killed".
     - "Option 2: `pd.read_csv(path, usecols=cols)`": thanh ngắn, nhãn "reads 6 of 40 columns".
       Độ dài thanh: khoảng 6/40 thanh Option 1 (illustrative).
  2. **Use efficient datatypes.** Bảng 2 dòng: cột `province` (34 distinct values, số trong bài):
     object → category, hai thanh bộ nhớ, thanh category ngắn hơn nhiều (tỷ lệ illustrative).
  3. **Use chunking.** `pd.read_csv(path, usecols=cols, chunksize=500_000)`. File bên trái chia
     thành các khúc "chunk 1, chunk 2, …, chunk n" (500,000 rows mỗi khúc). Chỉ một khúc nằm
     trong thanh RAM, nhãn "one chunk in memory". Mũi tên ra các file `part-0001.parquet`,
     `part-0002.parquet`, …. Dòng nhỏ dưới: "fits row-by-row cleaning; not global sorts or joins"
     (bài đọc).
- Caption vi: "Theo thứ tự của pandas: đọc ít cột, dùng kiểu gọn, rồi đọc từng khúc; bộ nhớ chỉ còn giữ một khúc."
- Caption en: "In the pandas order: read fewer columns, use compact types, then read in chunks; memory holds one chunk at a time."

## fd-github-flow

- Chủ đề: git-workflow.
- Dẫn dắt theo: Pro Git "3.4 Branching Workflows", mục Topic Branches
  (https://git-scm.com/book/en/v2/Git-Branching-Branching-Workflows): đồ thị commit, nhánh
  ngắn tách từ main, có vài commit, gộp lại rồi xóa; GitHub Docs "GitHub flow"
  (https://docs.github.com/en/get-started/using-github/github-flow): các bước đánh số theo thứ tự.
- Ý chính: nhánh chỉ sống cho một việc; pull request là nơi review và CI chạy trước khi gộp.
- Bố cục: hai phần xếp dọc.
  1. **Commit graph** (kiểu hình của Pro Git: chấm là commit, mũi tên trỏ về commit cha).
     Đường `main`: C1 → C2 → … → M (merge commit). Từ C2 tách nhánh `fix-duplicate-orders`
     với 3 commit (F1, F2, F3), rồi nhập vào M. Nhãn nhánh đặt ở commit cuối như Pro Git;
     sau M, nhãn `fix-duplicate-orders` gạch nét đứt, ghi "deleted after merge".
     Trên đoạn F1–F3 một khung "Pull request" ôm các commit, hai huy hiệu "review" và "CI".
  2. **Steps** (GitHub flow): 5 ô đánh số xếp ngang hoặc hai hàng, mỗi ô có đường mảnh nối lên
     đúng chỗ trên đồ thị:
     1 Create a branch (→ chỗ tách ở C2) · 2 Commit small changes (→ F1–F3) · 3 Open a pull
     request: review + CI (→ khung PR) · 4 Address comments, merge (→ M) · 5 Delete the branch
     (→ nhãn nét đứt).
- Bỏ ô `.gitignore` của bản cũ: nguồn không đặt nó trong luồng này, và bài đọc có mục riêng ngay sau hình.
- Caption vi: "Nhánh tách từ main cho một việc, qua pull request có review và CI, gộp vào main rồi xóa."
- Caption en: "A branch leaves main for one piece of work, goes through a reviewed and tested pull request, merges and is deleted."

## fd-docker-layers

- Chủ đề: docker-basics.
- Dẫn dắt theo: Docker Docs "Docker build cache", mục How the build cache works
  (https://docs.docker.com/build/cache/): hiện Dockerfile; mỗi lệnh là một layer, vẽ thành chồng
  layer; sửa một file thì layer COPY của nó mất cache, và mọi layer phía sau phải chạy lại.
- Ý chính: lệnh `pip install` đặt sau hay trước bước copy code quyết định một lần sửa code mất 6
  phút hay khoảng 10 giây.
- Bố cục: ba khối xếp dọc.
  1. **Each instruction is a layer.** Trái: Dockerfile của bài đọc (6 dòng, FROM … CMD). Phải:
     chồng layer tương ứng, layer đầu ở dưới cùng như hình của Docker, mỗi lệnh nối bằng đường
     mảnh tới đúng layer.
  2. **Edit `src/load_orders.py`, Dockerfile starts with `COPY . .`.** Chồng layer: FROM
     (cached) · WORKDIR (cached) · `COPY . .` (changed, tô cảnh báo) · `RUN pip install` (rerun,
     tô cảnh báo) · CMD (rerun). Một ngoặc dọc bên cạnh từ `COPY . .` lên trên cùng, nhãn
     "this layer and every layer after it rebuild". Kết quả: "≈ 6 minutes" (bài đọc).
  3. **Same edit, `requirements.txt` copied first.** FROM · WORKDIR · `COPY requirements.txt` ·
     `RUN pip install` (cả bốn cached, tô màu đúng) · `COPY src/` (changed) · CMD (rerun).
     Ngoặc dọc chỉ ôm hai layer cuối. Kết quả: "≈ 10 seconds" (bài đọc).
- Caption vi: "Một layer đổi thì mọi layer sau nó chạy lại; copy requirements.txt và cài package trước code để lần sửa code chỉ build lại phần cuối."
- Caption en: "When a layer changes, every layer after it reruns; copy requirements.txt and install before the code so a code edit rebuilds only the end."

## fd-pipefail

- Chủ đề: linux-bash.
- Dẫn dắt theo: bash(1), mục Pipelines (https://man7.org/linux/man-pages/man1/bash.1.html):
  nêu luật trước, "mã thoát của pipeline là của lệnh cuối, trừ khi bật pipefail; bật pipefail thì
  là mã khác 0 của lệnh bên phải nhất, hoặc 0 nếu mọi lệnh thành công"; crontab(5)
  (https://man7.org/linux/man-pages/man5/crontab.5.html): dòng crontab với năm trường thời gian
  ghi tên từng trường.
- Ý chính: không có pipefail, export lỗi giữa chừng vẫn cho pipeline mã 0, và bước load chạy trên
  file thiếu.
- Bố cục: ba khối xếp dọc.
  1. **The pipeline.** Dòng lệnh của bài:
     `python export_orders.py | gzip > /data/orders.csv.gz`. Dưới: hai hộp nối bằng ống "|":
     `export_orders.py` (exit 1, viền đỏ, nhãn "connection lost at row 600,000", số trong bài)
     và `gzip` (exit 0, viền xanh). Mã exit 1 illustrative.
  2. **Pipeline status, two rules.** Hai hàng, mỗi hàng: luật một dòng → ô status → dòng tiếp theo
     của script.
     - "default: status of the last command" → status 0 → `load_to_warehouse.py` chạy (tô cảnh
       báo), nhãn "loads a partial file; cron sees success".
     - "pipefail: rightmost non-zero status" → status 1 → với `set -e` script dừng (tô màu
       đúng), nhãn "load never runs".
  3. **Scheduling.** Dòng crontab của bài:
     `0 2 * * * flock -n /tmp/orders.lock /opt/jobs/run_orders.sh >> /var/log/orders.log 2>&1`.
     Năm trường đầu có nhãn dưới theo crontab(5): minute · hour · day of month · month · day of
     week. Nhãn dưới `flock -n`: "skip if the last run still holds the lock"; dưới `>> … 2>&1`:
     "append stdout and stderr to a log".
- Caption vi: "Mặc định pipeline lấy mã của lệnh cuối nên gzip che lỗi của export; pipefail lấy mã lỗi và set -e dừng trước bước load."
- Caption en: "By default a pipeline takes the last command's status, so gzip hides the export failure; pipefail keeps the error and set -e stops before the load."

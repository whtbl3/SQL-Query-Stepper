"""Copied from specs/067-system-interview/incoming/foundations/ for local review (2026-12-05).
Figures without a component yet are left out here; the incoming file keeps the ::fig lines.
"""

"""System Design content (spec 067): the Foundations area.

Written 2026-12-05 by Claude Opus 5.5 from official docs (PostgreSQL, Python, pandas, Git, GitHub,
Docker, Bash man page on man7.org). Running example: the data team of the home-goods shop from the Modeling
area, with a nightly job that loads orders from PostgreSQL into the warehouse. Numbers are
illustrative.
"""

from system_content import J, M, S, bilingual, opt, vi

G = "area:foundations"


def P(slug: str) -> str:
    return f"{G}/{slug}"


def src(title: str, url: str, note: str) -> dict:
    return {"title": title, "url": url, "note": note}


PG = "https://www.postgresql.org/docs/current"
SRC_PG_WINDOW_TUT = src("Window Functions tutorial (PostgreSQL)", f"{PG}/tutorial-window.html", "What a window function is and how PARTITION BY and ORDER BY work.")
SRC_PG_WINDOW_FN = src("Window Functions (PostgreSQL)", f"{PG}/functions-window.html", "row_number, rank, dense_rank, lag, lead and their exact behaviour.")
SRC_PG_FRAME = src("Window Function Calls (PostgreSQL)", f"{PG}/sql-expressions.html#SYNTAX-WINDOW-FUNCTIONS", "Frame clauses and the default frame.")
SRC_PG_WITH = src("WITH Queries (PostgreSQL)", f"{PG}/queries-with.html", "CTEs, recursive CTEs, MATERIALIZED and NOT MATERIALIZED.")
SRC_PG_JOIN = src("Table Expressions: joined tables (PostgreSQL)", f"{PG}/queries-table-expressions.html", "Inner and outer joins and how unmatched rows are filled with NULL.")
SRC_PY_VENV = src("venv (Python docs)", "https://docs.python.org/3/library/venv.html", "Isolated environments per project.")
SRC_PY_LOG = src("Logging HOWTO (Python docs)", "https://docs.python.org/3/howto/logging.html", "When to use logging instead of print; getLogger(__name__).")
SRC_PY_GEN = src("Functional Programming HOWTO: generators (Python docs)", "https://docs.python.org/3/howto/functional.html", "Generators return an iterator that yields one value at a time.")
SRC_PD_SCALE = src("Scaling to large datasets (pandas)", "https://pandas.pydata.org/docs/user_guide/scale.html", "Load less data, use efficient dtypes, use chunking.")
SRC_PD_IO = src("IO tools (pandas)", "https://pandas.pydata.org/docs/user_guide/io.html", "read_csv options including chunksize, usecols and dtype.")
SRC_GIT_BRANCH = src("Branching Workflows (Pro Git)", "https://git-scm.com/book/en/v2/Git-Branching-Branching-Workflows", "Long-running and short-lived topic branches.")
SRC_GH_FLOW = src("GitHub flow (GitHub Docs)", "https://docs.github.com/en/get-started/using-github/github-flow", "Branch, commit, open a pull request, review, merge, delete the branch.")
SRC_GH_PR = src("About pull requests (GitHub Docs)", "https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/proposing-changes-to-your-work-with-pull-requests/about-pull-requests", "Proposing and reviewing changes.")
SRC_GH_SECRET = src("Removing sensitive data from a repository (GitHub Docs)", "https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository", "Revoke or rotate a leaked secret first; rewriting history has side effects.")
SRC_GITIGNORE = src("gitignore (Git docs)", "https://git-scm.com/docs/gitignore", "Ignore patterns; files already tracked are not affected.")
SRC_DK_OVERVIEW = src("What is a container? (Docker Docs)", "https://docs.docker.com/get-started/docker-overview/", "Images and containers; packaging an app with what it needs.")
SRC_DK_BEST = src("Building best practices (Docker Docs)", "https://docs.docker.com/build/building/best-practices/", "Multi-stage builds, pinning base images, build cache.")
SRC_DK_MULTI = src("Multi-stage builds (Docker Docs)", "https://docs.docker.com/build/building/multi-stage/", "Build in one stage, copy only the result into the final stage.")
SRC_DK_CACHE = src("Docker build cache (Docker Docs)", "https://docs.docker.com/build/cache/", "When a layer changes, every later layer is rebuilt.")
SRC_DK_VOL = src("Volumes (Docker Docs)", "https://docs.docker.com/engine/storage/volumes/", "Persistent data managed by Docker.")
SRC_DK_COMPOSE = src("Docker Compose overview (Docker Docs)", "https://docs.docker.com/compose/", "Define and run multi-container apps.")
SRC_BASH_SET = src("bash(1): the set builtin (man7.org)", "https://man7.org/linux/man-pages/man1/bash.1.html#SHELL_BUILTIN_COMMANDS", "set -e and its exceptions; pipefail is off by default.")
SRC_CRONTAB = src("crontab(5) (man7.org)", "https://man7.org/linux/man-pages/man5/crontab.5.html", "The five time fields of a cron entry.")
SRC_FLOCK = src("flock(1) (man7.org)", "https://man7.org/linux/man-pages/man1/flock.1.html", "Run a command while holding a file lock.")


NODES = [
    {
        "id": G,
        "kind": "group",
        "title": vi("Nền tảng"),
        "summary": bilingual(
            "Các kỹ năng hằng ngày của Data Engineer: SQL, Python, Git, Docker và shell. Phỏng vấn nào cũng kiểm tra.",
            "The everyday skills of a data engineer: SQL, Python, Git, Docker and the shell. Every interview checks them.",
        ),
        "reading": bilingual(
            """
## Vì sao cần học phần này

Team data của cửa hàng đồ gia dụng có một job chạy mỗi đêm. Job lấy đơn hàng mới từ PostgreSQL, làm sạch bằng Python, nạp vào kho phân tích, rồi chạy vài câu SQL để dựng bảng báo cáo. Code nằm trên Git. Job chạy trong một Docker container, do cron gọi lúc 2 giờ sáng.

Chỉ một job, nhưng đã đụng tới năm kỹ năng. Lỗi thường không nằm ở thuật toán khó, mà ở những chỗ cơ bản. Ví dụ: câu SQL đếm trùng vì join sai, script Python hết bộ nhớ khi file to lên, ai đó commit mật khẩu lên Git, image chạy được trên máy mình nhưng không chạy trên server, cron báo "thành công" dù script đã lỗi giữa chừng.

## Các chủ đề

1. **SQL cho Data Engineer**: window function, CTE, join, và những lỗi làm số liệu sai mà không báo lỗi.
2. **Python cho Data Engineer**: xử lý file lớn mà không hết bộ nhớ, môi trường riêng, logging.
3. **Git workflow**: branch, pull request, và những thứ không được đưa lên repo.
4. **Docker cơ bản**: image, container, Dockerfile, volume. Vì sao image nên nhỏ và build nhanh.
5. **Linux và Bash**: viết script dừng đúng khi lỗi, lên lịch bằng cron, không cho hai lần chạy chồng nhau.

## Nên học theo thứ tự nào

SQL và Python đi trước, vì đó là hai thứ bạn viết mỗi ngày và phỏng vấn nào cũng có bài tập. Git đi tiếp theo: code chỉ có ích khi cả team cùng sửa được mà không đè lên nhau. Docker và Bash đi sau cùng. Chúng quyết định job có chạy được trên server lúc không ai ngồi canh hay không. Học xong năm chủ đề, bạn đọc được một job hằng đêm từ đầu tới cuối và biết nó có thể hỏng ở đâu. Case ở cuối mảng ghép cả năm phần vào một tình huống.

Mỗi bài dùng chung job hằng đêm ở trên làm ví dụ. Các con số là minh họa. Phần này không thay cho tài liệu đầy đủ của từng công cụ. Nó tập trung vào những gì hay hỏi trong phỏng vấn và hay hỏng khi chạy thật.

Liên quan: nhóm pattern Idempotency nói kỹ hơn về việc chạy lại job an toàn. Trang công cụ Airflow nói về lên lịch ở quy mô lớn hơn cron.
""",
            """
## Why this matters

The home-goods shop's data team has a nightly job. It pulls new orders from PostgreSQL, cleans them with Python, loads them into the warehouse, then runs some SQL to build report tables. The code lives in Git. The job runs in a Docker container that cron starts at 2 a.m.

One job, five skills. Failures rarely come from hard algorithms. They come from the basics: SQL that double-counts because of a bad join, a Python script that runs out of memory when the file grows, a password committed to Git, an image that runs on a laptop but not on the server, cron reporting "success" after the script failed halfway.

## The topics

1. **SQL for data engineers**: window functions, CTEs, joins, and the mistakes that make numbers wrong without any error.
2. **Python for data engineers**: handling big files without running out of memory, isolated environments, logging.
3. **Git workflow**: branches, pull requests, and what must never go into the repo.
4. **Docker basics**: images, containers, Dockerfiles, volumes; why images should be small and fast to build.
5. **Linux and Bash**: scripts that stop on errors, scheduling with cron, preventing overlapping runs.

## Suggested order

SQL and Python come first: you write them every day and every interview has an exercise on them. Git comes next, because code is only useful when the whole team can change it without overwriting each other. Docker and Bash come last; they decide whether the job runs on a server when nobody is watching. After the five topics you can read a nightly job end to end and know where it can break. The case at the end of the area puts all five together.

Every topic uses the nightly job above. Numbers are illustrative. This is not a replacement for each tool's documentation; it focuses on what interviews ask and what breaks in real runs.

Related: the Idempotency pattern family goes deeper on safe reruns. The Airflow tool page covers scheduling beyond cron.
""",
        ),
        "subgroups": [
            {"label": bilingual("Ngôn ngữ", "Languages"), "items": ["sql-for-de", "python-for-de"]},
            {"label": bilingual("Công cụ làm việc", "Working tools"), "items": ["git-workflow", "docker-basics", "linux-bash"]},
        ],
        "sources": [SRC_PG_WINDOW_TUT, SRC_PY_LOG, SRC_GH_FLOW, SRC_DK_OVERVIEW, SRC_BASH_SET],
    },
    {
        "id": P("sql-for-de"),
        "kind": "pattern",
        "group": G,
        "title": vi("SQL cho Data Engineer"),
        "summary": bilingual(
            "Window function, CTE và join là ba công cụ hay dùng nhất, và cũng là ba chỗ dễ làm số liệu sai mà không báo lỗi.",
            "Window functions, CTEs and joins are the three most used tools, and the three easiest ways to get wrong numbers with no error.",
        ),
        "reading": bilingual(
            """
## Vấn đề: bảng đơn hàng có bản trùng

Job hằng đêm chép bảng `orders` từ PostgreSQL sang kho phân tích. Hệ thống nguồn đôi khi gửi lại cùng một đơn với trạng thái mới. Sau một tuần, bảng đích có 2,04 triệu dòng cho 2 triệu đơn. Báo cáo doanh thu cao hơn thực tế 2%, và không câu query nào báo lỗi.

Muốn sửa, cần giữ lại đúng một dòng mới nhất cho mỗi đơn. Đây là bài toán SQL hay gặp nhất trong phỏng vấn Data Engineer.

## Window function

**Window function** tính một giá trị trên một nhóm dòng có liên quan tới dòng hiện tại. Khác với `GROUP BY`, nó **không gộp dòng lại**: mỗi dòng vẫn giữ nguyên, chỉ được thêm một cột kết quả. Nhóm dòng được chia bằng `PARTITION BY`, và thứ tự trong nhóm do `ORDER BY` quyết định.

Lọc bản trùng, giữ dòng mới nhất cho mỗi đơn:

```sql
WITH ranked AS (
  SELECT *,
         ROW_NUMBER() OVER (
           PARTITION BY order_id
           ORDER BY updated_at DESC
         ) AS rn
  FROM raw_orders
)
SELECT * FROM ranked WHERE rn = 1;
```

Ba hàm xếp hạng khác nhau ở cách xử lý giá trị bằng nhau. `ROW_NUMBER` đánh số 1, 2, 3 và không bao giờ trùng. `RANK` cho các dòng bằng nhau cùng hạng rồi nhảy cóc: 1, 1, 3. `DENSE_RANK` cũng cho cùng hạng nhưng không nhảy: 1, 1, 2. Khi lọc bản trùng, dùng `ROW_NUMBER`, vì `RANK` sẽ giữ lại hai dòng nếu hai bản có cùng `updated_at`.

`LAG` và `LEAD` lấy giá trị của dòng trước hoặc sau trong nhóm, ví dụ so doanh thu hôm nay với hôm qua. Mặc định chúng lấy cách một dòng, và trả NULL khi không có dòng đó.

**Frame** là tập dòng mà một hàm tổng hợp nhìn thấy. Có `ORDER BY` mà không ghi frame thì mặc định là từ đầu nhóm tới dòng hiện tại, **tính cả các dòng có cùng giá trị sắp xếp**. Vì thế `SUM(amount) OVER (ORDER BY order_date)` cộng dồn theo ngày: mọi đơn cùng ngày nhận cùng một con số. Muốn cộng dồn từng dòng một, ghi rõ `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`.

## CTE

**CTE** (`WITH ... AS`) đặt tên cho một câu query con, như một bảng tạm chỉ sống trong một câu lệnh. CTE giúp chia câu query dài thành từng bước có tên, đọc từ trên xuống. Trong PostgreSQL, CTE không đệ quy thường được gộp vào câu cha để tối ưu. Có thể ép tính riêng bằng `MATERIALIZED`. CTE đệ quy (`WITH RECURSIVE`) dùng để đi qua cây, ví dụ cây danh mục sản phẩm.

## Join

`INNER JOIN` chỉ giữ dòng khớp ở cả hai bên. `LEFT JOIN` giữ mọi dòng bên trái, bên phải không khớp thì điền NULL. Hai lỗi hay gặp nhất:

- **Join làm nhân dòng.** Join `orders` với `payments` khi một đơn có hai lần thanh toán: đơn đó thành hai dòng, `SUM(order_amount)` bị cộng hai lần. Trước khi join, hãy hỏi: khóa join có duy nhất ở bên kia không?
- **LEFT JOIN thành INNER JOIN.** Viết `WHERE p.status = 'paid'` sau `LEFT JOIN payments p`: dòng không có thanh toán có `p.status` là NULL và bị lọc mất. Điều kiện của bảng bên phải phải đặt trong `ON`.

::fig fd-window-partition

## Sai ở đâu

| Thời điểm | Việc xảy ra | Người dùng thấy gì |
|---|---|---|
| Thứ Hai | Nguồn gửi lại 40.000 đơn có trạng thái mới | Chưa thấy gì |
| Thứ Ba | Báo cáo dùng `SUM` trên `raw_orders` | Doanh thu cao hơn 2% |
| Thứ Tư | Thử sửa bằng `RANK()` thay `ROW_NUMBER()` | Vẫn còn 300 đơn trùng do cùng `updated_at` |
| Thứ Năm | Dùng `ROW_NUMBER`, thêm một cột duy nhất (như `ingested_id`) vào ORDER BY để lần chạy nào cũng chọn cùng một dòng | Doanh thu đúng |

## Trade-off và khi nào chọn cách khác

Lọc bản trùng bằng window function mỗi lần đọc thì đơn giản, nhưng tốn công khi bảng lớn. Khi dữ liệu nhiều, nên lọc một lần lúc nạp: dùng `MERGE` theo `order_id`, để bảng đích chỉ còn một dòng cho mỗi đơn. Nhóm pattern Idempotency có Merger nói về cách này.

## Phỏng vấn hay hỏi gì

- *"Lấy đơn mới nhất của mỗi khách."* `ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY ordered_at DESC)` rồi lọc `rn = 1`. Nói thêm cách xử lý khi hai đơn trùng thời điểm.
- *"RANK khác DENSE_RANK thế nào?"* Cho ví dụ 1, 1, 3 và 1, 1, 2.
- *"Vì sao tổng doanh thu tăng sau khi join?"* Khóa join không duy nhất. Gộp bảng bên kia theo khóa trước rồi mới join.
""",
            """
## The problem: the orders table has duplicates

The nightly job copies `orders` from PostgreSQL to the warehouse. The source sometimes resends an order with a new status. After a week the target has 2.04 million rows for 2 million orders. Revenue reports are 2% too high, and no query raises an error.

To fix it, keep exactly one, latest row per order. It is the most common SQL problem in data engineering interviews.

## Window functions

A **window function** computes a value over a set of rows related to the current row. Unlike `GROUP BY`, it **does not collapse rows**: every row stays, it just gains a result column. `PARTITION BY` splits the rows into groups and `ORDER BY` sets the order inside each group.

Deduplicate, keeping the latest row per order:

```sql
WITH ranked AS (
  SELECT *,
         ROW_NUMBER() OVER (
           PARTITION BY order_id
           ORDER BY updated_at DESC
         ) AS rn
  FROM raw_orders
)
SELECT * FROM ranked WHERE rn = 1;
```

The three ranking functions differ on ties. `ROW_NUMBER` numbers 1, 2, 3 and never repeats. `RANK` gives ties the same rank and then skips: 1, 1, 3. `DENSE_RANK` gives ties the same rank without skipping: 1, 1, 2. For deduplication use `ROW_NUMBER`; `RANK` keeps two rows when two copies share the same `updated_at`.

`LAG` and `LEAD` read a value from the previous or next row in the group, for example today's revenue against yesterday's. By default they look one row away and return NULL when there is no such row.

The **frame** is the set of rows an aggregate sees. With `ORDER BY` and no frame clause, the default runs from the start of the partition to the current row, **including rows that tie on the sort value**. So `SUM(amount) OVER (ORDER BY order_date)` is a running total by day: every order on the same day gets the same number. For a row-by-row running total, write `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`.

## CTEs

A **CTE** (`WITH ... AS`) names a subquery, like a temporary table that lives for one statement. CTEs break a long query into named steps you read top to bottom. In PostgreSQL a non-recursive CTE is usually folded into the parent query for optimisation; `MATERIALIZED` forces it to be computed separately. Recursive CTEs (`WITH RECURSIVE`) walk trees, such as a product category tree.

## Joins

`INNER JOIN` keeps only rows that match on both sides. `LEFT JOIN` keeps every left row and fills NULL where the right side has no match. The two most common mistakes:

- **A join that multiplies rows.** Join `orders` to `payments` when one order has two payments: the order becomes two rows and `SUM(order_amount)` counts it twice. Before joining, ask: is the join key unique on the other side?
- **A LEFT JOIN that turns into an INNER JOIN.** Write `WHERE p.status = 'paid'` after `LEFT JOIN payments p`: rows without a payment have `p.status` NULL and get filtered out. Conditions on the right table belong in `ON`.

::fig fd-window-partition

## What goes wrong

| When | What happens | What users see |
|---|---|---|
| Monday | Source resends 40,000 orders with new statuses | Nothing yet |
| Tuesday | Report uses `SUM` on `raw_orders` | Revenue 2% too high |
| Wednesday | "Fix" with `RANK()` instead of `ROW_NUMBER()` | 300 orders still duplicated on equal `updated_at` |
| Thursday | `ROW_NUMBER`, with a unique column (such as `ingested_id`) added to ORDER BY so every run picks the same row | Revenue is right |

## Trade-offs and alternatives

Deduplicating with a window function on every read is simple but costly on large tables. With more data, deduplicate once at load time: `MERGE` on `order_id` so the target keeps one row per order. The Idempotency pattern family covers this as Merger.

## What interviews ask

- *"Get each customer's latest order."* `ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY ordered_at DESC)`, filter `rn = 1`, and say how you handle two orders at the same time.
- *"How do RANK and DENSE_RANK differ?"* Give 1, 1, 3 and 1, 1, 2.
- *"Why did total revenue go up after a join?"* The join key is not unique. Aggregate the other table by key first, then join.
""",
        ),
        "sources": [SRC_PG_WINDOW_TUT, SRC_PG_WINDOW_FN, SRC_PG_FRAME, SRC_PG_WITH, SRC_PG_JOIN],
    },
    {
        "id": P("python-for-de"),
        "kind": "pattern",
        "group": G,
        "title": vi("Python cho Data Engineer"),
        "summary": bilingual(
            "Viết script xử lý được file lớn hơn RAM, chạy giống nhau trên mọi máy, và để lại log đủ để biết nó hỏng ở đâu.",
            "Write scripts that handle files bigger than RAM, run the same on every machine and leave enough logs to see where they broke.",
        ),
        "reading": bilingual(
            """
## Vấn đề: script chạy tốt cho tới khi file to lên

Job hằng đêm có bước đọc file CSV đơn hàng do đơn vị giao hàng gửi. Lúc đầu file khoảng 200 MB, script đọc cả file bằng `pd.read_csv()` rồi làm sạch. Mùa khuyến mãi, file lên 6 GB. Container có 4 GB RAM. Script bị hệ điều hành dừng vì hết bộ nhớ, và log chỉ có một dòng `Killed`.

Python là ngôn ngữ chính của Data Engineer để làm phần "keo": gọi API, đọc file, làm sạch, gọi database. Code ngắn, nhưng phải chịu được dữ liệu to dần và chạy không có người canh.

## Xử lý dữ liệu lớn hơn bộ nhớ

Tài liệu pandas nêu ba cách chính, theo thứ tự nên thử:

1. **Đọc ít dữ liệu hơn.** Chỉ lấy cột cần bằng `usecols`. File 40 cột mà chỉ cần 6 thì bộ nhớ giảm đáng kể. Với Parquet, lọc cột và lọc dòng ngay lúc đọc.
2. **Dùng kiểu dữ liệu gọn hơn.** Cột chữ ít giá trị khác nhau, như `province` có 34 tỉnh thành, đổi sang kiểu `category` tốn ít bộ nhớ hơn nhiều so với chuỗi thường.
3. **Chia thành từng khúc.** `pd.read_csv(path, chunksize=500_000)` trả về từng khúc 500.000 dòng thay vì cả file. Xử lý xong khúc nào thì ghi ra và bỏ khúc đó. Cách này hợp khi các khúc không cần biết về nhau, ví dụ làm sạch từng dòng. Nó không hợp khi cần sắp xếp hay join toàn bộ.

Khi khúc vẫn không đủ, đó là dấu hiệu nên chuyển sang công cụ khác: DuckDB, Polars, Spark, hoặc để kho phân tích làm phép biến đổi bằng SQL.

Với dữ liệu không phải bảng, ví dụ đọc từng dòng log, Python có sẵn **generator**: hàm dùng `yield` để trả từng giá trị một thay vì dựng cả danh sách. Đọc file 6 GB từng dòng bằng generator chỉ tốn bộ nhớ của một dòng.

::fig fd-chunked-read

## Chạy giống nhau trên mọi máy

Mỗi project nên có **môi trường ảo** riêng (`python -m venv .venv`), để package của project này không đụng project khác hay Python của hệ thống. Ghi phiên bản package vào file, như `requirements.txt` hoặc `pyproject.toml` kèm lock file. Nhờ vậy server cài đúng phiên bản đã chạy thử trên máy bạn. Không ghi phiên bản thì một ngày `pip install` kéo về pandas bản mới, và script hỏng mà code không đổi một dòng.

## Log để biết hỏng ở đâu

Tài liệu Python phân biệt rõ: `print()` dùng cho output bình thường của một lệnh, còn **logging** dùng để ghi lại sự kiện khi chương trình chạy. Mỗi file tạo logger bằng `logging.getLogger(__name__)`, rồi ghi ở mức `info`, `warning`, `error`. Một dòng log tốt cho biết bước nào, xử lý bao nhiêu dòng, mất bao lâu, ví dụ: `loaded 1,204,331 rows from orders_2026-03-01.csv in 48s`. Khi lỗi, dùng `logger.exception(...)` để giữ cả traceback.

## Sai ở đâu

| Thời điểm | Việc xảy ra | Người dùng thấy gì |
|---|---|---|
| 01:00 | File giao hàng 6 GB về, gấp 30 lần bình thường | Chưa thấy gì |
| 02:00 | Script `read_csv` cả file trong container 4 GB | Process bị dừng, log chỉ có `Killed` |
| 08:00 | Dashboard giao hàng không có số của hôm qua | Team vận hành hỏi data team |
| 10:00 | Đổi sang `usecols` + `chunksize`, thêm log mỗi khúc | Job chạy xong, dùng khoảng 1 GB RAM |

## Trade-off và khi nào chọn cách khác

Đọc từng khúc tiết kiệm bộ nhớ, nhưng code phức tạp hơn, và mọi phép tính cần nhìn toàn bộ dữ liệu phải làm khác đi. Nếu dữ liệu đã nằm trong database hay kho phân tích, thường đơn giản và nhanh hơn khi để SQL làm, thay vì kéo dữ liệu ra Python.

## Phỏng vấn hay hỏi gì

- *"Xử lý file 50 GB trên máy 8 GB RAM thế nào?"* Đọc ít cột, kiểu gọn, chia khúc. Nếu cần sắp xếp hay join toàn bộ thì chuyển sang DuckDB, Spark hoặc SQL.
- *"Generator khác list thế nào?"* Generator sinh từng giá trị khi được hỏi tới, không giữ cả danh sách trong bộ nhớ.
- *"Làm sao script chạy giống nhau trên máy bạn và trên server?"* Môi trường ảo, ghi chặt phiên bản package, và tốt hơn nữa là chạy trong container.
""",
            """
## The problem: a script that works until the file grows

The nightly job reads a CSV of deliveries from the courier. At first the file is about 200 MB; the script reads it whole with `pd.read_csv()` and cleans it. During a sale it grows to 6 GB. The container has 4 GB of RAM. The operating system kills the script for running out of memory, and the log says only `Killed`.

Python is the data engineer's main "glue" language: calling APIs, reading files, cleaning, talking to databases. The code is short, but it must survive growing data and run with nobody watching.

## Handling data bigger than memory

The pandas docs give three main options, in the order to try them:

1. **Load less data.** Read only the needed columns with `usecols`. A 40-column file where you need 6 uses far less memory. With Parquet, filter columns and rows while reading.
2. **Use more compact types.** A text column with few distinct values, such as `province` with 34 values, takes much less memory as `category` than as plain strings.
3. **Process in chunks.** `pd.read_csv(path, chunksize=500_000)` returns 500,000-row chunks instead of the whole file. Write each chunk out and drop it. This fits work where chunks do not need each other, such as row-by-row cleaning; it does not fit global sorts or joins.

When chunks are not enough, it is time for another tool: DuckDB, Polars, Spark, or letting the warehouse do the transformation in SQL.

For non-tabular data, such as reading log lines, Python has **generators**: functions that use `yield` to hand back one value at a time instead of building a whole list. Reading a 6 GB file line by line through a generator costs the memory of one line.

::fig fd-chunked-read

## Running the same everywhere

Each project should have its own **virtual environment** (`python -m venv .venv`) so its packages do not clash with other projects or the system Python. Record package versions in a file (`requirements.txt`, or `pyproject.toml` with a lock file) so the server installs exactly what you tested. Without versions, one day `pip install` pulls a new pandas and the script breaks without a single code change.

## Logs that show where it broke

The Python docs draw the line clearly: `print()` is for a command's normal output; **logging** records events while a program runs. Each module creates a logger with `logging.getLogger(__name__)` and writes at `info`, `warning` or `error`. A good log line says which step, how many rows, how long: `loaded 1,204,331 rows from orders_2026-03-01.csv in 48s`. On failure, `logger.exception(...)` keeps the traceback.

## What goes wrong

| When | What happens | What users see |
|---|---|---|
| 01:00 | 6 GB courier file arrives, 30 times normal | Nothing yet |
| 02:00 | Script reads the whole file in a 4 GB container | Process killed, log says only `Killed` |
| 08:00 | Delivery dashboard has no numbers for yesterday | Operations asks the data team |
| 10:00 | Switch to `usecols` + `chunksize`, log each chunk | Job finishes using about 1 GB |

## Trade-offs and alternatives

Chunking saves memory but makes the code more complex, and anything that needs all the data at once must be done differently. If the data already sits in a database or warehouse, it is usually simpler and faster to let SQL do the work than to pull it into Python.

## What interviews ask

- *"How do you process a 50 GB file on an 8 GB machine?"* Fewer columns, compact types, chunks; for global sorts or joins, DuckDB, Spark or SQL.
- *"How does a generator differ from a list?"* It produces values on demand instead of holding them all in memory.
- *"How do you make a script run the same on your laptop and the server?"* Virtual environments, pinned package versions, and better still a container.
""",
        ),
        "sources": [SRC_PD_SCALE, SRC_PD_IO, SRC_PY_GEN, SRC_PY_VENV, SRC_PY_LOG],
    },
    {
        "id": P("git-workflow"),
        "kind": "pattern",
        "group": G,
        "title": vi("Git workflow"),
        "summary": bilingual(
            "Làm việc trên branch ngắn hạn, gộp qua pull request có review, và không bao giờ đưa mật khẩu hay dữ liệu lên repo.",
            "Work on short-lived branches, merge through reviewed pull requests, and never put passwords or data in the repo.",
        ),
        "reading": bilingual(
            """
## Vấn đề: mật khẩu database nằm trên GitHub

Một bạn mới vào team sửa job hằng đêm. Để chạy thử, bạn tạo file `.env` chứa mật khẩu database production, rồi `git add .` và push. Hai tuần sau, công cụ quét secret của GitHub gửi cảnh báo. Lúc này mật khẩu đã nằm trong lịch sử repo, ai có quyền đọc repo đều thấy được.

Git là nơi chứa code của pipeline: SQL, Python, cấu hình dbt, Dockerfile. Data Engineer dùng Git hằng ngày giống developer, nhưng có thêm hai rủi ro riêng: secret để kết nối database, và file dữ liệu bị đưa nhầm lên repo.

## Branch ngắn hạn

Sách Pro Git mô tả hai loại branch. **Long-running branch** như `main` sống suốt đời project. **Topic branch** sinh ra cho một việc, ví dụ `fix-duplicate-orders`, gộp vào rồi xóa, có khi trong cùng một ngày. Branch càng sống lâu thì càng lệch xa `main`, và lúc gộp càng nhiều xung đột.

## GitHub flow

GitHub mô tả một quy trình gọn:

1. Tạo branch từ `main`, đặt tên ngắn và rõ việc.
2. Commit từng thay đổi nhỏ, message nói rõ đã làm gì.
3. Mở **pull request**. Người khác đọc thay đổi, góp ý, và CI chạy test.
4. Sửa theo góp ý, rồi gộp vào `main`.
5. Xóa branch.

Với pipeline dữ liệu, pull request là chỗ bắt lỗi rẻ nhất. Người review thấy được câu SQL đổi grain, hay một cột bị bỏ, trước khi nó chạy trên dữ liệu thật.

::fig fd-github-flow

## Không đưa gì lên repo

File `.gitignore` liệt kê những thứ Git bỏ qua: `.env`, `.venv/`, `__pycache__/`, file dữ liệu `*.csv`, `*.parquet`. Có một điểm hay bị hiểu sai: `.gitignore` **không ảnh hưởng file đã được track**. Nếu `.env` đã được commit, thêm nó vào `.gitignore` không làm nó biến mất. Phải chạy `git rm --cached .env` để Git thôi theo dõi nó, rồi mới thêm vào `.gitignore`.

Khi secret đã bị push, tài liệu GitHub nói việc đầu tiên là **thu hồi hoặc đổi secret** đó. Sau khi secret cũ không còn dùng được, thường không cần viết lại lịch sử repo. Viết lại lịch sử có nhiều tác dụng phụ, ví dụ người khác push lại bản cũ. Xóa file ở commit mới không giúp gì, vì commit cũ vẫn còn.

## Sai ở đâu

| Thời điểm | Việc xảy ra | Người dùng thấy gì |
|---|---|---|
| Ngày 1 | `git add .` đưa `.env` có mật khẩu production lên repo | Không ai để ý |
| Ngày 3 | Thêm `.env` vào `.gitignore`, nghĩ là đã xong | File vẫn được track, vẫn nằm trong lịch sử |
| Ngày 14 | Công cụ quét secret báo động | Team phải xử lý gấp |
| Ngày 14 | Đổi mật khẩu database, cập nhật secret trên server, `git rm --cached .env` | Mật khẩu cũ vô dụng |

## Trade-off và khi nào chọn cách khác

Review qua pull request làm thay đổi chậm hơn vài giờ. Với pipeline mà một câu SQL sai có thể làm sai báo cáo của cả công ty, đổi chậm như vậy là đáng. Team rất nhỏ có thể review sau khi gộp, nhưng vẫn nên chạy CI trên mọi branch.

## Phỏng vấn hay hỏi gì

- *"Bạn làm việc với Git trong team thế nào?"* Topic branch ngắn, pull request có review và CI, gộp xong xóa branch.
- *"Lỡ push mật khẩu lên repo thì làm gì?"* Đổi mật khẩu trước tiên. Xóa file ở commit mới không đủ vì lịch sử vẫn còn.
- *"Sao thêm vào .gitignore rồi mà file vẫn bị commit?"* `.gitignore` không áp dụng cho file đã được track. Dùng `git rm --cached`.
""",
            """
## The problem: a database password on GitHub

A new team member edits the nightly job. To test it, they create a `.env` file holding the production database password, then `git add .` and push. Two weeks later GitHub's secret scanning raises an alert. By now the password sits in the repo history where anyone who can read the repo can see it.

Git holds the pipeline's code: SQL, Python, dbt config, Dockerfiles. Data engineers use Git daily like developers, with two extra risks: the secrets used to connect to databases, and data files committed by mistake.

## Short-lived branches

Pro Git describes two kinds of branch. A **long-running branch** such as `main` lives for the whole project. A **topic branch** exists for one piece of work, such as `fix-duplicate-orders`, and is merged and deleted, sometimes within a day. The longer a branch lives, the further it drifts from `main` and the more conflicts the merge brings.

## GitHub flow

GitHub describes a lean process:

1. Create a branch from `main` with a short, clear name.
2. Commit small changes with messages that say what changed.
3. Open a **pull request**. Others read the change and comment, and CI runs the tests.
4. Address the comments, then merge into `main`.
5. Delete the branch.

For data pipelines, the pull request is the cheapest place to catch mistakes. A reviewer sees SQL that changes the grain, or a dropped column, before it runs on real data.

::fig fd-github-flow

## What stays out of the repo

`.gitignore` lists what Git ignores: `.env`, `.venv/`, `__pycache__/`, data files such as `*.csv` and `*.parquet`. One point is often misunderstood: `.gitignore` **does not affect files that are already tracked**. If `.env` was committed, adding it to `.gitignore` does not remove it. Run `git rm --cached .env` so Git stops tracking it, then add it to `.gitignore`.

When a secret has been pushed, GitHub's docs say the first step is to **revoke or rotate** it. Once the old secret no longer works, you generally do not need to rewrite history. Rewriting history has side effects, such as someone pushing the old version back. Deleting the file in a new commit does nothing, because the old commits remain.

## What goes wrong

| When | What happens | What users see |
|---|---|---|
| Day 1 | `git add .` pushes `.env` with the production password | Nobody notices |
| Day 3 | `.env` added to `.gitignore`, assumed fixed | Still tracked, still in history |
| Day 14 | Secret scanning raises an alert | The team scrambles |
| Day 14 | Rotate the database password, update the server secret, `git rm --cached .env` | The old password is useless |

## Trade-offs and alternatives

Pull request review slows changes by a few hours. When one wrong SQL statement can corrupt company-wide reports, that delay is worth it. A very small team can review after merging, but should still run CI on every branch.

## What interviews ask

- *"How do you use Git in a team?"* Short topic branches, pull requests with review and CI, delete the branch after merging.
- *"You pushed a password to the repo. What now?"* Rotate the password first. Deleting the file in a new commit is not enough; history keeps it.
- *"Why is a file still committed after adding it to .gitignore?"* `.gitignore` does not apply to tracked files. Use `git rm --cached`.
""",
        ),
        "sources": [SRC_GIT_BRANCH, SRC_GH_FLOW, SRC_GH_PR, SRC_GITIGNORE, SRC_GH_SECRET],
    },
    {
        "id": P("docker-basics"),
        "kind": "pattern",
        "group": G,
        "title": vi("Docker cơ bản"),
        "summary": bilingual(
            "Đóng gói job cùng mọi thứ nó cần vào một image, để chạy giống nhau trên máy bạn và trên server. Image nên nhỏ, build nhanh, và không chứa dữ liệu.",
            "Package a job with everything it needs into an image so it runs the same on your laptop and the server. Keep images small, fast to build and free of data.",
        ),
        "reading": bilingual(
            """
## Vấn đề: chạy được trên máy tôi

Job hằng đêm chạy tốt trên laptop của developer. Trên server, nó hỏng vì server có Python bản khác và thiếu thư viện hệ thống để đọc PostgreSQL. Sau khi đóng gói vào Docker, job chạy giống nhau ở mọi nơi. Nhưng mỗi lần sửa một dòng Python, build lại image mất 6 phút, vì toàn bộ package được cài lại từ đầu.

## Image và container

**Image** là một gói chỉ đọc chứa hệ điều hành tối thiểu, Python, package và code của job. **Container** là một lần chạy của image đó. Một image có thể chạy thành nhiều container cùng lúc. Container chạy xong thì bỏ đi, nên mọi thứ ghi bên trong container sẽ mất theo, trừ khi ghi ra ngoài.

Image được dựng từ **Dockerfile**: mỗi lệnh như `FROM`, `COPY`, `RUN` tạo một **layer**.

```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY src/ ./src/
CMD ["python", "-m", "src.load_orders"]
```

## Build cache: thứ tự lệnh quan trọng

Docker dùng lại layer cũ nếu lệnh và file đầu vào không đổi. Tài liệu Docker nói rõ: **khi một layer đổi, mọi layer sau nó phải build lại**. Trong Dockerfile trên, `requirements.txt` được copy và cài trước, code được copy sau. Sửa code chỉ làm layer cuối build lại, còn bước `pip install` dùng lại cache. Nếu viết `COPY . .` ở đầu, mỗi lần sửa một dòng code là cài lại mọi package. Đó chính là 6 phút ở trên.

::fig fd-docker-layers

## Image nhỏ và ổn định

- **Pin phiên bản base image**: `python:3.12-slim` thay vì `python:latest`. Tag có thể được trỏ sang bản mới bất cứ lúc nào, nên build lại tuần sau có thể ra image khác.
- **Multi-stage build**: dùng một stage có đủ trình biên dịch để build, rồi chỉ copy kết quả sang stage cuối gọn nhẹ. Image cuối không mang theo công cụ build.
- **Không đưa secret và dữ liệu vào image.** Mật khẩu truyền qua biến môi trường hoặc secret lúc chạy. Ai kéo được image là đọc được mọi thứ bên trong nó.

## Dữ liệu cần giữ lại

Container mất đi thì dữ liệu bên trong mất theo. **Volume** là nơi lưu bền do Docker quản lý, gắn vào container lúc chạy. Database chạy thử trên máy cần một volume, nếu không mỗi lần khởi động lại là mất sạch. **Docker Compose** khai báo nhiều container cùng lúc trong một file, ví dụ PostgreSQL và job, để cả team dựng môi trường giống nhau bằng một lệnh.

## Sai ở đâu

| Thời điểm | Việc xảy ra | Người dùng thấy gì |
|---|---|---|
| Tuần 1 | Dockerfile bắt đầu bằng `COPY . .` | Mỗi lần build mất 6 phút |
| Tuần 2 | `.env` và file mẫu 2 GB nằm trong thư mục, bị copy vào image | Image 2,5 GB, có mật khẩu bên trong |
| Tuần 3 | Thêm `.dockerignore`, copy `requirements.txt` trước code | Build lại khi sửa code còn khoảng 10 giây |
| Tuần 3 | Đổi mật khẩu, truyền qua biến môi trường lúc chạy | Image không còn secret |

## Trade-off và khi nào chọn cách khác

Docker thêm một lớp cần học và cần dọn: image cũ, volume không dùng. Với một script nhỏ chạy trên một máy cố định, môi trường ảo Python có thể đủ. Khi job chạy trên nhiều máy, trên Kubernetes, hay do Airflow gọi, container gần như là mặc định.

## Phỏng vấn hay hỏi gì

- *"Image khác container thế nào?"* Image là gói chỉ đọc, container là một lần chạy của nó.
- *"Làm sao build image nhanh hơn?"* Đặt các bước ít đổi (cài package) trước các bước hay đổi (copy code), dùng `.dockerignore`.
- *"Mật khẩu database đưa vào container thế nào?"* Truyền lúc chạy qua biến môi trường hoặc secret, không ghi vào Dockerfile hay image.
""",
            """
## The problem: works on my machine

The nightly job runs fine on a developer's laptop. On the server it fails: a different Python version and a missing system library for PostgreSQL. After packaging it in Docker it runs the same everywhere. But every one-line Python change makes the image rebuild take 6 minutes, because every package is reinstalled from scratch.

## Images and containers

An **image** is a read-only package with a minimal OS, Python, packages and the job's code. A **container** is one run of that image; one image can run as many containers at once. When a container is removed, anything written inside it goes too, unless it was written outside.

Images are built from a **Dockerfile**: each instruction such as `FROM`, `COPY` or `RUN` creates a **layer**.

```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY src/ ./src/
CMD ["python", "-m", "src.load_orders"]
```

## Build cache: instruction order matters

Docker reuses an old layer when the instruction and its input files have not changed. The Docker docs are explicit: **once a layer changes, every layer after it must be rebuilt**. Above, `requirements.txt` is copied and installed first and the code copied after, so a code change rebuilds only the last layer while `pip install` comes from cache. Start with `COPY . .` instead, and every one-line change reinstalls every package: the 6 minutes above.

::fig fd-docker-layers

## Small, stable images

- **Pin the base image version**: `python:3.12-slim`, not `python:latest`. Tags can be moved to a new image at any time, so next week's rebuild could produce something different.
- **Multi-stage builds**: build in a stage that has compilers, then copy only the result into a slim final stage. The final image carries no build tools.
- **No secrets or data in the image.** Pass passwords as environment variables or secrets at run time. Anyone who can pull the image can read everything in it.

## Data that must survive

When a container goes, its data goes too. A **volume** is persistent storage managed by Docker and mounted into a container at run time. A local test database needs a volume or it is wiped on every restart. **Docker Compose** declares several containers in one file, such as PostgreSQL plus the job, so the whole team starts the same environment with one command.

## What goes wrong

| When | What happens | What users see |
|---|---|---|
| Week 1 | Dockerfile starts with `COPY . .` | Every build takes 6 minutes |
| Week 2 | `.env` and a 2 GB sample file get copied into the image | A 2.5 GB image with a password inside |
| Week 3 | Add `.dockerignore`, copy `requirements.txt` before the code | Rebuild after a code change takes about 10 seconds |
| Week 3 | Rotate the password, pass it as an environment variable at run time | No secret in the image |

## Trade-offs and alternatives

Docker adds a layer to learn and to clean up: old images, unused volumes. For a small script on one fixed machine, a Python virtual environment may be enough. When jobs run on many machines, on Kubernetes, or are started by Airflow, containers are close to the default.

## What interviews ask

- *"How does an image differ from a container?"* An image is a read-only package; a container is one run of it.
- *"How do you make image builds faster?"* Put rarely changing steps (installing packages) before frequently changing ones (copying code), and use `.dockerignore`.
- *"How do you get the database password into the container?"* At run time through an environment variable or secret, never in the Dockerfile or image.
""",
        ),
        "sources": [SRC_DK_OVERVIEW, SRC_DK_CACHE, SRC_DK_BEST, SRC_DK_MULTI, SRC_DK_VOL, SRC_DK_COMPOSE],
    },
    {
        "id": P("linux-bash"),
        "kind": "pattern",
        "group": G,
        "title": vi("Linux và Bash cho Data Engineer"),
        "summary": bilingual(
            "Viết script shell dừng ngay khi một bước lỗi, lên lịch bằng cron mà không phụ thuộc môi trường đăng nhập, và không cho hai lần chạy chồng lên nhau.",
            "Write shell scripts that stop as soon as a step fails, schedule them with cron without relying on your login environment, and prevent overlapping runs.",
        ),
        "reading": bilingual(
            """
## Vấn đề: cron báo thành công, dữ liệu thì thiếu

Job hằng đêm được gọi bằng một script Bash:

```bash
#!/bin/bash
python export_orders.py | gzip > /data/orders.csv.gz
python load_to_warehouse.py /data/orders.csv.gz
```

Một đêm, `export_orders.py` lỗi giữa chừng do mất kết nối database. Nhưng `gzip` vẫn chạy xong, nên cả dòng lệnh được tính là thành công. Bước nạp chạy tiếp với file thiếu một nửa. Sáng ra, báo cáo doanh thu chỉ có nửa ngày, và log của cron không có lỗi nào.

## Dừng đúng khi lỗi

Mặc định, Bash chạy tiếp lệnh sau dù lệnh trước lỗi. Hai tùy chọn trong man page của Bash thay đổi điều này:

- `set -e`: thoát ngay khi một lệnh trả mã lỗi. Có ngoại lệ: lệnh nằm trong điều kiện `if`, hay nằm trước `&&` hoặc `||`, sẽ không làm script dừng.
- `set -o pipefail`: mặc định, mã thoát của một pipeline là mã của **lệnh cuối cùng**. Ở ví dụ trên, đó là `gzip`, và nó thành công. Bật `pipefail` thì pipeline lỗi nếu **bất kỳ** lệnh nào trong đó lỗi. Tùy chọn này tắt sẵn.

Đầu script nên có `set -euo pipefail`. `-u` báo lỗi khi dùng biến chưa gán, tránh trường hợp gõ sai tên biến khiến `rm -rf "$DATA_DIR/"` thành `rm -rf "/"`.

## Lên lịch bằng cron

Một dòng crontab có năm trường thời gian: phút, giờ, ngày trong tháng, tháng, thứ trong tuần. `0 2 * * *` nghĩa là 2 giờ sáng mỗi ngày. Hai điểm hay vấp:

- Cron **không chạy shell đăng nhập của bạn**. Theo man page, cron chỉ đặt vài biến như `SHELL=/bin/sh`, `HOME`, `LOGNAME`. Các biến bạn đặt trong `.bashrc` không có. Lệnh chạy được khi gõ tay có thể không chạy trong cron. Hãy dùng đường dẫn đầy đủ và tự nạp biến cần thiết.
- Output của lệnh không tự ghi vào đâu cả. Hãy chuyển nó vào file log: `>> /var/log/orders.log 2>&1`.

## Không chạy chồng nhau

Nếu một đêm job chạy lâu hơn 24 giờ, cron sẽ gọi lần chạy mới trong khi lần cũ chưa xong. Hai lần cùng ghi vào một bảng là nguy hiểm. Lệnh `flock` giữ một khóa file trong lúc chạy lệnh. Với `-n`, nếu khóa đang bị giữ thì `flock` thoát ngay thay vì chờ:

```
0 2 * * * flock -n /tmp/orders.lock /opt/jobs/run_orders.sh >> /var/log/orders.log 2>&1
```

::fig fd-pipefail

## Sai ở đâu

| Thời điểm | Việc xảy ra | Người dùng thấy gì |
|---|---|---|
| 02:00 | `export_orders.py` mất kết nối ở dòng 600.000 | Không ai thấy |
| 02:10 | `gzip` thành công, pipeline trả 0, bước nạp chạy với file thiếu | Cron không báo lỗi |
| 08:00 | Báo cáo chỉ có nửa ngày doanh thu | Kế toán hỏi |
| 09:00 | Thêm `set -euo pipefail`, chạy lại | Lần sau script dừng ở bước export và báo lỗi |

## Trade-off và khi nào chọn cách khác

`set -e` có nhiều ngoại lệ khó nhớ, nên vẫn cần kiểm tra mã lỗi ở chỗ quan trọng. Cron đơn giản, nhưng không có retry, không có phụ thuộc giữa các job, và không có giao diện xem lịch sử. Khi có hơn vài job phụ thuộc nhau, nên chuyển sang công cụ điều phối như Airflow.

## Phỏng vấn hay hỏi gì

- *"set -e và pipefail khác nhau thế nào?"* `-e` dừng khi một lệnh lỗi. `pipefail` làm pipeline lỗi khi bất kỳ lệnh nào trong đó lỗi, chứ không chỉ lệnh cuối.
- *"Sao script chạy tay được mà cron thì không?"* Cron có môi trường tối thiểu, shell là `/bin/sh`, không có biến trong `.bashrc`.
- *"Làm sao để job cron không chạy chồng?"* `flock -n` trên một file khóa.
""",
            """
## The problem: cron says success, the data is incomplete

The nightly job is started by a Bash script:

```bash
#!/bin/bash
python export_orders.py | gzip > /data/orders.csv.gz
python load_to_warehouse.py /data/orders.csv.gz
```

One night `export_orders.py` fails halfway when the database connection drops. But `gzip` finishes, so the whole line counts as success. The load step runs on a half-empty file. In the morning the revenue report covers half a day, and cron's log shows no error.

## Stopping on errors

By default Bash runs the next command even if the previous one failed. Two options from the Bash man page change that:

- `set -e`: exit as soon as a command returns an error. There are exceptions: a command inside an `if` condition, or before `&&` or `||`, does not stop the script.
- `set -o pipefail`: by default a pipeline's exit status is that of its **last command**, here `gzip`, which succeeded. With `pipefail`, the pipeline fails if **any** command in it fails. It is off by default.

Start scripts with `set -euo pipefail`. `-u` errors on unset variables, so a misspelled name cannot turn `rm -rf "$DATA_DIR/"` into `rm -rf "/"`.

## Scheduling with cron

A crontab line has five time fields: minute, hour, day of month, month, day of week. `0 2 * * *` means 2 a.m. every day. Two common traps:

- Cron **does not run your login shell**. Per the man page it sets only a few variables such as `SHELL=/bin/sh`, `HOME` and `LOGNAME`; what you set in `.bashrc` is not there. A command that works by hand may fail in cron. Use full paths and load the variables you need yourself.
- Command output goes nowhere useful by default. Send it to a log file: `>> /var/log/orders.log 2>&1`.

## No overlapping runs

If one night the job runs longer than 24 hours, cron starts a new run while the old one is still going. Two runs writing to the same table is dangerous. `flock` holds a file lock while a command runs; with `-n` it exits immediately instead of waiting if the lock is taken:

```
0 2 * * * flock -n /tmp/orders.lock /opt/jobs/run_orders.sh >> /var/log/orders.log 2>&1
```

::fig fd-pipefail

## What goes wrong

| When | What happens | What users see |
|---|---|---|
| 02:00 | `export_orders.py` loses its connection at row 600,000 | Nobody sees |
| 02:10 | `gzip` succeeds, the pipeline returns 0, load runs on a partial file | Cron reports no error |
| 08:00 | Report shows half a day of revenue | Accounting asks |
| 09:00 | Add `set -euo pipefail`, rerun | Next time the script stops at export with an error |

## Trade-offs and alternatives

`set -e` has many hard-to-remember exceptions, so still check exit codes where it matters. Cron is simple but has no retries, no dependencies between jobs and no history view. Once several jobs depend on each other, move to an orchestrator such as Airflow.

## What interviews ask

- *"How do set -e and pipefail differ?"* `-e` stops when a command fails; `pipefail` makes a pipeline fail when any command in it fails, not just the last.
- *"Why does a script work by hand but not in cron?"* Cron has a minimal environment, `/bin/sh` as the shell, nothing from `.bashrc`.
- *"How do you stop cron runs from overlapping?"* `flock -n` on a lock file.
""",
        ),
        "sources": [SRC_BASH_SET, SRC_CRONTAB, SRC_FLOCK],
    },
]


QUESTIONS = [
    {
        "id": "sys-fd-sql-1",
        "title": vi("Giữ một dòng cho mỗi đơn"),
        "kind": "single",
        "node": P("sql-for-de"),
        "level": J,
        "skill": "modeling",
        "minutes": 3,
        "objective": vi("Dùng ROW_NUMBER để lọc bản trùng và biết vì sao RANK không đủ."),
        "tags": ["topic:window-function", "tool:postgresql"],
        "prompt": vi(
            "Bảng `raw_orders` có nhiều dòng cho cùng một `order_id`, mỗi dòng là một lần nguồn gửi lại với `updated_at` khác nhau. Đôi khi hai bản có cùng `updated_at`. "
            "Bạn cần đúng một dòng, dòng mới nhất, cho mỗi đơn. Câu nào đúng?"
        ),
        "hints": [
            vi("Hàm nào không bao giờ cho hai dòng cùng số?"),
            vi("Chuyện gì xảy ra với hai bản có cùng `updated_at`?"),
        ],
        "options": [
            opt(
                "`RANK() OVER (PARTITION BY order_id ORDER BY updated_at DESC)` rồi lọc kết quả bằng 1.",
                "Hai bản cùng `updated_at` đều có hạng 1, nên đơn đó vẫn còn hai dòng.",
            ),
            opt(
                "`ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY updated_at DESC, ingested_at DESC)` rồi lọc kết quả bằng 1.",
                "ROW_NUMBER không bao giờ trùng số trong một nhóm, nên mỗi đơn còn đúng một dòng. Thêm cột phụ vào ORDER BY để biết chắc dòng nào thắng khi `updated_at` bằng nhau.",
            ),
            opt(
                "`SELECT order_id, MAX(updated_at) FROM raw_orders GROUP BY order_id`.",
                "Chỉ ra được thời điểm mới nhất, mất hết các cột khác của dòng đó. Phải join lại, và join lại cũng ra hai dòng khi bằng nhau.",
            ),
            opt(
                "`SELECT DISTINCT * FROM raw_orders`.",
                "DISTINCT chỉ bỏ các dòng giống hệt nhau. Các bản khác trạng thái vẫn còn nguyên.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "ROW_NUMBER đánh số 1, 2, 3 trong mỗi nhóm và không bao giờ cho hai dòng cùng số. Lọc `= 1` ra đúng một dòng mỗi đơn. "
            "RANK cho các dòng bằng nhau cùng hạng, nên khi `updated_at` trùng sẽ còn hai dòng. "
            "Cột phụ trong ORDER BY giúp kết quả ổn định: chạy lại bao nhiêu lần cũng chọn cùng một dòng."
        ),
        "tradeoff": vi("Lọc mỗi lần đọc thì tốn công trên bảng lớn. Có thể lọc một lần lúc nạp bằng MERGE theo `order_id`."),
        "changes_when": vi("Nếu nguồn có số phiên bản tăng dần cho mỗi đơn, sắp theo số phiên bản sẽ chắc chắn hơn sắp theo thời gian."),
        "follow_up": vi("Nếu muốn giữ lại cả lịch sử trạng thái thay vì chỉ dòng mới nhất, bạn thiết kế bảng thế nào?"),
        "spoken": vi(
            "Em dùng ROW_NUMBER partition theo order_id, sắp updated_at giảm dần, rồi lấy dòng số 1. "
            "Em không dùng RANK, vì hai bản cùng updated_at sẽ cùng hạng 1. "
            "Em thêm một cột phụ vào ORDER BY để chạy lại lúc nào cũng chọn cùng một dòng."
        ),
    },
    {
        "id": "sys-fd-sql-2",
        "title": vi("Doanh thu tăng sau khi join"),
        "kind": "single",
        "node": P("sql-for-de"),
        "level": M,
        "skill": "reliability",
        "minutes": 5,
        "objective": vi("Nhận ra join làm nhân dòng và sửa bằng cách gộp trước khi join."),
        "tags": ["topic:join", "tool:postgresql"],
        "prompt": vi(
            "Báo cáo cần doanh thu theo ngày cùng tổng tiền đã thanh toán. Câu hiện tại:\n\n"
            "`SELECT o.order_date, SUM(o.amount), SUM(p.paid) FROM orders o LEFT JOIN payments p ON p.order_id = o.order_id GROUP BY o.order_date`.\n\n"
            "Một số đơn trả làm hai lần. Từ khi thêm join này, doanh thu ngày cao hơn số của kế toán, dù bảng `orders` không có trùng. Bạn sửa thế nào?"
        ),
        "hints": [
            vi("Một đơn có hai dòng trong `payments` thì sau join nó còn mấy dòng?"),
            vi("Khóa join có duy nhất ở bảng `payments` không?"),
            vi("Làm sao cho bảng bên phải có đúng một dòng mỗi đơn?"),
        ],
        "options": [
            opt(
                "Đổi `LEFT JOIN` thành `INNER JOIN` để chỉ giữ đơn có thanh toán.",
                "Đơn trả hai lần vẫn thành hai dòng, doanh thu vẫn bị cộng lặp. Còn mất luôn các đơn chưa thanh toán.",
            ),
            opt(
                "Dùng `SUM(DISTINCT o.amount)` cho doanh thu.",
                "Hai đơn khác nhau có cùng số tiền sẽ chỉ được tính một lần. Con số vẫn sai, theo hướng khác.",
            ),
            opt(
                "Thêm `WHERE p.paid IS NOT NULL` để bỏ dòng không có thanh toán.",
                "Không giải quyết dòng bị nhân. Còn biến LEFT JOIN thành INNER JOIN, mất đơn chưa thanh toán.",
            ),
            opt(
                "Gộp `payments` theo `order_id` trong một CTE (`SUM(paid)` mỗi đơn) rồi mới LEFT JOIN với `orders`.",
                "Sau khi gộp, mỗi đơn chỉ có một dòng thanh toán, nên join không nhân dòng. Đơn chưa thanh toán vẫn còn nhờ LEFT JOIN.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "Join nhân dòng khi khóa join không duy nhất ở bảng bên kia. Đơn trả hai lần thành hai dòng, nên `SUM(o.amount)` cộng nó hai lần. "
            "Gộp `payments` theo `order_id` trước khi join thì mỗi đơn chỉ còn một dòng bên phải. "
            "Trước mọi phép join, hãy hỏi: khóa này có duy nhất ở bên kia không?"
        ),
        "tradeoff": vi("Câu query dài hơn một bước. Bù lại, mỗi bước có một grain rõ ràng và dễ kiểm tra."),
        "changes_when": vi("Nếu chỉ cần biết đơn đã thanh toán hay chưa, dùng `EXISTS` thay cho join."),
        "follow_up": vi("Làm sao viết một bài kiểm tra tự động bắt được lỗi nhân dòng này trong pipeline?"),
        "spoken": vi(
            "Đơn trả hai lần có hai dòng trong payments, nên join xong nó thành hai dòng và doanh thu bị cộng lặp. "
            "Em gộp payments theo order_id trong một CTE trước, rồi mới LEFT JOIN. "
            "Như vậy mỗi đơn chỉ một dòng, mà đơn chưa trả vẫn còn."
        ),
    },
    {
        "id": "sys-fd-sql-3",
        "title": vi("Cộng dồn ra cùng một số"),
        "kind": "single",
        "node": P("sql-for-de"),
        "level": S,
        "skill": "modeling",
        "minutes": 7,
        "objective": vi("Hiểu frame mặc định của window function và khi nào phải ghi rõ ROWS."),
        "tags": ["topic:window-function", "topic:frame", "tool:postgresql"],
        "prompt": vi(
            "Analyst cần cột số dư cộng dồn theo từng giao dịch của mỗi khách, để kiểm tra xem lúc nào số dư âm. Họ viết:\n\n"
            "`SUM(amount) OVER (PARTITION BY customer_id ORDER BY tx_date)`.\n\n"
            "Một khách có ba giao dịch cùng ngày: +500, −700, +300. Cả ba dòng cùng hiện số dư 100, nên không thấy lúc số dư xuống −200. Bạn sửa thế nào để kết quả đúng và ổn định?"
        ),
        "hints": [
            vi("Khi có ORDER BY mà không ghi frame, frame mặc định có tính các dòng cùng ngày không?"),
            vi("Ba dòng cùng ngày thì thứ tự giữa chúng do đâu quyết định?"),
            vi("Cần hai thay đổi: một cho frame, một cho thứ tự."),
        ],
        "options": [
            opt(
                "Ghi rõ `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`, và sắp theo `tx_date, tx_id` để thứ tự trong ngày cố định.",
                "ROWS cộng từng dòng một, không gộp các dòng cùng ngày. Thêm `tx_id` vào ORDER BY thì thứ tự trong ngày luôn như nhau, nên kết quả ổn định khi chạy lại.",
            ),
            opt(
                "Đổi sang `RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`.",
                "Đó chính là frame mặc định. Các dòng cùng ngày vẫn được cộng chung.",
            ),
            opt(
                "Bỏ `ORDER BY` trong OVER.",
                "Không có ORDER BY thì frame là cả nhóm: mọi dòng của khách hiện cùng tổng cuối.",
            ),
            opt(
                "Chỉ thêm `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`, giữ nguyên `ORDER BY tx_date`.",
                "Đã cộng từng dòng, nhưng thứ tự ba dòng cùng ngày không cố định. Chạy lại có thể ra thứ tự khác và kết quả khác.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Khi có ORDER BY mà không ghi frame, PostgreSQL dùng `RANGE UNBOUNDED PRECEDING`: từ đầu nhóm tới dòng cùng giá trị sắp xếp cuối cùng. Ba dòng cùng ngày vì thế cùng thấy tổng của cả ngày. "
            "`ROWS` cộng theo từng dòng. Nhưng muốn kết quả ổn định thì thứ tự trong ngày cũng phải cố định, nên thêm `tx_id` vào ORDER BY."
        ),
        "tradeoff": vi("Thứ tự theo `tx_id` chỉ đúng nếu `tx_id` tăng theo thời gian thật. Nếu có giờ chính xác, sắp theo timestamp sẽ đúng nghĩa hơn."),
        "changes_when": vi("Nếu báo cáo chỉ cần số dư cuối mỗi ngày, frame mặc định lại đúng ý: mọi giao dịch trong ngày cùng một số."),
        "follow_up": vi("Viết câu lấy ra các khách từng có số dư âm, dùng kết quả cộng dồn này."),
        "spoken": vi(
            "Frame mặc định khi có ORDER BY là RANGE tới hết các dòng cùng ngày, nên ba giao dịch cùng ngày ra cùng một số. "
            "Em ghi rõ ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW, và thêm tx_id vào ORDER BY. "
            "Có ROWS mà thiếu tx_id thì thứ tự trong ngày không cố định, chạy lại có thể ra kết quả khác."
        ),
    },
    {
        "id": "sys-fd-py-1",
        "title": vi("File 6 GB, RAM 4 GB"),
        "kind": "single",
        "node": P("python-for-de"),
        "level": J,
        "skill": "reliability",
        "minutes": 3,
        "objective": vi("Xử lý file lớn hơn bộ nhớ bằng cách đọc ít cột và chia khúc."),
        "tags": ["topic:python", "tool:pandas"],
        "prompt": vi(
            "Script đọc file CSV giao hàng bằng `pd.read_csv(path)` rồi làm sạch từng dòng và ghi ra Parquet. File đã lên 6 GB, có 40 cột nhưng script chỉ dùng 6. Container có 4 GB RAM và process bị dừng vì hết bộ nhớ. "
            "Không được tăng RAM. Bạn sửa thế nào?"
        ),
        "hints": [
            vi("Script có cần cả 40 cột không?"),
            vi("Việc làm sạch từng dòng có cần nhìn thấy cả file cùng lúc không?"),
        ],
        "options": [
            opt(
                "Gọi `gc.collect()` sau khi đọc file để giải phóng bộ nhớ.",
                "Bộ nhớ hết ngay lúc đọc cả file. Dọn rác sau đó không giúp được gì.",
            ),
            opt(
                "Đọc file bằng `open().read()` thay cho pandas để nhẹ hơn.",
                "Vẫn đọc cả 6 GB vào bộ nhớ cùng lúc, chỉ đổi từ DataFrame sang một chuỗi.",
            ),
            opt(
                "Đọc với `usecols` chỉ 6 cột cần và `chunksize`, làm sạch và ghi từng khúc ra Parquet.",
                "Bỏ 34 cột không dùng làm giảm bộ nhớ, còn chia khúc thì mỗi lần chỉ giữ một phần file. Làm sạch từng dòng không cần nhìn cả file, nên chia khúc là hợp.",
            ),
            opt(
                "Nén file CSV thành gzip trước khi đọc.",
                "File nén nhỏ hơn trên đĩa, nhưng pandas vẫn giải nén và giữ toàn bộ dữ liệu trong RAM.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Tài liệu pandas khuyên đọc ít dữ liệu hơn, rồi chia khúc nếu vẫn chưa đủ. "
            "`usecols` bỏ các cột không cần ngay lúc đọc. `chunksize` trả về từng khúc thay vì cả file. "
            "Làm sạch từng dòng không cần biết các dòng khác, nên xử lý từng khúc là đúng."
        ),
        "tradeoff": vi("Code phức tạp hơn một chút. Mỗi khúc ghi ra một file Parquet riêng hoặc ghi nối vào cùng dataset."),
        "changes_when": vi("Nếu bước sau cần sắp xếp hay loại trùng trên toàn bộ file, chia khúc không đủ. Khi đó nên dùng DuckDB hoặc Spark."),
        "follow_up": vi("Cột `province` chỉ có 34 giá trị. Bạn làm gì để nó tốn ít bộ nhớ hơn?"),
        "spoken": vi(
            "Em đọc chỉ 6 cột cần bằng usecols và chia khúc bằng chunksize. "
            "Mỗi khúc làm sạch xong thì ghi ra Parquet rồi bỏ đi, nên bộ nhớ chỉ giữ một khúc. "
            "Làm sạch từng dòng không cần nhìn cả file nên chia khúc là hợp."
        ),
    },
    {
        "id": "sys-fd-py-2",
        "title": vi("Hỏng mà không đổi dòng code nào"),
        "kind": "single",
        "node": P("python-for-de"),
        "level": M,
        "skill": "reliability",
        "minutes": 5,
        "objective": vi("Cố định môi trường Python để server chạy đúng thứ đã thử."),
        "tags": ["topic:python", "topic:dependencies"],
        "prompt": vi(
            "Job chạy trên server mới cài `pip install pandas sqlalchemy` mỗi lần deploy. Tuần này job hỏng với lỗi trong pandas, dù code không đổi. Trên máy developer vẫn chạy tốt. "
            "Team muốn server luôn chạy đúng phiên bản package đã thử trên máy developer. Bạn chọn cách nào?"
        ),
        "hints": [
            vi("`pip install pandas` không ghi phiên bản thì cài bản nào?"),
            vi("Làm sao server biết chính xác các phiên bản developer đã dùng?"),
        ],
        "options": [
            opt(
                "Dùng môi trường ảo riêng cho project, ghi chặt phiên bản mọi package vào file (lock file hoặc requirements có `==`), server cài từ file đó.",
                "Server cài đúng phiên bản đã thử, kể cả các package phụ thuộc. Môi trường ảo tách package của job khỏi Python hệ thống.",
            ),
            opt(
                "Thêm `pip install --upgrade pandas` để luôn có bản mới nhất, đã sửa lỗi.",
                "Bản mới nhất chính là thứ vừa làm hỏng job. Luôn nâng cấp làm lỗi kiểu này xảy ra thường xuyên hơn.",
            ),
            opt(
                "Cài package vào Python hệ thống của server bằng `sudo pip install`, cho mọi job dùng chung.",
                "Các job dùng chung một bộ package, nâng cấp cho job này có thể làm hỏng job khác. Phiên bản vẫn không được ghi lại.",
            ),
            opt(
                "Bọc lệnh gọi pandas bằng `try/except` và ghi log khi lỗi.",
                "Chỉ ghi lại lỗi, không ngăn được việc server cài một phiên bản khác.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Không ghi phiên bản thì mỗi lần cài sẽ lấy bản mới nhất, nên job có thể hỏng dù code không đổi. "
            "Ghi chặt phiên bản, kể cả package phụ thuộc, vào file rồi cài từ file đó thì server giống máy developer. "
            "Môi trường ảo giữ cho mỗi project có bộ package riêng."
        ),
        "tradeoff": vi("Phải chủ động nâng cấp phiên bản và chạy thử lại. Nếu không, lâu ngày sẽ dùng bản cũ còn lỗ hổng bảo mật."),
        "changes_when": vi("Nếu job đã chạy trong Docker image dựng sẵn, image đã cố định mọi thứ. Vẫn nên ghi phiên bản để build lại image ra cùng kết quả."),
        "follow_up": vi("Bạn nâng cấp pandas lên bản mới thế nào cho an toàn?"),
        "spoken": vi(
            "Server cài pandas không ghi phiên bản nên kéo về bản mới, và bản đó làm hỏng job. "
            "Em dùng môi trường ảo riêng và ghi chặt phiên bản mọi package vào lock file, server cài từ file đó. "
            "Đổi lại thì nâng cấp phải làm chủ động và chạy thử lại."
        ),
    },
    {
        "id": "sys-fd-py-3",
        "title": vi("Log chỉ có một dòng Killed"),
        "kind": "single",
        "node": P("python-for-de"),
        "level": S,
        "skill": "diagnosis",
        "minutes": 7,
        "objective": vi("Thiết kế logging để biết job hỏng ở bước nào mà không làm lộ dữ liệu."),
        "tags": ["topic:python", "topic:logging"],
        "prompt": vi(
            "Job Python có 5 bước: tải file, làm sạch, kiểm tra, nạp vào kho, dựng bảng báo cáo. Hiện script dùng `print()` rải rác, và khi hỏng lúc 2 giờ sáng thì người trực chỉ thấy `Killed` hoặc một traceback không rõ đang ở file nào. "
            "File có số điện thoại khách. Team cần biết job hỏng ở bước nào, đã xử lý bao nhiêu dòng, và log không được chứa dữ liệu cá nhân. Bạn làm gì?"
        ),
        "hints": [
            vi("Một dòng log tốt cần có những thông tin nào?"),
            vi("Khi bắt lỗi, làm sao giữ được traceback?"),
            vi("Ghi cả dòng dữ liệu vào log thì có vấn đề gì?"),
        ],
        "options": [
            opt(
                "Thêm `print()` trước và sau mỗi bước, in luôn dòng dữ liệu đang xử lý để dễ soi.",
                "Có biết bước, nhưng in dòng dữ liệu là đưa số điện thoại khách vào log. print cũng không có mức độ hay thời gian.",
            ),
            opt(
                "Bọc cả script trong `try/except Exception: pass` để job không bao giờ hỏng giữa đêm.",
                "Lỗi bị nuốt mất. Job báo thành công trong khi dữ liệu thiếu, và không ai biết.",
            ),
            opt(
                "Bật mức `DEBUG` cho mọi thư viện để có thật nhiều thông tin.",
                "Log ngập thông tin của thư viện, khó tìm dòng quan trọng. Một số thư viện ở mức DEBUG còn in cả câu SQL và dữ liệu.",
            ),
            opt(
                "Dùng `logging.getLogger(__name__)`, ghi mỗi bước một dòng `info` có tên bước, số dòng, thời gian; dùng `logger.exception` khi lỗi; chỉ ghi id, không ghi giá trị cá nhân.",
                "Mỗi dòng log cho biết bước nào, bao nhiêu dòng, bao lâu. `exception` giữ traceback. Ghi id thay cho số điện thoại thì vẫn tra được mà không lộ dữ liệu.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "Tài liệu Python phân biệt print cho output thường và logging cho sự kiện khi chương trình chạy. "
            "Logger theo tên module cho biết dòng log đến từ đâu. Ghi tên bước, số dòng và thời gian ở mỗi bước thì nhìn log là biết hỏng ở bước nào. "
            "Chỉ ghi id giúp log không chứa dữ liệu cá nhân."
        ),
        "tradeoff": vi(
            "Log riêng của Python không bắt được trường hợp process bị hệ điều hành dừng vì hết bộ nhớ. Dòng log cuối cùng chỉ cho biết bước đang chạy. Cần thêm metric bộ nhớ của container."
        ),
        "changes_when": vi("Khi có nhiều job, nên ghi log dạng JSON và gửi về một hệ thống tập trung để tìm kiếm."),
        "follow_up": vi("Làm sao biết job bị dừng vì hết bộ nhớ, khi Python không kịp ghi gì?"),
        "spoken": vi(
            "Em dùng logging.getLogger theo tên module, mỗi bước ghi một dòng info có tên bước, số dòng và thời gian. "
            "Khi lỗi thì dùng logger.exception để giữ traceback. "
            "Em chỉ ghi id chứ không ghi số điện thoại, để log không chứa dữ liệu cá nhân. "
            "Riêng trường hợp bị dừng vì hết RAM thì cần thêm metric bộ nhớ của container."
        ),
    },
    {
        "id": "sys-fd-git-1",
        "title": vi("Đã thêm vào .gitignore mà vẫn bị commit"),
        "kind": "single",
        "node": P("git-workflow"),
        "level": J,
        "skill": "operations",
        "minutes": 3,
        "objective": vi("Biết .gitignore không áp dụng cho file đã được track."),
        "tags": ["topic:git"],
        "prompt": vi(
            "File `config/local.yaml` đã được commit từ tuần trước. Hôm nay bạn thêm dòng `config/local.yaml` vào `.gitignore`, sửa file, và `git status` vẫn báo file đã thay đổi. "
            "Bạn muốn Git thôi theo dõi file này nhưng giữ nó trên máy. Làm gì?"
        ),
        "hints": [
            vi("`.gitignore` áp dụng cho file nào: đã track hay chưa track?"),
            vi("Lệnh nào bỏ file khỏi index mà không xóa trên đĩa?"),
        ],
        "options": [
            opt(
                "Chạy `git add .gitignore` lần nữa để Git đọc lại luật.",
                "Git đã đọc luật mới. Luật không áp dụng cho file đã được track, nên đọc lại cũng vậy.",
            ),
            opt(
                "Chạy `git rm --cached config/local.yaml`, giữ dòng trong `.gitignore`, rồi commit.",
                "File bị bỏ khỏi index nhưng vẫn nằm trên đĩa. Từ commit này Git thôi theo dõi nó, và `.gitignore` ngăn nó bị thêm lại.",
            ),
            opt(
                "Xóa file trên máy rồi commit, sau đó tạo lại file.",
                "Mất nội dung trên máy và phải tạo lại bằng tay. `git rm --cached` làm được việc này mà không xóa file.",
            ),
            opt(
                "Đổi tên dòng trong `.gitignore` thành `**/local.yaml` cho chắc.",
                "Mẫu nào cũng không áp dụng cho file đã được track.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Tài liệu Git ghi rõ: `.gitignore` không ảnh hưởng file đã được track. "
            "Muốn thôi theo dõi một file đang track, dùng `git rm --cached` để bỏ nó khỏi index, rồi giữ mẫu trong `.gitignore` để nó không bị thêm lại."
        ),
        "tradeoff": vi("File vẫn còn trong các commit cũ. Nếu file chứa secret thì phải đổi secret đó."),
        "changes_when": vi("Nếu cả team cần một bản mẫu, commit file `local.example.yaml` không có giá trị thật."),
        "follow_up": vi("Nếu file đó chứa mật khẩu, `git rm --cached` có đủ không?"),
        "spoken": vi(
            "gitignore không áp dụng cho file đã được track. "
            "Em chạy git rm --cached để bỏ file khỏi index mà vẫn giữ trên máy, giữ dòng trong gitignore, rồi commit."
        ),
    },
    {
        "id": "sys-fd-git-2",
        "title": vi("Mật khẩu đã lên GitHub"),
        "kind": "single",
        "node": P("git-workflow"),
        "level": M,
        "skill": "governance",
        "minutes": 5,
        "objective": vi("Xử lý secret bị push theo đúng thứ tự: đổi secret trước."),
        "tags": ["topic:git", "topic:secrets"],
        "prompt": vi(
            "Công cụ quét secret báo file `.env` chứa mật khẩu database production đã nằm trên repo nội bộ được 2 tuần. Khoảng 40 người có quyền đọc repo. "
            "Việc đầu tiên bạn làm là gì?"
        ),
        "hints": [
            vi("Commit cũ còn giữ file không?"),
            vi("Điều gì làm mật khẩu bị lộ trở nên vô dụng?"),
        ],
        "options": [
            opt(
                "Xóa `.env` trong một commit mới và push ngay.",
                "Các commit cũ vẫn chứa file. Ai có quyền đọc repo vẫn xem được mật khẩu.",
            ),
            opt(
                "Viết lại toàn bộ lịch sử repo để xóa file khỏi mọi commit, rồi force push.",
                "Mất nhiều công, có nhiều tác dụng phụ, và các bản clone của 40 người vẫn còn mật khẩu. Mật khẩu vẫn dùng được.",
            ),
            opt(
                "Đổi mật khẩu database, cập nhật secret ở nơi job chạy, rồi bỏ `.env` khỏi repo bằng `git rm --cached` và thêm vào `.gitignore`.",
                "Đổi mật khẩu làm bản bị lộ vô dụng, kể cả trong các bản clone. Sau đó mới dọn repo để không lộ lần nữa.",
            ),
            opt(
                "Thu hẹp quyền đọc repo còn 3 người.",
                "Những người đã clone vẫn giữ mật khẩu, và mật khẩu vẫn còn dùng được.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Tài liệu GitHub nói việc đầu tiên là thu hồi hoặc đổi secret. Khi secret cũ không còn dùng được, thường không cần viết lại lịch sử. "
            "Xóa file ở commit mới hay thu hẹp quyền đều không lấy lại được bản đã lộ."
        ),
        "tradeoff": vi("Đổi mật khẩu production cần cập nhật mọi nơi đang dùng nó cùng lúc, nếu không job khác sẽ hỏng."),
        "changes_when": vi("Nếu repo công khai, coi như mật khẩu đã bị lấy. Đổi ngay, và kiểm tra log truy cập database."),
        "follow_up": vi("Bạn đặt cơ chế gì để lần sau secret không lọt vào commit?"),
        "spoken": vi(
            "Việc đầu tiên là đổi mật khẩu database và cập nhật secret ở nơi job chạy. "
            "Xóa file ở commit mới không đủ vì lịch sử vẫn còn, và nhiều người đã clone. "
            "Sau đó em git rm --cached file .env và thêm nó vào gitignore."
        ),
    },
    {
        "id": "sys-fd-git-3",
        "title": vi("Branch sống ba tháng"),
        "kind": "single",
        "node": P("git-workflow"),
        "level": S,
        "skill": "tradeoff",
        "minutes": 7,
        "objective": vi("Chọn quy trình branch cho team data để giảm xung đột và lỗi khi gộp."),
        "tags": ["topic:git", "topic:code-review", "tool:dbt"],
        "prompt": vi(
            "Team 6 người làm chung một project dbt. Hiện có branch `develop` sống lâu, mỗi người làm trên branch riêng vài tuần rồi gộp vào `develop`, cuối tháng gộp `develop` vào `main` một lần. "
            "Mỗi lần gộp cuối tháng mất cả ngày sửa xung đột, và hai lần đã làm sai báo cáo vì một model bị đổi grain mà không ai xem. Bạn đề xuất gì?"
        ),
        "hints": [
            vi("Branch sống càng lâu thì xung đột lúc gộp thế nào?"),
            vi("Đổi grain bị lọt vì thiếu bước nào?"),
            vi("Một quy trình nên vừa giảm xung đột vừa có người xem từng thay đổi."),
        ],
        "options": [
            opt(
                "Bỏ `develop`, mỗi việc một branch ngắn từ `main`, mở pull request có review và CI chạy `dbt build` trên các model bị đổi, gộp trong vài ngày rồi xóa branch.",
                "Branch ngắn lệch ít khỏi `main` nên xung đột nhỏ. Mỗi thay đổi được người khác xem và CI chạy test trước khi gộp, nên đổi grain bị phát hiện sớm.",
            ),
            opt(
                "Giữ quy trình, nhưng gộp `develop` vào `main` mỗi tuần thay vì mỗi tháng.",
                "Lần gộp lớn nhỏ đi một chút, nhưng branch riêng vẫn sống vài tuần. Vẫn không có ai xem từng thay đổi.",
            ),
            opt(
                "Cho mọi người commit thẳng vào `main` để không còn xung đột.",
                "Xung đột chuyển thành ghi đè lẫn nhau. Không có review hay CI, đổi grain vẫn lọt.",
            ),
            opt(
                "Chia project dbt thành 6 repo, mỗi người một repo.",
                "Model phụ thuộc nhau qua `ref`. Tách repo làm phụ thuộc khó theo dõi hơn, và vẫn không có review.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Pro Git mô tả topic branch là branch ngắn hạn cho một việc, gộp xong thì xóa. Branch ngắn thì lệch ít, nên ít xung đột. "
            "Pull request có review và CI là chỗ rẻ nhất để bắt một model bị đổi grain trước khi nó chạy trên dữ liệu thật."
        ),
        "tradeoff": vi("Review làm mỗi thay đổi chậm vài giờ, và CI cần một môi trường riêng để build thử."),
        "changes_when": vi("Nếu cần phát hành theo đợt có kiểm duyệt, có thể thêm branch release ngắn, nhưng không cần `develop` sống lâu."),
        "follow_up": vi("Làm sao để CI chỉ build các model bị đổi và các model phía sau, thay vì cả project?"),
        "spoken": vi(
            "Em bỏ branch develop sống lâu. Mỗi việc một branch ngắn từ main, mở pull request có review và CI chạy dbt build. "
            "Branch ngắn thì ít xung đột, còn review và CI bắt được model đổi grain trước khi gộp. "
            "Đổi lại mỗi thay đổi chậm vài giờ."
        ),
    },
    {
        "id": "sys-fd-docker-1",
        "title": vi("Sửa một dòng, build sáu phút"),
        "kind": "single",
        "node": P("docker-basics"),
        "level": J,
        "skill": "operations",
        "minutes": 3,
        "objective": vi("Sắp thứ tự lệnh trong Dockerfile để tận dụng build cache."),
        "tags": ["topic:docker"],
        "prompt": vi(
            "Dockerfile của job:\n\n"
            "```dockerfile\nFROM python:3.12-slim\nWORKDIR /app\nCOPY . .\nRUN pip install -r requirements.txt\nCMD [\"python\", \"-m\", \"src.load_orders\"]\n```\n\n"
            "Mỗi lần sửa một dòng trong `src/`, build lại mất 6 phút vì `pip install` chạy lại từ đầu. `requirements.txt` hầu như không đổi. Bạn sửa thế nào?"
        ),
        "hints": [
            vi("Khi một layer đổi, các layer sau nó thì sao?"),
            vi("Lệnh `COPY . .` đổi mỗi khi file nào đổi?"),
        ],
        "options": [
            opt(
                "Thêm `--no-cache` vào lệnh build để Docker không dùng cache cũ.",
                "Tắt cache làm mọi lần build chậm như nhau, không nhanh hơn.",
            ),
            opt(
                "Đổi base image sang `python:latest` để có pip mới hơn.",
                "Không đổi thứ tự layer nên `pip install` vẫn chạy lại. Còn làm image không ổn định vì tag `latest` đổi bất cứ lúc nào.",
            ),
            opt(
                "Copy `requirements.txt` và chạy `pip install` trước, rồi mới `COPY src/ ./src/`.",
                "Sửa code chỉ làm layer copy code đổi. Layer cài package đứng trước nên được dùng lại từ cache.",
            ),
            opt(
                "Gộp `COPY` và `RUN` thành một lệnh `RUN` dài.",
                "Vẫn phải copy code trước khi cài, nên sửa code vẫn làm cài lại.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Tài liệu Docker nói khi một layer đổi, mọi layer sau nó phải build lại. "
            "`COPY . .` đổi mỗi khi bất kỳ file nào đổi, nên `pip install` sau nó luôn chạy lại. "
            "Đặt bước ít đổi (cài package) trước bước hay đổi (copy code) thì sửa code chỉ build lại layer cuối."
        ),
        "tradeoff": vi("Khi `requirements.txt` đổi, vẫn phải cài lại mọi package. Điều này chấp nhận được vì nó ít khi đổi."),
        "changes_when": vi("Nếu dùng lock file của một công cụ khác như `uv` hay `poetry`, copy lock file đó trước thay cho `requirements.txt`."),
        "follow_up": vi("File nào nên có trong `.dockerignore` của job này?"),
        "spoken": vi(
            "Khi một layer đổi thì mọi layer sau phải build lại, mà COPY . . đổi mỗi lần sửa code. "
            "Em copy requirements.txt và cài package trước, rồi mới copy src. "
            "Như vậy sửa code chỉ build lại layer cuối."
        ),
    },
    {
        "id": "sys-fd-docker-2",
        "title": vi("Database thử mất dữ liệu mỗi lần khởi động"),
        "kind": "single",
        "node": P("docker-basics"),
        "level": M,
        "skill": "operations",
        "minutes": 5,
        "objective": vi("Dùng volume cho dữ liệu cần giữ qua các lần chạy container."),
        "tags": ["topic:docker", "tool:postgresql"],
        "prompt": vi(
            "Team chạy PostgreSQL trong Docker trên máy mỗi người để thử pipeline, nạp sẵn 2 GB dữ liệu mẫu mất 20 phút. Mỗi lần xóa container rồi chạy lại, database trống trơn và phải nạp lại từ đầu. "
            "Bạn muốn dữ liệu còn sau khi container bị xóa và tạo lại. Làm gì?"
        ),
        "hints": [
            vi("Dữ liệu ghi bên trong container đi đâu khi container bị xóa?"),
            vi("Docker có cách nào lưu dữ liệu bên ngoài vòng đời container?"),
        ],
        "options": [
            opt(
                "Đóng gói 2 GB dữ liệu mẫu vào image PostgreSQL.",
                "Image phình to, mọi thay đổi trong lúc thử vẫn mất khi xóa container, và cập nhật dữ liệu mẫu phải build lại image.",
            ),
            opt(
                "Gắn một named volume vào thư mục dữ liệu của PostgreSQL, khai báo trong file Compose.",
                "Volume do Docker quản lý, tồn tại độc lập với container. Container mới gắn cùng volume sẽ thấy lại dữ liệu cũ.",
            ),
            opt(
                "Không bao giờ xóa container, chỉ dừng và khởi động lại.",
                "Chạy được tới lần đầu cần đổi phiên bản image hay cấu hình. Lúc đó vẫn phải tạo container mới và mất dữ liệu.",
            ),
            opt(
                "Chạy `docker commit` sau khi nạp xong để lưu container thành image.",
                "Tạo ra image lớn chứa dữ liệu, khó tái tạo và khó chia sẻ. Đây không phải cách lưu dữ liệu bền.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Tài liệu Docker mô tả volume là nơi lưu bền do Docker tạo và quản lý. Khi gắn vào container, thư mục của volume được gắn vào trong container. "
            "Xóa container không xóa named volume, nên container mới gắn cùng volume sẽ thấy dữ liệu cũ."
        ),
        "tradeoff": vi("Volume cần được dọn khi không dùng nữa, nếu không sẽ chiếm đĩa. Muốn làm mới hoàn toàn thì phải xóa volume."),
        "changes_when": vi("Nếu muốn sửa file trên máy và thấy ngay trong container, như code đang viết, thì dùng bind mount thay cho volume."),
        "follow_up": vi("Làm sao để cả team có cùng dữ liệu mẫu mà không phải gửi file 2 GB cho nhau?"),
        "spoken": vi(
            "Dữ liệu ghi trong container mất khi container bị xóa. "
            "Em gắn một named volume vào thư mục dữ liệu của PostgreSQL trong file Compose. "
            "Volume sống độc lập với container, nên tạo container mới vẫn thấy dữ liệu cũ."
        ),
    },
    {
        "id": "sys-fd-docker-3",
        "title": vi("Image 2,5 GB có mật khẩu bên trong"),
        "kind": "single",
        "node": P("docker-basics"),
        "level": S,
        "skill": "governance",
        "minutes": 7,
        "objective": vi("Dựng image nhỏ, ổn định, không chứa secret và dữ liệu."),
        "tags": ["topic:docker", "topic:secrets"],
        "prompt": vi(
            "Image của job nặng 2,5 GB. Kiểm tra thì thấy bên trong có `.env` chứa mật khẩu warehouse, một file CSV mẫu 2 GB, và cả trình biên dịch `gcc` chỉ cần lúc cài một package. Dockerfile bắt đầu bằng `FROM python:latest`, và tuần trước build lại thì job hỏng dù code không đổi. "
            "Image được đẩy lên registry mà nhiều team đọc được. Bạn sửa những gì?"
        ),
        "hints": [
            vi("Ai kéo được image thì đọc được những gì bên trong?"),
            vi("Vì sao build lại cùng một Dockerfile ra kết quả khác?"),
            vi("Làm sao để công cụ build không nằm trong image cuối?"),
        ],
        "options": [
            opt(
                "Chạy `rm .env` và `rm sample.csv` ở cuối Dockerfile.",
                "Các file vẫn nằm trong layer trước đó. Ai kéo image vẫn lấy ra được, và image không nhỏ đi.",
            ),
            opt(
                "Nén image bằng gzip trước khi đẩy lên registry.",
                "Registry vốn đã nén layer. Mật khẩu và dữ liệu vẫn nằm trong image.",
            ),
            opt(
                "Đặt quyền registry chỉ team mình đọc được, giữ nguyên Dockerfile.",
                "Mật khẩu vẫn nằm trong image, và người trong team không cần thấy nó. Kích thước và lỗi `latest` vẫn còn.",
            ),
            opt(
                "Thêm `.dockerignore` loại `.env` và file dữ liệu; truyền mật khẩu lúc chạy; pin base image như `python:3.12-slim`; dùng multi-stage build để `gcc` chỉ nằm ở stage build; và đổi mật khẩu đã lộ.",
                "Image không còn secret hay dữ liệu, nhỏ hơn vì không mang công cụ build, và build lại ra cùng kết quả. Mật khẩu đã nằm trong image cũ nên phải đổi.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "Mỗi lệnh trong Dockerfile tạo một layer. Xóa file ở layer sau không xóa nó khỏi layer trước, nên secret phải không bao giờ được copy vào. "
            "Tài liệu Docker khuyên pin phiên bản base image vì tag có thể bị trỏ sang bản mới, và dùng multi-stage build để image cuối chỉ chứa thứ cần để chạy."
        ),
        "tradeoff": vi("Pin phiên bản nghĩa là phải chủ động nâng cấp base image để nhận bản vá bảo mật."),
        "changes_when": vi("Nếu job cần dữ liệu tham chiếu nhỏ và ít đổi, như danh sách tỉnh thành, có thể để trong image. Dữ liệu lớn hay nhạy cảm thì không."),
        "follow_up": vi("Làm sao để có bản vá bảo mật của base image mà vẫn giữ build ổn định?"),
        "spoken": vi(
            "Em thêm dockerignore để loại .env và file dữ liệu, truyền mật khẩu lúc chạy, pin base image python:3.12-slim, và dùng multi-stage để gcc chỉ ở stage build. "
            "Xóa file ở cuối Dockerfile không đủ vì layer trước vẫn còn. "
            "Mật khẩu đã nằm trong image cũ trên registry nên em đổi mật khẩu luôn."
        ),
    },
    {
        "id": "sys-fd-bash-1",
        "title": vi("Pipeline báo thành công dù export lỗi"),
        "kind": "single",
        "node": P("linux-bash"),
        "level": J,
        "skill": "reliability",
        "minutes": 3,
        "objective": vi("Dùng pipefail để pipeline lỗi khi bất kỳ lệnh nào lỗi."),
        "tags": ["topic:bash"],
        "prompt": vi(
            "Script có `set -e` và dòng `python export_orders.py | gzip > orders.csv.gz`. Đêm qua `export_orders.py` lỗi giữa chừng, nhưng script vẫn chạy tiếp sang bước nạp với file thiếu. "
            "Vì sao `set -e` không dừng script, và sửa thế nào?"
        ),
        "hints": [
            vi("Mã thoát của một pipeline lấy từ lệnh nào?"),
            vi("`gzip` có lỗi không?"),
        ],
        "options": [
            opt(
                "Mặc định mã thoát của pipeline là của lệnh cuối (`gzip`), mà `gzip` thành công. Thêm `set -o pipefail`.",
                "Có `pipefail`, pipeline lỗi khi bất kỳ lệnh nào lỗi, nên `set -e` sẽ dừng script ngay ở dòng export.",
            ),
            opt(
                "`set -e` chỉ có tác dụng với lệnh `python`, cần thêm `set -x`.",
                "`set -x` chỉ in lệnh ra trước khi chạy, không đổi cách xử lý lỗi.",
            ),
            opt(
                "Cần đổi shebang từ `#!/bin/bash` sang `#!/bin/sh`.",
                "Không đổi gì về mã thoát của pipeline. Còn mất các tính năng của Bash.",
            ),
            opt(
                "Thêm `|| true` sau dòng export để bắt lỗi.",
                "`|| true` làm ngược lại: biến mọi lỗi thành thành công.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Man page của Bash: mã thoát của pipeline là của lệnh cuối cùng, trừ khi bật `pipefail`. `pipefail` tắt sẵn. "
            "Bật nó thì pipeline trả mã lỗi của lệnh lỗi cuối cùng bên phải, nên `set -e` thấy lỗi và dừng script."
        ),
        "tradeoff": vi("Một số lệnh như `grep` trả mã 1 khi không tìm thấy gì. Có `pipefail` thì trường hợp đó cũng làm script dừng, cần xử lý riêng."),
        "changes_when": vi("Nếu một lệnh trong pipeline được phép lỗi, xử lý riêng lệnh đó thay vì tắt `pipefail` cho cả script."),
        "follow_up": vi("Ngoài pipefail, bạn còn đặt tùy chọn nào ở đầu script, và vì sao?"),
        "spoken": vi(
            "Mặc định mã thoát của pipeline là của lệnh cuối, ở đây là gzip, mà gzip thành công nên set -e không thấy lỗi. "
            "Em thêm set -o pipefail, để pipeline lỗi khi bất kỳ lệnh nào lỗi."
        ),
    },
    {
        "id": "sys-fd-bash-2",
        "title": vi("Chạy tay được, cron thì không"),
        "kind": "single",
        "node": P("linux-bash"),
        "level": M,
        "skill": "diagnosis",
        "minutes": 5,
        "objective": vi("Hiểu môi trường tối thiểu của cron và cách viết job không phụ thuộc shell đăng nhập."),
        "tags": ["topic:cron", "topic:bash"],
        "prompt": vi(
            "Dòng crontab: `0 2 * * * run_orders.sh`. Gõ `run_orders.sh` trong terminal thì chạy tốt. Script dùng biến `WAREHOUSE_URL` đặt trong `~/.bashrc` và gọi lệnh `dbt` cài ở `~/.local/bin`. "
            "Trong cron, job không chạy, và không thấy lỗi ở đâu. Bạn sửa thế nào?"
        ),
        "hints": [
            vi("Cron có đọc `~/.bashrc` không?"),
            vi("Cron dùng shell nào mặc định?"),
            vi("Output của job trong cron đi đâu?"),
        ],
        "options": [
            opt(
                "Chạy job bằng `sudo` trong crontab của root để có đủ quyền.",
                "Vấn đề là thiếu biến và đường dẫn, không phải quyền. Root cũng không có `~/.bashrc` của bạn.",
            ),
            opt(
                "Đổi lịch thành `* * * * *` để thấy lỗi nhanh hơn.",
                "Job chạy mỗi phút với cùng lỗi, và có thể chạy chồng lên nhau.",
            ),
            opt(
                "Dùng đường dẫn đầy đủ tới script và tới `dbt`, nạp biến cần thiết trong script từ một file riêng, và ghi output ra log bằng `>> /var/log/orders.log 2>&1`.",
                "Cron chỉ đặt vài biến như SHELL, HOME, LOGNAME, nên phải tự cung cấp đường dẫn và biến. Ghi log để lần sau thấy được lỗi.",
            ),
            opt(
                "Thêm `source ~/.bashrc` ở đầu dòng crontab.",
                "Dòng crontab chạy bằng `/bin/sh`, có thể không hiểu `source`. Nhiều file `.bashrc` còn tự thoát khi không chạy tương tác.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Theo man page crontab(5), cron chỉ đặt vài biến: `SHELL=/bin/sh`, `HOME`, `LOGNAME`. Nó không chạy shell đăng nhập nên không có biến trong `.bashrc`. "
            "Job trong cron phải tự mang đủ đường dẫn và biến, và phải ghi output ra file để thấy được lỗi."
        ),
        "tradeoff": vi("Đặt biến trong một file riêng thì phải giữ file đó an toàn, vì nó có thể chứa thông tin kết nối."),
        "changes_when": vi("Nếu job chạy trong container hay do Airflow gọi, biến môi trường được khai báo ở cấu hình của nền tảng đó."),
        "follow_up": vi("Làm sao để được báo khi job cron lỗi, thay vì tự vào xem log?"),
        "spoken": vi(
            "Cron không đọc bashrc, chỉ có vài biến như SHELL là /bin/sh, HOME, LOGNAME. "
            "Em dùng đường dẫn đầy đủ tới script và dbt, nạp biến trong script từ một file riêng, và ghi output ra file log để thấy lỗi."
        ),
    },
    {
        "id": "sys-fd-bash-3",
        "title": vi("Hai lần chạy chồng nhau"),
        "kind": "single",
        "node": P("linux-bash"),
        "level": S,
        "skill": "reliability",
        "minutes": 7,
        "objective": vi("Ngăn job cron chạy chồng và biết khi nào cron không còn đủ."),
        "tags": ["topic:cron", "topic:idempotency"],
        "prompt": vi(
            "Job nạp đơn hàng chạy lúc 2 giờ sáng bằng cron, thường mất 40 phút. Đêm khuyến mãi nó chạy 26 giờ. Lúc 2 giờ đêm sau, cron gọi lần chạy mới trong khi lần cũ chưa xong. Hai lần cùng xóa rồi ghi lại phân vùng ngày, và bảng đích bị thiếu dữ liệu. "
            "Bạn sửa thế nào?"
        ),
        "hints": [
            vi("Làm sao để lần chạy thứ hai biết lần thứ nhất chưa xong?"),
            vi("Lần chạy thứ hai nên chờ hay thoát ngay?"),
            vi("Bị bỏ qua một lần chạy thì ai cần biết?"),
        ],
        "options": [
            opt(
                "Đổi lịch sang mỗi 48 giờ để không bao giờ chồng.",
                "Chỉ đẩy giới hạn xa hơn. Dữ liệu trễ thêm một ngày, và đêm nào chạy quá 48 giờ vẫn chồng.",
            ),
            opt(
                "Bọc lệnh bằng `flock -n` trên một file khóa để lần chạy sau thoát ngay khi khóa đang bị giữ, ghi log và báo động khi bị bỏ qua, và cho mỗi lần chạy chỉ ghi phân vùng ngày của nó.",
                "Khóa chặn hai lần chạy cùng lúc. `-n` cho thoát ngay thay vì xếp hàng chờ. Báo động giúp biết có ngày bị bỏ qua cần chạy bù, còn ghi theo phân vùng ngày giúp chạy bù an toàn.",
            ),
            opt(
                "Kiểm tra bằng `ps aux | grep run_orders` ở đầu script, thấy thì thoát.",
                "Dễ sai: `grep` có thể tự khớp chính nó, và hai lần chạy cùng kiểm tra một lúc đều không thấy nhau rồi cùng chạy.",
            ),
            opt(
                "Dùng `flock` không có `-n` để lần sau chờ tới khi lần trước xong.",
                "Không còn chồng, nhưng các lần chạy xếp hàng sau một lần chạy rất lâu, và không ai biết đang trễ.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "`flock` giữ một khóa file trong lúc lệnh chạy. Theo man page, `-n` làm nó thoát ngay thay vì chờ khi khóa đang bị giữ. "
            "Thoát im lặng thì không ai biết có ngày bị bỏ qua, nên cần ghi log và báo động. "
            "Mỗi lần chạy chỉ ghi phân vùng của ngày mình, nên chạy bù sau đó không đụng dữ liệu của ngày khác."
        ),
        "tradeoff": vi("Khóa file chỉ có tác dụng trên một máy. Nếu job có thể chạy trên nhiều máy thì cần khóa ở nơi dùng chung, hoặc dùng công cụ điều phối."),
        "changes_when": vi("Khi có nhiều job phụ thuộc nhau và cần retry, chuyển sang Airflow, nơi có thể giới hạn mỗi DAG chỉ một lần chạy cùng lúc."),
        "follow_up": vi("Nếu job chạy trên hai server để dự phòng, bạn ngăn chạy chồng thế nào?"),
        "spoken": vi(
            "Em bọc lệnh bằng flock -n trên một file khóa, để lần chạy sau thoát ngay khi lần trước còn chạy. "
            "Em ghi log và báo động khi bị bỏ qua để biết mà chạy bù, và mỗi lần chỉ ghi phân vùng ngày của nó. "
            "Khóa file chỉ có tác dụng trên một máy, nhiều máy thì cần công cụ điều phối."
        ),
    },
    {
        "id": "sys-fd-multi-nightly-job",
        "title": vi("Job hằng đêm báo thành công giả"),
        "kind": "multi",
        "node": G,
        "level": M,
        "skill": "reliability",
        "minutes": 5,
        "objective": vi("Nhận ra các chỗ trong một job đơn giản có thể báo thành công khi dữ liệu sai."),
        "tags": ["topic:bash", "topic:sql", "topic:python"],
        "prompt": vi(
            "Job hằng đêm: cron gọi một script Bash, script chạy `python export.py | gzip > orders.csv.gz`, nạp file vào kho, rồi chạy SQL dựng bảng doanh thu. "
            "Những chỗ nào dưới đây có thể làm job **báo thành công trong khi dữ liệu sai hoặc thiếu**? Chọn tất cả đáp án đúng."
        ),
        "hints": [
            vi("Với mỗi chỗ, hỏi: nếu nó hỏng, có lệnh nào trả mã lỗi không?"),
            vi("Một câu SQL chạy xong vẫn có thể ra số sai."),
        ],
        "options": [
            opt(
                "Script không bật `pipefail`, nên `export.py` lỗi mà `gzip` thành công thì pipeline vẫn trả 0.",
                "Đúng: mã thoát lấy từ `gzip`, bước nạp chạy tiếp với file thiếu.",
            ),
            opt(
                "Câu SQL dựng bảng doanh thu join `orders` với `payments` khi một đơn có nhiều lần thanh toán.",
                "Đúng: câu SQL chạy thành công, nhưng doanh thu bị cộng lặp.",
            ),
            opt(
                "Script Python ghi log bằng `logging` thay cho `print`.",
                "Không: cách ghi log không làm dữ liệu sai.",
            ),
            opt(
                "Script Python bọc toàn bộ bằng `try/except Exception: pass`.",
                "Đúng: mọi lỗi bị nuốt, script trả mã 0 dù không xuất được gì.",
            ),
            opt(
                "Image Docker của job được pin `python:3.12-slim`.",
                "Không: pin phiên bản làm job ổn định hơn, không làm nó báo thành công giả.",
            ),
        ],
        "correct": [0, 1, 3],
        "explain": vi(
            "Ba chỗ đều cho mã thành công trong khi dữ liệu sai. Pipeline không có `pipefail` lấy mã của `gzip`. Join nhân dòng không báo lỗi gì. `except: pass` nuốt mọi lỗi. "
            "Đó là lý do job cần kiểm tra trên dữ liệu, như so số dòng với nguồn, chứ không chỉ dựa vào mã thoát."
        ),
        "tradeoff": vi("Thêm kiểm tra dữ liệu làm job dài hơn vài phút, đổi lại bắt được lỗi mà mã thoát không bắt được."),
        "pitfalls": [
            vi("Nghĩ rằng cron không báo lỗi tức là dữ liệu đúng. Cron chỉ biết mã thoát của lệnh."),
        ],
    },
    {
        "id": "sys-fd-case-nightly-orders",
        "title": vi("Dựng lại job nạp đơn hàng hằng đêm"),
        "kind": "case",
        "node": G,
        "level": S,
        "skill": "reliability",
        "minutes": 15,
        "objective": vi(
            "Sửa một job hằng đêm từ đầu đến cuối: SQL lọc trùng, Python chịu được file lớn, secret ngoài repo, image gọn, lịch chạy không chồng và báo lỗi đúng."
        ),
        "tags": ["topic:sql", "topic:python", "topic:git", "topic:docker", "topic:bash", "tool:postgresql"],
        "prompt": vi(
            """
**Dựng lại job nạp đơn hàng hằng đêm.** Bạn nhận một job do người cũ để lại. Nó chạy lúc 2 giờ sáng bằng cron trên một VM:
một script Bash gọi Python xuất đơn hàng từ PostgreSQL ra CSV, nạp file vào kho phân tích, rồi chạy SQL dựng bảng doanh thu ngày.
Tuần qua có ba sự cố: báo cáo doanh thu cao hơn thực tế, một đêm job hết bộ nhớ, và một đêm khác cron báo thành công nhưng chỉ nạp được nửa ngày.
Trả lời từng quyết định như khi đứng trước người phỏng vấn.
"""
        ),
        "hints": [
            vi("Mỗi sự cố có một nguyên nhân ở một tầng khác nhau: SQL, Python, shell."),
            vi("Đọc kỹ yêu cầu về RAM, về repo và về thời gian chạy."),
        ],
        "requirements": [
            [vi("Khối lượng"), vi("Khoảng 15.000 đơn mỗi ngày; file giao hàng mùa khuyến mãi tới 6 GB")],
            [vi("Máy chạy"), vi("VM 4 GB RAM, không được nâng cấp")],
            [vi("Nguồn"), vi("Bảng `raw_orders` nhận lại cùng một đơn mỗi khi đổi trạng thái")],
            [vi("Repo"), vi("Repo nội bộ, khoảng 40 người đọc được; hiện có file `.env` chứa mật khẩu")],
            [vi("Thời gian"), vi("Thường 40 phút; có đêm hơn 24 giờ")],
            [vi("Báo lỗi"), vi("Người trực phải biết trước 7 giờ sáng nếu số liệu thiếu")],
        ],
        "steps": [
            {
                "kind": "single",
                "criterion": vi("Doanh thu cao hơn thực tế"),
                "points": 20,
                "prompt": vi("Bảng doanh thu tính `SUM(amount)` trực tiếp trên `raw_orders`. Bạn sửa thế nào?"),
                "options": [
                    opt(
                        "Thêm `DISTINCT` vào `SUM(DISTINCT amount)`.",
                        "Hai đơn khác nhau có cùng số tiền chỉ được tính một lần. Sai theo hướng khác.",
                    ),
                    opt(
                        "Lấy một dòng mới nhất mỗi đơn bằng `ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY updated_at DESC, ingested_at DESC)`, lọc `= 1`, rồi mới cộng.",
                        "Mỗi đơn còn đúng một dòng, trạng thái mới nhất. Cột phụ trong ORDER BY làm kết quả ổn định khi `updated_at` trùng.",
                    ),
                    opt(
                        "Dùng `RANK()` thay `ROW_NUMBER()` để giữ các bản cùng thời điểm.",
                        "Hai bản cùng `updated_at` đều hạng 1, nên đơn đó vẫn bị đếm hai lần.",
                    ),
                    opt(
                        "Xóa bảng `raw_orders` mỗi đêm trước khi nạp.",
                        "Mất lịch sử trạng thái, và đơn cũ đổi trạng thái hôm nay sẽ không còn dòng nào khác để so.",
                    ),
                ],
                "correct": [1],
            },
            {
                "kind": "single",
                "criterion": vi("Hết bộ nhớ khi file lớn"),
                "points": 20,
                "prompt": vi("File giao hàng 6 GB, 40 cột, job dùng 6 cột, VM có 4 GB RAM. Bước làm sạch xử lý từng dòng. Bạn chọn cách nào?"),
                "options": [
                    opt(
                        "`pd.read_csv` cả file, rồi `del df` ngay khi xong để giải phóng.",
                        "Hết bộ nhớ xảy ra ngay lúc đọc cả file, trước khi tới `del`.",
                    ),
                    opt(
                        "Chia file 6 GB thành 6 file bằng tay mỗi đêm khuyến mãi.",
                        "Phụ thuộc người làm tay lúc nửa đêm. Không chạy tự động được.",
                    ),
                    opt(
                        "Đọc bằng `usecols` 6 cột và `chunksize`, làm sạch và ghi từng khúc ra Parquet.",
                        "Bỏ 34 cột ngay lúc đọc và chỉ giữ một khúc trong bộ nhớ. Làm sạch từng dòng không cần cả file.",
                    ),
                    opt(
                        "Tăng swap của VM lên 16 GB.",
                        "Có thể không hết bộ nhớ nữa nhưng chậm đi rất nhiều, và vẫn đọc 34 cột không cần.",
                    ),
                ],
                "correct": [2],
            },
            {
                "kind": "single",
                "criterion": vi("Mật khẩu trong repo"),
                "points": 15,
                "prompt": vi("File `.env` có mật khẩu database đã nằm trong lịch sử repo nhiều tháng. Bạn xử lý thế nào?"),
                "options": [
                    opt(
                        "Đổi mật khẩu, đưa mật khẩu mới vào biến môi trường hoặc secret trên VM, `git rm --cached .env` và thêm vào `.gitignore`.",
                        "Mật khẩu cũ vô dụng kể cả trong các bản clone. Repo không còn theo dõi file, và `.gitignore` ngăn nó quay lại.",
                    ),
                    opt(
                        "Thêm `.env` vào `.gitignore`.",
                        "Không áp dụng cho file đã được track. File và mật khẩu vẫn còn.",
                    ),
                    opt(
                        "Xóa `.env` ở commit mới.",
                        "Các commit cũ vẫn chứa mật khẩu, và mật khẩu vẫn dùng được.",
                    ),
                    opt(
                        "Mã hóa mật khẩu bằng base64 trong `.env`.",
                        "base64 không phải mã hóa. Ai cũng giải ra được trong một lệnh.",
                    ),
                ],
                "correct": [0],
            },
            {
                "kind": "multi",
                "criterion": vi("Đóng gói vào container"),
                "points": 15,
                "prompt": vi("Bạn chuyển job vào Docker. Những lựa chọn nào đúng? Chọn tất cả."),
                "options": [
                    opt("Pin base image, ví dụ `python:3.12-slim`.", "Build lại ra cùng kết quả, không bị đổi ngầm qua tag `latest`."),
                    opt("Copy `requirements.txt` và cài package trước khi copy code.", "Sửa code không làm cài lại package nhờ build cache."),
                    opt("`COPY . .` để chắc chắn không thiếu file.", "Đưa cả `.env` và file dữ liệu vào image, và làm hỏng build cache."),
                    opt("Truyền mật khẩu bằng biến môi trường lúc chạy.", "Image không chứa secret."),
                    opt("Giữ `gcc` trong image cuối để phòng khi cần cài thêm package.", "Image to hơn và mang công cụ build không cần lúc chạy. Multi-stage build để `gcc` chỉ ở stage build."),
                ],
                "correct": [0, 1, 3],
            },
            {
                "kind": "single",
                "criterion": vi("Script dừng đúng khi lỗi"),
                "points": 15,
                "prompt": vi("Đêm `export.py` lỗi, cron vẫn báo thành công và bước nạp chạy với file thiếu. Script có dòng `python export.py | gzip > orders.csv.gz`. Bạn sửa gì?"),
                "options": [
                    opt(
                        "Thêm `|| true` sau mỗi lệnh để script luôn chạy hết.",
                        "Làm ngược lại: mọi lỗi thành thành công.",
                    ),
                    opt(
                        "Chạy script hai lần mỗi đêm cho chắc.",
                        "Lần nào cũng báo thành công giả như nhau.",
                    ),
                    opt(
                        "Thêm `set -x` để in lệnh ra log.",
                        "Có thêm log nhưng script vẫn chạy tiếp sau lỗi.",
                    ),
                    opt(
                        "Đầu script `set -euo pipefail`, để pipeline lỗi khi `export.py` lỗi và script dừng ngay.",
                        "Mã thoát của pipeline không còn chỉ là của `gzip`. Script dừng trước bước nạp.",
                    ),
                ],
                "correct": [3],
            },
            {
                "kind": "single",
                "criterion": vi("Lịch chạy và báo động"),
                "points": 15,
                "prompt": vi("Có đêm job chạy hơn 24 giờ, và người trực phải biết trước 7 giờ sáng nếu số liệu thiếu. Bạn đặt lịch thế nào?"),
                "options": [
                    opt(
                        "Giữ cron như cũ, nhờ người trực mở dashboard mỗi sáng xem số có hợp lý không.",
                        "Phụ thuộc mắt người. Chạy chồng vẫn xảy ra.",
                    ),
                    opt(
                        "`flock -n` trên file khóa, output vào file log, và một bước kiểm tra cuối so số dòng với nguồn, gửi báo động nếu lệch hoặc nếu lần chạy bị bỏ qua.",
                        "Không còn chạy chồng. Báo động dựa trên dữ liệu thật, nên bắt được cả lỗi mà mã thoát không bắt được.",
                    ),
                    opt(
                        "Đổi lịch sang 22 giờ để có thêm thời gian.",
                        "Đêm chạy hơn 24 giờ vẫn chồng, và dữ liệu của ngày chưa đủ lúc 22 giờ.",
                    ),
                    opt(
                        "Dùng `flock` không có `-n` để các lần chạy xếp hàng.",
                        "Không chồng, nhưng các lần sau chờ lặng lẽ và không ai được báo.",
                    ),
                ],
                "correct": [1],
            },
        ],
        "explain": vi(
            "Ba sự cố đến từ ba tầng. SQL cộng cả bản trùng, sửa bằng ROW_NUMBER. Python đọc cả file, sửa bằng usecols và chunksize. Shell lấy mã thoát của `gzip`, sửa bằng pipefail. "
            "Mật khẩu đã lộ phải được đổi trước. Container được pin phiên bản, sắp lệnh theo cache và không chứa secret. "
            "Cuối cùng, flock chặn chạy chồng, và một bước kiểm tra trên dữ liệu gửi báo động khi số liệu thiếu."
        ),
        "tradeoff": vi(
            "Cron cộng flock cộng script kiểm tra là đủ cho một job. Khi có nhiều job phụ thuộc nhau, cần retry và cần xem lịch sử chạy, công cụ điều phối như Airflow sẽ gọn hơn."
        ),
        "pitfalls": [
            vi("Tin vào mã thoát: SQL nhân dòng và pipeline không có pipefail đều trả thành công."),
            vi("Chỉ xóa `.env` khỏi repo mà không đổi mật khẩu."),
        ],
    },
]

"""Build and verify original Chalkline interview variants (not copied source questions).

backend/.venv/bin/python scripts/build_interview_cases.py
"""

import datetime as dt
import decimal
import json
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
TABLES = {
    "employees": {
        "columns": [
            ["employee_id", "INTEGER"],
            ["name", "VARCHAR"],
            ["department", "VARCHAR"],
            ["salary", "INTEGER"],
        ],
        "rows": [
            [1, "An", "Engineering", 120],
            [2, "Binh", "Engineering", 100],
            [3, "Chi", "Engineering", 100],
            [4, "Dung", "Engineering", 80],
            [5, "Eva", "Analytics", 110],
            [6, "Farah", "Analytics", 90],
            [7, "Gia", "Analytics", 90],
            [8, "Huy", "Support", 70],
        ],
    },
    "customers": {
        "columns": [
            ["customer_id", "INTEGER"],
            ["name", "VARCHAR"],
            ["joined_on", "DATE"],
        ],
        "rows": [
            [1, "An", "2025-01-01"],
            [2, "Binh", "2025-01-01"],
            [3, "Chi", "2025-01-02"],
            [4, "Dung", "2025-01-02"],
            [5, "Eva", "2025-01-03"],
            [6, "Farah", "2025-01-03"],
        ],
    },
    "orders": {
        "columns": [
            ["order_id", "INTEGER"],
            ["customer_id", "INTEGER"],
            ["ordered_at", "DATE"],
            ["amount", "INTEGER"],
            ["status", "VARCHAR"],
        ],
        "rows": [
            [11, 1, "2025-01-01", 80, "paid"],
            [12, 1, "2025-01-02", 40, "paid"],
            [13, 2, "2025-01-02", 50, "cancelled"],
            [14, 3, "2025-01-03", 60, "paid"],
            [15, 1, "2025-01-04", 100, "paid"],
            [16, 2, "2025-01-04", 90, "paid"],
            [17, 4, "2025-01-05", 30, "paid"],
            [18, 3, "2025-01-06", 120, "paid"],
            [19, 1, "2025-02-01", 70, "paid"],
            [20, 3, "2025-02-02", 180, "paid"],
            [21, 2, "2025-02-02", 60, "paid"],
            [22, 5, "2025-02-03", 50, "cancelled"],
        ],
    },
    "daily_metrics": {
        "columns": [["day", "DATE"], ["visitors", "INTEGER"], ["revenue", "INTEGER"]],
        "rows": [
            ["2025-01-01", 100, 10],
            ["2025-01-02", 140, 20],
            ["2025-01-04", 180, 40],
            ["2025-01-05", 220, 50],
            ["2025-01-06", 260, 60],
        ],
    },
    "payments": {
        "columns": [
            ["payment_id", "INTEGER"],
            ["customer_id", "INTEGER"],
            ["paid_at", "TIMESTAMP"],
            ["amount", "INTEGER"],
        ],
        "rows": [
            [1, 1, "2025-01-01 09:00:00", 80],
            [2, 1, "2025-01-01 09:05:00", 80],
            [3, 1, "2025-01-01 09:20:00", 80],
            [4, 2, "2025-01-01 10:00:00", 90],
            [5, 2, "2025-01-01 10:10:00", 90],
            [6, 2, "2025-01-01 10:11:00", 60],
        ],
    },
    "events": {
        "columns": [
            ["event_id", "INTEGER"],
            ["user_id", "INTEGER"],
            ["event_at", "TIMESTAMP"],
            ["event_type", "VARCHAR"],
        ],
        "rows": [
            [1, 1, "2025-01-01 09:00:00", "view"],
            [2, 1, "2025-01-01 09:10:00", "cart"],
            [3, 1, "2025-01-01 09:20:00", "purchase"],
            [4, 1, "2025-01-01 09:20:00", "purchase"],
            [5, 1, "2025-01-01 10:00:00", "view"],
            [6, 2, "2025-01-01 11:00:00", "view"],
            [7, 2, "2025-01-01 11:30:00", "cart"],
            [8, 3, "2025-01-03 08:00:00", "view"],
            [9, 3, "2025-01-03 08:10:00", "purchase"],
        ],
    },
    "logins": {
        "columns": [["user_id", "INTEGER"], ["login_day", "DATE"]],
        "rows": [
            [1, "2025-01-01"],
            [1, "2025-01-02"],
            [1, "2025-01-02"],
            [1, "2025-01-03"],
            [2, "2025-01-02"],
            [3, "2025-01-04"],
            [4, "2025-01-03"],
        ],
    },
}
REFS = {
    "salary": ("FAANG", "Second Highest Salary", "sql-second-highest-salary"),
    "rank": ("Amazon", "Highest-Grossing Items", "sql-highest-grossing"),
    "orders": ("Uber", "User's Third Transaction", "sql-third-transaction"),
    "activation": ("TikTok", "Signup Activation Rate", "signup-confirmation-rate"),
    "rolling": ("Twitter", "Tweets' Rolling Averages", "rolling-average-tweets"),
    "payments": ("Stripe", "Repeated Payments", "repeated-payments"),
    "retention": ("Facebook", "Active User Retention", "user-retention"),
    "dedup": ("LinkedIn", "Duplicate Job Listings", "duplicate-job-listings"),
}
CASES = []


def add(slug, difficulty, topic, tables, ref, title, prompt, sql, steps):
    company, source_title, source_slug = REFS[ref]
    CASES.append(
        {
            "id": slug,
            "difficulty": difficulty,
            "topic": topic,
            "tables": tables.split(),
            "minutes": {"Easy": 10, "Medium": 20, "Hard": 30}[difficulty],
            "reference": {
                "provider": "DataLemur",
                "company": company,
                "title": source_title,
                "url": f"https://datalemur.com/questions/{source_slug}",
            },
            "title": dict(zip(("vi", "en"), title, strict=True)),
            "prompt": dict(zip(("vi", "en"), prompt, strict=True)),
            "solution": sql,
            "hints": {lang: [steps[0][i]] for i, lang in enumerate(("vi", "en"))},
            "explanation": {
                lang: [step[i] for step in steps] for i, lang in enumerate(("vi", "en"))
            },
            "ordered": True,
            "starter": f"SELECT *\nFROM {tables.split()[0]};",
        }
    )


add(
    "paid-revenue",
    "Easy",
    "Aggregation",
    "orders",
    "rank",
    ("Doanh thu đơn đã thanh toán", "Revenue from paid orders"),
    (
        (
            "Với khách có đơn paid, trả customer_id, paid_orders và revenue. "
            "Bỏ đơn cancelled; sắp revenue giảm dần rồi customer_id tăng dần."
        ),
        (
            "For customers with paid orders, return customer_id, paid_orders "
            "and revenue. Exclude cancelled orders; sort by revenue "
            "descending, then customer_id ascending."
        ),
    ),
    (
        "SELECT customer_id, COUNT(*) AS paid_orders, SUM(amount) AS "
        "revenue FROM orders WHERE status='paid' GROUP BY customer_id "
        "ORDER BY revenue DESC, customer_id;"
    ),
    [
        (
            "Lọc trạng thái trước khi nhóm để đơn hủy không vào số đơn hoặc doanh thu.",
            "Filter status before grouping so cancellations affect neither count nor revenue.",
        ),
        (
            "Một nhóm là một khách. COUNT và SUM phải cùng grain.",
            "One group represents one customer. COUNT and SUM must use that same grain.",
        ),
    ],
)
add(
    "never-paid",
    "Easy",
    "Joins",
    "customers orders",
    "activation",
    ("Khách chưa có đơn thanh toán", "Customers with no paid orders"),
    (
        (
            "Trả customer_id, name của khách chưa từng có đơn paid, kể cả "
            "người chỉ có đơn cancelled. Sắp customer_id."
        ),
        (
            "Return customer_id and name for customers who have never had a "
            "paid order, including those with only cancelled orders. Sort by "
            "customer_id."
        ),
    ),
    (
        "SELECT c.customer_id,c.name FROM customers c WHERE NOT EXISTS "
        "(SELECT 1 FROM orders o WHERE o.customer_id=c.customer_id AND "
        "o.status='paid') ORDER BY c.customer_id;"
    ),
    [
        (
            "Bắt đầu từ customers để giữ cả người không có đơn nào.",
            "Start from customers to retain people with no orders at all.",
        ),
        (
            (
                "NOT EXISTS kiểm tra không có đơn thỏa điều kiện; không nhầm đơn "
                "hủy với đơn đã trả tiền."
            ),
            (
                "NOT EXISTS tests the absence of a qualifying order; a "
                "cancellation does not count as payment."
            ),
        ),
    ],
)
add(
    "repeat-buyers",
    "Easy",
    "Aggregation",
    "orders",
    "orders",
    ("Khách mua lặp lại", "Repeat buyers"),
    (
        "Tìm khách có ít nhất hai đơn paid. Trả customer_id, paid_orders; sắp customer_id.",
        (
            "Find customers with at least two paid orders. Return customer_id "
            "and paid_orders, ordered by customer_id."
        ),
    ),
    (
        "SELECT customer_id,COUNT(*) AS paid_orders FROM orders WHERE "
        "status='paid' GROUP BY customer_id HAVING COUNT(*)>=2 ORDER BY "
        "customer_id;"
    ),
    [
        (
            "WHERE loại đơn không hợp lệ trước khi đếm.",
            "WHERE removes nonqualifying orders before counting.",
        ),
        (
            "HAVING lọc số đơn của cả nhóm, không phải một dòng đầu vào.",
            "HAVING filters a group count rather than an individual input row.",
        ),
    ],
)
add(
    "second-salary",
    "Medium",
    "Subqueries",
    "employees",
    "salary",
    ("Mức lương phân biệt thứ hai", "Second distinct pay level"),
    (
        (
            "Trả một dòng second_salary là mức lương phân biệt cao thứ hai. "
            "Nếu không có mức thứ hai, trả NULL. Đồng lương không tạo thêm "
            "mức."
        ),
        (
            "Return one second_salary row containing the second-highest "
            "distinct salary. Return NULL when no second level exists. Equal "
            "salaries belong to the same level."
        ),
    ),
    (
        "SELECT MAX(salary) AS second_salary FROM employees WHERE "
        "salary<(SELECT MAX(salary) FROM employees);"
    ),
    [
        (
            "Loại toàn bộ mức cao nhất, không chỉ một người có mức lương đó.",
            "Exclude the highest pay level, not just one person receiving it.",
        ),
        (
            "MAX phần còn lại trả mức kế tiếp; tập rỗng cho một dòng NULL.",
            "MAX over what remains gives the next level; an empty input produces one NULL row.",
        ),
    ],
)
add(
    "department-top-two",
    "Medium",
    "Window functions",
    "employees",
    "salary",
    ("Hai bậc lương cao nhất mỗi phòng", "Top two pay bands per department"),
    (
        (
            "Trả department, name, salary thuộc hai mức lương cao nhất trong "
            "phòng. Giữ đồng hạng; sắp department, salary giảm dần, name."
        ),
        (
            "Return department, name and salary for employees in each "
            "department's top two distinct pay bands. Include ties; sort by "
            "department, salary descending, then name."
        ),
    ),
    (
        "WITH r AS (SELECT *,DENSE_RANK() OVER(PARTITION BY department "
        "ORDER BY salary DESC) AS band FROM employees) SELECT "
        "department,name,salary FROM r WHERE band<=2 ORDER BY "
        "department,salary DESC,name;"
    ),
    [
        (
            "DENSE_RANK gán đồng lương cùng bậc và không để trống bậc tiếp.",
            "DENSE_RANK assigns ties the same band without leaving gaps.",
        ),
        (
            "Lọc sau xếp hạng để giữ hai mức, thay vì chỉ hai người.",
            "Filter after ranking to retain two pay levels rather than two people.",
        ),
    ],
)
add(
    "salary-share",
    "Medium",
    "Window functions",
    "employees",
    "salary",
    ("Tỷ trọng lương trong phòng", "Department payroll share"),
    (
        (
            "Trả employee_id, department, salary_pct là phần trăm quỹ lương "
            "phòng của mỗi người, làm tròn hai chữ số. Sắp employee_id."
        ),
        (
            "Return employee_id, department and salary_pct, each employee's "
            "percentage of departmental payroll rounded to two decimals. Sort "
            "by employee_id."
        ),
    ),
    (
        "SELECT employee_id,department,ROUND(100.0*salary/SUM(salary) "
        "OVER(PARTITION BY department),2) AS salary_pct FROM employees "
        "ORDER BY employee_id;"
    ),
    [
        (
            "Window SUM giữ nguyên một dòng cho mỗi nhân viên.",
            "A window SUM preserves one row per employee.",
        ),
        (
            "Chia cho tổng cùng phòng, nhân 100.0 rồi mới làm tròn.",
            "Divide by that department's total, multiply by 100.0, then round.",
        ),
    ],
)
add(
    "third-paid-order",
    "Medium",
    "Window functions",
    "orders",
    "orders",
    ("Đơn thanh toán thứ ba", "Third paid order"),
    (
        (
            "Trả customer_id, order_id, ordered_at của đơn paid thứ ba mỗi "
            "khách. Cùng ngày thì order_id nhỏ trước; sắp customer_id."
        ),
        (
            "Return customer_id, order_id and ordered_at for each customer's "
            "third paid order. Break same-day ties by order_id ascending; sort "
            "by customer_id."
        ),
    ),
    (
        "WITH x AS (SELECT *,ROW_NUMBER() OVER(PARTITION BY customer_id "
        "ORDER BY ordered_at,order_id) AS rn FROM orders WHERE "
        "status='paid') SELECT customer_id,order_id,ordered_at FROM x "
        "WHERE rn=3 ORDER BY customer_id;"
    ),
    [
        (
            "Lọc paid trước ROW_NUMBER để đơn hủy không chiếm vị trí.",
            "Filter paid orders before ROW_NUMBER so a cancellation cannot consume a position.",
        ),
        (
            "Thêm order_id để thứ tự ổn định khi ngày trùng nhau.",
            "Include order_id for deterministic ordering when dates tie.",
        ),
    ],
)
add(
    "latest-order",
    "Easy",
    "Window functions",
    "orders",
    "orders",
    ("Đơn gần nhất của từng khách", "Latest order per customer"),
    (
        (
            "Lấy đơn mới nhất mỗi khách bất kể trạng thái. Trả customer_id, "
            "order_id, status; cùng ngày lấy order_id lớn nhất. Sắp "
            "customer_id."
        ),
        (
            "Find each customer's latest order regardless of status. Return "
            "customer_id, order_id and status; same-day ties use the greatest "
            "order_id. Sort by customer_id."
        ),
    ),
    (
        "WITH x AS (SELECT *,ROW_NUMBER() OVER(PARTITION BY customer_id "
        "ORDER BY ordered_at DESC,order_id DESC) AS rn FROM orders) SELECT "
        "customer_id,order_id,status FROM x WHERE rn=1 ORDER BY "
        "customer_id;"
    ),
    [
        (
            "Xếp ngày và order_id cùng giảm dần.",
            "Order by descending date and descending order_id.",
        ),
        (
            "Lấy rn=1; MAX(date) và MAX(id) riêng có thể chỉ hai dòng khác nhau.",
            "Select rn=1; independent MAX(date) and MAX(id) could identify different rows.",
        ),
    ],
)
add(
    "running-revenue",
    "Easy",
    "Window functions",
    "orders",
    "rolling",
    ("Doanh thu tích lũy từng ngày", "Daily cumulative revenue"),
    (
        (
            "Trả ordered_at, daily_revenue, running_revenue từ đơn paid. Chỉ "
            "hiện ngày có doanh thu; sắp ordered_at."
        ),
        (
            "Return ordered_at, daily_revenue and running_revenue from paid "
            "orders. Include only days with revenue; sort by ordered_at."
        ),
    ),
    (
        "WITH d AS (SELECT ordered_at,SUM(amount) AS daily_revenue FROM "
        "orders WHERE status='paid' GROUP BY ordered_at) SELECT "
        "*,SUM(daily_revenue) OVER(ORDER BY ordered_at ROWS BETWEEN "
        "UNBOUNDED PRECEDING AND CURRENT ROW) AS running_revenue FROM d "
        "ORDER BY ordered_at;"
    ),
    [
        (
            "Nhóm theo ngày trước để cửa sổ chạy trên grain ngày.",
            "Aggregate to days first so the window operates at daily grain.",
        ),
        (
            "Khung từ đầu đến hiện tại tạo tổng tích lũy.",
            "A frame from the beginning through the current row produces a cumulative total.",
        ),
    ],
)
add(
    "three-observations",
    "Medium",
    "Window functions",
    "daily_metrics",
    "rolling",
    ("Trung bình ba lần ghi nhận", "Three-observation moving average"),
    (
        (
            "Trả day, visitors, moving_avg của tối đa ba lần ghi nhận gần "
            "nhất, làm tròn hai chữ số. Không thêm ngày bị thiếu; sắp day."
        ),
        (
            "Return day, visitors and moving_avg over up to three latest "
            "observations, rounded to two decimals. Do not invent missing "
            "dates; sort by day."
        ),
    ),
    (
        "SELECT day,visitors,ROUND(AVG(visitors) OVER(ORDER BY day ROWS "
        "BETWEEN 2 PRECEDING AND CURRENT ROW),2) AS moving_avg FROM "
        "daily_metrics ORDER BY day;"
    ),
    [
        (
            "Đề yêu cầu ba dòng ghi nhận, không phải ba ngày lịch.",
            "The frame contains three recorded observations, not three calendar days.",
        ),
        (
            "AVG ở hai dòng đầu dùng cửa sổ ngắn hơn thay vì giả có đủ ba dòng.",
            "AVG uses shorter windows for the first two rows rather than inventing observations.",
        ),
    ],
)
add(
    "calendar-window",
    "Hard",
    "Date & time",
    "daily_metrics",
    "rolling",
    ("Tổng trong ba ngày lịch", "Three-calendar-day revenue window"),
    (
        (
            "Trả day, revenue_3d trong khoảng đóng [day-2 ngày, day], kể cả "
            "khi thiếu ngày ở giữa. Không sinh ngày mới; sắp day."
        ),
        (
            "Return day and revenue_3d over the inclusive interval [day minus "
            "2 days, day], even when dates are missing. Do not create extra "
            "output dates; sort by day."
        ),
    ),
    (
        "SELECT day,SUM(revenue) OVER(ORDER BY day RANGE BETWEEN INTERVAL "
        "'2 days' PRECEDING AND CURRENT ROW) AS revenue_3d FROM "
        "daily_metrics ORDER BY day;"
    ),
    [
        (
            "RANGE dùng giá trị ngày; ROWS có thể kéo một quan sát quá cũ vào cửa sổ.",
            "RANGE follows date values; ROWS could include an observation that is too old.",
        ),
        (
            "Khoảng đóng gồm hôm nay và hai ngày lịch trước đó.",
            "The inclusive range covers today and its two preceding calendar dates.",
        ),
    ],
)
add(
    "payment-retries",
    "Medium",
    "Data quality",
    "payments",
    "payments",
    ("Thanh toán có thể bị lặp", "Potential payment retries"),
    (
        (
            "Trả payment_id nếu lần trước trong cùng (customer_id, amount) "
            "cách từ 0 đến 10 phút, tính cả hai đầu. Thứ tự là paid_at rồi "
            "payment_id; kết quả sắp payment_id."
        ),
        (
            "Return payment_id when the previous payment with the same "
            "customer_id and amount was 0 to 10 minutes earlier, inclusive. "
            "Order by paid_at then payment_id; sort output by payment_id."
        ),
    ),
    (
        "WITH x AS (SELECT *,LAG(paid_at) OVER(PARTITION BY "
        "customer_id,amount ORDER BY paid_at,payment_id) AS previous_at "
        "FROM payments) SELECT payment_id FROM x WHERE "
        "EXTRACT(EPOCH FROM paid_at-previous_at) BETWEEN 0 AND 600 ORDER "
        "BY payment_id;"
    ),
    [
        (
            "Chia theo cả khách và số tiền trước khi lấy LAG.",
            "Partition by both customer and amount before applying LAG.",
        ),
        (
            (
                "So giây để tránh làm tròn sai ranh giới mười phút. Đây là cờ kiểm "
                "tra, chưa phải kết luận gian lận."
            ),
            (
                "Compare seconds to preserve the ten-minute boundary. This is a "
                "review flag, not a fraud verdict."
            ),
        ),
    ],
)
add(
    "deduplicate-events",
    "Easy",
    "Data quality",
    "events",
    "dedup",
    ("Khử trùng theo khóa nghiệp vụ", "Deduplicate business events"),
    (
        (
            "Event trùng khi user_id, event_at, event_type bằng nhau. Giữ "
            "event_id nhỏ nhất; trả đủ bốn cột, sắp event_id."
        ),
        (
            "Events are duplicates when user_id, event_at and event_type "
            "match. Keep the smallest event_id; return all four columns, "
            "sorted by event_id."
        ),
    ),
    (
        "WITH x AS (SELECT *,ROW_NUMBER() OVER(PARTITION BY "
        "user_id,event_at,event_type ORDER BY event_id) AS rn FROM events) "
        "SELECT event_id,user_id,event_at,event_type FROM x WHERE rn=1 "
        "ORDER BY event_id;"
    ),
    [
        (
            "Khóa nghiệp vụ không gồm ID nạp riêng của từng dòng.",
            "The business key excludes each row's unique ingestion ID.",
        ),
        (
            "ROW_NUMBER chọn bản đại diện ổn định; DISTINCT toàn bảng không loại các ID khác nhau.",
            (
                "ROW_NUMBER selects a deterministic representative; DISTINCT "
                "across every column would retain different IDs."
            ),
        ),
    ],
)
add(
    "activity-sessions",
    "Hard",
    "Date & time",
    "events",
    "retention",
    ("Chia phiên theo khoảng nghỉ", "Sessionize activity gaps"),
    (
        (
            "Phiên mới bắt đầu ở event đầu hoặc khi khoảng nghỉ hơn 30 phút. "
            "Trả event_id, user_id, session_id từ 1 cho mỗi user. Sắp user_id, "
            "event_at, event_id; giữ event trùng."
        ),
        (
            "A session starts at the first event or after a gap strictly "
            "greater than 30 minutes. Return event_id, user_id and session_id "
            "starting at 1 per user. Sort by user_id, event_at and event_id; "
            "retain duplicate events."
        ),
    ),
    (
        "WITH gaps AS (SELECT *,LAG(event_at) OVER(PARTITION BY user_id "
        "ORDER BY event_at,event_id) AS previous_at FROM events), flags AS "
        "(SELECT *,CASE WHEN previous_at IS NULL OR "
        "EXTRACT(EPOCH FROM event_at-previous_at)>1800 THEN 1 ELSE 0 END "
        "AS new_session FROM gaps) SELECT "
        "event_id,user_id,SUM(new_session) OVER(PARTITION BY user_id ORDER "
        "BY event_at,event_id ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT "
        "ROW) AS session_id FROM flags ORDER BY user_id,event_at,event_id;"
    ),
    [
        (
            "LAG tìm khoảng nghỉ của từng user, event_id phá hòa timestamp.",
            "LAG finds each user's previous event; event_id breaks timestamp ties.",
        ),
        (
            "Cộng tích lũy cờ bắt đầu phiên. Đúng 30 phút vẫn trong phiên cũ.",
            "Cumulatively sum session-start flags. Exactly 30 minutes stays in the old session.",
        ),
    ],
)
add(
    "day-one-retention",
    "Medium",
    "Product analytics",
    "customers logins",
    "retention",
    ("Retention đúng ngày kế tiếp", "Exact next-day retention"),
    (
        (
            "Trả retention_pct: phần trăm customers có login đúng joined_on+1 "
            "ngày. Mỗi người chỉ tính một lần; làm tròn hai chữ số."
        ),
        (
            "Return retention_pct: the percentage of customers with a login "
            "exactly one day after joined_on. Count each person once and round "
            "to two decimals."
        ),
    ),
    (
        "SELECT ROUND(100.0*COUNT(DISTINCT "
        "l.user_id)/NULLIF(COUNT(DISTINCT c.customer_id),0),2) AS "
        "retention_pct FROM customers c LEFT JOIN logins l ON "
        "l.user_id=c.customer_id AND l.login_day=c.joined_on+INTERVAL '1 "
        "day';"
    ),
    [
        (
            "So đúng D+1 thay vì bất kỳ ngày nào sau đăng ký.",
            "Match exactly D+1 rather than any day after signup.",
        ),
        (
            "LEFT JOIN giữ tất cả khách trong mẫu số; DISTINCT loại login trùng.",
            "LEFT JOIN keeps all customers in the denominator; DISTINCT removes duplicate logins.",
        ),
    ],
)
add(
    "seven-day-activation",
    "Medium",
    "Product analytics",
    "customers events",
    "activation",
    ("Kích hoạt trong bảy ngày đầu", "First-seven-days purchase activation"),
    (
        (
            "Một khách kích hoạt nếu có purchase trong [joined_on, joined_on+7 "
            "ngày). Trả activation_pct của toàn bộ customers, làm tròn hai chữ "
            "số; không đếm lặp người."
        ),
        (
            "A customer activates after a purchase in [joined_on, joined_on "
            "plus 7 days). Return activation_pct across all customers, rounded "
            "to two decimals; count each person once."
        ),
    ),
    (
        "SELECT ROUND(100.0*COUNT(DISTINCT "
        "e.user_id)/NULLIF(COUNT(DISTINCT c.customer_id),0),2) AS "
        "activation_pct FROM customers c LEFT JOIN events e ON "
        "e.user_id=c.customer_id AND e.event_type='purchase' AND "
        "e.event_at>=c.joined_on AND e.event_at<c.joined_on+INTERVAL '7 "
        "days';"
    ),
    [
        (
            "Điều kiện event ở ON giữ cả khách chưa kích hoạt trong mẫu số.",
            "Event predicates belong in ON to retain nonactivated customers in the denominator.",
        ),
        (
            "COUNT DISTINCT tránh đếm nhiều purchase của cùng một khách.",
            (
                "COUNT DISTINCT prevents multiple purchases by one customer from "
                "inflating the numerator."
            ),
        ),
    ],
)


def encode(value):
    if isinstance(value, dt.datetime):
        return value.isoformat(sep=" ")
    if isinstance(value, dt.date):
        return value.isoformat()
    if isinstance(value, decimal.Decimal):
        return float(value)
    return value


def main():
    connection = duckdb.connect()
    for name, table in TABLES.items():
        columns = ", ".join(f'"{key}" {kind}' for key, kind in table["columns"])
        connection.execute(f'CREATE TABLE "{name}" ({columns})')
        slots = ", ".join("?" for _ in table["columns"])
        connection.executemany(f'INSERT INTO "{name}" VALUES ({slots})', table["rows"])
    for case in CASES:
        cursor = connection.execute(case["solution"])
        case["expected"] = {
            "columns": [column[0] for column in cursor.description],
            "rows": [[encode(value) for value in row] for row in cursor.fetchall()],
        }
    output = ROOT / "datasets/interview_cases/catalog.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        json.dumps(
            {
                "schema_version": 1,
                "authorship": (
                    "Original Chalkline variants; links identify related patterns, not "
                    "verbatim questions or verified interview frequency."
                ),
                "tables": TABLES,
                "cases": CASES,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n"
    )
    print(f"Verified {len(CASES)} original VI/EN interview cases: {output}")


if __name__ == "__main__":
    main()

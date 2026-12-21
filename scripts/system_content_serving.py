"""Copied from specs/067-system-interview/incoming/serving/ for local review (2026-12-05).
Figures without a component yet are left out here; the incoming file keeps the ::fig lines.
"""

"""System Design content (spec 067): the Serving area.

Written 2026-12-05 by Claude Opus 5.5 from official docs (dbt Semantic Layer and MetricFlow,
Cube, Looker, Superset, Power BI, Hightouch, PostgreSQL, BigQuery, Snowflake). Running example:
the home-goods shop from the Modeling area, whose warehouse already has fact_order_line,
fact_order and dim_customer, with about 60 people reading dashboards daily. Numbers are
illustrative.
"""

from system_content import J, M, S, bilingual, opt, vi

G = "area:serving"


def P(slug: str) -> str:
    return f"{G}/{slug}"


def src(title: str, url: str, note: str) -> dict:
    return {"title": title, "url": url, "note": note}


DBT = "https://docs.getdbt.com"
SRC_DBT_SL = src("dbt Semantic Layer (dbt Docs)", f"{DBT}/docs/use-dbt-semantic-layer/dbt-sl", "Define metrics once in the modeling layer; joins handled automatically.")
SRC_DBT_MF = src("About MetricFlow (dbt Docs)", f"{DBT}/docs/build/about-metricflow", "Generates SQL from semantic models and metrics defined in YAML.")
SRC_DBT_METRICS = src("Creating metrics (dbt Docs)", f"{DBT}/docs/build/metrics-overview", "Simple, cumulative, ratio, derived and conversion metrics.")
SRC_DBT_EXPOSURES = src("Exposures (dbt Docs)", f"{DBT}/docs/build/exposures", "Declare the dashboards and apps that use your models.")
SRC_CUBE = src("Cube introduction (Cube Docs)", "https://cube.dev/docs/product/introduction", "An analytics platform built on a semantic layer.")
SRC_CUBE_PREAGG = src("Using pre-aggregations (Cube Docs)", "https://cube.dev/docs/product/caching/using-pre-aggregations", "Aggregate awareness: serve queries from materialized rollups.")
SRC_LOOKML = src("What is LookML? (Looker)", "https://cloud.google.com/looker/docs/what-is-lookml", "Write SQL expressions once, in one place.")
SRC_SUPERSET = src("Superset introduction", "https://superset.apache.org/user-docs/intro", "No-code charts, SQL editor, a lightweight semantic layer.")
SRC_PBI_MODES = src("Semantic model modes in the Power BI service (Microsoft Learn)", "https://learn.microsoft.com/en-us/power-bi/connect-data/service-dataset-modes-understand", "Import versus DirectQuery and their limits.")
SRC_HIGHTOUCH = src("Reverse ETL concepts (Hightouch Docs)", "https://hightouch.com/docs/getting-started/concepts", "Models with primary keys, sync modes and schedules, change data capture.")
SRC_PG_MV = src("Materialized Views (PostgreSQL)", "https://www.postgresql.org/docs/current/rules-materializedviews.html", "Persisted query results that cannot be updated directly.")
SRC_PG_REFRESH = src("REFRESH MATERIALIZED VIEW (PostgreSQL)", "https://www.postgresql.org/docs/current/sql-refreshmaterializedview.html", "Full replacement; CONCURRENTLY avoids blocking reads but needs a unique index.")
SRC_BQ_MV = src("Introduction to materialized views (BigQuery)", "https://cloud.google.com/bigquery/docs/materialized-views-intro", "Incremental views stay fresh; non-incremental views rerun the full query.")
SRC_BQ_BI = src("BI Engine introduction (BigQuery)", "https://cloud.google.com/bigquery/docs/bi-engine-intro", "In-memory caching of frequently used data.")
SRC_SF_CACHE = src("Using persisted query results (Snowflake)", "https://docs.snowflake.com/en/user-guide/querying-persisted-results", "Result cache: 24 hours, reset on reuse up to 31 days, only if the data has not changed.")


NODES = [
    {
        "id": G,
        "kind": "group",
        "title": vi("Serving"),
        "summary": bilingual(
            "Đưa dữ liệu từ kho tới người dùng và công cụ: một định nghĩa cho mỗi chỉ số, BI tool, đẩy dữ liệu ngược về hệ thống vận hành, và làm dashboard đủ nhanh.",
            "Getting data from the warehouse to people and tools: one definition per metric, BI tools, pushing data back to operational systems, and making dashboards fast enough.",
        ),
        "reading": bilingual(
            """
## Vì sao cần học phần này

Kho phân tích của cửa hàng đồ gia dụng đã có star schema sạch sẽ. Rồi cuộc họp tháng đầu tiên diễn ra: trưởng phòng marketing báo doanh thu tháng 3 là 4,2 tỷ, kế toán báo 3,9 tỷ, còn dashboard của CEO hiện 4,0 tỷ. Không ai sai về SQL. Marketing tính cả phí giao hàng, kế toán trừ đơn hoàn, còn dashboard của CEO dùng ngày giao thay cho ngày đặt. Cả cuộc họp dành để cãi nhau xem số nào đúng.

Dữ liệu đúng trong kho chưa đủ. Nó phải tới tay người dùng với cùng một nghĩa, đủ nhanh, và ở đúng nơi họ làm việc.

## Các chủ đề

1. **Semantic layer**: một lớp định nghĩa nằm giữa kho và các công cụ, để mọi nơi hỏi "doanh thu" đều nhận cùng một con số.
2. **Định nghĩa chỉ số một lần**: tỷ lệ, số khách khác nhau, và những chỉ số không cộng dồn được.
3. **BI tool**: import hay query trực tiếp, và cách biết dashboard nào đang dùng bảng nào.
4. **Reverse ETL**: đưa kết quả từ kho về CRM, công cụ email, nền tảng quảng cáo.
5. **Cache và pre-aggregation**: làm dashboard nhanh mà không trả tiền quét lại cả bảng mỗi lần mở.

## Nên học theo thứ tự nào

Học semantic layer trước, vì nó trả lời câu hỏi "định nghĩa để ở đâu". Định nghĩa chỉ số đi ngay sau, vì đó là chỗ sai nhiều nhất dù đã có semantic layer. BI tool và reverse ETL là hai lối ra của dữ liệu: một cho người xem, một cho hệ thống khác dùng. Cache và pre-aggregation đi cuối, khi các lối ra đã chạy và bắt đầu chậm hoặc tốn tiền. Case ở cuối mảng ghép cả năm phần cho một cửa hàng đang tăng trưởng.

Mọi bài dùng chung kho phân tích của cửa hàng ở mảng Modeling. Các con số là minh họa. Mỗi bài kết thúc bằng những câu phỏng vấn hay hỏi nhất về chủ đề đó.

Liên quan: mảng Modeling nói về grain và số đo cộng được. Trang công cụ dbt và Warehouse có link chi tiết cho semantic layer và materialized view.
""",
            """
## Why this matters

The home-goods shop's warehouse has a clean star schema. Then the first monthly meeting happens: marketing reports March revenue as 4.2 billion VND, accounting says 3.9 billion, and the CEO dashboard shows 4.0 billion. Nobody wrote bad SQL. Marketing includes shipping fees, accounting subtracts returns, and the CEO dashboard uses delivery date instead of order date. The whole meeting goes to arguing about which number is right.

Correct data in the warehouse is not enough. It has to reach people with the same meaning, fast enough, and in the place where they work.

## The topics

1. **Semantic layer**: a layer of definitions between the warehouse and the tools, so every place that asks for "revenue" gets the same number.
2. **Defining metrics once**: ratios, distinct customers, and metrics that do not add up.
3. **BI tools**: importing versus querying live, and knowing which dashboard uses which table.
4. **Reverse ETL**: sending results from the warehouse back to the CRM, email tools and ad platforms.
5. **Caching and pre-aggregation**: fast dashboards without paying to rescan the whole table on every open.

## Suggested order

Start with the semantic layer, which answers "where do definitions live". Metric definitions come next, because that is where most mistakes happen even with a semantic layer. BI tools and reverse ETL are the two exits for data: one for people, one for other systems. Caching and pre-aggregation come last, once the exits work and start to get slow or expensive. The case at the end puts all five together for a growing shop.

Every topic uses the shop's warehouse from the Modeling area. Numbers are illustrative. Each topic ends with the questions interviewers ask most often about it.

Related: the Modeling area covers grain and additive measures. The dbt and Warehouse tool pages have detailed links for semantic layers and materialized views.
""",
        ),
        "subgroups": [
            {"label": bilingual("Định nghĩa", "Definitions"), "items": ["semantic-layer", "metric-definition"]},
            {"label": bilingual("Lối ra của dữ liệu", "Data exits"), "items": ["bi-tools", "reverse-etl", "cache-preaggregation"]},
        ],
        "sources": [SRC_DBT_SL, SRC_LOOKML, SRC_PBI_MODES, SRC_HIGHTOUCH, SRC_BQ_MV],
    },
    {
        "id": P("semantic-layer"),
        "kind": "pattern",
        "group": G,
        "title": vi("Semantic layer"),
        "summary": bilingual(
            "Một lớp định nghĩa chỉ số, dimension và quan hệ giữa các bảng, nằm giữa kho và mọi công cụ. Công cụ hỏi theo tên chỉ số, semantic layer sinh SQL.",
            "A layer that defines metrics, dimensions and table relationships between the warehouse and every tool. Tools ask by metric name; the semantic layer writes the SQL.",
        ),
        "reading": bilingual(
            """
## Vấn đề: ba con số doanh thu

Cửa hàng có ba nơi tính doanh thu. Dashboard Power BI của CEO có một công thức DAX. Báo cáo marketing trong Superset có một câu SQL riêng. Notebook của kế toán có một đoạn pandas. Mỗi nơi được viết bởi một người, vào một thời điểm, với một hiểu biết khác nhau về "doanh thu". Tháng 3, ba con số lệch nhau tới 300 triệu.

Sửa ba nơi cho khớp không giải quyết được gốc. Tháng sau sẽ có nơi thứ tư.

## Semantic layer làm gì

**Semantic layer** là nơi định nghĩa, một lần, những thứ người dùng hỏi tới:

- **Chỉ số** (metric): `revenue` là tổng `net_amount` của dòng hàng, không gồm phí giao hàng, trừ đơn hoàn, theo ngày đặt.
- **Dimension**: các cách cắt chỉ số, như ngày, sản phẩm, kênh, thành phố.
- **Quan hệ**: `fact_order_line` nối với `dim_customer` qua `customer_key`.

Công cụ không viết SQL nữa. Nó hỏi: "cho tôi `revenue` theo `channel` trong tháng 3". Semantic layer sinh câu SQL đúng, kể cả các phép join, rồi gửi xuống kho.

Tài liệu dbt mô tả đúng ý này: dbt Semantic Layer, chạy bằng MetricFlow, cho định nghĩa chỉ số trên các model sẵn có và tự lo phần join. Định nghĩa được chuyển từ BI tool về lớp modeling, để các bộ phận khác nhau dùng cùng một định nghĩa dù họ dùng công cụ nào. Looker làm việc này bằng LookML, theo tinh thần viết biểu thức SQL một lần, ở một chỗ. Cube là một nền tảng analytics xây trên semantic layer, có API cho cả BI nội bộ và analytics nhúng trong sản phẩm. Superset có một semantic layer nhẹ để định nghĩa dimension và chỉ số riêng.

::fig sv-semantic-layer

## Đặt định nghĩa ở đâu

Có ba chỗ thường gặp, mỗi chỗ đổi một thứ lấy một thứ:

| Đặt ở | Được gì | Mất gì |
|---|---|---|
| Trong từng BI tool | Nhanh, người làm báo cáo tự định nghĩa | Mỗi công cụ một định nghĩa |
| Trong bảng tổng hợp sẵn của kho | Mọi công cụ đọc cùng một bảng | Mỗi cách cắt mới cần một bảng mới |
| Trong semantic layer | Một định nghĩa, cắt theo bất kỳ dimension nào | Thêm một hệ thống, và công cụ phải kết nối được với nó |

Semantic layer đáng giá khi có nhiều công cụ, nhiều nhóm người dùng, và chỉ số được hỏi theo nhiều cách cắt khác nhau.

## Sai ở đâu

| Thời điểm | Việc xảy ra | Người dùng thấy gì |
|---|---|---|
| Tháng 1 | Ba công cụ, ba công thức doanh thu | Chưa ai so |
| Tháng 3 | Họp tháng, ba con số lệch 300 triệu | Mất cả buổi họp |
| Tháng 4 | Định nghĩa `revenue` trong semantic layer, ba công cụ đọc từ đó | Cùng một con số ở mọi nơi |
| Tháng 5 | Analyst viết SQL tay trên `fact_order_line` cho báo cáo mới | Số lại lệch, vì đi vòng qua semantic layer |

## Trade-off và khi nào chọn cách khác

Semantic layer chỉ có ích khi mọi người thật sự đi qua nó. Ai cũng còn quyền viết SQL tay trên bảng fact thì định nghĩa riêng sẽ quay lại. Không phải BI tool nào cũng kết nối được với mọi semantic layer, nên phải kiểm tra trước. Với team nhỏ, một công cụ BI, một bảng tổng hợp có tên và mô tả rõ có thể đủ.

## Phỏng vấn hay hỏi gì

- *"Semantic layer giải quyết vấn đề gì?"* Cùng một chỉ số ra nhiều con số ở nhiều công cụ. Nó đặt định nghĩa ở một chỗ và sinh SQL cho mọi công cụ.
- *"Khác gì một bảng tổng hợp sẵn?"* Bảng tổng hợp cố định cách cắt. Semantic layer cắt theo dimension nào cũng được từ cùng một định nghĩa.
- *"Làm sao để mọi người dùng nó?"* Cho công cụ kết nối vào semantic layer, và hạn chế quyền query thẳng bảng fact cho báo cáo chính thức.
""",
            """
## The problem: three revenue numbers

The shop computes revenue in three places. The CEO's Power BI dashboard has a DAX formula. Marketing's Superset report has its own SQL. Accounting's notebook has a pandas snippet. Each was written by a different person at a different time with a different idea of "revenue". In March the three numbers differ by 300 million VND.

Fixing all three to match does not solve the root cause. Next month there will be a fourth.

## What a semantic layer does

A **semantic layer** defines, once, the things users ask for:

- **Metrics**: `revenue` is the sum of order line `net_amount`, excluding shipping, minus returns, by order date.
- **Dimensions**: the ways to slice metrics, such as date, product, channel, city.
- **Relationships**: `fact_order_line` joins `dim_customer` on `customer_key`.

Tools stop writing SQL. They ask: "give me `revenue` by `channel` for March". The semantic layer generates correct SQL, joins included, and sends it to the warehouse.

The dbt docs describe exactly this: the dbt Semantic Layer, powered by MetricFlow, lets you define metrics on existing models and handles the joins. Definitions move out of the BI tool into the modeling layer so different departments use the same definitions whatever tool they use. Looker does this with LookML, in the spirit of writing SQL expressions once, in one place. Cube is an analytics platform built on a semantic layer, with APIs for internal BI and analytics embedded in products. Superset has a lightweight semantic layer for defining custom dimensions and metrics.

::fig sv-semantic-layer

## Where definitions live

Three common places, each trading one thing for another:

| Placed in | Gains | Costs |
|---|---|---|
| Each BI tool | Fast; report builders define their own | One definition per tool |
| Pre-aggregated warehouse tables | Every tool reads the same table | Each new slice needs a new table |
| A semantic layer | One definition, sliced by any dimension | Another system, and tools must connect to it |

A semantic layer pays off when there are many tools, many user groups, and metrics asked for in many different slices.

## What goes wrong

| When | What happens | What users see |
|---|---|---|
| January | Three tools, three revenue formulas | Nobody compares |
| March | Monthly meeting, numbers differ by 300 million | The meeting is lost |
| April | `revenue` defined in the semantic layer, all three tools read it | Same number everywhere |
| May | An analyst writes raw SQL on `fact_order_line` for a new report | Numbers drift again, bypassing the layer |

## Trade-offs and alternatives

A semantic layer only helps if people actually go through it. If everyone can still write raw SQL against the fact table, private definitions come back. Not every BI tool connects to every semantic layer, so check first. For a small team with one BI tool, a well-named, well-documented summary table may be enough.

## What interviews ask

- *"What problem does a semantic layer solve?"* The same metric showing different numbers in different tools. It puts the definition in one place and generates SQL for every tool.
- *"How does it differ from a pre-aggregated table?"* A summary table fixes the slices; a semantic layer slices by any dimension from one definition.
- *"How do you get people to use it?"* Connect the tools to it, and restrict raw access to fact tables for official reporting.
""",
        ),
        "sources": [SRC_DBT_SL, SRC_DBT_MF, SRC_LOOKML, SRC_CUBE, SRC_SUPERSET],
    },
    {
        "id": P("metric-definition"),
        "kind": "pattern",
        "group": G,
        "title": vi("Định nghĩa chỉ số một lần"),
        "summary": bilingual(
            "Viết chỉ số sao cho cắt theo cách nào cũng đúng: tỷ lệ là tổng tử chia tổng mẫu, số khách khác nhau không cộng dồn được, và mỗi chỉ số phải nói rõ theo ngày nào.",
            "Write metrics that stay correct under any slice: a ratio is total numerator over total denominator, distinct counts do not add up, and every metric must say which date it uses.",
        ),
        "reading": bilingual(
            """
## Vấn đề: tỷ lệ chuyển đổi tháng sai dù ngày nào cũng đúng

Dashboard có bảng tỷ lệ chuyển đổi theo ngày: số đơn chia số phiên truy cập. Từng ngày đều đúng. Rồi ai đó thêm dòng "cả tháng" bằng cách lấy trung bình 31 con số ngày, ra 3,1%. Kế toán tính lại từ đầu: tổng đơn cả tháng chia tổng phiên cả tháng, ra 2,4%. Ngày khuyến mãi có rất nhiều phiên nhưng tỷ lệ thấp, ngày thường ít phiên nhưng tỷ lệ cao. Lấy trung bình cho mỗi ngày nặng như nhau là sai.

Có semantic layer mà định nghĩa chỉ số sai thì chỉ làm số sai được phát đi đều hơn.

## Ba loại chỉ số phải cẩn thận

**Chỉ số cộng được.** Doanh thu, số lượng: cộng theo ngày, theo sản phẩm, theo kênh đều đúng. Đây là loại dễ nhất, như đã nói ở bài số đo additive của mảng Modeling.

**Tỷ lệ.** Tỷ lệ chuyển đổi, giá trị đơn trung bình, tỷ lệ hoàn hàng. Định nghĩa đúng là **tổng tử số chia tổng mẫu số** ở đúng mức đang xem, không phải trung bình các tỷ lệ của mức nhỏ hơn. Tài liệu dbt có hẳn loại chỉ số `ratio`, khai báo riêng `numerator` và `denominator`. Như vậy tử và mẫu được cộng trước ở mức người dùng chọn, rồi mới chia.

**Số đếm khác nhau.** Số khách mua hàng trong tháng không bằng tổng số khách của từng ngày, vì một khách mua ba ngày sẽ bị đếm ba lần. `COUNT(DISTINCT customer_id)` phải được tính lại ở mỗi mức, không cộng từ mức nhỏ hơn. Pre-aggregation theo ngày không trả lời được câu hỏi theo tháng cho loại chỉ số này.

## Những điều mỗi định nghĩa phải nói rõ

Một định nghĩa chỉ số đủ dùng trả lời được:

- **Tính từ bảng nào, ở grain nào.** `revenue` từ `fact_order_line`, không từ `fact_order`.
- **Theo ngày nào.** Ngày đặt, ngày giao hay ngày thanh toán. Hai dashboard dùng hai ngày khác nhau sẽ lệch nhau ở cuối mỗi tháng.
- **Gồm và không gồm gì.** Có phí giao hàng không, có trừ đơn hoàn không, có tính đơn nội bộ không.
- **Ai chịu trách nhiệm.** Khi kế toán đổi cách tính hoàn hàng, ai sửa định nghĩa.

::fig sv-ratio-of-sums

## Sai ở đâu

| Thời điểm | Việc xảy ra | Người dùng thấy gì |
|---|---|---|
| Ngày 1–31 | Tỷ lệ ngày tính đúng: đơn chia phiên | Đúng |
| Cuối tháng | Dòng "cả tháng" lấy trung bình 31 tỷ lệ | 3,1% |
| Họp tháng | Kế toán tính tổng đơn chia tổng phiên | 2,4%, lệch gần 30% |
| Sửa | Định nghĩa là ratio với tử và mẫu riêng | Ngày, tuần, tháng đều đúng |

## Trade-off và khi nào chọn cách khác

Định nghĩa chặt làm người dùng mất quyền tự chế số theo ý mình, và họ sẽ phàn nàn. Hãy cho họ thêm chỉ số mới qua một quy trình có review, đừng cho sửa định nghĩa chung.

## Phỏng vấn hay hỏi gì

- *"Tính tỷ lệ chuyển đổi theo tháng thế nào?"* Tổng đơn chia tổng phiên của cả tháng. Không lấy trung bình tỷ lệ ngày.
- *"Vì sao số khách tháng không bằng tổng số khách ngày?"* Đếm khác nhau không cộng dồn được. Một khách mua nhiều ngày bị đếm nhiều lần.
- *"Một định nghĩa chỉ số tốt có những gì?"* Bảng và grain, ngày dùng để tính, gồm và không gồm gì, và người chịu trách nhiệm.
""",
            """
## The problem: the monthly conversion rate is wrong though every day is right

A dashboard shows daily conversion: orders divided by sessions. Every day is correct. Then someone adds a "whole month" row by averaging the 31 daily numbers: 3.1%. Accounting recomputes it from scratch: total orders for the month over total sessions for the month, 2.4%. Sale days have many sessions and a low rate; ordinary days have few sessions and a high rate. Averaging gives every day the same weight, which is wrong.

A semantic layer with a wrong metric definition just spreads the wrong number more evenly.

## Three kinds of metric to handle with care

**Additive metrics.** Revenue, quantity: summing by day, product or channel is always right. This is the easy kind, as the additive measures topic in the Modeling area explains.

**Ratios.** Conversion rate, average order value, return rate. The correct definition is **total numerator over total denominator** at the level being viewed, not the average of ratios from a finer level. The dbt docs have a dedicated `ratio` metric type with separate `numerator` and `denominator`, so both are summed at the level the user picks before dividing.

**Distinct counts.** Monthly buying customers is not the sum of daily buying customers, because a customer who buys on three days is counted three times. `COUNT(DISTINCT customer_id)` must be recomputed at each level, not added up from a finer one. A daily pre-aggregation cannot answer a monthly question for this kind of metric.

## What every definition must state

A usable metric definition answers:

- **Which table, at which grain.** `revenue` comes from `fact_order_line`, not `fact_order`.
- **Which date.** Order date, delivery date or payment date. Two dashboards on two different dates disagree at the end of every month.
- **What is in and out.** Shipping fees or not, returns subtracted or not, internal orders counted or not.
- **Who owns it.** When accounting changes how returns are counted, who updates the definition.

::fig sv-ratio-of-sums

## What goes wrong

| When | What happens | What users see |
|---|---|---|
| Days 1–31 | Daily rate computed correctly: orders over sessions | Correct |
| Month end | "Whole month" row averages 31 rates | 3.1% |
| Monthly meeting | Accounting divides total orders by total sessions | 2.4%, almost 30% apart |
| Fix | Defined as a ratio with separate numerator and denominator | Day, week and month all correct |

## Trade-offs and alternatives

Strict definitions take away people's freedom to invent numbers, and they will complain. Give them a reviewed process for adding new metrics instead of letting them edit shared ones.

## What interviews ask

- *"How do you compute monthly conversion?"* Total orders over total sessions for the month, never the average of daily rates.
- *"Why don't monthly customers equal the sum of daily customers?"* Distinct counts are not additive; a customer buying on several days is counted several times.
- *"What makes a good metric definition?"* Table and grain, the date used, what is in and out, and an owner.
""",
        ),
        "sources": [SRC_DBT_METRICS, SRC_DBT_SL],
    },
    {
        "id": P("bi-tools"),
        "kind": "pattern",
        "group": G,
        "title": vi("BI tool"),
        "summary": bilingual(
            "Dashboard có thể chép dữ liệu vào bộ nhớ của BI tool hoặc query thẳng kho mỗi lần mở. Chọn theo độ mới, kích thước dữ liệu và chi phí, rồi khai báo dashboard nào dùng bảng nào.",
            "A dashboard can copy data into the BI tool's memory or query the warehouse on every open. Choose by freshness, data size and cost, then declare which dashboard uses which table.",
        ),
        "reading": bilingual(
            """
## Vấn đề: dashboard nhanh nhưng cũ, hay mới nhưng chậm

Dashboard bán hàng của cửa hàng chạy trên Power BI ở chế độ Import, refresh lúc 6 giờ sáng. Mở rất nhanh. Nhưng khi đội vận hành xem lúc 3 giờ chiều để biết đơn hôm nay, số chỉ có tới 6 giờ sáng. Họ chuyển sang DirectQuery để có số mới. Dashboard có 12 biểu đồ, mỗi lần mở gửi 12 câu query xuống kho. 60 người mở vài lần mỗi ngày, và hóa đơn kho phân tích tháng đó tăng gấp đôi.

## Import và query trực tiếp

Hầu hết BI tool có hai cách lấy dữ liệu. Tài liệu Power BI mô tả rõ:

- **Import**: dữ liệu được chép vào model của BI tool và truy vấn trong bộ nhớ, nên rất nhanh. Đây là chế độ mặc định. Dữ liệu chỉ mới tới lần refresh gần nhất, và số lần refresh theo lịch có giới hạn: 8 lần mỗi ngày với capacity dùng chung, 48 lần với Premium.
- **DirectQuery**: model chỉ có metadata. Mỗi lần dashboard được dùng, BI tool gửi query xuống nguồn. Tài liệu nêu hai lý do để chọn nó: dữ liệu quá lớn để nạp vào model, hoặc cần số gần thời gian thực hơn mức refresh theo lịch cho phép.

Tableau, Looker, Superset có cách gọi khác nhưng cùng một lựa chọn: chép trước hay hỏi trực tiếp.

## Chọn thế nào

| Câu hỏi | Nghiêng về import | Nghiêng về query trực tiếp |
|---|---|---|
| Số cần mới tới đâu | Theo ngày, vài lần mỗi ngày | Vài phút |
| Kích thước | Vừa model của BI tool | Quá lớn để chép |
| Số người mở | Nhiều, mở thường xuyên | Ít, hoặc query đã được cache |
| Chi phí kho | Chỉ trả lúc refresh | Trả mỗi lần mở |

Không bắt buộc chọn một cho cả dashboard. Phần lịch sử dùng import, còn phần "hôm nay" query trực tiếp vào một bảng nhỏ. Hoặc giữ query trực tiếp nhưng cho nó đọc từ bảng tổng hợp hay materialized view, thay vì từ bảng fact.

## Biết dashboard nào dùng bảng nào

Một ngày, data team đổi tên cột `amount` thành `net_amount` trong `fact_order_line`. Ba dashboard hỏng, và không ai biết trước là có ba cái. dbt có khái niệm **exposure**: khai báo một dashboard, app hay pipeline dùng những model nào. Khi đã khai báo, có thể chạy và test mọi model mà dashboard đó cần, và trang tài liệu có mục riêng cho người dùng. Trước khi đổi một model, nhìn exposure là biết dashboard nào bị ảnh hưởng.

::fig sv-import-vs-direct

## Sai ở đâu

| Thời điểm | Việc xảy ra | Người dùng thấy gì |
|---|---|---|
| Tuần 1 | Import, refresh 6 giờ sáng | Nhanh, nhưng đội vận hành thấy số cũ |
| Tuần 2 | Chuyển cả dashboard sang DirectQuery trên bảng fact | Mỗi lần mở chậm 20 giây |
| Cuối tháng | 60 người × vài lần mở × 12 query | Chi phí kho gấp đôi |
| Sửa | Lịch sử import, phần "hôm nay" query trực tiếp một bảng nhỏ cập nhật mỗi 15 phút | Nhanh, đủ mới, chi phí trở lại |

## Trade-off và khi nào chọn cách khác

Import nhanh và rẻ cho kho nhưng có độ trễ, và chép dữ liệu ra ngoài kho nghĩa là phân quyền phải làm thêm một lần trong BI tool. Query trực tiếp luôn mới, giữ phân quyền ở kho, nhưng mỗi lần mở là một lần trả tiền và chờ. Với dashboard rất nhiều người xem, cache hay pre-aggregation ở bài sau thường là cách giữ cả độ mới lẫn chi phí.

## Phỏng vấn hay hỏi gì

- *"Import khác DirectQuery thế nào?"* Import chép dữ liệu vào BI tool, nhanh nhưng mới tới lần refresh. DirectQuery hỏi nguồn mỗi lần, mới nhưng chậm hơn và tốn tiền kho mỗi lần mở.
- *"Dashboard DirectQuery làm hóa đơn kho tăng gấp đôi, bạn làm gì?"* Cho nó đọc bảng tổng hợp nhỏ, tách phần cần mới khỏi phần lịch sử, và dùng cache.
- *"Đổi một cột trong model, làm sao biết dashboard nào hỏng?"* Khai báo exposure hay dùng lineage để thấy dashboard nào phụ thuộc model đó.
""",
            """
## The problem: fast but stale, or fresh but slow

The shop's sales dashboard runs on Power BI in Import mode, refreshed at 6 a.m. It opens instantly. But when operations checks at 3 p.m. for today's orders, the numbers stop at 6 a.m. They switch to DirectQuery for fresh numbers. The dashboard has 12 charts, so each open sends 12 queries to the warehouse. 60 people open it a few times a day, and that month's warehouse bill doubles.

## Import and live queries

Most BI tools have two ways to get data. The Power BI docs describe them clearly:

- **Import**: data is copied into the BI tool's model and queried in memory, so it is very fast. It is the default mode. Data is only as fresh as the last refresh, and scheduled refreshes are limited: 8 a day on shared capacity, 48 on Premium.
- **DirectQuery**: the model holds only metadata. Every time the dashboard is used, the BI tool sends queries to the source. The docs give two reasons to choose it: data too large to load into a model, or a need for near real-time numbers beyond what scheduled refreshes allow.

Tableau, Looker and Superset use other names but offer the same choice: copy ahead or ask live.

## How to choose

| Question | Leans import | Leans live query |
|---|---|---|
| How fresh | Daily, a few times a day | Minutes |
| Size | Fits the BI tool's model | Too large to copy |
| How many viewers | Many, frequent opens | Few, or queries are cached |
| Warehouse cost | Paid only at refresh | Paid on every open |

You don't have to pick one for the whole dashboard. Import the history and query a small "today" table live. Or keep live queries but point them at a summary table or materialized view instead of the fact table.

## Knowing which dashboard uses which table

One day the data team renames `amount` to `net_amount` in `fact_order_line`. Three dashboards break, and nobody knew there were three. dbt has **exposures**: declarations that a dashboard, app or pipeline uses certain models. Once declared, you can run and test every model the dashboard needs, and the docs site gets a page for consumers. Before changing a model, the exposures tell you which dashboards are affected.

::fig sv-import-vs-direct

## What goes wrong

| When | What happens | What users see |
|---|---|---|
| Week 1 | Import, refreshed at 6 a.m. | Fast, but operations sees stale numbers |
| Week 2 | Whole dashboard moved to DirectQuery on the fact table | Every open takes 20 seconds |
| Month end | 60 people × several opens × 12 queries | Warehouse cost doubles |
| Fix | History imported; "today" queried live from a small table updated every 15 minutes | Fast, fresh enough, cost back to normal |

## Trade-offs and alternatives

Import is fast and cheap for the warehouse but lags, and copying data out of the warehouse means access control must be set up again in the BI tool. Live queries are always fresh and keep access control in the warehouse, but every open costs money and time. For dashboards with very many viewers, the caching and pre-aggregation of the next topic usually keep both freshness and cost in check.

## What interviews ask

- *"How does Import differ from DirectQuery?"* Import copies data into the BI tool: fast, but only as fresh as the last refresh. DirectQuery asks the source every time: fresh, but slower and billed on every open.
- *"A DirectQuery dashboard doubled the warehouse bill. What do you do?"* Point it at a small summary table, split the fresh part from the history, and use caching.
- *"You change a column in a model. How do you know which dashboards break?"* Declare exposures or use lineage to see which dashboards depend on that model.
""",
        ),
        "sources": [SRC_PBI_MODES, SRC_SUPERSET, SRC_DBT_EXPOSURES],
    },
    {
        "id": P("reverse-etl"),
        "kind": "pattern",
        "group": G,
        "title": vi("Reverse ETL"),
        "summary": bilingual(
            "Đẩy kết quả đã tính trong kho, như phân khúc khách hay điểm rủi ro, ngược về các công cụ vận hành như CRM, email hay quảng cáo, để người làm việc thấy nó ngay trong công cụ của họ.",
            "Push results computed in the warehouse, such as customer segments or risk scores, back into operational tools like the CRM, email or ads, so people see them inside the tools they work in.",
        ),
        "reading": bilingual(
            """
## Vấn đề: danh sách khách nằm trong file CSV

Data team tính được danh sách khách "sắp rời bỏ": đã mua ít nhất 3 lần nhưng 60 ngày nay không quay lại. Mỗi thứ Hai, một analyst xuất danh sách ra CSV và gửi cho team chăm sóc khách hàng. Họ tải lên công cụ email bằng tay. Có tuần analyst nghỉ phép, không ai gửi. Có tuần file bị tải lên hai lần, khách nhận hai email giống nhau. Có khách đã hủy đăng ký vẫn nhận email, vì file cũ chưa cập nhật.

## Reverse ETL là gì

ETL thông thường đưa dữ liệu từ hệ thống vận hành vào kho. **Reverse ETL** đi chiều ngược lại: lấy kết quả từ kho và đẩy vào các công cụ vận hành như CRM, công cụ email, nền tảng quảng cáo. Người dùng thấy dữ liệu ngay trong công cụ họ làm việc hằng ngày.

Tài liệu Hightouch mô tả các thành phần chính:

- **Model**: một tập dữ liệu trong kho, thường là một câu SQL hay một model dbt, ví dụ "khách sắp rời bỏ". Mỗi model cần một **primary key** để nhận diện từng dòng và theo dõi thay đổi giữa các lần đồng bộ.
- **Sync**: quy định dữ liệu hiện ra ở đích thế nào và khi nào. Gồm loại đối tượng ở đích, **mode** (insert, update, upsert, archive), cách nối cột nguồn với trường ở đích, và lịch chạy. Lịch có thể theo chu kỳ, theo cron, hoặc được gọi khi dbt hay Airflow chạy xong.
- **Change data capture**: thay vì gửi lại toàn bộ kết quả mỗi lần, công cụ so kết quả hiện tại với lần trước và chỉ gửi dòng mới, dòng đổi và dòng bị bỏ.

## Vì sao những chi tiết này quan trọng

- **Primary key và upsert** giúp chạy lại không tạo bản trùng. Khách có trong danh sách hai tuần liền vẫn chỉ là một bản ghi ở đích.
- **Chỉ gửi thay đổi** giúp không chạm giới hạn gọi API của công cụ đích. Gửi lại 50.000 khách mỗi giờ khi chỉ 200 người thay đổi là lãng phí, và thường bị chặn.
- **Dòng bị bỏ** phải được xử lý. Khách đã mua lại thì không còn "sắp rời bỏ". Nếu chỉ thêm mà không gỡ, họ vẫn nhận email mời quay lại.

::fig sv-reverse-etl

## Sai ở đâu

| Thời điểm | Việc xảy ra | Người dùng thấy gì |
|---|---|---|
| Tuần 1–4 | Analyst xuất CSV, team CSKH tải tay | Có tuần bị quên |
| Tuần 5 | File tải hai lần, không có khóa | Khách nhận hai email |
| Tuần 6 | Dùng reverse ETL, upsert theo `customer_id`, chỉ gửi thay đổi | Danh sách tự cập nhật sau khi dbt chạy |
| Tuần 8 | Khách đã hủy đăng ký vẫn trong model | Phải thêm điều kiện đồng ý nhận email vào model |

## Trade-off và khi nào chọn cách khác

Reverse ETL biến kho phân tích thành nguồn cho hệ thống vận hành. Khi đó kho phải đáng tin hơn: một lần dbt hỏng có thể làm danh sách email trống, hoặc gửi nhầm cho mọi khách. Cần kiểm tra số dòng trước khi sync. Dữ liệu cá nhân rời khỏi kho sang công cụ khác, nên phải tôn trọng sự đồng ý của khách và luật dữ liệu cá nhân. Nếu cần phản ứng trong vài giây, ví dụ gửi mã giảm giá ngay khi khách bỏ giỏ hàng, nên dùng sự kiện streaming chứ không dùng reverse ETL chạy theo lịch.

## Phỏng vấn hay hỏi gì

- *"Reverse ETL là gì, dùng khi nào?"* Đẩy kết quả từ kho vào công cụ vận hành, khi người dùng cần dữ liệu đã tính sẵn ngay trong CRM, email hay quảng cáo.
- *"Làm sao chạy lại sync mà không tạo bản trùng?"* Primary key ổn định và mode upsert.
- *"Khách không còn thuộc phân khúc thì sao?"* Sync phải xử lý dòng bị bỏ: gỡ khỏi danh sách hay đánh dấu ở đích.
""",
            """
## The problem: the customer list lives in a CSV file

The data team computes an "at risk" list: customers who bought at least 3 times but have not returned in 60 days. Every Monday an analyst exports it to CSV and sends it to customer care, who upload it to the email tool by hand. One week the analyst is on leave and nobody sends it. Another week the file is uploaded twice and customers get two identical emails. Customers who unsubscribed still get emails because the old file was never updated.

## What reverse ETL is

Ordinary ETL moves data from operational systems into the warehouse. **Reverse ETL** goes the other way: it takes results from the warehouse and pushes them into operational tools such as the CRM, email tools and ad platforms, so people see the data inside the tools they use every day.

The Hightouch docs describe the main parts:

- **Model**: a dataset in the warehouse, usually a SQL query or a dbt model, such as "at-risk customers". Each model needs a **primary key** to identify rows and track changes between syncs.
- **Sync**: how and when data shows up in the destination. It covers the destination object type, the **mode** (insert, update, upsert, archive), the mapping from source columns to destination fields, and the schedule: an interval, cron, or triggered when dbt or Airflow finishes.
- **Change data capture**: instead of resending the full result every run, the tool compares the current result with the previous one and sends only new, changed and removed rows.

## Why those details matter

- **Primary key and upsert** make reruns safe. A customer on the list two weeks running is still one record in the destination.
- **Sending only changes** keeps you under the destination's API limits. Resending 50,000 customers every hour when 200 changed is wasteful and often throttled.
- **Removed rows** must be handled. A customer who bought again is no longer at risk; if you only add and never remove, they keep getting win-back emails.

::fig sv-reverse-etl

## What goes wrong

| When | What happens | What users see |
|---|---|---|
| Weeks 1–4 | Analyst exports CSV, customer care uploads by hand | Some weeks forgotten |
| Week 5 | File uploaded twice, no key | Customers get two emails |
| Week 6 | Reverse ETL, upsert on `customer_id`, changes only | List updates itself after dbt runs |
| Week 8 | Unsubscribed customers still in the model | Email consent added as a model filter |

## Trade-offs and alternatives

Reverse ETL makes the warehouse a source for operational systems, so the warehouse must be more trustworthy: one broken dbt run could empty the email list or target every customer. Check row counts before syncing. Personal data leaves the warehouse for other tools, so customer consent and personal data law apply. If you need to react within seconds, such as sending a discount the moment a cart is abandoned, use streaming events rather than scheduled reverse ETL.

## What interviews ask

- *"What is reverse ETL and when do you use it?"* Pushing warehouse results into operational tools, when people need precomputed data inside the CRM, email or ads.
- *"How do you rerun a sync without duplicates?"* A stable primary key and upsert mode.
- *"What if a customer leaves the segment?"* The sync must handle removed rows: remove them from the list or flag them in the destination.
""",
        ),
        "sources": [SRC_HIGHTOUCH],
    },
    {
        "id": P("cache-preaggregation"),
        "kind": "pattern",
        "group": G,
        "title": vi("Cache và pre-aggregation"),
        "summary": bilingual(
            "Tính sẵn kết quả hay dùng và giữ lại kết quả vừa tính, để dashboard mở nhanh mà không quét lại bảng lớn mỗi lần. Cái khó là biết khi nào kết quả đã cũ.",
            "Precompute common results and keep recent ones, so dashboards open fast without rescanning large tables each time. The hard part is knowing when a result is stale.",
        ),
        "reading": bilingual(
            """
## Vấn đề: 60 người, cùng một câu query

Dashboard doanh thu theo ngày và kênh đọc thẳng `fact_order_line`, 2 năm dữ liệu, khoảng 10 triệu dòng. Mỗi lần mở, kho quét lại cả bảng để ra một bảng tóm tắt khoảng 4.000 dòng (730 ngày × 5 kênh). 60 người mở mỗi sáng. Phần lớn họ thấy đúng cùng một con số, và kho tính lại cùng một kết quả 60 lần.

## Ba tầng giữ kết quả

**Result cache của kho.** Nhiều kho tự giữ kết quả của câu query vừa chạy. Tài liệu Snowflake nói kết quả được giữ 24 giờ, mỗi lần dùng lại thì tính lại 24 giờ, tối đa 31 ngày. Kết quả chỉ được dùng lại khi đủ điều kiện, trong đó có: dữ liệu của các bảng liên quan không đổi, và câu query không dùng hàm cho kết quả khác nhau mỗi lần chạy. Không phải cấu hình gì, nhưng chỉ có tác dụng khi câu query giống hệt và dữ liệu chưa đổi.

**Materialized view.** Lưu kết quả của một câu query thành dạng bảng. Trong PostgreSQL, materialized view không cập nhật tự động. `REFRESH MATERIALIZED VIEW` thay toàn bộ nội dung. Thêm `CONCURRENTLY` thì không chặn người đang đọc, nhưng cần ít nhất một UNIQUE index trên view. BigQuery có hai loại. **Incremental** chỉ hỗ trợ một phần cú pháp SQL, nhưng luôn trả kết quả mới kể cả khi bảng gốc vừa đổi, và kho có thể tự chuyển query sang dùng view (smart tuning). **Non-incremental** hỗ trợ gần như mọi câu query, nhưng mỗi lần refresh chạy lại cả câu.

**Pre-aggregation ở semantic layer.** Cube gọi đây là **aggregate awareness**: bảng pre-aggregation là kết quả query đã được lưu sẵn. Khi có query tới, Cube xem có pre-aggregation nào trả lời được không. Nếu có và còn mới, nó đọc từ đó thay vì gọi xuống nguồn. Người dùng không cần biết bảng tóm tắt tồn tại.

Ngoài ra, BigQuery BI Engine là một dịch vụ cache trong bộ nhớ, giữ phần dữ liệu được dùng nhiều nhất để query của dashboard nhanh hơn.

::fig sv-cache-layers

## Chọn tầng nào

- Câu query lặp lại y hệt, dữ liệu đổi ít: result cache của kho đã đủ, không phải làm gì.
- Một bảng tóm tắt cố định, nhiều dashboard dùng: materialized view.
- Nhiều cách cắt khác nhau trên cùng các chỉ số, qua semantic layer: pre-aggregation của semantic layer.

Nhớ bài trước: pre-aggregation theo ngày trả lời được doanh thu theo tháng, vì doanh thu cộng được. Nó không trả lời được số khách khác nhau theo tháng.

## Sai ở đâu

| Thời điểm | Việc xảy ra | Người dùng thấy gì |
|---|---|---|
| 08:00 | 60 người mở dashboard đọc thẳng bảng fact | Mỗi lần chờ 15 giây |
| Sửa | Materialized view doanh thu theo ngày × kênh, refresh sau khi dbt chạy | Mở dưới 1 giây |
| Tuần sau | dbt chạy trễ, view refresh trước khi dữ liệu mới vào | Dashboard thiếu hôm qua mà không ai biết |
| Sửa | Refresh được gọi ở bước cuối của pipeline, hiện "cập nhật lúc" trên dashboard | Người xem biết số mới tới đâu |

## Trade-off và khi nào chọn cách khác

Mọi cache đều đổi độ mới lấy tốc độ. Câu hỏi luôn là: khi dữ liệu gốc đổi, ai làm cache mới lại, và người xem có biết số đang cũ không. Refresh theo giờ cố định thì đơn giản nhưng dễ lệch với pipeline. Refresh ngay sau khi pipeline chạy xong thì đúng hơn. Pre-aggregation cũng tốn chỗ lưu và tốn công giữ. Đừng tạo cho mọi cách cắt, chỉ cho những query thật sự hay chạy.

## Phỏng vấn hay hỏi gì

- *"Dashboard chậm vì quét bảng fact mỗi lần mở, bạn làm gì?"* Tính sẵn bảng tóm tắt bằng materialized view hay pre-aggregation, refresh khi pipeline chạy xong.
- *"REFRESH CONCURRENTLY khác REFRESH thường thế nào?"* Không chặn người đang đọc, nhưng cần UNIQUE index, và có thể chậm hơn khi đổi nhiều dòng.
- *"Khi nào result cache của kho không giúp được?"* Khi dữ liệu bảng vừa đổi, hay câu query khác đi một chút, hay dùng hàm như thời gian hiện tại.
""",
            """
## The problem: 60 people, the same query

The daily revenue by channel dashboard reads `fact_order_line` directly: 2 years, about 10 million rows. Each open makes the warehouse scan the whole table to produce a summary of about 4,000 rows (730 days × 5 channels). 60 people open it every morning. Most see exactly the same numbers, and the warehouse computes the same result 60 times.

## Three layers that keep results

**The warehouse result cache.** Many warehouses keep the result of a query just run. The Snowflake docs say results are kept for 24 hours, the clock resets on each reuse, up to 31 days. A result is reused only when conditions hold, including: the data in the underlying tables has not changed, and the query uses no functions that give different results on each run. Nothing to configure, but it only helps when the query is identical and the data unchanged.

**Materialized views.** Store a query's result as a table. In PostgreSQL a materialized view does not update itself; `REFRESH MATERIALIZED VIEW` replaces the whole content. Adding `CONCURRENTLY` avoids blocking readers but needs at least one UNIQUE index on the view. BigQuery has two kinds. **Incremental** views support a limited set of SQL but always return fresh results even when base tables just changed, and the warehouse can reroute queries to them automatically (smart tuning). **Non-incremental** views support most queries, but every refresh reruns the full query.

**Pre-aggregation in the semantic layer.** Cube calls this **aggregate awareness**: pre-aggregation tables are materialised query results. When a query arrives, Cube checks whether a pre-aggregation can answer it; if one exists and is up to date, it reads from it instead of the source. Users never need to know the summary table exists.

BigQuery BI Engine is also an in-memory caching service that keeps the most used data to speed up dashboard queries.

::fig sv-cache-layers

## Which layer

- Identical repeated queries, rarely changing data: the warehouse result cache is enough, with nothing to do.
- One fixed summary that many dashboards use: a materialized view.
- Many different slices of the same metrics through a semantic layer: the semantic layer's pre-aggregations.

Remember the previous topic: a daily pre-aggregation answers monthly revenue, because revenue is additive. It cannot answer monthly distinct customers.

## What goes wrong

| When | What happens | What users see |
|---|---|---|
| 08:00 | 60 people open a dashboard reading the fact table | 15-second wait each time |
| Fix | Materialized view of revenue by day × channel, refreshed after dbt runs | Opens in under a second |
| Next week | dbt runs late; the view refreshes before new data lands | Dashboard misses yesterday and nobody knows |
| Fix | Refresh called as the pipeline's last step; "updated at" shown on the dashboard | Viewers know how fresh the numbers are |

## Trade-offs and alternatives

Every cache trades freshness for speed. The question is always: when the source changes, who refreshes the cache, and do viewers know the numbers are stale? Refreshing at a fixed time is simple but drifts from the pipeline; refreshing right after the pipeline finishes is more accurate. Pre-aggregations also cost storage and upkeep, so don't create one for every slice, only for queries that really run often.

## What interviews ask

- *"A dashboard is slow because it scans the fact table on every open. What do you do?"* Precompute the summary with a materialized view or pre-aggregation, refreshed when the pipeline finishes.
- *"How does REFRESH CONCURRENTLY differ from a plain REFRESH?"* It doesn't block readers, but needs a UNIQUE index and can be slower when many rows change.
- *"When doesn't the warehouse result cache help?"* When the table data just changed, the query differs slightly, or it uses functions such as the current time.
""",
        ),
        "sources": [SRC_SF_CACHE, SRC_PG_MV, SRC_PG_REFRESH, SRC_BQ_MV, SRC_CUBE_PREAGG, SRC_BQ_BI],
    },
]


QUESTIONS = [
    {
        "id": "sys-sv-sl-1",
        "title": vi("Ba công cụ, ba con số doanh thu"),
        "kind": "single",
        "node": P("semantic-layer"),
        "level": J,
        "skill": "governance",
        "minutes": 3,
        "objective": vi("Hiểu semantic layer giải quyết vấn đề gì."),
        "tags": ["topic:semantic-layer", "topic:metrics"],
        "prompt": vi(
            "Power BI, Superset và một notebook đều tính doanh thu tháng, mỗi nơi một công thức do người khác nhau viết. Tháng này ba số lệch nhau 300 triệu. Cách nào giải quyết được gốc vấn đề?"
        ),
        "hints": [
            vi("Sửa ba công thức cho khớp thì tháng sau có nơi thứ tư thì sao?"),
            vi("Định nghĩa nên nằm ở bao nhiêu chỗ?"),
        ],
        "options": [
            opt(
                "Họp thống nhất rồi sửa tay ba công thức cho khớp.",
                "Đúng tháng này. Công cụ thứ tư hay người mới sẽ viết công thức riêng và số lại lệch.",
            ),
            opt(
                "Chọn công cụ có số cao nhất làm chuẩn.",
                "Số cao nhất chưa chắc đúng, và hai công cụ kia vẫn giữ công thức riêng.",
            ),
            opt(
                "Bỏ hai công cụ, bắt mọi người dùng Power BI.",
                "Ép mọi người về một công cụ thường không khả thi, và định nghĩa vẫn nằm trong công cụ đó, không được review như code.",
            ),
            opt(
                "Định nghĩa `revenue` một lần trong semantic layer, cho cả ba công cụ đọc chỉ số từ đó.",
                "Một định nghĩa ở một chỗ, công cụ nào hỏi cũng nhận cùng một con số. Thêm công cụ mới cũng dùng lại định nghĩa đó.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "Tài liệu dbt: semantic layer cho định nghĩa chỉ số ở lớp modeling, để các bộ phận dùng cùng định nghĩa dù dùng công cụ nào. "
            "Gốc vấn đề là định nghĩa nằm rải rác, nên phải đưa nó về một chỗ."
        ),
        "tradeoff": vi("Thêm một hệ thống phải vận hành, và chỉ có tác dụng khi các công cụ kết nối được với nó."),
        "changes_when": vi("Nếu chỉ có một công cụ BI và một nhóm người dùng, định nghĩa trong công cụ đó có thể đủ."),
        "follow_up": vi("Analyst vẫn viết SQL tay trên bảng fact cho báo cáo mới. Bạn xử lý thế nào?"),
        "spoken": vi(
            "Gốc vấn đề là định nghĩa nằm ở ba chỗ. Em định nghĩa revenue một lần trong semantic layer, và cho cả ba công cụ đọc chỉ số từ đó. "
            "Công cụ nào hỏi cũng nhận cùng một con số."
        ),
    },
    {
        "id": "sys-sv-sl-2",
        "title": vi("Semantic layer hay bảng tổng hợp"),
        "kind": "single",
        "node": P("semantic-layer"),
        "level": M,
        "skill": "tradeoff",
        "minutes": 5,
        "objective": vi("So sánh semantic layer với bảng tổng hợp sẵn trong kho."),
        "tags": ["topic:semantic-layer", "topic:aggregation"],
        "prompt": vi(
            "Hiện có bảng `agg_revenue_daily_channel` để mọi dashboard đọc. Tuần nào cũng có yêu cầu mới: doanh thu theo thành phố, theo hạng thành viên, theo nhóm hàng và kênh. Mỗi yêu cầu, data team lại tạo một bảng tổng hợp mới, giờ đã có 14 bảng và hai bảng tính doanh thu hơi khác nhau. "
            "Bạn đề xuất gì?"
        ),
        "hints": [
            vi("Mỗi cách cắt mới cần thêm gì?"),
            vi("Có cách nào cắt theo dimension bất kỳ từ một định nghĩa không?"),
        ],
        "options": [
            opt(
                "Định nghĩa `revenue` và các dimension trong semantic layer để công cụ cắt theo bất kỳ dimension nào; chỉ giữ bảng tổng hợp cho vài cách cắt hay dùng nhất, làm pre-aggregation.",
                "Một định nghĩa phục vụ mọi cách cắt, không phải tạo bảng mới mỗi tuần. Bảng tổng hợp còn lại chỉ để tăng tốc, không còn là nơi định nghĩa.",
            ),
            opt(
                "Tiếp tục tạo bảng mới, đặt tên rõ ràng hơn.",
                "Số bảng tiếp tục tăng, và mỗi bảng vẫn có thể tính doanh thu hơi khác.",
            ),
            opt(
                "Một bảng tổng hợp rất rộng, nhóm theo mọi dimension cùng lúc.",
                "Bảng gần như to bằng bảng fact, và vẫn sai với chỉ số không cộng được như số khách khác nhau.",
            ),
            opt(
                "Cho dashboard đọc thẳng bảng fact, bỏ hết bảng tổng hợp.",
                "Mỗi dashboard lại tự viết công thức doanh thu, quay về vấn đề ba con số.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Bảng tổng hợp cố định cách cắt, nên mỗi câu hỏi mới cần một bảng mới, và định nghĩa bị chép ra nhiều nơi. "
            "Semantic layer giữ một định nghĩa và sinh SQL cho mọi cách cắt. Bảng tổng hợp vẫn có ích để tăng tốc cho những query hay chạy."
        ),
        "tradeoff": vi("Query qua semantic layer có thể chậm hơn đọc bảng tổng hợp có sẵn, nên vẫn cần pre-aggregation cho query nóng."),
        "changes_when": vi("Nếu yêu cầu ổn định, chỉ vài cách cắt cố định, vài bảng tổng hợp có định nghĩa rõ là đủ."),
        "follow_up": vi("Làm sao gộp 14 bảng hiện có mà không làm hỏng các dashboard đang dùng chúng?"),
        "spoken": vi(
            "Bảng tổng hợp cố định cách cắt nên mỗi tuần lại thêm bảng, và định nghĩa bị chép nhiều nơi. "
            "Em đưa revenue và các dimension vào semantic layer để cắt theo gì cũng được. "
            "Vài bảng hay dùng nhất giữ lại làm pre-aggregation để tăng tốc."
        ),
    },
    {
        "id": "sys-sv-sl-3",
        "title": vi("Semantic layer bị đi vòng"),
        "kind": "single",
        "node": P("semantic-layer"),
        "level": S,
        "skill": "governance",
        "minutes": 7,
        "objective": vi("Giữ semantic layer là nguồn chỉ số chính thức khi người dùng vẫn có quyền viết SQL."),
        "tags": ["topic:semantic-layer", "topic:governance", "tool:dbt"],
        "prompt": vi(
            "Ba tháng sau khi có semantic layer, báo cáo cho ban giám đốc lại lệch. Lý do: hai analyst viết SQL tay trên `fact_order_line` vì cần kiểu cắt chưa có. Họ không muốn chờ data team thêm vào. "
            "Ban giám đốc muốn số chính thức luôn khớp, nhưng analyst vẫn cần khám phá tự do. Bạn làm gì?"
        ),
        "hints": [
            vi("Có cần cấm hẳn việc viết SQL tay không?"),
            vi("Làm sao phân biệt số chính thức với số khám phá?"),
            vi("Làm sao để thêm cách cắt mới không mất cả tuần?"),
        ],
        "options": [
            opt(
                "Thu hồi mọi quyền SELECT trên bảng fact của analyst.",
                "Số chính thức sẽ khớp, nhưng analyst mất khả năng khám phá và sẽ tìm đường vòng khác, như xuất dữ liệu ra file.",
            ),
            opt(
                "Bỏ semantic layer vì không ai dùng.",
                "Quay lại tình trạng mỗi nơi một con số.",
            ),
            opt(
                "Báo cáo chính thức chỉ được dựng trên chỉ số của semantic layer; analyst vẫn được query bảng fact để khám phá; thêm chỉ số hay dimension mới qua pull request có review, cam kết làm trong vài ngày.",
                "Tách rõ số chính thức với số khám phá. Analyst không bị chặn, còn cách cắt hữu ích được đưa vào semantic layer nhanh qua quy trình có review.",
            ),
            opt(
                "Cho analyst tự sửa định nghĩa trong semantic layer mà không cần review.",
                "Định nghĩa chung bị đổi theo nhu cầu của từng người, số chính thức lại lệch theo cách khác.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Semantic layer chỉ có ích khi số chính thức đi qua nó. Cấm hẳn SQL tay làm người dùng tìm đường vòng. "
            "Cách bền là phân biệt số chính thức với số khám phá, và làm cho việc thêm chỉ số mới vào semantic layer nhanh hơn việc tự viết SQL."
        ),
        "tradeoff": vi("Data team phải cam kết thời gian xử lý yêu cầu, và cần cách đánh dấu dashboard nào là chính thức."),
        "changes_when": vi("Nếu một chỉ số liên quan tới báo cáo pháp lý hay tài chính, có thể cần kiểm soát chặt hơn, kể cả với số khám phá."),
        "follow_up": vi("Bạn đánh dấu và kiểm tra thế nào để biết dashboard nào là chính thức và đang dùng semantic layer?"),
        "spoken": vi(
            "Em tách số chính thức với số khám phá. Báo cáo cho ban giám đốc chỉ dựng trên chỉ số của semantic layer. "
            "Analyst vẫn được query bảng fact để khám phá. "
            "Cách cắt mới vào semantic layer qua pull request có review, làm trong vài ngày, để không ai phải đi vòng."
        ),
    },
    {
        "id": "sys-sv-md-1",
        "title": vi("Tỷ lệ chuyển đổi của cả tháng"),
        "kind": "single",
        "node": P("metric-definition"),
        "level": J,
        "skill": "modeling",
        "minutes": 3,
        "objective": vi("Tính tỷ lệ ở mức tổng hợp bằng tổng tử chia tổng mẫu."),
        "tags": ["topic:metrics", "topic:ratio"],
        "prompt": vi(
            "Bảng có số phiên và số đơn của từng ngày trong tháng. Ngày khuyến mãi có 100.000 phiên, 1.000 đơn. Các ngày thường khoảng 5.000 phiên, 200 đơn. Tỷ lệ chuyển đổi của cả tháng tính thế nào?"
        ),
        "hints": [
            vi("Ngày khuyến mãi có nhiều phiên hơn hẳn. Nó nên nặng hơn hay bằng các ngày khác?"),
            vi("Tỷ lệ là gì chia cho gì?"),
        ],
        "options": [
            opt(
                "Trung bình tỷ lệ của 31 ngày.",
                "Mỗi ngày nặng như nhau, nên ngày khuyến mãi nhiều phiên mà tỷ lệ thấp bị xem nhẹ. Kết quả cao hơn thực tế.",
            ),
            opt(
                "Tổng số đơn của cả tháng chia tổng số phiên của cả tháng.",
                "Tử và mẫu được cộng ở mức tháng rồi mới chia, nên mỗi phiên được tính như nhau. Đây là tỷ lệ đúng của cả tháng.",
            ),
            opt(
                "Tỷ lệ của ngày có nhiều phiên nhất.",
                "Chỉ là tỷ lệ của một ngày, không phải của cả tháng.",
            ),
            opt(
                "Trung vị của 31 tỷ lệ ngày.",
                "Cũng cho mỗi ngày nặng như nhau, chỉ bớt bị ảnh hưởng bởi ngày lệch.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Tỷ lệ ở một mức phải là tổng tử số chia tổng mẫu số ở đúng mức đó. Lấy trung bình các tỷ lệ ngày cho mỗi ngày nặng như nhau, bất kể ngày đó có bao nhiêu phiên. "
            "dbt có loại chỉ số `ratio` với `numerator` và `denominator` riêng chính vì lý do này."
        ),
        "tradeoff": vi("Phải lưu cả tử và mẫu, không chỉ lưu tỷ lệ, ở mọi bảng tổng hợp."),
        "changes_when": vi("Nếu câu hỏi là \"một ngày điển hình có tỷ lệ bao nhiêu\", trung bình hay trung vị tỷ lệ ngày mới đúng ý."),
        "follow_up": vi("Bảng tổng hợp theo ngày chỉ lưu cột tỷ lệ. Bạn sửa nó thế nào?"),
        "spoken": vi(
            "Em lấy tổng đơn cả tháng chia tổng phiên cả tháng. "
            "Lấy trung bình tỷ lệ ngày thì mỗi ngày nặng như nhau, ngày khuyến mãi nhiều phiên bị xem nhẹ."
        ),
    },
    {
        "id": "sys-sv-md-2",
        "title": vi("Số khách tháng lớn hơn thực tế"),
        "kind": "single",
        "node": P("metric-definition"),
        "level": M,
        "skill": "modeling",
        "minutes": 5,
        "objective": vi("Nhận ra số đếm khác nhau không cộng dồn được qua các mức."),
        "tags": ["topic:metrics", "topic:distinct-count"],
        "prompt": vi(
            "Để dashboard nhanh, team dựng bảng `agg_daily` có cột `buyers` = `COUNT(DISTINCT customer_id)` theo ngày. Dashboard tháng lấy `SUM(buyers)` từ bảng này và báo 95.000 khách mua trong tháng 3. CRM chỉ có 60.000 khách từng mua hàng trong tháng đó. "
            "Sai ở đâu, sửa thế nào?"
        ),
        "hints": [
            vi("Một khách mua vào ba ngày khác nhau được đếm mấy lần trong `SUM(buyers)`?"),
            vi("Đếm khác nhau có cộng từ mức ngày lên mức tháng được không?"),
        ],
        "options": [
            opt(
                "CRM thiếu dữ liệu, dashboard đúng.",
                "Không có lý do để tin CRM thiếu, còn `SUM` của số đếm khác nhau theo ngày chắc chắn đếm trùng.",
            ),
            opt(
                "Đổi `SUM(buyers)` thành `AVG(buyers)`.",
                "Ra số khách trung bình mỗi ngày, không phải số khách của tháng.",
            ),
            opt(
                "Tính số khách tháng bằng `COUNT(DISTINCT customer_id)` trên dữ liệu ở grain dòng hàng hay đơn hàng của cả tháng, không cộng từ bảng ngày.",
                "Đếm khác nhau phải tính lại ở mỗi mức. Khách mua nhiều ngày chỉ được đếm một lần trong tháng.",
            ),
            opt(
                "Thêm `DISTINCT` vào `SUM(DISTINCT buyers)`.",
                "Chỉ bỏ các ngày có cùng số khách. Con số vô nghĩa.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Số đếm khác nhau không cộng được: khách mua ba ngày được đếm ba lần khi cộng số theo ngày. "
            "Phải tính `COUNT(DISTINCT)` lại ở mức tháng từ dữ liệu chi tiết. Bảng tổng hợp theo ngày không trả lời được câu hỏi theo tháng cho loại chỉ số này."
        ),
        "tradeoff": vi("Đếm khác nhau trên dữ liệu chi tiết tốn hơn đọc bảng tổng hợp. Có thể dựng thêm bảng tổng hợp theo tháng riêng."),
        "changes_when": vi("Nếu chỉ cần số gần đúng trên dữ liệu rất lớn, có thể dùng hàm đếm xấp xỉ của kho, và phải ghi rõ đó là số xấp xỉ."),
        "follow_up": vi("Semantic layer làm sao để không ai cộng `buyers` theo ngày lên tháng nữa?"),
        "spoken": vi(
            "Số khách khác nhau không cộng dồn được, khách mua ba ngày bị đếm ba lần. "
            "Em tính COUNT DISTINCT lại ở mức tháng từ dữ liệu chi tiết, không cộng từ bảng ngày."
        ),
    },
    {
        "id": "sys-sv-md-3",
        "title": vi("Doanh thu cuối tháng lệch giữa hai dashboard"),
        "kind": "single",
        "node": P("metric-definition"),
        "level": S,
        "skill": "governance",
        "minutes": 7,
        "objective": vi("Viết định nghĩa chỉ số đủ rõ để hai nhóm không hiểu khác nhau."),
        "tags": ["topic:metrics", "topic:semantic-layer"],
        "prompt": vi(
            "Cả hai dashboard đều đọc chỉ số `revenue` từ semantic layer, nhưng doanh thu tháng 3 vẫn lệch 120 triệu. Kiểm tra thì thấy: dashboard bán hàng cắt theo `order_date`, dashboard tài chính cắt theo `delivered_date`; và định nghĩa `revenue` chỉ ghi \"tổng net_amount\". Tài chính còn muốn trừ đơn hoàn, bán hàng thì không. "
            "Bạn sửa định nghĩa thế nào?"
        ),
        "hints": [
            vi("Định nghĩa hiện tại có nói theo ngày nào không?"),
            vi("Hai nhóm có thật sự cần cùng một con số không?"),
            vi("Ai quyết định khi định nghĩa cần đổi?"),
        ],
        "options": [
            opt(
                "Hai chỉ số có tên riêng: `gross_revenue` theo ngày đặt, không trừ hoàn, do bán hàng sở hữu; `net_revenue` theo ngày giao, trừ đơn hoàn, do tài chính sở hữu. Mỗi định nghĩa ghi rõ bảng, grain, ngày, gồm và không gồm gì.",
                "Hai nhóm cần hai con số khác nhau, nên đặt hai tên khác nhau thay vì ép chung một. Định nghĩa đầy đủ và có chủ giúp không ai hiểu nhầm.",
            ),
            opt(
                "Bắt tài chính dùng `order_date` như bán hàng.",
                "Tài chính ghi nhận doanh thu theo ngày giao có lý do. Ép chung một ngày làm số của họ sai theo cách họ cần.",
            ),
            opt(
                "Giữ một chỉ số `revenue`, thêm ghi chú trên dashboard rằng số có thể lệch.",
                "Người xem vẫn thấy hai số cùng tên mà khác nhau. Ghi chú không giải quyết được.",
            ),
            opt(
                "Lấy trung bình hai con số làm doanh thu chính thức.",
                "Ra một con số không khớp với cách tính nào.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Định nghĩa chỉ số phải nói rõ bảng, grain, ngày dùng để cắt, gồm và không gồm gì, và người chịu trách nhiệm. "
            "Khi hai nhóm cần hai cách tính khác nhau, đặt hai chỉ số có tên riêng, đừng để một tên mang hai nghĩa."
        ),
        "tradeoff": vi("Có thêm chỉ số thì người dùng phải chọn đúng. Mô tả và tên phải đủ rõ để họ không lấy nhầm."),
        "changes_when": vi("Nếu công ty đã có một định nghĩa doanh thu chính thức theo chuẩn kế toán, mọi báo cáo cho ban giám đốc nên dùng định nghĩa đó."),
        "follow_up": vi("Khi tài chính đổi cách tính đơn hoàn, làm sao để mọi dashboard dùng `net_revenue` biết và cập nhật?"),
        "spoken": vi(
            "Hai nhóm cần hai con số khác nhau, nên em tách thành gross_revenue theo ngày đặt và net_revenue theo ngày giao, trừ hoàn. "
            "Mỗi định nghĩa ghi rõ bảng, grain, ngày, gồm và không gồm gì, và có người sở hữu."
        ),
    },
    {
        "id": "sys-sv-bi-1",
        "title": vi("Đội vận hành thấy số cũ"),
        "kind": "single",
        "node": P("bi-tools"),
        "level": J,
        "skill": "tradeoff",
        "minutes": 3,
        "objective": vi("Hiểu khác nhau giữa import và query trực tiếp trong BI tool."),
        "tags": ["topic:bi", "tool:power-bi"],
        "prompt": vi(
            "Dashboard Power BI ở chế độ Import, refresh lúc 6 giờ sáng. Lúc 3 giờ chiều, đội vận hành không thấy đơn nào của hôm nay. Vì sao?"
        ),
        "hints": [
            vi("Import lấy dữ liệu lúc nào?"),
            vi("Từ 6 giờ sáng tới giờ, dữ liệu trong model có đổi không?"),
        ],
        "options": [
            opt(
                "Import chép dữ liệu vào model lúc refresh, nên số chỉ mới tới 6 giờ sáng cho tới lần refresh sau.",
                "Import truy vấn dữ liệu đã chép sẵn trong bộ nhớ. Đơn sau 6 giờ sáng chưa có trong model.",
            ),
            opt(
                "Kho phân tích bị lỗi từ 6 giờ sáng.",
                "Không có dấu hiệu kho lỗi. Hành vi này đúng với cách Import hoạt động.",
            ),
            opt(
                "Power BI chặn dữ liệu của ngày hiện tại.",
                "Không có quy tắc như vậy. Dữ liệu chỉ chưa được refresh.",
            ),
            opt(
                "Đội vận hành không có quyền xem đơn hôm nay.",
                "Không liên quan đến quyền. Dữ liệu chưa có trong model.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Tài liệu Power BI: ở chế độ Import, dữ liệu được chép vào model và truy vấn trong bộ nhớ. Số chỉ mới tới lần refresh gần nhất, và số lần refresh theo lịch có giới hạn."
        ),
        "tradeoff": vi("Import nhanh và không tốn tiền kho mỗi lần mở, đổi lại có độ trễ bằng chu kỳ refresh."),
        "changes_when": vi("Nếu đội vận hành cần số trong vài phút, phần đó cần query trực tiếp hoặc refresh thường xuyên hơn."),
        "follow_up": vi("Bạn cho đội vận hành thấy đơn hôm nay mà không chuyển cả dashboard sang DirectQuery thế nào?"),
        "spoken": vi(
            "Import chép dữ liệu vào model lúc refresh 6 giờ sáng, nên số chỉ mới tới lúc đó. "
            "Đơn sau 6 giờ chưa có trong model cho tới lần refresh sau."
        ),
    },
    {
        "id": "sys-sv-bi-2",
        "title": vi("DirectQuery làm hóa đơn gấp đôi"),
        "kind": "single",
        "node": P("bi-tools"),
        "level": M,
        "skill": "cost",
        "minutes": 5,
        "objective": vi("Giữ độ mới cho dashboard mà không để chi phí kho tăng vọt."),
        "tags": ["topic:bi", "topic:cost", "tool:power-bi"],
        "prompt": vi(
            "Dashboard 12 biểu đồ chuyển sang DirectQuery trên `fact_order_line` để có số mới. 60 người mở vài lần mỗi ngày, mỗi lần mất 20 giây, và hóa đơn kho tháng này gấp đôi. Chỉ biểu đồ \"đơn hôm nay\" thật sự cần số mới trong 15 phút; 11 biểu đồ còn lại xem xu hướng theo tháng. "
            "Bạn sửa thế nào?"
        ),
        "hints": [
            vi("Có cần cả 12 biểu đồ đều mới tới từng phút không?"),
            vi("Biểu đồ cần số mới có cần đọc cả 2 năm dữ liệu không?"),
        ],
        "options": [
            opt(
                "Chuyển cả dashboard về Import, refresh mỗi giờ.",
                "Phần \"hôm nay\" vẫn trễ tới một giờ, không đạt 15 phút. Số lần refresh theo lịch cũng có giới hạn.",
            ),
            opt(
                "Giữ DirectQuery, tăng kích thước warehouse để query nhanh hơn.",
                "Nhanh hơn nhưng còn tốn hơn. 60 người vẫn quét bảng fact mỗi lần mở.",
            ),
            opt(
                "Giới hạn mỗi người chỉ được mở dashboard một lần mỗi ngày.",
                "Chặn người dùng thay vì sửa thiết kế.",
            ),
            opt(
                "Tách hai phần: 11 biểu đồ xu hướng dùng Import; biểu đồ \"hôm nay\" query trực tiếp một bảng nhỏ chỉ có đơn trong ngày, cập nhật mỗi 15 phút.",
                "Phần lịch sử nhanh và chỉ tốn tiền lúc refresh. Phần cần mới chỉ đọc một bảng nhỏ, nên mỗi lần mở rẻ và nhanh.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "Tài liệu Power BI nêu lý do chọn DirectQuery là dữ liệu quá lớn hoặc cần số gần thời gian thực. Ở đây chỉ một biểu đồ cần điều đó. "
            "Tách phần cần mới ra một bảng nhỏ giữ được độ mới mà không bắt mọi lần mở đều quét bảng fact."
        ),
        "tradeoff": vi("Phải giữ thêm một bảng \"hôm nay\" và một model kết hợp hai chế độ, phức tạp hơn một chút."),
        "changes_when": vi("Nếu mọi biểu đồ đều cần số mới, cho DirectQuery đọc từ materialized view hay pre-aggregation thay vì bảng fact."),
        "follow_up": vi("Bảng \"hôm nay\" cập nhật mỗi 15 phút thì lúc nửa đêm chuyển ngày bạn xử lý thế nào?"),
        "spoken": vi(
            "Chỉ biểu đồ hôm nay cần số mới. Em để 11 biểu đồ xu hướng ở Import, "
            "còn biểu đồ hôm nay query trực tiếp một bảng nhỏ chỉ có đơn trong ngày, cập nhật mỗi 15 phút. "
            "Mỗi lần mở chỉ đọc bảng nhỏ nên rẻ và nhanh."
        ),
    },
    {
        "id": "sys-sv-bi-3",
        "title": vi("Đổi tên cột làm hỏng ba dashboard"),
        "kind": "single",
        "node": P("bi-tools"),
        "level": S,
        "skill": "operations",
        "minutes": 7,
        "objective": vi("Biết trước thay đổi model ảnh hưởng tới dashboard nào và đổi an toàn."),
        "tags": ["topic:bi", "tool:dbt", "topic:lineage"],
        "prompt": vi(
            "Data team đổi tên `amount` thành `net_amount` trong `fact_order_line`. Sáng hôm sau ba dashboard hỏng, một trong số đó là báo cáo cho ban giám đốc. Không ai biết trước có những dashboard nào dùng cột này. Team còn định đổi thêm vài cột trong quý này. "
            "Bạn làm gì cho các lần đổi sau?"
        ),
        "hints": [
            vi("Làm sao biết dashboard nào dùng model nào trước khi đổi?"),
            vi("Có cách nào để dashboard có thời gian chuyển sang tên mới không?"),
            vi("Ai cần được báo?"),
        ],
        "options": [
            opt(
                "Cấm đổi tên cột trong bảng fact từ nay về sau.",
                "Model không bao giờ được sửa cho đúng, và tên sai tích tụ dần.",
            ),
            opt(
                "Khai báo exposure cho mỗi dashboard quan trọng với các model nó dùng; trước khi đổi, xem exposure để biết ai bị ảnh hưởng, báo người sở hữu; giữ cột cũ song song một thời gian rồi mới bỏ.",
                "Exposure cho biết trước dashboard nào phụ thuộc model. Giữ cột cũ song song cho các dashboard thời gian chuyển, nên không ai hỏng bất ngờ.",
            ),
            opt(
                "Đổi tên vào cuối tuần để ít người thấy lỗi.",
                "Lỗi vẫn xảy ra, chỉ bị phát hiện muộn hơn.",
            ),
            opt(
                "Sau mỗi lần đổi, mở từng dashboard xem có hỏng không.",
                "Chỉ phát hiện sau khi đã hỏng, và không biết hết có những dashboard nào để mở.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Tài liệu dbt: exposure khai báo một dashboard hay app dùng những model nào, để có thể chạy và test các model đó và hiện trong tài liệu. "
            "Biết trước ai phụ thuộc, báo họ, và giữ cột cũ một thời gian là cách đổi schema không làm ai hỏng bất ngờ."
        ),
        "tradeoff": vi("Exposure phải được giữ cập nhật, nếu không nó cho cảm giác an toàn giả. Giữ cột song song làm bảng tạm thời có cột thừa."),
        "changes_when": vi("Nếu BI tool có lineage tự động tới kho, dùng nó thay cho khai báo tay."),
        "follow_up": vi("Làm sao để CI tự báo khi một pull request đổi model mà có exposure phụ thuộc?"),
        "spoken": vi(
            "Em khai báo exposure cho các dashboard quan trọng để biết trước ai phụ thuộc model nào. "
            "Trước khi đổi tên, em báo người sở hữu và giữ cột cũ song song một thời gian rồi mới bỏ."
        ),
    },
    {
        "id": "sys-sv-re-1",
        "title": vi("Danh sách khách gửi bằng CSV"),
        "kind": "single",
        "node": P("reverse-etl"),
        "level": J,
        "skill": "operations",
        "minutes": 3,
        "objective": vi("Biết reverse ETL dùng để làm gì."),
        "tags": ["topic:reverse-etl"],
        "prompt": vi(
            "Mỗi thứ Hai, analyst xuất danh sách khách \"sắp rời bỏ\" từ kho ra CSV, gửi cho team chăm sóc khách hàng tải lên công cụ email. Có tuần bị quên, có tuần tải hai lần. Cách nào hợp nhất?"
        ),
        "hints": [
            vi("Việc lặp lại mỗi tuần bằng tay có nên tự động không?"),
            vi("Dữ liệu đi theo chiều nào: vào kho hay ra khỏi kho?"),
        ],
        "options": [
            opt(
                "Viết hướng dẫn chi tiết cho analyst và team chăm sóc khách hàng.",
                "Vẫn làm tay, vẫn có tuần quên hay tải hai lần.",
            ),
            opt(
                "Cho team chăm sóc khách hàng quyền đọc kho để tự lấy.",
                "Họ vẫn phải tải lên công cụ email bằng tay, và phải biết viết SQL.",
            ),
            opt(
                "Dùng reverse ETL: model \"khách sắp rời bỏ\" trong kho, sync tự động vào công cụ email sau khi pipeline chạy xong.",
                "Kết quả từ kho được đẩy thẳng vào công cụ email theo lịch hay khi dbt chạy xong, không cần ai làm tay.",
            ),
            opt(
                "Chép toàn bộ kho sang công cụ email.",
                "Công cụ email chỉ cần danh sách khách, không cần cả kho. Lại đưa ra ngoài nhiều dữ liệu cá nhân không cần thiết.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Reverse ETL lấy kết quả từ kho và đẩy vào công cụ vận hành. Theo tài liệu Hightouch, sync có thể chạy theo lịch hoặc được gọi khi dbt hay Airflow chạy xong."
        ),
        "tradeoff": vi("Thêm một công cụ phải trả tiền và quản lý, và kho trở thành nguồn cho hệ thống vận hành."),
        "changes_when": vi("Nếu danh sách chỉ cần một lần cho một chiến dịch, xuất tay một lần có thể đủ."),
        "follow_up": vi("Chạy sync hai lần liên tiếp thì làm sao để khách không bị thêm hai lần?"),
        "spoken": vi(
            "Em dùng reverse ETL. Danh sách khách sắp rời bỏ là một model trong kho, "
            "sync tự động vào công cụ email sau khi pipeline chạy xong, không ai phải xuất tay nữa."
        ),
    },
    {
        "id": "sys-sv-re-2",
        "title": vi("Sync bị chặn vì giới hạn API"),
        "kind": "single",
        "node": P("reverse-etl"),
        "level": M,
        "skill": "reliability",
        "minutes": 5,
        "objective": vi("Thiết kế sync dùng khóa, upsert và chỉ gửi thay đổi."),
        "tags": ["topic:reverse-etl", "topic:idempotency"],
        "prompt": vi(
            "Sync gửi toàn bộ 50.000 khách trong phân khúc lên CRM mỗi giờ bằng mode insert. Mỗi giờ chỉ khoảng 200 khách thay đổi. CRM bắt đầu từ chối vì vượt giới hạn gọi API, và có khách xuất hiện hai lần trong CRM. "
            "Bạn sửa thế nào?"
        ),
        "hints": [
            vi("Mode insert làm gì khi khách đã có trong CRM?"),
            vi("Có cần gửi lại 49.800 khách không đổi không?"),
        ],
        "options": [
            opt(
                "Giảm lịch sync xuống mỗi ngày một lần.",
                "Ít bị chặn hơn, nhưng vẫn tạo bản trùng, và số trong CRM trễ một ngày.",
            ),
            opt(
                "Đặt primary key là `customer_id`, đổi mode sang upsert, và bật change data capture để chỉ gửi dòng mới, đổi hay bị bỏ.",
                "Upsert theo khóa không tạo bản trùng khi chạy lại. Chỉ gửi khoảng 200 thay đổi mỗi giờ thì không chạm giới hạn API.",
            ),
            opt(
                "Xin CRM nâng giới hạn API.",
                "Tốn tiền, và bản trùng vẫn còn vì mode insert.",
            ),
            opt(
                "Xóa hết khách trong CRM rồi insert lại mỗi giờ.",
                "Gấp đôi số lần gọi API, và mất mọi dữ liệu mà team CSKH đã ghi vào CRM.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Tài liệu Hightouch: model cần primary key để nhận diện dòng và theo dõi thay đổi giữa các lần sync; sync có mode upsert; CDC so với lần trước và chỉ gửi dòng mới, đổi và bị bỏ. "
            "Insert mỗi giờ thì tạo bản trùng, và gửi lại toàn bộ thì lãng phí giới hạn API."
        ),
        "tradeoff": vi("CDC cần lưu kết quả lần trước để so, và primary key phải thật sự ổn định."),
        "changes_when": vi("Nếu đích không hỗ trợ upsert, cần tra id ở đích trước khi ghi, hoặc chỉ dùng insert cho dữ liệu dạng sự kiện."),
        "follow_up": vi("Một lần dbt hỏng làm model trống. Sync có CDC sẽ làm gì, và bạn chặn nó thế nào?"),
        "spoken": vi(
            "Insert mỗi giờ nên khách bị thêm lặp, còn gửi lại 50.000 dòng thì chạm giới hạn API. "
            "Em đặt primary key customer_id, đổi sang upsert, và bật CDC để chỉ gửi khoảng 200 thay đổi mỗi giờ."
        ),
    },
    {
        "id": "sys-sv-re-3",
        "title": vi("Model trống, CRM mất cả phân khúc"),
        "kind": "single",
        "node": P("reverse-etl"),
        "level": S,
        "skill": "reliability",
        "minutes": 7,
        "objective": vi("Bảo vệ hệ thống vận hành khi dữ liệu trong kho bị sai."),
        "tags": ["topic:reverse-etl", "topic:data-quality"],
        "prompt": vi(
            "Sync dùng CDC: dòng biến khỏi model thì bị gỡ khỏi phân khúc trong CRM. Đêm qua một model dbt phía trên bị lỗi join, model \"khách VIP\" chỉ còn 12 dòng thay vì 8.000. Sync chạy ngay sau dbt, gỡ 7.988 khách khỏi phân khúc VIP. Sáng nay chiến dịch ưu đãi VIP gửi cho 12 người. "
            "Bạn đặt cơ chế gì để chuyện này không lặp lại?"
        ),
        "hints": [
            vi("dbt chạy \"thành công\" không có nghĩa dữ liệu đúng."),
            vi("Một lần thay đổi lớn bất thường có nên tự động đẩy đi không?"),
            vi("Kiểm tra nên đặt trước hay sau sync?"),
        ],
        "options": [
            opt(
                "Tắt việc gỡ dòng bị bỏ, chỉ thêm và cập nhật.",
                "Không còn mất khách hàng loạt, nhưng khách không còn là VIP vẫn nằm trong phân khúc mãi.",
            ),
            opt(
                "Chạy sync mỗi tuần thay vì mỗi ngày để có thời gian phát hiện.",
                "Lỗi vẫn bị đẩy đi khi tới lượt sync, và dữ liệu đúng cũng trễ một tuần.",
            ),
            opt(
                "Sau mỗi sync, gửi email báo số dòng đã đổi cho data team.",
                "Biết sau khi CRM đã bị hỏng và chiến dịch có thể đã gửi.",
            ),
            opt(
                "Thêm test dữ liệu trước sync: số dòng model không giảm quá 20% so với hôm trước, khóa không trùng. Test hỏng thì chặn sync và báo động; chỉ chạy sync khi test qua.",
                "Lỗi ở kho bị chặn lại trước khi tới CRM. Sync vẫn gỡ dòng bị bỏ bình thường khi thay đổi nằm trong mức hợp lý.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "Reverse ETL biến kho thành nguồn cho hệ thống vận hành, nên lỗi trong kho đi thẳng tới khách hàng. "
            "dbt chạy xong không có nghĩa dữ liệu đúng. Kiểm tra trên dữ liệu trước khi sync, như số dòng đột ngột giảm mạnh, chặn được lỗi trước khi nó rời khỏi kho."
        ),
        "tradeoff": vi("Ngưỡng đặt chặt quá sẽ chặn cả thay đổi thật, như khi chính sách VIP đổi. Cần cách cho người duyệt và chạy tiếp."),
        "changes_when": vi("Nếu phân khúc thật sự biến động mạnh mỗi ngày, ngưỡng theo phần trăm không hợp. Khi đó so với khoảng dao động bình thường."),
        "follow_up": vi("Khi lỗi đã xảy ra, bạn khôi phục phân khúc VIP trong CRM thế nào?"),
        "spoken": vi(
            "Em thêm test dữ liệu trước sync: số dòng không giảm quá 20 phần trăm so với hôm trước, khóa không trùng. "
            "Test hỏng thì chặn sync và báo động. "
            "dbt chạy xong không có nghĩa dữ liệu đúng, nên phải chặn trước khi lỗi rời khỏi kho."
        ),
    },
    {
        "id": "sys-sv-ca-1",
        "title": vi("60 người mở cùng một dashboard"),
        "kind": "single",
        "node": P("cache-preaggregation"),
        "level": J,
        "skill": "cost",
        "minutes": 3,
        "objective": vi("Dùng materialized view cho bảng tóm tắt được đọc nhiều."),
        "tags": ["topic:cache", "topic:materialized-view"],
        "prompt": vi(
            "Dashboard doanh thu theo ngày và kênh quét 10 triệu dòng của `fact_order_line` mỗi lần mở để ra khoảng 4.000 dòng tóm tắt. 60 người mở mỗi sáng, dữ liệu chỉ đổi một lần mỗi đêm. Cách nào hợp nhất?"
        ),
        "hints": [
            vi("Kết quả có đổi giữa các lần mở trong ngày không?"),
            vi("Có cần quét 10 triệu dòng 60 lần không?"),
        ],
        "options": [
            opt(
                "Thêm index cho mọi cột của `fact_order_line`.",
                "Câu query vẫn phải đọc cả 2 năm để tổng hợp. Index không thay được việc tính sẵn.",
            ),
            opt(
                "Tạo materialized view doanh thu theo ngày × kênh, refresh một lần sau khi pipeline đêm chạy xong; dashboard đọc từ view.",
                "Tính một lần mỗi đêm, 60 lần mở chỉ đọc 4.000 dòng. Refresh sau pipeline nên số luôn khớp với dữ liệu mới nhất.",
            ),
            opt(
                "Tăng kích thước kho phân tích.",
                "Mỗi lần mở nhanh hơn nhưng vẫn quét 10 triệu dòng 60 lần, và tốn hơn.",
            ),
            opt(
                "Bảo mọi người chụp màn hình dashboard và gửi nhau.",
                "Không phải giải pháp kỹ thuật, và ảnh chụp không lọc hay xem chi tiết được.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Materialized view lưu kết quả query dạng bảng. Dữ liệu chỉ đổi mỗi đêm, nên tính một lần sau pipeline rồi cho mọi lần mở đọc kết quả đó. "
            "Trong PostgreSQL, view không tự cập nhật, nên phải gọi refresh ở bước cuối của pipeline."
        ),
        "tradeoff": vi("View cũ cho tới lần refresh sau. Nếu pipeline chạy trễ mà refresh vẫn theo giờ cố định, view sẽ thiếu dữ liệu."),
        "changes_when": vi("Nếu câu query lặp lại y hệt và dữ liệu không đổi, result cache của kho có thể đã đủ mà không cần tạo view."),
        "follow_up": vi("Làm sao người xem biết số trên dashboard được cập nhật tới lúc nào?"),
        "spoken": vi(
            "Dữ liệu chỉ đổi mỗi đêm, nên em tạo materialized view doanh thu theo ngày và kênh, refresh ngay sau khi pipeline chạy xong. "
            "60 lần mở chỉ đọc 4.000 dòng thay vì quét 10 triệu dòng."
        ),
    },
    {
        "id": "sys-sv-ca-2",
        "title": vi("Refresh làm dashboard đứng"),
        "kind": "single",
        "node": P("cache-preaggregation"),
        "level": M,
        "skill": "operations",
        "minutes": 5,
        "objective": vi("Refresh materialized view mà không chặn người đang đọc."),
        "tags": ["topic:materialized-view", "tool:postgresql"],
        "prompt": vi(
            "Materialized view `mv_revenue_daily` trên PostgreSQL được refresh mỗi 30 phút bằng `REFRESH MATERIALIZED VIEW mv_revenue_daily`. Mỗi lần refresh mất 2 phút, và trong lúc đó dashboard đọc view bị treo. Mỗi lần chỉ vài trăm dòng thay đổi. View có thể có khóa duy nhất là `(order_date, channel)`. "
            "Bạn sửa thế nào?"
        ),
        "hints": [
            vi("REFRESH thường có chặn người đang đọc không?"),
            vi("Tùy chọn nào cho phép đọc trong lúc refresh, và nó cần gì?"),
        ],
        "options": [
            opt(
                "Tạo UNIQUE index trên `(order_date, channel)` rồi dùng `REFRESH MATERIALIZED VIEW CONCURRENTLY`.",
                "CONCURRENTLY không chặn người đang đọc, và có thể nhanh hơn khi chỉ ít dòng thay đổi. Nó cần ít nhất một UNIQUE index trên view.",
            ),
            opt(
                "Đổi materialized view thành view thường.",
                "Không còn refresh, nhưng mỗi lần mở dashboard lại chạy query đầy đủ trên bảng gốc.",
            ),
            opt(
                "Refresh mỗi 5 phút để mỗi lần nhanh hơn.",
                "REFRESH thường luôn thay toàn bộ nội dung, nên vẫn mất khoảng 2 phút và chặn đọc, chỉ là xảy ra thường xuyên hơn.",
            ),
            opt(
                "Xóa view rồi tạo lại mỗi 30 phút.",
                "Trong lúc tạo lại, view không tồn tại và dashboard báo lỗi.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Tài liệu PostgreSQL: REFRESH thay toàn bộ nội dung view, và không có CONCURRENTLY thì có thể chặn các kết nối đang đọc. "
            "CONCURRENTLY refresh mà không chặn SELECT, có thể nhanh hơn khi ít dòng bị ảnh hưởng, và yêu cầu ít nhất một UNIQUE index."
        ),
        "tradeoff": vi("Khi rất nhiều dòng thay đổi, CONCURRENTLY tốn tài nguyên hơn và có thể chậm hơn refresh thường."),
        "changes_when": vi("Nếu không ai đọc view trong lúc refresh, như refresh lúc 3 giờ sáng, refresh thường đơn giản và nhanh hơn."),
        "follow_up": vi("Nếu view không có tổ hợp cột nào duy nhất, bạn làm gì để vẫn dùng được CONCURRENTLY?"),
        "spoken": vi(
            "REFRESH thường thay toàn bộ view và chặn người đang đọc. "
            "Em tạo UNIQUE index trên order_date và channel, rồi dùng REFRESH CONCURRENTLY để không chặn dashboard. "
            "Chỉ vài trăm dòng đổi nên nó còn có thể nhanh hơn."
        ),
    },
    {
        "id": "sys-sv-ca-3",
        "title": vi("Pre-aggregation trả sai số khách"),
        "kind": "single",
        "node": P("cache-preaggregation"),
        "level": S,
        "skill": "modeling",
        "minutes": 7,
        "objective": vi("Thiết kế pre-aggregation đúng cho cả chỉ số cộng được và không cộng được."),
        "tags": ["topic:pre-aggregation", "topic:semantic-layer", "topic:distinct-count"],
        "prompt": vi(
            "Semantic layer có pre-aggregation theo ngày × kênh với hai chỉ số: `revenue` và `buyers` (số khách khác nhau). Query theo tháng được phục vụ bằng cách cộng các dòng ngày. Doanh thu tháng đúng, nhưng số khách tháng cao hơn thực tế gần 60%. Dashboard được 60 người dùng, nên không muốn mọi query số khách đều quét bảng fact. "
            "Bạn thiết kế lại thế nào?"
        ),
        "hints": [
            vi("Doanh thu và số khách khác nhau ở tính chất cộng dồn thế nào?"),
            vi("Pre-aggregation theo ngày trả lời được câu hỏi số khách theo tháng không?"),
            vi("Có thể có nhiều pre-aggregation ở nhiều mức không?"),
        ],
        "options": [
            opt(
                "Bỏ pre-aggregation, mọi query đọc bảng fact.",
                "Đúng, nhưng mất tốc độ cho cả doanh thu, vốn đang đúng.",
            ),
            opt(
                "Giữ nguyên, ghi chú trên dashboard rằng số khách tháng là xấp xỉ.",
                "Sai 60% không phải xấp xỉ. Người dùng sẽ ra quyết định trên số sai.",
            ),
            opt(
                "Giữ pre-aggregation ngày cho `revenue`; thêm pre-aggregation riêng ở mức tháng × kênh với `buyers` tính bằng `COUNT(DISTINCT)` từ dữ liệu chi tiết; đánh dấu `buyers` là không cộng được để không bao giờ được cộng từ mức ngày.",
                "Doanh thu cộng được nên dùng mức ngày cho mọi mức trên. Số khách phải đếm lại ở đúng mức, nên cần pre-aggregation riêng ở mức tháng, và semantic layer không được phép cộng nó từ mức ngày.",
            ),
            opt(
                "Chia số khách tháng cho 1,6 để bù.",
                "Tỷ lệ trùng thay đổi theo tháng và theo kênh. Hệ số cố định sẽ sai theo cách khác.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Pre-aggregation theo ngày trả lời đúng mọi mức trên cho chỉ số cộng được như doanh thu. Số khách khác nhau thì không cộng được, nên phải đếm lại ở đúng mức được hỏi. "
            "Cube gọi cơ chế chọn pre-aggregation phù hợp là aggregate awareness: có pre-aggregation ở mức tháng thì query theo tháng sẽ dùng nó."
        ),
        "tradeoff": vi("Thêm một pre-aggregation phải refresh và lưu trữ. Mỗi mức mới (tuần, quý) cho số khách lại cần một pre-aggregation riêng."),
        "changes_when": vi("Nếu chấp nhận số gần đúng, có thể lưu cấu trúc đếm xấp xỉ gộp được ở mức ngày, và phải ghi rõ đó là xấp xỉ."),
        "follow_up": vi("Số khách theo tuần cũng đang được hỏi. Bạn có tạo thêm pre-aggregation theo tuần không, dựa vào đâu?"),
        "spoken": vi(
            "Doanh thu cộng được nên pre-aggregation ngày phục vụ đúng mọi mức. "
            "Số khách khác nhau thì không cộng được, nên em thêm pre-aggregation riêng ở mức tháng với COUNT DISTINCT từ dữ liệu chi tiết, "
            "và đánh dấu buyers là không cộng được để semantic layer không cộng nó từ mức ngày."
        ),
    },
    {
        "id": "sys-sv-multi-numbers-differ",
        "title": vi("Vì sao hai dashboard lệch số"),
        "kind": "multi",
        "node": G,
        "level": M,
        "skill": "diagnosis",
        "minutes": 5,
        "objective": vi("Nhận ra các nguyên nhân làm cùng một chỉ số lệch nhau giữa các nơi."),
        "tags": ["topic:metrics", "topic:semantic-layer", "topic:cache"],
        "prompt": vi(
            "Dashboard A và dashboard B cùng hiện \"doanh thu tháng 3\" nhưng lệch nhau. Những nguyên nhân nào dưới đây **có thể** làm hai con số lệch? Chọn tất cả đáp án đúng."
        ),
        "hints": [
            vi("Với mỗi nguyên nhân, hỏi: nó làm hai nơi tính khác nhau, hay đọc dữ liệu ở hai thời điểm khác nhau?"),
            vi("Có lựa chọn chỉ là khác về giao diện."),
        ],
        "options": [
            opt(
                "A cắt theo `order_date`, B cắt theo `delivered_date`.",
                "Đúng: đơn đặt cuối tháng 3 giao đầu tháng 4 nằm ở hai tháng khác nhau.",
            ),
            opt(
                "A ở chế độ Import refresh lúc 6 giờ sáng, B query trực tiếp kho.",
                "Đúng: A thiếu dữ liệu từ sau 6 giờ sáng.",
            ),
            opt(
                "A dùng biểu đồ cột, B dùng biểu đồ đường.",
                "Không: kiểu biểu đồ không đổi con số.",
            ),
            opt(
                "A tính tỷ lệ hoàn bằng trung bình tỷ lệ ngày rồi trừ, B trừ tổng tiền hoàn.",
                "Đúng: trung bình tỷ lệ cho mỗi ngày nặng như nhau, ra số khác.",
            ),
            opt(
                "A và B cùng đọc chỉ số `revenue` từ semantic layer, cùng cách cắt, cùng thời điểm.",
                "Không: cùng định nghĩa, cùng ngày, cùng thời điểm thì phải ra cùng số.",
            ),
        ],
        "correct": [0, 1, 3],
        "explain": vi(
            "Ba nguồn lệch phổ biến: cắt theo ngày khác nhau, đọc dữ liệu ở thời điểm khác nhau vì cache hay refresh, và công thức tổng hợp khác nhau. "
            "Semantic layer giải quyết phần công thức, nhưng vẫn cần thống nhất ngày cắt và cho người xem biết số được cập nhật tới lúc nào."
        ),
        "tradeoff": vi("Hiện \"cập nhật lúc\" và ghi rõ ngày cắt trên mọi dashboard tốn thêm chỗ, nhưng tiết kiệm nhiều cuộc họp."),
        "pitfalls": [
            vi("Nghĩ rằng có semantic layer thì mọi số đều khớp. Ngày cắt và độ mới vẫn có thể khác nhau."),
        ],
    },
    {
        "id": "sys-sv-case-growing-shop",
        "title": vi("Lớp serving cho cửa hàng đang tăng trưởng"),
        "kind": "case",
        "node": G,
        "level": S,
        "skill": "tradeoff",
        "minutes": 15,
        "objective": vi(
            "Thiết kế lớp serving: nơi đặt định nghĩa, cách tính tỷ lệ và số khách, chế độ BI, reverse ETL an toàn và cache đúng chỗ."
        ),
        "tags": ["topic:semantic-layer", "topic:metrics", "topic:bi", "topic:reverse-etl", "topic:cache"],
        "prompt": vi(
            """
**Thiết kế lớp serving cho cửa hàng đồ gia dụng.** Kho phân tích đã có star schema ở mảng Modeling. Ba nhóm cần dữ liệu:
ban giám đốc và tài chính xem báo cáo, đội vận hành theo dõi đơn trong ngày, và team chăm sóc khách hàng cần phân khúc khách trong CRM.
Trả lời từng quyết định như khi đứng trước người phỏng vấn.
"""
        ),
        "hints": [
            vi("Mỗi nhóm cần độ mới và độ chính xác khác nhau."),
            vi("Đọc kỹ yêu cầu về tỷ lệ, số khách và CRM."),
        ],
        "requirements": [
            [vi("Người dùng"), vi("Khoảng 60 người xem dashboard mỗi ngày, dùng Power BI và Superset")],
            [vi("Chỉ số"), vi("Doanh thu, tỷ lệ chuyển đổi, số khách mua; theo ngày, tháng, kênh")],
            [vi("Độ mới"), vi("Báo cáo: theo ngày. Vận hành: đơn hôm nay, trễ tối đa 15 phút")],
            [vi("CRM"), vi("Phân khúc \"khách VIP\" khoảng 8.000 người, cập nhật mỗi ngày")],
            [vi("Chi phí"), vi("Hóa đơn kho không được tăng quá 20%")],
            [vi("Lịch sử"), vi("Từng có tháng ba công cụ báo ba con số doanh thu")],
        ],
        "steps": [
            {
                "kind": "single",
                "criterion": vi("Nơi đặt định nghĩa"),
                "points": 20,
                "prompt": vi("Định nghĩa doanh thu, tỷ lệ chuyển đổi và số khách đặt ở đâu?"),
                "options": [
                    opt(
                        "Trong từng dashboard, người làm báo cáo tự định nghĩa.",
                        "Đúng là nguyên nhân của ba con số doanh thu.",
                    ),
                    opt(
                        "Trong một wiki mô tả công thức.",
                        "Wiki không ngăn được công thức trong công cụ lệch khỏi mô tả.",
                    ),
                    opt(
                        "Trong semantic layer, mỗi chỉ số ghi rõ bảng, grain, ngày cắt, gồm và không gồm gì, và người sở hữu; cả hai BI tool đọc từ đó.",
                        "Một định nghĩa ở một chỗ, được review như code, mọi công cụ nhận cùng một con số.",
                    ),
                    opt(
                        "Trong notebook của data team, gửi kết quả qua email.",
                        "Không phục vụ được 60 người xem và cắt theo nhiều cách.",
                    ),
                ],
                "correct": [2],
            },
            {
                "kind": "multi",
                "criterion": vi("Định nghĩa đúng cho mọi mức"),
                "points": 20,
                "prompt": vi("Những định nghĩa nào đúng khi xem theo tháng? Chọn tất cả."),
                "options": [
                    opt("Tỷ lệ chuyển đổi = tổng đơn chia tổng phiên ở mức đang xem.", "Ratio với tử và mẫu riêng."),
                    opt("Tỷ lệ chuyển đổi tháng = trung bình tỷ lệ các ngày.", "Cho mỗi ngày nặng như nhau, sai."),
                    opt("Số khách tháng = COUNT(DISTINCT customer_id) tính lại ở mức tháng.", "Đếm khác nhau không cộng được."),
                    opt("Số khách tháng = tổng số khách các ngày.", "Đếm trùng khách mua nhiều ngày."),
                    opt("Doanh thu tháng = tổng doanh thu các ngày.", "Doanh thu cộng được."),
                ],
                "correct": [0, 2, 4],
            },
            {
                "kind": "single",
                "criterion": vi("Chế độ BI cho vận hành"),
                "points": 15,
                "prompt": vi("Đội vận hành cần đơn hôm nay, trễ tối đa 15 phút, trong khi chi phí kho không được tăng quá 20%. Bạn làm thế nào?"),
                "options": [
                    opt(
                        "Chuyển mọi dashboard sang query trực tiếp trên bảng fact.",
                        "Mọi lần mở của 60 người đều quét bảng fact, chi phí tăng mạnh.",
                    ),
                    opt(
                        "Phần lịch sử dùng Import; biểu đồ \"hôm nay\" query trực tiếp một bảng nhỏ chỉ có đơn trong ngày, cập nhật mỗi 15 phút.",
                        "Đáp ứng 15 phút cho đúng phần cần, phần còn lại chỉ tốn tiền lúc refresh.",
                    ),
                    opt(
                        "Import, refresh 48 lần mỗi ngày cho cả dashboard.",
                        "48 lần là mỗi 30 phút, chưa đạt 15 phút, và mỗi lần refresh nạp lại cả lịch sử.",
                    ),
                    opt(
                        "Bảo đội vận hành xem trong hệ thống bán hàng.",
                        "Có thể dùng tạm, nhưng không trả lời được nhu cầu tổng hợp theo kênh của họ.",
                    ),
                ],
                "correct": [1],
            },
            {
                "kind": "single",
                "criterion": vi("Reverse ETL an toàn"),
                "points": 25,
                "prompt": vi("Phân khúc VIP được đẩy vào CRM mỗi ngày. Bạn thiết kế sync thế nào?"),
                "options": [
                    opt(
                        "Insert toàn bộ 8.000 khách mỗi ngày.",
                        "Tạo bản trùng, và tốn lượt gọi API.",
                    ),
                    opt(
                        "Upsert theo `customer_id`, chỉ gửi thay đổi kể cả gỡ khách không còn VIP, sync chạy sau dbt, và có test chặn sync nếu số dòng giảm bất thường.",
                        "Chạy lại không trùng, ít lượt gọi API, phân khúc luôn đúng, và lỗi ở kho không lan tới CRM.",
                    ),
                    opt(
                        "Chỉ thêm và cập nhật, không bao giờ gỡ.",
                        "Khách không còn VIP vẫn nhận ưu đãi VIP.",
                    ),
                    opt(
                        "Xuất CSV mỗi ngày cho team CSKH tải lên.",
                        "Làm tay, dễ quên và dễ tải trùng.",
                    ),
                ],
                "correct": [1],
            },
            {
                "kind": "single",
                "criterion": vi("Cache cho báo cáo"),
                "points": 20,
                "prompt": vi("Dashboard báo cáo của 60 người quét bảng fact mỗi lần mở. Bạn làm gì?"),
                "options": [
                    opt(
                        "Pre-aggregation ở semantic layer: mức ngày × kênh cho doanh thu, tử và mẫu của tỷ lệ chuyển đổi; mức tháng riêng cho số khách; refresh sau khi pipeline chạy xong.",
                        "Chỉ số cộng được dùng mức ngày cho mọi mức trên. Số khách có pre-aggregation riêng ở đúng mức. Refresh theo pipeline nên không bị lệch.",
                    ),
                    opt(
                        "Một pre-aggregation ngày × kênh cho cả ba chỉ số, kể cả số khách và tỷ lệ đã tính sẵn.",
                        "Số khách tháng và tỷ lệ tháng sẽ sai khi cộng hay lấy trung bình từ mức ngày.",
                    ),
                    opt(
                        "Tăng kích thước kho.",
                        "Không đạt yêu cầu chi phí.",
                    ),
                    opt(
                        "Không làm gì, result cache của kho sẽ lo.",
                        "Chỉ giúp khi câu query y hệt và dữ liệu không đổi. Người dùng lọc theo nhiều cách khác nhau.",
                    ),
                ],
                "correct": [0],
            },
        ],
        "explain": vi(
            "Định nghĩa nằm ở semantic layer, đầy đủ và có chủ. Tỷ lệ là tổng tử chia tổng mẫu, số khách đếm lại ở mỗi mức. "
            "BI tách phần cần mới khỏi phần lịch sử. Reverse ETL dùng khóa, upsert, gỡ dòng bị bỏ và có test chặn trước sync. "
            "Pre-aggregation theo đúng tính chất cộng dồn của từng chỉ số, refresh theo pipeline."
        ),
        "tradeoff": vi(
            "Semantic layer, pre-aggregation và reverse ETL là ba thứ phải vận hành thêm. Với cửa hàng nhỏ hơn, một BI tool và vài bảng tổng hợp có định nghĩa rõ có thể đủ."
        ),
        "pitfalls": [
            vi("Cộng số khách hay lấy trung bình tỷ lệ từ pre-aggregation theo ngày."),
            vi("Sync reverse ETL chạy ngay sau dbt mà không kiểm tra dữ liệu."),
        ],
    },
]

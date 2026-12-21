"""System Design content (spec 067): Modeling."""

from system_content import J, M, S, bilingual, opt, vi

G = "area:modeling"


def P(slug: str) -> str:
    return f"{G}/{slug}"


NODES = [
    {
        "id": G,
        "kind": "group",
        "title": vi("Modeling"),
        "summary": bilingual(
            "Thiết kế cơ sở dữ liệu cho ứng dụng hoặc kho dữ liệu. Quyết định này ảnh hưởng tới tốc độ, dung lượng lưu trữ và khả năng mở rộng.",
            "Database design for applications or data warehouses. This determines speed, storage, and scalability."
        ),
        "reading": bilingual(
            """Thiết kế bảng sai thì mọi thứ bị ảnh hưởng. Truy vấn chạy chậm. Dữ liệu không nhất quán. Báo cáo sai.

Modeling là về **lựa chọn giữa normalize hay denormalize**. Hệ thống OLTP (xử lý giao dịch thời gian thực) và OLAP (phân tích) yêu cầu cách thiết kế khác nhau. OLTP phải sạch sẽ để update nhanh. OLAP phải denormalize để query nhanh.

Với OLTP, bạn dùng **normalization**: tách bảng ra để tránh lặp lại dữ liệu. Nhưng khi query, bạn phải join nhiều bảng. Với OLAP, bạn làm ngược lại: **star schema**, denormalize để một query hit ít bảng hơn.

Trong data warehouse, bạn chọn **grain** (mức chi tiết của một dòng) trước khi thiết kế. Mỗi dòng trong bảng fact là sự kiện gì? Một đơn hàng? Một dòng trong đơn hàng? Mỗi dòng mỗi ngày? Grain sai thì không join được chiều, hoặc dữ liệu bị trùng lặp.

Cuối cùng, **dữ liệu thay đổi theo thời gian**. Khách hàng chuyển tỉnh. Sản phẩm thay đổi giá. Bạn chọn ghi đè (nhanh, mất lịch sử) hay tạo bản cũ (giữ lịch sử, chậm hơn)? Đó là SCD.

Các chủ đề sau giải thích từng quyết định và cách sai lầm ảnh hưởng tới báo cáo.""",
            """Wrong table design breaks everything. Queries run slow. Data gets inconsistent. Reports become wrong.

Modeling is about **choosing between normalize and denormalize**. OLTP systems (live transaction processing) and OLAP systems (analytics) need different designs. OLTP must be clean for fast updates. OLAP must denormalize for fast queries.

With OLTP, you use **normalization**: split tables to avoid repeating data. But queries need many joins. With OLAP, you do the opposite: **star schema**, denormalize so one query hits fewer tables.

In a data warehouse, you pick **grain** (the level of detail in one row) before designing. What is each row in the fact table? One order? One line item? One line per day? Wrong grain means you can't join dimensions, or data duplicates.

Finally, **data changes over time**. Customers move. Products change price. Do you overwrite the old value (fast, lose history) or keep old records (preserve history, slower)? That is SCD.

The topics below explain each decision and show what happens when you get it wrong."""
        ),
        "subgroups": [
            {"label": bilingual("Nền móng", "Foundations"), "items": ["normalization", "oltp-olap"]},
            {"label": bilingual("Thiết kế chiều", "Dimensional Design"), "items": ["star-schema", "fact-dimension", "grain"]},
            {"label": bilingual("Dữ liệu thay đổi", "Temporal Data"), "items": ["scd"]},
        ],
        "sources": [
            {"title": "Red Gate: Database Normalization", "url": "https://www.red-gate.com/blog/normalization-1nf-2nf-3nf/", "note": "Normalization rules and examples"},
            {"title": "Oracle: Data Warehouse Logical Design", "url": "https://docs.oracle.com/en/database/oracle/oracle-database/21/dwhsg/data-warehouse-logical-design.html", "note": "Star schema and dimensional modeling"},
            {"title": "Microsoft Learn: Dimensional Modeling", "url": "https://learn.microsoft.com/en-us/training/modules/design-multidimensional-schema-to-optimize-analytical-workloads/2-design-star-schema", "note": "Fact and dimension tables"},
            {"title": "Kimball Group: Fact Tables", "url": "https://www.kimballgroup.com/2008/11/fact-tables/", "note": "Grain definition and design"},
            {"title": "Microsoft Learn: SCD", "url": "https://learn.microsoft.com/en-gb/training/modules/design-dimensional-models-fabric/5-implement-slowly-changing-dimensions", "note": "Slowly changing dimensions"},
            {"title": "IBM: OLAP vs OLTP", "url": "https://www.ibm.com/think/topics/olap-vs-oltp", "note": "Transaction vs analytical workloads"},
        ],
    },
    {
        "id": P("normalization"),
        "kind": "pattern",
        "group": G,
        "title": vi("Normalization"),
        "summary": bilingual(
            "Chia bảng ra để tránh lặp dữ liệu và bất nhất.",
            "Split tables to avoid duplicate data and inconsistency."
        ),
        "reading": bilingual(
            """Giả sử bảng orders chứa đầy đủ: order_id, customer_id, customer_name, customer_city, order_date, total. Bạn insert 100 đơn hàng của khách hàng A. Khách A chuyển từ Hà Nội vào Sài Gòn. Bạn update một dòng thành customer_city = 'Ho Chi Minh'. Nhưng 99 dòng còn lại vẫn ghi 'Ha Noi'. Dữ liệu bây giờ mâu thuẫn.

Normalization giải quyết bằng cách tách bảng:
- Bảng customers: customer_id, customer_name, customer_city.
- Bảng orders: order_id, customer_id, order_date, total.

Khi khách A chuyển tỉnh, bạn chỉ update một dòng trong customers. Mọi đơn hàng của A ngay lập tức lấy city mới qua join. Dữ liệu nhất quán.

Normalization có ba cấp: 1NF, 2NF, 3NF.

**1NF (First Normal Form):** Mỗi cột chỉ chứa một giá trị (atomic). Không được lưu danh sách hoặc JSON trong một cột. Nếu bảng orders có cột items = ['item1', 'item2'], đó không phải 1NF. Bạn phải tách thành bảng order_items riêng: order_id, item_id, quantity.

**2NF (Second Normal Form):** Bảng phải ở 1NF trước. Rồi, nếu có composite key (khóa nhiều cột), các cột không phải khóa phải phụ thuộc vào **toàn bộ** khóa, không chỉ một phần. Ví dụ: bảng enrollment có key = (student_id, course_id). Cột course_name phụ thuộc vào course_id, không phụ thuộc vào student_id. Vậy bạn tách: courses (course_id, course_name) và enrollments (student_id, course_id).

**3NF (Third Normal Form):** Bảng ở 2NF. Và các cột không phải khóa không được phụ thuộc lẫn nhau. Ví dụ: bảng orders có order_id, customer_id, customer_name, customer_city. Cột customer_city phụ thuộc vào customer_id, và customer_id phụ thuộc vào order_id. Nhưng customer_city cũng phụ thuộc vào customer_name một cách gián tiếp. Bạn tách: customers (customer_id, customer_name, customer_city) và orders (order_id, customer_id).

Hầu hết hệ thống OLTP ở 3NF. Lợi ích: lưu trữ nhỏ gọn, update nhất quán, không lặp. Nhược điểm: query cần join nhiều bảng, chậm hơn.

**Ví dụ sai:** Một engineer thiết kế bảng users (user_id, name, age, city, country). Thực tế city và country phụ thuộc lẫn nhau (một country có nhiều city). Nó không 3NF. Nếu user thay đổi city từ 'Hanoi' thành 'Da Nang', country vẫn 'Vietnam', không sao. Nhưng nếu user nhập sai country = 'Thailand' khi city = 'Hanoi', dữ liệu mâu thuẫn, và bạn không có cách phát hiện lỗi này từ constraint. Normalize thành cities (city_id, city_name, country_id), users (user_id, name, age, city_id) khiến dữ liệu rõ ràng và khó nhập sai.

**Trade-off và khi nào chọn cách khác:** Normalization làm join phức tạp. Nếu bảng users join 5 bảng khác mỗi lần truy vấn, nó chậm. Giải pháp: denormalize một ít (tạo bảng user_summary chứa cột thường dùng) hoặc cache kết quả. Nhưng với OLTP nơi data thay đổi liên tục, denormalize dễ dẫn tới lỗi.

**Phỏng vấn hay hỏi gì:** "Tại sao normalization quan trọng?" (Vì nó tránh lặp dữ liệu, tránh anomaly, dễ update). "Sao bạn không normalize tất cả?" (Vì join chậm, tradeoff giữa tính nhất quán và hiệu năng). "Table này có phải 3NF không?" (Hỏi xem có cột phụ thuộc lẫn nhau không).""",
            """Suppose an orders table has: order_id, customer_id, customer_name, customer_city, order_date, total. You insert 100 orders from customer A. Customer A moves from Hanoi to Ho Chi Minh City. You update one row to customer_city = 'Ho Chi Minh'. But 99 other rows still say 'Hanoi'. Data is now inconsistent.

Normalization fixes this by splitting tables:
- customers: customer_id, customer_name, customer_city.
- orders: order_id, customer_id, order_date, total.

When customer A moves, you update one row in customers. All of A's orders instantly see the new city via join. Data stays consistent.

Normalization has three levels: 1NF, 2NF, 3NF.

**1NF (First Normal Form):** Each column holds one value (atomic). No lists or JSON in a column. If orders has items = ['item1', 'item2'], it is not 1NF. You split into order_items: order_id, item_id, quantity.

**2NF (Second Normal Form):** Table is 1NF first. If there is a composite key (multiple columns), non-key columns must depend on the **whole** key, not part of it. Example: enrollment has key = (student_id, course_id). Column course_name depends on course_id, not on student_id. So you split: courses (course_id, course_name) and enrollments (student_id, course_id).

**3NF (Third Normal Form):** Table is 2NF. And non-key columns do not depend on each other. Example: orders has order_id, customer_id, customer_name, customer_city. customer_city depends on customer_id, and customer_id depends on order_id. But customer_city also depends on customer_name indirectly. You split: customers (customer_id, customer_name, customer_city) and orders (order_id, customer_id).

Most OLTP systems are 3NF. Benefit: compact storage, consistent updates, no duplication. Downside: queries need many joins, slower.

**Wrong example:** An engineer designs users (user_id, name, age, city, country). Actually city and country depend on each other (one country has many cities). It is not 3NF. If a user changes city from 'Hanoi' to 'Da Nang', country stays 'Vietnam', no problem. But if a user enters wrong country = 'Thailand' with city = 'Hanoi', data is inconsistent. You cannot detect this error from constraints. Normalize into cities (city_id, city_name, country_id), users (user_id, name, age, city_id) makes data clear and hard to get wrong.

**Trade-off and when to choose differently:** Normalization makes joins complex. If users joins 5 tables per query, it is slow. Solution: denormalize a bit (create user_summary with common columns) or cache results. But with OLTP where data changes constantly, denormalize risks inconsistency.

**What interviews ask:** "Why is normalization important?" (Avoid duplicate data, avoid anomalies, easy to update). "Why not normalize everything?" (Joins are slow, tradeoff between consistency and speed). "Is this table 3NF?" (Check if columns depend on each other)."""
        ),
        "sources": [
            {"title": "Red Gate: Normalization", "url": "https://www.red-gate.com/blog/normalization-1nf-2nf-3nf/", "note": "Rules and examples for each normal form"},
            {"title": "freeCodeCamp: Database Normalization", "url": "https://www.freecodecamp.org/news/database-normalization-1nf-2nf-3nf-table-examples/", "note": "Detailed examples and table designs"},
            {"title": "DataCamp: Normalization in SQL", "url": "https://www.datacamp.com/tutorial/normalization-in-sql", "note": "SQL examples of normalized vs denormalized"}
        ],
    },
    {
        "id": P("oltp-olap"),
        "kind": "pattern",
        "group": G,
        "title": vi("OLTP vs OLAP"),
        "summary": bilingual(
            "Hệ thống xử lý giao dịch (OLTP) và hệ thống phân tích (OLAP) yêu cầu thiết kế khác nhau.",
            "Transaction systems (OLTP) and analytics systems (OLAP) need different designs."
        ),
        "reading": bilingual(
            """OLTP là hệ thống xử lý giao dịch thời gian thực. Khi khách hàng mua hàng, hệ thống phải update ngay: trừ tiền, cập nhật số lượng tồn kho, ghi bản ghi vào lịch sử. Mỗi câu SQL phải trả lời nhanh (vài millisecond). Dữ liệu phải nhất quán (không được mất tiền hoặc tính dư hàng sai). Hệ thống phải xử lý nhiều người dùng cùng lúc mà không lock nhau.

OLAP là hệ thống phân tích dữ liệu tích lũy. Nhân viên kinh doanh muốn biết: tháng này bán bao nhiêu? Doanh thu theo khu vực như thế nào? Tốc độ bán sản phẩm X so với Y? Mỗi câu query quét triệu dòng, có thể mất phút hoặc giờ để xong. Dữ liệu không thay đổi thường xuyên (cập nhật một lần mỗi đêm). Không cần lo xung đột update, chỉ cần đọc nhanh.

**Thiết kế khác nhau:**

OLTP dùng **normalization**. Bảng nhỏ, tách ra. Nếu khách hàng thay đổi thành phố, bạn update một dòng trong bảng customers, thành xong. Tất cả đơn hàng của người đó ngay lập tức thấy thành phố mới. Nhưng để lấy báo cáo "doanh thu theo thành phố", phải join 10 bảng, chậm.

OLAP dùng **denormalization** (thường trong star schema). Bảng lớn, chứa hết dữ liệu cần thiết. Một bảng fact chứa luôn order_id, customer_name, customer_city, order_date, amount. Query không cần join, nhanh. Nhưng khi khách A chuyển tỉnh, bạn phải update **mọi dòng** của A (nếu dùng kiểu SCD type 1) hoặc insert dòng mới (kiểu SCD type 2).

**Tốc độ:**

OLTP: response time millisecond. Một query trên một dòng hoặc vài dòng.

OLAP: response time phút hoặc giờ. Một query quét triệu dòng.

**Lịch sử dữ liệu:**

OLTP: lưu chỉ trạng thái hiện tại. Khách hàng vừa mua lần thứ 100, bảng orders chỉ ghi lần mua đó.

OLAP: lưu lịch sử đầy đủ. Người dùng muốn so sánh tháng này với tháng trước, năm nay với năm ngoái.

**Thực tế công ty:**

Hầu hết công ty chạy cả OLTP và OLAP. OLTP là ứng dụng khách hàng nhìn thấy (website, app). OLAP là kho dữ liệu (data warehouse) chạy ETL mỗi đêm, nhân viên kinh doanh dùng để báo cáo. Data chảy từ OLTP vào OLAP: đơn hàng bạn tạo hôm nay xuất hiện trong báo cáo ngày mai.

**Phỏng vấn hay hỏi gì:** "Tại sao bạn không dùng star schema cho OLTP?" (Vì denormalize chậm để update, dữ liệu dễ bị mâu thuẫn). "OLAP cần latency bao lâu?" (Phút hoặc giờ, không phải millisecond).""",
            """OLTP is online transaction processing. When a customer buys, the system must update instantly: charge money, update inventory, record history. Each SQL must answer fast (milliseconds). Data must be consistent (no lost money or wrong counts). Many users work at once without blocking each other.

OLAP is analytics. A business analyst wants to know: how much did we sell this month? Revenue by region? Product X sales vs Y? Each query scans millions of rows, may take minutes or hours. Data does not change often (updated once a night). No conflict concerns, just read speed.

**Different designs:**

OLTP uses **normalization**. Small tables, split up. If customer moves, you update one row in customers, done. All that customer's orders instantly see the new city. But to get "revenue by city", you join 10 tables, slow.

OLAP uses **denormalization** (usually star schema). Large tables, with all needed data. One fact table holds order_id, customer_name, customer_city, order_date, amount. Query needs no joins, fast. But when customer A moves, you update **every** row of A (SCD type 1) or insert new rows (SCD type 2).

**Speed:**

OLTP: millisecond response. One query touches one or few rows.

OLAP: minutes or hours response. One query scans millions of rows.

**Data history:**

OLTP: store only current state. Customer just bought the 100th time, orders table records that one purchase.

OLAP: store full history. Users want to compare this month to last, this year to last.

**Real company:**

Most companies run both. OLTP is the app customers see (website, app). OLAP is the data warehouse, ETL runs each night, business people use it for reports. Data flows from OLTP to OLAP: an order you create today appears in tomorrow's report.

**What interviews ask:** "Why not use star schema for OLTP?" (Denormalize is slow to update, data easily conflicts). "What latency does OLAP need?" (Minutes or hours, not milliseconds)."""
        ),
        "sources": [
            {"title": "IBM: OLAP vs OLTP", "url": "https://www.ibm.com/think/topics/olap-vs-oltp", "note": "Core differences and use cases"},
            {"title": "AWS: OLAP vs OLTP", "url": "https://aws.amazon.com/compare/the-difference-between-olap-and-oltp/", "note": "Design implications and trade-offs"},
            {"title": "Databricks: OLTP vs OLAP", "url": "https://databricks.com/blog/oltp-vs-olap-choosing-between-transactional-and-analytical-databases", "note": "When to choose each type"}
        ],
    },
    {
        "id": P("star-schema"),
        "kind": "pattern",
        "group": G,
        "title": vi("Star Schema"),
        "summary": bilingual(
            "Thiết kế kho dữ liệu: một bảng fact ở giữa, bảng dimension xung quanh. Nhanh để query, dễ hiểu.",
            "Data warehouse design: one fact table in center, dimension tables around. Fast to query, easy to understand."
        ),
        "reading": bilingual(
            """Star schema là cách phổ biến nhất để thiết kế kho dữ liệu (data warehouse). Nó có một bảng fact ở giữa, chứa các sự kiện (ví dụ: bán hàng), và nhiều bảng dimension xung quanh, mỗi bảng mô tả một khía cạnh (ví dụ: khách hàng, sản phẩm, ngày).

**Cấu trúc:**

Bảng fact chứa chủ yếu:
- Khóa ngoài (foreign keys) trỏ tới các dimension.
- Giá trị (measures): tiền, số lượng, lợi nhuận.

Bảng dimension chứa:
- Khóa chính (dimension key).
- Các thuộc tính mô tả (dimension attributes).

Ví dụ:

Bảng **fact_sales**: order_id, customer_id, product_id, date_id, amount, quantity.
Bảng **dim_customer**: customer_id, customer_name, city, country.
Bảng **dim_product**: product_id, product_name, category, price.
Bảng **dim_date**: date_id, date, month, year, quarter.

Query: "Doanh thu theo tháng":
```sql
SELECT d.month, SUM(f.amount)
FROM fact_sales f
JOIN dim_date d ON f.date_id = d.date_id
GROUP BY d.month
```

Chỉ join 2 bảng. Nhanh.

**Tại sao nhanh:**

Dimension thường nhỏ và denormalize. Tất cả dữ liệu khách hàng (tên, địa chỉ, loại) ở một bảng, không tách ra. Fact có thể rất lớn (miliônhàng), nhưng các join là simple equality trên key. Database có thể cache dimension hoặc broadcast nó để tất cả worker có, không cần shuffle.

**Snowflake schema (mở rộng của star):**

Nếu dimension quá lớn, bạn có thể normalize nó. Ví dụ, dimension customer có city, country. Bạn tách: dim_location (location_id, city, country), dim_customer (customer_id, name, location_id). Bây giờ query phải join fact → dim_customer → dim_location. Thêm join = chậm hơn. Nhưng dimension nhỏ hơn, lưu trữ gọn hơn. Đó là **snowflake schema**. Hầu hết công ty chọn star vì nó nhanh hơn, trừ khi dimension quá lớn.

**Ví dụ sai:**

Một engineer thiết kế: fact chỉ chứa order_id, customer_id. Tất cả khác tô vào dimension. Bây giờ dimension có 500 cột. Query muốn lấy doanh số bán sản phẩm phải join 50 bảng. Thực tế, nếu bạn dùng một điều kiện (ví dụ filter category = 'Electronics'), join vẫn phải chạy hết. Star schema không phải về số bảng, mà về cách tổ chức để query chỉ touch những bảng cần thiết.

**Trade-off:**

Lợi ích: query nhanh, dễ viết, tool (Tableau, Power BI) support tốt.

Nhược điểm: dimension denormalize = dung lượng lớn. Nếu khách A chuyển tỉnh, phải update nhiều dòng (hoặc insert mới nếu dùng SCD type 2).

**Phỏng vấn hay hỏi gì:** "Tại sao dùng star schema?" (Query nhanh hơn normalization). "Khác gì star vs snowflake?" (Snowflake normalize dimension, join nhiều hơn, chậm hơn nhưng lưu trữ gọn).""",
            """Star schema is the most common way to design a data warehouse. It has one fact table in the center (business events) and many dimension tables around (who, what, where, when).

**Structure:**

Fact table holds mostly:
- Foreign keys pointing to dimensions.
- Measures: money, count, profit.

Dimension table holds:
- Dimension key (primary key).
- Attributes (descriptions).

Example:

**fact_sales**: order_id, customer_id, product_id, date_id, amount, quantity.
**dim_customer**: customer_id, customer_name, city, country.
**dim_product**: product_id, product_name, category, price.
**dim_date**: date_id, date, month, year, quarter.

Query: "Revenue by month":
```sql
SELECT d.month, SUM(f.amount)
FROM fact_sales f
JOIN dim_date d ON f.date_id = d.date_id
GROUP BY d.month
```

Only 2 table joins. Fast.

**Why fast:**

Dimensions are usually small and denormalized. All customer data (name, address, type) in one table, not split. Fact can be huge (millions of rows), but joins are simple equality on key. Database can cache dimension or broadcast it so all workers have it, no shuffle needed.

**Snowflake schema (extension of star):**

If dimension is too big, you can normalize it. Example: dim_customer has city, country. Split: dim_location (location_id, city, country), dim_customer (customer_id, name, location_id). Now query joins fact → dim_customer → dim_location. More joins = slower. But dimensions smaller, storage tighter. That is **snowflake schema**. Most companies pick star for speed, unless dimension is huge.

**Wrong example:**

An engineer designs fact with only order_id, customer_id. Everything else goes to dimension. Now dimension has 500 columns. A query to get product sales needs 50 joins. Actually, if you use a filter (like category = 'Electronics'), all those joins still run. Star schema is not about table count, but about organizing so queries touch only what they need.

**Trade-off:**

Benefit: fast queries, easy to write, tools (Tableau, Power BI) support it well.

Downside: denormalized dimensions = large storage. If customer A moves, you update many rows (or insert new if using SCD type 2).

**What interviews ask:** "Why use star schema?" (Queries faster than normalization). "Difference between star and snowflake?" (Snowflake normalizes dimensions, more joins, slower but tighter storage)."""
        ),
        "sources": [
            {"title": "Wikipedia: Star Schema", "url": "https://www.wikipedia.org/wiki/Star_schema", "note": "Definition and structure"},
            {"title": "Oracle: Data Warehouse Logical Design", "url": "https://docs.oracle.com/en/database/oracle/oracle-database/21/dwhsg/data-warehouse-logical-design.html", "note": "Star schema in practice"},
            {"title": "Snowflake: Star Schema", "url": "https://snowflake.com/en/fundamentals/star-schema/", "note": "Modern implementation and trade-offs"}
        ],
    },
    {
        "id": P("fact-dimension"),
        "kind": "pattern",
        "group": G,
        "title": vi("Fact & Dimension Tables"),
        "summary": bilingual(
            "Hai loại bảng chính trong star schema: bảng fact chứa sự kiện, bảng dimension chứa ngữ cảnh.",
            "Two main table types in star schema: fact holds events, dimension holds context."
        ),
        "reading": bilingual(
            """Trong star schema, bảng fact và bảng dimension có vai trò khác nhau.

**Bảng fact (Fact table):**

Fact chứa các sự kiện đo được của quá trình kinh doanh. Ví dụ:
- Bán hàng: mỗi dòng là một giao dịch bán.
- Lượt xem: mỗi dòng là một lần người dùng xem sản phẩm.
- Nhấp chuột: mỗi dòng là một người dùng nhấp vào một liên kết.

Fact chứa:
- Foreign keys: trỏ tới dimension (customer_id, product_id, date_id).
- Measures: giá trị đo được (amount, quantity, revenue).
- Có thể không có measure: "factless fact table" ghi mỗi sự kiện xảy ra (ví dụ: student_id, course_id, enrollment_date, không có measure nào).

Thường fact rất lớn (hàng triệu hàng) và chỉ bổ sung (append-only). Mỗi ngày ETL append dữ liệu mới vào.

**Bảng dimension (Dimension table):**

Dimension cung cấp ngữ cảnh cho fact. Ví dụ:
- Khách hàng: tên, địa chỉ, loại khách hàng.
- Sản phẩm: tên, danh mục, giá danh mục, nhà cung cấp.
- Ngày: năm, tháng, quý, ngày trong tuần, có phải lễ không.

Dimension nhỏ hơn fact (hàng chục ngàn, hiếm khi triệu). Thường ít thay đổi, nhưng khi thay đổi có thể cập nhật (nếu SCD type 1) hoặc tạo bản cũ (nếu SCD type 2).

**Ví dụ cụ thể:**

Cửa hàng bán quần áo. Bảng fact_sales:
- order_id, store_id, product_id, date_id, customer_id, quantity, amount.

Bảng dimension:
- **dim_store:** store_id, store_name, city, region, manager.
- **dim_product:** product_id, product_name, category, subcategory, supplier, price.
- **dim_date:** date_id, date, month, quarter, year, is_holiday.
- **dim_customer:** customer_id, customer_name, segment, city, lifetime_value.

Query "Doanh thu theo danh mục sản phẩm mỗi quý":
```sql
SELECT p.category, d.quarter, SUM(f.amount)
FROM fact_sales f
JOIN dim_product p ON f.product_id = p.product_id
JOIN dim_date d ON f.date_id = d.date_id
GROUP BY p.category, d.quarter
```

Fact có triệu dòng, dimension có hàng chục ngàn. Query quét fact, join với dimension để có thông tin. Nhanh vì join nhỏ.

**Conformed dimension:**

Nhiều fact table có thể dùng chung một dimension. Ví dụ, cả fact_sales và fact_inventory đều dùng dim_date, dim_product. Khi bạn update dim_date thêm holiday, cả hai fact đều thấy ngay. Đó là **conformed dimension**, giúp báo cáo nhất quán.

**Ví dụ sai:**

Engineer thiết kế fact_sales với 100 cột: order_id, customer_name, customer_city, product_name, category, ... Mỗi một thứ trong cột. Đó không phải star schema. Nó là **flat table** hoặc **denormalized table**, khó cập nhật. Đúng cách là tách các thuộc tính vào dimension.

**Phỏng vấn hay hỏi gì:** "Fact là gì? Có thể không có measure không?" (Có, factless fact table). "Tại sao cần dimension?" (Cung cấp ngữ cảnh, giúp filter, group, sort). "Conformed dimension là gì?" (Dimension dùng chung bởi nhiều fact).""",
            """In star schema, fact and dimension tables play different roles.

**Fact table:**

Fact holds measurable events of a business process. Examples:
- Sales: each row is one transaction.
- Views: each row is one user viewing a product.
- Clicks: each row is one click on a link.

Fact contains:
- Foreign keys: point to dimensions (customer_id, product_id, date_id).
- Measures: metrics (amount, quantity, revenue).
- Can have no measures: "factless fact table" just records events (student_id, course_id, enrollment_date, no measure).

Usually fact is huge (millions of rows) and append-only. Each day ETL appends new data.

**Dimension table:**

Dimension provides context for fact. Examples:
- Customer: name, address, segment.
- Product: name, category, supplier, list_price.
- Date: year, month, quarter, day_of_week, is_holiday.

Dimension is smaller than fact (tens of thousands, rarely millions). Usually changes slowly, but when it changes can update (SCD type 1) or version (SCD type 2).

**Concrete example:**

Clothing store. fact_sales:
- order_id, store_id, product_id, date_id, customer_id, quantity, amount.

Dimensions:
- **dim_store:** store_id, store_name, city, region, manager.
- **dim_product:** product_id, product_name, category, subcategory, supplier, price.
- **dim_date:** date_id, date, month, quarter, year, is_holiday.
- **dim_customer:** customer_id, customer_name, segment, city, lifetime_value.

Query "Revenue by product category each quarter":
```sql
SELECT p.category, d.quarter, SUM(f.amount)
FROM fact_sales f
JOIN dim_product p ON f.product_id = p.product_id
JOIN dim_date d ON f.date_id = d.date_id
GROUP BY p.category, d.quarter
```

Fact has millions of rows, dimensions have tens of thousands. Query scans fact, joins with dimensions for info. Fast because joins are small.

**Conformed dimension:**

Multiple fact tables can share one dimension. Example: fact_sales and fact_inventory both use dim_date, dim_product. When you update dim_date to add a holiday, both facts see it. That is **conformed dimension**, ensures consistent reporting.

**Wrong example:**

Engineer designs fact_sales with 100 columns: order_id, customer_name, customer_city, product_name, category... everything in columns. That is not star schema. It is a **flat table** or **denormalized table**, hard to update. Right way is to split attributes into dimensions.

**What interviews ask:** "What is fact? Can it have no measures?" (Yes, factless fact table). "Why need dimensions?" (Provide context, enable filter, group, sort). "Conformed dimension?" (Dimension shared by multiple facts)."""
        ),
        "sources": [
            {"title": "Microsoft Learn: Fact Tables", "url": "https://learn.microsoft.com/en-us/training/modules/design-multidimensional-schema-to-optimize-analytical-workloads/2-design-star-schema", "note": "Fact table structure and measures"},
            {"title": "Wikipedia: Fact Table", "url": "https://www.wikipedia.org/wiki/Fact_table", "note": "Definition and types"},
            {"title": "Red Gate: Facts and Dimensions", "url": "https://www.red-gate.com/blog/facts-dimensions-data-warehouse/", "note": "Design patterns and examples"}
        ],
    },
    {
        "id": P("grain"),
        "kind": "pattern",
        "group": G,
        "title": vi("Grain"),
        "summary": bilingual(
            "Mức chi tiết của một dòng trong bảng fact. Chọn sai thì không join được chiều, hoặc dữ liệu bị trùng lặp.",
            "The level of detail in one fact table row. Wrong choice means you cannot join dimensions or data duplicates."
        ),
        "reading": bilingual(
            """Grain là câu trả lời cho: "Mỗi dòng trong bảng fact đại diện cho cái gì?"

Ví dụ:
- Nếu mỗi dòng là một đơn hàng, grain là "one row per order".
- Nếu mỗi dòng là một dòng trong đơn hàng, grain là "one row per line item".
- Nếu mỗi dòng là một sản phẩm mỗi ngày, grain là "one row per product per day".

Grain phải **rõ ràng và cụ thể**. Viết "one row per sale" là chưa cụ thể. Sale là sao? Cả đơn hàng? Mỗi dòng? Cụ thể là: "one row per line item per order".

**Tại sao grain quan trọng:**

Grain quyết định bảng fact có ghi nhận được dimension hay không. Ví dụ, nếu grain là "one row per line item", bạn có thể ghi nhận line_item_id, order_id, product_id, customer_id, store_id, date_id. Nhưng nếu grain là "one row per order", bạn không thể ghi customer_id nếu một đơn hàng có nhiều khách (hiếm, nhưng có thể trong B2B). Vậy grain phải phù hợp với dimension.

Grain cũng quyết định dung lượng fact. "One row per product per day" = nhỏ. "One row per product per hour" = lớn. "One row per product per second" = rất lớn.

**Ví dụ sai:**

Một engineer thiết kế fact_sales với grain không rõ ràng. Dòng thứ nhất là: order_id=1, product_id=1, customer_id=1, quantity=5, amount=100. Dòng thứ hai là: order_id=1, product_id=2, customer_id=1, quantity=3, amount=60. Đơn hàng 1 có 2 sản phẩm. Vậy grain là "one row per line item", không phải "one row per order". Nếu engineer quên ghi lại điều này, người dùng khác sẽ hiểu sai. Báo cáo "tổng tiền theo đơn hàng" phải sum amount theo order_id mới đúng. Nhưng nếu ai đó lại ghi thêm một dòng order_id=1 (vì nhân viên lập lại dữ liệu), dữ liệu bị trùng.

**Dùng mức detail thấp nhất:**

Kimball's guideline là luôn dùng mức chi tiết thấp nhất có thể (most atomic level). Vì thế fact_sales không lưu summary (order_id, total_amount). Nó lưu chi tiết (order_id, line_item_id, product_id, quantity, unit_price, amount). Người dùng có thể aggregate sau: sum amount để được total, count để được line item count. Nếu bạn dùng level cao (tổng hợp sẵn), bạn không thể drill down được.

**Multiple grain:**

Nếu bạn cần dữ liệu ở hai grain khác nhau (ví dụ: chi tiết từng line item, nhưng cũng cần tổng order), bạn tạo **hai fact table riêng**: fact_line_item, fact_order. Hoặc một fact_line_item duy nhất, nhưng tạo bảng summary riêng (fact_order_summary).

**Phỏng vấn hay hỏi gì:** "Grain của bảng fact này là gì?" (Phải đọc dữ liệu và suy luận). "Tại sao cần chọn grain trước?" (Nếu chọn sai, dimension không fit, hoặc dữ liệu trùng). "Nên dùng grain cao hay thấp?" (Thấp nhất, để linh hoạt).""",
            """Grain answers: "What does each row in the fact table represent?"

Examples:
- If each row is one order, grain is "one row per order".
- If each row is one line item in an order, grain is "one row per line item".
- If each row is one product per day, grain is "one row per product per day".

Grain must be **clear and specific**. Writing "one row per sale" is vague. What is a sale? A whole order? Each line? Specific: "one row per line item in an order".

**Why grain matters:**

Grain determines what dimensions fit the fact. Example: if grain is "one row per line item", you can record line_item_id, order_id, product_id, customer_id, store_id, date_id. But if grain is "one row per order", you cannot record customer_id if one order has many customers (rare, but possible in B2B). Grain must fit dimensions.

Grain also determines fact size. "One row per product per day" = small. "One row per product per hour" = large. "One row per product per second" = huge.

**Wrong example:**

An engineer designs fact_sales with vague grain. Row 1: order_id=1, product_id=1, customer_id=1, quantity=5, amount=100. Row 2: order_id=1, product_id=2, customer_id=1, quantity=3, amount=60. Order 1 has 2 products. So grain is "one row per line item", not "one row per order". If the engineer forgets to document this, another person misunderstands. Report "total per order" must sum amount by order_id. But if someone adds another row order_id=1 (re-loading data), data duplicates.

**Use lowest detail level:**

Kimball's rule: always use the most atomic level possible. So fact_sales stores details (order_id, line_item_id, product_id, quantity, unit_price, amount), not summary (order_id, total_amount). Users aggregate later: sum amount for total, count for line count. If you pre-aggregate, you lose drill-down ability.

**Multiple grain:**

If you need data at two different grains (line item detail and order total), create **two separate fact tables**: fact_line_item, fact_order. Or one fact_line_item and a summary table (fact_order_summary).

**What interviews ask:** "What is the grain of this fact table?" (Read data and infer). "Why choose grain first?" (Wrong grain means dimensions don't fit, or data duplicates). "High or low grain?" (Lowest, for flexibility)."""
        ),
        "sources": [
            {"title": "Kimball Group: Fact Tables", "url": "https://www.kimballgroup.com/2008/11/fact-tables/", "note": "Grain definition and selection"},
            {"title": "Microsoft Learn: Design Fact Tables", "url": "https://learn.microsoft.com/en-gb/training/modules/design-dimensional-models-fabric/3-design-fact-tables", "note": "Grain examples"},
            {"title": "TDWI: Grain in Dimensional Modeling", "url": "https://tdwi.org/blogs/data-101/2026/05/grain-dimensional-modeling.aspx", "note": "Grain selection guidelines"}
        ],
    },
    {
        "id": P("scd"),
        "kind": "pattern",
        "group": G,
        "title": vi("Slowly Changing Dimension"),
        "summary": bilingual(
            "Dữ liệu dimension thay đổi (khách hàng chuyển tỉnh, sản phẩm thay giá). Chọn cách xử lý: ghi đè hoặc giữ lịch sử.",
            "Dimension data changes (customer moves, product price changes). Choose: overwrite or keep history."
        ),
        "reading": bilingual(
            """Dimension không phải lúc nào cũng tĩnh. Khách hàng chuyển tỉnh. Sản phẩm thay tên hoặc giá. Bạn phải quyết định: ghi đè dữ liệu cũ, hay tạo bản mới?

**Ví dụ:**

Khách hàng A ở Hà Nội. Bảng dim_customer: customer_id=1, name='A', city='Hanoi'.

Năm 2026, khách A chuyển vào Sài Gòn.

Nếu bạn update: name='A', city='Ho Chi Minh'. Báo cáo "doanh thu khách A năm 2025" bây giờ show city='Ho Chi Minh', nhưng sự thật khách A ở Hanoi năm 2025.

Vậy bạn chọn **SCD type 1** hoặc **SCD type 2**.

**SCD Type 1 (ghi đè):**

Update trực tiếp. customer_id=1, city='Ho Chi Minh'. Nhanh, lưu trữ gọn. Nhưng mất lịch sử.

Code:
```sql
UPDATE dim_customer SET city = 'Ho Chi Minh' WHERE customer_id = 1;
```

**SCD Type 2 (giữ lịch sử):**

Thay vì update, insert dòng mới. Dùng valid_from, valid_to để đánh dấu thời gian hiệu lực.

Dòng cũ:
```
customer_id=1, name='A', city='Hanoi', valid_from='2024-01-01', valid_to='2026-01-31', is_current=1
```

Sau khi chuyển tỉnh:
```
customer_id=1, name='A', city='Hanoi', valid_from='2024-01-01', valid_to='2026-01-31', is_current=0
customer_id=1, name='A', city='Ho Chi Minh', valid_from='2026-02-01', valid_to='9999-12-31', is_current=1
```

Bây giờ báo cáo "doanh thu năm 2025" join với dim_customer WHERE valid_from <= order_date AND order_date <= valid_to, sẽ lấy dòng Hanoi. Doanh thu năm 2026 lấy dòng Ho Chi Minh. Chính xác.

Nhưng fact_sales phải ghi customer_id và date. Lúc insert fact, nó lấy dim_customer WHERE is_current=1 để join.

**So sánh:**

| | Type 1 | Type 2 |
|---|---|---|
| Tốc độ update | Nhanh (1 update) | Chậm (insert + update) |
| Lưu trữ | Gọn | Lớn (gấp 2-3 lần) |
| Lịch sử | Mất | Giữ |
| Báo cáo lịch sử | Sai | Chính xác |
| Khi nào dùng | Dữ liệu không quan trọng: email, phone | Dữ liệu quan trọng: địa chỉ bán hàng, khu vực |

**Ví dụ sai:**

Engineer dùng Type 2 cho tất cả cột. customer_id, name, age, email, phone, address, city, country, segment. Mọi thay đổi nhỏ đều tạo bản mới. Dimension bị phát nổ (explosion). Thực tế, email thay đổi thường xuyên nhưng không quan trọng lịch sử. Chỉ cần Type 1. Nhưng address thay đổi ít, mà báo cáo bán hàng phải track. Chọn Type 2 cho address, Type 1 cho email.

Hoặc, nếu dữ liệu thay đổi quá nhanh (ví dụ: inventory theo giờ), bạn không dùng SCD. Bạn tạo fact_inventory_daily (mỗi ngày một dòng per product), không lưu inventory lịch sử trong dimension.

**Phỏng vấn hay hỏi gì:** "Type 1 vs Type 2?" (Type 1 nhanh mất lịch sử, Type 2 chậm giữ lịch sử). "Khi nào chọn Type 2?" (Khi dữ liệu quan trọng để báo cáo lịch sử).""",
            """Dimension is not always static. Customers move. Products change names or prices. You choose: overwrite old data, or create new versions?

**Example:**

Customer A is in Hanoi. dim_customer: customer_id=1, name='A', city='Hanoi'.

In 2026, customer A moves to Ho Chi Minh.

If you update: name='A', city='Ho Chi Minh'. Report "A's revenue in 2025" now shows city='Ho Chi Minh', but A was actually in Hanoi in 2025.

So you choose **SCD type 1** or **SCD type 2**.

**SCD Type 1 (overwrite):**

Update directly. customer_id=1, city='Ho Chi Minh'. Fast, compact storage. But lose history.

Code:
```sql
UPDATE dim_customer SET city = 'Ho Chi Minh' WHERE customer_id = 1;
```

**SCD Type 2 (keep history):**

Instead of update, insert a new row. Use valid_from, valid_to to mark effective dates.

Old row:
```
customer_id=1, name='A', city='Hanoi', valid_from='2024-01-01', valid_to='2026-01-31', is_current=1
```

After move:
```
customer_id=1, name='A', city='Hanoi', valid_from='2024-01-01', valid_to='2026-01-31', is_current=0
customer_id=1, name='A', city='Ho Chi Minh', valid_from='2026-02-01', valid_to='9999-12-31', is_current=1
```

Now report "revenue in 2025" joins fact_sales with dim_customer WHERE valid_from <= order_date AND order_date <= valid_to, gets Hanoi row. 2026 revenue gets Ho Chi Minh row. Correct.

But fact_sales must record customer_id and date. When inserting fact, it joins dim_customer WHERE is_current=1.

**Comparison:**

| | Type 1 | Type 2 |
|---|---|---|
| Update speed | Fast (1 update) | Slow (insert + update) |
| Storage | Compact | Large (2-3x) |
| History | Lost | Kept |
| Historical reports | Wrong | Correct |
| When to use | Unimportant data: email, phone | Important data: shipping address, sales region |

**Wrong example:**

Engineer uses Type 2 for every column. customer_id, name, age, email, phone, address, city, country, segment. Every small change creates a new version. Dimension explodes. Actually, email changes often but history does not matter. Use Type 1. But address changes rarely and sales reports need to track it. Choose Type 2 for address, Type 1 for email.

Or, if data changes too fast (inventory per hour), skip SCD. Create fact_inventory_daily (one row per product per day), do not store inventory history in dimension.

**What interviews ask:** "Type 1 vs Type 2?" (Type 1 fast loses history, Type 2 slow keeps history). "When choose Type 2?" (When data matters for historical reports)."""
        ),
        "sources": [
            {"title": "Microsoft Learn: Slowly Changing Dimensions", "url": "https://learn.microsoft.com/en-gb/training/modules/design-dimensional-models-fabric/5-implement-slowly-changing-dimensions", "note": "Implementation of SCD types"},
            {"title": "Oracle: Understanding SCD", "url": "https://docs.oracle.com/cd/E41507_01/epm91pbr3/eng/epm/fwhs/concept_UnderstandingSlowlyChangingDimensions-407e6a.html", "note": "Type 1 and Type 2 comparison"},
            {"title": "Wikipedia: Slowly Changing Dimension", "url": "https://www.wikipedia.org/wiki/Slowly_changing_dimension", "note": "Overview of all SCD types"}
        ],
    },
]

QUESTIONS = [
    {
        "id": "sys-mo-norm-1",
        "title": vi("Normalization cơ bản"),
        "kind": "single",
        "node": P("normalization"),
        "level": J,
        "skill": "modeling",
        "minutes": 3,
        "objective": vi("Nhận ra vấn đề nhân bản dữ liệu"),
        "tags": ["topic:normalization"],
        "prompt": vi("Bảng customers hiện tại: customer_id, name, city, country. Bạn thấy 50 khách hàng ở Hà Nội, 100 khách ở Sài Gòn. Muốn thêm attribute 'region' (Miền Bắc/Miền Nam). Bạn chọn cách nào?"),
        "hints": [vi("Region phụ thuộc vào city, không phụ thuộc vào customer"), vi("Bạn muốn tránh lặp lại dữ liệu"), vi("Nghĩ về số cột sẽ tăng lên")],
        "options": [
            opt("Thêm cột region vào bảng customers", "Nhanh nhưng lặp dữ liệu: Hà Nội sẽ ghi 'Miền Bắc' 50 lần"),
            opt("Tạo bảng cities (city_id, city_name, region), customers thêm city_id, bỏ city cột", "Đúng. Tránh lặp, region thay đổi chỉ cần update một nơi"),
            opt("Thêm cột region, không bỏ cột city", "Kém hơn B: vẫn lặp dữ liệu"),
            opt("Tạo bảng separate region (region_id, name), nhưng giữ cột region string trong customers", "Vẫn lặp"),
        ],
        "correct": [1],
        "explain": vi("Normalization tách thành bảng nhỏ để tránh lặp dữ liệu. Region phụ thuộc vào city, nên tạo bảng cities."),
        "tradeoff": vi("Join nhiều bảng sẽ chậm hơn, nhưng dữ liệu nhất quán."),
        "changes_when": vi("Nếu region thay đổi (Hà Nội thành Miền Trung), bạn chỉ update một nơi thay vì 50."),
        "follow_up": vi("Điểm mạnh của 3NF là gì?"),
        "spoken": vi("Chọn B vì nó tránh lặp dữ liệu. Region là một thuộc tính của city, không của customer. Nên tạo bảng cities riêng. Nếu region thay đổi, bạn chỉ update một nơi. Dữ liệu nhất quán, không có anomaly."),
    },
    {
        "id": "sys-mo-norm-2",
        "title": vi("Vấn đề của denormalization"),
        "kind": "single",
        "node": P("normalization"),
        "level": M,
        "skill": "reliability",
        "minutes": 5,
        "objective": vi("Hiểu khi nào denormalization gây lỗi"),
        "tags": ["topic:normalization"],
        "prompt": vi("Bảng orders (order_id, customer_id, customer_name, customer_email, total). Khách B update email từ 'old@gmail.com' thành 'new@gmail.com'. Bạn update 1 dòng trong bảng orders, nhưng bảng orders đã có 100 dòng của khách B. Hôm sau khách B khiếu nại: email cũ không nhận được xác nhận. Bạn tra xem lịch sử, dòng 50 vẫn ghi 'old@gmail.com', dòng 60 ghi 'new@gmail.com'. Bạn làm sao?"),
        "hints": [vi("Hỏi: có phải dữ liệu denormalize không?"), vi("Nếu customer_email ở bảng riêng, bạn chỉ update một nơi"), vi("Thực tế email được update, nhưng các dòng orders cũ vẫn ghi email cũ")],
        "options": [
            opt("Dữ liệu OK. Khách B update email sau khi mua, nên các dòng cũ vẫn ghi email cũ. Đúng là vậy.", "Không. Nếu khách B update email chỉ một lần, tất cả dòng orders cũ cũng phải cập nhật. Dữ liệu không nhất quán."),
            opt("Lỗi denormalization. customer_email không nên ở bảng orders. Nên ở bảng customers. Update một nơi, tất cả orders thấy email mới qua join.", "Đúng. Đó là điều normalization giải quyết. Email là thuộc tính của customer, không order."),
            opt("Lỗi dữ liệu gốc. Khách B không nên update email, phải tạo customer mới.", "Sai. Khách có quyền update thông tin."),
            opt("Dùng foreign key để đảm bảo consistency.", "Partial. FK giúp, nhưng vấn đề cơ bản vẫn là denormalization."),
        ],
        "correct": [1],
        "explain": vi("Nếu customer_email denormalize vào orders, mỗi dòng orders có email của khách tại thời điểm đó. Nếu khách update email sau, các dòng cũ vẫn có email cũ. Vậy dữ liệu mâu thuẫn. Normalize bằng cách tạo bảng customers riêng, orders chỉ chứa customer_id. Query join để lấy email hiện tại."),
        "tradeoff": vi("Normalize tránh lỗi nhưng join chậm. Denormalize nhanh nhưng dễ sai."),
        "changes_when": vi("Nếu email hay thay đổi, denormalize sẽ gây lỗi luôn. Nếu email ít thay đổi, denormalization risk thấp hơn."),
        "follow_up": vi("Khi nào denormalize được chấp nhận?"),
        "spoken": vi("Lỗi ở chỗ customer_email denormalize vào orders. Mỗi dòng orders ghi email của khách tại thời điểm đó. Khách update email sau, các dòng cũ vẫn ghi email cũ. Dữ liệu không nhất quán. Normalize bằng cách tạo bảng customers riêng, orders join để lấy email. Như vậy update một lần, tất cả orders thấy."),
    },
    {
        "id": "sys-mo-norm-3",
        "title": vi("Chọn 2NF hay 3NF"),
        "kind": "single",
        "node": P("normalization"),
        "level": S,
        "skill": "tradeoff",
        "minutes": 7,
        "objective": vi("Quyết định mức độ normalization phù hợp"),
        "tags": ["topic:normalization"],
        "prompt": vi("Bảng courses (course_id, course_name, instructor_id, instructor_name, instructor_email, room_id, room_name, room_capacity). Hệ thống này là web ứng dụng để đăng ký khóa học (OLTP). Load hiện tại: 10k users online, 100k courses. Response time SLA 200ms. Bạn thiết kế ở 2NF hay 3NF? Tại sao?"),
        "hints": [vi("2NF: instructor_name, instructor_email phụ thuộc vào instructor_id, nên có thể còn lại. Yêu cầu join một bảng. 3NF: tách hoàn toàn, join 3 bảng."), vi("OLTP cần update nhất quán và nhanh"), vi("Hãy xem có trade-off giữa nhất quán và tốc độ không")],
        "options": [
            opt("2NF. Normalize tới mức gọn hơn 1NF (tách riêng khóa), nhưng không tách hết.", "Nó là trade-off, nhưng 3NF là best practice OLTP."),
            opt("3NF. Normalize hoàn toàn: instructors (instructor_id, name, email), rooms (...), courses (course_id, course_name, instructor_id, room_id). Join 3 bảng, chậm hơn, nhưng update nhất quán.", "Đúng. OLTP cần 3NF. SLA 200ms không lại bởi join, mà bởi DB optimization (index, caching)."),
            opt("2NF. Hệ thống OLTP không nên normalize quá, sẽ chậm.", "Sai. OLTP cần consistent data. Chậm vì join là lý do để optimize, không phải để bỏ normalization."),
            opt("3NF, nhưng thêm bảng cache (course_summary) có instructor_name, room_name sẵn, để query nhanh.", "Partial. Đúng là 3NF, nhưng cache riêng là thêm complexity. Trusting DB index là đủ."),
        ],
        "correct": [1],
        "explain": vi("OLTP luôn nên ở 3NF. Instructor_name, email phụ thuộc vào instructor_id, không phụ thuộc khóa (course_id). Tách bảng instructors, rooms. Update instructor email một nơi, tất cả courses thấy ngay. SLA 200ms không phải vấn đề bởi join, mà bởi index và query plan. Modern DB rất nhanh."),
        "tradeoff": vi("Join 3 bảng chậm hơn 1 bảng, nhưng dữ liệu nhất quán, update dễ. Nếu query thực sự quá chậm, optimize query plan thay vì bỏ normalization."),
        "changes_when": vi("Nếu hệ thống chạy ở 10k CPU cores (distributed), join cost khác. Nhưng vẫn nên 3NF, dùng replicate dimension."),
        "follow_up": vi("Nếu response time vẫn 500ms, bạn làm gì?"),
        "spoken": vi("Chọn 3NF. Instructor_name, email phụ thuộc vào instructor_id, không phụ thuộc khóa. Phải tách. OLTP cần update nhất quán. Nếu update ở một nơi, tất cả courses thấy ngay. SLA 200ms không là vấn đề bởi join. Modern DB có index, query plan tốt. Nếu thực sự chậm, optimize index thay vì denormalize."),
    },
    {
        "id": "sys-mo-oltp-olap-1",
        "title": vi("OLTP vs OLAP cơ bản"),
        "kind": "single",
        "node": P("oltp-olap"),
        "level": J,
        "skill": "modeling",
        "minutes": 3,
        "objective": vi("Phân biệt hai loại hệ thống"),
        "tags": ["topic:oltp-olap"],
        "prompt": vi("Công ty bạn chạy website thương mại điện tử. Người dùng mua hàng thì hệ thống update inventory, tính tiền, ghi đơn. Hôm sau, CEO muốn báo cáo doanh thu tuần này. Hỏi: query inventory update và query doanh thu tuần chạy trên hệ thống nào?"),
        "hints": [vi("Query update inventory: cần response nhanh (millisecond), ảnh hưởng người dùng"), vi("Query doanh thu: có thể mất phút, không cần instant"), vi("Hãy nghĩ về việc design hai cái khác nhau")],
        "options": [
            opt("Cả hai chạy trên cùng một hệ thống. Nhanh nhất.", "Không. Query doanh thu nặng, sẽ block query inventory."),
            opt("Inventory update ở OLTP (design normalize, response nhanh). Doanh thu ở OLAP (design denormalize, aggregate nhanh, chạy ETL mỗi đêm).", "Đúng. Hai loại khác nhau vì mục đích khác."),
            opt("Cả hai ở OLTP. OLTP thiết kế tốt sẽ handle cả hai.", "Sai. OLTP optimize cho update, không phải aggregate."),
            opt("Cả hai ở OLAP. OLAP optimize cho analytics.", "Sai. OLAP không phù hợp cho update thời gian thực."),
        ],
        "correct": [1],
        "explain": vi("OLTP xử lý giao dịch thời gian thực (mua hàng, update inventory, response millisecond). OLAP xử lý analytics (báo cáo, aggregate, response phút hoặc giờ). Hai design khác nhau. Dữ liệu chảy từ OLTP vào OLAP qua ETL."),
        "tradeoff": vi("Chạy hai hệ thống tốn chi phí. Nhưng nếu chạy một, inventory query sẽ chậm vì bị block bởi doanh thu query."),
        "changes_when": vi("Nếu doanh thu query không nặng, có thể cache trong OLTP. Nhưng quy tắc chung là tách."),
        "follow_up": vi("OLAP cập nhật bao lâu một lần?"),
        "spoken": vi("Inventory update ở OLTP, doanh thu ở OLAP. OLTP cần response nhanh, so design normalize, không nên có heavy query. OLAP chạy ETL mỗi đêm, design denormalize, aggregate sẵn. Hai cái khác nhau vì mục đích khác."),
    },
    {
        "id": "sys-mo-oltp-olap-2",
        "title": vi("Design khác nhau"),
        "kind": "single",
        "node": P("oltp-olap"),
        "level": M,
        "skill": "modeling",
        "minutes": 5,
        "objective": vi("Hiểu tại sao design OLTP/OLAP khác nhau"),
        "tags": ["topic:oltp-olap"],
        "prompt": vi("OLTP và OLAP đều dùng dữ liệu tương tự (đơn hàng, khách, sản phẩm). Vậy tại sao không dùng cùng bảng? Nếu dùng cùng bảng, sẽ xảy ra gì?"),
        "hints": [vi("OLTP: update liên tục (đơn hàng mới, inventory thay đổi)"), vi("OLAP: query aggregate (sum, group by) quét triệu dòng"), vi("Hãy xem có lock/conflict không")],
        "options": [
            opt("Có thể dùng cùng bảng. Nhanh nhất vì không cần sync.", "Không. Query aggregate nặng sẽ lock và block update transaction. Người dùng sẽ mất tiền hoặc bị timeout."),
            opt("OLTP normalize, OLAP denormalize. Nếu dùng cùng bảng, OLAP query sẽ join 10 bảng, chậm rất nhiều. Và update lock sẽ block aggregate query.", "Đúng. OLTP cần update nhanh, OLAP cần aggregate nhanh. Khác design. Nếu dùng cùng bảng, cả hai đều chậm."),
            opt("Dùng cùng bảng, nhưng tạo index cho OLAP. Index sẽ xử lý aggregate nhanh.", "Partial. Index giúp, nhưng vấn đề lock vẫn còn. Nếu OLAP query update lock (vì aggregate), transaction mới bị chờ."),
            opt("Dùng cùng bảng, nhưng OLAP chạy ở read-only replica.", "Partial. Replica giúp, nhưng replication có delay. OLAP báo cáo sẽ có dữ liệu cũ."),
        ],
        "correct": [1],
        "explain": vi("OLTP update liên tục. OLAP aggregate quét triệu dòng. Nếu cùng bảng, aggregate query lock sẽ block update transaction. Người dùng bị timeout. Vậy cần hai bảng (hoặc replica): OLTP optimize cho update, OLAP optimize cho aggregate, dữ liệu sync qua ETL."),
        "tradeoff": vi("Hai hệ thống tốn chi phí. Nhưng đó là trade-off cần thiết vì requirement khác nhau."),
        "changes_when": vi("Nếu doanh thu query không quá nặng (chỉ aggregate 1 ngàn dòng), có thể chạy ở OLTP replica. Nhưng rule là tách."),
        "follow_up": vi("ETL delay bao lâu?"),
        "spoken": vi("Nếu dùng cùng bảng, aggregate query sẽ lock rất lâu (quét triệu dòng). Lúc đó, transaction update mới bị chờ, timeout. Người dùng mất tiền hoặc không tạo được đơn. Vậy phải tách: OLTP chạy update nhanh, OLAP chạy aggregate riêng, sync qua ETL."),
    },
    {
        "id": "sys-mo-oltp-olap-3",
        "title": vi("Consistency vs Latency"),
        "kind": "single",
        "node": P("oltp-olap"),
        "level": S,
        "skill": "tradeoff",
        "minutes": 7,
        "objective": vi("Quyết định trade-off giữa nhất quán và latency"),
        "tags": ["topic:oltp-olap"],
        "prompt": vi("Công ty chạy OLTP + OLAP. OLTP update mỗi mili-giây. OLAP ETL chạy mỗi đêm 2am. CEO muốn báo cáo real-time: doanh thu hôm nay. Nhưng doanh thu ETL cập nhật lúc 2am sáng hôm sau. CEO khiếu nại: báo cáo cũ 20 tiếng. Giải pháp nào?"),
        "hints": [vi("Real-time OLAP sẽ lock OLTP? Có trade-off không?"), vi("Có thể tăng tần suất ETL (chạy mỗi giờ thay vì mỗi đêm)"), vi("Có thể dùng CDC (change data capture) để stream data")],
        "options": [
            opt("Chạy OLAP query trực tiếp trên OLTP. Real-time, nhưng sẽ lock update transaction, CEO có lợi nhưng user bị timeout.", "Trade-off, nhưng sai. SLA transaction quan trọng hơn báo cáo real-time."),
            opt("Tăng tần suất ETL từ mỗi đêm thành mỗi giờ. Báo cáo cập nhật giờ-giờ, trễ < 1 tiếng.", "Tốt. Trade-off giữa latency và chi phí. Phù hợp với CEO."),
            opt("Dùng CDC + streaming (Kafka, Flink) để push dữ liệu từ OLTP vào OLAP gần real-time (<1 phút).", "Tốt nhất. Real-time, không lock OLTP. Nhưng tốn chi phí infrastructure."),
            opt("Báo cáo thống kê không cần real-time. CEO phải chờ.", "Có lý do, nhưng ít công ty chấp nhận."),
        ],
        "correct": [1, 2],
        "explain": vi("Đó là trade-off giữa latency, chi phí, và tính nhất quán. Tăng tần suất ETL là cân bằng. CDC + streaming là best practice modern nhưng tốn chi phí. Lựa chọn phụ thuộc vào business requirement."),
        "tradeoff": vi("Real-time OLAP lock OLTP, không tốt. Tăng tần suất ETL hoặc dùng CDC, latency giảm nhưng chi phí tăng."),
        "changes_when": vi("Nếu doanh thu không thay đổi nhanh (ví dụ bán sách offline), ETL mỗi đêm là đủ. Nếu bán online, cần OLAP nhanh hơn."),
        "follow_up": vi("CDC có trade-off gì?"),
        "spoken": vi("Real-time OLAP sẽ lock OLTP, CEO lợi nhưng user bị timeout, không tốt. Giải pháp: tăng tần suất ETL (chạy mỗi giờ), hoặc dùng CDC + streaming real-time. Tùy budget. Thường công ty vừa chọn ETL giờ-giờ."),
    },
]

QUESTIONS = [
    # Normalization questions
    {
        "id": "sys-mo-norm-1", "title": vi("Normalization cơ bản"), "kind": "single",
        "node": P("normalization"), "level": J, "skill": "modeling", "minutes": 3,
        "objective": vi("Nhận ra vấn đề nhân bản dữ liệu"),
        "tags": ["topic:normalization"],
        "prompt": vi("Bảng customers: customer_id, name, city, country. 50 khách ở Hà Nội, 100 ở Sài Gòn. Muốn thêm 'region' (Miền Bắc/Miền Nam). Chọn cách nào?"),
        "hints": [vi("Region phụ thuộc vào city, không phụ thuộc customer"), vi("Tránh lặp lại dữ liệu"), vi("Nghĩ về số cột tăng")],
        "options": [
            opt("Thêm cột region vào customers", "Lặp dữ liệu: Hà Nội sẽ ghi 'Miền Bắc' 50 lần"),
            opt("Tạo bảng cities (city_id, city_name, region), customers thêm city_id", "Đúng. Tránh lặp, region thay đổi chỉ update một nơi"),
            opt("Thêm cột region, giữ cột city", "Vẫn lặp dữ liệu"),
            opt("Tạo bảng riêng region, giữ region string trong customers", "Vẫn lặp"),
        ],
        "correct": [1],
        "explain": vi("Tránh lặp dữ liệu. Region phụ thuộc vào city → tạo bảng cities."),
        "tradeoff": vi("Join nhiều bảng sẽ chậm, nhưng dữ liệu nhất quán."),
        "changes_when": vi("Nếu region thay đổi, update một nơi thay vì 50."),
        "follow_up": vi("Điểm mạnh của 3NF là gì?"),
        "spoken": vi("Chọn B. Tránh lặp dữ liệu. Region là thuộc tính của city. Tạo bảng cities riêng. Update một nơi, dữ liệu nhất quán."),
    },
    {
        "id": "sys-mo-norm-2", "title": vi("Lỗi denormalization"), "kind": "single",
        "node": P("normalization"), "level": M, "skill": "reliability", "minutes": 5,
        "objective": vi("Hiểu khi nào denormalization gây lỗi"),
        "tags": ["topic:normalization"],
        "prompt": vi("Bảng orders (order_id, customer_id, customer_name, customer_email, total). Update email khách B từ 'old@gmail.com' thành 'new@gmail.com'. Update 1 dòng, nhưng orders có 100 dòng của khách B. Hôm sau: dòng 50 vẫn ghi 'old@gmail.com', dòng 60 ghi 'new@gmail.com'. Vấn đề ở đâu?"),
        "hints": [vi("Denormalize không?"), vi("customer_email nên ở bảng riêng"), vi("Update một nơi vs nhiều nơi")],
        "options": [
            opt("Dữ liệu OK. Khách update email sau mua, các dòng cũ ghi email cũ.", "Sai. Dữ liệu không nhất quán."),
            opt("Lỗi denormalization. customer_email không nên ở bảng orders. Nên ở bảng customers. Update một nơi, tất cả orders thấy email mới qua join.", "Đúng."),
            opt("Lỗi dữ liệu gốc. Khách không nên update email.", "Sai."),
            opt("Dùng foreign key để ensure consistency.", "Partial."),
        ],
        "correct": [1],
        "explain": vi("Email denormalize vào orders → mỗi dòng ghi email tại thời điểm đó. Khách update email sau, các dòng cũ vẫn có email cũ. Normalize: email ở bảng customers, orders join để lấy."),
        "tradeoff": vi("Normalize tránh lỗi nhưng join chậm. Denormalize nhanh nhưng dễ sai."),
        "changes_when": vi("Email hay thay đổi → denormalize sẽ gây lỗi luôn."),
        "follow_up": vi("Khi nào denormalize được chấp nhận?"),
        "spoken": vi("Lỗi ở denormalization. Email ở bảng orders. Khách update email sau, các dòng cũ vẫn ghi email cũ. Normalize bằng bảng customers riêng."),
    },
    {
        "id": "sys-mo-norm-3", "title": vi("2NF hay 3NF"), "kind": "single",
        "node": P("normalization"), "level": S, "skill": "tradeoff", "minutes": 7,
        "objective": vi("Quyết định mức độ normalization"),
        "tags": ["topic:normalization"],
        "prompt": vi("Bảng courses (course_id, course_name, instructor_id, instructor_name, instructor_email, room_id, room_name, room_capacity). OLTP, 10k users, 100k courses. SLA 200ms. 2NF hay 3NF?"),
        "hints": [vi("2NF: instructor_name phụ thuộc vào instructor_id"), vi("3NF: tách hoàn toàn"), vi("OLTP cần update nhất quán")],
        "options": [
            opt("2NF. Normalize tới mức gọn hơn 1NF.", "Trade-off, nhưng 3NF là best practice OLTP."),
            opt("3NF. Normalize hoàn toàn: instructors, rooms, courses. Join 3 bảng, chậm hơn, nhưng update nhất quán.", "Đúng. OLTP cần 3NF. SLA 200ms không lại bởi join, mà bởi DB optimization."),
            opt("2NF. OLTP không nên normalize quá, sẽ chậm.", "Sai. OLTP cần consistent data."),
            opt("3NF, nhưng thêm bảng cache (course_summary).", "Partial. 3NF đúng nhưng cache thêm complexity."),
        ],
        "correct": [1],
        "explain": vi("OLTP luôn 3NF. instructor_name phụ thuộc instructor_id, không phụ thuộc khóa. Tách bảng instructors. Update email một nơi. SLA 200ms OK vì DB index tốt."),
        "tradeoff": vi("Join 3 bảng chậm hơn 1 bảng, nhưng dữ liệu nhất quán, update dễ."),
        "changes_when": vi("Nếu query thực sự quá chậm, optimize query plan thay vì bỏ normalization."),
        "follow_up": vi("Nếu response time vẫn 500ms, làm gì?"),
        "spoken": vi("3NF. instructor_name phụ thuộc instructor_id, không phụ thuộc khóa. Phải tách. OLTP cần update nhất quán. Nếu chậm, optimize index thay vì denormalize."),
    },
    # OLTP-OLAP questions
    {
        "id": "sys-mo-olap-1", "title": vi("OLTP vs OLAP cơ bản"), "kind": "single",
        "node": P("oltp-olap"), "level": J, "skill": "modeling", "minutes": 3,
        "objective": vi("Phân biệt hai loại hệ thống"),
        "tags": ["topic:oltp-olap"],
        "prompt": vi("Website thương mại điện tử. Update inventory (xử lý giao dịch). Query doanh thu tuần (báo cáo). Hai query chạy trên hệ thống nào?"),
        "hints": [vi("Query update: cần response millisecond"), vi("Query doanh thu: có thể mất phút"), vi("Design khác nhau")],
        "options": [
            opt("Cùng một hệ thống. Nhanh nhất.", "Sai. Query doanh thu nặng sẽ block."),
            opt("Inventory ở OLTP (normalize). Doanh thu ở OLAP (denormalize).", "Đúng."),
            opt("Cả hai ở OLTP.", "Sai. OLTP optimize cho update, không aggregate."),
            opt("Cả hai ở OLAP.", "Sai. OLAP không phù hợp update thời gian thực."),
        ],
        "correct": [1],
        "explain": vi("OLTP: update thời gian thực, normalize. OLAP: analytics, denormalize, chạy ETL đêm."),
        "tradeoff": vi("Hai hệ thống tốn chi phí. Nhưng một sẽ chậm."),
        "changes_when": vi("Nếu doanh thu query không nặng, cache trong OLTP đủ."),
        "follow_up": vi("OLAP cập nhật bao lâu một lần?"),
        "spoken": vi("Inventory OLTP, doanh thu OLAP. OLTP cần response nhanh, OLAP chạy ETL đêm. Dữ liệu chảy từ OLTP vào OLAP."),
    },
    {
        "id": "sys-mo-olap-2", "title": vi("Design khác nhau"), "kind": "single",
        "node": P("oltp-olap"), "level": M, "skill": "modeling", "minutes": 5,
        "objective": vi("Tại sao design OLTP/OLAP khác nhau"),
        "tags": ["topic:oltp-olap"],
        "prompt": vi("OLTP và OLAP dùng dữ liệu tương tự. Tại sao không dùng cùng bảng? Nếu dùng, sẽ xảy ra gì?"),
        "hints": [vi("OLTP: update liên tục"), vi("OLAP: aggregate quét triệu dòng"), vi("Lock/conflict?")],
        "options": [
            opt("Dùng cùng bảng. Nhanh nhất.", "Sai. Aggregate lock sẽ block update."),
            opt("OLTP normalize, OLAP denormalize. Nếu cùng bảng, aggregate join 10 bảng (chậm) và lock sẽ block update.", "Đúng."),
            opt("Dùng cùng bảng, tạo index cho OLAP.", "Partial. Index giúp nhưng lock vẫn còn."),
            opt("Dùng cùng bảng, OLAP ở read-only replica.", "Partial. Replica có delay."),
        ],
        "correct": [1],
        "explain": vi("Aggregate query lock lâu → block update transaction → timeout. Tách: OLTP optimize update, OLAP optimize aggregate, sync qua ETL."),
        "tradeoff": vi("Hai hệ thống tốn chi phí, nhưng trade-off cần thiết."),
        "changes_when": vi("Nếu aggregate không nặng, chạy ở OLTP replica OK."),
        "follow_up": vi("ETL delay bao lâu?"),
        "spoken": vi("Aggregate query lock lâu → block update → timeout. Tách: OLTP update nhanh, OLAP aggregate riêng, sync qua ETL."),
    },
    {
        "id": "sys-mo-olap-3", "title": vi("Real-time vs Consistency"), "kind": "multi",
        "node": P("oltp-olap"), "level": S, "skill": "tradeoff", "minutes": 7,
        "objective": vi("Trade-off giữa nhất quán và latency"),
        "tags": ["topic:oltp-olap"],
        "prompt": vi("OLTP + OLAP. ETL chạy mỗi đêm 2am. CEO muốn báo cáo real-time: doanh thu hôm nay. Nhưng cập nhật lúc 2am sáng hôm sau (trễ 20 tiếng). Giải pháp nào được chấp nhận?"),
        "hints": [vi("Real-time OLAP lock OLTP?"), vi("Tăng tần suất ETL (mỗi giờ)?"), vi("CDC + streaming?")],
        "options": [
            opt("Query OLAP trực tiếp trên OLTP. Real-time, nhưng lock update.", "Sai. Transaction SLA quan trọng hơn."),
            opt("Tăng tần suất ETL mỗi giờ. Báo cáo < 1 tiếng delay.", "Được chấp nhận. Trade-off latency & chi phí."),
            opt("CDC + streaming (<1 phút). Real-time, không lock OLTP.", "Được chấp nhận. Best practice nhưng tốn chi phí."),
            opt("Báo cáo không cần real-time. CEO phải chờ.", "Ít công ty chấp nhận."),
        ],
        "correct": [1, 2],
        "explain": vi("Trade-off latency/chi phí/consistency. ETL mỗi giờ cân bằng. CDC + streaming best practice nhưng tốn chi phí."),
        "tradeoff": vi("Real-time lock OLTP. Incremental/CDC giảm latency nhưng tăng chi phí."),
        "changes_when": vi("Nếu doanh thu ít thay đổi (offline), ETL đêm đủ."),
        "follow_up": vi("CDC có trade-off gì?"),
        "spoken": vi("Real-time OLAP lock OLTP, không tốt. Giải pháp: ETL mỗi giờ hoặc CDC streaming. Tùy budget."),
    },
    # Star schema questions
    {
        "id": "sys-mo-star-1", "title": vi("Star schema cơ bản"), "kind": "single",
        "node": P("star-schema"), "level": J, "skill": "modeling", "minutes": 3,
        "objective": vi("Nhận ra cấu trúc star"),
        "tags": ["topic:star-schema"],
        "prompt": vi("fact_sales: order_id, store_id, product_id, date_id, amount, quantity. dim_store: store_id, store_name, city. Đâu là fact, đâu là dimension?"),
        "hints": [vi("Fact: sự kiện + measure"), vi("Dimension: ngữ cảnh"), vi("Fact: foreign key")],
        "options": [
            opt("fact_sales là fact, dim_store là dimension", "Đúng."),
            opt("Ngược lại.", "Sai."),
            opt("Cả hai dimension.", "Sai."),
            opt("Cả hai fact.", "Sai."),
        ],
        "correct": [0],
        "explain": vi("Fact: sự kiện bán + measure (amount, quantity). Dimension: ngữ cảnh (store name, city)."),
        "tradeoff": vi("Fact lớn (triệu dòng), dimension nhỏ (hàng ngàn)."),
        "changes_when": vi("Bảng chủ yếu measure → fact."),
        "follow_up": vi("fact_sales join dim_store bằng gì?"),
        "spoken": vi("fact_sales là fact: giao dịch + measure. dim_store là dimension: thông tin store."),
    },
    {
        "id": "sys-mo-star-2", "title": vi("Star nhanh tại sao"), "kind": "single",
        "node": P("star-schema"), "level": M, "skill": "modeling", "minutes": 5,
        "objective": vi("Tại sao star schema nhanh"),
        "tags": ["topic:star-schema"],
        "prompt": vi("Orders normalize: join 10 bảng. Star: fact join 1 dimension. Star tốt hơn gì?"),
        "hints": [vi("Join ít bảng vs nhiều"), vi("Dimension nhỏ → cache"), vi("Fact: simple key join")],
        "options": [
            opt("Join ít bảng → nhanh. Dimension nhỏ → DB cache/broadcast.", "Đúng."),
            opt("Dimension denormalize → query dễ viết.", "Có, nhưng không phải lý do nhanh."),
            opt("Fact chứa measure sẵn.", "Partial."),
            opt("Star lưu trữ gọn.", "Sai. Denormalize → lưu trữ lớn."),
        ],
        "correct": [0],
        "explain": vi("Star join ít bảng. Dimension nhỏ (hàng chục ngàn) → cache tốt. Fact join đơn giản trên key. Normalize join 10 bảng (cost cao)."),
        "tradeoff": vi("Star nhanh nhưng lưu trữ lớn (denormalize)."),
        "changes_when": vi("Query chỉ 2-3 column → cả hai design nhanh."),
        "follow_up": vi("Snowflake khác star gì?"),
        "spoken": vi("Star nhanh vì join ít bảng, dimension nhỏ, DB cache. Normalize join 10 bảng (cost cao)."),
    },
    {
        "id": "sys-mo-star-3", "title": vi("Star vs Snowflake"), "kind": "single",
        "node": P("star-schema"), "level": S, "skill": "tradeoff", "minutes": 7,
        "objective": vi("Khi nào dùng snowflake"),
        "tags": ["topic:star-schema"],
        "prompt": vi("dim_location: 1 triệu dòng (latitude, longitude, city, country, region, timezone, population). Star: join dim_location trực tiếp. Snowflake: tách dim_city + dim_geo, join 2 bảng. Chọn gì?"),
        "hints": [vi("Star: 1 join. Snowflake: 2 join"), vi("Dimension 1M dòng → cache khó"), vi("2 join nhỏ vs 1 join lớn")],
        "options": [
            opt("Star. Join ít.", "Join ít nhưng dimension 1M → cache miss."),
            opt("Snowflake. Tách nhỏ → 2 join nhỏ nhanh hơn 1 join lớn. Cache tốt.", "Đúng."),
            opt("Star + denormalize thêm.", "Phức tạp."),
            opt("Dùng aggregation database.", "Overkill."),
        ],
        "correct": [1],
        "explain": vi("Dimension 1M dòng lớn quá để cache. Snowflake: join city (100k) + geo (100k) nhanh hơn join location (1M)."),
        "tradeoff": vi("Star: query đơn giản, dimension lớn. Snowflake: query phức tạp, dimension nhỏ, storage nhỏ."),
        "changes_when": vi("Dimension < 100k → star. > 500k → snowflake."),
        "follow_up": vi("Snowflake join cost cao bao nhiêu?"),
        "spoken": vi("Snowflake. Dimension 1M dòng lớn quá. 2 join nhỏ beat 1 join lớn."),
    },
    # Fact-dimension questions
    {
        "id": "sys-mo-fd-1", "title": vi("Factless fact table"), "kind": "single",
        "node": P("fact-dimension"), "level": J, "skill": "modeling", "minutes": 3,
        "objective": vi("Hiểu trường hợp fact không có measure"),
        "tags": ["topic:fact-dimension"],
        "prompt": vi("Hệ thống ĐH: student_id, course_id, enrollment_date. Theo dõi sinh viên nào đăng ký khóa nào. Không có measure. Bảng này là fact hay dimension?"),
        "hints": [vi("Fact: sự kiện"), vi("Measure: giá trị (tiền, điểm)"), vi("Không có measure")],
        "options": [
            opt("Dimension. Không measure.", "Sai. Dimension không ghi sự kiện."),
            opt("Factless fact table. Ghi sự kiện nhưng không có measure.", "Đúng."),
            opt("Bridge table.", "Partial. Factless fact table là tên chuẩn."),
            opt("Loại khác.", "Sai."),
        ],
        "correct": [1],
        "explain": vi("Factless fact table: ghi sự kiện (enrollment) nhưng không measure. Dùng để join dimension."),
        "tradeoff": vi("Factless ít measure → nhỏ."),
        "changes_when": vi("Sau này thêm điểm → thêm cột measure, schema không đổi."),
        "follow_up": vi("Query từ factless fact table như nào?"),
        "spoken": vi("Factless fact table. Ghi sự kiện nhưng không measure. Query: SELECT COUNT(*) FROM factless_fact JOIN dim_student, dim_course để đếm enrollment."),
    },
    {
        "id": "sys-mo-fd-2", "title": vi("Conformed dimension"), "kind": "single",
        "node": P("fact-dimension"), "level": M, "skill": "modeling", "minutes": 5,
        "objective": vi("Hiểu conformed dimension"),
        "tags": ["topic:fact-dimension"],
        "prompt": vi("fact_sales, fact_inventory. Cả hai dùng product: id, name, category. Tạo bảng product như nào? Hai riêng hay một?"),
        "hints": [vi("Category thay đổi → update một hay hai nơi?"), vi("Báo cáo nhất quán?"), vi("Conformed = cùng định nghĩa, dùng chung")],
        "options": [
            opt("Hai riêng: dim_product_sales, dim_product_inventory.", "Sai. Dữ liệu không nhất quán."),
            opt("Một bảng dim_product. Cả hai fact dùng chung.", "Đúng. Conformed dimension."),
            opt("Hai bảng, sync qua trigger.", "Phức tạp."),
            opt("dim_product trong sales, denormalize vào inventory.", "Sai."),
        ],
        "correct": [1],
        "explain": vi("Conformed dimension: dùng chung bởi nhiều fact. Update một nơi, tất cả fact thấy ngay."),
        "tradeoff": vi("Conformed tạo dependency. Update sai → cả sales/inventory bị ảnh hưởng."),
        "changes_when": vi("Nếu sales/inventory phân loại category khác → không conformed."),
        "follow_up": vi("Nếu hai fact update product cùng lúc?"),
        "spoken": vi("Một bảng dim_product conformed. Cả sales/inventory dùng chung. Update category một nơi, cả hai thấy ngay."),
    },
    {
        "id": "sys-mo-fd-3", "title": vi("Thêm dimension"), "kind": "single",
        "node": P("fact-dimension"), "level": S, "skill": "reliability", "minutes": 7,
        "objective": vi("Quyết định thêm dimension an toàn"),
        "tags": ["topic:fact-dimension"],
        "prompt": vi("fact_sales: 1 tỷ dòng (product_id, store_id, date_id, amount). Thêm employee_id. Thêm như nào? Dữ liệu cũ sao?"),
        "hints": [vi("Thêm cột vào fact: backfill 1 tỷ dòng"), vi("Hoặc fact_sales_employee mới"), vi("Hoặc ETL backfill dữ liệu cũ")],
        "options": [
            opt("Thêm cột employee_id. Backfill từ dữ liệu historic.", "Đúng. Nếu có historic dữ liệu, backfill."),
            opt("Tạo bảng fact_sales_employee mới.", "Có thể. Nhưng join 2 fact phức tạp."),
            opt("Thêm cột, lấy default '999' (unknown) cho dữ liệu cũ.", "OK nhưng báo cáo kém."),
            opt("Không thêm. Schema fixed.", "Sai."),
        ],
        "correct": [0],
        "explain": vi("Thêm cột vào fact: backfill nếu có historic. Nếu không, NULL hoặc default '999'."),
        "tradeoff": vi("Backfill chính xác nhưng tốn thời gian. Default nhanh nhưng báo cáo kém."),
        "changes_when": vi("Nếu employee chỉ cần từ 2024 trở lại, backfill 2024 trở lên."),
        "follow_up": vi("Backfill 1 tỷ dòng mất bao lâu?"),
        "spoken": vi("Thêm cột employee_id. Backfill dữ liệu cũ từ log nếu có. Nếu không, NULL/default '999'."),
    },
    # Grain questions
    {
        "id": "sys-mo-grain-1", "title": vi("Xác định grain"), "kind": "single",
        "node": P("grain"), "level": J, "skill": "modeling", "minutes": 3,
        "objective": vi("Phân tích grain từ dữ liệu"),
        "tags": ["topic:grain"],
        "prompt": vi("fact_inventory: store_id, product_id, date, quantity_on_hand. Grain là gì?"),
        "hints": [vi("Mỗi dòng đại diện cái gì?"), vi("Key các cột nào"), vi("Grain phải cụ thể")],
        "options": [
            opt("One row per store", "Chi tiết không đủ."),
            opt("One row per product", "Chi tiết không đủ."),
            opt("One row per product per store per date", "Đúng."),
            opt("One row per inventory check", "Vague."),
        ],
        "correct": [2],
        "explain": vi("Grain: 'one row per product per store per date'. Key: (store_id, product_id, date)."),
        "tradeoff": vi("Grain cụ thể tránh nhầm lẫn."),
        "changes_when": vi("Muốn granular hơn (per hour) → thêm hour vào key."),
        "follow_up": vi("Nếu muốn thêm employee_id, được không?"),
        "spoken": vi("Grain: 'one row per product per store per date'. Mỗi dòng là sản phẩm trong cửa hàng vào ngày cụ thể."),
    },
    {
        "id": "sys-mo-grain-2", "title": vi("Grain sai dẫn gì"), "kind": "single",
        "node": P("grain"), "level": M, "skill": "reliability", "minutes": 5,
        "objective": vi("Hậu quả grain sai"),
        "tags": ["topic:grain"],
        "prompt": vi("fact_sales: order_id, customer_id, amount. Dữ liệu: order_id=1, customer_id=1, amount=100. order_id=1, customer_id=1, amount=50. Engineer không viết grain. Query doanh thu khách 1 = 150. Nếu tái load dữ liệu, sẽ sao?"),
        "hints": [vi("Grain là gì?"), vi("Order 1 có bao nhiêu dòng?"), vi("Nếu tái load, trùng?")],
        "options": [
            opt("OK. 100 + 50 = 150.", "Vẫn có vấn đề. Grain không rõ."),
            opt("Grain 'one row per order', nhưng dữ liệu ghi 2 dòng (line item). Không nhất quán. Tái load → doanh thu x2.", "Đúng."),
            opt("Query phải distinct(order_id).", "Partial."),
            opt("Dimension join sai.", "Sai."),
        ],
        "correct": [1],
        "explain": vi("Grain không rõ → confusion. Nếu tái load, dòng 1 bị thêm 2 lần → doanh thu x2. Phải ghi grain rõ ràng."),
        "tradeoff": vi("Rõ grain tốn thời gian nghe, nhưng tránh lỗi."),
        "changes_when": vi("Nếu tài liệu ghi grain rõ, ai cũng hiểu."),
        "follow_up": vi("Nếu order 1 có 2 line item nhưng query doanh thu per order?"),
        "spoken": vi("Grain không rõ. Dữ liệu ghi 2 dòng cho order 1 (2 line item) nhưng không ghi grain. Tái load → dòng 1 thêm 2 lần → doanh thu x2. Ghi grain rõ ràng."),
    },
    {
        "id": "sys-mo-grain-3", "title": vi("Multiple grain"), "kind": "single",
        "node": P("grain"), "level": M, "skill": "modeling", "minutes": 5,
        "objective": vi("Quyết định multiple grain"),
        "tags": ["topic:grain"],
        "prompt": vi("fact_sales: 500M dòng (grain: one row per line item). Báo cáo 'doanh thu per order' (grain: one row per order, 50M dòng). Tạo bảng riêng hay aggregate?"),
        "hints": [vi("Aggregate 500M mỗi lần chạy chậm"), vi("Tạo bảng riêng fact_order_summary"), vi("ETL aggregate mỗi đêm")],
        "options": [
            opt("Aggregate mỗi lần query. Không bảng riêng.", "Chậm. Mỗi lần sum 500M."),
            opt("Tạo fact_order_summary (order_id, total_amount) từ ETL.", "Đúng. Summary table tốt."),
            opt("Thêm cột total_amount vào fact_sales. Denormalize.", "OK nhưng lặp dữ liệu."),
            opt("Materialized view.", "Có thể nhưng fact_summary rõ ràng."),
        ],
        "correct": [1],
        "explain": vi("Multiple grain: tạo hai bảng. fact_sales (line item), fact_order_summary (order). Aggregate mỗi đêm."),
        "tradeoff": vi("fact_summary lưu thêm, nhưng báo cáo nhanh hơn rất nhiều."),
        "changes_when": vi("Nếu báo cáo per order không hay dùng, không cần summary."),
        "follow_up": vi("fact_order_summary cập nhật bao lâu?"),
        "spoken": vi("Tạo fact_order_summary riêng. ETL aggregate mỗi đêm: sum amount per order. Báo cáo nhanh (50M thay 500M)."),
    },
    {
        "id": "sys-mo-grain-4", "title": vi("Grain & Dimension kết hợp"), "kind": "single",
        "node": P("grain"), "level": M, "skill": "modeling", "minutes": 7,
        "objective": vi("Hiểu grain phù hợp với dimension"),
        "tags": ["topic:grain", "topic:fact-dimension"],
        "prompt": vi("fact_sales: order_id, product_id, store_id, date, amount. dim_employee (employee_id, name, store_id). Thêm employee_id vào fact. Nhưng order có thể phục vụ bởi nhiều nhân viên. Thêm như nào?"),
        "hints": [vi("Grain hiện tại: one row per order"), vi("Nhiều employee → duplicate order row"), vi("Grain thay đổi thành one row per order per employee")],
        "options": [
            opt("Thêm employee_id. Mỗi order ghi 1 employee. Nếu nhiều, lấy employee chính.", "Partial. Mất thông tin employee khác."),
            opt("Thêm employee_id. Nếu order phục vụ 3 employee, fact có 3 dòng (cùng order, khác employee). Grain: one row per order per employee.", "Đúng."),
            opt("Tạo bảng riêng order_employee.", "Có thể. Fact vẫn grain cũ."),
            opt("Không thêm.", "Sai."),
        ],
        "correct": [1],
        "explain": vi("Grain có thể thay đổi. Nếu order phục vụ bởi nhiều employee, thêm dòng riêng cho mỗi employee."),
        "tradeoff": vi("Grain thay đổi → fact lớn hơn."),
        "changes_when": vi("Nếu order luôn phục vụ 1 employee, không thay đổi."),
        "follow_up": vi("Báo cáo doanh thu per employee từ fact này sẽ sai gì?"),
        "spoken": vi("Thêm employee_id. Grain thay đổi: 'one row per order per employee'. Order 1 phục vụ bởi A, B, C → fact có 3 dòng. Amount chia hoặc lặp tùy logic."),
    },
    # SCD questions
    {
        "id": "sys-mo-scd-1", "title": vi("Type 1 vs Type 2"), "kind": "multi",
        "node": P("scd"), "level": J, "skill": "modeling", "minutes": 3,
        "objective": vi("Phân biệt hai loại SCD"),
        "tags": ["topic:scd"],
        "prompt": vi("Khách A đầu ở Hà Nội, sau chuyển Sài Gòn. Báo cáo lịch sử cần chính xác (doanh thu 2025 theo city). Chọn những câu đúng."),
        "hints": [vi("Type 1: ghi đè, nhanh, mất lịch sử"), vi("Type 2: thêm bản mới, giữ lịch sử"), vi("Báo cáo lịch sử → Type 2")],
        "options": [
            opt("Type 1. Nhanh, ghi đè.", "Sai. Mất lịch sử → báo cáo sai."),
            opt("Type 2. Giữ lịch sử. customer_id=1, city='Hanoi', valid_to='2026-01-31'. customer_id=1, city='Ho Chi Minh', valid_from='2026-02-01'.", "Đúng."),
            opt("Lựa chọn Type 1 hoặc 2 tùy báo cáo cần lịch sử hay không.", "Đúng. Trade-off cân nhắc."),
            opt("Thêm cột previous_city. Type 1.", "Không tốt. Vẫn mất lịch sử đầy đủ."),
        ],
        "correct": [1, 2],
        "explain": vi("Type 1: ghi đè, nhanh. Type 2: giữ lịch sử. Chọn phụ thuộc báo cáo có cần lịch sử."),
        "tradeoff": vi("Type 1 nhanh, type 2 chậm nhưng chính xác."),
        "changes_when": vi("Chỉ cần current → type 1 đủ."),
        "follow_up": vi("Query doanh thu khách A năm 2025 bằng type 2 như nào?"),
        "spoken": vi("Type 2 nếu báo cáo cần lịch sử. Type 1 nếu chỉ cần current. Type 2: ghi đè cũ (valid_to), thêm dòng mới (valid_from). Query join date range."),
    },
    {
        "id": "sys-mo-scd-2", "title": vi("SCD cost tradeoff"), "kind": "single",
        "node": P("scd"), "level": M, "skill": "reliability", "minutes": 5,
        "objective": vi("Quyết định type phù hợp"),
        "tags": ["topic:scd"],
        "prompt": vi("dim_customer 1M dòng. 10M update/ngày trên các cột: name, email, phone, address, city, country, job, company, segment. Type 2 → dimension tăng 10x/tháng. Type 1 hay type 2? Có trade-off?"),
        "hints": [vi("Type 2 storage tăng lớn"), vi("Email, phone ít quan trọng lịch sử"), vi("Address, city quan trọng")],
        "options": [
            opt("Type 1 toàn bộ. Nhanh, storage gọn.", "Mất lịch sử. Báo cáo lịch sử sai."),
            opt("Type 2 toàn bộ. Chính xác nhưng dimension 100M trong 3 tháng.", "Chính xác nhưng tốn storage."),
            opt("Type 1 cho email/phone/job. Type 2 cho address/city. Selective.", "Đúng. Tradeoff."),
            opt("Không dùng SCD. Tạo bảng history riêng.", "Partial."),
        ],
        "correct": [2],
        "explain": vi("Selective SCD: type 1 cho cột không quan trọng, type 2 cho cột quan trọng. Balance storage & quality."),
        "tradeoff": vi("Selective phức tạp hơn, nhưng balance giữa storage/quality."),
        "changes_when": vi("Nếu tất cả ít thay đổi → type 1 đủ."),
        "follow_up": vi("Nếu type 2 storage vẫn quá lớn, làm gì?"),
        "spoken": vi("Selective SCD. Type 1 cho email/phone. Type 2 cho address/city. Dimension grow nhưng được kiểm soát."),
    },
    {
        "id": "sys-mo-scd-3", "title": vi("SCD & Fact join"), "kind": "single",
        "node": P("scd"), "level": S, "skill": "reliability", "minutes": 7,
        "objective": vi("Query fact + SCD type 2"),
        "tags": ["topic:scd"],
        "prompt": vi("dim_customer SCD type 2. fact_sales (customer_id, date, amount). Query: 'doanh thu khách A năm 2025 theo city'. Khách A: Hanoi tháng 1-6, Sài Gòn 7-12. Query như nào?"),
        "hints": [vi("Join fact + dim_customer"), vi("Dimension có 2 version của khách A"), vi("Join trên date range: order_date BETWEEN valid_from AND valid_to")],
        "options": [
            opt("SELECT SUM(amount) FROM fact f JOIN dim_customer d ON f.customer_id = d.customer_id WHERE d.is_current = 1", "Sai. Lấy version hiện tại (Sài Gòn)."),
            opt("SELECT d.city, SUM(f.amount) FROM fact f JOIN dim_customer d ON f.customer_id = d.customer_id AND f.date BETWEEN d.valid_from AND d.valid_to WHERE YEAR(f.date) = 2025 GROUP BY d.city", "Đúng. Join date range."),
            opt("SELECT SUM(amount) FROM fact WHERE customer_id = A AND YEAR(date) = 2025", "Sai. Không có city."),
            opt("Thêm snapshot_date trong fact.", "Partial."),
        ],
        "correct": [1],
        "explain": vi("Query SCD type 2: join date range. f.date BETWEEN d.valid_from AND d.valid_to. Mỗi order lấy version dimension đúng thời điểm."),
        "tradeoff": vi("Join date range chậm hơn is_current. Nhưng chính xác."),
        "changes_when": vi("Chỉ cần current → is_current = 1 nhanh."),
        "follow_up": vi("valid_to = NULL sẽ sao?"),
        "spoken": vi("Query: JOIN trên date range. f.date BETWEEN valid_from AND valid_to. Tháng 1-6 lấy Hanoi, 7-12 lấy Sài Gòn. SCD type 2 cần join date range."),
    },
    # Group multi and case
    {
        "id": "sys-mo-warehouse", "title": vi("Design warehouse"), "kind": "single",
        "node": G, "level": M, "skill": "reliability", "minutes": 10,
        "objective": vi("Áp dụng toàn bộ concept"),
        "tags": ["topic:grain", "topic:star-schema", "topic:normalization", "topic:scd"],
        "prompt": vi("Công ty bán điện thoại online. Thiết kế data warehouse. Dữ liệu: orders (order_id, customer_id, store_id, product_id, date, quantity, unit_price, total_price, employee_id). Khách di chuyển, sản phẩm giá thay đổi, nhân viên chuyển cửa hàng. Chọn grain, schema, normalization, SCD type?"),
        "hints": [vi("Grain: chi tiết nhất là gì?"), vi("Star schema: tách product, customer, store, date, employee"), vi("SCD: sản phẩm giá type 2, store/employee type 1")],
        "options": [
            opt("Grain: one row per order. OLTP normalize. Không star schema.", "Sai. OLAP dùng star."),
            opt("Grain: one row per line item. Star: fact_sales + 5 dimension (customer, product, store, date, employee). SCD type 2 cho product (track giá), type 1 cho store.", "Đúng."),
            opt("Grain: one row per product per store per day.", "Có thể nhưng mất detail."),
            opt("Grain: one row per customer per day.", "Quá tổng hợp."),
        ],
        "correct": [1],
        "explain": vi("Grain chi tiết: one row per line item. Star schema + selective SCD."),
        "tradeoff": vi("Detail → fact lớn, storage lớn. Linh hoạt aggregate."),
        "changes_when": vi("Không track lịch sử giá → type 1 đủ."),
        "follow_up": vi("Query doanh thu per product per month?"),
        "spoken": vi("Grain: line item. Star schema. SCD type 2 cho product (track giá), type 1 cho store. Query: sum(unit_price * quantity) group by product, month."),
    },
    {
        "id": "sys-mo-case", "kind": "case", "level": S, "node": G,
        "title": vi("Case: Warehouse end-to-end"), "skill": "tradeoff", "minutes": 25,
        "objective": vi("Thiết kế end-to-end"),
        "tags": ["topic:normalization", "topic:star-schema", "topic:grain", "topic:scd"],
        "prompt": vi("E-commerce (100k product, 10M customer, 1k store). CEO muốn: 1) Real-time dashboard (< 5 phút), 2) Historical analysis (năm nay vs năm ngoái), 3) Predictive (inventory forecast). 2 tuần thiết kế. Mô tả chiến lược: schema, grain, normalization, SCD, ETL."),
        "requirements": [
            [vi("Real-time"), vi("Dashboard < 5 phút")],
            [vi("History"), vi("Track giá sản phẩm, địa chỉ khách")],
            [vi("Storage"), vi("5TB hiện tại, < 10TB")],
            [vi("Volume"), vi("100M orders/năm, 10B line items/năm")],
        ],
        "steps": [
            {
                "kind": "single", "criterion": vi("Chọn grain fact_sales"),
                "points": 15,
                "prompt": vi("Mỗi dòng fact_sales đại diện cái gì?"),
                "options": [
                    opt("One row per order", "Detail thấp. Không fit predictive."),
                    opt("One row per order line item", "Chính xác. 10B dòng/năm."),
                    opt("One row per product per store per day", "Quá tổng hợp."),
                    opt("One row per customer per day", "Quá tổng hợp."),
                ],
                "correct": [1],
            },
            {
                "kind": "single", "criterion": vi("Schema & dimension"),
                "points": 20,
                "prompt": vi("Bao nhiêu dimension? Liệt kê."),
                "options": [
                    opt("20+ dimension tables", "Overkill."),
                    opt("5 dimension: product, customer, store, date, employee", "Đúng."),
                    opt("Flat table, không dimension.", "Sai."),
                    opt("3 dimension: product, customer, date.", "Thiếu store, employee."),
                ],
                "correct": [1],
            },
            {
                "kind": "single", "criterion": vi("SCD strategy"),
                "points": 25,
                "prompt": vi("Giá/address/manager thay đổi. SCD type nào cho mỗi cột?"),
                "options": [
                    opt("Type 1 toàn bộ.", "Mất lịch sử."),
                    opt("Type 2 toàn bộ.", "Storage x10/năm, vượt limit."),
                    opt("Type 2 cho product (giá), type 1 cho store/customer.", "Đúng."),
                    opt("Type 1 cho product, type 2 cho customer.", "Sai. Giá type 2."),
                ],
                "correct": [2],
            },
            {
                "kind": "single", "criterion": vi("ETL & Real-time"),
                "points": 20,
                "prompt": vi("CEO muốn dashboard < 5 phút. 10B dòng. Strategy nào?"),
                "options": [
                    opt("Full ETL mỗi 5 phút.", "Không khả thi."),
                    opt("Incremental ETL: chỉ load dữ liệu mới (2M dòng) mỗi 5 phút.", "Đúng."),
                    opt("Separate real-time layer (Redis cache).", "Có thể. Nhưng warehouse cần incremental."),
                    opt("Dashboard mỗi ngày.", "CEO không chấp nhận."),
                ],
                "correct": [1],
            },
            {
                "kind": "single", "criterion": vi("Storage & Optimization"),
                "points": 20,
                "prompt": vi("2TB/năm → 10TB/5 năm. SCD type 2 tăng size. Tối ưu?"),
                "options": [
                    opt("Compress (Parquet/ORC) + partition (date, region).", "Đúng. Giảm 50-70%."),
                    opt("Mua thêm storage.", "Không best practice."),
                    opt("Archive old data.", "Giảm không đủ."),
                    opt("Aggregation tables.", "Mất detail."),
                ],
                "correct": [0],
            },
        ],
        "explain": vi("Grain detail, star schema, selective SCD, incremental ETL, compression. ~8TB/5 năm."),
        "tradeoff": vi("Detail → storage lớn. Incremental → complex. Trade-off justified."),
    },
]

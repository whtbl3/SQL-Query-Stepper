"""System Design content (spec 067): the Modeling area.

Rewritten 2026-12-05 from official and primary sources (Kimball Group techniques, Microsoft
Learn, AWS, dbt docs). One running example: a home-goods web shop, PostgreSQL as the OLTP
database, 2026. All numbers are illustrative.
"""

from system_content import J, M, S, bilingual, opt, vi

G = "area:modeling"


def P(slug: str) -> str:
    return f"{G}/{slug}"


K = (
    "https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/"
    "kimball-techniques/dimensional-modeling-techniques"
)

SRC_NORMALIZATION_MS = {
    "title": "Description of the database normalization basics (Microsoft Learn)",
    "url": "https://learn.microsoft.com/en-us/office/troubleshoot/access/database-normalization-description",
    "note": "1NF, 2NF, 3NF with examples; why redundant data causes update problems; 3NF is not always practical.",
}
SRC_2NF = {
    "title": "Second normal form (Wikipedia)",
    "url": "https://en.wikipedia.org/wiki/Second_normal_form",
    "note": "Formal definition: no partial dependency on part of a candidate key.",
}
SRC_3NF = {
    "title": "Third normal form (Wikipedia)",
    "url": "https://en.wikipedia.org/wiki/Third_normal_form",
    "note": "No transitive dependency; 'the key, the whole key, and nothing but the key'.",
}
SRC_AWS_OLAP = {
    "title": "What's the difference between OLAP and OLTP? (AWS)",
    "url": "https://aws.amazon.com/compare/the-difference-between-olap-and-oltp/",
    "note": "Purpose, data source, data model, volume and response time of each kind of system.",
}
SRC_IBM_OLAP = {
    "title": "OLAP vs. OLTP: What's the difference? (IBM)",
    "url": "https://www.ibm.com/think/topics/olap-vs-oltp",
    "note": "Overview of transactional and analytical workloads.",
}
SRC_STAR = {
    "title": "Star Schemas and OLAP Cubes (Kimball Group)",
    "url": f"{K}/star-schema-olap-cube/",
    "note": "Facts linked to dimensions by primary/foreign keys; dimensions hold the who, what, where, when, why, how.",
}
SRC_STAR_MS = {
    "title": "Understand star schema and the importance for Power BI (Microsoft Learn)",
    "url": "https://learn.microsoft.com/en-us/power-bi/guidance/star-schema",
    "note": "Fact tables hold dimension keys and measures; dimension tables hold keys and columns to filter and group.",
}
SRC_SNOWFLAKE = {
    "title": "Snowflaked Dimensions (Kimball Group)",
    "url": f"{K}/snowflake-dimension/",
    "note": "Normalized hierarchies are harder to navigate and can slow queries; a flattened dimension holds the same data.",
}
SRC_FLAT = {
    "title": "Denormalized Flattened Dimensions (Kimball Group)",
    "url": f"{K}/denormalized-flattened-dimension/",
    "note": "Put fixed-depth hierarchies into separate attributes on one dimension row.",
}
SRC_CONFORMED = {
    "title": "Conformed Dimensions (Kimball Group)",
    "url": f"{K}/conformed-dimension/",
    "note": "Same column names and contents across fact tables, so reports can drill across.",
}
SRC_ADDITIVE = {
    "title": "Additive, Semi-Additive, and Non-Additive Facts (Kimball Group)",
    "url": f"{K}/additive-semi-additive-non-additive-fact/",
    "note": "Balances do not add up over time; ratios do not add up; store the additive parts.",
}
SRC_FACTLESS = {
    "title": "Factless Fact Tables (Kimball Group)",
    "url": f"{K}/factless-fact-table/",
    "note": "Events with no numeric measure, and coverage tables to find what did not happen.",
}
SRC_DEGENERATE = {
    "title": "Degenerate Dimensions (Kimball Group)",
    "url": f"{K}/degenerate-dimension/",
    "note": "An order or invoice number kept in the fact table with no dimension table.",
}
SRC_SURROGATE = {
    "title": "Dimension Surrogate Keys (Kimball Group)",
    "url": f"{K}/dimension-surrogate-key/",
    "note": "Integer keys owned by the warehouse; natural keys repeat once history is tracked.",
}
SRC_FOUR_STEP = {
    "title": "Four-Step Dimensional Design Process (Kimball Group)",
    "url": f"{K}/four-4-step-design-process/",
    "note": "Business process, grain, dimensions, facts, in that order.",
}
SRC_GRAIN = {
    "title": "Grain (Kimball Group)",
    "url": f"{K}/grain/",
    "note": "What one fact row represents; declare it first; prefer atomic grain; never mix grains in one table.",
}
SRC_TRANSACTION = {
    "title": "Transaction Fact Tables (Kimball Group)",
    "url": f"{K}/transaction-fact-table/",
    "note": "One row per measurement event.",
}
SRC_SNAPSHOT = {
    "title": "Periodic Snapshot Fact Tables (Kimball Group)",
    "url": f"{K}/periodic-snapshot-fact-table/",
    "note": "One row per period; rows exist even when nothing happened.",
}
SRC_TYPE1 = {
    "title": "Type 1: Overwrite (Kimball Group)",
    "url": f"{K}/type-1/",
    "note": "Overwrites the old value and loses history; aggregates must be recomputed.",
}
SRC_TYPE2 = {
    "title": "Type 2: Add New Row (Kimball Group)",
    "url": f"{K}/type-2/",
    "note": "New row and new surrogate key per change; effective date, expiration date, current flag.",
}
SRC_TYPE0 = {
    "title": "Type 0: Retain Original (Kimball Group)",
    "url": f"{K}/type-0/",
    "note": "The value never changes after it is first set.",
}
SRC_TYPE3 = {
    "title": "Type 3: Add New Attribute (Kimball Group)",
    "url": f"{K}/type-3/",
    "note": "Keep the previous value in an extra column.",
}
SRC_LATE_DIM = {
    "title": "Late Arriving Dimensions (Kimball Group)",
    "url": f"{K}/late-arriving-dimension/",
    "note": "Facts can arrive before their dimension rows; create a placeholder dimension row.",
}
SRC_DBT_SNAPSHOT = {
    "title": "Add snapshots to your DAG (dbt docs)",
    "url": "https://docs.getdbt.com/docs/build/snapshots",
    "note": "dbt_valid_from and dbt_valid_to (null for the current row); timestamp or check strategy.",
}


NODES = [
    {
        "id": G,
        "kind": "group",
        "title": vi("Modeling"),
        "summary": bilingual(
            "Chọn bảng và cột cho đúng việc: bảng để ghi giao dịch và bảng để làm báo cáo được thiết kế khác nhau.",
            "Choose tables and columns for the job: tables that record transactions and tables that serve reports are designed differently.",
        ),
        "reading": bilingual(
            """
## Vì sao cần học Modeling

Xét một cửa hàng online bán đồ gia dụng. Ứng dụng bán hàng chạy trên PostgreSQL. Mỗi lần khách đặt hàng, ứng dụng ghi vào bốn bảng: `customers`, `orders`, `order_lines` và `products`. Cách chia bảng này giúp ghi nhanh và không ghi sai.

Rồi phòng kinh doanh hỏi: "Tháng 3 năm 2026, mỗi tỉnh bán được bao nhiêu tiền nồi chiên?" Muốn trả lời, câu query phải nối cả bốn bảng và quét vài triệu dòng. Nếu chạy trên chính database đang nhận đơn, khách đặt hàng sẽ bị chậm theo.

Modeling là việc chọn bảng và cột cho đúng việc. Cùng một dữ liệu, bảng để ghi đơn hàng và bảng để làm báo cáo được thiết kế khác nhau. Phỏng vấn Data Engineer gần như luôn có phần này: vẽ bảng cho một bài toán, nói rõ grain, xử lý khi khách đổi địa chỉ.

## Các chủ đề nối với nhau thế nào

1. **Normalization**: cách chia bảng cho hệ thống ghi dữ liệu, để mỗi thông tin chỉ nằm ở một chỗ.
2. **OLTP và OLAP**: hai loại hệ thống. Một loại ghi giao dịch, một loại phân tích. Vì sao không dùng chung một thiết kế.
3. **Star schema**: thiết kế hay gặp nhất cho hệ thống phân tích. Một bảng fact ở giữa, các bảng dimension xung quanh.
4. **Fact và dimension**: bảng nào chứa số đo, bảng nào chứa mô tả. Số đo nào cộng được, số đo nào không.
5. **Grain**: một dòng trong bảng fact nghĩa là gì. Quyết định này đến trước mọi quyết định khác của bảng fact.
6. **Slowly changing dimension (SCD)**: khi mô tả thay đổi, ví dụ khách chuyển nhà, thì giữ lịch sử hay ghi đè.

Nên học theo đúng thứ tự trên. Các bài dùng chung một cửa hàng và một bộ số liệu: 300.000 khách, 8.000 sản phẩm, khoảng 2 triệu đơn mỗi năm. Các con số này là ví dụ minh họa. Đi hết sáu bài, bạn sẽ thấy một thiết kế đi từ database bán hàng tới kho dữ liệu phân tích.

Liên quan: nhóm pattern Storage có Normalizer và Denormalizer, nói về cùng ý tưởng ở tầng lưu trữ.
""",
            """
## Why modeling matters

Take a web shop that sells home goods. The shop app runs on PostgreSQL. Each order writes to four tables: `customers`, `orders`, `order_lines` and `products`. This split keeps writes fast and correct.

Then the sales team asks: "In March 2026, how much did each province spend on air fryers?" The query has to join all four tables and scan millions of rows. Run it on the database that takes orders, and checkout slows down.

Modeling is choosing tables and columns for the job. The same data is shaped one way for recording orders and another way for reporting. Data Engineer interviews almost always test this: sketch tables for a problem, state the grain, handle a customer who moves.

## How the topics fit together

1. **Normalization**: how to split tables for a system that records data, so each fact lives in one place.
2. **OLTP and OLAP**: two kinds of systems, one records transactions and one analyses them, and why they need different designs.
3. **Star schema**: the most common design for analytics. One fact table in the middle, dimension tables around it.
4. **Facts and dimensions**: which table holds measurements and which holds descriptions; which measures add up and which do not.
5. **Grain**: what one row of a fact table means. It is decided before anything else about the table.
6. **Slowly changing dimensions (SCD)**: when a description changes, such as a customer moving, keep the history or overwrite it.

Read them in this order. Every topic uses the same shop and numbers: 300,000 customers, 8,000 products, about 2 million orders a year. The numbers are illustrative. By the end you will have followed one design from the shop database to an analytics warehouse.

Related: the Storage pattern family covers Normalizer and Denormalizer, the same idea at the storage layer.
""",
        ),
        "subgroups": [
            {
                "label": bilingual("Từ ghi dữ liệu tới phân tích", "From recording to analysis"),
                "items": ["normalization", "oltp-olap"],
            },
            {
                "label": bilingual("Dimensional modeling", "Dimensional modeling"),
                "items": ["star-schema", "fact-dimension", "grain"],
            },
            {
                "label": bilingual("Lịch sử thay đổi", "Tracking change"),
                "items": ["scd"],
            },
        ],
        "sources": [SRC_FOUR_STEP, SRC_STAR, SRC_AWS_OLAP, SRC_NORMALIZATION_MS],
    },
    {
        "id": P("normalization"),
        "kind": "pattern",
        "group": G,
        "title": vi("Normalization (1NF–3NF)"),
        "summary": bilingual(
            "Chia bảng để mỗi thông tin chỉ lưu ở một chỗ, nên sửa một lần là đúng ở mọi nơi.",
            "Split tables so each fact is stored once, and one update fixes it everywhere.",
        ),
        "reading": bilingual(
            """
## Vấn đề: một bảng chứa tất cả

Năm đầu tiên, cửa hàng lưu đơn hàng trong một bảng duy nhất tên `orders_flat`. Mỗi dòng là một sản phẩm trong một đơn. Dòng nào cũng chép lại tên khách, số điện thoại, thành phố, tên sản phẩm và giá.

| order_id | customer_name | phone | city | product_name | quantity | unit_price |
|---|---|---|---|---|---|---|
| 1001 | Lan | 0901 111 222 | Hà Nội | Air fryer 5L | 1 | 1.890.000 |
| 1001 | Lan | 0901 111 222 | Hà Nội | Knife set | 2 | 450.000 |
| 1042 | Lan | 0901 111 222 | Hà Nội | Air fryer 5L | 1 | 1.890.000 |

Chị Lan đã mua 37 dòng hàng trong năm. Tháng 4 chị đổi số điện thoại. Nhân viên sửa 36 dòng và sót một dòng. Từ đó, báo cáo chăm sóc khách hàng thấy chị Lan có hai số điện thoại, và không ai biết số nào đúng.

Đây là **update anomaly**: một thông tin nằm ở nhiều chỗ, nên sửa thiếu một chỗ là dữ liệu tự mâu thuẫn. Bảng này còn hai lỗi nữa. Muốn thêm một sản phẩm mới chưa ai mua thì không có dòng nào để ghi. Xóa đơn duy nhất của một sản phẩm thì mất luôn tên và giá của sản phẩm đó.

## Cách hoạt động: ba bước chia bảng

**Normalization** là cách chia dữ liệu thành nhiều bảng có quan hệ với nhau, để bỏ dữ liệu lặp và các phụ thuộc lộn xộn. Ba mức đầu tiên, gọi là normal form, là đủ cho hầu hết hệ thống.

**1NF (first normal form)**: mỗi ô chỉ chứa một giá trị, và không có nhóm cột lặp. Giả sử bảng `orders` có cột `product_1`, `product_2`, `product_3`. Đơn có bốn sản phẩm thì không có chỗ ghi. Cách sửa là tạo bảng `order_lines`, mỗi sản phẩm của một đơn là một dòng.

**2NF**: mọi cột không phải khóa phải phụ thuộc vào **toàn bộ** khóa, không chỉ một phần. Bảng `order_lines` có khóa gồm hai cột `(order_id, product_id)`. Cột `product_name` chỉ phụ thuộc vào `product_id`, không liên quan gì tới đơn hàng. Đó là partial dependency. Ta chuyển `product_name` sang bảng `products`. Tương tự, `customer_name`, `phone` và `city` chỉ phụ thuộc vào `order_id`, nên chúng chuyển sang bảng `orders`.

Cẩn thận với cột `unit_price`. Giá trong `products` là giá bán hiện tại. Giá trong `order_lines` là giá khách đã trả lúc mua. Hai cột trùng tên nhưng là hai thông tin khác nhau, nên giá lúc mua ở lại `order_lines`.

**3NF**: cột không phải khóa không được phụ thuộc vào một cột không phải khóa khác. Bảng `orders` có `customer_id` và `city`. Thành phố là thông tin của khách, không phải của đơn. Nó phụ thuộc vào `order_id` qua trung gian `customer_id`, gọi là transitive dependency. Ta chuyển `city` sang bảng `customers`. Người ta hay tóm tắt 3NF bằng câu: mỗi cột phải nói về "the key, the whole key, and nothing but the key".

::fig mo-normalization-split

Sau ba bước, số điện thoại của chị Lan chỉ còn ở một dòng trong `customers`. Sửa một lần là mọi đơn hàng đều thấy số mới.

## Điều kiện và giới hạn

Normalization giúp **ghi** an toàn. Cái giá phải trả là khi **đọc**, câu query phải join nhiều bảng. Với ứng dụng bán hàng, mỗi lần chỉ đọc vài dòng theo khóa, nên join không tốn bao nhiêu.

Tài liệu của Microsoft cũng nói thẳng: theo 3NF tới tận cùng không phải lúc nào cũng thực tế. Ví dụ, tách mã bưu chính và thành phố ra bảng riêng thì đúng lý thuyết, nhưng thêm một phép join cho rất ít lợi ích. Nhiều team dừng ở 3NF cho dữ liệu hay thay đổi, và chấp nhận lặp lại ở chỗ dữ liệu gần như không đổi.

## Sai ở đâu

| Thời điểm | Việc xảy ra | Người dùng thấy gì |
|---|---|---|
| 02/04 09:00 | Chị Lan gọi đổi số điện thoại | Chưa có gì sai |
| 02/04 09:10 | Nhân viên sửa 36/37 dòng trong `orders_flat` | Đơn mới hiện số mới |
| 02/04 10:00 | Báo cáo khách hàng chạy | Chị Lan có hai số, hai "khách" khác nhau |
| 15/04 | Tin nhắn giao hàng gửi tới số cũ | Khách không nhận được tin |

## Trade-off và khi nào chọn cách khác

Bảng đã normalize hợp với hệ thống ghi nhiều, đọc ít dòng mỗi lần. Hệ thống báo cáo thì ngược lại: đọc rất nhiều dòng, gần như không sửa. Ở đó người ta **cố ý denormalize**, tức là chép mô tả vào ít bảng hơn để đỡ join. Bài Star schema nói về việc này.

## Phỏng vấn hay hỏi gì

- *"Giải thích 1NF, 2NF, 3NF bằng ví dụ."* Dùng một ví dụ cụ thể như đơn hàng, chỉ ra cột nào phụ thuộc vào cái gì, rồi chuyển nó sang bảng nào.
- *"Khi nào nên denormalize?"* Khi dữ liệu chủ yếu được đọc để phân tích, và chi phí join lớn hơn rủi ro sửa thiếu. Nói rõ là ở hệ thống phân tích, không phải ở database bán hàng.
- *"Giá sản phẩm nên lưu ở đâu?"* Giá hiện tại ở `products`, giá lúc mua ở `order_lines`. Đây là câu bẫy hay gặp.
""",
            """
## The problem: one table holds everything

In its first year the shop kept orders in a single table, `orders_flat`. Each row is one product in one order. Every row repeats the customer name, phone, city, product name and price.

| order_id | customer_name | phone | city | product_name | quantity | unit_price |
|---|---|---|---|---|---|---|
| 1001 | Lan | 0901 111 222 | Hanoi | Air fryer 5L | 1 | 1,890,000 |
| 1001 | Lan | 0901 111 222 | Hanoi | Knife set | 2 | 450,000 |
| 1042 | Lan | 0901 111 222 | Hanoi | Air fryer 5L | 1 | 1,890,000 |

Lan bought 37 order lines that year. In April she changed her phone number. A staff member updated 36 rows and missed one. From then on, the customer care report shows Lan with two phone numbers, and nobody knows which is right.

This is an **update anomaly**: one fact sits in many places, so a partial update leaves the data contradicting itself. The table has two more problems. You cannot add a new product that nobody has bought yet, because there is no row to put it on. Delete the only order of a product and its name and price are gone too.

## How it works: three steps

**Normalization** splits data into related tables to remove repeated data and messy dependencies. The first three levels, called normal forms, are enough for most systems.

**1NF (first normal form)**: each cell holds one value and there are no repeating groups of columns. Suppose `orders` has `product_1`, `product_2`, `product_3`. An order with four products has nowhere to go. The fix is an `order_lines` table with one row per product in an order.

**2NF**: every non-key column depends on the **whole** key, not part of it. `order_lines` has a two-column key, `(order_id, product_id)`. `product_name` depends only on `product_id`; it has nothing to do with the order. That is a partial dependency, so `product_name` moves to `products`. In the same way, `customer_name`, `phone` and `city` depend only on `order_id`, so they move to `orders`.

Watch out for `unit_price`. The price in `products` is today's price. The price in `order_lines` is what the customer paid. Same name, different facts, so the paid price stays in `order_lines`.

**3NF**: a non-key column must not depend on another non-key column. `orders` holds `customer_id` and `city`. The city describes the customer, not the order; it depends on `order_id` only through `customer_id`, a transitive dependency. So `city` moves to `customers`. The usual summary: every column must describe "the key, the whole key, and nothing but the key".

::fig mo-normalization-split

After the three steps, Lan's phone number lives in one row of `customers`. One update, and every order shows the new number.

## Conditions and limits

Normalization makes **writes** safe. The cost shows up on **reads**: queries need joins. A shop app reads a few rows by key at a time, so the joins are cheap.

Microsoft's guide says it plainly: following 3NF all the way is not always practical. Splitting postal codes and cities into their own table is correct in theory but adds a join for little gain. Many teams normalize data that changes and accept repetition where data almost never changes.

## What goes wrong

| When | What happens | What users see |
|---|---|---|
| Apr 2, 09:00 | Lan calls to change her number | Nothing wrong yet |
| Apr 2, 09:10 | Staff update 36 of 37 rows in `orders_flat` | New orders show the new number |
| Apr 2, 10:00 | Customer report runs | Lan has two numbers, as if she were two customers |
| Apr 15 | Delivery text goes to the old number | The customer never gets it |

## Trade-offs and alternatives

Normalized tables suit systems that write a lot and read a few rows at a time. Reporting systems are the opposite: they read huge numbers of rows and rarely update. There, teams **denormalize on purpose**, copying descriptions into fewer tables to avoid joins. The Star schema topic covers this.

## What interviews ask

- *"Explain 1NF, 2NF and 3NF with an example."* Use a concrete case like orders, say which column depends on what, and where it moves.
- *"When should you denormalize?"* When data is mostly read for analysis and join cost outweighs the risk of partial updates. Say it happens in the analytics system, not the shop database.
- *"Where does the product price go?"* Current price in `products`, paid price in `order_lines`. A common trap.
""",
        ),
        "sources": [SRC_NORMALIZATION_MS, SRC_2NF, SRC_3NF],
    },
    {
        "id": P("oltp-olap"),
        "kind": "pattern",
        "group": G,
        "title": vi("OLTP và OLAP"),
        "summary": bilingual(
            "Hệ thống ghi giao dịch và hệ thống phân tích làm hai việc khác nhau, nên được thiết kế và đặt ở hai nơi khác nhau.",
            "Transaction systems and analytics systems do different jobs, so they are designed and run separately.",
        ),
        "reading": bilingual(
            """
## Vấn đề: một câu báo cáo làm chậm cả cửa hàng

Thứ Hai đầu tháng 3 năm 2026, analyst chạy báo cáo doanh thu tháng 2 ngay trên database PostgreSQL của cửa hàng. Câu query join bốn bảng và quét khoảng 400.000 dòng `order_lines`. Nó chạy 40 giây.

Đúng lúc đó đang có khuyến mãi. Bình thường, bước thanh toán mất khoảng 80 millisecond. Trong 40 giây ấy nó lên gần một giây, và một số khách bỏ giỏ hàng. Câu báo cáo không sai, nó chỉ chạy nhầm chỗ.

## Hai loại việc khác nhau

**OLTP** (online transaction processing) là hệ thống ghi giao dịch. Ví dụ: đặt hàng, thanh toán, cập nhật tồn kho. Mỗi thao tác chỉ đụng vài dòng, tìm theo khóa, và phải xong trong vài millisecond. Rất nhiều người làm cùng lúc. Dữ liệu phải luôn đúng: không được trừ tiền hai lần.

**OLAP** (online analytical processing) là hệ thống phân tích. Ví dụ: doanh thu theo tháng, theo tỉnh, theo nhóm hàng. Mỗi câu query đọc rất nhiều dòng nhưng chỉ vài cột, rồi cộng, đếm, nhóm. Một câu có thể chạy vài giây tới vài phút. Ít người dùng hơn, và dữ liệu gần như chỉ được thêm vào, ít khi sửa.

Bài so sánh của AWS tóm tắt khác biệt như sau:

| | OLTP | OLAP |
|---|---|---|
| Việc chính | Ghi và sửa giao dịch | Phân tích, tìm xu hướng |
| Nguồn dữ liệu | Thường là một ứng dụng | Nhiều nguồn, kể cả lịch sử |
| Cách thiết kế bảng | Normalized | Star schema, snowflake schema |
| Dung lượng | Thường tính bằng GB | Thường tính bằng TB trở lên |
| Thời gian trả lời | Millisecond | Vài giây tới vài phút |

## Cách hai hệ thống nối với nhau

Database OLTP thường là **một trong các nguồn** của hệ thống OLAP. Dữ liệu được chép từ PostgreSQL sang kho phân tích theo lịch, ví dụ mỗi đêm hoặc mỗi 15 phút. Cũng có thể chép liên tục bằng change data capture (CDC). Ở kho phân tích, dữ liệu được gom từ nhiều nguồn: database bán hàng, hệ thống thanh toán, file từ đơn vị giao hàng. Sau đó nó được thiết kế lại theo star schema cho dễ đọc.

Nhờ tách ra, câu báo cáo 40 giây chạy trên máy khác. Luồng thanh toán không còn bị ảnh hưởng.

## Điều kiện và giới hạn

Không phải lúc nào cũng cần một kho phân tích riêng. Nếu database nhỏ, báo cáo chạy ít và chỉ cần dữ liệu của một ứng dụng, một **read replica** có thể đủ. Read replica là bản sao chỉ đọc của database chính, được cập nhật liên tục. Báo cáo chạy trên replica sẽ không tranh tài nguyên với primary.

Read replica có giới hạn. Nó vẫn có cấu trúc bảng y hệt OLTP, nên báo cáo vẫn phải join nhiều bảng. Nó chỉ có dữ liệu của một database. Nó cũng chỉ giữ trạng thái hiện tại: khách đổi địa chỉ thì địa chỉ cũ mất luôn. Khi cần gộp nhiều nguồn hoặc giữ lịch sử, bạn cần kho phân tích.

## Sai ở đâu

| Thời điểm | Việc xảy ra | Người dùng thấy gì |
|---|---|---|
| 09:00:00 | Khuyến mãi bắt đầu, 50 đơn mỗi giây | Thanh toán khoảng 80 ms |
| 09:05:00 | Analyst chạy báo cáo tháng 2 trên primary | Chưa thấy gì |
| 09:05:10 | Câu query quét `order_lines`, CPU tăng mạnh | Thanh toán gần 1 giây |
| 09:05:40 | Báo cáo xong | Một số khách đã bỏ giỏ hàng |

## Trade-off và khi nào chọn cách khác

Tách OLAP ra một hệ thống riêng làm luồng bán hàng an toàn hơn. Đổi lại là có thêm một hệ thống cần vận hành, có thêm đường ống chép dữ liệu, và báo cáo luôn trễ hơn dữ liệu thật một khoảng. Khi cần số liệu gần như tức thì, ví dụ dashboard tồn kho từng phút, khoảng trễ này phải được tính trước.

## Phỏng vấn hay hỏi gì

- *"OLTP khác OLAP ở đâu?"* Nói theo kiểu việc: OLTP đọc ghi vài dòng theo khóa, OLAP đọc rất nhiều dòng rồi tổng hợp. Từ đó suy ra thiết kế bảng khác nhau.
- *"Có cần data warehouse không, hay read replica là đủ?"* Hỏi lại số nguồn, nhu cầu lịch sử và độ trễ cho phép, rồi mới chọn.
- *"Dữ liệu đi từ OLTP sang OLAP thế nào?"* Nói về nạp theo lịch hoặc CDC. Nhóm pattern Ingestion có Full Loader, Incremental Loader và Change Data Capture.
""",
            """
## The problem: one report slows the whole shop

On the first Monday of March 2026, an analyst runs the February revenue report directly on the shop's PostgreSQL database. The query joins four tables and scans about 400,000 `order_lines` rows. It runs for 40 seconds.

A promotion is live. Checkout normally takes about 80 milliseconds. During those 40 seconds it climbs to almost a second, and some customers abandon their carts. The report is not wrong. It is running in the wrong place.

## Two different jobs

**OLTP** (online transaction processing) systems record transactions: placing an order, paying, updating stock. Each operation touches a few rows, found by key, and must finish in milliseconds. Many people use it at once. The data must stay correct: never charge twice.

**OLAP** (online analytical processing) systems analyse data: revenue by month, by province, by category. Each query reads many rows but few columns, then sums, counts and groups. A query can take seconds to minutes. Fewer people use it, and data is mostly appended, rarely updated.

AWS summarises the difference like this:

| | OLTP | OLAP |
|---|---|---|
| Main job | Record and update transactions | Analyse, find trends |
| Data source | Usually one application | Many sources, including history |
| Table design | Normalized | Star or snowflake schema |
| Size | Usually gigabytes | Usually terabytes or more |
| Response time | Milliseconds | Seconds to minutes |

## How the two connect

The OLTP database is usually **one of the sources** of the OLAP system. Data is copied from PostgreSQL to the analytics store on a schedule, say nightly or every 15 minutes, or continuously with change data capture (CDC). The analytics store gathers data from many sources (the shop database, the payment system, files from the courier) and reshapes it into a star schema that is easy to read.

With the split, the 40-second report runs on another machine and checkout is untouched.

## Conditions and limits

You do not always need a separate analytics store. If the database is small, reports are rare and only one application's data is needed, a **read replica** can be enough. A read replica is a read-only copy of the main database, kept up to date. Reports on the replica do not compete with the primary.

A replica has limits. It has the same tables as OLTP, so reports still join many tables. It holds one database's data only. And it keeps only the current state: when a customer moves, the old address is gone. When you need several sources or history, you need an analytics store.

## What goes wrong

| When | What happens | What users see |
|---|---|---|
| 09:00:00 | Promotion starts, 50 orders per second | Checkout about 80 ms |
| 09:05:00 | Analyst runs the February report on the primary | Nothing yet |
| 09:05:10 | Query scans `order_lines`, CPU spikes | Checkout near 1 second |
| 09:05:40 | Report finishes | Some customers have left |

## Trade-offs and alternatives

Moving OLAP to its own system protects the shop. The cost is one more system to run, a pipeline to copy data, and reports that lag the live data. When numbers must be near real time, such as a stock dashboard updated every minute, plan for that lag up front.

## What interviews ask

- *"How do OLTP and OLAP differ?"* Answer by workload: OLTP reads and writes a few rows by key; OLAP reads many rows and aggregates. The table designs follow from that.
- *"Do we need a warehouse, or is a read replica enough?"* Ask about the number of sources, the need for history and the acceptable delay, then choose.
- *"How does data get from OLTP to OLAP?"* Scheduled loads or CDC. The Ingestion pattern family covers Full Loader, Incremental Loader and Change Data Capture.
""",
        ),
        "sources": [SRC_AWS_OLAP, SRC_IBM_OLAP],
    },
    {
        "id": P("star-schema"),
        "kind": "pattern",
        "group": G,
        "title": vi("Star schema"),
        "summary": bilingual(
            "Một bảng fact chứa số đo ở giữa, các bảng dimension chứa mô tả xung quanh. Mỗi câu báo cáo chỉ cần join một bước.",
            "A fact table of measurements in the middle, dimension tables of descriptions around it; every report joins one step out.",
        ),
        "reading": bilingual(
            """
## Vấn đề: báo cáo phải đi qua quá nhiều bảng

Kho phân tích của cửa hàng đã có dữ liệu chép từ PostgreSQL, nhưng vẫn giữ nguyên cấu trúc của database bán hàng. Muốn biết doanh thu nồi chiên theo tỉnh, câu query phải đi `order_lines` → `orders` → `customers` → `addresses` → `provinces`, rồi thêm `products` → `categories`. Bảy bảng. Người dùng công cụ BI không biết phải nối thế nào, và mỗi người nối một kiểu nên ra mỗi người một con số.

## Cách hoạt động

**Star schema** chia bảng thành hai loại. Kimball mô tả như sau: dữ liệu được tách thành **số đo** và **ngữ cảnh mô tả**. Ngữ cảnh mô tả là ai, cái gì, ở đâu, khi nào, vì sao, như thế nào.

- **Bảng fact** chứa các sự kiện cần đo. Ở cửa hàng, đó là `fact_order_line`, mỗi dòng là một sản phẩm trong một đơn. Bảng này có các cột khóa trỏ tới dimension và các cột số đo như `quantity`, `net_amount`.
- **Bảng dimension** mô tả các đối tượng: `dim_customer`, `dim_product`, `dim_date`. Mỗi bảng có một cột khóa và nhiều cột dùng để lọc, nhóm: tên tỉnh, nhóm hàng, tháng, quý.

Bảng fact nằm giữa, các dimension xếp quanh, nhìn giống ngôi sao nên có tên star schema.

::fig mo-star-layout

Điểm khác với database bán hàng: dimension được **denormalize**. `dim_product` chứa luôn `category_name` và `department_name`, không tách ra bảng `categories` riêng. `dim_customer` chứa luôn `province`. Nhờ vậy câu báo cáo chỉ cần join từ fact sang mỗi dimension đúng một bước:

```sql
SELECT c.province, SUM(f.net_amount) AS revenue
FROM fact_order_line AS f
JOIN dim_customer AS c ON c.customer_key = f.customer_key
JOIN dim_product AS p ON p.product_key = f.product_key
JOIN dim_date AS d ON d.date_key = f.date_key
WHERE p.category_name = 'Air fryer'
  AND d.year_month = '2026-03'
GROUP BY c.province;
```

Ai viết câu này cũng nối giống nhau, nên ra cùng một con số.

## Điều kiện và giới hạn

Dimension chấp nhận dữ liệu lặp. Tên nhóm hàng "Nhà bếp" lặp lại ở hàng nghìn dòng của `dim_product`. Điều này chấp nhận được vì hai lý do. Bảng dimension thường nhỏ: 8.000 sản phẩm, 300.000 khách, so với hàng triệu dòng fact. Và dimension được nạp bằng pipeline, không ai sửa tay, nên không có chuyện sửa sót như ở bài Normalization.

Nếu tách hierarchy của dimension ra nhiều bảng (sản phẩm → nhóm hàng → ngành hàng), ta có **snowflake schema**. Kimball khuyên tránh cách này: người dùng khó hiểu, khó tự viết query, và query có thể chậm hơn. Một dimension phẳng chứa đúng chừng ấy thông tin.

## Sai ở đâu

| Thời điểm | Việc xảy ra | Người dùng thấy gì |
|---|---|---|
| Tuần 1 | Kho phân tích giữ nguyên 7 bảng của OLTP | Analyst A nối qua `orders.shipping_province` |
| Tuần 1 | Analyst B nối qua `customers.province` | Hai báo cáo doanh thu theo tỉnh lệch nhau 6% |
| Tuần 2 | Họp để tìm con số đúng | Mất hai ngày tranh luận |
| Tuần 3 | Dựng star schema, `province` chỉ còn ở `dim_customer` | Chỉ còn một đường nối, một con số |

## Trade-off và khi nào chọn cách khác

Star schema dễ đọc và nhanh với báo cáo, nhưng tốn công dựng và duy trì pipeline nạp dimension. Snowflake tiết kiệm chỗ hơn một chút và hợp khi một hierarchy rất lớn được nhiều dimension dùng chung. Với phần lớn kho dữ liệu, cái lợi đó không đáng so với việc người dùng khó đọc.

## Phỏng vấn hay hỏi gì

- *"Vẽ star schema cho một cửa hàng online."* Nói grain của fact trước, rồi mới liệt kê dimension và số đo.
- *"Star khác snowflake thế nào? Chọn cái nào?"* Snowflake normalize dimension. Mặc định chọn star vì dễ dùng; nêu trường hợp ngoại lệ nếu có.
- *"Vì sao dimension được phép lặp dữ liệu?"* Vì nó nhỏ, được nạp bằng pipeline, và đổi lại câu query đơn giản hơn nhiều.
""",
            """
## The problem: reports walk through too many tables

The shop's analytics store has data copied from PostgreSQL, but in the same shape as the shop database. To get air fryer revenue by province, a query walks `order_lines` → `orders` → `customers` → `addresses` → `provinces`, plus `products` → `categories`. Seven tables. BI users do not know how to join them, each person joins differently, and each gets a different number.

## How it works

**Star schema** sorts tables into two kinds. Kimball puts it this way: data is split into **measurements** and **descriptive context**, the who, what, where, when, why and how.

- A **fact table** holds the events being measured. In the shop it is `fact_order_line`, one row per product in an order. It has key columns pointing to dimensions and measure columns such as `quantity` and `net_amount`.
- **Dimension tables** describe things: `dim_customer`, `dim_product`, `dim_date`. Each has one key column and many columns to filter and group by: province, category, month, quarter.

The fact table sits in the middle with dimensions around it, like a star.

::fig mo-star-layout

The difference from the shop database: dimensions are **denormalized**. `dim_product` holds `category_name` and `department_name` itself, with no separate `categories` table. `dim_customer` holds `province`. So a report joins from the fact to each dimension exactly one step:

```sql
SELECT c.province, SUM(f.net_amount) AS revenue
FROM fact_order_line AS f
JOIN dim_customer AS c ON c.customer_key = f.customer_key
JOIN dim_product AS p ON p.product_key = f.product_key
JOIN dim_date AS d ON d.date_key = f.date_key
WHERE p.category_name = 'Air fryer'
  AND d.year_month = '2026-03'
GROUP BY c.province;
```

Everyone writes the join the same way, so everyone gets the same number.

## Conditions and limits

Dimensions accept repetition. The category name "Kitchen" repeats on thousands of `dim_product` rows. That is fine for two reasons. Dimensions are usually small: 8,000 products and 300,000 customers against millions of fact rows. And dimensions are loaded by a pipeline, not edited by hand, so the partial-update problem from the Normalization topic does not arise.

Split a dimension's hierarchy into several tables (product → category → department) and you get a **snowflake schema**. Kimball advises against it: users find it hard to understand and query, and it can be slower. A flat dimension holds exactly the same information.

## What goes wrong

| When | What happens | What users see |
|---|---|---|
| Week 1 | The analytics store keeps OLTP's 7 tables | Analyst A joins through `orders.shipping_province` |
| Week 1 | Analyst B joins through `customers.province` | The two province reports differ by 6% |
| Week 2 | Meeting to find the right number | Two days of debate |
| Week 3 | Star schema built; `province` lives only in `dim_customer` | One join path, one number |

## Trade-offs and alternatives

A star schema is easy to read and fast for reports, but takes work to build and to keep the dimension pipelines running. A snowflake saves a little space and can suit a very large hierarchy shared by several dimensions. For most warehouses that gain is not worth the harder reading.

## What interviews ask

- *"Draw a star schema for a web shop."* State the fact table's grain first, then list dimensions and measures.
- *"Star or snowflake?"* A snowflake normalizes dimensions. Default to star for ease of use; name any exception.
- *"Why may dimensions repeat data?"* They are small, loaded by pipelines, and in return queries get much simpler.
""",
        ),
        "sources": [SRC_STAR, SRC_STAR_MS, SRC_SNOWFLAKE, SRC_FLAT],
    },
    {
        "id": P("fact-dimension"),
        "kind": "pattern",
        "group": G,
        "title": vi("Fact và dimension"),
        "summary": bilingual(
            "Bảng fact giữ khóa và số đo của sự kiện, bảng dimension giữ mô tả. Biết số đo nào cộng được thì báo cáo không sai.",
            "Fact tables hold keys and measures of events; dimension tables hold descriptions. Knowing which measures add up keeps reports right.",
        ),
        "reading": bilingual(
            """
## Vấn đề: một bảng fact "tiện tay" chứa thêm tên khách

Khi dựng `fact_order_line`, một bạn trong team thêm luôn `customer_name` và `customer_city` vào bảng fact. Lý do là "đỡ phải join". Ba tháng sau, bảng có 1,2 triệu dòng. Chị Lan chuyển từ Hà Nội vào Đà Nẵng. Pipeline chỉ cập nhật thành phố của các dòng mới. 37 dòng cũ vẫn ghi Hà Nội, và không ai quyết định được đó là lỗi hay là lịch sử.

Lỗi ở đây là trộn hai loại thông tin vào một bảng. Muốn tránh, cần biết rõ mỗi loại bảng chứa gì.

## Cách hoạt động

**Bảng fact** ghi lại các sự kiện đo được của một quy trình kinh doanh: một dòng hàng được bán, một lần thanh toán, một lần nhập kho. Theo Microsoft Learn, bảng fact chứa hai loại cột:

- **Cột khóa dimension**, ví dụ `customer_key`, `product_key`, `date_key`. Chúng cho biết sự kiện xảy ra với ai, cái gì, khi nào.
- **Cột số đo** (measure), ví dụ `quantity`, `net_amount`, `discount_amount`. Đây là những con số sẽ được cộng, đếm, tính trung bình.

**Bảng dimension** mô tả các đối tượng tham gia sự kiện. `dim_customer` có tên, thành phố, hạng thành viên. `dim_product` có tên, nhóm hàng, thương hiệu. Các cột này dùng để lọc và nhóm khi làm báo cáo.

Quy tắc ngắn gọn: **cột mô tả nằm ở dimension, bảng fact chỉ giữ khóa trỏ tới nó**. Tên và thành phố của chị Lan nằm ở một dòng trong `dim_customer`. Bảng fact chỉ ghi `customer_key = 4821`.

Có một ngoại lệ hay gặp là `order_number`. Nó không có thêm mô tả nào để tách ra bảng riêng, nhưng vẫn cần để nhóm các dòng của cùng một đơn. Kimball gọi nó là **degenerate dimension**: một cột khóa nằm ngay trong bảng fact và không có bảng dimension đi kèm.

## Số đo nào cộng được

Kimball chia số đo thành ba loại:

| Loại | Ví dụ | Cộng được theo |
|---|---|---|
| Additive | `net_amount`, `quantity` | Mọi dimension |
| Semi-additive | Tồn kho cuối ngày, số dư tài khoản | Mọi dimension trừ thời gian |
| Non-additive | Tỷ lệ giảm giá, biên lợi nhuận % | Không cộng được |

Ví dụ semi-additive: kho có 120 nồi chiên cuối ngày 1 và 110 nồi cuối ngày 2. Cộng hai ngày ra 230 là vô nghĩa. Tồn kho của tháng là số cuối kỳ, hoặc trung bình các ngày.

Với số đo non-additive, Kimball khuyên lưu các **thành phần cộng được**, rồi tính tỷ lệ ở bước cuối. Đừng lưu `discount_pct` rồi lấy trung bình. Hãy lưu `discount_amount` và `gross_amount`, cộng từng cột, rồi mới chia.

::fig mo-additive-measures

## Điều kiện và giới hạn

Không phải sự kiện nào cũng có số đo. Khách xem một sản phẩm, học viên dự một buổi học, đều là sự kiện nhưng không có con số đi kèm. Kimball gọi bảng ghi những sự kiện này là **factless fact table**: chỉ có các cột khóa. Báo cáo đếm số dòng.

## Sai ở đâu

| Thời điểm | Việc xảy ra | Người dùng thấy gì |
|---|---|---|
| Tháng 1 | `fact_order_line` có thêm `customer_city` | Báo cáo theo thành phố chạy nhanh |
| 10/04 | Chị Lan chuyển vào Đà Nẵng, chỉ dòng mới đổi | Một khách nằm ở hai thành phố |
| 30/04 | Báo cáo trung bình `discount_pct` theo tháng | Tỷ lệ giảm giá 12%, kế toán tính ra 7% |
| Tháng 5 | Tách thành phố về `dim_customer`, lưu `discount_amount` | Hai con số khớp nhau |

Tỷ lệ 12% sai vì lấy trung bình cộng các tỷ lệ. Đơn 50.000 đồng giảm 40% được tính nặng ngang đơn 5 triệu đồng giảm 5%.

## Trade-off và khi nào chọn cách khác

Tách mô tả ra dimension thì mỗi báo cáo phải join. Bù lại, mô tả chỉ đổi ở một chỗ, và bạn tự quyết định giữ lịch sử hay không, như ở bài SCD. Một số công cụ BI hoặc kho dữ liệu dạng cột chấp nhận một bảng rất rộng đã join sẵn (one big table) để đọc nhanh. Bảng đó nên được **sinh ra từ** star schema, không thay thế nó.

## Phỏng vấn hay hỏi gì

- *"Cột này đặt ở fact hay dimension?"* Hỏi: nó là con số để tổng hợp, hay mô tả để lọc và nhóm?
- *"Tồn kho có cộng theo ngày được không?"* Không, đó là semi-additive. Nói cách tính đúng: số cuối kỳ hoặc trung bình.
- *"Lưu tỷ lệ phần trăm thế nào?"* Lưu tử số và mẫu số, cộng rồi mới chia.
""",
            """
## The problem: a "handy" fact table with customer names in it

While building `fact_order_line`, a teammate added `customer_name` and `customer_city` to the fact table "to skip a join". Three months later the table has 1.2 million rows. Lan moves from Hanoi to Da Nang. The pipeline only sets the new city on new rows. Her 37 old rows still say Hanoi, and nobody can decide whether that is a bug or history.

The mistake is mixing two kinds of information in one table. To avoid it, be clear about what each kind of table holds.

## How it works

A **fact table** records the measurable events of a business process: an order line sold, a payment, a stock receipt. Per Microsoft Learn, it holds two kinds of columns:

- **Dimension key columns**, such as `customer_key`, `product_key`, `date_key`. They say who, what and when.
- **Measure columns**, such as `quantity`, `net_amount`, `discount_amount`. These are the numbers you sum, count and average.

**Dimension tables** describe the things involved in events. `dim_customer` has name, city, membership tier. `dim_product` has name, category, brand. These columns are for filtering and grouping.

The short rule: **descriptive columns live in dimensions; the fact table only keeps the key that points to them.** Lan's name and city sit in one row of `dim_customer`. The fact table only records `customer_key = 4821`.

A common exception is `order_number`. It has no further description to split out, but you still need it to group the lines of one order. Kimball calls it a **degenerate dimension**: a key column kept in the fact table with no dimension table behind it.

## Which measures add up

Kimball sorts measures into three kinds:

| Kind | Examples | Can be summed across |
|---|---|---|
| Additive | `net_amount`, `quantity` | Every dimension |
| Semi-additive | End-of-day stock, account balance | Every dimension except time |
| Non-additive | Discount rate, margin % | Nothing |

Semi-additive example: the warehouse holds 120 air fryers at the end of day 1 and 110 at the end of day 2. Adding them to 230 is meaningless. Stock for the month is the closing figure, or the daily average.

For non-additive measures, Kimball advises storing the **additive parts** and computing the ratio last. Do not store `discount_pct` and average it. Store `discount_amount` and `gross_amount`, sum each, then divide.

::fig mo-additive-measures

## Conditions and limits

Not every event has a number. A customer viewing a product, a student attending a class: both are events with nothing to measure. Kimball calls a table of such events a **factless fact table**: key columns only. Reports count rows.

## What goes wrong

| When | What happens | What users see |
|---|---|---|
| January | `fact_order_line` gains `customer_city` | City reports run fast |
| Apr 10 | Lan moves to Da Nang; only new rows change | One customer in two cities |
| Apr 30 | Report averages `discount_pct` by month | Discount rate 12%; finance gets 7% |
| May | City moves to `dim_customer`; `discount_amount` stored | The two numbers agree |

The 12% is wrong because it averages rates. A 50,000-dong order at 40% off weighs as much as a 5-million-dong order at 5% off.

## Trade-offs and alternatives

Keeping descriptions in dimensions means every report joins. In return, a description changes in one place, and you choose whether to keep history, as the SCD topic shows. Some BI tools and columnar warehouses accept one very wide pre-joined table ("one big table") for fast reads. That table should be **built from** the star schema, not replace it.

## What interviews ask

- *"Does this column go in the fact or the dimension?"* Ask: is it a number to aggregate, or a description to filter and group by?
- *"Can stock be summed across days?"* No, it is semi-additive. Give the right calculation: closing figure or average.
- *"How do you store a percentage?"* Store numerator and denominator; sum, then divide.
""",
        ),
        "sources": [SRC_STAR_MS, SRC_ADDITIVE, SRC_DEGENERATE, SRC_FACTLESS],
    },
    {
        "id": P("grain"),
        "kind": "pattern",
        "group": G,
        "title": vi("Grain"),
        "summary": bilingual(
            "Grain nói một dòng trong bảng fact nghĩa là gì. Chốt grain trước, rồi mới chọn dimension và số đo.",
            "The grain says what one fact row means. Settle it first, then choose dimensions and measures.",
        ),
        "reading": bilingual(
            """
## Vấn đề: một bảng, hai nghĩa của "một dòng"

Bảng `fact_sales` của cửa hàng ban đầu mỗi dòng là một **dòng hàng** trong đơn. Về sau có người thêm cột `shipping_fee`, phí giao hàng 30.000 đồng của cả đơn, và chép con số đó vào mọi dòng hàng. Một đơn ba sản phẩm thì phí giao hàng hiện ba lần. Báo cáo "tổng phí giao hàng tháng 3" ra 2,1 tỷ đồng. Hóa đơn thật của đơn vị giao hàng là 0,9 tỷ.

Không ai viết sai câu SQL. Bảng đã chứa số đo ở hai mức chi tiết khác nhau: dòng hàng và đơn hàng.

## Cách hoạt động

**Grain** là câu trả lời cho câu hỏi: một dòng trong bảng fact đại diện cho cái gì? Kimball gọi việc khai báo grain là bước quan trọng nhất của thiết kế. Grain là một cam kết: mọi dimension và số đo thêm vào bảng đều phải khớp với nó.

Quy trình bốn bước của Kimball đặt grain ở bước hai:

1. Chọn **quy trình kinh doanh**: bán hàng.
2. Khai báo **grain**: một dòng là một sản phẩm trong một đơn hàng.
3. Chọn **dimension** khớp với grain: ngày đặt, khách, sản phẩm, kênh bán.
4. Chọn **số đo** khớp với grain: số lượng, tiền hàng, tiền giảm của dòng đó.

Grain nên viết bằng lời nghiệp vụ, không phải bằng tên cột. "Một dòng là một sản phẩm trong một đơn hàng" dễ kiểm tra hơn "khóa là `(order_id, product_id)`".

Phí giao hàng không khớp grain dòng hàng, vì nó thuộc về cả đơn. Có hai cách đúng. Cách thứ nhất: làm một bảng fact riêng ở grain đơn hàng. Cách thứ hai: **phân bổ** phí xuống từng dòng theo một quy tắc rõ ràng, ví dụ theo tỷ lệ tiền hàng, để tổng các dòng đúng bằng phí của đơn. Kimball nói rõ: các grain khác nhau phải nằm ở các bảng khác nhau, không trộn trong một bảng fact.

::fig mo-grain-levels

## Atomic grain và bảng tổng hợp

**Atomic grain** là mức chi tiết thấp nhất mà quy trình ghi lại được. Với bán hàng, đó là dòng hàng. Kimball khuyên bắt đầu từ atomic grain. Lý do: dữ liệu càng chi tiết thì càng trả lời được những câu hỏi chưa ai nghĩ tới. Bảng tổng hợp theo ngày rất nhanh, nhưng nó đã ngầm đoán trước người dùng sẽ hỏi gì. Hôm sau có người hỏi "giờ nào trong ngày bán chạy nhất?" là không trả lời được.

Ngoài bảng theo sự kiện (transaction fact), còn có **periodic snapshot**. Mỗi dòng của nó tóm tắt một kỳ, ví dụ tồn kho của mỗi sản phẩm vào cuối mỗi ngày. Grain lúc này là kỳ, không phải từng giao dịch. Dòng vẫn có kể cả khi hôm đó không có gì xảy ra.

## Điều kiện và giới hạn

Atomic grain tốn chỗ: khoảng 5 triệu dòng mỗi năm cho cửa hàng, so với 8.000 sản phẩm × 365 ngày = 2,9 triệu dòng nếu tổng hợp theo ngày. Ở các hệ thống lớn hơn nhiều, người ta vẫn giữ bảng atomic và dựng thêm **bảng tổng hợp** để tăng tốc. Mỗi bảng có grain riêng của nó.

## Sai ở đâu

| Thời điểm | Việc xảy ra | Người dùng thấy gì |
|---|---|---|
| Tháng 1 | `fact_sales` ở grain dòng hàng | Doanh thu đúng |
| Tháng 2 | Thêm `shipping_fee` cấp đơn vào mọi dòng | Chưa ai để ý |
| 01/04 | Báo cáo tổng phí giao hàng tháng 3 | 2,1 tỷ, hóa đơn thật 0,9 tỷ |
| 02/04 | Tách `fact_order` ở grain đơn hàng | Phí giao hàng khớp hóa đơn |

## Trade-off và khi nào chọn cách khác

Phân bổ phí xuống dòng hàng giúp mọi số đo nằm trong một bảng. Nhưng quy tắc phân bổ là một lựa chọn kinh doanh, phải được thống nhất và ghi lại. Bảng riêng ở grain đơn hàng thì không phải chọn quy tắc, nhưng báo cáo cần ghép hai bảng.

## Phỏng vấn hay hỏi gì

- *"Grain của bảng này là gì?"* Trả lời bằng một câu "một dòng là…". Đây thường là câu đầu tiên của mọi bài thiết kế bảng.
- *"Phí giao hàng của cả đơn đặt ở đâu?"* Bảng riêng ở grain đơn, hoặc phân bổ theo quy tắc rõ ràng. Không chép lặp.
- *"Vì sao không lưu sẵn tổng theo ngày cho nhanh?"* Có thể lưu thêm, nhưng giữ bảng atomic làm gốc.
""",
            """
## The problem: one table, two meanings of "one row"

The shop's `fact_sales` started with one row per **order line**. Later someone added `shipping_fee`, the 30,000-dong delivery fee for the whole order, and copied it onto every line. An order with three products shows the fee three times. The "total shipping fees for March" report says 2.1 billion dong. The courier's actual invoice is 0.9 billion.

Nobody wrote bad SQL. The table holds measures at two levels of detail: order line and order.

## How it works

**Grain** answers one question: what does a single fact row represent? Kimball calls declaring the grain the pivotal step of the design. It is a contract: every dimension and measure added to the table must match it.

Kimball's four-step process puts grain second:

1. Pick the **business process**: sales.
2. Declare the **grain**: one row per product in an order.
3. Choose **dimensions** that match the grain: order date, customer, product, channel.
4. Choose **measures** that match the grain: quantity, amount and discount for that line.

Write the grain in business words, not column names. "One row per product in an order" is easier to check than "key is `(order_id, product_id)`".

The shipping fee does not match the order-line grain; it belongs to the whole order. There are two correct options. One: a separate fact table at order grain. Two: **allocate** the fee to lines with a clear rule, say in proportion to line amount, so the lines add up to the order's fee. Kimball is explicit: different grains go in different tables, never mixed in one fact table.

::fig mo-grain-levels

## Atomic grain and summary tables

**Atomic grain** is the lowest level of detail the process captures. For sales, that is the order line. Kimball advises starting there, because detailed data can answer questions nobody has thought of yet. A daily summary is fast, but it guesses in advance what people will ask. The next day someone asks "which hour sells best?" and it cannot answer.

Besides event-level (transaction) facts, there is the **periodic snapshot**. Each row summarises a period, such as the stock of each product at the end of each day. The grain is the period, not each transaction, and a row exists even on days when nothing happened.

## Conditions and limits

Atomic grain takes space: about 5 million rows a year for the shop, against 8,000 products × 365 days = 2.9 million rows for a daily summary. Much larger systems still keep the atomic table and add **summary tables** for speed. Each table has its own grain.

## What goes wrong

| When | What happens | What users see |
|---|---|---|
| January | `fact_sales` at order-line grain | Revenue is right |
| February | Order-level `shipping_fee` copied to every line | Nobody notices |
| Apr 1 | March shipping fee report | 2.1 billion vs a 0.9 billion invoice |
| Apr 2 | `fact_order` split out at order grain | Fees match the invoice |

## Trade-offs and alternatives

Allocating the fee to lines keeps every measure in one table, but the allocation rule is a business choice that must be agreed and written down. A separate order-grain table needs no rule, but reports must combine two tables.

## What interviews ask

- *"What is the grain of this table?"* Answer with one sentence, "one row per…". It is usually the first question of any table design.
- *"Where does an order-level shipping fee go?"* A separate order-grain table, or allocation by a clear rule. Never copy it.
- *"Why not store daily totals for speed?"* You can add them, but keep the atomic table as the base.
""",
        ),
        "sources": [SRC_GRAIN, SRC_FOUR_STEP, SRC_TRANSACTION, SRC_SNAPSHOT],
    },
    {
        "id": P("scd"),
        "kind": "pattern",
        "group": G,
        "title": vi("Slowly changing dimension (SCD)"),
        "summary": bilingual(
            "Khi mô tả trong dimension thay đổi, chọn ghi đè (type 1) hay thêm dòng mới để giữ lịch sử (type 2), cho từng cột.",
            "When a dimension attribute changes, choose per column: overwrite it (type 1) or add a new row to keep history (type 2).",
        ),
        "reading": bilingual(
            """
## Vấn đề: khách chuyển nhà, doanh thu cũ chuyển theo

Chị Lan mua hàng ở Hà Nội từ năm 2024. Tháng 4 năm 2026, chị chuyển vào Đà Nẵng, và pipeline ghi đè `city` trong `dim_customer`. Sáng hôm sau, 14 triệu đồng chị mua năm 2025 đã tính sang Đà Nẵng. Báo cáo năm 2025 đã gửi cho ban giám đốc từ tháng 1 không còn khớp với báo cáo chạy lại.

Mô tả trong dimension đổi chậm và không theo lịch: khách đổi địa chỉ, sản phẩm đổi nhóm hàng. Kimball gọi đây là **slowly changing dimension**.

## Cách hoạt động

**Type 1: ghi đè.** Giá trị cũ trong dòng dimension bị thay bằng giá trị mới. Dimension chỉ có một dòng cho mỗi khách. Mọi dòng fact, cũ lẫn mới, đều thấy giá trị mới, vì chúng trỏ cùng một khóa. Kimball nói rõ: cách này **xóa lịch sử**. Nó dễ làm, không thêm dòng. Nhưng các bảng tổng hợp đã tính theo giá trị cũ phải được tính lại. Lưu ý: bảng fact không bị sửa gì, chỉ một dòng dimension thay đổi.

Type 1 hợp với cột mà lịch sử không có nghĩa: sửa lỗi chính tả trong tên, số điện thoại mới.

**Type 2: thêm dòng mới.** Khi giá trị đổi, dòng cũ được đóng lại và một dòng mới được thêm vào. Mỗi dòng có **surrogate key** riêng, một số nguyên do kho dữ liệu tự cấp. Kimball yêu cầu tối thiểu ba cột thêm: ngày bắt đầu hiệu lực, ngày hết hiệu lực, và cờ dòng hiện tại.

| customer_key | customer_id | city | valid_from | valid_to | is_current |
|---|---|---|---|---|---|
| 4821 | C-1077 | Hà Nội | 2024-02-10 | 2026-04-10 | false |
| 9310 | C-1077 | Đà Nẵng | 2026-04-10 | 9999-12-31 | true |

`customer_id` là mã khách từ hệ thống bán hàng, gọi là natural key. Nó giống nhau ở cả hai dòng. `customer_key` khác nhau. Đơn hàng trước ngày 10/04 trỏ tới 4821, đơn sau đó trỏ tới 9310. Báo cáo năm 2025 vẫn tính 14 triệu cho Hà Nội, và chạy lại bao nhiêu lần cũng ra số cũ.

::fig mo-scd2-rows

Đây là lý do Kimball nói không dùng natural key làm khóa chính của dimension: khi giữ lịch sử, một natural key có nhiều dòng.

Pipeline nạp fact phải tìm đúng dòng: dòng của khách mà ngày đặt hàng nằm trong khoảng `valid_from` tới `valid_to`. Nếu chỉ lấy dòng `is_current`, đơn đến trễ sẽ trỏ sai.

**Các type khác**, để biết tên khi được hỏi: type 0 giữ nguyên giá trị đầu tiên và không bao giờ đổi, ví dụ ngày đăng ký. Type 3 thêm một cột "giá trị trước đó", chỉ giữ được một lần thay đổi.

## Làm bằng công cụ

dbt có **snapshot** làm type 2 sẵn. Bạn chọn khóa (`unique_key`) và cách phát hiện thay đổi. Chiến lược `timestamp` dựa vào cột `updated_at`. Chiến lược `check` so sánh các cột bạn liệt kê. dbt tự thêm `dbt_valid_from` và `dbt_valid_to`, trong đó `dbt_valid_to` để trống ở dòng hiện tại.

## Điều kiện và giới hạn

Chọn type theo **từng cột**, không theo cả bảng. Trong `dim_customer`, `city` và `membership_tier` dùng type 2 vì báo cáo cần biết giá trị lúc mua. `phone` và lỗi chính tả trong `full_name` dùng type 1. Cột nào đổi rất thường xuyên, ví dụ điểm tích lũy đổi sau mỗi đơn, thì không nên đưa vào type 2, vì dimension sẽ phình rất nhanh.

Đôi khi fact đến trước dimension, ví dụ đơn của một khách vừa đăng ký mà dòng khách chưa nạp kịp. Kimball gọi đây là **late arriving dimension**: tạo tạm một dòng dimension mang natural key, rồi điền mô tả khi dữ liệu đến.

## Sai ở đâu

| Thời điểm | Việc xảy ra | Người dùng thấy gì |
|---|---|---|
| 15/01/2026 | Gửi báo cáo doanh thu 2025 theo thành phố | Hà Nội 4,20 tỷ |
| 10/04/2026 | Chị Lan chuyển vào Đà Nẵng, `city` bị ghi đè (type 1) | Chưa thấy gì |
| 11/04/2026 | Chạy lại báo cáo 2025 | Hà Nội 4,186 tỷ, lệch với bản đã gửi |
| 12/04/2026 | Chuyển `city` sang type 2, nạp lại lịch sử | Báo cáo 2025 ổn định |

## Trade-off và khi nào chọn cách khác

Type 2 giữ lịch sử đúng nhưng dimension lớn hơn, pipeline phức tạp hơn, và câu hỏi "khách ở đâu bây giờ" phải lọc `is_current`. Type 1 đơn giản nhưng không xem lại được quá khứ. Một số team giữ cả hai: type 2 cho báo cáo theo thời điểm, cộng một cột "giá trị hiện tại" chép lên mọi dòng của khách.

## Phỏng vấn hay hỏi gì

- *"SCD type 1 và type 2 khác nhau thế nào?"* Ghi đè và mất lịch sử, với thêm dòng có surrogate key và khoảng hiệu lực. Nói rõ bảng fact không bị sửa trong cả hai trường hợp.
- *"Fact nối tới dòng nào của dimension type 2?"* Dòng có khoảng hiệu lực chứa ngày của sự kiện, không phải dòng hiện tại.
- *"Cột nào type 1, cột nào type 2?"* Hỏi lại báo cáo cần giá trị lúc xảy ra hay giá trị hiện tại.
""",
            """
## The problem: a customer moves, and old revenue moves too

Lan has bought from Hanoi since 2024. In April 2026 she moves to Da Nang. The pipeline updates `city` in `dim_customer` to "Da Nang". Next morning the 2025 revenue-by-city report changes: the 14 million dong Lan spent last year now counts for Da Nang. The 2025 report sent to the board in January no longer matches a rerun.

Dimension attributes change slowly and without a schedule: customers move, products change category, staff change department. Kimball calls this a **slowly changing dimension** and names each way of handling it.

## How it works

**Type 1: overwrite.** The old value in the dimension row is replaced. The dimension keeps one row per customer. Every fact row, old and new, sees the new value because they all point at the same key. Kimball is direct: this **destroys history**. It is easy and adds no rows, but aggregates built on the old value must be recomputed. Note that the fact table is not touched; only one dimension row changes.

Type 1 suits columns whose history means nothing: a typo fixed in a name, a new phone number.

**Type 2: add a new row.** When a value changes, the old row is closed and a new row is added. Each row gets its own **surrogate key**, an integer assigned by the warehouse. Kimball asks for at least three extra columns: row effective date, row expiration date and a current-row flag.

| customer_key | customer_id | city | valid_from | valid_to | is_current |
|---|---|---|---|---|---|
| 4821 | C-1077 | Hanoi | 2024-02-10 | 2026-04-10 | false |
| 9310 | C-1077 | Da Nang | 2026-04-10 | 9999-12-31 | true |

`customer_id` is the shop system's code, the natural key; it is the same on both rows. `customer_key` differs. Orders before April 10 point to 4821; later orders point to 9310. The 2025 report still counts 14 million for Hanoi, however often it reruns.

::fig mo-scd2-rows

This is why Kimball says not to use the natural key as a dimension's primary key: once history is kept, one natural key has many rows.

The fact pipeline must pick the right row: the customer's row whose `valid_from` to `valid_to` range contains the order date. If it just takes the `is_current` row, late-arriving orders point at the wrong one.

**Other types**, so you know the names: type 0 keeps the first value forever, such as a sign-up date. Type 3 adds a "previous value" column and keeps only one change.

## With tools

dbt **snapshots** do type 2 for you. You choose the key (`unique_key`) and how to detect change: the `timestamp` strategy uses an `updated_at` column, the `check` strategy compares the columns you list. dbt adds `dbt_valid_from` and `dbt_valid_to`, with `dbt_valid_to` empty on the current row.

## Conditions and limits

Choose the type **per column**, not per table. In `dim_customer`, `city` and `membership_tier` are type 2 because reports need the value at purchase time. `phone` and typos in `full_name` are type 1. A column that changes very often, such as loyalty points after every order, should not be type 2, or the dimension balloons.

Sometimes a fact arrives before its dimension row, say an order from a customer who just signed up. Kimball calls this a **late arriving dimension**: insert a placeholder dimension row carrying the natural key, and fill in the description when it arrives.

## What goes wrong

| When | What happens | What users see |
|---|---|---|
| Jan 15, 2026 | 2025 revenue-by-city report sent | Hanoi 4.20 billion |
| Apr 10, 2026 | Lan moves; `city` overwritten (type 1) | Nothing yet |
| Apr 11, 2026 | 2025 report rerun | Hanoi 4.186 billion, off from the sent copy |
| Apr 12, 2026 | `city` switched to type 2, history reloaded | 2025 report is stable |

## Trade-offs and alternatives

Type 2 keeps history right but makes the dimension bigger, the pipeline more complex, and "where is the customer now" needs an `is_current` filter. Type 1 is simple but you can never look back. Some teams keep both: type 2 for point-in-time reports plus a "current value" column copied onto all of a customer's rows.

## What interviews ask

- *"How do SCD type 1 and type 2 differ?"* Overwrite and lose history, versus a new row with a surrogate key and a validity range. Say that the fact table is not edited in either case.
- *"Which type 2 row does a fact join to?"* The row whose validity range contains the event date, not the current row.
- *"Which columns are type 1 and which type 2?"* Ask whether reports need the value at the time of the event or the value now.
""",
        ),
        "sources": [SRC_TYPE1, SRC_TYPE2, SRC_SURROGATE, SRC_TYPE0, SRC_TYPE3, SRC_LATE_DIM, SRC_DBT_SNAPSHOT],
    },
]


QUESTIONS = [
    {
        "id": "sys-mo-norm-1",
        "title": vi("Một khách, hai số điện thoại"),
        "kind": "single",
        "node": P("normalization"),
        "level": J,
        "skill": "modeling",
        "minutes": 3,
        "objective": vi("Nhận ra update anomaly và cách chia bảng để loại bỏ nó."),
        "tags": ["topic:normalization", "tool:postgresql"],
        "prompt": vi(
            "Cửa hàng lưu đơn trong bảng `orders_flat`, mỗi dòng là một sản phẩm của một đơn, và dòng nào cũng chép lại `phone` của khách. "
            "Một khách có 37 dòng. Khi khách đổi số, nhân viên sửa sót một dòng, và báo cáo thấy khách đó có hai số điện thoại. "
            "Trưởng nhóm muốn sửa tận gốc, để sau này đổi bất kỳ thông tin nào của khách cũng không gặp lại lỗi này, kể cả khi người sửa là nhân viên mới. "
            "Bạn chọn cách nào?"
        ),
        "hints": [
            vi("Lỗi xảy ra vì cùng một thông tin nằm ở bao nhiêu chỗ?"),
            vi("Yêu cầu là áp dụng cho mọi thông tin của khách, không chỉ số điện thoại."),
        ],
        "options": [
            opt(
                "Tách thông tin khách ra bảng `customers`, mỗi khách một dòng; bảng đơn hàng chỉ giữ `customer_id` để trỏ tới khách.",
                "Mỗi thông tin của khách chỉ còn ở một chỗ, nên sửa một lần là mọi đơn đều thấy giá trị mới. Cách này áp dụng cho mọi cột của khách, đúng yêu cầu sửa tận gốc.",
            ),
            opt(
                "Viết trigger: khi `phone` của một dòng thay đổi, tự cập nhật `phone` ở mọi dòng khác có cùng tên khách.",
                "Dữ liệu vẫn lặp 37 lần. Trigger chỉ che lỗi cho một cột, phải viết thêm cho từng cột khác, và so theo tên sẽ sai khi hai khách trùng tên.",
            ),
            opt(
                "Thêm cột `updated_at` vào `orders_flat`; báo cáo luôn lấy số điện thoại của dòng có `updated_at` mới nhất.",
                "Báo cáo này có thể ra một số, nhưng các dòng cũ vẫn mang số cũ. Câu query khác hay người khác đọc bảng vẫn thấy hai số, nên lỗi gốc vẫn còn.",
            ),
            opt(
                "Đánh index trên cột tên khách để câu UPDATE tìm đủ 37 dòng nhanh hơn, giảm khả năng sửa sót.",
                "Index làm câu UPDATE chạy nhanh hơn, nhưng không làm dữ liệu hết lặp. Lần sửa tay sau vẫn có thể sót dòng.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Nguyên nhân là số điện thoại được chép vào 37 dòng. Muốn đổi thì phải sửa đủ cả 37, sót một là dữ liệu mâu thuẫn. "
            "Tách khách ra bảng `customers` để mỗi thông tin chỉ nằm ở một dòng. Đơn hàng chỉ giữ `customer_id`. "
            "Kết quả: sửa một lần là đúng ở mọi nơi, và các cột khác của khách cũng hết bị lỗi này."
        ),
        "tradeoff": vi(
            "Đọc một đơn hàng kèm tên khách giờ phải join hai bảng. Với ứng dụng bán hàng, mỗi lần chỉ đọc vài dòng theo khóa, nên phép join này rẻ."
        ),
        "changes_when": vi(
            "Nếu bảng chỉ dùng để phân tích và không bao giờ sửa tay, việc chép thông tin khách vào bảng lớn lại có thể chấp nhận được, vì không còn ai sửa sót."
        ),
        "follow_up": vi("Sau khi tách bảng, làm sao để không ai xóa một khách vẫn còn đơn hàng?"),
        "spoken": vi(
            "Lỗi này là update anomaly. Số điện thoại bị chép vào nhiều dòng nên sửa thiếu một dòng là dữ liệu mâu thuẫn. "
            "Em sẽ tách thông tin khách ra bảng customers, mỗi khách một dòng, còn bảng đơn hàng chỉ giữ customer_id. "
            "Như vậy đổi số điện thoại chỉ sửa một dòng. Các cột khác của khách cũng được sửa theo cách đó luôn. "
            "Đổi lại thì đọc đơn kèm tên khách phải join, nhưng ở hệ thống bán hàng phép join này rẻ."
        ),
    },
    {
        "id": "sys-mo-norm-2",
        "title": vi("Cột nào rời khỏi order_lines"),
        "kind": "single",
        "node": P("normalization"),
        "level": M,
        "skill": "modeling",
        "minutes": 5,
        "objective": vi("Áp dụng 2NF và phân biệt giá hiện tại với giá lúc mua."),
        "tags": ["topic:normalization", "topic:2nf"],
        "prompt": vi(
            "Bảng `order_lines` có khóa `(order_id, product_id)` và các cột `quantity`, `product_name`, `unit_price`. "
            "Bạn đang đưa bảng về 2NF. Bảng `products` đã có `product_id`, `product_name` và `list_price` là giá bán hiện tại. "
            "Tuần trước, team marketing tăng giá nồi chiên từ 1.890.000 lên 2.090.000. Phòng kế toán yêu cầu doanh thu các tháng trước không được đổi khi giá niêm yết đổi. "
            "Bạn chuyển cột nào ra khỏi `order_lines`?"
        ),
        "hints": [
            vi("Với mỗi cột, hỏi: nó phụ thuộc vào cả `(order_id, product_id)` hay chỉ vào `product_id`?"),
            vi("Giá khách đã trả và giá đang niêm yết có luôn bằng nhau không?"),
            vi("Yêu cầu của kế toán cho biết cột giá nào phải giữ nguyên theo từng đơn."),
        ],
        "options": [
            opt(
                "Chuyển cả `product_name` và `unit_price` sang `products`, vì cả hai đều mô tả sản phẩm và chỉ phụ thuộc vào `product_id`.",
                "`unit_price` ở đây là giá lúc mua, nó phụ thuộc vào cả đơn hàng. Chuyển nó đi thì doanh thu cũ sẽ tính theo giá mới, trái yêu cầu của kế toán.",
            ),
            opt(
                "Chỉ chuyển `product_name` sang `products`; giữ `unit_price` trong `order_lines` vì đó là giá khách đã trả cho đơn này.",
                "`product_name` chỉ phụ thuộc vào `product_id`, đó là partial dependency nên phải chuyển đi. `unit_price` là giá của từng đơn, phụ thuộc vào cả khóa, nên ở lại. Doanh thu cũ không đổi khi giá niêm yết đổi.",
            ),
            opt(
                "Giữ nguyên cả hai cột trong `order_lines` và thêm index trên `product_id` để tra cứu tên sản phẩm cho nhanh.",
                "`product_name` vẫn lặp ở mọi dòng của cùng sản phẩm, nên đổi tên sản phẩm vẫn phải sửa nhiều chỗ. Bảng chưa đạt 2NF.",
            ),
            opt(
                "Chuyển `product_name` sang `products`, và thay `unit_price` bằng phép join tới `list_price` khi tính doanh thu.",
                "Cách này đạt 2NF cho `product_name`, nhưng doanh thu tháng trước sẽ tính theo giá 2.090.000 mới. Đây đúng là điều kế toán không cho phép.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "2NF yêu cầu mọi cột không phải khóa phụ thuộc vào toàn bộ khóa. `product_name` chỉ phụ thuộc vào `product_id`, nên chuyển sang `products`. "
            "`unit_price` trông giống thông tin sản phẩm, nhưng thực ra là giá của từng lần mua. Nó phụ thuộc vào cả đơn hàng lẫn sản phẩm. "
            "Giữ nó ở `order_lines` thì doanh thu cũ không đổi khi giá niêm yết đổi."
        ),
        "tradeoff": vi(
            "Hai cột giá trùng tên dễ gây nhầm. Nên đặt tên rõ, ví dụ `list_price` trong `products` và `paid_unit_price` trong `order_lines`."
        ),
        "changes_when": vi(
            "Nếu cửa hàng không bao giờ đổi giá và không có giảm giá theo đơn, hai cột giá luôn bằng nhau. Khi đó vẫn nên giữ giá theo đơn, vì điều kiện này hiếm khi đúng lâu."
        ),
        "follow_up": vi("Nếu đơn có mã giảm giá áp cho cả đơn, bạn lưu khoản giảm đó ở bảng nào?"),
        "spoken": vi(
            "Em chuyển product_name sang bảng products, vì nó chỉ phụ thuộc vào product_id, tức là partial dependency. "
            "Còn unit_price thì em giữ lại, vì đó là giá khách trả cho đơn này, không phải giá đang niêm yết. "
            "Nếu chuyển nó đi thì khi marketing tăng giá, doanh thu các tháng trước sẽ bị tính lại theo giá mới. "
            "Em sẽ đặt tên rõ, kiểu paid_unit_price, để không ai nhầm với list_price."
        ),
    },
    {
        "id": "sys-mo-norm-3",
        "title": vi("Báo cáo chạy trên database bán hàng"),
        "kind": "single",
        "node": P("normalization"),
        "level": S,
        "skill": "tradeoff",
        "minutes": 7,
        "objective": vi("Quyết định denormalize ở đâu khi hệ thống ghi và hệ thống đọc tranh tài nguyên."),
        "tags": ["topic:normalization", "topic:denormalization", "tool:postgresql"],
        "prompt": vi(
            "Database PostgreSQL của cửa hàng đã ở 3NF. Giờ cao điểm, CPU của primary đã ở mức 70%. "
            "Analyst than báo cáo doanh thu theo thành phố phải join `orders`, `customers`, `order_lines` và quét vài triệu dòng mỗi lần chạy. "
            "Họ đề xuất thêm cột `city` vào `orders` cho đỡ join. Team không được làm chậm luồng đặt hàng, và có ngân sách cho một hệ thống lưu trữ riêng. "
            "Bạn chọn hướng nào?"
        ),
        "hints": [
            vi("Báo cáo quét vài triệu dòng sẽ chạy trên máy nào?"),
            vi("CPU primary đã 70% lúc cao điểm. Thêm việc gì vào primary cũng là rủi ro."),
            vi("Denormalize có sai không, hay chỉ là đặt sai chỗ?"),
        ],
        "options": [
            opt(
                "Thêm cột `city` vào `orders` và một trigger cập nhật nó khi khách đổi địa chỉ, để báo cáo bỏ được một phép join.",
                "Database bán hàng lại có dữ liệu lặp, và mỗi lần khách đổi địa chỉ, trigger phải sửa hàng loạt đơn ngay trên primary. Báo cáo vẫn quét vài triệu dòng trên primary.",
            ),
            opt(
                "Tạo materialized view denormalize trên primary, refresh mỗi phút, để báo cáo đọc view thay vì join bảng gốc.",
                "View giúp báo cáo đọc nhanh hơn. Nhưng refresh mỗi phút nghĩa là chạy đúng câu join nặng đó trên primary 60 lần một giờ, trong khi CPU đã 70%.",
            ),
            opt(
                "Giữ database bán hàng ở 3NF; chép dữ liệu sang một hệ thống phân tích riêng và denormalize ở đó cho báo cáo.",
                "Luồng đặt hàng giữ thiết kế an toàn cho việc ghi, còn việc quét và join chuyển sang máy khác. Denormalize vẫn được dùng, nhưng ở đúng chỗ, và còn ngân sách cho việc này.",
            ),
            opt(
                "Bỏ foreign key và một số index trên các bảng đơn hàng để giảm tải ghi, dành CPU cho báo cáo chạy trên primary.",
                "Mất foreign key thì dữ liệu dễ sai, ví dụ đơn trỏ tới khách không tồn tại. Báo cáo vẫn quét vài triệu dòng trên primary.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Báo cáo chậm không phải vì 3NF sai. Nó chậm vì việc quét vài triệu dòng đang chạy chung máy với luồng đặt hàng. "
            "Database bán hàng nên giữ normalize để ghi an toàn. Việc phân tích chuyển sang một hệ thống riêng, nơi dữ liệu được denormalize để đọc nhanh. "
            "Như vậy CPU của primary không bị báo cáo chiếm."
        ),
        "tradeoff": vi(
            "Có thêm một hệ thống phải vận hành, và báo cáo chậm hơn dữ liệu thật một khoảng, tùy cách chép dữ liệu sang."
        ),
        "changes_when": vi(
            "Nếu dữ liệu nhỏ và báo cáo chỉ chạy một lần mỗi đêm, một read replica có thể đủ, chưa cần hệ thống phân tích riêng."
        ),
        "follow_up": vi("Dữ liệu nên được chép sang hệ thống phân tích bằng cách nào để không làm chậm primary?"),
        "spoken": vi(
            "Em không thêm city vào bảng orders. Vấn đề không nằm ở 3NF mà ở chỗ báo cáo nặng đang chạy chung với luồng đặt hàng. "
            "Em giữ database bán hàng normalize, rồi chép dữ liệu sang một hệ thống phân tích riêng và denormalize ở đó. "
            "Materialized view trên primary nghe hợp lý, nhưng refresh liên tục thì vẫn là câu join nặng chạy trên primary. "
            "Đổi lại là thêm một hệ thống và dữ liệu báo cáo sẽ trễ một chút."
        ),
    },
    {
        "id": "sys-mo-olap-1",
        "title": vi("Việc nào là OLAP"),
        "kind": "single",
        "node": P("oltp-olap"),
        "level": J,
        "skill": "modeling",
        "minutes": 3,
        "objective": vi("Phân biệt việc kiểu OLTP với việc kiểu OLAP qua cách đọc ghi dữ liệu."),
        "tags": ["topic:oltp", "topic:olap"],
        "prompt": vi(
            "Cửa hàng có bốn việc cần chạy trên dữ liệu đơn hàng. Team muốn chuyển những việc kiểu phân tích sang một hệ thống riêng, "
            "còn việc kiểu giao dịch ở lại PostgreSQL. Tiêu chí là: việc phân tích đọc rất nhiều dòng rồi tổng hợp, còn việc giao dịch đọc hoặc ghi vài dòng theo khóa và cần trả lời trong vài millisecond. "
            "Việc nào nên chuyển sang hệ thống phân tích?"
        ),
        "hints": [
            vi("Mỗi việc đụng tới bao nhiêu dòng?"),
            vi("Việc nào cần trả lời ngay cho một khách đang chờ?"),
        ],
        "options": [
            opt(
                "Trừ tồn kho của ba sản phẩm ngay khi khách bấm thanh toán, trong cùng transaction với việc tạo đơn.",
                "Việc này ghi vài dòng theo khóa và phải xong ngay trong lúc khách chờ. Đây là việc giao dịch, phải ở lại PostgreSQL.",
            ),
            opt(
                "Tra trạng thái giao hàng của một đơn theo `order_id` khi khách mở trang đơn hàng.",
                "Chỉ đọc một dòng theo khóa, khách đang chờ kết quả. Đây là việc giao dịch.",
            ),
            opt(
                "Ghi một dòng vào `payments` khi cổng thanh toán gọi lại xác nhận đã trừ tiền thành công.",
                "Ghi một dòng và cần đúng tuyệt đối. Đây là việc giao dịch, không phải phân tích.",
            ),
            opt(
                "Tính doanh thu từng nhóm hàng theo tháng trong 24 tháng gần nhất cho buổi họp kế hoạch quý.",
                "Câu này quét hàng triệu dòng của hai năm rồi cộng theo nhóm. Đây đúng là việc phân tích, nên chuyển sang hệ thống riêng.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "Cách phân biệt nhanh nhất là nhìn số dòng mỗi việc đụng tới. Ba việc đầu chỉ đọc hoặc ghi một vài dòng theo khóa, và có người đang chờ. Đó là OLTP. "
            "Việc tính doanh thu 24 tháng quét rất nhiều dòng rồi tổng hợp, chạy vài giây cũng được. Đó là OLAP. "
            "Chuyển nó đi thì database bán hàng không phải gánh câu query nặng."
        ),
        "tradeoff": vi(
            "Báo cáo trên hệ thống phân tích sẽ trễ hơn dữ liệu thật một khoảng, tùy lịch chép dữ liệu."
        ),
        "changes_when": vi(
            "Nếu cửa hàng còn rất nhỏ, vài nghìn đơn, câu tổng hợp chạy dưới một giây và có thể tạm chạy trên một read replica."
        ),
        "follow_up": vi("Báo cáo này cần dữ liệu mới tới mức nào? Câu trả lời ảnh hưởng gì tới cách chép dữ liệu?"),
        "spoken": vi(
            "Em nhìn số dòng mỗi việc đụng tới. Trừ tồn kho, tra trạng thái đơn, ghi thanh toán đều chỉ vài dòng theo khóa và có người đang chờ, nên là OLTP. "
            "Tính doanh thu 24 tháng thì quét hàng triệu dòng rồi cộng theo nhóm, đó là OLAP. "
            "Em sẽ chuyển việc đó sang hệ thống phân tích để database bán hàng không bị chậm."
        ),
    },
    {
        "id": "sys-mo-olap-2",
        "title": vi("Read replica có đủ không"),
        "kind": "single",
        "node": P("oltp-olap"),
        "level": M,
        "skill": "cost",
        "minutes": 5,
        "objective": vi("Chọn giữa read replica và kho phân tích dựa trên nguồn, lịch sử và ngân sách."),
        "tags": ["topic:oltp", "topic:olap", "tool:postgresql"],
        "prompt": vi(
            "Một cửa hàng nhỏ khác dùng PostgreSQL 20 GB, chỉ có một nguồn dữ liệu là chính database này. "
            "Chủ cửa hàng cần một báo cáo doanh thu mỗi sáng, dùng trạng thái hiện tại, không cần lịch sử thay đổi của khách hay sản phẩm. "
            "Báo cáo hiện chạy trên primary lúc 9 giờ sáng và làm chậm đơn hàng. Ngân sách hạ tầng tăng thêm tối đa khoảng 50 USD một tháng, và team chỉ có một developer. "
            "Bạn chọn cách nào?"
        ),
        "hints": [
            vi("Bài toán cần mấy nguồn dữ liệu và có cần lịch sử không?"),
            vi("Ngân sách và số người vận hành loại được những phương án nào?"),
            vi("Vấn đề thật là báo cáo chạy chung máy với đơn hàng."),
        ],
        "options": [
            opt(
                "Tạo một read replica của PostgreSQL và chạy báo cáo buổi sáng trên replica, primary chỉ phục vụ đơn hàng.",
                "Một nguồn, không cần lịch sử, chi phí thấp, gần như không phải vận hành thêm gì. Báo cáo không còn tranh tài nguyên với primary, đúng vấn đề đang gặp.",
            ),
            opt(
                "Dựng một data warehouse riêng với star schema, nạp dữ liệu hằng đêm bằng một công cụ ELT có trả phí.",
                "Cách này giải được vấn đề và còn dư. Nhưng nó vượt ngân sách và quá tải cho một developer, trong khi bài toán chỉ có một nguồn và không cần lịch sử.",
            ),
            opt(
                "Giữ báo cáo trên primary nhưng dời sang 2 giờ sáng, khi gần như không có đơn hàng.",
                "Cách này giảm ảnh hưởng tới đơn hàng, nhưng chủ cửa hàng cần số liệu buổi sáng. Khuyến mãi ban đêm hay chạy lại báo cáo giữa ngày vẫn gặp lỗi cũ.",
            ),
            opt(
                "Thêm các cột tổng hợp vào bảng `orders` và cập nhật chúng mỗi khi có đơn mới, để báo cáo chỉ đọc vài dòng.",
                "Mỗi đơn hàng giờ phải ghi thêm, ngay trên luồng thanh toán. Dữ liệu tổng hợp nằm trong bảng giao dịch rất dễ lệch khi có đơn bị hủy hay sửa.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Bài toán chỉ có một nguồn, chỉ cần trạng thái hiện tại, và ngân sách nhỏ. Read replica là bản sao chỉ đọc, chạy báo cáo trên đó thì primary không bị chiếm CPU. "
            "Kho phân tích riêng là cần thiết khi phải gộp nhiều nguồn hoặc giữ lịch sử. Hai điều đó chưa có ở đây."
        ),
        "tradeoff": vi(
            "Replica vẫn có cấu trúc bảng của OLTP, nên báo cáo vẫn phải join nhiều bảng. Replica cũng có thể trễ vài giây so với primary."
        ),
        "changes_when": vi(
            "Khi cửa hàng thêm nguồn thứ hai, ví dụ dữ liệu quảng cáo, hoặc cần biết khách ở tỉnh nào lúc mua, thì cần một kho phân tích."
        ),
        "follow_up": vi("Nếu cần báo cáo theo tỉnh tại thời điểm mua hàng, read replica còn đủ không? Vì sao?"),
        "spoken": vi(
            "Với một nguồn, không cần lịch sử và ngân sách nhỏ như vậy, em chọn read replica. "
            "Vấn đề thật là báo cáo chạy chung máy với đơn hàng, replica giải đúng chỗ đó. "
            "Data warehouse thì giải được nhưng quá tay so với ngân sách và một developer. "
            "Khi nào có thêm nguồn hoặc cần lịch sử thì em mới tính tới kho phân tích."
        ),
    },
    {
        "id": "sys-mo-olap-3",
        "title": vi("Ba nguồn, ba năm, mười lăm phút"),
        "kind": "single",
        "node": P("oltp-olap"),
        "level": S,
        "skill": "tradeoff",
        "minutes": 7,
        "objective": vi("Thiết kế đường đi từ OLTP sang OLAP khi có nhiều nguồn, cần lịch sử và độ trễ thấp."),
        "tags": ["topic:olap", "pattern:change-data-capture", "pattern:incremental-loader"],
        "prompt": vi(
            "Cửa hàng chính giờ cần dashboard doanh thu kết hợp ba nguồn: database PostgreSQL bán hàng, API của cổng thanh toán và file CSV hằng ngày từ đơn vị giao hàng. "
            "Dashboard phải phản ánh đơn mới trong vòng 15 phút, và phải trả lời được câu hỏi theo tỉnh của khách tại thời điểm mua trong 3 năm. "
            "Primary PostgreSQL không được chịu thêm câu query quét lớn nào. "
            "Bạn chọn kiến trúc nào?"
        ),
        "hints": [
            vi("Có bao nhiêu nguồn, và phương án nào chỉ đọc được một nguồn?"),
            vi("Câu hỏi theo tỉnh lúc mua cần giữ cái gì mà database bán hàng không giữ?"),
            vi("15 phút loại phương án nào?"),
        ],
        "options": [
            opt(
                "Tạo read replica của PostgreSQL và dựng dashboard trên replica, kèm view đọc trực tiếp API thanh toán và file CSV khi cần.",
                "Replica chỉ có trạng thái hiện tại của một database, nên khách đổi tỉnh là mất tỉnh cũ. Ghép API và file lúc chạy query vừa chậm vừa khó đúng.",
            ),
            opt(
                "Mỗi đêm dump toàn bộ PostgreSQL sang kho phân tích, nạp API và CSV cùng lúc, rồi dựng star schema.",
                "Gộp được ba nguồn và có thể giữ lịch sử, nhưng dữ liệu chỉ mới mỗi ngày một lần. Yêu cầu 15 phút không đạt, và dump toàn bộ là một lần quét lớn trên primary.",
            ),
            opt(
                "Đưa thay đổi của PostgreSQL sang kho phân tích bằng CDC đọc từ log, nạp API và CSV theo lịch, rồi dựng star schema có dimension khách giữ lịch sử tỉnh.",
                "CDC đọc log nên không quét bảng trên primary và đưa thay đổi sang trong vài phút. Kho phân tích gộp được ba nguồn, và dimension giữ lịch sử trả lời được câu hỏi theo tỉnh lúc mua.",
            ),
            opt(
                "Cho công cụ BI query cùng lúc PostgreSQL primary, API thanh toán và thư mục CSV, rồi ghép kết quả trong BI.",
                "Câu query quét lớn chạy thẳng lên primary, đúng điều bị cấm. Database bán hàng cũng không giữ tỉnh cũ của khách.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Ba yêu cầu loại dần các phương án. Ba nguồn loại read replica. Mười lăm phút loại nạp hằng đêm. Không quét primary loại query trực tiếp. "
            "CDC đọc thay đổi từ log của database, nên không quét bảng mà vẫn đưa dữ liệu sang nhanh. "
            "Ở kho phân tích, dimension khách giữ lịch sử, nên biết được khách ở tỉnh nào lúc mua."
        ),
        "tradeoff": vi(
            "CDC thêm một thành phần phải vận hành và theo dõi. Thay đổi schema ở nguồn cũng cần được xử lý cẩn thận."
        ),
        "changes_when": vi(
            "Nếu yêu cầu độ trễ nới ra thành một ngày, nạp theo lịch kiểu incremental đơn giản hơn CDC và có thể đủ."
        ),
        "follow_up": vi("Dimension khách giữ lịch sử tỉnh như thế nào? Bảng fact trỏ tới dòng nào của dimension?"),
        "spoken": vi(
            "Em đi từ ràng buộc. Có ba nguồn nên read replica không đủ. Cần 15 phút nên nạp hằng đêm không đủ. Không được quét primary nên không query thẳng. "
            "Em dùng CDC đọc log của PostgreSQL để đưa thay đổi sang kho phân tích, nạp API và file theo lịch. "
            "Trong kho, em dựng star schema, dimension khách giữ lịch sử tỉnh để trả lời được câu hỏi theo thời điểm mua. "
            "Cái giá là phải vận hành CDC và xử lý thay đổi schema."
        ),
    },
    {
        "id": "sys-mo-star-1",
        "title": vi("Tên nhóm hàng nằm ở đâu"),
        "kind": "single",
        "node": P("star-schema"),
        "level": J,
        "skill": "modeling",
        "minutes": 3,
        "objective": vi("Xếp đúng cột vào bảng fact hoặc bảng dimension."),
        "tags": ["topic:star-schema", "topic:dimension"],
        "prompt": vi(
            "Bạn đang dựng star schema cho cửa hàng với bảng `fact_order_line` (mỗi dòng là một sản phẩm trong một đơn) và các bảng `dim_product`, `dim_customer`, `dim_date`. "
            "Analyst muốn lọc doanh thu theo `category_name`, ví dụ \"Nhà bếp\". Yêu cầu là mỗi câu báo cáo chỉ join từ fact sang mỗi dimension một bước. "
            "Bạn đặt cột `category_name` ở đâu?"
        ),
        "hints": [
            vi("`category_name` là số đo hay là mô tả?"),
            vi("Yêu cầu chỉ join một bước loại phương án nào?"),
        ],
        "options": [
            opt(
                "Trong `fact_order_line`, cạnh `net_amount`, để lọc theo nhóm hàng mà không cần join.",
                "Bảng fact sẽ lặp tên nhóm hàng ở hàng triệu dòng. Đổi tên nhóm hàng là phải sửa cả bảng fact, và bảng fact không còn chỉ chứa khóa với số đo.",
            ),
            opt(
                "Trong `dim_product`, cùng dòng với sản phẩm, vì nhóm hàng là mô tả của sản phẩm.",
                "Nhóm hàng mô tả sản phẩm, nên nằm ở dimension sản phẩm. Lọc theo nhóm hàng chỉ cần join fact với `dim_product` một bước.",
            ),
            opt(
                "Trong một bảng `dim_category` riêng, nối với `dim_product` qua `category_key`.",
                "Đây là snowflake. Lọc theo nhóm hàng phải join hai bước, trái với yêu cầu một bước.",
            ),
            opt(
                "Trong `dim_date`, vì nhóm hàng thay đổi theo mùa và báo cáo hay lọc theo tháng.",
                "Nhóm hàng là thuộc tính của sản phẩm, không phải của ngày. Đặt ở `dim_date` thì không biết sản phẩm nào thuộc nhóm nào.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Bảng fact chỉ chứa khóa trỏ tới dimension và các số đo. Các cột mô tả dùng để lọc và nhóm thì nằm ở dimension. "
            "Nhóm hàng mô tả sản phẩm, nên đặt trong `dim_product`. "
            "Trong star schema, dimension được denormalize, nên tên nhóm hàng nằm ngay trên dòng sản phẩm và chỉ cần join một bước."
        ),
        "tradeoff": vi(
            "Tên nhóm hàng lặp lại trên mọi sản phẩm cùng nhóm. Điều này chấp nhận được vì `dim_product` chỉ có vài nghìn dòng và được nạp bằng pipeline."
        ),
        "changes_when": vi(
            "Nếu một sản phẩm thuộc nhiều nhóm cùng lúc, một cột không đủ. Khi đó cần thiết kế khác, ví dụ bảng nối giữa sản phẩm và nhóm."
        ),
        "follow_up": vi("Nếu team đổi tên nhóm hàng, doanh thu tháng trước nên hiện tên cũ hay tên mới?"),
        "spoken": vi(
            "Em đặt category_name trong dim_product. Nó là mô tả của sản phẩm, không phải số đo, nên không thuộc bảng fact. "
            "Em cũng không tách ra dim_category, vì như vậy là snowflake và phải join hai bước. "
            "Tên nhóm hàng có lặp lại trên nhiều sản phẩm, nhưng dimension nhỏ và do pipeline nạp, nên chấp nhận được."
        ),
    },
    {
        "id": "sys-mo-star-2",
        "title": vi("Dimension ba tầng"),
        "kind": "single",
        "node": P("star-schema"),
        "level": M,
        "skill": "modeling",
        "minutes": 5,
        "objective": vi("Nhận ra snowflake dimension và biết khi nào nên làm phẳng."),
        "tags": ["topic:star-schema", "topic:snowflake-schema", "tool:power-bi"],
        "prompt": vi(
            "Kho phân tích có `dim_product` trỏ tới `dim_category`, `dim_category` lại trỏ tới `dim_department`. "
            "Analyst dùng công cụ BI kéo thả và thường không biết phải nối ba bảng này, nên nhiều báo cáo theo ngành hàng bị trống. "
            "Hierarchy cố định ba tầng, `dim_product` có 8.000 dòng, mỗi tháng vài sản phẩm đổi nhóm. Team muốn analyst tự làm báo cáo mà không cần hỏi data team. "
            "Bạn sửa thế nào?"
        ),
        "hints": [
            vi("Thiết kế hiện tại có tên gọi gì?"),
            vi("8.000 dòng thì lặp tên nhóm hàng có tốn kém không?"),
            vi("Mục tiêu là người dùng tự làm được, không phải tiết kiệm chỗ lưu."),
        ],
        "options": [
            opt(
                "Giữ ba bảng, viết tài liệu hướng dẫn cách nối và mở lớp đào tạo BI cho analyst mỗi quý.",
                "Tài liệu giúp được một phần, nhưng mỗi báo cáo mới vẫn phải nối đúng ba bảng. Người mới vào hoặc người quên sẽ lại ra báo cáo trống.",
            ),
            opt(
                "Thêm `department_key` vào bảng fact để analyst nối thẳng fact với `dim_department`, bỏ qua `dim_category`.",
                "Bảng fact có thêm một khóa mô tả sản phẩm, dễ lệch với `dim_product` khi sản phẩm đổi nhóm. Câu hỏi theo nhóm hàng vẫn phải đi đường vòng.",
            ),
            opt(
                "Tạo view nối sẵn ba bảng cho riêng các báo cáo theo ngành hàng, còn các báo cáo khác dùng bảng gốc.",
                "View giúp một nhóm báo cáo, nhưng mô hình vẫn có hai cách đọc cùng một dữ liệu. Analyst vẫn phải biết lúc nào dùng view, lúc nào dùng bảng gốc.",
            ),
            opt(
                "Làm phẳng hierarchy: đưa `category_name` và `department_name` thành cột của `dim_product`, bỏ hai bảng con.",
                "Đây là cách Kimball khuyên cho hierarchy cố định. Mọi thuộc tính sản phẩm nằm trên một dòng, analyst chỉ nối fact với `dim_product`. Lặp tên trên 8.000 dòng không đáng kể.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "Ba bảng nối tiếp nhau là snowflake dimension. Nó đúng về dữ liệu, nhưng người dùng khó tự nối nên báo cáo hay bị trống. "
            "Hierarchy cố định ba tầng thì có thể làm phẳng thành cột của `dim_product`. Kimball gọi đây là denormalized flattened dimension. "
            "Sau đó analyst chỉ cần nối fact với một bảng dimension."
        ),
        "tradeoff": vi(
            "Khi một nhóm hàng đổi tên, pipeline phải cập nhật nhiều dòng của `dim_product`. Với 8.000 dòng, việc này rất nhẹ."
        ),
        "changes_when": vi(
            "Nếu hierarchy không cố định số tầng, ví dụ cây danh mục sâu tùy ý, làm phẳng thành cột không được. Khi đó cần cấu trúc khác cho hierarchy."
        ),
        "follow_up": vi("Khi một sản phẩm đổi nhóm, doanh thu cũ nên tính vào nhóm cũ hay nhóm mới? Việc này liên quan tới bài nào?"),
        "spoken": vi(
            "Đây là snowflake dimension, đúng dữ liệu nhưng người dùng BI khó tự nối. "
            "Hierarchy cố định ba tầng nên em làm phẳng: đưa category_name và department_name thành cột của dim_product. "
            "Tên có lặp trên 8.000 dòng nhưng không đáng kể, đổi lại analyst chỉ nối một bảng. "
            "Nếu cây danh mục sâu tùy ý thì em mới phải nghĩ cách khác."
        ),
    },
    {
        "id": "sys-mo-star-3",
        "title": vi("Hai bảng fact, hai danh sách khách"),
        "kind": "single",
        "node": P("star-schema"),
        "level": S,
        "skill": "governance",
        "minutes": 7,
        "objective": vi("Dùng conformed dimension để ghép số liệu từ nhiều bảng fact."),
        "tags": ["topic:star-schema", "topic:conformed-dimension"],
        "prompt": vi(
            "Kho phân tích có `fact_order_line` (bán hàng) và `fact_return` (trả hàng). Hai team dựng hai bảng này lúc khác nhau, mỗi bảng có dimension khách riêng: "
            "`dim_customer_sales` ghi tỉnh là \"TP.HCM\", `dim_customer_returns` ghi \"Hồ Chí Minh\". "
            "Ban giám đốc cần một báo cáo tỷ lệ trả hàng theo tỉnh, ghép doanh thu và tiền trả trên cùng một dòng. Sắp tới còn thêm `fact_review` cho đánh giá sản phẩm. "
            "Bạn chọn cách nào?"
        ),
        "hints": [
            vi("Muốn hai bảng fact ghép được trên cùng một dòng, cột dùng để nhóm phải giống nhau thế nào?"),
            vi("Sắp có bảng fact thứ ba. Cách sửa có dùng lại được không?"),
            vi("Sửa trong báo cáo khác với sửa trong mô hình ở chỗ nào?"),
        ],
        "options": [
            opt(
                "Dựng một `dim_customer` chung, thống nhất tên tỉnh và khóa khách, cho cả `fact_order_line`, `fact_return` và sau này `fact_review` cùng dùng.",
                "Đây là conformed dimension. Cùng tên cột, cùng giá trị, nên báo cáo nhóm theo tỉnh sẽ ghép được các bảng fact trên cùng một dòng. Bảng fact mới chỉ cần dùng lại dimension này.",
            ),
            opt(
                "Giữ hai dimension, thêm bảng ánh xạ tên tỉnh và dùng nó trong câu query báo cáo tỷ lệ trả hàng.",
                "Báo cáo này sẽ đúng, nhưng mỗi báo cáo mới lại phải nhớ dùng bảng ánh xạ. Khi thêm `fact_review` sẽ có thêm một bộ ánh xạ, các lệch khác ngoài tên tỉnh vẫn còn.",
            ),
            opt(
                "Gộp `fact_order_line` và `fact_return` thành một bảng fact, thêm cột `event_type` để phân biệt bán và trả.",
                "Hai quy trình có số đo và grain khác nhau, gộp lại dễ cộng nhầm tiền bán với tiền trả. Vấn đề hai danh sách khách cũng chưa được giải.",
            ),
            opt(
                "Cho công cụ BI tự sửa tên tỉnh bằng công thức REPLACE trong từng dashboard cần ghép hai bảng.",
                "Mỗi dashboard tự sửa một kiểu, rất dễ lệch nhau. Mô hình dữ liệu vẫn có hai danh sách khách khác nhau.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Hai bảng fact chỉ ghép được trên cùng một dòng khi cột dùng để nhóm có cùng tên và cùng giá trị. Kimball gọi đó là conformed dimension. "
            "Dựng một `dim_customer` chung thì doanh thu và tiền trả cùng nhóm theo một danh sách tỉnh. "
            "Bảng fact sau này cũng dùng lại được, không phải sửa lại từng báo cáo."
        ),
        "tradeoff": vi(
            "Phải thống nhất định nghĩa khách và tỉnh giữa các team, thường cần người phụ trách dữ liệu của phía kinh doanh tham gia. Việc này tốn thời gian lúc đầu."
        ),
        "changes_when": vi(
            "Nếu hai quy trình thật sự nói về hai nhóm khách khác nhau, ví dụ khách lẻ và đại lý, có thể cần dimension riêng, nhưng cột dùng chung vẫn phải thống nhất."
        ),
        "follow_up": vi("Khi khách chuyển tỉnh, tiền trả hàng nên tính theo tỉnh lúc mua hay lúc trả?"),
        "spoken": vi(
            "Hai bảng fact chỉ ghép được nếu cột tỉnh giống hệt nhau, nên em dựng một dim_customer chung. Kimball gọi là conformed dimension. "
            "Bảng ánh xạ trong query sửa được báo cáo này, nhưng báo cáo nào cũng phải nhớ dùng nó, và fact_review sắp tới lại phải làm lại. "
            "Cái khó là phải thống nhất định nghĩa giữa các team, nhưng làm một lần thì các bảng fact sau dùng lại được."
        ),
    },
    {
        "id": "sys-mo-fd-1",
        "title": vi("Xếp cột vào fact hay dimension"),
        "kind": "single",
        "node": P("fact-dimension"),
        "level": J,
        "skill": "modeling",
        "minutes": 3,
        "objective": vi("Phân biệt cột số đo với cột mô tả."),
        "tags": ["topic:fact-table", "topic:dimension"],
        "prompt": vi(
            "Bạn đang dựng `fact_order_line`, mỗi dòng là một sản phẩm trong một đơn, và `dim_customer`. "
            "Nguồn có các cột: `quantity`, `net_amount`, `customer_name`, `customer_city`, `customer_key`. "
            "Yêu cầu là khi khách đổi thành phố thì chỉ phải sửa ở một chỗ. "
            "Cách xếp nào đúng?"
        ),
        "hints": [
            vi("Cột nào là con số để cộng, cột nào là mô tả để lọc và nhóm?"),
            vi("Bảng fact trỏ tới khách bằng gì?"),
        ],
        "options": [
            opt(
                "Cả năm cột trong `fact_order_line`; `dim_customer` chỉ dùng cho trang hồ sơ khách.",
                "Tên và thành phố lặp ở mọi dòng hàng, đổi thành phố phải sửa hàng trăm dòng. Trái yêu cầu chỉ sửa một chỗ.",
            ),
            opt(
                "`quantity`, `net_amount`, `customer_name` trong fact; `customer_city` và `customer_key` trong dimension.",
                "Tên khách vẫn lặp ở bảng fact. Bảng fact cũng mất khóa để nối sang dimension.",
            ),
            opt(
                "`customer_key`, `quantity`, `net_amount` trong fact; `customer_name`, `customer_city` trong `dim_customer` cùng `customer_key`.",
                "Fact giữ khóa và số đo, dimension giữ mô tả. Thành phố chỉ nằm ở một dòng của `dim_customer`, đổi một lần là xong.",
            ),
            opt(
                "`customer_key` trong fact; `quantity`, `net_amount`, `customer_name`, `customer_city` trong `dim_customer`.",
                "Số đo thuộc về từng lần mua, không phải về khách. Đặt ở dimension thì mỗi khách chỉ có một số lượng, mất hết chi tiết đơn hàng.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Bảng fact chứa khóa trỏ tới dimension và các số đo của sự kiện. Bảng dimension chứa mô tả. "
            "`quantity` và `net_amount` là số đo của từng dòng hàng. Tên và thành phố mô tả khách. "
            "`customer_key` nằm ở cả hai bảng để nối chúng với nhau."
        ),
        "tradeoff": vi("Báo cáo theo thành phố phải join fact với `dim_customer`. Phép join này rẻ vì dimension nhỏ."),
        "changes_when": vi(
            "Nếu cần thành phố lúc mua chứ không phải thành phố hiện tại, `dim_customer` phải giữ lịch sử. Đó là bài SCD."
        ),
        "follow_up": vi("`order_number` nên nằm ở bảng nào, khi nó không có mô tả nào đi kèm?"),
        "spoken": vi(
            "Bảng fact em để customer_key, quantity và net_amount, tức là khóa và số đo. "
            "Tên và thành phố là mô tả nên nằm ở dim_customer. "
            "Như vậy khách đổi thành phố thì chỉ sửa một dòng ở dimension."
        ),
    },
    {
        "id": "sys-mo-fd-2",
        "title": vi("Cộng tồn kho theo ngày"),
        "kind": "single",
        "node": P("fact-dimension"),
        "level": M,
        "skill": "modeling",
        "minutes": 5,
        "objective": vi("Nhận ra số đo semi-additive và tính đúng theo thời gian."),
        "tags": ["topic:fact-table", "topic:semi-additive"],
        "prompt": vi(
            "Bảng `fact_inventory_daily` có grain là một sản phẩm, một kho, cuối mỗi ngày, với cột `on_hand_qty`. "
            "Dashboard \"tồn kho tháng 3\" đang dùng `SUM(on_hand_qty)` theo tháng và ra 3.410 nồi chiên, trong khi kho thực tế chỉ có khoảng 110 cái. "
            "Ban giám đốc cần biết tồn kho cuối tháng của từng kho, và cũng muốn xem tổng tồn của mọi kho cộng lại. "
            "Bạn sửa thế nào?"
        ),
        "hints": [
            vi("Tồn kho cộng theo kho có hợp lý không? Cộng theo ngày thì sao?"),
            vi("3.410 gần bằng 110 nhân với bao nhiêu ngày?"),
            vi("Loại số đo này tên gì?"),
        ],
        "options": [
            opt(
                "Đổi sang `AVG(on_hand_qty)` theo tháng cho mọi kho, vì trung bình không bị phóng đại như tổng.",
                "Trung bình tháng là một chỉ số hợp lệ, nhưng ban giám đốc cần tồn cuối tháng. Trung bình cũng sai khi gộp nhiều kho: tổng tồn của mọi kho phải là cộng, không phải trung bình.",
            ),
            opt(
                "Thêm cột `on_hand_qty_month` vào bảng, tính sẵn bằng tổng tồn các ngày trong tháng cho mỗi dòng.",
                "Cột mới vẫn là tổng theo ngày, vẫn ra con số phóng đại. Cột cấp tháng cũng không khớp grain cấp ngày của bảng.",
            ),
            opt(
                "Chuyển bảng sang grain từng lần nhập xuất kho, rồi cộng tất cả nhập trừ xuất từ đầu năm mỗi khi chạy dashboard.",
                "Cách này tính ra tồn đúng, nhưng mỗi lần chạy dashboard phải quét toàn bộ lịch sử. Bảng snapshot hằng ngày sinh ra chính là để khỏi làm việc đó.",
            ),
            opt(
                "Theo thời gian, lấy giá trị của ngày cuối kỳ; theo kho và sản phẩm thì vẫn cộng. Định nghĩa cách tính này trong lớp semantic của BI.",
                "`on_hand_qty` là semi-additive: cộng được theo kho và sản phẩm, không cộng được theo thời gian. Lấy giá trị ngày cuối tháng rồi cộng các kho thì ra đúng cả hai con số ban giám đốc cần.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "Tồn kho là số đo semi-additive. Cộng các kho trong cùng một ngày thì có nghĩa. Cộng các ngày với nhau thì vô nghĩa. "
            "3.410 gần bằng 110 nhân 31 ngày: dashboard đã cộng tồn của từng ngày. "
            "Cách đúng là chọn giá trị ngày cuối kỳ theo thời gian, còn theo kho thì vẫn cộng."
        ),
        "tradeoff": vi(
            "Mỗi công cụ BI định nghĩa phép \"lấy giá trị cuối kỳ\" theo một kiểu. Cần định nghĩa một lần ở lớp semantic để mọi dashboard dùng chung."
        ),
        "changes_when": vi(
            "Nếu câu hỏi là \"trung bình mỗi ngày có bao nhiêu hàng trong kho\", trung bình theo ngày mới là cách đúng."
        ),
        "follow_up": vi("Tỷ lệ hàng bán ra trên tồn kho (sell-through) nên lưu và tính thế nào?"),
        "spoken": vi(
            "On_hand_qty là semi-additive: cộng theo kho được, cộng theo ngày thì không. "
            "3.410 gần đúng bằng 110 nhân 31, tức là dashboard đã cộng tồn của từng ngày. "
            "Em sẽ định nghĩa measure lấy giá trị ngày cuối kỳ theo thời gian, rồi cộng các kho. "
            "Như vậy ra được cả tồn cuối tháng từng kho lẫn tổng các kho."
        ),
    },
    {
        "id": "sys-mo-fd-3",
        "title": vi("Tỷ lệ giảm giá lệch với kế toán"),
        "kind": "single",
        "node": P("fact-dimension"),
        "level": S,
        "skill": "modeling",
        "minutes": 7,
        "objective": vi("Lưu thành phần cộng được thay cho số đo non-additive."),
        "tags": ["topic:fact-table", "topic:non-additive"],
        "prompt": vi(
            "`fact_order_line` đang lưu `discount_pct` cho mỗi dòng. Dashboard dùng `AVG(discount_pct)` và báo tỷ lệ giảm giá tháng 4 là 12%. "
            "Kế toán lấy tổng tiền giảm chia tổng tiền hàng gốc, ra 7%. "
            "Phòng kinh doanh cần tỷ lệ giảm giá xem được theo ngày, tháng, kênh và nhóm hàng, và lúc nào cũng phải khớp số của kế toán. "
            "Bạn thay đổi mô hình thế nào?"
        ),
        "hints": [
            vi("Lấy trung bình các tỷ lệ thì một đơn nhỏ được tính nặng bao nhiêu so với một đơn lớn?"),
            vi("Kế toán tính từ những con số nào?"),
            vi("Con số nào cộng được qua mọi chiều?"),
        ],
        "options": [
            opt(
                "Đổi dashboard sang trung bình có trọng số theo `net_amount`, vẫn giữ cột `discount_pct` trong bảng fact.",
                "Có thể ra gần 7% nếu chọn đúng trọng số, nhưng mỗi dashboard phải nhớ công thức này. Trọng số theo tiền sau giảm cũng không đúng định nghĩa kế toán, vốn chia cho tiền hàng gốc.",
            ),
            opt(
                "Lưu `gross_amount` và `discount_amount` cho mỗi dòng, bỏ `discount_pct`; tỷ lệ = SUM(discount_amount) / SUM(gross_amount), tính ở bước cuối.",
                "Hai thành phần đều additive, nên cộng theo bất kỳ chiều nào cũng đúng, rồi chia ở bước cuối. Công thức đúng như kế toán tính, nên lúc nào cũng khớp.",
            ),
            opt(
                "Tạo bảng tổng hợp tỷ lệ giảm giá theo tháng, do kế toán duyệt mỗi cuối tháng, cho dashboard đọc.",
                "Số tháng sẽ khớp, nhưng phòng kinh doanh cần xem theo ngày, kênh và nhóm hàng. Bảng tổng hợp theo tháng không cắt nhỏ được như vậy.",
            ),
            opt(
                "Giữ `discount_pct` và thêm `discount_pct_monthly` tính sẵn cho mỗi dòng bằng tỷ lệ của cả tháng.",
                "Cột cấp tháng chép vào từng dòng là trộn grain. Theo kênh hay nhóm hàng vẫn không có con số đúng.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Tỷ lệ là số đo non-additive. Lấy trung bình các tỷ lệ thì đơn 50.000 đồng nặng ngang đơn 5 triệu đồng, nên ra 12%. "
            "Kimball khuyên lưu các thành phần cộng được, ở đây là tiền hàng gốc và tiền giảm, rồi mới chia ở bước cuối. "
            "Cắt theo chiều nào cũng đúng, vì tử số và mẫu số đều cộng được qua mọi chiều."
        ),
        "tradeoff": vi(
            "Người dùng không còn kéo thẳng một cột tỷ lệ ra dùng được. Phải định nghĩa measure một lần ở lớp semantic và cấm dùng AVG cho nó."
        ),
        "changes_when": vi(
            "Nếu cần tỷ lệ giảm của từng dòng để soi lỗi nhập liệu, có thể tính nó lúc đọc từ hai cột. Không cần lưu thành cột."
        ),
        "follow_up": vi("Biên lợi nhuận phần trăm theo nhóm hàng thì lưu những cột nào?"),
        "spoken": vi(
            "Discount_pct là non-additive, lấy trung bình thì đơn nhỏ bị tính nặng ngang đơn lớn, nên ra 12%. "
            "Em lưu gross_amount và discount_amount, cả hai đều cộng được, rồi chia ở bước cuối. "
            "Đó đúng là công thức của kế toán, nên cắt theo ngày, kênh hay nhóm hàng cũng khớp. "
            "Em sẽ định nghĩa measure này ở lớp semantic để không ai dùng AVG nữa."
        ),
    },
    {
        "id": "sys-mo-grain-1",
        "title": vi("Một dòng nghĩa là gì"),
        "kind": "single",
        "node": P("grain"),
        "level": J,
        "skill": "modeling",
        "minutes": 3,
        "objective": vi("Phát biểu grain bằng lời nghiệp vụ trước khi chọn cột."),
        "tags": ["topic:grain"],
        "prompt": vi(
            "Trưởng nhóm giao bạn thiết kế bảng fact cho quy trình bán hàng. Analyst muốn biết sản phẩm nào bán chạy, theo giờ trong ngày, theo kênh, và cả những câu hỏi chưa nghĩ ra. "
            "Theo quy trình bốn bước của Kimball, bạn đã chọn quy trình kinh doanh là bán hàng. "
            "Việc tiếp theo là gì?"
        ),
        "hints": [
            vi("Bước hai trong bốn bước là gì?"),
            vi("\"Những câu hỏi chưa nghĩ ra\" gợi ý mức chi tiết nào?"),
        ],
        "options": [
            opt(
                "Liệt kê mọi số đo phòng kinh doanh đang dùng, rồi chọn các dimension cần để tính chúng.",
                "Số đo là bước bốn. Chọn số đo trước grain dễ dẫn tới trộn số đo cấp đơn với cấp dòng hàng.",
            ),
            opt(
                "Dựng bảng tổng hợp doanh thu theo ngày và sản phẩm, vì đó là báo cáo hay dùng nhất.",
                "Bảng theo ngày không trả lời được câu hỏi theo giờ, và đã ngầm đoán trước mọi câu hỏi. Nó có thể là bảng phụ, không phải bảng gốc.",
            ),
            opt(
                "Chọn các dimension: ngày, khách, sản phẩm, kênh; grain sẽ tự suy ra từ tổ hợp các khóa này.",
                "Dimension phải khớp với grain đã chốt. Đi ngược lại thì không biết một dòng nghĩa là gì, và cùng tổ hợp khóa có thể có nhiều dòng.",
            ),
            opt(
                "Khai báo grain bằng một câu: \"một dòng là một sản phẩm trong một đơn hàng\", mức chi tiết thấp nhất mà quy trình ghi lại.",
                "Đây đúng là bước hai. Atomic grain chi tiết nhất nên trả lời được cả câu hỏi theo giờ lẫn câu hỏi chưa nghĩ ra. Dimension và số đo chọn sau, khớp theo câu này.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "Bốn bước của Kimball là: quy trình, grain, dimension, số đo. Grain chốt trước để mọi cột thêm vào đều khớp với nó. "
            "Nên chọn atomic grain, tức mức thấp nhất mà quy trình ghi lại. Dữ liệu chi tiết trả lời được những câu hỏi chưa ai nghĩ tới."
        ),
        "tradeoff": vi("Atomic grain có nhiều dòng hơn bảng tổng hợp. Có thể dựng thêm bảng tổng hợp để tăng tốc khi cần."),
        "changes_when": vi(
            "Nếu nguồn chỉ cung cấp số tổng theo ngày, atomic grain của quy trình đó là ngày. Không thể chi tiết hơn dữ liệu có."
        ),
        "follow_up": vi("Phí giao hàng tính cho cả đơn có khớp grain này không?"),
        "spoken": vi(
            "Sau khi chọn quy trình bán hàng, em khai báo grain trước: một dòng là một sản phẩm trong một đơn hàng. "
            "Đây là mức chi tiết thấp nhất, nên trả lời được cả câu hỏi theo giờ lẫn những câu chưa ai hỏi. "
            "Rồi em mới chọn dimension và số đo khớp với câu đó."
        ),
    },
    {
        "id": "sys-mo-grain-2",
        "title": vi("Phí giao hàng bị nhân ba"),
        "kind": "single",
        "node": P("grain"),
        "level": M,
        "skill": "modeling",
        "minutes": 5,
        "objective": vi("Xử lý số đo cấp đơn trong bảng fact cấp dòng hàng."),
        "tags": ["topic:grain", "topic:fact-table"],
        "prompt": vi(
            "`fact_sales` ở grain dòng hàng. Ai đó đã chép `shipping_fee` của cả đơn vào mọi dòng, nên báo cáo phí giao hàng tháng 3 ra 2,1 tỷ đồng, hóa đơn thật là 0,9 tỷ. "
            "Phòng tài chính cần tổng phí giao hàng theo tháng và theo tỉnh khớp với hóa đơn. Phòng kinh doanh chưa thống nhất được cách chia phí cho từng sản phẩm. "
            "Bạn sửa thế nào?"
        ),
        "hints": [
            vi("Phí giao hàng thuộc về mức nào: dòng hàng hay đơn hàng?"),
            vi("Phân bổ cần một quy tắc. Quy tắc đó đã có chưa?"),
            vi("Có cách nào đúng mà không cần chọn quy tắc?"),
        ],
        "options": [
            opt(
                "Giữ cột trong `fact_sales` và đổi báo cáo sang `SUM(DISTINCT shipping_fee)`.",
                "Hai đơn khác nhau cùng phí 30.000 đồng sẽ chỉ được tính một lần. Con số vẫn sai, chỉ là sai theo hướng khác.",
            ),
            opt(
                "Chia đều phí cho số dòng của đơn, ghi phần chia vào mỗi dòng của `fact_sales`.",
                "Tổng sẽ khớp, nhưng chia đều là một quy tắc phân bổ mà phòng kinh doanh chưa đồng ý. Báo cáo theo sản phẩm sẽ mang một con số chưa ai duyệt.",
            ),
            opt(
                "Bỏ `shipping_fee` khỏi `fact_sales`, tạo `fact_order` ở grain một dòng là một đơn hàng, chứa phí giao hàng và các khóa cấp đơn.",
                "Phí nằm đúng grain của nó, nên cộng theo tháng và tỉnh khớp hóa đơn. Không cần chọn quy tắc phân bổ khi chưa có quyết định.",
            ),
            opt(
                "Đổi `fact_sales` sang grain đơn hàng, gộp các dòng hàng thành tổng tiền mỗi đơn.",
                "Phí giao hàng sẽ đúng, nhưng mất chi tiết sản phẩm. Câu hỏi sản phẩm nào bán chạy không còn trả lời được.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "Phí giao hàng thuộc về cả đơn, không khớp grain dòng hàng. Kimball nói các grain khác nhau phải ở các bảng khác nhau. "
            "Bảng `fact_order` ở grain đơn hàng giữ phí đúng một lần mỗi đơn, nên tổng khớp hóa đơn. "
            "`fact_sales` vẫn giữ chi tiết sản phẩm."
        ),
        "tradeoff": vi(
            "Báo cáo kết hợp phí giao hàng với doanh thu theo sản phẩm phải ghép hai bảng, hoặc chờ có quy tắc phân bổ."
        ),
        "changes_when": vi(
            "Khi phòng kinh doanh chốt quy tắc, ví dụ chia theo tỷ lệ tiền hàng, có thể thêm cột phí đã phân bổ vào `fact_sales`, miễn là tổng các dòng bằng phí của đơn."
        ),
        "follow_up": vi("Nếu chia theo tỷ lệ tiền hàng, làm sao để tổng các dòng đúng bằng phí đơn khi có làm tròn?"),
        "spoken": vi(
            "Phí giao hàng thuộc grain đơn hàng, chép vào từng dòng là trộn grain nên mới bị nhân lên. "
            "Em tách ra fact_order, mỗi dòng một đơn, giữ phí đúng một lần, nên tổng khớp hóa đơn. "
            "Chia phí xuống dòng hàng cũng được, nhưng đó là quy tắc kinh doanh, phải đợi phòng kinh doanh chốt."
        ),
    },
    {
        "id": "sys-mo-grain-3",
        "title": vi("Bảng tổng hợp hay atomic"),
        "kind": "single",
        "node": P("grain"),
        "level": S,
        "skill": "cost",
        "minutes": 7,
        "objective": vi("Cân nhắc atomic grain với bảng tổng hợp khi có ràng buộc chi phí và tốc độ."),
        "tags": ["topic:grain", "topic:aggregate"],
        "prompt": vi(
            "Kho phân tích tính tiền theo lượng dữ liệu quét. `fact_order_line` có 15 triệu dòng sau 3 năm. "
            "Dashboard trang chủ, mở khoảng 2.000 lần mỗi ngày, chỉ hiện doanh thu theo ngày và nhóm hàng, và đang quét cả bảng mỗi lần mở. "
            "Team tài chính đề xuất xóa bảng atomic, chỉ giữ bảng tổng hợp theo ngày cho rẻ. Analyst vẫn thường xuyên hỏi theo giờ, theo khách và theo đơn. "
            "Bạn chọn cách nào?"
        ),
        "hints": [
            vi("Ai cần dữ liệu chi tiết, ai chỉ cần số tổng?"),
            vi("Xóa bảng atomic thì câu hỏi nào không trả lời được nữa?"),
            vi("Chi phí đến chủ yếu từ việc lưu hay từ việc quét lặp lại?"),
        ],
        "options": [
            opt(
                "Xóa bảng atomic, chỉ giữ bảng tổng hợp theo ngày và nhóm hàng như tài chính đề xuất.",
                "Rẻ nhất, nhưng mất vĩnh viễn câu trả lời theo giờ, theo khách, theo đơn mà analyst đang cần thường xuyên.",
            ),
            opt(
                "Giữ bảng atomic, thêm bảng tổng hợp theo ngày và nhóm hàng cho dashboard trang chủ đọc; analyst vẫn query bảng atomic.",
                "2.000 lần mở mỗi ngày chỉ quét bảng tổng hợp nhỏ, nên chi phí giảm mạnh. Bảng atomic vẫn còn cho các câu hỏi chi tiết. Mỗi bảng có grain riêng.",
            ),
            opt(
                "Giữ bảng atomic, cho dashboard trang chủ cache kết quả trong trình duyệt của từng người dùng 24 giờ.",
                "Mỗi người dùng vẫn quét cả bảng ở lần mở đầu tiên trong ngày. Số liệu cũng có thể cũ tới một ngày mà không ai biết.",
            ),
            opt(
                "Giữ bảng atomic, nhưng chỉ giữ 3 tháng gần nhất; dữ liệu cũ hơn thì gộp theo ngày.",
                "Cách này giảm dữ liệu lưu, nhưng dashboard trang chủ vẫn quét bảng mỗi lần mở. Câu hỏi chi tiết về năm trước cũng mất.",
            ),
        ],
        "correct": [1],
        "explain": vi(
            "Chi phí chủ yếu đến từ 2.000 lần quét cả bảng mỗi ngày, không phải từ việc lưu 15 triệu dòng. "
            "Bảng tổng hợp theo ngày và nhóm hàng phục vụ đúng dashboard đó với ít dữ liệu quét. "
            "Kimball khuyên giữ atomic grain làm gốc, vì bảng tổng hợp đã ngầm đoán trước câu hỏi. Analyst vẫn cần câu hỏi theo giờ, theo khách."
        ),
        "tradeoff": vi(
            "Thêm một bảng phải nạp và kiểm tra. Tổng của bảng tổng hợp phải khớp với bảng atomic, nên cần một bài kiểm tra so sánh hai bảng."
        ),
        "changes_when": vi(
            "Nếu thật sự không ai cần chi tiết dữ liệu cũ, ví dụ quy định chỉ giữ 2 năm, có thể xóa dòng atomic cũ theo chính sách lưu trữ."
        ),
        "follow_up": vi("Làm sao phát hiện bảng tổng hợp lệch với bảng atomic sau một lần nạp lỗi?"),
        "spoken": vi(
            "Chi phí đến từ 2.000 lần quét cả bảng mỗi ngày, không phải từ việc lưu. "
            "Em giữ bảng atomic làm gốc và thêm bảng tổng hợp theo ngày, nhóm hàng cho dashboard trang chủ. "
            "Xóa bảng atomic thì rẻ hơn, nhưng analyst mất luôn câu hỏi theo giờ và theo khách. "
            "Em sẽ thêm một bài kiểm tra để tổng hai bảng luôn khớp nhau."
        ),
    },
    {
        "id": "sys-mo-scd-1",
        "title": vi("Báo cáo năm ngoái bị đổi"),
        "kind": "single",
        "node": P("scd"),
        "level": J,
        "skill": "modeling",
        "minutes": 3,
        "objective": vi("Nhận ra SCD type 1 làm mất lịch sử và chọn type 2 khi cần giá trị lúc xảy ra."),
        "tags": ["topic:scd", "topic:dimension"],
        "prompt": vi(
            "`dim_customer` đang ghi đè `city` mỗi khi khách đổi địa chỉ. Khi một khách chuyển từ Hà Nội vào Đà Nẵng, doanh thu năm 2025 của khách đó chuyển sang Đà Nẵng, và báo cáo năm 2025 đã gửi ban giám đốc không còn khớp khi chạy lại. "
            "Ban giám đốc yêu cầu doanh thu tính theo thành phố khách ở lúc mua, và báo cáo cũ chạy lại phải ra đúng số cũ. "
            "Bạn chọn cách nào?"
        ),
        "hints": [
            vi("Ghi đè thì giá trị cũ còn ở đâu không?"),
            vi("Cần giữ nhiều phiên bản của cùng một khách. Mỗi phiên bản là gì?"),
        ],
        "options": [
            opt(
                "Dùng SCD type 2 cho `city`: khi đổi, đóng dòng cũ và thêm dòng mới với surrogate key mới, `valid_from`, `valid_to`; đơn mới trỏ tới dòng mới.",
                "Đơn cũ vẫn trỏ tới dòng Hà Nội, đơn mới trỏ tới dòng Đà Nẵng. Doanh thu tính theo thành phố lúc mua, báo cáo cũ chạy lại ra đúng số cũ.",
            ),
            opt(
                "Giữ ghi đè, nhưng lưu bản PDF của mỗi báo cáo đã gửi để đối chiếu khi cần.",
                "Bản PDF giữ được con số đã gửi, nhưng chạy lại báo cáo vẫn ra số khác. Mọi phân tích mới vẫn tính sai thành phố.",
            ),
            opt(
                "Thêm cột `previous_city` vào `dim_customer` (type 3) để giữ thành phố trước đó.",
                "Chỉ giữ được một lần thay đổi. Khách chuyển nhà lần hai thì mất thành phố đầu tiên. Báo cáo cũng phải tự đoán đơn nào dùng cột nào.",
            ),
            opt(
                "Cập nhật lại `customer_city` trong mọi dòng fact cũ của khách về giá trị đúng lúc mua.",
                "Bảng fact không nên chứa cột mô tả khách. Sửa hàng loạt dòng fact cho mỗi lần đổi địa chỉ vừa tốn kém vừa dễ sai.",
            ),
        ],
        "correct": [0],
        "explain": vi(
            "Ghi đè (type 1) xóa giá trị cũ, nên mọi đơn cũ lẫn mới đều thấy thành phố mới. "
            "SCD type 2 thêm một dòng cho mỗi lần thay đổi, mỗi dòng có surrogate key và khoảng hiệu lực riêng. "
            "Đơn hàng trỏ tới dòng đúng lúc mua, nên doanh thu cũ không chuyển theo."
        ),
        "tradeoff": vi(
            "Dimension có nhiều dòng hơn. Câu hỏi \"khách đang ở đâu\" phải lọc dòng hiện tại."
        ),
        "changes_when": vi(
            "Nếu báo cáo luôn cần thành phố hiện tại, ví dụ để gửi khuyến mãi theo vùng, type 1 là đủ."
        ),
        "follow_up": vi("Pipeline nạp fact chọn dòng nào của khách cho một đơn đến trễ hai ngày?"),
        "spoken": vi(
            "Ghi đè là type 1, nó xóa thành phố cũ nên doanh thu cũ chuyển theo. "
            "Em dùng type 2 cho city: mỗi lần đổi thì đóng dòng cũ, thêm dòng mới có surrogate key và valid_from, valid_to. "
            "Đơn cũ vẫn trỏ dòng Hà Nội, nên báo cáo 2025 chạy lại vẫn ra số cũ."
        ),
    },
    {
        "id": "sys-mo-scd-2",
        "title": vi("Đơn đến trễ trỏ nhầm dòng"),
        "kind": "single",
        "node": P("scd"),
        "level": M,
        "skill": "reliability",
        "minutes": 5,
        "objective": vi("Nối fact với đúng phiên bản của dimension type 2 theo ngày sự kiện."),
        "tags": ["topic:scd", "topic:surrogate-key"],
        "prompt": vi(
            "`dim_customer` dùng type 2 cho `city`. Pipeline nạp `fact_order_line` tra `customer_key` bằng câu `WHERE customer_id = ? AND is_current = true`. "
            "Đơn từ app di động đôi khi đến trễ tới 3 ngày. Một khách đặt hàng ngày 09/04 khi còn ở Hà Nội, chuyển vào Đà Nẵng ngày 10/04, và đơn đến kho ngày 11/04 thì bị gán cho Đà Nẵng. "
            "Yêu cầu là mỗi đơn mang thành phố lúc đặt, kể cả khi đến trễ. "
            "Bạn sửa câu tra khóa thế nào?"
        ),
        "hints": [
            vi("Lúc đơn đến kho, dòng hiện tại của khách là dòng nào?"),
            vi("Ngày nào quyết định đơn thuộc phiên bản nào: ngày đặt hay ngày nạp?"),
            vi("Dòng type 2 có những cột nào để so ngày?"),
        ],
        "options": [
            opt(
                "Nạp fact ngay khi đơn đến, giữ `is_current = true`, rồi một job hằng tuần sửa lại `customer_key` của các đơn đến trễ.",
                "Trong một tuần, báo cáo mang thành phố sai. Job sửa lại cũng phải dùng đúng phép so ngày, vậy nên làm ngay từ đầu.",
            ),
            opt(
                "Chặn việc đổi `city` trong `dim_customer` cho tới khi mọi đơn của khách trong 3 ngày gần nhất đã về.",
                "Dimension sẽ trễ so với thực tế. Đơn đặt sau khi chuyển nhà nhưng trước khi được mở chặn sẽ mang thành phố cũ.",
            ),
            opt(
                "Dùng `customer_id` (natural key) làm khóa nối trong fact thay cho `customer_key`, để mọi đơn của khách luôn nối được.",
                "Một `customer_id` có nhiều dòng trong dimension type 2, nên mỗi dòng fact sẽ nối ra nhiều dòng và doanh thu bị nhân lên.",
            ),
            opt(
                "Tra theo ngày đặt hàng: `WHERE customer_id = ? AND order_date >= valid_from AND order_date < valid_to`.",
                "Chọn phiên bản theo ngày xảy ra sự kiện, không theo lúc nạp. Đơn ngày 09/04 rơi vào khoảng hiệu lực của dòng Hà Nội, dù đến kho ngày 11/04.",
            ),
        ],
        "correct": [3],
        "explain": vi(
            "Dòng `is_current` là phiên bản đúng ở thời điểm nạp, không phải ở thời điểm đặt hàng. "
            "Với type 2, fact phải nối tới dòng có khoảng hiệu lực chứa ngày của sự kiện. "
            "Dùng khoảng nửa mở `>= valid_from AND < valid_to` để mỗi ngày chỉ rơi vào đúng một dòng."
        ),
        "tradeoff": vi(
            "Phép tra theo khoảng chậm hơn tra bằng một giá trị. Khi nạp nhiều đơn, nên join theo lô thay vì tra từng đơn."
        ),
        "changes_when": vi(
            "Nếu cần giờ chính xác, ví dụ khách đổi hạng thành viên giữa ngày, khoảng hiệu lực phải dùng timestamp thay cho date."
        ),
        "follow_up": vi("Nếu đơn đến trước cả khi dòng khách được tạo trong dimension thì làm sao?"),
        "spoken": vi(
            "Is_current chỉ đúng tại lúc nạp, còn đơn đến trễ thì thuộc phiên bản cũ. "
            "Em tra theo ngày đặt: order_date lớn hơn hoặc bằng valid_from và nhỏ hơn valid_to. "
            "Đơn ngày 9 rơi vào dòng Hà Nội dù đến kho ngày 11. "
            "Em dùng khoảng nửa mở để mỗi ngày chỉ khớp một dòng."
        ),
    },
    {
        "id": "sys-mo-scd-3",
        "title": vi("Cột nào type 1, cột nào type 2"),
        "kind": "single",
        "node": P("scd"),
        "level": S,
        "skill": "tradeoff",
        "minutes": 7,
        "objective": vi("Chọn cách xử lý thay đổi theo từng cột, cân nhắc kích thước dimension."),
        "tags": ["topic:scd", "tool:dbt"],
        "prompt": vi(
            "`dim_customer` có 300.000 khách và các cột `full_name`, `phone`, `city`, `membership_tier`, `loyalty_points`. "
            "Báo cáo cần doanh thu theo thành phố và theo hạng thành viên tại lúc mua. `loyalty_points` đổi sau mỗi đơn, khoảng 2 triệu lần mỗi năm. Tên và số điện thoại thỉnh thoảng được sửa lỗi. "
            "Team dùng dbt snapshot với chiến lược `check`. Bạn cấu hình thế nào?"
        ),
        "hints": [
            vi("Báo cáo cần giá trị lúc mua cho những cột nào?"),
            vi("Nếu `loyalty_points` là type 2, mỗi năm thêm bao nhiêu dòng?"),
            vi("Một snapshot với `check_cols: all` sẽ theo dõi những cột nào?"),
        ],
        "options": [
            opt(
                "Snapshot với `check_cols: all` để không mất lịch sử của cột nào.",
                "`loyalty_points` đổi khoảng 2 triệu lần mỗi năm, nên dimension 300.000 khách sẽ có thêm hàng triệu dòng mỗi năm. Sửa lỗi chính tả trong tên cũng tạo phiên bản mới vô nghĩa.",
            ),
            opt(
                "Không dùng snapshot; ghi đè mọi cột, và lưu `city`, `membership_tier` vào bảng fact lúc nạp.",
                "Báo cáo đúng giá trị lúc mua, nhưng bảng fact lại chứa cột mô tả. Đây đúng là lỗi trộn fact với dimension.",
            ),
            opt(
                "Snapshot chỉ với `check_cols: [city, membership_tier]` (type 2); `full_name`, `phone` ghi đè (type 1); `loyalty_points` không đưa vào dimension type 2.",
                "Chỉ hai cột báo cáo cần giá trị lúc mua mới tạo phiên bản mới. Dimension tăng chậm. Điểm tích lũy đổi liên tục để ở chỗ khác, ví dụ một bảng snapshot riêng.",
            ),
            opt(
                "Snapshot với `check_cols: [loyalty_points]` vì đó là cột đổi nhiều nhất, cần theo dõi kỹ nhất.",
                "Đây là cột làm dimension phình nhanh nhất. Hai cột báo cáo thật sự cần lại không được giữ lịch sử.",
            ),
        ],
        "correct": [2],
        "explain": vi(
            "SCD được chọn theo từng cột. Chỉ cột nào báo cáo cần giá trị lúc xảy ra mới dùng type 2: ở đây là `city` và `membership_tier`. "
            "Cột đổi sau mỗi đơn như `loyalty_points` sẽ làm dimension phình theo số đơn, nên để ở chỗ khác. "
            "Sửa lỗi tên và số điện thoại thì ghi đè."
        ),
        "tradeoff": vi(
            "Cấu hình phức tạp hơn một snapshot theo dõi mọi cột. Phải ghi lại vì sao mỗi cột chọn type đó, để người sau không thêm cột vào `check_cols` mà không nghĩ."
        ),
        "changes_when": vi(
            "Nếu sau này cần phân tích điểm tích lũy theo thời gian, dùng một periodic snapshot riêng, ví dụ điểm của mỗi khách cuối mỗi tháng."
        ),
        "follow_up": vi("Với chiến lược `check`, chuyện gì xảy ra nếu nguồn trả về `city` có thêm khoảng trắng ở cuối?"),
        "spoken": vi(
            "Em chọn theo từng cột. City và membership_tier là type 2 vì báo cáo cần giá trị lúc mua, nên chỉ hai cột này vào check_cols. "
            "Tên và số điện thoại thì ghi đè. "
            "Loyalty_points đổi sau mỗi đơn, đưa vào type 2 thì dimension phình theo số đơn, nên em để nó ở bảng khác. "
            "Em sẽ ghi lại lý do để người sau không thêm cột bừa."
        ),
    },
    {
        "id": "sys-mo-multi-fact-columns",
        "title": vi("Cột nào không thuộc bảng fact"),
        "kind": "multi",
        "node": G,
        "level": M,
        "skill": "modeling",
        "minutes": 4,
        "objective": vi("Nhận ra cột mô tả và số đo sai grain lẫn vào bảng fact."),
        "tags": ["topic:fact-table", "topic:grain", "topic:dimension"],
        "prompt": vi(
            "Bản thiết kế `fact_order_line` có grain \"một dòng là một sản phẩm trong một đơn hàng\" và các cột dưới đây. "
            "Cột nào **không nên** nằm trong bảng này? Chọn tất cả đáp án đúng."
        ),
        "hints": [
            vi("Với mỗi cột, hỏi: nó là khóa, số đo của dòng hàng, hay là mô tả?"),
            vi("Một số đo có thể đúng loại nhưng sai mức chi tiết."),
        ],
        "options": [
            opt(
                "`customer_key`",
                "Khóa trỏ tới `dim_customer`. Bảng fact cần nó.",
            ),
            opt(
                "`customer_city`",
                "Thành phố mô tả khách, thuộc `dim_customer`. Đặt ở fact thì đổi địa chỉ phải sửa nhiều dòng, và không chọn được type 1 hay type 2.",
            ),
            opt(
                "`net_amount`",
                "Số tiền của dòng hàng, đúng grain. Đây là số đo additive.",
            ),
            opt(
                "`order_shipping_fee`",
                "Phí giao hàng thuộc cả đơn. Chép vào mỗi dòng hàng thì tổng phí bị nhân theo số dòng.",
            ),
            opt(
                "`order_number`",
                "Degenerate dimension: cần để nhóm các dòng của một đơn, không có mô tả nào để tách ra bảng riêng.",
            ),
            opt(
                "`product_category_name`",
                "Nhóm hàng mô tả sản phẩm, thuộc `dim_product`.",
            ),
        ],
        "correct": [1, 3, 5],
        "explain": vi(
            "Bảng fact giữ khóa, số đo đúng grain, và degenerate dimension như số đơn. "
            "Cột mô tả khách và sản phẩm thuộc dimension. "
            "Số đo cấp đơn như phí giao hàng không khớp grain dòng hàng, nên phải ở bảng riêng hoặc được phân bổ theo quy tắc rõ ràng."
        ),
        "tradeoff": vi(
            "Bảng fact gọn thì báo cáo phải join. Bù lại, mô tả chỉ đổi ở một chỗ, và mọi số đo cộng lên đều đúng."
        ),
        "pitfalls": [
            vi("Nghĩ `order_number` cũng phải tách ra dimension riêng. Nó không có mô tả gì thêm, nên giữ trong fact là đúng."),
        ],
    },
    {
        "id": "sys-mo-case-shop-warehouse",
        "title": vi("Thiết kế kho phân tích cho cửa hàng online"),
        "kind": "case",
        "node": G,
        "level": S,
        "skill": "modeling",
        "minutes": 15,
        "objective": vi(
            "Đi từ database bán hàng tới star schema: chốt grain, xếp cột, xử lý số đo cấp đơn, giữ lịch sử dimension và nạp fact đúng phiên bản."
        ),
        "tags": ["topic:star-schema", "topic:grain", "topic:scd", "tool:postgresql", "tool:dbt"],
        "prompt": vi(
            """
**Thiết kế kho phân tích cho cửa hàng đồ gia dụng.** Ứng dụng bán hàng chạy trên PostgreSQL, ở 3NF, với các bảng
`customers`, `orders`, `order_lines`, `products`. Dữ liệu được chép sang một kho phân tích dạng cột mỗi 15 phút.
Bạn thiết kế mô hình cho báo cáo bán hàng. Trả lời từng quyết định như khi đứng trước người phỏng vấn.
"""
        ),
        "hints": [
            vi("Đi theo bốn bước của Kimball: quy trình, grain, dimension, số đo."),
            vi("Mỗi yêu cầu trong bảng loại bớt một hướng làm sai. Đọc kỹ yêu cầu về thành phố và phí giao hàng."),
        ],
        "requirements": [
            [vi("Khối lượng"), vi("300.000 khách, 8.000 sản phẩm, khoảng 5 triệu dòng hàng mỗi năm")],
            [vi("Câu hỏi"), vi("Doanh thu theo giờ, ngày, sản phẩm, nhóm hàng, kênh, thành phố")],
            [vi("Lịch sử"), vi("Thành phố và hạng thành viên tính theo lúc mua")],
            [vi("Phí giao hàng"), vi("Một khoản cho cả đơn; tổng theo tháng phải khớp hóa đơn")],
            [vi("Dữ liệu trễ"), vi("Đơn từ app di động có thể đến trễ tới 3 ngày")],
            [vi("Người dùng"), vi("Analyst tự làm báo cáo bằng công cụ BI kéo thả")],
        ],
        "steps": [
            {
                "kind": "single",
                "criterion": vi("Grain của bảng fact chính"),
                "points": 20,
                "prompt": vi("Bạn khai báo grain của bảng fact bán hàng thế nào?"),
                "options": [
                    opt(
                        "Một dòng là doanh thu của một sản phẩm trong một ngày.",
                        "Không trả lời được câu hỏi theo giờ, theo khách hay theo đơn. Bảng này có thể dựng thêm sau, nhưng không làm bảng gốc.",
                    ),
                    opt(
                        "Một dòng là một đơn hàng, với tổng tiền của đơn.",
                        "Mất chi tiết sản phẩm, nên không trả lời được doanh thu theo sản phẩm và nhóm hàng.",
                    ),
                    opt(
                        "Một dòng là một sản phẩm trong một đơn hàng.",
                        "Đây là atomic grain của quy trình bán hàng. Nó trả lời được mọi câu hỏi trong yêu cầu, kể cả theo giờ.",
                    ),
                    opt(
                        "Một dòng là một khách trong một tháng, với tổng chi tiêu.",
                        "Đây là grain của một bảng tổng hợp khác. Nó mất chi tiết sản phẩm và giờ.",
                    ),
                ],
                "correct": [2],
            },
            {
                "kind": "multi",
                "criterion": vi("Xếp cột vào fact và dimension"),
                "points": 20,
                "prompt": vi("Những cột nào nằm trong `fact_order_line`? Chọn tất cả."),
                "options": [
                    opt("`customer_key`, `product_key`, `date_key`", "Khóa trỏ tới dimension: bảng fact cần chúng."),
                    opt("`quantity`, `net_amount`, `discount_amount`", "Số đo của dòng hàng, đúng grain và cộng được."),
                    opt("`customer_city`, `membership_tier`", "Mô tả khách, thuộc `dim_customer`, nơi chọn được type 2."),
                    opt("`order_number`", "Degenerate dimension: nhóm các dòng của một đơn, không cần bảng riêng."),
                    opt("`category_name`", "Mô tả sản phẩm, thuộc `dim_product`, làm phẳng ngay trên dòng sản phẩm."),
                ],
                "correct": [0, 1, 3],
            },
            {
                "kind": "single",
                "criterion": vi("Phí giao hàng cấp đơn"),
                "points": 15,
                "prompt": vi("Phí giao hàng của cả đơn đặt ở đâu?"),
                "options": [
                    opt(
                        "Chép phí vào mọi dòng hàng của đơn trong `fact_order_line`.",
                        "Trộn grain: đơn ba sản phẩm có phí bị tính ba lần, tổng không khớp hóa đơn.",
                    ),
                    opt(
                        "Một bảng `fact_order` ở grain một dòng là một đơn, chứa phí giao hàng và các khóa cấp đơn.",
                        "Phí nằm đúng grain, nên tổng theo tháng khớp hóa đơn. Khi có quy tắc phân bổ được duyệt, có thể thêm cột phí đã phân bổ vào bảng dòng hàng.",
                    ),
                    opt(
                        "Một cột trong `dim_customer`, vì phí phụ thuộc địa chỉ khách.",
                        "Phí là số đo của từng đơn, không phải mô tả khách. Đặt ở dimension thì mỗi khách chỉ có một con số.",
                    ),
                    opt(
                        "Không lưu; báo cáo tự tính phí từ bảng giá giao hàng theo tỉnh.",
                        "Phí thật phụ thuộc khuyến mãi, cân nặng, thời điểm. Tính lại từ bảng giá sẽ không khớp hóa đơn.",
                    ),
                ],
                "correct": [1],
            },
            {
                "kind": "single",
                "criterion": vi("Lịch sử thành phố và hạng thành viên"),
                "points": 20,
                "prompt": vi("`dim_customer` xử lý thay đổi `city` và `membership_tier` thế nào?"),
                "options": [
                    opt(
                        "Type 1: ghi đè, vì dimension chỉ nên có một dòng mỗi khách.",
                        "Doanh thu cũ sẽ chuyển theo thành phố mới, trái yêu cầu tính theo lúc mua.",
                    ),
                    opt(
                        "Type 3: thêm cột `previous_city`, `previous_tier`.",
                        "Chỉ giữ một lần thay đổi, và báo cáo phải tự đoán đơn nào dùng cột nào.",
                    ),
                    opt(
                        "Không giữ trong dimension; chụp lại toàn bộ bảng `customers` mỗi ngày làm bảng riêng.",
                        "Có lịch sử theo ngày, nhưng bảng tăng 300.000 dòng mỗi ngày dù gần như không ai đổi. Fact cũng không có khóa ổn định để nối.",
                    ),
                    opt(
                        "Type 2 cho hai cột này: mỗi thay đổi tạo dòng mới với surrogate key, `valid_from`, `valid_to`, `is_current`; các cột khác ghi đè.",
                        "Chỉ hai cột cần giá trị lúc mua mới tạo phiên bản, nên dimension tăng chậm. Đơn cũ vẫn trỏ phiên bản cũ.",
                    ),
                ],
                "correct": [3],
            },
            {
                "kind": "single",
                "criterion": vi("Nạp fact với đơn đến trễ"),
                "points": 15,
                "prompt": vi("Đơn đến trễ 3 ngày. Pipeline chọn `customer_key` thế nào?"),
                "options": [
                    opt(
                        "Lấy dòng có `is_current = true` của khách.",
                        "Nếu khách đổi thành phố trong 3 ngày đó, đơn cũ sẽ trỏ phiên bản mới.",
                    ),
                    opt(
                        "Lấy dòng của khách có `valid_from <= order_date < valid_to`.",
                        "Chọn phiên bản theo ngày xảy ra sự kiện, nên đơn đến trễ vẫn mang thành phố lúc đặt.",
                    ),
                    opt(
                        "Lấy dòng có `customer_key` lớn nhất của khách.",
                        "Đó là phiên bản mới nhất, cùng lỗi như dùng `is_current`.",
                    ),
                    opt(
                        "Nối bằng `customer_id`, bỏ qua `customer_key`.",
                        "Một khách có nhiều dòng type 2, nên một dòng fact nối ra nhiều dòng và doanh thu bị nhân lên.",
                    ),
                ],
                "correct": [1],
            },
            {
                "kind": "single",
                "criterion": vi("Dễ dùng cho analyst"),
                "points": 10,
                "prompt": vi("Hierarchy sản phẩm → nhóm hàng → ngành hàng cố định ba tầng. Bạn đặt nó thế nào?"),
                "options": [
                    opt(
                        "Ba bảng `dim_product`, `dim_category`, `dim_department` nối tiếp nhau.",
                        "Snowflake: analyst kéo thả khó tự nối, báo cáo dễ bị trống.",
                    ),
                    opt(
                        "Làm phẳng thành cột `category_name`, `department_name` trên `dim_product`.",
                        "Analyst chỉ nối fact với một dimension. Lặp tên trên 8.000 dòng không đáng kể.",
                    ),
                    opt(
                        "Đưa `category_name` và `department_name` vào bảng fact.",
                        "Cột mô tả lặp trên hàng triệu dòng fact, đổi tên nhóm phải sửa cả bảng fact.",
                    ),
                    opt(
                        "Để analyst tự viết SQL nối bảng gốc của PostgreSQL.",
                        "Mỗi người nối một kiểu, ra mỗi người một con số.",
                    ),
                ],
                "correct": [1],
            },
        ],
        "explain": vi(
            "Thiết kế đúng đi theo bốn bước: chọn quy trình bán hàng, chốt atomic grain là dòng hàng, rồi xếp khóa và số đo vào fact, mô tả vào dimension. "
            "Số đo cấp đơn nằm ở bảng fact cấp đơn. `city` và `membership_tier` dùng type 2, và fact nối tới phiên bản theo ngày đặt hàng. "
            "Hierarchy cố định được làm phẳng để analyst tự làm báo cáo."
        ),
        "tradeoff": vi(
            "Hai bảng fact ở hai grain nghĩa là báo cáo kết hợp phí giao hàng với doanh thu sản phẩm phải ghép hai bảng. "
            "Dimension type 2 làm pipeline phức tạp hơn và cần kiểm tra không có hai dòng hiện tại cho cùng một khách."
        ),
        "pitfalls": [
            vi("Dùng `is_current` khi nạp fact: đúng với đơn đến đúng giờ, sai với đơn đến trễ."),
            vi("Đưa mọi cột của khách vào type 2: dimension phình theo những thay đổi không ai cần xem lại."),
        ],
    },
]

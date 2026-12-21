# Spec hình: area:modeling (bản 3, 2026-12-05)

Owner đã từ chối bản trước vì hình tự nghĩ cách trình bày và chỉ liệt kê bảng thành hộp. Bản
này đi theo **cách dẫn dắt của nguồn uy tín** (thứ tự và cấu trúc hình), dùng dữ liệu và lời của
Chalkline, không chép chữ hay ảnh của nguồn. Mỗi mục ghi "Dẫn dắt theo".

Luật chung: nhãn trong hình bằng tiếng Anh; giá trị lấy từ bài đọc
(`system_content_modeling.py`); giá trị thêm vào gắn nhãn nhỏ "illustrative". Bảng hiện dòng dữ
liệu thật, không chỉ tên cột. Mũi tên là đường nối thật. Desktop only, vùng bài đọc rộng khoảng
712px, nên các bước xếp dọc.

## mo-normalization-split

- Chủ đề: normalization.
- Dẫn dắt theo: Wikipedia "Database normalization", mục Example
  (https://en.wikipedia.org/wiki/Database_normalization): một bộ dữ liệu đi suốt các bước; mỗi
  bước nêu luật trong một câu, chỉ ra cột vi phạm **trong bảng hiện tại**, rồi hiện các bảng sau
  khi tách với đúng những dòng đó; khóa được gạch chân.
- Ý chính: mỗi bước chuyển một nhóm cột tới đúng bảng; cuối cùng số điện thoại của Lan chỉ ở một dòng.
- Bố cục: ba khối xếp dọc, mỗi khối gồm (a) dòng luật, (b) bảng hiện tại với cột vi phạm tô
  cảnh báo, (c) mũi tên xuống, (d) các bảng kết quả đặt cạnh nhau. Khóa gạch chân.
  1. **Step 1 · 1NF: one value per cell, no repeating groups.**
     Bảng hiện tại `orders`: order_id | customer_id | customer_name | phone | city | product_1 |
     product_2 | product_3. Dòng: 1001 | C-1077 | Lan | 0901 111 222 | Hanoi | Air fryer 5L |
     Knife set | (trống); 1042 | C-1077 | Lan | 0901 111 222 | Hanoi | Air fryer 5L | (trống) |
     (trống). Tô product_1..3, ghi chú ngay dưới: "a 4th product has no column".
     Kết quả: `order_lines`, khóa (order_id, product_id), một dòng mỗi sản phẩm, đúng 3 dòng của
     bảng `orders_flat` trong bài: 1001 · Air fryer 5L · 1 · 1,890,000; 1001 · Knife set · 2 ·
     450,000; 1042 · Air fryer 5L · 1 · 1,890,000 (kèm customer_id, customer_name, phone, city).
     product_id: P01, P02 (illustrative).
  2. **Step 2 · 2NF: every non-key column depends on the whole key.**
     Bảng hiện tại: `order_lines` ở bước 1. Hai nhóm cột tô cảnh báo, mỗi nhóm có nhãn sát bên:
     product_name "depends on product_id only"; customer_id, customer_name, phone, city
     "depends on order_id only".
     Kết quả: `orders` (order_id, customer_id, customer_name, phone, city): 2 dòng 1001, 1042;
     `order_lines` (order_id, product_id, quantity, paid_unit_price): 3 dòng;
     `products` (product_id, product_name): P01 Air fryer 5L, P02 Knife set.
     Ghi chú dưới order_lines: "price paid stays on the line" (bài đọc: giá lúc mua ở lại order_lines).
  3. **Step 3 · 3NF: no non-key column depends on another non-key column.**
     Bảng hiện tại: `orders` ở bước 2. Tô customer_name, phone, city; nhãn sát bên
     "depends on customer_id, not on the order".
     Kết quả: `orders` (order_id, customer_id): 1001 C-1077, 1042 C-1077;
     `customers` (customer_id, name, phone, city): một dòng C-1077 · Lan · 0901 111 222 · Hanoi,
     ô phone tô màu đúng, nhãn "phone stored once".
- Caption vi: "Mỗi bước tìm cột vi phạm trong bảng hiện tại và chuyển nó sang bảng của mình; cuối cùng số điện thoại của Lan chỉ còn một chỗ."
- Caption en: "Each step finds the offending columns in the current table and moves them to their own table; in the end Lan's phone is stored once."
- Ghi chú: bài đọc đã thêm câu "customer_name, phone, city chỉ phụ thuộc order_id, nên chuyển
  sang orders" ở bước 2NF (2026-12-05) để khớp hình.

## mo-star-layout

- Chủ đề: star-schema.
- Dẫn dắt theo: Wikipedia "Star schema", mục Example (https://en.wikipedia.org/wiki/Star_schema):
  nêu một câu hỏi kinh doanh, hiện star schema và các bảng câu hỏi đó dùng; Power BI
  "Understand star schema" (https://learn.microsoft.com/en-us/power-bi/guidance/star-schema),
  mục Snowflake dimensions: so dimension sản phẩm tách thành ba bảng với một bảng phẳng có cột
  category, subcategory.
- Ý chính: câu hỏi nào cũng đi từ fact một bước tới mỗi dimension; dimension giữ cả hierarchy
  trong một bảng.
- Bố cục: hai phần xếp dọc.
  1. Trên: dòng câu hỏi "Air fryer revenue by province". Star: `fact_order_line` ở giữa
     (customer_key, product_key, date_key, channel_key, quantity, net_amount), bốn dimension
     quanh nó nối bằng đường thật. `dim_product` và `dim_customer` cùng hai đường nối tới fact
     tô màu nhấn (bảng câu hỏi dùng). Trong dim_product tô dòng product_name (filter
     "Air fryer 5L"); trong dim_customer tô province (group by). dim_date, dim_channel để mờ.
     Dưới star một khối SQL ngắn: join fact với dim_product và dim_customer, WHERE
     product_name = 'Air fryer 5L', GROUP BY province, SUM(net_amount).
  2. Dưới: "Snowflake vs star dimension". Trái: ba bảng nối tiếp dim_product → dim_category →
     dim_department (nhãn "snowflake: 2 more joins"). Phải: một bảng dim_product với các cột
     product_name, category_name, department_name và 2 dòng dữ liệu: Air fryer 5L · Kitchen
     appliances · Home; Knife set · Kitchenware · Home (tên category/department illustrative).
     Nhãn "star: one table, repeated category text is fine".
- Caption vi: "Câu hỏi chỉ cần fact và hai dimension; mỗi dimension giữ cả hierarchy trong một bảng."
- Caption en: "The question needs the fact and two dimensions; each dimension keeps its whole hierarchy in one table."

## mo-additive-measures

- Chủ đề: fact-dimension.
- Dẫn dắt theo: Kimball "Additive, Semi-Additive, and Non-Additive Facts"
  (https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/additive-semi-additive-non-additive-fact/):
  ba loại, và với tỷ lệ thì lưu các phần cộng được rồi chia ở bước cuối; DAX Patterns
  "Semi-additive calculations" (https://www.daxpatterns.com/semi-additive-calculations/): bảng
  nguồn số liệu theo ngày, hỏi "tổng cuối kỳ", so cộng dồn với giá trị cuối kỳ.
- Ý chính: cùng phép SUM theo ngày, chỉ doanh thu cho đúng kết quả.
- Bố cục: một bảng kiểu báo cáo. Cột: measure | day 1 | day 2 | SUM of days | right answer.
  - net_amount: 12,000,000 | 9,000,000 | 21,000,000 ✓ | 21,000,000 (số illustrative).
  - on_hand_qty (air fryers): 120 | 110 | 230 ✗ (tô cảnh báo) | closing 110 (hoặc daily average
    115) ✓. Số 120, 110, 230 có trong bài.
  - discount_pct: 10% | 30% | avg 20% ✗ | 13.3% ✓ với dòng phụ ngay dưới:
    discount_amount 1,000,000 | 600,000 → 1,600,000; gross_amount 10,000,000 | 2,000,000 →
    12,000,000; "1,600,000 / 12,000,000 = 13.3%" (số illustrative).
  Cột đầu có nhãn loại: additive / semi-additive / non-additive.
- Caption vi: "Cộng theo ngày chỉ đúng với doanh thu; tồn kho lấy số cuối kỳ, tỷ lệ chia từ hai tổng."
- Caption en: "Summing across days is right only for revenue; stock takes the closing value, a rate divides two sums."

## mo-grain-levels

- Chủ đề: grain.
- Dẫn dắt theo: Kimball "Header/Line Fact Tables"
  (https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/header-line-fact-table/)
  và "Allocated Facts"
  (https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/allocated-fact/):
  giao dịch có phần đầu (header) và các dòng (line); phí ở header là fact khác grain; phân bổ
  xuống dòng theo quy tắc kinh doanh, hoặc để ở bảng fact cấp header.
- Ý chính: phí giao hàng thuộc header; chép xuống từng dòng làm tổng nhân ba.
- Bố cục: ba khối xếp dọc.
  1. "Source: order header and lines". Header: order 1001 · shipping_fee 30,000. Dưới, nối bằng
     đường thật, 3 line: Air fryer 5L · 1,890,000; Knife set · 900,000; Cutting board · 210,000
     (dòng 3 illustrative; bài đọc nói đơn ba sản phẩm).
  2. "Wrong: header fact copied to every line" (grain: one row per order line). Bảng 3 dòng,
     cột shipping_fee 30,000 lặp lại (tô cảnh báo). Dòng kết quả: SUM = 90,000 ✗. Dòng nhỏ dưới:
     "March report 2.1 billion vs courier invoice 0.9 billion" (số trong bài).
  3. Hai làn cạnh nhau. "Allocate by line amount": cột allocated_shipping 18,900 · 9,000 ·
     2,100, SUM = 30,000 ✓ (63% · 30% · 7% của tiền dòng, illustrative). "Separate fact at order
     grain": `fact_order` một dòng 1001 · 30,000, SUM = 30,000 ✓.
- Caption vi: "Phí giao hàng là fact của cả đơn: chép xuống từng dòng làm tổng gấp ba, phân bổ hoặc tách bảng thì đúng."
- Caption en: "Shipping is an order-level fact: copying it to every line triples the total; allocating it or a separate table keeps it right."

## mo-scd2-rows

- Chủ đề: scd.
- Dẫn dắt theo: Wikipedia "Slowly changing dimension"
  (https://en.wikipedia.org/wiki/Slowly_changing_dimension): một dòng dimension trước khi đổi,
  rồi bảng sau khi đổi cho từng type; Kimball "Type 2: Add New Row"
  (https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/type-2/):
  surrogate key mới được fact dùng từ lúc đổi; ba cột ngày hiệu lực, ngày hết hạn, cờ hiện tại.
- Ý chính: type 1 thay giá trị trên cùng dòng; type 2 thêm dòng, đơn cũ vẫn trỏ dòng cũ.
- Bố cục: ba khối xếp dọc.
  1. "Before: Lan moves to Da Nang on 2026-04-10". `dim_customer` một dòng:
     customer_key 4821 · customer_id C-1077 · city Hanoi.
  2. "Type 1: overwrite". Cùng dòng 4821 · C-1077 · Da Nang, ô city tô cảnh báo.
     Ngay dưới: "2025 orders still point to 4821 → 2025 revenue (14M) now counts for Da Nang".
  3. "Type 2: add a new row". Bảng 2 dòng như trong bài:
     4821 · C-1077 · Hanoi · 2024-02-10 · 2026-04-10 · false;
     9310 · C-1077 · Da Nang · 2026-04-10 · 9999-12-31 · true (dòng mới tô màu đúng).
     Bên phải hai nhãn nối bằng đường thật: "orders before 2026-04-10 → 4821",
     "orders from 2026-04-10 → 9310". Dòng kết quả: "2025 revenue stays in Hanoi".
- Caption vi: "Type 1 ghi đè nên doanh thu cũ đổi theo nơi ở mới; type 2 thêm dòng nên đơn cũ vẫn ở Hà Nội."
- Caption en: "Type 1 overwrites, so old revenue follows the new city; type 2 adds a row, so old orders stay in Hanoi."

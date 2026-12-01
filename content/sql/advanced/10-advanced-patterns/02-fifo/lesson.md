---
schema_version: 1
id: sql-advanced-fifo
title: "Phân bổ tồn kho và thanh toán theo FIFO"
description: "Kho nhập 3 sản phẩm giá 10 ở lô L1 và 4 giá 12 ở lô L2"
order: 2
estimated_minutes: 32
time_breakdown:
  reading: 22
  practice: 8
  quiz: 2
dataset_id: sales_orders_v1
tables_used: []
replaces_legacy_id: null
supersedes_pilot_ids: []
prerequisites:
- sql-advanced-intervals
status: published
---

# Phân bổ tồn kho và thanh toán theo FIFO

## Một lần bán có thể dùng nhiều lô

Kho nhập 3 sản phẩm giá 10 ở lô L1 và 4 giá 12 ở lô L2. Lần bán S1 dùng 2 sản phẩm. S2 kế tiếp dùng 4. Theo FIFO, S1 dùng hai món đầu của L1. S2 lấy một món cuối từ L1 và ba từ L2. Kế toán cần một dòng mỗi lần bán, với số lượng khớp và giá vốn 20, 46.

![Mỗi khoảng đánh số vị trí trong luồng số lượng cộng dồn. Phần giao chỉ ra lượng lấy từ từng lô.](/images/lessons/sql-advanced-fifo.svg)

## SUM OVER và JOIN theo khoảng

### Đặt nhập và xuất lên cùng trục số lượng

Tính `SUM`(qty) cộng dồn theo thứ tự của từng bên. Từ e là mút cuối, lấy e - qty làm mút đầu. Hãy thử chỉ xuất hai tập khoảng trước khi ghép. Với S2 và L2, mút nhỏ hơn của 6 và 7 là 6, mút lớn hơn của 2 và 3 là 3, phần giao dài 3. Sau `JOIN`, mỗi dòng là một cặp lô và lần bán. Cộng phần giao và giá vốn để trở lại một dòng mỗi lần bán.

Trong mẫu giả định, L là lô nhập và S là lần bán. Đọc hai trục trước khi ghép. Khoảng của S1 chấm dứt ở vị trí 2, nên không chạm tới L2 bắt đầu ở 3. S2 cắt cả hai khoảng nguồn và tạo hai hàng phân bổ.

| source | id | quantity_start | quantity_end |
| --- | ---: | ---: | ---: |
| L | 1 | 0 | 3 |
| L | 2 | 3 | 7 |
| S | 1 | 0 | 2 |
| S | 2 | 2 | 6 |

| sale_id | lot_id | units | unit_cost | cost |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 1 | 2 | 10 | 20 |
| 2 | 1 | 1 | 10 | 10 |
| 2 | 2 | 3 | 12 | 36 |

```sql
WITH lots(lot_id, qty, unit_cost) AS (VALUES (1, 3, 10), (2, 4, 12)),
sales(sale_id, qty) AS (VALUES (1, 2), (2, 4)),
supply AS (
  SELECT *, SUM(qty) OVER (ORDER BY lot_id ROWS UNBOUNDED PRECEDING) AS e FROM lots
), demand AS (
  SELECT *, SUM(qty) OVER (ORDER BY sale_id ROWS UNBOUNDED PRECEDING) AS e FROM sales
), allocations AS (
  SELECT d.sale_id, s.unit_cost, LEAST(d.e, s.e) - GREATEST(d.e-d.qty, s.e-s.qty) AS units
  FROM demand d JOIN supply s ON d.e-d.qty < s.e AND s.e-s.qty < d.e
)
SELECT sale_id, SUM(units) AS matched, SUM(units * unit_cost) AS cost
FROM allocations GROUP BY sale_id ORDER BY sale_id;
```

| sale_id | matched | cost |
| ---: | ---: | ---: |
| 1 | 2 | 20 |
| 2 | 4 | 46 |

Sau khi nhóm theo lần bán, S2 có giá vốn 46. Không cộng đơn giá 10 + 12 rồi nhân với 4: số lượng từ hai lô khác nhau. Cộng riêng giá vốn của mỗi phần giao trước.

Thêm S3 yêu cầu 3 đơn vị ngay sau S2. Trước khi chạy, so mút cuối nguồn 7 với mút cuối yêu cầu mới 9. Chỉ một đơn vị từ L2 ghép được. Nếu báo cáo cần cả lần bán ghép được 0 đơn vị, hãy `LEFT JOIN` từ `demand` sang kết quả đã tổng hợp và giữ rõ cột số lượng chưa phân bổ.

Ví dụ giả định cả hai lô đã đến trước khi bán và chỉ có một sản phẩm. Với nhiều sản phẩm, cộng dồn riêng từng mã và ghép theo cả mã lẫn giao khoảng. Nếu nguồn có lúc xuất trước nhập, xác định cách xử lý thiếu tồn trước khi ghép. Với hóa đơn và thanh toán, trục là tiền cộng dồn theo khách, nên phải chia riêng theo khách và tiền tệ. Kiểm tra tổng đã phân bổ mỗi bên để thấy số lượng chưa ghép hoặc số tiền còn mở.

## FLOOR và sức chứa theo lô

### Dùng phần diện tích còn lại sau nhóm ưu tiên

Một kho 25 đơn vị diện tích chứa lô ưu tiên gồm hai mặt hàng chiếm 4 và 6. Mỗi lô cần đủ cả hai, tổng 10. Lô thường có hai mặt hàng chiếm 2 và 3, tổng 5. Nhóm ưu tiên lấy FLOOR(25/10) = 2 lô, tương ứng bốn món và dùng 20 diện tích. Phần còn lại 5 nhận một lô thường, tức hai món. Nếu chia 25 cho 4 và 6 riêng, ta bỏ mất ràng buộc một món của mỗi loại trong cùng lô.

Nhóm inventory theo loại lô để lấy SUM(size) và COUNT(*) mỗi loại. Tính số lô ưu tiên, từ đó tính sức chứa còn lại, rồi nhân số lô từng loại với số món trong lô. Đây là bài phân bổ lô nguyên theo thứ tự ưu tiên. Trường hợp FIFO phí từng món ở trên dùng số lượng có thể cắt giữa hai lô, nên kết quả không dùng FLOOR.

## Tự tính giá vốn cho hai sản phẩm

Trong Practice, bắt đầu bằng cách chỉ in hai bảng khoảng mua và bán. Mỗi dòng ở giai đoạn này là một lô nhập hoặc một lần xuất. Kiểm tra cả hai trục bắt đầu lại từ 0 khi sang sản phẩm khác. Sau khi ghép, mỗi dòng mang một cặp lô–lần xuất, số lượng giao nhau và giá theo lô. Chỉ sau bước đó mới cộng về một dòng mỗi lần xuất.

Thử thêm một lượt xuất nằm đúng ranh giới hai lô. Nó chỉ dùng lô có phần giao dài hơn 0. Nếu thư viện Interview có sp-fifo-03, bài đó mở rộng phần giá vốn sang doanh thu và lợi nhuận với thứ tự ngày kèm ID.

<!-- dc:exercise id="sql-advanced-fifo-ex1" -->

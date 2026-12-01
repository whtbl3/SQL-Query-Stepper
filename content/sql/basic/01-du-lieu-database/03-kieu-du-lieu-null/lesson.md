---
schema_version: 1
id: sql-basic-kieu-du-lieu-null
title: Kiểu dữ liệu và NULL
description: 'Bài 03: Kiểu dữ liệu và NULL; ví dụ trên Chalkline Store, PostgreSQL 16.'
order: 3
estimated_minutes: 25
time_breakdown:
  reading: 20
  practice: 0
  quiz: 5
dataset_id: sales_orders_v1
tables_used:
- customers
- products
- orders
columns_used:
  customers:
  - customer_id
  - name
  - email
  - joined_on
  products:
  - product_id
  - unit_price
  orders:
  - order_id
  - customer_id
  - ordered_at
replaces_legacy_id: basic-03
supersedes_pilot_ids: []
prerequisites: []
status: published
---

# Kiểu dữ liệu và NULL

Trong bài về khóa, đơn 8 dẫn tới khách 1, còn ô `customer_id` của đơn vãng lai 7 chứa `NULL`. Nhân viên cần xác định đơn nào được nhận trước và hồ sơ nào chưa có email. Hai câu hỏi cho thấy cấu trúc một cột phải cung cấp hai thông tin khác nhau. PostgreSQL cần biết cách xử lý một giá trị đang có. Người đọc còn cần biết điều gì xảy ra khi giá trị ấy chưa có mặt.

## Kiểu dữ liệu cho biết ta có thể làm gì với một giá trị?

Ta giữ bốn đơn đã dùng ở hai bài trước và đọc thêm cột `ordered_at`. Một hàng vẫn là một đơn. Các thời điểm dưới đây được hiển thị theo UTC, mốc giờ chung để đối chiếu.

| order_id | customer_id | ordered_at |
| ---: | ---: | --- |
| 1 | 2 | 2024-01-15 10:00+00 |
| 7 | NULL | 2024-04-10 09:00+00 |
| 8 | 1 | 2024-04-10 10:00+00 |
| 9 | 1 | 2024-04-11 10:00+00 |

`order_id` và `customer_id` đều là số nguyên. Khi đọc đơn 8, ta dùng số 1 để so với mã trong bảng khách. Cộng mã 1 và mã 2 thành 3 không trả lời được câu hỏi về hai người. Cùng kiểu số nguyên, cột `quantity` lại biểu diễn số lượng và có thể cộng để biết đã mua bao nhiêu món. **Kiểu dữ liệu** (*data type*) làm rõ dạng giá trị và những phép SQL có thể áp dụng. Ý nghĩa của cột cho ta biết phép nào trả lời được câu hỏi nghiệp vụ.

Thử hai giá trị nhìn giống chữ số theo hai cách. Ta dự đoán một dòng chứa tổng số 30 và chuỗi `1020`. Dấu nháy đơn bao quanh hai giá trị văn bản `'10'` và `'20'`, `||` nối chúng, còn `AS` đặt tên cho cột mới để kết quả dễ đọc.

```sql runnable
SELECT 10 + 20 AS numeric_sum,
       '10' || '20' AS joined_text;
```

| numeric_sum | joined_text |
| ---: | --- |
| 30 | 1020 |

### Chọn phạm vi cho số nguyên và giữ các chữ số của giá tiền

Ba kiểu số nguyên nhận giá trị không có phần thập phân. Khác biệt quan trọng khi chọn kiểu là khoảng giá trị có thể lưu. Bộ đếm cần chạy đến 40 000. Hãy đọc bảng để chọn kiểu có phạm vi nhỏ nhất vẫn chứa được số đó.

| Kiểu | Phạm vi giá trị |
| --- | --- |
| `SMALLINT` | −32 768 đến 32 767 |
| `INTEGER` | −2 147 483 648 đến 2 147 483 647 |
| `BIGINT` | −9 223 372 036 854 775 808 đến 9 223 372 036 854 775 807 |

`SMALLINT` chỉ lên đến 32 767, nên `INTEGER` là kiểu nhỏ nhất trong bảng chứa được 40 000. PostgreSQL báo lỗi nếu ghi một giá trị vượt phạm vi kiểu cột. Mã khách trong Chalkline Store cũng dùng `INTEGER`; nếu dự kiến mã lên tới ba tỷ, ta cần `BIGINT`. Khi cần lưu giá 12.50, cả ba kiểu số nguyên đều thiếu chỗ cho phần lẻ.

`products.unit_price` dùng `NUMERIC(12,2)`. **Precision** 12 là tổng số chữ số của giá trị ở độ chính xác đã khai báo. **Scale** 2 là số chữ số dành cho phần thập phân. Vì vậy cột này có chỗ cho tối đa 10 chữ số trước dấu chấm và 2 chữ số sau dấu chấm. Dấu âm và dấu chấm không tính là chữ số. Khi chuyển một giá trị có dư chữ số lẻ vào kiểu có scale 2, PostgreSQL làm tròn về hai chữ số. Nếu phần nguyên sau đó vượt quá giới hạn, việc chuyển bị từ chối.

Hai mức giá niêm yết đang biết của sản phẩm 1 và 2 là 75.00 và 30.00. Dự đoán tổng bằng 105.00. Để thấy riêng tác dụng của scale, thử với một giá trị minh họa 12.345. Câu lệnh bên dưới dùng `CAST(... AS kiểu)` để yêu cầu PostgreSQL chuyển giá trị thử sang kiểu đã nêu. Bài chuyển kiểu sẽ giải thích cú pháp này chi tiết hơn.

```sql runnable
SELECT CAST(75.00 AS NUMERIC(12,2)) + CAST(30.00 AS NUMERIC(12,2)) AS list_price_sum,
       CAST(12.345 AS NUMERIC(5,2)) AS rounded_price;
```

| list_price_sum | rounded_price |
| ---: | ---: |
| 105.00 | 12.35 |

Giữ nguyên giá thử 12.345. Hãy đoán kết quả nếu bỏ đối số scale, rồi nếu bỏ cả hai đối số. So ba cách khai báo trong bảng.

```sql runnable
SELECT CAST(12.345 AS NUMERIC(5,2)) AS two_places,
       CAST(12.345 AS NUMERIC(5)) AS zero_places,
       CAST(12.345 AS NUMERIC) AS no_fixed_scale;
```

| two_places | zero_places | no_fixed_scale |
| ---: | ---: | ---: |
| 12.35 | 12 | 12.345 |

`NUMERIC(5)` mặc định dùng scale 0, nên làm tròn giá về số nguyên. `NUMERIC` viết riêng không ép giá trị về một scale đã khai báo, nên giữ 12.345. Với `NUMERIC(5,2)`, hãy thử dự đoán giá 999.995. PostgreSQL làm tròn trước, thành 1000.00. Phần nguyên lúc này có bốn chữ số, quá giới hạn ba chữ số, nên câu chuyển kiểu báo lỗi.

Các kiểu dấu phẩy động `REAL` và `DOUBLE PRECISION` biểu diễn xấp xỉ nhiều giá trị thập phân. `NUMERIC` phù hợp khi phép tính tiền cần chính xác theo số thập phân, với số chữ số lẻ và quy tắc làm tròn đã chọn. Kiểu số vẫn nhận được giá trị âm. Chalkline Store cấm giá niêm yết âm bằng một ràng buộc riêng là `CHECK`.

### Khi chữ số là văn bản và khi ngày cần có giờ

Tên và email của khách dùng `TEXT`, tức chuỗi có độ dài thay đổi. `VARCHAR(n)` cũng lưu chuỗi, với giới hạn `n` ký tự. Mã sản phẩm `sku` dùng `VARCHAR(40)`, còn `VARCHAR` viết riêng không đặt giới hạn độ dài trong khai báo. Để lưu số điện thoại `'0123'`, bạn chọn văn bản hay số nguyên? Chuyển thành số nguyên sẽ cho 123. Kiểu văn bản giữ được số 0 ở đầu và cả dấu `+` nếu có.

Xem lại đơn 7 và 8. Cả hai có ngày UTC là 2024-04-10, một đơn ở 09:00 và một đơn ở 10:00. Chỉ lưu ngày sẽ mất thông tin cần để biết cái nào đến trước. Trái lại, ngày khách tham gia ở `customers.joined_on` chỉ phục vụ lịch theo ngày và không đòi thêm giờ.

| Kiểu | Câu hỏi nó giúp trả lời | Giá trị minh họa |
| --- | --- | --- |
| `DATE` | Khách tham gia vào ngày lịch nào? | 2020-01-01 |
| `TIMESTAMP` không có múi giờ | Lịch địa phương ghi ngày và giờ nào? | 2024-04-10 10:00:00 |
| `TIMESTAMPTZ` | Sự kiện xảy ra vào thời điểm nào? | 2024-04-10 10:00:00+00 |
| `BOOLEAN` | Hồ sơ đang hoạt động phải không? | TRUE |

Trong PostgreSQL 16, `TIMESTAMP` viết riêng là `TIMESTAMP WITHOUT TIME ZONE`. Giá trị `2024-04-10 10:00` giữ ngày và giờ trên đồng hồ, chẳng hạn giờ mở cửa được đọc tại cửa hàng. Để chỉ một thời điểm cụ thể, `orders.ordered_at` dùng `TIMESTAMPTZ`. Nếu đầu vào chỉ gồm ngày và giờ, PostgreSQL diễn giải nó theo `TimeZone`, tức múi giờ của phiên đang ghi. Thử dùng cùng đầu vào `2024-04-10 10:00` ở hai phiên và đối chiếu các thời điểm theo UTC.

| `TimeZone` lúc đọc đầu vào | Cách hiểu 10:00 khi ghi `TIMESTAMPTZ` | Thời điểm tính theo UTC |
| --- | --- | --- |
| `UTC` | 2024-04-10 10:00+00 | 2024-04-10 10:00+00 |
| `Asia/Ho_Chi_Minh` | 2024-04-10 10:00+07 | 2024-04-10 03:00+00 |

Khi đọc **thời điểm đã lưu** của đơn 8, `TimeZone` của phiên đọc quyết định cách hiển thị. Hai phiên trên sẽ thấy lần lượt `2024-04-10 10:00+00` và `2024-04-10 17:00+07`. Đó là cùng một thời điểm. Giá trị lưu trong cột không giữ nhãn múi giờ ban đầu.

Kiểu `BOOLEAN` có hai giá trị đã biết là `TRUE` và `FALSE`. Với cột cho phép thiếu giá trị, `NULL` biểu diễn trạng thái chưa biết. Cột `customers.is_active` của mẫu yêu cầu có giá trị. Với nhiều trạng thái của đơn, chẳng hạn đã đặt, đã giao, đã hủy, ta cần cách biểu diễn có đủ lựa chọn.

Những kiểu trên mô tả cách đọc một giá trị **khi nó có mặt**. Quay lại cột số nguyên `customer_id` trên đơn 7. Không có số nào để so với mã của bảng khách. Muốn xử lý đúng, ta cần phân biệt một giá trị đặc biệt như số 0 với một ô chưa có giá trị.

## NULL cho biết điều gì đang thiếu?

`NULL` biểu thị chưa có giá trị xác định ở ô đang xét. Đơn 7 vẫn là một đơn hợp lệ trong dữ liệu. Để thấy sự khác nhau giữa ô thiếu giá trị và hàng không tìm thấy, hãy tra mã 1 và mã 999 trong `customers` như ở bài đầu.

| Mã đem tra | Số hàng trả về | Kết quả |
| ---: | ---: | --- |
| 1 | 1 | `(1, Alex Rivers, NULL)` |
| 999 | 0 | Không có hàng để đọc |

| Trạng thái | Nghĩa trong ví dụ |
| --- | --- |
| `NULL` | Ô chưa có giá trị xác định, như email của hồ sơ 1 |
| `''` | Có một chuỗi dài 0 ký tự |
| `0` | Có số 0, chẳng hạn giá của sản phẩm mẫu miễn phí |
| `FALSE` | Có giá trị logic sai |
| Không trả hàng nào | Không có bản ghi thỏa điều kiện tìm |

Giả sử một tệp nhập có ô tên bị thiếu, một ô tên chứa chuỗi `''`, một mặt hàng có tồn kho 0 và một hồ sơ có cờ hoạt động là `FALSE`. Ta có thể kiểm từng giá trị bằng `IS NULL`, tức hỏi ô đó có đang thiếu không. Dự đoán cột nào trả TRUE. Ở đây ta dùng các giá trị viết trực tiếp nên câu `SELECT` có thể chạy mà không cần `FROM`.

```sql runnable
SELECT NULL IS NULL AS missing,
       '' IS NULL AS empty_text_is_missing,
       0 IS NULL AS zero_is_missing,
       FALSE IS NULL AS false_is_missing;
```

| missing | empty_text_is_missing | zero_is_missing | false_is_missing |
| --- | --- | --- | --- |
| true | false | false | false |

Số tồn kho 0 có thể kích hoạt cảnh báo hết hàng. Một ô tồn kho chưa ghi nhận lại cần được kiểm tra. Điền 0 vào cả hai trường hợp sẽ khiến báo cáo khẳng định đã hết hàng cả ở nơi ta chưa có số liệu.

Cột thông thường mặc định cho phép `NULL`. Ràng buộc `NOT NULL` yêu cầu có giá trị, như ở cột mã khách của bảng `customers` hay cột giá niêm yết. Khi bỏ một cột khỏi lần ghi mới, PostgreSQL lấy giá trị `DEFAULT` của cột. Nếu cột không khai báo `DEFAULT`, PostgreSQL dùng `NULL` rồi kiểm tra các ràng buộc. Cột `customers.email` của mẫu cho phép `NULL` và không có `DEFAULT`, nên có thể bỏ email khi tạo hồ sơ.

Cột email còn có ràng buộc `CHECK` với điều kiện `btrim(email) <> '' AND email = lower(btrim(email))`. `btrim` ở đây bỏ dấu cách ở hai đầu. `lower` chuyển chữ sang chữ thường. Hai vế yêu cầu email sau khi bỏ dấu cách phải có nội dung và email gốc phải trùng với dạng đã bỏ dấu cách và viết thường.

Tính hai hàm từ trong ra ngoài. Với ô thiếu, `btrim(NULL)` trả `NULL`, rồi `lower(NULL)` cũng trả `NULL`. Với chuỗi rỗng, `btrim('')` trả `''`, rồi `lower('')` cũng trả `''`. Thay các giá trị vừa tính vào hai phép so sánh và dự đoán kết quả của `AND`. Phép so sánh với `NULL` cho `UNKNOWN` (*chưa biết*).

| Đầu vào email | Vế kiểm tra khác chuỗi rỗng | Vế kiểm tra bằng nhau | Kết quả của `AND` |
| --- | --- | --- | --- |
| `NULL` | `NULL <> ''` → `UNKNOWN` | `NULL = NULL` → `UNKNOWN` | Hai vế `UNKNOWN` → `UNKNOWN` |
| `''` | `'' <> ''` → `FALSE` | `'' = ''` → `TRUE` | `FALSE` và `TRUE` → `FALSE` |

`CHECK` chỉ từ chối khi điều kiện ra `FALSE`. Vì vậy ràng buộc này chấp nhận email `NULL` và từ chối chuỗi rỗng. Bước tiếp theo dùng cùng ba trạng thái để quyết định hàng nào qua bộ lọc.

## Kiểm tra email chưa được ghi nhận như thế nào?

Ta muốn tìm hồ sơ chưa có email trong nhóm 1, 2 và 4. Nhìn lại bảng khách. Dự đoán kết quả cuối có hai hàng, tương ứng khách 1 và 2. Nếu đã quen với việc dùng dấu bằng để tìm mã khách, bạn có thể thử `email = NULL`. Trước khi lọc, hãy hiện cả hai cách kiểm tra trên từng hàng để biết chúng tính ra gì.

Trong câu thử, `FROM customers` chọn bảng và `IN (1, 2, 4)` giữ nhóm ba mã đang đối chiếu. `AS` đặt nhãn cho hai kết quả kiểm tra, còn `ORDER BY customer_id` trình bày theo mã để dễ so với bảng ban đầu. Hai phép thử xuất hiện trong danh sách cột để cả ba hàng đều có kết quả cho ta đọc. PostgreSQL 16 mặc định dùng `transform_null_equals = off`, nên phép thử viết bằng dấu `=` vẫn là phép so sánh bằng.

```sql runnable
SELECT customer_id, email,
       email = NULL AS equals_null,
       email IS NULL AS is_missing
FROM customers
WHERE customer_id IN (1, 2, 4)
ORDER BY customer_id;
```

| customer_id | email | equals_null | is_missing |
| ---: | --- | --- | --- |
| 1 | NULL | NULL | true |
| 2 | NULL | NULL | true |
| 4 | customer4@example.test | NULL | false |

Đọc `equals_null` trước. Hàng khách 1 hỏi liệu một địa chỉ chưa biết có bằng một giá trị chưa biết hay không. PostgreSQL không thể kết luận bằng nhau hay khác nhau, nên điều kiện có kết quả **UNKNOWN** (*chưa biết*), hiển thị là `NULL`. Ở khách 4 ta biết địa chỉ bên trái, nhưng vế phải của dấu bằng vẫn thiếu. Kết quả tiếp tục là UNKNOWN. `IS NULL` đặt câu hỏi về sự vắng mặt của một giá trị, nên trả TRUE cho khách 1 và 2, FALSE cho khách 4. Với một chuỗi rỗng hoặc số 0, câu hỏi “ô này thiếu giá trị không?” cũng trả FALSE vì cả hai đều đã có giá trị.

Dùng ba trạng thái để dự đoán một bộ lọc email cụ thể. Hỏi `email = 'customer4@example.test'` trước, rồi đọc quyết định của `WHERE` ở cột cuối.

| Giá trị email | Kết quả điều kiện | Qua WHERE |
| --- | --- | --- |
| `customer4@example.test` | TRUE | Có |
| Địa chỉ khác đã biết | FALSE | Không |
| `NULL` | UNKNOWN | Không |

Hai dòng cuối cùng bị loại vì `WHERE` cần TRUE. Xem lại bảng `CHECK` của email. Lúc ghi, `CHECK` chấp nhận UNKNOWN. Lúc đọc, `WHERE` loại hàng có điều kiện UNKNOWN. Nếu câu hỏi đổi thành tìm hồ sơ thiếu email, `IS NULL` sẽ cho TRUE ở đúng dòng cuối.

Đến đây mới đưa phép thử vào `WHERE`. `WHERE` chỉ giữ kết quả TRUE. `AND` yêu cầu một hàng vừa thuộc nhóm ba mã, vừa thỏa điều kiện email. Nếu vế email luôn UNKNOWN, không hàng nào trong nhóm có điều kiện chung bằng TRUE. Hãy chạy phiên bản dễ nhầm dưới đây và đối chiếu kết quả dự đoán là **0 hàng**.

```sql runnable
SELECT customer_id
FROM customers
WHERE customer_id IN (1, 2, 4)
  AND email = NULL
ORDER BY customer_id;
```

Giữ nguyên ba mã và thay phép kiểm tra email bằng `IS NULL`. Bây giờ `WHERE` đọc đúng câu hỏi mà mình đặt ra.

```sql runnable
SELECT customer_id, email
FROM customers
WHERE customer_id IN (1, 2, 4)
  AND email IS NULL
ORDER BY customer_id;
```

| customer_id | email |
| ---: | --- |
| 1 | NULL |
| 2 | NULL |

Nếu cần danh sách hồ sơ **đã có** email, dự đoán cách đổi điều kiện. `IS NOT NULL` giữ giá trị hiện có và sẽ trả khách 4 trong mẫu này. Nó chỉ xác nhận ô có địa chỉ được ghi nhận. Việc địa chỉ nhận được thư thuộc bước kiểm tra khác.

```sql runnable
SELECT customer_id, email
FROM customers
WHERE customer_id IN (1, 2, 4)
  AND email IS NOT NULL
ORDER BY customer_id;
```

| customer_id | email |
| ---: | --- |
| 4 | customer4@example.test |

Hãy chuyển câu hỏi sang đơn vãng lai. Bạn sẽ đọc bảng nào và thử sự vắng mặt trên cột nào? Trong bốn đơn đã xem, đơn 7 là dòng duy nhất có mã khách thiếu. Nếu thay bằng điều kiện so với 0, bạn sẽ tìm một mã bằng số 0 chứ không tìm ô thiếu. Đến bài SELECT và FROM, bạn sẽ tự chọn bảng nguồn và các cột cần trả. Những gì vừa học về kiểu và `NULL` giúp bạn quyết định sau đó phải đọc hay lọc từng cột như thế nào.

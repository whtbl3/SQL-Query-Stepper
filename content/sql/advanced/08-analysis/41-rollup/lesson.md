---
schema_version: 1
id: sql-advanced-rollup
title: ROLLUP và các cấp tổng theo thứ tự
description: Tạo tổng chi tiết, subtotal và grand total theo đúng hệ phân cấp báo
  cáo.
order: 1
estimated_minutes: 17
time_breakdown:
  reading: 15
  practice: 0
  quiz: 2
dataset_id: sales_orders_v1
tables_used: []
replaces_legacy_id: advanced-41
supersedes_pilot_ids: []
prerequisites:
- sql-advanced-parameterized-sql
status: published
---

# ROLLUP và các cấp tổng theo thứ tự

Quản lý cần doanh số từng khu vực và kênh, rồi muốn kiểm tra tổng khu vực và tổng toàn cửa hàng. Hãy bắt đầu với ba giá trị nhỏ và cộng tay theo từng cấp. Khi đặt ba cấp cạnh kết quả `ROLLUP`, ta sẽ thấy vì sao thứ tự cột quyết định các dòng tổng nào xuất hiện.

## ROLLUP

### Tính chi tiết, tổng theo khu vực và tổng chung

Với mỗi giao dịch, hãy ghi cấp mà số tiền của nó phải đóng góp. Chẳng hạn 20 tại `North / store` cần có trong nhóm chi tiết của kênh bán, trong tổng `North`, và trong tổng chung. Sau đó đối chiếu từng cấp với các cờ `GROUPING` trong kết quả.

```sql
WITH sales(region, channel, amount) AS (
    VALUES ('North', 'web', 10), ('North', 'store', 20),
           ('South', 'web', 5)
)
SELECT region, channel, SUM(amount) AS revenue,
       GROUPING(region) AS region_total,
       GROUPING(channel) AS channel_total
FROM sales
GROUP BY ROLLUP(region, channel)
ORDER BY region_total, region, channel_total, channel;
```

| region | channel | revenue | region_total | channel_total |
| --- | --- | ---: | ---: | ---: |
| North | store | 20 | 0 | 0 |
| North | web | 10 | 0 | 0 |
| North | NULL | 30 | 0 | 1 |
| South | web | 5 | 0 | 0 |
| South | NULL | 5 | 0 | 1 |
| NULL | NULL | 35 | 1 | 1 |

Chọn riêng hai hàng có cờ `(0, 1)` để đọc tổng theo vùng. Hàng South có số 5 ở cả cấp kênh và cấp vùng vì vùng này chỉ có một giao dịch. Hai hàng bằng tiền nhưng biểu diễn hai cấp khác nhau.

Ở cấp chi tiết, ta có ba dòng với số tiền 10, 20 và 5. Gộp theo khu vực, hai dòng North thành 30, còn South là 5. Gộp thêm một lần nữa được 35. Những dòng North 30 và South 5 có `channel_total = 1` vì ở cấp đó `channel` không tham gia gom nhóm. Dòng tổng chung có cả hai cờ bằng 1.

![Mỗi giao dịch đóng góp cho các cấp khác nhau. North 30 và tổng 35 là cùng nhóm lặp lại trên sơ đồ nối, chỉ xuất một lần mỗi nhóm trong kết quả SQL.](/images/lessons/sql-advanced-41-rollup.svg)

Bạn có thể đọc riêng các dòng chi tiết hoặc riêng hai tổng theo khu vực để đối chiếu 35. Chọn một cấp trước khi cộng là việc cần làm, vì các nhóm ở nhiều cấp có thể chứa cùng một giao dịch.

Lần theo giá trị 20 của `North / store`. Nó đóng góp vào tổng theo khu vực và tổng chung. Ba cấp hiển thị cùng dữ liệu ở ba mức chi tiết.

## ROLLUP tạo các tiền tố của danh sách

Giữ giao dịch North web 10, North store 20 và South web 5. Với `ROLLUP(region, channel)`, nhóm ở giữa là North 30 và South 5. Đổi thành `ROLLUP(channel, region)` thì nhóm ở giữa là web 15 và store 20. Cả hai vẫn có tổng chung 35. Cấp đầu có cả hai cột, cấp giữa giữ cột đứng trước, cấp cuối bỏ cả hai cột.

Nếu cần cả hai loại subtotal, CUBE hoặc GROUPING SETS ở bài sau phù hợp hơn. Đừng đổi thứ tự một cách thử vận may rồi nhìn con số tổng cuối vẫn đúng để kết luận toàn báo cáo đúng.

## Dữ liệu NULL và nhãn tổng

Nếu region nguồn là NULL, cần GROUPING để phân biệt “khu vực chưa biết” với “mọi khu vực”. COALESCE riêng lẻ không đủ vì cả hai đều có thể hiển thị NULL trong cột region.

Giả sử thêm giao dịch North có channel `NULL` và amount 4 vào dữ liệu mẫu. Báo cáo sẽ có một dòng North, `NULL`, 4 với `GROUPING`(channel) = 0 và một dòng North, `NULL`, 34 với `GROUPING`(channel) = 1. Cùng `NULL` hiển thị trong channel nhưng 4 là giao dịch chưa biết kênh còn 34 là tổng của mọi kênh North.

## Không cộng lặp các cấp

Mỗi giao dịch đóng góp vào chi tiết, subtotal và grand total. Cộng mọi revenue của bảng kết quả sẽ đếm nhiều lần. Khi chuyển sang biểu đồ hoặc file báo cáo, hãy giữ cờ cấp tổng để công cụ biết những dòng nào được dùng cho từng góc nhìn.

Với các khoản 10, 20 và 5 ở trên, tổng chi tiết đã bằng 35. Tổng cấp vùng cũng bằng 30 + 5 = 35 và dòng tổng chung là 35. Nếu cộng cả sáu dòng trả về, kết quả 105 đếm mỗi khoản ba lần. Khi đối soát doanh thu, chọn riêng cấp chi tiết hoặc đọc đúng một dòng tổng chung.

## GROUPING và cấp tổng

### Đọc một giao dịch ở ba cấp của báo cáo

Giao dịch North web 10 xuất hiện trong nhóm chi tiết North web, góp vào North 30 và góp vào tổng chung 35. Một giao dịch nguồn có thể đóng góp vào nhiều dòng đầu ra vì `GROUP BY` ROLLUP yêu cầu nhiều phép gom. Chọn một cấp khi đối chiếu. Cộng chi tiết 10 + 20 + 5 ra 35. Cộng thêm North 30, South 5 và tổng chung 35 sẽ đếm mỗi đồng ba lần.

Đổi trật tự thành ROLLUP(channel, region) và dự đoán cấp giữa. Lúc này có tổng web và store, không còn tổng North và South riêng. Khi cần đọc `NULL`, hãy nhìn GROUPING(channel). Giá trị 1 cho biết cột bị bỏ ra ở cấp này. Giá trị 0 giữ cột trong nhóm, nên `NULL` có thể là kênh thực sự chưa biết.

## Ghi nhớ

ROLLUP là một hệ phân cấp tổng hợp có thứ tự. Liệt kê các cấp trước, kiểm tra bằng một tập nhỏ và bảo toàn thông tin cấp trong đầu ra.

## Đọc thêm

[PostgreSQL 16: Queries](https://www.postgresql.org/docs/16/queries.html)

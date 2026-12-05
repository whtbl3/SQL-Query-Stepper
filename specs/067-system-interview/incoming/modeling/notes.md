# Ghi chú nguồn: area:modeling

Viết lại 2026-12-05 bởi Claude Opus 5.5. Bản trước (Haiku 4.5) dùng phần lớn blog và có lỗi
khái niệm; danh sách nguồn cũ bị bỏ. Mọi URL dưới đây đã mở được (HTTP 200) ngày 2026-12-05.

K = https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques

| Khẳng định | Nguồn |
|---|---|
| Normalization: tổ chức bảng để bỏ dữ liệu lặp và phụ thuộc không nhất quán; đổi địa chỉ khách dễ khi chỉ lưu một chỗ | https://learn.microsoft.com/en-us/office/troubleshoot/access/database-normalization-description |
| 1NF: bỏ nhóm lặp (Vendor Code 1, Vendor Code 2) | như trên |
| 2NF: không có partial dependency vào một phần của candidate key | https://en.wikipedia.org/wiki/Second_normal_form |
| 3NF: cột không phải khóa không phụ thuộc vào cột không phải khóa khác (transitive); "the key, the whole key, and nothing but the key" | https://en.wikipedia.org/wiki/Third_normal_form |
| 3NF trọn vẹn không phải lúc nào cũng thực tế (EXCEPTION trong bài Microsoft) | Microsoft normalization page |
| OLTP: nhiều giao dịch, ms; OLAP: dữ liệu lịch sử nhiều nguồn, giây–phút; OLTP thường là một nguồn của OLAP; OLAP dùng star/snowflake | https://aws.amazon.com/compare/the-difference-between-olap-and-oltp/ |
| OLAP vs OLTP tổng quan | https://www.ibm.com/think/topics/olap-vs-oltp |
| Star schema: fact nối dimension bằng khóa chính/khóa ngoại; dimension là "who, what, where, when, why, how" | K/star-schema-olap-cube/ |
| Fact chứa dimension key + measure; dimension có key và cột để lọc, nhóm; sales table chỉ lưu ProductKey là normalized | https://learn.microsoft.com/en-us/power-bi/guidance/star-schema |
| Snowflake dimension: khó hiểu cho người dùng, có thể chậm; Kimball khuyên tránh | K/snowflake-dimension/ |
| Denormalize hierarchy vào dimension phẳng | K/denormalized-flattened-dimension/ |
| Additive / semi-additive (balance, không cộng theo thời gian) / non-additive (ratio); lưu thành phần cộng được | K/additive-semi-additive-non-additive-fact/ |
| Factless fact (học sinh dự lớp), coverage table để tìm việc không xảy ra | K/factless-fact-table/ |
| Conformed dimension: cùng tên cột và nội dung, drill-across | K/conformed-dimension/ |
| Degenerate dimension (invoice number trong fact line item) | K/degenerate-dimension/ |
| Surrogate key: số nguyên, không dùng natural key vì type 2 có nhiều dòng; date dimension là ngoại lệ | K/dimension-surrogate-key/ |
| Transaction fact: một dòng = một sự kiện đo lường | K/transaction-fact-table/ |
| Periodic snapshot: grain là kỳ (ngày/tuần/tháng), dòng có cả khi không hoạt động | K/periodic-snapshot-fact-table/ |
| 4 bước: chọn business process, khai báo grain, chọn dimension, chọn fact | K/four-4-step-design-process/ |
| Grain: một dòng fact đại diện cho cái gì; khai báo trước dimension và fact; atomic grain; không trộn grain trong một fact | K/grain/ |
| SCD type 1: ghi đè, mất lịch sử; phải tính lại aggregate | K/type-1/ |
| SCD type 2: thêm dòng, surrogate key mới, cột effective, expiration, current indicator | K/type-2/ |
| SCD type 0 / type 3 | K/type-0/, K/type-3/ |
| Late arriving dimension: fact đến trước dimension, tạo dòng dimension đặc biệt | K/late-arriving-dimension/ |
| dbt snapshot: dbt_valid_from, dbt_valid_to (null = hiện tại), strategy timestamp hoặc check | https://docs.getdbt.com/docs/build/snapshots |

Minh họa (không phải dữ liệu thật): cửa hàng online "đồ gia dụng", PostgreSQL làm OLTP, 2026,
300.000 khách, 8.000 sản phẩm, 2 triệu đơn/năm, khoảng 5 triệu dòng order_lines/năm.

# Ghi chú nguồn: area:serving

Viết 2026-12-05 bởi Claude Opus 5.5. Mọi URL đã mở được ngày 2026-12-05.

| Khẳng định | Nguồn |
|---|---|
| dbt Semantic Layer (MetricFlow): định nghĩa metric trên model, tự lo join; chuyển định nghĩa khỏi BI về modeling layer | https://docs.getdbt.com/docs/use-dbt-semantic-layer/dbt-sl |
| MetricFlow sinh SQL từ YAML: semantic model + metric | https://docs.getdbt.com/docs/build/about-metricflow |
| Loại metric: simple, cumulative, ratio (numerator/denominator), derived, conversion; cú pháp đổi ở dbt v1.12 | https://docs.getdbt.com/docs/build/metrics-overview |
| Cube: nền tảng analytics xây trên semantic layer | https://cube.dev/docs/product/introduction |
| Cube pre-aggregation = aggregate awareness; bảng là kết quả query đã materialize; Cube chọn pre-aggregation phù hợp thay vì gọi nguồn | https://cube.dev/docs/product/caching/using-pre-aggregations |
| LookML: viết biểu thức SQL một lần, một chỗ (DRY) | https://cloud.google.com/looker/docs/what-is-lookml |
| Superset: no-code chart, SQL editor, semantic layer nhẹ | https://superset.apache.org/user-docs/intro |
| Power BI Import (in-memory, mặc định) vs DirectQuery (chỉ metadata, query nguồn mỗi lần); refresh lịch 8 lần/ngày (shared), 48 (Premium) | https://learn.microsoft.com/en-us/power-bi/connect-data/service-dataset-modes-understand |
| dbt exposures: khai báo dashboard/app dùng project | https://docs.getdbt.com/docs/build/exposures |
| Hightouch reverse ETL: model có primary key; sync có mode insert/update/upsert/archive và lịch; CDC chỉ gửi dòng mới/đổi/xóa | https://hightouch.com/docs/getting-started/concepts |
| PostgreSQL materialized view lưu kết quả; REFRESH thay toàn bộ; CONCURRENTLY không chặn đọc, cần UNIQUE index | https://www.postgresql.org/docs/current/rules-materializedviews.html , https://www.postgresql.org/docs/current/sql-refreshmaterializedview.html |
| BigQuery MV: precomputed; incremental luôn trả kết quả mới + smart tuning; non-incremental mỗi refresh chạy full query | https://cloud.google.com/bigquery/docs/materialized-views-intro |
| BigQuery BI Engine: cache in-memory dữ liệu hay dùng | https://cloud.google.com/bigquery/docs/bi-engine-intro |
| Snowflake result cache: 24 giờ, reset mỗi lần dùng, tối đa 31 ngày; chỉ dùng khi dữ liệu bảng không đổi | https://docs.snowflake.com/en/user-guide/querying-persisted-results |

Không dùng: Census docs (trang mở được nhưng không thấy định nghĩa rõ ở bản tải về), blog Hightouch
(bài marketing). Không viết YAML metric cụ thể của dbt vì cú pháp vừa đổi ở v1.12.

Kịch bản xuyên suốt (minh họa): cửa hàng đồ gia dụng ở Modeling; kho phân tích đã có
`fact_order_line`, `fact_order`, `dim_customer`; khoảng 60 người xem dashboard mỗi ngày.

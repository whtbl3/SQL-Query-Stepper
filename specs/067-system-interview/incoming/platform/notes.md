# Ghi chú nguồn: area:platform

Viết 2026-12-05 bởi Claude Opus 5.5. Mọi URL đã mở được ngày 2026-12-05.

| Khẳng định | Nguồn |
|---|---|
| `state:modified` chọn node mới và node đổi so với manifest trước | https://docs.getdbt.com/reference/node-selection/methods#state |
| defer: chạy một phần model trong sandbox mà không build model phía trên, trỏ tới model production; cần manifest | https://docs.getdbt.com/reference/node-selection/defer |
| dbt CI: chỉ build và test phần đổi và phía sau trong schema tạm riêng cho PR; có thể chặn merge khi CI hỏng | https://docs.getdbt.com/docs/deploy/continuous-integration |
| Môi trường dev và prod trong dbt; dbt Core dùng target trong profile | https://docs.getdbt.com/docs/environments-in-dbt , https://docs.getdbt.com/docs/core/connect-data-platform/connection-profiles |
| dbt clone: dùng zero-copy clone nếu nền tảng hỗ trợ (Snowflake, Databricks, BigQuery), nếu không thì tạo view trỏ về | https://docs.getdbt.com/reference/commands/clone |
| GitHub Actions: workflow là YAML trong `.github/workflows`, chạy theo sự kiện, tay hoặc lịch | https://docs.github.com/en/actions/get-started/understand-github-actions |
| Environment có required reviewers (tối đa 6), chặn tự duyệt, wait timer; environment secrets | https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments |
| Secrets không truyền cho workflow từ fork | https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets |
| OIDC: không cần lưu credential cloud dài hạn; xin token ngắn hạn | https://docs.github.com/en/actions/concepts/security/openid-connect |
| Terraform: IaC, file cấu hình đọc được, version | https://developer.hashicorp.com/terraform/intro |
| State nối resource thật với cấu hình; refresh trước mỗi thao tác | https://developer.hashicorp.com/terraform/language/state |
| plan: xem trước thay đổi | https://developer.hashicorp.com/terraform/cli/commands/plan |
| Remote state cho team; local state khó dùng chung | https://developer.hashicorp.com/terraform/language/state/remote |
| State locking tự động nếu backend hỗ trợ; không nên `-lock=false` | https://developer.hashicorp.com/terraform/language/state/locking |
| Secret trong cấu hình bị lưu vào state và plan file | https://developer.hashicorp.com/terraform/language/state/sensitive-data |
| Snowflake: tính theo giây, tối thiểu 60 giây mỗi lần khởi động; auto-suspend/auto-resume | https://docs.snowflake.com/en/user-guide/warehouses-overview |
| Warehouse lớn hơn không nhất thiết nhanh hơn cho query nhỏ | https://docs.snowflake.com/en/user-guide/warehouses-considerations |
| Resource monitor theo dõi credit, có thể suspend warehouse khi tới hạn mức | https://docs.snowflake.com/en/user-guide/resource-monitors |
| Time Travel: mặc định 1 ngày; Enterprise tới 90 ngày | https://docs.snowflake.com/en/user-guide/data-time-travel |
| BigQuery on-demand tính theo byte xử lý, 1 TiB đầu mỗi tháng miễn phí; capacity theo slot-hour | https://cloud.google.com/bigquery/pricing |
| maximum bytes billed: ước lượng trước, vượt thì query thất bại không tốn tiền; LIMIT không giảm chi phí trên bảng không cluster | https://cloud.google.com/bigquery/docs/best-practices-costs |
| Custom quota theo project/người dùng mỗi ngày | https://cloud.google.com/bigquery/docs/custom-quotas |
| S3 storage classes: Standard, Intelligent-Tiering, Standard-IA, Glacier…, Deep Archive rẻ nhất, lấy lại mất hàng giờ | https://aws.amazon.com/s3/storage-classes/ |
| Lifecycle: transition và expiration | https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lifecycle-mgmt.html |
| FinOps: framework và văn hóa, trách nhiệm tài chính chung giữa kỹ thuật, tài chính, kinh doanh | https://www.finops.org/introduction/what-is-finops/ |

Kịch bản xuyên suốt (minh họa): team data 5 người của cửa hàng đồ gia dụng, project dbt khoảng
300 model trên một kho phân tích, data lake trên object storage.

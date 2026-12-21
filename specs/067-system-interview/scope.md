# Phạm vi 067: công cụ, pattern và roadmap

## Nguồn ý tưởng
- *Data Engineering Design Patterns* (Konieczny, O'Reilly 2025)
- *Cracking the Data Engineering Interview* (Bryan & Ransome, Packt 2023)
- roadmap.sh
- DE Zoomcamp
- DeepLearning.AI DE certificate
- DataExpert.io

Chỉ lấy chủ đề, không lấy câu chữ. Danh sách chương ghi theo trí nhớ, phải đối chiếu với
sách trước khi viết nội dung.

## Mức ưu tiên
- 🔥 có roadmap riêng, 8–15 tình huống cho mỗi công cụ.
- 🟡 gộp vào một node khái niệm, so sánh các công cụ với nhau.
- ⚪ chỉ xuất hiện trong câu hỏi so sánh kiểu "X hay Y?".

## Roadmap tổng
Nền tảng → Modeling → Ingestion → Processing → Orchestration → {Batch, Streaming,
Lakehouse} → Quality & Observability → Governance & Security → Serving → Platform & Cost →
Case tổng hợp.

Thêm node Behavioral: chọn câu trả lời theo STAR tốt nhất trong các phương án.

## Nhóm pattern
| Nhóm | Pattern |
|---|---|
| Ingestion | Full Loader, Incremental Loader, Change Data Capture, Passthrough / Transformation Replicator, Compactor, Readiness Marker, External Trigger |
| Error Management | Dead-Letter, Windowed Deduplicator, Late Data Detector, Static / Dynamic Late Data Integrator, Filter Interceptor, Checkpointer |
| Idempotency | Fast Metadata Cleaner, Data Overwrite, Merger, Stateful Merger, Keyed Idempotency, Transactional Writer, Proxy |
| Data Value | Static / Dynamic Joiner, Wrapper, Metadata Decorator, Distributed / Local Aggregator, Incremental / Stateful Sessionizer, Bin Pack / FIFO Orderer |
| Data Flow | Local / Isolated Sequencer, Aligned / Unaligned Fan-In, Parallel Split, Exclusive Choice, Single / Concurrent Runner |
| Security | Vertical Partitioner, In-Place Overwriter, Fine-Grained Accessor, Encryptor, Anonymizer, Pseudo-Anonymizer, Secrets Pointer, Secretless Connector |
| Storage | Horizontal / Vertical Partitioner, Bucket, Sorter, Metadata Enhancer, Dataset Materializer, Manifest, Normalizer, Denormalizer |
| Data Quality | Audit-Write-Audit-Publish, Constraints Enforcer, Schema Compatibility Enforcer, Schema Migrator, Offline / Online Observer |
| Observability | Flow Interruption Detector, Skew Detector, Lag Detector, SLA Misses Detector, Dataset Tracker, Fine-Grained Tracker |

## Công cụ
| Mảng | 🔥 | 🟡 | ⚪ |
|---|---|---|---|
| Nền tảng | SQL, Python, Git, Docker | Linux/Bash, Kubernetes | |
| Định dạng & lưu trữ | Parquet/Avro/ORC, S3/GCS/ADLS | Protobuf, table catalog (Glue, Hive, Polaris, Nessie) | |
| Database nguồn | PostgreSQL/MySQL | MongoDB, Cassandra, DynamoDB, Redis | Elasticsearch |
| Ingestion & CDC | Debezium/CDC | Fivetran, Airbyte, Kafka Connect | dlt, Meltano, NiFi |
| Transform | dbt | | SQLMesh, Dataform |
| Orchestration | Airflow | Dagster, Prefect | Mage, Kestra, Step Functions |
| Batch | Spark | Trino/Presto, Athena, DuckDB, Pandas/Polars | Ray, Dask |
| Streaming | Kafka, Flink/Spark Structured Streaming | Kinesis, Pub/Sub, Pulsar, Redpanda, Beam/Dataflow | Materialize, RisingWave, ksqlDB |
| Lakehouse | Iceberg, Delta | Hudi | |
| Warehouse | Snowflake, BigQuery | Redshift | |
| Real-time OLAP | | ClickHouse, Druid, Pinot, StarRocks | |
| Quality & Observability | dbt tests, Great Expectations | Soda, Elementary, Monte Carlo, Prometheus/Grafana | |
| Governance & Security | Catalog (Unity Catalog / DataHub / OpenMetadata), RBAC, masking, row-level security, PII, GDPR / Nghị định 13/2023 | OpenLineage, Ranger, Lake Formation, Collibra, MDM | |
| Data Contracts | Data contract, Schema Registry | | |
| Serving | Semantic layer (MetricFlow, Cube, LookML) | BI (Superset, Metabase, Power BI, Tableau, Looker) | Reverse ETL (Hightouch, Census) |
| Platform & Cost | CI/CD (dbt Slim CI, GitHub Actions), FinOps | Terraform, Helm, ArgoCD | |
| Tổ chức | | Data Mesh, data product | |
| Để sau: Cloud | Bảng tương đương AWS / GCP / Azure / Databricks | | |
| Để sau: ML/AI data | Feature store (Feast), pipeline embedding/RAG, vector DB (pgvector, Milvus, Pinecone) | MLflow | |

## Ví dụ roadmap công cụ: dbt
- **Basic:**
  - dbt là gì, ELT và ETL
  - models, ref(), sources
  - view/table
  - test cơ bản
- **Intermediate:**
  - incremental model 🔥
  - snapshot (SCD2)
  - macro/Jinja
  - staging → intermediate → marts
  - seeds, exposures, docs
- **Advanced:**
  - merge hay insert_overwrite 🔥
  - late data, lookback
  - contract và model version
  - Slim CI (state:modified)
  - semantic layer
- **Checkpoint:** case rẽ nhánh "một thay đổi upstream làm hỏng 40 model".

## Cấu trúc một câu trả lời (ví dụ mẫu idem-003)
- **Tình huống:** Job Spark append dữ liệu hằng ngày vào `fct_orders`, partition theo
  `order_date`. Job fail giữa chừng, Airflow retry, và dữ liệu ngày 15/11 bị nhân đôi.
- **Các lựa chọn:**
  - DISTINCT ở downstream
  - ghi đè partition động ✅
  - đặt retries=0
  - MERGE trên toàn bảng
- **Giải thích:** vì sao từng đáp án sai thì sai.
- **Trade-off:** mỗi lần chạy phải xử lý trọn cả partition.
- **Khi nào đáp án thay đổi:** nếu record trễ rải rác qua nhiều ngày thì dùng MERGE kèm
  lookback.
- **Câu hỏi đào sâu:** dẫn sang pattern Late Data Integrator.
- **Câu trả lời mẫu dạng nói:** khoảng 30 giây.
- **Lỗi thường gặp:** quên cấu hình `partitionOverwriteMode=dynamic` thì Spark xóa toàn bộ
  bảng.

"""Copied from specs/067-system-interview/incoming/governance/ for local review (2026-12-05).
Figures without a component yet are left out here; the incoming file keeps the ::fig lines.
"""

"""System Design content (spec 067): data governance, a roadmap of topics with links.

Written 2026-12-05 by Claude Opus 5.5. Links point to official docs (DataHub, OpenMetadata,
OpenLineage, Unity Catalog, PostgreSQL, Snowflake, BigQuery, AWS, NIST), the GDPR text and
Vietnamese government pages; each was opened on 2026-12-05 and passed the checker. This is not
legal advice: the legal topics only point to the texts.
"""

from system_content import bilingual, vi

G = "tool:governance"


def L(title: str, url: str, kind: str = "docs") -> dict:
    return {"title": title, "url": url, "type": kind}


NODES = [
    {
        "id": G,
        "kind": "group",
        "title": vi("Governance"),
        "summary": bilingual(
            "Biết có dữ liệu gì, nó từ đâu tới, ai được xem phần nào, và dữ liệu cá nhân được xử lý đúng luật.",
            "Know what data exists, where it comes from, who may see which part, and that personal data is handled lawfully.",
        ),
        "reading": bilingual(
            """
Khi kho dữ liệu có hàng trăm bảng, câu hỏi khó không còn là SQL mà là: bảng nào đáng tin, cột này lấy từ đâu, ai được xem số điện thoại khách. Governance gồm catalog để tìm dữ liệu, lineage để lần ngược nguồn gốc, phân quyền tới từng dòng và từng cột, và tuân thủ luật về dữ liệu cá nhân. Trên Chalkline, phần này gần với mảng Governance & Security và nhóm pattern Security.
""",
            """
Once a warehouse has hundreds of tables, the hard questions are no longer SQL: which table is trustworthy, where this column comes from, who may see customer phone numbers. Governance covers a catalog to find data, lineage to trace origins, access control down to rows and columns, and compliance with personal data law. On Chalkline it sits close to the Governance & Security area and the Security pattern family.
""",
        ),
        "topics": [
            {
                "level": "Basic",
                "name": "Data catalog",
                "summary": bilingual(
                    "Catalog là nơi tìm dữ liệu: bảng nào có, mô tả gì, ai sở hữu, được dùng nhiều không. DataHub và OpenMetadata là hai catalog mã nguồn mở phổ biến.",
                    "A catalog is where people find data: which tables exist, what they mean, who owns them, how much they are used. DataHub and OpenMetadata are two popular open-source catalogs.",
                ),
                "links": [
                    L("Introduction to DataHub", "https://docs.datahub.com/docs/introduction"),
                    L("OpenMetadata documentation", "https://docs.open-metadata.org/latest"),
                ],
            },
            {
                "level": "Basic",
                "name": "Ownership and metadata",
                "summary": bilingual(
                    "Mỗi bảng quan trọng cần một người chịu trách nhiệm, một mô tả, và tag như `pii` hay `certified`. Không có chủ thì khi bảng sai, không ai sửa.",
                    "Every important table needs an owner, a description and tags such as `pii` or `certified`. Without an owner, nobody fixes it when it breaks.",
                ),
                "links": [
                    L("DataHub features", "https://docs.datahub.com/docs/features"),
                ],
            },
            {
                "level": "Basic",
                "name": "Privileges and RBAC",
                "summary": bilingual(
                    "Cấp quyền cho role, không cấp cho từng người: role `analyst` được SELECT trên schema `marts`, rồi gán người vào role. Đổi người thì chỉ đổi phần gán role.",
                    "Grant privileges to roles, not people: role `analyst` may SELECT on schema `marts`, then assign people to roles. When people change, only the assignment changes.",
                ),
                "links": [
                    L("Privileges (PostgreSQL)", "https://www.postgresql.org/docs/current/ddl-priv.html"),
                    L("Overview of access control (Snowflake)", "https://docs.snowflake.com/en/user-guide/security-access-control-overview"),
                    L("Role based access control (NIST)", "https://csrc.nist.gov/projects/role-based-access-control"),
                ],
            },
            {
                "level": "Intermediate",
                "name": "Data lineage",
                "summary": bilingual(
                    "Lineage cho thấy bảng hay cột đi từ nguồn nào, qua job nào. Nhờ nó biết được sửa một bảng sẽ ảnh hưởng tới dashboard nào, và số sai bắt nguồn từ đâu.",
                    "Lineage shows which sources and jobs a table or column came through, so you know what a change breaks downstream and where a wrong number started.",
                ),
                "links": [
                    L("Lineage (DataHub)", "https://docs.datahub.com/docs/features/feature-guides/lineage"),
                    L("OpenLineage documentation", "https://openlineage.io/docs/"),
                ],
            },
            {
                "level": "Intermediate",
                "name": "OpenLineage",
                "summary": bilingual(
                    "OpenLineage là chuẩn mở để Airflow, Spark, dbt, Flink gửi sự kiện lineage (job, run, dataset) về một nơi. Catalog đọc các sự kiện này, không phải viết tích hợp riêng cho từng công cụ.",
                    "OpenLineage is an open standard for Airflow, Spark, dbt and Flink to emit lineage events (job, run, dataset) to one place, so catalogs need no per-tool integration.",
                ),
                "links": [
                    L("Object model (OpenLineage)", "https://openlineage.io/docs/spec/object-model"),
                    L("Integrations (OpenLineage)", "https://openlineage.io/docs/integrations/about"),
                ],
            },
            {
                "level": "Intermediate",
                "name": "Row-level security",
                "summary": bilingual(
                    "Cùng một bảng, mỗi người chỉ thấy các dòng của mình. Ví dụ nhân viên chi nhánh Hà Nội chỉ thấy đơn của Hà Nội. Database tự thêm điều kiện lọc theo policy, không phải tạo view riêng cho từng nhóm.",
                    "Same table, each user sees only their rows, e.g. Hanoi branch staff see Hanoi orders. The database adds the filter from a policy instead of a view per group.",
                ),
                "links": [
                    L("Row security policies (PostgreSQL)", "https://www.postgresql.org/docs/current/ddl-rowsecurity.html"),
                    L("Understanding row access policies (Snowflake)", "https://docs.snowflake.com/en/user-guide/security-row-intro"),
                    L("Introduction to row-level security (BigQuery)", "https://cloud.google.com/bigquery/docs/row-level-security-intro"),
                ],
            },
            {
                "level": "Intermediate",
                "name": "Column masking",
                "summary": bilingual(
                    "Che cột nhạy cảm theo role. Analyst thấy `090*****22`, còn bộ phận chăm sóc khách hàng thấy đủ số. Policy gắn vào cột, nên mọi query đều bị che như nhau.",
                    "Mask sensitive columns by role: analysts see `090*****22`, customer care sees the full number. The policy sits on the column, so every query is masked the same way.",
                ),
                "links": [
                    L("Understanding dynamic data masking (Snowflake)", "https://docs.snowflake.com/en/user-guide/security-column-ddm-intro"),
                    L("Introduction to data masking (BigQuery)", "https://cloud.google.com/bigquery/docs/column-data-masking-intro"),
                ],
            },
            {
                "level": "Intermediate",
                "name": "Grants as code",
                "summary": bilingual(
                    "Khai báo quyền trong code, ví dụ cấu hình `grants` của dbt, để mỗi lần build tự cấp lại đúng quyền. Quyền được review như code, không còn ai cấp tay rồi quên.",
                    "Declare access in code, such as dbt's `grants` config, so every build reapplies it and changes are reviewed like code instead of granted by hand and forgotten.",
                ),
                "links": [
                    L("grants (dbt)", "https://docs.getdbt.com/reference/resource-configs/grants"),
                ],
            },
            {
                "level": "Advanced",
                "name": "Unified catalogs and access",
                "summary": bilingual(
                    "Unity Catalog hay AWS Lake Formation quản lý bảng và quyền ở một chỗ cho nhiều engine cùng đọc một data lake. Không phải cấp quyền lại trong từng công cụ.",
                    "Unity Catalog or AWS Lake Formation manage tables and permissions in one place for many engines reading one data lake, instead of granting access in each tool.",
                ),
                "links": [
                    L("Unity Catalog documentation", "https://docs.unitycatalog.io/"),
                    L("What is AWS Lake Formation?", "https://docs.aws.amazon.com/lake-formation/latest/dg/what-is-lake-formation.html"),
                ],
            },
            {
                "level": "Advanced",
                "name": "De-identification of PII",
                "summary": bilingual(
                    "Dữ liệu cá nhân (PII) cần được giảm rủi ro trước khi đem phân tích: che, thay bằng token, hash có salt, hoặc gom nhóm (tuổi thành khoảng tuổi). Mỗi cách giữ lại được mức hữu ích khác nhau.",
                    "Personal data (PII) should be de-risked before analysis: mask, tokenize, salted hash or generalize (age into age bands). Each keeps a different amount of usefulness.",
                ),
                "links": [
                    L("De-identifying sensitive data (Google Cloud)", "https://cloud.google.com/sensitive-data-protection/docs/concepts-de-identification"),
                ],
            },
            {
                "level": "Advanced",
                "name": "GDPR",
                "summary": bilingual(
                    "Luật bảo vệ dữ liệu của EU, áp dụng cả với công ty ngoài EU khi xử lý dữ liệu người ở EU. Với Data Engineer, các điểm hay gặp là căn cứ xử lý, quyền được xóa, và tối thiểu hóa dữ liệu.",
                    "The EU data protection law, which also applies to non-EU companies processing data of people in the EU. For data engineers: lawful basis, right to erasure, data minimisation.",
                ),
                "links": [
                    L("Regulation (EU) 2016/679 (EUR-Lex)", "https://eur-lex.europa.eu/eli/reg/2016/679/oj"),
                    L("GDPR text by article", "https://gdpr-info.eu/"),
                ],
            },
            {
                "level": "Advanced",
                "name": "Vietnam: personal data protection",
                "summary": bilingual(
                    "Nghị định 13/2023/NĐ-CP (hiệu lực 01/07/2023) là văn bản đầu tiên về bảo vệ dữ liệu cá nhân ở Việt Nam. Từ 01/01/2026, Luật Bảo vệ dữ liệu cá nhân (91/2025/QH15) có hiệu lực. Kiểm tra văn bản hiện hành trước khi áp dụng.",
                    "Decree 13/2023/ND-CP (effective July 1, 2023) was Vietnam's first personal data protection rule; the Personal Data Protection Law (91/2025/QH15) took effect on January 1, 2026. Check which text currently applies.",
                ),
                "links": [
                    L("Nghị định 13/2023/NĐ-CP (Cổng thông tin Chính phủ)", "https://vanban.chinhphu.vn/?pageid=27160&docid=207759"),
                    L("Luật Bảo vệ dữ liệu cá nhân có hiệu lực từ 1/1/2026 (Cổng thông tin tỉnh Hà Tĩnh)", "https://hatinh.gov.vn/vi/bai-viet/luat-bao-ve-du-lieu-ca-nhan-chinh-thuc-co-hieu-luc-thi-hanh-tu-ngay-112026", "blog"),
                ],
            },
            {
                "level": "Advanced",
                "name": "Governance frameworks",
                "summary": bilingual(
                    "DAMA-DMBOK là bộ kiến thức chuẩn về quản lý dữ liệu: governance, chất lượng, metadata, bảo mật. Đọc khi cần xây chương trình governance cho cả công ty, không chỉ một pipeline.",
                    "DAMA-DMBOK is the standard body of knowledge for data management (governance, quality, metadata, security); read it when building a company-wide program, not just a pipeline.",
                ),
                "links": [
                    L("DAMA Body of Knowledge", "https://www.dama.org/cpages/body-of-knowledge", "book"),
                ],
            },
        ],
    },
]

QUESTIONS = []

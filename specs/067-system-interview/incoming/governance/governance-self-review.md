# Self-review: tool:governance (self-review, chờ owner review)

Viết 2026-12-05 bởi Claude Opus 5.5. Đây là tự rà soát của người viết, không phải review độc lập.
Bản giữ chỗ cũ ở `_rejected/governance/` không được dùng lại. Nội dung không phải tư vấn pháp lý.

## Phạm vi

- 13 chủ đề: 3 Basic, 5 Intermediate, 5 Advanced.
- Phủ đủ cột "Link cần phủ": catalog, lineage, phân quyền (RBAC, row-level security, masking), PII
  và GDPR / Nghị định 13/2023.

## Pháp lý Việt Nam (đã kiểm chứng)

- Trang vanban.chinhphu.vn ghi: số ký hiệu 13/2023/NĐ-CP, ban hành 17/04/2023, hiệu lực 01/07/2023,
  trích yếu "Bảo vệ dữ liệu cá nhân".
- Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15 có hiệu lực từ 01/01/2026. Nguồn: cổng thông tin tỉnh
  Hà Tĩnh (hatinh.gov.vn), bài ngày 05/01/2026.
- Không tìm được bản gốc của Luật 91/2025/QH15 trên vanban.chinhphu.vn ở lượt này. thuvienphapluat.vn
  trả 403 với script.
- **Chưa xác minh** Nghị định 13/2023 còn hiệu lực hay đã bị thay thế sau khi Luật có hiệu lực.
  Tóm tắt viết "kiểm tra văn bản hiện hành trước khi áp dụng", không khẳng định. Owner nên tra lại;
  nếu có văn bản chính thức thay thế, cập nhật link.

## Kiểm tra máy

`python3 scripts/check_system_unit.py specs/067-system-interview/incoming/governance/system_content_governance.py`
(không `--offline`) → dòng cuối: `ok`.

## Chỗ owner nên xem

1. Link Hà Tĩnh để `type: blog` vì là bài tin của cổng tỉnh, không phải văn bản luật.
2. DAMA-DMBOK để `type: book`. Link là trang giới thiệu của DAMA.

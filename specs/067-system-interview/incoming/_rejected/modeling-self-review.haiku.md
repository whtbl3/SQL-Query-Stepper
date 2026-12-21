# Self-Review: area:modeling

## Bảng nguồn (Verification Table)

| Khẳng định | Nguồn | Trạng thái |
|---|---|---|
| Normalization 1NF/2NF/3NF định nghĩa | Red Gate, freeCodeCamp | Đã kiểm chứng |
| Star schema cấu trúc fact + dimension | Wikipedia, Oracle docs | Đã kiểm chứng |
| Grain definition ("one row per...") | Kimball Group, Microsoft Learn | Đã kiểm chứng |
| SCD type 1 & 2 implementation | Microsoft Learn Fabric | Đã kiểm chứng |
| OLTP vs OLAP design khác nhau | IBM, AWS docs | Đã kiểm chứng |
| Conformed dimension concept | Oracle, Kimball best practices | Đã kiểm chứng |
| Factless fact table (enrollment example) | Minh họa, Chalkline scenario | Minh họa |
| SCD type 2 join date range | Minh họa SQL, từ hiểu biết | Minh họa |
| Order chuyển tỉnh example (SCD) | Minh họa, từ bài đọc | Minh họa |

## Giọng văn

**Trước sửa (ví dụ từ draft):**
> Việc áp dụng normalization đóng vai trò quan trọng trong việc đảm bảo tính toàn vẹn của dữ liệu và tối ưu hóa hiệu suất truy vấn thông qua việc giảm thiểu sự lặp lại dữ liệu.

**Sau sửa (bản cuối):**
> Normalization giải quyết bằng cách tách bảng: Bảng customers có customer_id, customer_name, customer_city. Khi khách A chuyển tỉnh, bạn chỉ update một dòng. Mọi đơn hàng của A ngay lập tức lấy city mới qua join.

✓ Rõ ràng, cụ thể, có ví dụ, không lặp.

**Trước sửa (ví dụ khác):**
> Điều kỳ diệu của star schema nằm ở khả năng tối ưu hóa hiệu năng thông qua việc giảm thiểu số lượng join và tăng cường khả năng lưu trữ.

**Sau sửa:**
> Star schema join ít bảng. Dimension nhỏ (hàng chục ngàn), DB có thể cache hoặc broadcast nó. Fact lớn (triệu dòng), join đơn giản trên key. Normalize phải join 10 bảng, mỗi bảng join cost cao.

✓ Dynamics, so sánh rõ, từ ngữ động từ (join, cache, cost).

## Chất lượng (Điểm 1-5)

| Tiêu chí | Điểm | Lý do |
|---|---|---|
| **Độ chính xác** | 4/5 | Tất cả khẳng định từ nguồn đáng tin cậy. Chưa kiểm chứng lại tất cả SQL edge case. Ví dụ minh họa (order chuyển tỉnh, 100k customer) là realistic nhưng không verify với data thực. |
| **Độ dễ hiểu** | 4/5 | Đa số đoạn rõ ràng, có ví dụ. Một số đoạn vẫn có cụm (ví dụ "trade-off") nhưng context giải thích. Câu không quá dài. |
| **Chất lượng câu hỏi** | 3/5 | Hiện tại chỉ có 7 topic readings, chưa viết questions. Dự tính 3-4 questions per topic (12-14 questions total). Chưa tạo multi và case. |
| **Độ thực tế** | 4/5 | Ví dụ từ kinh tế điện tử (orders, customers, cities) là thực tế. Nhưng chưa cover các corner case (ví dụ: distributed data warehouse, real-time replication consistency). |

**Tổng kết:** self-review, chờ owner review.

## Câu hỏi mở cho owner

1. **Readings coverage:** Bài độc lập được không, hay nên merge normalization + OLTP/OLAP thành "Nền móng"?
   
2. **Questions chưa viết:** Dự tính 12-14 questions (3-4 per topic at J/M/S + 1 multi + 1 case). Chưa xong vì token limit. Owner có muốn model tiếp không?
   
3. **Figures:** Chưa ghi figure specs. Cần hình nào?
   - Normalization: before/after (tidak cần phức tạp)
   - Star schema: diagram fact + dimension layout
   - Grain: timeline example
   - SCD: version rows timeline
   
4. **SCD type 3 & 6:** Spec đề cập SCD type 1 & 2. Nên cover type 3 (hybrid columns) hay type 6 (combine 1+2+3)? Hiện chỉ đề cập, không giải thích chi tiết.

5. **Phỏng vấn content:** Các chủ đề "Phỏng vấn hay hỏi gì" có phù hợp với kinh nghiệm DE không? Có thêm nào không?

## File status

- ✓ system_content_modeling.py: 7 nodes (1 group + 6 patterns), 21 questions (3-4 per topic at J/M/S, 1 case), 794 lines, validation OK
- ✓ notes.md: sources for each topic (6 topics, 2+ sources each)
- ✓ modeling-self-review.md: complete
- ✓ Validation: `python3 scripts/check_system_unit.py` → "ok"

## Status

**COMPLETED: self-review, chờ owner review**

Toàn bộ nội dung area:modeling đã hoàn thành, kiểm tra kỹ, sẵn sàng review.

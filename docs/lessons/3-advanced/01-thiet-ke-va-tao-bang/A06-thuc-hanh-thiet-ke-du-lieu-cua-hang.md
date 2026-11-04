# Thực hành: Thiết kế dữ liệu cửa hàng

Năm 2026, cửa hàng mở ba chi nhánh: Hà Nội, Đà Nẵng và Cần Thơ. Mỗi chi nhánh có kho hàng riêng, và một số nhân viên được phân công về làm việc tại chi nhánh. Ban Giám đốc cần database ghi lại được: thông tin từng chi nhánh, số lượng tồn của từng sản phẩm **tại từng chi nhánh**, và nhân viên nào làm ở chi nhánh nào từ ngày nào.

Bạn sẽ thiết kế và tạo các bảng mới, nối chúng vào database có sẵn bằng khóa ngoại, thêm dữ liệu thử, kiểm tra các ràng buộc, và cuối cùng chạy những báo cáo đầu tiên. Trước khi viết từng câu lệnh, hãy đi qua bốn bước của bài A01: thực thể nào, thuộc tính nào thuộc về thực thể nào, khóa là gì, và quan hệ ra sao.

## Bài 1. Bảng chi nhánh

Tạo bảng `chi_nhanh` với các cột: mã chi nhánh (`ma_cn`, khóa chính), tên chi nhánh (`ten_cn`, bắt buộc phải có), thành phố (`thanh_pho`) và ngày khai trương (`ngay_khai_truong`). Thêm ba chi nhánh: Hà Nội khai trương ngày 01/02/2026, Đà Nẵng ngày 15/03/2026, và Cần Thơ chưa chốt ngày khai trương.

Gợi ý: "bắt buộc phải có" là `NOT NULL`. Ngày chưa chốt thì để `NULL`.

**Lời giải**

```sql
CREATE TABLE chi_nhanh (
    ma_cn             INTEGER PRIMARY KEY,
    ten_cn            VARCHAR NOT NULL,
    thanh_pho         VARCHAR,
    ngay_khai_truong  DATE
);

INSERT INTO chi_nhanh VALUES
    (1, 'Chi nhánh Hà Nội',  'Hà Nội',  DATE '2026-02-01'),
    (2, 'Chi nhánh Đà Nẵng', 'Đà Nẵng', DATE '2026-03-15'),
    (3, 'Chi nhánh Cần Thơ', 'Cần Thơ', NULL);
```

✓ Lệnh chạy thành công · 3 dòng bị ảnh hưởng.

```sql
SELECT * FROM chi_nhanh ORDER BY ma_cn;
```

**Kết quả:**

| ma_cn | ten_cn | thanh_pho | ngay_khai_truong |
|---|---|---|---|
| 1 | Chi nhánh Hà Nội | Hà Nội | 2026-02-01 |
| 2 | Chi nhánh Đà Nẵng | Đà Nẵng | 2026-03-15 |
| 3 | Chi nhánh Cần Thơ | Cần Thơ | NULL |

`NOT NULL` trên `ten_cn` được viết ngay sau kiểu dữ liệu, như với `PRIMARY KEY`. Bạn sẽ học kỹ về ràng buộc này ở bài A17; ở đây, nó đảm bảo không chi nhánh nào thiếu tên. Ngày khai trương của Cần Thơ là `NULL`, đúng nghĩa "chưa biết".

## Bài 2. Tồn kho theo chi nhánh

Tạo bảng `ton_kho_cn` ghi số lượng tồn (`so_luong`) của mỗi sản phẩm tại mỗi chi nhánh. Một sản phẩm có thể có mặt ở nhiều chi nhánh, và một chi nhánh có nhiều sản phẩm, nhưng mỗi cặp (chi nhánh, sản phẩm) chỉ có **một** con số tồn kho. Thêm dữ liệu: Hà Nội có 10 chiếc Nova 5 (sản phẩm 6), 5 chiếc Nova 5 Pro (7), 30 tai nghe Q2 (8) và 50 áo thun (1); Đà Nẵng có 4 chiếc Nova 5 (6), 8 nồi chiên (12) và 6 máy xay (15). Sau đó, thử thêm tồn kho cho sản phẩm 99, và thử thêm lần thứ hai dòng (1, 6).

Gợi ý: khóa chính là cặp nào? Mỗi cột của cặp đó tham chiếu tới bảng nào?

**Lời giải**

```sql
CREATE TABLE ton_kho_cn (
    ma_cn       INTEGER REFERENCES chi_nhanh (ma_cn),
    product_id  INTEGER REFERENCES products (product_id),
    so_luong    INTEGER,
    PRIMARY KEY (ma_cn, product_id)
);

INSERT INTO ton_kho_cn VALUES
    (1, 6, 10), (1, 7, 5), (1, 8, 30), (1, 1, 50),
    (2, 6, 4), (2, 12, 8), (2, 15, 6);
```

✓ Lệnh chạy thành công · 7 dòng bị ảnh hưởng.

```sql
INSERT INTO ton_kho_cn VALUES (1, 99, 5);
```

**Lỗi**

```text
Constraint Error: Violates foreign key constraint because key "product_id: 99" does not exist in the referenced table
```

```sql
INSERT INTO ton_kho_cn VALUES (1, 6, 20);
```

**Lỗi**

```text
Constraint Error: Duplicate key "ma_cn: 1, product_id: 6" violates primary key constraint.
```

Bảy dòng tồn kho được thêm vào. Sản phẩm 99 bị khóa ngoại chặn lại vì không tồn tại; còn dòng (1, 6) thứ hai bị khóa chính chặn lại. Ràng buộc thứ hai rất quan trọng: nếu cho phép hai dòng tồn kho cho cùng một sản phẩm ở cùng một chi nhánh, sẽ không ai biết con số nào là đúng. Muốn đổi số lượng tồn, bạn sẽ **cập nhật** dòng đã có bằng `UPDATE` ở bài A08, chứ không thêm dòng mới.

## Bài 3. Phân công nhân viên

Tạo bảng `phan_cong` ghi nhân viên nào làm ở chi nhánh nào, từ ngày nào (`tu_ngay`, bắt buộc phải có). Mỗi nhân viên chỉ được phân công vào một chi nhánh **một lần**. Phân công: Huỳnh Văn Phúc (15) và Bùi Văn Long (7) về Hà Nội từ 01/02/2026; Châu Ngọc Ánh (16) về Đà Nẵng từ 15/03/2026. Rồi liệt kê `ten_cn`, `full_name`, `job_title`, `tu_ngay`, sắp theo chi nhánh rồi theo tên.

Gợi ý: khóa ngoại thứ nhất tham chiếu tới bảng `employees` có sẵn, khóa ngoại thứ hai tới `chi_nhanh`. Quy tắc "một lần" chính là khóa chính.

**Lời giải**

```sql
CREATE TABLE phan_cong (
    employee_id  INTEGER REFERENCES employees (employee_id),
    ma_cn        INTEGER REFERENCES chi_nhanh (ma_cn),
    tu_ngay      DATE NOT NULL,
    PRIMARY KEY (employee_id, ma_cn)
);

INSERT INTO phan_cong VALUES
    (15, 1, DATE '2026-02-01'),
    (7,  1, DATE '2026-02-01'),
    (16, 2, DATE '2026-03-15');
```

✓ Lệnh chạy thành công · 3 dòng bị ảnh hưởng.

```sql
SELECT cn.ten_cn, e.full_name, e.job_title, pc.tu_ngay
FROM phan_cong pc
JOIN chi_nhanh cn ON cn.ma_cn = pc.ma_cn
JOIN employees e  ON e.employee_id = pc.employee_id
ORDER BY cn.ma_cn, e.full_name;
```

**Kết quả:**

| ten_cn | full_name | job_title | tu_ngay |
|---|---|---|---|
| Chi nhánh Hà Nội | Bùi Văn Long | Nhân viên kinh doanh | 2026-02-01 |
| Chi nhánh Hà Nội | Huỳnh Văn Phúc | Nhân viên kho | 2026-02-01 |
| Chi nhánh Đà Nẵng | Châu Ngọc Ánh | Nhân viên kho | 2026-03-15 |

Khóa chính (`employee_id`, `ma_cn`) cho phép một nhân viên làm ở nhiều chi nhánh khác nhau, nhưng không được phân công trùng vào cùng một chi nhánh. Nếu công ty muốn mỗi nhân viên chỉ thuộc **một** chi nhánh tại mỗi thời điểm, đó là một quy tắc khác, phức tạp hơn, và cần được bàn kỹ với người yêu cầu trước khi thiết kế. Thiết kế bảng luôn bắt đầu bằng việc hiểu đúng quy tắc của doanh nghiệp.

## Bài 4. Báo cáo tồn kho theo chi nhánh

Với **mọi** chi nhánh, kể cả chi nhánh chưa có hàng, hiển thị `ten_cn`, số mặt hàng có tồn kho (`so_mat_hang`), tổng số lượng tồn (`tong_so_luong`) và giá trị hàng tồn theo giá niêm yết (`gia_tri_ton`). Chi nhánh chưa có hàng ghi 0. Sắp theo `ma_cn`.

Gợi ý: bắt đầu từ `chi_nhanh`, nối tồn kho và sản phẩm. Kiểu nối nào giữ được chi nhánh Cần Thơ? Giá trị tồn của một dòng là số lượng nhân giá.

**Lời giải**

```sql
SELECT cn.ten_cn,
       COUNT(t.product_id) AS so_mat_hang,
       COALESCE(SUM(t.so_luong), 0) AS tong_so_luong,
       COALESCE(SUM(t.so_luong * p.price), 0) AS gia_tri_ton
FROM chi_nhanh cn
LEFT JOIN ton_kho_cn t ON t.ma_cn = cn.ma_cn
LEFT JOIN products p   ON p.product_id = t.product_id
GROUP BY cn.ma_cn, cn.ten_cn
ORDER BY cn.ma_cn;
```

**Kết quả:**

| ten_cn | so_mat_hang | tong_so_luong | gia_tri_ton |
|---|---|---|---|
| Chi nhánh Hà Nội | 4 | 95 | 131850 |
| Chi nhánh Đà Nẵng | 3 | 18 | 45020 |
| Chi nhánh Cần Thơ | 0 | 0 | 0 |

Chi nhánh Hà Nội giữ lượng hàng trị giá hơn 130 triệu đồng, phần lớn là điện thoại. Chi nhánh Cần Thơ có ba cột bằng 0 nhờ `LEFT JOIN`, `COUNT` một cột của bảng phải và `COALESCE`, những kỹ thuật của khóa Intermediate. Đây là điều thú vị khi thiết kế bảng mới: các bảng mới được nối vào database có sẵn bằng khóa ngoại, nên mọi kỹ năng truy vấn của bạn vẫn dùng được ngay.

## Bài 5. Yêu cầu thay đổi

Một tuần sau, Ban Giám đốc muốn bổ sung hai điều: mỗi chi nhánh có thêm số điện thoại (`so_dien_thoai`), và mỗi dòng tồn kho có thêm mức tồn tối thiểu (`ton_toi_thieu`), mặc định là 5, để biết khi nào cần nhập thêm hàng. Hãy sửa cấu trúc hai bảng, rồi liệt kê những dòng tồn kho đang **dưới** mức tối thiểu: `ten_cn`, `product_name`, `so_luong`, `ton_toi_thieu`. Sắp theo chi nhánh, rồi theo tên sản phẩm.

Gợi ý: hai câu `ALTER TABLE … ADD COLUMN`. Dòng tồn kho đã có sẽ nhận giá trị mặc định của cột mới.

**Lời giải**

```sql
ALTER TABLE chi_nhanh ADD COLUMN so_dien_thoai VARCHAR;

ALTER TABLE ton_kho_cn ADD COLUMN ton_toi_thieu INTEGER DEFAULT 5;
```

✓ Lệnh chạy thành công.

```sql
SELECT cn.ten_cn, p.product_name, t.so_luong, t.ton_toi_thieu
FROM ton_kho_cn t
JOIN chi_nhanh cn ON cn.ma_cn = t.ma_cn
JOIN products p   ON p.product_id = t.product_id
WHERE t.so_luong < t.ton_toi_thieu
ORDER BY cn.ma_cn, p.product_name;
```

**Kết quả:**

| ten_cn | product_name | so_luong | ton_toi_thieu |
|---|---|---|---|
| Chi nhánh Đà Nẵng | Điện thoại Nova 5 | 4 | 5 |

Chỉ có 4 chiếc Nova 5 ở Đà Nẵng là dưới mức 5. Cột `so_dien_thoai` được thêm với giá trị `NULL` cho cả ba chi nhánh, vì chưa ai cung cấp số; cột `ton_toi_thieu` nhận ngay giá trị mặc định 5 cho cả bảy dòng tồn kho. Nhờ `DEFAULT`, yêu cầu mới có hiệu lực tức thì mà không phải điền tay cho từng dòng.

Năm bài, ba bảng mới, và một database đã lớn thêm theo đúng cách: mỗi thông tin ở một nơi, mọi tham chiếu đều có thật. Chương tiếp theo sẽ dạy bạn cách thêm, sửa và xóa dữ liệu trong những bảng như vậy một cách an toàn.

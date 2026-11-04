# Thực hành: Danh sách thành phố

Công ty đang cân nhắc mở thêm điểm giao hàng, và cần biết khách hàng, nhà cung cấp và các văn phòng đang tập trung ở những thành phố nào. Bốn bài dưới đây luyện cách dùng `DISTINCT` kết hợp với `WHERE` và `ORDER BY`.

Nhắc lại: môi trường học sắp chuỗi theo mã ký tự, nên các chữ có dấu như "Đ" đứng sau toàn bộ chữ cái không dấu. Đừng ngạc nhiên nếu thứ tự trông hơi khác bảng chữ cái tiếng Việt.

## Bài 1. Thành phố có khách hàng

Liệt kê các thành phố có khách hàng, mỗi thành phố một lần, sắp xếp tăng dần.

Gợi ý: `SELECT DISTINCT` trên cột `city` của `customers`, rồi sắp theo chính cột đó.

**Lời giải**

```sql
SELECT DISTINCT city
FROM customers
ORDER BY city;
```

**Kết quả:**

| city |
|---|
| Cần Thơ |
| Hà Nội |
| Hải Phòng |
| Nha Trang |
| TP. Hồ Chí Minh |
| Đà Nẵng |

"Đà Nẵng" đứng cuối vì kết quả được sắp theo mã ký tự. Nếu sắp theo bảng chữ cái tiếng Việt, "Đà Nẵng" phải đứng ngay sau "Cần Thơ". Đó không phải lỗi của câu lệnh, mà là cách môi trường học so sánh chuỗi.

## Bài 2. Thành phố có nhà cung cấp

Liệt kê các thành phố có nhà cung cấp, không trùng lặp, sắp tăng dần. Quan sát vị trí của "Huế" so với "Hà Nội".

Gợi ý: làm giống Bài 1 nhưng trên bảng `suppliers`; hãy so sánh ký tự thứ hai của "Huế" và "Hà Nội".

**Lời giải**

```sql
SELECT DISTINCT city
FROM suppliers
ORDER BY city;
```

**Kết quả:**

| city |
|---|
| Cần Thơ |
| Huế |
| Hà Nội |
| Hải Phòng |
| TP. Hồ Chí Minh |
| Đà Nẵng |

"Huế" đứng **trước** "Hà Nội": cả hai cùng bắt đầu bằng "H", và ở ký tự thứ hai, chữ "u" không dấu có mã nhỏ hơn chữ "à" có dấu. Bảng `suppliers` có cả Huế, nơi chưa có khách hàng nào.

## Bài 3. Địa điểm văn phòng

Các phòng ban đặt văn phòng ở những thành phố nào? Liệt kê không trùng lặp, sắp tăng dần.

Gợi ý: dùng bảng `departments`, cột `location`.

**Lời giải**

```sql
SELECT DISTINCT location
FROM departments
ORDER BY location;
```

**Kết quả:**

| location |
|---|
| Hà Nội |
| TP. Hồ Chí Minh |
| Đà Nẵng |

Sáu phòng ban nằm ở 3 thành phố. Nếu bạn thêm `department_name` vào `SELECT DISTINCT`, kết quả sẽ có 6 dòng, vì `DISTINCT` áp dụng cho cả dòng và mỗi phòng ban có một tên khác nhau.

## Bài 4. Thành phố có khách hàng mới

Liệt kê các thành phố có khách hàng **tham gia từ ngày 01/01/2024 trở đi**, không trùng lặp, sắp xếp tăng dần.

Gợi ý: lọc khách theo `joined_date` trước, rồi mới lấy các thành phố không trùng.

**Lời giải**

```sql
SELECT DISTINCT city
FROM customers
WHERE joined_date >= DATE '2024-01-01'
ORDER BY city;
```

**Kết quả:**

| city |
|---|
| Cần Thơ |
| Hà Nội |
| Nha Trang |
| TP. Hồ Chí Minh |
| Đà Nẵng |

Hải Phòng không có trong kết quả, vì khách hàng duy nhất ở Hải Phòng tham gia từ năm 2023. Môi trường học cho phép viết `ORDER BY joined_date` ở câu này, nhưng PostgreSQL sẽ báo lỗi: sau khi gộp, một thành phố có nhiều ngày tham gia khác nhau, nên không biết sắp theo ngày nào. Hãy sắp theo `city`.

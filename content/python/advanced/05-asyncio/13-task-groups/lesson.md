---
schema_version: 1
title: "Nhóm tác vụ với asyncio.TaskGroup"
description: "Khởi chạy các tác vụ trong nhóm và đọc kết quả sau khi nhóm hoàn tất."
id: python-advanced-task-groups
order: 13
status: published
estimated_minutes: 30
time_breakdown:
  reading: 12
  practice: 13
  quiz: 5
prerequisites: ["python-advanced-coroutines"]
runtime_target: CPython 3.12
---

# Nhóm tác vụ với asyncio.TaskGroup

## Khởi động các công việc độc lập trước khi chờ

Ở bài trước, A hoàn tất rồi B mới bắt đầu. Nếu kết quả của B không phụ thuộc A, việc chờ lần lượt làm mất cơ hội tận dụng khoảng chờ. Ta muốn cho cả hai tham gia lịch chạy, sau đó đợi nhóm hoàn thành trước khi dùng các kết quả.

Một **Task** bao quanh coroutine và được event loop điều phối. `TaskGroup` tạo một phạm vi quản lý nhóm task, để khi ra khỏi phạm vi, chương trình biết các công việc trong nhóm đã được chờ và các lỗi được xử lý theo quy tắc của nhóm.

```text
Đi vào TaskGroup
      ├── tạo task B ── chạy / chờ / tiếp tục ─┐
      └── tạo task A ── chạy / chờ / tiếp tục ─┤
                                               ↓
                            rời nhóm sau khi các task kết thúc
                                               ↓
                                       đọc kết quả
```

`async with` giống ý tưởng quản lý phạm vi của `with`, nhưng các bước quản lý có thể cần chờ bất đồng bộ. `group.create_task(...)` đăng ký công việc với nhóm. Ta giữ các đối tượng task trong danh sách để sau đó lấy kết quả theo thứ tự đầu vào mong muốn.

Đoạn minh họa dùng `sleep(0)` để nhường quyền mà không chờ thời gian thực dài. Nó cho thấy cơ chế lập lịch, không phải một phép đo tốc độ mạng.

## Theo dõi một lần chạy

```python
import asyncio
async def fetch(name):
    await asyncio.sleep(0)
    return name.lower()

async def main():
    async with asyncio.TaskGroup() as group:
        tasks = [group.create_task(fetch(name)) for name in ["B", "A"]]
    for task in tasks:
        print(task.result())

asyncio.run(main())
```

```text
b
a
```

Trong khối async with, mỗi create_task lên lịch một coroutine. Ta giữ các task theo thứ tự B, A. Khi khối kết thúc bình thường, các lời gọi đã xong. Vòng for sau đó in b rồi a theo thứ tự đã giữ.

## Task có thể hoàn tất khi còn giữ đối tượng kết quả

Sau khi nhóm kết thúc thành công, các task vẫn là đối tượng để hỏi trạng thái và đọc kết quả. Ta giữ hai tên riêng thay vì comprehension để thấy rõ bước tạo công việc và bước sử dụng kết quả.

```python
import asyncio

async def double(value):
    await asyncio.sleep(0)
    return value * 2

async def main():
    async with asyncio.TaskGroup() as group:
        first = group.create_task(double(3))
        second = group.create_task(double(4))
    print(first.done(), second.done())
    print(first.result(), second.result())

asyncio.run(main())
```

```text
True True
6 8
```

Cả hai trạng thái đều hoàn tất trước lúc lấy 6 và 8. Điều này đến từ ranh giới TaskGroup, không phải vì hai phép tính nhỏ tình cờ chạy nhanh. Trong công việc thật có thời gian chờ dài hơn, cùng ranh giới vẫn là nơi xác định các tác vụ thuộc nhóm đã được chờ xong.

## Thứ tự hoàn thành khác thứ tự in

Danh sách task được tạo theo `B`, rồi `A`. Sau khi thoát nhóm thành công, ta duyệt danh sách ấy và in kết quả nên nhận `b`, rồi `a`. Trong một chương trình I/O thật, A có thể hoàn tất trước B mà cách in này vẫn giữ thứ tự đầu vào. Không nên suy ra lịch hoàn tất từ thứ tự kết quả đã được sắp để hiển thị.

`task.result()` đọc kết quả của task đã hoàn tất. Gọi quá sớm có thể gây `InvalidStateError`. Vị trí sau `async with` ở đường thành công tạo điều kiện cần để đọc an toàn trong ví dụ.

## Một task thất bại ảnh hưởng nhóm thế nào?

Nếu một task gặp ngoại lệ khác hủy thông thường, TaskGroup hủy những task còn lại đang chạy, đợi chúng kết thúc rồi báo các lỗi bằng nhóm ngoại lệ theo cơ chế của Python. Những trường hợp đặc biệt như `KeyboardInterrupt` và `SystemExit` có quy tắc riêng. Đây là hành vi quản lý thất bại, không phải mặc định bỏ qua task lỗi và giữ mọi kết quả còn lại.

Nếu nghiệp vụ cho phép một yêu cầu thất bại mà những yêu cầu khác vẫn tiếp tục, cần thiết kế ranh giới xử lý lỗi phù hợp bên trong công việc. Không bắt lỗi chung chỉ để làm nhóm “luôn thành công”, vì như vậy sẽ mất dấu các thất bại thực sự.

Tạo hàng triệu task một lúc cũng không tự trở thành giải pháp tiết kiệm tài nguyên. Chia lô hoặc giới hạn số công việc đang hoạt động giúp kiểm soát tải. Trước khi ghép thành dự án, bài sau thêm giới hạn thời gian chờ và giải thích cách task nhận yêu cầu hủy.

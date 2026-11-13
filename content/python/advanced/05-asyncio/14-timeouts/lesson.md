---
schema_version: 1
title: "Timeout và hủy tác vụ"
description: "Đặt thời hạn và dọn dẹp khi một tác vụ bị hủy."
id: python-advanced-timeouts
order: 14
status: published
estimated_minutes: 30
time_breakdown:
  reading: 12
  practice: 13
  quiz: 5
prerequisites: ["python-advanced-task-groups"]
runtime_target: CPython 3.12
---

# Timeout và hủy tác vụ

## Một công việc không trả lời cần có giới hạn chờ

Một tác vụ có thể chờ mãi vì dịch vụ không phản hồi hoặc điều kiện mong đợi không bao giờ xuất hiện. Nếu chương trình không có chính sách, người dùng không biết nên chờ tiếp hay thử lại. Ta cần đặt giới hạn và xác định việc dọn khi giới hạn bị vượt qua.

`asyncio.timeout(...)` tạo một phạm vi có thời hạn. Khi hết hạn, cơ chế này yêu cầu hủy task hiện tại để ngắt phần chờ bên trong. Ở ngoài phạm vi, việc hủy do timeout được chuyển thành `TimeoutError` để nơi gọi nhận biết.

```text
Đi vào phạm vi timeout
        ↓
Chờ công việc
        ↓ hết hạn
Yêu cầu hủy được đưa vào task
        ↓
finally dọn trạng thái
        ↓ rời phạm vi
Ngoài phạm vi nhận TimeoutError
```

Ví dụ dùng `Event().wait()` trên một event chưa được đặt, nên công việc không có đường hoàn thành tự nhiên. Timeout bằng 0 được dùng có chủ ý để làm tình huống hết hạn xảy ra ngay khi event loop có cơ hội xử lý, giúp kết quả minh họa nhanh và có thể lặp lại.

Đây là ví dụ cơ chế. Một ứng dụng thật chọn thời hạn dựa trên yêu cầu phản hồi và đặc điểm dịch vụ, không dùng số 0 theo thói quen.

## Theo dõi một lần chạy

```python
import asyncio
async def work():
    try:
        await asyncio.Event().wait()
    finally:
        print("closed")

async def main():
    try:
        async with asyncio.timeout(0):
            await work()
    except TimeoutError:
        print("timeout")

asyncio.run(main())
```

```text
closed
timeout
```

Ví dụ dùng hạn 0 để kích hoạt hủy ngay khi coroutine nhường lượt tại await. Khi hủy đến, finally in closed. Khi ra khỏi khối timeout, except bên ngoài nhận TimeoutError và in timeout.

## Có timeout không có nghĩa lần nào cũng phát sinh lỗi

Nếu công việc hoàn thành trước hạn, phạm vi kết thúc bình thường và phần bắt lỗi không chạy. Đoạn mã dùng thao tác nhỏ có một lần nhường quyền và thời hạn rộng để minh họa đường thành công, không đo thời gian phản hồi thực tế.

```python
import asyncio

async def main():
    try:
        async with asyncio.timeout(60):
            await asyncio.sleep(0)
            result = "ready"
    except TimeoutError:
        print("timeout")
    else:
        print(result)

asyncio.run(main())
```

```text
ready
```

Kết quả mong đợi ở môi trường chạy bình thường là `ready`. Chính sách timeout vẫn tồn tại, nhưng chỉ chuyển sang đường lỗi khi hết hạn. Một thiết kế đầy đủ cần nghĩ cả thành công, lỗi công việc và hủy do quá thời gian, thay vì gộp tất cả thành một trường hợp “không có kết quả”.

## Hủy là một yêu cầu mà task cần có cơ hội nhận

Trong thực thi hợp tác, yêu cầu hủy không cưỡng chế dừng ngay một dòng Python tùy ý. Task thường nhận `CancelledError` khi có điểm chờ phù hợp. Nếu thân chạy một vòng tính toán dài không nhường quyền, event loop không thể kịp xử lý thời hạn như một đồng hồ ngắt phần cứng.

Vì vậy timeout không phải bảo đảm tuyệt đối tổng thời gian thực sẽ đúng bằng số giây đã đặt. Phần dọn cũng có thể mất thời gian. Nó là cơ chế giới hạn có tổ chức trong mô hình bất đồng bộ hợp tác.

## Dọn xong rồi để việc hủy tiếp tục

`finally` trong `work` in `closed`. Sau đó timeout chuyển tình huống hủy thành `TimeoutError` ở ngoài, nên `main` in `timeout`. Nếu cần bắt `CancelledError` để ghi nhận, thường phải truyền tiếp bằng `raise` sau khi dọn. Nuốt yêu cầu hủy có thể làm các cơ chế có cấu trúc như TaskGroup hoặc timeout hoạt động không như mong muốn.

Trong Python 3.12, `CancelledError` thuộc nhánh `BaseException`, nên một `except Exception` thông thường không bắt nó. Điều này không thay thế việc thiết kế hủy đúng, nhưng giúp phân biệt lỗi công việc với tín hiệu điều khiển vòng đời task.

Đừng đặt bộ bắt `TimeoutError` chỉ ở sâu trong thân phạm vi và kỳ vọng nhận lỗi đã được chuyển đổi ở đó. Trong cách dùng này, nó được bắt bên ngoài context manager. Sơ đồ ranh giới giúp bạn chọn đúng vị trí.

Bài tổng hợp kết hợp nguồn theo luồng, chia lô và TaskGroup. Giữ rõ phạm vi sở hữu task sẽ giúp bổ sung timeout sau này mà không bỏ quên những công việc còn chạy.

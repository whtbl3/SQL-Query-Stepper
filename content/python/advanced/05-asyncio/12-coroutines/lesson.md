---
schema_version: 1
title: "Coroutine với async và await"
description: "Chạy một coroutine và nhận kết quả sau khi await."
id: python-advanced-coroutines
order: 12
status: published
estimated_minutes: 30
time_breakdown:
  reading: 12
  practice: 13
  quiz: 5
prerequisites: ["python-advanced-decorators"]
runtime_target: CPython 3.12
---

# Coroutine với async và await

## Chờ bên ngoài khác với đang tính toán

Một chương trình đọc từ dịch vụ mạng thường mất thời gian chờ phản hồi. Trong lúc ấy, CPU không nhất thiết đang làm phép tính nặng cho công việc đó. Nếu còn công việc độc lập, ta có thể muốn cho nó tiến hành trong khoảng chờ thay vì để toàn bộ chương trình đứng yên.

`asyncio` hỗ trợ tổ chức nhiều công việc chờ theo cơ chế hợp tác. **Coroutine** là một dạng công việc có thể tạm nhường quyền khi chờ thao tác phù hợp. `async def` định nghĩa coroutine function; `await` chờ kết quả của một đối tượng có thể await.

```text
Công việc A đang chạy
       ↓ gặp thao tác chờ có nhường quyền
Event loop có thể chạy công việc sẵn sàng khác
       ↓ A có thể tiếp tục
Công việc A được chạy tiếp
```

**Event loop** điều phối các tác vụ sẵn sàng. Trong cách dùng thông thường của bài này, chúng chia sẻ một luồng thực thi và cần hợp tác để nhường quyền. Đây không phải cam kết rằng phép tính CPU nặng tự được chạy nhanh hơn hay rằng mọi `await` đều chắc chắn tạm dừng.

Ví dụ dùng `asyncio.sleep(1)` để mô phỏng chờ mà không phụ thuộc mạng. Nó không tải dữ liệu thật. Nhờ vậy chúng ta có thể tập trung vào thứ tự chạy và vai trò của `await`.

## Theo dõi một lần chạy

```python
import asyncio
async def fetch(name):
    await asyncio.sleep(1)
    return f"ready {name}"

async def main():
    print(await fetch("A"))
    print(await fetch("B"))

asyncio.run(main())
```

```text
ready A
ready B
```

Trong ví dụ, asyncio.sleep(1) đóng vai phần chờ phản hồi. Dòng await fetch("A") chỉ trả giá trị sau khi A sẵn sàng. main in A, rồi mới tới dòng gọi B. Ta có hai coroutine nhưng main vẫn chọn cách chạy tuần tự.

## Tạo coroutine chưa chạy thân của nó

Các dòng in trong và ngoài coroutine giúp thấy thứ tự mà không đo thời gian. Chương trình tạo đối tượng coroutine trước, in thông báo rồi mới dùng `asyncio.run` để thực thi nó trong một chương trình độc lập.

```python
import asyncio

async def work():
    print("body runs")
    return 10

job = work()
print("coroutine created")
print(asyncio.run(job))
```

```text
coroutine created
body runs
10
```

Dòng `coroutine created` xuất hiện trước `body runs`. Nếu chỉ tạo rồi bỏ quên đối tượng, công việc không tự hoàn thành phía sau và bạn có thể nhận cảnh báo coroutine chưa được await. Ở đây nó được chạy đúng một lần và kết quả được trả về để in.

## Hai await liên tiếp vẫn có thể chạy tuần tự

Trong `main`, chương trình chờ `fetch("A")` xong rồi mới gọi và chờ `fetch("B")`. Vì vậy hai lần chờ khoảng một giây tạo tổng thời gian gần hai giây, cộng chi phí nhỏ khác. Chỉ thêm `async` vào định nghĩa không tự làm hai lời gọi đồng thời.

Gọi `fetch("A")` tạo coroutine object, chưa tự lập lịch nó như một tác vụ riêng. `await fetch(...)` thực thi nó trong luồng công việc đang chờ kết quả. Muốn A và B có thể tiến hành chồng lấp, ta cần tạo task, nội dung của bài tiếp theo.

`asyncio.run(main())` là điểm vào cho chương trình độc lập, tạo và quản lý event loop để chạy coroutine chính. Trong notebook hoặc ứng dụng đã có event loop, cách gọi ở cấp cao nhất có thể là `await main()` theo môi trường. Không gọi `asyncio.run` bên trong một event loop đang chạy ở cùng luồng.

## Chờ hợp tác cần thao tác phù hợp

`time.sleep()` hoặc một lời gọi I/O đồng bộ chặn trong thân coroutine vẫn có thể giữ cả luồng event loop. Viết `async def` quanh nó không tự biến thao tác thành bất đồng bộ. Với mã đồng bộ cần tích hợp, phải chọn giải pháp phù hợp như thư viện async hoặc chuyển công việc chặn I/O sang luồng bằng công cụ được thiết kế cho việc đó.

Nếu công việc chủ yếu là tính toán CPU, cân nhắc cách thực thi khác theo đặc điểm bài toán; `asyncio` tập trung vào điều phối thời gian chờ. Bài sau tạo một nhóm task để bạn thấy chính xác điều gì thay đổi khi hai công việc độc lập được lập lịch trước khi cùng chờ hoàn tất.

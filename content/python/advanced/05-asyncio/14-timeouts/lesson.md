---
schema_version: 1
title: "Timeout và hủy tác vụ"
description: "Đặt thời hạn và dọn dẹp khi một tác vụ bị hủy."
id: python-advanced-timeouts
order: 22
status: published
estimated_minutes: 35
time_breakdown:
  reading: 17
  practice: 13
  quiz: 5
prerequisites: ["python-advanced-task-groups"]
runtime_target: CPython 3.12
---

# Timeout và hủy tác vụ

Một chương trình nhận đơn hàng thường phải chờ một dịch vụ khác trả kết quả. Nếu dịch vụ ấy không trả lời, việc chờ mãi sẽ giữ người dùng ở màn hình quay vòng. Bạn có thể đặt giới hạn thời gian cho cả lượt xử lý. Nhưng đến hạn rồi thì Python làm gì với công việc đang chờ, và phần dọn dẹp tài nguyên có còn chạy không? Câu trả lời quyết định chương trình có thể tiếp tục an toàn hay không.

Ở bài trước, `TaskGroup` giúp bạn quản lý nhiều task cùng một vòng đời. Bài này thêm một ranh giới thời gian cho vòng đời ấy. Ta dùng `asyncio.Event().wait()` để tạo một điểm chờ không bao giờ tự hoàn tất; nhờ vậy thứ tự kết quả có thể kiểm tra được mà không phụ thuộc tốc độ máy.

## Điều bạn cần làm được

Bạn cần phân biệt hết hạn ở phía chờ với việc tác động bên ngoài đã dừng và giữ cancellation truyền đúng qua các lớp cleanup.

## Timeout và cancellation là gì?

**Timeout** là giới hạn thời gian mà caller chấp nhận chờ một operation. **Cancellation** là yêu cầu cho một task dừng ở một điểm nó có thể nhường quyền. Trong `asyncio`, yêu cầu ấy xuất hiện trong coroutine dưới dạng `CancelledError`. Nó không phải lệnh cưỡng bức dừng CPU tức thì. Coroutine phải tới một điểm `await` để tiếp nhận yêu cầu.

Hãy hình dung một người phụ trách quầy đang đợi xác nhận. Đồng hồ báo hết giờ, người ấy thu dọn hồ sơ đang mở, rồi báo với khách rằng lượt đợi đã hết. Thu dọn là trách nhiệm của công việc đang thực hiện; báo hết giờ là kết quả caller nhận được. Hai hành động xảy ra theo thứ tự:

```text
caller đặt deadline
    → coroutine đang await nhận cancellation
    → khối finally dọn dẹp
    → caller nhận TimeoutError ngoài timeout context
```

`TimeoutError` và `CancelledError` vì thế không thay nhau ở mọi vị trí. Bên trong coroutine, cancellation là tín hiệu dừng; bên ngoài `asyncio.timeout(...)`, caller thường thấy `TimeoutError`. Nếu caller tự gọi `task.cancel()` mà không dùng timeout context, caller có thể thấy `CancelledError` khi await task ấy.

## Cú pháp và vị trí bắt lỗi

`async with asyncio.timeout(seconds):` tạo một context có deadline. Phần thân đặt các `await` cần giới hạn. `except TimeoutError` đứng **ngoài** khối `async with`, vì context manager chuyển cancellation thành `TimeoutError` khi thoát khỏi khối. Giá trị `seconds` là số giây tương đối tính từ lúc vào context; `0` hữu ích để kiểm tra đường đi hết hạn ngay.

Với một await đơn lẻ, `await asyncio.wait_for(operation, timeout=seconds)` cũng là lựa chọn. `wait_for` trả kết quả của operation nếu kịp hoàn thành, còn khi hết hạn nó yêu cầu hủy operation và báo `TimeoutError`. `asyncio.timeout` thuận tiện khi cần một deadline chung cho nhiều bước; `wait_for` gói một await cụ thể.

## Theo dõi một lần hết hạn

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

`asyncio.run(main())` tạo event loop và chạy `main`. `main` vào timeout context với thời hạn bằng `0`, rồi gọi `work`. `work` bắt đầu `Event().wait()`; vì event chưa được bật, coroutine phải nhường quyền ở `await`. Deadline đã tới, nên cancellation được đưa vào điểm chờ này. Stack bắt đầu rời `work`, nhưng khối `finally` luôn chạy trước và in `closed`. Khi điều khiển trở lại timeout context, nó chuyển việc hết hạn thành `TimeoutError`. `except` bên ngoài bắt lỗi đó và in `timeout`.

Nếu bỏ `finally`, caller vẫn nhận timeout, nhưng không có dòng `closed`: timeout không tự biết bạn cần đóng tài nguyên nào. Nếu `work` mở file hay giữ lock, chính `work` phải đặt thao tác giải phóng ở `finally` hoặc trong context manager phù hợp.

## Biến thể: hoàn thành trước thời hạn

Đổi việc chờ vô hạn thành một lần nhường quyền ngắn. Vì operation hoàn tất, timeout context kết thúc bình thường và `except` không chạy:

```python
import asyncio

async def main():
    try:
        async with asyncio.timeout(1):
            await asyncio.sleep(0)
            print("ready")
    except TimeoutError:
        print("too late")

asyncio.run(main())
```

```text
ready
```

`asyncio.sleep(0)` nhường quyền rồi sẵn sàng tiếp tục; nó không giả vờ thực hiện I/O thật. Khi thử trên máy của bạn, deadline dương rất ngắn vẫn phụ thuộc lịch chạy; ở đây một giây chỉ làm ví dụ dễ đọc. Trong chương trình thật, chọn thời hạn theo yêu cầu của operation, không theo một con số dùng cho mọi nơi.

## Biến thể: giới hạn một await

Nếu chỉ muốn chờ một operation, `wait_for` làm cú pháp gọn hơn. Tham số `result` của `asyncio.sleep` cho ta giá trị trả về xác định:

```python
import asyncio

async def main():
    value = await asyncio.wait_for(
        asyncio.sleep(0, result="ready"), timeout=1
    )
    print(value)

asyncio.run(main())
```

```text
ready
```

Ở đây `wait_for` trả lại `ready`; nó không biến result thành một task bạn phải đọc thêm. Thử đổi operation thành `Event().wait()` và timeout thành `0`: operation sẽ bị yêu cầu hủy, còn caller nhận `TimeoutError`. Khi cần nhiều bước chia sẻ **một** ngân sách thời gian, đặt chúng trong cùng một `asyncio.timeout` sẽ diễn đạt ý định rõ hơn việc đặt timeout riêng cho từng bước.

## Ba lỗi hay gặp

**Bắt lỗi ở sai phía của context.** `TimeoutError` chỉ được tạo khi context thoát. Vì vậy `except` bên trong không bắt được deadline của chính context đó:

```python
import asyncio

async def main():
    async with asyncio.timeout(0):
        try:
            await asyncio.Event().wait()
        except TimeoutError:
            print("caught inside")

asyncio.run(main())
```

```text
TimeoutError
```

Dòng cuối traceback là `TimeoutError`, còn `caught inside` không in. Hãy đưa `try/except TimeoutError` ra ngoài toàn bộ `async with`, như ví dụ chính. Khi cần dọn dẹp bên trong coroutine, dùng `finally`, không dựa vào `except TimeoutError` ở đó.

**Nuốt cancellation.** Bắt `CancelledError` rồi không raise lại làm timeout context tưởng phần thân hoàn tất bình thường:

```python
import asyncio

async def work():
    try:
        await asyncio.Event().wait()
    except asyncio.CancelledError:
        print("ignored cancellation")

async def main():
    async with asyncio.timeout(0):
        await work()
    print("finished")

asyncio.run(main())
```

```text
ignored cancellation
finished
```

Bạn đã mất tín hiệu `TimeoutError` mà caller dự kiến. Cách sửa là đặt cleanup trong `finally`, hoặc nếu cần bắt `CancelledError` để ghi log thì `raise` lại sau khi làm xong. Tránh dùng một `except BaseException` quá rộng để vô tình nuốt cancellation.

**Quên bắt lỗi ở caller.** Một timeout chưa xử lý làm chương trình kết thúc bằng traceback:

```python
import asyncio

async def main():
    await asyncio.wait_for(asyncio.Event().wait(), timeout=0)

asyncio.run(main())
```

```text
TimeoutError
```

Nếu hết hạn là tình huống có thể dự kiến, caller cần `try/except TimeoutError` và quyết định trả thông báo, giá trị dự phòng hay dừng xử lý. Đừng sửa bằng cách bắt mọi `Exception` rồi bỏ qua: như vậy các lỗi lập trình khác cũng bị che mất.

## Trường hợp biên và giới hạn

Timeout bằng `0` thường hết hạn tại điểm chờ đầu tiên; nó phù hợp để kiểm tra đường đi cancellation. Input rỗng hoặc một operation trả ngay mà không nhường quyền có thể hoàn tất trước khi cancellation được đưa vào. Do đó timeout không bảo đảm một công việc thuần CPU bị ngắt đúng giây. Một function đồng bộ dùng `time.sleep` cũng giữ event loop và làm deadline được xử lý trễ. Hãy dùng API async cho việc chờ; với CPU nặng, cân nhắc process hoặc cách tách việc đã học ở phần concurrency.

`finally` bảo đảm **bắt đầu** cleanup khi stack thoát, nhưng cleanup cũng phải hữu hạn. Nếu chính cleanup chờ mãi, caller vẫn bị giữ. Một deadline cho toàn request khác với một deadline cho từng bước: ba bước, mỗi bước tối đa một giây, có thể khiến tổng vượt một giây. Hãy chọn ranh giới theo điều caller thực sự cần chờ.

Timeout cũng không chứng minh một operation bên ngoài chưa xảy ra. Nếu bạn gửi lệnh ghi rồi hết hạn khi đợi phản hồi, phía nhận có thể đã ghi xong. Retry mù có thể ghi hai lần. Trong ứng dụng thật, cần quy tắc idempotency hoặc kiểm tra trạng thái trước khi retry. Bài này chỉ mô phỏng chờ nội bộ nên chưa có tác dụng phụ đó.

## Timeout không phải một nút hoàn tác

```python
import asyncio

async def main():
    try:
        async with asyncio.timeout(0.01):
            await asyncio.sleep(1)
    except TimeoutError:
        print("timed out")

asyncio.run(main())
```

Output là `timed out`. Bắt TimeoutError ở ngoài phạm vi timeout, nơi cơ chế timeout chuyển cancellation do nó quản lý thành lỗi hết hạn cho caller.

### Công việc bên ngoài có thể đã xảy ra

Nếu task gửi yêu cầu thanh toán rồi timeout trước khi nhận phản hồi, bạn chưa biết thanh toán đã được xử lý hay chưa. Retry ngay có thể tạo tác động hai lần nếu hệ thống không có cơ chế idempotency hoặc tra cứu trạng thái.

Sơ đồ lấy TaskGroup làm ví dụ cho đường cancellation. Timeout có thể khởi phát yêu cầu hủy theo một cách khác; hãy dùng phần cleanup và giới hạn side effect để đối chiếu.

![Hủy cần cleanup và không tự hoàn tác tác động ngoài chương trình.](/images/lessons/python-cancellation.svg)

TaskGroup có thể báo ExceptionGroup khi một worker lỗi, còn asyncio.timeout chuyển cancellation do phạm vi của nó quản lý thành TimeoutError ở bên ngoài context. Hai kiểu báo lỗi không giống nhau. Điểm chung cần nhớ là việc caller ngừng chờ không chứng minh request bên ngoài chưa được xử lý.

Cancellation có tính hợp tác: code cần đi tới nơi có thể nhận yêu cầu hủy, thường là một điểm await phù hợp. Blocking call dài không được dừng tức thì chỉ vì deadline đã qua. Một thread được dùng để offload blocking work cũng có thể tiếp tục chạy sau khi task chờ nó bị hủy.

Cleanup nên đặt trong finally và không nuốt CancelledError tùy tiện. Phân biệt ba trạng thái khi thiết kế: thành công có kết quả, thất bại đã biết và kết quả bên ngoài chưa xác định sau timeout. Chỉ hai nhãn “pass/fail” có thể không đủ cho operation có side effect.

## Tóm tắt

- `asyncio.timeout(seconds)` đặt deadline cho một khối await; bắt `TimeoutError` ở bên ngoài khối.
- Cancellation đi vào coroutine tại điểm nhường quyền như `await`; nó không ngắt code CPU ngay lập tức.
- Đặt việc giải phóng tài nguyên trong `finally` và đừng nuốt `CancelledError`.
- `asyncio.wait_for` phù hợp khi giới hạn một await; timeout context phù hợp cho nhiều bước chung một deadline.
- Chọn kết quả khi hết hạn ở caller; timeout tự nó không quyết định retry hay khôi phục.

Bài tiếp theo dùng deadline và `TaskGroup` trong một pipeline theo lô. Bạn sẽ cần xác định rõ thứ tự output, giới hạn task đang chạy và đường đi khi một batch gặp lỗi.

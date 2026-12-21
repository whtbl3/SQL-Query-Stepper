---
schema_version: 1
title: "Nhóm tác vụ với asyncio.TaskGroup"
description: "Khởi chạy các tác vụ trong nhóm và đọc kết quả sau khi nhóm hoàn tất."
id: python-advanced-task-groups
order: 21
status: published
estimated_minutes: 38
time_breakdown:
  reading: 20
  practice: 13
  quiz: 5
prerequisites: ["python-advanced-coroutines"]
runtime_target: CPython 3.12
---

# Nhóm tác vụ với asyncio.TaskGroup

Bài trước chạy một coroutine rồi chờ kết quả. Giờ có hai việc độc lập cùng chờ I/O: lấy nhãn cho hai mục. Nếu bạn `await` việc thứ nhất cho xong rồi mới tạo việc thứ hai, khoảng chờ của chúng nối tiếp nhau. Muốn cả hai tiến triển trong cùng khoảng thời gian, bạn cần lên lịch cả hai trước khi đợi kết quả. Nhưng tạo task rồi để chúng chạy tự do lại đặt ra câu hỏi: ai bảo đảm chúng hoàn tất hoặc báo lỗi trước khi function chính rời đi?

## Điều bạn cần làm được

Bạn cần quản lý task trong một phạm vi có điểm kết thúc rõ và giải thích điều gì xảy ra với các task còn lại khi một task thất bại.

## Task là coroutine đã được lên lịch

Một lời gọi `work(...)` chỉ tạo **coroutine object**. `asyncio.create_task(work(...))` tạo một **Task** và lên lịch cho coroutine đó chạy trên event loop. Task giữ trạng thái và, sau khi hoàn tất, giữ result hoặc exception. **`asyncio.TaskGroup`** gom những task có cùng vòng đời: khi khối `async with` thoát bình thường, các task trong nhóm đã xong. Nếu một task thất bại bằng exception khác `CancelledError`, nhóm hủy các task còn lại và chuyển lỗi ra ngoài dưới dạng `ExceptionGroup`.

```text
vào async with TaskGroup
  ├─ create_task(job A) ── chạy ── chờ ── xong
  └─ create_task(job B) ── chạy ── chờ ── xong
ra khỏi async with: mọi task trong nhóm đã hoàn tất hoặc nhóm đã báo lỗi
```

Đây là **structured concurrency**: vòng đời của các công việc con nằm trong một khối code nhìn thấy được. Nó giúp người đọc biết chỗ nào là ranh giới chờ toàn bộ nhóm. “Cùng tiến triển” không có nghĩa hai task chạy Python cùng lúc trên hai cores. Chúng nhường lượt ở các điểm `await`, như bài trước.

## Đọc cú pháp và thời điểm lấy result

Mẫu tổng quát là `async with asyncio.TaskGroup() as group:`. Bên trong, `group.create_task(coroutine)` trả về một Task; hãy giữ reference nếu cần result của nó. Khi thân khối kết thúc, TaskGroup chờ các task. Chỉ sau khi thoát khối bình thường, `task.result()` mới chắc chắn có value. Gọi `.result()` quá sớm gây `InvalidStateError` vì task chưa hoàn thành; gọi sau khi nhóm có lỗi cũng cần xử lý exception của nhóm trước.

`async with` khác `with` thường vì lúc đi vào hoặc rời khối có thể cần thao tác async. Bạn không phải tự viết loop để chờ từng task. Tuy nhiên, TaskGroup không tự quyết định thứ tự in. Nếu mỗi task tự `print` khi xong, output có thể theo thứ tự hoàn thành. Nếu hợp đồng đòi thứ tự input, giữ các Task theo thứ tự tạo và in result sau khi cả nhóm xong.

## Hai task, một thứ tự output rõ ràng

Ví dụ này dùng `asyncio.sleep` rất ngắn để mô phỏng chờ I/O. Task `blue` có thể hoàn thành trước `red`, nhưng hai value chỉ được in sau nhóm, theo thứ tự `left`, `right` mà code chọn:

```python
import asyncio

async def work(tag, delay):
    await asyncio.sleep(delay)
    return tag.upper()

async def main():
    async with asyncio.TaskGroup() as group:
        left = group.create_task(work("red", 0.01))
        right = group.create_task(work("blue", 0))
    print(left.result(), right.result())

asyncio.run(main())
```

```text
RED BLUE
```

Lần theo từng bước: `main` vào nhóm, tạo Task `left`, rồi `right`; hai lời gọi `create_task` trả ngay Task object. Khi `main` tới cuối thân `async with`, nhóm chờ cả hai. `work("red", ...)` và `work("blue", ...)` mỗi bên nhường tại `await asyncio.sleep(...)`. `blue` có thể xong trước, nhưng chưa có dòng `print` nào trong worker. Sau khi nhóm thoát, `.result()` của từng Task trả string; `print` lấy `left` trước nên in `RED BLUE`. Nếu đổi hai argument `tag` mà không đổi vị trí `print`, thứ tự vẫn theo hai reference ấy.

| Thời điểm | `left` | `right` | Được đọc result chưa? |
| --- | --- | --- | --- |
| Ngay sau hai `create_task` | có thể chưa chạy | có thể chưa chạy | Chưa |
| Đang rời khối nhóm | đang chạy hoặc chờ | đang chạy hoặc chờ | Nhóm đang đợi |
| Sau khi khối thoát bình thường | hoàn tất | hoàn tất | Có |

Đừng hiểu bảng là một lịch chạy cố định giữa hai Task. Nó chỉ khẳng định ranh giới nào an toàn để đọc result. Chi tiết task nào được event loop chạy trước không phải điều bài học dựa vào.

## Hai biến thể cần nghĩ tới

Nhóm rỗng là hợp lệ. Không có Task nào để chờ, nên code sau khối chạy bình thường:

```python
import asyncio

async def main():
    async with asyncio.TaskGroup() as group:
        pass
    print("empty group finished")

asyncio.run(main())
```

```text
empty group finished
```

Trong thực tế, danh sách input có thể rỗng. Nếu chương trình tạo task từ collection đó, kết quả có thể là một collection rỗng; đừng tự thêm một dòng output nếu đề bài không yêu cầu. Biến thể thứ hai giữ task theo một key để vẫn nối được result với input. Dict giữ thứ tự chèn trong Python hiện đại, nên bản in sau đây xác định:

```python
import asyncio

async def normalize(code):
    await asyncio.sleep(0)
    return code.lower()

async def main():
    async with asyncio.TaskGroup() as group:
        tasks = {code: group.create_task(normalize(code)) for code in ["B", "A"]}
    print({code: task.result() for code, task in tasks.items()})

asyncio.run(main())
```

```text
{'B': 'b', 'A': 'a'}
```

Ở đây key là mã input, value là Task. Hai task có thể được event loop luân phiên, nhưng comprehension tạo các entry theo thứ tự `"B"`, rồi `"A"`. Khi nhóm xong, dict kết quả được dựng theo thứ tự entry ấy. Nếu input có key trùng, dict sẽ gộp key; khi cần giữ mọi lần xuất hiện, list các Task cùng index phù hợp hơn. Bài tập sẽ yêu cầu bạn tự chọn cấu trúc giữ thứ tự cho một số lượng mã bất kỳ.

## Ba lỗi cần nhận ra trước khi thêm task

**Lỗi 1: đọc `.result()` ngay sau khi tạo task.** Chưa có điểm `await` nào cho task cơ hội chạy. Ta bắt lỗi để nhìn rõ trạng thái thay vì để chương trình dừng:

```python
import asyncio

async def work():
    await asyncio.sleep(0)
    return "ready"

async def main():
    async with asyncio.TaskGroup() as group:
        task = group.create_task(work())
        try:
            print(task.result())
        except asyncio.InvalidStateError:
            print("not finished")

asyncio.run(main())
```

```text
not finished
```

Sửa bằng cách chuyển lời đọc ra sau ranh giới chờ của nhóm:

```python
import asyncio

async def work():
    await asyncio.sleep(0)
    return "ready"

async def main():
    async with asyncio.TaskGroup() as group:
        task = group.create_task(work())
    print(task.result())

asyncio.run(main())
```

```text
ready
```

**Lỗi 2: chờ từng task ngay sau khi tạo nó.** Cách này chạy đúng value nhưng đánh mất phần chờ xen kẽ. Hai dòng `start` không xuất hiện gần nhau vì task A đã xong trước khi task B được tạo:

```python
import asyncio

async def step(name):
    print("start", name)
    await asyncio.sleep(0)
    print("end", name)

async def main():
    async with asyncio.TaskGroup() as group:
        await group.create_task(step("A"))
        await group.create_task(step("B"))

asyncio.run(main())
```

```text
start A
end A
start B
end B
```

Tạo cả hai Task trước, rồi để TaskGroup chờ chúng khi rời khối:

```python
import asyncio

async def step(name):
    print("start", name)
    await asyncio.sleep(0)
    print("end", name)

async def main():
    async with asyncio.TaskGroup() as group:
        group.create_task(step("A"))
        group.create_task(step("B"))

asyncio.run(main())
```

```text
start A
start B
end A
end B
```

**Lỗi 3: nghĩ một task lỗi thì các task khác vẫn hoàn tất và code sau nhóm vẫn chạy.** Một child raise `ValueError`; TaskGroup gom lỗi và chuyển nó ra ngoài. Dòng `print("finished")` không chạy:

```python
import asyncio

async def fail():
    raise ValueError("bad record")

async def main():
    async with asyncio.TaskGroup() as group:
        group.create_task(fail())
    print("finished")

asyncio.run(main())
```

```text
ExceptionGroup: unhandled errors in a TaskGroup (1 sub-exception)
```

Nếu muốn tiếp tục sau lỗi này, hãy xử lý `ExceptionGroup` ở ngoài khối. `except*` tách các exception con cùng type; ví dụ dưới đây chỉ in type để output ổn định:

```python
import asyncio

async def fail():
    raise ValueError("bad record")

async def main():
    try:
        async with asyncio.TaskGroup() as group:
            group.create_task(fail())
    except* ValueError as errors:
        print(type(errors.exceptions[0]).__name__)

asyncio.run(main())
```

```text
ValueError
```

## Ranh giới của TaskGroup

Nếu một child lỗi, các sibling chưa xong bị hủy. Chúng cần để cancellation đi qua và dùng `finally` để dọn tài nguyên; nuốt `CancelledError` tùy tiện có thể làm nhóm khó kết thúc. Task đã xong trước lúc sibling lỗi vẫn có thể có result, nhưng đừng thiết kế logic phụ thuộc vào task nào “kịp” xong trước. Cách ổn định là xác định rõ khi cả nhóm thành công thì dùng tất cả result, còn khi nhóm lỗi thì xử lý lỗi của cả operation.

`TaskGroup` không giới hạn số task cùng tồn tại. Nếu tạo task cho hàng triệu input trong một nhóm, bạn vẫn có thể dùng quá nhiều memory hoặc gây quá tải dịch vụ. Hãy chia input thành batch hoặc dùng giới hạn concurrency phù hợp; project cuối cấp sẽ làm việc này. TaskGroup cũng không tự đặt timeout. Đặt thời hạn là chủ đề bài tiếp theo. Cuối cùng, task chạy trong một event loop không làm code CPU-bound dùng nhiều cores; quay lại bảng thread/process/asyncio khi bottleneck là tính toán.

## Thoát TaskGroup là một điểm đồng bộ

```python
import asyncio

async def label(code):
    await asyncio.sleep(0)
    return code.lower()

async def main():
    async with asyncio.TaskGroup() as group:
        first = group.create_task(label("B"))
        second = group.create_task(label("A"))
    print(first.result(), second.result())

asyncio.run(main())
```

Output là `b a`. Sau khi thoát nhóm thành công, hai task đã hoàn tất nên có thể đọc result. Thứ tự in ở đây do thứ tự hai biến trong print, không phải lời hứa task B hoàn thành trước task A.

### Một task lỗi thay đổi cách kết thúc cả nhóm

Khi một task thất bại bằng exception thông thường, TaskGroup hủy những task còn lại, chờ chúng kết thúc và báo lỗi nhóm theo cơ chế ExceptionGroup. Một task có thể đã tạo side effect trước khi bị hủy; TaskGroup không hoàn tác request hoặc dữ liệu đã ghi.

TaskGroup quản lý một phạm vi công việc, gồm cả đường lỗi. Theo sơ đồ để phân biệt yêu cầu hủy với thời điểm mọi task đã thực sự kết thúc.

![Task B lỗi khiến TaskGroup yêu cầu hủy A, chờ cleanup rồi đưa lỗi nhóm tới caller.](/images/lessons/python-cancellation.svg)

Cleanup của A có thể cần chạy trước khi thoát nhóm. Bắt lỗi bên trong worker rồi không báo lại sẽ thay đổi điều nhóm nhìn thấy và có thể biến thất bại thành thành công giả. Ngược lại, hủy task không thu hồi được email đã gửi hay thao tác ở dịch vụ ngoài; cần chính sách riêng cho retry và kết quả chưa xác định.

Nếu một lỗi là kết quả dự kiến của một item, có thể xử lý nó bên trong worker và trả một trạng thái thất bại theo contract. Nếu lỗi phải làm hỏng toàn tác vụ, hãy để nó truyền ra để nhóm quản lý phần còn lại. Đừng bắt mọi exception chỉ để nhóm trông như thành công.

TaskGroup cũng không tự giới hạn số task. Tạo hàng triệu task vẫn có thể tốn bộ nhớ; cần chia lô, semaphore hoặc một thiết kế worker phù hợp khi số item lớn.

## Ghi nhớ

- `create_task` lên lịch coroutine và trả Task object; nó không trả result ngay.
- TaskGroup gắn vòng đời task với khối `async with` nhìn thấy được.
- Sau khi nhóm thoát bình thường, các Task trong nhóm đã hoàn tất và có thể đọc result.
- Tạo các task trước khi chờ nếu muốn thời gian chờ của chúng xen kẽ.
- Một task lỗi có thể hủy sibling và đưa `ExceptionGroup` ra ngoài; nhóm không giới hạn số task.

Bài sau sẽ đặt thời hạn cho một operation và theo dõi điều gì xảy ra khi nó bị hủy. Cơ chế dọn dẹp trong `finally` sẽ quan trọng hơn lúc một task chờ mãi.

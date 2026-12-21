---
schema_version: 1
title: "Coroutine với async và await"
description: "Chạy một coroutine và nhận kết quả sau khi await."
id: python-advanced-coroutines
order: 20
status: published
estimated_minutes: 37
time_breakdown:
  reading: 19
  practice: 13
  quiz: 5
prerequisites: ["python-advanced-concurrency-models"]
runtime_target: CPython 3.12
---

# Coroutine với async và await

Ở bài trước, bạn đã thấy `asyncio` phù hợp khi chương trình có nhiều thao tác I/O với API async. Bây giờ hãy thu nhỏ bức tranh ấy. Giả sử một function cần chờ kết quả của một thao tác trước khi ghép nhãn để in. Nếu bạn gọi nó như function thường rồi lập tức dùng kết quả, bạn có thể nhận một **coroutine object** thay vì string. Chương trình chưa làm công việc bạn tưởng nó đã làm.

## Điều bạn cần làm được

Bạn cần dự đoán code đã chạy tới đâu ở mỗi await và phân biệt tạo coroutine, chạy tuần tự và lên lịch nhiều task.

## Function async tạo ra gì?

Một **coroutine function** là function khai báo bằng `async def`. Gọi nó tạo một **coroutine object**: một công việc có thể được chạy sau này. Lời gọi tự nó chưa thực thi thân function theo cách một function thường làm. Để chạy và nhận kết quả, một coroutine khác dùng **`await`**. Ở ranh giới ngoài cùng của script, `asyncio.run()` tạo và quản lý **event loop**, chạy coroutine chính, rồi đóng loop khi xong.

```text
async def prepare(...)  →  coroutine function
prepare("Maya")         →  coroutine object
await prepare("Maya")   →  result sau khi coroutine chạy xong
asyncio.run(main())     →  chạy main từ script thường
```

Hãy tách ba thời điểm: định nghĩa function, tạo coroutine object và thực sự chạy nó. Sự khác biệt này giải thích nhiều lỗi trông kỳ lạ: một lệnh `print` bên trong `async def` không xuất hiện chỉ vì bạn đã gọi function; hoặc một nơi chờ string lại nhận coroutine object. `await` không phải lệnh “bật chế độ nhanh”. Nó là điểm coroutine hiện tại có thể tạm nhường lượt cho event loop trong lúc chờ một awaitable khác.

## Đọc cú pháp từ ngoài vào trong

Mẫu nhỏ nhất là `async def name(...):`, bên trong có `await operation()`, rồi từ code thường gọi `asyncio.run(name(...))`. `async def` thay đổi loại function được tạo. `await` chỉ được viết trong thân `async def` và chỉ áp dụng cho một **awaitable**: coroutine, task hoặc object tuân await protocol. `asyncio.run` là ranh giới từ code đồng bộ vào event loop; trong một script thông thường, bạn thường gọi nó một lần cho coroutine chính. Một notebook hoặc framework đã có loop riêng có thể cần cách gọi khác; không lồng `asyncio.run()` vào coroutine đang chạy.

`await` trả về value mà coroutine kia `return`. Nếu coroutine không có `return` rõ ràng, value nhận được là `None`, giống một function thường. Dù một coroutine có thể nhường lượt, một `await` đơn lẻ vẫn chờ kết quả trước khi chạy tiếp dòng sau. Muốn điều phối nhiều công việc cùng tiến triển, bạn cần tạo task hoặc nhóm task; đó là nội dung bài kế tiếp.

## Một chương trình hoàn chỉnh, lần theo từng bước

`asyncio.sleep(0)` là thao tác chờ mô phỏng rất ngắn, đủ cho coroutine nhường lượt mà không phụ thuộc network. Chương trình sau chỉ có một công việc, nên điểm nhường lượt chưa làm nó chạy nhanh hơn; mục đích là nhìn rõ luồng control.

```python
import asyncio

async def prepare(name):
    await asyncio.sleep(0)
    return f"ready {name}"

async def main():
    label = await prepare("Maya")
    print(label)

asyncio.run(main())
```

```text
ready Maya
```

Python chạy từ dòng cuối: `main()` tạo coroutine object cho `main`; `asyncio.run` đưa nó vào event loop. Khi `main` tới `prepare("Maya")`, lời gọi lại tạo coroutine object; `await` khiến `main` chờ nó. `prepare` gặp `await asyncio.sleep(0)` và nhường lượt. Khi được tiếp tục, nó `return` string `"ready Maya"`. `await` ở `main` nhận string ấy, gán cho `label`, rồi `print` in ra. Không có dòng nào in coroutine object vì code luôn chờ value trước khi dùng.

| Bước | Nơi đang chạy | `label` trong `main` |
| --- | --- | --- |
| `main()` được giao cho loop | bắt đầu `main` | chưa gán |
| `await prepare("Maya")` | `prepare` chạy và nhường ở `sleep` | vẫn chưa gán |
| `prepare` trả string | quay về `main` | `"ready Maya"` |
| `print(label)` | `main` | in `ready Maya` |

Dòng `return` không in gì; nó trao value cho nơi đang `await`. Đây là điểm cần phân biệt khi làm bài tập: chương trình chỉ có output nếu có lời gọi `print` ở đúng vị trí.

## Thay một yếu tố để thấy mô hình co giãn

Nếu không cần wrapper `main`, code thường có thể nhận result của coroutine chính từ `asyncio.run`:

```python
import asyncio

async def prepare(name):
    await asyncio.sleep(0)
    return f"ready {name}"

print(asyncio.run(prepare("Leo")))
```

```text
ready Leo
```

Ở đây `asyncio.run` trả string từ `prepare`, rồi `print` in string. Nó không biến mọi function trong chương trình thành async; chỉ coroutine được đưa vào loop mới chạy theo cơ chế này. Đổi name thành `"Ava"` thì output thành `ready Ava`, còn thứ tự các bước giữ nguyên.

Một biến thể khác là hai lần `await` nối tiếp. Hãy đọc output trước khi nghĩ đến concurrency:

```python
import asyncio

async def step(name):
    print("start", name)
    await asyncio.sleep(0)
    print("end", name)

async def main():
    await step("A")
    await step("B")

asyncio.run(main())
```

```text
start A
end A
start B
end B
```

`main` không đi tới `step("B")` cho tới khi `step("A")` hoàn thành. `sleep(0)` nhường cho event loop, nhưng hiện không có task B nào được lên lịch. Hai lời gọi `await` nối tiếp vẫn là hai công việc theo thứ tự. Thay `"A"`, `"B"` bằng các name khác chỉ đổi chữ in ra, không đổi thứ tự. Bài sau sẽ tạo nhiều task trước khi chờ chúng, và lúc ấy thứ tự hoàn thành cần được xét riêng.

## Ba lỗi hay gặp khi ranh giới async chưa rõ

**Lỗi 1: gọi coroutine function rồi dùng object như result.** Code này không gây exception, nhưng output cho thấy `prepare()` chưa trả string. `close()` ở cuối tránh để lại một coroutine chưa được chờ trong ví dụ cố ý sai này.

```python
async def prepare():
    return "ready"

job = prepare()
print(type(job).__name__)
job.close()
```

```text
coroutine
```

Nếu cần result ở code đồng bộ ngoài cùng, hãy chạy coroutine bằng event loop:

```python
import asyncio

async def prepare():
    return "ready"

print(asyncio.run(prepare()))
```

```text
ready
```

**Lỗi 2: `await` một value không awaitable.** `await` không áp dụng cho mọi expression. Integer `3` đã là value, không phải một công việc cần chờ:

```python
import asyncio

async def main():
    value = 3
    print(await value)

asyncio.run(main())
```

```text
TypeError: object int can't be used in 'await' expression
```

Giữ value để dùng trực tiếp; chỉ `await` thao tác async thật sự:

```python
import asyncio

async def main():
    value = 3
    await asyncio.sleep(0)
    print(value)

asyncio.run(main())
```

```text
3
```

**Lỗi 3: viết `await` ở đầu script.** Trong một script CPython thông thường, parser không cho `await` nằm ngoài `async def`:

```python
import asyncio
await asyncio.sleep(0)
```

```text
SyntaxError: 'await' outside function
```

Đưa lời chờ vào coroutine chính rồi gọi nó từ script:

```python
import asyncio

async def main():
    await asyncio.sleep(0)
    print("done")

asyncio.run(main())
```

```text
done
```

## Trường hợp biên và điều chưa giải quyết

`asyncio.sleep(0)` không có I/O thật, nên không chứng minh chương trình xử lý network nhanh hơn. Một coroutine có thể `return None`; một coroutine cũng có thể raise exception và làm nơi `await` nhận lỗi ấy. Nếu code bên trong dùng `time.sleep()` hoặc một function blocking dài, event loop bị giữ lại cho tới khi lời gọi xong. Nếu coroutine chạy một phép tính Python dài giữa hai điểm `await`, các task khác cũng phải chờ. `asyncio` hữu ích khi thư viện cung cấp operation async thật và phần lớn thời gian nằm ở chờ I/O.

Đừng tạo coroutine object rồi bỏ quên nó. Ngoài việc công việc không chạy, CPython có thể cảnh báo coroutine was never awaited khi object bị thu hồi. Cũng đừng gọi `asyncio.run()` từ trong một loop đã chạy; bên trong coroutine, dùng `await`, còn framework có loop riêng sẽ quy định cách khởi động. Khi đọc code, gạch dưới các điểm `await`: đó là chỗ việc khác có cơ hội tiến triển, đồng thời là chỗ shared state có thể bị thay đổi bởi task khác trước khi code của bạn tiếp tục.

## So sánh hai lời chờ tuần tự với hai công việc đã được lên lịch

Hãy hình dung A và B đều cần chờ một dịch vụ I/O. `await fetch("A")` rồi `await fetch("B")` chỉ bắt đầu B sau khi A hoàn thành. Viết async không tự khiến hai việc cùng tiến triển.

Đọc timeline từ trái sang phải. Chiều dài các thanh chỉ giải thích mô hình lịch chạy, không phải một số đo tốc độ của code trong bài.

![await A rồi B chạy tuần tự; tạo hai task trước cho phép chúng cùng tiến triển trong lúc chờ I/O.](/images/lessons/python-async-timeline.svg)

Ở phần A, chưa có công việc B được lên lịch trong khi A đang chờ. Ở phần B, cả hai đã tồn tại như task nên event loop có thể chuyển sang việc khác tại những điểm suspend phù hợp. Từ khóa async không tự tạo concurrency nếu chương trình vẫn chờ xong từng việc trước khi tạo việc tiếp theo.

Ngược lại, tạo task cho A và B trước khi chờ kết quả cho phép cả hai được event loop điều phối. Bài TaskGroup tiếp theo sẽ cung cấp một phạm vi quản lý vòng đời các task ấy. Không cần đo bằng một sleep cực ngắn để hiểu sự khác biệt; hãy theo thứ tự các instruction và thời điểm công việc được lên lịch.

### await không luôn nhường một lượt cho việc khác

await đánh giá một awaitable. Nếu awaitable đã có kết quả hoặc hoàn tất mà không suspend, coroutine hiện tại có thể tiếp tục ngay. Vì vậy, đừng dùng sự có mặt của từ khóa await như bằng chứng mọi đoạn code đều đã cho task khác cơ hội chạy.

Một function blocking gọi bên trong coroutine vẫn giữ event loop trong thời gian nó chạy. Tương tự, một phép tính CPU dài không trở nên song song chỉ vì được đặt trong async def. Hãy chọn async khi luồng công việc và thư viện I/O hỗ trợ nó; chọn thread hoặc process theo loại công việc khi cần, thay vì chuyển mọi function sang async như một bước tối ưu mặc định.

## Ghi nhớ

- Gọi coroutine function tạo coroutine object, chưa chạy thân để lấy result.
- `await` chờ một awaitable và trao result cho expression đang chờ.
- `asyncio.run()` đưa coroutine chính từ script vào event loop.
- Hai `await` nối tiếp không tự tạo concurrency; phải lên lịch nhiều task nếu muốn chúng tiến triển cùng thời gian.
- Chỉ operation async thật sự mới nhường lượt; code blocking trong coroutine vẫn chặn loop.

Bài sau sẽ dùng `TaskGroup` để tạo nhiều task trước khi chờ cả nhóm. Bạn sẽ thấy rõ thời điểm task được lên lịch, khi nào được đọc result và điều gì xảy ra nếu một task lỗi.

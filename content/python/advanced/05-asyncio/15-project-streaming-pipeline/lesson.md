---
schema_version: 1
title: "Dự án xử lý bản ghi theo lô"
description: "Đọc từng dòng, giới hạn tác vụ đang chạy và giữ thứ tự kết quả."
id: python-advanced-project-streaming-pipeline
order: 23
status: published
estimated_minutes: 57
time_breakdown:
  reading: 17
  practice: 34
  quiz: 6
prerequisites: ["python-advanced-timeouts"]
runtime_target: CPython 3.12
---

# Dự án xử lý bản ghi theo lô

Giả sử bạn nhận nhiều mã hàng và phải chuẩn hóa từng mã trước khi ghi báo cáo. Xử lý lần lượt thì dễ hiểu, nhưng mỗi lần chuẩn hóa có thể phải chờ I/O. Tạo task cho **tất cả** mã cùng lúc lại khiến số task tăng theo input. Một cách ở giữa là lấy từng nhóm nhỏ, xử lý các mã trong nhóm cùng lúc, rồi mới chuyển sang nhóm tiếp theo.

Bài project này nối các ý đã học: **generator** tạo nhóm theo nhu cầu, `TaskGroup` quản lý task trong một nhóm, và timeout có thể giới hạn thời gian chờ. Mục tiêu không phải làm ví dụ có nhiều cú pháp nhất, mà là giữ rõ ba quy tắc: mỗi nhóm có tối đa bao nhiêu task, kết quả được in theo thứ tự nào, và lỗi dừng ở đâu.

## Điều bạn cần làm được

Bạn cần thiết kế pipeline có giới hạn bộ nhớ và concurrency, xác định thứ tự đầu ra cùng chính sách lỗi và cleanup khi dừng giữa chừng.

## Mô hình pipeline

Một **pipeline** là chuỗi bước đưa data từ nguồn tới output. Ở đây mỗi record là một string. Một **batch** là nhóm record được xử lý cùng một lượt. Ta giữ list task theo thứ tự record ban đầu; sau khi `TaskGroup` kết thúc, đọc `task.result()` theo chính list đó. Thứ tự hoàn thành của task không quyết định thứ tự in.

```text
input records → generator chia batch → TaskGroup xử lý batch
              → đọc result theo vị trí → in dòng output
```

Pipeline này vẫn giữ một batch trong memory. “Theo lô” có nghĩa số task đồng thời bị chặn bởi kích thước batch, chứ không có nghĩa toàn chương trình không dùng memory. Nếu input là một list lớn, list nguồn vẫn tồn tại; nếu muốn đọc file thật theo dòng, cần thay phần lấy nguồn bằng iterator của file.

## Cú pháp của từng ranh giới

`range(0, len(values), size)` tạo các vị trí bắt đầu cách nhau `size`. Slice `values[start:start + size]` cho một batch, kể cả batch cuối ngắn hơn. `yield` biến function thành generator: vòng `for` lấy batch kế tiếp khi cần. Trong `async with asyncio.TaskGroup() as group`, mỗi `group.create_task(transform(code))` tạo một task thuộc group. Khi thoát khối, mọi task của batch đã kết thúc hoặc lỗi đã được báo. Chỉ lúc đó ta mới đọc kết quả.

Không dùng `task.result()` ngay sau `create_task`: task có thể chưa chạy xong. Cũng không gom task của mọi batch vào một list lớn nếu mục tiêu là giới hạn concurrency. `size` phải là số nguyên dương; nếu bằng `0`, `range` báo `ValueError`, nên code thật cần kiểm tra input sớm.

## Chạy trọn một batch và theo dõi từng bước

```python
import asyncio

def batches(values, size):
    for start in range(0, len(values), size):
        yield values[start:start + size]

async def transform(code):
    await asyncio.sleep(0)
    return code.lower()

async def main():
    for batch in batches(["A", "B", "C"], 2):
        async with asyncio.TaskGroup() as group:
            tasks = [group.create_task(transform(code)) for code in batch]
        print(" ".join(task.result() for task in tasks))

asyncio.run(main())
```

```text
a b
c
```

`main` yêu cầu các batch từ `["A", "B", "C"]` với `size=2`. Lần đầu `start=0`, slice tạo `["A", "B"]`; hai task được tạo theo thứ tự A rồi B. `asyncio.sleep(0)` chỉ mô phỏng một điểm nhường quyền. Khi rời `TaskGroup`, cả hai task đã trả string chữ thường. List `tasks` vẫn ở thứ tự A, B, nên dòng đầu là `a b`. Lần hai `start=2`, slice chỉ có `["C"]`, tạo một task và dòng `c`. Không có `start=4` vì `range(0, 3, 2)` đã dừng.

Theo dõi riêng `"C"` giúp bạn kiểm tra batch cuối: nó không bị bỏ đi dù thiếu một record để đủ nhóm. Nếu B hoàn thành trước A, dòng đầu vẫn là `a b`; list task giữ thứ tự input. Nếu bạn cần in ngay khi từng task hoàn thành, đó là một contract output khác và bạn phải tự gắn vị trí để khôi phục thứ tự.

## Biến thể: batch cuối đủ và input rỗng

Đổi ba record thành bốn. Generator sinh đúng hai batch đủ hai phần tử:

```python
def batches(values, size):
    for start in range(0, len(values), size):
        yield values[start:start + size]

for batch in batches(["A", "B", "C", "D"], 2):
    print(batch)
```

```text
['A', 'B']
['C', 'D']
```

Khi input rỗng, `range(0, 0, size)` không sinh vị trí nào. Không batch, task hay dòng output được tạo:

```python
def batches(values, size):
    for start in range(0, len(values), size):
        yield values[start:start + size]

print(list(batches([], 2)))
```

```text
[]
```

Trường hợp rỗng không phải lỗi; nó là kết quả tự nhiên của generator. Nếu chương trình cần in `"no records"`, caller phải tự chọn behavior ấy.

## Biến thể: giữ thứ tự dù thời điểm hoàn thành khác nhau

Một task có thể kết thúc trước task được tạo trước nó. Ta cho B chờ ít hơn A để thấy sự khác nhau giữa thứ tự hoàn thành và thứ tự đọc result:

```python
import asyncio

async def transform(code, delay):
    await asyncio.sleep(delay)
    print("done", code)
    return code.lower()

async def main():
    async with asyncio.TaskGroup() as group:
        tasks = [group.create_task(transform("A", 0.01)),
                 group.create_task(transform("B", 0))]
    print("results", *(task.result() for task in tasks))

asyncio.run(main())
```

```text
done B
done A
results a b
```

Hai dòng `done` mô tả thời điểm task chạy xong; dòng `results` đọc theo list `tasks`. Trong bài toán thật, bạn không nên dựa vào thứ tự hoàn thành để tạo output cố định. Ở đây độ trễ chỉ phục vụ quan sát; điều được bảo đảm là dòng `results a b` xuất hiện sau khi group xong, theo thứ tự list task.

## Ba lỗi hay gặp

**Kích thước batch bằng 0.** `range` cần bước khác 0:

```python
print(list(range(0, 3, 0)))
```

```text
ValueError: range() arg 3 must not be zero
```

Hãy kiểm tra `size > 0` ở đầu function và báo lỗi rõ ràng. Giá trị âm cũng không phù hợp với cách đi từ index `0` tới `len(values)` ở đây: generator sẽ không sinh batch dù input có data.

**Đọc result trước khi chờ group.** Task mới tạo chưa chắc hoàn thành. Một ví dụ tối giản cho thấy `result()` có thể báo lỗi ngay:

```python
import asyncio

async def job():
    await asyncio.sleep(0)
    return "done"

async def main():
    task = asyncio.create_task(job())
    print(task.result())

asyncio.run(main())
```

```text
asyncio.exceptions.InvalidStateError: Result is not set.
```

Đọc result sau khi thoát `TaskGroup`, hoặc `await task` nếu bạn quản lý một task riêng. `create_task` chỉ lên lịch; nó không phải kết quả đã tính.

**Nhầm `append` với `extend` khi gom output.** `append(batch)` giữ cả batch làm một element; nếu muốn list phẳng, hãy dùng `extend(batch)`:

```python
output = []
output.append(["a", "b"])
print(output)
```

```text
[['a', 'b']]
```

Code này chạy nhưng cấu trúc output sai nếu caller mong `["a", "b"]`. Đổi thành `output.extend(["a", "b"])` sẽ thêm từng string. Đây là lỗi về shape dữ liệu, nên traceback không giúp phát hiện; phải so sánh với contract output.

## Trường hợp biên, lỗi và cleanup

Input rỗng không tạo batch. Batch cuối có thể ngắn hơn `size`. `size=1` biến mỗi batch thành một record, nên không còn concurrency giữa các record; `size` lớn hơn số record tạo một batch duy nhất. Với nguồn rất lớn, `batches(values, size)` vẫn cần sequence hỗ trợ `len` và slicing; nó chưa tự stream từ file. `itertools.batched` là một lựa chọn ở Python 3.12 nếu nguồn là iterable, nhưng quy tắc task và output vẫn phải được quyết định.

Nếu một task trong `TaskGroup` thất bại, group hủy các task còn lại và báo lỗi khi thoát. Batch trước có thể đã in; batch sau chưa bắt đầu. Quyết định dừng toàn bộ, ghi lỗi từng record hay tiếp tục thuộc về yêu cầu ứng dụng. Không nên bắt mọi lỗi rồi lặng lẽ bỏ batch: người đọc output sẽ tưởng record đã xử lý. Nếu nguồn là file, đặt vòng đời file trong `with` để nó đóng cả khi exception hoặc cancellation xuất hiện. Khi gắn timeout vào mỗi batch, hãy nhớ deadline giới hạn **thời gian chờ batch**, không chứng minh mọi tác dụng phụ bên ngoài đã được hoàn tác.

## “Đọc dần” phải đúng ở mọi bước

Một pipeline có thể đọc file bằng generator nhưng vẫn tạo toàn bộ task vào một list trước khi chờ. Khi đó đầu vào được đọc dần về mặt cú pháp, nhưng task và dữ liệu của mọi item vẫn nằm trong bộ nhớ. Hãy theo dõi những gì mỗi bước đang giữ, không chỉ nhìn thấy yield rồi kết luận đã streaming.

### Chia lô là một lựa chọn đơn giản, có đánh đổi

Với lô tối đa hai item, chỉ tạo task cho một lô và chờ nhóm xong trước khi đọc lô tiếp. Số task trong mô hình này được chặn theo kích thước lô. Tuy nhiên, một item chậm làm cả lô chờ dù item còn lại đã xong; worker queue hoặc semaphore có thể khai thác concurrency linh hoạt hơn khi yêu cầu lớn hơn.

Muốn output theo thứ tự input, lưu các task theo thứ tự tạo rồi đọc result theo thứ tự đó sau khi nhóm thành công. Thứ tự hoàn thành tự nhiên của I/O không phải thứ tự báo cáo. Nếu in ngay trong worker, output có thể phụ thuộc lịch chạy.

### Chốt contract trước khi nối các kỹ thuật

Xác định dòng trống bị bỏ qua hay là một record; item lỗi làm dừng cả pipeline hay tạo một kết quả lỗi riêng; timeout áp dụng từng item hay toàn lô. Với output đã ghi, hủy task sau đó không tự thu hồi các dòng đã xuất.

Kiểm tra input rỗng, lô cuối chưa đầy, item lỗi và consumer dừng sớm. Các trường hợp ấy cho biết pipeline có quản lý đúng vòng đời nguồn, task và output hay chỉ chạy đúng ví dụ thuận lợi.

## Tóm tắt

- Generator đưa từng batch cho caller khi được yêu cầu; batch cuối có thể ngắn hơn.
- `TaskGroup` chờ các task của batch hoàn tất trước khi đọc `result()`.
- List task lưu theo thứ tự input giúp output ổn định dù lịch chạy thay đổi.
- Kiểm tra `size > 0` và chọn rõ behavior cho input rỗng, lỗi task và timeout.
- Giới hạn số task bằng kích thước batch; nguồn list lớn vẫn chiếm memory riêng.

Bạn đã ghép được nguồn dữ liệu, generator, task và cleanup thành một luồng xử lý có thể lý giải từng bước. Khi mở rộng project, hãy viết rõ contract output và lỗi trước, rồi mới tăng concurrency.

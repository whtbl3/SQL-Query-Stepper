---
schema_version: 1
title: "Thread, process và asyncio"
description: "So sánh concurrency models trước khi học chi tiết `asyncio`."
id: python-advanced-concurrency-models
order: 19
status: published
estimated_minutes: 39
time_breakdown:
  reading: 19
  practice: 15
  quiz: 5
prerequisites: ["python-advanced-observer-state"]
runtime_target: CPython 3.12
---

# Thread, process và asyncio

Một chương trình phải đọc nhiều tệp, gửi vài yêu cầu tới dịch vụ khác rồi tính toán trên dữ liệu nhận được. Nếu làm từng việc từ đầu tới cuối, thời gian chờ một yêu cầu sẽ khiến các việc khác đứng yên. Phản ứng thường gặp là “cho mọi việc chạy song song”. Câu ấy chưa đủ để chọn công cụ: đọc tệp đang **chờ I/O**, còn phép tính dài đang **dùng CPU**. Hai chỗ chậm cần hai kiểu tổ chức khác nhau.

## Điều bạn cần làm được

Bạn cần chọn mô hình theo công việc đang tính toán hay đang chờ, khả năng của thư viện và chi phí truyền dữ liệu, rồi đo trước khi kết luận nhanh hơn.

## Trước hết, phân biệt concurrency và parallelism

**Concurrency** là cách điều phối nhiều việc để chúng cùng tiến triển trong một khoảng thời gian. Một người có thể đặt nước lên bếp, lúc chờ nước sôi thì rửa rau, rồi quay lại bếp: hai việc tiến triển xen kẽ. **Parallelism** là hai việc thật sự chạy cùng lúc trên những đơn vị xử lý khác nhau, giống hai người cùng làm bếp. Concurrency không hứa rằng có nhiều CPU cores đang làm việc; parallelism cũng không tự làm chương trình đúng hơn.

Một việc **I/O-bound** dành phần lớn thời gian chờ tệp, database hoặc network. Một việc **CPU-bound** dùng thời gian để tính. Trước khi thêm worker, hãy đo hoặc ít nhất quan sát đoạn nào chiếm thời gian. Nếu bottleneck nằm ở database, tạo thêm process có thể chỉ làm database bận hơn. Nếu mỗi việc chỉ mất vài microsecond, chi phí tạo và điều phối worker có thể lớn hơn lợi ích.

```text
I/O-bound:  [chạy] ── chờ ── [chạy] ── chờ ── [xong]
CPU-bound: [tính tính tính tính tính tính tính] ── [xong]
```

Đây là sơ đồ thời gian, không phải sơ đồ thread hay event loop. Khoảng “chờ” là cơ hội cho việc khác tiến triển; đoạn “tính” cần năng lực xử lý. Khi một tác vụ có cả hai phần, hãy xét phần nào đang giới hạn toàn bộ chương trình thay vì dán một nhãn cho cả chương trình.

## Ba mô hình lưu state và chuyển lượt ra sao?

**Thread** là một luồng thực thi trong một **process**. Nhiều thread của cùng process thấy chung memory và có thể cùng tham chiếu tới một Python object. Chia sẻ data thuận tiện, nhưng nếu hai thread cùng sửa mutable state, thứ tự xen kẽ có thể làm mất cập nhật. **Race condition** là lỗi mà kết quả phụ thuộc vào thứ tự chạy khó dự đoán. `Lock` bảo vệ một đoạn cập nhật cần đi liền nhau; khóa quá rộng lại khiến các thread chờ nhau. `ThreadPoolExecutor` là một API chuẩn để giao function cho một nhóm worker threads, thường hợp với I/O có API blocking.

**Process** có không gian memory riêng. Một process không thể trực tiếp sửa cùng Python object trong memory của process khác như hai thread trong cùng process. `ProcessPoolExecutor` giúp phân phối phép tính sang nhiều process để dùng nhiều CPU cores, nhưng phải tạo worker và chuyển argument/result qua ranh giới process. Data cần serialize được theo quy tắc của `multiprocessing`; object chứa file handle hoặc kết nối mở thường không thể gửi như một integer hay string. Code tạo process nên chạy từ script có main guard, nhất là trên nền tảng tạo process bằng cách nhập lại module. Đừng lấy việc một ví dụ chạy trong REPL làm bằng chứng rằng thiết kế process đã đúng.

**`asyncio`** điều phối các **coroutine** trong một **event loop**. Một coroutine chỉ nhường lượt khi đi tới `await` thích hợp; event loop có thể cho task khác chạy trong lúc thao tác I/O đang chờ. Các coroutine trong cùng event loop có thể chia sẻ object, nên vẫn phải suy nghĩ về state bị đổi giữa các điểm `await`. Một lời gọi blocking nằm trong coroutine sẽ giữ event loop lại. Bài kế tiếp sẽ đọc kỹ cú pháp `async def` và `await`.

| Câu hỏi | Thread | Process | `asyncio` |
| --- | --- | --- | --- |
| Memory giữa các worker | Chung trong một process | Riêng theo process | Thường chung trong event loop |
| Điểm chuyển lượt | Hệ điều hành điều phối | Hệ điều hành điều phối process | Coroutine nhường tại `await` |
| Điểm xuất phát phù hợp | I/O với API blocking | Tính toán cần nhiều cores | I/O với API async thật |
| Chi phí cần tính | Đồng bộ shared state | Tạo worker, serialize, chuyển data | API async và code không blocking |

Trong bản CPython thông thường, **GIL** hạn chế mức tăng tốc của nhiều thread khi cùng chạy code Python thuần dùng CPU. Nó không có nghĩa thread vô ích: khi một thread chờ I/O, thread khác vẫn có thể tiến triển. CPython cũng có cấu hình free-threaded riêng, vì vậy hãy nói rõ phiên bản và cấu hình khi bàn hiệu năng. Chọn process cho CPU-bound là một điểm xuất phát để đo, không phải lời hứa mọi phép tính đều nhanh hơn.

## Lần theo một quyết định, đừng học thuộc tên tool

Giả sử có ba công việc: gọi một thư viện HTTP chỉ cung cấp function blocking; nén một khối dữ liệu lớn bằng code Python thuần; và gọi một client có API async. Công việc thứ nhất dành nhiều thời gian chờ nhưng không có `await`, nên thread pool là lựa chọn đầu tiên để thử. Công việc thứ hai muốn dùng nhiều cores, nên process pool đáng cân nhắc sau khi tính chi phí chuyển dữ liệu. Công việc thứ ba có điểm chờ async rõ ràng, nên `asyncio` có thể điều phối nhiều lời gọi mà không cần một thread cho mỗi lời gọi.

Ta có thể ghi lại *đặc điểm* của công việc trước khi chọn mô hình. Đoạn code sau không tạo worker; nó chỉ buộc người đọc tách thời gian chờ và thời gian tính:

```python
def bottleneck(cpu_ms, wait_ms):
    if cpu_ms > wait_ms:
        return "compute"
    return "waiting"

print(bottleneck(80, 10))
print(bottleneck(5, 120))
```

```text
compute
waiting
```

Đây là hai hồ sơ giả định, không phải phép đo hiệu năng. Thay `80, 10` bằng `20, 30` thì kết quả là `waiting`; thay bằng `30, 20` thì là `compute`. Chỉ đổi một yếu tố đã đổi câu hỏi cần giải quyết. Bài tập ở cuối sẽ yêu cầu bạn chọn mô hình từ workload và loại API; trước khi viết nhánh `if`, hãy giải thích từng cặp input bằng lời như trên.

## Ba lỗi dễ mắc khi thêm concurrency

**Lỗi 1: cập nhật shared state như thể hai bước là một.** Ta mô phỏng một cách xen kẽ có thể xảy ra: hai worker cùng đọc `count` trước khi worker nào ghi lại. Không có thread thật trong ví dụ này, nên output luôn xác định; nó chỉ phơi bày logic của một lần lost update.

```python
count = 0
first_seen = count
second_seen = count
count = first_seen + 1
count = second_seen + 1
print(count)
```

```text
1
```

Ta muốn hai lần tăng thành `2`, nhưng lần ghi thứ hai đè value do lần đầu tạo ra. Khi dùng thread thật, bảo vệ toàn bộ thao tác đọc–sửa–ghi bằng `Lock`, hoặc tránh shared mutable counter bằng cách để mỗi worker trả kết quả rồi gộp ở một nơi. Với dữ liệu tuần tự, bản sửa đơn giản là lấy value mới ở mỗi bước:

```python
count = 0
count = count + 1
count = count + 1
print(count)
```

```text
2
```

**Lỗi 2: in theo thứ tự hoàn thành và tưởng đó là thứ tự input.** Worker chạy xong trước có thể không phải worker được gửi trước. Danh sách `completed` ở đây mô phỏng các kết quả đã về theo thứ tự C, A, B:

```python
completed = [(2, "C"), (0, "A"), (1, "B")]
print(" ".join(value for _, value in completed))
```

```text
C A B
```

Nếu hợp đồng đầu ra yêu cầu thứ tự input, giữ index từ lúc giao việc và sắp kết quả theo index trước khi in:

```python
completed = [(2, "C"), (0, "A"), (1, "B")]
ordered = sorted(completed, key=lambda pair: pair[0])
print(" ".join(value for _, value in ordered))
```

```text
A B C
```

**Lỗi 3: viết `async def` nhưng gọi operation blocking.** Trong ví dụ đọc trước cho bài sau, `time.sleep()` không có điểm `await`. Task `slow` giữ event loop tới khi xong, rồi `quick` mới được chạy. Khoảng chờ ngắn ở đây chỉ để thấy thứ tự, không dùng để đo tốc độ:

```python
import asyncio
import time

async def slow():
    print("slow start")
    time.sleep(0.01)
    print("slow end")

async def quick():
    print("quick")

async def main():
    first = asyncio.create_task(slow())
    second = asyncio.create_task(quick())
    await first
    await second

asyncio.run(main())
```

```text
slow start
slow end
quick
```

Đổi sang operation chờ bất đồng bộ cho phép `slow` nhường lượt. Trong ứng dụng thật, API blocking cần được thay bằng API async hoặc đưa sang worker thích hợp; chỉ thêm `async` vào tên không đủ:

```python
import asyncio

async def slow():
    print("slow start")
    await asyncio.sleep(0)
    print("slow end")

async def quick():
    print("quick")

async def main():
    first = asyncio.create_task(slow())
    second = asyncio.create_task(quick())
    await first
    await second

asyncio.run(main())
```

```text
slow start
quick
slow end
```

## Biên của các quy tắc chọn mô hình

Một API blocking có thể tự dùng native code và giải phóng GIL; một phép tính rất nhỏ có thể không đáng chuyển qua process. Một API async vẫn có thể chứa đoạn CPU dài giữa hai `await`; đoạn ấy sẽ chặn event loop. Dữ liệu gửi qua process càng lớn, chi phí copy/serialize càng rõ. Với thread, lock giải quyết một race cụ thể nhưng không sửa được thiết kế có nhiều nơi cùng mutate state mà không có quy tắc sở hữu. Không mô hình nào tự đảm bảo timeout, thứ tự output hoặc cách hủy việc; những thứ đó là hợp đồng bạn phải thiết kế.

Trên website này, bài thực hành chỉ phân loại mô hình bằng một function thuần. Nó không tạo thread hay process trong sandbox. Khi học các API thật ở môi trường riêng, hãy kiểm tra quyền truy cập tài nguyên, điểm dừng và cách thu kết quả trước khi đo hiệu năng. Điều này đặc biệt quan trọng với network hay file, nơi kết quả có thể phụ thuộc hệ thống bên ngoài.

## Ba công việc giống nhau ở đầu ra nhưng khác cách chạy phù hợp

Tải nhiều trang bằng một thư viện chỉ có API blocking có thể dùng thread để chồng thời gian chờ. Một thư viện network có API async có thể phối hợp nhiều tác vụ bằng asyncio. Một phép tính Python nặng trên các phần dữ liệu độc lập có thể phù hợp với process để chạy trên nhiều lõi trong CPython 3.12 thông thường.

Timeline minh họa riêng trường hợp chờ I/O. Dùng nó để phân biệt concurrency với việc chạy phép tính đồng thời trên nhiều lõi.

![Concurrency có thể chồng thời gian chờ; không tự làm phép tính CPU chạy song song.](/images/lessons/python-async-timeline.svg)

Hai task có thể cùng đang đợi dịch vụ nhưng không cần hai đoạn Python cùng chạy tại một thời điểm. Nếu công việc chủ yếu tính CPU, các thanh chờ trong hình không còn mô tả đúng nút thắt; lúc ấy phải đánh giá thread, process, thư viện cụ thể và chi phí truyền dữ liệu.

### Nhiều worker cũng có chi phí

Process cần khởi động và trao đổi dữ liệu; gửi một dataset lớn cho từng task có thể tốn hơn phép tính. Thread dùng chung bộ nhớ nên tránh được một số chi phí sao chép nhưng phải xét state và đồng bộ. asyncio cần các operation nhường quyền phù hợp; một blocking call trong event loop có thể giữ mọi task khác.

GIL không có nghĩa mọi thư viện CPU đều không hưởng lợi từ thread. Một số extension giải phóng GIL khi tính toán. Hãy xem implementation và đo trên công việc thực tế thay vì áp dụng một kết luận cho mọi code có chữ CPU.

### Đo cùng một khối lượng công việc

So sánh phiên bản tuần tự và concurrent với cùng input, cùng yêu cầu đầu ra và cùng chính sách lỗi. Kiểm tra giới hạn dịch vụ bên ngoài, bộ nhớ và số request đang mở, không chỉ thời gian chạy một lần. Tăng concurrency quá mức có thể làm timeout, tranh chấp tài nguyên hoặc bị giới hạn tốc độ.

Thiết kế đầu tiên nên đúng và có giới hạn rõ; tối ưu tiếp theo phải dựa trên việc phần lớn thời gian thực sự đang nằm ở đâu.

## Ghi nhớ

- Nhìn thời gian chờ và thời gian tính trước khi chọn concurrency model.
- Thread chia sẻ memory trong process; shared mutable state cần quy tắc cập nhật.
- Process tách memory và có thể dùng nhiều cores, nhưng trả giá cho việc chuyển data.
- `asyncio` cần API async và điểm `await`; operation blocking giữ event loop.
- Giữ index nếu output phải theo thứ tự input, bất kể worker xong lúc nào.

Bài sau đi từ bức tranh ba mô hình vào một coroutine cụ thể. Bạn sẽ thấy `async def` tạo gì, `await` làm gì và vì sao gọi một coroutine chưa phải chạy nó.

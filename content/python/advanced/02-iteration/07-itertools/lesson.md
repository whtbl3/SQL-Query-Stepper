---
schema_version: 1
title: "Nối, lấy một phần và chia lô với itertools"
description: "Kết hợp các nguồn và chia dữ liệu mà chỉ lấy mục khi cần."
id: python-advanced-itertools
order: 11
status: published
estimated_minutes: 33
time_breakdown:
  reading: 15
  practice: 13
  quiz: 5
prerequisites: ["python-advanced-generators"]
runtime_target: CPython 3.12
---

# Nối, lấy một phần và chia lô với itertools

## Điều bạn cần làm được

Bạn cần ghép các iterator theo cách tiêu thụ có chủ ý và phân biệt chia lô đầu vào với giới hạn concurrency của tác vụ.

## Làm việc với iterator mà không gom hết dữ liệu

`itertools` cung cấp những công cụ nhỏ để kết hợp iterables. Chúng thường tạo iterator mới, nên ta có thể ghép các bước xử lý mà chưa dựng một list chứa toàn bộ kết quả. Ba công cụ dễ đọc đầu tiên là `chain`, `islice` và `batched`.

`chain(a, b)` lần lượt đưa ra element từ `a`, rồi `b`. `islice(source, n)` chỉ lấy tối đa `n` element đầu. `batched(source, n)` gom các element liên tiếp thành tuple, mỗi tuple tối đa `n` element; lô cuối có thể ngắn hơn.

## Theo dõi một pipeline nhỏ

```python
from itertools import batched, chain, islice

codes = chain(["A", "B"], ["C", "D", "E"])
first_four = islice(codes, 4)
print(list(batched(first_four, 2)))
```

```text
[('A', 'B'), ('C', 'D')]
```

`chain` nhìn hai nguồn như một dãy. `islice` dừng sau bốn element, nên `batched` tạo hai lô. Nếu bỏ `islice`, lô cuối sẽ là `('E',)`.

## Mỗi bước chỉ kéo dữ liệu khi cần

Hãy đọc pipeline từ nơi kết quả được tiêu thụ ngược về nguồn. `list(...)` yêu cầu từng tuple từ `batched`; `batched` xin element từ `islice`; `islice` xin element từ `chain`; `chain` lần lượt đọc hai list. Không bước nào cần tạo list trung gian cho toàn bộ dãy. Đây là **pull model**: consumer kéo value qua các bước. Khi `islice` đủ bốn element, nó không hỏi thêm, nên `"E"` còn nằm trong `codes`. Lần `next(codes)` sau đó mới lấy `"E"`.

`islice` trên iterator không giống slicing của list. `values[:4]` tạo một list mới từ một sequence có index; `islice(values, 4)` trả iterator và chỉ tiêu thụ khi được duyệt. Nếu source không hỗ trợ index, `islice` vẫn hoạt động. Nhưng bạn không thể lấy lại những element đã bị bỏ qua hoặc đã tiêu thụ chỉ bằng cách gọi `islice` thêm lần nữa trên cùng cursor. Vị trí của nguồn là phần state phải theo dõi.

## Iterator đã đọc thì không quay lại

Các công cụ này thường tiêu thụ nguồn khi ta duyệt. Trong ví dụ, `codes` đã đi qua bốn element. Nếu tiếp tục gọi `next(codes)`, value còn lại là `"E"`. Điều này khác với việc tạo một list mới và duyệt lại từ đầu.

Khi ghép nhiều bước, hãy lần theo thứ tự: nguồn nào tạo value, bước nào lọc hoặc giới hạn, bước nào nhóm chúng. Việc chia lô không tự làm các tác vụ chạy đồng thời. Nó chỉ giới hạn số element được đưa vào một lượt xử lý; cách điều phối task sẽ được học trong phần concurrency.

## Batch là ranh giới số lượng

`batched(source, 2)` đưa ra tuple có tối đa hai element. Từ “tối đa” quan trọng: lô cuối có thể chỉ có một element. Nếu một API downstream yêu cầu đúng hai item mỗi lô, bạn phải quyết định xử lý phần dư: giữ lại, bỏ đi hay báo lỗi. `batched` trong Python 3.12 không tự kiểm tra tính đầy đủ của mọi lô. Bài này chạy trên CPython 3.12; nếu thử với Python cũ hơn, hãy kiểm tra version vì tool này được thêm gần đây.

Batching có thể giảm số lần gọi một operation nhận nhiều item, nhưng nó không tự tăng tốc công việc tính toán. Chia một triệu record thành các tuple không làm CPU chạy song song. Cũng không làm lỗi của một record biến mất. Nó chỉ tạo ranh giới rõ để bạn đưa một nhóm vào bước xử lý sau. Ở một pipeline thật, kích thước batch nên dựa vào giới hạn memory, giới hạn API, hoặc chi phí xử lý mỗi nhóm.

## Đặt giới hạn trước nguồn vô hạn

`chain` có thể nối một nguồn vô hạn với nguồn sau nó. Nếu nguồn đầu không bao giờ kết thúc, nguồn thứ hai sẽ không bao giờ được đọc. `islice` giúp giới hạn số value nhưng cũng có nghĩa những value sau giới hạn không xuất hiện trong kết quả. Khi viết pipeline, hãy xác định điều kiện dừng ở đâu. Nếu không có điều kiện ấy, `list(...)` trên một iterator vô hạn sẽ tiếp tục gom dữ liệu đến khi cạn tài nguyên.

Tự kiểm tra: sau ví dụ, `list(first_four)` là `[]` vì iterator giới hạn đã hết; `next(codes)` trả `"E"`; thêm một lần `next(codes, "done")` trả `"done"`. Mỗi bước tiêu thụ đúng một phần của nguồn, không tạo lại dãy ban đầu.
## Biến thể: lấy phần dư của nguồn

`islice` đọc đúng phần mà consumer yêu cầu, nên phần sau giới hạn vẫn nằm trong source iterator:

```python
from itertools import chain, islice

source = chain(["A", "B"], ["C", "D"])
print(list(islice(source, 3)))
print(list(source))
```

```text
['A', 'B', 'C']
['D']
```

`list(islice(...))` kéo ba value qua `chain`. `list(source)` tiếp tục từ cursor hiện tại, không tạo lại `chain`. Nếu nguồn là list, việc duyệt list mới có thể bắt đầu lại; iterator đã tiêu thụ thì không.

## Ba lỗi khi dựng pipeline

**Chia batch với kích thước zero.** Không thể lấy một nhóm gồm tối đa zero element mà vẫn tiến qua nguồn:

```python
from itertools import batched

print(list(batched(["A", "B"], 0)))
```

```text
ValueError: n must be at least one
```

Sửa thành size dương, chẳng hạn `batched(values, 2)`. Validate size ở ranh giới nhận input để message gắn được với option hoặc field của chương trình.

**Duyệt lại cùng `islice`.** Nó là iterator một lượt:

```python
from itertools import islice

first_two = islice(["A", "B", "C"], 2)
print(list(first_two))
print(list(first_two))
```

```text
['A', 'B']
[]
```

Nếu cần duyệt lại, tạo `islice(...)` mới từ nguồn có thể duyệt lại hoặc giữ result list khi dữ liệu nhỏ. Gọi `list()` lần hai trên cùng iterator không rewind nó.

**Giả định batch cuối luôn đầy.** `batched` trả một tuple ngắn hơn khi số element không chia hết:

```python
from itertools import batched

for batch in batched(["A", "B", "C"], 2):
    print(batch, len(batch))
```

```text
('A', 'B') 2
('C',) 1
```

Nếu operation downstream đòi đúng hai element, hãy xử lý lô cuối riêng, báo lỗi hoặc có quy tắc bổ sung data. Đừng truy cập `batch[1]` mà không kiểm tra size.

## Trường hợp biên và giới hạn

`chain([], [])` cho nguồn rỗng; `islice(source, 0)` cũng không cho value. `batched([], 2)` không tạo batch. Với nguồn vô hạn, `islice(source, n)` là ranh giới hữu hạn trước khi `list()`; nếu `list()` trực tiếp trên nguồn vô hạn, chương trình không tới điểm dừng và memory tăng. `chain` đọc nguồn đầu cho tới khi hết rồi mới sang nguồn sau; nếu nguồn đầu vô hạn, nguồn sau không được chạm tới. `batched` giới hạn số record trong một nhóm nhưng không tự tạo concurrency hay tự xử lý lỗi record.

Khi một pipeline có nhiều lớp iterator, hãy ghi chú rõ bước nào đang tiêu thụ source. Nếu một đồng nghiệp dùng lại cùng source ở nơi khác, kết quả sẽ phụ thuộc vào phần đã bị lấy trước đó. Truyền một factory tạo iterator mới khi mỗi consumer cần lượt duyệt độc lập sẽ làm contract rõ hơn.

## Chia lô có một lô cuối chưa đầy

```python
from itertools import batched, islice

source = iter(range(7))
print(list(islice(source, 2)))
print(list(batched(source, 3)))
```

Trong Python 3.12, output là `[0, 1]` rồi `[(2, 3, 4), (5, 6)]`. islice đã tiêu thụ hai phần tử; batched tiếp tục từ vị trí hiện tại. Lô cuối có hai phần tử vẫn được trả về.

### Batch size không tự điều phối công việc

batched chỉ nhóm các value. Nó không chạy thread, không tạo task và không giới hạn số request đang thực thi nếu bạn lấy mọi lô rồi tạo task cho tất cả cùng lúc. Giới hạn concurrency phải được thiết kế ở nơi lên lịch và chờ công việc.

islice bỏ qua các vị trí bằng cách tiêu thụ nguồn, không nhảy miễn phí trên mọi loại iterator. Với nguồn tốn chi phí để sinh từng phần tử, những phần bị bỏ qua vẫn có thể phải được tạo.

Khi dùng chain, hãy nhớ nguồn sau chỉ được đọc khi nguồn trước cạn. Nếu nguồn đầu vô hạn, nguồn sau không bao giờ được tiêu thụ. Những công cụ này tạo cách ghép luồng rõ ràng, nhưng bạn vẫn phải hiểu vị trí, độ dài và khả năng kết thúc của từng nguồn.

## Tóm tắt

- `chain` đưa value từ các nguồn theo thứ tự nguồn.
- `islice` giới hạn số value được kéo từ iterator mà không tạo list trước.
- `batched` tạo tuple tối đa `n` element; lô cuối có thể ngắn.
- Các iterator đã tiêu thụ không tự quay lại đầu.
- Đặt ranh giới hữu hạn trước `list()` với nguồn có thể vô hạn.

Bài tiếp theo chuyển từ iterator sang tài nguyên: context manager giúp giới hạn thời gian một resource được giữ.

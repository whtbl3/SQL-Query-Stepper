---
schema_version: 1
title: "Observer và State"
description: "Phân biệt thông báo thay đổi với chuyển hành vi theo trạng thái."
id: python-advanced-observer-state
order: 18
status: published
estimated_minutes: 35
time_breakdown:
  reading: 15
  practice: 15
  quiz: 5
prerequisites: ["python-advanced-strategy-command"]
runtime_target: CPython 3.12
---

# Observer và State

## Điều bạn cần làm được

Bạn cần thiết kế quy tắc phát sự kiện và chuyển trạng thái rõ ràng, gồm hành vi khi observer lỗi hoặc yêu cầu chuyển trạng thái không hợp lệ.

## Một event, nhiều nơi quan tâm

Khi một object đổi dữ liệu, những object khác có thể cần được báo. Nếu object nguồn tự gọi đích danh từng nơi nhận, nó phải biết quá nhiều class khác. **Observer** đưa vào một danh sách listener: nơi quan tâm đăng ký trước, rồi object nguồn thông báo khi event xảy ra.

```python
class EventSource:
    def __init__(self):
        self.listeners = []

    def subscribe(self, listener):
        self.listeners.append(listener)

    def emit(self, text: str):
        for listener in self.listeners:
            listener(text)

source = EventSource()
source.subscribe(lambda text: print(f"seen: {text}"))
source.emit("ready")
```

```text
seen: ready
```

`EventSource` biết rằng mỗi listener có thể được gọi với text. Nó không cần biết listener sẽ in, lưu hay xử lý text theo cách khác. Trong hệ thống lớn hơn, cần nghĩ thêm lúc nào hủy đăng ký và điều gì xảy ra nếu listener báo lỗi.

## Observer cần một chính sách thông báo

Trong ví dụ, `subscribe` thêm listener vào list và `emit` gọi từng listener theo thứ tự đăng ký. Cách này đồng bộ: `emit` chỉ kết thúc sau khi mọi listener đã được gọi. Nếu một listener raise exception, loop dừng và các listener phía sau không nhận event. Đây là behavior thật của code, không phải quy luật bắt buộc của Observer. Một hệ thống có thể chọn bắt lỗi từng listener, gom lỗi, hoặc gửi event bất đồng bộ; lựa chọn nào cũng cần contract rõ để tránh mất thông báo âm thầm.

Listener có thể là function, closure hoặc callable object. Nguồn event chỉ biết cú pháp gọi với một text. Nhưng lúc danh sách listener thay đổi cũng cần suy nghĩ. Đăng ký cùng listener hai lần sẽ nhận hai lần thông báo. Nếu một listener hủy đăng ký ngay trong lúc `emit` đang duyệt list, thứ tự và số lần gọi có thể bất ngờ. Một implementation lớn hơn thường định nghĩa method `unsubscribe` và quyết định duyệt snapshot của listeners hay duyệt list đang thay đổi.

## State: cùng một lời gọi, hành vi khác nhau

**State** nói về hành vi của *chính object* khi trạng thái thay đổi. Một player ở trạng thái `Idle` phản ứng với `play()` khác một player đang `Playing`. Ta có thể đặt hành vi của từng trạng thái trong một object riêng.

```python
class Idle:
    def play(self, player):
        player.state = Playing()
        return "started"

class Playing:
    def play(self, player):
        return "already playing"

class Player:
    def __init__(self):
        self.state = Idle()

    def play(self):
        return self.state.play(self)

player = Player()
print(player.play())
print(player.play())
```

```text
started
already playing
```

Sau lần gọi đầu, `player.state` chuyển thành `Playing`. Lần gọi thứ hai vẫn là `player.play()`, nhưng method trên state object khác được dùng. Observer phát thông báo cho nơi khác; State đổi cách một object đáp lại lời gọi. Nếu chỉ có hai trạng thái và vài nhánh ngắn, một `if` có thể rõ hơn. Pattern hữu ích khi số trạng thái và quy tắc chuyển trạng thái bắt đầu làm một method khó đọc.

## State cần quy tắc chuyển rõ

Trong ví dụ `Player`, state ban đầu là `Idle`. `player.play()` ủy quyền cho `Idle.play`; method ấy thay `player.state` bằng `Playing` rồi trả `"started"`. Lần gọi tiếp theo ủy quyền cho `Playing.play` và trả `"already playing"` mà không đổi state. Hành vi khác nhau không đến từ việc `Player.play` có một chuỗi `if`, mà từ object hiện được giữ ở `state`.

Khi có thêm `pause`, `stop` và nhiều state, hãy lập bảng: mỗi event ở mỗi state tạo output nào và chuyển sang state nào. Bảng ấy giúp phát hiện transition chưa định nghĩa. Ví dụ, `pause` khi `Idle` nên báo lỗi, bỏ qua hay chuyển state? Pattern State chỉ cho chỗ đặt behavior; nó không quyết định nghiệp vụ thay bạn. Tests nên đi qua cả một chuỗi transition, vì kết quả một lời gọi phụ thuộc lịch sử trước đó.

## Nhận ra hai câu hỏi khác nhau

Observer đặt câu hỏi “ai cần biết khi event xảy ra?”. State đặt câu hỏi “object này phản ứng thế nào ở trạng thái hiện tại?”. Một player có thể dùng cả hai: state object quyết định `play()`, rồi player phát event `"started"` cho listeners. Việc phối hợp không làm hai trách nhiệm nhập làm một. Nếu hệ thống nhỏ, một list callbacks hoặc một vài nhánh `if` có thể rõ hơn các class pattern; hãy tăng cấu trúc khi quy tắc và số người nhận thực sự làm code khó theo dõi.

Tự kiểm tra: sau hai lần `player.play()` trong ví dụ, state vẫn là `Playing` và lời gọi thứ ba vẫn trả `"already playing"`. `Playing.play` không có dòng chuyển state, nên trạng thái không tự quay về `Idle`.
## Ba lỗi cần đặt policy rõ

**Đăng ký cùng listener hai lần.** List giữ cả hai lần xuất hiện; một event gọi callback hai lần:

```python
class EventSource:
    def __init__(self):
        self.listeners = []

    def subscribe(self, listener):
        self.listeners.append(listener)

    def emit(self, text):
        for listener in self.listeners:
            listener(text)

source = EventSource()
def show(text):
    print(text)
source.subscribe(show)
source.subscribe(show)
source.emit("ready")
```

```text
ready
ready
```

Nếu mỗi listener chỉ được đăng ký một lần, `subscribe` cần kiểm tra trước khi thêm hoặc dùng cấu trúc giữ uniqueness. Nếu hai lần đăng ký có chủ ý, giữ list là hợp lệ; contract phải nói rõ.

**Một listener lỗi làm listener sau không nhận event.** Implementation đồng bộ dừng ngay khi exception thoát:

```python
def bad(text):
    raise ValueError("failed")

def good(text):
    print("received", text)

listeners = [bad, good]
try:
    for listener in listeners:
        listener("ready")
except ValueError as error:
    print(error)
```

```text
failed
```

Không có `received ready`: loop bị ngắt tại listener đầu. Nếu mọi listener phải được thử, bắt lỗi từng listener bên trong loop, ghi lại lỗi rồi tiếp tục. Nếu lỗi phải dừng toàn bộ event, behavior hiện tại có thể đúng. Không `except: pass` âm thầm làm mất thông tin.

**Không định nghĩa transition cho event ở state hiện tại.** Giao việc cho state object thiếu method sẽ báo lỗi:

```python
class Idle:
    def play(self, player):
        player.state = Playing()

class Playing:
    pass

class Player:
    def __init__(self):
        self.state = Idle()

    def play(self):
        self.state.play(self)

player = Player()
player.play()
player.play()
```

```text
AttributeError: 'Playing' object has no attribute 'play'
```

Sửa bằng method `Playing.play` trả lời rõ “already playing”, bỏ qua hay raise exception có tên. Bảng state × event giúp thấy ô nào chưa có rule trước khi người dùng chạm tới nó.

## Biến thể: tách notification khỏi transition

Một `Player` có thể đổi từ Idle sang Playing rồi phát event `"started"` cho listeners. State object quyết định transition; Observer phân phát thông báo sau khi transition thành công. Nếu phát trước rồi transition thất bại, listeners đã nghe một event không phản ánh state thật. Thứ tự ấy là một phần của contract. Với event có side effect như gửi thông báo bên ngoài, lỗi giữa hai bước còn cần cách ghi lại hoặc retry rõ ràng; hai pattern không tự tạo tính nguyên tử cho bạn.

## Trường hợp biên và giới hạn

Nguồn không listener vẫn emit bình thường nhưng không có callback nào chạy. Listener đăng ký trong lúc đang duyệt list có thể ảnh hưởng lượt emit hiện tại; một implementation ổn định có thể duyệt `tuple(self.listeners)` để dùng snapshot. State ban đầu phải được xác định khi tạo object. Với ít state và ít event, một `if` ngắn đôi khi rõ hơn nhiều class. Khi số transition tăng, viết bảng chuyển state trước, rồi test chuỗi gọi thay vì chỉ test mỗi method riêng lẻ.

## Một thông báo lỗi có được làm hỏng thao tác đã hoàn tất?

Giả sử đơn hàng đã được chuyển sang paid, sau đó hai observers cập nhật dashboard và gửi email. Nếu email lỗi, có đổi lại state thành unpaid không? Thường không thể suy ra như vậy: tiền có thể đã được thu. Observer notification và transaction nghiệp vụ cần một chính sách phối hợp rõ ràng.

Nếu gọi observers tuần tự, một observer raise có thể ngăn observers sau chạy. Nếu chủ động thu thập lỗi rồi tiếp tục, caller cần biết tác vụ chính thành công nhưng một số tác vụ phụ thất bại. Đừng để thứ tự đăng ký ngầm quyết định hành vi quan trọng.

### Chuyển trạng thái là một bảng quy tắc

Với order có draft, paid và cancelled, hãy liệt kê chuyển đổi được phép: draft→paid, draft→cancelled; việc paid→cancelled có thể cần refund thay vì chỉ đổi nhãn. Method pay nên kiểm tra state hiện tại trước khi ghi state mới.

Một chuỗi if ngắn có thể đủ cho hệ nhỏ. State pattern hữu ích khi mỗi state có nhiều hành vi riêng và các nhánh đang lan ra nhiều methods. Dù dùng cấu trúc nào, cần kiểm tra chuyển đổi hợp lệ, không hợp lệ và gọi lặp cùng sự kiện. Tên pattern không thay được một bảng chuyển trạng thái được domain chấp nhận.

## Tóm tắt

- Observer giữ listeners và phát event tới những nơi quan tâm.
- State chuyển behavior của chính object theo state hiện tại.
- Đăng ký trùng và lỗi listener cần policy thông báo rõ.
- Mọi cặp state × event cần một transition hoặc một cách từ chối được xác định.
- Hai pattern có thể phối hợp, nhưng thứ tự transition và notification phải được chọn.

Bạn đã đi hết khóa học từ data và function cơ bản tới object model, resource, iteration và concurrency. Khi làm project riêng, hãy bắt đầu bằng contract và các trường hợp biên, rồi chọn cấu trúc nhỏ nhất giữ được hành vi ấy.

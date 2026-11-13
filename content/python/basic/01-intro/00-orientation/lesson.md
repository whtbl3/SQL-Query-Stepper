---
schema_version: 1
title: "Làm quen với Python"
description: "Tìm hiểu người tạo ra Python, mục đích, ứng dụng và lộ trình học."
id: python-basic-orientation
order: 1
status: published
estimated_minutes: 18
time_breakdown:
  reading: 18
  practice: 0
  quiz: 0
prerequisites: []
runtime_target: CPython 3.12
---

# Làm quen với Python

Trước khi viết dòng mã đầu tiên, chúng ta hãy dành một chút thời gian để tìm hiểu ngôn ngữ mình sắp học.

Python đến từ đâu? Vì sao người ta tạo ra nó khi đã có những ngôn ngữ lập trình khác? Và sau khi học Python, bạn có thể dùng nó để làm những công việc gì?

Hiểu những điều này sẽ giúp bạn hình dung việc học sắp tới có ý nghĩa như thế nào, thay vì bắt đầu bằng một loạt câu lệnh phải ghi nhớ.

## Người tạo ra Python

Python được tạo ra bởi **Guido van Rossum**, một lập trình viên người Hà Lan. Ông bắt đầu phát triển ngôn ngữ này vào kỳ nghỉ Giáng sinh năm 1989, khi làm việc tại viện nghiên cứu CWI ở Hà Lan. Phiên bản công khai đầu tiên xuất hiện vào tháng 2 năm 1991.

Khi ấy, Guido cần một cách thuận tiện hơn để viết các chương trình phục vụ công việc trên hệ điều hành Amoeba. Ông từng làm việc với ngôn ngữ ABC và thích nhiều ý tưởng của nó, nhưng muốn xây dựng một ngôn ngữ linh hoạt hơn, có khả năng mở rộng và giao tiếp với hệ thống.

Python ra đời từ nhu cầu thực tế đó. [Lịch sử từ tài liệu Python](https://docs.python.org/3/faq/general.html#why-was-python-created-in-the-first-place).

Điều đáng chú ý ở câu chuyện này là người tạo ra Python cũng gặp một vấn đề rất quen thuộc trong lập trình. Có một công việc cần giải quyết, các công cụ hiện có chưa thuận tiện, và ông muốn tìm một cách làm tốt hơn.

Bạn sẽ gặp lại quá trình ấy trong lúc học. Ban đầu, một chương trình vài dòng có thể đã đủ. Khi công việc phức tạp hơn, bạn sẽ cần cách tổ chức rõ ràng hơn. Những khái niệm chúng ta học sau này sẽ xuất hiện để đáp ứng từng nhu cầu như vậy.

## Học một ngôn ngữ lập trình là học điều gì?

Hãy nghĩ đến việc đổi tên các tệp ảnh trong máy tính.

Với vài tệp, bạn có thể mở thư mục, chọn từng tệp và đổi tên bằng tay. Nhưng nếu có vài nghìn tệp cần đặt tên theo ngày chụp, công việc ấy sẽ mất nhiều thời gian và dễ xảy ra nhầm lẫn.

Bạn biết mình muốn gì. Tuy nhiên, máy tính không tự hiểu câu “sắp xếp lại ảnh cho dễ tìm”. Nó cần những chỉ dẫn cụ thể hơn. Lấy ngày chụp ở đâu? Tên mới có dạng nào? Nếu hai ảnh có cùng tên thì xử lý ra sao?

**Lập trình là diễn đạt cách giải quyết công việc thành những chỉ dẫn mà máy tính có thể thực hiện.**

Python cung cấp ngôn ngữ để chúng ta viết những chỉ dẫn đó. Phần chỉ dẫn được viết ra gọi là **mã nguồn**.

```text
Công việc cần giải quyết
Đổi tên ảnh theo ngày chụp
            │
            ▼
Cách làm do bạn xác định
Đọc ngày chụp → tạo tên mới → đổi tên tệp
            │
            ▼
Mã nguồn Python
Diễn đạt cách làm theo quy tắc của Python
            │
            ▼
Máy tính thực hiện
Các tệp được đổi tên theo chỉ dẫn
```

Vì vậy, học Python có hai phần đi cùng nhau. Bạn học cách sử dụng ngôn ngữ, đồng thời tập mô tả công việc rõ ràng đến mức máy tính có thể làm theo.

Bạn không cần biết cách xử lý hàng nghìn tệp ngay lúc này. Chúng ta sẽ bắt đầu từ những việc nhỏ hơn, rồi từng bước kết hợp chúng.

## Python có thể dùng vào những việc gì?

Python là ngôn ngữ lập trình đa mục đích. Bạn có thể dùng nó cho nhiều loại công việc, từ xử lý tệp, xây dựng ứng dụng web đến tính toán khoa học. Ngôn ngữ này có thư viện tiêu chuẩn đi kèm và nhiều thư viện do cộng đồng phát triển. Python cũng được phát hành dưới giấy phép mã nguồn mở, cho phép sử dụng cả trong hoạt động thương mại. [Giới thiệu từ Python.org](https://www.python.org/about/).

Để dễ hình dung, chúng ta hãy nhìn vào một vài tình huống cụ thể.

**Tự động hóa công việc lặp lại.** Giả sử cuối mỗi tuần bạn nhận được nhiều tệp báo cáo. Bạn phải mở từng tệp, lấy một số thông tin rồi ghép thành báo cáo chung. Một chương trình Python có thể thực hiện chuỗi thao tác này theo quy tắc bạn đặt ra. Khi tuần sau có dữ liệu mới, bạn chạy lại chương trình.

**Xử lý và phân tích dữ liệu.** Khi có danh sách giao dịch, bạn có thể cần tìm những dòng thiếu thông tin, tính tổng theo tháng hoặc so sánh doanh thu giữa các nhóm sản phẩm. Python có thể giúp xử lý dữ liệu để trả lời các câu hỏi ấy.

**Xây dựng phần xử lý phía máy chủ của website.** Khi người dùng gửi biểu mẫu đăng ký, hệ thống cần kiểm tra thông tin, lưu dữ liệu và trả lại kết quả. Python có thể được dùng để viết phần xử lý đó.

**Làm việc với các công cụ học máy và trí tuệ nhân tạo.** Python thường xuất hiện trong việc chuẩn bị dữ liệu, sử dụng mô hình và xây dựng chương trình quanh mô hình. Tuy nhiên, biết Python mới là một phần của công việc. Bạn còn cần kiến thức phù hợp với bài toán đang giải quyết.

Bạn chưa cần chọn một hướng chuyên sâu ngay từ đầu. Những hướng này cùng sử dụng nền tảng của ngôn ngữ. Trước hết, chúng ta sẽ học cách viết chương trình Python rõ ràng và hiểu chương trình của mình đang làm gì.

## Vì sao mã Python thường dễ đọc?

Khi viết chương trình, người đọc mã không chỉ có máy tính. Đó còn là đồng nghiệp, người bảo trì chương trình và chính bạn khi quay lại sau vài tuần.

Vì thế, cách trình bày có ảnh hưởng trực tiếp đến việc hiểu và sửa chương trình. Hãy nhìn một dòng Python rất nhỏ.

```python
print("Xin chào!")
```

```text
Xin chào!
```

Ở đây, `print` yêu cầu hiển thị thông tin. Phần nằm trong dấu nháy là nội dung chúng ta muốn hiển thị.

Bạn chưa cần học thuộc cách viết. Hãy để ý rằng một yêu cầu đơn giản có thể được diễn đạt bằng một dòng tương đối ngắn và dễ nhận ra mục đích.

Khi chương trình lớn hơn, chúng ta còn phải thể hiện câu lệnh nào thuộc cùng một nhóm. Python sử dụng độ thụt đầu dòng cho việc này. Bạn sẽ học kỹ khi đến chủ đề điều kiện và vòng lặp.

Dễ đọc không có nghĩa là viết thế nào máy cũng hiểu. Python vẫn có quy tắc chính xác. Một dấu nháy bị thiếu hoặc một dòng đặt sai vị trí có thể làm chương trình không chạy được. Trong quá trình học, chúng ta sẽ tìm hiểu từng quy tắc ngay tại nơi cần dùng đến nó.

## Python và phần mềm chạy Python có phải cùng một thứ?

Khi nói “tôi đang học Python”, chúng ta thường muốn nói đến việc học ngôn ngữ, gồm cách viết câu lệnh và ý nghĩa của chúng.

Nhưng văn bản bạn viết trong một tệp chưa thể tự thực hiện công việc. Máy tính cần một phần mềm đọc và thực thi mã Python.

Một phần mềm như vậy là **CPython**, bản triển khai Python được dùng phổ biến và cũng là bản chúng ta sử dụng trong khóa học. Tên gọi này phản ánh việc phần lõi của nó được viết bằng ngôn ngữ C. Bạn không cần học C để sử dụng Python. [Thuật ngữ CPython](https://docs.python.org/3.12/glossary.html#term-CPython).

```text
Bạn viết mã theo quy tắc của Python
                  │
                  ▼
CPython xử lý và thực thi mã
                  │
                  ▼
Chương trình thực hiện công việc
Hiển thị thông tin, tính toán, đọc tệp...
```

Sơ đồ này chỉ giúp phân biệt vai trò. Bên trong bước xử lý còn có những công đoạn khác. Khi học cách chạy chương trình, chúng ta sẽ xem chúng diễn ra thế nào.

Ở đây, bạn chỉ cần phân biệt được **ngôn ngữ dùng để viết chương trình** và **phần mềm dùng để chạy chương trình đó**.

## Bạn sẽ gặp khái niệm “hướng đối tượng”

Trong phần giới thiệu Python, bạn thường thấy mô tả đây là ngôn ngữ hỗ trợ lập trình hướng đối tượng. Python đồng thời hỗ trợ những cách tổ chức chương trình khác, nên bạn có thể bắt đầu bằng các câu lệnh đơn giản rồi học cách tổ chức phức tạp hơn khi cần. [Đặc điểm ngôn ngữ](https://docs.python.org/3/faq/general.html#what-is-python).

Chẳng hạn, khi chương trình quản lý nhiều tài khoản, mỗi tài khoản có thông tin riêng và những thao tác được phép thực hiện. Hướng đối tượng cung cấp một cách tổ chức các thông tin và thao tác liên quan thành những đơn vị rõ ràng.

Chúng ta sẽ dành một chủ đề riêng để học cách làm đó. Bạn chưa phải tạo lớp hay thiết kế đối tượng ngay trong bài đầu tiên.

Trước phần ấy, bạn sẽ làm quen với cách Python biểu diễn dữ liệu. Trong mô hình dữ liệu của Python, mỗi đối tượng có **giá trị**, **kiểu** và **định danh**. Chúng lần lượt giúp trả lời ba câu hỏi “dữ liệu mang nội dung gì”, “đây là loại dữ liệu nào” và “chúng ta đang nói đến đối tượng nào”. [Mô hình dữ liệu Python](https://docs.python.org/3.12/reference/datamodel.html#objects-values-and-types).

Đây mới là lời giới thiệu để bạn nhận ra các thuật ngữ khi gặp lại. Chúng sẽ được giải thích bằng ví dụ và sơ đồ trong bài học về dữ liệu và biến.

## Chúng ta sẽ học theo trình tự nào?

Ở phần **Basic**, bạn bắt đầu với dữ liệu, tên biến và cách chạy chương trình. Sau đó, chúng ta học điều kiện để chương trình lựa chọn cách xử lý, vòng lặp để thực hiện công việc nhiều lần, và hàm để gom những thao tác có cùng mục đích.

Ở phần **Intermediate**, vấn đề chuyển sang tổ chức chương trình. Khi mã dài hơn, bạn cần chia thành nhiều phần, đọc và ghi tệp, xử lý lỗi, kiểm tra kết quả và sử dụng hướng đối tượng.

Ở phần **Advanced**, chúng ta tìm hiểu sâu hơn những cơ chế của Python. Bạn sẽ học cách tạo và xử lý luồng dữ liệu bằng iterator, generator và `itertools`; quản lý tài nguyên; sử dụng decorator; rồi làm quen với lập trình bất đồng bộ bằng `asyncio`.

Bạn không cần nhớ những tên gọi này ngay. Chúng là bản đồ để biết mình sẽ đi đâu. Mỗi chủ đề sẽ bắt đầu từ một nhu cầu cụ thể, rồi mới giới thiệu công cụ để giải quyết.

## Trước khi sang bài tiếp theo

Python bắt đầu từ nhu cầu viết chương trình thuận tiện hơn của Guido van Rossum. Với bạn, điểm bắt đầu cũng có thể rất nhỏ, như xử lý một phép tính, kiểm tra một thông tin hay tự động hóa một thao tác quen thuộc.

Từ bài tiếp theo, chúng ta sẽ chuyển từ tìm hiểu ngôn ngữ sang sử dụng nó. Trước hết, bạn sẽ thấy cách chương trình giữ lại một giá trị bằng tên để dùng tiếp. Sau đó, chúng ta đưa các dòng mã vào tệp, chạy bằng CPython và đọc kết quả.


## Tóm tắt phạm vi & ràng buộc dữ liệu

Phân tích này tuân thủ một bộ quy tắc nghiêm ngặt nhằm đảm bảo tính khách quan và độ chính xác của dữ liệu đầu vào. Phạm vi và các ràng buộc chính được định nghĩa như sau:

*   **Ràng buộc về nguồn câu hỏi**: Phân tích chỉ sử dụng các câu hỏi phỏng vấn được ứng viên **báo cáo trực tiếp và công khai** trên các nền tảng như LeetCode Discuss, Glassdoor, blog kỹ thuật, và các bài tổng hợp kinh nghiệm. Tuyệt đối không tự tạo câu hỏi, suy diễn từ mô tả công việc (Job Description), hay sử dụng các danh sách câu hỏi chung chung không có nguồn gốc xác thực từ một trải nghiệm phỏng vấn cụ thể [citation: 1] [citation: 12].

*   **Yêu cầu về tính nguyên văn**: Ưu tiên hàng đầu được dành cho các nguồn cung cấp **nguyên văn (verbatim) đề bài hoặc mô tả chi tiết prompt** của câu hỏi (ví dụ: bài toán SQL, yêu cầu thiết kế hệ thống, đề bài coding).
    *   **Xử lý trường hợp không nguyên văn**: Trong trường hợp nguồn chỉ mô tả dạng câu hỏi (ví dụ: "một bài SQL dùng window function để tính toán chỉ số" hoặc "một câu LeetCode medium về đồ thị"), dữ liệu sẽ được ghi nhận là "mô tả" thay vì "nguyên văn". Cách tiếp cận này giúp duy trì tính xác thực, tránh suy diễn nội dung câu hỏi nhưng vẫn nắm bắt được chủ đề và kỹ năng được kiểm tra [citation: 28] [citation: 48].

*   **Phạm vi thời gian**: Dữ liệu được giới hạn trong khoảng thời gian **2-3 năm gần đây (ước tính từ 2023 đến 2026)**, dựa trên ngày đăng của các bài chia sẻ kinh nghiệm, nhằm phản ánh xu hướng tuyển dụng hiện tại của các công ty quốc tế [citation: 14] [citation: 18] [citation: 36].

*   **Phân loại nguồn**: Mỗi câu hỏi được thu thập sẽ được phân loại rõ ràng là "câu hỏi ứng viên gặp thực tế", dựa trên các bài đăng chia sẻ kinh nghiệm phỏng vấn đã diễn ra.

Những ràng buộc này đảm bảo rằng toàn bộ phân tích và các kết luận rút ra trong báo cáo này được xây dựng trên một nền tảng dữ liệu xác thực, đáng tin cậy và phản ánh đúng thực tế các vòng phỏng vấn Kỹ sư Dữ liệu tại các công ty công nghệ.
## Nguồn đã thu thập được (có liên quan Data Engineer) và khoảng trống

Quá trình thu thập dữ liệu đã xác định được một loạt nguồn công khai chứa thông tin về câu hỏi phỏng vấn vị trí Kỹ sư Dữ liệu. Tuy nhiên, chất lượng và mức độ chi tiết của dữ liệu có sự khác biệt đáng kể giữa các nền tảng, chủ yếu tập trung vào LeetCode Discuss và Glassdoor, trong khi các nguồn khác như Blind và blog công ty lại cho thấy những khoảng trống dữ liệu rõ rệt.

### LeetCode Discuss: Nguồn dữ liệu chi tiết nhất

LeetCode Discuss nổi lên là nguồn cung cấp dữ liệu phong phú và đáng tin cậy nhất, đáp ứng tốt tiêu chí tìm kiếm "câu hỏi nguyên văn do ứng viên báo cáo". Các bài đăng "Interview Experience" trên nền tảng này thường có cấu trúc chi tiết, mô tả cụ thể từng vòng phỏng vấn.

*   **Mô tả chi tiết theo vòng**: Ứng viên thường chia sẻ kinh nghiệm theo từng vòng (Online Assessment, Phone Screen, On-site), giúp bóc tách rõ ràng các loại câu hỏi. Ví dụ, một bài đăng về kinh nghiệm phỏng vấn tại Amazon đã phân tách rõ các câu hỏi SQL, Data Warehousing và Coding cho vòng phone screen [citation: 30].
*   **Cung cấp "Prompt" gần như nguyên văn**: Nhiều bài đăng trích dẫn lại đề bài SQL hoặc mô tả rất chi tiết bài toán coding. Một ứng viên tại NielsenIQ đã mô tả câu hỏi SQL yêu cầu "tìm chuyến đi dài nhất cho mỗi phương tiện" và "so sánh khoảng cách chuyến đi với chuyến đi trước đó" sử dụng window functions [citation: 38]. Tương tự, một bài đăng khác về Airbnb mô tả các câu hỏi SQL xoay quanh "tính toán các chỉ số cho một khu nghỉ dưỡng" như tỷ lệ hủy phòng trong 3 tháng hoặc mùa cao điểm nhất [citation: 49].
*   **Liên kết đến bài toán LeetCode cụ thể**: Trong một số trường hợp, ứng viên trực tiếp chỉ ra mã số của bài toán LeetCode đã gặp, ví dụ như "Next Greater Element I" và "Binary Tree Maximum Path Sum" trong một cuộc phỏng vấn tại NielsenIQ [citation: 41], cung cấp nguồn tham khảo chính xác tuyệt đối.

Các URL tiêu biểu từ LeetCode Discuss đã được thu thập bao gồm kinh nghiệm phỏng vấn tại Amazon, Microsoft, NielsenIQ, Booking.com, và LinkedIn, với các bài đăng có mốc thời gian rõ ràng trong giai đoạn 2024-2026 [citation: 26] [citation: 36] [citation: 38] [citation: 48] [citation: 53].

### Glassdoor: Nguồn dữ liệu tổng hợp và khái quát

Glassdoor cung cấp một cái nhìn tổng quan hơn về các chủ đề phỏng vấn tại từng công ty, nhưng lại thiếu đi tính chi tiết và nguyên văn so với LeetCode.

*   **Dữ liệu dạng mô tả chủ đề**: Thay vì cung cấp prompt cụ thể, các báo cáo trên Glassdoor thường tóm tắt các lĩnh vực được hỏi. Ví dụ, trang phỏng vấn của Google đề cập đến các câu hỏi thiết kế "end-to-end batch data pipeline" và "real-time analytics pipeline" mà không đi vào chi tiết đề bài [citation: 4] [citation: 25].
*   **Khó khăn trong việc trích xuất câu hỏi nguyên văn**: Nghiên cứu cho thấy việc trích xuất "explicit question text" từ các trang tổng hợp của Glassdoor là không khả thi. Dữ liệu trả về từ công cụ tìm kiếm chỉ là các mô tả chung, không chứa danh sách các câu hỏi cụ thể như "Question 1: ...", "Question 2: ..." [citation: 16].
*   **Giá trị tham khảo**: Mặc dù vậy, Glassdoor vẫn hữu ích trong việc xác định các kỹ năng và công nghệ cốt lõi được một công ty chú trọng. Ví dụ, trang của Amazon nhấn mạnh vào Data Modeling, ETL, SQL, Python và các nguyên tắc lãnh đạo (LPs) [citation: 3] [citation: 21].

Các URL chính được thu thập từ Glassdoor là các trang tổng hợp câu hỏi phỏng vấn Data Engineer cho các công ty lớn như Amazon, Google, Meta và Comcast [citation: 3] [citation: 4] [citation: 8] [citation: 5].

### Khoảng trống dữ liệu: Blind và Blog công ty

Một phát hiện quan trọng trong quá trình nghiên cứu là sự thiếu hụt dữ liệu đạt chuẩn từ hai nguồn tiềm năng là Blind và các blog kỹ thuật của công ty.

*   **Blind**: Mặc dù là nền tảng thảo luận phổ biến, các nỗ lực truy vấn có hệ thống trên Blind để tìm các câu hỏi phỏng vấn Data Engineer cụ thể đã không mang lại kết quả. Công cụ tìm kiếm trả về kết quả rỗng, cho thấy các bài đăng (nếu có) không được lập chỉ mục hoặc không chứa "explicit question text" theo yêu cầu [citation: 11]. Điều này tạo ra một khoảng trống lớn về dữ liệu từ một nguồn ẩn danh có giá trị.
*   **Blog kỹ thuật và bài viết tổng hợp**: Tương tự, các bài viết trên Medium, dev.to, hay blog của các công ty thường mang tính chất hướng dẫn, tổng hợp kiến thức hoặc danh sách các câu hỏi "mẫu" [citation: 81] [citation: 92]. Chúng hiếm khi là một báo cáo trực tiếp từ trải nghiệm phỏng vấn của một cá nhân cụ thể với đầy đủ ngữ cảnh (công ty, thời gian, đề bài). Do đó, các nguồn này không đáp ứng được ràng buộc cốt lõi là "câu hỏi được ứng viên báo cáo thực tế".

Tóm lại, bộ dữ liệu thu thập được chủ yếu dựa vào các chia sẻ chi tiết trên LeetCode Discuss, được bổ sung bởi cái nhìn tổng quan từ Glassdoor, trong khi đó dữ liệu từ Blind và các blog chuyên ngành hiện vẫn là một khoảng trống cần được tiếp tục khám phá bằng các phương pháp thu thập khác.
## Kết quả trích xuất câu hỏi (candidate-reported) & phân loại theo chủ đề

Dựa trên các nguồn dữ liệu đã được xác thực, các câu hỏi phỏng vấn vị trí Kỹ sư Dữ liệu do ứng viên báo cáo đã được trích xuất và phân loại theo từng chủ đề kỹ năng cốt lõi. Bảng tổng hợp dưới đây trình bày chi tiết các câu hỏi hoặc mô tả câu hỏi, kèm theo thông tin về công ty, nguồn, và các công nghệ liên quan, tuân thủ nghiêm ngặt tiêu chí chỉ sử dụng dữ liệu nguyên văn hoặc được mô tả chi tiết.

### SQL và Tối ưu hóa Truy vấn

SQL vẫn là kỹ năng được kiểm tra với tần suất cao nhất, bao trùm từ các truy vấn cơ bản đến các bài toán phân tích phức tạp và tối ưu hóa hiệu năng. Các câu hỏi thường xoay quanh window functions, CTEs, và các tình huống nghiệp vụ cụ thể.

| Công ty | Cấp độ / Vai trò | Câu hỏi / Mô tả Prompt | Kỹ năng & Công cụ | Nguồn |
| :--- | :--- | :--- | :--- | :--- |
| **Amazon** | Data Engineer Intern | Viết một câu lệnh SQL tương tự bài toán LeetCode 'Department Top Three Salaries'. Phân biệt `RANK()` và `DENSE_RANK()`. | SQL, Window Functions | [citation: 28] |
| **Amazon** | Data Engineer | Một bài toán live coding SQL về việc tìm số lượt đăng nhập liên tiếp của người dùng (consecutive user logins). | SQL, Window Functions, Date Functions | [citation: 26] |
| **Amazon** | Data Engineer | Tìm sản phẩm bán chạy nhất trong một năm nhất định từ bảng `Product` và `Orders`. | SQL, Joins, Aggregation | [citation: 30] |
| **NielsenIQ** | Data Engineer (2 YOE) | Từ bảng dữ liệu chuyến đi, viết truy vấn: 1) Tìm chuyến đi dài nhất của mỗi xe. 2) So sánh khoảng cách chuyến đi hiện tại với chuyến đi trước đó của cùng một xe. | SQL, Window Functions (`LAG`, `unbounded preceding`) | [citation: 38] |
| **Airbnb** | Senior Data Engineer | Viết SQL để tính các chỉ số cho khu nghỉ dưỡng: người đặt phòng lần đầu, trung bình hủy phòng 3 tháng, mùa bận rộn nhất. | SQL (Medium-Hard), Aggregation, Date Functions | [citation: 49] |
| **LinkedIn** | Senior Data Engineer | 2 câu hỏi SQL mức độ Medium trong bài thi OA, tập trung vào `rank` và `row_number`. | SQL, Window Functions | [citation: 53] |
| **Booking.com** | Senior Data Engineer | Một câu hỏi SQL trong HackerRank test được mô tả là có "các phép joins phức tạp" (tricky joins). | SQL, Joins | [citation: 48] |
| **Google** | Data Analyst/Engineer | Tính tổng các giá trị đo lường (measurement\_value) chẵn và lẻ riêng biệt trong một ngày, sử dụng `ROW_NUMBER()` để đánh số thứ tự. | SQL, Window Functions, Conditional Aggregation | [citation: 76] |

### Python, PySpark & Coding

Các câu hỏi coding không chỉ giới hạn ở thuật toán và cấu trúc dữ liệu (DSA) mà còn tập trung vào khả năng xử lý dữ liệu thực tế, đặc biệt là với PySpark và các thư viện Python phổ biến.

| Công ty | Cấp độ / Vai trò | Câu hỏi / Mô tả Prompt | Kỹ năng & Công cụ | Nguồn |
| :--- | :--- | :--- | :--- | :--- |
| **NielsenIQ** | Data Engineer (2 YOE) | Viết một UDF trong PySpark để phân loại các chuyến đi thành 'ngắn', 'trung bình', 'dài' dựa trên thời gian. | Python, PySpark, UDF | [citation: 38] |
| **Amazon** | Data Engineer Intern | Một câu hỏi LeetCode mức độ Easy (ví dụ: balanced parentheses) và một câu mức độ Medium về đồ thị (graph). | Python, Data Structures, Algorithms | [citation: 28] |
| **Airbnb** | Senior Data Engineer | Thiết kế một hệ thống gợi ý dựa trên danh sách mong muốn (wishlists) và mối quan hệ bạn bè của người dùng. | Python, Algorithms (Graph), System Logic | [citation: 49] |
| **LinkedIn** | Senior Data Engineer | Một phiên bản nâng cao của bài toán "merged intervals" và bài toán LeetCode "Valid Triangle Number". | Python, Algorithms (Sorting, Arrays) | [citation: 53] |
| **Microsoft** | Data Engineer | Một bài toán LeetCode "Longest Increasing Subsequence". | Python, Dynamic Programming | [citation: 36] |
| **Amazon** | Data Engineer | Các câu hỏi về sự khác biệt giữa các loại join trong Spark (Physical Joins, Hash Join, Broadcast Nested Loop Join). | Spark, PySpark, Performance Tuning | [citation: 26] |

### Data Modeling & Data Warehousing

Đây là mảng kiến thức phân loại Kỹ sư Dữ liệu so với các vai trò khác. Các câu hỏi đòi hỏi sự hiểu biết sâu sắc về các nguyên tắc thiết kế kho dữ liệu và các mô hình dữ liệu phổ biến.

| Công ty | Cấp độ / Vai trò | Câu hỏi / Mô tả Prompt | Kỹ năng & Công cụ | Nguồn |
| :--- | :--- | :--- | :--- | :--- |
| **Amazon** | Data Engineer II | Tại sao sử dụng mô hình chiều (dimensional model)? Ưu điểm của surrogate keys so với natural keys? So sánh Kimball và Inmon. | Data Modeling, Data Warehousing, Kimball, Inmon | [citation: 22] |
| **Google** | Data Engineer | Các câu hỏi tập trung vào mô hình sao (star schema), cách xử lý các chiều thay đổi chậm (SCDs), và tối ưu hóa bảng cho quy mô lớn. | Data Modeling, Star Schema, SCD | [citation: 25] |
| **Microsoft** | Data Engineer | Thiết kế schema cho một trang thương mại điện tử (sản phẩm, đơn hàng, khách hàng). | Data Modeling, Schema Design | [citation: 36] |
| **Airbnb** | Senior Data Engineer | Nếu phải xây dựng một kho dữ liệu (Data Warehouse) từ đầu, những yếu tố nào cần cân nhắc? | Data Modeling, Data Warehousing, System Design | [citation: 49] |
| **Morgan Stanley** | Data Engineer | Các khái niệm cơ bản để tạo Data Warehouse và Data Mart. Sự khác biệt giữa Star Schema và Snowflake Schema. | Data Modeling, Data Warehousing, Star Schema, Snowflake Schema | [citation: 61] |
| **Amazon** | Data Engineer | So sánh Data Warehouse, Data Lake, và Lakehouse. | Data Architecture, Data Warehousing, Data Lake | [citation: 26] |

### System Design & Data Pipelines

Các câu hỏi thiết kế hệ thống cho Kỹ sư Dữ liệu tập trung vào luồng di chuyển, xử lý và lưu trữ dữ liệu, nhấn mạnh vào độ tin cậy, khả năng mở rộng và chi phí.

| Công ty | Cấp độ / Vai trò | Câu hỏi / Mô tả Prompt | Kỹ năng & Công cụ | Nguồn |
| :--- | :--- | :--- | :--- | :--- |
| **Google** | Data Engineer | Thiết kế một data pipeline end-to-end để xử lý các sự kiện clickstream từ hàng triệu người dùng theo thời gian thực. | System Design, Streaming, Batch, Idempotency, Late-arriving data | [citation: 25] |
| **Booking.com** | Senior Data Engineer | Thiết kế một hệ thống lưu trữ dữ liệu khách sạn, hỗ trợ truy vấn cả batch và real-time. Yêu cầu thảo luận về công nghệ, deployment, và lựa chọn database. | System Design, Batch, Streaming, Cloud, Databases | [citation: 48] |
| **Microsoft** | Data Engineer | Thiết kế một data pipeline để nạp dữ liệu hàng ngày từ S3 vào Oracle DB một cách tăng dần (incrementally). | System Design, ETL, Cloud (S3), Databases (Oracle) | [citation: 36] |
| **LinkedIn** | Senior Data Engineer | Thiết kế một bộ lập lịch tác vụ phân tán (distributed task scheduler) với các điều kiện và ràng buộc cụ thể. | System Design, Distributed Systems, Task Scheduling (Airflow/Prefect concept) | [citation: 53] |
| **Microsoft** | Data Engineer | Câu hỏi thiết kế về đối chiếu và xác thực dữ liệu (data reconciliation & data validation). | System Design, Data Quality | [citation: 36] |
| **Amazon** | Data Engineer | So sánh kiến trúc batch truyền thống và kiến trúc nạp dữ liệu tăng dần dựa trên sự kiện (event-driven incremental ingestion). | System Design, ETL, Batch, Streaming, CDC | [citation: 26] |## Phân tích tần suất & gợi ý ưu tiên học tập

Dựa trên tập hợp các câu hỏi phỏng vấn thực tế đã được trích xuất, có thể nhận thấy một xu hướng rõ ràng về các kỹ năng và chủ đề được các công ty quốc tế ưu tiên kiểm tra. Phân tích này không dựa trên một cuộc khảo sát quy mô lớn, mà là tổng hợp định tính từ các nguồn dữ liệu chất lượng cao do ứng viên báo cáo. Do đó, "tần suất" ở đây phản ánh mức độ xuất hiện và tầm quan trọng của một chủ đề trong các vòng phỏng vấn được ghi nhận.

### Hạn chế của dữ liệu

Cần lưu ý rằng dữ liệu thu thập được, dù đã được xác thực, vẫn có những hạn chế. Các câu hỏi về **SQL** và **Coding** thường được mô tả chi tiết và nguyên văn hơn do tính chất khép kín của chúng, dẫn đến việc chúng có vẻ chiếm ưu thế về số lượng. Ngược lại, các câu hỏi **System Design** thường mang tính mở và được mô tả khái quát hơn (ví dụ: "thiết kế một pipeline xử lý clickstream") [citation: 25], khiến việc đếm tần suất tuyệt đối có thể không phản ánh đúng trọng số thực tế của chúng trong quá trình tuyển dụng.

### Phân cấp ưu tiên học tập

Dựa trên mức độ phổ biến và vai trò của từng chủ đề trong các vòng phỏng vấn đã được ghi nhận, một lộ trình học tập ưu tiên có thể được đề xuất theo ba cấp độ chính: Nền tảng không thể thiếu, Năng lực cốt lõi, và Kỹ năng chuyên sâu.

#### Cấp 1: Nền tảng không thể thiếu (The Foundation)

Đây là những kỹ năng xuất hiện ở hầu hết mọi quy trình phỏng vấn Kỹ sư Dữ liệu, thường được dùng làm vòng lọc đầu tiên hoặc chiếm một phần quan trọng trong các vòng kỹ thuật. Việc không nắm vững các kỹ năng này gần như chắc chắn sẽ dẫn đến thất bại.

1.  **SQL (Bao gồm Tối ưu hóa):**
    *   **Tần suất:** **Cao nhất**. SQL xuất hiện trong các bài kiểm tra online (OA), vòng sàng lọc qua điện thoại, và các vòng phỏng vấn kỹ thuật chuyên sâu [citation: 26] [citation: 53] [citation: 48].
    *   **Độ sâu:** Yêu cầu không chỉ dừng lại ở `JOIN`, `GROUP BY`, mà tập trung mạnh vào **window functions** (`RANK`, `DENSE_RANK`, `LAG`), **CTEs**, và các bài toán phân tích nghiệp vụ phức tạp như tìm chuỗi sự kiện liên tiếp, tính toán các chỉ số tăng trưởng, hay xử lý dữ liệu theo phiên (sessionization) [citation: 26] [citation: 38] [citation: 72]. Tối ưu hóa truy vấn cũng là một chủ đề được hỏi đến [citation: 26].
    *   **Gợi ý ưu tiên:** Nắm vững window functions là yêu cầu bắt buộc. Luyện tập các bài toán SQL trên LeetCode (Medium, Hard) và các nền tảng khác tập trung vào kịch bản phân tích dữ liệu thực tế [citation: 28] [citation: 49].

2.  **Data Modeling & Data Warehousing Concepts:**
    *   **Tần suất:** **Rất cao**. Đây là kỹ năng phân biệt rõ vai trò Kỹ sư Dữ liệu. Các câu hỏi về mô hình hóa dữ liệu là một "bộ lọc quan trọng" tại các công ty như Amazon và Google [citation: 21] [citation: 25].
    *   **Độ sâu:** Yêu cầu hiểu biết sâu sắc về **Star Schema vs. Snowflake Schema**, **Slowly Changing Dimensions (SCDs, đặc biệt là Type 2)**, ưu nhược điểm của surrogate keys, và các nguyên tắc thiết kế kho dữ liệu (Kimball vs. Inmon) [citation: 22] [citation: 61].
    *   **Gợi ý ưu tiên:** Đọc và hiểu các khái niệm cốt lõi từ sách của Kimball ("The Data Warehouse Toolkit"). Thực hành thiết kế schema cho các bài toán kinh doanh phổ biến như thương mại điện tử hoặc đặt phòng [citation: 36] [citation: 49].

#### Cấp 2: Năng lực cốt lõi (The Core Competencies)

Đây là những kỹ năng định hình nên công việc hàng ngày của một Kỹ sư Dữ liệu. Chúng thường được kiểm tra trong các vòng phỏng vấn kỹ thuật chính để đánh giá khả năng xây dựng và quản lý hệ thống dữ liệu của ứng viên.

3.  **System Design cho Data Pipelines:**
    *   **Tần suất:** **Cao**. Hầu hết các cuộc phỏng vấn cho vị trí từ mid-level trở lên đều có một vòng thiết kế hệ thống riêng [citation: 53] [citation: 48].
    *   **Độ sâu:** Tập trung vào thiết kế luồng dữ liệu end-to-end, phân biệt và lựa chọn giữa **batch vs. streaming**, xử lý các vấn đề như dữ liệu đến muộn (late-arriving data), tính toán trùng lặp (idempotency), và khả năng mở rộng của hệ thống [citation: 25] [citation: 26].
    *   **Gợi ý ưu tiên:** Luyện tập thiết kế các hệ thống phổ biến (ví dụ: pipeline cho clickstream, hệ thống gợi ý, pipeline nạp dữ liệu từ S3 vào warehouse). Chú trọng vào việc giải thích các lựa chọn công nghệ và trade-offs [citation: 48] [citation: 91].

4.  **Python & Big Data Frameworks (chủ yếu là Spark):**
    *   **Tần suất:** **Cao**. Các câu hỏi coding thường yêu cầu Python, và kiến thức về Spark là gần như bắt buộc [citation: 38] [citation: 26].
    *   **Độ sâu:** Python không chỉ là DSA (thuật toán & cấu trúc dữ liệu) mà còn là khả năng xử lý dữ liệu (data manipulation) [citation: 49]. Với Spark, các câu hỏi đi sâu vào kiến trúc, các loại join, cơ chế tối ưu hóa (performance tuning), và cách xử lý dữ liệu lớn [citation: 26] [citation: 36].
    *   **Gợi ý ưu tiên:** Ngoài việc luyện LeetCode (tập trung vào các bài về array, string, hashmap, graph cơ bản), cần thực hành viết các đoạn script PySpark để xử lý các bài toán ETL thực tế, chẳng hạn như viết UDF [citation: 38].

#### Cấp 3: Kỹ năng chuyên sâu & hỗ trợ (Specialized & Supporting Skills)

Các kỹ năng này có thể không xuất hiện trong mọi cuộc phỏng vấn nhưng lại là yếu tố quyết định để đánh giá mức độ kinh nghiệm và sự toàn diện của một ứng viên senior.

5.  **Cloud & Orchestration:**
    *   **Tần suất:** **Trung bình**. Các công nghệ này thường được lồng ghép trong các câu hỏi System Design thay vì có một vòng riêng [citation: 23] [citation: 36].
    *   **Độ sâu:** Yêu cầu hiểu biết về các dịch vụ cloud cốt lõi (ví dụ: AWS S3, Redshift, Glue) và các khái niệm về công cụ điều phối pipeline như Airflow (ví dụ: cách triển khai job song song/tuần tự) [citation: 38].
    *   **Gợi ý ưu tiên:** Nắm vững kiến trúc và mục đích sử dụng của các dịch vụ data phổ biến trên một nền tảng cloud (AWS được đề cập nhiều nhất). Hiểu các khái niệm cơ bản của Airflow như DAGs, Operators, và Sensors.

6.  **Data Quality & Validation:**
    *   **Tần suất:** **Trung bình đến Thấp**. Thường xuất hiện dưới dạng câu hỏi phụ trong vòng System Design hoặc thảo luận về kinh nghiệm thực tế [citation: 36] [citation: 49].
    *   **Độ sâu:** Các câu hỏi xoay quanh cách đảm bảo tính toàn vẹn, chính xác của dữ liệu, ví dụ như thiết kế quy trình đối chiếu dữ liệu (data reconciliation) hoặc các bước kiểm tra chất lượng dữ liệu (duplicates, NULLs, business rules) [citation: 36] [citation: 49].
    *   **Gợi ý ưu tiên:** Chuẩn bị các ví dụ thực tế từ dự án đã làm về cách bạn đã phát hiện và xử lý các vấn đề về chất lượng dữ liệu.## Đề xuất cách hoàn thiện khi cần (không vượt quá dữ liệu đã nghiên cứu)

Để hoàn thiện báo cáo và đạt được độ sâu chi tiết về "câu hỏi nguyên văn" (verbatim prompts), cần thực hiện các bước thu thập dữ liệu bổ sung một cách có hệ thống. Quá trình này sẽ tập trung vào việc khai thác sâu hơn các nguồn đã xác định và tìm kiếm các nguồn mới có độ tin cậy cao, tuân thủ nghiêm ngặt ràng buộc không tự suy diễn hay tạo câu hỏi.

Dưới đây là các hướng đề xuất để bổ sung dữ liệu:

*   **Khai thác sâu các nguồn đã có (Glassdoor & LeetCode):**
    *   **Glassdoor:** Các trang tổng hợp của Glassdoor thường chứa các liên kết đến từng bài đánh giá phỏng vấn riêng lẻ (ví dụ: "Data Engineer Interview Review...") [citation: 21]. Cần truy cập vào các liên kết con này để trích xuất văn bản câu hỏi cụ thể mà ứng viên đã chia sẻ. Do tính chất động của nền tảng, việc này đòi hỏi truy cập trực tiếp thay vì chỉ phân tích trang tổng quan.
    *   **LeetCode Discuss:** Một số bài đăng tổng hợp kinh nghiệm có chứa liên kết đến các bài viết chi tiết khác cho từng công ty [citation: 12] [citation: 37]. Cần mở các liên kết này để thu thập thêm các "prompt" nguyên văn từ những trải nghiệm chưa được khai thác.

*   **Tìm kiếm có chủ đích trên các nền tảng còn khoảng trống:**
    *   **Blind:** Dù các truy vấn ban đầu không hiệu quả, cần thử lại với các từ khóa tìm kiếm hẹp hơn và có mục tiêu hơn, ví dụ: `site:teamblind.com "Data Engineer" "system design question was"` hoặc `"SQL prompt"`. Việc tìm kiếm các bài đăng được người dùng khác trích dẫn lại (repost) cũng có thể là một hướng đi, miễn là văn bản câu hỏi gốc được giữ nguyên.
    *   **Blog kỹ thuật & bài viết cá nhân:** Cần tập trung tìm kiếm các bài viết có tiêu đề dạng "My Interview Experience at [Company Name]" thay vì các bài hướng dẫn chung. Sử dụng các truy vấn như `"Data Engineer interview experience" "the question was" site:medium.com` hoặc trên các nền tảng như dev.to và GitHub Gists để tìm các chia sẻ cá nhân, chi tiết.

*   **Mở rộng sang các nguồn video và diễn đàn khác:**
    *   **YouTube:** Các video chia sẻ kinh nghiệm phỏng vấn đôi khi mô tả lại đề bài rất chi tiết [citation: 93]. Cần xem và trích xuất thông tin từ các video này, ghi nhận nguồn và thời điểm chia sẻ.
    *   **Reddit:** Các subreddit như r/dataengineering và r/datascience thường có các chủ đề "Ask Me Anything" (AMA) hoặc các bài chia sẻ kinh nghiệm. Cần tìm kiếm trong các diễn đàn này để thu thập thêm các câu hỏi thực tế.

Việc thực hiện các bước trên sẽ giúp xây dựng một bộ dữ liệu toàn diện hơn, đặc biệt là về số lượng câu hỏi nguyên văn, từ đó nâng cao độ chính xác và giá trị của các phân tích về tần suất và xu hướng phỏng vấn.
# Phân tích dữ liệu các cột 13 - 24

## 1. Phạm vi
Phạm vi gồm đúng 12 cột từ vị trí 13 đến 24 của `src/datasets/filtered_data.csv`: chín cột nhiều lựa chọn, hai cột phân loại đơn và `ConvertedCompYearly`

## 2. Nguồn dữ liệu và phương pháp thống kê
- Tập dữ liệu làm việc: `src/datasets/filtered_data.csv`, hiện có **16.050 hàng × 24 cột**.
- Dữ liệu tham chiếu của khảo sát: `src/datasets/results.csv`, có **49.191 bản ghi khảo sát × 172 cột** khi đọc theo bản ghi CSV.
- Dữ liệu làm việc đã qua quy trình lọc lần một. Vì thế, số liệu dưới đây không đại diện cho toàn bộ người tham gia khảo sát.
- Với mỗi cột, số giá trị thiếu (NaN, tức giá trị không có trong ô dữ liệu) được đếm trên 16.050 hàng. Với cột nhiều lựa chọn, chuỗi trong mỗi ô được tách tại dấu chấm phẩy (`;`) rồi đếm từng lựa chọn. Một người có thể đóng góp vào nhiều lựa chọn trong cùng cột.
- Với `ConvertedCompYearly`, các phân vị được tính bằng nội suy tuyến tính trên các giá trị đã sắp xếp. Tỷ lệ thiếu bằng 0 trong tệp hiện tại.

### Bốn khái niệm cần phân biệt (cho Phanh)

| Khái niệm | Ý nghĩa | Ví dụ trong dữ liệu |
|---|---|---|
| Chuỗi tổ hợp trong một ô | Toàn bộ nội dung của ô trước khi tách. Một ô có thể chứa một hoặc nhiều lựa chọn. | `JavaScript;Python;SQL` là một chuỗi tổ hợp. |
| Lựa chọn riêng lẻ | Từng mục, còn gọi là token (phần tử), sau khi tách chuỗi tại `;`. | Chuỗi trên gồm ba lựa chọn: `JavaScript`, `Python`, `SQL`. |
| Số giá trị duy nhất | Số chuỗi tổ hợp khác nhau nếu đếm cả ô; hoặc số lựa chọn khác nhau nếu đã tách token. Hai cách đếm trả lời hai câu hỏi khác nhau. | `LanguageHaveWorkedWith` có 7.884 chuỗi tổ hợp khác nhau nhưng chỉ có 42 lựa chọn riêng. |
| Tần suất lựa chọn | Số hàng có chứa một lựa chọn cụ thể. Vì một hàng có thể có nhiều lựa chọn, tổng tần suất không bằng số hàng. | `JavaScript` xuất hiện trong 10.280 hàng; không có nghĩa cột có 10.280 nhóm giá trị. |

Vì một lựa chọn có thể kết hợp với nhiều mục khác, số tổ hợp ô thường lớn và nhiều tổ hợp chỉ xuất hiện một vài lần. Mã hóa nhiều nhãn (Multi-Hot Encoding: tạo một cột 0/1 cho mỗi lựa chọn riêng) vì thế nên dựa trên tần suất của từng lựa chọn, không dựa trên tần suất của cả chuỗi tổ hợp.

## 3. Kiểu dữ liệu, giá trị thiếu và số lượng giá trị duy nhất

Các cột văn bản được `pandas.read_csv(..., low_memory=False)` đọc thành kiểu `object` của pandas, tức kiểu đối tượng thường dùng để chứa chuỗi. `ConvertedCompYearly` được đọc thành `float64` (số thực 64-bit), vì các giá trị trong tệp CSV (tệp văn bản phân tách bằng dấu phẩy) có dạng như `61256.0`. Với chín cột nhiều lựa chọn, “chuỗi ô duy nhất” đếm toàn bộ tổ hợp; “lựa chọn riêng” đếm từng token sau khi tách `;`.

| Vị trí | Cột | Kiểu và cấu trúc | Thiếu | Tỷ lệ thiếu | Chuỗi ô duy nhất | Lựa chọn riêng |
|---:|---|---|---:|---:|---:|---:|
| 13 | `LanguageHaveWorkedWith` | Văn bản, nhiều lựa chọn | 996 | 6,21% | 7.884 | 42 |
| 14 | `DatabaseHaveWorkedWith` | Văn bản, nhiều lựa chọn | 3.283 | 20,45% | 4.067 | 30 |
| 15 | `PlatformHaveWorkedWith` | Văn bản, nhiều lựa chọn | 3.487 | 21,73% | 10.346 | 42 |
| 16 | `WebframeHaveWorkedWith` | Văn bản, nhiều lựa chọn | 4.405 | 27,45% | 4.297 | 28 |
| 17 | `DevEnvsHaveWorkedWith` | Văn bản, nhiều lựa chọn | 2.992 | 18,64% | 4.402 | 27 |
| 18 | `OpSysPersonal use` | Văn bản, nhiều lựa chọn | 1.100 | 6,85% | 1.168 | 15 |
| 19 | `OpSysProfessional use` | Văn bản, nhiều lựa chọn | 1.816 | 11,31% | 795 | 15 |
| 20 | `OfficeStackAsyncHaveWorkedWith` | Văn bản, nhiều lựa chọn | 1.422 | 8,86% | 4.120 | 25 |
| 21 | `AIModelsHaveWorkedWith` | Văn bản, nhiều lựa chọn | 7.805 | 48,63% | 1.338 | 17 |
| 22 | `AISelect` | Văn bản, phân loại đơn | 0 | 0,00% | 6 | 6 |
| 23 | `AIAgents` | Văn bản, phân loại đơn | 0 | 0,00% | 7 | 7 |
| 24 | `ConvertedCompYearly` | Số thực, USD/năm | 0 | 0,00% | 4.465 | 4.465 |

Ở các cột 22–23, số giá trị duy nhất chính là số đáp án phân loại đơn đang có trong tập dữ liệu đã lọc. Với cột lương, 4.465 là số mức lương khác nhau trong 16.050 hàng; nhiều người có thể có cùng một mức lương.

Lưu ý: `AISelect` và `AIAgents` hiện không có ô NaN, nhưng có nhãn `Unknown` với tần suất lần lượt 381 và 888. Đây là nhãn đã được bước xử lý lần một điền vào, không phải đáp án gốc được đọc từ khảo sát. Không nên đồng nhất `Unknown` với “không sử dụng AI”.

## 4. Tần suất các lựa chọn

Tần suất dưới đây là số hàng có chứa lựa chọn đó, không phải số lần một chuỗi tổ hợp xuất hiện. Với hai cột phân loại đơn, mỗi hàng chỉ có một đáp án. Mốc 100 lượt trong bảng “hiếm” chỉ dùng để mô tả; đó không phải ngưỡng xóa hoặc gộp.

| Cột | Năm lựa chọn phổ biến nhất | Các lựa chọn hiếm nhất hoặc ghi chú |
|---|---|---|
| `LanguageHaveWorkedWith` | JavaScript 10.280; HTML/CSS 9.380; SQL 9.346; Python 8.389; Bash/Shell (all shells) 7.615 | Mojo 17; Prolog 71; Ada 91; COBOL 91 |
| `DatabaseHaveWorkedWith` | PostgreSQL 7.502; MySQL 4.670; SQLite 4.465; Microsoft SQL Server 4.169; Redis 4.073 | Datomic 35; Pocketbase 77; Cockroachdb 93 |
| `PlatformHaveWorkedWith` | Docker 9.537; npm 7.558; Amazon Web Services (AWS) 5.872; Pip 5.022; Kubernetes 4.105 | Yandex Cloud 37; IBM Cloud 92 |
| `WebframeHaveWorkedWith` | Node.js 5.746; React 5.563; ASP.NET Core 2.756; jQuery 2.681; Angular 2.401 | Không có lựa chọn nào có tần suất không quá 100; ít gặp nhất là Drupal 200, Axum 271, Phoenix 273, Fastify 327 |
| `DevEnvsHaveWorkedWith` | Visual Studio Code 10.108; Visual Studio 3.917; IntelliJ IDEA 3.778; Notepad++ 3.639; Vim 3.216 | Trae 63; tiếp theo là Bolt 220 và Aider 239 |
| `OpSysPersonal use` | Windows 8.519; MacOS 5.284; Android 4.106; Ubuntu 4.038; iOS 2.885 | Không có lựa chọn nào có tần suất không quá 100; ít gặp nhất là Red Hat 183 và ChromeOS 225 |
| `OpSysProfessional use` | Windows 7.372; MacOS 5.744; Ubuntu 4.105; Windows Subsystem for Linux (WSL) 2.699; Linux (non-WSL) 2.363 | ChromeOS 78; tiếp theo là Pop!_OS 122 và NixOS 207 |
| `OfficeStackAsyncHaveWorkedWith` | GitHub 11.541; Jira 8.350; Confluence 6.114; Markdown File 5.364; GitLab 5.335 | Không có lựa chọn nào có tần suất không quá 100; ít gặp nhất là Coda 120, Airtable 300, YouTrack 338 |
| `AIModelsHaveWorkedWith` | openAI GPT (chatbot models) 6.876; Anthropic: Claude Sonnet 3.807; openAI Reasoning models 2.796; Gemini (Flash general purpose models) 2.725; openAI Image generating models 2.079 | Reka (Flash 3 or other Reka models) 8; Cohere: Command A 47 |
| `AISelect` | Yes, I use AI tools daily 7.891; Yes, I use AI tools weekly 2.881; No, and I don't plan to 2.204; Yes, I use AI tools monthly or infrequently 2.034; No, but I plan to soon 659 | `Unknown` 381 là nhãn được thêm khi xử lý lần một; không phải lựa chọn khảo sát gốc |
| `AIAgents` | No, and I don't plan to 5.669; No, but I plan to 2.602; No, I use AI exclusively in copilot/autocomplete mode 2.253; Yes, I use AI agents at work daily 2.092; Yes, I use AI agents at work weekly 1.378 | Yes, I use AI agents at work monthly or infrequently 1.168; `Unknown` 888 là nhãn được thêm khi xử lý lần một |

Các tần suất cho thấy danh sách công nghệ có mức phổ biến rất khác nhau. Chẳng hạn, `JavaScript` có mặt trong 10.280 hàng, trong khi `Mojo` có mặt trong 17 hàng. Điều đó cho biết Mojo hiếm trong tập con đã lọc, nhưng tự nó không chứng minh dữ liệu sai hoặc nên bị loại.

## 5. Phân tích từng cột và vấn đề phát hiện

### 13. `LanguageHaveWorkedWith`

Đây là danh sách ngôn ngữ người trả lời đã sử dụng; ô chứa nhiều lựa chọn nối bằng `;`. Có 996 ô thiếu. Có 7.884 tổ hợp ô khác nhau nhưng 42 ngôn ngữ riêng. JavaScript, HTML/CSS, SQL và Python phổ biến; Mojo là lựa chọn hiếm nhất với 17 hàng. Kiểm tra cấu trúc trên tệp hiện tại không phát hiện phần tử (token) rỗng, khoảng trắng thừa quanh phần tử, dấu phân cách thừa hoặc lựa chọn bị lặp trong cùng ô. Đề xuất tách từng ngôn ngữ để mã hóa nhiều nhãn, không coi mỗi tổ hợp là một nhóm giá trị (category) riêng.

### 14. `DatabaseHaveWorkedWith`

Đây là danh sách hệ quản trị hoặc dịch vụ dữ liệu đã dùng. Có 3.283 ô thiếu; 4.067 tổ hợp ô và 30 lựa chọn riêng. PostgreSQL phổ biến nhất với 7.502 hàng. Datomic có 35 hàng, nhưng là sản phẩm riêng chứ không phải cách viết khác của PostgreSQL hay một cơ sở dữ liệu khác. Giữ từng lựa chọn riêng khi mã hóa.

### 15. `PlatformHaveWorkedWith`

Đây là danh sách nền tảng, công cụ đóng gói, build, hạ tầng và dịch vụ liên quan. Có 3.487 ô thiếu; 10.346 tổ hợp ô và 42 lựa chọn riêng. Docker xuất hiện trong 9.537 hàng. Yandex Cloud có 37 hàng và IBM Cloud có 92; chúng là các dịch vụ khác nhau, không nên gộp chỉ vì đều là cloud.

### 16. `WebframeHaveWorkedWith`

Đây là danh sách framework (khung phần mềm) hoặc công nghệ web đã dùng. Có 4.405 ô thiếu; 4.297 tổ hợp ô và 28 lựa chọn riêng. Node.js và React lần lượt xuất hiện trong 5.746 và 5.563 hàng. Không có lựa chọn nào có tần suất không quá 100. Một số tên như Node.js là nền tảng/môi trường thực thi (runtime) hơn là framework theo cách phân loại thông thường, nhưng đó là nhãn của bộ khảo sát; không tự đổi loại hoặc tên chỉ dựa trên cách gọi phổ thông.

### 17. `DevEnvsHaveWorkedWith`

Đây là danh sách môi trường phát triển và trình soạn thảo mã đã dùng. Có 2.992 ô thiếu; 4.402 tổ hợp ô và 27 lựa chọn riêng. Visual Studio Code xuất hiện trong 10.108 hàng, còn Visual Studio trong 3.917 hàng. Trae có 63 hàng. Dù tên gần nhau, `Visual Studio` và `Visual Studio Code` là hai sản phẩm khác nhau nên vẫn là hai lựa chọn riêng.

### 18–19. `OpSysPersonal use` và `OpSysProfessional use`

Hai cột này cùng ghi hệ điều hành nhưng thuộc hai ngữ cảnh khác nhau. Cột cá nhân có 1.100 ô thiếu và 15 lựa chọn; Windows xuất hiện trong 8.519 hàng. Cột sử dụng chuyên môn có 1.816 ô thiếu và 15 lựa chọn; Windows xuất hiện trong 7.372 hàng, còn ChromeOS xuất hiện trong 78 hàng. `Windows Subsystem for Linux (WSL)` và `Linux (non-WSL)` là các nhãn riêng trong nguồn; không gộp chúng với nhau hoặc với Windows.

### 20. `OfficeStackAsyncHaveWorkedWith`

Đây là danh sách công cụ cộng tác, quản lý công việc và tài liệu mã nguồn. Có 1.422 ô thiếu; 4.120 tổ hợp ô và 25 lựa chọn riêng. GitHub xuất hiện trong 11.541 hàng, Jira trong 8.350 hàng. Không có lựa chọn nào dưới hoặc bằng 100 lượt; Coda là lựa chọn ít gặp nhất với 120 hàng. Cột bao gồm nhiều loại công cụ nên không nên tạo một nhóm `Other` chung chỉ dựa trên tần suất.

### 21. `AIModelsHaveWorkedWith`

Đây là danh sách các mô hình trí tuệ nhân tạo (AI), trong đó có mô hình ngôn ngữ lớn (LLM), mà người trả lời đã dùng. Cột có 7.805 ô thiếu, tương đương 48,63%, là tỷ lệ thiếu cao nhất trong 12 cột. Có 1.338 tổ hợp ô và 17 lựa chọn riêng. openAI GPT (chatbot models) xuất hiện trong 6.876 hàng. Reka có 8 hàng và Cohere: Command A có 47 hàng. Ô thiếu không chứng minh người đó không dùng mô hình: câu hỏi có thể bị bỏ qua hoặc không được hiển thị. Không đổi ô thiếu thành “không dùng” nếu không có căn cứ từ quy tắc khảo sát.

### 22. `AISelect`

Đây là câu trả lời phân loại đơn về tần suất sử dụng công cụ AI. Có sáu nhãn và không còn NaN trong tập dữ liệu đã lọc. Nhãn phổ biến nhất là sử dụng hằng ngày với 7.891 hàng. `Unknown` có 381 hàng và được bước xử lý lần một điền vào; đây không phải đáp án gốc của khảo sát. Cần giữ `Unknown` tách biệt với câu trả lời “No”; mã hóa một-nhãn (One-Hot Encoding) phù hợp hơn mã hóa thứ bậc (Ordinal Encoding) nếu cả nhóm chưa thống nhất được một thứ tự có ý nghĩa.

### 23. `AIAgents`

Đây là câu trả lời phân loại đơn về việc dùng tác nhân AI (AI agents), kế hoạch sử dụng, hoặc chỉ dùng chế độ gợi ý mã/công cụ tự hoàn thành (copilot/autocomplete). Có bảy nhãn và không còn NaN trong tập dữ liệu đã lọc. “No, and I don't plan to” có 5.669 hàng. Nhãn copilot/autocomplete có 2.253 hàng và không đồng nghĩa với việc dùng tác nhân AI tự động; cần giữ riêng. `Unknown` có 888 hàng và do xử lý lần một thêm vào.

### 24. `ConvertedCompYearly`

Đây là mức lương năm đã quy đổi sang USD, được lưu dạng số thực. Trong 16.050 hàng, có 4.465 mức lương khác nhau. Giá trị nhỏ nhất là 3.000; Q1 (phân vị 25%) là 48.266,75; trung vị là 81.210; trung bình là 98.755,84; Q3 (phân vị 75%) là 127.616; P90 là 185.989; P95 là 232.514,75; P99 là 400.000; giá trị lớn nhất là 1.000.000. Trung bình cao hơn trung vị, phù hợp với phân phối lệch phải. Có 89 mức trên 500.000 và ba mức đúng 1.000.000; các giá trị lớn này đáng để kiểm tra ngữ cảnh nhưng không tự động chứng minh có lỗi.

Trong tập hiện tại không có lương âm, bằng 0, dưới 3.000 hoặc trên 1.000.000. Đây là kết quả sau quy tắc lọc lần một `[3.000, 1.000.000]`, không phải bằng chứng rằng dữ liệu khảo sát gốc không có các giá trị đó. `ConvertedCompYearly` là nguồn tạo nhãn theo phân vị ba phần (tertile) do TA phụ trách; không đưa nó vào đặc trưng dự đoán (predictor) để tránh rò rỉ thông tin đáp án.


## 6. Nhận xét và hướng xử lý đề xuất

1. Tách chín cột nhiều lựa chọn thành từng phần tử (token) và mã hóa nhiều nhãn. Không mã hóa 7.884 tổ hợp ngôn ngữ như 7.884 nhóm giá trị riêng.
2. Với `AISelect` và `AIAgents`, dùng mã hóa một nhãn (One-Hot Encoding: tạo một cột 0/1 cho mỗi đáp án và chỉ bật cột ứng với đáp án của hàng đó) để giữ nguyên các trạng thái; không mặc định gán thứ tự tuyến tính cho những câu trả lời khác ý nghĩa.
3. Giữ lựa chọn hiếm riêng. Nếu nhóm muốn giảm số đặc trưng, hãy thống nhất hệ thống phân nhóm theo nghiệp vụ (taxonomy) và danh sách ánh xạ cụ thể trước; không gộp mọi mục hiếm thành `Other` chỉ theo số lần xuất hiện.
4. Giữ NaN phân biệt với chuỗi rỗng và nhóm giá trị `Unknown`. Tuấn Anh xử lý NaN conf lại nhé
5. Tuấn Anh tạo nhãn cho `ConvertedCompYearly` ấy, nhưng loại cột này khỏi X trước khi huấn luyện mô hình.
6. Các tên hiển thị ngắn chỉ nên dùng qua mapping một-một; giữ được khả năng truy về nhãn khảo sát gốc.

# Quy tắc chuẩn hóa và mapping các cột 13 - 24

## 1. Mục đích và các tệp liên quan

Mapping (bảng ánh xạ) quy định một nhãn đầu vào được xử lý hoặc hiển thị dưới tên nào. Tệp JSON (định dạng văn bản có cấu trúc để lưu dữ liệu và cấu hình) lưu bảng ánh xạ cố định, giúp các lần chạy tạo ra cùng tên, tránh viết lại phép thay thế rải rác trong mã nguồn, đồng thời giữ đường truy ngược từ tên hiển thị về nhãn khảo sát.

Các tệp liên quan:

- `src/code/PVTA/data_filtering/value_mappings_13_24.json`: bảng ánh xạ có phiên bản, chứa bí danh (alias) đã được duyệt, nhãn hiển thị ngắn và quy ước mã hóa.
- `src/code/PVTA/data_filtering/normalize_cols_13_24.py`: chuẩn hóa CSV, ghi kết quả riêng và nhật ký kiểm tra các thay đổi.
- `src/code/PVTA/data_filtering/encode_cols_13_24.py`: dùng cùng bảng ánh xạ để tạo lược đồ đặc trưng ổn định và mã hóa dữ liệu.
- `src/datasets/filtered_data.csv`: đầu vào mặc định. Tệp này không bị ghi đè.
- `src/datasets/results.csv`: danh mục nhãn tham chiếu của khảo sát gốc.

Phạm vi dữ liệu PVTA là các cột 13 - 24. Mã nguồn chuẩn hóa nhóm giá trị (category, hay nhãn phân loại) ở cột 13 - 23; `ConvertedCompYearly` được giữ là số để ông tạo nhãn nhé TA. Các bước này không điền NaN trên toàn bộ tập dữ liệu.

## 2. Nguyên tắc và quy tắc đang triển khai

### 2.1 Đối chiếu nhãn với danh mục nguồn

Mã nguồn xây dựng danh mục nhãn từ các câu trả lời có trong `results.csv`. Khi một giá trị đầu vào khớp duy nhất sau chuẩn hóa Unicode, khoảng trắng và chữ hoa/thường, mã nguồn dùng lại chính tả của nhãn nguồn. Nếu có nhiều nhãn cùng khớp hoặc không tìm được nhãn nguồn, bước chuẩn hóa giữ giá trị và ghi vào nhật ký kiểm tra để xem xét; mã nguồn không tự chọn một nhãn gần giống.

Tệp JSON hiện có 39 ánh xạ nhãn hiển thị một-một. Mỗi mục đổi tên đều được kiểm tra để tránh hai nhãn nguồn khác nhau cùng biến thành một nhãn đầu ra. Ví dụ, `Visual Studio Code` được hiển thị là `VS Code`, nhưng `Visual Studio` vẫn là một nhóm giá trị khác.

### 2.2 Unicode, khoảng trắng và dấu phân cách

| Quy tắc | Đang làm gì | Ví dụ |
|---|---|---|
| Unicode NFKC | Chuẩn hóa các ký tự tương đương về dạng Unicode thống nhất. | Dấu chấm phẩy toàn chiều rộng `；` được chuyển thành `;`. |
| Ký tự zero-width (độ rộng bằng không) | Bỏ ký tự `\u200b` không nhìn thấy nhưng có thể làm nhãn khác nhau khi so sánh. | `Python\u200b` được xử lý như `Python`. |
| Khoảng trắng | Gộp nhiều khoảng trắng liên tiếp thành một và bỏ khoảng trắng ở đầu/cuối nhãn. | `  Python   ` trở thành `Python`. |
| Dấu phân cách ở cột nhiều lựa chọn (multi-select) | Tách tại `;`, xử lý từng mục, rồi ghép bằng đúng một dấu `;`. | `Python ； JavaScript` trở thành hai phần tử `Python`, `JavaScript`. |
| Phần tử (token) rỗng | Bỏ phần tử rỗng do dấu phân cách thừa; ghi lý do vào nhật ký kiểm tra. | `Python;;SQL;` trở thành `Python;SQL`. |
| Lựa chọn bị lặp trong cùng ô | Giữ một bản vì câu trả lời nhiều lựa chọn là tập mục đã chọn, không phải số lần một mục được chọn; ghi thay đổi vào nhật ký kiểm tra. | `Python;Python` trở thành `Python`. |

Các quy tắc này chỉ áp dụng lên cột trong phạm vi. Bước chuẩn hóa kiểm tra rằng các cột ngoài PVTA không thay đổi, đồng thời giữ nguyên thứ tự cột và thứ tự tương đối của các hàng được giữ.

### 2.3 Bí danh cho lỗi chính tả và cách viết khác nhau

`aliases` (bí danh) dành cho trường hợp đã xác minh hai cách viết cùng chỉ một lựa chọn, ví dụ lỗi chính tả được đối chiếu chắc chắn với danh mục nguồn. Hiện tại toàn bộ bí danh trong JSON còn rỗng: dữ liệu đã kiểm tra chưa cung cấp cặp sai chính tả nào đủ căn cứ để tự sửa.

Mã nguồn có thể đưa ra gợi ý gần giống để xem xét, nhưng gợi ý không phải quyết định. Nếu nhóm xác nhận một bí danh, cần thêm cặp `cách_viết_gặp` → `nhãn_nguồn_chuẩn` vào đúng cột trong JSON. Không thêm ánh xạ chỉ vì hai tên giống nhau hoặc cùng thuộc một lĩnh vực.

### 2.4 Nhãn hiển thị đã được mapping

Các nhãn dưới đây là ví dụ có thật trong `value_mappings_13_24.json`. Đây là tên hiển thị ngắn; mã nguồn vẫn đối chiếu qua nhãn nguồn và bảng ánh xạ một-một.

| Cột | Nhãn nguồn | Nhãn hiển thị | Lý do |
|---|---|---|---|
| `LanguageHaveWorkedWith` | `Bash/Shell (all shells)` | `Bash/Shell` | Bỏ phần chú thích, vẫn giữ cùng lựa chọn ngôn ngữ. |
| `DatabaseHaveWorkedWith` | `Microsoft SQL Server` | `MS SQL Server` | Dùng tên viết tắt phổ biến, không đổi sản phẩm. |
| `PlatformHaveWorkedWith` | `Amazon Web Services (AWS)` | `AWS` | Dùng chữ viết tắt vốn có trong nhãn nguồn. |
| `PlatformHaveWorkedWith` | `Maven (build tool)` | `Maven (build)` | Rút gọn phần chú thích và giữ ngữ cảnh công cụ xây dựng phần mềm. |
| `DevEnvsHaveWorkedWith` | `Visual Studio Code` | `VS Code` | Rút gọn tên, không gộp với `Visual Studio`. |
| `DevEnvsHaveWorkedWith` | `Jupyter Notebook/JupyterLab` | `Jupyter Notebook/Lab` | Giữ rõ cả hai dạng sản phẩm trong nhãn. |
| `DevEnvsHaveWorkedWith` | `Cline and/or Roo` | `Cline/Roo` | Rút gọn cách diễn đạt, giữ tên hai công cụ. |
| `OpSysPersonal use`, `OpSysProfessional use` | `Windows Subsystem for Linux (WSL)` | `WSL` | Dùng chữ viết tắt có sẵn; hai cột vẫn tách biệt theo mục đích. |
| `OfficeStackAsyncHaveWorkedWith` | `Stack Overflow for Teams` | `SO for Teams` | Rút gọn tên nhưng vẫn phân biệt với GitHub/GitLab. |
| `OfficeStackAsyncHaveWorkedWith` | `Lucid (includes Lucidchart)` | `Lucid` | Dùng tên ngắn trong khi giữ ánh xạ về nhãn nguồn. |
| `AIModelsHaveWorkedWith` | `Gemini (Flash general purpose models)` | `Gemini Flash (general)` | Giữ dòng Gemini và phân biệt loại Flash/general. |
| `AIModelsHaveWorkedWith` | `Gemini (Pro Reasoning models)` | `Gemini Pro (reasoning)` | Giữ phân biệt Pro/reasoning với Gemini Flash. |
| `AIModelsHaveWorkedWith` | `DeepSeek (R- Reasoning models)` | `DeepSeek R (reasoning)` | Giữ ký hiệu R và loại reasoning. |
| `AIModelsHaveWorkedWith` | `DeepSeek (V- General purpose models)` | `DeepSeek V (general)` | Giữ ký hiệu V và loại general-purpose. |
| `AISelect` | `Yes, I use AI tools daily` | `AI tools: daily` | Rút gọn câu trả lời, vẫn giữ tần suất. |
| `AIAgents` | `No, I use AI exclusively in copilot/autocomplete mode` | `Copilot/autocomplete only` | Giữ trạng thái riêng, không đổi thành “có dùng tác nhân AI”. |

Các nhãn hiển thị còn lại của `AIModelsHaveWorkedWith`, `AISelect` và `AIAgents` được lưu đầy đủ trong JSON. Những giá trị không có trong `display_labels` giữ nguyên nhãn sau khi chuẩn hóa khoảng trắng và Unicode.

## 3. Những giá trị không nên gộp

Không gộp hai giá trị chỉ vì tên gần giống, cùng nhà cung cấp hoặc cùng một lĩnh vực. Một số ví dụ dựa trên chính dữ liệu:

- `Visual Studio` khác `Visual Studio Code`; bảng ánh xạ rút gọn `Visual Studio Code` thành `VS Code` không làm thay đổi `Visual Studio`.
- `Windows Subsystem for Linux (WSL)` khác `Linux (non-WSL)`; hai giá trị nói về cách sử dụng khác nhau.
- `Gemini (Flash general purpose models)` khác `Gemini (Pro Reasoning models)`; nhãn chứa thông tin dòng và loại mô hình.
- `DeepSeek (R- Reasoning models)` khác `DeepSeek (V- General purpose models)`; ký hiệu và loại tác vụ khác nhau.
- `No, I use AI exclusively in copilot/autocomplete mode` khác các câu trả lời “No” khác trong `AIAgents`; mã nguồn giữ một nhóm giá trị riêng.
- `OpSysPersonal use` và `OpSysProfessional use` có chung tên lựa chọn nhưng biểu thị hai ngữ cảnh, nên luôn mã hóa thành các nhóm đặc trưng có tiền tố cột khác nhau.

## 4. Giá trị hiếm: tần suất, lựa chọn và đánh đổi

Tần suất được tính trên 16.050 hàng của tập dữ liệu đã lọc bằng cách đếm từng lựa chọn sau khi tách `;`. Mốc `≤100` chỉ là mốc mô tả trong báo cáo, xấp xỉ 0,62% số hàng; đây không phải ngưỡng lọc hoặc gộp.

| Cột | Lựa chọn có tần suất ≤100 | Lựa chọn ít gặp kế tiếp hoặc ghi chú |
|---|---|---|
| `LanguageHaveWorkedWith` | Mojo 17; Prolog 71; Ada 91; COBOL 91 | Các mục là ngôn ngữ riêng; chưa có căn cứ để gộp. |
| `DatabaseHaveWorkedWith` | Datomic 35; Pocketbase 77; Cockroachdb 93 | Là các sản phẩm khác nhau. |
| `PlatformHaveWorkedWith` | Yandex Cloud 37; IBM Cloud 92 | Là hai nhà cung cấp khác nhau. |
| `WebframeHaveWorkedWith` | Không có | Drupal ít gặp nhất với 200; tiếp theo Axum 271, Phoenix 273. |
| `DevEnvsHaveWorkedWith` | Trae 63 | Bolt 220 và Aider 239 là các mục kế tiếp ít gặp. |
| `OpSysPersonal use` | Không có | Red Hat ít gặp nhất với 183; ChromeOS 225. |
| `OpSysProfessional use` | ChromeOS 78 | Pop!_OS 122 và NixOS 207 là các mục kế tiếp. |
| `OfficeStackAsyncHaveWorkedWith` | Không có | Coda ít gặp nhất với 120; Airtable 300, YouTrack 338. |
| `AIModelsHaveWorkedWith` | Reka (Flash 3 or other Reka models) 8; Cohere: Command A 47 | Amazon Titan models 113; Alibaba Cloud Qwen models 337. |
| `AISelect` | Không có | `Unknown` 381; `No, but I plan to soon` 659. `Unknown` do bước lọc lần một thêm vào. |
| `AIAgents` | Không có | `Unknown` 888; đáp án dùng agents hàng tháng/không thường xuyên có 1.168. |

Có ba lựa chọn thường được cân nhắc:

| Phương án | Ưu điểm | Nhược điểm | Trạng thái |
|---|---|---|---|
| Giữ từng lựa chọn riêng | Không mất thông tin và không gộp các công nghệ khác nghĩa. | Sau mã hóa có thể tạo đặc trưng rất hiếm, khiến ước lượng của mô hình kém ổn định. | **Đang áp dụng.** JSON không gộp nhóm giá trị hiếm. |
| Gộp theo nhóm nghiệp vụ được định nghĩa rõ | Có thể giảm số đặc trưng và tăng số quan sát trong mỗi nhóm. | Mất độ chi tiết; nhóm sai có thể làm đổi ý nghĩa dữ liệu. | **Chưa triển khai.** Cần mn duyệt danh sách ánh xạ cụ thể trước. |
| Gộp mọi mục hiếm thành `Other` | Giảm số đặc trưng nhanh và đơn giản. | Trộn lẫn ngôn ngữ, CSDL, nền tảng, hệ điều hành hoặc mô hình AI không đồng nhất; khó giải thích. | **Không chọn.** Không áp dụng trong mã nguồn hiện tại. |

Một hướng có thể nghiên cứu thêm là tạo đặc trưng biểu thị số lựa chọn trên mỗi hàng, nhưng đặc trưng đó không thay thế các cột mã hóa nhiều nhãn (Multi-Hot) và hiện chưa được triển khai. Mọi thay đổi trong tương lai cần ghi rõ mục nguồn, nhóm đích, lý do, người duyệt và số hàng bị ảnh hưởng.

## 5. Điều đã triển khai, đề xuất và điểm chờ xác nhận

| Trạng thái | Nội dung |
|---|---|
| Đã triển khai trong mã nguồn | Chuẩn hóa Unicode NFKC; bỏ ký tự zero-width (độ rộng bằng không); gộp khoảng trắng và bỏ khoảng trắng đầu/cuối; chuẩn hóa dấu phân cách `；` thành `;`; tách và xử lý từng mục; ghi nhật ký kiểm tra giá trị trước/sau; kiểm tra bảng ánh xạ không làm hai nhóm giá trị khác nhau va chạm; giữ lựa chọn hiếm; dừng bộ mã hóa (encoder) khi gặp nhãn không có trong lược đồ. |
| Đã triển khai trong tệp JSON ánh xạ | 39 ánh xạ nhãn hiển thị một-một; quy ước mã hóa nhiều nhãn, một nhãn, danh sách rỗng, NaN và nhóm giá trị lạ. Không có bí danh chính tả được khai báo. |
| Chưa triển khai | Tự động sửa lỗi chính tả bằng so khớp gần đúng (fuzzy matching); gom nhóm giá trị hiếm vào `Other`; tạo đặc trưng đếm số công nghệ; điền NaN trên toàn bộ tập dữ liệu; tạo nhãn mục tiêu; chia tập huấn luyện/kiểm tra. |
| Cần mn xác nhận nếu muốn thay đổi | Cặp lỗi chính tả nào chắc chắn là cùng một giá trị; hệ thống phân nhóm theo nghiệp vụ dùng để gom lựa chọn hiếm; cách xử lý các NaN còn lại; quyết định tạo đặc trưng số lượng lựa chọn. |

### Ví dụ trước và sau

Các ví dụ dưới đây là ánh xạ đang có trong JSON, không phải đề xuất chưa được áp dụng:

| Giá trị trước | Giá trị sau | Lý do |
|---|---|---|
| `Bash/Shell (all shells)` | `Bash/Shell` | Bỏ phần chú thích, giữ nguyên lựa chọn. |
| `Amazon Web Services (AWS)` | `AWS` | Dùng chữ viết tắt vốn có trong nhãn gốc. |
| `Visual Studio Code` | `VS Code` | Rút gọn nhãn; không gộp với `Visual Studio`. |
| `Windows Subsystem for Linux (WSL)` | `WSL` | Rút gọn theo chữ viết tắt có sẵn. |
| `Python ； SQL` | `Python;SQL` | Ví dụ định dạng minh họa quy tắc Unicode/khoảng trắng; mã nguồn chuẩn hóa dấu và khoảng trắng, không đổi tên hai lựa chọn. |
| `Python;;SQL;` | `Python;SQL` | Ví dụ định dạng minh họa việc bỏ phần tử rỗng do dấu phân cách thừa; nhật ký kiểm tra ghi thay đổi. |

## 6. Quy tắc danh sách rỗng và giá trị thiếu

- Nếu hàm nhận chuỗi rỗng tường minh `""`, bộ mã hóa (encoder) tạo véc-tơ toàn số 0: hàng đó không bật lựa chọn nào trong nhóm.
- Nếu CSV có ô trống, `pandas.read_csv` mặc định thường đọc ô đó thành NaN. Bộ mã hóa giữ NaN trên toàn bộ nhóm đặc trưng tương ứng để TA xử lý, không tự đổi thành véc-tơ 0.
- `Unknown` là nhãn chữ được thêm ở một số cột đơn sau bước xử lý lần một. Nó được mã hóa một nhãn (one-hot) như một đáp án riêng, không đồng nhất với NaN.
- Sau khi một CSV đã dùng cùng cách biểu diễn ô trống cho “không chọn” và “thiếu câu trả lời”, chỉ từ CSV đó có thể không khôi phục được khác biệt ban đầu. Báo cáo không suy đoán ý nghĩa của từng ô trống.

## 7. Quy ước encoding và chuẩn hóa số

Chín cột nhiều lựa chọn dùng mã hóa nhiều nhãn (Multi-Hot Encoding): mỗi lựa chọn riêng có một đặc trưng (feature, tức biến đầu vào của mô hình), nhận 1 nếu hàng có lựa chọn đó và 0 nếu không. Hai cột `AISelect` và `AIAgents` dùng mã hóa một nhãn thành các cột 0/1 (One-Hot Encoding): mỗi đáp án có một cột riêng và chỉ cột tương ứng được bật. Không dùng mã hóa thứ bậc (Ordinal Encoding) mặc định vì các trạng thái không có một thứ tự tuyến tính nhất quán; chẳng hạn trạng thái chỉ dùng copilot/autocomplete không thể đặt hợp lý giữa các mức tần suất sử dụng agents.
Danh mục do encoder xây dựng từ `results.csv` bằng `pandas.read_csv` và mapping hiện tại có 241 lựa chọn nhiều nhãn. Trong hai cột phân loại đơn, `NA` được đọc là giá trị thiếu; sau đó encoder bổ sung `Unknown`, tạo 6 nhóm cho `AISelect` và 7 nhóm cho `AIAgents`. Do đó schema thực tế có **254 đặc trưng dự đoán**: 241 Multi-Hot + 6 One-Hot + 7 One-Hot. Cùng phép đọc và chuẩn hóa đó, filtered dataset cũng có đủ 241 lựa chọn nhiều nhãn và 13 đáp án đơn; không có lựa chọn nào vắng mặt khỏi schema. Tài liệu trước đây từng ghi 263 đặc trưng, nhưng con số đó không khớp với schema sinh ra; nguyên nhân cụ thể của ước tính cũ chưa được xác minh. Số 254 được xác nhận bằng schema và CSV sau khi chạy encoder.

Trong 12 cột, chỉ `ConvertedCompYearly` là cột số. Đây là nguồn tạo nhãn nên không chuẩn hóa như đặc trưng dự đoán. `numeric_scaler.py` cung cấp bộ chuẩn hóa (scaler) có thể khớp (fit, tức tính tham số) sau khi TA chia dữ liệu; `StandardScaler`, `MinMaxScaler` và `RobustScaler` đều chỉ tính tham số từ tập huấn luyện. `log1p` (biến đổi logarit tự nhiên của 1 cộng giá trị) chỉ là lựa chọn cho đặc trưng dự đoán dương được chỉ định rõ hoặc bản sao phục vụ phân tích/biểu đồ; không áp dụng lên lương dùng tạo tertile trong quy trình này.
## 8. Kết quả chạy pipeline

Hai lệnh Python 3 đã chạy thành công trên dữ liệu hiện tại. Normalizer xử lý 16.050 hàng và ghi 16.050 hàng; không có lương bị loại, giá trị salary không hợp lệ hoặc nhãn cần rà soát. Các cột ngoài PVTA, thứ tự cột, thứ tự hàng và chuỗi salary được giữ nguyên. Nhật ký ghi 18.435 nhóm biến đổi giá trị trước/sau; không có sự kiện rà soát. Tổng số hàng-cột bị tác động theo bảng tổng kết là 74.426, tức một hàng có thể được tính nhiều lần nếu nhiều cột thay đổi.

Encoder ghi 16.050 hàng × 255 cột: 254 đặc trưng dự đoán dạng số và một cột số `ConvertedCompYearly`. Lương không có trong danh sách predictor. Không có tên đặc trưng trùng, không có đặc trưng toàn 0 và không có nhóm giá trị chưa biết. Mặt nạ NaN theo từng cột được giữ; đầu ra có 702.875 ô NaN do giá trị thiếu đầu vào được mở rộng thành nhiều ô thiếu trong ma trận mã hóa. Số này không có nghĩa là có 702.875 bản ghi bị thiếu.

Toàn bộ 16 kiểm thử đơn vị chạy thành công bằng `python3 -m unittest discover -s src/code/PVTA/data_filtering/tests -v`. Các CSV đầu ra và schema đã được tạo; không ghi đè input `filtered_data.csv`. Chạy lại normalizer và encoder lần thứ hai cho checksum giống hệt ở CSV đã chuẩn hóa, nhật ký, CSV encoded và schema, xác nhận tính tái lập với cùng input và mapping.
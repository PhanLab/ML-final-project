# Phân tích quy trình tiền xử lý Stack Overflow Developer Survey 2025

## Phạm vi và cách đọc

Tài liệu rà soát mã nguồn, tài liệu mô tả và một số tệp dữ liệu đã xử lý. Sáu chương trình trong `src/code/share` không được chạy lại vì chúng đọc/ghi đè CSV dùng chung. Các kiểm tra trên `src/datasets/filtered_data.csv` và tập train 70% chỉ đọc dữ liệu, không ghi thay đổi.

Luồng dự kiến là `1_remove_recommened_cols.py` → `2_filter_na.py` → `3_outlier.py` → `4_nan_percentages.py` → `5_reduce_values.py` → `6_train_test.py`. Bốn bước 1–4 lần lượt ghi lại `filtered_data.csv`; bước 5 ghi `processed_data.csv` và `original-values.json` theo thư mục chạy; bước 6 ghi các CSV train/test.

Các nhận định dưới đây phân biệt:

- **Đã xác nhận từ mã/dữ liệu:** hành vi trực tiếp của chương trình hoặc kết quả thống kê đọc được.
- **Nguy cơ/giả thuyết:** cần kiểm tra thêm bằng phân tích dữ liệu hoặc thực nghiệm, không khẳng định là lỗi đã xảy ra.

## 1. Sơ đồ các bước

| Bước | Vai trò | Dữ liệu vào → ra | Nhận xét chính |
|---|---|---|---|
| 1. Chọn cột | Bỏ các trường khảo sát được đề xuất loại; phân biệt đặc trưng với trường lọc/tạo nhãn. | `results.csv` → `filtered_data.csv` | Danh sách bỏ thủ công, không phải bộ chọn đặc trưng học từ train. Cách này dễ giải thích nhưng phải kiểm tra danh sách/tên cột theo schema của từng bản khảo sát. Xem [script 1](../code/share/1_remove_recommened_cols.py#L10), [danh sách bỏ](../code/share/1_remove_recommened_cols.py#L16), [trường tạm và đặc trưng](../code/share/1_remove_recommened_cols.py#L180). |
| 2. Lọc mục tiêu/quần thể | Bỏ thiếu lương quy đổi; giữ người khai báo là developer chuyên nghiệp và `Employed`; bỏ thông tin lương thô sau khi đã có ConvertedCompYearly. | `filtered_data.csv` → ghi đè cùng tệp | Tạo quần thể hẹp có lương quy đổi. Kết quả không đại diện cho người không trả lời lương, người không thuộc nhóm lọc hoặc mọi người làm nghề công nghệ. Xem [script 2](../code/share/2_filter_na.py#L13), [lọc đối tượng](../code/share/2_filter_na.py#L20), [bỏ cột lương thô](../code/share/2_filter_na.py#L48). |
| 3. Ngưỡng ngoại lai | Giới hạn lương, bỏ Age “Prefer not to say”, áp trần kinh nghiệm theo Age và clip số công cụ. | `filtered_data.csv` → ghi đè cùng tệp | Các ngưỡng là quy tắc cố định, không được ước lượng từ phân phối train. Cần giải thích cơ sở và đánh giá độ nhạy. Xem [script 3](../code/share/3_outlier.py#L13), [trần WorkExp](../code/share/3_outlier.py#L34), [trần YearsCode](../code/share/3_outlier.py#L55), [clip số công cụ](../code/share/3_outlier.py#L72). |
| 4. Thiếu dữ liệu | Thống kê NaN; đổi thiếu ở trường chọn nhiều thành chuỗi rỗng; suy luận WorkExp bằng 0 trong một nhóm tuổi và bỏ các dòng còn thiếu; điền `Unknown` cho AISelect/AIAgents. | `filtered_data.csv` → ghi đè cùng tệp | Một số cách xử lý có giả định mạnh; xử lý Unknown còn mâu thuẫn với map ở bước 5. Xem [script 4](../code/share/4_nan_percentages.py#L15), [các trường chọn nhiều](../code/share/4_nan_percentages.py#L32), [WorkExp](../code/share/4_nan_percentages.py#L61), [Unknown](../code/share/4_nan_percentages.py#L70). |
| 5. Mã hóa/nhãn | Gộp giá trị, tạo ordinal/dummy/count, tạo Salary_Class và bỏ cột lương gốc. | `filtered_data.csv` → `processed_data.csv` | Một số quyết định dùng tần suất toàn bộ dữ liệu trước split; ngưỡng nhãn cũng được tính trước split. Xem [script 5](../code/share/5_reduce_values.py#L5), [ngưỡng ngôn ngữ](../code/share/5_reduce_values.py#L267), [tạo nhãn](../code/share/5_reduce_values.py#L767). |
| 6. Chia/điền thiếu | Tách X/y; chia phân tầng; thống kê median/mode lấy trên train; one-hot RemoteWork. | `processed_data.csv` → thư mục `7030` | Imputation chỉ dựa trên train là đúng hướng. Comment đã sửa thành 70:30, khớp `test_size=0.3`; script này vẫn chỉ ghi bộ 70:30. Tái tạo seed 42/stratify và preprocessing hiện hành khớp chính xác cả ba bộ X/y đã lưu, nhưng generator lịch sử cho 60:40/80:20 không có trong commit. Xem [script 6](../code/share/6_train_test.py#L8), [tham số chia](../code/share/6_train_test.py#L11), [điền thiếu](../code/share/6_train_test.py#L20), [đầu ra](../code/share/6_train_test.py#L67). |

## 2. Bảng theo từng cột

Bảng liệt kê 28 cột được giữ sau bước chọn cột (bao gồm trường tạm dùng để lọc/tạo nhãn) và cột nhãn được sinh ra. Tài liệu mô tả kết quả sau lọc là 24 cột; kiểm tra chỉ đọc hiện tại cũng thấy `filtered_data.csv` có 16.050 dòng × 24 cột. 144 cột khác bị bỏ theo hai danh sách trong [script 1](../code/share/1_remove_recommened_cols.py#L16) và [script 1](../code/share/1_remove_recommened_cols.py#L86); mục 3.6 giải thích lựa chọn giảm cột theo nhóm.

| Tên cột | Dữ liệu ban đầu | Vấn đề | Phương pháp xử lý | Lý do lựa chọn | Ưu điểm | Nhược điểm | Phương án thay thế |
|---|---|---|---|---|---|---|---|
| `MainBranch` | Nhóm nghề nghiệp chính, dạng phân loại. | Không cần làm đặc trưng nếu chỉ nhắm nhóm developer chuyên nghiệp. | Chỉ giữ đúng `I am a developer by profession`, rồi xóa cột. [script 2](../code/share/2_filter_na.py#L20) | Xác định quần thể mục tiêu. | Tránh để biến lọc trở thành đặc trưng gần như hằng. | Kết quả chỉ khái quát cho nhóm được giữ; giá trị khác bị loại hoàn toàn. | Nếu muốn dự đoán cho nhiều nghề, giữ nhãn nghề hoặc thiết kế bài toán riêng theo nhóm. |
| `Employment` | Trạng thái/hình thức làm việc, dạng phân loại. | Khác trạng thái có thể có cấu trúc lương khác. | Chỉ giữ giá trị khớp chính xác `Employed`, sau đó xóa cột. [script 2](../code/share/2_filter_na.py#L33) | Hạn chế vào nhóm người làm công ăn lương theo thiết kế dự án. | Quần thể kết quả dễ mô tả hơn. | Có thể bỏ người có nhiều trạng thái/chuỗi khác; cần xác minh chính xác giá trị trong schema và tần suất bị loại. | Chuẩn hóa trạng thái thành nhóm rõ ràng, hoặc báo cáo riêng theo nhóm việc làm. |
| `CompTotal` | Lương gốc theo tiền tệ do người trả lời khai báo. | Đơn vị tiền tệ khác nhau; đưa thẳng vào X sẽ tiết lộ mục tiêu. | Không đưa vào đặc trưng; xóa sau khi dùng `ConvertedCompYearly`. [script 2](../code/share/2_filter_na.py#L48) | Có cột lương quy đổi dùng làm mục tiêu. | Tránh dùng lương gốc làm biến dự đoán lương. | Không còn kiểm tra được sai số quy đổi từ trường này trong mô hình. | Giữ trong vùng staging chỉ để kiểm tra quy đổi, tuyệt đối loại khỏi X. |
| `Currency` | Mã tiền tệ của `CompTotal`. | Không cùng thang đo; có thể là đại diện mạnh cho quốc gia/lương nếu đưa vào X. | Xóa cùng `CompTotal`. [script 2](../code/share/2_filter_na.py#L49) | Không cần nữa sau khi có lương quy đổi. | Tránh lẫn đơn vị và rò rỉ thông tin nguồn của lương. | Mất khả năng phân tích riêng sai lệch quy đổi theo tiền tệ. | Giữ làm biến kiểm soát/kiểm toán ngoài mô hình, hoặc tạo đặc trưng tỷ giá chỉ khi có mục tiêu hợp lệ. |
| `ConvertedCompYearly` | Lương năm quy đổi USD, số liên tục. | Có thể thiếu, ngoại lai; là thông tin mục tiêu, không phải X. | Bỏ dòng thiếu; lọc ngoài khoảng 3.000–1.000.000; tạo Salary_Class bằng tertile; rồi xóa cột. [lọc thiếu](../code/share/2_filter_na.py#L13), [ngưỡng lương](../code/share/3_outlier.py#L13), [tạo nhãn](../code/share/5_reduce_values.py#L767) | Chuyển bài toán hồi quy lương thành phân loại thấp/vừa/cao. | Tạo ba lớp tương đối cân bằng trên dữ liệu dùng để tính tertile. | Dùng phân phối cả test để định ngưỡng nhãn; cắt bỏ đuôi lương; mất lượng thông tin liên tục. | Đặt ngưỡng lương theo nghiệp vụ/định nghĩa trước; hoặc tách trước rồi fit ngưỡng trên train và áp vào test. |
| `Salary_Class` (sinh ra) | Không có trong khảo sát gốc; mã 0, 1, 2. | Nhãn phụ thuộc vào ngưỡng lương. | `pd.qcut(q=3, labels=[0,1,2])`; bị tách khỏi X ở bước 6. [script 5](../code/share/5_reduce_values.py#L767), [tách X/y](../code/share/6_train_test.py#L8) | Mục tiêu phân loại ba mức lương. | Nhãn dễ dùng và cân bằng khi tạo bằng quantile. | Ngưỡng không được lưu thành artifact riêng; cần thống nhất ý nghĩa Low/Medium/High và tránh tính từ test. | Ngưỡng cố định có ý nghĩa nghiệp vụ hoặc transformer nhãn fit trên tập huấn luyện/calibration. |
| `Age` | Nhóm tuổi có thứ tự, gồm sáu nhóm và lựa chọn không muốn trả lời. | Dạng chữ; nhóm lớn không có khoảng cách bằng nhau; câu trả lời không rõ có thể thành thiếu. | Bỏ “Prefer not to say”; gộp 55–64 và 65+ thành 55+; mã 0–4. [lọc](../code/share/3_outlier.py#L27), [gộp/mã hóa](../code/share/5_reduce_values.py#L31) | Có thứ tự và liên quan kinh nghiệm/lương. | Gọn, thể hiện thứ tự tổng quát. | Giả định mức chênh giữa các nhóm tương tự; gộp hai nhóm tuổi khác nhau; mất tuổi chính xác. | One-hot nếu không muốn giả định khoảng cách; ordinal giữ đủ sáu bậc; spline/nhóm tuổi rõ hơn nếu kiểm tra được lợi ích. |
| `EdLevel` | Trình độ học vấn, phân loại có thứ tự nhưng các cấp bằng không hoàn toàn đồng nhất. | “Other” không có thứ tự rõ; nhiều bằng cấp bị gom cùng bậc. | Map Primary và Secondary cùng 0; College 1; Associate 2; Bachelor 3; Master 4; Professional 5. Giá trị không map thành NaN, rồi median train. [map](../code/share/5_reduce_values.py#L54), [median](../code/share/6_train_test.py#L36) | Có thứ tự khái quát và dễ đưa vào mô hình số. | Ít cột, có thể diễn giải chiều tăng trình độ. | Professional degree gộp JD/MD/PhD; primary=secondary; median có thể tạo mức chưa từng quan sát. | One-hot cho các cấp danh nghĩa; giữ Other như nhóm riêng; so sánh ordinal với one-hot bằng cross-validation train. |
| `WorkExp` | Số năm kinh nghiệm làm việc, số liên tục. | Thiếu; ngoại lệ; có tương quan mạnh với tuổi và YearsCode. | Bỏ ngoại lệ vượt trần theo Age; nếu thiếu và Age 18–24 thì gán 0, còn thiếu khác thì xóa dòng. [trần](../code/share/3_outlier.py#L43), [điền/xóa thiếu](../code/share/4_nan_percentages.py#L61) | 0 năm có thể hợp lý với một bộ phận người trẻ mới đi làm. | Tránh điền median cho nhóm có lý do nghiệp vụ cụ thể. | Tuổi không chứng minh WorkExp=0; loại các dòng khác có thể tạo selection bias; chưa có chỉ báo missingness. | Median theo train (có thể theo nhóm tuổi), kNN imputer, hoặc median + cờ thiếu; xác minh nhóm 18–24 bằng dữ liệu/định nghĩa. |
| `YearsCode` | Số năm lập trình, liên tục/đếm. | Thiếu; có thể lệch phải; tương quan với Age và WorkExp. | Lọc giá trị vượt trần theo Age; điền median theo Age trên train, fallback median toàn train. [lọc](../code/share/3_outlier.py#L63), [impute](../code/share/6_train_test.py#L21) | Tuổi giúp định vị trung vị hợp lý hơn trung vị toàn mẫu. | Thống kê chỉ lấy từ train; có fallback khi nhóm không có mẫu hữu dụng. | Trần theo tuổi là ngưỡng thủ công; median làm mất độ biến thiên và vẫn không xử lý được quan hệ phi tuyến. | Median train + missing indicator; mô hình hóa thiếu; kiểm tra log/quantile và ngưỡng theo miền. |
| `DevType` | Loại vai trò developer; dữ liệu gốc hiện kiểm tra không có dấu `;`. | Nhiều vai trò cần gom; giá trị “Other” và vai trò mới có thể không map. | Xóa `Student`; map 22 nhãn vào nhóm nghề; giá trị còn lại thành Other; one-hot cuối. [lọc/map](../code/share/5_reduce_values.py#L72), [gộp Other](../code/share/5_reduce_values.py#L99), [one-hot](../code/share/5_reduce_values.py#L760) | Giảm số nhóm nghề và giữ thông tin vai trò. | Dễ giải thích hơn từng nhãn nhỏ. | Mất khác biệt nghề cụ thể; nhóm Management/Data-AI không đồng nhất. | One-hot nguyên bản với nhóm hiếm learned trên train; cho phép một người có nhiều vai trò nếu schema tương lai thể hiện multi-select. |
| `OrgSize` | Bậc số nhân viên, có thứ tự theo khoảng. | Freelancer/sole proprietor bị loại; “I don’t know” không map; khoảng nhóm không đều. | Loại nhãn “Just me”; map 0–6; NaN điền median train. [lọc/map](../code/share/5_reduce_values.py#L107), [median](../code/share/6_train_test.py#L36) | Quy mô tổ chức có thể liên hệ mức lương/cấu trúc nghề. | Mã gọn và có trật tự. | Không đại diện khoảng cách thật (0–19 so với 20–99); loại freelance làm hẹp quần thể; median cho “không biết” giả định như quy mô trung bình. | One-hot nhóm quy mô; giữ “không biết” thành nhóm riêng; phân tích freelance riêng. |
| `ICorPM` | Hai nhóm nghề nghiệp: individual contributor và people manager. | Danh nghĩa nhị phân, có thể thiếu. | Map 0/1; thiếu điền mode train. [map](../code/share/5_reduce_values.py#L125), [mode](../code/share/6_train_test.py#L43) | Hai mức nên mã hóa gọn. | Một cột nhị phân tương đương thông tin với one-hot hai cột. | Mode áp đặt nhóm phổ biến lên người không trả lời; mất tín hiệu không trả lời. | Thêm nhóm Unknown/cờ thiếu hoặc imputer + indicator. |
| `RemoteWork` | Hình thức làm việc, danh nghĩa nhiều mức. | Nhãn dài; thiếu; category lạ có thể bị map thành NaN. | Rút gọn 5 nhãn; mode train để thiếu; one-hot riêng train/test rồi đồng bộ cột. [map](../code/share/5_reduce_values.py#L136), [mode](../code/share/6_train_test.py#L43), [one-hot](../code/share/6_train_test.py#L53) | Các lựa chọn không có thứ tự tự nhiên nên one-hot hợp lý. | Không áp đặt thứ bậc giả giữa remote/hybrid/in-person. | Mode xóa trạng thái thiếu; encoding riêng rẽ có thể bỏ category chỉ xuất hiện ở test. | `OneHotEncoder(handle_unknown="ignore")` trong Pipeline; Unknown riêng nếu có ý nghĩa. |
| `PurchaseInfluence` | Mức ảnh hưởng đến quyết định mua công cụ, từ No đến các lựa chọn Yes khác nhau. | Các câu trả lời không phải thang đo khoảng cách được chuẩn hóa. | Gộp thành 0=No, 1=đề xuất nhưng không mua, 2=ảnh hưởng mua; thiếu mode train. [map](../code/share/5_reduce_values.py#L149), [mode](../code/share/6_train_test.py#L43) | Có trật tự quyền ảnh hưởng gần đúng và giảm số mức. | Gọn; giữ tín hiệu cấp độ ảnh hưởng. | Nhóm hai loại Yes khác nhau; giả định thứ tự và khoảng cách; mode che mất missingness. | One-hot từng lựa chọn; hoặc ordinal có giải thích và so sánh thực nghiệm. |
| `Industry` | Ngành công ty, một lựa chọn phân loại. | Nhiều ngành hiếm; ngành chưa liệt kê hoặc null. | Map thành nhóm (Software, Finance, Internet/IT, ...); nhãn không map thành Other; one-hot cuối. [map/fill](../code/share/5_reduce_values.py#L162), [one-hot](../code/share/5_reduce_values.py#L760) | Giảm chiều và gom ngành gần nhau. | Dễ diễn giải nhóm ngành rộng. | “Other” trộn ngành thật với category chưa biết; nhóm do người viết quyết định; đây là one-hot, không phải multi-hot. | One-hot ngành gốc với nhóm rare học từ train; giữ missing/Other/unknown tách biệt. |
| `ToolCountWork` | Số lượng công cụ dùng trong công việc, số đếm. | Thiếu nhiều hơn một số cột; đuôi phải/giá trị rất lớn. | Clip phía trên ở 50; NaN điền median train. [clip](../code/share/3_outlier.py#L73), [median](../code/share/6_train_test.py#L36) | Giảm ảnh hưởng của giá trị cực lớn và giữ hàng. | Không loại mẫu; giới hạn leverage của đuôi phải. | Mọi giá trị trên 50 bị đồng nhất; median làm co về trung tâm. | Winsorize theo phân vị train, biến đổi log1p, robust model; kiểm tra số dòng bị clip. |
| `Country` | Quốc gia, danh nghĩa nhiều giá trị. | Nhiều nhóm ít mẫu; khác biệt lương theo địa lý; tên có thể không nhất quán. | Chuẩn hóa hai tên quốc gia; giữ nhóm có ít nhất 100 dòng; nhóm hiếm vào Other_HighIncome nếu thuộc danh sách định trước, còn lại Other; one-hot cuối. [ngưỡng](../code/share/5_reduce_values.py#L186), [gộp](../code/share/5_reduce_values.py#L216), [one-hot](../code/share/5_reduce_values.py#L760) | Hạn chế quá nhiều cột thưa nhưng vẫn giữ một số quốc gia đủ mẫu. | Giảm chiều; giữ nhóm địa lý lớn. | Ngưỡng 100 tính trên toàn dữ liệu; danh sách high-income được mã hóa tay; Other trộn nhiều quốc gia. | Nhóm hiếm dựa train, target/frequency encoding chỉ trong CV train; giữ nhóm Unknown riêng; so sánh mô hình bỏ Country. |
| `LanguageHaveWorkedWith` | Danh sách ngôn ngữ phân cách bằng `;`. | Cardinality cao, dữ liệu rỗng và tần suất không đều. | Multi-hot; giữ riêng tỷ lệ ≥3%; phần hiếm thành Lang_Other; tạo Lang_count. [tách](../code/share/5_reduce_values.py#L267), [ngưỡng](../code/share/5_reduce_values.py#L272), [count/Other](../code/share/5_reduce_values.py#L275) | Giữ ngôn ngữ phổ biến và nén đuôi hiếm. | Giảm số cột so với one-hot mọi mục; giữ số lượng tổng quát và cờ hiếm. | Ngưỡng code 3% khác tài liệu ghi `>0.3`; ngưỡng tính trên toàn bộ dữ liệu; ô trống thành toàn 0 có thể lẫn “không dùng” với “không trả lời”. | Học vocabulary trên train; cờ missing riêng; ngưỡng 3%/30% được quyết định và kiểm tra trên validation train. |
| `DatabaseHaveWorkedWith` | Danh sách cơ sở dữ liệu phân cách bằng `;`. | Nhiều loại database, đuôi hiếm; thiếu. | Multi-hot tạm thời; tạo DB_count và 7 cờ nhóm (quan hệ mở/corporate, NoSQL, lightweight, search, analytics, cloud BaaS); bỏ danh sách gốc. [nhóm](../code/share/5_reduce_values.py#L314), [dummy/count](../code/share/5_reduce_values.py#L346), [gộp/bỏ gốc](../code/share/5_reduce_values.py#L352) | Gom theo loại công nghệ để giảm chiều. | Có thể diễn giải hệ sinh thái; giữ tổng lượng database. | Nhóm thủ công có thể bỏ mất danh tính database; count phụ thuộc vào các cờ nhóm và tạo tương quan. | Multi-hot nguyên bản với rare bucket train-only; embedding/feature hashing; so sánh giữ count hay bỏ count. |
| `PlatformHaveWorkedWith` | Danh sách nền tảng/công cụ phân cách bằng `;`. | Rất nhiều nhóm công nghệ không đồng nhất. | Tạo Plat_count và 7 cờ nhóm (cloud, Docker, vận hành/IaC, PaaS/edge, JS tooling, build/package, OS package manager); bỏ gốc. [nhóm](../code/share/5_reduce_values.py#L378), [dummy/count](../code/share/5_reduce_values.py#L422), [gộp/bỏ gốc](../code/share/5_reduce_values.py#L428) | Giảm số biến đầu vào. | Đơn giản hơn danh sách công cụ chi tiết. | Nhóm có thể trộn chức năng khác nhau; công cụ không thuộc nhóm vẫn chỉ có thể đóng góp vào count. | Multi-hot theo từng nền tảng; nhóm hiếm fit trên train; ablation từng nhóm. |
| `WebframeHaveWorkedWith` | Danh sách framework/web platform phân cách bằng `;`. | Cardinality cao; một người có thể dùng nhiều framework. | Web_count và 6 cờ nhóm frontend, backend JS, backend corporate/Python, CMS/legacy; bỏ gốc. [nhóm](../code/share/5_reduce_values.py#L452), [dummy/count](../code/share/5_reduce_values.py#L475), [gộp/bỏ gốc](../code/share/5_reduce_values.py#L481) | Biểu diễn hệ sinh thái thay vì từng nhãn nhỏ. | Dễ giải thích theo vai trò công nghệ. | Mất thông tin framework cụ thể; một công cụ có thể không được nhóm; danh mục do người viết quyết định. | Multi-hot từng framework và rare bucket; đánh giá độ nhạy với các nhóm thủ công. |
| `DevEnvsHaveWorkedWith` | Danh sách môi trường/IDE phân cách bằng `;`. | Danh mục IDE truyền thống và AI-native thay đổi nhanh. | IDE_count và 6 cờ nhóm VS Code, AI-native, JetBrains, enterprise/mobile, terminal/text, notebook; bỏ gốc. [nhóm](../code/share/5_reduce_values.py#L515), [dummy/count](../code/share/5_reduce_values.py#L540), [gộp/bỏ gốc](../code/share/5_reduce_values.py#L546) | Tóm tắt kiểu môi trường phát triển. | Giữ thông tin rộng, số chiều thấp. | Nhóm có thể lỗi thời; cùng một công cụ có nhiều vai trò; count+flag tương quan. | Vocabulary multi-hot train-only; cập nhật taxonomy và kiểm tra theo năm khảo sát. |
| `OpSysPersonal use` | Danh sách hệ điều hành dùng cá nhân. | Có thể trùng/ít liên quan hơn hệ điều hành dùng trong công việc. | Được điền chuỗi rỗng ở bước 4 nhưng bị bỏ ở đầu bước 5. [điền](../code/share/4_nan_percentages.py#L40), [bỏ](../code/share/5_reduce_values.py#L10) | Ưu tiên hệ điều hành làm việc. | Giảm feature trùng/ít liên quan. | Bước điền thiếu trước đó không còn tác dụng; OS cá nhân vẫn có thể dự báo hoặc làm biến nhiễu hữu ích. | Bỏ thẳng trước bước điền; hoặc kiểm tra ablation giữa OS cá nhân và công việc. |
| `OpSysProfessional use` | Danh sách hệ điều hành dùng trong công việc. | Nhiều lựa chọn; thiếu; biến thể hệ điều hành có thể liên quan. | Thiếu thành chuỗi rỗng; tạo OS_count và 6 cờ Windows/Linux/macOS/WSL/mobile/enterprise; bỏ gốc. [điền](../code/share/4_nan_percentages.py#L41), [nhóm](../code/share/5_reduce_values.py#L578), [dummy/count](../code/share/5_reduce_values.py#L596) | Gọn hóa danh sách OS, ưu tiên bối cảnh nghề nghiệp. | Giữ các họ hệ điều hành lớn. | Mất distro/cụ thể; nhóm OS mobile trong môi trường professional có thể cần xác minh; missing thành all-zero. | Multi-hot OS nguyên bản; cờ thiếu; nhóm taxonomy do schema xác nhận. |
| `OfficeStackAsyncHaveWorkedWith` | Danh sách công cụ quản lý công việc/tài liệu phân cách bằng `;`. | Nhiều công cụ, thiếu và nhóm chức năng giao nhau. | Office_count và 6 cờ GitHub, Jira/Confluence, GitLab/DevOps, docs, collaboration, task; bỏ gốc. [điền](../code/share/4_nan_percentages.py#L42), [nhóm](../code/share/5_reduce_values.py#L632), [dummy/count](../code/share/5_reduce_values.py#L668), [gộp/bỏ gốc](../code/share/5_reduce_values.py#L675) | Giảm cột, giữ kiểu công cụ. | Có thể tóm tắt môi trường làm việc. | Tên trong từng nhóm có thể không cùng chức năng; các cờ có thể cùng bật; mất lựa chọn cụ thể. | Multi-hot nguyên bản; nhóm rare trên train; đánh giá từng nhóm với ablation. |
| `AIModelsHaveWorkedWith` | Danh sách mô hình AI phân cách bằng `;`. | Dữ liệu thiếu cao theo ghi chú tài liệu; taxonomy thay đổi nhanh. | Thiếu thành chuỗi rỗng; AI_count và 6 cờ chatbot/Claude/reasoning/fast-search/open-weights/enterprise; bỏ gốc. [điền](../code/share/4_nan_percentages.py#L43), [nhóm](../code/share/5_reduce_values.py#L707), [dummy/count](../code/share/5_reduce_values.py#L735), [gộp/bỏ gốc](../code/share/5_reduce_values.py#L741) | Tóm tắt nhóm mô hình đang dùng. | Ít cột và diễn giải được theo loại mô hình. | Dữ liệu rỗng thành không có cờ, có thể không phân biệt không dùng/không trả lời; nhóm mang tính thời điểm; count tương quan với cờ nhóm. | Giữ Unknown riêng; multi-hot train-only; cập nhật nhóm; so sánh bỏ AI features. |
| `AISelect` | Mức độ dùng AI, dạng phân loại thứ bậc. | Thiếu được thay thành `Unknown` nhưng map không có Unknown. | Map No=0, monthly/infrequent=1, weekly=2, daily=3; Unknown/unmapped thành NaN rồi median train. [map](../code/share/5_reduce_values.py#L236), [impute](../code/share/6_train_test.py#L36) | Có trật tự tần suất dùng. | Gọn và giữ xu hướng mức độ sử dụng. | Giá trị Unknown không còn là nhóm; các khoảng giữa mức không đều; median che giấu tình trạng thiếu. | Thêm Unknown category và one-hot; hoặc ordinal + missing indicator; quyết định theo mục tiêu dự đoán. |
| `AIAgents` | Câu trả lời về sử dụng AI agents, phân loại. | Ghi chú nói có thể gần AISelect nhưng không tương đương hoàn toàn. | Bước 4 điền Unknown, sau đó bước 5 xóa cột. [điền](../code/share/4_nan_percentages.py#L72), [bỏ](../code/share/5_reduce_values.py#L245) | Nhóm quyết định bỏ vì trùng lặp/khó diễn giải. | Bớt cột và giảm nguy cơ thông tin trùng. | Phần điền Unknown là công việc thừa; mất một hành vi AI có thể bổ sung cho AISelect. | Kiểm tra bảng chéo và tương quan; giữ nếu thêm giá trị dự báo khi đánh giá trên validation train. |

## 3. Phân tích các phương pháp

### 3.1 Missing values

| Trường hợp | Cách hiện tại và cơ sở | Ưu điểm | Nhược điểm / thay thế |
|---|---|---|---|
| Thiếu nhãn lương | Xóa dòng không có `ConvertedCompYearly` vì không thể gán lớp mục tiêu đáng tin cậy. [script 2](../code/share/2_filter_na.py#L13) | Không bịa nhãn. | Người không khai lương có thể khác hệ thống với người khai; báo cáo chỉ mô tả nhóm có nhãn. Cần thống kê tỷ lệ và đặc điểm người bị loại. |
| Thiếu danh sách nhiều lựa chọn | Điền chuỗi rỗng, sau đó `get_dummies` tạo toàn 0. [script 4](../code/share/4_nan_percentages.py#L45), [ví dụ Language](../code/share/5_reduce_values.py#L267) | Biểu diễn tự nhiên cho danh sách rỗng; giữ hàng. | Trả lời trống có thể là bỏ qua câu hỏi, không được hỏi hoặc thật sự không dùng. Nên tạo cờ thiếu riêng và so sánh với cách all-zero. |
| Thiếu `WorkExp` | Chỉ nhóm Age 18–24 được gán 0; những dòng còn thiếu sau đó bị xóa. [script 4](../code/share/4_nan_percentages.py#L61) | Dựa trên giả thuyết người trẻ chưa có kinh nghiệm. | Đây là suy diễn chứ không phải dữ kiện; có người trẻ có kinh nghiệm và người lớn chưa trả lời. Xóa phần còn lại có thể lệch mẫu. So sánh median theo train + cờ thiếu và cách hiện tại. |
| Thiếu/unmapped ở biến số | Median train cho YearsCode theo Age rồi median chung; median cho EdLevel, OrgSize, ToolCountWork, AISelect. [script 6](../code/share/6_train_test.py#L21), [script 6](../code/share/6_train_test.py#L36) | Thống kê không dùng tập test; ổn định hơn mean với phân phối lệch. | Median không mô hình hóa missingness và có thể tạo giá trị giữa các mức thứ bậc. Cân nhắc `SimpleImputer(add_indicator=True)`, nhóm Unknown, hoặc imputation có cross-validation. |
| Thiếu biến phân loại đã mã số | Mode train cho ICorPM, PurchaseInfluence, RemoteWork. [script 6](../code/share/6_train_test.py#L43) | Dễ làm, giữ tất cả hàng; chỉ fit trên train. | Gán nhóm phổ biến có thể làm tăng nhân tạo nhóm đó; không phân biệt missing. So sánh cờ missing/Unknown. |
| AISelect/AIAgents Unknown | Bước 4 điền chuỗi `Unknown`; bước 5 map AISelect không khai báo Unknown thành NaN, còn AIAgents bị xóa. [script 4](../code/share/4_nan_percentages.py#L71), [script 5](../code/share/5_reduce_values.py#L236), [script 5](../code/share/5_reduce_values.py#L245) | Không làm pipeline dừng do chuỗi lạ. | Ý định “Unknown là một nhóm riêng” không thành hiện thực với AISelect; điền median làm mất nhãn thiếu. Điền AIAgents rồi xóa là thao tác thừa. |

### 3.2 Outliers và lọc quần thể

| Biến/quy tắc | Đang làm | Cơ sở/ưu điểm | Hạn chế và kiểm tra cần làm |
|---|---|---|---|
| `ConvertedCompYearly` | Giữ khoảng 3.000–1.000.000 USD/năm (hai biên được giữ do dùng `between`). [ngưỡng](../code/share/3_outlier.py#L13), [lọc](../code/share/3_outlier.py#L18) | Nếu ngưỡng được xác định trước theo phạm vi nghiên cứu thì quy tắc dễ tái lập. | Mã không chứng minh phần ngoài ngưỡng là lỗi; có thể loại lương hợp lệ và giới hạn khả năng khái quát. Cần so sánh phân phối, số dòng bị loại theo nhóm và kết quả với/không lọc. |
| `Age` = “Prefer not to say” | Xóa dòng. [script 3](../code/share/3_outlier.py#L28) | Tránh ánh xạ tuổi không xác định vào ordinal. | Không kiểm tra khả năng dùng cờ thiếu/nhóm Unknown; làm hẹp tập áp dụng. |
| `WorkExp` theo Age | Loại nếu vượt trần 8, 20, 30, 40, 50, 55 năm theo nhóm tuổi. [script 3](../code/share/3_outlier.py#L34), [so sánh và loại](../code/share/3_outlier.py#L44) | Có thể bắt lỗi rõ ràng, không dùng một trần chung cho mọi tuổi. | Trần cứng không phải quy tắc thống kê; tuổi là nhóm 10 năm nên một số giá trị hợp lệ có thể bị loại. Nếu Age không map, giới hạn thành NaN và phép so sánh không báo outlier; phải kiểm tra các trường hợp đó. So sánh robust z-score/quantile trên train và rà soát thủ công các giá trị bị loại. |
| `YearsCode` theo Age | Trần 14, 24, 34, 44, 54, 60 năm. [script 3](../code/share/3_outlier.py#L55), [loại](../code/share/3_outlier.py#L64) | Ngăn các giá trị không hợp lý theo tuổi. | Có thể lọc mất người bắt đầu lập trình sớm; không có phân tích sensitivity. Dữ liệu cần có kiểu số; kiểm tra đọc-chỉ-đọc hiện tại cho thấy cột `YearsCode` trong `filtered_data.csv` là `float64`, không có giá trị không chuyển được sang số. |
| `ToolCountWork` | Clip giá trị trên 50, không xóa dòng. [script 3](../code/share/3_outlier.py#L73) | Giữ mẫu, hạn chế ảnh hưởng của đuôi lớn. | Mọi giá trị >50 bị đồng nhất; kiểm tra số dòng bị clip và phân vị trước/sau. Thay thế: log1p hoặc winsorize theo ngưỡng train-only. |

**Lọc quần thể không đồng nghĩa xử lý outlier.** Bước 2 chỉ giữ `MainBranch` và `Employment` khớp chuỗi cụ thể tại [script 2](../code/share/2_filter_na.py#L20) và [script 2](../code/share/2_filter_na.py#L33). Đây là lựa chọn phạm vi nghiên cứu, không nên mô tả như làm sạch lỗi. Báo cáo cần nêu các nhóm bị loại và giới hạn khả năng khái quát.

### 3.3 Gộp giá trị hiếm và không nhất quán

- **Country:** hai tên `Republic of Korea` và `Republic of Moldova` được chuẩn hóa; giữ quốc gia có ít nhất 100 dòng, nhóm còn lại thành Other_HighIncome nếu nằm trong danh sách viết tay, nếu không thì Other. [script 5](../code/share/5_reduce_values.py#L187), [ngưỡng](../code/share/5_reduce_values.py#L195), [hàm nhóm](../code/share/5_reduce_values.py#L216). Ưu điểm là hạn chế cột thưa. Nhược điểm là ngưỡng và danh sách high-income dùng hiểu biết chủ quan, count tính trên toàn bộ dữ liệu trước split, và nhóm Other không đồng nhất.
- **DevType:** danh sách vai trò được gom thành Full-stack, Back-end, Front-end, Mobile, Desktop/Enterprise, Embedded, Architect, Management, DevOps/Infra, Data/AI; mọi nhãn không map thành Other. [script 5](../code/share/5_reduce_values.py#L74), [Other](../code/share/5_reduce_values.py#L103). Bản `filtered_data.csv` được đọc-chỉ-đọc có 0/16.050 dòng DevType chứa dấu `;`, vì vậy ánh xạ đơn trị phù hợp với file này; cần kiểm tra lại nếu thay nguồn/năm khảo sát.
- **Industry:** một số ngành được gộp thủ công; mọi giá trị không map thành Other. [script 5](../code/share/5_reduce_values.py#L162), [fallback](../code/share/5_reduce_values.py#L181). Lỗi chính tả, nhãn mới và missing đều có thể bị trộn vào Other.
- **Language:** giá trị đạt tỷ lệ từ 3% được giữ riêng; dưới 3% vào Lang_Other, còn Lang_count đếm tổng lựa chọn. [script 5](../code/share/5_reduce_values.py#L272), [script 5](../code/share/5_reduce_values.py#L275), [script 5](../code/share/5_reduce_values.py#L288). Đây là feature reduction có chủ đích nhưng tài liệu ghi `>0.3` (30%), khác code mười lần. Cần hỏi nhóm muốn 3% hay 30%.
- **Database/Platform/Webframe/IDE/OS/Office/AI models:** map từng lựa chọn vào nhóm chức năng và tạo cờ 0/1 cùng count. Ví dụ database ở [script 5](../code/share/5_reduce_values.py#L314), platform ở [script 5](../code/share/5_reduce_values.py#L378), web ở [script 5](../code/share/5_reduce_values.py#L452), IDE ở [script 5](../code/share/5_reduce_values.py#L515), OS ở [script 5](../code/share/5_reduce_values.py#L578), Office ở [script 5](../code/share/5_reduce_values.py#L632), AI models ở [script 5](../code/share/5_reduce_values.py#L707). Lợi ích là giảm chiều và dễ kể câu chuyện theo hệ sinh thái; rủi ro là các nhóm chủ quan, mất tên công nghệ cụ thể, và count có quan hệ đại số với cờ nhóm.
- **Tên/nhãn không nhất quán:** `Industry` dùng `map` rồi `fillna("Other")`; Country chỉ thay hai tên cụ thể; DevType cũng đưa tất cả không map thành Other. Các thao tác này bảo đảm dữ liệu không còn chuỗi lạ ở một số cột nhưng có thể che giấu schema drift. Nên so sánh tập nhãn đầu vào với dictionary và ghi riêng số lượng unknown trước khi gộp.

### 3.4 Ordinal Encoding

Ordinal encoding thay nhãn bằng số có thứ tự. Nó phù hợp khi thuộc tính có thứ bậc thực sự, nhưng nhiều mô hình xử lý con số như có khoảng cách định lượng. Trong GaussianNB, giá trị số đi vào ước lượng trung bình/phương sai theo lớp, nên khoảng cách giữa mã có ảnh hưởng trực tiếp.

| Cột | Mã hiện tại | Đánh giá |
|---|---|---|
| Age | 0–4; hai nhóm 55–64 và 65+ gộp thành 55+. [script 5](../code/share/5_reduce_values.py#L31) | Thứ tự hợp lý, nhưng khoảng nhóm tuổi không đều và nhóm cuối bị gộp rộng. So sánh ordinal với one-hot. |
| EdLevel | 0–5; primary/secondary cùng 0; professional 5. [script 5](../code/share/5_reduce_values.py#L54) | Có thứ bậc gần đúng nhưng không phải trục khoảng; bằng nghề nghiệp và học thuật không đồng nhất. “Other” thành missing. One-hot là baseline hợp lý để so sánh. |
| OrgSize | 0–6 theo nhóm quy mô. [script 5](../code/share/5_reduce_values.py#L110) | Thứ tự đúng nhưng khoảng số nhân viên giữa các nhóm rất khác nhau; coi bước tăng 1 là tương đương là giả định mạnh. One-hot hoặc mã log trung điểm nhóm là lựa chọn so sánh. |
| ICorPM | 0/1 cho hai vai trò. [script 5](../code/share/5_reduce_values.py#L125) | Biến danh nghĩa có đúng hai giá trị; binary coding tương đương một cột one-hot, ít rủi ro hơn ordinal nhiều mức. |
| PurchaseInfluence | 0=no, 1=đề xuất nhưng không mua, 2=ảnh hưởng mua. [script 5](../code/share/5_reduce_values.py#L149) | Thứ tự có thể bảo vệ được, nhưng các mức không có khoảng cách đo lường đã xác nhận. One-hot cho năm đáp án gốc là phương án đối chứng. |
| AISelect | 0=không, 1=tháng/ít, 2=tuần, 3=hằng ngày. [script 5](../code/share/5_reduce_values.py#L236) | Thứ tự tần suất hợp lý; cách gom cả “không và không định dùng” với “không nhưng sắp dùng” làm mất ý định tương lai. One-hot hoặc Unknown riêng có thể phù hợp hơn. |

Ordinal encoding **không mặc nhiên tốt hơn** one-hot. Nên so sánh cả hai trên cùng split, giữ test cuối cùng chỉ để đánh giá, chọn cấu hình bằng cross-validation trên train và báo cáo macro-F1/recall từng lớp.

### 3.5 One-Hot và Multi-Hot Encoding

- **One-hot:** một cột danh nghĩa thành nhiều cột chỉ báo 0/1, mỗi hàng thường bật đúng một cột. `DevType`, `Country`, `Industry` được đưa vào `pd.get_dummies` ở [script 5](../code/share/5_reduce_values.py#L758). `RemoteWork` được one-hot sau chia ở [script 6](../code/share/6_train_test.py#L53). Tính phù hợp: không áp đặt thứ bậc giả. Ưu điểm: diễn giải rõ. Nhược điểm: tăng số cột, cột hiếm rất thưa; nếu train/test tạo dummy riêng có thể lệch vocabulary. Thay thế: `OneHotEncoder(handle_unknown="ignore")` fit trong Pipeline trên train.
- **Multi-hot:** với ô chứa danh sách phân cách bằng `;`, mỗi lựa chọn thành một cờ có thể bật đồng thời; `str.get_dummies(sep=";")` được dùng cho Language và các nhóm công nghệ, ví dụ [Database](../code/share/5_reduce_values.py#L346) và [AI models](../code/share/5_reduce_values.py#L735). Phù hợp vì một người có thể dùng nhiều công nghệ. Ưu điểm: bảo toàn sự đồng xuất hiện ở mức cờ; nhược điểm: thưa, nhiều cột và các cờ thường phụ thuộc nhau. Thay thế: vocabulary train-only, rare bucket, feature hashing hoặc embeddings nếu có đủ dữ liệu.
- Trong code có comment gọi `DevType`, `Country`, `Industry` là “Multi-hot”, nhưng `pd.get_dummies` trên các trường đơn trị là one-hot; xem [script 5](../code/share/5_reduce_values.py#L758). Tài liệu cũng gọi Industry là multi-hot tại [filter-data-v1.1.md](../../docs/filter-data-v1.1.md#L97). Nên sửa thuật ngữ để tránh giải thích sai.
- `get_dummies` cả DataFrame trước khi split khiến vocabulary/category support được xác định từ toàn bộ dữ liệu. Riêng RemoteWork được dummy riêng từng phần rồi reindex test theo train; category chỉ có trong test sẽ bị bỏ. Dùng một encoder fit trên train rồi transform test để có schema nhất quán.

### 3.6 Feature Reduction và xử lý kiểu dữ liệu

**Loại cột khảo sát.** Script 1 bỏ danh sách trường gồm ID, câu trả lời về sở thích/nguyện vọng, các khối đánh giá chủ quan, văn bản tự do và hoạt động Stack Overflow/AI không được chọn; danh sách cụ thể ở [script 1, nhóm đầu](../code/share/1_remove_recommened_cols.py#L16) và [script 1, nhóm sau](../code/share/1_remove_recommened_cols.py#L86). Đây là feature selection dựa trên mục tiêu/khả năng giải thích, không phải kiểm định thống kê. Ưu điểm: bớt nhiễu, tránh văn bản tự do nhiều giá trị và bỏ ID. Nhược điểm: quyết định trước có thể loại tín hiệu; không có ablation chứng minh từng khối không hữu ích. Thay thế: đánh giá ablation trong train/CV, permutation importance trên validation train, hoặc regularization; không chọn theo test.

Danh sách dưới đây chép theo đúng literal trong script; tổng cộng 66 + 78 = 144 cột bị bỏ. Phân nhóm bên dưới chỉ nhằm giúp đọc, không hàm ý các trường trong mỗi nhóm tương đương về ý nghĩa.

**Danh sách bỏ thứ nhất (66 cột, vị trí khảo sát 1–86):**

- Định danh, trạng thái/học tập: `ResponseId`, `EmploymentAddl`, `LearnCodeChoose`, `LearnCode`, `LearnCodeAI`, `AILearnHow`.
- Đánh giá/quan điểm công nghệ: `TechEndorseIntro`, `TechEndorse_1`, `TechEndorse_2`, `TechEndorse_3`, `TechEndorse_4`, `TechEndorse_5`, `TechEndorse_6`, `TechEndorse_7`, `TechEndorse_8`, `TechEndorse_9`, `TechEndorse_13`, `TechEndorse_13_TEXT`, `TechOppose_1`, `TechOppose_2`, `TechOppose_3`, `TechOppose_5`, `TechOppose_7`, `TechOppose_9`, `TechOppose_11`, `TechOppose_13`, `TechOppose_16`, `TechOppose_15`, `TechOppose_15_TEXT`.
- Điểm hài lòng và văn bản mở: `JobSatPoints_1`, `JobSatPoints_2`, `JobSatPoints_3`, `JobSatPoints_4`, `JobSatPoints_5`, `JobSatPoints_6`, `JobSatPoints_7`, `JobSatPoints_8`, `JobSatPoints_9`, `JobSatPoints_10`, `JobSatPoints_11`, `JobSatPoints_13`, `JobSatPoints_14`, `JobSatPoints_15`, `JobSatPoints_16`, `JobSatPoints_15_TEXT`.
- Khác và các trường lựa chọn/nguyện vọng công nghệ: `AIThreat`, `NewRole`, `ToolCountPersonal`, `LanguageChoice`, `LanguageWantToWorkWith`, `LanguageAdmired`, `LanguagesHaveEntry`, `LanguagesWantEntry`, `DatabaseChoice`, `DatabaseWantToWorkWith`, `DatabaseAdmired`, `DatabaseHaveEntry`, `DatabaseWantEntry`, `PlatformChoice`, `PlatformWantToWorkWith`, `PlatformAdmired`, `PlatformHaveEntry`, `PlatformWantEntry`, `WebframeChoice`, `WebframeWantToWorkWith`, `WebframeAdmired`.

**Danh sách bỏ thứ hai (78 cột, vị trí khảo sát 87–172):**

- Văn bản mở Webframe/DevEnvs: `WebframeHaveEntry`, `WebframeWantEntry`, `DevEnvsChoice`, `DevEnvsWantToWorkWith`, `DevEnvsAdmired`, `DevEnvHaveEntry`, `DevEnvWantEntry`.
- Nhánh Stack Overflow tags và công cụ cộng tác không giữ: `SOTagsHaveWorkedWith`, `SOTagsWantToWorkWith`, `SOTagsAdmired`, `SOTagsHaveEntry`, `SOTagsWant Entry`, `OfficeStackAsyncWantToWorkWith`, `OfficeStackAsyncAdmired`, `OfficeStackHaveEntry`, `OfficeStackWantEntry`, `CommPlatformHaveWorkedWith`, `CommPlatformWantToWorkWith`, `CommPlatformAdmired`, `CommPlatformHaveEntr`, `CommPlatformWantEntr`.
- Lựa chọn/nguyện vọng/văn bản mở AI models: `AIModelsChoice`, `AIModelsWantToWorkWith`, `AIModelsAdmired`, `AIModelsHaveEntry`, `AIModelsWantEntry`.
- Hoạt động Stack Overflow: `SOAccount`, `SOVisitFreq`, `SODuration`, `SOPartFreq`, `SO_Dev_Content`, `SO_Actions_1`, `SO_Actions_16`, `SO_Actions_3`, `SO_Actions_4`, `SO_Actions_5`, `SO_Actions_6`, `SO_Actions_9`, `SO_Actions_7`, `SO_Actions_10`, `SO_Actions_15`, `SO_Actions_15_TEXT`, `SOComm`, `SOFriction`.
- Thái độ, kế hoạch, giải thích về AI: `AISent`, `AIAcc`, `AIComplex`, `AIToolCurrently partially AI`, `AIToolDon't plan to use AI for this task`, `AIToolPlan to partially use AI`, `AIToolPlan to mostly use AI`, `AIToolCurrently mostly AI`, `AIFrustration`, `AIExplain`.
- Nhánh AI agent, văn bản mở và JobSat: `AIAgentChange`, `AIAgent_Uses`, `AgentUsesGeneral`, `AIAgentImpactSomewhat agree`, `AIAgentImpactNeutral`, `AIAgentImpactSomewhat disagree`, `AIAgentImpactStrongly agree`, `AIAgentImpactStrongly disagree`, `AIAgentChallengesNeutral`, `AIAgentChallengesSomewhat disagree`, `AIAgentChallengesStrongly agree`, `AIAgentChallengesSomewhat agree`, `AIAgentChallengesStrongly disagree`, `AIAgentKnowledge`, `AIAgentKnowWrite`, `AIAgentOrchestration`, `AIAgentOrchWrite`, `AIAgentObserveSecure`, `AIAgentObsWrite`, `AIAgentExternal`, `AIAgentExtWrite`, `AIHuman`, `AIOpen`, `JobSat`.

Các tên có cách viết khác thường như `SOTagsWant Entry`, `CommPlatformHaveEntr` và `AIToolCurrently partially AI` được giữ nguyên chính tả theo code; không tự sửa schema trong tài liệu phân tích.

**Giảm chiều trong các trường chọn nhiều.** Việc gom nhóm Database/Platform/Webframe/IDE/OS/Office/AI và gộp ngôn ngữ hiếm làm giảm số đặc trưng so với one-hot mọi giá trị. Đây không phải PCA/LDA; các cờ nhóm vẫn có thể chồng lấn, còn các biến count được tạo thêm. Cần đo số cột trước/sau từng khối và kiểm tra coverage: công nghệ nào không thuộc group nào có bị mất hoàn toàn hay chỉ còn trong count.

**Phân loại numeric/categorical tự động ở script 1.** Script lấy cột numeric theo dtype; cột categorical được xem là multi-answer nếu bất kỳ giá trị không thiếu nào có dấu `;`. [script 1](../code/share/1_remove_recommened_cols.py#L188). Cách này tiện cho khảo sát nhưng dựa vào nội dung mẫu: biến multi-select có thể không có dấu `;` ở mẫu hiện tại, hoặc văn bản đơn có dấu đó. Nên dùng schema/danh sách cột khai báo rõ và assert dtype/giá trị hợp lệ.

**Số liệu thực tế cho tập 70% train.** Đọc `src/datasets/7030/X_train70.csv` cho thấy 11.181 dòng × 144 cột, 136 cột `int64`, 8 cột `float64`; kiểm tra giá trị nhận thấy 128 cột chỉ chứa 0/1 và 16 cột ordinal/count: Age, EdLevel, WorkExp, YearsCode, OrgSize, PurchaseInfluence, ToolCountWork, AISelect, Lang_count, DB_count, Plat_count, Web_count, IDE_count, OS_count, Office_count, AI_count. Đây là quan sát ở split cụ thể, không thay thế kiểm tra tất cả split/phiên bản dữ liệu.

## 4. Kiểm tra Data Leakage

| Bước | Dùng thông tin nào? | Đánh giá rò rỉ | Cách làm chặt chẽ hơn |
|---|---|---|---|
| Lọc dòng thiếu target, đối tượng và ngưỡng lương | Salary/field của từng dòng trước split. [script 2](../code/share/2_filter_na.py#L13), [script 3](../code/share/3_outlier.py#L18) | Không nhất thiết là leakage nếu đây là định nghĩa quần thể/điều kiện hợp lệ được xác định trước. Tuy nhiên kết quả chỉ đại diện mẫu sau lọc; nếu chọn ngưỡng sau khi xem toàn bộ kết quả thì có selection bias. | Định nghĩa ngưỡng trước; báo cáo số dòng và đặc điểm bị loại; không dùng test để chọn ngưỡng. |
| Tạo `Salary_Class` bằng `qcut` | Toàn bộ `ConvertedCompYearly`, bao gồm giá trị của hàng sau này thuộc test. [script 5](../code/share/5_reduce_values.py#L767) | **Rò rỉ phân phối mục tiêu vào định nghĩa nhãn.** Không phải lương gốc được đưa thẳng vào X, vì cột lương bị drop; nhưng ranh giới lớp test đã chịu ảnh hưởng từ test. | Tốt nhất chọn ngưỡng có ý nghĩa nghiệp vụ trước. Nếu cần tertile, chia hàng trước, fit hai cutpoint trên lương train rồi áp cutpoint đó cho test; test khi ấy có thể không cân bằng tuyệt đối. Dùng tập calibration độc lập nếu cần vừa cố định ranh giới vừa phân tầng. |
| Gộp Country theo tần suất | `value_counts()` toàn bộ `filtered_data.csv` trước split. [script 5](../code/share/5_reduce_values.py#L194) | Rò rỉ thông tin phân phối X của test vào quyết định giữ quốc gia nào; thường nhẹ hơn leakage nhãn nhưng vẫn không phải quy trình inductive. | Split trước; xác định tập country phổ biến từ train; giá trị lạ trong test thành Other/Unknown. |
| Chọn Language từ tần suất | `lang.mean()` và ngưỡng 3% trên toàn dữ liệu trước split. [script 5](../code/share/5_reduce_values.py#L269), [script 5](../code/share/5_reduce_values.py#L272) | Dùng phân phối X_test cho feature selection/vocabulary. | Fit vocabulary/rare bucket trên train trong transformer; chỉ transform test. |
| Các one-hot DevType/Country/Industry | `get_dummies` trên toàn DataFrame trước split. [script 5](../code/share/5_reduce_values.py#L760) | Schema biết category xuất hiện ở test. Không trực tiếp dùng nhãn test để fit trọng số, nhưng vẫn làm quy trình đánh giá không hoàn toàn tách biệt; cột chỉ có ở test có thể toàn 0 trong train. | Fit `OneHotEncoder` từ train, `handle_unknown="ignore"`. |
| Imputation trong script 6 | Median/mode và median theo Age chỉ tính từ X_train, rồi dùng cho cả hai tập. [script 6](../code/share/6_train_test.py#L21), [script 6](../code/share/6_train_test.py#L38), [script 6](../code/share/6_train_test.py#L45) | **Không thấy dùng thống kê X_test để impute.** Đây là điểm làm đúng. | Đưa imputer vào Pipeline để đảm bảo điều này trong CV và khi fit lại. |
| RemoteWork encoding | `get_dummies` riêng train và test, sau đó reindex test theo train. [script 6](../code/share/6_train_test.py#L53), [script 6](../code/share/6_train_test.py#L57) | Không thấy test được dùng để fit model, nhưng category test-only bị loại khỏi X_test. Đây chủ yếu là mất thông tin/schema mismatch, không phải leakage từ nhãn. | Dùng encoder fit train/transform test với xử lý unknown có chủ đích. |
| Chia train/test | `stratify=y`, `random_state=42`, `test_size=0.3`. [script 6](../code/share/6_train_test.py#L11) | Stratify hợp lý nếu nhãn được định nghĩa trước một cách độc lập; hiện nhãn được tạo bằng qcut toàn bộ dữ liệu nên không loại bỏ leakage trước đó. | Tách raw rows trước các phép học từ dữ liệu; lặp cùng quy trình trong CV. |
| Chọn cột thủ công | Danh sách drop cố định trong mã. [script 1](../code/share/1_remove_recommened_cols.py#L16), [script 1](../code/share/1_remove_recommened_cols.py#L86) | Không tự thân leakage nếu quyết định được chốt trước khi xem test. Nếu danh sách được sửa nhiều lần theo kết quả test thì có nguy cơ overfit test do quyết định của người phân tích. | Chốt danh sách theo domain/train; mọi quyết định lặp lại dùng CV train. |

### Pipeline đề xuất cho lần làm lại

`Pipeline` và `ColumnTransformer` phù hợp để mọi phép học từ X chỉ được `fit` trên từng training fold. Ví dụ khung cho các cột thô một giá trị:

```python
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.naive_bayes import GaussianNB
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

numeric_pipe = Pipeline([
    ("imputer", SimpleImputer(strategy="median", add_indicator=True)),
])
categorical_pipe = Pipeline([
    ("imputer", SimpleImputer(strategy="most_frequent")),
    ("onehot", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
])
preprocess = ColumnTransformer([
    ("numeric", numeric_pipe, numeric_columns),
    ("categorical", categorical_pipe, nominal_columns),
], remainder="drop")
model = Pipeline([
    ("preprocess", preprocess),
    ("classifier", GaussianNB()),
])
```

Đây là khung minh họa, không thay thế việc khai báo đúng `numeric_columns`/`nominal_columns`. Ordinal columns cần `OrdinalEncoder` với thứ tự categories đã xác định; chuỗi nhiều lựa chọn cần transformer riêng có vocabulary học trong `fit` trên train. GaussianNB cần mảng dense, do đó ví dụ dùng `sparse_output=False`; với số chiều lớn cần theo dõi bộ nhớ.

`Pipeline` trên X không tự ngăn leakage khi tạo nhãn. Salary_Class cần xử lý riêng: ưu tiên cutpoint nghiệp vụ định trước; nếu dùng tertile, chia rows trước rồi tính cutpoints trên lương train và áp cho test. Không tính quantile, tần suất rare threshold, vocabulary hoặc feature selection trên cả train+test. Dò tham số/chọn phương án bằng stratified cross-validation bên trong train; dùng test cuối đúng một lần.

## 5. Gaussian Naive Bayes có phù hợp không?

GaussianNB dùng giả định: trong mỗi lớp mục tiêu, từng đặc trưng có phân phối Gaussian riêng; đồng thời các đặc trưng độc lập có điều kiện khi đã biết lớp. Với mỗi lớp, mô hình ước lượng trung bình và phương sai từng cột rồi nhân các likelihood. Thuật toán nhanh, hợp làm baseline và chấp nhận đặc trưng số, nhưng “đặc trưng là số” không có nghĩa “GaussianNB phù hợp”.

### Dữ liệu số và nhị phân

Trong X train 70%, 128/144 cột là nhị phân; chúng chủ yếu là one-hot/multi-hot. GaussianNB vẫn có thể tính Gaussian density trên 0/1, nhưng dữ liệu Bernoulli rời rạc không phải phân phối Gaussian liên tục. BernoulliNB có likelihood phù hợp hơn cho các cờ 0/1. 16 cột khác là ordinal hoặc count, phù hợp với xử lý Gaussian hơn ở mức khái quát nhưng vẫn cần xem hình dạng phân phối.

Có 8 cột float64 và 136 int64; trong đó kiểu dtype không cho biết biến là continuous hay categorical. Ví dụ `Age=0..4` là mã bậc, còn `Lang_count` là count; cả hai đang là số nhưng ngữ nghĩa khác. Chuẩn hóa tuyến tính không tự làm dữ liệu nhị phân/ordinal thành Gaussian và không sửa phụ thuộc giữa biến.

### Độ lệch và tính chuẩn

Thống kê mô tả được tính trên riêng X_train 70% theo từng lớp, cho 16 cột không nhị phân:

| Lớp | Số mẫu train | Số biến ordinal/count có skewness tuyệt đối > 1 | Có skewness tuyệt đối > 2 | Trung vị skewness tuyệt đối |
|---|---:|---:|---:|---:|
| 0 (thấp) | 3.730 | 9/16 | 1/16 | 1,095 |
| 1 (trung bình) | 3.725 | 6/16 | 1/16 | 0,940 |
| 2 (cao) | 3.726 | 6/16 | 1/16 | 0,696 |

Skewness cho thấy một số biến lệch, đặc biệt trong lớp thấp; nó **không phải** kiểm định chuẩn và không chứng minh toàn bộ các cột khác phi chuẩn. Counts có nhiều số nguyên nhỏ/giá trị 0, thường là phân phối rời rạc hoặc zero-inflated. Để kết luận kỹ hơn cần histogram/ECDF/QQ plot theo lớp, xem phương sai theo lớp và kiểm tra độ ổn định qua các split. Không nên dùng kiểm định normality hàng loạt với mẫu lớn làm tiêu chuẩn duy nhất vì sai khác nhỏ cũng dễ có ý nghĩa thống kê.

### Tương quan và độc lập có điều kiện

Tính ma trận Pearson trên X_train riêng từng lớp cho thấy số cặp đặc trưng có |r| > 0,5 là 56 ở lớp 0, 42 ở lớp 1, 53 ở lớp 2; mỗi lớp có 2 cặp |r| > 0,8. Những cặp đứng đầu lặp lại ở cả ba lớp:

| Cặp đặc trưng | Tương quan theo lớp 0 / 1 / 2 |
|---|---|
| `WorkExp` – `YearsCode` | 0,879 / 0,872 / 0,883 |
| `Age` – `WorkExp` | 0,822 / 0,848 / 0,862 |
| `Age` – `YearsCode` | 0,753 / 0,786 / 0,795 |
| `AI_count` – `AI_Reasoning` | 0,766 / 0,769 / 0,771 |

Đây là bằng chứng thực tế chống lại giả định độc lập có điều kiện: tuổi, kinh nghiệm đi làm và năm lập trình liên quan mạnh; AI_count được tạo từ danh sách AI nên liên hệ với các cờ nhóm là có tính cấu trúc. Pearson chỉ đo quan hệ tuyến tính và không phát hiện mọi phụ thuộc; tương quan không chứng minh nhân quả. Tuy nhiên, độc lập tuyệt đối là giả định quá mạnh cho bộ đặc trưng này.

### Kết luận về độ phù hợp và lựa chọn đối chứng

GaussianNB hợp làm baseline nhanh, nhưng không phải mô hình khớp tự nhiên nhất cho 128 cờ nhị phân, nhiều count lệch và các đặc trưng tương quan. Không cần bỏ GaussianNB khỏi nhiệm vụ; nên mô tả rõ đây là baseline và đo macro-F1/recall từng lớp. Để kiểm tra tính phù hợp, chạy thí nghiệm phụ trên cùng split và chỉ fit train:

- BernoulliNB trên 128 cờ nhị phân, so với GaussianNB trên cùng cờ.
- GaussianNB chỉ trên nhóm numeric/ordinal/count, để xem cờ nhị phân có làm giảm kết quả không.
- Một biến thể mixed (Bernoulli likelihood cho cờ, Gaussian likelihood cho continuous/count) nếu nhóm đủ thời gian triển khai và kiểm thử.
- So sánh với MultinomialNB chỉ khi biểu diễn đầu vào là counts/non-negative và giả định sự kiện đếm phù hợp; không coi đây là thay thế tự động cho toàn bộ ordinal data.
- Ablation bỏ các count suy ra từ nhóm dummy (ví dụ AI_count) để đo ảnh hưởng của đặc trưng phụ thuộc.

Chọn theo cross-validation trên train, dùng macro-F1, recall mỗi lớp và confusion matrix; không chọn theo test rồi báo chính test đó như đánh giá độc lập.

## 6. Các thí nghiệm cần chạy để xác minh

1. **Kiểm tra outlier:** đếm số dòng bị loại theo từng ngưỡng, vẽ phân phối trước/sau và đối chiếu thủ công các giá trị sát/vượt ngưỡng; báo cáo kết quả trên cùng split với/không cắt.
2. **Kiểm tra missingness:** so sánh tỷ lệ thiếu theo lớp lương, tuổi, quốc gia, nghề; so sánh WorkExp hiện tại với median train + missing indicator và với cách giữ Unknown.
3. **Kiểm tra rare grouping:** đối chiếu ngưỡng Language 3% và 30%, nhóm Country 100 với vài ngưỡng hợp lý; thống kê tỷ lệ mẫu/giá trị bị đưa vào Other và so sánh trên validation trong train.
4. **Kiểm tra encoding:** so sánh ordinal với one-hot cho Age/EdLevel/OrgSize/PurchaseInfluence/AISelect; so sánh Industry one-hot và nhóm hiện tại; giữ đúng cùng partition và không dùng test để chọn.
5. **Kiểm tra leakage:** lập lại pipeline split-first; fit imputer, encoder, rare-category threshold và feature selector chỉ trên train/CV; với lương, dùng ngưỡng nghiệp vụ cố định hoặc ngưỡng train-only.
6. **Kiểm tra Gaussian:** vẽ histogram/QQ theo lớp cho 16 cột ordinal/count; ma trận tương quan trong lớp và kiểm tra quan hệ phi tuyến; so sánh GaussianNB/BernoulliNB/mixed baseline bằng macro-F1, recall lớp trung bình và thời gian.
7. **Kiểm tra ổn định:** chạy nhiều random seeds hoặc stratified cross-validation trên phần train. Bộ test cuối giữ nguyên, không dùng để quyết định threshold hoặc encoding.

Các con số skew/correlation ở mục 5 là mô tả trên train 70% hiện có; các thí nghiệm trên chưa được chạy trong nhiệm vụ tạo tài liệu này. Không thể kết luận ngưỡng nào tốt nhất hoặc biến thể NB nào thắng nếu chưa chạy chúng.

## 7. Câu hỏi giảng viên có thể hỏi và câu trả lời mẫu

**Hỏi: Vì sao không điền mọi giá trị thiếu bằng 0?**  
Trả lời: 0 có ý nghĩa thật với cờ dùng công nghệ và có thể biểu diễn danh sách rỗng, nhưng 0 không có ý nghĩa cho số năm kinh nghiệm hay học vấn. Với cột chọn nhiều, dữ liệu trống cũng có thể là không trả lời. Vì vậy phải chọn theo ngữ nghĩa, thêm cờ missing khi cần và chỉ fit thống kê impute trên train.

**Hỏi: Vì sao điền YearsCode theo median của nhóm tuổi?**  
Trả lời: Tuổi liên quan đến thời gian có thể lập trình nên median theo nhóm có thể hợp lý hơn median chung. Tuy nhiên đây vẫn là giả định; cần so sánh với median chung và missing indicator bằng cross-validation, không tuyên bố là tối ưu nếu chưa thử.

**Hỏi: Dùng `stratify=y` có loại bỏ data leakage không?**  
Trả lời: Không. Stratify chỉ giữ tỷ lệ lớp tương tự giữa train và test. Ở pipeline hiện tại, tertile được tính trước khi chia từ toàn bộ lương, nên test đã góp phần xác định nhãn. Cần cố định ngưỡng từ nghiệp vụ hoặc chia trước và fit cutpoint trên train.

**Hỏi: Vì sao gộp nhóm quốc gia/công nghệ hiếm?**  
Trả lời: One-hot cho mỗi nhãn hiếm tạo cột rất thưa, ước lượng kém ổn định và tăng chiều. Gộp giúp giảm chiều nhưng làm mất khác biệt giữa các nhãn; cần học ngưỡng từ train, ghi rõ ngưỡng và kiểm tra độ nhạy.

**Hỏi: GaussianNB có phù hợp với dữ liệu này không?**  
Trả lời: Có thể dùng làm baseline vì đầu vào số và mô hình chạy nhanh, nhưng 128/144 biến là nhị phân, một số count lệch, và có các cặp kinh nghiệm/tuổi tương quan mạnh trong từng lớp. Các điểm này vi phạm hoặc làm yếu giả định Gaussian và độc lập có điều kiện. Vì thế cần so sánh với BernoulliNB trên cờ nhị phân hoặc biến thể hỗn hợp, không khẳng định GaussianNB là lựa chọn tối ưu.

**Hỏi: Có chuẩn hóa các biến không?**  
Trả lời: Chuẩn hóa không biến dữ liệu nhị phân thành Gaussian và không khử tương quan. GaussianNB lý tưởng có tính gần bất biến với đổi tỷ lệ tuyến tính từng cột, nhưng tham số `var_smoothing` có thể phụ thuộc thang đo. Chỉ nên thử chuẩn hóa như một thí nghiệm train-only, không áp dụng mặc định.

**Hỏi: Vì sao bỏ `AIAgents` nhưng lại điền Unknown trước đó?**  
Trả lời: Trong code hiện tại bước điền xảy ra trước bước bỏ cột nên không ảnh hưởng mô hình; đó là thao tác thừa. Cần kiểm tra xem AIAgents có bổ sung thông tin cho AISelect không trước khi quyết định giữ/bỏ, và nếu bỏ thì bỏ trước bước điền.

**Hỏi: Kết quả áp dụng cho ai?**  
Trả lời: Chỉ cho người trả lời có lương năm quy đổi nằm trong giới hạn đã chọn, khai báo là developer chuyên nghiệp và có trạng thái Employment khớp `Employed`, sau các quy tắc tuổi/kinh nghiệm. Không thể suy rộng tự động sang freelancer, người không khai lương hay toàn bộ developer.

## 8. Kết luận

Quy trình có một số lựa chọn hợp lý: bỏ ResponseId và trường mục tiêu khỏi X, dùng one-hot cho biến danh nghĩa, dùng `stratify`, và tính median/mode chỉ từ train. Tuy nhiên không nên coi mọi quyết định hiện tại là đã được chứng minh. Những điểm cần ưu tiên là tách trước mọi bước học từ phân phối dữ liệu, sửa ranh giới Salary_Class để không dùng lương test, kiểm tra lại các ngưỡng outlier, làm rõ ngữ nghĩa missing, đồng bộ tài liệu với mã và đánh giá độ nhạy của các nhóm thủ công.

GaussianNB có thể giữ làm baseline theo nhiệm vụ, nhưng đặc trưng nhị phân chiếm phần lớn và tương quan có điều kiện thấy rõ trong train. Vì vậy báo cáo nên nêu hạn chế và so sánh một thí nghiệm Bernoulli/mixed bằng validation train. Không kết luận mô hình hay quy tắc tiền xử lý nào tốt nhất trước khi chạy các kiểm tra ở mục 6.

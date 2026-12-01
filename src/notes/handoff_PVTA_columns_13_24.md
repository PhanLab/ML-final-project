# Bàn giao phần xử lý PVTA: các cột 13–24 (Toàn bộ do Github copilot sinh để t nắm rõ nhiệm vụ)

## 1. Tổng quan nhiệm vụ

PVTA phụ trách chuẩn hóa, rút gọn nhãn và mã hóa các cột 13–24 trong dữ liệu Stack Overflow Developer Survey 2025. Phần việc này không thay thế nhiệm vụ của TH ở các cột 1–12, cũng không thay thế nhiệm vụ của TA về xử lý NaN toàn bộ dữ liệu, tạo nhãn tertile, chia train/test và giảm chiều.

Tệp đầu vào mặc định là `src/datasets/filtered_data.csv`, một tệp CSV (tệp văn bản phân tách bằng dấu phẩy) hiện có **16.050 hàng × 24 cột** sau quy trình lọc lần một. Các tập lệnh PVTA không ghi đè tệp đầu vào; mỗi giai đoạn ghi ra một tệp riêng.

## 2. Danh sách cột phụ trách

| Vị trí | Tên cột | Kiểu dữ liệu trong tệp đầu vào | Vai trò |
|---:|---|---|---|
| 13 | `LanguageHaveWorkedWith` | Văn bản nhiều lựa chọn, ngăn bằng `;` | Ngôn ngữ đã dùng |
| 14 | `DatabaseHaveWorkedWith` | Văn bản nhiều lựa chọn | Cơ sở dữ liệu đã dùng |
| 15 | `PlatformHaveWorkedWith` | Văn bản nhiều lựa chọn | Nền tảng và công cụ đã dùng |
| 16 | `WebframeHaveWorkedWith` | Văn bản nhiều lựa chọn | Khung phần mềm (framework) và công nghệ web đã dùng |
| 17 | `DevEnvsHaveWorkedWith` | Văn bản nhiều lựa chọn | Môi trường phát triển tích hợp (IDE) và trình soạn thảo đã dùng |
| 18 | `OpSysPersonal use` | Văn bản nhiều lựa chọn | Hệ điều hành dùng cá nhân |
| 19 | `OpSysProfessional use` | Văn bản nhiều lựa chọn | Hệ điều hành dùng cho công việc |
| 20 | `OfficeStackAsyncHaveWorkedWith` | Văn bản nhiều lựa chọn | Công cụ cộng tác và tài liệu đã dùng |
| 21 | `AIModelsHaveWorkedWith` | Văn bản nhiều lựa chọn | Mô hình trí tuệ nhân tạo (AI) đã dùng |
| 22 | `AISelect` | Văn bản phân loại đơn | Mức độ dùng công cụ AI |
| 23 | `AIAgents` | Văn bản phân loại đơn | Trạng thái dùng tác nhân AI (AI agents) |
| 24 | `ConvertedCompYearly` | Số thực, USD/năm | Nguồn lương để TA tạo nhãn; không phải predictor |

## 3. Các bước trong quy trình xử lý (pipeline)

### Bước 1: Chuẩn hóa giá trị

Chạy `normalize_cols_13_24.py`. Tập lệnh đọc tệp đầu vào cùng danh mục tham chiếu và tệp JSON ánh xạ (định dạng văn bản có cấu trúc). Tập lệnh chuẩn hóa Unicode (chuẩn mã hóa ký tự), khoảng trắng và dấu phân cách; tách các cột nhiều lựa chọn thành từng mục; áp dụng tên hiển thị đã duyệt; ghi nhật ký kiểm tra gồm giá trị trước/sau và các nhãn cần xem xét.

Tập lệnh chỉ dùng quy tắc lương đã có trong `docs/Filter-data-v1.md`: giữ mức lương trong khoảng bao gồm hai đầu từ 3.000 đến 1.000.000 USD/năm. Giá trị lương không đọc được thành số được giữ để rà soát trong bước này; tập lệnh không tự điền NaN. Trong dữ liệu nền hiện tại (baseline), mọi mức lương đã nằm trong khoảng nên dự kiến không có hàng bị loại.

Sau chuẩn hóa, mã nguồn kiểm tra rằng tên và thứ tự cột được giữ; thứ tự của các hàng còn lại không đổi; mọi cột ngoài PVTA giống hệt tệp đầu vào. Đây là kiểm tra tự động đã được cài đặt trong mã nguồn, nhưng chưa thay cho việc chạy toàn bộ quy trình trên môi trường của nhóm.

### Bước 2: Mã hóa dữ liệu (encoding)

Chạy `encode_cols_13_24.py` trên CSV gốc hoặc truyền CSV đã chuẩn hóa bằng tham số `--input`. Bộ mã hóa (encoder) tạo lược đồ đặc trưng ổn định từ vốn từ vựng của `src/datasets/results.csv`, áp dụng tệp JSON ánh xạ và kiểm tra nhóm giá trị không xác định trước khi ghi tệp đầu ra.

**Mã hóa nhiều nhãn (Multi-Hot Encoding)** dùng cho chín cột nhiều lựa chọn. Mỗi lựa chọn riêng tạo một cột số: giá trị 1 nghĩa là hàng có chọn mục đó, còn 0 nghĩa là không chọn. Cách này phù hợp vì một người có thể đồng thời dùng, chẳng hạn, Python, JavaScript và SQL. Nếu mã hóa cả chuỗi `Python;JavaScript;SQL` thành một nhóm giá trị duy nhất, sẽ phát sinh rất nhiều tổ hợp ít gặp và mô hình khó khái quát sang tổ hợp mới.

**Mã hóa một nhãn thành các cột 0/1 (One-Hot Encoding)** dùng cho `AISelect` và `AIAgents`. Mỗi đáp án được chuyển thành một cột bật/tắt. Các trạng thái “No”, “plan”, “daily” và chỉ dùng copilot/autocomplete không tạo thành một thang thứ bậc đơn giản có khoảng cách rõ ràng, vì vậy không mặc định dùng mã hóa thứ bậc (Ordinal Encoding).

Chuỗi rỗng tường minh trong DataFrame tạo véc-tơ toàn số 0. NaN được giữ thành NaN trên cả nhóm đặc trưng để TA xử lý, không tự điền. `Unknown` là nhóm giá trị riêng trong hai cột phân loại đơn; nó không phải NaN. Nhãn không có trong lược đồ làm encoder dừng và báo lỗi để nhóm duyệt, thay vì âm thầm bỏ mất thông tin.

### Bước 3: Chuẩn hóa số sau khi có train/test

Trong 12 cột PVTA, chỉ `ConvertedCompYearly` là số thực; đây là nguồn tạo nhãn tertile nên không được đưa vào X hoặc dùng để khớp bộ chuẩn hóa như một đặc trưng dự đoán. Hiện không có đặc trưng dự đoán dạng số thuộc phạm vi PVTA cần chuẩn hóa.

`numeric_scaler.py` cung cấp `TrainingOnlyNumericScaler` cho trường hợp sau này TA chọn đặc trưng dự đoán dạng số. Chỉ khớp bộ chuẩn hóa trên `X_train`; sau đó dùng chính bộ chuẩn hóa đó để biến đổi tập kiểm định (validation) và tập kiểm tra (test). Không tính giá trị trung bình, độ lệch chuẩn, giá trị nhỏ nhất/lớn nhất, trung vị hoặc khoảng tứ phân vị (IQR) từ test. Bộ chuẩn hóa từ chối `ConvertedCompYearly` và từ chối dữ liệu huấn luyện còn NaN để không làm thay nhiệm vụ của TA. `log1p` chỉ bật có chủ đích cho đặc trưng dự đoán thỏa miền xác định, hoặc dùng trên bản sao phục vụ phân tích khám phá dữ liệu (EDA); không áp dụng lên lương dùng tạo nhãn.

## 4. Giải thích `ConvertedCompYearly`

`ConvertedCompYearly` là mức lương năm đã quy đổi sang USD. Trên dữ liệu nền hiện tại: giá trị nhỏ nhất 3.000; Q1 48.266,75; trung vị 81.210; trung bình 98.755,84; Q3 127.616; P90 185.989; P95 232.514,75; P99 400.000; giá trị lớn nhất 1.000.000. Có 89 giá trị trên 500.000; không có giá trị âm, bằng 0, dưới 3.000 hoặc trên 1.000.000 trong tệp đã lọc.

Tài liệu lọc lần một đã giới hạn lương trong `[3.000, 1.000.000]`; vì vậy việc không thấy giá trị ngoài khoảng ở baseline không chứng minh CSV khảo sát gốc không có các giá trị đó. Các mức rất cao cần xem xét ngữ cảnh nếu phục vụ phân tích, nhưng không tự đặt thêm ngưỡng loại.

TA dùng cột này để tạo nhãn tertile. Nếu giữ lại trong bảng trung gian, phải loại nó khỏi tập đặc trưng dự đoán (predictor) trước khi khớp mô hình; nếu không, mô hình sẽ thấy trực tiếp nguồn của đáp án và gây rò rỉ dữ liệu mục tiêu (data leakage).

## 5. Từ điển đặc trưng và số lượng

Encoder lấy danh mục giá trị từ `results.csv` bằng cùng cách đọc và xử lý pandas như khi chạy thực tế. Schema vừa sinh và CSV đã mã hóa xác nhận các số lượng sau:

| Nhóm | Mã hóa nhiều nhãn (Multi-Hot) | Mã hóa một nhãn (One-Hot) | Tổng đặc trưng dự đoán |
|---|---:|---:|---:|
| Schema thực tế từ danh mục `results.csv` | 241 | 13 | **254** |
| Nhóm giá trị quan sát trong tập đã lọc | 241 | 13 | **254** |

Khi encoder đọc `results.csv` bằng pandas và áp dụng đúng logic dựng danh mục trong code, schema có 241 lựa chọn nhiều nhãn, 6 đặc trưng cho `AISelect` và 7 cho `AIAgents`; hai nhóm cuối đã tính `Unknown` mà encoder bổ sung. Tổng cộng schema có 254 đặc trưng dự đoán. Cùng logic đó, filtered dataset cũng có đúng 254 nhóm giá trị; không có cột đặc trưng toàn 0 do lựa chọn vắng mặt. Tài liệu trước đây từng nêu 263 đặc trưng, nhưng con số đó không khớp với schema sinh ra và kết quả chạy thật. Nguyên nhân cụ thể của ước tính cũ chưa được xác minh; vì vậy dùng 254 theo schema/output đã chạy.

Kết quả chạy thực tế có 16.050 hàng, 254 đặc trưng dự đoán và một cột `ConvertedCompYearly` dạng số, tổng cộng **255 cột**. Các tệp `encoded_cols_13_24.csv` và `encoding_schema_13_24.json` đã được tạo và kiểm tra trong lần chạy hiện tại.

Tên đặc trưng có dạng `<column_slug>__<category_slug>`, ví dụ `language_have_worked_with__javascript`. Nếu hai nhãn tạo cùng tên rút gọn (slug), mã nguồn thêm hậu tố hash xác định từ nhãn gốc và kiểm tra không trùng tên.

## 6. Các tệp mã nguồn và tài liệu

| Tệp | Chức năng |
|---|---|
| `src/code/PVTA/data_filtering/normalize_cols_13_24.py` | Chuẩn hóa các giá trị thuộc cột 13–24, chỉ lọc lương theo khoảng đã được tài liệu dự án quy định, tạo nhật ký kiểm tra và xác nhận phần ngoài phạm vi được giữ nguyên. |
| `src/code/PVTA/data_filtering/encode_cols_13_24.py` | Tạo vốn từ vựng và lược đồ ổn định; mã hóa nhiều nhãn và một nhãn; giữ lương dạng số; kiểm tra số hàng, thứ tự, kiểu dữ liệu, NaN, tên đặc trưng và giá trị lạ. |
| `src/code/PVTA/data_filtering/numeric_scaler.py` | Cung cấp bộ chuẩn hóa tái sử dụng; chỉ khớp trên dữ liệu huấn luyện rồi biến đổi các tập khác bằng cùng tham số; không nhận cột lương nguồn nhãn làm đặc trưng dự đoán. |
| `src/code/PVTA/data_filtering/value_mappings_13_24.json` | Lưu mapping có phiên bản, 39 nhãn hiển thị một-một và quy ước mã hóa/giá trị thiếu/giá trị lạ. |
| `src/code/PVTA/data_filtering/tests/test_pipeline.py` | Chứa 16 kiểm thử đơn vị theo thư viện `unittest` cho mã hóa, chuẩn hóa, giới hạn lương, lựa chọn hiếm/lạ/rỗng và bộ chuẩn hóa số. |
| `src/notes/analysis_cols_13_24.md` | Phân tích dữ liệu đầu vào, giá trị thiếu, số lượng nhóm, tần suất lựa chọn và phân phối lương. |
| `src/notes/value_mappings_13_24.md` | Giải thích mapping, lựa chọn hiếm, quy tắc đang triển khai và các phương án tương lai. |

## 7. Hướng dẫn chạy

Chạy các lệnh sau từ thư mục gốc repository trong môi trường Python đã có thư viện `pandas` và `numpy`:

```bash
python3 -m unittest discover -s src/code/PVTA/data_filtering/tests -v
python3 src/code/PVTA/data_filtering/normalize_cols_13_24.py
python3 src/code/PVTA/data_filtering/encode_cols_13_24.py \
  --input src/datasets/filtered_data_PVTA_cleaned.csv
```

Đầu vào mặc định của normalizer là `src/datasets/filtered_data.csv`; danh mục đối chiếu là `src/datasets/results.csv`. Normalizer ghi `src/datasets/filtered_data_PVTA_cleaned.csv` và `src/datasets/PVTA_transform_log.csv`. Lệnh encoder ở trên đọc tệp đã chuẩn hóa và ghi `src/datasets/encoded_cols_13_24.csv` cùng `src/datasets/encoding_schema_13_24.json`; hai tệp này đã được tạo và kiểm tra thành công trong lần chạy hiện tại.

Các tệp đầu ra tách khỏi tệp đầu vào để giữ nguyên dữ liệu chung. Không truyền cùng đường dẫn tệp đầu vào, tệp tham chiếu hoặc tệp mapping cho tệp đầu ra. Khi JSON mapping thay đổi sau khi lược đồ đã tạo, encoder yêu cầu xem xét và chỉ dùng `--rebuild-schema` khi đã chủ động duyệt thay đổi.

Sau khi TA tạo nhãn mục tiêu (target) và chia tập huấn luyện/kiểm tra (train/test), loại `ConvertedCompYearly` khỏi X, xử lý giá trị thiếu theo kế hoạch TA, rồi nếu có đặc trưng dự đoán dạng số thì chỉ khớp bộ chuẩn hóa trên tập huấn luyện. Không chạy bước chuẩn hóa trước khi chia dữ liệu.

## 8. Kết quả kiểm thử và pipeline đã chạy

- Đã viết và chạy **16 kiểm thử đơn vị; cả 16 đều đạt** bằng `python3 -m unittest discover -s src/code/PVTA/data_filtering/tests -v`. Danh sách kết quả từng kiểm thử:

| Kiểm thử | Kết quả |
|---|---|
| `test_alias_keys_are_normalized_consistently` | ĐẠT |
| `test_empty_list_is_zero_but_missing_remains_nan` | ĐẠT |
| `test_rare_category_is_preserved_as_its_own_feature` | ĐẠT |
| `test_scope_row_order_and_numeric_output` | ĐẠT |
| `test_single_choice_unknown_is_explicit_category` | ĐẠT |
| `test_unknown_category_fails_without_silent_loss` | ĐẠT |
| `test_documented_salary_bounds_and_abnormal_values` | ĐẠT |
| `test_duplicate_selection_is_removed_once` | ĐẠT |
| `test_normalization_preserves_non_pvta_columns_and_retained_row_order` | ĐẠT |
| `test_whitespace_and_full_width_delimiter_are_normalized_idempotently` | ĐẠT |
| `test_constant_column_and_transform_nan_are_supported` | ĐẠT |
| `test_fit_uses_training_values_and_transform_reuses_parameters` | ĐẠT |
| `test_log1p_rejects_out_of_domain_training_values` | ĐẠT |
| `test_minmax_and_robust_scalers_use_training_statistics` | ĐẠT |
| `test_target_column_is_rejected` | ĐẠT |
| `test_training_nan_is_not_imputed_by_scaler` | ĐẠT |
- Pylance không báo lỗi cho các module/test trong lần kiểm tra gần nhất.
- Máy này không có lệnh `python`; các kiểm thử và tập lệnh pipeline đã chạy thành công bằng lệnh tương đương `python3`.
- Bước chuẩn hóa: 16.050 hàng vào, 16.050 hàng ra; không loại hàng theo ngưỡng lương; không có lương không chuyển được thành số; không có nhãn cần xem xét. Tên/thứ tự 24 cột được giữ; so sánh trực tiếp xác nhận mọi cột ngoài PVTA không đổi và `ConvertedCompYearly` giữ nguyên cả giá trị lẫn thứ tự.
- Nhật ký bước chuẩn hóa có 18.435 nhóm biến đổi giá trị trước/sau và 0 sự kiện rà soát. Bảng tổng kết ghi số hàng-cột bị tác động theo từng cột: Language 7.615; Database 4.169; Platform 6.962; Webframe 0; DevEnvs 10.338; hệ điều hành cá nhân 2.389; hệ điều hành chuyên môn 2.699; OfficeStack 1.178; AIModels 8.245; AISelect 15.669; AIAgents 15.162; salary 0. Tổng 74.426 là phép cộng theo cột, không phải số hàng duy nhất.
- Bước mã hóa: 16.050 hàng vào và ra; 254 đặc trưng dự đoán + một cột số `ConvertedCompYearly`, tổng 255 cột. Schema không có cột lương trong `feature_names`; tên cột không trùng; mọi cột đầu ra có kiểu số; `ConvertedCompYearly` ở đầu ra trùng input theo từng hàng.
- Giá trị thiếu: có 27.306 ô NaN trong 12 cột PVTA trước mã hóa; mặt nạ NaN của từng cột được giữ nguyên sau chuẩn hóa và mã hóa. Đầu ra có 702.875 ô NaN vì mỗi câu trả lời phân loại bị thiếu được mở rộng thành NaN trên nhiều cột one-hot/multi-hot; đây là số ô trong ma trận đặc trưng, không phải số bản ghi thiếu hoặc số hàng mất.
- Đã chạy lại cả hai bước pipeline lần thứ hai; checksum của CSV đã chuẩn hóa, nhật ký, CSV encoded và schema giống hệt lần chạy trước. Điều này xác nhận đầu ra tái lập được với cùng input và mapping.
- Không có đặc trưng nào toàn 0 trong đầu ra hiện tại. Không có nhóm giá trị lạ trong lần chạy này. Lương hiện tại không có giá trị ngoài `[3.000, 1.000.000]`, nên không có hàng bị loại.
- CSV không thể giữ khác biệt giữa ô rỗng do “không chọn” và ô thiếu câu trả lời nếu cả hai cùng được ghi thành trường trống. Encoder giữ trường trống được đọc thành NaN để TA quyết định; chuỗi rỗng được truyền tường minh trong DataFrame mới thành véc-tơ 0.
- Giá trị lương không chuyển được thành số sẽ được normalizer giữ và ghi nhật ký; encoder sẽ báo lỗi khi chuyển sang kiểu số. Cần xem nhật ký và thống nhất cách xử lý, không tự động xóa hoặc điền.
- `aliases` hiện rỗng vì chưa xác minh cặp lỗi chính tả nào; lựa chọn hiếm được giữ riêng, chưa có quyết định gom `Other`.
- Việc xử lý NaN trên toàn bộ tập dữ liệu, tạo nhãn mục tiêu, chia tập huấn luyện/kiểm tra, giảm chiều và quyết định cuối cùng về đặc trưng thuộc trách nhiệm của TA/nhóm, không nằm trong phần PVTA.

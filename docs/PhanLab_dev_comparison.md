# Đối chiếu phiên bản PhanLab và dev

## 1. Tổng quan hai phiên bản

Đối chiếu được thực hiện ngày 03/12/2026 sau khi fetch `upstream`.

| Mốc | Nhánh / remote | Commit | Ngày và thông điệp |
|---|---|---|---|
| Phiên bản hiện tại của PhanLab | `PhanLab-NB` / `origin/PhanLab-NB` | `550625e2cb4d419af652bd336aee8ef41d967394` | 2026-12-01, `feat(PVTA): add Naive Bayes classification experiments` |
| Phiên bản dev mới nhất đã fetch | `upstream/dev` | `3f6f1b71e87fc91b7c0f37e9435b3b65139040ac` | 2026-11-30, `phân công NV L3` |

Remote `upstream` (`https://github.com/TuanAnh2608/ML-final-project.git`) chứa nhánh `dev`; `origin` là remote PhanLab. `upstream/dev` là tổ tiên của `HEAD`: hiện tại PhanLab-NB ahead 1 commit, dev ahead 0 commit. Đã fetch `upstream`; thao tác này chỉ cập nhật remote-tracking refs. Không checkout, merge, rebase hoặc reset.

**Kết quả quan trọng:** ba tệp trong phạm vi so sánh giống hệt nhau giữa `HEAD` và `upstream/dev`. Git diff không có dòng thêm, sửa hoặc xóa; blob hash của mỗi cặp cũng trùng. Các đường dẫn bên dưới trỏ tới file trong worktree hiện tại; do nội dung bằng `upstream/dev`, số dòng đó cũng xác định đúng nội dung ở dev.

## 2. Bảng so sánh ba file

| File | Dòng thêm / sửa / xóa giữa hai phiên bản | Khác biệt chức năng | Nhận xét |
|---|---|---|---|
| [`docs/filter-data-v1.1.md`](filter-data-v1.1.md) | Không có; blob `5aec698bd26df100e093874a885cc1bfd767490e` ở cả hai ref. | Không khác. Cả hai cùng mô tả ordinal encoding, gộp nhóm, xử lý thiếu và kích thước kết quả. | Không có phiên bản thắng hơn. Nội dung hiện có một số mô tả chưa khớp code, xem mục 4. |
| [`src/code/share/5_reduce_values.py`](../src/code/share/5_reduce_values.py) | Không có; blob `b79d3bb9315f56a5c5c890b773769eab17a0fc46` ở cả hai ref. | Không khác. Hai bên cùng ánh xạ/gộp giá trị, tạo biến chỉ báo và nhãn lương. | Không có khác biệt PhanLab/dev để đánh giá hơn kém; có các nguy cơ rò rỉ và đầu ra cần xem xét. |
| [`src/code/share/6_train_test.py`](../src/code/share/6_train_test.py) | Không có; blob `4f9155cee0d7616b524c23f61bf28cea74c15484` ở cả hai ref. | Không khác. Hai bên cùng chia dữ liệu với `test_size=0.3`, điền thiếu theo thống kê train, one-hot `RemoteWork` và ghi bộ 70:30. | Cách tính thống kê thiếu chỉ từ train là điểm tốt; comment 80:20 sai và script không tạo các bộ 60:40/80:20. |

Các vùng mã liên quan để kiểm tra trực tiếp: bước chia và comment ở [`6_train_test.py`](../src/code/share/6_train_test.py#L13), thống kê điền thiếu lấy từ train ở [`6_train_test.py`](../src/code/share/6_train_test.py#L21), one-hot ở [`6_train_test.py`](../src/code/share/6_train_test.py#L53), đồng bộ cột ở [`6_train_test.py`](../src/code/share/6_train_test.py#L57), tên file được ghi ở [`6_train_test.py`](../src/code/share/6_train_test.py#L67).

## 3. Những điểm giống nhau

- Cả ba file giống tuyệt đối theo nội dung, không chỉ giống về mục đích. Vì vậy không tồn tại phần thay đổi cụ thể để quy cho PhanLab hoặc dev.
- Cả hai phiên bản mã hóa Age, EdLevel, OrgSize, ICorPM, RemoteWork, PurchaseInfluence, DevType, Industry, Country và nhóm công nghệ theo cùng cách. Ví dụ map Age nằm ở [`5_reduce_values.py`](../src/code/share/5_reduce_values.py#L38); map Industry ở [`5_reduce_values.py`](../src/code/share/5_reduce_values.py#L179); nhóm công nghệ dùng các cờ nhị phân, ví dụ nhóm mô hình AI ở [`5_reduce_values.py`](../src/code/share/5_reduce_values.py#L743).
- Cả hai tạo `Salary_Class` bằng `qcut` trước khi script chia train/test; xem [`5_reduce_values.py`](../src/code/share/5_reduce_values.py#L767) và [`6_train_test.py`](../src/code/share/6_train_test.py#L13).
- Cả hai chia phân tầng theo nhãn bằng `stratify=y`, `random_state=42` và điền thiếu theo thống kê chỉ tính trên `X_train` ở [`6_train_test.py`](../src/code/share/6_train_test.py#L13), [`6_train_test.py`](../src/code/share/6_train_test.py#L21), [`6_train_test.py`](../src/code/share/6_train_test.py#L38) và [`6_train_test.py`](../src/code/share/6_train_test.py#L45).

## 4. Những điểm khác nhau và tính nhất quán tài liệu-code

### Khác biệt giữa PhanLab và dev

Không có khác biệt chức năng hoặc nội dung trong ba file. Việc commit hiện tại mới hơn commit dev không đồng nghĩa ba file này đã được thay đổi: blob hash của từng file vẫn trùng. Những mục dưới đây là vấn đề có trong **cả hai phiên bản**, không phải thay đổi chỉ có ở một nhánh.

### Tài liệu `filter-data-v1.1.md` so với code

1. **Ngưỡng tần suất ngôn ngữ không khớp.** Tài liệu ghi giữ giá trị có tần suất `> 0.3` tại [`filter-data-v1.1.md`](filter-data-v1.1.md#L119), tức trên 30% nếu hiểu là tỷ lệ. Code dùng `freq >= 0.03`, tức từ 3%, tại [`5_reduce_values.py`](../src/code/share/5_reduce_values.py#L272), rồi gom mục hiếm vào `Lang_Other` tại [`5_reduce_values.py`](../src/code/share/5_reduce_values.py#L288). Ngưỡng code thấp hơn một bậc độ lớn; cần xác nhận tài liệu muốn 3% hay 30% và đồng bộ.
2. **Industry được gọi là multi-hot nhưng thực tế là một lựa chọn đã gộp rồi one-hot.** Tài liệu ghi “multi-hot” tại [`filter-data-v1.1.md`](filter-data-v1.1.md#L99). Code ánh xạ mỗi giá trị Industry sang một nhóm tại [`5_reduce_values.py`](../src/code/share/5_reduce_values.py#L179), thay phần không map thành `Other` tại [`5_reduce_values.py`](../src/code/share/5_reduce_values.py#L181), sau đó đưa `Industry` vào `pd.get_dummies` cùng DevType và Country tại [`5_reduce_values.py`](../src/code/share/5_reduce_values.py#L760). Với cột đơn trị này, cách gọi chính xác là one-hot sau khi gộp nhóm, không phải multi-hot.
3. **Thông tin gộp nhóm tuổi bị thiếu trong tài liệu.** Tài liệu liệt kê nhóm `65 years or older` tại [`filter-data-v1.1.md`](filter-data-v1.1.md#L10) và nói mã 0–4 tại [`filter-data-v1.1.md`](filter-data-v1.1.md#L14), nhưng không nói hai nhóm `55-64` và `65+` được gộp thành `55 years or older` trước khi mã hóa ở [`5_reduce_values.py`](../src/code/share/5_reduce_values.py#L31). Cần ghi rõ để người đọc hiểu vì sao sáu nhóm ban đầu chỉ còn năm mã; mã nhóm mới được gán tại [`5_reduce_values.py`](../src/code/share/5_reduce_values.py#L38).
4. **Số chiều kết quả có thể đã cũ.** Tài liệu ghi `15972 x 141` tại [`filter-data-v1.1.md`](filter-data-v1.1.md#L142). Các bộ X train/test hiện có trong `src/datasets/6040`, `7030`, `8020` đều có 144 đặc trưng, theo kiểm tra dataset của nhiệm vụ PVTA trước đó. Cần xác định tài liệu mô tả một lần chạy cũ hay số liệu cần cập nhật; không thể suy ra số chiều động cuối cùng chỉ từ danh sách map trong script.
5. **Industry được gọi là multi-hot nhưng DevType/Country được mô tả là one-hot.** Tài liệu gọi DevType là one-hot tại [`filter-data-v1.1.md`](filter-data-v1.1.md#L57), mô tả Country có nhiều cột one-hot tại [`filter-data-v1.1.md`](filter-data-v1.1.md#L104), nhưng gọi Industry là multi-hot tại [`filter-data-v1.1.md`](filter-data-v1.1.md#L99). Code áp dụng `get_dummies` cho cả ba cột tại [`5_reduce_values.py`](../src/code/share/5_reduce_values.py#L760). Industry là một giá trị đơn trên mỗi dòng nên cũng là one-hot sau khi gộp nhóm; multi-hot phù hợp hơn với biến có thể chứa nhiều lựa chọn đồng thời.
6. **AISelect và AIAgents:** tài liệu nói bỏ AIAgents tại [`filter-data-v1.1.md`](filter-data-v1.1.md#L109) và mã hóa AISelect theo mức sử dụng tại [`filter-data-v1.1.md`](filter-data-v1.1.md#L112), phù hợp với việc bỏ AIAgents và map AISelect sang các mức không dùng/tháng-tuần-ngày ở [`5_reduce_values.py`](../src/code/share/5_reduce_values.py#L245). Tuy nhiên, dữ liệu `Unknown` không có khóa trong map nên thành NaN; comment của code cũng nêu rõ điều này tại [`5_reduce_values.py`](../src/code/share/5_reduce_values.py#L242). Tài liệu cần nói rằng Unknown sẽ bị xem như thiếu và sau đó điền median, thay vì tạo thành một nhóm riêng.

### Ưu điểm và nhược điểm của cách xử lý đang có

| Chủ đề | Ưu điểm của cách hiện tại (giống nhau ở hai ref) | Nhược điểm / rủi ro |
|---|---|---|
| Giảm số giá trị | Gộp nghề, ngành, quốc gia và công nghệ để giảm số cột; giữ cờ cho nhóm công nghệ được chọn. Ví dụ ngưỡng quốc gia tại [`5_reduce_values.py`](../src/code/share/5_reduce_values.py#L195), nhóm hiếm tại [`5_reduce_values.py`](../src/code/share/5_reduce_values.py#L223), Language Other tại [`5_reduce_values.py`](../src/code/share/5_reduce_values.py#L288). | Quy tắc gộp là quyết định thủ công; có thể mất khác biệt hữu ích hoặc gộp nhóm không đồng nhất. Ngưỡng chọn Language hiện tính từ toàn bộ dữ liệu, bao gồm cả phần sau này thành test. |
| Mã hóa thứ bậc | Các map tạo đầu vào số gọn; tuổi, quy mô tổ chức, mức dùng AI có thứ tự tự nhiên tương đối. | Mô hình hóa các mã như có khoảng cách định lượng. Khoảng cách giữa hai bậc không nhất thiết bằng nhau; map EdLevel còn gộp tiểu học và trung học cùng mã 0 ở [`5_reduce_values.py`](../src/code/share/5_reduce_values.py#L56). |
| Điền dữ liệu thiếu | Trung vị theo nhóm tuổi cho YearsCode và median/mode chỉ lấy từ train, tránh dùng thống kê X_test để điền ở [`6_train_test.py`](../src/code/share/6_train_test.py#L21), [`6_train_test.py`](../src/code/share/6_train_test.py#L38), [`6_train_test.py`](../src/code/share/6_train_test.py#L45). | Median cho biến thứ bậc có thể tạo giá trị giữa các mức; mất tín hiệu “không biết/không trả lời”. Cần đảm bảo cột có giá trị sau map và kiểm tra trường hợp mode rỗng. |
| Chia train/test | `stratify=y` giữ phân bố lớp gần nhau; `random_state=42` giúp lặp lại tại [`6_train_test.py`](../src/code/share/6_train_test.py#L13); test được đồng bộ cột với train tại [`6_train_test.py`](../src/code/share/6_train_test.py#L57). | Tài liệu code ghi sai 80:20; script chỉ ghi 70:30. `get_dummies` riêng từng split rồi reindex khiến hạng mục chỉ xuất hiện trong test không có cột train tương ứng và bị bỏ khỏi biểu diễn. |
| Tạo nhãn | `qcut` tạo ba nhóm tertile, phù hợp mục tiêu phân loại ba mức lương tại [`5_reduce_values.py`](../src/code/share/5_reduce_values.py#L767). | Ngưỡng tertile được ước lượng trên toàn bộ dữ liệu trước split, làm phân phối lương của test tham gia định nghĩa nhãn. Đây là rò rỉ thông tin mục tiêu ở khâu định nghĩa nhãn, dù cột lương gốc bị bỏ khỏi X. |

## 5. Rò rỉ thông tin và lỗi cần xử lý trước khi sử dụng

1. **Tạo nhãn trước khi chia:** `pd.qcut` dùng toàn bộ `ConvertedCompYearly` trong bước tiền xử lý tại [`5_reduce_values.py`](../src/code/share/5_reduce_values.py#L767), còn split chỉ diễn ra sau đó tại [`6_train_test.py`](../src/code/share/6_train_test.py#L13). Với đánh giá chặt chẽ hơn, chia mẫu trước, tính hai ngưỡng tertile chỉ trên y train, rồi áp cùng ngưỡng cho train và test. Không thay đổi cách này trong tài liệu đối chiếu; cần nhóm quyết định có tạo bộ dữ liệu mới hay không.
2. **Học ngưỡng/nhóm đặc trưng trước khi chia:** tần suất Language được tính từ toàn bộ DataFrame để giữ mục từ 3% tại [`5_reduce_values.py`](../src/code/share/5_reduce_values.py#L272); nhóm Country theo số lượng cũng tính trước split tại [`5_reduce_values.py`](../src/code/share/5_reduce_values.py#L195). Đây là dùng phân phối X của test trong thiết kế biểu diễn. Nên chia trước và xác định các quy tắc phụ thuộc tần suất chỉ từ train, sau đó áp dụng nhất quán cho test.
3. **Comment tỷ lệ chia sai và thiếu hai kịch bản:** comment ghi 80:20 nhưng tham số là `test_size=0.3` tại [`6_train_test.py`](../src/code/share/6_train_test.py#L13). Các đường dẫn đầu ra đều là `7030` tại [`6_train_test.py`](../src/code/share/6_train_test.py#L67), nên script này không tái tạo 60:40 hoặc 80:20. Cần sửa comment hoặc tham số theo tỷ lệ thực sự được giao, và xuất đủ các split cần dùng.
4. **Tài liệu và code chưa đồng bộ:** sửa ngưỡng Language, tên phương pháp encoding cho Industry, mô tả gộp Age, xử lý Unknown của AISelect và số dòng/số cột cuối như mục 4. Cần xác nhận số liệu bằng lần chạy pipeline có kiểm soát trước khi sửa tài liệu.
5. **One-hot phải dùng cùng schema:** hiện train/test được mã hóa độc lập tại [`6_train_test.py`](../src/code/share/6_train_test.py#L53), rồi test reindex theo train tại [`6_train_test.py`](../src/code/share/6_train_test.py#L57). Nên học danh sách category/cột từ train và dùng cùng bộ biến đổi cho test, có quy tắc rõ cho giá trị chưa từng thấy.
6. **Tệp phụ có thể bị ghi đè theo thư mục chạy:** script 5 đặt tên `original-values.json` tại [`5_reduce_values.py`](../src/code/share/5_reduce_values.py#L18) và mở tệp để ghi tại [`5_reduce_values.py`](../src/code/share/5_reduce_values.py#L25), theo working directory hiện tại chứ không phải đường dẫn output riêng. Khi chạy từ thư mục gốc có tệp cùng tên, nó có thể ghi đè tệp đó; trước khi chạy cần đặt output path an toàn hoặc xác nhận thư mục làm việc.

## 6. Đề xuất phiên bản nên sử dụng

Không có căn cứ chọn bản PhanLab hay bản dev cho ba file này: chúng giống hệt nhau. Nếu phải xác định một mốc dùng làm cơ sở, hãy dùng nội dung `upstream/dev` tại `3f6f1b71e87fc91b7c0f37e9435b3b65139040ac` hoặc nội dung tương ứng trong `HEAD` tại `550625e2cb4d419af652bd336aee8ef41d967394`; kết quả ba file sẽ như nhau. Không cần chép đè hoặc hợp nhất các file này.

Trước khi tái tạo dữ liệu để dùng làm đánh giá mô hình, nhóm nên thống nhất và xử lý các mục 1–5 trong mục 5. Riêng cách chia trong `6_train_test.py` cần được sửa/hoàn thiện để khớp ba kịch bản 60:40, 70:30, 80:20. Đây là đề xuất kỹ thuật; tài liệu này không sửa code dùng chung và không chạy lại pipeline.

## 7. Git và thay đổi chưa commit

Tại thời điểm kiểm tra, `git status --short --branch` cho thấy nhánh `PhanLab-NB` và năm file dataset PVTA chưa được theo dõi:

- `src/datasets/PVTA_transform_log.csv`
- `src/datasets/data.zip`
- `src/datasets/encoded_cols_13_24.csv`
- `src/datasets/encoding_schema_13_24.json`
- `src/datasets/filtered_data_PVTA_cleaned.csv`

Các tệp trên được giữ nguyên. Ba file trong phạm vi so sánh không có sửa đổi chưa commit. Trong nhiệm vụ này chỉ tạo tài liệu đối chiếu mới; không chỉnh sửa code tiền xử lý, code chia tập, dataset, và không thực hiện commit/push.
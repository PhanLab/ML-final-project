# Thực nghiệm Naive Bayes của PVTA

## 1. Mục tiêu nhiệm vụ

PVTA sử dụng mô hình Naive Bayes để phân loại mức lương thành ba lớp `Salary_Class`: thấp (0), trung bình (1) và cao (2). Thực nghiệm dùng nguyên các tệp train/test 60:40, 70:30 và 80:20 đã có trong `src/datasets`; không tạo lại cách chia, không dùng tập test để huấn luyện hoặc chọn mô hình, và không thay đổi dữ liệu dùng chung.

Ngoài thực nghiệm, tài liệu này ghi lại quy trình và kết quả rà soát sáu chương trình tiền xử lý/chia dữ liệu trong `src/code/share`. Các nhận xét về pipeline là đánh giá mã nguồn; không chương trình dùng chung nào được chạy lại.

## 2. Naive Bayes là gì?

Naive Bayes là nhóm thuật toán phân loại dựa trên định lý Bayes. Với mỗi lớp mục tiêu, mô hình ước lượng xác suất một dòng dữ liệu thuộc lớp đó khi biết các đặc trưng, rồi chọn lớp có xác suất hậu nghiệm lớn nhất. Tên “ngây thơ” xuất phát từ giả định đơn giản hóa rằng các đặc trưng độc lập có điều kiện khi đã biết lớp. Trong dữ liệu thực tế, các đặc trưng thường có liên hệ với nhau nên giả định này không hoàn toàn đúng.

Ưu điểm của phương pháp là huấn luyện và dự đoán nhanh, cách triển khai gọn và tạo được mốc so sánh ban đầu. Hạn chế là giả định độc lập có thể làm xác suất dự đoán kém chính xác khi đặc trưng tương quan; hiệu quả cũng phụ thuộc vào việc phân phối đặc trưng có phù hợp với biến thể Naive Bayes đã chọn hay không.

## 3. GaussianNB và lý do lựa chọn

Thực nghiệm chính dùng `GaussianNB` của scikit-learn. Với mỗi lớp và từng đặc trưng, GaussianNB ước lượng trung bình và phương sai, sau đó xem giá trị đặc trưng có khả năng xuất hiện đến mức nào theo phân phối chuẩn (Gaussian). Đây là biến thể dành cho đặc trưng số, phù hợp với các CSV hiện có: toàn bộ 144 đặc trưng đều là số.

Không chuẩn hóa hoặc loại bỏ đặc trưng trong thí nghiệm này. GaussianNB không dựa trên khoảng cách giữa các điểm; vì thế không có căn cứ trong phạm vi nhiệm vụ để thêm bước chuẩn hóa. Mô hình được dùng với tham số mặc định, không dò tham số bằng tập test. Cần lưu ý nhiều đặc trưng là cờ nhị phân hoặc biến đếm, không có phân phối chuẩn; đây là giới hạn của GaussianNB trên dữ liệu này, không phải lý do để âm thầm đổi tiền xử lý.

## 4. Dữ liệu đầu vào

Đầu vào là các tệp đã xử lý và chia sẵn trong ba thư mục:

| Tỷ lệ train/test | X train | X test | y train | y test | Số đặc trưng |
|---|---|---|---|---|---:|
| 60:40 | `src/datasets/6040/X_train60.csv` | `src/datasets/6040/X_test40.csv` | `src/datasets/6040/y_train60.csv` | `src/datasets/6040/y_test40.csv` | 144 |
| 70:30 | `src/datasets/7030/X_train70.csv` | `src/datasets/7030/X_test30.csv` | `src/datasets/7030/y_train70.csv` | `src/datasets/7030/y_test30.csv` | 144 |
| 80:20 | `src/datasets/8020/X_train80.csv` | `src/datasets/8020/X_test20.csv` | `src/datasets/8020/y_train80.csv` | `src/datasets/8020/y_test20.csv` | 144 |

Kiểm tra trực tiếp xác nhận kích thước lần lượt là 9.583/6.390, 11.181/4.792 và 12.778/3.195 dòng train/test. Mỗi tập X có 136 cột `int64`, 8 cột `float64`; không có NaN, số âm hoặc cột phương sai bằng 0 trong các tập train. Tên và thứ tự cột X train/test giống nhau, số dòng X và y khớp, cột nhãn là `Salary_Class` và có đủ ba lớp 0, 1, 2 trong từng tập train. Phân bố các lớp được xác nhận gần cân bằng.

## 5. Quy trình thực nghiệm

Chương trình riêng cho PVTA là `src/code/PVTA/naive_bayes/train.py`. Chạy từ thư mục gốc dự án bằng:

```bash
/usr/bin/python3 src/code/PVTA/naive_bayes/train.py
```

Chương trình tự xác định thư mục dự án theo vị trí tệp, đọc bốn CSV có sẵn cho mỗi tỷ lệ và kiểm tra tên cột nhãn, kích thước, kiểu dữ liệu số, NaN, giá trị vô hạn, cột train/test và nhãn mục tiêu. Sau đó, cho từng kịch bản, chương trình:

1. Tạo một mô hình `GaussianNB()` mới.
2. Huấn luyện bằng `X_train` và `y_train` tương ứng.
3. Dự đoán `X_test` đúng một lần; tập test không tham gia vào `fit`.
4. Tính Accuracy, Precision, Recall và F1-score theo trung bình macro và weighted, cùng Classification Report và Confusion Matrix.
5. Đo riêng thời gian gọi `fit` và thời gian gọi `predict` bằng đồng hồ đơn điệu.
6. Ghi bảng tổng hợp, ba báo cáo phân loại và ba ảnh ma trận nhầm lẫn vào `src/results/PVTA/naive_bayes/`.

Không có chuẩn hóa, lựa chọn đặc trưng, điều chỉnh tham số hoặc chia lại dữ liệu. Có thể chạy lại cùng lệnh để tái tạo các tệp kết quả trong thư mục kết quả riêng; dữ liệu ở `src/datasets` không bị ghi.

### Chức năng và luồng của sáu tệp dùng chung

Theo các đường dẫn tương đối trong mã, thứ tự dự kiến là `1 -> 2 -> 3 -> 4 -> 5 -> 6`. Bốn bước đầu lần lượt cập nhật `src/datasets/filtered_data.csv`; bước 5 tạo `src/datasets/processed_data.csv` và một tệp JSON theo thư mục làm việc hiện hành; bước 6 tạo các tệp train/test. Chỉ đọc mã, không chạy lại các bước này trong nhiệm vụ PVTA.

| Tệp | Chức năng; đầu vào và đầu ra |
|---|---|
| `1_remove_recommened_cols.py` | Đọc `src/datasets/results.csv`, bỏ danh sách cột đã chọn, thống kê nhóm cột và ghi `src/datasets/filtered_data.csv`. Giữ một số cột tạm để lọc đối tượng/tạo nhãn, không dự kiến đưa chúng vào X. |
| `2_filter_na.py` | Đọc rồi ghi đè `filtered_data.csv`; bỏ dòng thiếu `ConvertedCompYearly`, chỉ giữ nhánh developer chuyên nghiệp và trạng thái `Employed`, sau đó bỏ các cột lọc cùng `CompTotal` và `Currency`. Có assert kỳ vọng còn 24 cột và nhãn lương không thiếu. |
| `3_outlier.py` | Đọc rồi ghi đè `filtered_data.csv`; giới hạn lương trong 3.000–1.000.000, bỏ tuổi “Prefer not to say”, lọc `WorkExp` và `YearsCode` theo giới hạn phụ thuộc tuổi, đồng thời clip `ToolCountWork` ở 50. |
| `4_nan_percentages.py` | Đọc rồi ghi đè `filtered_data.csv`; in số lượng/tỷ lệ thiếu, chuyển thiếu ở danh sách câu trả lời nhiều lựa chọn thành chuỗi rỗng, điền `WorkExp=0` cho nhóm tuổi 18–24, bỏ các dòng còn thiếu `WorkExp`, và điền chuỗi `Unknown` cho `AISelect`, `AIAgents`. |
| `5_reduce_values.py` | Đọc `filtered_data.csv`; bỏ `OpSysPersonal use`, xuất phân bố giá trị vào `original-values.json` theo thư mục chạy, mã hóa/gộp các cột, tạo biến đa nhãn, tạo `Salary_Class` bằng tertile của `ConvertedCompYearly`, bỏ cột lương gốc và ghi `src/datasets/processed_data.csv`. |
| `6_train_test.py` | Đọc `processed_data.csv`, tách X/y, chia phân tầng theo nhãn, điền giá trị thiếu bằng thống kê chỉ tính từ train, one-hot `RemoteWork`, đồng bộ cột test theo train, kiểm tra NaN và xuất CSV. Trong nội dung hiện tại chỉ xuất bộ 70:30. |

## 6. Chỉ số đánh giá

- **Accuracy (độ chính xác tổng thể):** tỷ lệ dự đoán đúng trên toàn bộ dòng test.
- **Precision (độ chính xác của dự đoán theo lớp):** trong các dòng được dự đoán thuộc một lớp, tỷ lệ thực sự thuộc lớp đó.
- **Recall (độ bao phủ theo lớp):** trong các dòng thực sự thuộc một lớp, tỷ lệ được mô hình nhận ra đúng.
- **F1-score:** trung bình điều hòa giữa Precision và Recall; thấp nếu một trong hai chỉ số thấp.
- **Macro average:** tính chỉ số riêng từng lớp rồi lấy trung bình không trọng số. Mỗi lớp có tầm quan trọng ngang nhau.
- **Weighted average:** lấy trung bình theo số dòng thật sự thuộc từng lớp. Lớp có nhiều mẫu đóng góp nhiều hơn.
- **Classification Report:** bảng Precision, Recall, F1-score và số mẫu (support) của từng lớp, kèm các trung bình.
- **Confusion Matrix (ma trận nhầm lẫn):** hàng là lớp thực tế, cột là lớp dự đoán. Ô trên đường chéo là dự đoán đúng; ô ngoài đường chéo là nhầm lẫn.
- **Thời gian huấn luyện/dự đoán:** thời gian thực thi `fit` và `predict` trên môi trường đã chạy; có thể thay đổi theo máy và tải hệ thống.

## 7. Kết quả tổng hợp

Các số liệu dưới đây được lấy từ lần chạy thành công của chương trình. Thời gian hiển thị bằng giây; điểm số làm tròn bốn chữ số thập phân.

| Train/test | Dòng train | Dòng test | Đặc trưng | Accuracy | Precision macro | Recall macro | F1 macro | Precision weighted | Recall weighted | F1 weighted | Fit (giây) | Predict (giây) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 60:40 | 9.583 | 6.390 | 144 | 0,6191 | 0,6161 | 0,6190 | 0,5827 | 0,6161 | 0,6191 | 0,5828 | 0,0778 | 0,0545 |
| 70:30 | 11.181 | 4.792 | 144 | 0,6177 | 0,6146 | 0,6177 | 0,5805 | 0,6146 | 0,6177 | 0,5806 | 0,0839 | 0,0467 |
| 80:20 | 12.778 | 3.195 | 144 | 0,6131 | 0,6129 | 0,6130 | 0,5739 | 0,6129 | 0,6131 | 0,5740 | 0,1104 | 0,0332 |

## 8. Phân tích và so sánh

Trong ba lần chạy, bộ 60:40 có Accuracy (0,6191), Macro-F1 (0,5827) và Weighted-F1 (0,5828) cao nhất; bộ 80:20 thấp nhất ở ba chỉ số này. Chênh lệch Accuracy lớn nhất giữa các kết quả khoảng 0,0059, còn chênh lệch Macro-F1 khoảng 0,0089. Kết quả quan sát được không tăng theo tỷ lệ dữ liệu train; không thể kết luận chỉ riêng việc tăng dữ liệu huấn luyện làm giảm hiệu quả, vì các tập test và kích thước test giữa ba kịch bản cũng khác nhau.

Ở cả ba kịch bản, lớp “Trung bình” khó nhận diện nhất: Recall lần lượt là 0,2306, 0,2260 và 0,2171; F1 lần lượt là 0,3291, 0,3242 và 0,3171. Ở bộ 60:40, ma trận nhầm lẫn cho thấy trong 2.129 mẫu trung bình, 1.098 mẫu bị dự đoán thành cao và 540 mẫu thành thấp; chỉ 491 mẫu được nhận diện đúng. Ngược lại, Recall lớp “Cao” là 0,8624 ở bộ 60:40 và trên 0,856 ở cả ba bộ. Recall lớp “Thấp” ổn định quanh 0,765. Vì vậy Accuracy khoảng 0,61 che khuất sự khác biệt đáng kể giữa khả năng nhận diện các lớp.

Các lớp test gần cân bằng nên macro và weighted gần nhau. Accuracy cao hơn mức 1/3 của một bộ phân loại ngẫu nhiên đồng xác suất, nhưng đây chỉ là mốc tham khảo toán học, không thay thế so sánh với mô hình cơ sở dự đoán lớp phổ biến hoặc với mô hình khác. Các phép đo thời gian đều ngắn trong môi trường hiện tại; thời gian dự đoán giảm khi số dòng test ít hơn, còn thời gian huấn luyện không nhất thiết giảm vì số dòng train tăng.

## 9. Vấn đề phát hiện trong mã dùng chung

### Lỗi/không nhất quán xác định được từ mã

1. **Mô tả tỷ lệ trong `6_train_test.py` sai so với tham số thực thi.** Comment ghi 80%/20%, nhưng `test_size=0.3` tạo tỷ lệ 70%/30%; đường dẫn ghi ra cũng là thư mục `7030` với tên tệp 70/30. Đây là lỗi chắc chắn về comment, không phải căn cứ để tái tạo các split hiện có. Nhiệm vụ PVTA đã dùng đúng cả ba bộ lưu sẵn.
2. **Giá trị `Unknown` của `AISelect` không được giữ thành một nhóm riêng.** Bước 4 điền `Unknown`, nhưng map của bước 5 không có khóa này. Với thao tác `Series.map`, giá trị không có trong map trở thành NaN; bước 6 sau đó điền median train. Do đó mô tả “Unknown là nhóm riêng” không đúng với kết quả mã hóa thực tế.
3. **Thống kê “giữ nguyên tỷ lệ” trong `6_train_test.py` diễn đạt chưa chính xác.** `stratify=y` giữ phân bố lớp gần tương đương giữa các phần, nhưng số lượng tuyệt đối mỗi lớp đương nhiên thay đổi theo kích thước split và có thể lệch tối đa do làm tròn.

### Nguy cơ rò rỉ thông tin và điểm cần xem xét

1. **Ngưỡng tạo nhãn dùng toàn bộ dữ liệu trước khi chia.** `pd.qcut` được áp dụng trong bước 5 trước bước chia train/test. Vì vậy các mức cắt lương được xác định có dùng cả phân phối lương của những dòng sau này thuộc test. Đây là rò rỉ thông tin phân phối mục tiêu vào định nghĩa nhãn của bộ đánh giá; không phải việc đưa cột lương vào X, vì `ConvertedCompYearly` đã bị bỏ. Nếu cần đánh giá triển khai nghiêm ngặt hơn, phải định nghĩa ngưỡng từ train rồi áp dụng ngưỡng đó cho test, nhưng việc đó sẽ tạo dữ liệu/thí nghiệm khác và không được làm trong nhiệm vụ hiện tại.
2. **Một số quy tắc mã hóa/gộp nhóm được tính hoặc quyết định trước split.** Bước 5 chọn ngôn ngữ theo tần suất 3% và gộp quốc gia hiếm theo tần suất trên toàn DataFrame. Như vậy thông tin phân phối X của test tham gia quyết định biểu diễn đặc trưng. Mức độ ảnh hưởng thường nhỏ hơn rò rỉ nhãn, nhưng quy trình đánh giá độc lập chuẩn hơn là học các ngưỡng từ train.
3. **Chia nhóm thủ công có thể làm mất khác biệt.** Nhiều nghề, ngành, quốc gia, công cụ và mô hình AI được gộp vào cùng một mã/cờ. Đây là quyết định thiết kế cần đánh giá về ý nghĩa miền; không thể kết luận sai chỉ từ mã nguồn. Các phép mã hóa thứ bậc như tuổi, học vấn, quy mô tổ chức và mức dùng AI cũng giả định khoảng cách/thứ tự có ý nghĩa gần tuyến tính.
4. **Cách xử lý dữ liệu thiếu có thể che giấu trạng thái không trả lời.** Chuỗi rỗng ở câu hỏi chọn nhiều được mã hóa thành toàn số 0, dù dữ liệu khảo sát có thể trộn lẫn “không dùng” với “không trả lời/không được hỏi”. Median/mode ở bước 6 là cách làm tránh rò rỉ vì thống kê chỉ lấy từ train, nhưng vẫn là lựa chọn cần giải thích.
5. **Lọc outlier phụ thuộc các ngưỡng cố định.** Giới hạn lương 3.000–1.000.000 và giới hạn kinh nghiệm theo nhóm tuổi có thể loại các trường hợp hợp lệ; đây là giả định về miền dữ liệu, không phải lỗi chắc chắn. Khi so sánh mô hình, cần ghi rõ kết quả chỉ áp dụng cho quần thể sau các bộ lọc này.
6. **Tác dụng của map và nhóm giá trị cần giám sát.** `map` chuyển mọi giá trị không được khai báo thành NaN; ví dụ `EdLevel` “Other” được xử lý như vậy và `AISelect` “Unknown” như trên. Bước 6 có thể lấp các NaN này, nên pipeline vẫn chạy nhưng mất thông tin nhóm ban đầu. Các nhóm công cụ thủ công cũng có thể bỏ sót tên mới hoặc biến thể chính tả.

Không có kết luận rằng ba bộ CSV đã dùng cho PVTA có lỗi cấu trúc: các điều kiện kiểm tra đầu vào nêu ở mục 4 đều đạt. Những nhận xét về ảnh hưởng dự báo của từng lựa chọn tiền xử lý chưa được kiểm nghiệm bằng thí nghiệm thay thế.

## 10. Ưu điểm, hạn chế và kết luận

GaussianNB có ưu điểm là đơn giản, chạy nhanh trên cả 144 đặc trưng và tạo baseline phân loại nhiều lớp. Trong lần chạy này mô hình nhận diện lớp thấp và cao tốt hơn lớp trung bình, đạt Accuracy 0,6131–0,6191. Hạn chế chính là giả định độc lập có điều kiện và phân phối chuẩn không phù hợp hoàn toàn với nhiều cờ nhị phân/biến đếm; hiệu quả nhận diện lớp trung bình thấp, với Macro-F1 khoảng 0,574–0,583. Các ngưỡng nhãn đã được tạo trước split cũng làm kết quả không tương đương quy trình tạo nhãn hoàn toàn chỉ từ train.

Trong phạm vi yêu cầu PVTA, GaussianNB đã được huấn luyện và đánh giá thành công trên đúng ba bộ chia có sẵn, không chuẩn hóa dữ liệu, không dùng test để fit và không sửa tệp dùng chung/dữ liệu dataset. Bộ 60:40 có kết quả cao nhất trong lần chạy hiện tại, nhưng khác biệt nhỏ và không đủ để khẳng định nó khái quát tốt hơn trong mọi tình huống. Kết quả nên được xem là mốc ban đầu; báo cáo nhóm cần đặt cạnh các mô hình khác và lưu ý các nguy cơ trong quy trình tiền xử lý.

## Tệp kết quả

| Tệp | Nội dung |
|---|---|
| `src/results/PVTA/naive_bayes/metrics_summary.csv` | Bảng tổng hợp ba thí nghiệm và thời gian thực thi. |
| `src/results/PVTA/naive_bayes/classification_report_60_40.txt` | Báo cáo phân loại cho 60:40. |
| `src/results/PVTA/naive_bayes/classification_report_70_30.txt` | Báo cáo phân loại cho 70:30. |
| `src/results/PVTA/naive_bayes/classification_report_80_20.txt` | Báo cáo phân loại cho 80:20. |
| `src/results/PVTA/naive_bayes/confusion_matrix_60_40.png` | Ma trận nhầm lẫn cho 60:40. |
| `src/results/PVTA/naive_bayes/confusion_matrix_70_30.png` | Ma trận nhầm lẫn cho 70:30. |
| `src/results/PVTA/naive_bayes/confusion_matrix_80_20.png` | Ma trận nhầm lẫn cho 80:20. |
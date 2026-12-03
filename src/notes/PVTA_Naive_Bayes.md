# Thực nghiệm Naive Bayes của PVTA

## 1. Mục tiêu nhiệm vụ

PVTA sử dụng mô hình Naive Bayes để phân loại mức lương thành ba lớp `Salary_Class`: thấp (0), trung bình (1) và cao (2). Thực nghiệm dùng nguyên các tệp train/test 60:40, 70:30 và 80:20 đã có trong `src/datasets`; không tạo lại cách chia, không dùng tập test để huấn luyện hoặc chọn mô hình, và không thay đổi dữ liệu dùng chung.

Ngoài thực nghiệm, tài liệu này ghi lại quy trình và kết quả rà soát sáu chương trình tiền xử lý/chia dữ liệu trong `src/code/share`. Các nhận xét về pipeline là đánh giá mã nguồn; không chương trình dùng chung nào được chạy lại.

## 2. Naive Bayes là gì?

Naive Bayes là nhóm thuật toán phân loại dựa trên định lý Bayes. Với mỗi lớp mục tiêu, mô hình ước lượng xác suất một dòng dữ liệu thuộc lớp đó khi biết các đặc trưng, rồi chọn lớp có xác suất hậu nghiệm lớn nhất. Tên “ngây thơ” xuất phát từ giả định đơn giản hóa rằng các đặc trưng độc lập có điều kiện khi đã biết lớp. Trong dữ liệu thực tế, các đặc trưng thường có liên hệ với nhau nên giả định này không hoàn toàn đúng.

Ưu điểm của phương pháp là huấn luyện và dự đoán nhanh, cách triển khai gọn và tạo được mốc so sánh ban đầu. Hạn chế là giả định độc lập có thể làm xác suất dự đoán kém chính xác khi đặc trưng tương quan; hiệu quả cũng phụ thuộc vào việc phân phối đặc trưng có phù hợp với biến thể Naive Bayes đã chọn hay không.

Với lớp $c$ và vector đặc trưng $x=(x_1,\ldots,x_p)$, quy tắc phân loại là:

$$
\hat c = \arg\max_c P(c\mid x)
	= \arg\max_c P(c)\prod_{j=1}^{p}P(x_j\mid c).
$$

Đẳng thức tích là giả định **độc lập có điều kiện**: sau khi biết lớp lương $c$, mô hình xem từng đặc trưng $X_j$ là độc lập với những đặc trưng còn lại. Không có nghĩa các cột độc lập trong toàn bộ dữ liệu; giả định áp dụng bên trong từng lớp. Nếu điều kiện này sai, xác suất hậu nghiệm có thể bị tự tin quá mức vì cùng một tín hiệu bị tính nhiều lần.

## 3. GaussianNB và lý do lựa chọn

Thực nghiệm chính dùng `GaussianNB` của scikit-learn. Với mỗi lớp và từng đặc trưng, GaussianNB ước lượng trung bình và phương sai, sau đó xem giá trị đặc trưng có khả năng xuất hiện đến mức nào theo phân phối chuẩn (Gaussian). Đây là biến thể dành cho đặc trưng số, phù hợp với các CSV hiện có: toàn bộ 144 đặc trưng đều là số.

Likelihood của một đặc trưng trong lớp $c$ được mô hình hóa bằng:

$$
P(x_j\mid c)=\frac{1}{\sqrt{2\pi\sigma_{cj}^{2}}}
\exp\left(-\frac{(x_j-\mu_{cj})^2}{2\sigma_{cj}^{2}}\right),
$$

trong đó $\mu_{cj}$ và $\sigma_{cj}^{2}$ được ước lượng từ các mẫu train thuộc lớp $c$. Với `priors=None`, xác suất tiên nghiệm lớp được suy ra từ tần suất lớp trong train. Tham số mặc định `var_smoothing=1e-9` cộng một lượng nhỏ vào phương sai để giảm vấn đề phương sai bằng 0; nó không làm dữ liệu nhị phân trở thành Gaussian.

| Biến thể | Cách mô hình hóa | Mức phù hợp với dữ liệu hiện tại | Vì sao không dùng làm mô hình chính |
|---|---|---|---|
| GaussianNB | Mỗi cột số có phân phối Gaussian riêng trong từng lớp. | Chạy trực tiếp trên toàn bộ 144 cột số; nhanh, là baseline gọn và là mô hình chính ban đầu của PVTA. | 128 cột là cờ nhị phân; ordinal/count có cột lệch; các đặc trưng tương quan. Vì vậy “toàn cột có dtype số” không chứng minh giả định Gaussian đúng. |
| BernoulliNB | Mỗi đặc trưng là biến Bernoulli 0/1 theo lớp. | Phù hợp tự nhiên với 128 cột nhị phân sau one-hot/multi-hot. Trong thí nghiệm riêng, đạt Macro-F1 CV 0,6425 và holdout 0,6553 trên 128 cờ; tăng recall lớp Trung bình so với GaussianNB. | Không mô hình hóa trực tiếp 16 cột ordinal/count liên tục; recall Low/Cao giảm trong holdout. Kết quả là ứng viên mạnh, chưa chứng minh tổng quát ngoài split hiện có. |
| CategoricalNB | Mỗi cột là một biến rời rạc, likelihood học theo từng category trong từng lớp. | Có thể dùng với cờ 0/1; 16 ordinal/count được chia quantile bins fit trên train fold. Trong thí nghiệm riêng đạt Macro-F1 CV 0,6666 và holdout 0,6723. | Binning làm mất độ phân giải và phụ thuộc số/ngưỡng bin; cảnh báo cho thấy nhiều quantile bin bị gộp do giá trị trùng. CategoricalNB không nhận trực tiếp số thực liên tục; holdout duy nhất và leakage tiền xử lý cũ vẫn còn. |
| MultinomialNB | Đếm sự kiện không âm theo lớp, thường dùng với tần suất/tokens. | Dữ liệu hiện đều không âm và có nhiều cờ/count; có thể dùng như baseline phụ cho biểu diễn count phù hợp. | Ordinal codes không phải số lần xuất hiện; dữ liệu có nhóm cờ nhiều lựa chọn, không phải một vector tần suất từ đơn giản. Dùng toàn bộ 144 cột mà không xác định ý nghĩa count sẽ tạo giả định không hợp lý. |
| ComplementNB | Dựa trên thống kê của phần bù từng lớp; thường hữu ích với dữ liệu đếm thưa và mất cân bằng. | Có thể thử với biểu diễn count không âm nếu muốn baseline kiểu văn bản. | Nhãn hiện gần cân bằng ở cả ba test; lợi thế xử lý mất cân bằng không phải nhu cầu nổi bật. Không tự khắc phục ordinal codes, tương quan hay leakage. |

Các kết quả so sánh GaussianNB/BernoulliNB nằm trong [PVTA_Method_Comparison.md](PVTA_Method_Comparison.md); pipeline CategoricalNB riêng và kết quả nằm ở [categorical_nb.py](../code/PVTA/naive_bayes/categorical_nb.py) và `src/results/PVTA/categorical_nb/`. GaussianNB vẫn là baseline ban đầu theo phân công; thực nghiệm bổ sung cho thấy BernoulliNB và CategoricalNB có điểm CV/holdout cao hơn trong thiết kế hiện tại. Không kết luận chúng thắng trên mọi dữ liệu vì chỉ có một outer holdout và preprocessing dùng chung còn leakage.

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
6. Ghi metrics summary, ba báo cáo, confusion matrix dạng CSV/ảnh và `run_info.txt` vào một thư mục run có timestamp mới dưới `src/results/PVTA/naive_bayes/`; các lần chạy trước không bị ghi đè.

Không có chuẩn hóa, lựa chọn đặc trưng, điều chỉnh tham số hoặc chia lại dữ liệu. Có thể chạy lại cùng lệnh để tái tạo các tệp kết quả trong thư mục kết quả riêng; dữ liệu ở `src/datasets` không bị ghi.

Trong code, `load_experiment` đọc tên file theo tỷ lệ, kiểm tra cột y là `Salary_Class`, số dòng X/y, tên/thứ tự cột, kiểu số, NaN/Inf và nhãn 0–2. Mỗi split tạo một `GaussianNB()` mới; `fit` chỉ nhận X/y train; `predict` chỉ nhận X test; y test chỉ được dùng tính metrics. Không có tham số `random_state` trong GaussianNB vì thuật toán này xác định khi đầu vào cố định. Với cùng CSV, phiên bản thư viện và mặc định, prediction có thể tái lập; thời gian thực thi không cố định.

**Nguồn gốc seed của split:** `6_train_test.py` ghi `test_size=0.3`, `random_state=42`, `stratify=y` và chỉ xuất bộ 70:30. Không có generator riêng cho 60:40/80:20 trong commit lưu split. Phép tái tạo đọc-chỉ-đọc trên `processed_data.csv` với `test_size=0.4` và `0.2`, cùng `random_state=42`, `stratify=y` và đúng chuỗi preprocessing, khớp chính xác mọi X/y đã lưu cho cả 60:40 và 80:20. Vì vậy seed 42 là công thức tái tạo được xác nhận cho cả ba bộ; đây là bằng chứng tái lập nội dung CSV, không phải bằng chứng lịch sử độc lập về lệnh ban đầu được nhóm chạy.

Để giữ kết quả ban đầu, các tệp gốc ở `src/results/PVTA/naive_bayes/` không bị ghi đè. Lượt xác minh mới nhất được lưu riêng tại `src/results/PVTA/naive_bayes/run_20261203_143127_214113/`, gồm summary, report, ảnh và CSV confusion matrix, cùng metadata môi trường.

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
| 60:40 | 9.583 | 6.390 | 144 | 0,6191 | 0,6161 | 0,6190 | 0,5827 | 0,6161 | 0,6191 | 0,5828 | 0,0802 | 0,0658 |
| 70:30 | 11.181 | 4.792 | 144 | 0,6177 | 0,6146 | 0,6177 | 0,5805 | 0,6146 | 0,6177 | 0,5806 | 0,1014 | 0,0532 |
| 80:20 | 12.778 | 3.195 | 144 | 0,6131 | 0,6129 | 0,6130 | 0,5739 | 0,6129 | 0,6131 | 0,5740 | 0,1351 | 0,0379 |

Đối chiếu độc lập bằng cùng `GaussianNB()` với các CSV hiện có cho accuracy và Macro-F1 trùng chính xác với summary cũ; lần chạy mới cũng giữ nguyên mọi chỉ số chất lượng. Thời gian fit/predict khác giữa hai lần chạy và không nên dùng để xếp hạng mô hình.

### Chỉ số theo từng lớp

Support là số mẫu thực tế của lớp trong test. Precision cho biết độ tin cậy của các dự đoán thuộc lớp đó; Recall là tỷ lệ mẫu thực sự thuộc lớp được nhận ra; F1 là trung bình điều hòa của Precision và Recall.

| Train/test | Lớp thật | Support | Precision | Recall | F1 |
|---|---|---:|---:|---:|---:|
| 60:40 | Thấp (0) | 2.132 | 0,7040 | 0,7641 | 0,7328 |
| 60:40 | Trung bình (1) | 2.129 | 0,5743 | 0,2306 | 0,3291 |
| 60:40 | Cao (2) | 2.129 | 0,5700 | 0,8624 | 0,6864 |
| 70:30 | Thấp (0) | 1.598 | 0,7019 | 0,7647 | 0,7320 |
| 70:30 | Trung bình (1) | 1.597 | 0,5730 | 0,2260 | 0,3242 |
| 70:30 | Cao (2) | 1.597 | 0,5688 | 0,8622 | 0,6854 |
| 80:20 | Thấp (0) | 1.066 | 0,6840 | 0,7655 | 0,7224 |
| 80:20 | Trung bình (1) | 1.064 | 0,5878 | 0,2171 | 0,3171 |
| 80:20 | Cao (2) | 1.065 | 0,5668 | 0,8563 | 0,6821 |

### Confusion Matrix

Hàng là lớp thực tế, cột là lớp dự đoán; thứ tự của cả hai là Thấp (0), Trung bình (1), Cao (2). Đường chéo là dự đoán đúng.

**60:40**

| Thực tế \\ Dự đoán | Thấp | Trung bình | Cao |
|---|---:|---:|---:|
| Thấp | 1.629 | 216 | 287 |
| Trung bình | 540 | 491 | 1.098 |
| Cao | 145 | 148 | 1.836 |

**70:30**

| Thực tế \\ Dự đoán | Thấp | Trung bình | Cao |
|---|---:|---:|---:|
| Thấp | 1.222 | 161 | 215 |
| Trung bình | 407 | 361 | 829 |
| Cao | 112 | 108 | 1.377 |

**80:20**

| Thực tế \\ Dự đoán | Thấp | Trung bình | Cao |
|---|---:|---:|---:|
| Thấp | 816 | 96 | 154 |
| Trung bình | 290 | 231 | 543 |
| Cao | 87 | 66 | 912 |

## 8. Phân tích và so sánh

Các kết quả chất lượng khá ổn định giữa ba split: Accuracy trong khoảng 0,6131–0,6191, Macro-F1 0,5739–0,5827 và Weighted-F1 0,5740–0,5828. Bộ 60:40 cao nhất theo ba chỉ số tổng hợp; độ chênh Accuracy cao nhất-thấp nhất là 0,0059 và Macro-F1 là 0,0089. Đây là ba partition đã lưu, không phải các lần lặp độc lập cùng kích thước; không thể kết luận thêm dữ liệu train làm kết quả giảm vì test membership và kích thước test cũng thay đổi.

**Mất cân bằng lớp không giải thích điểm yếu lớp trung bình:** support test gần bằng nhau ở cả ba tỷ lệ (60:40: 2.132/2.129/2.129; 70:30: 1.598/1.597/1.597; 80:20: 1.066/1.064/1.065). Train 70% cũng gần cân bằng 3.730/3.725/3.726. Tuy vậy mô hình chỉ dự đoán Trung bình 855, 630 và 393 lần tương ứng, thấp hơn rõ số mẫu thật; đây là thiên lệch dự đoán về Low/High chứ không phải phân bố nhãn test lệch.

Lớp Trung bình là điểm yếu nhất ở mọi split: Recall 0,2306 / 0,2260 / 0,2171 và F1 0,3291 / 0,3242 / 0,3171 theo thứ tự 60:40, 70:30, 80:20. Tỷ lệ nhầm lớp Trung bình sang Cao xấp xỉ 51–52% (1.098/2.129; 829/1.597; 543/1.064); sang Thấp khoảng 25–27%. Lớp Thấp có Recall ổn định 0,7641–0,7655, lớp Cao 0,8563–0,8624. Macro và weighted gần nhau vì support các lớp gần cân bằng; Macro-F1 thấp hơn Accuracy cho thấy Accuracy che khuất recall thấp của lớp giữa.

Accuracy 0,61 cao hơn baseline dự đoán duy nhất lớp có support lớn nhất (khoảng 0,334 do lớp test gần 1/3), nhưng so sánh baseline này chưa chứng minh mô hình có chất lượng đủ tốt cho ứng dụng. Không có mô hình khác hoặc cross-validation train trong báo cáo để kết luận GaussianNB tốt hơn phương pháp khác. Thời gian fit/predict ngắn, nhưng thay đổi giữa lần chạy; không dùng thời gian làm bằng chứng chất lượng.

## 9. Vấn đề phát hiện trong mã dùng chung

### Lỗi/không nhất quán xác định được từ mã

1. **Mô tả tỷ lệ trong `6_train_test.py` đã được sửa để khớp tham số thực thi.** Comment hiện ghi 70%/30%; `test_size=0.3` và đường dẫn đầu ra `7030` cũng đúng với tỷ lệ này. Script vẫn chỉ tạo 70:30; hai tỷ lệ còn lại là CSV đã lưu riêng.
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

### Vì sao kết quả lớp giữa yếu?

| Nhận định | Mức bằng chứng hiện có | Kết quả/giới hạn |
|---|---|---|
| Mất cân bằng nhãn gây Recall thấp ở lớp giữa | Không được ủng hộ bởi số liệu hiện có | Support train/test của ba lớp gần bằng nhau; vì vậy mất cân bằng không phải lời giải thích trực tiếp cho việc lớp 1 chỉ được dự đoán 217–231 mẫu trong khoảng 1.064–2.129 mẫu thật. |
| Mô hình ưu tiên dự đoán Low/High hơn Medium | Đã thể hiện trực tiếp trong confusion matrix | Chỉ 12,3%–13,4% dự đoán thuộc lớp Medium (393/3.195 đến 855/6.390), trong khi lớp thật gần một phần ba. Hơn một nửa mẫu Medium chuyển sang High. Đây là mô tả hành vi, chưa phải nguyên nhân gốc. |
| Gaussian likelihood không khớp dữ liệu | Có bằng chứng về độ lệch và kiểu dữ liệu; chưa đo phần đóng góp vào lỗi | Trên train 70%, 128/144 cột là 0/1; trong 16 cột ordinal/count có 6–9 cột mỗi lớp với trị tuyệt đối skewness >1, một cột >2. Điều này khiến giả định Gaussian liên tục đáng nghi. |
| Độc lập có điều kiện bị vi phạm | Có bằng chứng tương quan Pearson bên trong từng lớp | 42–56 cặp có trị tuyệt đối của r lớn hơn 0,5 trong từng lớp; `WorkExp`–`YearsCode` có r khoảng 0,872–0,883. Tương quan không đo mọi loại phụ thuộc và chưa chứng minh nó làm giảm bao nhiêu điểm. |
| Đặc trưng lương bị chồng lấn giữa lớp | Chưa được đo trực tiếp | Các lỗi tập trung giữa lớp liền kề (đặc biệt Medium→High) gợi ý vùng biên khó, nhưng cần biểu đồ phân phối đặc trưng theo lớp, đánh giá khả năng phân biệt cross-validated hoặc phân tích các mẫu sai để xác nhận. Không có lương liên tục trong X để tính trực tiếp overlap theo salary. |
| Gộp nhóm/multi-hot làm mất thông tin dự báo | Việc gộp là xác nhận được; tác động điểm số chưa được đo | Code bỏ lựa chọn gốc sau khi tạo count/cờ nhóm. Chỉ ablation giữ nguyên các lựa chọn so với nhóm gộp trên folds train mới định lượng được ảnh hưởng. |
| Outlier/missing gây điểm thấp | Chưa đủ căn cứ | Các X đang dùng không có NaN/Inf và các lớp gần cân bằng. Tuy nhiên các hàng đã bị lọc, clip hoặc impute trước khi tạo split; chưa có tập đối chứng xử lý khác nên không quy nguyên nhân cho các bước này. |
| Train set quá nhỏ | Chưa được chứng minh | Train có 9.583–12.778 hàng và kết quả tổng hợp khá gần nhau. Cần learning curve trên các cỡ train lấy từ train/CV; ba split hiện tại khác membership nên không phải learning curve kiểm soát. |
| Leakage gây điểm thấp | Không phải giải thích trực tiếp có căn cứ | `qcut` và một số ngưỡng tần suất được tính trước khi split. Điều này làm quy trình đánh giá kém độc lập và có thể làm kết quả lạc quan hoặc đổi ranh giới lớp; chưa thể định lượng hướng/mức ảnh hưởng. Leakage cần sửa vì tính hợp lệ, không phải vì nó chắc chắn gây điểm thấp. |

Các con số kiểu dữ liệu, skewness và tương quan được tính bằng phép đọc-chỉ-đọc trên `7030/X_train70.csv`, không dùng test. Pearson r cao không chứng minh nhân quả; skewness không phải kiểm định chuẩn. Các giả thuyết phía trên cần thí nghiệm riêng trước khi ghi thành nguyên nhân kết luận.

## 10. Ưu điểm, hạn chế và kết luận

GaussianNB có ưu điểm là đơn giản, chạy nhanh trên cả 144 đặc trưng và tạo baseline phân loại nhiều lớp. Trong lần chạy này mô hình nhận diện lớp thấp và cao tốt hơn lớp trung bình, đạt Accuracy 0,6131–0,6191. Hạn chế chính là giả định độc lập có điều kiện và phân phối chuẩn không phù hợp hoàn toàn với nhiều cờ nhị phân/biến đếm; hiệu quả nhận diện lớp trung bình thấp, với Macro-F1 khoảng 0,574–0,583. Các ngưỡng nhãn đã được tạo trước split cũng làm kết quả không tương đương quy trình tạo nhãn hoàn toàn chỉ từ train.

Trong phạm vi yêu cầu PVTA, GaussianNB đã được huấn luyện và đánh giá thành công trên đúng ba bộ chia có sẵn, không chuẩn hóa dữ liệu, không dùng test để fit và không sửa tệp dùng chung/dữ liệu dataset. Bộ 60:40 có kết quả cao nhất trong lần chạy hiện tại, nhưng khác biệt nhỏ và không đủ để khẳng định nó khái quát tốt hơn trong mọi tình huống. Kết quả nên được xem là mốc ban đầu; báo cáo nhóm cần đặt cạnh các mô hình khác và lưu ý các nguy cơ trong quy trình tiền xử lý.

### Hạn chế và hướng cải thiện

- Giữ GaussianNB làm baseline bắt buộc, không chọn mô hình bằng test. Dùng stratified cross-validation trên train để so sánh cấu hình và chỉ đánh giá test cuối cùng một lần.
- Chạy BernoulliNB trên 128 cờ nhị phân, và một thử nghiệm riêng trên 16 cột số/ordinal/count. Báo rõ đây là các thí nghiệm phụ, cùng folds và metrics.
- Thử ablation bỏ các count suy ra từ nhóm dummy (ví dụ `AI_count`) vì chúng có phụ thuộc cấu trúc với cờ thành phần; đo Macro-F1 và recall từng lớp.
- Kiểm tra one-hot/multi-hot với vocabulary học trên train, cờ missing riêng, và giữ/không giữ nhóm Other. So sánh từng thay đổi độc lập để biết tác động.
- Vẽ phân phối từng đặc trưng theo lớp, phân tích các mẫu Medium bị nhầm sang High/Low và lập learning curve; những việc này mới kiểm tra được overlap và ảnh hưởng cỡ train.
- Sửa quy trình đánh giá tương lai: chốt ngưỡng mục tiêu theo nghiệp vụ hoặc tách raw rows trước rồi ước lượng ngưỡng tertile từ train; học ngưỡng rare category, vocabulary, imputer và encoder chỉ trong train/CV. Không thay các CSV hiện có trong báo cáo này.

### Câu hỏi giảng viên có thể hỏi

**Hỏi: Công thức nào dẫn đến dự đoán Naive Bayes?**
Trả lời: Chọn lớp có hậu nghiệm lớn nhất. Theo giả định độc lập có điều kiện, hậu nghiệm tỷ lệ với prior của lớp nhân tích các likelihood từng đặc trưng. GaussianNB dùng phân phối chuẩn riêng cho mỗi đặc trưng trong mỗi lớp.

**Hỏi: Vì sao dùng GaussianNB khi nhiều cột chỉ là 0/1?**
Trả lời: Đây là baseline theo yêu cầu và dữ liệu đã mã hóa toàn số nên có thể đưa vào chạy trực tiếp. Tuy nhiên, số hóa không làm cờ Bernoulli thành phân phối Gaussian. Thực nghiệm riêng cho thấy BernoulliNB trên 128 cờ đạt Macro-F1 CV 0,6425 và holdout 0,6553, còn CategoricalNB với quantile binning đạt 0,6666 và 0,6723. Đây là kết quả trên split hiện tại, chưa chứng minh ưu thế tổng quát.

**Hỏi: Naive Bayes yêu cầu các đặc trưng độc lập hoàn toàn phải không?**
Trả lời: Giả định là độc lập có điều kiện khi đã biết lớp, không phải độc lập biên. Trong dữ liệu này tương quan `WorkExp`–`YearsCode` khoảng 0,87–0,88 ngay trong từng lớp cho thấy giả định khó đúng hoàn toàn; mức ảnh hưởng lên điểm số cần ablation/đối chứng để xác định.

**Hỏi: Vì sao Accuracy khoảng 0,61 nhưng Macro-F1 chỉ khoảng 0,58?**
Trả lời: Lớp test gần cân bằng nên macro và weighted khá gần. Accuracy vẫn không phản ánh đều ba lớp: Recall lớp Medium chỉ khoảng 0,217–0,231, trong khi Low khoảng 0,764–0,766 và High khoảng 0,856–0,862. F1 phạt việc lớp Medium có Recall thấp.

**Hỏi: Có phải dữ liệu mất cân bằng làm mô hình bỏ qua lớp Trung bình?**
Trả lời: Số liệu không ủng hộ giải thích đó: mỗi lớp có gần bằng số mẫu trong train/test. Mô hình dự đoán lớp Trung bình ít hơn nhiều support thật và thường gán thành Cao. Nguyên nhân gốc chưa xác định; cần kiểm tra phân phối đặc trưng, likelihood và các biến thể NB.

**Hỏi: `random_state=42` có làm GaussianNB tái lập không?**
Trả lời: `random_state` thuộc bước chia dữ liệu, không phải tham số GaussianNB. GaussianNB xác định khi cùng dữ liệu và cấu hình. Script được lưu ghi seed 42 cho 70:30; tái tạo đọc-chỉ-đọc với seed 42, stratify và các bước xử lý tương ứng cũng khớp chính xác X/y 60:40 và 80:20. Tuy vậy không có generator lịch sử riêng được lưu cho hai tỷ lệ sau, nên đây là recipe tái tạo đã xác minh chứ không phải bằng chứng về lệnh ban đầu.

**Hỏi: Test set có bị dùng để chọn mô hình không?**
Trả lời: Code PVTA chỉ dùng y_test sau dự đoán để tính metrics; không fit hoặc dò tham số bằng test. Tuy vậy pipeline tạo nhãn tertile và chọn một số nhóm/tần suất trước khi chia, nên có leakage ở khâu chuẩn bị dữ liệu. Muốn đánh giá nghiêm ngặt hơn cần split-first và học các quy tắc đó trong train.

**Hỏi: Bộ 60:40 tốt hơn 80:20 không?**
Trả lời: Trong ba split đã cấp, 60:40 có Accuracy và Macro-F1 cao hơn nhẹ. Ba test có mẫu khác nhau và chưa có lặp nhiều seed/ước lượng khoảng tin cậy; không đủ bằng chứng khẳng định 60:40 tốt hơn về khả năng tổng quát.

## Tệp kết quả

Các kết quả cũ được giữ nguyên tại thư mục gốc `src/results/PVTA/naive_bayes/`. Lượt kiểm chứng mới, có confusion matrix dạng CSV và metadata, nằm trong `src/results/PVTA/naive_bayes/run_20261203_143127_214113/`.

| Tệp | Nội dung |
|---|---|
| `src/results/PVTA/naive_bayes/metrics_summary.csv` | Summary từ lần chạy ban đầu, giữ nguyên để đối chiếu. |
| `src/results/PVTA/naive_bayes/classification_report_60_40.txt` | Report cũ cho 60:40, giữ nguyên. |
| `src/results/PVTA/naive_bayes/classification_report_70_30.txt` | Report cũ cho 70:30, giữ nguyên. |
| `src/results/PVTA/naive_bayes/classification_report_80_20.txt` | Report cũ cho 80:20, giữ nguyên. |
| `src/results/PVTA/naive_bayes/confusion_matrix_60_40.png` | Ảnh ma trận nhầm lẫn cũ cho 60:40, giữ nguyên. |
| `src/results/PVTA/naive_bayes/confusion_matrix_70_30.png` | Ảnh ma trận nhầm lẫn cũ cho 70:30, giữ nguyên. |
| `src/results/PVTA/naive_bayes/confusion_matrix_80_20.png` | Ảnh ma trận nhầm lẫn cũ cho 80:20, giữ nguyên. |
| `src/results/PVTA/naive_bayes/run_20261203_143127_214113/metrics_summary.csv` | Summary từ lần xác minh lại cả ba split; điểm chất lượng trùng lần đầu. |
| `src/results/PVTA/naive_bayes/run_20261203_143127_214113/classification_report_60_40.txt` | Report đầy đủ theo lớp cho 60:40. |
| `src/results/PVTA/naive_bayes/run_20261203_143127_214113/classification_report_70_30.txt` | Report đầy đủ theo lớp cho 70:30. |
| `src/results/PVTA/naive_bayes/run_20261203_143127_214113/classification_report_80_20.txt` | Report đầy đủ theo lớp cho 80:20. |
| `src/results/PVTA/naive_bayes/run_20261203_143127_214113/confusion_matrix_60_40.csv` và `.png` | Ma trận số và ảnh cho 60:40. |
| `src/results/PVTA/naive_bayes/run_20261203_143127_214113/confusion_matrix_70_30.csv` và `.png` | Ma trận số và ảnh cho 70:30. |
| `src/results/PVTA/naive_bayes/run_20261203_143127_214113/confusion_matrix_80_20.csv` và `.png` | Ma trận số và ảnh cho 80:20. |
| `src/results/PVTA/naive_bayes/run_20261203_143127_214113/run_info.txt` | Model/default parameters, seed provenance, môi trường và khai báo không tuning trên test. |
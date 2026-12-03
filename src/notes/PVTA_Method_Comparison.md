# So sánh thực nghiệm tiền xử lý và Naive Bayes

## 1. Mục tiêu và phạm vi

Tài liệu này kiểm tra bằng thực nghiệm một tập phương án tiền xử lý có căn cứ cho dữ liệu Stack Overflow Developer Survey 2025, đồng thời so sánh các biến thể Naive Bayes. Không thay đổi `Salary_Class`, không ghi đè các split hay kết quả PVTA cũ. Kết quả cũ tại `src/results/PVTA/naive_bayes/` được giữ nguyên.

Chương trình có thể chạy lại là [`compare_methods.py`](../code/PVTA/naive_bayes/compare_methods.py). Lượt thí nghiệm phân tích cuối được lưu tại `src/results/PVTA/method_comparison/comparison_20261203_144643_525005/`.

CategoricalNB được đánh giá tiếp bằng pipeline riêng [`categorical_nb.py`](../code/PVTA/naive_bayes/categorical_nb.py), với output tại `src/results/PVTA/categorical_nb/categorical_nb_20261203_150224_921398/`; kết quả bổ sung ở mục 10.

## 2. Thiết kế thực nghiệm

### Dữ liệu và target cố định

Target lấy nguyên từ `processed_data.csv`: `Salary_Class` gồm 0 (Thấp), 1 (Trung bình), 2 (Cao), tổng 15.973 dòng. Không tạo lại nhãn trong runner. Kiểm tra xác nhận lọc `DevType != Student` và `OrgSize != Just me...` trên `filtered_data.csv` cho 15.973 hàng; nhãn theo thứ tự hàng tái tạo khớp toàn bộ target đã lưu.

Dùng đúng split 70:30 hiện có. Tái tạo bằng `train_test_split(test_size=0.3, random_state=42, stratify=y)` cho target đúng thứ tự với `y_train70.csv` và `y_test30.csv`; sau bước biến đổi hiện hành, X tái tạo cũng khớp chính xác CSV 70:30. Thí nghiệm này chỉ dùng 70:30 để chọn phương pháp; seed 42 cũng tái tạo chính xác cả X/y của hai bộ 60:40 và 80:20 khi dùng test_size tương ứng cùng stratify và preprocessing hiện hành. Tuy nhiên commit lưu dữ liệu không chứa generator riêng cho hai tỷ lệ đó, nên đây là công thức tái tạo được xác nhận, không phải bằng chứng lịch sử độc lập. Các kết quả NB trước đó trên ba split vẫn ở tài liệu [`PVTA_Naive_Bayes.md`](PVTA_Naive_Bayes.md).

### Validation, chọn ứng viên và test cuối

- **Outer split:** giữ train 70% (11.181 mẫu) và test 30% (4.792 mẫu) hiện có; không chia lại khác.
- **Cross-validation:** 5-fold `StratifiedKFold(shuffle=True, random_state=42)` trên riêng train 70%. Cùng fold indices được dùng cho tất cả ứng viên.
- **Chọn phương án:** xếp hạng theo Macro-F1 trung bình của 5 folds; Accuracy chỉ dùng phá hòa. Không dùng test để chọn phương án.
- **Test cuối:** sau khi đã chọn theo CV, đánh giá baseline GaussianNB đủ 144 đặc trưng, hai đối chứng matched-feature trên cùng 128 cờ nhị phân, và ứng viên được chọn. Đây là các đối chứng đã định trước; test không tham gia chọn winner.
- **Tham số:** GaussianNB, BernoulliNB, MultinomialNB, ComplementNB đều dùng mặc định scikit-learn; không có `random_state` cho các estimator này vì chúng xác định với dữ liệu cố định. Mô hình không chuẩn hóa dữ liệu.

### Leakage cần công khai

Imputer và RemoteWork/ordinal encoders mới trong cross-validation chỉ fit trên fold train; việc chọn model không dùng test. Tuy nhiên `processed_data.csv` đã được tạo bởi preprocessing chung trước khi split: target tertile `qcut` tính trên toàn dữ liệu; tần suất Country/Language và một số vocabulary/dummy cũng hình thành trước split. Vì yêu cầu giữ target, thí nghiệm này giữ nguyên nhãn và không thể xóa leakage trong định nghĩa `Salary_Class`. Do đó đây là so sánh có kiểm soát **trong biểu diễn hiện có**, không phải một audit hoàn toàn không leakage. Muốn loại bỏ phần còn lại cần một thí nghiệm mới từ dữ liệu thô, split-first và học category/threshold trong từng fold; muốn loại target leakage thì phải thay cách định nghĩa target, trái điều kiện hiện tại.

## 3. Các phương án đã so sánh

Các preprocessing ablation là từng thay đổi một trên GaussianNB, cùng folds và cùng target:

- **Imputation mean/median:** so sánh median hiện dùng với mean cho `YearsCode` theo nhóm Age và `ToolCountWork`; các cột ordinal khác vẫn theo xử lý hiện hành để không áp mean vô nghĩa lên mã thứ bậc.
- **Giá trị thiếu RemoteWork:** điền mode như hiện hành so với giữ một category `__MISSING__`, sau đó one-hot.
- **Ordinal/one-hot:** các cột Age, EdLevel, OrgSize, PurchaseInfluence, AISelect được mã hóa ordinal hoặc one-hot. Để đối chiếu encoding công bằng, cả hai nhánh của phép thử này dùng mode imputation cho các ordinal categorical bị thiếu.
- **Missing indicator:** so sánh mode hiện hành với mode cộng cờ thiếu cho ICorPM và PurchaseInfluence.
- **Count features:** giữ so với bỏ 8 cột count tạo từ nhóm công nghệ.
- **NB variants:** GaussianNB trên toàn bộ 144 cột; GaussianNB và BernoulliNB trên cùng 128 cột 0/1; MultinomialNB và ComplementNB trên toàn bộ 144 cột không âm.

BernoulliNB chỉ nhận 128 cờ nhị phân, không nhận 16 cột ordinal/count. Vì thế có cả GaussianNB trên cùng 128 cờ làm đối chứng để tách ảnh hưởng của likelihood khỏi ảnh hưởng bỏ đặc trưng. MNB/CNB được thử như baseline thăm dò vì dữ liệu không âm; chúng vẫn nhận ordinal codes vốn không phải số đếm ngữ nghĩa, nên không được mặc định là mô hình thích hợp.

## 4. Kết quả cross-validation trên train 70%

Các số là trung bình 5 folds; `±` là độ lệch chuẩn giữa folds. Macro metrics cho mỗi lớp trọng số ngang nhau; Weighted-F1 tính theo support. Thời gian fit là trung bình mỗi fold, chỉ để tham khảo tốc độ trên máy hiện tại.

| Phương pháp | Accuracy | Precision macro | Recall macro | F1 macro | F1 weighted | Fit trung bình (giây) |
|---|---:|---:|---:|---:|---:|---:|
| BernoulliNB, 128 cờ nhị phân | 0,6422 ± 0,0092 | 0,6429 ± 0,0099 | 0,6422 ± 0,0092 | **0,6425 ± 0,0095** | 0,6425 ± 0,0095 | 0,0724 |
| GaussianNB, ordinal thành one-hot | **0,6378 ± 0,0045** | 0,6323 ± 0,0077 | 0,6377 ± 0,0045 | 0,6100 ± 0,0055 | 0,6101 ± 0,0055 | 0,0643 |
| GaussianNB, missing indicators | 0,6199 ± 0,0054 | 0,6191 ± 0,0091 | 0,6198 ± 0,0054 | 0,5859 ± 0,0065 | 0,5859 ± 0,0065 | 0,0580 |
| GaussianNB hiện tại, 144 cột | 0,6208 ± 0,0044 | 0,6211 ± 0,0081 | 0,6207 ± 0,0044 | 0,5854 ± 0,0049 | 0,5855 ± 0,0049 | 0,0565 |
| GaussianNB, ordinal mode imputation | 0,6208 ± 0,0042 | 0,6211 ± 0,0079 | 0,6207 ± 0,0042 | 0,5854 ± 0,0047 | 0,5855 ± 0,0047 | 0,0576 |
| GaussianNB, mean cho YearsCode/ToolCountWork | 0,6206 ± 0,0042 | 0,6208 ± 0,0081 | 0,6205 ± 0,0043 | 0,5852 ± 0,0049 | 0,5853 ± 0,0049 | 0,0575 |
| GaussianNB, RemoteWork missing thành category | 0,6196 ± 0,0056 | 0,6192 ± 0,0079 | 0,6195 ± 0,0056 | 0,5851 ± 0,0065 | 0,5852 ± 0,0065 | 0,0590 |
| GaussianNB, bỏ các count features | 0,6195 ± 0,0060 | 0,6196 ± 0,0086 | 0,6194 ± 0,0060 | 0,5837 ± 0,0075 | 0,5838 ± 0,0075 | 0,0544 |
| GaussianNB, chỉ 128 cờ nhị phân | 0,6136 ± 0,0055 | 0,6138 ± 0,0087 | 0,6135 ± 0,0056 | 0,5760 ± 0,0060 | 0,5760 ± 0,0060 | 0,0501 |
| MultinomialNB, 144 cột không âm | 0,5646 ± 0,0051 | 0,5583 ± 0,0076 | 0,5646 ± 0,0051 | 0,5550 ± 0,0059 | 0,5550 ± 0,0059 | 0,0406 |
| ComplementNB, 144 cột không âm | 0,5390 ± 0,0075 | 0,5595 ± 0,0200 | 0,5388 ± 0,0075 | 0,4877 ± 0,0110 | 0,4878 ± 0,0110 | 0,0405 |

## 5. Đánh giá holdout 70:30

BernoulliNB được chọn trên Macro-F1 CV, không phải trên test. Holdout gồm 4.792 dòng, với support 1.598/1.597/1.597 cho ba lớp.

| Mô hình đã định trước | Đặc trưng | Accuracy | Precision macro | Recall macro | F1 macro | F1 weighted | Fit (giây) |
|---|---:|---:|---:|---:|---:|---:|---:|
| GaussianNB hiện tại | 144 | 0,6177 | 0,6146 | 0,6177 | 0,5805 | 0,5806 | 0,0755 |
| GaussianNB, matched 128 cờ | 128 | 0,6133 | 0,6079 | 0,6133 | 0,5729 | 0,5729 | 0,0651 |
| BernoulliNB, cùng 128 cờ | 128 | **0,6555** | **0,6552** | **0,6555** | **0,6553** | **0,6553** | 0,1084 |

So với GaussianNB trên cùng 128 cờ, BernoulliNB tăng Macro-F1 0,0824 (8,24 điểm phần trăm). So với GaussianNB đủ 144 cột, Macro-F1 tăng 0,0747 (7,47 điểm phần trăm), Accuracy tăng 0,0378 (3,78 điểm phần trăm). Thời gian fit vẫn ngắn, nhưng BernoulliNB mất thêm khoảng 0,03 giây trong lần chạy này.

### Kết quả theo từng lớp trên holdout

| Mô hình | Lớp | Precision | Recall | F1 |
|---|---|---:|---:|---:|
| GaussianNB 144 | Thấp | 0,7019 | **0,7647** | **0,7320** |
| GaussianNB 144 | Trung bình | **0,5730** | 0,2260 | 0,3242 |
| GaussianNB 144 | Cao | 0,5688 | **0,8622** | 0,6854 |
| GaussianNB 128 cờ | Thấp | 0,6924 | **0,7703** | **0,7293** |
| GaussianNB 128 cờ | Trung bình | **0,5640** | 0,2098 | 0,3058 |
| GaussianNB 128 cờ | Cao | 0,5674 | **0,8597** | 0,6836 |
| BernoulliNB 128 cờ | Thấp | **0,7225** | 0,7103 | 0,7163 |
| BernoulliNB 128 cờ | Trung bình | 0,5477 | **0,5429** | **0,5453** |
| BernoulliNB 128 cờ | Cao | **0,6954** | 0,7132 | **0,7042** |

BernoulliNB làm Recall lớp Trung bình tăng 0,3169 so với GaussianNB đủ 144 cột, trong khi Recall Thấp giảm 0,0544 và Recall Cao giảm 0,1490. Đây là đánh đổi rõ: BernoulliNB cân bằng nhận diện các lớp hơn, còn GaussianNB hiện tại ưu tiên recall ở hai lớp cực trị.

### Confusion Matrix trên holdout

Hàng là lớp thực tế; cột là lớp dự đoán. Thứ tự là Thấp, Trung bình, Cao.

**GaussianNB hiện tại, 144 đặc trưng**

| Thực tế \\ Dự đoán | Thấp | Trung bình | Cao |
|---|---:|---:|---:|
| Thấp | 1.222 | 161 | 215 |
| Trung bình | 407 | 361 | 829 |
| Cao | 112 | 108 | 1.377 |

**GaussianNB matched-feature, 128 cờ**

| Thực tế \\ Dự đoán | Thấp | Trung bình | Cao |
|---|---:|---:|---:|
| Thấp | 1.231 | 152 | 215 |
| Trung bình | 430 | 335 | 832 |
| Cao | 117 | 107 | 1.373 |

**BernoulliNB matched-feature, 128 cờ**

| Thực tế \\ Dự đoán | Thấp | Trung bình | Cao |
|---|---:|---:|---:|
| Thấp | 1.135 | 354 | 109 |
| Trung bình | 340 | 867 | 390 |
| Cao | 96 | 362 | 1.139 |

## 6. Bảng quyết định phương pháp

| Phương pháp | Kết quả | Ưu điểm | Nhược điểm | Kết luận |
|---|---|---|---|---|
| Median → mean cho YearsCode theo Age và ToolCountWork | CV Macro-F1 0,5852 so với 0,5854 hiện tại | Cách tính đơn giản, có thể hợp với biến đếm nếu phân phối cân xứng. | Thay đổi không cải thiện; mean nhạy với đuôi lệch và không phù hợp mặc định cho mã ordinal. | Giữ median/group-median cho lần này; chưa có bằng chứng đổi sang mean. |
| Mode → category thiếu cho RemoteWork | CV Macro-F1 0,5851 so với 0,5854 | Không ép người không trả lời vào nhóm làm việc phổ biến. | Chỉ có 72 giá trị thiếu; nhóm mới ít mẫu, điểm CV không tăng. | Chưa nên thay hiện trạng chỉ dựa trên số liệu này. |
| Ordinal → one-hot cho Age/EdLevel/OrgSize/PurchaseInfluence/AISelect | GaussianNB CV Macro-F1 0,6100 so với 0,5854 khi so current; Accuracy tăng lên 0,6378 | Không ép khoảng cách giữa các mã thứ bậc; CV Macro-F1 cao hơn. | So với nhánh ordinal-mode (0,5854), one-hot tăng khoảng 0,0246; tăng số cột và chưa được đánh giá trên holdout vì BernoulliNB thắng CV tổng thể. | Là ứng viên tiền xử lý đáng kiểm tra tiếp trên một holdout mới/độc lập; chưa thay vào kết quả test hiện tại. |
| Mode + missing indicators cho ICorPM/PurchaseInfluence | CV Macro-F1 0,5859, chỉ +0,0004 so với hiện trạng | Giữ tín hiệu việc không trả lời. | Mức tăng nhỏ hơn độ lệch chuẩn giữa folds (~0,0065); thêm hai cột. | Chưa có bằng chứng thực tế để khẳng định cải thiện. |
| Bỏ các count features | CV Macro-F1 0,5837, thấp hơn hiện trạng 0,0017 | Giảm số cột và phần nào giảm tương quan do count được tạo từ cờ nhóm. | Điểm giảm nhẹ; chưa có ablation trên các nhóm cờ khác. | Chưa nên bỏ toàn bộ count features dựa trên kết quả này. |
| BernoulliNB trên 128 cờ | CV Macro-F1 0,6425; holdout 0,6553 | Likelihood hợp dữ liệu 0/1; tăng mạnh Recall lớp giữa; tốt hơn GaussianNB trên đúng 128 cờ. | Bỏ 16 biến ordinal/count; Recall hai lớp cực trị giảm so với GaussianNB. | Ứng viên tốt nhất theo Macro-F1 trong thử nghiệm hiện tại; nên dùng làm mô hình chính nếu mục tiêu coi trọng ba lớp ngang nhau, nhưng cần xác nhận trên split mới độc lập. |
| GaussianNB trên cùng 128 cờ | CV Macro-F1 0,5760; holdout 0,5729 | Đối chứng matched-feature để tách ảnh hưởng estimator khỏi số lượng cột. | Gaussian likelihood không khớp Bernoulli tự nhiên của các cờ. | Cho thấy riêng việc bỏ 16 cột không giải thích được BernoulliNB tốt hơn. |
| MultinomialNB trên 144 cột không âm | CV Macro-F1 0,5550 | Nhanh; về mặt điều kiện kỹ thuật, X không âm. | Ordinal codes không phải counts; kết quả thấp hơn GaussianNB. | Không chọn cho toàn bộ biểu diễn này. Chỉ cân nhắc trên ma trận đếm có ý nghĩa sự kiện. |
| ComplementNB trên 144 cột không âm | CV Macro-F1 0,4877 | Có thể hữu ích với dữ liệu đếm thưa và mất cân bằng. | Ba lớp cân bằng; Macro-F1 thấp nhất trong các ứng viên. | Không phù hợp làm lựa chọn hiện tại; không có lý do dùng để xử lý mất cân bằng ở dataset này. |

## 7. Diễn giải và giới hạn kết luận

### Điều số liệu ủng hộ

- BernoulliNB thắng GaussianNB trong 5-fold CV theo Macro-F1, với độ lệch chuẩn CV khoảng 0,0095; trên holdout cùng 128 cờ, BernoulliNB đạt 0,6553 so với GaussianNB 0,5729. Đây là đối chứng mạnh hơn việc chỉ so Bernoulli 128 cờ với Gaussian 144 cột.
- BernoulliNB đổi kiểu lỗi: lớp Trung bình được nhận diện tốt hơn rõ rệt, nhưng giảm recall cho Low/High. Nếu chi phí phân loại các lớp bằng nhau, Macro-F1 ủng hộ BernoulliNB; nếu ưu tiên không bỏ sót người lương cao hoặc thấp, phải cân nhắc recall riêng lớp trước khi chọn.
- Thay mean/median, RemoteWork mode/Unknown, missing indicators và bỏ count không tạo thay đổi lớn trong Macro-F1 CV. Các kết quả này không chứng minh phương pháp tương đương tuyệt đối; chúng chỉ cho thấy chưa có lợi ích rõ trên folds hiện tại.
- One-hot ordinal cải thiện Macro-F1 GaussianNB trong CV, nhưng không được dùng làm winner cuối vì BernoulliNB có Macro-F1 CV cao hơn. Candidate one-hot ordinal chưa được đo trên holdout, đúng theo quy tắc không dùng test để chọn nhiều phương án.
- MNB/CNB thua các biến thể trên cùng folds ở cấu hình mặc định. Kết quả không chứng minh mọi tham số MNB/CNB đều kém; nếu cần thử tuning, chỉ chọn alpha bằng CV nội bộ.

### Điều chưa được chứng minh

- Không có bằng chứng thí nghiệm rằng lớp lương có chồng lấn trong không gian đặc trưng là nguyên nhân gốc; confusion cho thấy nhầm lẫn, còn overlap cần phân tích phân phối/khả năng phân biệt riêng.
- Chưa so sánh cách gộp rare country/language với giữ nguyên từng category hoặc vocabulary train-only. Các cột đã được gộp trước khi dữ liệu split được tạo.
- Chưa so sánh ngưỡng outlier vì `processed_data.csv` và các split hiện tại đã qua lọc/clip. Muốn thử phải lấy bản dữ liệu trước lọc, giữ một manifest hàng và target, rồi tạo một thí nghiệm mới.
- Chưa kiểm tra significance test hoặc khoảng tin cậy trên nhiều outer splits. Độ lệch chuẩn 5 folds chỉ mô tả biến động giữa folds, không phải kiểm định BernoulliNB tốt hơn một cách tổng quát.

### Leakage còn tồn tại

Thí nghiệm giữ nguyên target theo yêu cầu, nhưng shared preprocessing tạo `Salary_Class` bằng qcut trước split, và chọn một số ngưỡng/encoding từ toàn bộ dữ liệu. Điều này là leakage ở nguồn dataset; pipeline so sánh chỉ đảm bảo các imputer/encoder mới fit trong fold train và không chọn phương pháp bằng test. Vì không được thay target hay dữ liệu hiện có, không thể tuyên bố đánh giá hoàn toàn leakage-free. Khuyến nghị cho lần làm lại là split-first, giữ target cố định được ánh xạ theo row ID nếu bắt buộc, rồi học vocabulary/rare thresholds/encoders từ train; leakage của ngưỡng target chỉ mất khi định nghĩa nhãn được cho phép thay đổi.

## 8. Kết luận đề xuất

Trong tập ứng viên của thí nghiệm so sánh ban đầu, BernoulliNB trên 128 cờ có Macro-F1 CV cao nhất. Pipeline CategoricalNB riêng chạy tiếp với cùng outer split và cùng 5-fold CV đạt Macro-F1 CV 0,6666, cao hơn BernoulliNB 0,6425 và GaussianNB 0,5854. Vì vậy CategoricalNB là ứng viên có điểm CV cao nhất trong các phương án đã đo; BernoulliNB vẫn là đối chứng phù hợp cho cờ nhị phân, GaussianNB là baseline lịch sử. CategoricalNB giữ 16 biến ordinal/count bằng quantile bins, trong khi BernoulliNB chỉ dùng 128 cờ.

Không nên tuyên bố CategoricalNB chắc chắn tốt hơn cho dữ liệu mới: preprocessing leakage được thừa hưởng, chỉ thử một cấu hình 5 quantile bins và chỉ có một outer holdout. Thêm nữa, holdout 70:30 đã được xem trong các lượt PVTA GaussianNB/BernoulliNB trước đó; vì vậy điểm CategoricalNB trên holdout là thăm dò, không phải xác nhận độc lập mới. Việc xếp hạng ứng viên trong pipeline CategoricalNB dựa trên CV train. Cần outer split mới hoặc khảo sát mới để xác nhận tổng quát; nếu muốn giữ liên tục 16 biến ordinal/count, có thể thử mô hình hỗn hợp trên validation train.

## 9. Files kết quả

Lượt cuối có matched-feature controls nằm ở `src/results/PVTA/method_comparison/comparison_20261203_144643_525005/`:

- `cv_fold_metrics.csv`, `cv_summary.csv`: metrics từng fold và mean/std của 11 ứng viên.
- `final_test_summary.csv`: GaussianNB hiện tại, GaussianNB trên 128 cờ, BernoulliNB trên cùng 128 cờ.
- `final_report_*.txt`: Precision/Recall/F1/support theo lớp.
- `final_confusion_matrix_*.csv` và `.png`: ma trận số và hình.
- `run_info.txt`: seed, split, selection criterion, leakage limitation, Python/scikit-learn version.

Các lượt trước được giữ nguyên để audit. `comparison_20261203_144220_699022` là lượt sơ bộ chưa có GaussianNB matched-feature; `comparison_20261203_144454_212342` có CV hợp lệ nhưng final holdout của GaussianNB binary-only chưa lọc 128 cột đúng cách, nên không dùng final summary của lượt đó. Chỉ dùng kết quả cuối ở `comparison_20261203_144643_525005` để kết luận; không có metrics cũ nào bị ghi đè.

## 10. Thí nghiệm CategoricalNB riêng

### Biểu diễn category

CategoricalNB yêu cầu mỗi feature là mã category nguyên không âm. Pipeline giữ cờ 0/1 như hai category, và dùng `KBinsDiscretizer(n_bins=5, strategy="quantile", encode="ordinal", subsample=None)` cho 16 feature ordinal/count. Discretizer fit riêng trong mỗi fold train; với holdout, fit trên outer-train rồi transform test. `CategoricalNB(alpha=1.0)` dùng Laplace smoothing; `min_categories` được đặt theo số category thực của từng feature.

Do nhiều biến rời rạc có giá trị lặp, một số quantile edges trùng và sklearn gộp bin có bề rộng gần zero. Trong outer-train schema, 7 feature có 5 bins, 4 có 4, 4 có 3, 1 có 2; 128 cờ nhị phân giữ hai giá trị. Cảnh báo được lưu trong `run_info.txt`, số category thực trong `categorical_feature_schema.csv`. Cách rời rạc hóa làm mất độ phân giải và kết quả phụ thuộc số bins; chưa chạy sensitivity cho số bins khác.

### Kết quả

| Phương pháp | Features | CV Accuracy | CV Precision macro | CV Recall macro | CV Macro-F1 | CV Weighted-F1 | Holdout Accuracy | Holdout Macro-F1 | Holdout Weighted-F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| GaussianNB hiện tại | 144 | 0,6208 | 0,6211 | 0,6207 | 0,5854 ± 0,0049 | 0,5855 | 0,6177 | 0,5805 | 0,5806 |
| BernoulliNB trên 128 cờ | 128 | 0,6422 | 0,6429 | 0,6422 | 0,6425 ± 0,0095 | 0,6425 | 0,6555 | 0,6553 | 0,6553 |
| CategoricalNB, quantile bins | 144 category | 0,6657 | 0,6680 | 0,6657 | **0,6666 ± 0,0052** | 0,6666 | **0,6726** | **0,6723** | **0,6724** |

| Lớp | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Thấp (0) | 0,7377 | 0,7215 | 0,7295 | 1.598 |
| Trung bình (1) | 0,5664 | 0,5611 | 0,5637 | 1.597 |
| Cao (2) | 0,7128 | 0,7351 | 0,7238 | 1.597 |

Confusion matrix CategoricalNB (hàng thực tế, cột dự đoán; thứ tự thấp/trung bình/cao):

| Thực tế \\ Dự đoán | Thấp | Trung bình | Cao |
|---|---:|---:|---:|
| Thấp | 1.153 | 339 | 106 |
| Trung bình | 334 | 896 | 367 |
| Cao | 76 | 347 | 1.174 |

So với GaussianNB, CategoricalNB nâng Recall lớp Trung bình từ 0,2260 lên 0,5611 và Macro-F1 holdout từ 0,5805 lên 0,6723. BernoulliNB có Recall lớp giữa 0,5429; CategoricalNB cao hơn nhẹ trong lần holdout này và cân bằng hơn giữa ba lớp. Tuy nhiên holdout đã được xem trong các thí nghiệm trước, nên điểm số này là thăm dò, không phải test mới độc lập; không dùng nó để chọn số bins. Xếp hạng CategoricalNB được xác định bằng CV train.

### Artifacts

- [`categorical_nb.py`](../code/PVTA/naive_bayes/categorical_nb.py): pipeline tách biệt, không ghi vào `src/datasets`.
- `src/results/PVTA/categorical_nb/categorical_nb_20261203_150224_921398/cv_summary.csv` và `cv_fold_metrics.csv`: kết quả CV.
- `src/results/PVTA/categorical_nb/categorical_nb_20261203_150224_921398/holdout_summary.csv`: metrics holdout đã lưu.
- `src/results/PVTA/categorical_nb/categorical_nb_20261203_150224_921398/categorical_feature_schema.csv`: số category/bin tối thiểu mỗi feature.
- Các report/confusion matrix CSV/PNG và `run_info.txt` cũng nằm trong thư mục run.

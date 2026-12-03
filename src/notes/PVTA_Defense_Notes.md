# Ghi chú bảo vệ phần PVTA

## 1. Phần việc phụ trách

PVTA phụ trách rà soát và mô tả tiền xử lý; kiểm tra sáu script dùng chung; huấn luyện, đánh giá Naive Bayes trên ba bộ chia 60:40, 70:30, 80:20; và thực nghiệm đối chứng có kiểm soát giữa các cách imputation, encoding và biến thể Naive Bayes.

Tài liệu tham chiếu chi tiết: [phân tích tiền xử lý](PVTA_Preprocessing_Analysis.md), [GaussianNB ba split](PVTA_Naive_Bayes.md), [so sánh phương pháp](PVTA_Method_Comparison.md), [đối chiếu nhánh dev](../../docs/PhanLab_dev_comparison.md).

## 2. Pipeline dữ liệu

Luồng dự kiến của nhóm là:

1. `1_remove_recommened_cols.py`: đọc khảo sát gốc, loại trường theo danh sách và giữ tạm trường lọc/tạo nhãn.
2. `2_filter_na.py`: yêu cầu có lương quy đổi, chỉ giữ đối tượng developer chuyên nghiệp và trạng thái `Employed`, bỏ lương gốc/tiền tệ khỏi dữ liệu đặc trưng.
3. `3_outlier.py`: giới hạn lương, tuổi không muốn khai báo, kinh nghiệm theo tuổi; clip `ToolCountWork`.
4. `4_nan_percentages.py`: thống kê thiếu; xử lý danh sách đa lựa chọn, `WorkExp`, `AISelect`, `AIAgents`.
5. `5_reduce_values.py`: gộp/mã hóa đặc trưng, tạo các cờ/count công nghệ, tạo `Salary_Class` từ tertile và bỏ lương liên tục khỏi X.
6. `6_train_test.py`: chia train/test phân tầng, điền thiếu bằng thống kê train, one-hot `RemoteWork` và xuất CSV.
7. Code riêng PVTA đọc các CSV split đã lưu, fit mô hình trên train và đo trên test. Code so sánh phương pháp thực hiện CV trên train 70%, chọn theo Macro-F1 rồi đánh giá các đối chứng đã định trước trên holdout.

Không chạy lại sáu script tiền xử lý trong các kiểm tra này vì chúng ghi đè CSV. Không thay đổi file dữ liệu gốc.

## 3. Lý do xử lý theo nhóm cột

| Nhóm cột | Cách xử lý và lý do | Mất mát/rủi ro cần thừa nhận |
|---|---|---|
| ID, văn bản tự do, thái độ/nguyện vọng, các khối khảo sát không liên quan trực tiếp | Bỏ theo danh sách thủ công để giảm nhiễu/chiều, tránh đưa ID hoặc câu trả lời mở chưa xử lý vào mô hình. | Chọn cột thủ công có thể bỏ thông tin hữu ích; nên chốt theo mục tiêu và kiểm tra ablation trên train, không chọn theo test. |
| `MainBranch`, `Employment` | Dùng để xác định quần thể; giữ developer chuyên nghiệp và `Employed`, rồi bỏ cột khỏi X. | Kết quả chỉ khái quát cho nhóm được giữ, không đại diện freelancer/người không khai lương. |
| `CompTotal`, `Currency`, `ConvertedCompYearly` | Không dùng lương gốc/tiền tệ làm đặc trưng; ConvertedCompYearly dùng tạo nhãn rồi bị loại khỏi X. | Lương bị lọc 3.000–1.000.000; tạo nhãn tertile trước split gây rò rỉ phân phối mục tiêu. |
| Age, EdLevel, OrgSize, PurchaseInfluence, AISelect | Mã ordinal vì có thứ tự tương đối; median/mode train xử lý thiếu. | Khoảng cách giữa mã không nhất thiết bằng nhau; có giá trị không map thành NaN; median có thể tạo mức giữa thang đo. |
| ICorPM, RemoteWork, Industry, DevType, Country | Biến danh nghĩa được gộp/mã hóa dummy; RemoteWork one-hot sau chia. | Gộp nhóm làm mất khác biệt; category hiếm/mới và missing có thể bị trộn hoặc bỏ khi schema train/test lệch. |
| WorkExp, YearsCode, ToolCountWork | Xử lý số liên tục/count; lọc trần kinh nghiệm, điền median train theo nhóm tuổi hoặc median chung, clip ToolCountWork ở 50. | Ngưỡng thủ công có thể loại mẫu hợp lệ; imputation/clip làm giảm biến thiên và có thể tạo selection bias. |
| LanguageHaveWorkedWith | Multi-hot; mục tần suất từ 3% được giữ, phần hiếm thành `Lang_Other`; thêm `Lang_count`. | Ngưỡng 3% tính trước split trong preprocessing hiện tại; tài liệu cũ từng ghi 0,3 (30%). Gộp rare mất danh tính công nghệ. |
| Database/Platform/Webframe/IDE/OS/Office/AIModels | Danh sách phân cách `;` được chuyển thành count và cờ nhóm đa nhãn để giảm chiều. | Các nhóm do người viết đặt, có thể bỏ chi tiết; count và cờ thành phần tương quan. Chuỗi trống/all-zero có thể lẫn không dùng với không trả lời. |
| `AISelect`, `AIAgents` | AISelect được mã mức dùng; AIAgents cuối cùng bị bỏ. | `Unknown` không có trong map AISelect nên trở thành NaN rồi bị median; điền Unknown AIAgents trước khi xóa là thao tác thừa. |

## 4. Ưu/nhược các phương pháp tiền xử lý

- **Median so với mean:** median bền với đuôi lệch và là lựa chọn hiện dùng cho phần lớn biến số; mean dùng mọi khoảng cách nhưng nhạy ngoại lệ. CV hiện tại cho mean ở YearsCode/ToolCountWork Macro-F1 0,5852 so với 0,5854 của hiện trạng; chưa có bằng chứng đổi sang mean.
- **Mode so với giữ category thiếu:** mode đơn giản nhưng ép người không trả lời vào category phổ biến; giữ `__MISSING__` bảo toàn trạng thái thiếu nhưng tạo nhóm riêng nhỏ. Thử nghiệm RemoteWork cho Macro-F1 khoảng 0,5851 so với 0,5854, chưa cho thấy cải thiện rõ.
- **Ordinal so với one-hot:** ordinal gọn nhưng ngầm coi khoảng cách mã có ý nghĩa; one-hot không áp khoảng cách nhưng tăng chiều. GaussianNB với one-hot các ordinal đạt CV Macro-F1 0,6100 so với 0,5854 hiện hành; đây là ứng viên tiền xử lý, nhưng chưa được đánh giá holdout trong thí nghiệm lựa chọn cuối.
- **Gộp rare category:** làm giảm cột thưa và bất ổn của nhóm ít mẫu, đổi lại mất sự khác nhau giữa nhãn. Threshold/vocabulary nên được học trong train fold; pipeline hiện tại đã tính một số tần suất trước split.
- **Xử lý outlier:** ngưỡng cố định dễ tái lập và phù hợp nếu là định nghĩa quần thể; nhưng không chứng minh điểm ngoài ngưỡng sai. Cần đo số lượng bị loại và chạy sensitivity trên dữ liệu nguồn trước lọc; chưa thực hiện trong nhiệm vụ này.
- **One-hot:** phù hợp biến danh nghĩa đơn trị; mỗi hàng thường bật một dummy. **Multi-hot:** phù hợp câu hỏi cho phép nhiều lựa chọn, mỗi hàng có thể bật nhiều cờ. Comment `5_reduce_values.py` gọi DevType/Country/Industry là multi-hot dù thao tác `get_dummies` trên trường đơn trị là one-hot.

## 5. Naive Bayes: cơ sở và lựa chọn

Quy tắc chung:

$$
\hat{c}=\arg\max_c P(c\mid x)
=\arg\max_c P(c)\prod_j P(x_j\mid c).
$$

Tích các likelihood dựa trên giả định **độc lập có điều kiện**: biết lớp rồi thì từng đặc trưng được xem độc lập với các đặc trưng khác. Đây là giả định đơn giản hóa; không có nghĩa các cột độc lập biên.

- **GaussianNB:** mỗi đặc trưng trong mỗi lớp được mô hình hóa bằng phân phối chuẩn với trung bình/phương sai ước lượng từ train. Dùng baseline ban đầu vì X đã là số và mô hình chạy nhanh. Hạn chế: nhiều cờ 0/1 không Gaussian; count/ordinal có thể lệch; đặc trưng có tương quan mạnh.
- **BernoulliNB:** mỗi cột là biến 0/1 và likelihood là Bernoulli. Phù hợp 128 cờ nhị phân; không sử dụng 16 ordinal/count trong thí nghiệm matched-feature.
- **CategoricalNB:** mỗi feature có một category rời rạc; ước lượng xác suất category theo lớp với Laplace smoothing. Cờ giữ nguyên category 0/1; ordinal/count cần rời rạc hóa thành mã category nguyên. Trong thí nghiệm, 16 biến được chia quantile bins; bin edges fit riêng trong mỗi train fold.
- **MultinomialNB:** hợp dữ liệu count/tần suất không âm; nhưng ordinal codes trong X không phải số đếm ngữ nghĩa. CV Macro-F1 hiện tại 0,5550.
- **ComplementNB:** biến thể dựa trên thống kê lớp bù, thường hữu ích với dữ liệu đếm thưa và mất cân bằng; các lớp ở đây gần cân bằng, CV Macro-F1 0,4877.

Kết quả không chứng minh một NB variant tối ưu toàn cục; nó cho biết ứng viên nào phù hợp hơn với cách biểu diễn và split được thử.

## 6. Train/Test, seed và leakage

### Ba split

| Tỷ lệ | Train/test rows | Công thức tái tạo đã xác minh | Seed provenance |
|---|---:|---|---|
| 60:40 | 9.583 / 6.390 | `test_size=0.4`, `random_state=42`, `stratify=y`, cùng thứ tự hàng từ processed_data và preprocessing train-only hiện hành tái tạo chính xác cả X/y. | Seed 42 tái tạo chính xác CSV hiện có. Commit chứa CSV không có generator riêng 60:40; không thể khẳng định lịch sử chạy gốc ngoài bằng chứng khớp nội dung. |
| 70:30 | 11.181 / 4.792 | `test_size=0.3`, `random_state=42`, `stratify=y`; khớp CSV. | Được ghi trực tiếp trong `6_train_test.py`; script này chỉ xuất 70:30. Comment cũ 80:20 đã được sửa thành 70:30, không thay tham số hay CSV. |
| 80:20 | 12.778 / 3.195 | `test_size=0.2`, `random_state=42`, `stratify=y`, cùng pipeline tái tạo chính xác X/y. | Seed 42 tái tạo chính xác CSV hiện có; commit không có generator riêng 80:20 nên không khẳng định lịch sử chạy ban đầu hơn mức bằng chứng này. |

Xác minh tái tạo chỉ đọc: ở cả ba tỷ lệ, y train/test, số thứ tự dòng, tên/thứ tự cột X và toàn bộ giá trị X đều khớp chính xác CSV đã lưu. Không ghi lại các CSV.

Trong Git, commit `dbbaa94a2bd76b75b65f7b077dafea59ceace1e0` (2026-11-30, thông điệp “xong lọc dữ liệu, chia train test 3 TH”) thêm cả 12 CSV của ba split và `6_train_test.py`; nội dung script được lưu chỉ tạo/ghi bộ 70:30. Vì thế có thể xác nhận seed 42 bằng phép tái tạo exact cho cả ba, nhưng không thể chỉ ra generator lịch sử đã chạy cho 60:40/80:20 từ mã trong commit đó.

### Leakage

`5_reduce_values.py` áp `pd.qcut` lên toàn bộ `ConvertedCompYearly` trước khi `6_train_test.py` chia. Hai ngưỡng tertile vì thế phụ thuộc cả lương của các hàng sau này thuộc test. Đây là leakage trong định nghĩa ranh giới target, không phải lương bị đưa trực tiếp vào X. Ngoài ra, tần suất Language/Country và một số vocabulary/dummy cũng hình thành trước split.

Cách khắc phục cho pipeline mới: ưu tiên ngưỡng lương nghiệp vụ chốt trước khi xem dữ liệu. Nếu bắt buộc dùng tertile, chia raw rows trước; tính cutpoints q33/q67 trên lương của outer-train hoặc từng inner-train fold; áp nguyên cutpoints đó lên validation/test; không yêu cầu test cân bằng. Nếu cần stratified split, có thể định nghĩa ngưỡng nghiệp vụ trước, tạo nhãn theo ngưỡng cố định rồi stratify. Thay đổi cách tạo nhãn làm khác target/membership lớp nên kết quả mới **không so trực tiếp** với accuracy/F1 cũ như cùng một bài toán; phải chạy lại mọi mô hình trên target mới và trình bày thành thí nghiệm khác. Pipeline dùng chung chưa được tự ý sửa.

## 7. Kết quả mô hình

### GaussianNB trên ba tỷ lệ

Đây là kết quả từ các CSV split có sẵn; đây không phải ba phép chia vừa được tạo lại.

| Train/test | Accuracy | Precision macro | Recall macro | F1 macro | F1 weighted |
|---|---:|---:|---:|---:|---:|
| 60:40 | 0,6191 | 0,6161 | 0,6190 | 0,5827 | 0,5828 |
| 70:30 | 0,6177 | 0,6146 | 0,6177 | 0,5805 | 0,5806 |
| 80:20 | 0,6131 | 0,6129 | 0,6130 | 0,5739 | 0,5740 |

### So sánh NB trên holdout 70:30

Biến thể và preprocessing được xếp hạng bằng 5-fold CV trên train 70%; test chỉ được tính sau bước đó. CategoricalNB cũng là ứng viên đã định trước trong pipeline riêng.

| Phương pháp | Features | CV Accuracy | CV Macro-F1 | Holdout Accuracy | Holdout Macro-F1 | Holdout Weighted-F1 |
|---|---:|---:|---:|---:|---:|---:|
| GaussianNB hiện tại | 144 | 0,6208 | 0,5854 | 0,6177 | 0,5805 | 0,5806 |
| BernoulliNB trên cờ nhị phân | 128 | 0,6422 | 0,6425 | 0,6555 | 0,6553 | 0,6553 |
| CategoricalNB, 5 quantile bins | 144 categorical codes | 0,6657 | 0,6666 | 0,6726 | 0,6723 | 0,6724 |

**Per-class holdout metrics:**

| Mô hình | Lớp | Precision | Recall | F1 | Support |
|---|---|---:|---:|---:|---:|
| GaussianNB | Thấp | 0,7019 | 0,7647 | 0,7320 | 1.598 |
| GaussianNB | Trung bình | 0,5730 | 0,2260 | 0,3242 | 1.597 |
| GaussianNB | Cao | 0,5688 | 0,8622 | 0,6854 | 1.597 |
| BernoulliNB | Thấp | 0,7225 | 0,7103 | 0,7163 | 1.598 |
| BernoulliNB | Trung bình | 0,5477 | 0,5429 | 0,5453 | 1.597 |
| BernoulliNB | Cao | 0,6954 | 0,7132 | 0,7042 | 1.597 |
| CategoricalNB | Thấp | 0,7377 | 0,7215 | 0,7295 | 1.598 |
| CategoricalNB | Trung bình | 0,5664 | 0,5611 | 0,5637 | 1.597 |
| CategoricalNB | Cao | 0,7128 | 0,7351 | 0,7238 | 1.597 |

**Confusion matrix holdout (hàng = thực tế, cột = dự đoán; thứ tự thấp/trung bình/cao):**

GaussianNB:

| | Thấp | Trung bình | Cao |
|---|---:|---:|---:|
| Thấp | 1.222 | 161 | 215 |
| Trung bình | 407 | 361 | 829 |
| Cao | 112 | 108 | 1.377 |

BernoulliNB:

| | Thấp | Trung bình | Cao |
|---|---:|---:|---:|
| Thấp | 1.135 | 354 | 109 |
| Trung bình | 340 | 867 | 390 |
| Cao | 96 | 362 | 1.139 |

CategoricalNB:

| | Thấp | Trung bình | Cao |
|---|---:|---:|---:|
| Thấp | 1.153 | 339 | 106 |
| Trung bình | 334 | 896 | 367 |
| Cao | 76 | 347 | 1.174 |

### Cách đọc kết quả

- Các lớp test cân bằng gần 1/3, nên class imbalance không giải thích recall lớp giữa thấp của GaussianNB.
- GaussianNB dự đoán đúng 361/1.597 mẫu Trung bình; BernoulliNB 867/1.597; CategoricalNB 896/1.597. CatNB confusion cho thấy lỗi hai chiều với Low/High giảm so với GaussianNB.
- CategoricalNB thắng theo Macro-F1 trong CV và holdout của thí nghiệm này, nhưng có một outer holdout duy nhất, target còn leakage từ preprocessing, và binnings được chọn ở mức 5 bins trước thử nghiệm. Không coi chênh lệch là bảo đảm cho dữ liệu khảo sát mới.
- Macro-F1 CV CatNB 0,6666 ± 0,0052; BernoulliNB 0,6425 ± 0,0095; GaussianNB 0,5854 ± 0,0049. Độ lệch chuẩn mô tả biến động 5 folds, không phải CI hay kiểm định ý nghĩa.
- `KBinsDiscretizer` báo bin quantile trùng: qua 5 folds và outer-train có 54 cảnh báo fold/feature; schema cuối có 128 cờ 0/1 và 16 biến đã discretize, trong đó 7 dùng 5 bins, 4 dùng 4, 4 dùng 3, 1 dùng 2. Nguyên nhân là biến ordinal/count rời rạc có nhiều giá trị trùng. Đây là mất độ phân giải cần ghi nhận.

## 8. Hạn chế và hướng cải thiện

- Split seed 42 tái tạo được nhưng lịch sử generator 60:40/80:20 không được lưu; nên đưa một script parameterized duy nhất và manifest (ratio, seed, stratify, source hash) vào repo để sinh lại sau này. Không chạy script đó trong nhiệm vụ này.
- Tạo target qcut trước split và chọn tần suất/vocabulary trước split gây leakage kế thừa. Cần pipeline split-first trong một phiên bản dữ liệu mới; không ghi đè CSV cũ.
- CategoricalNB có kết quả tốt nhất trong thí nghiệm hiện tại, nhưng cần outer split/lặp lại độc lập, kiểm tra sensitivity số bins (chỉ qua nested CV trên train) và đánh giá theo phân phối năm/nhóm địa lý trước khi công bố ưu thế tổng quát.
- BernoulliNB bỏ ordinal/count; CatNB discretize và mất độ phân giải. Có thể nghiên cứu mô hình hỗn hợp hoặc ablation có kiểm soát, không biến đổi dữ liệu theo kết quả test.
- Ngưỡng lương/outlier, thông tin thiếu, gộp rare category và taxonomy thủ công cần được rà soát theo miền; hiện chưa có sensitivity experiments cho các lựa chọn đó.

## 9. Câu hỏi giảng viên có thể hỏi và câu trả lời mẫu

1. **PVTA phụ trách phần nào?** Tiền xử lý/đánh giá pipeline, kiểm tra split, mô hình Naive Bayes và tài liệu kết quả.
2. **Target là gì?** `Salary_Class` có ba nhãn thấp 0, trung bình 1, cao 2, được tạo từ tertile ConvertedCompYearly trong preprocessing hiện hành.
3. **Vì sao không dùng ConvertedCompYearly làm X?** Vì đó là nguồn trực tiếp tạo target; đưa vào X sẽ rò rỉ nhãn.
4. **Tại sao loại CompTotal và Currency?** Đó là lương chưa chuẩn hóa theo đơn vị; sau khi dùng lương quy đổi làm target, giữ chúng trong X sẽ tiết lộ mục tiêu/đơn vị.
5. **Tại sao dùng stratify?** Để giữ tỷ lệ ba lớp tương tự giữa phần train/test khi target đã xác định.
6. **Random state của ba split là gì?** Tái tạo seed 42/stratify và preprocessing khớp chính xác cả ba X/y. Script được lưu trực tiếp chỉ tạo 70:30; commit không giữ generator hai split còn lại, nên đây là recipe tái tạo đã xác minh, không khẳng định lịch sử lệnh ban đầu.
7. **Comment trong script 6 có gì?** Trước đây ghi 80:20 trong khi `test_size=0.3`; đã sửa comment thành 70:30, không đổi tham số hay ghi CSV.
8. **Data leakage do qcut là gì?** Ngưỡng lớp được tính từ lương toàn bộ mẫu trước split, nên test ảnh hưởng định nghĩa target; dù cột lương bị loại khỏi X, đánh giá không hoàn toàn độc lập.
9. **Sửa qcut thế nào?** Tốt nhất chốt ngưỡng nghiệp vụ trước; nếu dùng tertile thì chia rows trước, fit cutpoints trên train fold và áp nguyên ngưỡng lên validation/test.
10. **Kết quả mới có so trực tiếp với target cũ được không?** Không nếu cutpoints/nhãn thay đổi; cần tạo thí nghiệm mới và chạy lại mọi mô hình dưới cùng target mới.
11. **GaussianNB giả định gì?** Feature có Gaussian likelihood theo từng lớp và độc lập có điều kiện giữa feature sau khi biết lớp.
12. **Vì sao GaussianNB được chọn ban đầu?** Theo yêu cầu và vì mọi cột hiện ở dạng số; đây là baseline nhanh, không phải khẳng định phân phối thực sự Gaussian.
13. **Vì sao cờ 0/1 không hợp Gaussian hoàn toàn?** Chúng là biến Bernoulli rời rạc, không phải Gaussian liên tục.
14. **BernoulliNB khác GaussianNB thế nào?** BernoulliNB dùng xác suất 0/1 cho mỗi cờ; GaussianNB ước lượng mean/variance và mật độ chuẩn cho giá trị số.
15. **BernoulliNB dùng những cột nào?** 128 cờ binary sau encoding; không đưa 16 ordinal/count vào mô hình này.
16. **CategoricalNB hoạt động ra sao?** Mỗi feature nhận một mã category rời rạc; trong từng lớp, mô hình đếm tần suất category và dùng Laplace smoothing để ước lượng likelihood.
17. **Tại sao phải bin dữ liệu trước CategoricalNB?** CategoricalNB cần integer category indices; continuous/count không thể được đưa như số thực. 16 biến không binary được quantile-bin, bin edges fit riêng từ tập train.
18. **CategoricalNB khác BernoulliNB thế nào?** Bernoulli là trường hợp hai category 0/1 theo từng feature; CategoricalNB tổng quát hóa cho nhiều category, ở đây dùng bins cho ordinal/count.
19. **Có bao nhiêu bins?** Đặt tối đa 5 quantile bins cho 16 biến không binary; do giá trị trùng, thực tế 7 biến có 5 bins, 4 có 4, 4 có 3, 1 có 2.
20. **Vì sao có warning duplicate bins?** Quantile edges trùng ở biến rời rạc/count có nhiều giá trị giống; scikit-learn loại bin width gần zero. Số category thực được lưu trong schema file.
21. **CatNB có dùng test để đặt cutpoint?** Không; mỗi fold discretizer fit trên fold train, và holdout discretizer fit trên outer-train rồi transform test.
22. **Mô hình nào thắng theo thí nghiệm hiện tại?** CategoricalNB 5 quantile bins đạt Macro-F1 CV 0,6666 và holdout 0,6723; kết luận giới hạn cho split/target hiện tại.
23. **BernoulliNB có cải thiện không?** Có so với GaussianNB trên cùng 128 cờ: Macro-F1 CV 0,6425 vs 0,5760, holdout 0,6553 vs 0,5729.
24. **Vì sao CategoricalNB có thể tốt hơn BernoulliNB?** Nó vẫn tận dụng 16 ordinal/count sau khi chia category, còn Bernoulli bỏ các biến đó; nhưng cần outer split mới để xác nhận tổng quát.
25. **Mất cân bằng có làm GaussianNB bỏ lớp giữa không?** Không thấy bằng chứng: support ba lớp gần bằng nhau; confusion matrix cho thấy mô hình dự đoán quá ít lớp giữa, nhưng nguyên nhân gốc cần phân tích thêm.
26. **Cặp đặc trưng nào tương quan?** Trên train 70%, WorkExp–YearsCode có Pearson r khoảng 0,87–0,88 trong từng lớp; điều này làm giả định độc lập có điều kiện đáng nghi.
27. **Tại sao Macro-F1 được dùng chọn?** Ba lớp được coi trọng ngang nhau và lớp trung bình khó; Macro-F1 không để lớp có nhiều mẫu lấn át lớp khác.
28. **Weighted-F1 để làm gì?** Cho biết F1 trung bình có trọng số theo support; lớp nhiều mẫu góp nhiều hơn. Với support cân bằng, nó gần Macro-F1.
29. **MultinomialNB có phù hợp không?** Dữ liệu không âm là điều kiện kỹ thuật cần nhưng chưa đủ; ordinal codes không phải counts. CV Macro-F1 hiện tại 0,5550 nên không chọn cấu hình toàn X này.
30. **ComplementNB có khắc phục class imbalance không?** Nó thường được dùng với count thưa và mất cân bằng, nhưng lớp hiện gần cân bằng; CV Macro-F1 0,4877, không cho lợi thế trong thử nghiệm này.
31. **Mean hay median tốt hơn?** Trong ablation đã chạy, mean của YearsCode/ToolCountWork có Macro-F1 0,5852 so với 0,5854; chưa có bằng chứng mean tốt hơn. Median bền hơn khi phân phối lệch.
32. **Ordinal encoding có luôn đúng với Age/EdLevel?** Có thể diễn đạt thứ tự nhưng giả định khoảng cách tuyến tính; CV one-hot ordinal tốt hơn với GaussianNB trong thí nghiệm, nhưng thay đổi category cần xác nhận thêm trên holdout mới.
33. **One-hot và multi-hot khác nhau thế nào?** One-hot cho một category đơn mỗi hàng; multi-hot cho câu hỏi cho phép bật nhiều lựa chọn. Các trường công nghệ phân cách dấu chấm phẩy dùng multi-hot/cờ nhóm.
34. **Có dùng test để chọn CatNB không?** Trong pipeline CategoricalNB, thứ hạng ứng viên dựa trên mean Macro-F1 CV 5-fold trên train; code không chọn bins theo holdout. Tuy nhiên holdout 70:30 đã được xem ở các so sánh PVTA trước, nên điểm CatNB holdout là thăm dò, không phải xác nhận độc lập mới.
35. **Giới hạn lớn nhất của kết luận là gì?** Leakage qcut/vocabulary đã tồn tại trong dữ liệu xử lý, chỉ một outer split, seed 60/80 được tái tạo chứ không có generator lịch sử, và CatNB phụ thuộc số bins. Cần thí nghiệm mới split-first/outer split độc lập.

## 10. Checklist hoàn thành

### Đã hoàn thành

- [x] Kiểm tra `6_train_test.py`; sửa comment 80:20 thành 70:30, giữ nguyên tham số và không chạy script.
- [x] Kiểm tra commit lưu các split: chứa cả 12 CSV cho ba tỷ lệ và script 6, nhưng không có generator riêng cho 60:40/80:20.
- [x] Tái tạo seed 42/stratify cùng pipeline trong bộ nhớ; X/y của 60:40, 70:30, 80:20 khớp chính xác CSV đã có.
- [x] Phân tích leakage của qcut toàn dữ liệu và mô tả cách split-first/fit ngưỡng train-only; không sửa pipeline dùng chung.
- [x] Tạo pipeline CategoricalNB riêng; quantile bin edges fit trong fold train và outer-train, không ghi vào dataset.
- [x] Chạy CV 5-fold và đánh giá holdout cho GaussianNB, BernoulliNB, CategoricalNB đã định trước.
- [x] Ghi rõ holdout 70:30 đã được dùng trong các lượt PVTA trước; điểm holdout CategoricalNB chỉ mang tính thăm dò, không phải test độc lập mới.
- [x] Lưu kết quả CategoricalNB riêng, giữ nguyên kết quả GaussianNB/BernoulliNB cũ.
- [x] Tạo ghi chú bảo vệ PVTA bằng tiếng Việt có dấu, gồm 35 câu hỏi và checklist.

Artifacts CategoricalNB chuẩn nằm tại `src/results/PVTA/categorical_nb/categorical_nb_20261203_150224_921398/`. Hai thư mục thử nghiệm sớm hơn dưới `src/results/PVTA/method_comparison/categorical_nb_20261203_145949_922012/` và `categorical_nb_20261203_150103_721894/` được giữ nguyên để audit; dùng thư mục categorical_nb chuẩn ở trên làm kết quả cuối. Một lượt đầu đã dừng sau khi lưu metrics do lỗi in đường dẫn; lượt sau hoàn tất nhưng ghi nhầm vào thư mục cha method_comparison. Không dùng các thư mục đó làm output canonical.

### Chưa hoàn thành / cần quyết định nhóm

- [ ] Không sửa cách tạo `Salary_Class` để tránh thay target/dữ liệu chung; leakage từ qcut trước split vẫn còn. Nhóm cần quyết định có tạo bộ dữ liệu phiên bản mới với cutpoints nghiệp vụ hoặc train-only hay không.
- [ ] Chưa lưu script lịch sử tạo 60:40/80:20. Seed 42 được xác minh bằng tái tạo exact, nhưng để provenance tương lai cần một generator thống nhất và manifest seed/ratio/version.
- [ ] CategoricalNB hiện là ứng viên thắng trên một outer holdout và 5-fold CV nội bộ; cần split ngoài/lặp seed hoặc dữ liệu khảo sát độc lập trước khi khẳng định ưu thế tổng quát.
- [ ] Chưa chạy sensitivity CV cho số bins khác, ngưỡng outlier, giữ rare categories, hay pipeline hoàn toàn split-first; các thử nghiệm đó cần được đăng ký trước và không dùng test hiện tại để chọn.

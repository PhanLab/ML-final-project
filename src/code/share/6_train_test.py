import pandas as pd
from sklearn.model_selection import train_test_split

# 1. Đọc dữ liệu đã tiền xử lý từ bước trước
df = pd.read_csv("./src/datasets/processed_data.csv")

# Tách đặc trưng (X) và nhãn mục tiêu (y)
X = df.drop(columns=["Salary_Class"])
y = df["Salary_Class"]

# 2. Chia tập Train / Test (80% / 20%) giữ nguyên tỷ lệ 3 lớp lương (stratify=y)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.3, random_state=42, stratify=y
)

# ==============================================================================
# 3. XỬ LÝ GIÁ TRỊ THIẾU (NaN) - CHỈ TÍNH THỐNG KÊ TRÊN TẬP X_train
# ==============================================================================

# 3.1. YearsCode: điền trung vị (median) theo nhóm tuổi (Age) tính trên X_train
age_yearscode_med = X_train.groupby("Age")["YearsCode"].median()
global_yearscode_med = X_train["YearsCode"].median()

X_train["YearsCode"] = (
    X_train["YearsCode"]
    .fillna(X_train["Age"].map(age_yearscode_med))
    .fillna(global_yearscode_med)
)
X_test["YearsCode"] = (
    X_test["YearsCode"]
    .fillna(X_test["Age"].map(age_yearscode_med))
    .fillna(global_yearscode_med)
)

# 3.2. Các cột số & thứ bậc: điền trung vị (median) tính trên X_train
median_cols = ["EdLevel", "OrgSize", "ToolCountWork", "AISelect"]
for col in median_cols:
    med_val = X_train[col].median()
    X_train[col] = X_train[col].fillna(med_val)
    X_test[col] = X_test[col].fillna(med_val)

# 3.3. Các cột nhị phân / phân loại: điền giá trị phổ biến nhất (mode) tính trên X_train
mode_cols = ["ICorPM", "PurchaseInfluence", "RemoteWork"]
for col in mode_cols:
    mode_val = X_train[col].mode()[0]
    X_train[col] = X_train[col].fillna(mode_val)
    X_test[col] = X_test[col].fillna(mode_val)

# ==============================================================================
# 4. ONE-HOT ENCODING CHO CỘT RemoteWork
# ==============================================================================

X_train = pd.get_dummies(X_train, columns=["RemoteWork"], prefix="Remote", dtype=int)
X_test = pd.get_dummies(X_test, columns=["RemoteWork"], prefix="Remote", dtype=int)

# Đồng bộ hóa danh sách và thứ tự cột của X_test khớp 100% với X_train
X_test = X_test.reindex(columns=X_train.columns, fill_value=0)

# Kiểm tra lại đảm bảo không còn bất kỳ giá trị NaN nào
assert X_train.isna().sum().sum() == 0, "X_train vẫn còn giá trị NaN!"
assert X_test.isna().sum().sum() == 0, "X_test vẫn còn giá trị NaN!"

print("Hoàn tất chuẩn bị dữ liệu sạch:")
print(f"- X_train: {X_train.shape} | y_train: {y_train.shape}")
print(f"- X_test : {X_test.shape} | y_test : {y_test.shape}")

X_train.to_csv("./src/datasets/7030/X_train70.csv", index=False)
X_test.to_csv("./src/datasets/7030/X_test30.csv", index=False)
y_train.to_csv("./src/datasets/7030/y_train70.csv", index=False)
y_test.to_csv("./src/datasets/7030/y_test30.csv", index=False)

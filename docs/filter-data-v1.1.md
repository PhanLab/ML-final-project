# Cột age

```json
    "Age": {
        "25-34 years old": 6327,
        "35-44 years old": 5258,
        "45-54 years old": 2168,
        "18-24 years old": 1433,
        "55-64 years old": 761,
        "65 years or older": 103
    },
```

- Dùng ordinal-encoding với mã 0-4 do tuổi có thứ tự.

# Cột EdLevel

```json
    "EdLevel": {
        "Bachelor\u2019s degree (B.A., B.S., B.Eng., etc.)": 7560,
        "Master\u2019s degree (M.A., M.S., M.Eng., MBA, etc.)": 4716,
        "Some college/university study without earning a degree": 1706,
        "Professional degree (JD, MD, Ph.D, Ed.D, etc.)": 713,
        "Secondary school (e.g. American high school, German Realschule or Gymnasium, etc.)": 636,
        "Associate degree (A.A., A.S., etc.)": 535,
        "Other (please specify):": 122,
        "Primary/elementary school": 52
    },
```

- Cũng ordinal-encoding.
- Nhóm "Other (please specify):" là Na, sau khi chia train/test điền med.
  - Điền med giúp trả về một số nguyên, thay vì lấy trung bình.
  - Tính trung bình ~ 3.008, med = 3 nên điền sao cx đc.

# Cột DevType

- Giá trị ban đầu nằm trong file orignial-values

- Giá trị mới:
  <br>

  ```DevType
  Full-stack            5757
  Back-end              3159
  Architect             1095
  Data/AI                986
  Desktop/Enterprise     897
  Front-end              826
  Management             731
  DevOps/Infra           662
  Embedded               640
  Mobile                 560
  Other                  719
  ```

- onehot

# Cột OrgSize

- Xóa 60 dòng: "Just me - I am a freelancer, sole proprietor, etc." do chỉ lấy "Employed" - ý ban đầu là những người bán sức lao động.

```
org_map = {
    "Less than 20 employees": 0,
    "20 to 99 employees": 1,
    "100 to 499 employees": 2,
    "500 to 999 employees": 3,
    "1,000 to 4,999 employees": 4,
    "5,000 to 9,999 employees": 5,
    "10,000 or more employees": 6,
    # "I don’t know" không map -> NaN, điền trung vị của train sau khi chia
}
```

# Cột ICorPM

- Có 2 giá trị &rarr; chuyển thành 0 / 1
- 1: PM, 0: IC
- Na thì sau chia train / test thì gán mode.

# Cột RemoteWork

- Rút gọn các giá trị
- Onehot
- 72 NaN - điền mode sau khi chia train test.

# Cột PurchaseInfluence

- Cột này hỏi về sức ảnh hưởng của bạn trong doanh nghiệp. (Liên quan gián tiếp với cấp bậc)
- Ordinal
- Gộp 2 'Yes, I endorsed a tool that' thành 1 nhóm - 1 - có đề xuất nhưng k mua.
- Gộp 2 'Yes, I influenced the purchase' thành 1 nhóm - 2 - có đề xuất và có mua.
- 0 - No
- Na điền mode sau khi chia train/test.

# Cột Industry

- Cột này multi-hot
- NaN nhét vào other.

# Cột Country

- khoảng 140 giá trị, nhiều nước rất ít giá trị, one-hot ra rất nhiều cột thưa (chỉ có 1 đến vài chục số 1)
- Giữ nước có 100 dòng trở lên. Còn lại tách thành other_highincome và other

# 2 cột AISelect & AIAgents

- Bỏ cột AIAgents đi vì nếu có dùng thì cũng sẽ dùng AISelect. Câu trả lời ý hệt AISelect chỉ thêm mỗi cái copilot, khó hiểu nếu ordinal.

- AISelect:
  - ordinal theo trình tự tần suất

# LanguageHaveWorkedWith

- multi-hot
- Chia nhóm các giá trị thay vì multi từng giá trị
- Việc chia nhóm phụ thuộc vào tần suất và mức độ liên quan của các giá trị
- Giữ lại các giá trị có tần suất > 0.3.
- na thì để 0 tất cả cột

# DatabaseHaveWorkedWith, PlatformHaveWorkedWith, WebframeHaveWorkedWith & DevEnvsHaveWorkedWith, ...

- multi-hot
- Chia nhóm các giá trị thay vì multi từng giá trị
- Việc chia nhóm phụ thuộc vào tần suất và mức độ liên quan của các giá trị
- na thì để 0 tất cả cột

# Kết quả cuối cùng

- NaN
  <br>
  "EdLevel": 129,
  "YearsCode": 39,
  "OrgSize": 192,
  "ICorPM": 218,
  "RemoteWork": 72,
  "PurchaseInfluence": 24,
  "ToolCountWork": 2365,
  "AISelect": 374,

- 15972 x 141
- Xử lý Na còn lại sau khi chia train/test:
  <br>
  YearsCode: Med theo nhóm Age
  EdLevel: Med
  OrgSize: Med
  ToolCountWork: Med
  AISelect: Med
  ICorPM: Mode
  PurchaseInfluence: Mode
  RemoteWork: mode -> onehot

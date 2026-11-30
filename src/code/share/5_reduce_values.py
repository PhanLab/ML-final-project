import json

import pandas as pd

df = pd.read_csv("./src/datasets/filtered_data.csv")

# ===========================================================

# Xóa cột OpSysPersonal use
df.drop(columns=["OpSysPersonal use"], inplace=True)

# ===========================================================

# Liệt kê tất cả các giá trị ở tất cả các cột

cols = df.columns.tolist()

filename = "original-values.json"

cols.remove("ConvertedCompYearly")
cols.remove("WorkExp")
cols.remove("YearsCode")
cols.remove("ToolCountWork")

with open(filename, "w") as f:
    json.dump({col: df[col].value_counts().to_dict() for col in cols}, f, indent=4)

# ===========================================================

# Xử lý cột Age
df["Age"] = df["Age"].replace(
    {
        "55-64 years old": "55 years or older",
        "65 years or older": "55 years or older",
    }
)

age_map = {
    "18-24 years old": 0,
    "25-34 years old": 1,
    "35-44 years old": 2,
    "45-54 years old": 3,
    "55 years or older": 4,
}

df["Age"] = df["Age"].map(age_map)

# print(df["Age"].value_counts())

# ===========================================================

# Xử lý cột EdLevel

ed_map = {
    "Primary/elementary school": 0,
    "Secondary school (e.g. American high school, German Realschule or Gymnasium, etc.)": 0,
    "Some college/university study without earning a degree": 1,
    "Associate degree (A.A., A.S., etc.)": 2,
    "Bachelor\u2019s degree (B.A., B.S., B.Eng., etc.)": 3,
    "Master\u2019s degree (M.A., M.S., M.Eng., MBA, etc.)": 4,
    "Professional degree (JD, MD, Ph.D, Ed.D, etc.)": 5,
    # "Other (please specify):" không map -> tự thành NaN
}

df["EdLevel"] = df["EdLevel"].map(ed_map)
# print(df["EdLevel"].value_counts())
# print(df["EdLevel"].isna().sum())
# print(df.shape[0])

# ===========================================================
# Xóa "Student" trong cột DevType
df = df[df["DevType"] != "Student"].copy()

dev_map = {
    "Developer, full-stack": "Full-stack",
    "Developer, back-end": "Back-end",
    "Developer, front-end": "Front-end",
    "Developer, mobile": "Mobile",
    "Developer, desktop or enterprise applications": "Desktop/Enterprise",
    "Developer, embedded applications or devices": "Embedded",
    "Architect, software or solutions": "Architect",
    "Engineering manager": "Management",
    "Senior executive (C-suite, VP, etc.)": "Management",
    "Project manager": "Management",
    "Product manager": "Management",
    "Founder, technology or otherwise": "Management",
    "DevOps engineer or professional": "DevOps/Infra",
    "Cloud infrastructure engineer": "DevOps/Infra",
    "System administrator": "DevOps/Infra",
    "Database administrator or engineer": "DevOps/Infra",
    "Data engineer": "Data/AI",
    "AI/ML engineer": "Data/AI",
    "Data scientist": "Data/AI",
    "Applied scientist": "Data/AI",
    "Developer, AI apps or physical AI": "Data/AI",
    "Data or business analyst": "Data/AI",
}

df["DevType"] = df["DevType"].map(dev_map)

# print(df["DevType"].value_counts())
# print(df["DevType"].isna().sum())
df["DevType"] = df["DevType"].fillna("Other")

# ===========================================================

# Xóa "Just me - I am a freelancer, sole proprietor, etc." trong cột OrgSize
df = df[df["OrgSize"] != "Just me - I am a freelancer, sole proprietor, etc."]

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
df["OrgSize"] = df["OrgSize"].map(org_map)

# ===========================================================

# Xử lý cột ICorPM
df["ICorPM"] = df["ICorPM"].map(
    {
        "Individual contributor": 0,
        "People manager": 1,
    }
)
# print(df["ICorPM"].value_counts(dropna=False))

# ===========================================================

# Xử lý cột RemoteWork
remote_map = {
    "Remote": "Remote",
    "Hybrid (some remote, leans heavy to in-person)": "Hybrid_InPerson",
    "Hybrid (some in-person, leans heavy to flexibility)": "Hybrid_Flexible",
    "In-person": "InPerson",
    "Your choice (very flexible, you can come in when you want or just as needed)": "Flexible",
}
df["RemoteWork"] = df["RemoteWork"].map(remote_map)
# print(df["RemoteWork"].value_counts(dropna=False))

# ===========================================================

# PurchaseInfluence
purchase_map = {
    "No": 0,
    "Yes, I endorsed a tool that was open-source and is currently used by more than just myself but no purchase was made": 1,
    "Yes, I endorsed a tool that was ultimately not purchased or used at my organization": 1,
    "Yes, I influenced the purchase of a substantial addition to the tech stack": 2,
    "Yes, I influenced the purchase of a tool that more than five colleagues use but it is not a substantial addition to the tech stack": 2,
}
df["PurchaseInfluence"] = df["PurchaseInfluence"].map(purchase_map)
# print(df["PurchaseInfluence"].value_counts(dropna=False).sort_index())

# ==========================================================

# Cột Industry
industry_map = {
    "Software Development": "Software",
    "Fintech": "Finance",
    "Banking/Financial Services": "Finance",
    "Insurance": "Finance",
    "Internet, Telecomm or Information Services": "Internet/IT",
    "Computer Systems Design and Services": "Internet/IT",
    "Healthcare": "Healthcare",
    "Manufacturing": "Manufacturing/Energy",
    "Energy": "Manufacturing/Energy",
    "Government": "Public/Education",
    "Higher Education": "Public/Education",
    "Retail and Consumer Services": "Retail",
    "Transportation, or Supply Chain": "Transport",
    "Media & Advertising Services": "Media",
    "Other:": "Other",
}
df["Industry"] = df["Industry"].map(industry_map)
# print(df["Industry"].value_counts(dropna=False))
df["Industry"] = df["Industry"].fillna("Other")

# ==========================================================

# Country
min_count = 100
df["Country"] = df["Country"].replace(
    {
        "Republic of Korea": "South Korea",
        "Republic of Moldova": "Moldova",
    }
)

vc = df["Country"].value_counts()
keep = set(vc[vc >= min_count].index)

high_income_small = {
    "Japan",
    "Singapore",
    "Hong Kong (S.A.R.)",
    "Taiwan",
    "South Korea",
    "United Arab Emirates",
    "Saudi Arabia",
    "Luxembourg",
    "Iceland",
    "Isle of Man",
    "Andorra",
    "Qatar",
    "Kuwait",
    "Bahrain",
    "Oman",
}


def group_country(c):
    if pd.isna(c):
        return "Other"
    if c in keep:
        return c
    if c in high_income_small:
        return "Other_HighIncome"
    return "Other"


df["Country"] = df["Country"].map(group_country)
# print(df["Country"].value_counts())
# print(df["Country"].nunique())
# print(df["Country"].isna().sum())

# ==========================================================

# AISelect

# Bỏ cột AIAgents
ai_map = {
    "No, and I don't plan to": 0,
    "No, but I plan to soon": 0,
    "Yes, I use AI tools monthly or infrequently": 1,
    "Yes, I use AI tools weekly": 2,
    "Yes, I use AI tools daily": 3,
    # "Unknown" để Na
}

df.drop(columns=["AIAgents"], inplace=True)
df["AISelect"] = df["AISelect"].map(ai_map)

# print(df["AISelect"].value_counts(dropna=False).sort_index())

# ==========================================================

# cols = [
#     "LanguageHaveWorkedWith",
#     "DatabaseHaveWorkedWith",
#     "PlatformHaveWorkedWith",
#     "WebframeHaveWorkedWith",
#     "DevEnvsHaveWorkedWith",
# ]

# for col in cols:
#     print(df[col].isna().sum())

# LanguageHaveWorkedWith

# print(df["LanguageHaveWorkedWith"].isna().sum())

lang = df["LanguageHaveWorkedWith"].str.get_dummies(sep=";")  # NaN -> hàng toàn 0

freq = lang.mean().sort_values(ascending=False)
# print(freq.round(3).head(30))

keep = freq[freq >= 0.03].index  # ngưỡng 3%
# print(len(keep), list(keep))

df["Lang_count"] = lang.sum(axis=1)

lang_top = lang[keep].copy()
lang_top.columns = [
    "Lang_"
    + c.split(" (")[0]
    .replace("/", "_")
    .replace("#", "Sharp")
    .replace("+", "p")
    .replace(" ", "_")
    for c in keep
]
rare_cols = freq[freq < 0.03].index
lang_top["Lang_Other"] = (lang[rare_cols].sum(axis=1) > 0).astype(int)
# vd: "Bash/Shell (all shells)" -> Lang_Bash_Shell, "C#" -> Lang_CSharp, "C++" -> Lang_Cpp

df = pd.concat([df.drop(columns=["LanguageHaveWorkedWith"]), lang_top], axis=1)

# =========================================================

# DatabaseHaveWorkedWith

# print(df["DatabaseHaveWorkedWith"].value_counts())
# print(df["DatabaseHaveWorkedWith"].isna().sum())

# col_name = (
#     "DatabaseHaveWorkedWith"  # Thay bằng "AIModelsHaveWorkedWith" khi kiểm tra cột cuối
# )

# # Tách các giá trị theo dấu ';' và đếm số lần xuất hiện
# counts = df[col_name].dropna().str.split(";").explode().value_counts()

# # Gom thành bảng gồm Số lượng và Tỷ lệ % trên tổng số dòng của df
# freq_df = pd.DataFrame(
#     {"So_luong": counts, "Ty_le_%": (counts / len(df) * 100).round(2)}
# )

# print(freq_df)

db_groups = {
    "DB_Relational_Open": {"PostgreSQL", "MySQL", "MariaDB", "Cockroachdb"},
    "DB_Relational_Corp": {"Microsoft SQL Server", "Oracle", "IBM DB2"},
    "DB_NoSQL": {
        "Redis",
        "MongoDB",
        "Dynamodb",
        "Cosmos DB",
        "Cassandra",
        "Valkey",
        "Neo4J",
        "Datomic",
    },
    "DB_Lightweight": {"SQLite", "H2", "Microsoft Access"},
    "DB_Search": {"Elasticsearch"},
    "DB_Analytics": {
        "BigQuery",
        "Snowflake",
        "InfluxDB",
        "Databricks SQL",
        "DuckDB",
        "Clickhouse",
        "Amazon Redshift",
    },
    "DB_Cloud_BaaS": {
        "Supabase",
        "Cloud Firestore",
        "Firebase Realtime Database",
        "Pocketbase",
    },
}

db_dummies = df["DatabaseHaveWorkedWith"].fillna("").str.get_dummies(sep=";")

# 1. Tạo cột đếm số lượng database
df["DB_count"] = db_dummies.sum(axis=1)

# 2. Gom nhóm nhị phân (0/1)
for group_name, members in db_groups.items():
    cols = [c for c in members if c in db_dummies.columns]
    df[group_name] = (db_dummies[cols].sum(axis=1) > 0).astype(int)

df.drop(columns=["DatabaseHaveWorkedWith"], inplace=True)

# print(df.iloc[0])

# ==========================================================

# PlatformHaveWorkedWith

# col_name = (
#     "PlatformHaveWorkedWith"  # Thay bằng "AIModelsHaveWorkedWith" khi kiểm tra cột cuối
# )

# # Tách các giá trị theo dấu ';' và đếm số lần xuất hiện
# counts = df[col_name].dropna().str.split(";").explode().value_counts()

# # Gom thành bảng gồm Số lượng và Tỷ lệ % trên tổng số dòng của df
# freq_df = pd.DataFrame(
#     {"So_luong": counts, "Ty_le_%": (counts / len(df) * 100).round(2)}
# )

# print(freq_df)

plat_groups = {
    "Plat_BigCloud": {
        "Amazon Web Services (AWS)",
        "Microsoft Azure",
        "Google Cloud",
        "IBM Cloud",
        "Yandex Cloud",
    },
    "Plat_Docker": {"Docker", "Podman"},
    "Plat_K8s_IaC_Ops": {
        "Kubernetes",
        "Terraform",
        "Ansible",
        "Prometheus",
        "Datadog",
        "Splunk",
        "New Relic",
    },
    "Plat_PaaS_Edge": {
        "Cloudflare",
        "Firebase",
        "Digital Ocean",
        "Vercel",
        "Netlify",
        "Supabase",
        "Heroku",
        "Railway",
    },
    "Plat_JS_Web_Tooling": {"npm", "Vite", "Yarn", "Webpack", "pnpm", "Bun"},
    "Plat_Backend_Build_Pkg": {
        "Pip",
        "NuGet",
        "Make",
        "Maven (build tool)",
        "Gradle",
        "Cargo",
        "MSBuild",
        "Composer",
        "Poetry",
        "Ninja",
    },
    "Plat_OS_PkgManager": {"Homebrew", "APT", "Chocolatey", "Pacman"},
}

plat_dummies = df["PlatformHaveWorkedWith"].fillna("").str.get_dummies(sep=";")

# 1. Tạo cột đếm số lượng công cụ
df["Plat_count"] = plat_dummies.sum(axis=1)

# 2. Gom nhóm nhị phân (0/1)
for group_name, members in plat_groups.items():
    cols = [c for c in members if c in plat_dummies.columns]
    df[group_name] = (plat_dummies[cols].sum(axis=1) > 0).astype(int)

df.drop(columns=["PlatformHaveWorkedWith"], inplace=True)

# ==========================================================

# WebframeHaveWorkedWith

# col_name = (
#     "WebframeHaveWorkedWith"  # Thay bằng "AIModelsHaveWorkedWith" khi kiểm tra cột cuối
# )

# # Tách các giá trị theo dấu ';' và đếm số lần xuất hiện
# counts = df[col_name].dropna().str.split(";").explode().value_counts()

# # Gom thành bảng gồm Số lượng và Tỷ lệ % trên tổng số dòng của df
# freq_df = pd.DataFrame(
#     {"So_luong": counts, "Ty_le_%": (counts / len(df) * 100).round(2)}
# )

# print(freq_df)

web_groups = {
    "Web_React_Ecosystem": {"React", "Next.js"},
    "Web_Other_Frontend": {"Angular", "Vue.js", "Blazor", "Svelte", "Nuxt.js", "Astro"},
    "Web_Backend_JS": {"Node.js", "Express", "NestJS", "Fastify", "Deno"},
    "Web_Backend_Corp": {"ASP.NET Core", "Spring Boot", "ASP.NET"},
    "Web_Backend_Py_Modern": {
        "FastAPI",
        "Flask",
        "Django",
        "Ruby on Rails",
        "Phoenix",
        "Axum",
    },
    "Web_CMS_Legacy": {
        "jQuery",
        "WordPress",
        "Laravel",
        "Symfony",
        "AngularJS",
        "Drupal",
    },
}

web_dummies = df["WebframeHaveWorkedWith"].fillna("").str.get_dummies(sep=";")

# 1. Tạo cột đếm số lượng framework
df["Web_count"] = web_dummies.sum(axis=1)

# 2. Gom nhóm nhị phân (0/1)
for group_name, members in web_groups.items():
    cols = [c for c in members if c in web_dummies.columns]
    df[group_name] = (web_dummies[cols].sum(axis=1) > 0).astype(int)

df.drop(columns=["WebframeHaveWorkedWith"], inplace=True)

# ==========================================================

# DevEnvsHaveWorkedWith

# vals = df["DevEnvsHaveWorkedWith"].values.unique().tolist()
# unique = set()
# for val in vals:
#     val = str(val).split(";")
#     for v in val:
#         unique.add(v)
# print(unique)

# print(df["DevEnvsHaveWorkedWith"].isna().sum())

# col_name = (
#     "DevEnvsHaveWorkedWith"  # Thay bằng "AIModelsHaveWorkedWith" khi kiểm tra cột cuối
# )

# # Tách các giá trị theo dấu ';' và đếm số lần xuất hiện
# counts = df[col_name].dropna().str.split(";").explode().value_counts()

# # Gom thành bảng gồm Số lượng và Tỷ lệ % trên tổng số dòng của df
# freq_df = pd.DataFrame(
#     {"So_luong": counts, "Ty_le_%": (counts / len(df) * 100).round(2)}
# )

# print(freq_df)

ide_groups = {
    "IDE_VSCode": {"Visual Studio Code", "VSCodium"},
    "IDE_AI_Native": {
        "Cursor",
        "Windsurf",
        "Trae",
        "Claude Code",
        "Cline and/or Roo",
        "Aider",
        "Bolt",
        "Lovable.dev",
    },
    "IDE_JetBrains_Pro": {
        "IntelliJ IDEA",
        "PyCharm",
        "WebStorm",
        "Rider",
        "PhpStorm",
        "RustRover",
    },
    "IDE_Enterprise_Mobile": {"Visual Studio", "Xcode", "Android Studio", "Eclipse"},
    "IDE_Terminal_Text": {"Vim", "Neovim", "Nano", "Sublime Text", "Zed", "Notepad++"},
    "IDE_Data_Notebook": {"Jupyter Notebook/JupyterLab"},
}

ide_dummies = df["DevEnvsHaveWorkedWith"].fillna("").str.get_dummies(sep=";")

# 1. Tạo cột đếm số lượng
df["IDE_count"] = ide_dummies.sum(axis=1)

# 2. Gom nhóm nhị phân (0/1)
for group_name, members in ide_groups.items():
    cols = [c for c in members if c in ide_dummies.columns]
    df[group_name] = (ide_dummies[cols].sum(axis=1) > 0).astype(int)

df.drop(columns=["DevEnvsHaveWorkedWith"], inplace=True)

# ==========================================================

# OpSysProfessional use

# vals = df["OpSysProfessional use"].values.unique().tolist()
# unique = set()
# for val in vals:
#     val = str(val).split(";")
#     for v in val:
#         unique.add(v)
# print(unique)

# col_name = (
#     "OpSysProfessional use"  # Thay bằng "AIModelsHaveWorkedWith" khi kiểm tra cột cuối
# )

# # Tách các giá trị theo dấu ';' và đếm số lần xuất hiện
# counts = df[col_name].dropna().str.split(";").explode().value_counts()

# # Gom thành bảng gồm Số lượng và Tỷ lệ % trên tổng số dòng của df
# freq_df = pd.DataFrame(
#     {"So_luong": counts, "Ty_le_%": (counts / len(df) * 100).round(2)}
# )

# print(freq_df)

os_groups = {
    "OS_Windows": {"Windows"},
    "OS_Linux_Native": {
        "Ubuntu",
        "Linux (non-WSL)",
        "Debian",
        "Arch",
        "Fedora",
        "NixOS",
        "Pop!_OS",
        "ChromeOS",
    },
    "OS_MacOS": {"MacOS"},
    "OS_WSL": {"Windows Subsystem for Linux (WSL)"},
    "OS_Mobile": {"iOS", "Android", "iPadOS"},
    "OS_Linux_Enterprise": {"Red Hat"},
}

os_dummies = df["OpSysProfessional use"].fillna("").str.get_dummies(sep=";")

# 1. Tạo cột đếm số lượng OS sử dụng
df["OS_count"] = os_dummies.sum(axis=1)

# 2. Gom nhóm nhị phân (0/1)
for group_name, members in os_groups.items():
    cols = [c for c in members if c in os_dummies.columns]
    df[group_name] = (os_dummies[cols].sum(axis=1) > 0).astype(int)

df.drop(columns=["OpSysProfessional use"], inplace=True)

# ==========================================================

# OfficeStackAsyncHaveWorkedWith

# vals = df["OfficeStackAsyncHaveWorkedWith"].values.unique().tolist()
# unique = set()
# for val in vals:
#     val = str(val).split(";")
#     for v in val:
#         unique.add(v)
# print(unique)

# col_name = "OfficeStackAsyncHaveWorkedWith"  # Thay bằng "AIModelsHaveWorkedWith" khi kiểm tra cột cuối

# # Tách các giá trị theo dấu ';' và đếm số lần xuất hiện
# counts = df[col_name].dropna().str.split(";").explode().value_counts()

# # Gom thành bảng gồm Số lượng và Tỷ lệ % trên tổng số dòng của df
# freq_df = pd.DataFrame(
#     {"So_luong": counts, "Ty_le_%": (counts / len(df) * 100).round(2)}
# )

# print(freq_df)

office_groups = {
    "Office_GitHub": {"GitHub"},
    "Office_Jira_Confluence": {"Jira", "Confluence"},
    "Office_GitLab_DevOps": {
        "GitLab",
        "Azure Devops",
        "Redmine",
        "YouTrack",
        "Microsoft Planner",
    },
    "Office_Docs_Notes": {
        "Markdown File",
        "Obsidian",
        "Wikis",
        "Google Colab",
        "Doxygen",
    },
    "Office_Modern_Collab": {
        "Miro",
        "Notion",
        "Lucid (includes Lucidchart)",
        "Linear",
        "Stack Overflow for Teams",
        "Airtable",
        "Coda",
    },
    "Office_Light_Task": {
        "Google Workspace",
        "Trello",
        "Asana",
        "Clickup",
        "Monday.com",
    },
}

office_dummies = (
    df["OfficeStackAsyncHaveWorkedWith"].fillna("").str.get_dummies(sep=";")
)

# 1. Tạo cột đếm số lượng công cụ
df["Office_count"] = office_dummies.sum(axis=1)

# 2. Gom nhóm nhị phân (0/1)
for group_name, members in office_groups.items():
    cols = [c for c in members if c in office_dummies.columns]
    df[group_name] = (office_dummies[cols].sum(axis=1) > 0).astype(int)

df.drop(columns=["OfficeStackAsyncHaveWorkedWith"], inplace=True)

# ==========================================================

# AIModelsHaveWorkedWith

# vals = df["AIModelsHaveWorkedWith"].values.unique().tolist()
# unique = set()
# for val in vals:
#     val = str(val).split(";")
#     for v in val:
#         unique.add(v)
# print(unique)

# col_name = (
#     "AIModelsHaveWorkedWith"  # Thay bằng "AIModelsHaveWorkedWith" khi kiểm tra cột cuối
# )

# # Tách các giá trị theo dấu ';' và đếm số lần xuất hiện
# counts = df[col_name].dropna().str.split(";").explode().value_counts()

# # Gom thành bảng gồm Số lượng và Tỷ lệ % trên tổng số dòng của df
# freq_df = pd.DataFrame(
#     {"So_luong": counts, "Ty_le_%": (counts / len(df) * 100).round(2)}
# )

# print(freq_df)

ai_groups = {
    "AI_OpenAI_Chat": {"openAI GPT (chatbot models)"},
    "AI_Claude": {"Anthropic: Claude Sonnet"},
    "AI_Reasoning": {
        "openAI Reasoning models",
        "Gemini (Pro Reasoning models)",
        "DeepSeek (R- Reasoning models)",
    },
    "AI_Fast_Search_Gen": {
        "Gemini (Flash general purpose models)",
        "openAI Image generating models",
        "Perplexity Sonar models",
        "X Grok models",
    },
    "AI_Open_Weights": {
        "Meta Llama (all models)",
        "DeepSeek (V- General purpose models)",
        "Mistral AI models",
        "Microsoft Phi-4 models",
        "Alibaba Cloud Qwen models",
    },
    "AI_Enterprise_Niche": {
        "Amazon Titan models",
        "Cohere: Command A",
        "Reka (Flash 3 or other Reka models)",
    },
}

ai_dummies = df["AIModelsHaveWorkedWith"].fillna("").str.get_dummies(sep=";")

# 1. Tạo cột đếm số lượng mô hình AI sử dụng
df["AI_count"] = ai_dummies.sum(axis=1)

# 2. Gom nhóm nhị phân (0/1)
for group_name, members in ai_groups.items():
    cols = [c for c in members if c in ai_dummies.columns]
    df[group_name] = (ai_dummies[cols].sum(axis=1) > 0).astype(int)

df.drop(columns=["AIModelsHaveWorkedWith"], inplace=True)

# ==========================================================
# ==========================================================
# ==========================================================

# print(df.iloc[0].to_dict())
# Còn chuyển cột chữ sang số. Tạo nhãn
# print(df["DevType"].value_counts(dropna=False))
# print(df["RemoteWork"].value_counts(dropna=False))
# print(df["Country"].value_counts(dropna=False))
# print(df["Industry"].value_counts(dropna=False))

# Multi-hot: DevType, Country, Industry
multi_hot_cols = ["DevType", "Country", "Industry"]
df = pd.get_dummies(df, columns=multi_hot_cols, dtype=int)

# Cột RemoteWork sau khi chia train/test cần one-hot
# print(df.iloc[0].to_dict())

# ==========================================================
# Tạo nhãn cho ConvertedCompYearly
df["Salary_Class"], bins = pd.qcut(
    df["ConvertedCompYearly"],
    q=3,
    labels=[0, 1, 2],  # 0: Low, 1: Medium, 2: High
    retbins=True,
)
df["Salary_Class"] = df["Salary_Class"].astype(int)
df.drop(columns=["ConvertedCompYearly"], inplace=True)
# print(
#     f"Ngưỡng chia tertile (USD/năm): Low <= {bins[1]:,.0f} | Medium <= {bins[2]:,.0f} | High > {bins[2]:,.0f}"
# )
# print(df["Salary_Class"].value_counts().sort_index())

# ==========================================================

# print(df.isna().sum().to_dict())
na_json = json.dumps(df.isna().sum().to_dict(), indent=4)
print(na_json)
print(df.shape)
df.to_csv("./src/datasets/processed_data.csv", index=False)

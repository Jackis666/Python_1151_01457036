"""HW11 Step 2 - Data Cleaning：raw_books.csv -> cleaned_books.csv"""
import numpy as np
import pandas as pd

RATING_MAP = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}

df = pd.read_csv("raw_books.csv", dtype=str, encoding="utf-8-sig")
before = len(df)
print(f"清理前資料筆數：{before}")
print("清理前缺失值：\n", df.isna().sum().to_string(), sep="")
print("清理前範例：\n", df.head(3).to_string(), sep="")

# 1) 移除字串前後多餘空白（含換行）
for col in df.columns:
    df[col] = df[col].str.strip()
df = df.replace("", np.nan)

# 2) 價格：移除貨幣符號 (£, Â 等亂碼) 後轉 float
df["Price"] = pd.to_numeric(df["Price"].str.extract(r"(\d+(?:\.\d+)?)")[0], errors="coerce")

# 3) 評價：文字 -> 1~5 整數
df["Rating"] = df["Rating"].str.strip().str.capitalize().map(RATING_MAP)

# 4) 庫存：擷取括號內數字，轉整數 (例如 "In stock (22 available)" -> 22)
df["Stock"] = pd.to_numeric(df["Stock"].str.extract(r"(\d+)")[0], errors="coerce")

# 5) 缺失值：關鍵欄位缺值的資料無法分析，予以移除
missing_before = df.isna().sum()
df = df.dropna(subset=["UPC", "Title", "Category", "Price", "Rating", "Stock"])
n_missing = before - len(df)

# 6) 依 UPC 移除重複商品
n_dup = df.duplicated(subset="UPC").sum()
df = df.drop_duplicates(subset="UPC", keep="first")

# 7) 不合理數值：價格 <= 0、評價不在 1~5、庫存 < 0
bad = (df["Price"] <= 0) | (~df["Rating"].between(1, 5)) | (df["Stock"] < 0)
n_bad = int(bad.sum())
df = df[~bad]

df["Rating"] = df["Rating"].astype(int)
df["Stock"] = df["Stock"].astype(int)
df = df.reset_index(drop=True)
df.to_csv("cleaned_books.csv", index=False, encoding="utf-8-sig")

print(f"\n缺失值移除：{n_missing} 筆")
print(f"重複 UPC 移除：{n_dup} 筆")
print(f"不合理數值移除：{n_bad} 筆")
print(f"清理後資料筆數：{len(df)}  (清理前 {before} -> 清理後 {len(df)})")
print("清理後資料型態：\n", df.dtypes.to_string(), sep="")
print("清理後範例：\n", df.head(3).to_string(), sep="")

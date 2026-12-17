"""HW11 Step 3 - Data Analysis (NumPy + Pandas)"""
import numpy as np
import pandas as pd

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 20)
pd.set_option("display.max_rows", 200)

df = pd.read_csv("cleaned_books.csv", encoding="utf-8-sig")
df["StockValue"] = df["Price"] * df["Stock"]          # 每本書的庫存標價總值

print("【1】書籍總數與分類數")
print(f"  書籍數量：{len(df)}，分類數量：{df['Category'].nunique()}")

print("\n【2】價格統計 (£)")
p = df["Price"].to_numpy()
print(f"  平均 {np.mean(p):.2f}｜中位數 {np.median(p):.2f}｜最高 {np.max(p):.2f}｜最低 {np.min(p):.2f}")
print(f"  標準差：母體(NumPy) {np.std(p):.2f}｜樣本(Pandas) {df['Price'].std():.2f}")

cat = (df.groupby("Category")
         .agg(book_count=("UPC", "count"),
              avg_price=("Price", "mean"),
              avg_rating=("Rating", "mean"),
              stock_value=("StockValue", "sum"))
         .round(2)
         .sort_values("book_count", ascending=False))

print("\n【3】各分類商品數量、平均價格、平均評價")
print(cat[["book_count", "avg_price", "avg_rating"]].to_string())

print("\n【4】平均價格最高的 5 種分類")
print(cat.sort_values("avg_price", ascending=False)["avg_price"].head(5).to_string())

print("\n【5】平均評價最高的 5 種分類")
print(cat.sort_values("avg_rating", ascending=False)["avg_rating"].head(5).to_string())

print("\n【6】價格 < £20 且評價 >= 4 星的書籍")
good = df[(df["Price"] < 20) & (df["Rating"] >= 4)].sort_values(["Price", "Title"])
print(f"  共 {len(good)} 本")
print(good[["Title", "Category", "Price", "Rating", "Stock"]].to_string(index=False))
good.to_csv("cheap_high_rating_books.csv", index=False, encoding="utf-8-sig")

total = df["StockValue"].sum()
print(f"\n【7】全部書籍庫存標價總值：£{total:,.2f}")

print("\n【8】各分類庫存標價總值 (£)")
print(cat["stock_value"].sort_values(ascending=False).to_string())

cat.reset_index().to_csv("category_analysis.csv", index=False, encoding="utf-8-sig")
print("\n【9】分類統計已儲存：category_analysis.csv")

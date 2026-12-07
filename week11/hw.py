import math
import os
import time
from urllib.parse import urljoin

import numpy as np
import pandas as pd
import requests
from bs4 import BeautifulSoup

# 所有檔案都存在程式所在資料夾，不受執行位置影響
DIR = os.path.dirname(os.path.abspath(__file__))
RAW_CSV = os.path.join(DIR, "raw_books.csv")
CLEAN_CSV = os.path.join(DIR, "cleaned_books.csv")
CATEGORY_CSV = os.path.join(DIR, "category_analysis.csv")

START_URL = "https://books.toscrape.com/catalogue/page-1.html"
DELAY = 0.5  # 每次請求間隔(秒)，控制請求頻率
RATING_MAP = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}
SIZES = [1_000, 10_000, 100_000, 1_000_000]
RUNS = 10

session = requests.Session()


# ======================= 1. Web Scraping =======================
def get_soup(url):
    resp = session.get(url, timeout=10)
    resp.raise_for_status()
    resp.encoding = "utf-8"
    time.sleep(DELAY)
    return BeautifulSoup(resp.text, "html.parser")


def parse_book(soup, url):
    """解析單一商品頁，欄位保留原始文字，清理留給後面步驟"""
    table = {tr.th.text: tr.td.text for tr in soup.select("table.table-striped tr")}
    crumbs = soup.select("ul.breadcrumb li")
    rating_tag = soup.select_one("p.star-rating")
    return {
        "UPC": table.get("UPC"),
        "Title": soup.select_one("h1").text,
        "Category": crumbs[2].text if len(crumbs) >= 3 else None,
        "Price": soup.select_one("p.price_color").text,
        "Rating": next((c for c in rating_tag["class"] if c != "star-rating"), None)
        if rating_tag else None,
        "Stock": soup.select_one("p.availability").text,
        "URL": url,
    }


def scrape():
    rows = []
    page_url = START_URL
    page_no = 0
    while page_url:  # 依「下一頁」按鈕自動跨頁，不寫死頁數
        page_no += 1
        print(f"正在擷取第 {page_no} 頁：{page_url}")
        soup = get_soup(page_url)
        for a in soup.select("article.product_pod h3 a"):
            book_url = urljoin(page_url, a["href"])
            try:
                rows.append(parse_book(get_soup(book_url), book_url))
            except Exception as e:
                print(f"  略過 {book_url}：{e}")
        nxt = soup.select_one("li.next a")
        page_url = urljoin(page_url, nxt["href"]) if nxt else None

    df = pd.DataFrame(rows)
    df.to_csv(RAW_CSV, index=False, encoding="utf-8-sig")
    print(f"\n共爬取 {len(df)} 筆，欄位：{list(df.columns)}")
    print(df.head())


# ======================= 2. Data Cleaning =======================
def clean():
    df = pd.read_csv(RAW_CSV, dtype=str, encoding="utf-8-sig")
    before = len(df)
    print(f"清理前資料筆數：{before}")

    for c in df.columns:  # 去除字串前後空白
        df[c] = df[c].str.strip()

    # 價格：移除貨幣符號(含亂碼 Â)，轉 float
    df["Price"] = pd.to_numeric(df["Price"].str.replace(r"[^0-9.]", "", regex=True), errors="coerce")
    df["Rating"] = df["Rating"].map(RATING_MAP)  # 文字 -> 1~5
    df["Stock"] = pd.to_numeric(df["Stock"].str.extract(r"(\d+)")[0], errors="coerce")

    print("\n缺失值數量：")
    print(df.isna().sum())

    df = df.dropna(subset=["UPC", "Title", "Category", "Price", "Rating", "Stock"])
    df = df.drop_duplicates(subset="UPC", keep="first")  # 依 UPC 去重
    bad = (df["Price"] <= 0) | (~df["Rating"].between(1, 5)) | (df["Stock"] < 0)
    print(f"\n不合理資料筆數：{int(bad.sum())}")
    df = df[~bad].copy()

    df["Rating"] = df["Rating"].astype(int)
    df["Stock"] = df["Stock"].astype(int)
    df["Price"] = df["Price"].astype(float)

    df.to_csv(CLEAN_CSV, index=False, encoding="utf-8-sig")
    print(f"\n清理後資料筆數：{len(df)}（移除 {before - len(df)} 筆）")
    print(df.dtypes)


# ======================= 3. Data Analysis =======================
def analyze():
    df = pd.read_csv(CLEAN_CSV, encoding="utf-8-sig")
    df["StockValue"] = df["Price"] * df["Stock"]

    print(f"1. 書籍總數：{len(df)} 本，分類：{df['Category'].nunique()} 種")

    p = df["Price"].to_numpy()
    print("\n2. 價格統計")
    print(f"   平均 £{np.mean(p):.2f}，中位數 £{np.median(p):.2f}，"
          f"最高 £{np.max(p):.2f}，最低 £{np.min(p):.2f}，標準差 £{np.std(p, ddof=1):.2f}")

    cat = df.groupby("Category").agg(
        Count=("UPC", "count"),
        AvgPrice=("Price", "mean"),
        AvgRating=("Rating", "mean"),
        StockValue=("StockValue", "sum"),
    ).round(2)
    print("\n3. 各分類商品數量、平均價格、平均評價")
    print(cat[["Count", "AvgPrice", "AvgRating"]].to_string())

    print("\n4. 平均價格最高的五種分類")
    print(cat["AvgPrice"].nlargest(5).to_string())

    print("\n5. 平均評價最高的五種分類")
    print(cat["AvgRating"].nlargest(5).to_string())

    cheap = df[(df["Price"] < 20) & (df["Rating"] >= 4)]
    print(f"\n6. 價格低於 £20 且評價至少 4 星的書籍：共 {len(cheap)} 本")
    print(cheap[["Title", "Category", "Price", "Rating"]].to_string(index=False))

    print(f"\n7. 全部書籍庫存標價總值：£{df['StockValue'].sum():,.2f}")

    print("\n8. 各分類庫存標價總值")
    print(cat["StockValue"].sort_values(ascending=False).to_string())

    cat.reset_index().to_csv(CATEGORY_CSV, index=False, encoding="utf-8-sig")
    print("\n9. 已儲存 category_analysis.csv")


# ======================= 4. Performance Comparison =======================
def timeit(func):
    times = []
    result = None
    for _ in range(RUNS):
        t0 = time.perf_counter()
        result = func()
        times.append(time.perf_counter() - t0)
    return result, sum(times) / RUNS


def performance():
    base = pd.read_csv(CLEAN_CSV, encoding="utf-8-sig")
    print(f"{'筆數':>10} | {'Python List':>14} | {'NumPy':>14} | {'Pandas':>14}  (平均秒數)")
    for n in SIZES:
        idx = np.arange(n) % len(base)  # 重複原始資料擴增到 n 筆
        price_np = base["Price"].to_numpy()[idx]
        stock_np = base["Stock"].to_numpy()[idx]
        # 計時範圍外先建好三種資料結構
        price_list, stock_list = price_np.tolist(), stock_np.tolist()
        price_s, stock_s = pd.Series(price_np), pd.Series(stock_np)

        r_list, t_list = timeit(lambda: sum(p * s for p, s in zip(price_list, stock_list)))
        r_np, t_np = timeit(lambda: float(np.sum(price_np * stock_np)))
        r_pd, t_pd = timeit(lambda: float((price_s * stock_s).sum()))

        # 浮點數加總順序不同有極小誤差，用 isclose 確認結果一致
        assert math.isclose(r_list, r_np, rel_tol=1e-9) and math.isclose(r_list, r_pd, rel_tol=1e-9)
        print(f"{n:>10,} | {t_list:>14.6f} | {t_np:>14.6f} | {t_pd:>14.6f}   總值=£{r_list:,.2f}")


def section(title):
    print(f"\n{'=' * 10} {title} {'=' * 10}")


def main():
    section("1. Web Scraping")
    if os.path.exists(RAW_CSV):
        ans = input("已有 raw_books.csv，要重新爬取嗎？(y/N)：").strip().lower()
        if ans == "y":
            scrape()
    else:
        scrape()
    section("2. Data Cleaning")
    clean()
    section("3. Data Analysis")
    analyze()
    section("4. Performance Comparison")
    performance()


if __name__ == "__main__":
    main()
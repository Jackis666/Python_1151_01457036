"""HW11 Step 1 - Web Scraping：爬取 books.toscrape.com 全站書籍 -> raw_books.csv

流程：
  1. 從首頁開始，逐頁解析書籍列表，取得每本書的商品網址。
  2. 以「下一頁」按鈕 (li.next) 是否存在決定是否繼續，不寫死頁數或書籍數量。
  3. 進入每本書的商品頁，擷取 UPC / Title / Category / Price / Rating / Stock / URL。
  4. 每個請求之間暫停 DELAY 秒，並在失敗時重試，避免對網站造成負擔。
用法： python step1_scrape.py [起始網址]
"""
import sys
import time
from urllib.parse import urljoin

import pandas as pd
import requests
from bs4 import BeautifulSoup

START_URL = sys.argv[1] if len(sys.argv) > 1 else "https://books.toscrape.com/"
OUTPUT = "raw_books.csv"
DELAY = 0.3          # 每次請求間隔(秒)
RETRIES = 3
HEADERS = {"User-Agent": "Mozilla/5.0 (HW11 educational scraper)"}

session = requests.Session()
session.headers.update(HEADERS)


def get_soup(url):
    """取得網頁並解析；失敗時重試。每次呼叫後暫停以控制請求頻率。"""
    for attempt in range(1, RETRIES + 1):
        try:
            resp = session.get(url, timeout=15)
            resp.raise_for_status()
            resp.encoding = "utf-8"            # 否則 £ 會變成 Â£
            time.sleep(DELAY)
            return BeautifulSoup(resp.text, "lxml")
        except requests.RequestException as e:
            print(f"  [重試 {attempt}/{RETRIES}] {url} -> {e}")
            time.sleep(1.5 * attempt)
    raise RuntimeError(f"無法取得 {url}")


def parse_book(url):
    soup = get_soup(url)
    info = {row.th.get_text(strip=True): row.td.get_text(strip=True)
            for row in soup.select("table.table-striped tr")}
    crumbs = soup.select("ul.breadcrumb li a")      # Home > Books > <Category>
    rating_tag = soup.select_one("p.star-rating")
    rating = next((c for c in rating_tag["class"] if c != "star-rating"), "") if rating_tag else ""
    title_tag = soup.select_one("div.product_main h1")
    price_tag = soup.select_one("div.product_main p.price_color")
    stock_tag = soup.select_one("div.product_main p.availability")
    return {
        "UPC": info.get("UPC", ""),
        "Title": title_tag.get_text() if title_tag else "",
        "Category": crumbs[-1].get_text() if len(crumbs) >= 3 else "",
        "Price": price_tag.get_text() if price_tag else "",
        "Rating": rating,
        "Stock": stock_tag.get_text() if stock_tag else "",
        "URL": url,
    }


def main():
    rows, page_url, page_no = [], START_URL, 0
    while page_url:                                  # 跨頁爬取，直到沒有下一頁
        page_no += 1
        soup = get_soup(page_url)
        links = [urljoin(page_url, a["href"]) for a in soup.select("article.product_pod h3 a")]
        print(f"第 {page_no} 頁：{len(links)} 本  ({page_url})")
        for link in links:
            rows.append(parse_book(link))
        nxt = soup.select_one("li.next a")
        page_url = urljoin(page_url, nxt["href"]) if nxt else None

    df = pd.DataFrame(rows, columns=["UPC", "Title", "Category", "Price", "Rating", "Stock", "URL"])
    df.to_csv(OUTPUT, index=False, encoding="utf-8-sig")
    print(f"\n爬取完成：共 {page_no} 頁、{len(df)} 筆資料，已儲存 {OUTPUT}")
    print("欄位：", list(df.columns))
    print(df.head())


if __name__ == "__main__":
    main()

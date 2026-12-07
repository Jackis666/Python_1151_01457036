from collections import Counter

import requests
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

URL = "https://quotes.toscrape.com/js/"


def count_with_requests():
    resp = requests.get(URL, timeout=10)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")
    return len(soup.select("div.quote"))  # 語錄由 JavaScript 產生，原始 HTML 中沒有


def scrape_with_playwright():
    quotes = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(URL, timeout=30000)
        page.wait_for_selector("div.quote")  # 等待 JavaScript 產生語錄
        for q in page.query_selector_all("div.quote"):
            text = q.query_selector("span.text").inner_text()
            author = q.query_selector("small.author").inner_text()
            quotes.append((text, author))
        browser.close()
    return quotes


def main():
    print("方法一：requests")
    req_count = count_with_requests()
    print(f"取得語錄數量：{req_count}")

    print("\n方法二：Playwright")
    quotes = scrape_with_playwright()
    for i, (text, author) in enumerate(quotes, 1):
        print(f"\n第 {i} 則語錄")
        print(f"語錄：{text}")
        print(f"作者：{author}")

    print("\n===== 作者出現次數 =====")
    counter = Counter(author for _, author in quotes)
    for author, n in counter.most_common():  # 次數相同時維持出現順序
        print(f"{author}：{n} 次")

    print("\n===== 結果比較 =====")
    print(f"requests 取得語錄數量：{req_count}")
    print(f"Playwright 取得語錄數量：{len(quotes)}")


if __name__ == "__main__":
    main()
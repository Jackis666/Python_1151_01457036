import time
import requests
from bs4 import BeautifulSoup

BASE_URL = "https://books.toscrape.com/catalogue/page-{}.html"
PAGES = 3
RATING_MAP = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}


def scrape_page(page):
    resp = requests.get(BASE_URL.format(page), timeout=10)
    resp.raise_for_status()
    resp.encoding = "utf-8"  # 避免 £ 變成亂碼
    soup = BeautifulSoup(resp.text, "html.parser")

    books = []
    for pod in soup.select("article.product_pod"):
        title = pod.h3.a["title"]  # 完整書名
        price = float(pod.select_one("p.price_color").text.strip().replace("£", ""))
        classes = pod.select_one("p.star-rating")["class"]
        rating = next(RATING_MAP[c] for c in classes if c in RATING_MAP)
        books.append({"title": title, "price": price, "rating": rating})
    return books


def main():
    all_books = []
    for page in range(1, PAGES + 1):
        if page > 1:
            time.sleep(1)  # 相鄰請求至少間隔 1 秒
        print(f"正在擷取第 {page} 頁...")
        all_books.extend(scrape_page(page))

    print(f"\n共取得 {len(all_books)} 本書籍")

    while True:
        try:
            max_price = float(input("請輸入可接受的最高價格：£"))
            break
        except ValueError:
            print("請輸入有效的數字")

    result = sorted(
        (b for b in all_books if b["price"] <= max_price),
        key=lambda b: b["price"],
    )

    print("\n===== 搜尋結果 =====")
    if not result:
        print("查無符合條件的書籍")
        return

    print(f"共找到 {len(result)} 本書籍\n")
    for i, b in enumerate(result, 1):
        print(f"{i}. {b['title']}")
        print(f"   價格：£{b['price']:.2f}")
        print(f"   評分：{b['rating']} 星")


if __name__ == "__main__":
    main()
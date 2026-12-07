import requests
from bs4 import BeautifulSoup

URL = "https://books.toscrape.com/"


def main():
    resp = requests.get(URL, timeout=10)
    resp.raise_for_status()
    resp.encoding = "utf-8"  # 避免 £ 變成亂碼
    soup = BeautifulSoup(resp.text, "html.parser")

    books = []
    for pod in soup.select("article.product_pod"):
        title = pod.h3.a["title"]  # title 屬性才是完整書名，文字內容會被截斷
        price = float(pod.select_one("p.price_color").text.strip().replace("£", ""))
        books.append((title, price))

    avg = sum(p for _, p in books) / len(books)
    highest = max(books, key=lambda b: b[1])
    lowest = min(books, key=lambda b: b[1])

    print("===== 書籍統計 =====")
    print(f"書籍總數：{len(books)} 本")
    print(f"平均價格：£{avg:.2f}")
    print("\n價格最高的書籍：")
    print(f"{highest[0]}：£{highest[1]:.2f}")
    print("\n價格最低的書籍：")
    print(f"{lowest[0]}：£{lowest[1]:.2f}")


if __name__ == "__main__":
    main()
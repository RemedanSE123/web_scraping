import requests
from bs4 import BeautifulSoup
import pandas as pd
import os  # ✅ Add this line

books = []

for page in range(1, 4):
    url = f"http://books.toscrape.com/catalogue/page-{page}.html"
    res = requests.get(url)
    soup = BeautifulSoup(res.text, "lxml")
    items = soup.select(".product_pod")
    for item in items:
        name = item.h3.a["title"]
        price = item.select_one(".price_color").text
        books.append({"Title": name, "Price": price})

df = pd.DataFrame(books)
df.to_csv("books.csv", index=False, encoding="utf-8")

print("Saved to:", os.path.abspath("books.csv"))

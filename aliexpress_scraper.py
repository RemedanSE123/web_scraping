# Install required packages before running:
# pip install playwright pandas requests
# playwright install

from playwright.sync_api import sync_playwright
import pandas as pd
import os
import random
import time
import requests
from urllib.parse import urljoin

# -------- Proxy List (Replace with your own good proxies) --------
PROXIES = [
    "103.152.5.194:8080",
    # "username:password@123.45.67.89:8080",  # Example with authentication
]

# -------- User-Agent List --------
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 13_5) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; rv:109.0) Gecko/20100101 Firefox/119.0",
]

# -------- Image Downloader --------
def download_image(img_url, folder="aliexpress_images"):
    """Download image and save locally."""
    if not os.path.exists(folder):
        os.makedirs(folder)
    filename = os.path.basename(img_url.split("?")[0])
    filepath = os.path.join(folder, filename)

    if not os.path.exists(filepath):
        try:
            img_data = requests.get(img_url, timeout=10).content
            with open(filepath, "wb") as f:
                f.write(img_data)
            print(f"Downloaded: {filename}")
        except:
            print(f"Failed to download: {img_url}")
    return filepath

# -------- Main Scraper --------
def scrape_aliexpress(search_term, start_page, end_page, download_images=False):
    all_products = []

    for pg in range(start_page, end_page + 1):
        # Pick a random proxy & user-agent for each page
        proxy = random.choice(PROXIES) if PROXIES else None
        user_agent = random.choice(USER_AGENTS)

        print(f"\nScraping page {pg} with proxy {proxy or 'No Proxy'}...")

        with sync_playwright() as p:
            browser_args = {"headless": True}
            if proxy:
                browser_args["proxy"] = {"server": f"http://{proxy}"}

            browser = p.chromium.launch(**browser_args)
            page = browser.new_page(user_agent=user_agent)

            url = f"https://www.aliexpress.com/wholesale?SearchText={search_term}&page={pg}"
            page.goto(url, timeout=60000)
            page.set_viewport_size({"width": 1366, "height": 768})

            # Wait for product cards to load
            try:
                page.wait_for_selector(".manhattan--container--1lP57Ag", timeout=15000)
            except:
                print(f"⚠️ No products found on page {pg}")
                browser.close()
                continue

            # Scroll to simulate human activity
            for _ in range(3):
                page.mouse.wheel(0, 3000)
                time.sleep(random.uniform(1.5, 3))

            products = page.query_selector_all(".manhattan--container--1lP57Ag")

            for product in products:
                try:
                    name = product.query_selector(".manhattan--titleText--WccSjUS").inner_text().strip()
                except:
                    name = None
                try:
                    price = product.query_selector(".manhattan--price-sale--1CCSZfK").inner_text().strip()
                except:
                    price = None
                try:
                    rating = product.query_selector(".manhattan--rating--16DkKgj").inner_text().strip()
                except:
                    rating = None
                try:
                    img_url = product.query_selector("img").get_attribute("src")
                    if img_url and download_images:
                        img_path = download_image(img_url)
                    else:
                        img_path = None
                except:
                    img_url = None
                    img_path = None
                try:
                    product_link = product.query_selector("a").get_attribute("href")
                    product_link = urljoin("https:", product_link)
                except:
                    product_link = None

                all_products.append({
                    "Name": name,
                    "Price": price,
                    "Rating": rating,
                    "Image_URL": img_url,
                    "Image_Path": img_path,
                    "Product_Link": product_link
                })

            browser.close()

        # Delay before next page to reduce detection risk
        delay = random.uniform(4, 7)
        print(f"Waiting {delay:.2f} seconds before next page...")
        time.sleep(delay)

    return all_products

# -------- Run the Scraper --------
if __name__ == "__main__":
    search_term = "laptop"  # Change search keyword
    start_page = 1
    end_page = 2  # Start small for testing
    download_images = True

    data = scrape_aliexpress(search_term, start_page, end_page, download_images=download_images)

    # Save to Excel
    df = pd.DataFrame(data)
    df.to_excel("AliExpress_Products.xlsx", index=False)
    print("\n✅ Data saved to AliExpress_Products.xlsx")

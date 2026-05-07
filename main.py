import os
import time
import random
import pandas as pd
from pandas.errors import EmptyDataError
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException

TARGET_URLS = {
    "stackable_rings" : [
        "https://www.etsy.com/uk/c/jewelry/rings/stackable-rings?explicit=1&ref=catcard-1239-4354476237",
        "https://www.etsy.com/uk/c/jewelry/rings/stackable-rings?explicit=1&ref=pagination&page=2",
        "https://www.etsy.com/uk/c/jewelry/rings/stackable-rings?explicit=1&ref=pagination&page=3",
        "https://www.etsy.com/uk/c/jewelry/rings/stackable-rings?explicit=1&ref=pagination&page=4",
        "https://www.etsy.com/uk/c/jewelry/rings/stackable-rings?explicit=1&ref=pagination&page=5",
    ],
    "statement_rings" : [
        "https://www.etsy.com/uk/c/jewelry/rings/statement-rings?explicit=1&ref=catcard-1240-1582285346",
        "https://www.etsy.com/uk/c/jewelry/rings/statement-rings?explicit=1&ref=pagination&page=2",
        "https://www.etsy.com/uk/c/jewelry/rings/statement-rings?explicit=1&ref=pagination&page=3",
        "https://www.etsy.com/uk/c/jewelry/rings/statement-rings?explicit=1&ref=pagination&page=4",
        "https://www.etsy.com/uk/c/jewelry/rings/statement-rings?explicit=1&ref=pagination&page=5",
    ],
    "signet_rings" : [
        "https://www.etsy.com/uk/c/jewelry/rings/signet-rings?explicit=1&ref=catcard-2152-1111151035",
        "https://www.etsy.com/uk/c/jewelry/rings/signet-rings?explicit=1&ref=pagination&page=2",
        "https://www.etsy.com/uk/c/jewelry/rings/signet-rings?explicit=1&ref=pagination&page=3",
        "https://www.etsy.com/uk/c/jewelry/rings/signet-rings?explicit=1&ref=pagination&page=4",
        "https://www.etsy.com/uk/c/jewelry/rings/signet-rings?explicit=1&ref=pagination&page=5",
    ],
    "solitaire_rings" : [
        "https://www.etsy.com/uk/c/jewelry/rings/solitaire-rings?explicit=1&ref=catcard-1238-850778250",
        "https://www.etsy.com/uk/c/jewelry/rings/solitaire-rings?explicit=1&ref=pagination&page=2",
        "https://www.etsy.com/uk/c/jewelry/rings/solitaire-rings?explicit=1&ref=pagination&page=3",
        "https://www.etsy.com/uk/c/jewelry/rings/solitaire-rings?explicit=1&ref=pagination&page=4",
        "https://www.etsy.com/uk/c/jewelry/rings/solitaire-rings?explicit=1&ref=pagination&page=5",
    ],
    "bands" : [
        "https://www.etsy.com/uk/c/jewelry/rings/bands?explicit=1&ref=catcard-1232-1818961961",
        "https://www.etsy.com/uk/c/jewelry/rings/bands?explicit=1&ref=pagination&page=2",
        "https://www.etsy.com/uk/c/jewelry/rings/bands?explicit=1&ref=pagination&page=3",
        "https://www.etsy.com/uk/c/jewelry/rings/bands?explicit=1&ref=pagination&page=4",
        "https://www.etsy.com/uk/c/jewelry/rings/bands?explicit=1&ref=pagination&page=5",
    ],
    "engagement_rings" : [
        "https://www.etsy.com/uk/c/jewelry/rings/wedding-and-engagement/engagement-rings?explicit=1&ref=catcard-1245-1285839057",
        "https://www.etsy.com/uk/c/jewelry/rings/wedding-and-engagement/engagement-rings?explicit=1&ref=pagination&page=2",
        "https://www.etsy.com/uk/c/jewelry/rings/wedding-and-engagement/engagement-rings?explicit=1&ref=pagination&page=3",
        "https://www.etsy.com/uk/c/jewelry/rings/wedding-and-engagement/engagement-rings?explicit=1&ref=pagination&page=4",
        "https://www.etsy.com/uk/c/jewelry/rings/wedding-and-engagement/engagement-rings?explicit=1&ref=pagination&page=5",
    ]
}

CSV_FILE = "data.csv"
TARGET_LABEL = "None"
WAIT_TIMEOUT = 45
HEADLESS = False

PRODUCT_CARD_SELECTOR = "div[data-listing-card-v2]"
NAME_SELECTOR = "h3.v2-listing-card__title"
PRICE_SELECTOR = ".currency-value"
DESCRIPTION_SELECTOR = ".v2-listing-card__img img"
IMAGE_SELECTOR = ".v2-listing-card__img img"

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/136.0.0.0 Safari/537.36"
)


def create_webdriver():
    options = webdriver.ChromeOptions()

    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option("useAutomationExtension", False)
    options.add_argument(f"--user-agent={USER_AGENT}")
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--start-maximized")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--no-sandbox")
    options.add_argument("--lang=en-GB")

    if HEADLESS:
        options.add_argument("--headless=new")

    driver = webdriver.Chrome(options=options)

    driver.execute_cdp_cmd(
        "Page.addScriptToEvaluateOnNewDocument",
        {
            "source": """
                Object.defineProperty(navigator, 'webdriver', {
                    get: () => undefined
                });
            """
        },
    )

    return driver


def safe_text(element, selector):
    try:
        text = element.find_element(By.CSS_SELECTOR, selector).text.strip()
        return text or None
    except NoSuchElementException:
        return None


def safe_attr(element, selector, attr):
    try:
        value = element.find_element(By.CSS_SELECTOR, selector).get_attribute(attr)
        return value or None
    except NoSuchElementException:
        return None


def scrape_products(driver, url):
    print(f"\nOpening: {url}")

    driver.get(url)

    time.sleep(random.uniform(2.5, 4.5))

    try:
        WebDriverWait(driver, WAIT_TIMEOUT).until(
            EC.presence_of_all_elements_located(
                (By.CSS_SELECTOR, PRODUCT_CARD_SELECTOR)
            )
        )

    except TimeoutException:
        title = driver.title
        body_snippet = driver.find_element(By.TAG_NAME, "body").text[:400]
        print(f"[TIMEOUT] Page title: {title!r}")
        print(f"[TIMEOUT] Body snippet:\n{body_snippet}")
        with open("debug_page.html", "w", encoding="utf-8") as f:
            f.write(driver.page_source)
        print("[TIMEOUT] Full page source saved to debug_page.html")
        return []

    time.sleep(2)

    # Scroll down incrementally to trigger lazy-loading of images
    scroll_height = driver.execute_script("return document.body.scrollHeight")
    for y in range(0, scroll_height, 400):
        driver.execute_script(f"window.scrollTo(0, {y});")
        time.sleep(0.15)
    driver.execute_script("window.scrollTo(0, 0);")
    time.sleep(1)

    product_cards = driver.find_elements(
        By.CSS_SELECTOR,
        PRODUCT_CARD_SELECTOR
    )

    print(f"Found {len(product_cards)} products")

    products = []

    for index, card in enumerate(product_cards, start=1):
        try:
            product = {
                "name": safe_text(
                    card,
                    NAME_SELECTOR
                ),

                "price": safe_text(
                    card,
                    PRICE_SELECTOR
                ),

                "description": safe_attr(
                    card,
                    DESCRIPTION_SELECTOR,
                    "alt"
                ),
                "image_url": (
                    safe_attr(card, IMAGE_SELECTOR, "src")
                    or safe_attr(card, IMAGE_SELECTOR, "data-src")
                ),

                "target": TARGET_LABEL,
            }

            products.append(product)

            print(f"[{index}] {product['name']}")

        except Exception as e:
            print(f"Skipping product: {e}")

    return products


def append_to_csv(products, csv_file):
    if not products:
        print("\nNo products to append. CSV not modified.")
        return pd.DataFrame()

    new_df = pd.DataFrame(products)

    if os.path.exists(csv_file):
        try:
            if os.path.getsize(csv_file) == 0:
                existing_df = pd.DataFrame()
            else:
                existing_df = pd.read_csv(csv_file)
        except EmptyDataError:
            existing_df = pd.DataFrame()

        combined_df = pd.concat(
            [existing_df, new_df],
            ignore_index=True
        )

    else:
        combined_df = new_df

    combined_df.to_csv(csv_file, index=False)

    print(f"\nSaved dataset: {csv_file}")
    print(f"Total rows: {len(combined_df)}")

    return combined_df


if __name__ == "__main__":
    driver = create_webdriver()

    try:
        for CURRENT_LABEL, urls in TARGET_URLS.items():
            TARGET_LABEL = CURRENT_LABEL

            for TARGET_URL in urls:
                products = scrape_products(driver, TARGET_URL)
                print(f"\nExtracted {len(products)} products")
                append_to_csv(products, CSV_FILE)
    finally:
        driver.quit()
        print("\nBrowser closed.")
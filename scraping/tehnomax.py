from datetime import datetime, timezone
from time import sleep
import json
from dataclasses import asdict
from pathlib import Path

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

from scraping.base import WashingMachine


LISTING_URL = "https://www.tehnomax.me/bijela-tehnika/masine-za-pranje-vesa"


def parse_price(text: str) -> float:
    return float(
        text.replace("€", "")
            .replace(".", "")
            .replace(",", ".")
            .strip()
    )


def save_raw_json(items: list[WashingMachine], filename: str) -> None:
    Path("data/raw").mkdir(parents=True, exist_ok=True)

    with open(f"data/raw/{filename}", "w", encoding="utf-8") as f:
        json.dump(
            [asdict(item) for item in items],
            f,
            ensure_ascii=False,
            indent=2,
            default=str
        )


def scrape_tehnomax() -> list[WashingMachine]:
    options = Options()
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--window-size=1920,1080")

    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)

    wait = WebDriverWait(driver, 30)
    driver.get(LISTING_URL)

    #Cookie banner
    try:
        cookie_btn = wait.until(
            EC.element_to_be_clickable(
                (By.XPATH, "//button[contains(text(),'Prihvatam')]")
            )
        )
        cookie_btn.click()
        sleep(2)
    except:
        pass

    #Čekamo da se pojave proizvodi
    wait.until(
        EC.presence_of_element_located(
            (By.CLASS_NAME, "product-name-grid")
        )
    )

    #Lazy-load scroll
    driver.execute_script(
        "window.scrollTo(0, document.body.scrollHeight);"
    )
    sleep(3)

    cards = driver.find_elements(
        By.XPATH,
        "//div[contains(@class,'product-name-grid')]/ancestor::div[contains(@class,'product')]"
    )

    print("FOUND CARDS:", len(cards))

    products: list[WashingMachine] = []

    for card in cards:
        try:
            name_el = card.find_element(By.CLASS_NAME, "product-name-grid")
            price_el = card.find_element(By.CLASS_NAME, "price")
            link_el = card.find_element(By.CLASS_NAME, "product-link")

            try:
                brand_el = card.find_element(
                    By.CLASS_NAME, "product-brand-grid"
                )
                brand = brand_el.text.strip()
            except:
                brand = None

            wm = WashingMachine(
                shop="tehnomax",
                product_name=name_el.text.strip(),
                product_url=link_el.get_attribute("href"),
                price_eur=parse_price(price_el.text),
                promo_price_eur=None,
                old_price_eur=None,
                brand=brand,
                capacity_kg=None,
                spin_rpm=None,
                energy_class=None,
                loading_type="front",
                in_stock=True,
                scraped_at=datetime.now(timezone.utc)
            )

            products.append(wm)

        except Exception as e:
            print("ERROR parsing product:", e)

    driver.quit()
    return products


if __name__ == "__main__":
    items = scrape_tehnomax()
    print("BROJ PROIZVODA:", len(items))

    save_raw_json(items, "tehnomax.json")

    if items:
        print(items[0])

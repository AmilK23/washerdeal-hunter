import requests
from bs4 import BeautifulSoup
from datetime import datetime, timezone
import json
from dataclasses import asdict
from pathlib import Path
import re

from scraping.base import WashingMachine


BASE_URL = "https://tehnoplus.me"
LISTING_URL = (
    "https://tehnoplus.me/bijela-tehnika/ves-masine/ves-masine-prednje-punjenje/"
    "?limit=80&sort=1&page=1&manufacturer=0&attr=0&price=0&category_checked=0"
)


def parse_price(price_el) -> float | None:
    if not price_el:
        return None

    # glavni dio cijene (npr. 233)
    main = price_el.contents[0].strip()

    # decimalni dio (npr. 75)
    sup = price_el.find("sup")
    decimals = sup.text.strip() if sup else "00"

    try:
        return float(f"{main}.{decimals}")
    except:
        return None



def save_raw_json(items: list[WashingMachine], filename: str) -> None:
    Path("data/raw").mkdir(parents=True, exist_ok=True)
    with open(f"data/raw/{filename}", "w", encoding="utf-8") as f:
        json.dump(
            [asdict(item) for item in items],
            f,
            ensure_ascii=False,
            indent=2,
            default=str,
        )


def scrape_tehnoplus_prednje() -> list[WashingMachine]:
    print("FETCHING:", LISTING_URL)

    response = requests.get(
        LISTING_URL,
        headers={"User-Agent": "Mozilla/5.0"},
        timeout=15,
    )
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "lxml")

    cards = soup.select("div.product.artikal")
    print("FOUND CARDS:", len(cards))

    products: list[WashingMachine] = []

    for card in cards:
        try:
            link_el = card.select_one("a.woocommerce-LoopProduct-link")
            name_el = card.select_one("h2.woocommerce-loop-product__title")
            price_el = card.select_one("span.amount.mpc-p")

            wm = WashingMachine(
                shop="tehnoplus",
                product_name=name_el.text.strip(),
                product_url=BASE_URL + link_el["href"],
                price_eur=parse_price(price_el),
                promo_price_eur=None,
                old_price_eur=None,
                brand=name_el.text.split()[2] if len(name_el.text.split()) > 2 else None,
                capacity_kg=None,
                spin_rpm=None,
                energy_class=None,
                loading_type="front",
                in_stock=True,
                scraped_at=datetime.now(timezone.utc),
            )

            products.append(wm)

        except Exception as e:
            print("ERROR parsing product:", e)

    return products


if __name__ == "__main__":
    items = scrape_tehnoplus_prednje()
    print("UKUPNO PROIZVODA:", len(items))
    save_raw_json(items, "tehnoplus_prednje.json")
    if items:
        print(items[0])

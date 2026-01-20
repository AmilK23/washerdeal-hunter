import requests
import re
from bs4 import BeautifulSoup
from datetime import datetime, timezone
import json
from dataclasses import asdict
from pathlib import Path

from scraping.base import WashingMachine


BASE_URL = "https://www.multicom.me"
LISTING_URL = (
    "https://www.multicom.me/bijela-i-kuhinjska-tehnika/"
    "masina-za-pranje-vesa/svi.html"
)


def parse_price(text: str) -> float | None:
    if not text:
        return None

    text = text.replace("€", "").strip()

    # ako ima i . i , → balkanski format (1.234,56)
    if "," in text and "." in text:
        text = text.replace(".", "").replace(",", ".")
    # ako ima samo , → decimalni zarez
    elif "," in text:
        text = text.replace(",", ".")
    # ako ima samo . → decimalna tačka (ne diramo)

    try:
        return float(re.findall(r"\d+\.?\d*", text)[0])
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
            default=str
        )


def scrape_multicom() -> list[WashingMachine]:
    products: list[WashingMachine] = []
    page = 1

    while True:
        print(f"SCRAPING PAGE {page}")

        url = (
            "https://www.multicom.me/bijela-i-kuhinjska-tehnika/"
            f"masina-za-pranje-vesa/svi.html?page={page}&vrstaprikaza=kocka"
        )

        response = requests.get(
            url,
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=15
        )

        if response.status_code != 200:
            print("NO MORE PAGES — STOPPING")
            break

        soup = BeautifulSoup(response.text, "lxml")

        cards = soup.select("div.artikal-n")
        print(f"FOUND CARDS ON PAGE {page}: {len(cards)}")

        if not cards:
            break

        for card in cards:
            try:
                name_el = card.select_one("h2 a")
                price_action = card.select_one("p.cijenaAkcija")
                price_regular = card.select_one("p.cijenaGotovina")

                wm = WashingMachine(
                    shop="multicom",
                    product_name=name_el.text.strip(),
                    product_url=BASE_URL + name_el["href"],
                    price_eur=parse_price(
                        price_action.text if price_action else price_regular.text
                    ),
                    promo_price_eur=parse_price(
                        price_action.text
                    ) if price_action else None,
                    old_price_eur=parse_price(
                        price_regular.text
                    ) if price_regular else None,
                    brand=name_el.text.split()[0],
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

        page += 1

    return products

    response = requests.get(
        LISTING_URL,
        headers={"User-Agent": "Mozilla/5.0"},
        timeout=15
    )
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "lxml")

    cards = soup.select("div.artikal-n")
    print("FOUND CARDS:", len(cards))

    products: list[WashingMachine] = []

    for card in cards:
        try:
            name_el = card.select_one("h2 a")
            price_action = card.select_one("p.cijenaAkcija")
            price_regular = card.select_one("p.cijenaGotovina")

            link = BASE_URL + name_el["href"]

            wm = WashingMachine(
                shop="multicom",
                product_name=name_el.text.strip(),
                product_url=link,
                price_eur=parse_price(
                    price_action.text if price_action else price_regular.text
                ),
                promo_price_eur=parse_price(
                    price_action.text
                ) if price_action else None,
                old_price_eur=parse_price(
                    price_regular.text
                ) if price_regular else None,
                brand=name_el.text.split()[0],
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

    return products


if __name__ == "__main__":
    items = scrape_multicom()
    print("UKUPNO PROIZVODA:", len(items))

    save_raw_json(items, "multicom.json")

    if items:
        print(items[0])

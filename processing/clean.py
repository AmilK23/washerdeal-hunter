import json
import re
import pandas as pd
from pathlib import Path
import matplotlib.pyplot as plt     


RAW_PATH = Path("data/raw")


def load_all_data() -> pd.DataFrame:
    records = []

    for file in RAW_PATH.glob("*.json"):
        with open(file, "r", encoding="utf-8") as f:
            items = json.load(f)
            records.extend(items)

    return pd.DataFrame(records)


def extract_capacity(name: str) -> float | None:
    if not isinstance(name, str):
        return None

    match = re.search(r"(\d+(?:\.\d+)?)\s*kg", name, re.IGNORECASE)
    return float(match.group(1)) if match else None


def extract_spin_rpm(name: str) -> int | None:
    if not isinstance(name, str):
        return None

    match = re.search(r"(\d{3,4})\s*(rpm|obr|o/min)", name, re.IGNORECASE)
    if match:
        rpm = int(match.group(1))
        return rpm if 800 <= rpm <= 1800 else None

    return None


def extract_brand(name: str) -> str | None:
    if not isinstance(name, str):
        return None

    name = re.sub(r"veš mašina|ves masina", "", name.lower()).strip()
    if not name:
        return None

    brand = name.split()[0]

    brand_map = {
        "bosch": "Bosch",
        "gorenje": "Gorenje",
        "indesit": "Indesit",
        "vox": "Vox",
        "tesla": "Tesla",
        "beko": "Beko",
        "lg": "LG",
        "samsung": "Samsung",
        "whirlpool": "Whirlpool",
        "haier": "Haier",
        "hisense": "Hisense",
        "midea": "Midea",
        "electrolux": "Electrolux",
        "candy": "Candy",
        "aeg": "AEG",
        "hoover": "Hoover",
    }

    return brand_map.get(brand, brand.capitalize())


if __name__ == "__main__":
    # učitavanje
    df = load_all_data()
    print("UKUPNO REDOVA:", len(df))

    # feature engineering
    df["capacity_kg"] = df["product_name"].apply(extract_capacity)
    df["spin_rpm"] = df["product_name"].apply(extract_spin_rpm)
    df["brand_clean"] = df["product_name"].apply(extract_brand)

    print("\nBREND — PRVIH 10:")
    print(df[["product_name", "brand_clean"]].head(10))

    # GRAFIK 1 — CIJENA vs KAPACITET
    df_plot = df.dropna(subset=["capacity_kg", "price_eur"])

    plt.figure()
    for shop in df_plot["shop"].unique():
        subset = df_plot[df_plot["shop"] == shop]
        plt.scatter(subset["capacity_kg"], subset["price_eur"], label=shop)

    plt.xlabel("Kapacitet (kg)")
    plt.ylabel("Cijena (€)")
    plt.title("Cijena u odnosu na kapacitet veš mašine")
    plt.legend()
    plt.show()

    # GRAFIK 2 — PROSJEČNA CIJENA PO BRENDU
    brand_stats = (
        df.groupby("brand_clean")
          .filter(lambda x: len(x) >= 5)
          .groupby("brand_clean")["price_eur"]
          .mean()
          .sort_values(ascending=False)
    )

    plt.figure()
    brand_stats.plot(kind="bar")
    plt.ylabel("Prosječna cijena (€)")
    plt.title("Prosječna cijena po brendu")
    plt.show()

    # GRAFIK 3 — CIJENE PO SHOPU
    plt.figure()
    df.boxplot(column="price_eur", by="shop")
    plt.ylabel("Cijena (€)")
    plt.title("Distribucija cijena po webshopu")
    plt.suptitle("")
    plt.show()

    # GRAFIK 4 — RPM DISTRIBUCIJA
    plt.figure()
    df["spin_rpm"].dropna().value_counts().sort_index().plot(kind="bar")
    plt.xlabel("Obrtaji (RPM)")
    plt.ylabel("Broj modela")
    plt.title("Distribucija brzine centrifuge")
    plt.show()

# GRAFIK 5 — HISTOGRAM CIJENA (TRŽIŠTE)
plt.figure()
df["price_eur"].dropna().plot(kind="hist", bins=30)
plt.xlabel("Cijena (€)")
plt.ylabel("Broj proizvoda")
plt.title("Distribucija cijena veš mašina na tržištu")
plt.show()


# GRAFIK 6 — BROJ PROIZVODA PO BRENDU
brand_counts = df["brand_clean"].value_counts()

plt.figure()
brand_counts[brand_counts >= 5].plot(kind="bar")
plt.xlabel("Brend")
plt.ylabel("Broj modela")
plt.title("Zastupljenost brendova (min. 5 modela)")
plt.show()


# GRAFIK 7 — PROSJEČNA CIJENA PO WEBSHOPU
shop_avg_price = df.groupby("shop")["price_eur"].mean().sort_values()

plt.figure()
shop_avg_price.plot(kind="bar")
plt.ylabel("Prosječna cijena (€)")
plt.title("Prosječna cijena veš mašina po webshopu")
plt.show()


# GRAFIK 8 — DISTRIBUCIJA KAPACITETA
capacity_counts = df["capacity_kg"].dropna().value_counts().sort_index()

plt.figure()
capacity_counts.plot(kind="bar")
plt.xlabel("Kapacitet (kg)")
plt.ylabel("Broj modela")
plt.title("Distribucija kapaciteta veš mašina")
plt.show()

import streamlit as st
import pandas as pd
import json
import re
from pathlib import Path

# CONFIG

st.set_page_config(page_title="WasherDeal Hunter", layout="wide")

st.title("WasherDeal Hunter")
st.write("Uporedni prikaz veš mašina sa preciznim cjenovnim filtriranjem.")


# DATA LOADING

@st.cache_data
def load_data():
    records = []
    for file in Path("data/raw").glob("*.json"):
        with open(file, "r", encoding="utf-8") as f:
            records.extend(json.load(f))
    return pd.DataFrame(records)

df = load_data()

if df.empty:
    st.error("Nema podataka.")
    st.stop()

df = df.dropna(subset=["price_eur"])


# BRAND EXTRACTION

def extract_brand(name):
    if not isinstance(name, str):
        return None
    name = re.sub(r"veš mašina|ves masina", "", name.lower()).strip()
    if not name:
        return None
    return name.split()[0].capitalize()

df["brand_clean"] = df["product_name"].apply(extract_brand)

st.success(f"Učitano {len(df)} proizvoda.")

# SIDEBAR — CIJENA (OD–DO)

st.sidebar.header("Cjenovni rang")

min_price_allowed = int(df["price_eur"].min())
max_price_allowed = int(df["price_eur"].max())

price_from = st.sidebar.number_input(
    "Cijena OD (€)",
    min_value=min_price_allowed,
    max_value=max_price_allowed,
    value=min_price_allowed,
    step=10
)

price_to = st.sidebar.number_input(
    "Cijena DO (€)",
    min_value=min_price_allowed,
    max_value=max_price_allowed,
    value=max_price_allowed,
    step=10
)

if price_from > price_to:
    st.sidebar.error("Cijena OD mora biti manja od CIJENA DO.")

st.sidebar.markdown("---")


# OSTALI FILTERI

search_query = st.sidebar.text_input("Pretraga (naziv / brend)")

sort_option = st.sidebar.selectbox(
    "Sortiranje",
    ["Najjeftinije prvo", "Najskuplje prvo"]
)


# FILTER LOGIC

filtered = df[
    (df["price_eur"] >= price_from) &
    (df["price_eur"] <= price_to)
]

if search_query:
    filtered = filtered[
        filtered["product_name"].str.contains(search_query, case=False, na=False)
        |
        filtered["brand_clean"].str.contains(search_query, case=False, na=False)
    ]

if sort_option == "Najjeftinije prvo":
    filtered = filtered.sort_values("price_eur", ascending=True)
else:
    filtered = filtered.sort_values("price_eur", ascending=False)

# OUTPUT

st.subheader(f"Rezultati ({len(filtered)})")

if filtered.empty:
    st.warning("Nema proizvoda u izabranom cjenovnom rangu.")
else:
    for _, row in filtered.iterrows():
        st.markdown(f"""
**{row['product_name']}**  
Cijena: **{row['price_eur']} €**  
Webshop: {row['shop']}  
[Pogledaj proizvod]({row['product_url']})
---
""")

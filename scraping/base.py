from dataclasses import dataclass
from typing import Optional
from datetime import datetime


@dataclass
class WashingMachine:
    shop: str
    product_name: str
    product_url: str

    price_eur: float
    promo_price_eur: Optional[float]
    old_price_eur: Optional[float]

    brand: Optional[str]
    capacity_kg: Optional[float]
    spin_rpm: Optional[int]
    energy_class: Optional[str]
    loading_type: Optional[str]

    in_stock: Optional[bool]

    scraped_at: datetime


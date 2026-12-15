"""Statutory UK Hallmarking Act 1973 and bullion reference constants for ``mpl-bullion``.

Zero third-party spot-price feeds or dealer listings are bundled or redistributed.
All monetary visualisations take caller-supplied GBP spot prices.
"""

from __future__ import annotations

from dataclasses import dataclass
import math
import re
from typing import Mapping, Optional, Tuple, Union

SITE_URL: str = "https://londongoldexchange.co.uk"
TROY_OUNCE_GRAMS: float = 31.1035
PENNYWEIGHT_GRAMS: float = TROY_OUNCE_GRAMS / 20.0
TOLA_GRAMS: float = 11.6638
TYPICAL_SCRAP_PAYOUT_MIN_RATE: float = 0.75
TYPICAL_SCRAP_PAYOUT_MAX_RATE: float = 0.84
NISAB_GOLD_GRAMS: float = 87.48  # 7.5 tola
NISAB_SILVER_GRAMS: float = 612.36
ZAKAT_RATE: float = 0.025


@dataclass(frozen=True)
class CaratAlloyRow:
    """Gold purity and alloy composition entry for hallmark charts."""

    label: str
    fineness: str
    carat_key: str
    purity: float
    uk_statutory: bool
    category: str  # "uk_statutory" | "non_uk_import" | "historic_uk"

    @property
    def purity_percent(self) -> float:
        return round(self.purity * 100.0, 2)

    @property
    def alloy_percent(self) -> float:
        return round((1.0 - self.purity) * 100.0, 2)


CARAT_ALLOY_STANDARDS: Tuple[CaratAlloyRow, ...] = (
    CaratAlloyRow("8ct (333) · Europe*", "333", "8ct", 0.333, False, "non_uk_import"),
    CaratAlloyRow("9ct (375) · UK", "375", "9ct", 0.375, True, "uk_statutory"),
    CaratAlloyRow("10ct (417) · US/Import*", "417", "10ct", 0.417, False, "non_uk_import"),
    CaratAlloyRow("14ct (585) · UK", "585", "14ct", 0.585, True, "uk_statutory"),
    CaratAlloyRow("15ct (625) · Historic UK*", "625", "15ct", 0.625, False, "historic_uk"),
    CaratAlloyRow("18ct (750) · UK", "750", "18ct", 0.750, True, "uk_statutory"),
    CaratAlloyRow("22ct (916) · UK", "916", "22ct", 0.916, True, "uk_statutory"),
    CaratAlloyRow("23.76ct (990) · UK", "990", "23.76ct", 0.990, True, "uk_statutory"),
    CaratAlloyRow("24ct (999) · UK", "999", "24ct", 0.999, True, "uk_statutory"),
    CaratAlloyRow("24ct (999.9) · Bullion", "999.9", "24ct", 0.9999, True, "uk_statutory"),
)

STATUTORY_CARAT_PURITY: Mapping[str, float] = {
    "9ct": 0.375,
    "14ct": 0.585,
    "18ct": 0.750,
    "22ct": 0.916,
    "24ct": 0.999,
}

STATUTORY_CARAT_FINENESS: Mapping[str, str] = {
    "9ct": "375",
    "14ct": "585",
    "18ct": "750",
    "22ct": "916",
    "24ct": "999",
}


@dataclass(frozen=True)
class BullionCoinRow:
    """Physical weight and purity specification for a bullion coin."""

    slug: str
    family: str
    name: str
    pure_gold_grams: float
    gross_weight_grams: float
    purity: float
    uk_legal_tender: bool
    cgt_exempt: bool

    @property
    def alloy_grams(self) -> float:
        return max(0.0, round(self.gross_weight_grams - self.pure_gold_grams, 5))


BULLION_COINS: Tuple[BullionCoinRow, ...] = (
    BullionCoinRow("quarter-sovereign", "sovereign", "Quarter Sovereign", 1.83, 1.997, 0.9167, True, True),
    BullionCoinRow("half-sovereign", "sovereign", "Half Sovereign", 3.66, 3.99, 0.9167, True, True),
    BullionCoinRow("full-sovereign", "sovereign", "Full Sovereign", 7.32, 7.98, 0.9167, True, True),
    BullionCoinRow("double-sovereign", "sovereign", "Double Sovereign", 14.64, 15.98, 0.9167, True, True),
    BullionCoinRow("five-sovereign", "sovereign", "Five Sovereign", 36.61, 39.94, 0.9167, True, True),
    BullionCoinRow("britannia-1/10oz", "britannia", "1/10oz Britannia", 3.11035, 3.13, 0.9999, True, True),
    BullionCoinRow("britannia-1/4oz", "britannia", "1/4oz Britannia", 7.7759, 7.81, 0.9999, True, True),
    BullionCoinRow("britannia-1/2oz", "britannia", "1/2oz Britannia", 15.5517, 15.61, 0.9999, True, True),
    BullionCoinRow("britannia-1oz", "britannia", "1oz Britannia", 31.1035, 31.21, 0.9999, True, True),
    BullionCoinRow("krugerrand-1/10oz", "krugerrand", "1/10oz Krugerrand", 3.11035, 3.393, 0.9167, False, False),
    BullionCoinRow("krugerrand-1/4oz", "krugerrand", "1/4oz Krugerrand", 7.7759, 8.483, 0.9167, False, False),
    BullionCoinRow("krugerrand-1/2oz", "krugerrand", "1/2oz Krugerrand", 15.5517, 16.965, 0.9167, False, False),
    BullionCoinRow("krugerrand-1oz", "krugerrand", "1oz Krugerrand", 31.1035, 33.93, 0.9167, False, False),
)


def normalize_carat(raw: Union[str, int]) -> str:
    """Normalise carat or millesimal fineness to one of 9ct, 14ct, 18ct, 22ct, 24ct."""
    cleaned = re.sub(r"\s+", "", str(raw).strip().lower())
    cleaned = re.sub(r"(?:karats?|carats?|kt|ct|k)$", "", cleaned)
    mapping = {
        "9": "9ct",
        "375": "9ct",
        "14": "14ct",
        "585": "14ct",
        "18": "18ct",
        "750": "18ct",
        "22": "22ct",
        "916": "22ct",
        "916.7": "22ct",
        "24": "24ct",
        "999": "24ct",
        "999.9": "24ct",
    }
    if cleaned not in mapping:
        raise ValueError(f"Unsupported carat {raw!r}; expected one of 9ct, 14ct, 18ct, 22ct, 24ct.")
    return mapping[cleaned]


def weight_to_grams(weight: float, unit: str = "g") -> float:
    """Convert weight in ``g``, ``oz``, ``dwt``, or ``tola`` to grams."""
    if isinstance(weight, bool) or not isinstance(weight, (int, float)) or not math.isfinite(weight) or weight <= 0:
        raise ValueError("weight must be a positive finite number.")
    cleaned = str(unit).strip().lower()
    if cleaned in ("g", "gram", "grams"):
        return float(weight)
    if cleaned in ("oz", "ozt", "troy oz", "ounce", "ounces"):
        return float(weight) * TROY_OUNCE_GRAMS
    if cleaned in ("dwt", "pennyweight", "pennyweights"):
        return float(weight) * PENNYWEIGHT_GRAMS
    if cleaned in ("tola", "tolas", "bori", "vori"):
        return float(weight) * TOLA_GRAMS
    raise ValueError(f"Unsupported weight unit {unit!r}; expected g, oz, dwt, or tola.")

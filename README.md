# mpl-bullion

A Matplotlib visualisation library for UK precious-metal hallmarks (**Hallmarking Act 1973**), gold carat alloy composition, Royal Mint & bullion coin weight comparisons, UK scrap gold dealer payout sensitivity bands, and UK Zakat on gold nisab thresholds.

Maintained by [London Gold Exchange](https://londongoldexchange.co.uk/) (operated by Known by One, LLC) — an independent UK precious-metals reference and comparison platform. London Gold Exchange is **not** a gold buyer, jeweller, dealer, or FCA-authorised firm.

## Features

- **`plot_carat_alloy_breakdown(ax=...)`:** Stacked horizontal bar chart comparing fine gold purity vs alloy metal bands across all UK statutory carats (`9ct`/`375` through `24ct`/`999.9`) plus optional historic/import comparison marks (`8ct`/`333`, `10ct`/`417`, `15ct`/`625`).
- **`plot_scrap_payout_sensitivity(carat, weight, spot_range_gbp, unit="g", ax=...)`:** Fine-gold melt value curve with a shaded `75%`–`84%` typical UK scrap jewellery dealer payout band over any caller-supplied GBP/g spot price range.
- **`plot_uk_coin_comparison(spot_per_gram_gbp=None, ax=...)`:** Grouped comparison of gross coin weight vs fine gold content (with optional `£` GBP melt values and UK CGT-free badges) across British Sovereigns, Royal Mint Britannias, and Krugerrands.
- **`plot_zakat_nisab_gauge(pure_gold_grams, ax=...)`:** Horizontal progress gauge against the `87.48 g` (`7.5 tola`) gold nisab threshold with automatic `2.5%` Zakat payable callout.
- **`apply_bullion_style()` & `BULLION_COLORS`:** Warm gold and stone Matplotlib styling helpers compatible with standard `Axes` workflows.

All monetary plots use **caller-supplied** GBP spot prices. Zero third-party spot feeds or dealer listings are bundled or redistributed.

## Installation

```bash
pip install mpl-bullion
# or directly from GitHub:
pip install git+https://github.com/TaroSchenker/mpl-bullion.git@v1.0.0
```

## Quick Start

```python
import matplotlib.pyplot as plt
from mpl_bullion import (
    plot_carat_alloy_breakdown,
    plot_scrap_payout_sensitivity,
    plot_uk_coin_comparison,
    plot_zakat_nisab_gauge,
)

# 1. UK statutory gold carat vs alloy composition
ax = plot_carat_alloy_breakdown()
plt.tight_layout()
plt.savefig("carat-alloy-breakdown.png", dpi=160)

# 2. Scrap gold melt value & 75%–84% dealer payout sensitivity
ax = plot_scrap_payout_sensitivity(
    carat="18ct",
    weight=25.0,
    spot_range_gbp=[70.0, 80.0, 90.0, 100.0, 110.0],
    unit="g",
)
plt.tight_layout()
plt.savefig("scrap-payout-sensitivity.png", dpi=160)

# 3. Sovereign, Britannia, and Krugerrand gross vs fine gold comparison
ax = plot_uk_coin_comparison(spot_per_gram_gbp=90.0)
plt.tight_layout()
plt.savefig("uk-coin-comparison.png", dpi=160)

# 4. Zakat on gold nisab gauge (87.48 g / 7.5 tola)
ax = plot_zakat_nisab_gauge(pure_gold_grams=112.5, spot_per_gram_gbp=90.0)
plt.tight_layout()
plt.savefig("zakat-nisab-gauge.png", dpi=160)
```

## Links & Licence

- Developer Documentation & Stateless MCP v1.1.0: https://londongoldexchange.co.uk/developers
- UK Gold Hallmarks Guide: https://londongoldexchange.co.uk/blog/gold-hallmarks-uk-guide
- Scrap Gold Calculator: https://londongoldexchange.co.uk/scrap-gold-calculator
- Gold Sovereign Prices UK: https://londongoldexchange.co.uk/gold-sovereign-prices-uk
- Zakat on Gold Calculator: https://londongoldexchange.co.uk/zakat-gold-calculator
- Contact: `contact@londongoldexchange.co.uk`
- Licence: MIT (`LICENSE`)

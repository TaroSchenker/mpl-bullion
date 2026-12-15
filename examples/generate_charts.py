"""Generate example charts for ``mpl-bullion`` into a target output directory."""

from __future__ import annotations

from pathlib import Path
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from mpl_bullion import (
    plot_carat_alloy_breakdown,
    plot_scrap_payout_sensitivity,
    plot_uk_coin_comparison,
    plot_zakat_nisab_gauge,
)


def main(out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)

    ax = plot_carat_alloy_breakdown()
    ax.figure.savefig(out_dir / "carat-alloy-breakdown.png", dpi=160, bbox_inches="tight")
    plt.close(ax.figure)

    ax = plot_scrap_payout_sensitivity(
        carat="18ct",
        weight=25.0,
        spot_range_gbp=[70.0, 80.0, 90.0, 100.0, 110.0],
        unit="g",
    )
    ax.figure.savefig(out_dir / "scrap-payout-sensitivity.png", dpi=160, bbox_inches="tight")
    plt.close(ax.figure)

    ax = plot_uk_coin_comparison(spot_per_gram_gbp=90.0)
    ax.figure.savefig(out_dir / "uk-coin-comparison.png", dpi=160, bbox_inches="tight")
    plt.close(ax.figure)

    ax = plot_zakat_nisab_gauge(pure_gold_grams=112.5, spot_per_gram_gbp=90.0)
    ax.figure.savefig(out_dir / "zakat-nisab-gauge.png", dpi=160, bbox_inches="tight")
    plt.close(ax.figure)


if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("charts")
    main(target)

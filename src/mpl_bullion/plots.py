"""Publication-grade Matplotlib plotting functions for UK gold hallmarks and bullion math."""

from __future__ import annotations

import math
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple, Union

from .constants import (
    BULLION_COINS,
    CARAT_ALLOY_STANDARDS,
    NISAB_GOLD_GRAMS,
    STATUTORY_CARAT_FINENESS,
    STATUTORY_CARAT_PURITY,
    TOLA_GRAMS,
    TYPICAL_SCRAP_PAYOUT_MAX_RATE,
    TYPICAL_SCRAP_PAYOUT_MIN_RATE,
    ZAKAT_RATE,
    normalize_carat,
    weight_to_grams,
)
from .style import BULLION_COLORS, apply_bullion_style

DEFAULT_SOURCE_CAPTION = "Reference: UK Hallmarking Act 1973 · London Gold Exchange (londongoldexchange.co.uk)"


def _ensure_axes(ax: Optional[Any], figsize: Tuple[float, float]) -> Any:
    if ax is not None:
        return ax
    import matplotlib.pyplot as plt

    _, created_ax = plt.subplots(figsize=figsize, dpi=150)
    return created_ax


def _add_source_caption(ax: Any, text: str, *, y_offset: float = -0.16) -> None:
    if hasattr(ax, "text"):
        ax.text(
            1.0,
            y_offset,
            text,
            transform=getattr(ax, "transAxes", None),
            ha="right",
            va="top",
            fontsize=7.8,
            color=BULLION_COLORS["ink_muted"],
        )


def build_carat_alloy_data(*, include_non_uk: bool = True) -> List[Dict[str, Any]]:
    """Build deterministic chart data for UK statutory (and optional non-UK/historic) gold carats."""
    rows = [
        r for r in CARAT_ALLOY_STANDARDS
        if include_non_uk or r.uk_statutory
    ]
    return [
        {
            "label": r.label,
            "fineness": r.fineness,
            "carat_key": r.carat_key,
            "purity_percent": r.purity_percent,
            "alloy_percent": r.alloy_percent,
            "uk_statutory": r.uk_statutory,
            "category": r.category,
        }
        for r in rows
    ]


def plot_carat_alloy_breakdown(
    ax: Optional[Any] = None,
    *,
    include_non_uk: bool = True,
    title: str = "UK Gold Hallmarks: Fine Gold vs Alloy Composition",
    show_source: bool = True,
    figsize: Tuple[float, float] = (10.0, 5.6),
) -> Any:
    """Plot a stacked horizontal bar chart of gold purity vs alloy metal bands.

    Highlights statutory UK Hallmarking Act 1973 standards (`375` 9ct through `999`/`999.9` 24ct)
    alongside optional historic/import comparison marks (`333` 8ct, `417` 10ct, `625` 15ct).
    """
    ax = _ensure_axes(ax, figsize)
    apply_bullion_style(ax, grid_axis="x")

    rows = build_carat_alloy_data(include_non_uk=include_non_uk)
    y_positions = list(range(len(rows)))
    labels = [r["label"] for r in rows]
    purities = [r["purity_percent"] for r in rows]
    alloys = [r["alloy_percent"] for r in rows]
    # Plot UK statutory bars and non-UK comparison bars separately so legend colours match accurately
    uk_y = [i for i, r in enumerate(rows) if r["uk_statutory"]]
    uk_p = [rows[i]["purity_percent"] for i in uk_y]
    uk_a = [rows[i]["alloy_percent"] for i in uk_y]

    other_y = [i for i, r in enumerate(rows) if not r["uk_statutory"]]
    other_p = [rows[i]["purity_percent"] for i in other_y]
    other_a = [rows[i]["alloy_percent"] for i in other_y]

    ax.barh(
        uk_y,
        uk_p,
        height=0.64,
        color=BULLION_COLORS["gold_primary"],
        edgecolor=BULLION_COLORS["figure_bg"],
        linewidth=0.8,
        label="Fine gold — UK statutory (%)",
    )
    ax.barh(
        uk_y,
        uk_a,
        left=uk_p,
        height=0.64,
        color=BULLION_COLORS["alloy_stone"],
        edgecolor=BULLION_COLORS["figure_bg"],
        linewidth=0.8,
        alpha=0.92,
        label="Alloy metals (%)",
    )
    if other_y:
        ax.barh(
            other_y,
            other_p,
            height=0.64,
            color=BULLION_COLORS["gold_deep"],
            edgecolor=BULLION_COLORS["figure_bg"],
            linewidth=0.8,
            label="Fine gold — non-UK / historic*",
        )
        ax.barh(
            other_y,
            other_a,
            left=other_p,
            height=0.64,
            color=BULLION_COLORS["non_uk_muted"],
            edgecolor=BULLION_COLORS["figure_bg"],
            linewidth=0.8,
            alpha=0.85,
        )

    # UK statutory minimum (375 / 37.5%) vertical reference line
    ax.axvline(
        37.5,
        color=BULLION_COLORS["gold_deep"],
        linestyle="--",
        linewidth=1.1,
        alpha=0.85,
        label="UK legal minimum (375 / 9ct)",
    )

    for idx, row in enumerate(rows):
        pct = row["purity_percent"]
        txt_x = pct - 2.0 if pct >= 28.0 else pct + 2.0
        ha = "right" if pct >= 28.0 else "left"
        txt_color = "#FFFFFF" if pct >= 28.0 else BULLION_COLORS["ink_dark"]
        ax.text(
            txt_x,
            idx,
            f"{pct:.1f}%" if pct < 99.95 else f"{pct:.2f}%",
            va="center",
            ha=ha,
            fontsize=8.5,
            fontweight="bold",
            color=txt_color,
        )

    ax.set_yticks(y_positions)
    ax.set_yticklabels(labels)
    ax.set_xlim(0, 102)
    ax.set_xlabel("Composition (% by weight)")
    ax.set_title(title, loc="left", pad=30)
    ax.legend(
        loc="upper left",
        bbox_to_anchor=(0.0, 1.095),
        ncol=2 if other_y else 3,
        frameon=False,
        fontsize=8.4,
    )

    if show_source:
        footnote = (
            "*Non-statutory / historic comparison marks · " + DEFAULT_SOURCE_CAPTION
            if include_non_uk
            else DEFAULT_SOURCE_CAPTION
        )
        _add_source_caption(ax, footnote)

    return ax


def build_scrap_sensitivity_data(
    carat: Union[str, int],
    weight: float,
    spot_range_gbp: Sequence[float],
    *,
    unit: str = "g",
    payout_min: float = TYPICAL_SCRAP_PAYOUT_MIN_RATE,
    payout_max: float = TYPICAL_SCRAP_PAYOUT_MAX_RATE,
) -> Dict[str, Any]:
    """Compute melt value and typical UK scrap dealer payout curves over caller-supplied spot prices."""
    carat_key = normalize_carat(carat)
    purity = STATUTORY_CARAT_PURITY[carat_key]
    fineness = STATUTORY_CARAT_FINENESS[carat_key]
    grams = weight_to_grams(weight, unit)
    pure_grams = grams * purity

    spots = [float(s) for s in spot_range_gbp]
    if len(spots) < 2:
        raise ValueError("spot_range_gbp must contain at least 2 positive finite GBP/g prices.")
    if any(not math.isfinite(s) or s <= 0.0 for s in spots):
        raise ValueError("All prices in spot_range_gbp must be positive finite numbers.")
    if not (0.0 < payout_min < payout_max <= 1.0):
        raise ValueError("Require 0 < payout_min < payout_max <= 1.0.")

    spots = sorted(spots)
    melt = [round(pure_grams * s, 2) for s in spots]
    payout_low = [round(pure_grams * s * payout_min, 2) for s in spots]
    payout_high = [round(pure_grams * s * payout_max, 2) for s in spots]

    return {
        "carat": carat_key,
        "fineness": fineness,
        "purity": purity,
        "input_weight": float(weight),
        "unit": unit,
        "gross_grams": round(grams, 4),
        "pure_gold_grams": round(pure_grams, 4),
        "spots_gbp": spots,
        "melt_gbp": melt,
        "payout_min_rate": payout_min,
        "payout_max_rate": payout_max,
        "payout_low_gbp": payout_low,
        "payout_high_gbp": payout_high,
    }


def plot_scrap_payout_sensitivity(
    carat: Union[str, int],
    weight: float,
    spot_range_gbp: Sequence[float],
    unit: str = "g",
    ax: Optional[Any] = None,
    *,
    payout_min: float = TYPICAL_SCRAP_PAYOUT_MIN_RATE,
    payout_max: float = TYPICAL_SCRAP_PAYOUT_MAX_RATE,
    title: Optional[str] = None,
    show_source: bool = True,
    figsize: Tuple[float, float] = (9.2, 5.2),
) -> Any:
    """Plot fine-gold melt value and shaded 75%–84% typical UK dealer payout band over a spot range."""
    data = build_scrap_sensitivity_data(
        carat,
        weight,
        spot_range_gbp,
        unit=unit,
        payout_min=payout_min,
        payout_max=payout_max,
    )
    ax = _ensure_axes(ax, figsize)
    apply_bullion_style(ax, grid_axis="both")

    spots = data["spots_gbp"]
    melt = data["melt_gbp"]
    low = data["payout_low_gbp"]
    high = data["payout_high_gbp"]

    ax.plot(
        spots,
        melt,
        color=BULLION_COLORS["ink_dark"],
        linewidth=2.2,
        label="100% fine gold melt value (£)",
    )
    ax.fill_between(
        spots,
        low,
        high,
        color=BULLION_COLORS["gold_band"],
        alpha=0.28,
        label=f"Typical UK dealer payout ({int(round(payout_min * 100))}%–{int(round(payout_max * 100))}%)",
    )
    ax.plot(spots, high, color=BULLION_COLORS["gold_primary"], linewidth=1.3, linestyle="--")
    ax.plot(spots, low, color=BULLION_COLORS["gold_deep"], linewidth=1.3, linestyle=":")

    # Annotate endpoint values cleanly
    end_spot = spots[-1]
    ax.annotate(
        f"£{melt[-1]:,.0f}",
        xy=(end_spot, melt[-1]),
        xytext=(6, 2),
        textcoords="offset points",
        fontsize=8.6,
        fontweight="bold",
        color=BULLION_COLORS["ink_dark"],
    )
    ax.annotate(
        f"£{low[-1]:,.0f}–£{high[-1]:,.0f}",
        xy=(end_spot, (low[-1] + high[-1]) / 2.0),
        xytext=(6, -3),
        textcoords="offset points",
        fontsize=8.4,
        color=BULLION_COLORS["gold_deep"],
    )

    span = max(spots[-1] - spots[0], 1.0)
    ax.set_xlim(spots[0], spots[-1] + span * 0.22)
    ax.set_ylim(0, melt[-1] * 1.12)
    ax.set_xlabel("Caller-supplied 24ct gold spot price (£ GBP per gram)")
    ax.set_ylabel("Valuation (£ GBP)")
    resolved_title = title or (
        f"Scrap Gold Payout Sensitivity — {data['input_weight']:g} {data['unit']} of "
        f"{data['carat']} ({data['fineness']}, {data['pure_gold_grams']:.2f} g fine gold)"
    )
    ax.set_title(resolved_title, loc="left", pad=12)
    ax.legend(loc="upper left", frameon=True)

    if show_source:
        _add_source_caption(ax, DEFAULT_SOURCE_CAPTION)

    return ax


def build_coin_comparison_data(
    *,
    spot_per_gram_gbp: Optional[float] = None,
    families: Iterable[str] = ("sovereign", "britannia", "krugerrand"),
) -> List[Dict[str, Any]]:
    """Build deterministic physical weight (and optional melt value) comparison rows for bullion coins."""
    if spot_per_gram_gbp is not None:
        if (
            isinstance(spot_per_gram_gbp, bool)
            or not isinstance(spot_per_gram_gbp, (int, float))
            or not math.isfinite(spot_per_gram_gbp)
            or spot_per_gram_gbp <= 0.0
        ):
            raise ValueError("spot_per_gram_gbp must be a positive finite number.")

    allowed = {f.strip().lower() for f in families}
    selected = [c for c in BULLION_COINS if c.family in allowed]
    if not selected:
        raise ValueError("No bullion coins matched the requested families.")

    rows: List[Dict[str, Any]] = []
    for coin in selected:
        melt = round(coin.pure_gold_grams * float(spot_per_gram_gbp), 2) if spot_per_gram_gbp is not None else None
        rows.append(
            {
                "slug": coin.slug,
                "family": coin.family,
                "name": coin.name,
                "pure_gold_grams": coin.pure_gold_grams,
                "gross_weight_grams": coin.gross_weight_grams,
                "alloy_grams": coin.alloy_grams,
                "purity": coin.purity,
                "cgt_exempt": coin.cgt_exempt,
                "melt_value_gbp": melt,
            }
        )
    return rows


def plot_uk_coin_comparison(
    spot_per_gram_gbp: Optional[float] = None,
    ax: Optional[Any] = None,
    *,
    families: Sequence[str] = ("sovereign", "britannia", "krugerrand"),
    title: Optional[str] = None,
    show_source: bool = True,
    figsize: Tuple[float, float] = (10.5, 6.4),
) -> Any:
    """Plot gross weight vs fine gold weight across Sovereigns, Britannias, and Krugerrands."""
    rows = build_coin_comparison_data(
        spot_per_gram_gbp=spot_per_gram_gbp,
        families=families,
    )
    ax = _ensure_axes(ax, figsize)
    apply_bullion_style(ax, grid_axis="x")

    y_positions = list(range(len(rows)))
    bar_h = 0.36
    y_gross = [y + bar_h / 2.0 for y in y_positions]
    y_pure = [y - bar_h / 2.0 for y in y_positions]

    gross_vals = [r["gross_weight_grams"] for r in rows]
    pure_vals = [r["pure_gold_grams"] for r in rows]
    labels = [
        f"{r['name']} (CGT-free)" if r["cgt_exempt"] else f"{r['name']} (22ct)"
        for r in rows
    ]

    ax.barh(
        y_gross,
        gross_vals,
        height=bar_h,
        color=BULLION_COLORS["alloy_stone"],
        edgecolor=BULLION_COLORS["figure_bg"],
        linewidth=0.6,
        label="Gross coin weight (g)",
    )
    ax.barh(
        y_pure,
        pure_vals,
        height=bar_h,
        color=BULLION_COLORS["gold_primary"],
        edgecolor=BULLION_COLORS["figure_bg"],
        linewidth=0.6,
        label="Fine gold content (g)",
    )

    max_w = max(gross_vals)
    for idx, row in enumerate(rows):
        if row["melt_value_gbp"] is not None:
            note = f"{row['pure_gold_grams']:.2f} g fine · £{row['melt_value_gbp']:,.0f}"
        else:
            note = f"{row['pure_gold_grams']:.2f} g fine / {row['gross_weight_grams']:.2f} g gross"
        ax.text(
            row["gross_weight_grams"] + max_w * 0.015,
            idx,
            note,
            va="center",
            ha="left",
            fontsize=8.1,
            color=BULLION_COLORS["ink_dark"],
        )

    ax.set_yticks(y_positions)
    ax.set_yticklabels(labels)
    ax.set_xlim(0, max_w * (1.36 if spot_per_gram_gbp is not None else 1.38))
    ax.set_xlabel("Weight (grams)")
    resolved_title = title or (
        f"Gold Bullion Coins: Gross vs Fine Gold Weight (Melt at £{spot_per_gram_gbp:,.2f}/g)"
        if spot_per_gram_gbp is not None
        else "Gold Bullion Coins: Gross Weight vs Fine Gold Content"
    )
    ax.set_title(resolved_title, loc="left", pad=12)
    ax.legend(loc="lower right", frameon=True)

    if show_source:
        _add_source_caption(ax, "Royal Mint & Mint physical specs · " + DEFAULT_SOURCE_CAPTION)

    return ax


def build_zakat_nisab_data(
    pure_gold_grams: float,
    *,
    spot_per_gram_gbp: Optional[float] = None,
    nisab_grams: float = NISAB_GOLD_GRAMS,
    zakat_rate: float = ZAKAT_RATE,
) -> Dict[str, Any]:
    """Compute Zakat nisab threshold progress and 2.5% payable summary."""
    if (
        isinstance(pure_gold_grams, bool)
        or not isinstance(pure_gold_grams, (int, float))
        or not math.isfinite(pure_gold_grams)
        or pure_gold_grams < 0.0
    ):
        raise ValueError("pure_gold_grams must be a non-negative finite number.")
    if nisab_grams <= 0.0 or not math.isfinite(nisab_grams):
        raise ValueError("nisab_grams must be a positive finite number.")

    pure_g = float(pure_gold_grams)
    meets = pure_g >= nisab_grams and pure_g > 0.0
    ratio = pure_g / nisab_grams
    zakat_grams = round(pure_g * zakat_rate, 4) if meets else 0.0
    zakat_gbp: Optional[float] = None
    nisab_gbp: Optional[float] = None
    holding_gbp: Optional[float] = None

    if spot_per_gram_gbp is not None:
        if not math.isfinite(spot_per_gram_gbp) or spot_per_gram_gbp <= 0.0:
            raise ValueError("spot_per_gram_gbp must be a positive finite number.")
        holding_gbp = round(pure_g * spot_per_gram_gbp, 2)
        nisab_gbp = round(nisab_grams * spot_per_gram_gbp, 2)
        zakat_gbp = round(pure_g * spot_per_gram_gbp * zakat_rate, 2) if meets else 0.0

    return {
        "pure_gold_grams": round(pure_g, 4),
        "pure_gold_tola": round(pure_g / TOLA_GRAMS, 4),
        "nisab_grams": nisab_grams,
        "nisab_tola": round(nisab_grams / TOLA_GRAMS, 2),
        "ratio_to_nisab": round(ratio, 4),
        "percent_of_nisab": round(ratio * 100.0, 1),
        "meets_nisab": meets,
        "zakat_rate": zakat_rate,
        "zakat_due_grams": zakat_grams,
        "holding_value_gbp": holding_gbp,
        "nisab_value_gbp": nisab_gbp,
        "zakat_due_gbp": zakat_gbp,
    }


def plot_zakat_nisab_gauge(
    pure_gold_grams: float,
    ax: Optional[Any] = None,
    *,
    spot_per_gram_gbp: Optional[float] = None,
    nisab_grams: float = NISAB_GOLD_GRAMS,
    zakat_rate: float = ZAKAT_RATE,
    title: str = "UK Zakat on Gold — Nisab Progress Gauge (87.48 g / 7.5 tola)",
    show_source: bool = True,
    figsize: Tuple[float, float] = (9.5, 3.2),
) -> Any:
    """Plot a horizontal progress gauge against the 87.48 g (7.5 tola) gold nisab threshold."""
    data = build_zakat_nisab_data(
        pure_gold_grams,
        spot_per_gram_gbp=spot_per_gram_gbp,
        nisab_grams=nisab_grams,
        zakat_rate=zakat_rate,
    )
    ax = _ensure_axes(ax, figsize)
    apply_bullion_style(ax, grid_axis="x")

    max_scale = max(nisab_grams * 1.45, data["pure_gold_grams"] * 1.25, 100.0)
    bar_color = BULLION_COLORS["nisab_met"] if data["meets_nisab"] else BULLION_COLORS["nisab_below"]

    # Track background bar
    ax.barh(
        [0],
        [max_scale],
        height=0.42,
        color=BULLION_COLORS["alloy_stone"],
        alpha=0.55,
        edgecolor="none",
    )
    # Holding fill bar
    ax.barh(
        [0],
        [data["pure_gold_grams"]],
        height=0.42,
        color=bar_color,
        edgecolor=BULLION_COLORS["figure_bg"],
        linewidth=1.0,
        label=f"Your fine gold: {data['pure_gold_grams']:.2f} g ({data['pure_gold_tola']:.2f} tola)",
    )
    # Nisab threshold marker
    ax.axvline(
        nisab_grams,
        color=BULLION_COLORS["ink_dark"],
        linestyle="--",
        linewidth=1.8,
        label=f"Gold nisab: {nisab_grams:.2f} g (7.5 tola)",
    )

    if data["meets_nisab"]:
        callout = (
            f"Above nisab ({data['percent_of_nisab']:.1f}%) — 2.5% Zakat due: "
            f"{data['zakat_due_grams']:.2f} g fine gold"
        )
        if data["zakat_due_gbp"] is not None:
            callout += f" (£{data['zakat_due_gbp']:,.2f})"
    else:
        shortfall = round(nisab_grams - data["pure_gold_grams"], 2)
        callout = (
            f"Below nisab ({data['percent_of_nisab']:.1f}%) — {shortfall:.2f} g below threshold "
            "(£0.00 Zakat due on gold alone)"
        )

    ax.text(
        0.015,
        0.84,
        callout,
        transform=getattr(ax, "transAxes", None),
        fontsize=9.2,
        fontweight="bold",
        color=bar_color,
        va="center",
        ha="left",
        bbox={
            "boxstyle": "round,pad=0.35",
            "facecolor": BULLION_COLORS["figure_bg"],
            "edgecolor": BULLION_COLORS["grid"],
            "linewidth": 0.9,
            "alpha": 0.96,
        },
        zorder=5,
    )

    ax.set_yticks([0])
    ax.set_yticklabels(["Fine gold\nholding"])
    ax.set_ylim(-0.68, 0.92)
    ax.set_xlim(0, max_scale)
    ax.set_xlabel("Pure gold weight (grams)")
    ax.set_title(title, loc="left", pad=12)
    ax.legend(loc="lower right", frameon=True)

    if show_source:
        _add_source_caption(ax, "Nisab: 87.48 g (7.5 tola) · " + DEFAULT_SOURCE_CAPTION, y_offset=-0.30)

    return ax

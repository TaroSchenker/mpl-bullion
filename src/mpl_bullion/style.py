"""Warm gold and stone Matplotlib styling helpers for ``mpl-bullion``."""

from __future__ import annotations

from contextlib import contextmanager
from typing import Any, Dict, Iterator, Optional

BULLION_COLORS: Dict[str, str] = {
    "gold_primary": "#C27803",     # Rich London bullion gold
    "gold_bright": "#E5A00D",      # Fine 24ct highlight
    "gold_deep": "#92400E",        # Deep burnished bronze/amber
    "gold_band": "#F59E0B",        # Translucent dealer payout band
    "gold_pale": "#FEF3C7",        # Soft gold highlight background
    "alloy_stone": "#D6D3D1",      # Non-gold alloy metal bar
    "non_uk_muted": "#A8A29E",     # Non-statutory / historic comparison bar
    "ink_dark": "#1C1917",         # Primary charcoal ink
    "ink_muted": "#57534E",        # Secondary axis/caption stone
    "grid": "#E7E5E4",             # Hairline warm grid
    "background": "#FAFAF9",       # Warm parchment axes fill
    "figure_bg": "#FFFFFF",        # Crisp white figure canvas
    "nisab_met": "#15803D",        # Statutory / threshold met accent
    "nisab_below": "#B45309",      # Threshold progress amber
    "cgt_free": "#166534",         # UK legal tender CGT-exempt accent
}

BULLION_RC_PARAMS: Dict[str, Any] = {
    "figure.facecolor": BULLION_COLORS["figure_bg"],
    "axes.facecolor": BULLION_COLORS["background"],
    "axes.edgecolor": BULLION_COLORS["grid"],
    "axes.linewidth": 0.9,
    "axes.labelcolor": BULLION_COLORS["ink_dark"],
    "axes.titlecolor": BULLION_COLORS["ink_dark"],
    "axes.titlesize": 12.5,
    "axes.titleweight": "bold",
    "axes.labelsize": 10.0,
    "xtick.color": BULLION_COLORS["ink_muted"],
    "ytick.color": BULLION_COLORS["ink_dark"],
    "xtick.labelsize": 9.2,
    "ytick.labelsize": 9.2,
    "grid.color": BULLION_COLORS["grid"],
    "grid.linestyle": "-",
    "grid.linewidth": 0.75,
    "grid.alpha": 0.9,
    "legend.frameon": True,
    "legend.facecolor": BULLION_COLORS["figure_bg"],
    "legend.edgecolor": BULLION_COLORS["grid"],
    "legend.fontsize": 9.0,
    "font.family": "sans-serif",
}


def apply_bullion_style(ax: Optional[Any] = None, *, grid_axis: str = "x") -> Optional[Any]:
    """Apply ``mpl-bullion`` warm gold/stone styling to a Matplotlib Axes or global rcParams.

    If ``ax`` is ``None``, updates ``matplotlib.rcParams`` in place and returns ``None``.
    Otherwise styles ``ax`` (clean spines, parchment background, crisp subtle grid) and returns ``ax``.
    """
    if ax is None:
        import matplotlib as mpl

        mpl.rcParams.update(BULLION_RC_PARAMS)
        return None

    ax.set_facecolor(BULLION_COLORS["background"])
    if hasattr(ax, "spines"):
        for side in ("top", "right"):
            if side in ax.spines:
                ax.spines[side].set_visible(False)
        for side in ("left", "bottom"):
            if side in ax.spines:
                ax.spines[side].set_color(BULLION_COLORS["grid"])
                ax.spines[side].set_linewidth(0.9)

    ax.set_axisbelow(True)
    if grid_axis:
        ax.grid(True, axis=grid_axis, color=BULLION_COLORS["grid"], linewidth=0.8, alpha=0.95)
    ax.tick_params(axis="x", colors=BULLION_COLORS["ink_muted"], labelsize=9.2)
    ax.tick_params(axis="y", colors=BULLION_COLORS["ink_dark"], labelsize=9.2)
    return ax


@contextmanager
def bullion_style_context() -> Iterator[None]:
    """Temporary Matplotlib ``rc_context`` applying ``BULLION_RC_PARAMS``."""
    import matplotlib as mpl

    with mpl.rc_context(BULLION_RC_PARAMS):
        yield

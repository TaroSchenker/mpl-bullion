"""Unit tests for ``mpl-bullion`` (works both with stdlib-only MockAxes and real Matplotlib)."""

from __future__ import annotations

import unittest
from typing import Any, List, Tuple

from mpl_bullion import (
    BULLION_COINS,
    BULLION_COLORS,
    NISAB_GOLD_GRAMS,
    apply_bullion_style,
    build_carat_alloy_data,
    build_coin_comparison_data,
    build_scrap_sensitivity_data,
    build_zakat_nisab_data,
    plot_carat_alloy_breakdown,
    plot_scrap_payout_sensitivity,
    plot_uk_coin_comparison,
    plot_zakat_nisab_gauge,
)


class _MockSpine:
    def __init__(self) -> None:
        self.visible = True
        self.color = None
        self.linewidth = None

    def set_visible(self, flag: bool) -> None:
        self.visible = flag

    def set_color(self, color: str) -> None:
        self.color = color

    def set_linewidth(self, width: float) -> None:
        self.linewidth = width


class _MockAxes:
    """Lightweight Matplotlib Axes stand-in for dependency-free unit testing."""

    def __init__(self) -> None:
        self.calls: List[Tuple[str, Any, Any]] = []
        self.spines = {side: _MockSpine() for side in ("top", "right", "left", "bottom")}
        self.transAxes = object()

    def _record(self, name: str, *args: Any, **kwargs: Any) -> None:
        self.calls.append((name, args, kwargs))

    def set_facecolor(self, *a: Any, **k: Any) -> None: self._record("set_facecolor", *a, **k)
    def set_axisbelow(self, *a: Any, **k: Any) -> None: self._record("set_axisbelow", *a, **k)
    def grid(self, *a: Any, **k: Any) -> None: self._record("grid", *a, **k)
    def tick_params(self, *a: Any, **k: Any) -> None: self._record("tick_params", *a, **k)
    def barh(self, *a: Any, **k: Any) -> None: self._record("barh", *a, **k)
    def plot(self, *a: Any, **k: Any) -> None: self._record("plot", *a, **k)
    def fill_between(self, *a: Any, **k: Any) -> None: self._record("fill_between", *a, **k)
    def axvline(self, *a: Any, **k: Any) -> None: self._record("axvline", *a, **k)
    def text(self, *a: Any, **k: Any) -> None: self._record("text", *a, **k)
    def annotate(self, *a: Any, **k: Any) -> None: self._record("annotate", *a, **k)
    def set_yticks(self, *a: Any, **k: Any) -> None: self._record("set_yticks", *a, **k)
    def set_yticklabels(self, *a: Any, **k: Any) -> None: self._record("set_yticklabels", *a, **k)
    def set_xlim(self, *a: Any, **k: Any) -> None: self._record("set_xlim", *a, **k)
    def set_ylim(self, *a: Any, **k: Any) -> None: self._record("set_ylim", *a, **k)
    def set_xlabel(self, *a: Any, **k: Any) -> None: self._record("set_xlabel", *a, **k)
    def set_ylabel(self, *a: Any, **k: Any) -> None: self._record("set_ylabel", *a, **k)
    def set_title(self, *a: Any, **k: Any) -> None: self._record("set_title", *a, **k)
    def legend(self, *a: Any, **k: Any) -> None: self._record("legend", *a, **k)


class TestDataBuilders(unittest.TestCase):
    def test_carat_alloy_data(self) -> None:
        all_rows = build_carat_alloy_data(include_non_uk=True)
        uk_only = build_carat_alloy_data(include_non_uk=False)
        self.assertEqual(len(all_rows), 10)
        self.assertEqual(len(uk_only), 7)
        for row in all_rows:
            self.assertAlmostEqual(row["purity_percent"] + row["alloy_percent"], 100.0, places=2)

    def test_scrap_sensitivity_data(self) -> None:
        data = build_scrap_sensitivity_data("18ct", 12.5, [80.0, 90.0, 100.0], unit="g")
        self.assertEqual(data["pure_gold_grams"], 9.375)
        self.assertEqual(data["melt_gbp"], [750.0, 843.75, 937.5])
        self.assertEqual(data["payout_low_gbp"][1], 632.81)
        self.assertEqual(data["payout_high_gbp"][1], 708.75)

        with self.assertRaises(ValueError):
            build_scrap_sensitivity_data("18ct", 10.0, [90.0])  # <2 points
        with self.assertRaises(ValueError):
            build_scrap_sensitivity_data("18ct", -1.0, [80.0, 90.0])

    def test_coin_comparison_data(self) -> None:
        rows = build_coin_comparison_data(spot_per_gram_gbp=90.0)
        self.assertEqual(len(rows), len(BULLION_COINS))
        by_slug = {r["slug"]: r for r in rows}
        self.assertEqual(by_slug["full-sovereign"]["melt_value_gbp"], 658.8)
        self.assertTrue(by_slug["full-sovereign"]["cgt_exempt"])
        self.assertFalse(by_slug["krugerrand-1oz"]["cgt_exempt"])

    def test_zakat_nisab_data(self) -> None:
        below = build_zakat_nisab_data(50.0, spot_per_gram_gbp=90.0)
        self.assertFalse(below["meets_nisab"])
        self.assertEqual(below["zakat_due_gbp"], 0.0)

        above = build_zakat_nisab_data(100.0, spot_per_gram_gbp=90.0)
        self.assertTrue(above["meets_nisab"])
        self.assertEqual(above["nisab_grams"], NISAB_GOLD_GRAMS)
        self.assertEqual(above["zakat_due_grams"], 2.5)
        self.assertEqual(above["zakat_due_gbp"], 225.0)


class TestMockAxesPlotting(unittest.TestCase):
    def test_apply_bullion_style_on_mock_axes(self) -> None:
        ax = _MockAxes()
        ret = apply_bullion_style(ax)
        self.assertIs(ret, ax)
        self.assertFalse(ax.spines["top"].visible)
        self.assertFalse(ax.spines["right"].visible)
        self.assertEqual(ax.spines["left"].color, BULLION_COLORS["grid"])

    def test_plot_carat_alloy_breakdown_mock(self) -> None:
        ax = _MockAxes()
        ret = plot_carat_alloy_breakdown(ax=ax, include_non_uk=True)
        self.assertIs(ret, ax)
        names = [c[0] for c in ax.calls]
        self.assertEqual(names.count("barh"), 4)
        self.assertIn("axvline", names)
        self.assertIn("set_title", names)

        ax2 = _MockAxes()
        plot_carat_alloy_breakdown(ax=ax2, include_non_uk=False)
        self.assertEqual([c[0] for c in ax2.calls].count("barh"), 2)

    def test_plot_scrap_payout_sensitivity_mock(self) -> None:
        ax = _MockAxes()
        ret = plot_scrap_payout_sensitivity("18ct", 12.5, [75.0, 90.0, 105.0], ax=ax)
        self.assertIs(ret, ax)
        names = [c[0] for c in ax.calls]
        self.assertEqual(names.count("plot"), 3)
        self.assertIn("fill_between", names)
        self.assertEqual(names.count("annotate"), 2)

    def test_plot_uk_coin_comparison_mock(self) -> None:
        ax = _MockAxes()
        ret = plot_uk_coin_comparison(spot_per_gram_gbp=90.0, ax=ax)
        self.assertIs(ret, ax)
        names = [c[0] for c in ax.calls]
        self.assertEqual(names.count("barh"), 2)
        self.assertIn("legend", names)

    def test_plot_zakat_nisab_gauge_mock(self) -> None:
        ax = _MockAxes()
        ret = plot_zakat_nisab_gauge(112.5, spot_per_gram_gbp=90.0, ax=ax)
        self.assertIs(ret, ax)
        names = [c[0] for c in ax.calls]
        self.assertEqual(names.count("barh"), 2)
        self.assertIn("axvline", names)


if __name__ == "__main__":
    unittest.main()

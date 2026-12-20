"""M2 Shadbala: classical Naisargika, full Kala bala, sub-components, minima ratios, Ishta/Kashta."""
from __future__ import annotations

import pytest

from agent.calculator import calculate_chart
from agent.shadbala import NAISARGIKA_BALA, compute_shadbala, dig_bala, uchcha_bala
from tests.fixtures_synthetic import SYNTHETIC_CHARTS


def test_classical_naisargika_values_and_sum():
    expected = {
        "Sun": 60.0,
        "Moon": 51.43,
        "Venus": 42.86,
        "Jupiter": 34.29,
        "Mercury": 25.71,
        "Mars": 17.14,
        "Saturn": 8.57,
    }
    assert NAISARGIKA_BALA == expected
    assert abs(sum(NAISARGIKA_BALA.values()) - 240.0) < 0.05


def test_uchcha_and_dig_bala_peaks():
    # Deep exaltation = 60, deep debilitation = 0
    assert uchcha_bala("Sun", 10.0) == pytest.approx(60.0)
    assert uchcha_bala("Sun", 190.0) == pytest.approx(0.0)
    assert uchcha_bala("Moon", 33.0) == pytest.approx(60.0)
    assert uchcha_bala("Saturn", 200.0) == pytest.approx(60.0)

    # Dig bala peaks: Jupiter/Mercury at Lagna, Sun/Mars at 10th (-90°), Saturn at 7th (+180°), Moon/Venus at 4th (+90°)
    lagna = 15.0
    assert dig_bala("Jupiter", lagna, lagna) == pytest.approx(60.0)
    assert dig_bala("Jupiter", (lagna + 180.0) % 360.0, lagna) == pytest.approx(0.0)
    assert dig_bala("Sun", (lagna + 270.0) % 360.0, lagna) == pytest.approx(60.0)
    assert dig_bala("Sun", (lagna + 90.0) % 360.0, lagna) == pytest.approx(0.0)
    assert dig_bala("Saturn", (lagna + 180.0) % 360.0, lagna) == pytest.approx(60.0)
    assert dig_bala("Moon", (lagna + 90.0) % 360.0, lagna) == pytest.approx(60.0)


def test_full_moon_paksha_bala_doubled():
    # Full Moon (180° from Sun) => Paksha = 120; New Moon (0°) => Paksha = 0
    pos_full = {
        "Sun": 10.0, "Moon": 190.0, "Mars": 50.0, "Mercury": 20.0,
        "Jupiter": 100.0, "Venus": 350.0, "Saturn": 210.0, "Lagna": 10.0,
    }
    res = compute_shadbala(pos_full, 0)
    assert res["Moon"]["sub_components"]["kala"]["paksha"] == pytest.approx(120.0)

    pos_new = dict(pos_full, Moon=10.0)
    res_new = compute_shadbala(pos_new, 0)
    assert res_new["Moon"]["sub_components"]["kala"]["paksha"] == pytest.approx(0.0)


def test_shadbala_minima_ratios_and_ishta_kashta_on_synthetic_chart():
    fx = SYNTHETIC_CHARTS["j2000_delhi"]
    chart = calculate_chart(fx["date"], fx["time"], fx["place"])
    sb = chart["shadbala"]
    expected_min = {
        "Sun": 6.5, "Moon": 6.0, "Mars": 5.0, "Mercury": 7.0,
        "Jupiter": 6.5, "Venus": 5.5, "Saturn": 5.0,
    }
    ranks = set()
    for p, min_r in expected_min.items():
        row = sb[p]
        assert row["naisargika"] == NAISARGIKA_BALA[p]
        assert row["minimum_rupas"] == min_r
        assert row["ratio"] == pytest.approx(round(row["total_rupa"] / min_r, 3))
        assert 0.0 <= row["ishta"] <= 60.0
        assert 0.0 <= row["kashta"] <= 60.0
        assert "sthana" in row["sub_components"] and "kala" in row["sub_components"]
        ranks.add(row["rank"])
    assert ranks == {1, 2, 3, 4, 5, 6, 7}

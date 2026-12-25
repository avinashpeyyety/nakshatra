"""M6 Sripati Bhava Chalit overlay: 360° monotonic non-overlapping boundaries & shift detection."""
from __future__ import annotations

import pytest

from agent.calculator import calculate_chart
from agent.house_systems import compute_equal_bhava_cusps, compute_sripati_cusps
from tests.fixtures_synthetic import SYNTHETIC_CHARTS


def test_sripati_boundaries_span_360_no_overlap():
    cusps = compute_sripati_cusps(asc_sid=72.0153, mc_sid=345.12)
    assert len(cusps["madhyas"]) == 12
    assert len(cusps["sandhis"]) == 12
    assert cusps["total_span"] == pytest.approx(360.0, abs=1e-4)
    assert all(s > 0.0 for s in cusps["spans"])
    assert cusps["madhyas"][0] == pytest.approx(72.0153, abs=1e-4)
    assert cusps["madhyas"][9] == pytest.approx(345.12, abs=1e-4)

    eq = compute_equal_bhava_cusps(72.0153)
    assert eq["total_span"] == pytest.approx(360.0)
    assert eq["madhyas"][0] == pytest.approx(72.0153, abs=1e-4)


def test_bhava_chalit_overlay_on_synthetic_chart():
    fx = SYNTHETIC_CHARTS["solstice_london"]
    chart = calculate_chart(fx["date"], fx["time"], fx["place"], house_system="sripati")
    bc = chart["bhava_chalit"]
    assert bc["system"] == "sripati"
    assert bc["total_span"] == pytest.approx(360.0, abs=1e-4)
    for body in ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"):
        p = bc["planets"][body]
        assert 1 <= p["house_whole_sign"] <= 12
        assert 1 <= p["house_chalit"] <= 12
        assert p["shifted"] is (p["house_whole_sign"] != p["house_chalit"])
        assert p["depth_from_sandhi_deg"] >= 0.0

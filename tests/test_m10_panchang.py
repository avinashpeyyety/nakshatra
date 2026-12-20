"""M10 Backend Panchang (with end times) & Ashtakoota (36 points)."""
from __future__ import annotations

from agent.calculator import calculate_chart
from agent.panchang import compute_ashtakoota, karana_name_from_index
from tests.fixtures_synthetic import SYNTHETIC_CHARTS


def test_panchang_indices_and_end_times():
    fx = SYNTHETIC_CHARTS["j2000_delhi"]
    chart = calculate_chart(fx["date"], fx["time"], fx["place"])
    p = chart["panchang"]
    assert 1 <= p["tithi"]["index"] <= 30
    assert p["tithi"]["paksha"] in ("Shukla", "Krishna")
    assert p["tithi"]["end_time_utc"].endswith("+00:00")
    assert 1 <= p["nakshatra"]["index"] <= 27
    assert 1 <= p["nakshatra"]["pada"] <= 4
    assert p["nakshatra"]["end_time_utc"].endswith("+00:00")
    assert 1 <= p["yoga"]["index"] <= 27
    assert p["yoga"]["end_time_utc"].endswith("+00:00")
    assert 1 <= p["karana"]["index"] <= 60
    assert p["lunar_month"]["amanta"] and p["lunar_month"]["purnimanta"]

    # Karana 1..60 -> 11 distinct names
    names = {karana_name_from_index(i) for i in range(1, 61)}
    assert len(names) == 11
    assert karana_name_from_index(1) == "Kimstughna"
    assert karana_name_from_index(60) == "Naga"


def test_ashtakoota_36_and_nadi_exception():
    # Different nadis (Ashwini=Adi 5° vs Bharani=Madhya 18°) -> no Nadi dosha, max=36
    res = compute_ashtakoota(5.0, 18.0)
    assert res["max_total"] == 36
    assert sum(k["max"] for k in res["kootas"].values()) == 36
    assert 0.0 <= res["total"] <= 36.0
    assert res["nadi_dosha"] is False
    assert res["kootas"]["nadi"]["score"] == 8.0
    assert "never a verdict" in res["disclaimer"]

    # Same nadi (Ashwini 5° in Aries vs Ardra 70° in Gemini -> both Adi, diff sign & diff nakshatra -> Nadi dosha!)
    dosha = compute_ashtakoota(5.0, 70.0)
    assert dosha["nadi_dosha"] is True
    assert dosha["kootas"]["nadi"]["score"] == 0.0

    # Muhurta Chintamani 6.36 exception: Krittika spans Aries (28°) and Taurus (32°) -> same nakshatra, diff sign!
    exc = compute_ashtakoota(28.0, 32.0)
    assert exc["nadi_dosha"] is False
    assert exc["nadi_exception"] is not None
    assert exc["kootas"]["nadi"]["score"] == 8.0

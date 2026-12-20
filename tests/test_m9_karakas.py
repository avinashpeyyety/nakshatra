"""M9 Karakas: 7-karaka & 8-karaka (Rahu = 30 - deg) schemes + Karakamsa (D9 of AK)."""
from __future__ import annotations

import pytest

from agent.calculator import calculate_chart
from agent.karakas import compute_karakas
from agent.vargas import varga_sign
from tests.fixtures_synthetic import SYNTHETIC_CHARTS


def test_7_and_8_karaka_schemes_and_rahu_inversion():
    # Rahu at 1.0° -> 30 - 1 = 29.0° => becomes AK in 8-karaka scheme!
    pos = {
        "Sun": 10.0,
        "Moon": 35.0,       # 5°
        "Mars": 82.0,       # 22°
        "Mercury": 115.0,   # 25°
        "Jupiter": 132.0,   # 12°
        "Venus": 168.0,     # 18°
        "Saturn": 182.0,    # 2°
        "Rahu": 1.0,        # 30 - 1 = 29°
    }
    k7 = compute_karakas(pos, scheme=7)
    assert k7["scheme"] == 7
    assert len(k7["table"]) == 7
    assert "Rahu" not in k7["by_planet"]
    assert k7["by_planet"]["Mercury"] == "AK"
    assert k7["karakamsa"]["atmakaraka"] == "Mercury"
    assert k7["karakamsa"]["sign_index"] == varga_sign("D9", pos["Mercury"])

    k8 = compute_karakas(pos, scheme=8)
    assert k8["scheme"] == 8
    assert len(k8["table"]) == 8
    assert k8["by_planet"]["Rahu"] == "AK"
    assert k8["table"][0]["effective_degree"] == pytest.approx(29.0)
    assert "PiK" in k8["by_planet"].values()
    assert k8["karakamsa"]["atmakaraka"] == "Rahu"
    assert k8["karakamsa"]["sign_index"] == varga_sign("D9", pos["Rahu"])


def test_karakamsa_on_synthetic_chart():
    fx = SYNTHETIC_CHARTS["j2000_delhi"]
    chart = calculate_chart(fx["date"], fx["time"], fx["place"], karaka_scheme=8)
    assert chart["karakas"]["scheme"] == 8
    assert len(chart["chara_karakas"]) == 8
    assert chart["karakamsa"]["sign_index"] == chart["d9_signs"][chart["karakamsa"]["atmakaraka"]]

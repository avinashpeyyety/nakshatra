"""M11 Gochar: favourable houses matching Moon BAV rows, Vedha + exemptions, Sade Sati phases."""
from __future__ import annotations

from agent.ashtakavarga import BAV_TABLES
from agent.gochar import FAVOURABLE_FROM_MOON, evaluate_gochar_vedha


def test_favourable_houses_match_moon_bav_rows():
    for planet in ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"):
        assert set(FAVOURABLE_FROM_MOON[planet]) == set(BAV_TABLES[planet]["Moon"])


def test_vedha_and_exemptions():
    # Natal Moon in Aries (0).
    # Jupiter in 5th from Moon (Leo=4, 130°) -> favourable, vedha house = 4th (Cancer=3, 100°).
    # Put Mars in Cancer (100°) -> obstructs Jupiter!
    t_pos = {
        "Sun": 70.0,       # 3rd from Moon (fav; vedha=9th)
        "Saturn": 250.0,   # 9th from Moon -> EXEMPT from obstructing Sun!
        "Jupiter": 130.0,  # 5th from Moon (fav; vedha=4th)
        "Mars": 100.0,     # 4th from Moon -> obstructs Jupiter!
        "Moon": 10.0,
        "Mercury": 135.0,  # 5th from Moon -> EXEMPT from obstructing Moon (1->5)
        "Venus": 40.0,
    }
    res = evaluate_gochar_vedha(t_pos, natal_moon_sign=0, lagna_rasi_idx=0)
    assert res["planets"]["Jupiter"]["favourable_base"] is True
    assert res["planets"]["Jupiter"]["vedha_active"] is True
    assert "Mars" in res["planets"]["Jupiter"]["vedha_obstructed_by"]
    assert res["planets"]["Jupiter"]["favourable_effective"] is False

    # Sun-Saturn exemption: Saturn in 9th does NOT obstruct Sun in 3rd
    assert res["planets"]["Sun"]["favourable_base"] is True
    assert res["planets"]["Sun"]["vedha_active"] is False
    assert res["planets"]["Sun"]["favourable_effective"] is True

    # Moon-Mercury exemption: Mercury in 5th does NOT obstruct Moon in 1st (only Jupiter does here)
    assert res["planets"]["Moon"]["favourable_base"] is True
    assert "Mercury" not in res["planets"]["Moon"]["vedha_obstructed_by"]
    res_mm = evaluate_gochar_vedha({"Moon": 10.0, "Mercury": 135.0}, natal_moon_sign=0, lagna_rasi_idx=0)
    assert res_mm["planets"]["Moon"]["vedha_active"] is False


def test_sade_sati_three_consecutive_phases():
    # Natal Moon in Taurus (1): 12th=Aries(0) rising, 1st=Taurus(1) peak, 2nd=Gemini(2) setting
    for sign_deg, expected_phase in [(15.0, "rising"), (45.0, "peak"), (75.0, "setting"), (195.0, None)]:
        res = evaluate_gochar_vedha({"Saturn": sign_deg, "Jupiter": 10.0}, natal_moon_sign=1, lagna_rasi_idx=0)
        assert res["sade_sati"]["phase"] == expected_phase
        assert res["sade_sati"]["active"] is (expected_phase is not None)
        assert res["sade_sati"]["signs_covered"] == ["Aries", "Taurus", "Gemini"]

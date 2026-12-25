"""P2 Consequential degrees & Bhava Madhya Nakshatra/Pada tests (synthetic-only)."""
from __future__ import annotations

import math

import pytest

from agent.calculator import (
    NAKSHATRA_DATA,
    NAKSHATRA_SPAN,
    RASI_NAMES,
    calculate_chart,
    get_navamsa_sign,
)
from agent.degrees import (
    DEFAULT_NODE_TRADITION,
    PUSHKARA_BHAGA_DEG,
    analyze_consequential_degrees,
    check_gandanta,
    check_pushkara_bhaga,
    check_pushkara_navamsa,
    check_rasi_sandhi,
    compute_all_bhava_madhya_nakshatras,
    compute_bhava_madhya_nakshatras,
    evaluate_deep_dignity,
    get_malefic_focus,
)
from agent.house_systems import compute_equal_bhava_cusps, compute_sripati_cusps
from tests.fixtures_synthetic import SYNTHETIC_CHARTS


# ---------------------------------------------------------------------------
# 1. Deep exaltation & deep debilitation + node tradition + malefic focus
# ---------------------------------------------------------------------------

CLASSICAL_DEEP_POINTS = [
    ("Sun", 10.0, "Aries", 10.0, 190.0, "Libra", 10.0),
    ("Moon", 33.0, "Taurus", 3.0, 213.0, "Scorpio", 3.0),
    ("Mars", 298.0, "Capricorn", 28.0, 118.0, "Cancer", 28.0),
    ("Mercury", 165.0, "Virgo", 15.0, 345.0, "Pisces", 15.0),
    ("Jupiter", 95.0, "Cancer", 5.0, 275.0, "Capricorn", 5.0),
    ("Venus", 357.0, "Pisces", 27.0, 177.0, "Virgo", 27.0),
    ("Saturn", 200.0, "Libra", 20.0, 20.0, "Aries", 20.0),
]


@pytest.mark.parametrize(
    "body,ex_lon,ex_sign,ex_deg,deb_lon,deb_sign,deb_deg",
    CLASSICAL_DEEP_POINTS,
)
def test_deep_exaltation_and_debilitation_exact_and_orb_edges(
    body: str,
    ex_lon: float,
    ex_sign: str,
    ex_deg: float,
    deb_lon: float,
    deb_sign: str,
    deb_deg: float,
):
    # Exact exaltation
    res_ex = evaluate_deep_dignity(body, ex_lon)
    assert res_ex["applicable"] is True
    assert res_ex["in_deep_exaltation"] is True
    assert res_ex["in_deep_debilitation"] is False
    assert res_ex["exaltation"]["deep_point_lon"] == pytest.approx(ex_lon)
    assert res_ex["exaltation"]["sign"] == ex_sign
    assert res_ex["exaltation"]["degree_in_sign"] == pytest.approx(ex_deg)
    assert res_ex["exaltation"]["signed_sep_deg"] == pytest.approx(0.0)
    assert res_ex["exaltation"]["abs_sep_deg"] == pytest.approx(0.0)
    assert res_ex["debilitation"]["deep_point_lon"] == pytest.approx(deb_lon)
    assert res_ex["debilitation"]["sign"] == deb_sign
    assert res_ex["debilitation"]["degree_in_sign"] == pytest.approx(deb_deg)
    assert res_ex["debilitation"]["abs_sep_deg"] == pytest.approx(180.0)

    # Just inside orb (+0.95, -1.0) and just outside orb (+1.05, -1.05)
    assert evaluate_deep_dignity(body, (ex_lon + 0.95) % 360.0)["in_deep_exaltation"] is True
    assert evaluate_deep_dignity(body, (ex_lon - 1.0) % 360.0)["in_deep_exaltation"] is True
    assert evaluate_deep_dignity(body, (ex_lon + 1.05) % 360.0)["in_deep_exaltation"] is False
    assert evaluate_deep_dignity(body, (ex_lon - 1.05) % 360.0)["in_deep_exaltation"] is False

    # Signed separation sign check
    plus_res = evaluate_deep_dignity(body, (ex_lon + 0.5) % 360.0)
    minus_res = evaluate_deep_dignity(body, (ex_lon - 0.5) % 360.0)
    assert plus_res["exaltation"]["signed_sep_deg"] == pytest.approx(0.5)
    assert minus_res["exaltation"]["signed_sep_deg"] == pytest.approx(-0.5)

    # Exact debilitation and orb edges
    res_deb = evaluate_deep_dignity(body, deb_lon)
    assert res_deb["in_deep_debilitation"] is True
    assert res_deb["in_deep_exaltation"] is False
    assert res_deb["debilitation"]["abs_sep_deg"] == pytest.approx(0.0)
    assert evaluate_deep_dignity(body, (deb_lon + 1.0) % 360.0)["in_deep_debilitation"] is True
    assert evaluate_deep_dignity(body, (deb_lon - 1.0) % 360.0)["in_deep_debilitation"] is True
    assert evaluate_deep_dignity(body, (deb_lon + 1.01) % 360.0)["in_deep_debilitation"] is False
    assert evaluate_deep_dignity(body, (deb_lon - 1.01) % 360.0)["in_deep_debilitation"] is False


def test_deep_dignity_configurable_orb_and_wraparound():
    # Venus deep exaltation is 357°; at 0.5° Aries separation is +3.5°
    assert evaluate_deep_dignity("Venus", 0.5, orb_deg=3.0)["in_deep_exaltation"] is False
    res = evaluate_deep_dignity("Venus", 0.5, orb_deg=4.0)
    assert res["in_deep_exaltation"] is True
    assert res["exaltation"]["signed_sep_deg"] == pytest.approx(3.5)
    assert res["exaltation"]["abs_sep_deg"] == pytest.approx(3.5)


def test_node_tradition_flag_changes_result_and_includes_note():
    # Default tradition (taurus_scorpio): Rahu deep exaltation at 20° Taurus (50°)
    rahu_default = evaluate_deep_dignity("Rahu", 50.0)
    assert rahu_default["tradition"] == DEFAULT_NODE_TRADITION
    assert rahu_default["tradition_note"]
    assert rahu_default["in_deep_exaltation"] is True
    assert rahu_default["exaltation"]["sign"] == "Taurus"

    # Alternate tradition (gemini_sagittarius): 50° is NOT deep exaltation for Rahu; 75° (15° Gemini) is
    rahu_alt_at_50 = evaluate_deep_dignity("Rahu", 50.0, node_tradition="gemini_sagittarius")
    assert rahu_alt_at_50["tradition"] == "gemini_sagittarius"
    assert rahu_alt_at_50["tradition_note"]
    assert rahu_alt_at_50["in_deep_exaltation"] is False

    rahu_alt_at_75 = evaluate_deep_dignity("Rahu", 75.0, node_tradition="gemini_sagittarius")
    assert rahu_alt_at_75["in_deep_exaltation"] is True
    assert rahu_alt_at_75["exaltation"]["sign"] == "Gemini"

    # Ketu opposite under both traditions
    ketu_def = evaluate_deep_dignity("Ketu", 230.0, node_tradition="taurus_scorpio")
    ketu_alt = evaluate_deep_dignity("Ketu", 255.0, node_tradition="gemini_sagittarius")
    assert ketu_def["in_deep_exaltation"] is True
    assert ketu_def["exaltation"]["sign"] == "Scorpio"
    assert ketu_alt["in_deep_exaltation"] is True
    assert ketu_alt["exaltation"]["sign"] == "Sagittarius"

    # 'none' tradition disables nodal deep points
    rahu_none = evaluate_deep_dignity("Rahu", 50.0, node_tradition="none")
    assert rahu_none["applicable"] is False
    assert rahu_none["in_deep_exaltation"] is False
    assert rahu_none["tradition_note"]

    with pytest.raises(ValueError):
        evaluate_deep_dignity("Rahu", 50.0, node_tradition="invalid_school")


def test_malefic_focus_flags_positive_and_negative():
    # Always natural malefics
    for body in ("Sun", "Mars", "Saturn", "Rahu", "Ketu"):
        mf = get_malefic_focus(body)
        assert mf["is_malefic_focus"] is True
        assert mf["reason"] == "natural_malefic"

    # Natural benefics never flagged
    for body in ("Jupiter", "Venus"):
        mf = get_malefic_focus(body, moon_waning=True, moon_combust=True, mercury_with_malefics=True)
        assert mf["is_malefic_focus"] is False

    # Moon: default waxing & uncombust -> False; waning / combust / both -> True
    assert get_malefic_focus("Moon")["is_malefic_focus"] is False
    assert get_malefic_focus("Moon", moon_waning=True)["is_malefic_focus"] is True
    assert get_malefic_focus("Moon", moon_combust=True)["is_malefic_focus"] is True
    both = get_malefic_focus("Moon", moon_waning=True, moon_combust=True)
    assert both["is_malefic_focus"] is True
    assert both["reason"] == "moon_waning_and_combust"

    # Mercury: default -> False; associated with malefics -> True
    assert get_malefic_focus("Mercury")["is_malefic_focus"] is False
    assert get_malefic_focus("Mercury", mercury_with_malefics=True)["is_malefic_focus"] is True

    # Non-graha point -> False
    assert get_malefic_focus("Ascendant")["is_malefic_focus"] is False
    assert get_malefic_focus("Lagna")["is_malefic_focus"] is False


# ---------------------------------------------------------------------------
# 2. Rasi Sandhi
# ---------------------------------------------------------------------------

def test_rasi_sandhi_boundaries_and_wrapping():
    # Entry boundary [0, 1]
    assert check_rasi_sandhi(0.0)["is_rasi_sandhi"] is True
    assert check_rasi_sandhi(0.5)["is_rasi_sandhi"] is True
    assert check_rasi_sandhi(1.0)["is_rasi_sandhi"] is True
    assert check_rasi_sandhi(1.001)["is_rasi_sandhi"] is False

    # Exit boundary [29, 30]
    assert check_rasi_sandhi(28.999)["is_rasi_sandhi"] is False
    assert check_rasi_sandhi(29.0)["is_rasi_sandhi"] is True
    assert check_rasi_sandhi(29.99)["is_rasi_sandhi"] is True

    # 30° wraps to 0° Taurus (entry side, sandhi True)
    at_30 = check_rasi_sandhi(30.0)
    assert at_30["is_rasi_sandhi"] is True
    assert at_30["sign"] == "Taurus"
    assert at_30["degree_in_sign"] == pytest.approx(0.0)
    assert at_30["boundary_side"] == "entry"

    # 360° wraps to 0° Aries (entry side, sandhi True)
    at_360 = check_rasi_sandhi(360.0)
    assert at_360["is_rasi_sandhi"] is True
    assert at_360["sign"] == "Aries"
    assert at_360["degree_in_sign"] == pytest.approx(0.0)

    # Interior of sign -> False
    assert check_rasi_sandhi(15.0)["is_rasi_sandhi"] is False
    assert check_rasi_sandhi(15.0)["boundary_side"] is None


# ---------------------------------------------------------------------------
# 3. Gandanta
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "name,start_lon,junction_lon,end_lon",
    [
        ("Cancer-Leo", 90.0 + 26.0 + 40.0 / 60.0, 120.0, 120.0 + 3.0 + 20.0 / 60.0),
        ("Scorpio-Sagittarius", 210.0 + 26.0 + 40.0 / 60.0, 240.0, 240.0 + 3.0 + 20.0 / 60.0),
        ("Pisces-Aries", 330.0 + 26.0 + 40.0 / 60.0, 0.0, 3.0 + 20.0 / 60.0),
    ],
)
def test_gandanta_all_three_junctions_and_edges(
    name: str, start_lon: float, junction_lon: float, end_lon: float
):
    # Inclusive start, exact junction, inclusive end
    res_start = check_gandanta(start_lon)
    assert res_start["is_gandanta"] is True
    assert res_start["junction"] == name
    assert res_start["side"] == "water"

    res_junc = check_gandanta(junction_lon)
    assert res_junc["is_gandanta"] is True
    assert res_junc["junction"] == name
    assert res_junc["distance_from_junction_deg"] == pytest.approx(0.0)

    res_end = check_gandanta(end_lon)
    assert res_end["is_gandanta"] is True
    assert res_end["junction"] == name
    assert res_end["side"] == "fire"

    # Just outside on both sides
    assert check_gandanta((start_lon - 0.01) % 360.0)["is_gandanta"] is False
    assert check_gandanta((end_lon + 0.01) % 360.0)["is_gandanta"] is False


def test_gandanta_non_water_fire_junction_is_false():
    # Aries-Taurus (30°), Taurus-Gemini (60°), Gemini-Cancer (90°), Virgo-Libra (180°) are NOT Gandanta
    for non_junc in (30.0, 60.0, 90.0, 150.0, 180.0, 210.0, 270.0, 300.0, 330.0):
        assert check_gandanta(non_junc)["is_gandanta"] is False


# ---------------------------------------------------------------------------
# 4. Pushkara Navamsa (all 24 segments + both sides of every boundary)
# ---------------------------------------------------------------------------

def _dms(deg: int, minutes: int) -> float:
    return deg + minutes / 60.0


EXPECTED_PUSHKARA_SEGMENTS = [
    # Fire signs: 20:00-23:20 and 26:40-30:00
    (0, _dms(20, 0), _dms(23, 20)),
    (0, _dms(26, 40), _dms(30, 0)),
    (4, _dms(20, 0), _dms(23, 20)),
    (4, _dms(26, 40), _dms(30, 0)),
    (8, _dms(20, 0), _dms(23, 20)),
    (8, _dms(26, 40), _dms(30, 0)),
    # Earth signs: 6:40-10:00 and 13:20-16:40
    (1, _dms(6, 40), _dms(10, 0)),
    (1, _dms(13, 20), _dms(16, 40)),
    (5, _dms(6, 40), _dms(10, 0)),
    (5, _dms(13, 20), _dms(16, 40)),
    (9, _dms(6, 40), _dms(10, 0)),
    (9, _dms(13, 20), _dms(16, 40)),
    # Air signs: 16:40-20:00 and 23:20-26:40
    (2, _dms(16, 40), _dms(20, 0)),
    (2, _dms(23, 20), _dms(26, 40)),
    (6, _dms(16, 40), _dms(20, 0)),
    (6, _dms(23, 20), _dms(26, 40)),
    (10, _dms(16, 40), _dms(20, 0)),
    (10, _dms(23, 20), _dms(26, 40)),
    # Water signs: 0:00-3:20 and 6:40-10:00
    (3, _dms(0, 0), _dms(3, 20)),
    (3, _dms(6, 40), _dms(10, 0)),
    (7, _dms(0, 0), _dms(3, 20)),
    (7, _dms(6, 40), _dms(10, 0)),
    (11, _dms(0, 0), _dms(3, 20)),
    (11, _dms(6, 40), _dms(10, 0)),
]


def test_pushkara_navamsa_all_24_segments_and_boundaries():
    assert len(EXPECTED_PUSHKARA_SEGMENTS) == 24
    for sign_idx, seg_start, seg_end in EXPECTED_PUSHKARA_SEGMENTS:
        base = sign_idx * 30.0
        # Start boundary is inclusive ([start, end))
        res_start = check_pushkara_navamsa(base + seg_start)
        assert res_start["is_pushkara_navamsa"] is True
        assert res_start["sign"] == RASI_NAMES[sign_idx]

        # Midpoint of segment is inside
        mid = base + (seg_start + seg_end) / 2.0
        assert check_pushkara_navamsa(mid)["is_pushkara_navamsa"] is True

        # Just before end boundary is inside
        assert check_pushkara_navamsa(base + seg_end - 0.01)["is_pushkara_navamsa"] is True

        # Exact end boundary is excluded (belongs to next navamsa, which is not Pushkara)
        assert check_pushkara_navamsa((base + seg_end) % 360.0)["is_pushkara_navamsa"] is False

        # Just before start boundary is outside (for water 0:00, previous navamsa is air 26:40-30:00 -> False)
        assert check_pushkara_navamsa((base + seg_start - 0.01) % 360.0)["is_pushkara_navamsa"] is False


# ---------------------------------------------------------------------------
# 5. Pushkara Bhaga (all 12 degrees + orb edges)
# ---------------------------------------------------------------------------

EXPECTED_PUSHKARA_BHAGA = [
    (0, "Aries", 21.0),
    (1, "Taurus", 14.0),
    (2, "Gemini", 18.0),
    (3, "Cancer", 8.0),
    (4, "Leo", 19.0),
    (5, "Virgo", 9.0),
    (6, "Libra", 24.0),
    (7, "Scorpio", 11.0),
    (8, "Sagittarius", 23.0),
    (9, "Capricorn", 14.0),
    (10, "Aquarius", 19.0),
    (11, "Pisces", 9.0),
]


@pytest.mark.parametrize("sign_idx,sign_name,deg", EXPECTED_PUSHKARA_BHAGA)
def test_pushkara_bhaga_all_12_signs_and_orb_edges(sign_idx: int, sign_name: str, deg: float):
    assert PUSHKARA_BHAGA_DEG[sign_idx] == deg
    exact_lon = sign_idx * 30.0 + deg

    exact = check_pushkara_bhaga(exact_lon)
    assert exact["is_pushkara_bhaga"] is True
    assert exact["sign"] == sign_name
    assert exact["pushkara_bhaga_deg_in_sign"] == deg
    assert exact["signed_sep_deg"] == pytest.approx(0.0)
    assert exact["abs_sep_deg"] == pytest.approx(0.0)

    # Orb edges (+/- 1.0 inclusive, +/- 1.01 outside)
    assert check_pushkara_bhaga(exact_lon + 1.0)["is_pushkara_bhaga"] is True
    assert check_pushkara_bhaga(exact_lon - 1.0)["is_pushkara_bhaga"] is True
    assert check_pushkara_bhaga(exact_lon + 1.01)["is_pushkara_bhaga"] is False
    assert check_pushkara_bhaga(exact_lon - 1.01)["is_pushkara_bhaga"] is False

    # Configurable orb
    assert check_pushkara_bhaga(exact_lon + 1.5, orb_deg=2.0)["is_pushkara_bhaga"] is True
    assert check_pushkara_bhaga(exact_lon + 0.6, orb_deg=0.5)["is_pushkara_bhaga"] is False


# ---------------------------------------------------------------------------
# 6. Bhava Madhya Nakshatra & Pada (Sripati and Equal)
# ---------------------------------------------------------------------------

def test_bhava_madhya_sripati_and_equal_consistency():
    asc_sid = 72.0153
    mc_sid = 345.12

    both = compute_all_bhava_madhya_nakshatras(asc_sid, mc_sid)
    sripati_cusps = compute_sripati_cusps(asc_sid, mc_sid)
    equal_cusps = compute_equal_bhava_cusps(asc_sid)

    for key, cusps in (("sripati", sripati_cusps), ("equal_bhava", equal_cusps)):
        table = both[key]
        assert table["system"] == key
        houses = table["houses"]
        assert len(houses) == 12

        for idx, h in enumerate(houses):
            assert h["house"] == idx + 1
            lon = cusps["madhyas"][idx]
            assert h["longitude"] == pytest.approx(lon, abs=1e-5)
            assert h["sign"] == RASI_NAMES[int(lon // 30.0) % 12]
            assert h["degree_in_sign"] == pytest.approx(lon % 30.0, abs=1e-3)

            # Verify nakshatra, pada, lord, navamsa against calculator constants
            nak_idx = int((lon % 360.0) / NAKSHATRA_SPAN) % 27
            _, expected_nak, expected_lord = NAKSHATRA_DATA[nak_idx]
            pos_in_nak = (lon % 360.0) - nak_idx * NAKSHATRA_SPAN
            expected_pada = int(math.floor(pos_in_nak / (NAKSHATRA_SPAN / 4.0))) + 1
            assert h["nakshatra"] == expected_nak
            assert h["nakshatra_lord"] == expected_lord
            assert h["pada"] == expected_pada
            assert 1 <= h["pada"] <= 4
            assert h["navamsa_sign"] == RASI_NAMES[get_navamsa_sign(lon)]

            # Verify start and end Chalit sandhi boundaries
            expected_start = cusps["sandhis"][idx]
            expected_end = cusps["sandhis"][(idx + 1) % 12]
            assert h["start_sandhi"]["longitude"] == pytest.approx(expected_start, abs=1e-5)
            assert h["start_sandhi"]["sign"] == RASI_NAMES[int(expected_start // 30.0) % 12]
            assert h["start_sandhi"]["degree_in_sign"] == pytest.approx(expected_start % 30.0, abs=1e-3)
            assert h["end_sandhi"]["longitude"] == pytest.approx(expected_end, abs=1e-5)
            assert h["end_sandhi"]["sign"] == RASI_NAMES[int(expected_end // 30.0) % 12]
            assert h["end_sandhi"]["degree_in_sign"] == pytest.approx(expected_end % 30.0, abs=1e-3)


def test_bhava_madhya_validation_errors():
    with pytest.raises(ValueError):
        compute_bhava_madhya_nakshatras(100.0, mc_sid=None, system="sripati")
    with pytest.raises(ValueError):
        compute_bhava_madhya_nakshatras(100.0, mc_sid=10.0, system="placidus")


# ---------------------------------------------------------------------------
# 7. Aggregator + Ascendant in sandhi/gandanta + synthetic chart integration
# ---------------------------------------------------------------------------

def test_aggregator_includes_ascendant_in_sandhi_and_gandanta():
    positions = {
        "Sun": 10.0,      # Deep exaltation (10° Aries)
        "Moon": 33.0,     # Deep exaltation (3° Taurus)
        "Mars": 118.0,    # Deep debilitation (28° Cancer), also Gandanta (Cancer 28°)
        "Mercury": 165.0, # Deep exaltation (15° Virgo)
        "Jupiter": 98.0,  # Pushkara Bhaga (8° Cancer) & Pushkara Navamsa (6:40-10:00)
        "Venus": 357.0,   # Deep exaltation (27° Pisces) & Gandanta (Pisces 27°)
        "Saturn": 200.0,  # Deep exaltation (20° Libra)
        "Rahu": 50.0,     # Deep exaltation under default taurus_scorpio
        "Ketu": 230.0,    # Deep exaltation under default taurus_scorpio
    }
    # Ascendant at 120.5° (0.5° Leo): BOTH Rasi Sandhi and Gandanta (Cancer-Leo)!
    report = analyze_consequential_degrees(
        positions,
        ascendant_lon=120.5,
        mc_lon=30.5,
        moon_waning=True,
        mercury_with_malefics=True,
    )

    asc = report["bodies"]["Ascendant"]
    assert asc["rasi_sandhi"]["is_rasi_sandhi"] is True
    assert asc["gandanta"]["is_gandanta"] is True
    assert asc["gandanta"]["junction"] == "Cancer-Leo"
    assert asc["deep_dignity"]["applicable"] is False
    assert asc["malefic_focus"]["is_malefic_focus"] is False

    assert "Ascendant" in report["summary"]["rasi_sandhi"]
    assert "Ascendant" in report["summary"]["gandanta"]
    assert "Sun" in report["summary"]["deep_exaltation"]
    assert "Mars" in report["summary"]["deep_debilitation"]
    assert "Jupiter" in report["summary"]["pushkara_bhaga"]
    assert "Jupiter" in report["summary"]["pushkara_navamsa"]
    assert "Moon" in report["summary"]["malefic_focus"]
    assert "Mercury" in report["summary"]["malefic_focus"]
    assert "Jupiter" not in report["summary"]["malefic_focus"]
    assert "Venus" not in report["summary"]["malefic_focus"]

    assert len(report["bhava_madhya"]["sripati"]["houses"]) == 12
    assert len(report["bhava_madhya"]["equal_bhava"]["houses"]) == 12


def test_aggregator_with_synthetic_fixture_chart():
    fx = SYNTHETIC_CHARTS["j2000_delhi"]
    chart = calculate_chart(fx["date"], fx["time"], fx["place"], house_system="sripati")
    positions = {k: float(v) for k, v in chart["positions"].items()}
    mc_sid = float(chart["bhava_chalit"]["mc_sidereal"])

    report = analyze_consequential_degrees(positions, mc_lon=mc_sid)
    assert "Lagna" in report["bodies"]
    for body in ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu", "Lagna"):
        assert body in report["bodies"]
    assert len(report["bhava_madhya"]["sripati"]["houses"]) == 12
    assert len(report["bhava_madhya"]["equal_bhava"]["houses"]) == 12

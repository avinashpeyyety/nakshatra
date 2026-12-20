"""M12 Structured Yogas: positive & negative synthetic tests for every yoga family."""
from __future__ import annotations

from agent.yogas import evaluate_structured_yogas

BASE_NEUTRAL = {
    "Sun": 75.0,      # Gemini (H3)
    "Moon": 165.0,    # Virgo (H6)
    "Mars": 165.0,    # Virgo (H6)
    "Mercury": 225.0, # Scorpio (H8)
    "Jupiter": 315.0, # Aquarius (H11)
    "Venus": 255.0,   # Sagittarius (H9)
    "Saturn": 75.0,   # Gemini (H3)
}


def test_pancha_mahapurusha_positive_and_negative():
    # Positive: Mars in Capricorn (exalted, 285°) with Aries Lagna (0) -> H10 (kendra) => Ruchaka
    pos = dict(BASE_NEUTRAL, Mars=285.0)
    ids = {y["id"] for y in evaluate_structured_yogas(pos, lagna_rasi_idx=0)}
    assert "ruchaka" in ids

    # Negative: Mars in Capricorn (exalted) with Gemini Lagna (2) -> H8 (not kendra) => NO Ruchaka
    ids_neg = {y["id"] for y in evaluate_structured_yogas(pos, lagna_rasi_idx=2)}
    assert "ruchaka" not in ids_neg


def test_gaja_kesari_positive_and_negative():
    # Positive: Moon in Aries (10°), Jupiter in Cancer (100°, 4th from Moon)
    pos = dict(BASE_NEUTRAL, Moon=10.0, Jupiter=100.0)
    assert "gaja_kesari" in {y["id"] for y in evaluate_structured_yogas(pos, lagna_rasi_idx=0)}

    # Negative: Moon in Aries (10°), Jupiter in Virgo (160°, 6th from Moon)
    neg = dict(BASE_NEUTRAL, Moon=10.0, Jupiter=160.0)
    assert "gaja_kesari" not in {y["id"] for y in evaluate_structured_yogas(neg, lagna_rasi_idx=0)}


def test_vipareeta_raja_yoga_dusthanas_only():
    # Aries Lagna (0): 6th lord = Mercury (Virgo), 8th lord = Mars (Scorpio), 12th lord = Jupiter (Pisces)
    # Positive: Mercury in H8 (Scorpio, 225°) -> Harsha
    pos = dict(BASE_NEUTRAL, Mercury=225.0)
    assert "vipareeta_harsha" in {y["id"] for y in evaluate_structured_yogas(pos, lagna_rasi_idx=0)}

    # Negative: Mercury in H5 (Leo, 130°) -> NOT dusthana => NO Harsha
    neg = dict(BASE_NEUTRAL, Mercury=130.0)
    assert "vipareeta_harsha" not in {y["id"] for y in evaluate_structured_yogas(neg, lagna_rasi_idx=0)}


def test_neecha_bhanga_toggleable_conditions():
    # Sun debilitated in Libra (195°). Dispositor = Venus; Exaltation lord = Mars (Aries).
    # Put Venus in Aries (H1 kendra, 15°) -> Condition 1 triggers; Mars in Taurus (45°, not kendra from Lagna or Virgo Moon)
    pos = dict(BASE_NEUTRAL, Sun=195.0, Venus=15.0, Mars=45.0)
    y_on = [y for y in evaluate_structured_yogas(pos, lagna_rasi_idx=0, neecha_bhanga_conditions={1}) if y["id"] == "neecha_bhanga_sun"]
    assert len(y_on) == 1 and 1 in y_on[0]["conditions_matched"]

    # Turn off condition 1 -> does NOT trigger
    y_off = [y for y in evaluate_structured_yogas(pos, lagna_rasi_idx=0, neecha_bhanga_conditions={2}) if y["id"] == "neecha_bhanga_sun"]
    assert len(y_off) == 0


def test_dharma_karmadhipati_positive_and_negative():
    # Aries Lagna (0): 9th lord = Jupiter, 10th lord = Saturn. Conjunct in Leo (130°) -> triggers!
    pos = dict(BASE_NEUTRAL, Jupiter=130.0, Saturn=135.0)
    assert "dharma_karmadhipati" in {y["id"] for y in evaluate_structured_yogas(pos, lagna_rasi_idx=0)}

    # No conjunction, no mutual aspect, no exchange -> does NOT trigger
    neg = dict(BASE_NEUTRAL, Jupiter=130.0, Saturn=160.0)
    assert "dharma_karmadhipati" not in {y["id"] for y in evaluate_structured_yogas(neg, lagna_rasi_idx=0)}

"""M7 Arudha Padas A1-A12 with both BPHS 29.4-5 exceptions."""
from __future__ import annotations

from agent.arudha import compute_arudha_padas
from agent.calculator import calculate_chart
from tests.fixtures_synthetic import SYNTHETIC_CHARTS


def test_arudha_both_exceptions():
    # Lagna = Aries (0). House 1 lord = Mars.
    # Case 1: Mars in Aries (house 1) -> raw=1 (same house) -> exception -> 10th house (Capricorn, 9)
    pos_same = {
        "Sun": 130.0, "Moon": 100.0, "Mars": 15.0, "Mercury": 75.0,
        "Jupiter": 255.0, "Venus": 45.0, "Saturn": 285.0, "Rahu": 10.0, "Ketu": 190.0, "Lagna": 10.0,
    }
    res1 = compute_arudha_padas(pos_same, lagna_rasi_idx=0)
    assert res1["AL"]["arudha_house"] == 10
    assert res1["AL"]["sign_name"] == "Capricorn"
    assert res1["AL"]["exception"] == "same_house_to_10th"

    # Case 2: Mars in Libra (house 7) -> raw=1? Wait: distance=(7-1)+1=7; raw=(7-1)+(7-1)%12+1 = 1 (same house!)
    # To hit raw == 7th from H (house 7): lord in 4th house (Cancer, sign 3) -> distance=4 -> raw=4+3=7 -> exception -> 4th from H (house 4)
    pos_4th = dict(pos_same, Mars=105.0)  # Cancer = house 4
    res2 = compute_arudha_padas(pos_4th, lagna_rasi_idx=0)
    assert res2["AL"]["raw_arudha_house"] == 7
    assert res2["AL"]["arudha_house"] == 4
    assert res2["AL"]["sign_name"] == "Cancer"
    assert res2["AL"]["exception"] == "seventh_to_10th_from_arudha"


def test_arudha_all_12_on_synthetic_chart():
    fx = SYNTHETIC_CHARTS["j2000_delhi"]
    chart = calculate_chart(fx["date"], fx["time"], fx["place"])
    ap = chart["arudha_padas"]
    assert len(ap["padas"]) == 12
    assert ap["AL"]["code"] == "A1"
    assert ap["UL"]["code"] == "A12"
    for i in range(1, 13):
        row = ap["padas"][f"A{i}"]
        assert 1 <= row["arudha_house"] <= 12
        assert 0 <= row["sign_index"] <= 11

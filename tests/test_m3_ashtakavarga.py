"""M3 Ashtakavarga: BAV totals 48/49/39/54/56/52/39, SAV=337, reductions, prosperity, Vittya/Teertha."""
from __future__ import annotations

from agent.ashtakavarga import (
    EXPECTED_BAV_TOTALS,
    compute_ashtakavarga_full,
    ekadhipatya_shodhana,
    trikona_shodhana,
)
from agent.calculator import calculate_chart
from tests.fixtures_synthetic import SYNTHETIC_CHARTS


def test_bav_totals_and_sav_337():
    fx = SYNTHETIC_CHARTS["j2000_delhi"]
    chart = calculate_chart(fx["date"], fx["time"], fx["place"])
    av = chart["ashtakavarga"]
    for planet, expected in EXPECTED_BAV_TOTALS.items():
        grid = av["bav"][planet]
        assert len(grid) == 12
        assert sum(grid) == expected
        assert all(0 <= v <= 8 for v in grid)
    assert av["sav_total"] == 337
    assert sum(av["sav"]) == 337
    assert sum(av["house_sav"]) == 337
    assert all(0 <= v <= 56 for v in av["sav"])


def test_trikona_and_ekadhipatya_shodhana_branches():
    # Trine 1 (0,4,8): [5, 3, 7] -> subtract 3 -> [2, 0, 4]
    # Trine 2 (1,5,9): [4, 4, 4] -> equal -> [0, 0, 0]
    # Trine 3 (2,6,10): [0, 5, 2] -> has zero -> unchanged [0, 5, 2]
    # Trine 4 (3,7,11): [6, 2, 2] -> subtract 2 -> [4, 0, 0]
    scores = [5, 4, 0, 6, 3, 4, 5, 2, 7, 4, 2, 2]
    tri = trikona_shodhana(scores)
    assert [tri[0], tri[4], tri[8]] == [2, 0, 4]
    assert [tri[1], tri[5], tri[9]] == [0, 0, 0]
    assert [tri[2], tri[6], tri[10]] == [0, 5, 2]
    assert [tri[3], tri[7], tri[11]] == [4, 0, 0]

    # Ekadhipatya: pair (0,7) both occupied -> unchanged; (1,6) empty equal -> 0,0;
    # (2,5) 2 occupied (2), 5 empty (5) -> 5 reduced by 2 -> 3;
    # (8,11) 8 occupied (4), 11 empty (2) -> empty becomes 0
    inp = [3, 4, 2, 5, 6, 5, 4, 1, 4, 3, 1, 2]
    eka = ekadhipatya_shodhana(inp, occupied_signs={0, 7, 2, 8})
    assert (eka[0], eka[7]) == (3, 1)
    assert (eka[1], eka[6]) == (0, 0)
    assert (eka[2], eka[5]) == (2, 3)
    assert (eka[8], eka[11]) == (4, 0)
    assert (eka[3], eka[4]) == (5, 6)  # Cancer & Leo untouched


def test_prosperity_vittya_teertha_configurable():
    fx = SYNTHETIC_CHARTS["solstice_london"]
    chart = calculate_chart(fx["date"], fx["time"], fx["place"])
    av = chart["ashtakavarga"]
    pr = av["prosperity_rule"]
    v = pr["values"]
    assert pr["eleventh_gt_tenth"] is (v["h11"] > v["h10"])
    assert pr["twelfth_lt_eleventh"] is (v["h12"] < v["h11"])
    assert pr["first_gt_twelfth"] is (v["h1"] > v["h12"])
    assert pr["pass"] is (pr["eleventh_gt_tenth"] and pr["twelfth_lt_eleventh"] and pr["first_gt_twelfth"])
    assert av["vittya"]["neutral_average"] == 140
    assert av["teertha"]["neutral_average"] == 84

    # Custom threshold override
    custom = compute_ashtakavarga_full(
        chart["positions"], 0, thresholds={"vittya_min": 50, "teertha_max": 200}
    )
    assert custom["vittya"]["pass"] is True
    assert custom["teertha"]["pass"] is True

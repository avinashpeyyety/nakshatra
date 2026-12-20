"""Classical Ashtakavarga: BAV/SAV (337), Trikona & Ekadhipatya Shodhana, Pinda, Prosperity, Vittya/Teertha (M3)."""
from __future__ import annotations

from typing import Any

from agent.toolkit_settings import DEFAULT_ASHTAKAVARGA_THRESHOLDS

SEVEN_PLANETS = ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn")

# BPHS ch. 66 standard benefic-place tables (totals: 48, 49, 39, 54, 56, 52, 39 -> SAV = 337)
BAV_TABLES: dict[str, dict[str, tuple[int, ...]]] = {
    "Sun": {
        "Sun": (1, 2, 4, 7, 8, 9, 10, 11),
        "Moon": (3, 6, 10, 11),
        "Mars": (1, 2, 4, 7, 8, 9, 10, 11),
        "Mercury": (3, 5, 6, 9, 10, 11, 12),
        "Jupiter": (5, 6, 9, 11),
        "Venus": (6, 7, 12),
        "Saturn": (1, 2, 4, 7, 8, 9, 10, 11),
        "Lagna": (3, 4, 6, 10, 11, 12),
    },
    "Moon": {
        "Sun": (3, 6, 7, 8, 10, 11),
        "Moon": (1, 3, 6, 7, 10, 11),
        "Mars": (2, 3, 5, 6, 9, 10, 11),
        "Mercury": (1, 3, 4, 5, 7, 8, 10, 11),
        "Jupiter": (1, 4, 7, 8, 10, 11, 12),
        "Venus": (3, 4, 5, 7, 9, 10, 11),
        "Saturn": (3, 5, 6, 11),
        "Lagna": (3, 6, 10, 11),
    },
    "Mars": {
        "Sun": (3, 5, 6, 10, 11),
        "Moon": (3, 6, 11),
        "Mars": (1, 2, 4, 7, 8, 10, 11),
        "Mercury": (3, 5, 6, 11),
        "Jupiter": (6, 10, 11, 12),
        "Venus": (6, 8, 11, 12),
        "Saturn": (1, 4, 7, 8, 9, 10, 11),
        "Lagna": (1, 3, 6, 10, 11),
    },
    "Mercury": {
        "Sun": (5, 6, 9, 11, 12),
        "Moon": (2, 4, 6, 8, 10, 11),
        "Mars": (1, 2, 4, 7, 8, 9, 10, 11),
        "Mercury": (1, 3, 5, 6, 9, 10, 11, 12),
        "Jupiter": (6, 8, 11, 12),
        "Venus": (1, 2, 3, 4, 5, 8, 9, 11),
        "Saturn": (1, 2, 4, 7, 8, 9, 10, 11),
        "Lagna": (1, 2, 4, 6, 8, 10, 11),
    },
    "Jupiter": {
        "Sun": (1, 2, 3, 4, 7, 8, 9, 10, 11),
        "Moon": (2, 5, 7, 9, 11),
        "Mars": (1, 2, 4, 7, 8, 10, 11),
        "Mercury": (1, 2, 4, 5, 6, 9, 10, 11),
        "Jupiter": (1, 2, 3, 4, 7, 8, 10, 11),
        "Venus": (2, 5, 6, 9, 10, 11),
        "Saturn": (3, 5, 6, 12),
        "Lagna": (1, 2, 4, 5, 6, 7, 9, 10, 11),
    },
    "Venus": {
        "Sun": (8, 11, 12),
        "Moon": (1, 2, 3, 4, 5, 8, 9, 11, 12),
        "Mars": (3, 5, 6, 9, 11, 12),
        "Mercury": (3, 5, 6, 9, 11),
        "Jupiter": (5, 8, 9, 10, 11),
        "Venus": (1, 2, 3, 4, 5, 8, 9, 10, 11),
        "Saturn": (3, 4, 5, 8, 9, 10, 11),
        "Lagna": (1, 2, 3, 4, 5, 8, 9, 11),
    },
    "Saturn": {
        "Sun": (1, 2, 4, 7, 8, 10, 11),
        "Moon": (3, 6, 11),
        "Mars": (3, 5, 6, 10, 11, 12),
        "Mercury": (6, 8, 9, 10, 11, 12),
        "Jupiter": (5, 6, 11, 12),
        "Venus": (6, 11, 12),
        "Saturn": (3, 5, 6, 11),
        "Lagna": (1, 3, 4, 6, 10, 11),
    },
}

EXPECTED_BAV_TOTALS: dict[str, int] = {
    "Sun": 48,
    "Moon": 49,
    "Mars": 39,
    "Mercury": 54,
    "Jupiter": 56,
    "Venus": 52,
    "Saturn": 39,
}

# BPHS 69.2-4 multipliers
RASI_GUNAKARA: tuple[int, ...] = (7, 10, 8, 4, 10, 5, 7, 8, 9, 5, 11, 12)
GRAHA_GUNAKARA: dict[str, int] = {
    "Sun": 5, "Moon": 5, "Mars": 8, "Mercury": 5, "Jupiter": 10, "Venus": 7, "Saturn": 5,
}
KAKSHYA_LORDS: tuple[str, ...] = ("Saturn", "Jupiter", "Mars", "Sun", "Venus", "Mercury", "Moon", "Lagna")


def trikona_shodhana(scores: list[int]) -> list[int]:
    """BPHS 67.1-5: trine reduction across the 4 fire/earth/air/water trines."""
    out = list(scores)
    for trine in ((0, 4, 8), (1, 5, 9), (2, 6, 10), (3, 7, 11)):
        vals = [out[i] for i in trine]
        m = min(vals)
        if m == 0:
            continue
        if vals[0] == vals[1] == vals[2]:
            for i in trine:
                out[i] = 0
        else:
            for i in trine:
                out[i] -= m
    return out


def ekadhipatya_shodhana(scores: list[int], occupied_signs: set[int]) -> list[int]:
    """BPHS 68.1-6: same-lord sign-pair reduction (Cancer/Leo untouched)."""
    out = list(scores)
    pairs = ((0, 7), (1, 6), (2, 5), (8, 11), (9, 10))
    for a, b in pairs:
        occ_a = a in occupied_signs
        occ_b = b in occupied_signs
        va, vb = out[a], out[b]
        if occ_a and occ_b:
            continue
        if not occ_a and not occ_b:
            if va == vb:
                out[a] = 0
                out[b] = 0
            else:
                smaller = min(va, vb)
                out[a] = smaller
                out[b] = smaller
        else:
            occ_idx, emp_idx = (a, b) if occ_a else (b, a)
            v_occ, v_emp = out[occ_idx], out[emp_idx]
            if v_emp > v_occ:
                out[emp_idx] = v_emp - v_occ
            else:
                out[emp_idx] = 0
    return out


def shodhya_pinda(reduced_bav: list[int], planet_signs: dict[str, int]) -> dict[str, int]:
    """BPHS 69.1-4: Rasi pinda, Graha pinda, and Shodhya pinda."""
    rasi_pinda = sum(reduced_bav[i] * RASI_GUNAKARA[i] for i in range(12))
    graha_pinda = sum(
        reduced_bav[planet_signs[p]] * GRAHA_GUNAKARA[p]
        for p in SEVEN_PLANETS
        if p in planet_signs
    )
    return {
        "rasi_pinda": rasi_pinda,
        "graha_pinda": graha_pinda,
        "shodhya_pinda": rasi_pinda + graha_pinda,
    }


def compute_ashtakavarga_full(
    positions: dict[str, float],
    lagna_rasi_idx: int,
    *,
    thresholds: dict[str, int] | None = None,
) -> dict[str, Any]:
    """Full Ashtakavarga result matching Appendix A + reductions + prosperity + Vittya/Teertha."""
    th = dict(DEFAULT_ASHTAKAVARGA_THRESHOLDS)
    if thresholds:
        th.update(thresholds)

    src_signs: dict[str, int] = {"Lagna": lagna_rasi_idx % 12}
    for p in SEVEN_PLANETS:
        if p in positions:
            src_signs[p] = int(positions[p] / 30.0) % 12

    bav: dict[str, list[int]] = {}
    sav = [0] * 12
    for target_planet, table in BAV_TABLES.items():
        grid = [0] * 12
        for contributor, houses in table.items():
            if contributor not in src_signs:
                continue
            cs = src_signs[contributor]
            for h in houses:
                grid[(cs + h - 1) % 12] += 1
        bav[target_planet] = grid
        for i in range(12):
            sav[i] += grid[i]

    house_sav = [sav[(lagna_rasi_idx + h) % 12] for h in range(12)]

    # Prosperity rule [Phaladeepika 24.38]: 11th > 10th, 12th < 11th, 1st > 12th (strict inequalities)
    h1, h10, h11, h12 = house_sav[0], house_sav[9], house_sav[10], house_sav[11]
    prosperity = {
        "eleventh_gt_tenth": h11 > h10,
        "twelfth_lt_eleventh": h12 < h11,
        "first_gt_twelfth": h1 > h12,
        "pass": (h11 > h10) and (h12 < h11) and (h1 > h12),
        "values": {"h1": h1, "h10": h10, "h11": h11, "h12": h12},
        "citation": "Phaladeepika 24.38",
    }

    # Vittya (2+4+9+10+11) & Teertha (6+8+12) — modern/software convention, configurable
    vittya_sum = house_sav[1] + house_sav[3] + house_sav[8] + house_sav[9] + house_sav[10]
    teertha_sum = house_sav[5] + house_sav[7] + house_sav[11]
    vittya = {
        "sum": vittya_sum,
        "neutral_average": 140,
        "threshold": th["vittya_min"],
        "pass": vittya_sum > th["vittya_min"],
        "source_note": "No classical source; modern/software convention (configurable)",
    }
    teertha = {
        "sum": teertha_sum,
        "neutral_average": 84,
        "threshold": th["teertha_max"],
        "pass": teertha_sum < th["teertha_max"],
        "source_note": "No classical source; modern/software convention (configurable)",
    }

    # Reductions & Shodhya Pinda per planet
    occupied = {src_signs[p] for p in SEVEN_PLANETS if p in src_signs}
    reductions: dict[str, dict[str, Any]] = {}
    for p in SEVEN_PLANETS:
        tri = trikona_shodhana(bav[p])
        eka = ekadhipatya_shodhana(tri, occupied)
        pinda = shodhya_pinda(eka, src_signs)
        reductions[p] = {
            "trikona": tri,
            "ekadhipatya": eka,
            **pinda,
        }

    return {
        "bav": bav,
        "sav": sav,
        "sav_total": sum(sav),
        "house_sav": house_sav,
        "prosperity_rule": prosperity,
        "vittya": vittya,
        "teertha": teertha,
        "reductions": reductions,
        "thresholds": th,
        "kakshya_lords": list(KAKSHYA_LORDS),
        "citations": ["BPHS ch. 66-69, 72", "Phaladeepika ch. 23, 24.38"],
    }

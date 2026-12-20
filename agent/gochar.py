"""Classical Gochar (Transits): Moon-based favourable houses, Vedha, Sade Sati phases, Double Transit (M11)."""
from __future__ import annotations

from typing import Any

from agent.arudha import RASI_NAMES
from agent.ashtakavarga import BAV_TABLES, KAKSHYA_LORDS

# Phaladeepika 26.2 — exact match with Moon rows of BAV_TABLES
FAVOURABLE_FROM_MOON: dict[str, tuple[int, ...]] = {
    "Sun": BAV_TABLES["Sun"]["Moon"],            # (3, 6, 10, 11)
    "Moon": BAV_TABLES["Moon"]["Moon"],          # (1, 3, 6, 7, 10, 11)
    "Mars": BAV_TABLES["Mars"]["Moon"],          # (3, 6, 11)
    "Mercury": BAV_TABLES["Mercury"]["Moon"],    # (2, 4, 6, 8, 10, 11)
    "Jupiter": BAV_TABLES["Jupiter"]["Moon"],    # (2, 5, 7, 9, 11)
    "Venus": BAV_TABLES["Venus"]["Moon"],        # (1, 2, 3, 4, 5, 8, 9, 11, 12)
    "Saturn": BAV_TABLES["Saturn"]["Moon"],      # (3, 6, 11)
    "Rahu": (3, 6, 10, 11),                      # Phaladeepika 26.2: "like the Sun"
    "Ketu": (3, 6, 10, 11),
}

# Phaladeepika 26.3-8: favourable house -> vedha obstruction house (from Moon)
VEDHA_MAP: dict[str, dict[int, int]] = {
    "Sun": {3: 9, 6: 12, 10: 4, 11: 5},
    "Moon": {1: 5, 3: 9, 6: 12, 7: 2, 10: 4, 11: 8},
    "Mars": {3: 12, 6: 9, 11: 5},
    "Mercury": {2: 5, 4: 3, 6: 9, 8: 1, 10: 8, 11: 12},  # 11->12 flagged [VERIFY]
    "Jupiter": {2: 12, 5: 4, 7: 3, 9: 10, 11: 8},
    "Venus": {1: 8, 2: 7, 3: 1, 4: 10, 5: 9, 8: 5, 9: 11, 11: 6, 12: 3},
    "Saturn": {3: 12, 6: 9, 11: 5},
}

# Phaladeepika 26.3-6: mutual non-obstruction pairs
VEDHA_EXEMPT_PAIRS: set[frozenset[str]] = {
    frozenset({"Sun", "Saturn"}),
    frozenset({"Moon", "Mercury"}),
}


def evaluate_gochar_vedha(
    transit_positions: dict[str, float],
    natal_moon_sign: int,
    lagna_rasi_idx: int,
    *,
    bav: dict[str, list[int]] | None = None,
    sav: list[int] | None = None,
) -> dict[str, Any]:
    """Evaluate Moon-based Gochar favourability, Vedha, Sade Sati phases, and Double Transit."""
    # Map each transiting body to its house-from-Moon (1..12)
    h_from_moon: dict[str, int] = {}
    t_signs: dict[str, int] = {}
    for p, deg in transit_positions.items():
        if p == "Lagna":
            continue
        ts = int(deg / 30.0) % 12
        t_signs[p] = ts
        h_from_moon[p] = ((ts - natal_moon_sign) % 12) + 1

    rows: dict[str, dict[str, Any]] = {}
    for p, deg in transit_positions.items():
        if p == "Lagna":
            continue
        ts = t_signs[p]
        hm = h_from_moon[p]
        hl = ((ts - lagna_rasi_idx) % 12) + 1
        fav_list = FAVOURABLE_FROM_MOON.get(p, ())
        is_fav = hm in fav_list

        vedha_house = VEDHA_MAP.get(p, {}).get(hm) if is_fav else None
        obstructed_by: list[str] = []
        if vedha_house is not None:
            for other, other_hm in h_from_moon.items():
                if other == p:
                    continue
                if other_hm != vedha_house:
                    continue
                if frozenset({p, other}) in VEDHA_EXEMPT_PAIRS:
                    continue
                obstructed_by.append(other)

        kak_idx = int((deg % 30.0) / 3.75) % 8
        kak_lord = KAKSHYA_LORDS[kak_idx]
        p_bav = bav[p][ts] if (bav and p in bav) else None
        s_sav = sav[ts] if sav else None

        rows[p] = {
            "planet": p,
            "transit_sign_index": ts,
            "transit_sign": RASI_NAMES[ts],
            "house_from_moon": hm,
            "house_from_lagna": hl,
            "favourable_base": is_fav,
            "vedha_house": vedha_house,
            "vedha_obstructed_by": obstructed_by,
            "vedha_active": bool(obstructed_by),
            "favourable_effective": is_fav and not bool(obstructed_by),
            "bav_bindus": p_bav,
            "sav_bindus": s_sav,
            "kakshya_lord": kak_lord,
        }

    # Sade Sati & Dhaiyya (Saturn from natal Moon)
    sat_hm = h_from_moon.get("Saturn")
    sade_sati_phase = None
    if sat_hm == 12:
        sade_sati_phase = "rising"
    elif sat_hm == 1:
        sade_sati_phase = "peak"
    elif sat_hm == 2:
        sade_sati_phase = "setting"

    dhaiyya = None
    if sat_hm == 4:
        dhaiyya = "ardhashtama_4th"
    elif sat_hm == 8:
        dhaiyya = "ashtama_shani_8th"

    sade_sati = {
        "active": sade_sati_phase is not None,
        "phase": sade_sati_phase,
        "saturn_house_from_moon": sat_hm,
        "dhaiyya": dhaiyya,
        "signs_covered": [
            RASI_NAMES[(natal_moon_sign + offset) % 12] for offset in (-1, 0, 1)
        ],
        "source_note": "Traditional 3-phase scheme (classical basis: Phaladeepika 26.22-23, 26.33)",
    }

    # Double transit (Jupiter + Saturn simultaneously occupying or aspecting a house from Lagna)
    double_transit_houses: list[int] = []
    if "Jupiter" in t_signs and "Saturn" in t_signs:
        j_s, s_s = t_signs["Jupiter"], t_signs["Saturn"]
        j_reach = {(j_s + off) % 12 for off in (0, 4, 6, 8)}   # 1, 5, 7, 9
        s_reach = {(s_s + off) % 12 for off in (0, 2, 6, 9)}   # 1, 3, 7, 10
        shared_signs = sorted(j_reach & s_reach)
        double_transit_houses = sorted(((sg - lagna_rasi_idx) % 12) + 1 for sg in shared_signs)

    return {
        "natal_moon_sign": RASI_NAMES[natal_moon_sign % 12],
        "planets": rows,
        "sade_sati": sade_sati,
        "double_transit": {
            "activated_houses": double_transit_houses,
            "source_note": "No classical source; modern/software convention",
        },
        "citations": ["Phaladeepika 26.2-8, 26.22-23, 26.33", "BPHS 72.30-31"],
    }

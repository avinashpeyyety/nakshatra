"""Classical BPHS Shadbala (6-fold planetary strength) + Ishta/Kashta Phala (M2)."""
from __future__ import annotations

import math
from datetime import datetime
from typing import Any

import swisseph as swe

from agent.toolkit_settings import DEFAULT_SHADBALA_MINIMA_RUPAS

SEVEN_PLANETS = ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn")

# BPHS 27.14: exact descending series of 60/7 steps (sum = 240.00)
NAISARGIKA_BALA: dict[str, float] = {
    "Sun": 60.0,
    "Moon": 51.43,
    "Venus": 42.86,
    "Jupiter": 34.29,
    "Mercury": 25.71,
    "Mars": 17.14,
    "Saturn": 8.57,
}

# BPHS 3.49-50: deep exaltation longitudes (0..360)
EXALTATION_LON: dict[str, float] = {
    "Sun": 10.0,       # 10° Aries
    "Moon": 33.0,      # 3° Taurus
    "Mars": 298.0,     # 28° Capricorn
    "Mercury": 165.0,  # 15° Virgo
    "Jupiter": 95.0,   # 5° Cancer
    "Venus": 357.0,    # 27° Pisces
    "Saturn": 200.0,   # 20° Libra
}

# BPHS 3.51-54: Moolatrikona (sign_idx, start_deg, end_deg)
MOOLATRIKONA: dict[str, tuple[int, float, float]] = {
    "Sun": (4, 0.0, 20.0),       # Leo 0-20
    "Moon": (1, 3.0, 30.0),      # Taurus 3-30
    "Mars": (0, 0.0, 12.0),      # Aries 0-12
    "Mercury": (5, 15.0, 20.0),  # Virgo 15-20
    "Jupiter": (8, 0.0, 10.0),   # Sagittarius 0-10
    "Venus": (6, 0.0, 15.0),     # Libra 0-15
    "Saturn": (10, 0.0, 20.0),   # Aquarius 0-20
}

SIGN_LORD: tuple[str, ...] = (
    "Mars", "Venus", "Mercury", "Moon", "Sun", "Mercury",
    "Venus", "Mars", "Jupiter", "Saturn", "Saturn", "Jupiter",
)

NATURAL_FRIENDS: dict[str, set[str]] = {
    "Sun": {"Moon", "Mars", "Jupiter"},
    "Moon": {"Sun", "Mercury"},
    "Mars": {"Sun", "Moon", "Jupiter"},
    "Mercury": {"Sun", "Venus"},
    "Jupiter": {"Sun", "Moon", "Mars"},
    "Venus": {"Mercury", "Saturn"},
    "Saturn": {"Mercury", "Venus"},
}

NATURAL_ENEMIES: dict[str, set[str]] = {
    "Sun": {"Venus", "Saturn"},
    "Moon": set(),
    "Mars": {"Mercury"},
    "Mercury": {"Moon"},
    "Jupiter": {"Mercury", "Venus"},
    "Venus": {"Sun", "Moon"},
    "Saturn": {"Sun", "Moon", "Mars"},
}

SAPTAVARGAJA_POINTS = {
    "bphs": {
        "moolatrikona": 45.0,
        "own": 30.0,
        "great_friend": 20.0,
        "friend": 15.0,
        "neutral": 10.0,
        "enemy": 4.0,
        "great_enemy": 2.0,
    },
    "halving": {
        "moolatrikona": 45.0,
        "own": 30.0,
        "great_friend": 22.5,
        "friend": 15.0,
        "neutral": 7.5,
        "enemy": 3.75,
        "great_enemy": 1.875,
    },
}

# Weekday lords (Python weekday(): Mon=0..Sun=6)
WEEKDAY_LORDS = ("Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Sun")
CHALDEAN_HORA_ORDER = ("Saturn", "Jupiter", "Mars", "Sun", "Venus", "Mercury", "Moon")

SWE_IDS = {
    "Sun": swe.SUN,
    "Moon": swe.MOON,
    "Mars": swe.MARS,
    "Mercury": swe.MERCURY,
    "Jupiter": swe.JUPITER,
    "Venus": swe.VENUS,
    "Saturn": swe.SATURN,
}

MEAN_DAILY_SPEED = {
    "Mars": 0.524,
    "Mercury": 1.383,
    "Jupiter": 0.083,
    "Venus": 1.200,
    "Saturn": 0.033,
}


def _min_arc(a: float, b: float) -> float:
    d = abs((a - b) % 360.0)
    return 360.0 - d if d > 180.0 else d


def compound_relationship(planet: str, other: str, rasi_signs: dict[str, int]) -> str:
    """BPHS 3.55-58: Panchadha (natural + temporary) relationship."""
    if planet == other:
        return "own"
    nat = (
        1 if other in NATURAL_FRIENDS.get(planet, set())
        else (-1 if other in NATURAL_ENEMIES.get(planet, set()) else 0)
    )
    p_sign = rasi_signs.get(planet, 0)
    o_sign = rasi_signs.get(other, 0)
    rel_house = ((o_sign - p_sign) % 12) + 1
    temp = 1 if rel_house in (2, 3, 4, 10, 11, 12) else -1
    score = nat + temp
    if score >= 2:
        return "great_friend"
    if score == 1:
        return "friend"
    if score == 0:
        return "neutral"
    if score == -1:
        return "enemy"
    return "great_enemy"


def uchcha_bala(planet: str, lon: float) -> float:
    """BPHS 27.1-2: 60 virupas at deep exaltation, 0 at deep debilitation."""
    debil = (EXALTATION_LON[planet] + 180.0) % 360.0
    return _min_arc(lon, debil) / 3.0


def dig_bala(planet: str, lon: float, lagna_lon: float) -> float:
    """BPHS 27.7-8: angular distance from weakest cusp ÷ 3 (0..60 virupas)."""
    # Weakest cusps relative to Lagna: Sun/Mars 4th (+90°), Jup/Mer 7th (+180°), Sat 1st (+0°), Moon/Ven 10th (+270°)
    weak_offset = {
        "Sun": 90.0,
        "Mars": 90.0,
        "Jupiter": 180.0,
        "Mercury": 180.0,
        "Saturn": 0.0,
        "Moon": 270.0,
        "Venus": 270.0,
    }[planet]
    weak_point = (lagna_lon + weak_offset) % 360.0
    return _min_arc(lon, weak_point) / 3.0


def parashari_aspect_virupas(aspecting: str, from_lon: float, to_lon: float) -> float:
    """BPHS ch. 26 piecewise Parashari drishti value (0..60 virupas) + special aspects."""
    d = (to_lon - from_lon) % 360.0
    if d < 30.0:
        val = 0.0
    elif d < 60.0:
        val = (d - 30.0) / 2.0
    elif d < 90.0:
        val = (d - 60.0) + 15.0
    elif d < 120.0:
        val = (120.0 - d) / 2.0 + 30.0
    elif d < 150.0:
        val = 150.0 - d
    elif d < 180.0:
        val = (d - 150.0) * 2.0
    elif d < 300.0:
        val = (300.0 - d) / 2.0
    else:
        val = 0.0

    # Special aspects: Mars (4th: 90-120, 8th: 210-240), Jupiter (5th: 120-150, 9th: 240-270), Saturn (3rd: 60-90, 10th: 270-300)
    if aspecting == "Mars" and (90.0 <= d <= 120.0 or 210.0 <= d <= 240.0):
        val = min(60.0, val + 15.0)
    elif aspecting == "Jupiter" and (120.0 <= d <= 150.0 or 240.0 <= d <= 270.0):
        val = min(60.0, val + 30.0)
    elif aspecting == "Saturn" and (60.0 <= d <= 90.0 or 270.0 <= d <= 300.0):
        val = min(60.0, val + 45.0)
    return max(0.0, min(60.0, val))


def _planet_declinations(jd: float | None) -> dict[str, float]:
    if jd is None:
        return {p: 0.0 for p in SEVEN_PLANETS}
    out: dict[str, float] = {}
    for p, pid in SWE_IDS.items():
        res, _ = swe.calc_ut(jd, pid, swe.FLG_EQUATORIAL)
        out[p] = float(res[1])  # declination in degrees
    return out


def compute_shadbala(
    positions: dict[str, float],
    lagna_rasi_idx: int,
    *,
    speeds: dict[str, float] | None = None,
    vargas: dict[str, dict[str, int]] | None = None,
    jd: float | None = None,
    birth_dt: datetime | None = None,
    minima_rupas: dict[str, float] | None = None,
    saptavargaja_scheme: str = "bphs",
    yuddha_adjustments: dict[str, float] | None = None,
) -> dict[str, dict[str, Any]]:
    """Compute full BPHS Shadbala (6 components + sub-parts + ratio + Ishta/Kashta)."""
    minima = dict(DEFAULT_SHADBALA_MINIMA_RUPAS)
    if minima_rupas:
        minima.update(minima_rupas)
    sapta_table = SAPTAVARGAJA_POINTS.get(saptavargaja_scheme, SAPTAVARGAJA_POINTS["bphs"])
    yuddha_adj = yuddha_adjustments or {}

    lagna_lon = positions.get("Lagna", lagna_rasi_idx * 30.0 + 15.0)
    rasi_signs = {p: int(positions[p] / 30.0) % 12 for p in SEVEN_PLANETS if p in positions}

    # Paksha arc (Moon - Sun)
    sun_lon = positions.get("Sun", 0.0)
    moon_lon = positions.get("Moon", 0.0)
    moon_sun_diff = (moon_lon - sun_lon) % 360.0
    waxing = moon_sun_diff <= 180.0
    paksha_arc = moon_sun_diff if waxing else (360.0 - moon_sun_diff)

    # Local solar time approximation for Nathonnatha / Tribhaga / Hora
    if birth_dt is not None:
        local_hour = birth_dt.hour + birth_dt.minute / 60.0 + birth_dt.second / 3600.0
        wd = birth_dt.weekday()
        year_lord = WEEKDAY_LORDS[(birth_dt.year) % 7]
        month_lord = WEEKDAY_LORDS[(birth_dt.month - 1) % 7]
    else:
        local_hour = 12.0
        wd = 6
        year_lord = "Sun"
        month_lord = "Sun"

    is_day = 6.0 <= local_hour < 18.0
    vara_lord = WEEKDAY_LORDS[wd]
    hours_since_sunrise = (local_hour - 6.0) % 24.0
    vara_chaldean_idx = CHALDEAN_HORA_ORDER.index(vara_lord)
    hora_lord = CHALDEAN_HORA_ORDER[(vara_chaldean_idx + int(hours_since_sunrise)) % 7]

    if is_day:
        third = int((local_hour - 6.0) / 4.0)
        tribhaga_lord = ("Mercury", "Sun", "Saturn")[min(2, max(0, third))]
    else:
        night_hr = (local_hour - 18.0) % 24.0
        third = int(night_hr / 4.0)
        tribhaga_lord = ("Moon", "Venus", "Mars")[min(2, max(0, third))]

    # Distance from noon (0..12h -> 0..60 virupas)
    dist_from_noon = abs(local_hour - 12.0)
    noon_strength = max(0.0, (12.0 - dist_from_noon) / 12.0 * 60.0)
    midnight_strength = 60.0 - noon_strength

    decls = _planet_declinations(jd)

    # Natural benefics for Drik bala (Jupiter, Venus, Mercury, waxing Moon)
    benefic_set = {"Jupiter", "Venus", "Mercury"}
    if waxing:
        benefic_set.add("Moon")

    raw_results: dict[str, dict[str, Any]] = {}
    for planet in SEVEN_PLANETS:
        if planet not in positions:
            continue
        lon = positions[planet]
        sign = rasi_signs[planet]
        deg_in_sign = lon % 30.0
        house = ((sign - lagna_rasi_idx) % 12) + 1

        # 1. STHANA BALA (5 sub-parts)
        ub = uchcha_bala(planet, lon)

        # 1b. Saptavargaja bala
        sv = 0.0
        varga_keys = ("d1", "d2", "d3", "d7", "d9", "d12", "d30")
        for vk in varga_keys:
            if vk == "d1":
                v_sign = sign
            else:
                v_sign = (vargas or {}).get(f"{vk}_signs", {}).get(planet, sign)
            mt_sign, mt_lo, mt_hi = MOOLATRIKONA[planet]
            if vk == "d1" and v_sign == mt_sign and mt_lo <= deg_in_sign < mt_hi:
                sv += sapta_table["moolatrikona"]
            else:
                lord = SIGN_LORD[v_sign]
                rel = compound_relationship(planet, lord, rasi_signs)
                sv += sapta_table[rel]

        # 1c. Ojhayugma bala (15 Rasi + 15 Navamsa)
        d9_sign = (vargas or {}).get("d9_signs", {}).get(planet, sign)
        prefers_even = planet in ("Moon", "Venus")
        # 1-based sign index: Aries=1 (odd), Taurus=2 (even)... so sign%2==1 is even sign
        ojha = (15.0 if ((sign % 2 == 1) == prefers_even) else 0.0) + (
            15.0 if ((d9_sign % 2 == 1) == prefers_even) else 0.0
        )

        # 1d. Kendradi bala (BPHS 27.5: 60/30/15)
        if house in (1, 4, 7, 10):
            kendradi = 60.0
        elif house in (2, 5, 8, 11):
            kendradi = 30.0
        else:
            kendradi = 15.0

        # 1e. Drekkana bala (BPHS 27.6)
        drek_part = int(deg_in_sign / 10.0)
        drekkana = 15.0 if (
            (planet in ("Sun", "Mars", "Jupiter") and drek_part == 0)
            or (planet in ("Mercury", "Saturn") and drek_part == 1)
            or (planet in ("Moon", "Venus") and drek_part == 2)
        ) else 0.0

        sthana = ub + sv + ojha + kendradi + drekkana

        # 2. DIG BALA (BPHS 27.7-8)
        db = dig_bala(planet, lon, lagna_lon)

        # 3. KALA BALA (6 sub-parts)
        if planet == "Mercury":
            nathonnatha = 60.0
        elif planet in ("Sun", "Jupiter", "Venus"):
            nathonnatha = noon_strength
        else:
            nathonnatha = midnight_strength

        if planet in benefic_set:
            paksha = paksha_arc / 3.0
        else:
            paksha = 60.0 - (paksha_arc / 3.0)
        if planet == "Moon":
            paksha *= 2.0  # BPHS 27.11: Moon's Paksha bala is doubled (0..120)

        tribhaga = 60.0 if (planet == "Jupiter" or planet == tribhaga_lord) else 0.0

        abda = 15.0 if planet == year_lord else 0.0
        masa = 30.0 if planet == month_lord else 0.0
        vara = 45.0 if planet == vara_lord else 0.0
        hora = 60.0 if planet == hora_lord else 0.0
        amvh = abda + masa + vara + hora

        decl = decls.get(planet, 0.0)
        if planet == "Mercury":
            ayana = 60.0
        elif planet in ("Sun", "Mars", "Jupiter", "Venus"):
            ayana = max(0.0, min(60.0, (23.45 + decl) / 46.90 * 60.0))
        else:
            ayana = max(0.0, min(60.0, (23.45 - decl) / 46.90 * 60.0))
        if planet == "Sun":
            ayana *= 2.0  # BPHS 27.17: Sun's Ayana bala is doubled

        yuddha = float(yuddha_adj.get(planet, 0.0))
        kala = max(0.0, nathonnatha + paksha + tribhaga + amvh + ayana + yuddha)

        # 4. CHESHTA BALA (BPHS 27.18, 27.21-25)
        if planet == "Sun":
            cheshta = ayana
        elif planet == "Moon":
            cheshta = paksha
        else:
            sp = (speeds or {}).get(planet, MEAN_DAILY_SPEED.get(planet, 0.5))
            mean_sp = MEAN_DAILY_SPEED[planet]
            if sp < -0.02:
                cheshta = 60.0  # vakra (retrograde)
            elif abs(sp) <= 0.02:
                cheshta = 15.0  # vikala (stationary)
            else:
                ratio_sp = sp / mean_sp
                if ratio_sp < 0.5:
                    cheshta = 15.0  # manda
                elif ratio_sp < 0.85:
                    cheshta = 30.0  # mandatara / sama
                elif ratio_sp <= 1.15:
                    cheshta = 30.0  # sama
                elif ratio_sp <= 1.5:
                    cheshta = 45.0  # chara
                else:
                    cheshta = 30.0  # atichara

        # 5. NAISARGIKA BALA (BPHS 27.14)
        naisargika = NAISARGIKA_BALA[planet]

        # 6. DRIK BALA (BPHS 27.19 & ch. 26)
        ben_asp = 0.0
        mal_asp = 0.0
        for other in SEVEN_PLANETS:
            if other == planet or other not in positions:
                continue
            av = parashari_aspect_virupas(other, positions[other], lon)
            if other in benefic_set:
                ben_asp += av
            else:
                mal_asp += av
        drik = (ben_asp - mal_asp) / 4.0

        total_virupa = sthana + db + kala + cheshta + naisargika + drik
        total_rupa = round(total_virupa / 60.0, 2)
        min_r = float(minima[planet])
        ratio = round(total_rupa / min_r, 3) if min_r > 0 else 0.0

        # BPHS ch. 28: Ishta & Kashta Phala (inputs clamped 0..60)
        cb_capped = max(0.0, min(60.0, cheshta))
        ub_capped = max(0.0, min(60.0, ub))
        ishta = round(math.sqrt(ub_capped * cb_capped), 2)
        kashta = round(math.sqrt((60.0 - ub_capped) * (60.0 - cb_capped)), 2)

        raw_results[planet] = {
            "sthana": round(sthana, 2),
            "dig": round(db, 2),
            "kala": round(kala, 2),
            "cheshta": round(cheshta, 2),
            "naisargika": naisargika,
            "drik": round(drik, 2),
            "sub_components": {
                "sthana": {
                    "uchcha": round(ub, 2),
                    "saptavargaja": round(sv, 2),
                    "ojhayugma": round(ojha, 2),
                    "kendradi": round(kendradi, 2),
                    "drekkana": round(drekkana, 2),
                },
                "kala": {
                    "nathonnatha": round(nathonnatha, 2),
                    "paksha": round(paksha, 2),
                    "tribhaga": round(tribhaga, 2),
                    "abda_masa_vara_hora": round(amvh, 2),
                    "ayana": round(ayana, 2),
                    "yuddha": round(yuddha, 2),
                },
            },
            "total_virupa": round(total_virupa, 2),
            "total_rupa": total_rupa,
            "minimum_rupas": min_r,
            "ratio": ratio,
            "is_strong": ratio >= 1.0,
            "ishta": ishta,
            "kashta": kashta,
        }

    # Rank planets 1 (strongest by ratio) .. 7
    ranked = sorted(raw_results.keys(), key=lambda p: raw_results[p]["ratio"], reverse=True)
    for idx, p in enumerate(ranked, start=1):
        raw_results[p]["rank"] = idx

    return raw_results

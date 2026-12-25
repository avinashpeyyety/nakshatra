"""Backend Panchang (with root-found end times) & Ashtakoota 36-point Guna Milan (M10)."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

import swisseph as swe

from agent.shadbala import NATURAL_ENEMIES, NATURAL_FRIENDS, SIGN_LORD
from agent.toolkit_settings import STANDARD_DISCLAIMER

TITHI_BASE_NAMES = (
    "Pratipada", "Dwitiya", "Tritiya", "Chaturthi", "Panchami",
    "Shashthi", "Saptami", "Ashtami", "Navami", "Dashami",
    "Ekadashi", "Dwadashi", "Trayodashi", "Chaturdashi",
)
TITHI_GROUPS = ("Nanda", "Bhadra", "Jaya", "Rikta", "Purna")

NAKSHATRA_NAMES = (
    "Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra",
    "Punarvasu", "Pushya", "Ashlesha", "Magha", "Purva Phalguni", "Uttara Phalguni",
    "Hasta", "Chitra", "Swati", "Vishakha", "Anuradha", "Jyeshtha",
    "Mula", "Purva Ashadha", "Uttara Ashadha", "Shravana", "Dhanishta", "Shatabhisha",
    "Purva Bhadrapada", "Uttara Bhadrapada", "Revati",
)
VIM_LORDS = ("Ketu", "Venus", "Sun", "Moon", "Mars", "Rahu", "Jupiter", "Saturn", "Mercury")

YOGA_NAMES = (
    "Vishkambha", "Priti", "Ayushman", "Saubhagya", "Shobhana", "Atiganda", "Sukarma",
    "Dhriti", "Shula", "Ganda", "Vriddhi", "Dhruva", "Vyaghata", "Harshana", "Vajra",
    "Siddhi", "Vyatipata", "Variyana", "Parigha", "Shiva", "Siddha", "Sadhya", "Shubha",
    "Shukla", "Brahma", "Indra", "Vaidhriti",
)

MOVABLE_KARANAS = ("Bava", "Balava", "Kaulava", "Taitila", "Gara", "Vanija", "Vishti")
LUNAR_MONTHS = (
    "Chaitra", "Vaishakha", "Jyeshtha", "Ashadha", "Shravana", "Bhadrapada",
    "Ashwin", "Kartika", "Margashirsha", "Pausha", "Magha", "Phalguna",
)
VARA_NAMES = (
    ("Monday", "Moon"), ("Tuesday", "Mars"), ("Wednesday", "Mercury"),
    ("Thursday", "Jupiter"), ("Friday", "Venus"), ("Saturday", "Saturn"), ("Sunday", "Sun"),
)


def _jd_to_iso(jd: float) -> str:
    y, m, d, h = swe.revjul(jd)
    sec_total = int(round(h * 3600.0))
    hh, rem = divmod(sec_total, 3600)
    mm, ss = divmod(rem, 60)
    if hh >= 24:
        hh = 23
        mm = 59
        ss = 59
    return datetime(y, m, d, hh, mm, ss, tzinfo=timezone.utc).isoformat()


def _sun_moon(jd: float, ayanamsa_mode: int | None) -> tuple[float, float]:
    if ayanamsa_mode is not None:
        swe.set_sid_mode(ayanamsa_mode)
        flags = swe.FLG_SIDEREAL
    else:
        flags = 0
    sun = swe.calc_ut(jd, swe.SUN, flags)[0][0] % 360.0
    moon = swe.calc_ut(jd, swe.MOON, flags)[0][0] % 360.0
    return sun, moon


def _find_boundary_jd(jd0: float, fn, step_deg: float, max_days: float = 1.6) -> float:
    """Bisect forward from jd0 to find when fn(jd) crosses the next multiple of step_deg."""
    v0 = fn(jd0) % 360.0
    idx0 = int(v0 / step_deg)
    lo = jd0
    hi = jd0 + max_days
    # Bracket forward in 1-hour steps
    probe = jd0 + 1.0 / 24.0
    while probe <= jd0 + max_days:
        if int((fn(probe) % 360.0) / step_deg) != idx0:
            hi = probe
            break
        lo = probe
        probe += 1.0 / 24.0
    for _ in range(28):
        mid = 0.5 * (lo + hi)
        if int((fn(mid) % 360.0) / step_deg) == idx0:
            lo = mid
        else:
            hi = mid
    return hi


def karana_name_from_index(karana_num: int) -> str:
    """Map 1..60 karana number to one of the 11 classical karana names."""
    if karana_num == 1:
        return "Kimstughna"
    if karana_num == 58:
        return "Shakuni"
    if karana_num == 59:
        return "Chatushpada"
    if karana_num == 60:
        return "Naga"
    return MOVABLE_KARANAS[(karana_num - 2) % 7]


def compute_panchang(
    jd: float,
    lat: float,
    lon: float,
    *,
    ayanamsa_mode: int | None = swe.SIDM_LAHIRI,
) -> dict[str, Any]:
    """Compute 5-limb Panchang with root-found UTC end times + Amanta/Purnimanta months."""
    sun, moon = _sun_moon(jd, ayanamsa_mode)
    diff = (moon - sun) % 360.0
    total = (sun + moon) % 360.0

    # Tithi (1..30)
    tithi_idx = int(diff / 12.0) + 1
    paksha = "Shukla" if tithi_idx <= 15 else "Krishna"
    half_idx = tithi_idx if tithi_idx <= 15 else (tithi_idx - 15)
    if tithi_idx == 15:
        tithi_name = "Purnima"
    elif tithi_idx == 30:
        tithi_name = "Amavasya"
    else:
        tithi_name = TITHI_BASE_NAMES[half_idx - 1]
    tithi_group = TITHI_GROUPS[(half_idx - 1) % 5]
    tithi_end_jd = _find_boundary_jd(
        jd, lambda t: (_sun_moon(t, ayanamsa_mode)[1] - _sun_moon(t, ayanamsa_mode)[0]) % 360.0, 12.0
    )

    # Nakshatra (1..27) + Pada (1..4)
    nak_span = 360.0 / 27.0
    nak_idx0 = int(moon / nak_span) % 27
    pada = int((moon % nak_span) / (nak_span / 4.0)) + 1
    nak_end_jd = _find_boundary_jd(jd, lambda t: _sun_moon(t, ayanamsa_mode)[1], nak_span)

    # Yoga (1..27)
    yoga_idx = int(total / nak_span) + 1
    yoga_end_jd = _find_boundary_jd(
        jd, lambda t: (_sun_moon(t, ayanamsa_mode)[0] + _sun_moon(t, ayanamsa_mode)[1]) % 360.0, nak_span
    )

    # Karana (1..60 -> 11 names)
    karana_num = int(diff / 6.0) + 1
    k_name = karana_name_from_index(karana_num)

    # Sunrise & Vara
    sunrise_iso = None
    sunset_iso = None
    try:
        res_sr = swe.rise_trans(jd - 0.5, swe.SUN, swe.CALC_RISE | swe.BIT_DISC_CENTER, (lon, lat, 0.0))
        sr_jd = res_sr[1][0]
        sunrise_iso = _jd_to_iso(sr_jd)
        res_ss = swe.rise_trans(sr_jd, swe.SUN, swe.CALC_SET | swe.BIT_DISC_CENTER, (lon, lat, 0.0))
        sunset_iso = _jd_to_iso(res_ss[1][0])
    except Exception:
        sr_jd = jd

    y, m, d, h = swe.revjul(jd)
    dt_utc = datetime(y, m, d, int(h), tzinfo=timezone.utc)
    wd = dt_utc.weekday()
    if sunrise_iso and jd < sr_jd:
        wd = (wd - 1) % 7
    vara_name, vara_lord = VARA_NAMES[wd]

    # Lunar month (Amanta & Purnimanta)
    sun_sign = int(sun / 30.0) % 12
    amanta_month = LUNAR_MONTHS[sun_sign]
    purnimanta_month = LUNAR_MONTHS[(sun_sign + 1) % 12] if paksha == "Krishna" else amanta_month

    return {
        "tithi": {
            "index": tithi_idx,
            "name": tithi_name,
            "paksha": paksha,
            "group": tithi_group,
            "end_time_utc": _jd_to_iso(tithi_end_jd),
        },
        "vara": {"index": wd + 1, "name": vara_name, "lord": vara_lord},
        "nakshatra": {
            "index": nak_idx0 + 1,
            "name": NAKSHATRA_NAMES[nak_idx0],
            "pada": pada,
            "lord": VIM_LORDS[nak_idx0 % 9],
            "end_time_utc": _jd_to_iso(nak_end_jd),
        },
        "yoga": {
            "index": yoga_idx,
            "name": YOGA_NAMES[(yoga_idx - 1) % 27],
            "end_time_utc": _jd_to_iso(yoga_end_jd),
        },
        "karana": {
            "index": karana_num,
            "name": k_name,
            "is_vishti_bhadra": k_name == "Vishti",
        },
        "sunrise_utc": sunrise_iso,
        "sunset_utc": sunset_iso,
        "lunar_month": {
            "amanta": amanta_month,
            "purnimanta": purnimanta_month,
        },
        "citations": ["Surya Siddhanta ch. 8, 11", "Brihat Samhita ch. 98-100", "Muhurta Chintamani ch. 1-2"],
    }


# --- Ashtakoota (36-point Guna Milan, Muhurta Chintamani ch. 6) ---

# Nadi zigzag: 0=Adi, 1=Madhya, 2=Antya (Muhurta Chintamani 6.34)
NADI_MAP = (
    0, 1, 2, 2, 1, 0, 0, 1, 2,
    2, 1, 0, 0, 1, 2, 2, 1, 0,
    0, 1, 2, 2, 1, 0, 0, 1, 2,
)
NADI_NAMES = ("Adi (Vata)", "Madhya (Pitta)", "Antya (Kapha)")

# Gana per nakshatra: 0=Deva, 1=Manushya, 2=Rakshasa (Muhurta Chintamani 6.29)
GANA_MAP = (
    0, 1, 2, 1, 0, 1, 0, 0, 2,
    2, 1, 1, 0, 2, 0, 2, 0, 2,
    2, 1, 1, 0, 2, 2, 1, 1, 0,
)

# Varna by sign (0..11): 3=Brahmin(water), 2=Kshatriya(fire), 1=Vaishya(earth), 0=Shudra(air)
VARNA_BY_SIGN = (2, 1, 0, 3, 2, 1, 0, 3, 2, 1, 0, 3)

# Yoni animal index (0..13) per nakshatra
YONI_MAP = (
    0, 1, 2, 3, 3, 4, 5, 2, 5,
    6, 6, 7, 8, 9, 8, 9, 10, 10,
    4, 11, 12, 11, 13, 0, 13, 7, 1,
)
YONI_ENEMIES = {(0, 8), (1, 13), (2, 11), (3, 12), (4, 10), (5, 6), (7, 9)}


def compute_ashtakoota(moon_lon_a: float, moon_lon_b: float) -> dict[str, Any]:
    """Muhurta Chintamani 6.21/6.34/6.36 36-point Ashtakoota compatibility scoring."""
    nak_span = 360.0 / 27.0
    s_a, s_b = int((moon_lon_a % 360.0) / 30.0) % 12, int((moon_lon_b % 360.0) / 30.0) % 12
    n_a, n_b = int((moon_lon_a % 360.0) / nak_span) % 27, int((moon_lon_b % 360.0) / nak_span) % 27

    # 1. Varna (max 1)
    varna = 1.0 if VARNA_BY_SIGN[s_b] >= VARNA_BY_SIGN[s_a] else 0.0

    # 2. Vashya (max 2)
    vashya = 2.0 if s_a == s_b else (1.0 if (s_a % 4 == s_b % 4) else 0.5)

    # 3. Tara (max 3)
    t_ab = ((n_b - n_a) % 27) % 9 + 1
    t_ba = ((n_a - n_b) % 27) % 9 + 1
    bad_tara = {3, 5, 7}
    tara = (1.5 if t_ab not in bad_tara else 0.0) + (1.5 if t_ba not in bad_tara else 0.0)

    # 4. Yoni (max 4)
    ya, yb = YONI_MAP[n_a], YONI_MAP[n_b]
    if ya == yb:
        yoni = 4.0
    elif (ya, yb) in YONI_ENEMIES or (yb, ya) in YONI_ENEMIES:
        yoni = 0.0
    else:
        yoni = 2.0

    # 5. Graha Maitri (max 5)
    la, lb = SIGN_LORD[s_a], SIGN_LORD[s_b]
    if la == lb:
        maitri = 5.0
    else:
        ab_f = lb in NATURAL_FRIENDS[la]
        ba_f = la in NATURAL_FRIENDS[lb]
        ab_e = lb in NATURAL_ENEMIES[la]
        ba_e = la in NATURAL_ENEMIES[lb]
        if ab_f and ba_f:
            maitri = 5.0
        elif (ab_f and not ba_e) or (ba_f and not ab_e):
            maitri = 4.0
        elif not ab_e and not ba_e:
            maitri = 3.0
        elif ab_e and ba_e:
            maitri = 0.0
        else:
            maitri = 0.5

    # 6. Gana (max 6)
    ga, gb = GANA_MAP[n_a], GANA_MAP[n_b]
    gana_matrix = ((6.0, 5.0, 1.0), (6.0, 6.0, 0.0), (0.0, 0.0, 6.0))
    gana = gana_matrix[ga][gb]

    # 7. Bhakoot (max 7) — 2/12, 5/9, 6/8 are 0; 1/1, 3/11, 4/10, 7/7 are 7
    dist = ((s_b - s_a) % 12) + 1
    bhakoot = 0.0 if dist in (2, 5, 6, 8, 9, 12) else 7.0

    # 8. Nadi (max 8) + Muhurta Chintamani 6.36 exception
    na, nb = NADI_MAP[n_a], NADI_MAP[n_b]
    nadi_dosha = na == nb
    nadi_exception = None
    if nadi_dosha:
        if (s_a == s_b and n_a != n_b) or (n_a == n_b and s_a != s_b):
            nadi_dosha = False
            nadi_exception = "Muhurta Chintamani 6.36 (same sign/diff nakshatra or same nakshatra/diff sign)"
    nadi = 0.0 if nadi_dosha else 8.0

    kootas = {
        "varna": {"score": varna, "max": 1},
        "vashya": {"score": vashya, "max": 2},
        "tara": {"score": tara, "max": 3},
        "yoni": {"score": yoni, "max": 4},
        "graha_maitri": {"score": maitri, "max": 5},
        "gana": {"score": gana, "max": 6},
        "bhakoot": {"score": bhakoot, "max": 7},
        "nadi": {"score": nadi, "max": 8, "nadi_a": NADI_NAMES[na], "nadi_b": NADI_NAMES[nb]},
    }
    total = round(sum(k["score"] for k in kootas.values()), 2)
    return {
        "kootas": kootas,
        "total": total,
        "max_total": 36,
        "nadi_dosha": nadi_dosha,
        "nadi_exception": nadi_exception,
        "citations": ["Muhurta Chintamani 6.21, 6.29, 6.34, 6.36"],
        "disclaimer": (
            STANDARD_DISCLAIMER
            + " Compatibility scoring is an interpretive framework and never a verdict on a relationship."
        ),
    }

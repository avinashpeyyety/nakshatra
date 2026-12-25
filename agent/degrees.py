"""Consequential degree indicators: deep exaltation/debilitation, Rasi Sandhi,
Gandanta, Pushkara Navamsa, Pushkara Bhaga, and Bhava Madhya Nakshatra/Pada (P2).
"""
from __future__ import annotations

import math
from typing import Any

from agent.calculator import (
    NAKSHATRA_DATA,
    NAKSHATRA_SPAN,
    RASI_NAMES,
    get_navamsa_sign,
)
from agent.house_systems import compute_equal_bhava_cusps, compute_sripati_cusps

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

CLASSICAL_GRAHAS: tuple[str, ...] = (
    "Sun",
    "Moon",
    "Mars",
    "Mercury",
    "Jupiter",
    "Venus",
    "Saturn",
)

ALL_GRAHAS: tuple[str, ...] = CLASSICAL_GRAHAS + ("Rahu", "Ketu")

NATURAL_MALEFICS: frozenset[str] = frozenset({"Sun", "Mars", "Saturn", "Rahu", "Ketu"})
NATURAL_BENEFICS: frozenset[str] = frozenset({"Jupiter", "Venus"})

# Deep exaltation points (sign_index 0..11, degree_in_sign) for the 7 classical grahas.
# Deep debilitation is always exactly 180° opposite.
DEEP_EXALTATION_POINTS: dict[str, tuple[int, float]] = {
    "Sun": (0, 10.0),      # 10° Aries / 10° Libra
    "Moon": (1, 3.0),      # 3° Taurus / 3° Scorpio
    "Mars": (9, 28.0),     # 28° Capricorn / 28° Cancer
    "Mercury": (5, 15.0),  # 15° Virgo / 15° Pisces
    "Jupiter": (3, 5.0),   # 5° Cancer / 5° Capricorn
    "Venus": (11, 27.0),   # 27° Pisces / 27° Virgo
    "Saturn": (6, 20.0),   # 20° Libra / 20° Aries
}

# Classical traditions differ on Rahu/Ketu exaltation/debilitation signs and degrees.
# We expose a documented default and explicit alternates rather than asserting a
# single classical certainty.
DEFAULT_NODE_TRADITION = "taurus_scorpio"

NODE_TRADITIONS: dict[str, dict[str, Any]] = {
    "taurus_scorpio": {
        "Rahu": {"exalt": (1, 20.0), "debil": (7, 20.0)},  # 20° Taurus / 20° Scorpio
        "Ketu": {"exalt": (7, 20.0), "debil": (1, 20.0)},  # 20° Scorpio / 20° Taurus
        "note": (
            "Node tradition 'taurus_scorpio' (common BPHS/Parashara convention: "
            "Rahu exalted in Taurus, Ketu in Scorpio, 20° deep point); "
            "classical texts differ on nodal exaltation signs and exact degrees."
        ),
    },
    "gemini_sagittarius": {
        "Rahu": {"exalt": (2, 15.0), "debil": (8, 15.0)},  # 15° Gemini / 15° Sagittarius
        "Ketu": {"exalt": (8, 15.0), "debil": (2, 15.0)},  # 15° Sagittarius / 15° Gemini
        "note": (
            "Node tradition 'gemini_sagittarius' (alternate tradition e.g. Uttara Kalamrita / "
            "Phaladeepika: Rahu exalted in Gemini, Ketu in Sagittarius, 15° midpoint); "
            "classical texts differ on nodal exaltation signs and exact degrees."
        ),
    },
    "none": {
        "Rahu": None,
        "Ketu": None,
        "note": (
            "Node tradition 'none': no deep exaltation/debilitation degree assigned to "
            "Rahu/Ketu (strictly restricts deep points to the 7 classical grahas)."
        ),
    },
}

# Gandanta water-fire junctions: 3°20′ (1 navamsa pada) on each side of the junction.
GANDANTA_HALF_SPAN: float = 10.0 / 3.0  # 3°20′

GANDANTA_JUNCTIONS: tuple[dict[str, Any], ...] = (
    {
        "name": "Cancer-Leo",
        "junction_lon": 120.0,
        "water_sign": "Cancer",
        "fire_sign": "Leo",
        "nakshatra_pair": "Ashlesha-Magha",
    },
    {
        "name": "Scorpio-Sagittarius",
        "junction_lon": 240.0,
        "water_sign": "Scorpio",
        "fire_sign": "Sagittarius",
        "nakshatra_pair": "Jyeshtha-Mula",
    },
    {
        "name": "Pisces-Aries",
        "junction_lon": 0.0,
        "water_sign": "Pisces",
        "fire_sign": "Aries",
        "nakshatra_pair": "Revati-Ashwini",
    },
)

# Element names by sign_index % 4
ELEMENT_BY_MOD4: dict[int, str] = {
    0: "fire",
    1: "earth",
    2: "air",
    3: "water",
}

# Pushkara Navamsa: 24 classical segments (2 per sign), each 3°20′ (10/3°) wide.
# Indexed by 0-based navamsa number within the sign (0..8), with half-open [start, end)
# boundary convention.
NAVAMSA_SPAN: float = 30.0 / 9.0  # 3°20′

PUSHKARA_NAVAMSA_INDICES: dict[str, tuple[int, int]] = {
    "fire": (6, 8),   # 20:00-23:20 and 26:40-30:00
    "earth": (2, 4),  # 6:40-10:00 and 13:20-16:40
    "air": (5, 7),    # 16:40-20:00 and 23:20-26:40
    "water": (0, 2),  # 0:00-3:20 and 6:40-10:00
}

# Pushkara Bhaga degree-in-sign for each of the 12 signs (Aries=0 .. Pisces=11).
PUSHKARA_BHAGA_DEG: tuple[float, ...] = (
    21.0,  # Aries
    14.0,  # Taurus
    18.0,  # Gemini
    8.0,   # Cancer
    19.0,  # Leo
    9.0,   # Virgo
    24.0,  # Libra
    11.0,  # Scorpio
    23.0,  # Sagittarius
    14.0,  # Capricorn
    19.0,  # Aquarius
    9.0,   # Pisces
)

_EPS: float = 1e-9


# ---------------------------------------------------------------------------
# Internal geometry helpers
# ---------------------------------------------------------------------------

def _norm_lon(lon: float) -> float:
    """Normalize a longitude into [0.0, 360.0)."""
    val = float(lon) % 360.0
    if abs(val - 360.0) < 1e-12:
        return 0.0
    return val


def _sign_and_deg(lon: float) -> tuple[int, str, float]:
    """Return (sign_index 0..11, sign_name, degree_in_sign [0, 30))."""
    x = _norm_lon(lon)
    sign_idx = int(x // 30.0) % 12
    deg_in_sign = x - sign_idx * 30.0
    return sign_idx, RASI_NAMES[sign_idx], deg_in_sign


def _signed_arc(lon: float, target: float) -> float:
    """Shortest signed angular separation (lon - target) in (-180.0, 180.0]."""
    diff = (_norm_lon(lon) - _norm_lon(target)) % 360.0
    if diff > 180.0:
        diff -= 360.0
    return diff


def _nakshatra_pada_info(lon: float) -> dict[str, Any]:
    """Return nakshatra index (1-27), name, lord, pada (1-4), and navamsa sign."""
    x = _norm_lon(lon)
    nak_idx = int(x / NAKSHATRA_SPAN) % 27
    num, name, lord = NAKSHATRA_DATA[nak_idx]
    pos_in_nak = x - nak_idx * NAKSHATRA_SPAN
    pada_span = NAKSHATRA_SPAN / 4.0  # 3°20′
    pada = int(math.floor(pos_in_nak / pada_span)) + 1
    pada = min(4, max(1, pada))
    nav_sign_idx = get_navamsa_sign(x)
    return {
        "nakshatra_num": num,
        "nakshatra": name,
        "pada": pada,
        "nakshatra_lord": lord,
        "navamsa_sign": RASI_NAMES[nav_sign_idx],
    }


# ---------------------------------------------------------------------------
# 1. Deep exaltation / debilitation & natural malefic focus
# ---------------------------------------------------------------------------

def get_malefic_focus(
    body: str,
    *,
    moon_waning: bool = False,
    moon_combust: bool = False,
    mercury_with_malefics: bool = False,
) -> dict[str, Any]:
    """Return natural malefic focus marker for a body (focus marker, not a prediction)."""
    if body in NATURAL_MALEFICS:
        return {
            "is_malefic_focus": True,
            "reason": "natural_malefic",
            "note": "Focus marker (natural malefic); not a prediction.",
        }
    if body == "Moon":
        if moon_waning and moon_combust:
            return {
                "is_malefic_focus": True,
                "reason": "moon_waning_and_combust",
                "note": "Focus marker (waning and combust Moon); not a prediction.",
            }
        if moon_waning:
            return {
                "is_malefic_focus": True,
                "reason": "moon_waning",
                "note": "Focus marker (waning Moon); not a prediction.",
            }
        if moon_combust:
            return {
                "is_malefic_focus": True,
                "reason": "moon_combust",
                "note": "Focus marker (combust Moon); not a prediction.",
            }
        return {
            "is_malefic_focus": False,
            "reason": "natural_benefic",
            "note": "Waxing, uncombust Moon is not flagged as a malefic focus.",
        }
    if body == "Mercury":
        if mercury_with_malefics:
            return {
                "is_malefic_focus": True,
                "reason": "mercury_associated_with_malefics",
                "note": "Focus marker (Mercury associated with malefics); not a prediction.",
            }
        return {
            "is_malefic_focus": False,
            "reason": "natural_benefic",
            "note": "Mercury without malefic association is not flagged as a malefic focus.",
        }
    if body in NATURAL_BENEFICS:
        return {
            "is_malefic_focus": False,
            "reason": "natural_benefic",
            "note": "Natural benefic; not flagged as a malefic focus.",
        }
    return {
        "is_malefic_focus": False,
        "reason": "not_applicable",
        "note": "Non-graha point; malefic focus flag not applicable.",
    }


def evaluate_deep_dignity(
    body: str,
    lon: float,
    *,
    orb_deg: float = 1.0,
    node_tradition: str = DEFAULT_NODE_TRADITION,
) -> dict[str, Any]:
    """Evaluate proximity to deep exaltation and deep debilitation points."""
    if node_tradition not in NODE_TRADITIONS:
        raise ValueError(
            f"Unknown node_tradition {node_tradition!r}; "
            f"expected one of {sorted(NODE_TRADITIONS)}."
        )

    x = _norm_lon(lon)
    orb = float(orb_deg)

    tradition: str | None = None
    tradition_note: str | None = None

    if body in DEEP_EXALTATION_POINTS:
        ex_sign_idx, ex_deg = DEEP_EXALTATION_POINTS[body]
        ex_lon = ex_sign_idx * 30.0 + ex_deg
        deb_lon = (ex_lon + 180.0) % 360.0
    elif body in ("Rahu", "Ketu"):
        tradition = node_tradition
        trad_cfg = NODE_TRADITIONS[node_tradition]
        tradition_note = trad_cfg["note"]
        node_pts = trad_cfg[body]
        if node_pts is None:
            return {
                "body": body,
                "longitude": round(x, 6),
                "orb_deg": round(orb, 4),
                "applicable": False,
                "exaltation": None,
                "debilitation": None,
                "in_deep_exaltation": False,
                "in_deep_debilitation": False,
                "tradition": tradition,
                "tradition_note": tradition_note,
            }
        ex_sign_idx, ex_deg = node_pts["exalt"]
        deb_sign_idx, deb_deg = node_pts["debil"]
        ex_lon = ex_sign_idx * 30.0 + ex_deg
        deb_lon = deb_sign_idx * 30.0 + deb_deg
    else:
        return {
            "body": body,
            "longitude": round(x, 6),
            "orb_deg": round(orb, 4),
            "applicable": False,
            "exaltation": None,
            "debilitation": None,
            "in_deep_exaltation": False,
            "in_deep_debilitation": False,
            "tradition": None,
            "tradition_note": None,
        }

    _, ex_sign, ex_deg_in = _sign_and_deg(ex_lon)
    _, deb_sign, deb_deg_in = _sign_and_deg(deb_lon)

    ex_signed = _signed_arc(x, ex_lon)
    ex_abs = abs(ex_signed)
    in_ex = ex_abs <= orb + _EPS

    deb_signed = _signed_arc(x, deb_lon)
    deb_abs = abs(deb_signed)
    in_deb = deb_abs <= orb + _EPS

    return {
        "body": body,
        "longitude": round(x, 6),
        "orb_deg": round(orb, 4),
        "applicable": True,
        "exaltation": {
            "deep_point_lon": round(ex_lon, 6),
            "sign": ex_sign,
            "degree_in_sign": round(ex_deg_in, 4),
            "signed_sep_deg": round(ex_signed, 4),
            "abs_sep_deg": round(ex_abs, 4),
            "within_orb": in_ex,
        },
        "debilitation": {
            "deep_point_lon": round(deb_lon, 6),
            "sign": deb_sign,
            "degree_in_sign": round(deb_deg_in, 4),
            "signed_sep_deg": round(deb_signed, 4),
            "abs_sep_deg": round(deb_abs, 4),
            "within_orb": in_deb,
        },
        "in_deep_exaltation": in_ex,
        "in_deep_debilitation": in_deb,
        "tradition": tradition,
        "tradition_note": tradition_note,
    }


# ---------------------------------------------------------------------------
# 2. Rasi Sandhi
# ---------------------------------------------------------------------------

def check_rasi_sandhi(lon: float, *, orb_deg: float = 1.0) -> dict[str, Any]:
    """Check whether a longitude is within orb_deg (default 1°) of a sign boundary.

    Boundary inclusivity: degree-in-sign in [0, orb_deg] or [30 - orb_deg, 30].
    """
    x = _norm_lon(lon)
    _, sign_name, deg_in = _sign_and_deg(x)
    orb = float(orb_deg)

    in_start = deg_in <= orb + _EPS
    in_end = deg_in >= (30.0 - orb) - _EPS
    is_sandhi = in_start or in_end
    dist_to_boundary = min(deg_in, 30.0 - deg_in)
    side = "entry" if deg_in <= 15.0 else "exit"

    return {
        "is_rasi_sandhi": is_sandhi,
        "longitude": round(x, 6),
        "sign": sign_name,
        "degree_in_sign": round(deg_in, 4),
        "distance_to_boundary_deg": round(dist_to_boundary, 4),
        "boundary_side": side if is_sandhi else None,
        "orb_deg": round(orb, 4),
    }


# ---------------------------------------------------------------------------
# 3. Gandanta
# ---------------------------------------------------------------------------

def check_gandanta(lon: float) -> dict[str, Any]:
    """Check whether a longitude falls in any of the 3 water-fire Gandanta zones.

    Inclusive boundaries:
    - Cancer 26°40′ through Leo 3°20′
    - Scorpio 26°40′ through Sagittarius 3°20′
    - Pisces 26°40′ through Aries 3°20′
    """
    x = _norm_lon(lon)
    _, sign_name, deg_in = _sign_and_deg(x)

    for junc in GANDANTA_JUNCTIONS:
        signed = _signed_arc(x, junc["junction_lon"])
        dist = abs(signed)
        if dist <= GANDANTA_HALF_SPAN + _EPS:
            side = "water" if signed < 0.0 else "fire"
            return {
                "is_gandanta": True,
                "longitude": round(x, 6),
                "sign": sign_name,
                "degree_in_sign": round(deg_in, 4),
                "junction": junc["name"],
                "junction_lon": junc["junction_lon"],
                "nakshatra_pair": junc["nakshatra_pair"],
                "side": side,
                "signed_sep_deg": round(signed, 4),
                "distance_from_junction_deg": round(dist, 4),
            }

    return {
        "is_gandanta": False,
        "longitude": round(x, 6),
        "sign": sign_name,
        "degree_in_sign": round(deg_in, 4),
        "junction": None,
        "junction_lon": None,
        "nakshatra_pair": None,
        "side": None,
        "signed_sep_deg": None,
        "distance_from_junction_deg": None,
    }


# ---------------------------------------------------------------------------
# 4. Pushkara Navamsa
# ---------------------------------------------------------------------------

def check_pushkara_navamsa(lon: float) -> dict[str, Any]:
    """Check whether a longitude lies in one of the 24 classical Pushkara Navamsas.

    Boundary convention: half-open [start, end) for each 3°20′ navamsa segment.
    """
    x = _norm_lon(lon)
    sign_idx, sign_name, deg_in = _sign_and_deg(x)
    element = ELEMENT_BY_MOD4[sign_idx % 4]

    # Half-open [start, end) assignment with tiny tolerance for exact rational edges.
    nav_idx = int((deg_in + 1e-12) // NAVAMSA_SPAN)
    nav_idx = min(8, max(0, nav_idx))

    is_pushkara = nav_idx in PUSHKARA_NAVAMSA_INDICES[element]
    seg_start = nav_idx * NAVAMSA_SPAN
    seg_end = (nav_idx + 1) * NAVAMSA_SPAN
    nav_sign = RASI_NAMES[get_navamsa_sign(x)]

    return {
        "is_pushkara_navamsa": is_pushkara,
        "longitude": round(x, 6),
        "sign": sign_name,
        "degree_in_sign": round(deg_in, 4),
        "element": element,
        "navamsa_index": nav_idx,
        "navamsa_sign": nav_sign,
        "segment_start_deg": round(seg_start, 4),
        "segment_end_deg": round(seg_end, 4),
        "boundary_convention": "[start, end)",
    }


# ---------------------------------------------------------------------------
# 5. Pushkara Bhaga
# ---------------------------------------------------------------------------

def check_pushkara_bhaga(lon: float, *, orb_deg: float = 1.0) -> dict[str, Any]:
    """Check proximity to the sign's Pushkara Bhaga degree (default orb +/- 1°)."""
    x = _norm_lon(lon)
    sign_idx, sign_name, deg_in = _sign_and_deg(x)
    orb = float(orb_deg)

    pb_deg = PUSHKARA_BHAGA_DEG[sign_idx]
    pb_lon = sign_idx * 30.0 + pb_deg
    signed = _signed_arc(x, pb_lon)
    dist = abs(signed)
    is_pb = dist <= orb + _EPS

    return {
        "is_pushkara_bhaga": is_pb,
        "longitude": round(x, 6),
        "sign": sign_name,
        "degree_in_sign": round(deg_in, 4),
        "pushkara_bhaga_deg_in_sign": pb_deg,
        "pushkara_bhaga_lon": round(pb_lon, 6),
        "signed_sep_deg": round(signed, 4),
        "abs_sep_deg": round(dist, 4),
        "orb_deg": round(orb, 4),
    }


# ---------------------------------------------------------------------------
# 6. Bhava Madhya Nakshatra & Pada (Sripati & Equal)
# ---------------------------------------------------------------------------

def _format_sandhi_point(lon: float) -> dict[str, Any]:
    x = _norm_lon(lon)
    _, sign_name, deg_in = _sign_and_deg(x)
    return {
        "longitude": round(x, 6),
        "sign": sign_name,
        "degree_in_sign": round(deg_in, 4),
    }


def _bhava_madhyas_from_cusps(cusps: dict[str, Any]) -> dict[str, Any]:
    madhyas: list[float] = cusps["madhyas"]
    sandhis: list[float] = cusps["sandhis"]
    houses: list[dict[str, Any]] = []

    for i in range(12):
        lon = _norm_lon(madhyas[i])
        _, sign_name, deg_in = _sign_and_deg(lon)
        nak_info = _nakshatra_pada_info(lon)
        start_sandhi = _format_sandhi_point(sandhis[i])
        end_sandhi = _format_sandhi_point(sandhis[(i + 1) % 12])

        houses.append({
            "house": i + 1,
            "longitude": round(lon, 6),
            "sign": sign_name,
            "degree_in_sign": round(deg_in, 4),
            "nakshatra": nak_info["nakshatra"],
            "pada": nak_info["pada"],
            "nakshatra_lord": nak_info["nakshatra_lord"],
            "navamsa_sign": nak_info["navamsa_sign"],
            "start_sandhi": start_sandhi,
            "end_sandhi": end_sandhi,
        })

    return {
        "system": cusps["system"],
        "houses": houses,
    }


def compute_bhava_madhya_nakshatras(
    asc_sid: float,
    mc_sid: float | None = None,
    *,
    system: str = "sripati",
) -> dict[str, Any]:
    """Compute Bhava Madhya nakshatra, pada, lord, navamsa, and sandhis for 12 houses.

    Delegates cusp calculation to agent.house_systems.compute_sripati_cusps or
    compute_equal_bhava_cusps.
    """
    sys_key = system.lower().strip()
    if sys_key == "sripati":
        if mc_sid is None:
            raise ValueError("mc_sid is required when system='sripati'.")
        cusps = compute_sripati_cusps(asc_sid, mc_sid)
    elif sys_key in ("equal", "equal_bhava"):
        cusps = compute_equal_bhava_cusps(asc_sid)
    else:
        raise ValueError(f"Unsupported house system {system!r}; expected 'sripati' or 'equal_bhava'.")
    return _bhava_madhyas_from_cusps(cusps)


def compute_all_bhava_madhya_nakshatras(
    asc_sid: float,
    mc_sid: float,
) -> dict[str, Any]:
    """Compute Bhava Madhya nakshatra/pada tables for both Sripati and Equal Bhava."""
    return {
        "sripati": compute_bhava_madhya_nakshatras(asc_sid, mc_sid, system="sripati"),
        "equal_bhava": compute_bhava_madhya_nakshatras(asc_sid, system="equal_bhava"),
    }


# ---------------------------------------------------------------------------
# 7. Aggregator
# ---------------------------------------------------------------------------

def analyze_consequential_degrees(
    positions: dict[str, float],
    *,
    ascendant_lon: float | None = None,
    mc_lon: float | None = None,
    exaltation_orb_deg: float = 1.0,
    rasi_sandhi_orb_deg: float = 1.0,
    pushkara_bhaga_orb_deg: float = 1.0,
    node_tradition: str = DEFAULT_NODE_TRADITION,
    moon_waning: bool = False,
    moon_combust: bool = False,
    mercury_with_malefics: bool = False,
) -> dict[str, Any]:
    """Aggregate all P2 consequential degree indicators for grahas and Ascendant."""
    if node_tradition not in NODE_TRADITIONS:
        raise ValueError(
            f"Unknown node_tradition {node_tradition!r}; "
            f"expected one of {sorted(NODE_TRADITIONS)}."
        )

    work_positions: dict[str, float] = dict(positions)
    asc_value: float | None = ascendant_lon
    if asc_value is not None:
        work_positions["Ascendant"] = float(asc_value)
    elif "Ascendant" in work_positions:
        asc_value = float(work_positions["Ascendant"])
    elif "Lagna" in work_positions:
        asc_value = float(work_positions["Lagna"])

    bodies: dict[str, dict[str, Any]] = {}
    summary: dict[str, list[str]] = {
        "deep_exaltation": [],
        "deep_debilitation": [],
        "rasi_sandhi": [],
        "gandanta": [],
        "pushkara_navamsa": [],
        "pushkara_bhaga": [],
        "malefic_focus": [],
    }

    for body, raw_lon in work_positions.items():
        lon = _norm_lon(raw_lon)
        _, sign_name, deg_in = _sign_and_deg(lon)

        deep_dignity = evaluate_deep_dignity(
            body,
            lon,
            orb_deg=exaltation_orb_deg,
            node_tradition=node_tradition,
        )
        malefic_focus = get_malefic_focus(
            body,
            moon_waning=moon_waning,
            moon_combust=moon_combust,
            mercury_with_malefics=mercury_with_malefics,
        )
        rasi_sandhi = check_rasi_sandhi(lon, orb_deg=rasi_sandhi_orb_deg)
        gandanta = check_gandanta(lon)
        pushkara_navamsa = check_pushkara_navamsa(lon)
        pushkara_bhaga = check_pushkara_bhaga(lon, orb_deg=pushkara_bhaga_orb_deg)

        bodies[body] = {
            "longitude": round(lon, 6),
            "sign": sign_name,
            "degree_in_sign": round(deg_in, 4),
            "deep_dignity": deep_dignity,
            "malefic_focus": malefic_focus,
            "rasi_sandhi": rasi_sandhi,
            "gandanta": gandanta,
            "pushkara_navamsa": pushkara_navamsa,
            "pushkara_bhaga": pushkara_bhaga,
        }

        if deep_dignity["in_deep_exaltation"]:
            summary["deep_exaltation"].append(body)
        if deep_dignity["in_deep_debilitation"]:
            summary["deep_debilitation"].append(body)
        if rasi_sandhi["is_rasi_sandhi"]:
            summary["rasi_sandhi"].append(body)
        if gandanta["is_gandanta"]:
            summary["gandanta"].append(body)
        if pushkara_navamsa["is_pushkara_navamsa"]:
            summary["pushkara_navamsa"].append(body)
        if pushkara_bhaga["is_pushkara_bhaga"]:
            summary["pushkara_bhaga"].append(body)
        if malefic_focus["is_malefic_focus"]:
            summary["malefic_focus"].append(body)

    bhava_madhya: dict[str, Any] | None = None
    if asc_value is not None:
        bhava_madhya = {
            "equal_bhava": compute_bhava_madhya_nakshatras(asc_value, system="equal_bhava"),
        }
        if mc_lon is not None:
            bhava_madhya["sripati"] = compute_bhava_madhya_nakshatras(
                asc_value, mc_lon, system="sripati"
            )

    return {
        "bodies": bodies,
        "summary": summary,
        "bhava_madhya": bhava_madhya,
        "settings": {
            "exaltation_orb_deg": round(float(exaltation_orb_deg), 4),
            "rasi_sandhi_orb_deg": round(float(rasi_sandhi_orb_deg), 4),
            "pushkara_bhaga_orb_deg": round(float(pushkara_bhaga_orb_deg), 4),
            "node_tradition": node_tradition,
            "moon_waning": bool(moon_waning),
            "moon_combust": bool(moon_combust),
            "mercury_with_malefics": bool(mercury_with_malefics),
        },
    }

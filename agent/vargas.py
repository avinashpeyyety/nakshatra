"""BPHS Shodashavarga (16 Divisional Charts), Vimshopaka Bala & Vargottama (M4)."""
from __future__ import annotations

from typing import Any

from agent.shadbala import EXALTATION_LON, SEVEN_PLANETS, SIGN_LORD, compound_relationship

EPS = 1e-9

# Exact 16 BPHS Shodashavarga (BPHS 6.3-4; D5, D6, D8, D11 explicitly NOT in the 16)
SHODASHAVARGA_ORDER: tuple[str, ...] = (
    "D1", "D2", "D3", "D4", "D7", "D9", "D10", "D12",
    "D16", "D20", "D24", "D27", "D30", "D40", "D45", "D60",
)

SHODASHAVARGA_META: dict[str, dict[str, Any]] = {
    "D1":  {"name": "Rasi",          "divisions": 1,  "purpose": "Body, overall life",                "time_sensitive": False},
    "D2":  {"name": "Hora",          "divisions": 2,  "purpose": "Wealth",                            "time_sensitive": False},
    "D3":  {"name": "Drekkana",      "divisions": 3,  "purpose": "Siblings, courage, effort",         "time_sensitive": False},
    "D4":  {"name": "Chaturthamsa",  "divisions": 4,  "purpose": "Fortune (property/residence)",      "time_sensitive": False},
    "D7":  {"name": "Saptamsa",      "divisions": 7,  "purpose": "Children, progeny",                 "time_sensitive": False},
    "D9":  {"name": "Navamsa",       "divisions": 9,  "purpose": "Spouse, dharma, inner strength",    "time_sensitive": False},
    "D10": {"name": "Dasamsa",       "divisions": 10, "purpose": "Career, public life",               "time_sensitive": False},
    "D12": {"name": "Dwadasamsa",    "divisions": 12, "purpose": "Parents, ancestry",                 "time_sensitive": False},
    "D16": {"name": "Shodasamsa",    "divisions": 16, "purpose": "Vehicles, comforts, happiness",     "time_sensitive": False},
    "D20": {"name": "Vimsamsa",      "divisions": 20, "purpose": "Spiritual practice, worship",       "time_sensitive": False},
    "D24": {"name": "Chaturvimsamsa","divisions": 24, "purpose": "Education, learning (Siddhamsa)",   "time_sensitive": False},
    "D27": {"name": "Bhamsa",        "divisions": 27, "purpose": "Strength (Nakshatramsa)",           "time_sensitive": False},
    "D30": {"name": "Trimsamsa",     "divisions": 30, "purpose": "Vulnerabilities, troubles",         "time_sensitive": False},
    "D40": {"name": "Khavedamsa",    "divisions": 40, "purpose": "Auspicious & inauspicious results", "time_sensitive": True},
    "D45": {"name": "Akshavedamsa",  "divisions": 45, "purpose": "All matters (character)",           "time_sensitive": True},
    "D60": {"name": "Shashtiamsa",   "divisions": 60, "purpose": "All matters (high time sensitivity)","time_sensitive": True},
}

# BPHS 7.18-24: Vimshopaka weights (every scheme sums to exactly 20.0)
VIMSHOPAKA_WEIGHTS: dict[str, dict[str, float]] = {
    "shadvarga": {
        "D1": 6.0, "D2": 2.0, "D3": 4.0, "D9": 5.0, "D12": 2.0, "D30": 1.0,
    },
    "saptavarga": {
        "D1": 5.0, "D2": 2.0, "D3": 3.0, "D7": 2.5, "D9": 4.5, "D12": 2.0, "D30": 1.0,
    },
    "dashavarga": {
        "D1": 3.0, "D2": 1.5, "D3": 1.5, "D7": 1.5, "D9": 1.5,
        "D10": 1.5, "D12": 1.5, "D16": 1.5, "D30": 1.5, "D60": 5.0,
    },
    "shodashavarga": {
        "D1": 3.5, "D2": 1.0, "D3": 1.0, "D4": 0.5, "D7": 0.5, "D9": 3.0,
        "D10": 0.5, "D12": 0.5, "D16": 2.0, "D20": 0.5, "D24": 0.5, "D27": 0.5,
        "D30": 1.0, "D40": 0.5, "D45": 0.5, "D60": 4.0,
    },
}

# BPHS 7.11, 7.24-25 dignity points out of 20
VIMSHOPAKA_DIGNITY_POINTS: dict[str, float] = {
    "exalted": 20.0,
    "own": 20.0,
    "great_friend": 18.0,
    "friend": 15.0,
    "neutral": 10.0,
    "enemy": 7.0,
    "great_enemy": 5.0,
}

EXALT_SIGN_IDX = {p: int(lon // 30) % 12 for p, lon in EXALTATION_LON.items()}


def varga_sign(varga_key: str, sidereal_deg: float) -> int:
    """Compute sign index (0..11) for any of the 16 BPHS Shodashavarga divisions."""
    lon = sidereal_deg % 360.0
    s = int((lon + EPS) // 30.0) % 12
    d = (lon % 30.0)
    odd = (s % 2 == 0)  # Aries=0 is 1st (odd) sign
    modality = s % 3    # 0=movable, 1=fixed, 2=dual
    element = s % 4     # 0=fire, 1=earth, 2=air, 3=water

    if varga_key == "D1":
        return s
    if varga_key == "D2":
        half = 0 if d < 15.0 - EPS else 1
        return (4 if half == 0 else 3) if odd else (3 if half == 0 else 4)
    if varga_key == "D3":
        part = min(2, int((d + EPS) / 10.0))
        return (s + part * 4) % 12
    if varga_key == "D4":
        part = min(3, int((d + EPS) / 7.5))
        return (s + part * 3) % 12
    if varga_key == "D7":
        part = min(6, int((d + EPS) / (30.0 / 7.0)))
        start = s if odd else (s + 6) % 12
        return (start + part) % 12
    if varga_key == "D9":
        return int((lon + EPS) / (30.0 / 9.0)) % 12
    if varga_key == "D10":
        part = min(9, int((d + EPS) / 3.0))
        start = s if odd else (s + 8) % 12
        return (start + part) % 12
    if varga_key == "D12":
        part = min(11, int((d + EPS) / 2.5))
        return (s + part) % 12
    if varga_key == "D16":
        part = min(15, int((d + EPS) / (30.0 / 16.0)))
        start = (0, 4, 8)[modality]
        return (start + part) % 12
    if varga_key == "D20":
        part = min(19, int((d + EPS) / 1.5))
        start = (0, 8, 4)[modality]
        return (start + part) % 12
    if varga_key == "D24":
        part = min(23, int((d + EPS) / 1.25))
        start = 4 if odd else 3
        return (start + part) % 12
    if varga_key == "D27":
        part = min(26, int((d + EPS) / (30.0 / 27.0)))
        start = (0, 3, 6, 9)[element]
        return (start + part) % 12
    if varga_key == "D30":
        # BPHS 6.27-28: odd (5,5,8,7,5) -> Aries, Aqu, Sag, Gem, Lib;
        # even (5,7,8,5,5) -> Tau, Vir, Pis, Cap, Sco
        if odd:
            if d < 5.0 - EPS:
                return 0
            if d < 10.0 - EPS:
                return 10
            if d < 18.0 - EPS:
                return 8
            if d < 25.0 - EPS:
                return 2
            return 6
        else:
            if d < 5.0 - EPS:
                return 1
            if d < 12.0 - EPS:
                return 5
            if d < 20.0 - EPS:
                return 11
            if d < 25.0 - EPS:
                return 9
            return 7
    if varga_key == "D40":
        part = min(39, int((d + EPS) / 0.75))
        start = 0 if odd else 6
        return (start + part) % 12
    if varga_key == "D45":
        part = min(44, int((d + EPS) / (30.0 / 45.0)))
        start = (0, 4, 8)[modality]
        return (start + part) % 12
    if varga_key == "D60":
        part = min(59, int((d + EPS) / 0.5))
        return (s + part) % 12
    raise ValueError(f"Unsupported Shodashavarga key: {varga_key}")


def compute_all_shodashavarga(positions: dict[str, float]) -> dict[str, dict[str, Any]]:
    """Compute all 16 BPHS Shodashavarga charts with metadata & ascendant-indexed signs."""
    out: dict[str, dict[str, Any]] = {}
    for vk in SHODASHAVARGA_ORDER:
        signs = {body: varga_sign(vk, deg) for body, deg in positions.items()}
        out[vk] = {
            **SHODASHAVARGA_META[vk],
            "ascendant_sign": signs.get("Lagna", 0),
            "signs": signs,
        }
    return out


def compute_vargottama(vargas: dict[str, dict[str, Any]]) -> list[str]:
    """Bodies occupying the exact same sign in D1 and D9."""
    d1 = vargas["D1"]["signs"]
    d9 = vargas["D9"]["signs"]
    return [body for body in d1 if body in d9 and d1[body] == d9[body]]


def _vimshopaka_band(score: float) -> str:
    if score >= 15.0:
        return "full"
    if score >= 10.0:
        return "medium"
    if score >= 5.0:
        return "small"
    return "none"


def compute_vimshopaka(
    positions: dict[str, float],
    vargas: dict[str, dict[str, Any]],
) -> dict[str, dict[str, Any]]:
    """BPHS 7.9-27: 20-point Vimshopaka Bala across all 4 classical varga groupings."""
    rasi_signs = {p: vargas["D1"]["signs"][p] for p in SEVEN_PLANETS if p in vargas["D1"]["signs"]}
    out: dict[str, dict[str, Any]] = {}
    for planet in SEVEN_PLANETS:
        if planet not in positions:
            continue
        schemes: dict[str, dict[str, Any]] = {}
        for scheme_name, weights in VIMSHOPAKA_WEIGHTS.items():
            total = 0.0
            for vk, w in weights.items():
                vs = vargas[vk]["signs"][planet]
                if vs == EXALT_SIGN_IDX[planet]:
                    pts = VIMSHOPAKA_DIGNITY_POINTS["exalted"]
                else:
                    lord = SIGN_LORD[vs]
                    rel = compound_relationship(planet, lord, rasi_signs)
                    pts = VIMSHOPAKA_DIGNITY_POINTS[rel]
                total += w * pts / 20.0
            total = round(total, 2)
            schemes[scheme_name] = {
                "score": total,
                "max": 20.0,
                "band": _vimshopaka_band(total),
            }
        out[planet] = schemes
    return out

"""Structured Yogas (Raja, Dhana, Pancha Mahapurusha, Gaja Kesari, Vipareeta, Neecha Bhanga) (M12)."""
from __future__ import annotations

from typing import Any

from agent.shadbala import EXALTATION_LON, SEVEN_PLANETS, SIGN_LORD

EXALT_SIGN = {p: int(lon // 30) % 12 for p, lon in EXALTATION_LON.items()}
DEBIL_SIGN = {p: (s + 6) % 12 for p, s in EXALT_SIGN.items()}
OWN_SIGNS: dict[str, set[int]] = {
    "Sun": {4}, "Moon": {3}, "Mars": {0, 7}, "Mercury": {2, 5},
    "Jupiter": {8, 11}, "Venus": {1, 6}, "Saturn": {9, 10},
}

MAHAPURUSHA_NAMES = {
    "Mars": ("ruchaka", "Ruchaka Yoga"),
    "Mercury": ("bhadra", "Bhadra Yoga"),
    "Jupiter": ("hamsa", "Hamsa Yoga"),
    "Venus": ("malavya", "Malavya Yoga"),
    "Saturn": ("sasa", "Sasa Yoga"),
}


def _parashari_aspects(planet: str, sign_idx: int) -> set[int]:
    offsets = {6}  # 7th house
    if planet == "Mars":
        offsets |= {3, 7}
    elif planet == "Jupiter":
        offsets |= {4, 8}
    elif planet == "Saturn":
        offsets |= {2, 9}
    return {(sign_idx + off) % 12 for off in offsets}


def _sambandha(p1: str, p2: str, p_signs: dict[str, int]) -> str | None:
    if p1 == p2 or p1 not in p_signs or p2 not in p_signs:
        return None
    s1, s2 = p_signs[p1], p_signs[p2]
    if s1 == s2:
        return "conjunction"
    if s2 in _parashari_aspects(p1, s1) and s1 in _parashari_aspects(p2, s2):
        return "mutual_aspect"
    if s1 in OWN_SIGNS.get(p2, set()) and s2 in OWN_SIGNS.get(p1, set()):
        return "parivartana"
    return None


def _strength_grade(
    planets: list[str],
    p_signs: dict[str, int],
    combust: dict[str, bool] | None = None,
    shadbala: dict[str, dict[str, Any]] | None = None,
) -> str:
    score = 0
    for p in planets:
        s = p_signs.get(p)
        if s == EXALT_SIGN.get(p) or s in OWN_SIGNS.get(p, set()):
            score += 2
        elif s == DEBIL_SIGN.get(p):
            score -= 2
        if combust and combust.get(p):
            score -= 2
        if shadbala and p in shadbala:
            if shadbala[p].get("ratio", 1.0) >= 1.0:
                score += 1
            else:
                score -= 1
    if score >= 2:
        return "strong"
    if score >= 0:
        return "moderate"
    return "weak"


def evaluate_structured_yogas(
    positions: dict[str, float],
    lagna_rasi_idx: int,
    *,
    combust: dict[str, bool] | None = None,
    retrograde: dict[str, bool] | None = None,
    vargottama: list[str] | None = None,
    shadbala: dict[str, dict[str, Any]] | None = None,
    neecha_bhanga_conditions: set[int] | None = None,
) -> list[dict[str, Any]]:
    """Detect structured YogaResult records per Section 4 & Appendix A."""
    p_signs = {p: int(positions[p] / 30.0) % 12 for p in SEVEN_PLANETS if p in positions}
    p_houses = {p: ((s - lagna_rasi_idx) % 12) + 1 for p, s in p_signs.items()}
    house_lords = {h: SIGN_LORD[(lagna_rasi_idx + h - 1) % 12] for h in range(1, 13)}
    moon_sign = p_signs.get("Moon")
    nb_enabled = neecha_bhanga_conditions if neecha_bhanga_conditions is not None else {1, 2, 3, 4, 5, 6, 7}

    yogas: list[dict[str, Any]] = []
    seen_ids: set[str] = set()

    def add_yoga(y: dict[str, Any]) -> None:
        if y["id"] not in seen_ids:
            seen_ids.add(y["id"])
            yogas.append(y)

    # 1. Pancha Mahapurusha (BPHS 75.1; Phaladeepika 6.1-2)
    for planet, (yid, yname) in MAHAPURUSHA_NAMES.items():
        if planet not in p_signs:
            continue
        s = p_signs[planet]
        h = p_houses[planet]
        if (s == EXALT_SIGN[planet] or s in OWN_SIGNS[planet]) and h in (1, 4, 7, 10):
            add_yoga({
                "id": yid,
                "name": yname,
                "category": "Pancha Mahapurusha",
                "planets": [planet],
                "houses": [h],
                "strength": _strength_grade([planet], p_signs, combust, shadbala),
                "cancelled": None,
                "source_note": "BPHS 75.1; Phaladeepika 6.1-2 (classical)",
            })

    # 2. Gaja Kesari (Phaladeepika 6.14; BPHS 36.3-4)
    if "Jupiter" in p_signs and moon_sign is not None:
        j_from_moon = ((p_signs["Jupiter"] - moon_sign) % 12) + 1
        if j_from_moon in (1, 4, 7, 10):
            add_yoga({
                "id": "gaja_kesari",
                "name": "Gaja Kesari Yoga",
                "category": "Chandra / Fame",
                "planets": ["Moon", "Jupiter"],
                "houses": sorted({p_houses["Moon"], p_houses["Jupiter"]}),
                "strength": _strength_grade(["Moon", "Jupiter"], p_signs, combust, shadbala),
                "cancelled": None,
                "source_note": "Phaladeepika 6.14; BPHS 36.3-4 (classical)",
            })

    # 3. Dharma-Karmadhipati & Kendra-Trikona Raja Yogas (BPHS 34.11, 39.35-38)
    l9, l10 = house_lords[9], house_lords[10]
    rel_9_10 = _sambandha(l9, l10, p_signs)
    if rel_9_10:
        add_yoga({
            "id": "dharma_karmadhipati",
            "name": "Dharma-Karmadhipati Raja Yoga",
            "category": "Raja Yoga",
            "planets": [l9, l10],
            "houses": sorted({p_houses[l9], p_houses[l10]}),
            "relation": rel_9_10,
            "strength": _strength_grade([l9, l10], p_signs, combust, shadbala),
            "cancelled": None,
            "source_note": "BPHS 34.11, 39.36 (classical rule)",
        })

    kendra_lords = {house_lords[h] for h in (1, 4, 7, 10)}
    trikona_lords = {house_lords[h] for h in (1, 5, 9)}
    for kl in sorted(kendra_lords):
        for tl in sorted(trikona_lords):
            if kl == tl:
                continue
            rel = _sambandha(kl, tl, p_signs)
            if rel:
                pair = sorted([kl, tl])
                add_yoga({
                    "id": f"raja_{pair[0].lower()}_{pair[1].lower()}",
                    "name": f"Kendra-Trikona Raja Yoga ({pair[0]}-{pair[1]})",
                    "category": "Raja Yoga",
                    "planets": pair,
                    "houses": sorted({p_houses[pair[0]], p_houses[pair[1]]}),
                    "relation": rel,
                    "strength": _strength_grade(pair, p_signs, combust, shadbala),
                    "cancelled": None,
                    "source_note": "BPHS 34.11, 39.35-38 (classical)",
                })

    # 4. Dhana Yoga (lords of 2, 11 with 1, 5, 9)
    primary_wealth = {house_lords[2], house_lords[11]}
    support_wealth = {house_lords[1], house_lords[5], house_lords[9], house_lords[2], house_lords[11]}
    for w1 in sorted(primary_wealth):
        for w2 in sorted(support_wealth):
            if w1 >= w2:
                continue
            rel = _sambandha(w1, w2, p_signs)
            if rel:
                add_yoga({
                    "id": f"dhana_{w1.lower()}_{w2.lower()}",
                    "name": f"Dhana Yoga ({w1}-{w2})",
                    "category": "Dhana Yoga",
                    "planets": [w1, w2],
                    "houses": sorted({p_houses[w1], p_houses[w2]}),
                    "relation": rel,
                    "strength": _strength_grade([w1, w2], p_signs, combust, shadbala),
                    "cancelled": None,
                    "source_note": "BPHS ch. 41 (wealth combinations; modern 1/2/5/9/11 summary)",
                })

    # 5. Vipareeta Raja Yoga: 6th, 8th, 12th lords in dusthanas (6, 8, 12) ONLY
    dusthanas = {6, 8, 12}
    for dh, yid, yname in ((6, "vipareeta_harsha", "Harsha Vipareeta Raja Yoga"),
                           (8, "vipareeta_sarala", "Sarala Vipareeta Raja Yoga"),
                           (12, "vipareeta_vimala", "Vimala Vipareeta Raja Yoga")):
        lord = house_lords[dh]
        if lord in p_houses and p_houses[lord] in dusthanas:
            add_yoga({
                "id": yid,
                "name": yname,
                "category": "Vipareeta Raja Yoga",
                "planets": [lord],
                "houses": [p_houses[lord]],
                "strength": _strength_grade([lord], p_signs, combust, shadbala),
                "cancelled": None,
                "source_note": "Phaladeepika 6.57; BPHS 39.20",
            })

    # 6. Neecha Bhanga (conditions 1-8 individually switchable)
    for planet, s in p_signs.items():
        if s != DEBIL_SIGN[planet]:
            continue
        dispositor = SIGN_LORD[s]
        exalt_lord = SIGN_LORD[EXALT_SIGN[planet]]
        matched: list[int] = []

        def _in_kendra_lagna_or_moon(p: str) -> bool:
            if p not in p_signs:
                return False
            if p_houses[p] in (1, 4, 7, 10):
                return True
            if moon_sign is not None and (((p_signs[p] - moon_sign) % 12) + 1) in (1, 4, 7, 10):
                return True
            return False

        if 1 in nb_enabled and _in_kendra_lagna_or_moon(dispositor):
            matched.append(1)
        if 2 in nb_enabled and _in_kendra_lagna_or_moon(exalt_lord):
            matched.append(2)
        if 3 in nb_enabled and dispositor in p_signs and s in _parashari_aspects(dispositor, p_signs[dispositor]):
            matched.append(3)
        if 4 in nb_enabled and exalt_lord in p_signs and (
            p_signs[exalt_lord] == s or s in _parashari_aspects(exalt_lord, p_signs[exalt_lord])
        ):
            matched.append(4)
        if 5 in nb_enabled and dispositor in p_signs and exalt_lord in p_signs:
            rel_de = ((p_signs[exalt_lord] - p_signs[dispositor]) % 12) + 1
            if rel_de in (1, 4, 7, 10) or _sambandha(dispositor, exalt_lord, p_signs) == "parivartana":
                matched.append(5)
        if 6 in nb_enabled:
            if any(op != planet and EXALT_SIGN[op] == s and p_signs.get(op) == s for op in SEVEN_PLANETS):
                matched.append(6)
        if 7 in nb_enabled and vargottama and planet in vargottama:
            matched.append(7)
        if 8 in nb_enabled and retrograde and retrograde.get(planet):
            matched.append(8)

        if matched:
            is_nbry = p_houses[planet] in (1, 4, 5, 7, 9, 10)
            add_yoga({
                "id": f"neecha_bhanga_{planet.lower()}",
                "name": f"Neecha Bhanga{' Raja Yoga (potential)' if is_nbry else ''} ({planet})",
                "category": "Neecha Bhanga",
                "planets": [planet],
                "houses": [p_houses[planet]],
                "conditions_matched": matched,
                "strength": "strong" if (1 in matched and 2 in matched) else "moderate",
                "cancelled": None,
                "source_note": "Phaladeepika 7.26-30 (conditions 1-2 classical; 3-8 configurable)",
            })

    return yogas

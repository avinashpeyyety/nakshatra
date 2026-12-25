# Nakshatra — features

Local-first Vedic birth chart app. Two public installers:

| Edition | Contents |
|---------|----------|
| **Lite** | Wheel, Dasha, Yogas, Gochara, Ashtakavarga, Shadbala, saved charts — **no LLM** |
| **Advisor** | Lite + local **Ornith 9B** full-chart report and Q&A (via Ollama) |

See [ADVISOR.md](ADVISOR.md) for Advisor setup.

## Decision consulting (not shipped)

Not available. No installer and no hosted service. A later local suite is planned for decision-model consulting. Lite and Advisor are the only public downloads. The training tree stays off this repository.

## Quick reference

| Tab / area | Purpose |
|------------|---------|
| **Wheel** | Birth chart + interactive nakshatra wheel |
| **Dasha** | Vimshottari and Jaimini period timelines |
| **Yogas** | Classical yoga detection and notes |
| **Gochara** | Transits and alerts for the active chart |
| **Report** (Advisor) | Auto narrative over vargas, shadbala, dashas, ashtakavarga |
| **Ask** (Advisor) | Follow-up questions grounded in calculator digest |

## Wheel & Calculation Conventions

- Swiss Ephemeris (`pyswisseph`) sidereal longitudes: default **Lahiri (Chitrapaksha)**; **Raman**, Krishnamurti, and Tropical selectable
- Lunar nodes: **Mean nodes** default (`Rahu`/`Ketu` exactly 180° apart), **True nodes** toggleable
- House systems: **Whole-sign** default with **Sripati Bhava Chalit** and **Equal Bhava** overlays + shift reporting
- Nakshatra wheel: lagna at top, planets by longitude
- Retrograde, stationary, Surya Siddhanta combustion (including retrograde Mercury 12° / Venus 8°), and **Graha Yuddha** (≤ 1° among the 5 true planets)
- **Arudha Padas (A1–A12)** including Arudha Lagna (AL) and Upapada Lagna (UL) with both BPHS 29.4–5 exceptions
- **Karakas:** 7-karaka (default) and 8-karaka (Rahu `30° − deg`) Chara Karaka modes + **Karakamsa**
- Offline place lookup (bundled city catalog)
- Multiple named charts, stored on disk
- Every output records its exact settings, conventions, citations, `[VERIFY]` flags, and standard non-advisory disclaimer

## Strength & Divisional Charts

- **Shadbala (BPHS ch. 27–28):** Classical Naisargika values (`60, 51.43, 42.86, 34.29, 25.71, 17.14, 8.57`), 5 Sthana sub-parts, Dig bala, full Kala sub-parts, Cheshta, Drik, minimum rupa ratios (`6.5 / 6 / 5 / 7 / 6.5 / 5.5 / 5`), and Ishta/Kashta Phala
- **Ashtakavarga (BPHS ch. 66–69, 72; Phaladeepika 24.38):** BAV (`48/49/39/54/56/52/39`) & SAV (`337`), Trikona & Ekadhipatya shodhana, Shodhya Pinda, Prosperity rule, configurable Vittya/Teertha sums, and Kakshya lords
- **Shodashavarga (16 BPHS Vargas):** D1, D2, D3, D4, D7, D9, D10, D12, D16, D20, D24, D27, D30, D40, D45, D60 with **Vimshopaka Bala** (all 4 classical 20-point schemes) and Vargottama detection

## Dasha

- **Vimshottari:** Configurable year length (`365.25` Julian default, `365.2425` Gregorian, `360` Savana), Maha / Antar / Pratyantar + optional Sookshma & Prana levels, verified against the browser JS engine
- **Jaimini Chara:** sign-based periods from lagna

## Yogas & Panchang

- **Structured Yogas:** Pancha Mahapurusha, Gaja Kesari, Dharma-Karmadhipati & Kendra-Trikona Raja, Dhana, Vipareeta Raja (Harsha/Sarala/Vimala), and individually toggleable **Neecha Bhanga** conditions with strength grading
- **Backend Panchang & Compatibility:** 5-limb Panchang (Tithi, Vara, Nakshatra/Pada, Yoga, Karana) with root-found UTC end times, Amanta & Purnimanta lunar months, and 36-point **Ashtakoota** (with Muhurta Chintamani 6.36 Nadi exception)

## Gochara

- Live planetary positions and ranked transit alerts
- Moon-based favourable transit houses with **Vedha** obstructions (including Sun–Saturn and Moon–Mercury exemptions)
- Sade Sati 3-phase status (Rising / Peak / Setting), Dhaiyya, BAV/SAV & Kakshya support, and Double Transit activation

## Optional Remedies (Off by Default)

- Opt-in traditional Upayas (mantra, weekday charity, secular alternatives, and cautious optional gemstone notes)
- Hard ethics guardrails: dusthana lords warn against gemstones, node gems omitted by default, zero fear-based language, mandatory ethics note and disclaimer

## Privacy

- No signup or license server
- No central chart database; data stays on your computer
- macOS: `~/Library/Application Support/Nakshatra/` (Advisor: `… Advisor`)
- App listens on `127.0.0.1:8765` (installed build)

## Requirements

| Platform | Notes |
|----------|--------|
| **macOS** | Python **3.10+** required; first launch creates local venv |
| **Windows** | Standalone `.exe`; no separate Python |
| **Advisor only** | Ollama + `ornith:9b` |

## Not in public installers

Jobs, Agents, scheduler, and admin tooling — development builds only (`NAKSHATRA_ADMIN=1`).

---

[Download](https://avinashpeyyety.github.io/nakshatra/#downloads) · [Landing page](https://avinashpeyyety.github.io/nakshatra/) · [Issues](https://github.com/avinashpeyyety/nakshatra/issues)

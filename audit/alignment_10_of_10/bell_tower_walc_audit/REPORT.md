# Bell Tower & WALC Campus Map Alignment Audit (`purdue_campus_master.blend`)

**Date:** 2026-12-08  
**Auditor:** `alignment-auditor` (strictly read-only on `.blend`, `modular/manifest.json`, and `README.md`)  
**Evidence directory:** `audit/alignment_10_of_10/bell_tower_walc_audit/`  
**Primary GIS source:** `research/second_pass/shared/official_purdue_buildings_wgs84_snapshot.json` (Purdue University GIS, EPSG:4326 -> repo equirectangular frame `LAT0=40.4274, LON0=-86.9137`)

---

## Executive Summary — Why Bell Tower Looks Crowded on the Map

1. **ROOT CAUSE (CRITICAL INTRUDER):** `Placement_massing_purdue_football_performance_complex_f106c29` (**Rank 179 — Kozuch Football Performance Complex / KFPC**, `178.85m × 54.72m × 14.55m`) is currently placed at **`(-5.5725, 0.0000, 0.0000)`** — **1,015.03 m off-site** from its real Purdue GIS FID 1202 location by Ross-Ade Stadium (`(-261.0447, +982.3368)`).
   - It spans `X = [-95.00, +83.85]`, `Y = [-27.36, +27.36]` directly across Centennial Mall and the WALC West Forecourt.
   - It **literally engulfs 100% of the Purdue Bell Tower base** (`30.14 m²` wall-slice overlap; Bell Tower protrudes straight through its south/west facade), **engulfs 3,182.97 m² (~62%) of WALC**, and **penetrates 6.09 m into Potter Engineering's west facade** (`164.30 m²` overlap).
   - **Why it happened:** `build_massing_purdue_football_performance_complex_f106c29.py` localized the asset around `(0, 0)` and recorded the true placement origin `[-261.044676, 982.336821]` in `audit/purdue_football_performance_complex/build_evidence.json`, but `modular/manifest.json` stored `placement_origin_xy_m: [-5.572498, 0.0]` instead (plus a stale `master_visibility: "superseded by detailed purdue_football_performance_complex"` tag even though no separate `purdue_football_performance_complex.blend` exists).
   - **Required fix (Master + Manifest):** Move `Placement_massing_purdue_football_performance_complex_f106c29` by **`DX = -255.472 m, DY = +982.337 m, DZ = 0.0 m`** to **`[-261.044676, 982.336821, 0.0]`** (rot `0°`), update `placement_origin_xy_m` and `bounds_world_m` in `modular/manifest.json`, and remove its stale `master_visibility` tag.

2. **`bell_tower` (Purdue Bell Tower, Rank 3, FID 290): ALREADY ALIGNED — NO MOVE NEEDED.**
   - `Placement_bell_tower = (-31.1216, -12.9836, 0.0)`, rot `(0, 0, 0)`, `Z = [0.000, 48.768]`.
   - Center error vs GIS FID 290: **`0.004 m`**, rotation error **`0.05°`**, IoU **`0.995`**.
   - Sits dead-center inside `precinct_centennial_walc`'s 15.4×15.4m elevated brick Bell Tower Plaza terrace (`(-31.12, -12.98)`, `Z = +0.048m`).
   - Once KFPC is moved away, Bell Tower's clearances match real-world Purdue GIS cleanly: **36.4m** to PSYC (GIS 36.1m), **39.3m** to WALC (GIS 40.0m), **51.6m** to Stanley Coulter (GIS 53.0m), **69.7m** to Elliott (GIS 69.7m), **70.6m** to Hovde (GIS 70.7m), **70.7m** to Wetherill (GIS 70.9m).

3. **`walc` (Wilmeth Active Learning Center, Rank 1, FID 906): PLACEMENT ALIGNED — STALE MANIFEST BOUNDS + MINOR LOCAL EAST/NORTH FOOTPRINT NOTES.**
   - `Placement_walc = (28.9300, -1.2200, 0.0)`, rot `(0, 0, 0)`, `Z = [-5.05, 22.40]` (basement slab at `-5.05m`, ground level at `0.00m`).
   - Z=2m wall slice: `X = [12.18, 71.15]`, `Y = [-40.78, 42.54]`, matching GIS FID 906 main walls (`X = [12.07, 70.99]`, south `-45.49`, main north wall `41.64..42.65`) within **`0.1–0.2 m`**.
   - Aligns directly with `precinct_centennial_walc`'s WALC West Forecourt concrete apron (`X = 8.40..12.02`).
   - **No `Placement_walc` move needed!** Moving `Placement_walc` would break its 0.15m GIS match and plaza alignment.
   - **Minor items to fix:**
     - `modular/manifest.json` still holds stale first-pass `bounds_world_m: [[-12.07, 71.68], [-48.22, 45.78]]` (should be refreshed to actual `[[10.09, 73.68], [-45.64, 44.62], [-5.05, 22.40]]` after `@walc-builder`'s 10/10 build).
     - For `@walc-builder` (optional geometry refinement in `walc.blend`): a low east apron/canopy extends to `local X = +44.75` (`world X = 73.68`, `+2.69m` past GIS east wall `70.99`, reducing WALC–Potter clearance from GIS `8.9m` to `6.1m`), and the two small north entrance bumpouts (`GIS Y = 42.6..45.04m`) are only covered by eaves (`Y = 44.62m`).

4. **NEIGHBORING BUILDINGS WITHIN 160m OF BELL TOWER OR WALC — ONLY ONE NEEDS A PLACEMENT FIX (`american_railway_building`), PLUS MINOR HYGIENE NOTES:**
   - **`american_railway_building` (RAIL, Rank 22, FID 107):** **MISALIGNED** (`center_err = 2.35 m`, shifted `+1.86m E, +1.44m N` from GIS FID 107, and slightly oversized `20.1×18.2m` vs GIS `17.5×16.5m`). **Fix:** Move `Placement_american_railway_building` by **`DX = -1.86 m, DY = -1.44 m`** from `[83.038, 60.043, 0.0]` to **`[81.175, 58.602, 0.0]`** (or rebuild/trim local asset to GIS FID 107).
   - **All other 14 buildings within 160m** (`psychological_sciences`, `stanley_coulter_hall`, `elliott_hall_of_music`, `hovde_hall`, `wetherill_laboratory_of_chemistry`, `mechanical_engineering`, `peirce_hall`, `class_of_1950`, `potter_engineering`, `brown_laboratory_of_chemistry`, `massing_chaney_hale_hall_of_science_chas_6bb9ef7`, `massing_schleman_hall_schm_ad4b05b`, `math_sciences`, `armory`) have their main structural walls locked within **`0.00–0.25 m`** of Purdue GIS! (Apparent bbox deltas on SC/WTHR/ELLT/ME/MATH are real architectural steps, skybridge connectors to Hovde/Brown, elevated pilotis on Math, or a 3.3m recessed south notch on ME — verified visually on `overlay_topdown_wide.png`.)
   - **Hygiene note (outside 160m):** `massing_union_club_hotel_0d22460` (actual walls 305.8m SE near PMU) has a stray vertex/object at `(0, 0)` inflating its bounding box to `[[0.0, 277.91], [-284.94, 0.0]]`.

---

## Complete Findings & Clearance Table (All Buildings Within 160m of Bell Tower or WALC)

| Building ID | ABBR / FID | Link Kind | Master Bell Clr / GIS Clr | Master WALC Clr / GIS Clr | Center Err (Wall) | Z Min–Max (m) | Status & Required Fix |
|---|---|---|---:|---:|---:|---|---|
| **`massing_purdue_football_performance_complex_f106c29`** | KFPC / 1202 | `Placement_` | **0.0m** (ov 30.1m²) / **978.5m** | **0.0m** (ov 3,183m²) / **933.2m** | **1,015.03m** | `0.00..14.55` | **CRITICAL FIX:** Move `Placement_` by `DX=-255.472, DY=+982.337, DZ=0` to `[-261.045, 982.337, 0.0]` (rot `0°`); update manifest `placement_origin_xy_m`, `bounds_world_m`, drop stale `master_visibility`. |
| **`bell_tower`** | BELL / 290 | `Placement_` | 0.0m / 0.0m | 39.3m / 40.0m | **0.004m** | `0.00..48.77` | **ALIGNED (Verified PASS).** No move needed (`[-31.122, -12.984, 0.0]`, rot `0°`). Refresh stale manifest `local_bounds_m` if desired. |
| **`walc`** | WALC / 906 | `Placement_` | 39.3m / 40.0m | 0.0m / 0.0m | **~0.15m** (main walls) | `-5.05..22.40` | **PLACEMENT ALIGNED (`[28.930, -1.220, 0.0]`, rot `0°`).** Do NOT move marker. Refresh stale manifest `bounds_world_m`; optionally trim local east canopy (`+2.69m`) / add north bumpouts during WALC 10/10 pass. |
| `psychological_sciences` | PSYC / 239 | `Placement_` | 36.4m / 36.1m | 79.9m / 80.1m | **0.05m** | `0.00..20.31` | **ALIGNED.** No fix needed (`0.43m²` touch with PRCE is real connector). |
| `stanley_coulter_hall` | SC / 56 | `Placement_` | 51.6m / 53.0m | 52.5m / 53.2m | **0.015m** (main walls) | `-0.20..16.25` | **ALIGNED (Verified PASS).** North edge `-2.20m` is north entrance steps. |
| `elliott_hall_of_music` | ELLT / 617 | `Placement_` | 69.7m / 69.7m | 78.0m / 79.7m | **~0.2m** (main walls) | `-0.04..33.64` | **ALIGNED.** East `+2.48m` / `11.3m²` HOVD contact is real Elliott–Hovde enclosed bridge. |
| `hovde_hall` | HOVD / 618 | `Placement_` | 70.6m / 70.7m | 53.1m / 52.1m | **0.01m** | `0.00..20.53` | **ALIGNED.** All 4 outer walls within `0.12m` of GIS. |
| `wetherill_laboratory_of_chemistry` | WTHR / 257 | `Placement_` | 70.7m / 70.9m | 26.7m / 27.0m | **~0.3m** (main walls) | `-0.62..22.30` | **ALIGNED.** South `+6.2m` is entrance stairs/apron; `14.7m²` BRWN contact is real skybridge. Note `Z_min=-0.62m` (foundation skirt). |
| `mechanical_engineering` | ME / 857 | `Placement_` | 82.2m / 84.1m | 13.0m / 10.8m | **~0.15m** (W/E/N) | `0.00..23.30` | **ALIGNED** on W/E/N (`<0.15m`); south wing stops `3.28m` north of GIS SE notch (geometry detail, no placement shift). |
| `peirce_hall` | PRCE / 216 | `Placement_` | 84.9m / 84.9m | 112.2m / 112.4m | **0.03m** | `0.00..12.84` | **ALIGNED.** Minor `2.35m²` eave/wall touch with CL50 on south edge. |
| `class_of_1950` | CL50 / 230 | `Placement_` | 103.2m / 103.3m | 121.7m / 121.8m | **0.11m** | `0.00..10.96` | **ALIGNED (Verified PASS).** No fix needed. |
| `potter_engineering` | POTR / 864 | `Placement_` | 107.3m / 107.5m | 6.1m / 8.9m | **0.22m** | `0.00..18.98` | **ALIGNED.** Currently hit by KFPC intruder (`164.3m²` overlap); clears completely once KFPC moves. |
| **`american_railway_building`** | RAIL / 107 | `Placement_` | 123.2m / 123.5m | 13.7m / 14.7m | **2.35m** | `0.00..9.66` | **FIX NEEDED:** Shifted `+1.86m E, +1.44m N` from GIS FID 107 (and ~2m oversized). Shift `Placement_american_railway_building` by `DX=-1.863, DY=-1.441` to `[81.175, 58.602, 0.0]` (or resize/re-center local asset during 10/10 pass). |
| `brown_laboratory_of_chemistry` | BRWN / 247 | `Placement_` | 135.8m / 135.9m | 46.8m / 47.3m | **0.023m** (main) | `0.00..24.08` | **ALIGNED (Verified PASS).** |
| `massing_chaney_hale_hall_of_science_chas_6bb9ef7` | CHAS / 945 | direct world | 148.8m / 148.9m | 147.8m / 147.0m | **0.00m** | `0.00..16.00` | **ALIGNED.** No fix needed. |
| `massing_schleman_hall_schm_ad4b05b` | SCHM / 224 | direct world | 157.2m / 157.3m | 167.8m / 168.0m | **0.015m** | `-0.15..16.73` | **ALIGNED (Verified PASS).** |
| `math_sciences` | MATH / 227 | `Placement_` | 161.5m / 157.6m | 189.4m / 190.1m | **0.03m** (full) | `-0.01..40.50` | **ALIGNED.** Full bbox matches GIS to `0.03m` (north wing elevated above Z=4m). |
| `armory` | AR / 256 | `Placement_` | 162.1m / 162.5m | 204.7m / 205.2m | **0.03m** (verif) | `0.00..18.74` | **ALIGNED (Verified PASS).** |

---

## Site / Precinct Check (`precinct_centennial_walc`)

- **Alignment:** `Precinct_Centennial_WALC` (`X in [-160, 280), Y in [-130, 90)`) is aligned to both Bell Tower (`-31.12, -12.98`, 15.4×15.4m elevated brick terrace at `Z = +0.048m`) and WALC (west concrete apron `X = 8.40..12.02`, red brick herringbone carpets `X = -5.5..8.5`, limestone rain gardens `X = -15.5..-6.5`).
- **Bonus visual note:** Several walkway/plaza segments in `precinct_centennial_walc` / adjacent precincts rendered pure black under Cycles CPU (visible in `raw_topdown_zoom.png` and `raw_oblique_sw.png`) — likely coplanar Z-fighting or shader/material issue; worth flagging separately for site QA (does not affect building alignment).

---

## Generated Evidence Files

- `audit/alignment_10_of_10/bell_tower_walc_audit/inspect_master_zone.py` — Read-only Blender 5.3 extraction & render script
- `audit/alignment_10_of_10/bell_tower_walc_audit/cross_check_gis.py` — Purdue GIS cross-check & clearance script
- `audit/alignment_10_of_10/bell_tower_walc_audit/make_overlays.py` — GIS polygon & intruder overlay generator
- `audit/alignment_10_of_10/bell_tower_walc_audit/master_zone_inventory.json` — Raw evaluated master geometry inventory
- `audit/alignment_10_of_10/bell_tower_walc_audit/gis_cross_check.json` — Per-building GIS comparison metrics
- `audit/alignment_10_of_10/bell_tower_walc_audit/raw_topdown_wide.png` / `raw_topdown_zoom.png` / `raw_oblique_sw.png` / `raw_oblique_se.png`
- `audit/alignment_10_of_10/bell_tower_walc_audit/overlay_topdown_wide.png` / `overlay_topdown_zoom.png` / `audit_summary_sheet.png`

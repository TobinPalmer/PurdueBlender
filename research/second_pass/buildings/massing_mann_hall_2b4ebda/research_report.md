# Second-Pass Research Report — `massing_mann_hall_2b4ebda`

- **Building:** Gerald D. and Edna E. Mann Hall (`MANN`, `203 S. Martin Jischke Drive`, GIS `FID 635` / SMAS `FID 687`)
- **Queue Rank / Mode:** Rank `156` (Rossen) · Mode `exterior_only`
- **STATUS:** `DONE_WITH_CONCERNS`

---

## Changed

Created the complete second-pass exterior research dossier, coverage matrix, viewpoint log, discrepancy checklist, provenance index, and 17 non-AI reference & engineering calibration JPEGs (strictly within the Research Lead write set; zero `.blend`, builder, or shared campus files modified):

- `research/second_pass/buildings/massing_mann_hall_2b4ebda/README.md`
- `research/second_pass/buildings/massing_mann_hall_2b4ebda/coverage_matrix.md`
- `research/second_pass/buildings/massing_mann_hall_2b4ebda/viewpoint_log.json`
- `research/second_pass/buildings/massing_mann_hall_2b4ebda/discrepancy_checklist.md`
- `research/second_pass/buildings/massing_mann_hall_2b4ebda/research_report.md`
- `audit/massing_mann_hall_2b4ebda/second_pass/reference_index.json`
- `audit/massing_mann_hall_2b4ebda/second_pass/sources/P01_purdue_uns_2007_ne_east_north_full.jpg`
- `audit/massing_mann_hall_2b4ebda/second_pass/sources/P02_brenner_nw_west_elevated.jpg`
- `audit/massing_mann_hall_2b4ebda/second_pass/sources/P03_purdue_uns_2009_mcginley_west_full.jpg`
- `audit/massing_mann_hall_2b4ebda/second_pass/sources/P04_purdue_uns_2009_mcginley_dedication_nw.jpg`
- `audit/massing_mann_hall_2b4ebda/second_pass/sources/P05_purdue_uns_2007_interior_rotunda_drum.jpg`
- `audit/massing_mann_hall_2b4ebda/second_pass/sources/P06_purdue_uns_2007_interior_stair_glazing.jpg`
- `audit/massing_mann_hall_2b4ebda/second_pass/sources/P07_brenner_interior_clerestory_mezzanine.jpg`
- `audit/massing_mann_hall_2b4ebda/second_pass/sources/P08_brenner_interior_rotunda_conf_wall.jpg`
- `audit/massing_mann_hall_2b4ebda/second_pass/sources/PLAN1_brenner_master_roof_and_site_plan.jpg`
- `audit/massing_mann_hall_2b4ebda/second_pass/sources/MAP1_purdue_bep_2026_site_exits.jpg`
- `audit/massing_mann_hall_2b4ebda/second_pass/sources/A01_igio_2023_3in_leafoff_ortho.jpg`
- `audit/massing_mann_hall_2b4ebda/second_pass/sources/A02_igio_2018_leafoff_ortho.jpg`
- `audit/massing_mann_hall_2b4ebda/second_pass/sources/A03_esri_world_imagery_z20_mosaic.jpg`
- `audit/massing_mann_hall_2b4ebda/second_pass/sources/D1_lidar_2018_and_orthos_calibration.jpg`
- `audit/massing_mann_hall_2b4ebda/second_pass/sources/D2_footprint_40v_and_roof_tiers_map.jpg`
- `audit/massing_mann_hall_2b4ebda/second_pass/sources/D3_north_and_east_brick_curtainwall_calibration.jpg`
- `audit/massing_mann_hall_2b4ebda/second_pass/sources/D4_west_and_south_curtainwall_drum_calibration.jpg`

---

## Verified

1. **Forensic Identification & Quarantine of Misidentified First-Pass Photo (`[TRAP-01]` & `[TRAP-02]`):** Proved via native sign crops, brick plinth checks, and `FID 635` + LiDAR bay comparison (`D3`) that `audit/massing_mann_hall_2b4ebda/sources/purdue_official_mann_hall_photo.jpg` (`research.purdue.edu` / `Mann-Building-Night.webp`, signed `"... LECTURE CENTER"`) and `Mann-Building-Purdue-University.webp` (`signed "Community Health Network"`) depict **other Brenner Design buildings**, and excluded all AI-upscaled `.webp` files per `AGENT_BRIEF.md` §6.
2. **Identity, SMAS Area Reconciliation & ADA Doors (`G1..G3`, `H1..H3`):** Verified architect **Brenner Design Inc.** (`Diana M.H. Brenner`), May 15, 2007 dedication (`$12.4M`), 24/7 PARI secured operation (`2` floors + full basement), exact SMAS areas (`49,942 GSF` / `45,337 NSF` / `24,890 ASF`, `0.9994` IoU between `FID 635` and `FID 687`), and exact campus coordinates of ADA entrances **`MANN-6`** `(-766.80, -458.91) m` and **`MANN-8`** `(-769.98, -517.50) m`.
3. **Combined 2-Tile 2018 3DEP QL2 LiDAR (`55,097` pts) & Multi-Year Orthophoto Roofscape (`±0.05 m`, `D1`, `D2`):** Merged `in2018_29951880_12.copc.laz` + `in2018_29951885_12.copc.laz` (`Z0 = 191.52 m NAVD88`) and cross-verified with 2018 (`A02`), 2023 3-inch (`A01`), and Esri z20 (`A03`) orthos + `PLAN1`:
   - **1-Story Terraces (White TPO):** NE brick wing (`+5.02 m` deck, `+5.89 m` silver fascia, `+6.25 m` white pipe rail), East Mid-N & Mid-S brick bays (`+5.16 m` deck, `+5.89 m` fascia), and L-shaped South/SE wing (`+5.17 m` deck, `+5.89 m` fascia).
   - **2-Story Main Decks (White TPO):** West spine outer strip & East-Central brick mass (`+9.46 m` deck with `2` tapered drainage crickets, `+10.00 m` silver parapet; North brick tower `+10.08 m`).
   - **North-Rising Sloped Clerestory Monitor:** Pitches `1.8°` uphill from South (`+10.52 m`) to North (`+11.88 m`), with median **`+11.28 m` (`37.00 ft` = exact Purdue GIS `R`!)**.
   - **Cylindrical Glass Rotunda Drum:** Centered at `(-764.48, -473.48) m`, `R = 7.163 m` (`14.33 m = 47.0 ft` diameter), `24` facets × `4` rings, capped by a brushed-silver fascia tilted **`7.28°` uphill from North (`+13.62 m`) to South (`+15.43 m`)** (`372` LiDAR returns).
4. **Brick-Course (`0.06773 m/course`) & Per-Face Opening Schedules (`D3`, `D4`):**
   - Continuous `2`-course (`0.86 m`) buff Indiana limestone plinth across all 4 elevations; `1`-story brick top at `+4.57 m` (`15.0 ft` = exact GIS `F02`).
   - Complete schedules for **North** (`6×3` NE brick window, solid 2-st brick tower, `7`-bay CW w/ `MANN-6` + post-2007 canopy), **East** (`3`×`4×3` brick bays + SE `6`-col CW), **West** (`7`-part sawtooth: `8`-col NW CW, `3`×`3.05 m` recessed slots, `2`×`5×4` blank silver metal bays w/ Col-1 flush door, stepped 2st/1st `8`-col SW CW), and **South** (`4` angled + `14` straight = `18`-col 1-story CW w/ `MANN-8`).
5. **Write-Set, File Size & JSON Verification:** Verified all 17 JPEGs in `audit/massing_mann_hall_2b4ebda/second_pass/sources/` are `27.1–834.7 KB` (`<= 0.85 MB` each) and validated JSON parsing of `reference_index.json` and `viewpoint_log.json`.

---

## Unverified

1. **South Sunken Loading Dock Eye-Level Photography (`GAP-1`):** Gated PARI/PUPD service apron (`Z = -2.27 m`) has no street-level public photography (Panoramax & Wikimedia checked: `0` hits); above-grade `18`-column South curtain wall (`Z = 0.00..+5.89 m`) and `MANN-8` door coordinates are verified via 3-inch `A01`, `G1`, `G3`, and `L1`, while `< 0.00 m` dock geometry is excluded per `sp_render.py` ground-plane rule.
2. **Post-2007 North Canopy Underside Posts (`GAP-2`):** Plan (`6.0 × 2.95 m`), roof color (`#384044`), and elevation (`+4.11..+4.83 m`) are measured (`A01..A03, L1`), while underside column count/diameter (`2` slender front posts) is an estimate due to McGinley Plaza tree screening.
3. **Post-2007 Exterior Wall Signage (`GAP-3`):** No post-2007 close-up of the North brick tower (`V36..V35`) verifies whether dimensional lettering was added after May 2007 `P01`.
4. **Inner `3.05 m` Cheek Glazing of Deep East Courtyard Notches (`GAP-4`):** `V04→V05` and `V08→V09` inner walls are estimated as `2`-column 2-story glazed slots matching `PLAN1` and the West `3.05 m` slots.

---

## Skipped (out of scope)

- **Blender Asset & Builder Edits (`modular/buildings/*`):** Skipped per Research Lead rules (`SESSION_2026-12-08.md` §C & `AGENT_BRIEF.md` §1.7 — no Blender runs, no `.blend` or builder edits, no subagents).
- **Full Interior Room Modeling Spec (`interior_layout.md`):** Skipped per `exterior_only` mode (`AGENT_BRIEF.md` §1.6); public interior evidence (`P05..P08`, BEP rooms) is inventoried in `README.md` §7 solely to specify exterior glazing backing (slabs, NW stair, rotunda drum shaft).
- **Subterranean Basement, Bindley Tunnel & Sunken South Ramp (`Z < 0.00 m`):** Excluded from 3D asset target per `sp_render.py` `Z >= 0.00 m` ground rule.

---

## Concerns

| Rank | ID | Severity | Description & Builder Action |
| :---: | :--- | :---: | :--- |
| **1** | `TRAP-01` | Critical Source Trap | **Ignore `audit/.../sources/purdue_official_mann_hall_photo.jpg` & Fortune `.webp` Images:** They depict other Brenner Design buildings (`"... LECTURE CENTER"` & `"Community Health Network"`) or AI-upscaled derivatives. Build strictly from `P01..P08`, `PLAN1`, `A01..A03`, and `D1..D4`. |
| **2** | `WATCH-01` | Critical Coord Rule | **Retain Campus-World `(X, Y)` Coordinates:** `massing_mann_hall_2b4ebda` has `kind: "massing"` and `placement_origin_xy_m: null` (`identity placement`). Keep `AssetRoot` at `(0,0,0)` identity and keep vertices at `X ∈ [-779.71, -746.27], Y ∈ [-517.96, -457.56] m` with `Z >= 0.00 m`. |
| **3** | `GAP-1..4` | Low | Follow bounded specifications in `README.md` §8 for South `18`-bay 1-story curtain wall, `6.0 × 2.95 m` dark-grey North canopy, East `3.05 m` inner slot glazing, and omitting unverified wall text. |

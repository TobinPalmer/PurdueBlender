# Forney Hall (FRNY): discrepancy checklist

- **Building id:** `massing_forney_hall_of_chemical_engineering_frny_d94ba3a`.
- **Compares:** the first-pass asset (base SHA-256 `24d28f5617a7b9a9604812a49f7c9e855d75257ac4832ea44d7e8eed6d51b216`, graded 8.2) against the evidence in [README.md](README.md) and [interior_layout.md](interior_layout.md), and records how the second pass resolves each item.
- **Inputs:** the first-pass findings come from `audit/forney_hall_of_chemical_engineering_frny_d94ba3a/` and `..._independent_grade/`, plus the second-pass baseline inspection at `audit/<id>/second_pass/baseline_next30/inspection.json`.
- **Status values:**
  - **resolved:** the model now matches the evidence.
  - **estimate:** no evidence either way; modelled plausibly and labelled.
  - **open:** a known remaining difference.

## 1. Exterior

| # | Item | First pass | Evidence | Second pass | Status |
| --- | --- | --- | --- | --- | --- |
| X0 | Asset structure | No `AssetRoot`; nothing parented; footprint a simplified 22-point extrusion of the GIS ring | Brief section 5; GIS 12 ring (85 points incl. the 9-segment crescent) | `AssetRoot` at identity parents every object; footprint rebuilt from GIS 12 / GIS 485 in the building frame | resolved |
| X1 | Wall-top / eave height | Flat extrusion with walls topped at about 13.9 m | LIDAR eave 15.9 m; cornice top 15.40 m (D, F01) | Bands and cornice rebuilt at 14.75–15.40; copper gutter at 15.50–15.92 | resolved |
| X2 | Roof form | Flat roof with a green coping | LIDAR: about 24° hips, ridges 18.6–18.66 m, SE-wing flat decks 18.3 / 17.75 m; red-brown roofing (D07, P01) | Hipped plane-envelope roofs at 24°, SE-wing decks, copper hip caps | resolved (roofing material tile vs shingle is E) |
| X3 | Window grid | A uniform 5-row grid, not the bay counts | SW 17 bays (7 + 3-bay pavilion + 7); SE 15 bays; G/F1/F2/F3 rows (P01, A425, A427, F01, F02) | Per-face bay schedules from README 4.2: SW G16/F1 16/F2 16/F3 17; SE 14/14/14/15 | resolved |
| X4 | Main portal | A generic stone portal, wrongly placed | SW bay 9 (y′ 33.64), 3.42 m semicircular arch through G + F1, four limestone orders, medallion above (F01, A425) | Rebuilt at bay 9 with orders, voussoirs, quoins, steps, rails, medallion | resolved |
| X5 | SE entrance | Not modelled | SE bay 8: carved surround, broken scrolled pediment, cartouche, lantern, glass-block stair windows (F02/D03) | Modelled at x′ 28.47 | resolved (carving simplified) |
| X6 | Floor spacing and band levels | Five rows at about 2.7 m spacing (13.9 m / 5) | Water table 3.35–3.75, belt 11.15–11.55, rows G 0.95–2.85 / F1 4.30–6.85 / F2 8.35–10.85 / F3 12.40–14.30 (D) | Rebuilt to the derived levels | resolved |
| X7 | 2002–04 addition | No addition massing | GIS 12 footprint (E face, set-back, 9-segment crescent, NW face, N tip, notch); LIDAR heights 17.0–17.5, penthouses 22–23, stacks 26.5 | Massing, roofs, penthouses, plenum and stacks follow GIS + LIDAR | resolved (massing); facade openings E (X12) |
| X8 | Pavilion projection | None | GIS 12: 0.22–0.23 m projection, y′ 27.0–40.2 | Modelled | resolved |
| X9 | Materials | Brick / limestone / bronze roughly right; roof wrong | Red-brown brick with diaper panels; buff limestone; green copper (F01, F02, P02) | Procedural brick (diaper spandrels), limestone, patinated copper, dark frames | resolved |
| X10 | External image `//forney_render.png` | Referenced image (portability failure) | Brief section 5 | All images and libraries purged in the builder | resolved |
| X11 | Render engine | Scene set to EEVEE | Brief section 4 (Cycles CPU only) | Scenes set to Cycles / CPU | resolved |
| X12 | Addition facade openings | n/a | No ground photo of the addition faces found (gap register, README 9) | Four-row window rhythm, continued limestone bands, brick to match | estimate |
| X13 | Head-block NW and NE faces | Generic | No photo | Same grammar as SW/SE, 5 bays | estimate |
| X14 | NE end of the SE wing | Generic | A246, low-confidence interpretation | 5 bays | estimate (low confidence) |
| X15 | Henson Atrium skylight | None | D07 glazed strip; LIDAR first returns over the strip mostly at 12–14.5 m | Near-flat glazed mono-pitch (z 14.45 on the SW-wing side to 14.70 on the addition side), mullions about every 1.5 m, copper gutter | resolved (location); form estimate |
| X16 | Site elements | Not included | Fountain, plaza, lamps and trees are outside the boundary | Excluded | n/a |

## 2. Data conflicts

| # | Conflict | Resolution |
| --- | --- | --- |
| C1 | GIS `STArea` 6,261 m² vs ring area 3,622 m² | STArea is planar Web Mercator area (× sec²(40.43°) = 1.726). The 3,622 m² ring area is the real footprint (README 2). **Resolved.** |
| C2 | A246 "Chemical Engineering" print vs the SW/SE street faces | Read as the pre-2002 courtyard face; used only for the 5-bay NE end (README 7). **Open (low confidence).** |
| C3 | Construction date 1939 vs 1940 | Both are cited; construction ran 1938–40. Does not affect the geometry. |
| C4 | GIS "6 levels" vs four window rows | B + G + 1 + 2 + 3 + penthouse = 6 (README 7). **Resolved.** |
| C5 | Area figures (44,687 ASF, about 96–100k GSF, 177,971 sq ft) | Different definitions; none is a footprint (README 7). **Resolved.** |

## 3. Interior

| # | Item | First pass | Evidence | Second pass | Status |
| --- | --- | --- | --- | --- | --- |
| I1 | Floor plates | Four schematic floor plates, not tied to the window rows | Window rows and bands (D) | Slabs at 0.15 / 3.65 / 7.75 / 11.75 behind the bands; ceilings above the heads (interior_layout 2) | resolved |
| I2 | B level | Not modelled | CAMPUSDB B rooms (B121, B137, B142 A–F); fully below grade (no basement windows or areaways in the base photos) | Not modelled under the coordinator's 2026-12-07 below-grade ruling (brief 1.5): documented in interior_layout section 2, "Below grade (not modelled: sp_render ground constraint)", with rooms, depth and evidence | resolved (documented scope exclusion) |
| I3 | Henson Atrium | A schematic box with a distillation tower | D07 location; T03 multi-level balconies; CAMPUSDB clock and column; the 2023 dedication (I03) was held in the atrium | Full-height atrium with balconies, bridges, open stair, the I01 wall at the NW end, the clock on the SE end wall, benches; bubble-cap column kept and rebuilt | resolved (features); placement estimate |
| I4 | G140 auditorium | A schematic 200-seat block | T02 / DOSSIER0: 200 seats; CAMPUSDB G140 | Raked hall, 200 seats in 10 rows, stage and screen | estimate (position, orientation) |
| I5 | Laboratories | Schematic benches and partitions | CAMPUSDB lab names | Corridors, cross walls, doors, lab benches, double-height G014 | estimate |
| I6 | Old SE-wing courtyard wall | Absent | Phasing (the addition was built against the 1939 courtyard face) | Full-height party wall, brick toward the addition, one connecting door per floor near the E end | estimate (door positions) |
| I7 | Stairs | None | SE glass-block stair windows (F02/D03) | Four dog-leg stairs; the SE stair landings sit just below the glass blocks | resolved (SE); estimate (others) |
| I8 | Signage | First-pass labels floating in space | CAMPUSDB names | The kept FONT objects become wall signs (atrium, G140, G014) | resolved |
| I9 | Lighting and glazing | n/a | Brief 1.5 | Emissive panels kept below blow-out; glass with transmission and Fresnel reflection | resolved |
| I10 | I03 research display | Not modelled | I03: white hexagon tiles, nine black banners with a gold band, Purdue P outline, silver title and dark subtitle (wording verified), wood benches on steel frames, ceiling about 3 m | Display on the G014 south wall facing the ceilinged G lobby that opens off the atrium; three benches in front | resolved (content); placement estimate |
| I11 | I01 wall | Not modelled | I01: cream horizontal panels, a loose cluster of small gold and black hexagons (about 0.3–0.35 m) at 1.4–2.8 m, an orange pier | Cream panel wall and orange pier on the atrium NW end wall; r02: a loose cluster of hexagons about 0.34 m across at 1.4–2.8 m, as in I01 | resolved (finish); placement estimate |
| I12 | I02 corridor finishes | Not modelled | I02: purple lower wall, large white pinboard, dark floor, acoustic ceiling | r02: purple wainscot to 1.0 m on the corridor faces only (rooms plain), white pinboards with pinned sheets and framed art between the doors, darker VCT corridor floors, acoustic-tile ceilings | resolved (finishes); tones and heights estimate |
| I13 | Room furniture | Lab benches only | None public for the rooms (estimate; brief 1.5 allows a plausible labelled layout) | r02: desks and task chairs in the 1939 street-side rooms and the addition offices, classroom tables and chairs facing whiteboards in G124 / G125, island benches in the G labs; linked duplicates | estimate |
| I14 | G014 unit operations lab equipment | Four vessels and a platform slab | CAMPUSDB G014 unit operations; typical high-bay ChE lab | r02: steel mezzanine on columns with guardrails and a stair, vessels with skirts, heads, flanges and ladders, piping, a shell-and-tube exchanger, an E-wall pipe rack | estimate |
| I15 | Atrium stair | Solid stepped blocks | T03 (multi-level atrium); era-typical open stair | r02: open stair with terrazzo treads on steel plate stringers, glass guards and handrails, landing at the level-1 bridge | estimate (form) |

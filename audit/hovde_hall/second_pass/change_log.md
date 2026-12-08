# Hovde Hall second pass: change log

Frame and dimensions: building (u, v, z) metres as defined in `modular/buildings/second_pass/build_hovde_hall_sp_lib.py` and `research/second_pass/buildings/hovde_hall/second_pass_findings.md` (u along the long axis toward NW, v toward the NE front, portico axis u = 19.48, z above grade). Every revision is built from the first-pass asset r00 (`cache/hovde_hall/assets/r00_05de95256e9a.blend`, SHA-256 `05de95256e9ad09eeb9a43f110988e7fa77453a3d43b86d826834d9726559c77`) by `modular/buildings/build_hovde_hall_second_pass_rNN.py` and the modules in `modular/buildings/second_pass/build_hovde_hall_sp_*.py`.

## r01 (2026-12-07)

- **Asset SHA-256:** `bd1d8ae7864f3c2e22ae9de406fd8e94232be912cb3aef00a75acbb949a5b1fb` (cache copy `cache/hovde_hall/assets/r01_bd1d8ae7864f.blend`)
- **Builder:** `modular/buildings/build_hovde_hall_second_pass_r01.py` with `second_pass/build_hovde_hall_sp_lib.py`, `_sp_place.py`, `_sp_ext_a.py`, `_sp_ext_b.py`, `_sp_int.py` at the r01 commit.
- **Stats:** see `r01/build_summary.json`, `r01/inspect_bounds_r01.json`, `r01/fresh_open_check.json`.
- **Renders:** `r01/*.png` (13 official sp_render views, 1200 px, 32 samples); `r01/views/`: the nine matched-camera views (m_herzog02, m_herzog01, m_rear2019, m_se2017, m_nw2009, m_tyler2013, m_e601, m_e603, m_e604) plus any interior view that finished before the render slot's 9000 s timeout; `r01/comparisons/` (reference | render sheets). The other interior, cutaway, glazing, plan and section views were **not rendered for r01**: `render_views.py` hit the slot timeout under machine-wide queue contention (about 25 queued Blender jobs), and that old version wrote `render_meta.json` only at the end, so there is none. Reviewers render their own interior and cutaway views; r02 renders the full set.

### Changes (each item closes the discrepancy of the same number in `discrepancy_checklist.md`)

1. **Roof rebuilt.** Red-tile hips (about 30 deg) from the 15.05 eave to two flat membrane decks at 17.30 over the wings; red-tile cross gable over the central block (ridge 19.5) with front and rear pediments; rooftop units placed from the LiDAR returns (they are not symmetric, as in the LiDAR). Evidence: 2018 Indiana LiDAR, Esri ortho, fountain 03 profile, e-Archives 1455-1458 (analysis only).
2. **Nothing below grade.** The first-pass sub-grade geometry (down to z -4.85) is deleted with the first-pass shell; the new geometry starts at z 0 (z min 0.0 in `inspect_bounds_r01.json`).
3. **Front wing F01 window surrounds.** Stone architraves with alternating triangular and segmental pediment hoods (T, S, T, S, T outward from the portico). Evidence: Herzog 2016 02, e-Archives 601/603/1123/2741/608.
4. **Wing elevation bands** to the Herzog 02 calibration: base course 0-0.40, water table 2.65-3.80, belt course 10.99-12.14, soldier course 13.67-13.87, frieze 14.01-14.67 with dentils, cornice 14.67-15.05, antefixes.
5. **Pavilions** front and rear: limestone ground storey, four limestone pilasters F01-F02 framing three bays, F03 in brick, finials.
6. **End faces:** five bays, limestone F01-F02 between six pilasters with carved spandrel panels, limestone ground storey, brick F03 (e-Archives 604, 2009 NW capture; bay spacing estimated as equal).
7. **Portico columns** (six smooth colossal Corinthian columns) stand on plinths at the portico floor (3.68-3.99).
8. **Portico width:** stone face 13.6 m, cornice on the GIS outline (14.64 m).
9. **Portico entablature** 14.15-16.67, above the wing cornice (15.05), with pediment and acroterion (z max 20.74).
10. **Portico back wall:** five bays, doors with diamond transoms in C2-C4, windows C1/C5, tall F02 windows, near-square F03 windows.
11. **Portico side faces:** a glazed window and an opening to the loggia per floor, ground door (e-Archives 601; NW side by symmetry).
12. **Grand stair:** three flights with two intermediate landings, cheek walls with pedestals, white picket railings, two pipe handrails (Herzog 02, e-Archives 603, 2013 photosphere).
13. **Interior plan:** the first-pass rotunda is replaced by a rectangular F01 lobby with a coffered ceiling, entered from the portico doors, open to the cross corridor.
14. **Floor slabs** at G 0.02, F01 3.99, F02 7.97, F03 11.60, attic ceiling 13.75, all clear of the window openings.
15. **F03 at 11.60** behind the belt course instead of the GIS attribute 12.16 (which falls on the measured F03 sill line); deviation documented in `interior_layout.md`.
16. **Roof monitor:** the 1940s central monitor (598/605) is not modelled; the model follows the 2018 LiDAR (current state).
17. **Rear central projection:** limestone projection with pilasters, rear pediment and the G connector door (2019 rear capture, LiDAR).
18. Elliott Hall connector: not modelled (outside the Hovde footprint; belongs with Elliott Hall). Unchanged.
19. e-Archives pbuildings 609: excluded as mis-catalogued. Unchanged.
20. **Boardroom furniture** re-placed in the Trustees' Room: microphones and portfolios on the table at each seat, head chairs assembled, lectern and credenza standing on the floor.
21. **Flags and coffee table** inside the President's office; coffee table scaled to 1.1 m.
22. **Furniture on the F02 slab** (first-pass z 4.50 -> 7.97).
23. **Site items removed** (benches, bike racks, planters, urns, lanterns, plaza paving): they are site work, not part of the building asset.

### Interior added in r01 (estimate unless stated; see `interior_layout.md`)

- Double-loaded corridors on every floor with dark wood doors, casings and brass handles (e-Archives puhistphot 291/292).
- F01 lobby: marble floor, limestone-coloured wainscot, 9 x 8 plaster coffers, four recessed light panels. The first-pass fittings are rebuilt to scale: the seal is reduced from about 3.6 m to 2.6 m and made flush with the floor (dark marble disc, two brass bands, brass P); the two pendants hang from coffer centres on the axis (brass stem and canopy, a 1.1 m brass ring on four spokes with eight globes, an alabaster bowl with a brass rim, lamp below); the four portraits in their gilt frames get painted canvases with generic half-length sitters.
- Main stair hall in the rear projection: imperial stair (central flight of 18 risers to a landing at 6.906, two return flights of 7 risers to F02 galleries, bridge), dado and cornice, pendant globe lantern with a point lamp, two ceiling panels.
- F02 President's office suite (finishes from e-Archives puhistphot 515 and 278): panelling, built-in bookcases, radiators, the first-pass President's set re-placed (desk group, credenza, fireplace on the corridor wall, sofa, armchair, coffee table, flags); two anterooms with ceiling panels and a workstation each.
- F02 Trustees' Room (arrangement from e-Archives pada 197): panelling with ledge and framed photographs, pilasters, radiators, portrait on the NW end wall, two bowl pendants, the first-pass boardroom set. The first-pass screens and acoustic panel are relocated inside this room.
- Offices on all floors: workstations along the window walls, bookshelf and filing cabinet, a round meeting table with four chairs in rooms wider than 3 m, two rows of recessed ceiling panels; venetian blinds at deterministic heights.
- Two secondary dog-leg stairs in the outermost rear-wing bays (from the 2019 rear stair windows), with a 24-riser straight G -> F01 flight in the corridor-side lane.
- Lighting: the first-pass lamps (5500-6100 W) are retuned to 4-60 W so the rooms read against daylight.

### Bounds and manifest notes

- The footprint follows the GIS ring (u -15.56 .. 54.52); facade walls sit on it. The overall bounds are smaller than the first-pass manifest because the plaza and site props were removed.
- z max 20.74 (cross-gable ridge 19.5 plus the acroterion) exceeds the first-pass manifest z max 17.33; supported by the LiDAR returns over the central block.

### Remaining uncertainties

- Rear wing bay 4 is blank at F01 (the 2019 capture shows a blank wall there; the reason is not known).
- End-face bay spacing is estimated (equal spacing); the SE end face is modelled from the NW end face by symmetry.
- The whole interior plan is an estimate (no public floor plans); only the Trustees' Room, the President's office finishes and the office doors rest on photographs.
- F03 floor at 11.60 vs the GIS attribute 12.16 (documented deviation).
- The G -> F01 flight of the secondary stairs (24 risers straight) is not visible from outside.
- The Elliott Hall connector is not modelled.
- The lobby seal, pendants and portraits are first-pass fittings kept as plausible; no photograph of the lobby was found, so their real form is undocumented and the portrait subjects are not identified.
- The Tyler 2013 photosphere heading is not georeferenced; the matched camera is aimed along the portico axis as the photo shows.
- Matched cameras (render side only): the Herzog 02/01 cameras lack the photographer's vertical lens shift (about +0.15 to +0.18 of the frame), so the building sits lower in frame than in the photos; the m_se2017 and m_nw2009 positions or fields of view do not line up well with the Street View frames. To be corrected in r02.
- Known deviations of r01 from evidence the research lead documented after the r01 build (`second_pass_findings.md`, `interior_layout.md`, commit d902de48), to be addressed in r02: the end faces have six bays (outer brick bays 1 and 6, a limestone frontispiece over bays 2-5 with five pilasters, twin G doors in bays 3-4), not five; the NE front pavilions have three G windows and no door (Debris 25666); at the rear, the 1-bay flanks of the central projection are red brick with a limestone G storey, the 3-bay bump has red-brick fields between its four limestone pilasters, and the pediment spans only the bump and carries an oval oculus (r01: all limestone, full-width pediment); the Trustees' Room has one centred double door and three bowl pendants (r01: two doors, two pendants).

## r02 (2026-12-08)

- **Asset SHA-256:** `c5a52a8c579ee4dfc521af3eb1cf7c138efaf049ce3c3965a8dc4e1017f420e8` (cache copy `cache/hovde_hall/assets/r02_c5a52a8c579e.blend`)
- **Builder:** `modular/buildings/build_hovde_hall_second_pass_r02.py` with the `second_pass/build_hovde_hall_sp_*.py` modules (lib, place, ext_a, ext_b, int, int2, int3) at commit 8473a344. Base asset r00 as above.
- **Code commits:** dfd62181, 7d509dc7, 031caf9f, 82e6c906, df7c1b59, a3b46768, c899b17c, 5b06bb39, 5cfb31e0, 33f4db9a, a6ed53b4, 52a802f7, 742b9ce9.
- **Run:** build, bounds and fresh-open check 2026-12-08 05:09Z (chain_r02); the chain stopped during views_key after 2 views, and the remaining views plus the 13 official sp_render views were rendered by a resume chain on the saved asset (views_all --skip-existing, then sp_render; finished 07:33Z).
- **Stats:** `r02/build_summary.json`, `r02/inspect_bounds_r02.json`, `r02/fresh_open_check.json`.
- **Renders:** `r02/*.png` (13 official sp_render views, 1200 px, 32 samples); `r02/views/` (30 views: 9 matched exterior, 19 interior, 2 glazing close-ups, 2 plan cutaways; scale 0.7, 24 interior / 20 exterior samples, denoised) with `render_meta.json`; `r02/comparisons/` (reference | render sheets, and 50/50 overlays for matched views with the same aspect ratio).
- Review ids below (W1, S1, M1, I1, L1, T ...) are the deduction ids of `review_r01/result.json`. "Measured" means a dimension taken from `research/second_pass/buildings/hovde_hall/second_pass_findings.md` where that file gives a source and method; everything else is an estimate.

### Exterior changes

1. **End faces (W1, W2, S1, M1; checklist 24).** Six bays per floor instead of five. Outer bays 1 and 6 in brick (stone sills, flat brick jack-arch lintels with carved keystones at F01 and F02, no architrave; research answer 7); a limestone frontispiece over bays 2-5 between five 0.76 m colossal pilasters (no corner pilasters), triangular F01 hoods over sunk aprons, finials; a limestone G storey across the full width with twin recessed doors in bays 3-4 (1.44 x 2.52 m, CAD plan) at the ends of the main corridor and one bronze lantern on the centre pier. Bay and pilaster centres from the CAD plan; F01/F02 window heights estimated from pbuildings 405 (+/- 0.3 m).
2. **NE front pavilions (W3, S2, M4; checklist 25).** Three G windows and no door (Debris 25666 via `second_pass_findings.md`); limestone between the outer pilaster edges from the G storey to the belt course, brick at F03 only; F01 triangular hood in the centre bay and flat shelf hoods in the outer bays.
3. **Rear wings (W4, S5, I1).** Windows at G and F01 in the bay next to each stair bay. The stair-bay entrances are raised to the G-F01 half-landing in a limestone surround, reached by an exterior flight with a railing (2019 rear capture). SE Staff Entrance and NW rear pavilion per research answer 8.
4. **Rear central projection (W5, S4, M2; checklist 26).** Rebuilt per research answer 7 (LiDAR 2018, CAD plan, pbuildings 404, 2019 Street View): 1-bay flanks of plain ashlar at G with one 1.30 m recessed slot holding the F01 and F02 windows and a red-brown brick spandrel, blank ashlar at F03; a 3-bay bump with the same slots between four limestone pilasters; attic windows in the frieze over the bump bays (ZAT 12.35-13.95); rear entablature 14.45-16.13 (LiDAR); the rear pediment's tympanum and rakes step forward over the bump, with the oval oculus on the stepped face and an acroterion; apex 19.55 on both fronts (LiDAR). Slot depth 0.11 m per the research; brick margin widths estimated.
5. **Portico doors (W6).** Glazed metal-framed leaves with grilled transoms, carved door hoods and a pediment hood over the centre door.
6. **Acroteria (S6).** Carved anthemion on the portico pediment.
7. **Stair foot (S3, partly).** A low limestone block each side with a dark name plaque on its plaza face (Herzog 2016-02 crops, Tyler 2013; size estimated at 64 px/m from the 12.6 m stair width). The lantern piers seen in 2013 and 2015 are absent in December 2016 (research findings) and are not modelled.
8. **Rooftop units (P1).** Read from the World Imagery aerial (LiDAR 2018 shows about 1 m units near u -5, 10, 40, 45): SE deck 4 boxes, 2 round units and 2 vents between u -10.3 and 12.0; NW deck 1 box, 1 round unit and 1 vent between u 39.4 and 46.6; four low tapered-insulation crickets (positions and sizes estimated from faint diagonal lines on the aerial).
9. **Brick and tile colour (M3).** Warmer red-brown brick, a closer mortar colour and a deeper terracotta tile (c899b17c). Daylight views in `render_views.py` use the official sp_render tone settings (Standard view transform, exposure -0.4, sky 0.6, sun 2.6) so that the brick keeps its colour; r01 used AgX with a stronger sun, which washed the red out to pink. Compare in the matched-view sheets in `r02/comparisons/`.
10. **F01 Elliott Hall bridge doorway (L2, partly).** A double door filling the 1.39 m centre slot of the rear bump at F01, head 2.48 m above the floor, with an interior architrave. Estimate: the doorway is hidden inside the bridge enclosure in every photo, and the research estimate of about 1.8-2.0 m would cut the pilasters. The bridge itself is outside the asset scope and is not modelled.

### Interior changes (estimates unless stated; see `interior_layout.md`)

11. **Trustees' Room (T, IM1; checklist 27).** Reeded vertical-board panelling with fluted pilasters, a ledge with a row of small framed portraits, one centred double door, three bowl uplighter pendants on the centreline, wooden armchairs with low leather backs (pada 179/196/197). The wall screens are off; microphone tallies are non-emissive; the unsourced acoustic panel and gold seal are removed.
12. **President's office (P, IM2).** Walnut panelling with reeded strips, a large framed painting, a pedestal desk with drawers and brass pulls, a swivel chair, sage-upholstered walnut guest chairs (puhistphot 422), a cushioned sofa and lounge chair on tapered legs, a round walnut coffee table, US and Purdue flags hanging in folds on brass poles. The first-pass fireplace block is removed (no photograph of a fireplace was found).
13. **F01 lobby (Lobby).** Plain plaster ceiling with a cornice instead of the r01 coffers; the first-pass floor seal is removed; a portrait of John Purdue (1942 Trustees' minutes: hung "in the main lobby"; the sitter is a generic likeness, not a copy of a known painting) and a 1975 dedication plaque of Frederick L. Hovde (campus_db_132; a bronze tablet with a relief medallion on the lobby face of the SE corridor pier; form and position estimated).
14. **F02 corridor (Corridor; checklist 28).** A row of framed portraits of past presidents along the corridor walls outside the executive offices.
15. **Stairs (L1).** G-F01 side flights in the side wells of the main stair hall, so the main stair reaches G as the BEP describes; the secondary stairs are dog-leg stairs from G. No central G-F01 flight is modelled (estimate).
16. **G corridor ends (L3).** End bays with the twin doors of the end faces at both ends of the G corridor.
17. **Elevator and restrooms (L4).** An elevator in a foyer at the HOVD7 position and restrooms on every floor (positions estimated; the BEP mentions "the building's elevator").
18. **HOVD 200 reception (L5).** Laid out from the March 2026 photograph (`sources/oep_aed_hovd_200_2026.jpg`): dark bronze glazed entry with the left leaf open and an AED sticker on the closed leaf, a "200 / Office of the President" sign, a faceted wood counter, chairs and a side table against the right-hand wall, framed pictures, a display screen and a wall clock. Deviations: the photo shows no glass screen on the counter, which contradicts `interior_layout.md` line 132 (the model follows the photo); the room keeps the two front windows of the exterior bay, which the photo does not show; the room is wider than the photo suggests. The `i_recep_photo` camera is an estimate (eye 1.45 m, about 1.35 m inside the glass, pitch -18 deg, yaw 7.5 deg left of the room axis, from the threshold, chair-leg and wall-line positions in the photo).
19. **Wainscot and trim (IM3).** Wood wainscot and trim in the corridors (1936 specification: "interior wood trim, wainscoting").
20. **Lighting.** Light panels and hidden point lamps in the main stair hall, under the landing, in the side wells, on the gallery soffits and in the secondary stairs, which rendered almost black in the r02 test build; two ceiling lamps in the reception.

### Render-side changes

21. **Street View cameras refitted** (m_rear2019, m_se2017, m_nw2009) by least-squares fits to photo point correspondences (scratch tool `fitcam.py`; rms 5.2 / 2.9 / 4.2 px). This resolves the r01 "Remaining uncertainties" item on matched cameras. New interior views: i_recep_photo, i_end_bay, i_foyer_elev, i_restroom, i_bridge_door, i_g_side_stair; glazing close-ups g_rear_projection, g_rear_entrance.

### Remaining deviations and uncertainties

- Rear pediment rake 21.7 deg (LiDAR 22.7 deg): the rake springs from the cornice corner at 16.13 because the rear cornice is lower than the front one.
- Bridge doorway width 1.39 m (estimate; see 10); the bridge is not modelled.
- Rear bump G windows: sizes estimated.
- Stair-foot lanterns not modelled (absent in December 2016).
- NW roof deck: three units, against "about four units per deck" in the r01 review; the units follow the aerial as read, and the crickets are estimates.
- Removed first-pass fittings with no photographic support: lobby floor seal, lobby coffers, President's fireplace.
- The John Purdue portrait and the presidents' portraits are generic sitters.
- Interior plan: still an estimate apart from the Trustees' Room, the President's office finishes, the office doors and the HOVD 200 reception.
- Level B (basement) is documented in `interior_layout.md` and not modelled (brief 1.5).

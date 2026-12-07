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

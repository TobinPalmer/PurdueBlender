# Potter Engineering (potter_engineering): second-pass change log (Rossen batch)

Coordinates are asset-local metres (+X east, +Y north, z above grade; F1 at +0.61). Evidence labels per object are stored
in the custom property `rossen_sp_evidence` and summarised in `r01/build_report.json`.

## r01 (2026-12-07)

- **Asset SHA-256:** `13f74122cf42d254cd7c7dcdd4c749ffd827da8e69ffee6980b120a7954817ef` (1,662,306 bytes, compressed).
  Exact copy: `cache/potter_engineering/assets/r01_13f74122cf42.blend` (SHA verified after the copy).
- **Base asset:** first pass, SHA-256 `db9c22c8cd12012120e3a020dd0d901db4248feed1156f0235ddf4a2ce92dc3f` (first-pass grade 8.0),
  recoverable from git history; the builder opens it, keeps the scene `Building_potter_engineering`, the collection
  `Asset_potter_engineering`, the root `AssetRoot_potter_engineering` (identity) and the 33-object room-205 lab vignette
  (re-parented to the root, world transform kept, raised 3 mm onto the new level-2 slab), and **replaces** every other
  first-pass object (466 objects removed, including the first-pass `POTR_Official_864_Structural_Envelope` object).
- **Builder:** `modular/buildings/build_potter_engineering_second_pass.py` with the modules in
  `modular/buildings/second_pass/` (`_lib`, `_ext_a`, `_ext_b`, `_int_a`, `_int_b`, `_int_c`); per-revision single-file
  snapshot `modular/buildings/build_potter_engineering_second_pass_r01.py`. Deterministic, headless, Cycles-safe materials.
- **Linked libraries:** none to remove (the base had none). No external images. Fresh-open check: `r01/fresh_open.json`.
- **Result:** 174 objects (140 second-pass objects, the 33 kept vignette objects and the root; 172 meshes),
  227,058 vertices, 57,607 faces, 44 materials. World bounds x 0.36..58.804, y -8.065..59.37, z -4.36..19.4
  (manifest: x 0.015..58.872, y -8.037..59.395, z -4.064..15.5). The z maximum is the LiDAR penthouse (parapet 18.9 m)
  and its rooftop equipment, which the first pass did not have (item 1); z min is the basement slab underside. x max is
  the SE entrance canopy; the east fins sit on the GIS face line x 58.3 (item 19).

### Exterior (what changed and why)

| Part | r01 construction | Evidence |
| --- | --- | --- |
| Precast facades N/E/S/W | Deep cream precast fins on the face line, horizontal bands and a coping (14.2-14.3), panels recessed 0.41-0.71 m; module counts N 18, E 30, S 14, W 14 + south-projection strip 2 (spacing = span / count) | plan fin ticks (registered 2016 plans), study text 5'-4" modules, street-view obliques (items 3, 13) |
| Windows | Two rows only (F2 5.65-6.25, F3 9.90-10.50), 0.85 x 0.60 m units with dark bronze frames, glass 0.51 m behind the face, precast hoods above | study text (5.4 sf windows), sv_north_panels_2017, archives_166 (items 3, 12) |
| F1 storey | Red-brown brick with small square windows on N/E/W; storefront on the south face; brick piers on the F1 bay rhythm | photos, 2016 first-floor plan |
| Stair towers | D-shaped brick towers NE and SE, 3 floors, roof 13.5, coping 14.3; narrow vertical slots NE at 20/45 deg, SE at 300/330 deg | LiDAR 2018 heights, photos (items 2, 16) |
| Roof and penthouse | Membrane at 13.41; T-shaped penthouse from LiDAR (strip x 27.3-39.9, y 11.0-43.0, roof 18.3, parapet 18.9; west arm x 15.0-27.3, y 31-39, roof 17.2, parapet 18.0); rooftop equipment | LiDAR 2018, 2016 penthouse plan (item 1) |
| Entrances | NE entrance 1H03: full-height brick bay x 52.7-58.3 with thick precast canopy over dark glazed doors and steps; SE entrance 1H02 with canopy, storefront, steps and rails | archives_166, sv_north_entry_2017, sv_southeast_entry_2017, plans (item 8) |
| NW loading dock | One-storey canopy (roof 4.8-4.9, parapet 5.3) with deep paneled cream fascia over an open dock, yellow bollards; full-height wall at y 42 | LiDAR, study photo study_loading_dock (item 7) |
| NW lean-to | Red standing-seam sloped metal enclosure x 18.5-22.5, y 51.75-55.1 (~2.4 m at the wall to ~1.2 m) | sv_north_panels_2017, sv_northwest_loading_2017, LiDAR (item 6) |
| West plaza deck | At-grade deck over basement rooms B047-B049 with parapet rail and skylight/planter boxes (GIS footprint kept) | LiDAR, 2016 basement plan (items 4, 15) |
| SW stair 1S05, foundations | Rounded SW stair; below-grade concrete walls around the basement | plans, GIS footprint |
| Planting | Low procedural shrub beds along the base (never in front of the facade openings) | photos (beds visible); sizes estimated |

### Interior

- **Levels:** basement -4.06, mezzanine -1.72, F1 0.61, F2 4.88, F3 9.14, roof 13.41 (ceilings 2.75 m above each floor).
- **Structure:** slabs per level clipped to the walls, acoustic ceilings with light panels (emission 1.2; extra panels on the
  0.61 m ceiling module in corridors and narrow rooms), mezzanine M060 steel deck in B060A with library stack shelving,
  stairs in both D towers (landing and door lights) and in the plan shafts 1S03, 1S04, 1S05 and 4S04, the basement-to-
  mezzanine stair MS04, elevator shafts with doors (1E01 basement-F3, 1E02 basement-mezzanine-F1).
- **Partitions:** hand-traced from the registered 2016 plans (about +/-0.5 m), one door per room on its corridor wall (door
  positions estimated). See `research/second_pass/buildings/potter_engineering/interior_layout.md`.
- **Signature spaces:** K. S. Fu Room 234 (50 seats at tables facing a projection screen on the west wall), Malott Commons (lounge in the east lobby 1H01; location is
  an estimate, item 11), room 141 POTR lab (12 workstations and a meeting table; item 10), the kept room-205 lab vignette,
  and furnished rooms behind the windows. Furnishing is an estimate except where the sources name the use.

### QA

- **Coplanar faces:** new resolver in `_lib` clips coincident same-facing faces between boxes. Float32 vertex noise tilts a
  thin face's normal, so the plane offset was measured with an area-weighted float64 mean normal per normal group
  (tolerance 0.5 mm). Coplanar same-facing overlap pairs (Cycles black-patch source): 188 (first build) -> 27 -> 9 -> 8 in r01
  (`coplanar_analyze.py`; the NW lean-to end caps were moved inside the side walls in the builder).
  Remaining: downward faces at z 0.61 (invisible) and sub-0.03 m2 overlaps between sloped rail sides and their posts.
- **Fresh open:** SHA matches; scene, collection and root present, root at identity; 174 objects (172 meshes); no linked
  libraries, no external images, no objects without a material.
- **Renders:** planned for `r01/` (13 official views, a `grade/` copy, `details/`, `comparisons/`, `before_after/`,
  `render_meta.json`), but never finished. The r01 render session was killed at ~13:07Z (user cancel of all agents) after 5
  official views, which stay in the cache only. r01 was superseded by r02 (brief 1.5) before any review.

### Evidence used

2016 Potter Center study (floor plans registered to the local frame, text: modules, window size, mezzanine heights),
LiDAR 2018 (heights, penthouse, dock, deck), Esri World Imagery, the verified GIS footprint (FID 864), six 2017 street-view
screenshots, Purdue e-Archives photo 166, the Purdue exterior photo, the 2016 study photos (terrace panels, ramp, loading
dock) and the SMART Lab facilities page. Index: `reference_index.json`; viewpoints: `viewpoint_log.json`.

### Remaining uncertainties

- East face line x 58.3 vs LiDAR returns to ~59.2 (item 19); module spacing <= 1.5%, east count +/-1 module (item 13).
- Window heights +/-0.3 m (item 12); lean-to slope (item 6); dock canopy depth +/-0.3 m (item 7); deck rail height +/-0.5 m (item 4).
- West face of the south projection and hidden tower sides have no photo (items 5, 16).
- Partitions +/-0.5 m, door positions, furnishing, Malott Commons location and the present use of room 141 are estimates.

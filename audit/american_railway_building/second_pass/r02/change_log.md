# american_railway_building r02: change log

- **Revision:** r02 (exterior-only mode, brief 1.6). Builder: `modular/buildings/second_pass/build_american_railway_building_second_pass.py` (frozen copy `..._second_pass_r02.py`).
- **Asset SHA-256:** `d3daff2cde170e842a3b2509231e2f0787f640d3e5be812c22a0643ab7e7051d` (cache copy `cache/american_railway_building/assets/r02_d3daff2cde17.blend`). Built 2026-12-08 00:58-01:55Z in one chained job (builder + `tools/chain_rev.py`): fresh-open check [fresh_open_check.json](fresh_open_check.json) (314 objects, 313 meshes, no libraries, no images, 0 objects without material, AssetRoot identity, bounds z 0-9.66), the 13 official views in this folder, matched views and close-ups in `cache/american_railway_building/dev/r02_final/`, comparison sheets in [comparisons/](comparisons/).
- **Starts from:** the r00 baseline cache copy (SHA check), as r01. Interior objects kept unchanged (291 first-pass objects).
- **Addresses:** every finding of the r01 primary review ([review_r01/result.json](../review_r01/result.json), exterior 8.80, failed gate `no_unresolved_material_discrepancy`).
- **Research inputs:** RESEARCH ANSWERS 1-6 of the research lead (`research/second_pass/buildings/american_railway_building/findings_r02_requests.md`, commit 405cde47), sources S10-S16 in [reference_index.json](../reference_index.json). "Answer n.m" below means item m of RESEARCH REQUEST n in that file.

## Changes, with evidence

| # | r01 finding | r02 change | Evidence (measured unless marked) |
| --- | --- | --- | --- |
| 1 | Frieze belts missing (high; gate) | New `RAILX_Frieze_Belts`: lower band z 6.68-7.03 in vertical running bond (procedural brick rotated 90 deg, 0.0715 m columns, 0.2032 m units) between the corner blocks on all four faces, with dark joint-shadow strips at 6.668-6.680 and 7.030-7.042; upper belt: stretcher course z 7.615-7.695 (units 12 mm proud, 0.2032 m pitch) under a rowlock course z 7.705-7.83, shadow lines at 7.605-7.615 and 7.695-7.705; continuous round the building | S05 corner B dark-line profiles (tools/frieze_zoom.py): 7.82-7.83, 7.69-7.70, 7.61, 7.03-7.04, 6.67-6.68; course pitch 0.070-0.073 m. Unit pattern from S05 9x and S03 6x zooms (frieze_courses.py). Continuity: S03, p.104, S01; NW: Answer 1.2 (S11) |
| 2 | SE storefront wrong (high; gate via D04) | New `store` opening: frame u 6.62-9.06 (2.44 m), head 2.35; fixed sidelights 6.67-7.41 and 8.38-9.01 with bottom rails; single door leaf 7.47-8.32 with an offset pull on its left stile; mullions at 7.44 / 8.35; soldier lintel u 6.40-9.25 | S05 4x crop with a u-ruler projected from the fitted S05 camera (frieze_part3.py): frame right edge 9.05, mullion band 8.23-8.39, pull ~7.5, lamp plate 9.18, lintel end 9.23. Left side confirmed by Answer 4.1 (S10 leaf-off: left mullion plumb with the Arch 3 jamb 7.435, left jamb 6.57-6.62) |
| 3 | Lamps at the frame edges; fixture | Barn lights: round wall plate, gooseneck tube arm, convex dome shade (max r 0.150, white underside disc r 0.142); SE plates at u 6.44 / 9.19, plate centre z 1.92; the SW pair uses the same fixture (plate z 1.89) | S05 4x (plate u 9.18, shade top ~2.0, rim ~1.8); S03 (dome shades). Shade size: r02d S03 crop comparison showed the shades 1.3-1.4x too wide; ~0.30 m across from S10 / S11 / proof sheet proportions (**estimate**) |
| 4 | Keystones tapered (medium) | Rectangular 0.22 m keystones from the crown up to the band bottom 6.675, 0.035 m proud | p.104 x3 (width ~0.22 m); S05 keystone tops 6.673; Answer 1.1 (S11, NW) |
| 5 | Corner blocks too big (medium) | 0.33 m per face (was 0.46), z 6.675-7.095 (was 6.77-7.18), 0.02 m proud | S05 corner B zoom with a z-ruler; S03 v2 corner C bottom 6.67 |
| 6 | Tablet: sans-serif, one slab (medium) | Tablet z 7.12-7.58, three stones with recessed joints at 2.704 / 4.386 m from the left end: 'AMERICAN RAILWAY' / 'ASSOCIATION' / 'BUILDING'; serif capitals 0.32 m in Palatino Linotype (converted to mesh, font datablock removed) | S03 fit (tablet z; joints by camera ray); p.104 x3; Answer 5.3 (S11 joints at 47.3 % / 76.6 %: within 1.5 / 3.5 cm of r02; tablet z 7.11-7.60) |
| 7 | Date blocks (part of the tablet finding) | Both blocks 0.41 x 0.29 m at z 5.96-6.25, centred on the upper window axes u 1.91 / 6.37; **both** inscribed '1926' (same serif, 0.18 m high) | Answer 5.1-5.2 (S11 grazing sun, S10, S12 brick count: 2 stretchers x 3.5-4 courses, centred +/-0.01 m); I checked both inscriptions on S10, S11 and the proof sheet. Letter height scaled from r01's S03 value (**estimate**) |
| 8 | Brick uniform, mortar near-white (medium) | Mortar mid-grey (0.40, 0.39, 0.37) linear, Mortar Size 0.0042; per-unit ramp of four unit classes; the modelled soldier and rowlock units use the same classes with near-flush joints. r02e: unit colours and ramp stops scaled R x1.03, G x1.10, B x1.14 (less saturated red) | S03 overcast close range (unit classes ~20/17/40/21 %), S05 sun; r02d S03 colour boxes (photo/render linear ratios R 1.05-1.17, G 1.16-1.23, B 1.21-1.30) |
| 9 | Pale 0.20 m base strip (low) | Soldier water table: concrete edge z 0-0.05 and a soldier course z 0.05-0.26 (0.21 m) on all four faces, not across the SE storefront (u 6.62-9.06) or the SW door (W/2 +/- 0.78) | Answer 1.2 and 4.4 (S10, S11: 3 courses ~0.21 m, z 0.05-0.26); my zoom sheet `dev/r02d/zoom_base_s10_s11.jpg`. NE face by symmetry (**estimate**) |
| 10 | Fence too tall, near-black (low) | Slats 1.95 m, posts 2.02 m; SE gate and SE return to corner B khaki (0.20, 0.15, 0.09); NW run and a new NE end run in dark pickets (0.025 m at 0.11 m pitch, `fence_dark`) with dark posts | Answer 2.2-2.3 (S05: NE window heads above the fence; S10, S03, S15: khaki gate on the SE, dark picket fence on the NE/NW returns) |
| 11 | Roof equipment approximate (low) | The two r01 light-grey vents replaced by two dark pipe vents (r 0.11, 0.40 m above the membrane, flashing boots) at building-frame (-2.008, -0.201) and (1.303, -0.431), and a low drain flange with a strainer dome at (-6.188, -0.411) | Answer 3.1-3.3 (S14 3-inch ortho, 4-corner homography +/-0.12 m: u_from_SW 5.92 / 9.23, v_from_SE 3.94 / 3.71, drain 1.74 / 3.73; no hatch or rooftop unit; S15 2025 unchanged) |
| 12 | Docs: frieze not listed, D04 wrong, p.104 NW not cited (high; gate) | discrepancy_checklist.md: D04 resolved, D16-D22 added in r02, D03, D08-D10, D13-D15, D17, D19-D22 updated with S10-S16, new D23 (NW louver) and D24 (SE pad). coverage_matrix.md: S10-S16 table | this folder |
| 13 | (new evidence) NW frieze louver | New `RAILX_NW_Frieze_Louver`: u_NW 13.605-14.015 (0.41 m, centred on 13.81 from corner A), z 7.10-7.60; dark backing, 0.03 m frame, 8 sloped blades | Answer 1.4 (S11, proof sheet: ~0.41 m x 0.50 m, z 7.10-7.60). My S11 brick count gives 0.34-0.36 m wide (see Uncertainties) |
| 14 | (new evidence) tablet border | Raised flat margin 0.038 m wide round the three-stone tablet, split at the two joints | Answer 5.3 (S10, S11: ~3.5-4 cm margin round all four edges) |
| 15 | (new evidence) SE landing pad | Concrete pad u 6.54-9.14 (2.60 m) x 1.68 m deep, 0.02 m thick at grade, with a dark mat 1.50 x 0.90 m in front of the door | Answer 4.3 (S10, S14: ~2.6 x 1.7 m, mat ~1.5 x 0.9 m) |

## Not changed, and why

- The SW frieze louver of p.104 / S12 was bricked in during the 2017 renovation (S10, S11; Answer 1.4), so it is not modelled (D21).
- The NE wall below the 1.95 m fence is in no photograph: plans plus symmetry (D09). NW bays 1-4 follow bays 5-6 (S11) and the SE face.
- Roof membrane: flat at the LiDAR median 9.25 m. The measured fall (Answer 3.4: ~9.16 m along SE to ~9.33 m along NW) is not modelled; it is hidden behind the 9.66 m parapet in every ground view.
- Yard equipment: generic condensing units on a pad (estimate; Answer 2.5).
- The bronze canopy at the far right of S05 belongs to the ME building (Answer 2.4): not modelled.
- Landing pad curb: S10 shows ~0.12-0.15 m of exposed curb at the mulch bed; the model's grade is flat at z 0 and nothing may go below z 0, so the pad sits at grade.
- Interior: untouched (exterior-only mode).

## Uncertainties

- The unit pattern of the lower frieze band and the rowlock/stretcher split of the upper belt are read from photo zooms at 0.01-0.02 m/px; belt heights +/-0.01 m.
- The tablet's letterforms are a Palatino-family stand-in for the carved Roman capitals.
- NW louver width: 0.41-0.43 m (research lead) against 0.34-0.36 m (my brick count on S11); 0.41 m modelled.
- Lamp shade size (~0.30 m across) and the '1926' letter height (0.18 m) are estimates.
- Water table height +/-0.02 m; roof vent and drain positions +/-0.12 m (S14 homography).

# american_railway_building r02: change log

- **Revision:** r02 (exterior-only mode, brief 1.6). Builder: `modular/buildings/second_pass/build_american_railway_building_second_pass.py` (frozen copy `..._second_pass_r02.py`).
- **Asset SHA-256:** ASSET_SHA_PENDING (cache copy `cache/american_railway_building/assets/r02_<sha12>.blend`).
- **Starts from:** the r00 baseline cache copy (SHA check), as r01. Interior objects kept unchanged (291 first-pass objects).
- **Addresses:** every finding of the r01 primary review ([review_r01/result.json](../review_r01/result.json), exterior 8.80, failed gate `no_unresolved_material_discrepancy`).

## Changes, with evidence

| # | r01 finding | r02 change | Evidence (measured unless marked) |
| --- | --- | --- | --- |
| 1 | Frieze belts missing (high; gate) | New `RAILX_Frieze_Belts`: lower band z 6.68-7.03 in vertical running bond (procedural brick rotated 90 deg, 0.0715 m columns, 0.2032 m units) between the corner blocks on all four faces, with dark joint-shadow strips at 6.668-6.680 and 7.030-7.042; upper belt: stretcher course z 7.615-7.695 (units 12 mm proud, 0.2032 m pitch) under a rowlock course z 7.705-7.83 (units ~0.0625 x 0.116 m), shadow lines at 7.605-7.615 and 7.695-7.705; continuous round the building | S05 corner B column dark-line profiles (tools/frieze_zoom.py): 7.82-7.83 (cornice shadow), 7.69-7.70, 7.61, 7.03-7.04 (band top), 6.67-6.68 (band bottom); course pitch 0.070-0.073 m. Unit pattern from S05 9x and S03 6x zooms (frieze_courses.py, cache dev/zs5_upperbelt9x.jpg, zs3_upperbelt6x.jpg). Continuity: S03, p.104, S01 |
| 2 | SE storefront wrong (high; gate via D04) | New `store` opening: frame u 6.62-9.06 (2.44 m), head 2.35; fixed sidelights 6.67-7.41 and 8.38-9.01 with bottom rails; single door leaf 7.47-8.32 with an offset pull on its left stile (u ~7.5, z 0.85-1.15); mullions at 7.44 / 8.35; soldier lintel u 6.40-9.25; base line and cutter updated | S05 4x crop with a u-ruler projected from the fitted S05 camera (frieze_part3.py; cache dev/zs5_storefront_uruler.jpg): frame right edge 9.05, mullion band 8.23-8.39, pull ~7.5, lamp plate 9.18, lintel end 9.23. Left side (6.62 / 7.44 / 6.40 / 6.44) from the same projection of the reviewer's crop; agrees with the right side to 1-2 cm |
| 3 | Lamps at the frame edges; fixture | Barn lights: round wall plate, gooseneck tube arm, domed shade with a flared rim and a white underside; SE plates at u 6.44 / 9.19, plate centre z 1.92; the SW pair uses the same fixture (plate z 1.89, shade mid ~1.90 as the S03 fit) | S05 4x (plate u 9.18, shade rim ~1.8, arm top ~2.1) |
| 4 | Keystones tapered (medium) | Rectangular 0.22 m keystones from the crown (bottom follows the intrados) up to the band bottom 6.675, 0.035 m proud; rowlock skip angle 0.115/r1 | p.104 x3 (width ~0.22 m); S05 keystone tops 6.673 |
| 5 | Corner blocks too big (medium) | 0.33 m per face (was 0.46), z 6.675-7.095 (was 6.77-7.18), 0.02 m proud | S05 corner B zoom with a z-ruler (SE extent u 15.51-15.855; bottom on the band bottom); S03 v2 corner C bottom 6.67 |
| 6 | Tablet: sans-serif, one slab (medium) | Tablet z 7.12-7.58 (was 7.20-7.62), three stones with recessed joints at 2.704 / 4.386 m from the left end: 'AMERICAN RAILWAY' / 'ASSOCIATION' / 'BUILDING'; serif capitals 0.32 m (~70 % of the tablet) in Palatino Linotype (Windows system font, converted to mesh, font datablock removed), one condensing factor for all three stones, each word centred on its stone | S03 fit (tablet right end 7.087-7.504; course count); S03 v2 ray/plane joints u 3.894 / 5.576 on the fitted tablet 1.19-6.87; p.104 x3 (no joint between AMERICAN and RAILWAY; serifs on A, M, E, R, N) |
| 7 | Date blocks (part of the tablet finding) | 0.42 x 0.33 m at z 5.945-6.275 over the upper rect windows (u 1.91 / 6.37); '1926' in the same serif, 0.205 m high | S03 fit: '1926' u 6.146-6.556, z 5.94-6.32; plain block u 1.567-2.003, z 5.93-6.26 (its centre is 0.125 m off symmetry at the far end of the fit; symmetry used, estimate) |
| 8 | Brick uniform, mortar near-white (medium) | Mortar (0.36, 0.35, 0.33) linear in the brick shader and the unit-course backing (was 0.45/0.43/0.40); Mortar Size 0.0042 (was 0.0055); per-unit ramp of four unit classes (in the builder since d51b9c9) | S03 overcast close range (unit classes ~20/17/40/21 %), S05 sun; S03 colour boxes (dev_batch) |
| 9 | Pale 0.20 m base strip (low) | Replaced by a thin dark grade line 0-0.05 m | S03 / S05: brick runs down to the mulch |
| 10 | Fence too tall, near-black (low) | Slats 1.95 m, posts 2.02 m, bronze/khaki (0.20, 0.15, 0.09) linear; gate sign lowered to 1.15-1.55 | S05: NE ground window heads and lintels visible above the fence; light bronze/khaki slats |
| 11 | Roof equipment approximate (low) | Unchanged, kept as a labelled estimate (D15) | no better aerial found |
| 12 | Docs: frieze not listed, D04 wrong, p.104 NW not cited (high; gate) | discrepancy_checklist.md: D04 reopened and resolved from S05, D16 frieze belts, D17 tablet, D18 corner blocks/keystones, D19 lamps, D20 date blocks, D21 vent, D22 brick; D07, D08 (p.104 NW), D10, D14, D15 updated. coverage_matrix.md: p.104 NW oblique, frieze row, fence | this folder |

## Not changed, and why

- The louvred vent left of the tablet in p.104 (pre-2015) is absent in S03 (2026), so it is not modelled (D21).
- NW and NE treatments stay mirrored from SE / SW (D08, D09): p.104 confirms the NW counts and continuous trim only.
- Interior: untouched (exterior-only mode). No interior object was hidden or moved beyond the r01 glazing-support fixes.

## Uncertainties

- The unit pattern of the lower band (vertical running bond) and the rowlock/stretcher split of the upper belt are read from photo zooms at 0.01-0.02 m/px; the belt heights are measured to about +/-0.01 m.
- The storefront's left edge and left mullion come from the projection of the reviewer's crop coordinates, not from my own u-ruler crop (the right side agrees to 1-2 cm).
- The tablet's letterforms are a Palatino-family stand-in for the carved Roman capitals; the joints are measured, the letter height is within both estimates (60-72 % measured, 70-80 % reviewer).
- The plain date block's u uses symmetry (see row 7).

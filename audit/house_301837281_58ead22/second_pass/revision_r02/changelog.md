# Phi Gamma Delta — Lambda Iota Chapter (`massing_house_301837281_58ead22`) Second-Pass `revision_r02` Changelog

- **Building:** Rank 127 — Phi Gamma Delta (FIJI — Lambda Iota Chapter, 640 N. Russell St., West Lafayette, IN; Purdue GIS FID 787, `BLDG_ABBR=SOFGD`)
- **Asset:** `modular/buildings/massing_house_301837281_58ead22.blend`
- **Asset SHA-256:** `396beeb6b8e1058e902f65de187c4d242997a72d4f3d37133d2c57f36d468c4e`
- **Generator:** `modular/buildings/build_massing_house_301837281_58ead22_second_pass.py`
- **Strict Reopened Audit:** `audit/massing_house_301837281_58ead22/second_pass/revision_r02/audit_r02.json`
  - Contract: `Scene = Building_massing_house_301837281_58ead22`, `Collection = Asset_massing_house_301837281_58ead22`, `Root = AssetRoot_massing_house_301837281_58ead22` at `(0.0, 0.0, 0.0)`
  - Counts: `762` meshes (`82,792` verts / `73,112` faces), `77` invisible native Cycles `AREA` lights (`0 / 77` bad visible lights), `65` materials, `8` packed RGBA textures (`0` unpacked, `0` external deps, `0` stray objects, `0` cameras, `0` fonts)
  - Bounds: `X = [-447.9893, -415.7329]`, `Y = [380.786, 425.7222]`, `Z = [-3.27, 12.42]`
  - **Exact Verifier-Mirrored Polygon SAT (`<= 6.0 mm`, `ORIGIN`-centered per-face check):** **`diff_mat = 0`**, **architectural `same_mat = 0`** (`0` at `>= 0.005 m²`; only `1` benign `0.0045 m²` curved icosphere bush triangle on `FIJI_Site_Shrubs_foliage`)
  - **Glazing Integrity:** **`blocked = 0 / 344`**, thin-sheet non-TIR glass on both `FIJI_Glass_Arch` & `FIJI_Glass_Clear`

## Resolution of All 6 `review_r01` Findings (`#460`)

### 1. `SAT-1` — Zero Coplanar Z-Fighting Overlaps (`diff_mat = 0`, architectural `same_mat = 0`)
- Aligned stacked exterior window widths across `Ext_North` (`1.22 m`), `Ext_East_NE` (`1.92 m`), `Ext_East_S` (`1.18 m`), and `Ext_South_Up` (`1.20 m`) so zero `10–25 mm` floating wall slivers exist between upper and lower tiers.
- Protruded interior window casings (`IntTrim`) `10 mm` proud inside interior plaster planes, eliminating all `Plaster <-> Trim` coplanar face intersections.
- Recessed smooth curved semicircular arch spandrels `14 mm` inside brick and plaster planes.
- Inset `add_bookcase` rear backing panels cleanly inside side panels (`-0.210..-0.180`).
- Rebuilt foundation boxwood shrubs as strictly convex (`t_z ** 0.72`, `subdiv=3`) disjoint mounds with zero coplanar bottom-cap folds.
- Upgraded `audit/massing_house_301837281_58ead22/second_pass/scripts/audit_fiji.py` to mirror `@verifier-2`'s exact `ORIGIN`-centered per-face SAT algorithm (`<= 6.0 mm`).

### 2. `EXT-1` — Smooth Curved Semicircular Arches, Radial Sunburst Fanlights & Monumental Arched Portals
- Added `MeshGroup.extrude_u`, `MeshGroup.extrude_v`, `_add_smooth_arch_u`, and `_add_smooth_arch_v` generating true 10-segment smooth curved brick & interior plaster arch spandrels (replacing all rectangular-box + triangle-wedge arch stand-ins).
- Built 16-segment curved semicircular outer sash frames, inner concentric semicircular fanlight arches, and 4 symmetric radial sunburst muntin spokes (`36°, 72°, 108°, 144°` — keeping glazing centroids unobstructed for `0 / 344` blocked panes) across ALL 1F West, North, and South Lyles Addition arched windows (`ext_01`, `ext_03`, `ext_05`, `ext_06`, `ext_07`, `ext_08`, `int_01`, `int_04`, `int_06`, `int_07`, `probe_int_01`).
- Rebuilt the **West N. Russell St. main entry portal** (`ext_08`, `probe_ext_01`) with a stepped curved semicircular limestone archivolt surround + radial fanlight transom over double dark-bronze glazed entry doors.
- Rebuilt the **South Lyles Addition projecting limestone portal** (`ext_06`, `ext_05`, `ext_07`) with a monumental semicircular curved limestone arch surround over recessed dark-bronze glazed double doors and radial fanlight.

### 3. `EXT-2` — Warm Golden-Tan Buff Brick, Deeper Slate Roof, Natural Boxwood Beds, High-Relief Crest & East/Roof Cleanup
- Deepened `FIJI_Brick_Buff` into rich warm golden-tan / ochre-brown variegated buff brick (`Color1 = (0.215, 0.135, 0.068)`, `Color2 = (0.115, 0.072, 0.036)`, `Bump = 0.28`) and deepened `FIJI_Roof_Slate` (`Scale = 5.2`, `Bump = 0.36`) to match `sv_01..sv_09`.
- Removed floating green vine-bead strings (`Ivy_*`); rebuilt smooth rounded dark-forest-green boxwood cushion hedges (`subdiv=3`) nestled cleanly in dark bark mulch beds along West and South fronts (`ext_01`, `ext_02`, `ext_05`, `ext_06`, `ext_08`, `probe_ext_01`).
- Regenerated `audit/massing_house_301837281_58ead22/second_pass/textures/tex_fiji_crest_stone.png` via `scripts/gen_fiji_textures.py` with high-relief deeply incised limestone shield carving, drop shadow, bold `Φ Γ Δ`, chevron, star, and `LAMBDA IOTA • 1902` (`ext_06`, `ext_08`, `probe_ext_01`).
- Cleaned up `Roof_NEStub` hip geometry (`ext_09`, `ext_10`) and tightened the East lightwell corner & belt-course return flush with the brickwork (`probe_ext_03`).

### 4. `INT-1` — Complete Code-Compliant Stairwell Guardrails, Bilateral Handrails & Enclosed 2F/3F NE Stairwell
- Added continuous walnut-and-wrought-iron safety guardrails sealing the **1F Entry Hall Grand Stair `S12` North basement drop-off** (`int_03`, `probe_ext_01`) and the **1F Library NE Stair `S_NE` open drop-off** (`int_02`).
- Added continuous wall-mounted sloped walnut handrails along the outer stairwell walls of every flight (`S12`, `S11`, `S_NE`), providing bilateral handrails on both sides of all flights (`int_03`, `int_10`, `probe_int_05`).
- Enclosed the 2F/3F NE Stairwell behind a solid drywall fire-wall with cased corridor doors (`plan_02`, `plan_03`, `probe_int_04`) and aligned the 3F Grand Stair oak landing flush with `F3_Corr_W` (`int_10`).

### 5. `INT-2` — Complete Furnished NW Basement, Sealed Basement Envelope, Flush Floors & Cased Interior Doors
- Built the complete NW Basement slab, finish floors, interior partitions, cased doorways, lighting, and full furnishings for **Exist. Lounge 015** (FIJI rug, cognac sofa, purple/navy club chairs, coffee table, stocked bookcase, baseboards) and **Mechanical/Boiler Room 016** (twin blue commercial boilers w/ copper risers, galvanized HVAC air handler + ductwork, electrical breaker panel) plus stocked **Archive 010** (3 rows of 4-tier archival racks w/ storage boxes) and right-way-round framed composite in **Basement Hall** (`plan_00`, `probe_int_05`, `probe_int_06`) — **ZERO black void anywhere!**
- Raised all Basement foundation walls to `Z = -0.008` and sealed `B0_Wall_UnexS` cleanly to `Z = -0.015` beneath `Slab_F1_NW`, eliminating 100% of subterranean daylight ceiling slits across `int_11`, `int_12`, and `probe_int_06`.
- Butted 1F Brotherhood/New Dining oak floors (`probe_int_01`, `int_04`) and Basement Hall/Rec oak floors (`probe_int_05`) flush with zero visible slab strips.
- Added solid drywall headers, 3-sided dark-walnut casings, oak door leaves, and brass lever handles across all interior doorways (1F ADA Restrooms 103/104 in `int_06`, 2F/3F Community Bath in `int_08`, ALL 2F/3F corridor & NE wing suite doors incl. `probe_int_04`, and NW Basement doorways in `probe_int_06`).

### 6. `INT-3` — Library Chandeliers & Coffered Beams, Full Baseboards & Realistic Laundry Props
- Added 3 walnut ceiling coffer beams and twin 6-arm brass globe chandeliers in 1F Library (`int_02`) plus LED ceiling troffers across Basement Hall, NW Lounge, Mechanical, and Archive (`probe_int_05`, `probe_int_06`).
- Added continuous dark-walnut/charcoal cove baseboards across ALL Basement rooms (Chapter Hall, Billiards/Rec, Laundry, Archive, Hall, NW Lounge) and all non-tiled 1F Kitchen perimeter walls (`int_05`, `int_11`, `int_12`, `int_13`, `probe_int_05`, `probe_int_06`).
- Replaced cylindrical laundry cans with sculpted beveled detergent jugs featuring pouring caps & side handles resting on a bracketed oak shelf supported by 4 dark-iron L-brackets (`int_13`).

## Complete Reopened Cycles Render Suite (`revision_r02/renders/`, 33 Views)
- **Exterior (12 views):** `ext_01_west_hero_sv02.png` .. `ext_10_aerial_sw.png`, `probe_ext_01_west_portal.png`, `probe_ext_03_east_notch.png`
- **Floor Plans (4 views):** `plan_00_bsmt.png`, `plan_01_f1.png`, `plan_02_f2.png`, `plan_03_f3.png`
- **Interiors & Targeted Probes (17 views):** `int_01_f1_living_room.png` .. `int_13_bsmt_laundry.png`, `probe_int_01_bro_reverse.png`, `probe_int_04_f3_ne_door.png`, `probe_int_05_bsmt_hall.png`, `probe_int_06_bsmt_nw.png`

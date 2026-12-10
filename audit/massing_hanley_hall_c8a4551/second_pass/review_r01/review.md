# Independent Second-Pass Visual & Technical Review (`review_r01`) — R152 Bill and Sally Hanley Hall (`HNLY`)

- **Building ID:** `massing_hanley_hall_c8a4551` (`1202 Mitch Daniels Blvd` · Facility `#163` · GIS `OBJECTID 310`)
- **Asset:** `modular/buildings/massing_hanley_hall_c8a4551.blend` (`2,596,734` bytes)
- **Verified SHA-256:** `8ed15ef87c6ad145c34812e4fcb11632a844a869b059b915f45fe15a688eac72`
- **Blender Version:** Blender 5.3.1 (`--background` fresh-open)
- **Reviewer:** `verifier-3` (Independent Visual Reviewer #3)
- **Verdict:** **REVISION REQUIRED — 7.35 / 10.0 (`accepted: false`)**
  - **Exterior Score:** `7.9 / 10.0`
  - **Interior Score:** `6.8 / 10.0`
  - **Overall Score:** `7.35 / 10.0`

---

## 1. Executive Summary & Fresh-Open Technical Audit (`inspection_report.json`)

**Strong Architectural Foundation:** `revision_r01` makes a massive leap over the single-mesh baseline, nailing the dual-grid `15.00°` hinge, true 1-story `V3` North Playground wing, `5:12` dark-bronze standing-seam hipped roof silhouette, recessed `-0.55 m` 3F clerestory behind cylindrical columns, SE cream metal spandrels, slender-pier limestone accent blocks, cantilevered `V4`/`V5` canopies, walkable 2F `V6` Fowler Skybridge collar, 1F East Lobby oak slat dedication wall (`SP-SRC-07`), MCDLS classrooms, Observation Corridor, and clean campus world-space contract (`Building_...` / sole `Asset_...` / identity `AssetRoot_...`, `Z_min = 0.000`, `X_max = -752.84`, `0` strays/visible lights/non-manifold/inverted/`0/6,527` exact BVH BFS floating at `18 & 25 mm`, `4 mm SAT = 0/0/0`, `8/8` portable packed RGBA, `0` flat 2-node/`TEX_WAVE`/Obj-`TexBrick`).

However, our independent Blender 5.3.1 forensic audit + **8 fresh Cycles Metal GPU verification probes (`review_r01/renders/r01_probe_*.png`)** + inspection of all 22 `revision_r01` renders against all 14 primary sources (`src_01`–`src_12`) uncovered **7 concrete, actionable findings (`R01-F01`–`R01-F07`)** that must be resolved in `revision_r02` before 10.0/10.0 acceptance.

---

## 2. Actionable Findings for `revision_r02`

### `R01-F01` [CRITICAL — Exterior + Interior] Open 3F North Inside-Corner Envelope Hole (`30` Leak Rays) & West Entry Vertical Seam Cracks
- **Evidence:** `r01_probe_ext_01_north_kink_3f_gap.png`, `r01_probe_ext_02_west_entry_corner_stairs.png`, `ext_04`, `ext_05`, `int_09`, `inspection_report.json` (`f3_hinge_open_exterior_rays = 30`).
- **Defect:**
  1. At the `15.00°` North inside corner (`X ≈ -765.5, Y ≈ -291.0, Z = 9.55..13.45 m`), a wide floor-to-ceiling open gap with zero glass and zero wall opens straight from the 3F interior to exterior sky & horizon (clearly visible both outdoors in `r01_probe_ext_01` and indoors at the far left of `int_09`), with a vertical dark brick seam crack right below it (`Z = 5.0..9.6 m`).
  2. Flanking the West Turnaround entry (`r01_probe_ext_02`), a full-height open vertical black crack separates `V3` from `V1a` (`X ≈ -796`) and a full-height exposed white drywall corner sliver runs along the `V1a`/`V1b` inside corner; a minor corner notch also appears at the 3F SW Nose NW corner (`ext_08` right).
- **Required Fix:** Seal the 3F North inside corner watertight with mitered clerestory glazing/mullion post & soffit return (`f3_hinge_open_exterior_rays == 0`), close the 2F brick corner crack below it, close the 3F SW Nose NW corner notch, and seal both vertical corner seams flanking the West entry.

### `R01-F02` [HIGH — Exterior / Tech] West Turnaround Stairs/Landing Drop-Off, `1` `6 mm` SAT Overlap & Missing 2F North Spine Windows
- **Evidence:** `r01_probe_ext_02_west_entry_corner_stairs.png`, `ext_04`, `ext_05`, `ext_08`, `src_03`, `src_05`, `inspection_report.json`.
- **Defect:**
  1. The left half of the `0.55 m`-high West Turnaround concrete landing drops straight off unguarded outside the sidelight window, and the black steel handrails slope diagonally atop flat horizontal brick cheek walls (`src_05` shows sloped limestone-coped brick cheeks + continuous guardrails).
  2. Independent plane-bucketed SAT caught **`1` `6 mm` coplanar overlap (`4.83 mm`, `4.41 cm²`)** in `HNLY_Exterior_LimestoneAndStairs` (`Mat_Limestone_Indiana` @ `[-795.981, -301.235, 0.0]`).
  3. `src_03` clearly shows continuous punched 2F windows running across the East half of the North Main Spine wall above `V3`, whereas `ext_04`/`ext_08` leave a ~14 m blank brick wall.
- **Required Fix:** Add a black steel landing guardrail along the `0.55 m` West drop-off and slope the limestone-coped brick stair cheek walls cleanly parallel to the handrails; eliminate the single `6 mm` SAT overlap (`4 mm & 6 mm SAT == 0/0/0`); add the missing 2F North Spine window bays matching `src_03`.

### `R01-F03` [MODERATE — Exterior / Tech] Ribless Triangular Roof Valley Facets, Pale Central EPDM Well & `285` Mirrored UV Faces
- **Evidence:** `r01_probe_ext_03_roof_ribless_triangles_epdm.png`, `ext_08`, `ext_09`, `src_08`, `src_09`, `inspection_report.json`.
- **Defect:**
  1. Both NE and NW triangular hip valley roof facets are smooth ribless metal (with 2 stray misaligned ribs on the NE triangle).
  2. The central recessed mechanical roof well (`V1c`, `Z = 15.20 m`) is pale light-gray/white instead of dark charcoal-gray EPDM matching `src_08`/`src_09`.
  3. `285 / 1,695` image-textured faces have negative/mirrored UVs (`Mat_Brick_Hanley [185]`, `Mat_Int_OakPlank [66]`, `Mat_Int_ACT_Ceil [28]`, `Mat_Int_RestroomTile [6]`).
- **Required Fix:** Add strictly parallel perpendicular-to-eave standing-seam ribs across both NE and NW triangular valley facets (removing stray ribs); darken `V1c` roof well to charcoal-gray EPDM matching `src_08`/`src_09`; orient all image-textured UVs positively (`mirrored_uv_face_count == 0`).

### `R01-F04` [CRITICAL — Interior] Uncut 2F Floor Slab Sealing/Clipping East Core Stairwell + 1F Corridor Ceiling Hole
- **Evidence:** `r01_probe_int_05_f1_east_stairwell_interior.png`, `r01_probe_int_02_f1_corridor_ceiling_hole.png`, `int_03`, `inspection_report.json` (`f1_ceiling_hole_grid_hits = 3`).
- **Defect:**
  1. Inside the East Core switchback stairwell (`r01_probe_int_05`), the uncut 2F oak floor slab extends directly over the ascending flight & landing, with the steel guardrail piercing straight into the underside of the oak floor above!
  2. A pitch-black rectangular ceiling gap opens at the 1F `V3`/Spine/East Lobby corridor junction (`r01_probe_int_02`, `int_03`).
- **Required Fix:** Cut clean full-footprint stairwell openings through BOTH 2F (`Z = 4.55..4.85`) and 3F (`Z = 9.25..9.55`) structural slabs over both East Core and SW Fire Stairwells (`>= 2.4 m` clear headroom, zero guardrail/slab collisions). Seal the 1F corridor ACT ceiling step bulkhead watertight (`f1_ceiling_hole_grid_hits == 0`).

### `R01-F05` [CRITICAL — Interior] Massive Empty East-Central Spine Wedges Across All 3 Floors, Floating Stub Walls & Sealed Doorless Rooms
- **Evidence:** `int_cut_01_floor1.png`, `int_cut_02_floor2.png`, `int_cut_03_floor3.png`, `r01_probe_int_02_f1_corridor_ceiling_hole.png`, `int_06`, `inspection_report.json`.
- **Defect:**
  1. On all 3 floors, a huge `~14–18 m × 12–14 m` East-Central wedge of bare empty oak floor sits unfurnished while both spine corridor walls stop abruptly in mid-floor, leaving 2F MFRI Suite 210 (`int_06`) and 3F Executive Boardroom (`int_09`) open-sided to barren floor.
  2. The **2F Research Coding Lab**, **2F Copy Room** (`max_ray_m = 0.69 m`), and **3F Center on Aging Lounge** (directly North of the 2F/3F Restrooms) are enclosed on all 4 sides with no corridor doorways.
  3. The 1F West Mechanical Room & Prep Kitchen sit on residential wood planks with plain bare grey boxes.
- **Required Fix:** Extend corridor walls cleanly to the East Wing with framed glass storefronts/doors enclosing 2F MFRI Suite 210 & 3F Boardroom; furnish the East-Central zones across all 3 floors (1F MCDLS parent lounge/stroller alcove, 2F HDFS advising/MFRI collaborative lounge & offices behind the new 2F North windows, 3F Center for Families / grad collaborative commons); cut cased ajar doorways into 2F Coding Lab, 2F Copy Room & 3F Aging Lounge; finish 1F Mechanical Room & Kitchen with sealed epoxy/tile floors & detailed equipment.

### `R01-F06` [HIGH — Interior] Low-Poly Cone Ficus, Sharp Blocky Chairs/Armchairs, Blank Desk Pedestals/Laptops & Duplicate Boardroom Chart
- **Evidence:** `r01_probe_int_03_f1_lobby_cone_ficus_box_chair.png`, `int_01`, `int_03`, `int_06`, `int_08`, `int_09`, `int_10`.
- **Defect:**
  1. 1F East Lobby features a low-poly 3-tier pyramid cone ficus on a stick, rigid Minecraft-box leather club armchairs, and a blank single-line HDFS poster.
  2. Office/conference chairs across all 3 floors are sharp 90° flat grey boards; walnut desk pedestals lack recessed drawer fronts/pulls; conference laptops are flat closed pads; 3F Executive Boardroom (`int_09`) reuses the exact same 2F `MILITARY FAMILY RESEARCH` chart.
- **Required Fix:** Replace the cone ficus with an organic multi-cluster leafy ficus tree; upgrade club armchairs & office chairs with contoured/beveled cushions; add recessed drawer fronts & brass pulls on desk pedestals; open laptop screens on conference tables; upgrade the 1F HDFS poster to a detailed research poster and give 3F Boardroom a distinct Center for Families / HHS Strategic Plan display.

### `R01-F07` [MODERATE — Interior] Untiled Plain-Drywall ADA Restrooms & Blank Vanity + Minor Red-Brick Jamb Sliver
- **Evidence:** `int_04_f1_ada_restroom.png`, `r01_probe_int_04_f1_restroom_wide_vanity.png`, `int_02_f1_mcdls_classroom.png`.
- **Defect:** ADA Restroom walls are plain untiled white drywall with a flat blank beige vanity box (and `int_04` is cramped into a stall corner); 1F NE MCDLS Classroom (`int_02`) shows a thin vertical red-brick exterior sliver inside one corner window jamb.
- **Required Fix:** Line all ADA Restroom walls with `1.35 m` gridded ceramic porcelain wainscot tile (`hnly_restroom_tile.png`), articulate the vanity base with shaker doors/pulls/toe-kick, re-frame `int_04` cleanly, and seal the thin red-brick jamb sliver in `int_02` with ivory drywall.

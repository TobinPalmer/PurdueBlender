# Independent Second-Pass Visual Review — R224 Zundo Family Dentistry (`zundo_family_dentistry`, 1827 Northwestern Ave) — `review_r01`

- **Reviewer:** `verifier-3` (Independent Visual Reviewer #3, Gemini)
- **Target Asset:** `modular/buildings/zundo_family_dentistry.blend` (`1,494,540` bytes)
- **Verified SHA-256:** `17eb9f1bf2d93be53d211ee63f855c564d93b74a59e51a796099f10ca09a8a7f`
- **Blender Version:** `5.3.1` (fresh-open independent forensic audit + 7 independent Cycles Metal GPU probes)
- **Exterior Score:** **7.4 / 10.0**
- **Interior Score:** **7.2 / 10.0**
- **Overall Score:** **7.3 / 10.0**
- **Decision:** **NOT ACCEPTED (`accepted: false`)** — Strong T-shaped 5:12 cross-gable architectural transformation and complete 11-zone walkable clinic layout, but **7 concrete actionable defects (`R01-F01`–`R01-F07`)** — including a major SE porch sign/roof collision, 6 open black triangular gable eave-return gaps, `279`/`402` strict SAT overlaps missed by builder self-audit, clipped/washed-out Zundo branding, exposed exterior strips at both interior T-corners, gumdrop shrubs, and boxy/colliding clinical furnishings — must be resolved in `revision_r02`.

---

## 1. Independent Blender 5.3.1 Forensic Audit Summary

| Gate / Metric | Verified Result | Status |
|---|---|---|
| Asset SHA-256 | `17eb9f1bf2d93be53d211ee63f855c564d93b74a59e51a796099f10ca09a8a7f` | PASS |
| Scene / Collection / Root Contract | `Building_zundo_family_dentistry`, sole `Asset_massing_zundo_family_dentistry_f840e2b`, identity `AssetRoot` at `(0,0,0)`, `min_z = 0.0000 m` | PASS |
| Objects / Geometry | `34` objects (`6` meshes, `27` ray-invisible `AREA` lights, `1` root), `36,548` verts, `30,049` polys (`63,684` tris) | PASS |
| Strays / Cameras / Fonts / Curves / Ext Libs / Visible Lights | `0` across every category | PASS |
| Packed Portable Textures | `11/11` packed RGBA (`//textures/tex_zundo_*.png`), `0` unpacked, `0` bad `packed_files` paths | PASS |
| Materials & Shaders | `56` multi-node PBR (`51` w/ bump/normal), `0` flat 2-node, `0` Object-coord `TexBrick`, `0` `TEX_WAVE` wood | PASS |
| Non-Manifold / Smooth `>65°` / Inverted / Floating | `0` non-manifold, `0` smooth `>65°`, `0/2,364` inverted, `0/2,364` BFS floating (`18 mm` & `25 mm`) | PASS |
| Mirrored Image-Textured UV Faces | `0 / 1,265` | PASS |
| **Strict 2D-Clipped SAT Overlaps (`4 mm` / `6 mm`)** | **`4 mm: 279 diff-mat / 0 cross-obj / 73 same-obj` · `6 mm: 402 diff-mat / 0 cross-obj / 111 same-obj`** | **FAIL (`R01-F02`)** |

---

## 2. Actionable Findings Required for `revision_r02`

### `R01-F01` [CRITICAL — Exterior]: SE Porch Sign Penetrates Roof Eave & Valley + Pitch-Black Hollow Gaps at All 6 Gable Eave Returns
- **Evidence:** `ext_01`, `ext_02`, `ext_03`, `ext_05`, `ext_06`, `ext_07`, `r01_probe_ext_01_se_valley_porch_sign.png`, `r01_probe_ext_02_sw_porch_west_hvac.png`, `r01_probe_ext_03_ne_monument_lindberg.png`.
- **Defect:** The SE Patient Entry Porch shingled canopy roof slab **slices horizontally straight through the middle of the `"Family Dentistry"` text on the Zundo header sign** (unmistakably visible in `r01_probe_ext_01_se_valley_porch_sign.png`!), while the upper sign panel crashes upward into the main roof eave fascia, gutter, and 45° valley (dark backing protrudes above the canopy in `ext_02`). In addition, ALL 6 gable overhang corners (East gable N/S, South gable E/W, North gable E/W) exhibit glaring pitch-black triangular void openings where the sloped gable rake meets the horizontal boxed eave soffit.
- **Required Fix:** Mount the framed Zundo sign cleanly onto the vertical front fascia beam of the SE porch canopy (completely in front of / clear of the shingled canopy roof slab, with `>= 80 mm` clearance below the main roof overhang/gutter/valley). Close all 6 gable-to-eave soffit returns with solid watertight white boxed eave return enclosures.

### `R01-F02` [CRITICAL — Forensic Geometry]: `279` Diff-Mat + `73` Same-Obj Strict SAT Overlaps at `4 mm` (`402` + `111` at `6 mm`)
- **Evidence:** `inspection_report.json` (`sat_coplanar_audit` across `63,684` triangles, `dot >= 0.994`, `>= 0.1 cm²`). Builder's `fresh_open_check.json` erroneously reported `0/0/0`.
- **Top Confirmed Overlaps:**
  - `24` at `0.0 mm`: `Zundo_Glass_Clear` vs `Zundo_Polished_Chrome` (storefront door pushbars coplanar with glass, `[-0.45, -12.30, 1.12]`)
  - `16` at `0.0 mm` (`42.2 cm²`): `Zundo_Clinic_Slate_Blue` vs `Zundo_Polished_Chrome` (autoclave fronts/handles, `[2.80, -3.29, 1.16]`)
  - `12` at `0.0 mm`: `Zundo_Roof_Flashing` vs `Zundo_Roof_Flashing` (`[-3.15, -12.89, 4.76]`)
  - `8` at `0.0 mm` (`12.6 cm²`): `Zundo_Limestone` vs `Zundo_Limestone` (water-table corners, `[3.62, 7.79, 1.04]`, `[3.68, -6.90, 1.04]`)
  - `39` at `2.0 mm` (`39.1–51.8 cm²`): `Zundo_Eave_Soffit` vs `Zundo_Trim_White` (`[-6.64, -4.38, 3.19]`)
  - `9` at `2.0 mm` (`635.1 cm²`): `Zundo_Clinic_Cabinet_White` vs `Zundo_Slate_Tile_Base` (`[-2.87, -4.10, 0.22]`)
  - `34` at `1.89–3.04 mm` (`26.1 cm²`): `Zundo_Book_Sage/Rust/Sand` vs `Zundo_Walnut_Wood` (books penetrating bookcase shelves/backs, `Z=2.10`)
  - `90` at `5.0 mm` (`856.8 cm²`): `Zundo_Brushed_Stainless` door kickplates vs `Zundo_Natural_Oak_Trim` door faces
  - `14` at `6.0 mm` (`2,081.3 cm²`): `Zundo_Natural_Oak_Trim` vs `Zundo_Walnut_Wood` recessed door panels
  - `40` + `29` + `28` at `4.0 mm`: cabinet/chrome pulls, trim/walnut, and black-metal/baseboard offsets
- **Required Fix:** Eliminate ALL coplanar/near-coplanar face overlaps (`>= 7 mm` separation or butt-jointed non-overlapping geometry) so exact 2D-clipped SAT achieves literal **`0 / 0 / 0` at both `4 mm` AND `6 mm`**.

### `R01-F03` [HIGH — Exterior & Interior Signage]: Clipped Subtitle Text + Vanishing Crescent-Smile `"u"` (`"Z ndo"`)
- **Evidence:** `int_01`, `int_02`, `ext_01`, `ext_02`, `ext_03`, `r01_probe_int_01_reception_arch_nook.png`, `r01_probe_ext_01_se_valley_porch_sign.png`.
- **Defect:** On `//textures/tex_zundo_brand_sign.png`, `"1827 NORTHWESTERN AVE • DR. ERIK ZUNDO • DR. SARAH SAUTTER"` is clipped at both edges by the inner border (`"27 NORTHWESTERN AVE ... DR. SARAH SAUTTE"` — missing `"18"` and `"R"`!). Outdoors in daylight, the thin slate crescent `"u"` vanishes into the bright white sign face (`"Z ndo"`), and the East monument sign blows out white.
- **Required Fix:** Re-render `tex_zundo_brand_sign.png` with ample horizontal margin so zero characters clip; thicken/darken the `S07` crescent-smile `"u"` stroke and subtitle contrast for outdoor & indoor legibility; tone down monument sign stone/stucco albedo.

### `R01-F04` [HIGH — Exterior Landscaping]: Smooth Half-Sphere Gumdrop Foundation Shrubs
- **Evidence:** `ext_01`, `ext_02`, `ext_03`, `ext_06`, `ext_07`, `r01_probe_ext_01..03`.
- **Defect:** Every foundation shrub is an identical smooth pale-green matte dome blob sitting in a flat brown tray.
- **Required Fix:** Replace with organic multi-clustered leafy evergreen boxwoods (14–22 overlapping varied foliage lobes per shrub across 2–3 deep/olive green shades with leaf bump relief and varied sizes) rooted in dark textured mulch beds with crisp edging.

### `R01-F05` [HIGH — Interior Enclosure]: Exposed Vertical Exterior Strips & Corner Cracks at Both T-Junction Inside Corners
- **Evidence:** `int_08_ada_restroom_104_ajar.png` (NE corner `X=+3.37, Y=-4.11`), `int_11_staff_breakroom_112.png` (SE corner `X=+3.37, Y=+5.47`), `r01_probe_int_04_ada_restroom_closeup.png`.
- **Defect:** Both T-junction inside corners expose a vertical beige/gray exterior wall strip with a hairline corner crack running up to the ceiling, and the Restroom `104` East subway-tile wall shows a dark vertical seam line at the window jamb.
- **Required Fix:** Extend interior drywall and subway-tile wainscot seamlessly through both inside T-corners (`X=+3.37, Y=-4.11` and `X=+3.37, Y=+5.47`) with zero exterior strips or cracks, and clean up the Restroom `104` tile seam.

### `R01-F06` [MEDIUM — Interior Furnishings & Clinical Equipment]: Flat Dental Chairs, Blocky Clinical Equipment, Furniture Collisions & Window-Blocking Pipe
- **Evidence:** `int_04`, `int_05`, `int_06`, `int_07`, `int_10`, `int_11`, `int_12`, `r01_probe_int_02`, `r01_probe_int_03`.
- **Required Fixes:**
  1. **Operatories `Op 1`–`Op 4`:** Tilt patient chair backrests to a realistic semi-reclined ergonomic posture (`~25°–35°`) with sculpted cushion contour; mount visible wall/swing-arm patient education / X-ray screens in `Op 1`–`Op 4`; replace boxy white-prism door levers with curved brushed-chrome lever handles & rose plates.
  2. **Sterilization Bay `102`:** Upgrade autoclaves from flat-black-square boxes to articulated beveled stainless steam autoclaves (recessed digital display, gauge, latching handle, status LEDs), replace solid blue cassette bricks with an open slotted stainless cassette rack, and add wall glove/PPE dispenser.
  3. **CBCT Alcove `103`:** Refine gantry column, chin/temple rests, dual handgrips & rounded sensor/tubehead, and add rolling stool + keyboard/mouse on control desk.
  4. **Doctors' Office `111`:** Separate the blue guest armchair cleanly from the walnut bookcase (zero collision).
  5. **Staff Breakroom `112`:** Adjust door swing so it does not hit the kitchenette counter; replace floating dark fridge slab with recessed stainless water/ice alcove + crisp French-door seam & twin tubular pulls; add coffee maker and 4-bay staff lockers per `interior_layout.md`.
  6. **Compressor Room `105`:** Reroute the dark vertical suction pipe off the South window (`Y=-12.15`) onto the interior wall and add pressure gauge/manifold detailing.

### `R01-F07` [MEDIUM — Interior Wayfinding & Restroom Polish]: Blank Blue Room Plaques, Sterile Corridor & Solid Waste Bin
- **Evidence:** `int_01`, `int_03`, `int_08`, `r01_probe_int_03`.
- **Required Fixes:** Add legible packed-texture room numbers/labels (`101`–`112`, `Op 1`–`Op 4`) to every corridor plaque; add framed dental/botanical art or oak chair-rail trim in the clinical spine (especially facing the Reception archway); replace Restroom `104` solid gray waste block with a hollowed open-top stainless waste bin and frame the vanity mirror with an overhead vanity sconce.

# Independent Second-Pass Visual & Technical Review — `review_r01`

- **Building:** R192 SAMARA — John E. and Catherine E. Christian House (`massing_samara_f6b8e61`, 1301 Woodland Ave, Frank Lloyd Wright Usonian)
- **Revision Reviewed:** `revision_r01`
- **Asset File:** `modular/buildings/massing_samara_f6b8e61.blend`
- **Verified Asset SHA-256:** `0005efc1d75a2ae2951039c7de540613c355466c46019f40854ca48c43b84f72`
- **Reviewer:** `verifier-2` (Independent Visual Reviewer #2, Gemini)
- **Blender Version:** Blender 5.3.1 (`/opt/homebrew/bin/blender`)
- **Scores:**
  - **Exterior:** **8.0 / 10.0**
  - **Interior:** **6.2 / 10.0**
  - **Overall:** **7.1 / 10.0**
  - **Accepted:** **`false`** (9 concrete defects `R01-F01`–`R01-F09` must be resolved for 10.0/10.0 acceptance)

---

## 1. Executive Summary

`revision_r01` establishes a strong, recognizable Frank Lloyd Wright Usonian architectural foundation for **SAMARA** (`massing_samara_f6b8e61`): exact campus-world registration with `Z >= 0.000 m`, authentic split two-level flat roof, 2'-0" folded verdigris copper fascia, cantilevered carport + brick Tool Crib, wrap-around open pergola with 4 turquoise-banded posts, 3 living room vertical slot windows, 19/19 packed RGBA textures (0 missing external links), 0 blocked glazing panes, 0 truly floating islands, and all 11 HABS Sheet 3 rooms zoned at the exact `+1'-10"` sunken floor differential.

However, independent Blender 5.3.1 fresh-open technical auditing and 9 targeted Cycles verification probes (`review_r01/renders/`) uncovered **9 concrete geometric, architectural, material, and interior-craftsmanship defects** (`R01-F01`–`R01-F09`) blocking 10.0/10.0 acceptance — most notably **60 inverted closed shells**, unresolved **SAT coplanar overlaps**, **20/38 flat 2-node shaders**, **open daylight holes** in the Guest & Master Bedroom envelopes, a **brick pier poking upward through the entry canopy fascia**, missing **Dining Room mitered glass corner**, wrong **ladder-slat dining chair backs** (instead of Wright's iconic 5-triangle Samara cutouts), and severe ultra-low-poly blockiness (`10,094` total verts for the entire building + 11 rooms, including solid un-hollowed white box bathtub/sink blocks in the 3 unrendered wet rooms).

---

## 2. Independent Technical Audit Summary (Blender 5.3.1 Fresh Open)

- **Scene / Collection Contract:** PASS — `Building_massing_samara_f6b8e61` / `Asset_massing_samara_f6b8e61`, 27 objects (11 meshes, 16 invisible native Cycles lights), 0 stray objects, 0 cameras, 0 fonts, 0 external libraries.
- **Portable Packed Textures:** PASS — 19/19 packed RGBA images, 0 unpacked.
- **Blocked Glazing & Floating Islands:** PASS — 0/234 blocked glazing panes; 0 truly disconnected floating islands (`>18 mm`).
- **Inverted Closed Shells:** **FAIL** — **60 inverted closed manifold shells** in `Samara_Clerestory_Samara_Motif` (out of 166 shells).
- **SAT Coplanar Overlaps (4 mm & 6 mm):** **FAIL** — **5 diff-mat + 6 same-obj** strict same-facing overlaps at 4 mm & 6 mm (carpet/concrete living-room step risers at `local [4.5..7.4, -0.77..-1.24, 0.39..0.68]`, visibly causing the dark step-edge seam in `int_04`), plus builder's `metadata.json` reporting `18 diff_4mm / 29 diff_6mm / 14 sobj`.
- **Direct Sky Leaks:** **FAIL** — **1** direct sky leak above `Samara_Light_Entry_Soffit` (`local [-1.07, -3.82, 2.59]`, 3 upward leak rays).
- **Shader / Material Audit:** **FAIL** — **20 / 38** materials are flat 2-node Principled BSDFs (`Samara_Warm_Plaster`, `Samara_Aged_Bronze`, `Samara_Bath_Ceramic_Tile`, `Samara_Porcelain_White`, `Samara_Oatmeal_Drapery`, `Samara_Magenta_Pillow`, `Samara_BurntOrange_Fabric`, `Samara_Limestone_Plinth`, `Samara_Wrought_Iron`, `Samara_Woodland_Foliage`, etc.).
- **UV Winding:** **78** faces with negative UV signed area on `Samara_Chartreuse_Tweed`.

---

## 3. Actionable Findings (`R01-F01`–`R01-F09`)

1. **`R01-F01` (Critical — Both — Technical Gates):** Enforce outward normals on all closed manifold shells (**0** inverted shells; fix 60 in `Samara_Clerestory_Samara_Motif`), eliminate ALL SAT coplanar overlaps to strict **0/0/0 at both 4 mm & 6 mm** (specifically separating the living-room carpet/concrete step risers + glass/brick/mahogany & tweed/mahogany pairs), upgrade all **20 flat 2-node shaders** to procedural PBR/textured shaders (**0** flat), and fix inverted UV winding on `Samara_Chartreuse_Tweed`.
2. **`R01-F02` (Critical — Both — Open Envelope Daylight Holes):** Close all three structural breaches: (a) full-height vertical daylight slit beside Guest Bedroom NW window jamb (`r01_v_int_04_guest_bed_gap.png`, `local [-10.6, 3.6, 1.75]`); (b) Master Bedroom corner daylight hole & horizontal ceiling-to-wall gap (`r01_v_int_05_master_bed_gap.png`, also visible from outside as an open roof/wall void in `r01_v_ext_02_dining_ene_nnw.png`); and (c) roof/soffit seam above `Samara_Light_Entry_Soffit`.
3. **`R01-F03` (Major — Exterior — Entry Canopy, Front Door, Soleri Bell & Steps):** Remove the brick pier block sticking straight UP above the entry canopy copper fascia (`r01_v_ext_01_entry_canopy_bug.png`, `ext_08`); cleanly miter the folded copper Samara fascia into the living room brick return without a flat end-box or dangling diagonal fin; change the pale horizontal-striped front door to rich dark vertical-grain Philippine mahogany (`Vertikoff`, `Daguerre 10.24-17`); reposition/sculpt Paolo Soleri Wind Bell #3 clear of the brick wall with an authentic bronze diamond vane (not a square teal block); and trim the overhanging concrete walkway tail extending past the right end of the entry steps (`ext_01`, `ext_03`).
4. **`R01-F04` (Major — Exterior — Dining Room Mitered Glass Corner & Study WSW Facade):** Open the Dining Room's iconic **floor-to-ceiling French doors & 90° mitered glass corner** immediately beside the red Taliesin corner lamp (`Daguerre 10.24-65`, `HABS Sheet 3`, `Sheet 5 Bottom`) rather than sealing both ENE & NNW walls as blank brick bunkers (`r01_v_ext_02`, `r01_v_int_07`, `int_10`); align the Study WSW street-approach wall (`ext_01`) with `HABS Sheet 4 Top` (low brick sill + high mahogany ribbon casements + `13'-4"` solid brick pier between Study casements and Hall Bath).
5. **`R01-F05` (Major — Interior — Living Room Hero Furnishings, Fireplace & Draperies):** Elevate Living Room geometry well beyond Minecraft cubes (`r01_v_int_06_living_close.png`, `int_01`, `int_02`, vs `Daguerre 10.24-67`, `Sharing-Your-Love`, `wp_05`, `IMG_5982`): replace the white neon bar + plank in the firebox with a wrought-iron grate, cylindrical split logs & warm embers; replace flat white rectangular drapery planks with sculpted multi-pleat oatmeal-linen draperies; bevel/cushion lounge chairs & hassocks and sculpt soft tilted rounded banquette throw pillows; rebuild Wright's slatted-leg writing desk and triangular-cutout mahogany side tables; populate bookshelves with varied books, ceramics, foliage & decorative Japanese fan.
6. **`R01-F06` (Major — Interior — Iconic Samara Dining Chairs & 4-Panel Japanese Screen):** Rebuild all 6 Samara high-back dining chairs (`r01_v_int_07_dining_close.png`, `int_03`) with **solid tapered T-fin mahogany planks pierced with 5 graduated downward-pointing triangular cutouts** (`Daguerre 10.24-65`, `kitchen-370.jpeg`) — not rectangular horizontal ladder slats between vertical posts! Replace the crude 12-polka-dot MS-Paint Japanese screen texture with a high-detail framed 4-panel gold-leaf chrysanthemum folding screen, and refine tableware (sculpted bowls, crystal goblets, candlesticks & floral centerpiece).
7. **`R01-F07` (Major — Interior — Unfinished Master Bath, Hall Bath & Utility Room):** Replace placeholder solid blocks in the 3 rooms unrendered in `revision_r01` (`r01_v_int_01_master_bath.png`, `r01_v_int_02_hall_bath.png`, `r01_v_int_03_utility_room.png`) and render all 3 rooms in `revision_r02`: hollowed porcelain alcove bathtub in Hall Bath w/ tiled surround, chrome spout, showerhead & valve; recessed hollow porcelain vanity sinks w/ chrome faucets, paneled mahogany cabinet doors/pulls & framed mirrors; Master Bath tiled walk-in shower w/ glass door, chrome showerhead & floor drain; sculpted porcelain toilets; detailed front-load washer/dryer, hydronic boiler w/ copper pipes & utility sink in Utility Room.
8. **`R01-F08` (Major — Interior — Kitchen / "Workspace" Craftsmanship):** Upgrade Kitchen (`int_06_kitchen_workspace.png`) with paneled mahogany door/drawer reveals, pulls & toe-kicks, a recessed hollow stainless double-bowl sink & curved faucet/handles, detailed 4-burner electric range w/ coils/knobs/exhaust hood, wall oven, paneled 1950s refrigerator w/ door seams & chrome handles, and folding mahogany accordion pass-through screen.
9. **`R01-F09` (Moderate — Interior — Bedrooms, Study & Planter Polish):** Trim/notch the Guest Bedroom desk slab cleanly clear of the brick corner pier with proper end support (`r01_v_int_04_guest_bed_gap.png`, zero clipping); upgrade Master & Guest beds with beveled mattresses, folded bedspread/duvet layers & soft pillows; replace the glowing white cube blocks stuck into the Master headboard and Study desk (`int_07`, `int_08`) with real Wright wood/linen lamps; add Study desk drawers/pulls & a proper Wright chair; replace the 3 crude planter spheres (`ext_02`, `int_10`) with organic leafy shrubs.

---

## 4. Scoring Summary

| Category | Score | Max |
|---|---:|---:|
| **Exterior — Windows / Openings** | 2.2 | 3.0 |
| **Exterior — Signature Architecture** | 2.0 | 2.5 |
| **Exterior — Proportions / Roof / Silhouette** | 1.6 | 2.0 |
| **Exterior — Materials / Color / Depth** | 1.3 | 1.5 |
| **Exterior — Whole-Building Consistency** | 0.9 | 1.0 |
| **Exterior Subtotal** | **8.0** | **10.0** |
| **Interior — Layout / Circulation / Floorplan** | 1.9 | 2.5 |
| **Interior — Furnishings / Fixtures Realism** | 1.2 | 2.5 |
| **Interior — Materials / Lighting / Trim / Signage** | 1.3 | 2.0 |
| **Interior — Geometry Cleanliness / Zero Defects** | 1.0 | 2.0 |
| **Interior — Cutaway & Room-by-Room Polish** | 0.8 | 1.0 |
| **Interior Subtotal** | **6.2** | **10.0** |
| **OVERALL (`accepted: false`)** | **7.1** | **10.0** |

# Second-Pass Revision `r02` Changelog — Islamic Society of Greater Lafayette (ISGL)

- **Asset ID:** `massing_islamic_societyof_greater_lafayette_0130012`
- **Blend File:** `modular/buildings/massing_islamic_societyof_greater_lafayette_0130012.blend`
- **Final SHA-256:** `deedef827921e73c4d02bfa65a3c7c5b86d5d096ce21a78b732dea240ddef8bc`
- **Address / GIS:** 1022 First Street, West Lafayette, IN (Purdue GIS FID 771, 11-vertex footprint, `Z_min == 0.0000`, `Z = [0.00, 9.65] m`)
- **Audit Summary (`audit_r02.json`, strict `<= 5.5 mm` SAT threshold):**
  - `82` objects (`60` meshes [`119,433` verts / `34,140` faces], `22` native invisible Cycles `AREA` lights)
  - `40` portable procedural PBR materials + `2` packed RGBA PNGs (`isgl_islamic_medallion.png`, `isgl_sign_plaque.png`)
  - `0` leaked objects, `0` stray cameras, `0 / 22` bad visible lights, `0` unpacked images/external libs
  - **`0` exact 2D-clipped different-material SAT coplanar overlaps** (`same_dir = 0`, anti-parallel `= 0` at `<= 5.5 mm`)
  - **`0 / 144` blocked exterior glazing faces**

---

## Resolution of All `review_r01` Findings

### 1. `EXT-1` — West Gable Window Clearing, First St Evergreen Shrubs & Articulated Service Doors
- **Unobstructed West Gable Window (`V = 8.35..9.31`):** Rotated the grand oak Foyer staircase to ascend `+V` along the East Foyer wall (`U = 4.92..6.62, V = 7.25..10.25`) with full L2 wrap-around stairwell balustrade and fascia skirt; kept the 4-tier walnut shoe cubbies strictly on the solid West wall south of the window (`V = 4.50..7.65 < 8.35`). Verified in `matched_west_russell.png` that the lower-right West gable window now looks cleanly into the sunlit open Foyer and staircase balustrade.
- **Organic Pyramidal First St Arborvitae Shrubs:** Replaced faceted egg blobs with 5 lush, multi-tier tapered pyramidal dark-pine arborvitae shrubs (`ISGL_Evergreen` dark-pine procedural noise shader with layered foliage cones and organic side sprigs).
- **Articulated Hollow-Metal Exterior Doors:** Upgraded `add_ext_door` on all solid service doors (West red door, North red door, East white steel door) with recessed upper/lower molded panel relief stiles & rails, brushed stainless bottom kickplates, overhead dark-bronze weather drip caps, and lever handles.

### 2. `INT-1` — Structural Ceiling Beams, Authentic Wudu Trough, Sealed Vanity/Corners & SW Foyer Wrap
- **Wall-to-Wall Walnut Ceiling Beams (L1 & L2):** Extended all exposed dark-walnut ceiling beams across both L1 Main Prayer Hall (`U = 10.20, 13.60, 17.40`) and L2 Women's Prayer Gallery (`U = 13.60, 17.40`) continuously from the South interior plaster wall (`V = 0.370`) to 45°-mitered flush terminations into the Qibla diagonal plaster wall (`U + V = 31.744`), with zero floating beam ends.
- **Authentic Seated Wudu (Ablution) Trough (`int_L1_wudu_room.png`):** Rebuilt the L1 Wudu Room with an open recessed wet foot-wash trough, raised limestone splash curb, recessed dark-charcoal/stainless slatted linear drain grate, 4 wall-mounted chrome spigots projecting directly over the open basin, 4 individually spaced oak-and-granite ablution stools facing the trough, and continuous white subway tile wainscoting under the West window.
- **Sealed L1 Restroom Vanity & NW Annex Kitchen Corner:** Sealed the oak restroom vanity side panels all the way up to the granite countertop (`int_L1_restroom.png`) and sealed the NW Annex vertical slit behind the stainless refrigerator (`int_L1_annex_iftar_kitchen.png`).
- **Sealed SW Foyer Interior Corner & Entry Door Casing (`int_L1_foyer_sw_corner.png`):** Stopped the `log_n` sandstone wall strictly behind the interior plaster plane (`U <= 4.122`), wrapped the East face of the SW loggia in a seamless continuous white interior plaster sheet (`U = 4.138..4.190, V = 3.814..4.190`), added continuous dark-walnut baseboards, and wrapped the interior jambs/header/threshold of the SW glazed double entrance doors in dark-wood casing and a dark-bronze threshold plate.

### 3. `INT-2` — Authentic Horizontal `Saff` Prayer Carpet, Open L2 Mashrabiya Window, Kitchen & Imam's Office
- **1D Qibla-Facing Horizontal `Saff` Prayer Carpet (`ISGL_PrayerCarpet`):** Replaced the 2D tiled checkerboard grid with authentic continuous 1D parallel Qibla-facing gold-striped `saff` rows in refined dark hunter-sage wool (eliminating the mint GI wall wash).
- **Open Architectural L2 Mashrabiya Lattice Niche (`int_L2_mashrabiya_niche.png`):** Punched a true open gallery window (`V = 5.10..7.30, Z = 0.90..2.35`) in the L2 partition wall `U = 10.22` fitted with a deep walnut Qur'an display sill and 3D carved walnut/brass diamond latticework casting patterned sunlight into the Women's Prayer Gallery.
- **Refined L2 Women's Gallery Lighting (`int_L2_womens_gallery.png`):** Lowered L2 Women's Gallery area lights cleanly below the ceiling beams (`Z = 6.08`) and added a 3rd NW brass chandelier + area light so the entire upper Musalla is evenly and warmly illuminated.
- **Upgraded NE Annex Serving Kitchen (`int_L1_annex_iftar_kitchen.png`):** Added dark-wood toe-kick, raised-panel oak base cabinets with recessed darker oak door panels and stainless pulls, white subway-tile backsplash, crown-trimmed raised-panel upper cabinets, and articulated twin-door stainless commercial refrigerator with vertical handles & compressor grille.
- **Enclosed L2 Imam's Study & Counseling Office (`int_L2_imam_office.png`):** Partitioned `V = 14.35` into a dedicated enclosed office furnished with a burgundy/gold Persian rug, Imam's oak desk with monitor & banker's lamp, two walnut/leather guest chairs, stocked bookcase, walnut-framed packed Islamic geometric medallion wall art, ornate brass chandelier, and dedicated native Cycles light.
- **Interior Hardware & Trim Consistency:** Added continuous dark-walnut baseboards across L1 Foyer and all L2 rooms, plus dual-side brushed-brass lever handles & escutcheons on every interior wooden door.

### 4. `TECH-1` — Zero Different-Material SAT Coplanar Overlaps (Strict `<= 5.5 mm`)
- Tucked the South and West triangular brick gables `>= 25 mm` below the underside of the shingle roof planes, offset cross-gable roof valleys, shifted the East Annex notch interior plaster `20 mm` inward, and tightened `audit_isgl.py` to **`PLANE_TOL = 0.0055` (`5.5 mm`)**. Reopened audit confirms **`0` different-material SAT overlaps (`same_dir = 0`, anti-parallel `= 0`)** across all `34,140` faces.

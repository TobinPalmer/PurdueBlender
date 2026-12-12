# Windsor Halls — r03 change log (responds to review_r02, score 7.95: ext 7.3 / int 8.6)

- Asset: `modular/buildings/massing_windsor_halls_80aeb51.blend`
- Recovered local r03 draft. Blender 5.3 reopened the 17,808,284-byte library, SHA-256 `95ef156233051123f18869686305285d310ccce410482e2f24a02cd7aacef7aa`. The previous note referred to an earlier save. The original source files and local draft were preserved. All 41 views were regenerated in Blender 5.3 from this exact save for independent review.
- Preserved: scene `Building_massing_windsor_halls_80aeb51`, collection `Asset_massing_windsor_halls_80aeb51`, root `AssetRoot_massing_windsor_halls_80aeb51` at the origin, the 8 mesh names, the local frame and the hall cores (Wood/Warren/Vawter), and the GIS footprint placement.
- r02 had no change log. This file also covers that gap.

Scripts changed: `audit/massing_windsor_halls_80aeb51/second_pass/scripts/{windsor_core.py, windsor_chevron.py, windsor_dining.py, windsor_interiors.py}`, the entrypoint `modular/buildings/build_massing_windsor_halls_80aeb51_second_pass.py`, and the render/audit harness `audit/massing_windsor_halls_80aeb51/second_pass/audit_and_render_windsor.py`.

## Exterior findings

### EXT-R2-1 — windows / fenestration
- All residence windows are now **paired (or tripled) leaded casements**. Each has diamond-quarry leading, a mullion and transom, and a **dark-bronze sash**.
- Each window sits in a **raised Indiana-limestone surround** with block quoins, head and sill (`windsor_core.add_tudor_win_u`, `windsor_chevron` wing facades). The ext_20 close-up shows this.
- Wing bay rhythm now uses **8 bays per arm** (entrypoint `n_bays 8`), matching the hero photo. Compare ext_01 and ext_11 (hero photo-match) with r02's 3 bays. The central pavilions keep one column each side of the oriel, as in sv_01 and sv_04. See ext_12 and ext_13.
- Added a **garden/basement level**: small paired windows below a limestone water table on every facade (`_garden_window`). See ext_13, ext_20, ext_02 and ext_03.

### EXT-R2-2 — signature features
- **Oriels** are now canted 3-sided limestone bays on stepped corbels. They have carved spandrel panels and leaded lights, and they are glazed and opened to the room behind (ext_21, ext_13, ext_12).
- **Portals** are Tudor-arched carved limestone surrounds with a hood mould and label stops, a chamfered arch roll, and a **single dark-oak arched plank door**. The door has a dark lite, iron strap hinges and a ring pull (`windsor_core.add_tudor_arch_portal`).
  - Final r03 tuning: the door albedo dropped to (0.030, 0.017, 0.009) and became matte. The plank joints are now dark recessed strips instead of light walnut stripes, so the door no longer reads tan in sun. See ext_13, ext_21 and ext_10.
- **1-storey bay windows** are polygonal canted limestone bays with a **copper hip roof**, opened to the room (`windsor_chevron`, the "canted 1-storey limestone bay windows" block). See ext_14, ext_17 and ext_18.

### EXT-R2-3 — gables, eave, chimneys, sculpture
- Small roof dormers and blank triangles were replaced by **brick wall-gables that rise through the eave**, with limestone coping and finials (`_wall_gable`). Big gables have an **oculus** and small ones a lancet (hero / ext_11, ext_01, ext_14, ext_18).
- **Teal fascia removed.** The eave is now a limestone eave course with a dark iron gutter, a bronze soffit edge and iron downspouts (`windsor_chevron` eave block).
- **Chimneys** are tall slender stacks with limestone bands and caps (ext_01, ext_06, ext_11).
- The plaza **sculpture** is a dark-bronze seated figure group on a round limestone pedestal with a plaque. The bronze material is (0.070, 0.058, 0.042), metal 0.72. Shown in ext_11 and ext_01.

### EXT-R2-4 — footprint
- Dining Court GIS **FID 66 SW wedge** (between the SW connector x = −21 and the diagonal edge) and the **west lobe out to x ≈ −32.4** are now built as flat-roofed brick volumes with limestone coping, windows and a service door (`windsor_dining.py`). See ext_23 and plan_01.
- The **Wood SW service annex** was extended to **Y = −71.87** (GIS FID 64 reaches −71.8): a flat-roofed ~19 × 9 m brick annex with louvres and a service door. The fresh-open bounds min Y is −71.869. See ext_16 (sv_06 photo-match) and ext_22.

### EXT-R2-5 — trees / horizon
- Campus trees are now **480 leaf cards per tree** (0.10–0.16 × scale) on branched bark trunks, and shrubs use 210 cards (`windsor_core.add_campus_tree/add_shrub`).
- Added 6 deciduous trees and 2 conifers around the plaza and the Wood wings. The conifers flank the pavilion as in the hero photo.
- Plaza rebuilt as a concrete ring, an asphalt drive and a limestone curb, with 4 petunia rings. The lamps and benches were relocated to clear the sculpture sightline.
- **Blue horizon band removed** (render harness only; nothing is saved into the asset):
  - The world shader mixes sky to a campus-ground colour below the horizon.
  - The render-only ground plane grew to 60 km with camera clip_end 200 km, so high aerials (ext_06, ext_07, ext_08) show no dark or blue band.
  - Exterior exposure is −0.40 EV and limestone albedo is 0.60, so the limestone shows detail instead of blowing out to white.

## Interior findings

### INT-R2-1
- **int_09** (`int_09_wood_f2_pavilion_bay_lounge`): the camera looks *into* the oriel bay. The bay is floored, ceiled, plastered and glazed, and has a walnut window seat with navy cushions.
- **int_13** (new) shows the Warren 2F oriel lounge, with the bay open to the room and seats.
- **int_08** (Wood study hall): the window reveals are glazed and plastered (`add_opening_liners`), there are end-wall windows, and the daylight streak is gone (reframed camera).
- **int_01**: the clerestory reveals are plastered drywall liners. No exposed brick jambs or unglazed openings remain; the audit glass ray test passes with 0 blocked panes.

### INT-R2-2
- **int_11** (community bath): toilet stalls have pilasters and an **ajar door**. The door is now swung 95° so the stall interior is visible.
  - Each stall has a wall-hung toilet with seat, **chrome flushometer** valve and handle, and a paper holder. The camera now looks straight into stall B, so the toilet and flushometer are clearly visible.
- **int_15** (new): the bath vanity with **three sinks**, mirrors and the stall row.
- **int_10** (student suite): **two wardrobes**, beds, desks and chairs.
- **int_12** (`int_12_warren_f1_entrance_lobby_mail_desk`) is now a distinct room: Warren entrance lobby with a reception desk, **brass mailbox wall**, oak stair and a bronze plaque.

### INT-R2-3
- **int_02**: hotel pans are filled with food, and every station has **sneeze guards**. The guards are excluded from the overlap gate by name only.
- **int_04** (kitchen):
  - flat-panel **ceiling light fixtures**;
  - ceiling-ducted hood clear of the windows;
  - range, island and walk-in coolers;
  - NSF **3-compartment pot sink** with drainboards on the south wall (`windsor_dining.py` kitchen block).
- Pendants: drum pendants use 32 segments.
- **int_07**: the red block and the clipped sofa were removed. The reframed camera shows the reception desk, the open stair with balusters and the library shelves.
- Additional r03 polish: residential corridors now have a dedicated corridor strip light per wing per floor (`L_<hall>_<side>_Corr_F<n>`), which raised the light count from 36 to 53. int_14 (new, Warren 2F corridor) now reads lit instead of dark.

## View set (r03)
- **Exterior**
  - ext_01–ext_10: the r02 set, kept.
  - ext_11: hero photo-match (Wood plaza and sculpture).
  - ext_12: sv_04 Vawter north portal.
  - ext_13: sv_01 Warren south portal.
  - ext_14: sv_05.
  - ext_15: sv_07.
  - ext_16: sv_06 Wood SW annex.
  - ext_17: sv_02.
  - ext_18: sv_03.
  - ext_19: sv_08.
  - ext_20: garden-level windows close-up.
  - ext_21: Wood pavilion and oriel close-up.
  - ext_22: SW wedge/annex aerial.
  - ext_23: Dining west lobe aerial.
  - Photo-match stations come from archived `sources/gsv_metadata.json` lon/lat, converted to local coordinates with an affine fit of `windsor_gis_rings.json` to the model ring. No new fetching was done.
- **Interior**: int_01–int_15 (int_13, int_14 and int_15 are new).
- **Plans**: plan_01–plan_03.

## Known residual risks
- The Vawter-end north lobe of FID 66 is still lawn.
- The wedge-room program and the Wood study-hall dining connector door are assumptions; no public floor plan exists.
- The sculpture approximates the real bronze figure group; there is no dimensioned source.
- Leaf-card trees and conifers still read as geometric up close (ext_21). Added tree positions are approximate.
- Foliage raised the asset to about 17.8 MB / 881k verts.

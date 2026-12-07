# Delon and Elizabeth Hampton Hall of Civil Engineering (`HAMP`) — Second-Pass Revision `r04` Changelog

- **Building ID:** `massing_hampton_hall_of_civil_engineering_hamp_9715f0e` (Rank 33, GIS FID 272, 550 Stadium Mall Drive)
- **Asset Path:** `modular/buildings/massing_hampton_hall_of_civil_engineering_hamp_9715f0e.blend`
- **Asset SHA-256:** `ec33d21912236048ee81f48d8a8c8bd9b189e99dfd17ef6cb28c00deb7ce8b62`
- **Builder Script:** `modular/buildings/build_massing_hampton_hall_of_civil_engineering_hamp_9715f0e_second_pass.py`
- **Collection / Scene:** `Asset_massing_hampton_hall_of_civil_engineering_hamp_9715f0e` / `Building_massing_hampton_hall_of_civil_engineering_hamp_9715f0e`
- **Asset Metrics (Reopened `.blend` Verification — `sat_audit_r04.json`):**
  - `100` objects (`70` portable procedural PBR meshes + `30` camera/glossy/transmission-invisible native Cycles architectural fill lights)
  - `281,863` vertices / `208,228` polygons
  - `5` packed internal signage/display textures (`HAMP_CADScreen_Tex`, `HAMP_ConnerLab_Tex`, `HAMP_Directory_Tex`, `HAMP_LectureScreen_Tex`, `HAMP_WoodCommons_Tex`), `0` unpacked external images, `0` external libraries, `0` leaked objects, `0` visible lights (`portable: true`)
  - Exact GIS FID 272 world bounds: `min = [-142.3349, 259.9254, 0.0000]`, `max = [-38.4210, 370.5708, 20.6500]` (`size = 103.914 × 110.645 × 20.650 m`)
  - **True 2D SAT diff-material coplanar overlaps:** **`0`** (down from `132` in `r03`)
  - **Blocked glazing faces (across `3,308` checked panes):** **`0`** (down from `35` in `r03`)

---

## Resolution of All 10 `review_r03` Findings (`#116`)

### Exterior Fixes (`EXT-1` through `EXT-5`)
1. **`EXT-1` Unblock Glazing, Trim Curved Parapet & Seal Green Roof Coping:**
   - Broke the ground Indiana limestone water-table plinth cleanly around all 4 secondary ground entrance door openings (`door_gaps` in `add_belt_and_cornice`), clearing all `16` plinth-blocked ground doorway glass panes.
   - Split both SE Conner Lab / High-Bay Lab overhead roll-up garage doors cleanly around their punched 4-pane vision-lite window rows (`z = 1.61..2.13 m`) with recessed mullions, clearing all `19` garage-door blocked panes; gave the 3 F1 EAPS corridor display cases solid walnut backs with glass fronts/sides -> **`0` blocked glazing panes across all `3,308` glazing faces**.
   - Trimmed the curved glass corner vestibule wall flush at `z = 8.18 m` (removing the thin floating white edge fin above the parapet) and sealed the front-left Zone G Green Roof limestone parapet corner coping watertight.
2. **`EXT-2` True 4-Face Triplanar Clinker Brick & 3D Standing-Seam Terracotta Roof:**
   - Rebuilt `HAMP_Brick_Clinker` using true normal-blended triplanar mapping in building-local `(u, v, z)` coordinates (`abs(local_n.x)` blending `(v, z)` vs `(u, z)` brick UVs), eliminating horizontal stretching on all SE/NW walls and producing uniform running-bond variegated reddish-brown clinker brick on all 4 elevations.
   - Deepened `HAMP_Terracotta_Roof` to rich burnt terracotta and added **real 3D standing-seam ribs (`HAMP_Terracotta_Seam`)** across all 4-story mansard slopes, the 3-story NW wing hip, the NE gabled pavilion, and the octagonal skylight cupola.
3. **`EXT-3` Sculpted SW Portal Limestone Spandrels, Organic Green Roof & Perimeter Safety Guardrail:**
   - Recolored all 5 SW portal spandrels (`z = 6.90..8.85 m`) to warm cream Indiana limestone (`HAMP_Portal_Spandrel_Limestone`) with **3D scalloped vertical side borders (7 sculpted lobes per side)** and multi-step carved relief emblem medallions matching `purdue_hamp_2024.jpg`.
   - Replaced flat concentric green discs on the **M. Katherine Banks Green Roof Laboratory** with varied organic multi-species tapered sedum/prairie grass tuft clusters (`sedum_green`, `sedum_olive`, `sedum_sage`) over dark soil beds, and installed a **continuous perimeter stainless-steel safety guardrail** (vertical posts, top rail & mid-rail) around the entire accessible Green Roof deck.
4. **`EXT-4` SW Portal Roof Framing & Continuous L-Wing Mechanical Ductwork:**
   - Framed the SW portal flat roof deck (`Zone C-back`) with continuous Indiana limestone parapet caps and equipment curbs.
   - Replaced fragmented mechanical boxes on the SE L-wing roof with a **single continuous L-shaped galvanized sheet-metal duct trunk** with a 45° mitered corner elbow resting on dark structural steel sleepers.
5. **`EXT-5` Zero True 2D Coplanar Overlaps (`132 -> 0`):**
   - Offset all exterior masonry/trim/plinth/pilaster/coping planes and interior floor/ceiling/baseboard/stair/furniture planes by `>= 6–12 mm`, verified at **`0` true 2D SAT diff-material coplanar overlaps** (`sat_audit_r04.json`).

### Interior Fixes (`INT-1` through `INT-5`)
6. **`INT-1` Complete Bright 100%-Native Lighting & Furnishing Across All 4 Floors:**
   - Expanded invisible-to-camera/glossy/transmission native Cycles architectural fill lights from `17` to `30` (including Ground SW corridor alcove, F1/F2/F3 central Zone F, SE L-wing corridors & offices, SW offices, NE stairwell, and F3 Executive Conference Room), plus full overhead linear LED fixtures and partitioned/furnished offices, labs, studios, and conference spaces across every single wing on Ground, F1, F2, and F3 (`cutaway_ground.png`..`cutaway_f3.png`).
7. **`INT-2` Wood Commons Mezzanine Guardrail & NE Glazed Stairwell Code-Compliant Detailing:**
   - Added a continuous **oak-and-glass mezzanine balustrade** along the entire right/south F1 Wood Commons mezzanine edge (`v = -13.80 m`), closing the 4 m atrium drop-off.
   - Rebuilt all 4 stairwells (including NE Glazed Stairwell) with a structural mid-landing concrete edge beam, continuous vertical stainless balusters every `0.35 m` + mid-rails on both flights, and recessed overhead landing ceiling luminaires (removing the low floating light bar).
8. **`INT-3` Architectural Ceilings, Diffusers, Baseboards, Framed Doors & Zero Raw Interior Brick:**
   - Upgraded `HAMP_Int_Ceiling_ACT` to a realistic **`2×4 ft` T-bar acoustic ceiling tile grid**, added 3D louvered **HVAC supply diffusers**, dark charcoal **rubber cove baseboards**, illuminated **EXIT signs**, and properly proportioned architectural oak doors (automatic double-leaf when `> 1.25 m`, fixing Lab 1's oversized door) with dark-bronze frames, recessed glass vision lites, stainless kickplates, and lever hardware.
   - Wrapped ALL convex interior step corners (Wood Commons NW/SW portal returns, High-Bay Crane Lab 3 left/right jog corners) in smooth painted drywall, tightened 4-sided interior plaster window jamb reveals (`pos + 0.194..pos + t + 0.026`), sealed HAMP 1144's left front-wall corner seam, and closed High-Bay Lab 3's upper F1 left wall with framed observation gallery glazing + ribbed NE overhead roll-up garage door & drum header.
9. **`INT-4` Contoured Furniture, Realistic Structural Testing Labs, Detailed Overhead Crane & Sculpted Botanicals:**
   - Upgraded all atrium/classroom/lab chairs (`add_ergo_chair`) to **contoured ergonomic swivel chairs** with 6-segment reclined curved backrests (crisp flat-capped segments, zero pillow shading), aligned slender T-armrests, pneumatic columns, and 5-star caster bases.
   - Rebuilt **Conner Structural Lab 2** with 4 sleek dark-steel open-grated testing tables topped with bolted steel H-frame load portals, blue hydraulic actuators, and Pratt truss specimens + background seminar tables.
   - Detailed **High-Bay Crane Lab 3**'s bright safety-yellow bridge crane (dark steel crane rails, bogie wheels, hoist trolley, blue electric motor, cable drum, twin wire cables, yellow sheave block, curved forged steel hook, pendant handset) and **contoured white bar-height task stools** (`add_bar_stool` with chrome circular footrings & 5-star caster bases).
   - Detailed **Lab 1** oak cabinets (toe-kicks, vertical door seams, stainless bar pulls, countertop equipment) and aluminum-framed whiteboards with marker trays & markers; upgraded **HAMP 1144** with gently reclined 11° contoured burgundy auditorium seats & walnut armrests; upgraded **HAMP 3144** with 60 packed-PNG `SAP2000 / CAD` stations, keyboards, and mice; upgraded **Swanlund Lounge** & **Green Roof Study Lounge F2** with smooth 32-segment curved green armchairs, laptops, and **lush 18-frond sculpted indoor ficus plants** (`add_indoor_ficus`) in tapered bronze planters.
10. **`INT-5` Upgraded Interior PBR Materials:**
    - Upgraded `HAMP_Int_Carpet_Slate` to **linear striated architectural carpet tile**, `HAMP_Int_Lab_EpoxyFloor` to **troweled epoxy concrete with control-joint grid**, and `HAMP_Int_Oak_Warm` to **vertical warm oak wood grain**.

# Exterior Discrepancy Checklist — Life Science Plant and Soils Laboratory (`life_science_plant_and_soils_laboratory`)

**Baseline Asset:** [life_science_plant_and_soils_laboratory.blend](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/modular/buildings/life_science_plant_and_soils_laboratory.blend)  
**Baseline LFS SHA-256:** `2929b4229137518619faad7bdbe5c4e9ea4bc4e273e87c715007866767425457` (`459,358` bytes; `641` objects / `639` meshes across subcollections `LSPS_Structure`, `LSPS_Facade`, `LSPS_Roof`, `LSPS_Interior`, `LSPS_Site`)  
**First-Pass Scripts & Renders Inspected:** `audit/batchC_life_science_plant_soils/apply_r2_*.py` through `apply_r5_*.py`, `exterior_west_r5.png`, `roof_top_r5.png`, `basement_cutaway_r5.png`, and `audit/batchC_life_science_plant_soils_preview.png`  
**Mode:** `exterior_only` (`AGENT_BRIEF.md` §1.6 — target ≥ 9.5 / 10.0 on official exterior rubric, all 7 gates passing)

---

## 1. Critical Gate & Render-Harness Blockers in Baseline Asset (`2929b4229137...`)

| Gate / Constraint | Baseline Status | Concrete Defect in Current Asset | Required Second-Pass Fix |
|---|---|---|---|
| **`collection` (`AssetRoot` at identity)** | **FAIL** | `inspect_asset_r2.json` confirms `Asset_life_science_plant_and_soils_laboratory` contains **no `AssetRoot` empty object**; objects live inside 5 unparented subcollections (`LSPS_Structure`, `LSPS_Facade`, `LSPS_Roof`, `LSPS_Interior`, `LSPS_Site`). | Create `AssetRoot` (`EMPTY` at `(0,0,0)`, identity rotation/scale) inside `Asset_life_science_plant_and_soils_laboratory` and parent every exported object to `AssetRoot`. |
| **`sp_render.py` Below-Grade Plinth Defect (`AGENT_BRIEF.md` §1.5/§1.6)** | **CRITICAL DEFECT** | `apply_r4_basement_and_roof_refinement.py` added two full-footprint below-grade slabs (`B` at `Z = -3.658 m` and `SB` at `Z = -7.315 m`; `local_bounds_m` `Z_min = -7.295 m`). Because `sp_render.py`'s `add_ground()` places `SP_Ground` at `Z_min`, the ground drops `7.30 m` below grade and exposes floating underground basement boxes in every official review render! | Remove below-grade geometry (`B`, `SB`, below-grade cold room shell) so `Z_min >= 0.0 m` (`AGENT_BRIEF.md` §1.5 coordinator ruling: *"Don't model fully below-grade levels... if geometry from an earlier revision sits below grade and drops SP_Ground in the official renders, fix it, because that is an exterior defect"*). Keep and reposition the existing above-grade R2 lab equipment (15 dryers, 4 grinders) onto the corrected `F01` (`Z=0.00 m`) / `F02` (`Z=+3.51 m`) plates! |
| **`no_unresolved_material_discrepancy`** | **FAIL** | Baseline models a fictional **4-story (`10.97 m`) uniform brick prism**, extrudes both the North Ramp and South Connector to 4 stories, pastes a fictional diagonal blue-green glass greenhouse onto the South wall, and fills West/North bays with giant square grey precast blocks. | Rebuild exterior shell on the exact 12-vertex GIS ring (`V01–V12`) as a **2-story (`+7.66 m` deck / `+8.28 m` parapet) Walter Scholer brick-and-limestone lab bar** with a **2-story `+5.1°` sloped North Ramp Corridor (`+7.71 -> +8.96 m`)** and a **1-story flat dark-charcoal South Connector (`+3.95 m`)**. |
| **`no_footprint_regression`** | **PASS (Preserve!)** | Baseline ground slab matches the 12-vertex Purdue GIS `FID 917`/`916` ring within `0.00001 m` (`X=[-30.998, +30.998] m, Y=[-17.804, +17.804] m`, whereas the fictional glass box slightly protruded to `Y=-18.007 m`). | Keep structural exterior walls strictly on `V01–V12` (`X=[-30.998, +30.998], Y=[-17.804, +17.804] m`); exclude out-of-ring site pads (East fenced chiller yard, SW pad transformer, NE 1S shed) as documented in `README.md` §1.3. |

---

## 2. Prioritized Architectural & Visual Discrepancies (Ranked by Rubric Impact)

### Priority 1 — Identity Confusion, Story Count, Wing Heights & Roof Silhouette (*Proportions, massing and roof* — 2.0 pts)

1. **D-01: Neighbor Identity Mix-Up — Fictional Attached Glass Greenhouse & Precast/Metal-Panel Cues Borrowed from Neighboring `AAPF` (2018) and `LSR`.**
   - *Baseline (`exterior_west_r5.png`, `audit/batchC_life_science_plant_soils_preview.png`):* Attaches a tall shed-roofed blue-green glass curtain-wall box (`Y = -18.0 to -12.9 m`, `X ≈ -15 to +15 m`) across the center-south facade and fills half the brick bays with solid light-gray precast squares, based on misreading a 2019 S Russell St Street View (`S15` bottom-right) of neighboring **Ag Alumni Seed Phenotyping Facility (`AAPF`, 160 S Russell St, `FID 915`)**.
   - *Evidence (`S02`, `S03`, `S07`–`S12`, `S15`, `D01`, `D02`):* LSPS (`FID 917`/`916`) has **zero** curtain-wall greenhouse bays and **zero** gray metal/precast spandrel panels (`S15` top panel shows LSPS and AAPF side-by-side)! Its entire `61.81 m × 16.61 m` main bar is classic 1950 Walter Scholer red-brown brick with buff Indiana limestone window surrounds and parapet coping. Delete the fictional glass greenhouse volume completely.
2. **D-02: Wrong Above-Grade Story Count & Building Height (`4 Stories / 10.97 m` Modeled vs. `2 Stories / +7.66 m Deck, +8.28 m Parapet`).**
   - *Baseline:* Interpreted GIS `NUM_LEVELS=4` and `Extrution=36` as four 9-foot (`2.743 m`) above-grade stories (`main_wall_height = 10.97 m`, `Z_max = 11.64 m`, 3 upper interior floor slabs `F1, F2, F3`).
   - *Evidence (`D02` Purdue BEP `2026-05-05`, `S11` 2018 3DEP LiDAR, `S02`, `S03`, `S05`, `S15`):* Official Purdue BEP states verbatim: *"LSPS is a linear building containing **three floors: basement, first and second. The first floor is at street level.**"* 2018 3DEP QL2 LiDAR (`1,206` interior roof points) measures the flat roof deck at **`197.26 m` NAVD88 (`+7.66 m` above `G_REF = 189.60 m`)** and the limestone parapet coping rim at **`197.87 m` NAVD88 (`+8.27 m` above `G_REF`; `+8.38 m` above West threshold in `S15`)** — **3.3 m (`30%`) lower than the baseline model**! Floor-to-floor height from `F01` (`0.00 m`) to `F02` (`+3.51 m`) is verified to ±1 cm by `S01` + `S15`.
3. **D-03: Wrong Massing & Slope of the North Ramp Corridor (`V03–V04–V05–V06`, Connecting to Lilly Hall).**
   - *Baseline (`exterior_west_r5.png`, `roof_top_r5.png`):* Extruded `V03–V06` (`3.19 m × 14.13 m`) as a level `10.97 m` tall 4-story wing with giant square precast panels.
   - *Evidence (`D02` BEP, `S11` LiDAR Section `B-B'`, `S02`, `S03`, `S07`, `S15`):* `V03–V06` is a **2-story enclosed sloped ramp corridor** (`ramps on each floor connecting to Lilly Hall`). Its limestone-coped parapet and ballasted sloped roof **rise steadily northward at `+5.1°` (`~1:11` slope)** from **`+7.71 m`** (`197.31 m` NAVD88) at LSPS (`Y = +3.7 m`) to **`+8.96 m`** (`198.56 m` NAVD88) at Lilly Hall (`Y = +17.8 m`), with **4 columns of stepped single `1-over-1` windows following the ramp slope**!
4. **D-04: Wrong Height & Cladding of the South Greenhouse Connector (`V09–V10–V11–V12`).**
   - *Baseline:* Extruded `V09–V12` (`4.23 m × 4.88 m`) to full `10.97 m` 4-story brick height inside a fictional glass box.
   - *Evidence (`D02` BEP, `S02`, `S08`, `S10`, `S11` LiDAR):* `V09–V12` is a **1-story enclosed corridor exit** (`4.23 m` E-W × `4.88 m` N-S) rebuilt with AAPF in `2017–2018` as a **flat-roofed windowless dark-charcoal metal-panel link (`roof Z = +3.95 m`, LiDAR `193.14–194.10 m` NAVD88)** tucked cleanly below LSPS's continuous 2nd-floor limestone ribbon sill (`Z = +4.11 m`) in Bay `S06`!

---

### Priority 2 — Per-Face Window Schedules, Continuous Limestone Ribbon Surrounds & Reveals (*Windows and openings* — 3.0 pts)

5. **D-05: Missing Walter Scholer Continuous 4-Sided Indiana Limestone Ribbon Surrounds & 4-Sash-Per-Bay Lab Fenestration on South & North Main Walls.**
   - *Baseline (`exterior_west_r5.png`):* Punches individual isolated square cutouts (`4 rows high`), filling half with flat light-gray precast polygons (`no glass`) and half with dark teal single panes, plus 3 continuous horizontal stone bands wrapping all walls.
   - *Evidence (`S02`, `S03`, `S04`, `S07`, `S15`):*
     - **NO continuous horizontal story bands** wrap the brick walls! Instead, LSPS uses **bold projecting (`+2.5 cm`) 4-sided Indiana limestone "picture-frame" ribbon surrounds** (`2.02 m` outer height: `0.18 m` sill, `1.63 m` sash height, `0.21 m` lintel; `0.20 m` end jambs):
       - **South `F02` (`V08 -> V01`):** **ONE continuous `57.0 m` 12-bay limestone ribbon surround** (`2.40 m` solid brick corner piers at ends) containing **`12 bays × 4 white 1-over-1 sashes = 48 windows`**, separated by **11 narrow red-brick structural piers (`0.58 m` wide; `4.75 m` bay module)**!
       - **South `F01` (`V08 -> V09` & `V12 -> V01`):** **TWO symmetrical `23.2 m` 5-bay limestone ribbon surrounds** — East `S08–S12` (`5 × 4 = 20` sashes) and West `S01–S05` (`5 × 4 = 20` sashes) — with **solid brick** in Bay `S07` (east of connector) and flanking the central 1-story South Connector (`S06`)!
       - **North `F01` & `F02` (`V02 -> V03` West Half & `V06 -> V07` East Half):** Matching 2-story continuous 4-sided limestone-framed 4-sash-per-bay ribbons (`5 × 4 = 20` sashes per floor on West half `V02–V03` directly verified in `S04` + `S15`; `5 × 4 = 20` sashes per floor on East half `V06–V07` east of the `V06` utility bay, constrained by the `4.75 m` Scholer module).
6. **D-06: Wrong West (`V01–V02`), East (`V07–V08`), and North Ramp (`V03–V06`) Fenestration & Missing Exit Doors.**
   - *Baseline:* Models 4×4 = 16 solid gray precast squares on West (`V01–V02`), uniform 4-story grids on East (`V07–V08`) and North Ramp (`V03–V06`), and **zero exterior doors** on East or West!
   - *Evidence (`S01`, `S03`, `S07`, `S14`, `S15`, `D02`):*
     - **West End Wall (`V01–V02`, `16.573 m`, `S15`):** Asymmetric single-corridor Scholer layout — **`4.83 m` solid red-brown brick NW stairwell expanse** (`Y = +4.13 to -0.71 m`), followed southward by **4 columns at `2.58 m` c/c** (`1.33×2.02 m` 4-sided limestone surrounds):
       - **`W4` (`Y = -1.38 m`):** `1-over-1` window on `F01` + `1-over-1` window on `F02`.
       - **`W3` (`Y = -3.96 m`, hallway axis):** **West Hallway Double Exit Doors** (`1.47×1.97 m` silver/white metal doors w/ upper vision lites in `1.87×2.21 m` 3-sided stone portal + bronze clamshell light above) on `F01` + **`1-over-1` window on `F02`**.
       - **`W2` (`Y = -6.54 m`):** `1-over-1` window on `F01` + `1-over-1` window on `F02` (followed by green Purdue building plaque at `Y = -7.82 m`).
       - **`W1` (`Y = -9.12 m`):** `1-over-1` window on `F01` + **white/silver horizontal-blade aluminum mechanical louver** inside matching `1.33×2.02 m` 4-sided limestone surround on `F02`! Followed by **`2.66 m` solid brick SW corner pier** to `V01`.
     - **East End Wall (`V07–V08`, `16.652 m`, `S01` + `S03` + `S14`):** Exact mirror-corridor 4-column layout (`shifted -0.80 m in Y` along building tilt) — **`4.84 m` solid brick NE stairwell wall** (`Y = +3.34 to -1.50 m`, `PPDL Reserved Parking` sign at `Y = -1.31 m`), **`E4`** (`Y = -2.17 m`, Room 116 `1-over-1` window on `F01` & `F02`, `S01`), `0.98 m` brick pier (`S01`), **`E3`** (`Y = -4.75 m`, **East Hallway Double Exit Doors** in `S01` + `F02` window), **`E2`** (`Y = -7.33 m`, behind chiller yard), **`E1`** (`Y = -9.95 m`, `1-over-1` glazed window on BOTH `F01` & `F02` verified in `S03` — no louver on East!), and **`2.69 m` solid brick SE corner pier** to `V08`.
     - **North Ramp Corridor (`V03–V04` West & `V05–V06` East, `14.1 m`, `S15` + `S07` + `S03`):** **4 columns of single (`1-over-1`) windows in `1.33×2.02 m` 4-sided limestone surrounds** at `3.15 m` c/c (`Y = +5.65, +8.80, +11.95, +15.10 m`) on `F01` and `F02`, stepping upward at `+5.1°` (`+0.28 m` per column) from South to North!

---

### Priority 3 — Signature Details, Rooftop Equipment & Material/Color Fidelity (*Signature architecture* 2.5 pts + *Materials & colour* 1.5 pts)

7. **D-07: Missing Parapet Coping Profile, Window Reveals, White `1-over-1` Sash, and Rooftop Exhaust Layout.**
   - *Baseline:* Flat uniform gray roof slab with 8 identical tiny generic boxes (`roof_top_r5.png`); dark charcoal window frames (`apply_r5_fenestration_refinement.py`) flush with shallow panels; dark blue-green reflective glass.
   - *Evidence (`S01`, `S02`, `S07`–`S11`, `S15`):*
     - **Brick & Mortar (`S01`, `S15`):** Variegated warm mid-century Purdue red-brown wire-cut brick in **6-course Common bond** (`5 stretchers + 1 header`, `67.7 mm` course height) with crisp pale buff-grey mortar joints.
     - **Indiana Limestone Trim (`S01`, `S02`, `S03`, `S15`):** Warm cream-buff cut Indiana limestone (`+2.5 cm` proud of brick) for the continuous **`0.31 m` high (`Z = +7.97..+8.28 m`) parapet coping cap**, complete 4-sided ribbon & punched window surrounds, and 3-sided entrance door portals.
     - **Window Frames, Blinds & Floor Slabs (`S01`, `S02`, `S15`):** **Clean white painted/anodized aluminum `1-over-1` sash frames** (NOT dark charcoal!) recessed **`0.10 m`** inside the limestone surrounds, with clear lightly reflective glass, pale horizontal venetian blinds on selected upper sashes (`S01`), and interior slabs strictly at `Z = 0.00 m` and `Z = +3.51 m`.
     - **Roof Membrane & Equipment (`S02`, `S07`–`S11`, `S15`):** Bright white TPO membrane (`Z = +7.66 m`) with 4 subtle drainage sumps, **West & East `2×2` dark quad curb clusters** (`X ≈ -27.8 m` & `+28.2 m`), **South-center white shaft bulkhead** (`X = +1.5, Y = -10.8 m`, `+0.96 m`), **N-S row of 4 spun-aluminum mushroom exhaust fans** (`X = +4.8 m`), and **~14 silver metal laboratory fume-hood / sample-dryer exhaust stacks & blowers** (`+0.5 to +2.96 m`, including the tall cylindrical silver flues visible from Lot 47 in `S15` and SW oblique `S02`).

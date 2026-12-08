# Exterior Discrepancy Checklist — Windsor Halls (`massing_windsor_halls_80aeb51`, Rank #102)

- **Compared baseline asset:** `modular/buildings/massing_windsor_halls_80aeb51.blend` (LFS OID SHA-256 `c6dd5a4fa121afa0619e545de29717ab759396396654c16075ebbd7899bdd1a9`, `541,615` bytes, `196` objects in `Asset_massing_windsor_halls_80aeb51`; built by `modular/buildings/build_windsor_halls.py`; first-pass R4 score `8.1/10`).
- **Inspected baseline renders (`origin/master:audit/windsor_halls/previews/`):** `windsor_halls_overview_r4.png`, `wood_frontage_r4.png`, `warren_frontage_r4.png`, `vawter_frontage_r4.png`, `windsor_schematic_interior_r4.png`, and `windsor_dining_schematic_r4.png`.
- **Root / Coordinate Note (`modular/AGENTS.md` & `AGENT_BRIEF.md` §5):** Baseline currently uses an empty named `"Placement Origin | Windsor campus anchor"` with unparented sibling meshes in `Asset_massing_windsor_halls_80aeb51`. The second-pass builder must ensure a single identity-transform **`AssetRoot`** parent for all objects inside `Asset_massing_windsor_halls_80aeb51` while preserving the verified local building frame (`placement_origin_xy_m = [-617.8, -96.6]`) and exact GIS structural footprint rings (`IoU 0.9999998+`).

Ranked by visual severity and official second-pass exterior rubric impact (`Windows & openings` 3.0 · `Signature architecture` 2.5 · `Proportions, massing & roof` 2.0 · `Materials & colour` 1.5 · `Consistency across views` 1.0):

---

## 1. Critical `sp_render.py` Subgrade Plinth Defect (`min_z = -2.80 m`) & Gross Roof Over-Height (`25.94 m` vs. `17.75 m`) (`Proportions, massing & roof` — 2.0 pts; `Consistency` — 1.0 pt)
- **Baseline defect (`build_windsor_halls.py` L26–30, L497–506; `local_bounds_m` Z `[-2.80, +25.94] m`):**
  1. Places Windsor Dining Court (`FID 66`) down at **`zbase = -2.80 m`** (and interior dining floor at `-2.65 m`), while shifting Warren, Wood, and Vawter upward by raw GIS `Elevation` differences (`zbase = +2.93 m`, `+3.26 m`, `+2.23 m`). Because `scripts/second_pass/sp_render.py` places `SP_Ground` at `min_z` (`-2.80 m`), all three residence halls float **`5.0 to 6.1 m` above the ground plane** in official second-pass exterior renders (`AGENT_BRIEF.md` §1.5/§1.6).
  2. Stacks `14.4 m` walls + `7.5–9.0 m` roof rises atop `+2.23..+3.26 m` bases, pushing roof peaks to **`Z = +25.94 m` (`85.1 ft`)** — **more than `8.2 m` (`27 ft`) too tall** — and extrudes **1-story wings as full 4-story `23–25 m` towers**!
- **Real-building truth (`S01`, `S02`, `S03`, `S14`, `S16`, `S18`):**
  - **Ground datum (`Z = 0.000 m`):** Anchor `Z = 0.000 m` to the perimeter bare-earth LiDAR median **`g_ref = 190.324 m` NAVD88 (`624.42 ft`)** and **terminate all exterior plinths and `FID 66` walls at `Z >= 0.000 m`** (zero geometry below `Z = 0.000 m`).
  - **Uniform Residence Hall Heights (`FIDs 63, 64, 65`):** All three halls have **3 full main stories + raised basement plinth + 4th-floor attic gables**, with sloped gutter eaves at **`Z = +11.45 m`** (`crenellated parapets +12.10–+12.60 m`) and **crisp `48.0°–48.2°` (`13.35:12`) pitched slate ridges peaking uniformly at `Z = +17.70 to +17.76 m`** (`208.02–208.08 m` NAVD88; Tudor brick chimneys to **`Z = +18.35–+19.21 m`**).
  - **1-Story Sub-Masses Falsely Extruded to 4 Stories in R4:**
    - **Wood Hall SW Flat-Roofed Wing (`D14–D20`):** Actually a **1-story flat dark-EPDM roofed wing** with deck at **`Z = +2.01 m`** and white-coped perimeter parapet / SE vestibule at **`Z = +2.57 m`** (`S01, S02, S03`).
    - **Vawter Hall NW Vestibule (`V48–V50`, `VAWT7`):** Actually a **1-story brick/limestone vestibule & bay plinth** at **`Z = +4.28 m`** (`S01, S03, S16, S18`), NOT a 4-story projection.

---

## 2. Smooth Blue "Pillow" Distance-Field Roofs & Missing Windsor Dining Court (`FID 66`) Slate Gable Pavilion (`Proportions, massing & roof` — 2.0 pts; `Signature architecture` — 2.5 pts)
- **Baseline defect (`build_windsor_halls.py` L161–182, L215–250; `windsor_halls_overview_r4.png`, `vawter_frontage_r4.png`):**
  - Generates rounded, pillow-like blue distance-to-boundary smoothed domes over `FIDs 63–65` with comical narrow triangular "witch-hat" spikes (`gabled dormer 1 & 2`) and **zero chimneys, zero limestone gable parapets, zero cross-gables, and zero wall dormers**.
  - Models **Windsor Dining Court (`FID 66`)** as a featureless `0.4 m`-rise flat slab buried at `-2.8 m`, completely omitting its centerpiece 2005 architectural superstructure!
- **Real-building truth (`S01`, `S02`, `S03`, `S04`, `S10`, `S13`, `S14`, `S16`):**
  - **Residence Hall Roofs (`FIDs 63–65`):** Planar **`48.05°` (`13.35:12`)** dark charcoal-weathered slate gable roofs with crisp straight ridges along each arm's centerline, mitered valleys at the `135°` chevron knuckles, **stepped Indiana limestone gable-end parapets with kneelers and finials** on every wing end (`V00, V18, W41, W60, D24, D59`) and principal cross-gable (`W19, V36, D34–40` + wing cross-gables), **brick/stone-coped wall dormers**, and **13 tall red-brick Tudor chimneys with limestone caps** (`4` on Vawter, `3` on Warren, `6` on Wood — exact XY/Z measured in `S03`).
  - **Windsor Dining Court (`FID 66`):** Comprises **(a)** expansive light-grey concrete/paver **flat plaza roof decks at `Z = +2.12 m`** (`parapet coping +2.45 m`) north, south, and west, **(b)** a **prominent E–W `48.0°` slate-roofed Tudor gable pavilion** (`X = [-9.94, +20.08] m`, `Y = [19.72, 35.58] m`, ridge along `Y = +27.85 m` peaking at **`Z = +9.83 to +11.09 m`** at its West & East gables, with a **recessed flat mechanical court at `Z = +5.72 m`** cut into the middle of the ridge `X = [-10.0, +9.0] m`, `Y = [24.5, 31.2] m`), and **(c)** the **1-story slate-gabled Tudor NW entrance vestibule** (`C44–C47`) approached through the **`WINDSOR DINING` wrought-iron brick-pier archway** (`S16`).

---

## 3. Wood Hall's Focal Entrance Placed on Wrong Wing End (`D24` SE End vs. `D37` East Courtyard Center) & Missing Hall-Specific Portals/Oriels (`Signature architecture` — 2.5 pts)
- **Baseline defect (`build_windsor_halls.py` L197–203, `wood_frontage_r4.png`, `warren_frontage_r4.png`, `vawter_frontage_r4.png`):**
  - `main_frontage` selects `min(e[3])` (lowest Y!), placing Wood Hall's focal bay on **`D24` (`SE wing tip at Y = -58.2 m`)** as a flat grey pentagon with three stacked square windows — leaving Wood's actual grand East Courtyard center (`D34–D40`) completely blank!
  - Places generic flat lintel boxes on Warren (`W19`) and Vawter (`V00/V10`), omitting every hall's signature limestone oriels, copper bay windows, and Tudor arches.
- **Real-building truth (`S04–S16`):**
  - **Wood Hall (`FID 64`):** Grand **East Central Gable (`D34–D40`, `center (-40.05, -24.32)`, facing East `az = 89.7°`)** with **4-centered Tudor limestone arch**, `5-baluster` stone terrace railings, **2-story `2+3+2` (7-light) faceted Indiana limestone oriel bay**, F4 Gothic statue niche between twin casements, and apex finial (`S04, S07`); plus `D48` **1-story faceted limestone bay**, `D50` **oculus cross-gable**, `D29` **exterior-shoulder chimney turret**, and West Russell St portal/steps at `D10` (`(-55.1, -24.1)`).
  - **Warren Hall (`FID 63`):** **South Central Gable (`W19`, `center (+21.60, -13.59)`, facing South `az = 179.7°`)** with Tudor-arched portal + **2-story `1+2+1` projecting limestone oriel bay** (`S10`); **`W10` 1-story 5-sided patinated-copper bay window** on SW wing (`S10`); **`W30` 1-story stone-balustraded rectangular bay window** + F3 corbeled dormer oriel on SE wing (`S12`); **`W41` 2-story limestone oriel bay** on SE gable end (`S05, S14`); and **`W50` inner North courtyard portal** (`S14`).
  - **Vawter Hall (`FID 65`):** **North Central Gable (`V36`, `center (+21.83, +71.10)`, facing North `az = 359.7°`)** with **stepped limestone portal, split-flight concrete stairs, flanking `3-wide` transomed lounge windows, and F4 `3-shield` vertical stone plaque** (`S13`); **`V28` 2-story limestone oriel bay** over NE entrance (`S14`); **`V48–V50` 1-story `VAWT7` brick/stone vestibule + bay** (`S16`); and **`V10` inner South courtyard portal + semicircular terrace** (`S01, S14`).

---

## 4. Uniform 4-Row Single-Window Grid & False Per-Floor White Stripes vs. Authentic Tudor Fenestration Hierarchy (`Windows & openings` — 3.0 pts; `Materials & colour` — 1.5 pts)
- **Baseline defect (`build_windsor_halls.py` L373–454):**
  - Wraps **5 continuous white horizontal stripes** around every polygon at every floor level (`zbase+0.52`, `F1/F2/F3`, `top`) — a pattern completely absent from the real brick facades!
  - Stamps **4 uniform rows** of identical single-pane teal rectangles (`4.35 m` pitch) across every wall ≥ 3.4 m, ignoring basement windows, tall transomed F1 windows, paired casements, wall dormers, and solid gable/chimney bays, and leaving opaque dark-blue quads with no glazing realism.
- **Real-building truth (`S04`, `S07`, `S08`, `S10`, `S12`, `S13`, `S14`):**
  - **Only ONE continuous horizontal limestone water-table sill band (`Z ≈ +1.05 m`, atop the raised brick basement plinth)** runs along the lower walls; upper stories are uninterrupted warm red-brown English running-bond brick (`no inter-story stone belt courses!`), terminating at stone-coped eaves, wall dormers, or crenellated limestone parapets.
  - **True Vertical Fenestration Hierarchy:**
    - **Basement (`Z = +0.18..+0.92 m`):** Low paired/single rectangular windows in flush limestone surrounds below the `+1.05 m` water table.
    - **Floor 1 (`Z = +1.85..+4.25 m`, `2.40 m` tall):** **2-wide × 2-high transomed casements** (`2 tall lower casements + 2 upper square transoms` divided by carved stone mullions & transom bar, with stepped/eared Indiana limestone quoin surrounds), expanding to **3-wide** or **4-wide** transomed lounge windows at principal gable/lounge bays!
    - **Floor 2 (`Z = +5.55..+7.30 m`, `1.75 m` tall):** **Paired 2-light casements** (`no transom`) with central limestone mullion and eared limestone surround, dark bronze/charcoal frames (`#171713`), and diamond-leaded / multi-pane muntin articulation.
    - **Floor 3 (`Z = +8.63..+10.38 m`, `1.75 m` tall):** Matching **paired 2-light casements**, alternating between **steep brick/stone wall-dormer gables**, **crenellated stone-parapet bays**, and flush eave bays per each wing's exact rhythm.
    - **Floor 4 Attic Gables (`Z = +11.70..+13.35 m`):** Twin `[2-light] [2-light]` or single `[1-light]` / circular limestone oculus (`Wood NE cross-gable`) openings strictly inside main gable ends and cross-gables.

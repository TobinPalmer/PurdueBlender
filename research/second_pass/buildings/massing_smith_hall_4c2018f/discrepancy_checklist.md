# Exterior Discrepancy Checklist — Smith Hall (`massing_smith_hall_4c2018f`, Rank #70)

- **Compared baseline asset:** `modular/buildings/massing_smith_hall_4c2018f.blend`
- **Verified baseline SHA-256:** `5639edb7ce7781bb709a8abb8b6bece54d660f839346af50afddc5b220ed5782` (`256,047` bytes; 1 mesh object `'Smith Hall'` in `Asset_massing_smith_hall_4c2018f`, `9,532` vertices, `6,910` faces; built by `modular/buildings/build_massing_smith_hall_4c2018f.py`; known render: `audit/smith_hall/preview_detail.png`).
- **Note on root structure (`modular/AGENTS.md` & `AGENT_BRIEF.md` §5):** Baseline has a single mesh object `'Smith Hall'` with **no `AssetRoot` empty/parent**. The second-pass builder must ensure `AssetRoot` at identity transform inside `Asset_massing_smith_hall_4c2018f` while retaining the `massing` campus-space coordinate frame (`placement_transform = identity`).

Ranked by visual & official exterior rubric impact (`Windows & openings` 3.0 · `Signature architecture` 2.5 · `Proportions, massing & roof` 2.0 · `Materials & colour` 1.5 · `Consistency across views` 1.0):

---

## 1. Catastrophic Massing & Roof Error: Uniform 12.0 m 3-Story Flat Extrusion vs. 5-Mass Multi-Era Stepped Complex with Dual Hipped Roofs (`Proportions, massing & roof` — 2.0 pts; `Consistency` — 1.0 pt)
- **Baseline defect (`build_massing_smith_hall_4c2018f.py` L41–54, `preview_detail.png`):** Extrudes all 46 GIS vertices uniformly to **`Z = 12.0 m` (`3 stories`)** with a single **flat dark-grey polygon roof**, misinterpreting GIS `NUM_LEVELS = 3` (`Basement + Floor 1 + Floor 2`) as three full above-grade stories across every wing.
- **Real-building truth (`S01`, `S02`, `S03`, `S05`, `S12`, `S13`, `S15`):** Smith Hall comprises **five distinct height/roof masses** built across 1913, 1950, and 1972 (all `Z` relative to perimeter ground median `g_ref = 189.635 m` NAVD88):
  1. **`M1` 1913 Central Main Block (`X = -289.2..-249.2`, `Y = -432.8..-411.5`):** **2 stories above raised basement**, walls to boxed eave at **`Z = +9.10 m`** (`8.56 m` above North lawn `+0.54 m`), topped by a **steep `26.3°` (`6:12`) 4-sided terracotta hipped roof** rising to an E–W ridge at **`Z = +14.87 m`** (`Y = -423.13 m`), with `~0.9–1.4 m` overhanging eaves and **two square dark flat-roofed south-slope monitors** (`Z = +13.28 m`).
  2. **`M2` 1913 Rear Creamery Wing (`E24–E27`, `X = -279.0..-256.3`, `Y = -451.0..-438.6`) + Connecting Neck (`Y = -438.6..-432.8`):** **1 story (+ basement)**, eave at **`Z = +4.15 m`**, crowned by a **charcoal-brown `25.6°` cross-hipped T-roof** (E–W ridge at **`Z = +8.86 m`**, N–S stem ridge at `X = -267.5 m` meeting `M1`'s south slope; flat side decks on neck at `Z = +4.88 m`).
  3. **`M3` 1950 Northeast Wing (`E10–E20`, `X = -249.6..-229.4`, `Y = -441.3..-403.8`):** **1 story (+ basement)** flat white-TPO membrane roof at **`Z = +5.08 m`**, perimeter parapet coping at **`Z = +6.00 m`**, plus rectangular rooftop mechanical penthouse (`X = -242.8..-239.2, Y = -436.1..-431.9`, **`Z = +7.73 m`**) and 7 exhaust units.
  4. **`M4` 1950 Northwest Wing (`E04–E08`, `X = -305.7..-285.6`, `Y = -439.0..-403.0`):** **1 story (+ basement)** flat white-TPO membrane roof at **`Z = +5.58 m`** (`+6.00 m` parapet), stepping down south of `Y = -430.5 m` to **`Z = +5.07 m`** around courtyard entrance `SMTH7`.
  5. **`M5` 1972 Southwest Food Sciences Wing (`E35–E45` + `E01–E02`, `X = -307.7..-286.1`, `Y = -479.7..-430.6`):** **2-story** flat white-TPO membrane roof at **`Z = +6.62–6.72 m`**, parapet coping at **`Z = +7.05–7.15 m`**, linear spine of ~11 lab fume exhaust stacks (up to `Z = +9.77 m`), plus **1-story flat-roofed South Vestibule (`E41–E43`, `Z = +4.16 m`)** and **1-story East Service Canopy/Projection (`E36–E38`, `Z = +4.07 m`)**.

---

## 2. Main `SMITH HALL` Limestone Entrance Placed on Wrong Compass Face (`West E45` vs. `North E09`) & Missing Forecourt Cheek Walls (`Signature architecture` — 2.5 pts)
- **Baseline defect (`build_massing_smith_hall_4c2018f.py` L55, L75–84, `preview_detail.png`):** Selects `entry = max(e for e in edge if e[4].x < -0.7 ...)` — placing the building's sole limestone entrance on the **West rear lab wall `E45` (`X ≈ -307.1, Y ≈ -460.0`)** of the 1972 Food Sciences addition! Meanwhile, the actual historic North front facade `E09` (`Y = -411.7 m` facing Mitch Daniels Blvd) has **zero doors** and only generic pasted squares.
- **Real-building truth (`S01`, `S04`, `S05`, `S06`, `S16: SMTH2`):**
  - The classical **`SMITH HALL` Indiana limestone entrance portal (`SMTH2`)** is centered on **`E09` (`North facade of M1`, `X = -267.43 m, Y = -411.73 m`, facing North `az = 0.7°`)**.
  - It features a **projecting red-brick forecourt terrace** framed by low brick cheek walls (`~0.85 m` high) with bush-hammered Indiana limestone coping slabs, wide stepped limestone pilasters, a **deeply recessed (`~1.7 m`) brick-lined open vestibule** leading to recessed dark-bronze automatic double doors, an incised **`SMITH HALL`** Roman-serif limestone frieze and projecting cornice hood, a modern dark wall lantern sconce on the west brick pier, and a **wide tripartite L2 stairwell window** seated directly atop the portal cornice.
  - Secondary entrances must also be placed at their verified locations: **`SMTH6`** centered on `E26` (`South Creamery wall`, with concrete landing, steps, and west ADA ramp), **`SMTH7`** in the SW inner courtyard (`v29–v34`), **`E41–E43`** South vestibule on `M5`, and **`E18`** SE entrance (`OSM 3066644656`) + sunken service ramp on `M3`.

---

## 3. Generic 3-Row Pasted Window Boxes vs. Era-Specific 1- and 2-Story Fenestration, Mullions & Spandrels (`Windows & openings` — 3.0 pts)
- **Baseline defect (`build_massing_smith_hall_4c2018f.py` L57–71):** Applies a blind `4.0 m` loop placing **3 rows** of small `1.45 × 1.55 m` stone-ringed single-pane boxes protruding `+0.07 m` proud of the wall on every edge ≥ 4 m, with **zero mullions**, **zero recessed reveals**, **wrong floor counts** (3 rows on 1-story wings `M2`, `M3`, `M4`!), and **no glazing transparency/interior backing** (opaque dark teal boxes).
- **Real-building truth (`S04`, `S05`, `S06`, `S10`, `S12`, `S15`):**
  - **Recessed masonry reveals (`~0.12–0.15 m` deep)** with **flat brick soldier-course heads** and **projecting Indiana limestone sills** — never 4-sided stone picture frames proud of the wall.
  - **`M1` (1913 Main Block):** `11` North bays (`2 + 3 + Portal + 3 + 2`), `6` East/West L2 clerestory bays (`3 + 3` above 1950 wing roofs), and `6` basement plinth windows on exposed original walls. Modernized **dark olive-bronze anodized aluminum** units: on L1 (`~1.55 × 2.45 m`), an **upper ~28% solid dark-bronze spandrel panel** above a **2×2 (4-pane)** sash; on L2 (`~1.55 × 2.25 m`), matching dark-bronze multi-pane sash tucked below the eave soffit; over the North portal, a **wide 3-part (`1:2:1`) L2 window**.
  - **`M3` & `M4` (1950 NE & NW 1-Story Wings):** **Single story** of tall rectangular openings (`5 bays` on `E11` and `E07` at `3.05 m` spacing; `~1.60 × 2.50 m`), modernized with an **upper ~40% light-grey/off-white insulated spandrel panel** above a dark-framed lower vision sash (`S04` left edge).
  - **`M5` (1972 SW Wing):** **2 stories** of Scholer brick/limestone laboratory bays (`S15`), not 3 stories.

---

## 4. Missing R. P. Daggett Signature Trim, Brick Pilasters, Stone Capitals & Parapet Fascias (`Signature architecture` — 2.5 pts; `Materials & colour` — 1.5 pts)
- **Baseline defect (`build_massing_smith_hall_4c2018f.py` L72–73):** Places two generic `0.10 m` horizontal stone bands at `Z = 4.5 m` and `8.2 m` and a single flat `0.32 m` top coping at `Z = 11.84 m`.
- **Real-building truth (`S04`, `S05`, `S06`):**
  - **Signature Daggett L1 Sill Band (`M1`):** Above the `~0.45 m` limestone base plinth and `~0.38 m` (6-course) red-brick apron wraps a **tripartite horizontal belt (`~0.37 m` total height)**: thin lower limestone stringcourse + vertical red-brick soldier band + upper limestone stringcourse continuous with L1 window sills.
  - **Brick Pilasters & Limestone Capital/Frieze Blocks (`M1`):** Shallow brick pilasters frame the corner bays (`2` bays), inner bays (`3` bays), and portal bay (`1` bay), crowned under the boxed eave by **stepped Indiana limestone capital blocks flanking a brick soldier frieze**, with dark vertical rainwater downspouts in the `2|3` bay breaks (`S04`, `S06`).
  - **1950 Wing Parapet Fascia (`M3`, `M4`):** Continuous **double-course Indiana limestone fascia band** near the top of the `Z = +6.00 m` parapet capped by dark sheet-metal coping (`S05`), plus continuous L1 limestone sill band aligned with `M1`.
  - **Roof & Masonry Palette (`S01`, `S02`, `S04`):** Baseline uses flat uniform shader colors with zero brick/mortar texture and a black-grey flat roof; real building has **high-contrast red-brown wire-cut brick with bright cream mortar joints**, buff-grey **Bedford Indiana limestone**, **terracotta-salmon hipped roof** on `M1`, **charcoal-brown cross-hipped roof** on `M2`, and **light off-white TPO membrane** on flat decks `M3`, `M4`, `M5`.

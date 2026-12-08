# Winifred Parker Hall (`winifred_parker_hall`) — Exterior Discrepancy Checklist

**Evaluated Baseline Asset:** `modular/buildings/winifred_parker_hall.blend`  
- **SHA-256:** `92fa120794470d93a253d04f35ca0852caea7d05982a5f4e02b285fd914045a9` (`582` objects / `581` meshes, `18` procedural materials)  
- **Inspected Baseline Evidence:** `audit/winifred_parker_hall/independent_grade_r5_extract.json`, `audit/winifred_parker_hall/build_gis_candidate.py`, `audit/winifred_parker_hall/gis_shell_exterior.png`, `audit/winifred_parker_hall/baseline_exterior.png`, `renders/winifred_parker_hall/winifred_parker_hall_render.png`, and `renders/material_review_next/winifred_parker_hall_after.png`.

**Overall Assessment:** While the R5 first-pass revision traced the 66-vertex Purdue GIS `FID 879` ground polygon for its upper brick shell (`IoU 0.9999999`), **nearly every three-dimensional architectural feature, floor count, building height, curtain-wall spine, corner lounge, canopy, rooftop mass, opening count, and site bound in `92fa1207` contradicts the real building**, because R5 had only a single raking East photo (`official_purdue_photo_2021.jpg`) and misinterpreted GIS attribute `CountOfFLO = 6` (which includes the `-16 ft` basement) as 6 above-grade stories.

---

## Ranked Exterior Discrepancies (Highest Visual & Rubric Impact First)

### D01 — CRITICAL: False 6-Story Shell & `+20.20 m` Roof vs. True 5-Story Building (`+17.94 m` Deck / `+18.41 m` Parapet)
- **Baseline (`92fa1207`):** Models **5 upper residential window rows (`F0..F4`) above a `4.20 m` ground story = 6 above-grade stories**, extruding `Parker_GIS_Continuous_Upper_Shell` to **`Z = +20.20 m`** (`+20.32 m` roof slab) and **`Z_max = +23.40 m`** penthouses (`winifred_parker_hall_render.png`, `gis_shell_exterior.png`).
- **Real Building (`s01`, `s04`, `s05`, `s07`, `s17`, `s18`, OSM `way/327303065`):** Strictly **5 stories above grade (`1F` ground + `4` residential floors `2F, 3F, 4F, 5F`)**. Classified 2018 3DEP QL2 LiDAR (`n = 3,705` roof returns across all wings) proves a uniform flat TPO roof deck at **`Z = +17.94 m`** (`58.86 ft`) and brick parapet coping at **`Z = +18.41 m`** (`60.40 ft`). GIS `F02..R` (`31.3, 42.0, 52.7, 63.4, 74.1 ft`) carries a `+16.0 ft` datum offset from basement `B = -16`; subtracting `16.0 ft` yields exact floor datums **`FFL1 = 0.00 m`, `FFL2 = +4.66 m` (`15.3 ft`), `FFL3 = +7.93 m` (`26.0 ft`), `FFL4 = +11.19 m` (`36.7 ft`), `FFL5 = +14.45 m` (`47.4 ft`), Structural Roof = `+17.71 m` (`58.1 ft`)**.
- **Required Fix:** Rebuild as a 5-story building (`1F` + 4 upper residential rows `2F–5F`), lower main roof deck to `+17.94 m` and brick parapet coping to `+18.41 m`, and align interior floor slabs to `0.00, +4.66, +7.93, +11.19, +14.45 m`.

### D02 — CRITICAL: Missing SE 5-Story Angled Precast-Framed Glass Lounge Wedge (`V46->V45->V44`)
- **Baseline (`92fa1207`):** Extrudes `V46->V45->V44` (`(-5.304, -30.074)` to `(+2.052, -32.061)`) as a completely **windowless, blank red-brick wall kink** capped at the flat roof (`gis_shell_exterior.png`).
- **Real Building (`s01`, `s02`, `s11`, `s15`, `s17`):** Winifred Parker Hall's signature Third Street landmark is a **5-story (`1F–5F`) angled architectural-precast-and-glass sky-lounge wedge** rising **`~0.45 m` higher than the brick parapet (`to Z ≈ +18.85 m`)**, framed in smooth warm-buff precast concrete with `2-lite + 3-lite` floor-to-ceiling curtain-wall bays on its `7.62 m` SSW face, an acute mullioned glass SE corner (`zero brick pier at V45!`), a `1-bay` glazed east return (`V45->V44`, `4.21 m`), and a cantilevered silver-anodized `1F` SE entrance canopy over double aluminum doors.
- **Required Fix:** Model the full 5-story (`Z = 0.00..+18.85 m`) buff-precast and clear low-E curtain-wall lounge wedge on `V46->V45->V44`, with interior floor slabs, precast corner column back-wrap (`s11`), and `1F` SE entrance canopy.

### D03 — CRITICAL: Missing Both 5-Story Stepped Precast & Glass Courtyard Spines (`V16->V17` & `V07->V08`)
- **Baseline (`92fa1207`):** Models the inner courtyard spine walls (`V16->V17` and `V07->V08`, each `14.83 m` wide) as solid red brick with a few misaligned punched windows (`gis_shell_exterior.png`).
- **Real Building (`s05`, `s06`, `s07`, `s08`):** Both `14.83 m` west-facing courtyard back walls are **100% floor-to-ceiling (`1F–5F`) stepped/sawtooth buff-precast curtain-wall spines**: **3 stepped precast-concrete frames** (`[1+2, 1+2, 2+1]` lites in North Courtyard `s08`; `[2+1, 1+2, 2+1]` lites in South Courtyard `s07`) separated by **4 narrow full-height recessed vertical clear-glass reveal slots**, over a continuous 6-bay `1F` aluminum storefront curtain wall!
- **Required Fix:** Replace solid brick on `V16->V17` and `V07->V08` with the 3-bay stepped buff-precast curtain-wall frames (`2F–5F`), 4 recessed vertical glass slots, and full-width `1F` storefront glazing.

### D04 — CRITICAL: Missing SW 5-Story Precast Curtain-Wall Recess & West Entrance Canopy (`V00->V02`)
- **Baseline (`92fa1207`):** Leaves `V00->V02` (`X = -41.85 m, Y = -30.01..-21.47 m`) as a blank solid red-brick notch after `build_gis_candidate.py` deleted `West bays 0–3`.
- **Real Building (`s05`, `s06`, `s07`, `s09`):** `V01->V02` (`6.40 m`) is a **5-story (`1F–5F`) smooth buff-precast-framed curtain wall** (`narrow north lite + precast pier + wide 2-lite window` per floor) abutting a `2.13 m` solid red-brick SW corner pier (`V00->V01`), with **Starbucks / West Vestibule double glass doors** under a **cantilevered silver metal canopy** at `1F` (`s07`), plus `1 column` of single punched windows (`2F–5F`) centered on the `7.32 m` West Nose (`V03->V04`).
- **Required Fix:** Model the `V01->V02` 5-story buff-precast curtain wall, `1F` West canopy & double doors, `V02->V03` `1F` glass return, and `1` centered single-window column on `V03->V04`.

### D05 — HIGH: Wrong Window Counts, Single-vs-Paired Grammar, & Missing Pilasters/Trim on All Brick Elevations
- **Baseline (`92fa1207`):** Uses uniform single-width dark slabs across 5 upper rows (`12` per row on South `B0..B11`, arbitrary grid on East with a fake 2-story curtain-wall patch in the middle of `gis_shell_exterior.png`, and deleted trim belts).
- **Real Building (`s01`–`s08`, `s14`, `s15`, `s19`):**
  - **South (`V00->V46`):** **8 single windows/floor** (`4` recessed `5.48 m` pairs separated by **three `2.44 m × 7.6 cm` projecting brick pilasters** `V61–V62`, `V56–V57`, `V52–V53`), NOT 12!
  - **East (`V41->V30`):** **16 bay groups (`22` openings/floor)** in exact Suite/Bedroom sequence S->N: **`[S, S, P | S, S, P | P, S, S | P | P, S, S | S, S, P]`**, with **NO** upper-floor curtain wall on the East facade!
  - **West Wing Ends (`V20->V22` & `V10->V13`):** **`3 + 3 = 6` single windows/floor** each (`[2+1 | central brick reveal & parapet notch | 1+2]`).
  - **South Wing North Wall (`V04->V07`):** W->E **`[1P, 2S] + [5.0 m blank brick stair core] + [6S]`** (`9` groups / `10` openings per floor).
  - **Horizontal Trim (`s01`, `s04`, `s07`):** Missing `0.40 m` dark charcoal base plinth, missing `0.32 m` flush Indiana limestone `1F/2F` belt course (`Z ≈ +4.15..+4.47 m`), missing `0.12 m` continuous `4F/5F` limestone stringcourse (`Z ≈ +14.26..+14.38 m`), and missing `0.18 m` limestone parapet coping (`Z = +18.23..+18.41 m`). Every residential window has a flush limestone flat lintel, projecting sill, recessed reveal (`~10–12 cm`), and lower operable hopper sash (`~0.65 m` tall).

### D06 — HIGH: Fictional Green Starbucks Awning, Giant White Box Portal, & Missing 4 Louvered South Canopies + East Canopy
- **Baseline (`92fa1207`):** Places a bright green `Parker_Starbucks_Fascia` awning with green patio umbrellas on the South West side, and an oversized solid white `Parker_MainEntrance_Surround` box cutting through both South and East walls (`gis_shell_exterior.png`, `winifred_parker_hall_render.png`).
- **Real Building (`s01`, `s02`, `s03`, `s04`, `s09`, `s15`, `s17`):** Zero green exterior awnings! Instead:
  - **South (`1F`):** **4 separate cantilevered silver-champagne anodized metal canopies with louvered soffits** (`each ~5.48 m wide × ~1.9 m projection` at `Z ≈ +3.26 m`), dividing each `5.48 m` recessed storefront bay into a 4-lite lower vision storefront and a 4-lite upper clerestory transom (`s03`). Starbucks branding is circular Siren medallions suspended *inside* the glass (`s09`).
  - **East (`1F`):** `2.95 m` recessed East Entrance Alcove (`V31–V40`, `Y = -12.42..-1.14 m`) sheltered by a **cantilevered flat silver-grey metal canopy** (`Y ≈ -16.8..-1.1 m`, projecting `~3.0 m` east at `Z ≈ +4.79 m`), plus a recessed NE exit porch (`Y ≈ +33.0..+37.2 m`) under a flush white soffit (`s04`), and a **`2.47 m` tall freestanding red-brick dumpster screen wall** at SE (`s01`, `s04`, `s17`).

### D07 — HIGH: Wrong Rooftop Penthouses & Washed-Out Cyan Roof Material
- **Baseline (`92fa1207`):** Models 3 huge boxy penthouses up to `Z = +23.40 m`—including a massive `Parker_Penthouse_South` right in the middle of the South Wing roof—and renders `Parker_Roof_Membrane` washed-out cyan/white (`gis_shell_exterior.png`).
- **Real Building (`s13`, `s15`, `s17`, `s18`):** **Zero penthouse on the South Wing** (only two small exhaust fans `Z ≤ +19.54 m` near `X ≈ -5.0 m`)! Exactly **two screened white/light-grey rooftop AHU enclosures**:
  1. **North Wing AHU:** `X ≈ [-10.1, -5.2] m, Y ≈ [33.1, 37.6] m` (`~4.9 × 4.5 m`, top **`Z = +20.50 m`**).
  2. **Center Wing / Spine AHU:** `X ≈ [-8.8, -2.2] m, Y ≈ [3.6, 9.3] m` (`~6.6 × 5.7 m`, top **`Z = +20.40 m`**, small exhaust stack `+21.39 m`).
  Plus white TPO membrane (`roughness ~0.75`, subtle tapered diamond cricket ridges in `s15`) and 3 small square dark roof hatches/curbs along the East Spine (`s15`).

### D08 — MEDIUM-HIGH: Oversized Detached Site Lawn & Plaza Slabs Inflating Asset Bounds to `104.5 m`
- **Baseline (`92fa1207`):** Includes detached site slabs (`Parker_Courtyard_Lawn`, plaza/walk bars) extending to `local X = [-52.25, +52.25] m` (`46 m` east into Frieda Parker Hall / Russell St lawn!), inflating `local_bounds_m` X-width to **`104.50 m`** vs. the verified `51.49 m` GIS building width (`X = [-45.30, +6.19] m`).
- **Required Fix:** Keep attached architectural apron/canopy/SE brick screen wall cleanly tight to the building (checking `no_footprint_regression` gate against both structural shell `FID 879` and manifest `local_bounds_m` rules in Brief Section 5; note any bounds tightening in `TODO_handoff.md`).

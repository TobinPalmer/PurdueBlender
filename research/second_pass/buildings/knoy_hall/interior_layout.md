# Knoy Hall: interior layout (second pass, 2026-12-07)

Mode: exterior and interior (brief 1.5). This file separates **evidence** from **estimates**. Coordinates are asset-local metres (+X east, +Y north); z is above the plaza datum (z = 0, grade at the east entrance walk).

## 1. Levels and floor counts

| Level | FFL (m) | Basis |
| --- | --- | --- |
| L1 | 0.45 | entrance landing about 3 risers above the plaza (porch photos); first pass used 0.15 |
| L2 | 4.92 | L1 + 4.47 (Gateway p24 "Existing Knoy Elevations: Levels 1-4 floor-to-floor 14'-8\""); LiDAR 1-storey roof 5.32 = L2 + 0.40 |
| L3 | 9.39 | + 4.47; LiDAR 2-storey roof 9.79 |
| L4 | 13.86 | + 4.47; LiDAR 3-storey roof 14.27 |
| L5 (penthouse/tower only) | 18.33 | + 4.47; LiDAR 4-storey roof 18.73; penthouse/tower roof 22.40 |

Floors per zone (evidence: LiDAR roof steps, bldg75 photo, Esri/IndianaMap):

- **1 storey:** the lettered entrance block (porch face ENT, diagonal face SED, NE end NE20) and the two west/south-west service bumps (roof 4.40).
- **2 storeys:** the lowest NE terrace (NE18 end).
- **3 storeys:** the middle NE terrace (NE16 end).
- **4 storeys:** the south block, the west bar and the highest NE terrace (NE14 end and the NW face).
- **Penthouse (L5):** mechanical penthouse on the west bar, flush with the west wall and with the D face below it. A separate stair/elevator **tower** at the north-west (polygon T) also rises to 22.40 and carries the flagpole.

Slabs: each storey's slab covers that storey's footprint (region Rk inset 0.2 m), 0.30 m thick, top at the FFL. Typical L1–L4 ribbon-window sills are at FFL + 1.20 m (above the 0.54 m exterior double-soldier-brick apron at FFL + 0.66..1.20 m) and heads at FFL + 2.30 m (`z = 2.50..3.29 m` clerestory strip on `ENT`/`SED` L1), so no slab or ceiling crosses a window. Suspended ceilings are at FFL + 3.00 m (`z = 3.45 m` on L1, clearing the `3.29 m` `ENT`/`SED` clerestory head). The plenum to the next slab is hidden behind brick spandrels.

## 2. Below grade (not modelled: sp_render ground constraint)

This follows the brief section 1.5 "Below grade" ruling (2026-12-07): fully below-grade levels are documented here, not modelled.

- **Levels:** **Upper basement** and **lower basement** (both named on the Knoy Building Emergency Plan p. 4 tornado-shelter table: Upper Basement shelters CGT, CIT and SOET; Lower Basement shelters Administration, Business Office, CMT and ECN). Neither has any opening above grade: all public photos of the E/SE/NE sides (`featured`, `p38`, `1125`, `1126`) and the 2020 4K ECN webcams (`cam67`, `cam68`) of the exposed S and W sides show the brick base meeting grade with no basement windows, light wells or walk-outs.
- **Rooms and depth (resolved from Purdue Polytechnic facility pages, 2026-12-07):**
  - **two-storey basement high-bay (`KNOY B038`, D. Dorsey Moss Construction Lab):** `polytechnic_knoy_labs_2025` (`polytechnic_knoy_interior_labs_sheet.jpg` tile 1, plus 2013 Purdue Today photo) and **`earchives_pbuildings_2618_2634`** (`pbuildings:2634`, 2005-09-29) show a double-height windowless structural/construction testing lab with a central round poured-concrete column and a steel mezzanine gallery at Upper Basement level (blue corridor lockers and yellow pipe guardrails overlooking a Lower Basement test floor, connected by yellow steel stairs). **This positively identifies `earchives_pbuildings_4`** (the c. 1983–84 construction photo with polar monorail crane, soil pit and steel mezzanine) as the `B038` / `B028` basement high-bay zone!
  - **Other documented below-grade rooms:** `KNOY B019` and `KNOY B033` (high-utilization lower-level general-assignment classrooms in Purdue course schedules), `KNOY B028` (Soils Lab: painted CMU walls, wood/steel lab tables, suspended strip fluorescents below exposed concrete beams/pipes), `KNOY B029` (former provost classroom record), `KNOY G001` (Caterpillar Simulator Lab), `KNOY G007` (Design and Construction Integration [DCI] Lab: modular collaboration tables, wall monitors, exposed round spiral ducts and dark ceiling), and `KNOY G-011` (BEP 2019).
  - **Official Purdue GIS floor elevations (`purdue_gis_zip4_and_accessible_entries`, `BuildingShapesZip4` `FID 560`):** relative to `F01 = 0 ft` (`621.4 ft` elevation datum; asset-local `FFL1 = 0.45 m`), Purdue Facilities GIS records **Upper Basement / Mezzanine `M = -10.4 ft` (`-3.17 m` below F01, i.e. asset-local `z ≈ -2.72 m`)** and **Lower Basement `B = -22.0 ft` (`-6.71 m` below F01, i.e. asset-local `z ≈ -6.26 m`; matching the first-pass slab `KNOY_FloorSlab_Basement` at `-6.706 m`)**, alongside `F02 = 14.7 ft` (`4.48 m`), `F03 = 29.4 ft` (`8.96 m`), `F04 = 44.1 ft` (`13.44 m`), and `R = 63.0 ft` (`19.20 m`).
- **Decision:** below-grade levels are **not modelled**.
  1. No public below-grade floor plan or perimeter footprint exists (room boundaries in `B` and `M` would be invented).
  2. The shared review harness (`scripts/second_pass/sp_render.py`) puts its ground plane and its eye-level cameras at the asset's lowest point. Any below-grade geometry drops `SP_Ground` and puts the review cameras underground; the first-pass basement slab at `-6.71 m` did exactly that.
- Walls stop at -0.15 m. This is a documented omission, not a claim that there is no basement.

## 3. Layout by level

### L1 (FFL 0.45): evidence + estimates

- **Plan evidence:** Liu dissertation Fig. 3.19(d) (Knoy 1st-floor plan with a walking trajectory), cross-checked with CERIAS 2012 Fig. 3.3. The first pass traced it into 48 partition pieces, registered by hand affine at about +/-1 m. The plan shows:
  - a corridor loop around a big central lab area in the south block;
  - perimeter rooms along the south, east and west walls;
  - a zig-zag corridor through the diagonal NE wing, lined with rooms.
- **Kept:** all 48 first-pass trace partitions, rebuilt to the new FFL (0.45 to 3.45 m) and clipped to the 1-storey footprint inset 0.4 m. Pieces that fall inside the porch, vestibule or lobby are removed (logged in `change_log.md`).
- **Signature: main entrance (`ENT` cantilevered porch, storefront, vestibule & lobby — updated Round 3):**
  - **Evidence** (`flickr_3609465860_east_porch`, `flickr_3608675023_east_sed_wrap`, `featured`, `HIST152`, `p38`, `gateway2018_p24_vector_cal`, `liu_dissertation_fig3_19d`):
    - On `ENT` (`v22` north `u = 0` -> `v23` south `u = 13.443 m`), the upper brick fascia (`z ≈ 3.38..6.10 m`, plus `0.17 m` pale painted-metal coping to `6.27 m`) overhangs the lower `ENT`/`SED` wall by ~`0.45–0.60 m` and **cantilevers freely over the open entrance porch from `u ≈ 5.73 m` (projective cross-ratio 5.71–5.75) all the way to `v23` (`u = 13.443 m`) with NO corner pier at `v23`**.
    - Under the porch: a perpendicular north brick cheek wall sits at `u ≈ 5.73 m` (`~2.80 m` deep); on the south, the `CH_A` diagonal brick wall (`v24 -> v23`) continues straight NW past `v23` under the cantilevered fascia to `(7.30, -12.25)` (`u ≈ 11.07 m`), fronted by 4 square precast limestone/concrete bollard-seats; the flat soffit ceiling at `z ≈ 3.38 m` is pale warm grey/off-white plaster/panel (`~#c8c4c0` albedo).
    - Recessed ~`2.80 m` behind `ENT` (`u ≈ 5.73..11.07 m`, width `5.34 m` = **6 bays × `0.89 m`**, `x ≈ +7.20 m, y ≈ -12.25..-6.91 m`) is the outer dark-bronze storefront: `[0.89 m sidelite | 1.78 m double door | 1.78 m double door | 0.89 m sidelite]` (`z = 0.45..2.60 m`) with a 6-lite transom (`z = 2.60..3.38 m`).
    - **Inner vestibule door screen (`Liu` Fig. 3.19d + `psd 4198`):** both the upright-calibrated `Liu` L1 plan (`p24_liu_cores_and_labs_calibrated.jpg`, RMS `0.15 m`) and `psd 4198` directly show the enclosed vestibule (`~1.9 m` deep behind the outer storefront, **inner dark-bronze glazed double-door + transom screen at `x ≈ +5.30 m`, i.e. `~4.7 m` behind `ENT`**, bounded on the north by an E-W brick vestibule cheek wall at `y ≈ -6.91 m` from `x = +5.30..+10.0 m` with framed wall notices visible through the inner doors in `psd 4198`, and on the south by the `CH_A` diagonal wall + `y ≈ -11.4 m` return), opening into the main East Lobby (`x ≈ +0.2..+10.0 m, y ≈ -13.5..-1.0 m`).
    - Cast brushed-aluminum **flared-serif** letters `"KNOY HALL OF TECHNOLOGY"` (`0.33–0.37 m` cap height, projective span `u ≈ 1.77..11.39 m` [`9.62 m`, modeler homography estimate], centred at `z ≈ 4.43 m`).
    - North of the porch on `ENT`: `~1.90 m` brick pier (`u ≈ 3.83..5.73 m`), then a **4–5-pane strip window** (`u = 0.0..3.83 m`, `z = 2.50..3.29 m`, `0.54 m` double-soldier-brick apron `z = 1.96..2.50 m` below) wrapping re-entrant corner `v22` into a **15–16-pane strip** along `SED`.
  - **Evidence** for the approach walk (`p38`, `HIST152`, `purdue_shorthand_1980s_east`, `flickr_3608675023`, `rea_gateway_site_plan` CAD base): runs south-east from the porch (~35 deg S of E), ~4.0 m clear width between low red-brown brick walls with cut Indiana limestone caps (`#c0bfc2`) and black pipe rails, round concrete planter pot near the north-east corner of the porch.
  - **Evidence** for lobby finishes, lockers & seating (`psd 4198`, 2009):
    - **Floor:** warm speckled tan-brown / oatmeal-buff epoxy terrazzo (`raw sRGB #7b5c4a`, daylight albedo `~#b8947c` / `lin ~0.48, 0.30, 0.21`, fine aggregate mottling, **no checkerboard**).
    - **Walls & ceiling:** exposed red-brown brick rectangular piers (`~0.8 × 0.8 m` right beside the inner vestibule doors) and walls; `2' × 4'` acoustic ceiling with recessed fluorescent troffers (`FFL + 3.0 m`) and white drywall soffit bulkhead over the locker alcove.
    - **Lockers, guardrail & student seating (`psd 4198` right background):** recessed wall bank of **medium cerulean/steel-blue metal lockers** (exposure-balanced sRGB `#346fa8`–`#4c9be1`, `lin ~0.04, 0.16, 0.40` — distinctly medium cerulean blue, **not** dark navy) behind a **matching medium-blue painted steel pipe/bar guardrail** (`~1.05 m` high) enclosing a **student study/lounge seating zone furnished with light honey-oak wood square tables and wooden chairs**.
- **L1 West-bar core & concourse walls (`x = -17..-2 m, y = -12..+9 m`, measured from upright-calibrated `Liu` Fig. 3.19d, `p24_liu_cores_and_labs_calibrated.jpg`, RMS `0.15 m`):**
  - **West of corridor (`x = -17.0..-12.2 m`):** L1 washroom `199` at `y = -6.5..-2.45 m` (matching `299` above); **Stair B (`1S02` / `2S02`)** at **`x = -16.55..-12.10 m, y = -2.45..+5.15 m`** (identical to `p24`); connector vestibule/alcove north of Stair B at `y = +5.15..+8.5 m`.
  - **West N-S corridor (`1H01`/`1H02`):** `x = -12.2..-9.9 m`, running straight from `y = -42.3 m` north to `y = +8.5 m`, where it bends 45° NE at `(-11.0, +9.0)` into the NE wing.
  - **East of corridor (`x = -9.9..-2.0 m`):**
    - Corridor east wall at `x = -9.9 m` (`y = -40.0..+5.2 m`) with recessed elevator lobby alcove (`x = -9.9..-9.14 m, y = -0.42..+1.99 m`).
    - **Passenger lift `1E01` (`2E01`):** `x = -9.14..-6.98 m, y = -0.80..+2.05 m` (`west` door `y = +0.25..+1.31 m`).
    - **Triangular utility core room (`1U02`, matching `2U02`):** bounded by `x = -9.9 m` (around `1E01`), horizontal south wall **`y = -1.85 m` (`x = -9.9..-2.0 m`)**, and **45° NE wall `(-9.9, +5.2) -> (-2.0, -2.7)`**.
    - **Open NE concourse/atrium (`NE` of `(-9.9, +5.2) -> (-2.0, -2.7)`):** unlike L2–L4 (which place offices `251/253/255/256` here), **L1 is open across `x = -9.9..+4.0 m, y = -2.7..+9.0 m`** as a wide diagonal concourse linking the West corridor, the East main lobby, and the NE wing zig-zag corridor.
    - **Two rectangular core rooms south of `1U02`:** upper room **`x = -9.9..-2.0 m, y = -6.8..-1.85 m`** and lower room **`x = -9.9..-1.8 m, y = -12.0..-6.8 m`**, bounded on the east by `x = -2.0 m` (`y = -9.5..-1.85 m`) and by the **parallel-walled 45° SE lobby corridor** (`SW wall (-1.8, -5.8) -> (+7.2, -14.8)`, `NE lobby wall (+0.2, -4.4) -> (+7.2, -11.4)` with wide opening into the `ENT` lobby).
- **Signature: L1–L4 teaching & research laboratories — measured rectangles & fit-outs (`polytechnic_knoy_labs_2025` + `gateway2018_p24` + `Liu` Fig. 3.19d + `CERIAS` L3 plan):**

| Room (Level) | Facility Name & Stated Size | Plan Rectangle / Polygon (asset-local `m`) | Verified Fit-Out (`polytechnic_knoy_labs_2025` photos & text) |
| --- | --- | --- | --- |
| **`KNOY 106`** (L1) | Experimental Mechanics Lab (`~1,200 sq ft` = `111.5 m²`, 16–24 students) | **`x = -9.80..-3.10, y = -40.00..-23.40`** (`6.70 × 16.60 m = 111.2 m²`, SW central south-block lab on `Liu`) | 3–4 parallel rows of maple/butcher-block wood-top workbenches on medium-grey steel cabinet bases with blue tabletop tensile/mechanical test frames, ceiling projector, light beige VCT floor, `2×4` acoustic ceiling. |
| **`KNOY 114`** (L1) | H.L. "Ben" Banton Fluid Power Lab (`~2,500 sq ft` = `232 m²` incl. 16–20 seat classroom) | **`x = -3.10..+7.60, y = -32.40..-15.80`** (`177 m²` main test bay) **+** **`x = -3.10..+4.20, y = -40.00..-32.40`** (`55 m²` south classroom bay = `232 m²` total on `Liu`, doors on S corridor `y = -40.0`) | Rows of tall silver-white steel hydraulic/pneumatic trainer stands (pressure gauges, blue hoses, drip pans) in main bay + 3 rows of blond-wood classroom tables at south end, light VCT floor, `2×4` acoustic ceiling. |
| **`KNOY 155`** (L1) | BoilerMAKER Lab (3D-printing makerspace) | 45° `SED`-wing room `[ (4.2, 2.2), (10.0, -1.2), (16.2, 5.2), (10.4, 11.0) ]` (helper box **`x = +5.5..+14.5, y = +1.0..+9.5`**, `~60 m²` behind `SED` strip on `Liu`) | Perimeter & island dark-grey/black makerspace benches lined with desktop FDM 3D printers (purple/blue LED-lit chambers), filament racks, painted walls with `"BoilerMAKER"` wall lettering. |
| **`KNOY 206`** (L2) | Network Infrastructure Design & Deployment Lab | **`x = -9.55..+0.78, y = -29.00..-20.48`** (`10.33 × 8.52 m = 88.0 m²`, exact `206` on `p24`) | White laminate workstation counters with raised metal overhead PC-tower shelves above monitors, black round lab stools, glazed server/rack sub-enclosure, beige VCT floor, `2×4` acoustic ceiling. |
| **`KNOY 228`** (L2) | Cybersecurity & Forensics Lab | **`x = +0.90..+10.65, y = -39.70..-27.10`** (`9.75 × 12.60 m = 122.9 m²`, exact `228` on `p24`) | Wood-grain/butcher-block electronics & forensics workbench islands with magnifier lamps, soldering/forensics gear, wall display monitors & posters, dark carpet-tile floor. |
| **`KNOY 238`** (L2) | Network Administration & Security Lab | **`x = +0.85..+10.45, y = -27.00..-19.96`** (`9.60 × 7.04 m = 67.6 m²`, exact `238` on `p24`) | Two parallel E-W/N-S rows of light-grey laminate workstation counters facing walls with continuous raised overhead shelves packed with black server/PC towers, dual monitors, dark grey-brown carpet tile, `2×4` ceiling troffers. |
| **`KNOY 304`** (L3) | Games Innovation Lab | **`x = -9.70..-2.95, y = -20.45..-14.45`** (`6.75 × 6.00 m = 40.5 m²`, directly above `204` on `p24`) | Windowless VR/game studio: dark space/storytelling murals on 3 walls, wood-laminate PC desks along one wall with red task chairs, black leather VR sofa opposite, light off-white VCT floor, `2×4` ceiling. |
| **`KNOY 346`** (L3) | Visual Effects Lab (LightCraft Previzion studio) | Trapezoid `[ (-2.95, -20.45), (7.60, -19.96), (-1.00, -11.55), (-2.95, -11.55) ]` (core box **`x = -2.95..+3.60, y = -20.45..-14.00`**, `~48 m²` windowless studio above `242` opposite `345/347` on `p24`/`CERIAS`) | Windowless chroma-key stage: seamless L-shaped bright **chroma-green cyclorama wall + floor cove** (lit sRGB `#8dc681`–`#afeeae`, base albedo `~#38b44a`, `lin ~0.04, 0.45, 0.07`), dark ceiling with white tracking-target dots and black hung stage floodlights, rolling monitor cart. |
| **`KNOY 374`** (L3) | NIPA Capstone Lab | 45° `NW_13_14` room `[ (-7.4, 33.5), (-4.8, 36.1), (-1.6, 32.9), (-4.2, 30.3) ]` (bbox **`x = -7.4..-1.6, y = +30.3..+36.1`**, SW of `376` on `CERIAS` L3 plan) | Exterior `NW_13_14` ribbon strip (`sill +1.20 m`, dark-bronze frames, mini-blinds), perimeter/peninsula wood-grain electronics/laptop desks, red/black task chairs, poster walls, `2×4` acoustic ceiling. |
| **`KNOY 376`** (L3) | Wireless Network Applied Research Lab | 45° `NW_13_14` room `[ (-4.8, 36.1), (-2.2, 38.7), (+0.4, 36.1), (-2.2, 33.5) ]` (bbox **`x = -4.8..+0.4, y = +33.5..+38.7`**, exact `276` on `p24`) | Exterior `NW_13_14` ribbon strip with mini-blinds, perimeter oak-laminate computer/RF test desks, dark file/rack pedestal, light VCT floor, `2×4` acoustic ceiling. |
| **`KNOY 425`** (L4) | Applied Energy Lab (`~1,800 sq ft` = `167 m²`, up to 36 students) | **`SB_E` bays `x = +12.85..+16.65, y = -39.25..-20.10`** (`73 m²`, starting at `225` on `p24`) **+** **`x = +0.90..+10.65, y = -39.70..-29.80`** (`96 m²` = `169 m²` SE L4 zone directly under rooftop PV/solar-thermal racks) | Exterior `SB_E` windows; cylindrical grey solar-thermal/DHW storage tank, black foam-insulated hydronic pipe loops with yellow flow tags, tan wall-mounted BAS/PLC control cabinet, lecture/lab tables for 36 students, light grey VCT floor. |

- **Additional verified rooms from Purdue IT Room Support & Polytechnic directories (`purdue_roomsupport_and_directory_rooms`, matched to `p24` & `Liu` plans, 2026-12-09):**
  - **`KNOY 145` (L1):** School of Engineering Technology (SOET) main administrative suite (L1 east/NE transition zone; reception/office furniture estimate).
  - **`KNOY 178` (L1):** IT-supported conference room in the L1 NE diagonal wing (`roomsupport.it.purdue.edu/room/knoy/knoy-178`; conference table + chairs + wall display estimate).
  - **`KNOY 202` (L2):** IT-supported conference / instructional room at **`x = -9.55..-2.95, y = -14.40..-5.85 m`** (`56.4 m²`, exact `202` on `p24`; conference/seminar tables + wall display estimate).
  - **`KNOY 208` (L2):** High-Performance Computing & Cyberinfrastructure Research Lab at **`x = -9.55..+0.78, y = -34.25..-29.00 m`** (`54.2 m²`, exact `208` between `206` and `210` on `p24`; server/compute racks + workstation desks estimate).
  - **`KNOY 242` (L2):** Mobile Application Development Lab at trapezoid `[(-2.95, -20.45), (7.60, -19.96), (-1.00, -11.55), (-2.95, -11.55)]` (`~48 m²`, exact `242` directly under `KNOY 346` on `p24`; computer/workstation tables estimate).
  - **`KNOY 256` (L2):** IT-supported conference room at **`x = -9.55..-3.10, y = +5.30..+10.50 m`** (`~33.5 m²`, exact `256` north of `2U02` on `p24`; conference table + chairs estimate).

- **Stairs (reconciled to `0.05 m` from `gateway2018_p24` vector CAD + `Liu` Fig. 3.19d):**
  - **Stair A (`2S03`, NE end):** 45° enclosure at `v14–v15`, discharging at L1 via the double egress door at the foot of `J15` (`Liu` plan + `cdm1125`), rising L1–L4 (roof at `18.73 m`, no L5 overrun).
  - **Stair B (`2S02`, west bar — reconciled):** outer walls **`x = -16.81..-12.13 m, y = -2.48..+5.18 m`** (wall centerlines **`x = -16.55..-12.10 m, y = -2.45..+5.15 m`**, clear interior **`x = -16.56..-12.36 m, y = -2.29..+4.95 m`**; supersedes the stale first-pass `y = +2.7..+6.67` note which had confused the demolished MGL bump with Stair B). **Entry door** on the **north end of the east wall** (`x ≈ -12.27 m, y = +3.79..+4.75 m`, single leaf swinging W/S); **floor landings at the north end** (`y = +3.13..+4.95 m`); two parallel 12-tread N-S flights (`y = -0.27..+3.13 m`, west flight `x = -16.56..-14.68 m`, open center well `x = -14.68..-14.08 m`, east flight `x = -14.08..-12.38 m`); **mid landings at the south end** (`y = -2.29..-0.27 m`). **L5 continuation (labelled estimate):** no L5 floor plan is published, so continuing Stair B from L4 (`13.86 m`) to L5 (`18.33 m`) is an **estimate**, strongly supported by two physical facts: (1) `R5_PH` (`x = -16.99..-0.78 m, y = -3.75..+4.85 m`) directly encloses `2S02` with `R5_PH`'s north brick wall (`y = +4.85 m`) aligned coplanar with `2S02`'s north wall (`y ≈ +4.95 m`), and (2) `2S02` is the only stair under an L5 volume to serve the `R5_PH` mechanical room and its `PH_S` walk-out door onto `R4_south` (`2S01` and `2S03` cap out under flat `18.73 m` roofs).
  - **Stair C (`2S01`, SE corner):** `x = +10.2..+16.8 m, y = -46.0..-42.3 m`, discharging at L1 via the recessed double egress door at the east end of `S` (`u ≈ 1.4..3.2 m`), rising L1–L4 (roof at `18.73 m`, no L5 overrun).
- **Elevators (reconciled to `0.02 m` from `gateway2018_p24` vector CAD + `Liu` Fig. 3.19d):**
  - **Central passenger elevator (`2E01` / `1E01`):** outer shaft **`x = -9.14..-6.96 m, y = -0.82..+2.17 m`** (clear hoistway **`x = -8.94..-7.05 m, y = -0.73..+2.08 m`**; **door on the west wall `x = -9.14 m` at `y = +0.25..+1.31 m`**, width `1.06 m` = `3'-6"`), serving Basement and **L1 through L4** (`Liu` Fig. 3.19d shows `1E01` in the identical spot). *L4 `D`-wall clearance note:* at `x = -6.98 m`, the L4 `D` outer face (`y = -x - 4.528 m`) sits at `y = +2.45 m` (inner face `~+1.95 m`), so modelling the north shaft face at `y1 = 1.80 m` (estimate) cleanly clears the L4 `D` wall and glazing.
  - **NW freight/service elevator (`2E02` / `1E02`):** 45°-rotated hoistway inside the NW 5-storey brick tower (`v10–v11–v12–v13`, polygon `T`), clear shaft `3.17 m` (SW–NE) × `2.83 m` (NW–SE) with inner corners `(-14.41, 30.95)`, `(-12.44, 32.99)`, `(-10.16, 30.78)`, `(-12.13, 28.75)`. **Door is on the SE wall** (`(-12.13, 28.75) -> (-10.16, 30.78)`, facing SE into the NW end of corridor `2H02`), clear opening **`(-11.78, 29.11)` to `(-10.94, 29.98)` = `1.21 m` (`4'-0"`) wide** (`0.51 m` SW jamb stub, `1.11 m` NE jamb stub). **Confirmed serving L1 through L4** (`Liu` Fig. 3.19d shows the identical hoistway `X` and SE lobby opening on L1, corroborated by Purdue ITaP documentation noting *"first-floor elevators toward the back entrance near LMBS"*), with L5 overrun/machine space (`18.33..22.40 m` roof, tan L5 maintenance door on `TW_sw_10`).
- **Washrooms:** the Gateway L2-L4 fixture stack on the west bar is assumed to repeat on L1 (estimate). No L1 fixtures are added.

### L2-L4 (FFL 4.92 / 9.39 / 13.86): evidence

- **Plan evidence:** Gateway 2018 p. 24, "Typical Plan Levels 2-4" (traced in the first pass into 179 partition boxes per level, about +/-1 m). It shows:
  - offices along the west face, the south face, the east face (SB_E) and the D diagonal;
  - large labs in the centre of the south block;
  - perimeter offices and a large central room in the NE wing;
  - the west stair, elevator and washroom core;
  - the SE stair (C) and the NE stair (A).
- **Kept / refined:** room partitions rebuilt to FFL..FFL + 3.0 (excluding drawing symbols such as stair treads, hoistway crosses and WC door swings) and **clipped to each storey's footprint** inset 0.4 m. The typical plan is drawn for the full L2 footprint; L3 and L4 are smaller because the NE terraces step back (evidence: LiDAR, `CERIAS` L3 plan, `bldg75` photo).
- **Estimate:** perimeter offices behind the strip windows keep the partition rhythm of the trace; rooms outside the 11 photographed labs use simplified repeatable lab/classroom furniture labelled as estimates.

### L5 penthouse and tower: evidence + estimates

- **Penthouse (`R5_PH`):** mechanical room (`x = -16.99..-0.78 m, y = -3.75..+4.85 m`) with air-handler boxes and a slab at L5 (`18.33 m`), blank brick walls except the tan L5 door, galvanized safety-cage ladder and small louver on `PH_S` (`y = -3.75 m`). Continuing Stair B (`2S02`, `x = -16.55..-12.10 m, y = -2.45..+4.95 m`) from L4 into the west end of `R5_PH` is a **labelled estimate** (supported by `R5_PH`'s north brick wall `y = +4.85 m` aligning coplanar with `2S02`'s north wall and `2S02` being the only stair under an L5 volume to feed `PH_S`).
- **Tower (`R5_T`, `2E02`):** NW freight/service elevator hoistway (`gateway2018_p24` label `2E02` and `Liu` L1 hoistway cross, SE door `1.21 m` wide), open vertically from L1 through L4 into the L5 overrun/machine space (`22.40 m` roof), with a tan L5 maintenance door on `TW_sw_10`, a galvanized caged walk-through roof ladder on `TW_13_ne`, and the flagpole on its roof (`p38`, `cam67`).

## 4. Finishes and lighting

- **Floors:** low-contrast light beige/grey vinyl composition tile (`VCT` with faint mottling, no high-contrast checkerboard; dark grey-brown carpet tile in computer labs `228`/`238`) in offices, corridors and labs; warm speckled tan-brown terrazzo (`psd 4198`) in the main lobby.
- **Walls:** painted off-white drywall partitions; exposed red-brown brick piers and walls in the lobby; medium cerulean-blue lockers (`#346fa8`–`#4c9be1`) and guardrail in the lobby student lounge (`psd 4198`); L-shaped chroma-green cyclorama (`~#38b44a` albedo) in `KNOY 346` and dark space/story murals in `KNOY 304`.
- **Ceilings:** 0.6 x 1.2 m acoustic grid at FFL + 3.0 with 0.6 x 1.2 m emissive troffers on a regular 2.44 x 3.05 m grid (darkened stage ceiling with hung floodlights in `KNOY 346`). A second gap-filler pass adds troffers (about 3 m apart, centred in the free width) in corridors and narrow rooms that the regular grid misses because partitions cut it, so corridors are lit. **Estimate** (fixture grid spacing); evidence for fixture type: `psd 4198` and `polytechnic_knoy_labs_2025`.
- **Glazing:** glass-like (Fresnel mix of transparent and glossy), so interiors read faintly from outside.

## 5. Evidence vs estimate summary

| Item | Evidence | Estimate |
| --- | --- | --- |
| Floor-to-floor, FFLs, floors per zone | Gateway p24, LiDAR | L1 landing height (0.45) |
| L1 room/corridor & West-core layout | `Liu` Fig. 3.19(d) upright similarity fit (`p24_liu_cores_and_labs_calibrated.jpg`, RMS `0.15 m`) | wall thickness / minor door positions (`±0.25 m`) |
| L2-L4 room layout | Gateway p24 vector calibration (`±0.22 m`) + `CERIAS` L3 plan (`374`/`376`) | L3/L4 clipping at setbacks |
| Stairs A/B/C (`2S03`, `2S02`, `2S01`) | Gateway p24 (`2S02` at `x = -16.55..-12.10, y = -2.45..+5.15`, N landing & NE door) + `Liu` L1 + `cam67` | riser geometry; Stair B continuation to L5 (`R5_PH` coplanar north wall `y = +4.85`) |
| Elevators (`2E01` passenger, `2E02` NW freight tower) | Gateway p24 + `Liu` L1 (`2E01` W door `y = 0.25..1.31`; `2E02` SE door `1.21 m` serving L1–L4) | cab interior; `2E01` `y1 = 1.80 m` clearance trim behind L4 `D` wall |
| Entrance cantilevered porch, 6-bay storefront, inner vestibule (`x ≈ +5.30 m`), lobby finishes | `flickr_3609465860`, `flickr_3608675023`, `featured`, `p38`, `Liu` Fig. 3.19(d), `psd 4198` (blue lockers/rail, wood tables, tan terrazzo) | exact table/chair count in lounge |
| Teaching & research labs (`106`, `114`, `155`, `206`, `228`, `238`, `304`, `346`, `374`, `376`, `425`) | `polytechnic_knoy_labs_2025` (photos + sq-ft text) matched to `p24`, `Liu` L1 & `CERIAS` L3 room boxes | simplified bench/rig geometry; repeats in unphotographed labs |
| High-bay lab (`KNOY B038` Moss Construction Lab = `pbuildings:4` & `2634`) & Basements (`B019`, `B028`, `B033`, `G001`, `G007`) | `purdue_gis_zip4` (`FID 560`: `M = -10.4 ft` / `-3.17 m`, `B = -22.0 ft` / `-6.71 m`), `polytechnic_knoy_labs_2025`, `pbuildings:4` & `2634`, BEP p. 4 | room partition boundaries below grade — **not modelled** (section 2 below-grade rule) |
| Penthouse/tower contents | `gateway2018_p24` (`2E02` hoistway in tower), `cam67`/`cam68` L5 doors & ladders | mechanical equipment boxes inside penthouse |

## 6. Independent review `r01` interior verification notes (`bdd5bec9e`, 2026-12-08)

To resolve all deductions in `audit/knoy_hall/second_pass/review_r01/result.json` (`6.75 / 10.0` interior):
1. **Plan/section/3D cutaways (`-0.70` combined):** always render the full cutaway suite (`plan_L1..L5`, `section_ew_*`, `section_ns_*`, `cut3d_*`) and ensure `int_lab_L3` sits inside an open signature lab (`KNOY 346` or `304`) rather than facing a partition.
2. **Stair B (`2S02`), `2E01`, `2E02` & `L1` room fill (`-0.90` combined):** enclose Stair B (`x = -16.55..-12.10, y = -2.45..+5.15 m`) with stringers, risers, guardrails and landing troffers so no slab edge reads pitch-black; include the `2E01` shaft, `2E02` tower hoistway, and full `Liu` L1 wall/door build.
3. **Finishes, doors, glazing clearance & signature labs (`-1.65` combined):** use low-contrast mottled VCT (and dark carpet tile in `228`/`238`) instead of grey checkerboard; warm speckled tan terrazzo (`~#b8947c`), inner vestibule screen (`x ≈ +5.30 m`), and medium cerulean-blue (`#346fa8–#4c9be1`) lockers/rail in the East Lobby; framed doors with hardware/vision panels; verified `glass_fix` partition clearance at mullions; and distinct fit-outs in the 11 photographed signature labs (`106, 114, 155, 206, 228, 238, 304, 346, 374, 376, 425`).

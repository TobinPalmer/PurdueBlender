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

Slabs: each storey's slab covers that storey's footprint (region Rk inset 0.2 m), 0.30 m thick, top at the FFL. Window sills are at FFL + 0.95 and heads at FFL + 2.30 (strip windows), so no slab or ceiling crosses a window. Suspended ceilings are at FFL + 3.00 (above every head). The plenum to the next slab is hidden behind brick spandrels.

## 2. Below grade (not modelled: sp_render ground constraint)

This follows the brief section 1.5 "Below grade" ruling (2026-12-07): fully below-grade levels are documented here, not modelled.

- **Levels:** **Upper basement** and **lower basement** (both named on the Knoy Building Emergency Plan p. 4 tornado-shelter table: Upper Basement shelters CGT, CIT and SOET; Lower Basement shelters Administration, Business Office, CMT and ECN). Neither has any opening above grade: all public photos of the E/SE/NE sides (`featured`, `p38`, `1125`, `1126`) and the 2020 4K ECN webcams (`cam67`, `cam68`) of the exposed S and W sides show the brick base meeting grade with no basement windows, light wells or walk-outs.
- **Rooms and depth (resolved from Purdue Polytechnic facility pages, 2026-12-07):**
  - **Two-storey basement high-bay (`KNOY B038`, D. Dorsey Moss Construction Lab):** `polytechnic_knoy_labs_2025` (`polytechnic_knoy_interior_labs_sheet.jpg` tile 1, plus 2013 Purdue Today photo) shows a double-height windowless structural/construction testing lab with a steel mezzanine gallery at Upper Basement level (blue corridor lockers and pipe guardrails overlooking a Lower Basement test floor, connected by yellow steel stairs). **This positively identifies `earchives_pbuildings_4`** (the c. 1983–84 construction photo with polar monorail crane, soil pit and steel mezzanine) as the `B038` / `B028` basement high-bay zone!
  - **Other documented below-grade rooms:** `KNOY B028` (Soils Lab: painted CMU walls, wood/steel lab tables, suspended strip fluorescents below exposed concrete beams/pipes), `KNOY B029` (former provost classroom record), `KNOY G001` (Caterpillar Simulator Lab), and `KNOY G007` (Design and Construction Integration [DCI] Lab: modular collaboration tables, wall monitors, exposed round spiral ducts and dark ceiling).
  - **Estimated total depth:** two below-grade storeys (`Upper Basement` at roughly `-4.0` to `-4.5 m`, `Lower Basement` floor at roughly `-8.0` to `-9.0 m` below plaza datum), consistent with the double-height `B038` mezzanine + pit shown in `polytechnic_knoy_labs_2025` and `pbuildings:4`, and with the deep concrete sub-grade wall exposed briefly during the 2020 MGL excavation (`ecn_cam67_2020_06_01_knoy_south_west_crop.jpg`).
- **Decision:** below-grade levels are **not modelled**.
  1. Their extent and depth would be invented.
  2. The shared review harness (`scripts/second_pass/sp_render.py`) puts its ground plane and its eye-level cameras at the asset's lowest point. Any below-grade geometry would put the review cameras underground; the first-pass basement slab at -6.71 m did exactly that.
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
    - Recessed ~`2.80 m` behind `ENT` (`u ≈ 5.73..11.07 m`, width `5.34 m` = **6 bays × `0.89 m`**) is the dark-bronze storefront: `[0.89 m sidelite | 1.78 m double door | 1.78 m double door | 0.89 m sidelite]` (`z = 0.45..2.60 m`) with a 6-lite transom (`z = 2.60..3.38 m`). Inside, the vestibule (~`4.2–5.3 m` wide centred on `u ≈ 8.4–9.4 m`, inner doors ~`4.5 m` behind `ENT`) opens into the lobby along `ENT` (`u ≈ 5.0..13.09 m`).
    - Cast brushed-aluminum **flared-serif** letters `"KNOY HALL OF TECHNOLOGY"` (`0.33–0.37 m` cap height, projective span `u ≈ 1.77..11.39 m` [`9.62 m`, modeler homography estimate], centred at `z ≈ 4.43 m`).
    - North of the porch on `ENT`: `~1.90 m` brick pier (`u ≈ 3.83..5.73 m`), then a **4–5-pane strip window** (`u = 0.0..3.83 m`, `z ≈ 2.40..3.35 m`, `0.54–0.61 m` double-soldier-brick apron below) wrapping re-entrant corner `v22` into a **15–16-pane strip** along `SED`.
  - **Evidence** for the approach walk (`p38`, `HIST152`, `purdue_shorthand_1980s_east`, `flickr_3608675023`, `rea_gateway_site_plan` CAD base): runs south-east from the porch (~35 deg S of E), ~4.0 m clear width between low red-brown brick walls with cut Indiana limestone caps (`#c0bfc2`) and black pipe rails, round concrete planter pot near the north-east corner of the porch.
  - **Evidence** for lobby finishes (`psd 4198`, 2009): terrazzo floor, exposed red brick piers and walls, 2x4 acoustic ceiling with fluorescent troffers, blue lockers and a blue handrail.
  - **Estimate:** inner vestibule bronze door set ~`4.5 m` behind `ENT` outer line (about `1.7–2.0 m` behind outer storefront), lobby furniture.
- **Signature: L1–L4 teaching & research laboratories (updated Round 3 from `polytechnic_knoy_labs_2025`):**
  - **L1 labs (`KNOY 106` Experimental Mechanics, `KNOY 114` Fluid Power, `KNOY 155` Boilermaker Lab):** wood-top/steel-frame or laminate lab benches, 2x4 acoustic lay-in ceilings (`FFL + 3.0 m`) with 2x4 fluorescent/LED troffers, painted off-white partitions, VCT tile floors.
  - **L2 central & perimeter labs (`KNOY 206` Network Infrastructure, `KNOY 228` Cybersecurity Forensics, `KNOY 238` Network Admin — matching exact room numbers `206`, `228`, `238` on `gateway2018_p24`!):** rows of computer/electronics benches with overhead equipment shelves, carpet tile or VCT floors, 2x4 acoustic ceilings with troffers.
  - **L3 labs (`KNOY 304` Games Innovation above `204`, `KNOY 346` Visual Effects Lab with green cyclorama, `KNOY 374` NIPA Capstone & `KNOY 376` Wireless Network Lab in NE diagonal wing):** `374` and `376` directly show the interior of the `NW_13_14` ribbon windows (sill ~`1.20 m` above FFL, dark-bronze frames at `0.914 m` module, horizontal mini-blinds, painted drywall, 2x4 acoustic ceiling right above window head).
  - **L4 lab (`KNOY 425` Applied Energy Lab above `225` on `SB_E`):** HVAC/hydronic test rigs, VCT floor, 2x4 acoustic ceiling.
- **Stairs:** cores A (`2S03` NE end, discharging via L1 double door on `J15`), B (`2S02` west bar `y = +2.7..+6.67 m`), and C (`2S01` SE corner, discharging via L1 double door at east end of `S`, `u ≈ 1.4..3.2 m`).
- **Elevators (resolved from `gateway2018_p24_vector_cal`):**
  - **Central passenger elevator (`2E01`):** shaft east of the west corridor beside utility room `2U02` and Stair B (`x ≈ -9.5..-7.5, y ≈ -1.5..+1.5` on `p24_gis_overlay.jpg`), serving basement through L4.
  - **NW freight/service elevator (`2E02`):** the projecting NW 5-storey brick tower (`v10–v11–v12–v13`, polygon `T`), explicitly labelled `2E02` with an elevator hoistway `X` on `gateway2018_p24` (`x ≈ -14.6..-9.8, y ≈ +28.7..+33.4`), rising to `22.40 m` with an L5 roof-access door onto `R4_north`.
- **Washrooms:** the Gateway L2-L4 fixture stack on the west bar is assumed to repeat on L1 (estimate). No L1 fixtures are added.

### L2-L4 (FFL 4.92 / 9.39 / 13.86): evidence

- **Plan evidence:** Gateway 2018 p. 24, "Typical Plan Levels 2-4" (traced in the first pass into 179 partition boxes per level, about +/-1 m). It shows:
  - offices along the west face, the south face, the east face (SB_E) and the D diagonal;
  - large labs in the centre of the south block;
  - perimeter offices and a large central room in the NE wing;
  - the west stair, elevator and washroom core;
  - the SE stair (C) and the NE stair (A).
- **Kept:** the 179 partitions per level, rebuilt to FFL..FFL + 3.0 and **clipped to each storey's footprint** inset 0.4 m. The typical plan is drawn for the full L2 footprint; L3 and L4 are smaller because the NE terraces step back (evidence: LiDAR, bldg75 photo). Also kept: the 15 doors per level and 13 washroom fixtures per level, moved to the new FFLs.
- **Estimate:** perimeter offices behind the strip windows keep the partition rhythm of the trace. The central labs on L2-L4 get the same bench set as L1 (linked duplicates).

### L5 penthouse and tower: estimates

- **Penthouse (`R5_PH`):** mechanical room with air-handler boxes and a slab at L5, blank brick walls except the tan L5 door, galvanized safety-cage ladder and small louver on `PH_S` (`y = -3.75 m`).
- **Tower (`R5_T`, `2E02`):** NW freight/service elevator hoistway (`gateway2018_p24` label `2E02` and hoistway cross), open vertically from L1 through L4 into the L5 overrun/machine space (`22.40 m` roof), with a tan L5 maintenance door on `TW_sw_10`, a galvanized caged walk-through roof ladder on `TW_13_ne`, and the flagpole on its roof (`p38`, `cam67`).

## 4. Finishes and lighting

- **Floors:** vinyl composition tile (procedural 0.305 m checker) in offices, corridors and labs; terrazzo in the lobby (psd 4198).
- **Walls:** painted partitions (first-pass material kept); exposed brick at the lobby piers.
- **Ceilings:** 0.6 x 1.2 m acoustic grid at FFL + 3.0 with 0.6 x 1.2 m emissive troffers on a regular 2.44 x 3.05 m grid. A second gap-filler pass adds troffers (about 3 m apart, centred in the free width) in corridors and narrow rooms that the regular grid misses because partitions cut it, so corridors are lit. Emission strength 1.6: interiors read faintly through the glass without blowing out in daylight renders. **Estimate** (fixture layout); evidence for the fixture type: psd 4198.
- **Glazing:** glass-like (Fresnel mix of transparent and glossy), so interiors read faintly from outside.

## 5. Evidence vs estimate summary

| Item | Evidence | Estimate |
| --- | --- | --- |
| Floor-to-floor, FFLs, floors per zone | Gateway p24, LiDAR | L1 landing height (0.45) |
| L1 room/corridor layout | Liu Fig. 3.19(d), CERIAS | registration +/-0.8 m |
| L2-L4 room layout | Gateway p24 vector calibration (`gateway2018_p24_vector_cal`) | registration +/-0.22 m; L3/L4 clipped to setbacks |
| Stairs A/B/C | Gateway p24 (`2S03`, `2S02`, `2S01`) + `cam67`/`Liu` L1 exit doors | internal flight riser geometry |
| Elevators (`2E01` passenger, `2E02` NW freight tower) | Gateway p24 vector labels (`2E01`, `2E02`), IT KB 2428 | cab interior |
| Entrance cantilevered porch, 6-bay storefront, flared-serif letters, finishes | `flickr_3609465860`, `flickr_3608675023`, `featured`, `p38`, `psd 4198` | inner vestibule door depth (~4.5 m), lobby seating |
| Teaching & research labs (`106`, `114`, `155`, `206`, `228`, `238`, `304`, `346`, `374`, `376`, `425`) | `polytechnic_knoy_labs_2025` (11 above-grade lab photos + room numbers matching `p24`) | simplified repeatable bench layout |
| High-bay lab (`KNOY B038` Moss Construction Lab = `pbuildings:4`) & Basement (`B028`, `G001`, `G007`) | `polytechnic_knoy_labs_2025` (`B038` 2-storey below-grade high bay), `pbuildings:4`, BEP p. 4 | exact slab elevations (~`-4.2 m` / `-8.5 m`) — **not modelled** (section 2 below-grade rule) |
| Penthouse/tower contents | `gateway2018_p24` (`2E02` hoistway in tower), `cam67` L5 access doors | mechanical equipment boxes inside penthouse |

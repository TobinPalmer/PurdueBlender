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

- **Levels:** **Upper basement** and **lower basement** (both named on the Knoy Building Emergency Plan page). Neither has any opening above grade: all public photos of the E/SE/NE sides show the brick base meeting the walk, and the LiDAR/ortho show no areaways or light wells.
- **Rooms known:** B029 (provost space file, now HTTP 404) and G007 (2024 lab refresh listing). The high-bay lab with polar crane and mezzanine (eArchives pbuildings 4) is windowless and probably below grade (location unknown).
- **Depth:** not documented. The first-pass asset estimated a basement slab at -6.71 m (registry bounds z min -6.706), which is not evidence.
- **Evidence:** the Knoy Building Emergency Plan page names an **UPPER BASEMENT** and a **LOWER BASEMENT**. Room numbers B029 (provost space file, now HTTP 404) and G007 (2024 lab refresh listing) also exist. No public basement plan, section or floor datum was found.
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
- **Signature: main entrance (evidence + estimate).**
  - **Evidence** (featured, HIST152 and p38 photos): a recessed porch on the east face (ENT), about 4.5 m wide and centred on the approach walk and ramp, with about 3 m of brick between it and the north ENT strip window; a thin pale trim along the bottom edge of the brick fascia and a dark porch ceiling; a recessed bronze storefront (four leaves, about 4.2 m) and silver serif letters (about 7.4 m long, cap about 0.45 m) centred on the fascia above. Modelled: porch u 7.12..11.72 on ENT (y about -8.3..-12.9), storefront 4.2 m at 2.65 m depth, letters centred at z 4.55.
  - **Evidence** for the approach walk (p38 and HIST152 are taken standing on the walk; the walk's low brick walls converge symmetrically on the porch while the ENT face recedes to the right and the 4-storey diagonal face is close on the left; the REA site plan shows a rotated paved strip at about (16.9, -13.6)): the walk runs **south-east** from the porch, roughly parallel to the diagonal face. Modelled (estimate for the exact bearing and length): axis 35 deg south of east from the porch centre (10.06, -10.60); 4.0 m clear between low brick walls (0.3 m thick, limestone caps at 0.55 m above the walk) with black pipe rails at 1.0 m; level landing 3 m, then a 1:20 slope to grade, walls ending 12.5 m from the face; round concrete planter on the north-east side near the porch.
  - **Evidence** for the finishes (psd 4198, 2009): terrazzo floor, exposed red brick piers and walls, 2x4 acoustic ceiling with fluorescent troffers, blue lockers and a blue handrail.
  - **Estimate:** porch about 2.5 m deep; vestibule with outer and inner bronze door sets about 2 m apart; lobby/corridor running west from the vestibule. In the lobby: terrazzo floor patch, brick piers, blue lockers, benches and troffers.
- **Signature: central teaching labs (evidence for location, estimate for furniture).** The two large rooms between the south offices and the corridor loop (about x -9.6..12.8, y -41.3..-27.9) hold lab benches and stools (linked duplicates).
- **Stairs:** first-pass cores A (NE end), B (west bar) and C (SE corner), from the Gateway plan. Core C is moved 1.2 m north so that it stays inside the south wall. L1-L2 flights are added as linked duplicates of the L2-L3 flights.
- **Elevator (estimate):**
  - Purdue IT KB 2428 places the 1st-floor elevators near the back entrance next to Lambertus Hall (LMBS).
  - The Gateway plan shows a small shaft symbol east of the west corridor beside stair B.
  - Modelled as a CMU shaft at about x -9.5..-7.7, y -5.8..-3.6, from L1 to the L4 ceiling, with bronze doors at each level.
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

- **Penthouse:** mechanical room with air-handler boxes and a slab at L5, blank brick walls (bldg75 photo shows a blank box).
- **Tower:** blank-walled stair/elevator tower. It is treated as a closed shaft above L4, with the flagpole on its roof (p38 photo).

## 4. Finishes and lighting

- **Floors:** vinyl composition tile (procedural 0.305 m checker) in offices, corridors and labs; terrazzo in the lobby (psd 4198).
- **Walls:** painted partitions (first-pass material kept); exposed brick at the lobby piers.
- **Ceilings:** 0.6 x 1.2 m acoustic grid at FFL + 3.0 with 0.6 x 1.2 m emissive troffers on a regular 2.44 x 3.05 m grid. A second gap-filler pass adds troffers (about 3 m apart, centred in the free width) in corridors and narrow rooms that the regular grid misses because partitions cut it, so corridors are lit. Emission strength 1.6: interiors read faintly through the glass without blowing out in daylight renders. **Estimate** (fixture layout); evidence for the fixture type: psd 4198.
- **Glazing:** glass-like (Fresnel mix of transparent and glossy), so interiors read faintly from outside.

## 5. Evidence vs estimate summary

| Item | Evidence | Estimate |
| --- | --- | --- |
| Floor-to-floor, FFLs, floors per zone | Gateway p24, LiDAR | L1 landing height (0.45) |
| L1 room/corridor layout | Liu Fig. 3.19(d), CERIAS | registration +/-1 m |
| L2-L4 room layout | Gateway p24 | registration +/-1 m; L3/L4 clipped to setbacks |
| Stairs A/B/C | Gateway p24 | flight geometry |
| Elevator | IT KB 2428 (presence), Gateway symbol | exact shaft position/size |
| Entrance porch, letters, finishes | photos, psd 4198 | vestibule depth, lobby furniture |
| Central labs | Liu, Gateway | benches |
| High-bay lab (polar crane, mezzanine) | pbuildings 4 photo (exists, windowless) | location (probably basement) - not modelled |
| Basement | BEP labels, room numbers | not modelled (section 2) |
| Penthouse/tower contents | - | all |

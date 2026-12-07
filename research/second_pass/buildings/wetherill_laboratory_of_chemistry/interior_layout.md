# Wetherill Laboratory of Chemistry: interior layout (second pass, Rossen batch, 2026-12-07)

Asset-local metres (+X east, +Y north, origin at the manifest placement origin). **Evidence** = read from a public source; **Estimate** = inferred for the building's type and era and kept consistent with the exterior. Sources are ids in `audit/wetherill_laboratory_of_chemistry/second_pass/reference_index.json`.

## 1. Floors and levels

| Level | FFL (m) | Ceiling / slab underside | Status | Basis |
| --- | --- | --- | --- | --- |
| Basement | -4.2 | -0.95 | Estimate, **not modelled** | `oep_wthr_page` lists floor B; GIS gives B 11 ft below G. Nothing of it is visible from outside, so the asset stops at the 1st-floor slab (bottom -0.62, the asset's ground line). |
| 1st | -0.6 | 2.25 | Measured window rows + estimate | North row D sills -0.24 / heads 1.62; east entrance and loading dock at grade (-0.5); OEP calls WTHR 104/160/172/200 "1st floor lecture rooms". |
| 2nd | 2.6 | 6.25 | Measured + plan | Row C sill 3.31 / head 5.70; BCCE 2006 2nd-floor plan; main entrance landing +0.80 is 1.8 m below (split-level). |
| 3rd | 6.6 | 10.25 | Measured | Row B sill 7.34 / head 9.72; plan notes "WTHR 311 / 317, 3rd floor above". |
| 4th | 10.6 | 14.15 | Measured | Row A sill 11.37 / head 13.37. |
| 5th (attic) | 14.5 | sloped under the tile band, 17.15 under the flat roof | Estimate | `oep_wthr_page` lists a 5th floor; the outer walls stop at the cornice (14.2-14.9) and the tile band rises to ~18.0, so the 5th floor sits inside the roof, with knee walls ~2.5 m in from the outer wall and windows only on the court walls. |
| Flat roof | 17.5 | - | Measured (LiDAR) | |

Floor-to-floor 3.2 m (1st), 4.0 m (2nd-4th), 3.0 m (5th). The slab edges fall in the spandrels between window rows; no slab crosses a window.

GIS level attributes (G 0, F01 3.98, F02 7.96, F03 11.95, R 15.6 m) are flagged "unverified" and contradict the measured window rows and the 17.5 m roof; they are recorded in `discrepancy_checklist.md` and not used.

## 2. Massing seen from inside

Above the 1st floor the building is one block with three open wells:

- **West light court** x -26.5..-14.0, y -17.0..-3.3 (plan; LiDAR -26..-15, -17..-4). Its floor is the roof of 1st-floor rooms at 3.3. Evidence.
- **WTHR 200 lecture hall** x -9.5..9.5, y -16.6..5.3 (plan; LiDAR central block, roof 11.3). Above 11.3 it is open to the sky, with the surrounding range walls rising to 17.5. Evidence.
- **East light court** x 15..26, y -15..-3 (LiDAR). Under it, WTHR 120 (plan label "WTHR 120, 1st floor below", x 9.5..26.6, y -17.0..-3.3) is a 1st-floor room roofed at 3.5-5.2 with a raised middle (LiDAR). Evidence; the room's use as a lecture/teaching room is an estimate.

The court walls rise from the court roofs to 17.5 and carry windows on the 2nd (W court, sill above the 3.3 roof), 3rd, 4th and 5th floors. The hall-well walls carry 4th-floor (sill 11.9) and 5th-floor windows. Window rhythm on court walls: estimate (3.0-3.2 m bays, like the exterior).

## 3. 2nd floor (BCCE 2006 plan, evidence)

Georeferenced from `bcce_2006_wthr_2nd_floor_northup.jpg` with x = -38.5 + (px-85)/13.28, y = 30.7 - (py-148)/13.25 (accuracy about +-0.6 m).

- **Corridor ring 2H03 / 2H02:**
  - south corridor y -20.0..-17.0 (x -29.5..29.6);
  - west corridor x -29.5..-26.8 (y -20.0..19.6);
  - north upper corridor y 17.7..19.6 (x -29.5..29.6);
  - north lower corridor y 5.3..8.7 along the hall's north wall (x -26.8..26.6);
  - east corridor x 26.6..29.6 (y -20.0..19.6).
- **Ranges:**
  - north range y 19.6..30.7: rooms 250 A-C, 248 A/B, 248, 236 A/B, 234, 232, 231, 230 A/B, 225 B;
  - inner north band y 8.7..17.7: 245, 242 (large lab), central stair 238, 229, 228, 227, 225;
  - west range x -38.5..-29.5: 255, 258, 265 A-E, 268, restroom M (SW);
  - south range y -28.3..-20.0: 273 A-C, 277, 279 A (SW); 285, 281 A-C (pavilion W); main lobby (pavilion centre); 201 (pavilion E); 206, 208, 210 A/B (SE);
  - east range x 29.6..38.5: WTHR 214, 212, 211;
  - NE block: WTHR 217 (x 18.4..27.8, y 9.0..20.7), rooms C/E/F/G (x 28.5..38.3, y 10.2..29.8);
  - central strip: 261 A-D and 262 (x -26.5..-9.5, y -3.3..5.3), shaft 262 B (x -14..-9.5, y -11..-3.3), 221 A-E (x 9.5..26.6, y -3.3..5.3), 299 R (x 9.5..12, y -16.6..-11).
- **Vertical circulation:**
  - central north stair x -5.0..-2.4, y 9.0..16.3;
  - stair SW of WTHR 200 x -13.6..-9.9, y -16.6..-11.0;
  - west stairs at the west wall (x -37.4..-34.7, y 6.0..8.7) and SW (x -37.7..-35.1, y -20.0..-17.8);
  - SE stair x 32.7..36.0, y -19.7..-17.8;
  - north stair near 230 A (x 7.1..9.3, y 19.2..23.0);
  - elevator at the south corridor just SE of WTHR 200 (about x 9.3..12.3, y -16.6..-18.5). The accessibility route from the east entrance ("first left, end of the hallway turn right, elevator on the right") agrees.
- **Main lobby** in the pavilion x -4.2..4.4, y -31.0..-20.0, with stair arrows: split-level entry (see section 6). The model puts the lobby side walls on the portico pilaster centres, x +-4.95 (within the +-0.6 m plan accuracy and in line with the facade bays).
- **Links to Brown** from the east range at y ~17-21 and y ~3.4-6.4 (connector outside the asset ring; wall openings only).

## 4. Other floors (estimates extrapolated from the 2nd floor)

- **1st floor (-0.6):** the same corridor ring and ranges. In addition:
  - WTHR 120 under the east court;
  - lecture room "WTHR 160/172" under the west court (OEP names 160 and 172 as 1st-floor lecture rooms; numbering runs counter-clockwise like the 2nd floor, so the 16x/17x rooms fall on the west side; estimate);
  - WTHR 104 near the south centre (estimate);
  - the WTHR 200 lecture bench and prep room at the north end of the hall;
  - the lower half-flights of the main entrance;
  - the east accessible entrance at grade (-0.5) under the Brown connector (evidence: accessibility tours, plan note "1st floor, ground level");
  - the north loading dock (drive-under opening in the north recess, evidence: street view).
- **3rd and 4th floors (6.6, 10.6):** the corridor ring and ranges repeat; no lobby (the south range is continuous over the pavilion); the hall and courts are open wells. Research labs with fume hoods in the ranges (evidence: "research labs on all floors", dense stack clusters on the roof above the ranges). NMR facility WTHR 365/367/369 is on the 3rd floor (evidence); its position is unknown and it is modelled as plain lab rooms.
- **5th floor (14.5):** a ring of rooms inside the roof: knee walls ~2.5 m in from the outer wall line, sloped ceiling following the tile band, flat ceiling under the 17.5 roof. Labs and mechanical rooms lit from the court and hall-well windows. Estimate.
- **Basement (-4.2):** links to Brown (BEP: B, 2, 3, 4). Not modelled (invisible from outside; estimate only).

## 5. WTHR 200 lecture hall (signature space)

- **Evidence:** the outline x -9.5..9.5, y -16.6..5.3 and the curved seating come from the 2006 plan. The seat arcs bow south (their ends lie further north than their middles), so they centre on a lecture bench at the **north** end. Two doors in the south wall (x -5.4..-3.1 and 3.3..5.6) open from the south corridor, the back of the hall. A ~2.4 m square booth sits at the back centre. OEP lists WTHR 200 among the 1st-floor lecture rooms, and the Leighty Commons is "outside of Wetherill Room 200". The roof is at 11.3 (LiDAR).
- **Estimate (section):**
  - lecture bench platform at -0.45 on the 1st floor (y 0.7..5.3), with a long demonstration bench, fume hood and boards/screens on the north wall;
  - about 17 curved seat rows at ~0.97 m pitch rising from -0.6 at the front (y ~0.7) to the 2.6 back cross-aisle (y -15.9..-16.6), each about 0.19 m higher than the last;
  - concentric arcs centred 35 m north of the bench line (H_CY = 35.0), 17 tiers (16 seat rows plus the back cross aisle);
  - two radial aisles in line with the doors (x ~+-4.3);
  - flat plaster ceiling at 8.8 with emissive panels (deep plenum below the 11.3 roof deck, which also clears the 4th-floor hall-well windows, sill 11.9).

## 6. Main entrance and Leighty Commons (signature space)

- **Evidence:**
  - three doors in the rusticated base of the pavilion open from the stair landing at +0.80 (photos, LiDAR: nine risers from grade -0.60);
  - the plan shows the lobby x -4.2..4.4 with stair arrows;
  - Leighty Commons (2014) transformed "the Wetherill main entrance into a collaborative and vital commons ... outside of Wetherill Room 200", with the Catalyst Cafe, displays (Nobel laureates, multimedia hallway display, Negishi bust) and "suspended above the Wetherill entrance ... a caffeine molecule light sculpture".
- **Estimate (fit-out):**
  - vestibule at +0.80 (y -30.6..-27.6), closed by a glazed screen at y -27.6;
  - central half flight up (+0.80 to 2.6, x -1.8..1.8, y -27.0..-23.6) to the 2nd-floor lobby;
  - two side half flights down to the 1st floor (-0.6);
  - the double-height entrance volume (to the 3rd-floor slab at 6.25) holds the suspended caffeine-molecule sculpture (first-pass object, re-hung here);
  - the Commons spreads along the 2nd-floor south corridor in front of the WTHR 200 doors and into the former room 201 (cafe counter, study tables, charging cubbies, multimedia display: first-pass objects, re-placed).

## 7. Labs, materials and lighting (estimate)

- Lab rooms in the ranges: island benches (phenolic tops on casework), fume hoods along the corridor-side walls (stacks above them on the roof), pale painted partitions, vinyl/terrazzo floors, white plaster ceilings with emissive panels.
- Corridors: terrazzo floors, pale walls, ceiling light strips.
- Everything inside stays well back from the glazing (0.5 m minimum clearance from the inner wall face); emissive strengths are modest so that interiors read faintly through the glass-like glazing without blowing out in daylight renders.

## 8. What would change this layout

Any current Purdue floor plan (room finder or BEP evacuation plans with room outlines), photos of WTHR 200 or the Commons, or plans of the 1st, 3rd, 4th and 5th floors.

## Below grade (not modelled: sp_render ground constraint)

- **Level:** basement, FFL about -4.2 (ceiling about -0.95), under the whole footprint. This is an estimate: GIS gives floor B 11 ft below G, and the 1st floor is at -0.6.
- **Evidence:** `oep_wthr_page` lists floor B. The BEP evacuation listing gives Brown links on B, 2, 3 and 4. Room numbers and uses are unknown (no public plan).
- **Exterior:** I found no basement windows, areaways or light wells in the photos and street views I used. The lowest window row (D, sill -0.24) belongs to the 1st floor. The north loading dock and the east entrance are at grade (-0.5/-0.6).
- **Model:** nothing is modelled below the 1st-floor slab. The asset's lowest point is the grade line at -0.62, so `SP_Ground` sits at grade in the official renders.

## 9. Model notes (second-pass r01)

How the second-pass asset implements this layout (builder: `modular/buildings/build_wetherill_laboratory_of_chemistry_second_pass.py`):

- **Ceilings:** rooms at the slab undersides above (2.25 / 6.25 / 10.25 / 14.15); corridors lowered for services to 1.95 / 5.85 / 9.85 / 13.5 with continuous light strips. 5th floor sloped under the tile band, flat at 17.15.
- **Stairs:** S1 central north (x -5.0..-2.4), S2 SW of WTHR 200, S3 west wall, S5 east, S6 north near 230 A; each has flights, landings, rails, well guards and slab holes. S3 and S5 stop at the 4th floor; the attic storey is reached by S1, S2 and S6 (estimate). The plan's SW and SE stairs are **not modelled**: their slots would put flights across the south windows (the SE slot is only 2.25 m deep). The rooms there are labs in the model, a documented deviation.
- **Elevator:** shaft with doors on each floor at the south corridor SE of WTHR 200.
- **Labs:** a kit of island benches perpendicular to the windows, 0.9 m clear of the glass, with reagent shelves, sinks and goosenecks, bench instruments and glassware. Wall benches with shelving; fume hoods on the corridor-side wall with exhaust ducts; stools and troffers. Narrow rooms (< 3.2 m) become offices with desks; store rooms get racks.
- **WTHR 120** (under the east court) and **WTHR 160/172** (under the west court) are flat-floored teaching rooms. Each has rows of tables with chairs, a demonstration bench and a chalkboard wall (layout estimate).
- **Main lobby:** double-height volume whose side walls have a wood-panel wainscot with an oak cap rail up to +2.3 m (below the 2nd-floor level, seen from the vestibule and the side flights) and warm plaster above, 6 large recessed light panels, 4 bronze wall sconces and the caffeine-molecule sculpture. The sculpture's emission is capped so that it does not dominate the room.
- **Loading dock:** drive-under bay at x 10.45..16.25 (east end of the north recess; see the README correction) from y 24.4 to the facade. It has a concrete apron, side walls, a soffit at 2.25 under the 2nd-floor slab, a dock platform with bumpers and bollards outside. The 1st-floor room behind it stops at y 24.3 over the bay width.
- **Corridor finish (estimate):** dark vinyl base on both faces of the corridor walls, steel door casings, and cork notice boards with pinned notices on free wall lengths.

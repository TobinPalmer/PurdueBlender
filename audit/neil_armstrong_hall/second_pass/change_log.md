# Neil Armstrong Hall — change log

## r1 (2026-10-28) — asset SHA-256 `4e03dcb057a6b6d018e8d81c3be03b7d2fd637140dc9571df1294453b3fa1eff`

Built by `modular/buildings/build_neil_armstrong_hall_second_pass.py`. Per the second-pass rule, it does not patch the first-pass geometry: it deletes the first-pass exterior shell (`DELETE_PREFIX`) and rebuilds the exterior independently. Interior objects are kept and offset by (−4.0, +18.0, 0) m to sit inside the corrected main bar. The statue is moved in front of the entrance corner.

### Geometry (dimensions are estimates unless stated)

- **Plan and heights.** These come from the lean-free 2017–2019 QL2 LiDAR height model (`sources/na_ndhm_2018.*`), cross-checked with the 2018 and 2023 aerials. The two aerials lean in opposite directions (≈±4 m at roof height).
- **Main bar** (walls y = −13…17).
  - Flat top at 21.6 m with glazed clerestory steps.
  - North facade:
    - a 34 m full-height curtain wall east of the entrance corner, with pale fins at its east end
    - punched paired windows on four floors east of that
  - South facade:
    - curtain wall with horizontal sun-shade blades (x −44…−22) and ground-floor doors
    - blank brick return
    - single punched windows
    - full-height glass rear main entrance mid-facade (x 2…16) with pale pilasters
- **Red Mayflower ACM roof.** One continuous piece with a flat underside (17.8 m). Its top falls from ~20 m inside to ~18.4 m at the edge, per the LiDAR slope. Its NW point is narrow-armed with a symmetric triangular hole, a support beam down its middle and the red sloped panel visible through it. A small east point oversails the east end.
- **Main entrance.** A square inward corner under the NW point: the glazed main-bar west end plus a glazed doors bay in the west wing's north face.
- **East entrance.** A smaller inward rectangular notch at the main bar's SE corner, with glass sides and doors, under the east point. The diagonal east face is mostly blank brick with limestone bands, a glazed slot and a few windows.
- **West wing.** A plain brick rectangle with:
  - two-storey limestone-framed window units
  - a SW entrance with steps
  - name letters on the north face
  - a separate curved glass top floor with a white roof

  It tops out at about 15.5 m (LiDAR).
- **SE wing.** Brick with evenly spaced single windows, a glass top floor and a white overhang (ECN webcam).

### How the shape was settled

Several pre-review iterations followed the user's visual reviews and the photos they supplied:

- **NW point.** It is flat, not rising; it is one continuous piece with the rest of the roof and has a flat underside. Its arms are narrower, with a triangle hole and a centre beam.
- **Entrance.** It is a square inward corner, with more glass to its left.
- **West wing.** It is a rectangle, made longer, with a separate curved top.
- **East end.** It follows the building outline with only a small overhang. The east entrance is a smaller version of the front entrance.
- **Rear main entrance.** It sits mid-facade.

### Colours

Colours come from `sources/color_samples.json` (valid samples only). Limestone and the white overhang are visual estimates.

### Unresolved

- SE wing window counts are not verified photo-by-photo.
- The north facade brick portion is seen only obliquely.
- The east roof point outline is not confirmed by a ground photo of its full plan.

## r2 (2026-10-28) — asset SHA-256 `0baafbd18a2f6079fb7b3064079d479fcf01ab5b61caf39ddba79c985322736d`

This revision responds to the user's visual review of the plan retrace in commit `754dc309`. It also uses the published floor plan and entrance photo, Sensors 2020 fig. 4 (`sources/researchgate_sensors2020_fig4_*`), and re-reads the LiDAR height model. Renders are in `r2/`. Close-up cameras are in `r2/closeup_cameras.json`. The asset reopens cleanly (`r2/validation_r2.json`).

### Red roof

- **Uniform band.** The roof is now one band, 8 m wide on every side. It projects 2 m past the north, south and east walls.
- **Top surface.** The top slopes straight from the eave (18.4 m) up to the flat main-bar top (21.6 m). The clerestory glazing on the roof is removed, because the aerial photo shows no windows there.
- **NW point.** The west arm now reaches 11 m beyond the glazed west end, previously about 7 m. It runs out over the west wing, as photo (a) and DD_22/24 show.
- **Tilt.** The point is hinged at the east end of the north glass section and rises 4 m toward its tip.
- **Hole and beam.** The triangular hole and the red panel stay at the arms' inner corner. The centre beam is now part of the band: it has the same soffit and top surface as the arms, so it no longer hangs below the underside.

### East end

- **No notch.** The rectangular notch is removed.
- **SE wing.** The SE wing is a right-angled wedge: west corner (40.5, −12.5), tip (54, −34.5). Its east side runs straight into the bar's diagonal east face, meeting it at a flush point near (83, −11). This follows the floor plan and the LiDAR wing-roof edges.
- **East entrance.** The east entrance is now a glazed bay with doors and a canopy at the point, on the diagonal face.
- **Wall above the SE wing.** The bar wall above the SE wing roof is now closed.

### Rear (courtyard) facade

- **Mid-facade glass removed.** The full-height glass entrance at x 2–16 is removed. That stretch is brick.
- **Loading dock.** A small loading dock now sits further east, at x 16–21. It has an overhead door at truck-bed height, bumpers, a man door with steps and a canopy. There are no ground-floor windows around it.
- **Rear entrance.** The rear entrance is now at the base of the sun-shade curtain wall next to the west wing, user photo 2. It has four pairs of glass doors (8 m) in dark aluminium frames with push bars, set in a shallow vestibule at the east end under the Sea Wolf canopy, with an entry pad.

### West wing

- **Glass top floor.** The glass top floor sits on the brick block, set back 1 m. Its white cap projects back out flush with the brick, so it no longer overhangs.
- **Curve.** The SW side is a convex arc inscribed in the block. It touches the face line only at mid-span. The top floor covers only the part of the wing outside the main bar.
- **Side entrance.** The side entrance is back on the SW face, 13 m from the W corner, as in r1 and photo DD_24. It has double doors, a flat canopy, a tall limestone pier rising to the cap, a window unit above, steps and rails. The SE face no longer has an entrance.
- **Other.** Bar walls now close the gap above the wing roof along the bar's west edges. A pale fascia band runs between the bar wall tops and the red soffit.

### Still uncertain

- **Upper floors over the dock.** The user said there are no windows at the dock. Ground-floor windows there are removed, but the upper floors keep the facade's punched windows. Photo 1 shows punched windows continuing along this facade.
- **NW point.** The amount of tilt (4 m) and the west-arm reach (11 m) are photo estimates. The LiDAR cannot separate the arm's eave from the wing roof below it.
- **East entrance.** Its exact width and position at the point are unverified. The plan shows a vestibule and stair there.

## r3 (2026-10-28) — asset SHA-256 `cc66df5e13253ff8e1447506a2a7b85a89bd37348d129e24dd527b62165f4370`

This revision fixes the top five findings of the quick independent review r02 (6.95/10, `review_r02/`). Renders are in `r3/`, and `r3/closeup_cameras.json` adds a match for 2016_01 and a view of the west wing's courtyard face. The asset reopens cleanly (`r3/validation_r3.json`).

1. **West wing, courtyard (SE) face.** The face is now mostly blank brick, with one row of small windows (1.2 × 1.6 m) under thin sunshade fins (rear photos 1 and 2).
2. **NW point from below.**
   - **Hole.** The triangular hole now sits between the two arms. Its base is the top edge of the glazed bar west end, and its apex points toward the tip. It lies outside the building, so sky shows through it from the plaza (2016_01, fig. 4a).
   - **Through the hole.** You see the red edge panel beyond.
   - **Beam.** The beam runs from the apex to the middle of the base and stays flush with the band.
   - **Soffit.** The soffit is red everywhere it shows.
   - **Panel joints.** The red cladding has panel joints (about 3.0 × 1.5 m panels).
3. **Colour.**
   - **Brick.** Darker red-brown with purple-toned headers. The sources are DD_24 brick in overcast light, about sRGB (96, 71, 59), and the sunlit rear photo, about (212, 159, 139).
   - **Glass.** Lighter and reflective blue-green-grey. The sources are DD_24 at about (98, 106, 109) and the rear curtain wall at about (41, 84, 86).
4. **Main bar windows.**
   - **Brick facades.** Punched windows are spaced at 2.2 m, previously 3.0 m. They now have limestone sills and heads.
   - **North facade, ground floor.** The windows are taller (0.8–3.7 m), with limestone surrounds.
5. **West wing, SW face.**
   - **Left of the limestone pier.** This part is now blank brick with the name letters and two near-square upper windows under fins (DD_24).
   - **Side entrance.** It now reads as two pairs of framed glass doors.
   - **Corner window.** The window by the W corner on the NW face is now a two-storey window with a limestone surround.

### Still uncertain

- The 2.2 m window spacing is a photo estimate from an oblique view.
- Colours were sampled from photos that are not colour-calibrated.
- No photo covers the east end.

## r4 (2026-10-28) — asset SHA-256 `60b8e82c2719a00559691969428255e7f111b43a78688d0df070fa3a06d10c60`

The user found the red roof blocky and wanted it to read as one continuous piece. It is rebuilt as a single thin plate (`build_high_roof`). Renders are in `r4/` and the asset reopens cleanly (`r4/validation_r4.json`).

- **Plate.** The band is one 0.5 m sheet whose underside runs parallel to its top. It was a flat-bottomed wedge with 3.8 m-tall inner faces, glued-on skirts and boxes. One constrained triangulation now covers the whole roof plan. Its constraints are the outer edge, the edge of the flat top, the hole and the four hip lines, with a 1.5 m interior grid so the NW tilt bends smoothly.
- **Hipped band.** The band is 10 m wide on every side. It rises evenly at about 23° from a thin eave 2 m past the walls (top at 17.4 m) to the flat top at 21.6 m. Its underside meets the wall tops exactly. The flat top now spans y −4.5…9, which matches the LiDAR flat top (y −4…10).
- **NW point.** The west arm's inner edge is now the glazed bar west end itself, and the arm reaches 10 m beyond it. The point is a thin blade that tilts up 4 m toward its tip.
- **Hole and beam.** The triangular hole has its base along the top of the entrance glass, so sky shows through it. The beam is flush with the plate.
- **Glazing under the point.** Where the underside rises above the wall tops (the NW point), the entrance and north glass now run up to meet it (2016_01, photo 5). The separate grey skirts and edge walls are gone.

## r5 (2026-10-29) — asset SHA-256 `f32edfe2209530c947a9d368e40a1c60f0f41eb643c6c8d15c9f2409f8ae113d`

Only the red roof, its hole and strut, and what closes the gap under it changed (`red_geometry`, `build_high_roof`, `build_roof_infill`, and the `RED_W`, `STRUT_U`, `STRUT_HW` and `RED_DIP` constants). Walls, wings, facades, materials and the flat top's height are untouched. Renders and plates are in `r5/` (`before/` is r4 and `after/` is r5, from the same cameras in `r5/cams_r5.json`; plates are in `r5/plates/`, made with `r5/make_plates.py`). The reopen check passes (`r5/validation_r5.json`).

- **Uniform width (user review).** The band is a parallelogram frame of one width on every side. The NW point is the frame's outer corner, and its two arms are the north and west sides at that same width (`RED_W` = 7.0 m, was 10 m). The width is measured, not chosen to fit:
  - **2023 ortho.** The red north strip and the west arm are both 6–7 m wide.
  - **LiDAR.** The flat-top edge sits about 8 m in from the north and south eaves (y≈11 and y≈−6.5 at x = −20…0). The previous "y −4…10" figure did not hold up when re-profiled.
  - **Why it matters for the hole.** A 10 m band puts the north arm's inner edge south of the entrance corner, so no hole could reach the entrance glass.
- **Hole.** The hole is the frame's inner corner cut off by the top of the entrance glass. Its apex is where the arms' inner edges meet. Its base runs from the last 2.4 m of the glazed bar west end through the entrance corner to the end of the doors bay (2016_01, DD_22, fig. 4a, 2023 ortho).
  - **West arm.** To get the base across the whole doors bay, the west arm's inner edge now passes the end of the bay. The arm therefore sits about 6 m further out over the west wing.
- **Arms down to the glass.** Around the hole the arms fold down onto the glass top, so the hole's sides run straight down to it, as in 2016_01, DD_22 and fig. 4a. Behind the base a short red slope (3 m) climbs back up to the flat top. That slope is the sunlit red seen through the lower part of the hole, with sky above it (2016_01, photos 2, 3 and 4). The fold is built as a few flat facets of the same 0.5 m plate, so the roof stays one smooth sheet.
- **Strut.** The strut runs from the hole's apex to the top of the doors-bay glass, 58% of the way from the entrance corner. That is where its foot lands in 2016_01, fig. 4a and the ortho. It was previously attached to the wrong glass face, high up in the plate. It is a 0.8 m-wide strip as thick as the plate, its top flush with the plate at the apex. Because the plate itself comes down to the glass there, the strut follows the hole's sides and never hangs below the plate.
- **No invented glazing (user review).** The r4 glass strip and mullions between the wall tops and the soffit (`ARMS_SP_RoofInfill_glass`/`_frame`) are removed. Under the point the soffit stands clear of the north glass and the bar west end, as photos 2 and 4 show.
  - **What closes gaps instead.** A 0.75 m red strip closes the gap between the doors-bay glass top (17.0 m) and the plate's underside (17.75 m) along the hole's base. Along the bar's west walls above the west wing (seen in no photo), the red soffit is carried down to the wall tops.
  - **Soffit over the west wing.** The flat top between the bar's west wall and the moved west arm gets a red underside, so from the west it reads as the dark soffit seen in photo 5.

### Still uncertain

- The model's doors bay is 6 m wide. The ortho suggests the real hole base is about 11 m. With the entrance walls fixed, the hole is therefore smaller relative to the arms than in the photos.
- The strut's exact cross-section is a photo estimate.
- Moving the west arm out to the end of the doors bay leaves a 6–8 m strip of flat top over the west wing's north-east part, outside the bar footprint. The real bar is probably wider there (ortho: the flat top runs right up to the west arm), but the footprint was not to be changed.

## r6 (2026-10-29) — asset SHA-256 `ef4bb7f14e0ed4bf68258bfbe161d9c3d265cb8814507b2bfa7a87255b10b6da`

This revision makes the user's r5 review changes, marked on a top-down screenshot, and nothing else. Renders are in `r6/`; `r6_top_NW_user.png` matches the user's screenshot. The asset reopens cleanly (`r6/validation_r6.json`).

- **Entrance.** The glazed doors bay is now 8 m wide, up from 6 m. The red west arm's inner edge still runs through the bay's far end.
- **West wing.**
  - The W corner moves 10.9 m further out along the NW face line, so the west wall's chord runs at 45° in plan.
  - The wall bows out in one convex curve, 8 m past the chord. Brick block and glass top floor follow it alike.
  - The NW face grows from 26.4 m to 37.3 m, and the plan area grows by about 50%.
  - The side entrance, the name and the two small windows keep their positions from the W corner along the curve.
- **Red wing.**
  - The underside is flat, sitting on the wall-top deck at 17.75 m; it lifts only where the NW point tilts up.
  - The top rises evenly from the eave (18.35 m) to the flat top and is flush with it.
  - The r5 "dip" facets around the hole are removed. These were the trapezoid the user circled.
  - The strut has the band's flat underside and top.

### Uncertain

- The LiDAR and the satellite trace place the west wing's west wall at about 60–64°. The 45° curve follows the user's direction.

## r7 (2026-10-29) — asset SHA-256 `c15a738ceaf1c4d9ce56e8da0c9d26931575242ddb0c5bdf0b2a12bba1ee328d`

This revision makes the user's minor r6 changes and nothing else. Renders are in `r7/` and the asset reopens cleanly (`r7/validation_r7.json`).

- **Red wing thickness.** The wing is 30% thinner. The flat underside stays on the wall tops; the eave is now 0.42 m thick (was 0.6 m), and the flat top, still flush with the band, is at 20.45 m (was 21.6 m). The flat top is now about 1.2 m below the LiDAR flat-top height.
- **Red wing width.** The band is 6.5 m wide, down from 7 m.
- **Front doors.** The glazed doors bay is 9.6 m, up from 8 m: six 1.6 m panes, one more than before.
- **West wing.** Only the glass top floor is curved. The brick block below is a plain rectangle. Its straight 45° west wall touches the top floor's curve at the peak, so the curve sits on the block with no overhang. The side entrance, the name and the small windows are on that straight wall.

## r8 (2026-10-29) — asset SHA-256 `e899a2878020ad556822b073aa34902907cd50c9bc0220ac58f439887e950915`

This revision makes the user's r7 change and nothing else: the west side was slightly too wide and its curve too strong. Renders are in `r8/` and the asset reopens cleanly (`r8/validation_r8.json`).

- **Curve.** The glass top floor's west curve now bows out 4 m past its chord, down from 8 m.
- **Width.** The brick block's straight 45° west wall still touches the curve's peak, so it moves 4 m in and the west side is that much narrower.


## r9 (2026-12-07) — asset SHA-256 `PENDING`

Second-pass revision for the Rossen next30 batch, mode **exterior and interior**. It starts from the r8 asset (`e899a2878020ad556822b073aa34902907cd50c9bc0220ac58f439887e950915`) and changes no user decision from r3–r8:

- the west wing rectangle, with its straight 45° west wall and only the glass top floor curved (4 m bow);
- the 6.5 m red band with its 0.42 m eave, flat top, NW point tilt, triangular hole and strut at 58%;
- the 9.6 m doors bay and the square inward entrance corner;
- the flush SE wedge;
- the loading dock at x 16–21;
- the rear doors under the sunshade curtain wall;
- no roof windows.

Builders: `build_neil_armstrong_hall_second_pass.py`, plus the new interior module `build_neil_armstrong_hall_interior.py`. Per-revision copies are `build_neil_armstrong_hall_second_pass_r09.py` and `build_neil_armstrong_hall_interior_r09.py`. Renders are in `r09/`, and the interior is described in `research/second_pass/buildings/neil_armstrong_hall/interior_layout.md`.

### Exterior

- **One set of storey lines.** The facades and the interior now use the same slab tops:
  - bar and SE wing: L1 0.05 m, L2 5.95 m, L3 11.95 m;
  - west wing: a double-height ground floor up to its W2 slab (8.25 m), with the glass top floors (W3) at 11.95 m.

  The r1–r8 window rows and bands were assumptions and did not line up with any floor plate.
- **Main bar windows.** One row per above-grade storey. The north face uses the bay system below; the south brick run uses 1.0–3.2, 6.0–9.2 and 13.2–15.2 m (README row 186); the diagonal NE face keeps 6.8–9.5 and 13.0–15.4 m. r8 had four rows (1.2–3.2, 5.2–7.2, 9.2–11.2 and 13.0–15.2 m).
  - The Purdue dedication release gives "four floors, including a lower level", which means three floors above grade.
  - The NW drone photo (`sources/user_provided_drone_NW.jpg`) shows one row of narrow windows under the soffit band, a belt course, and one row of tall windows below it. Trees hide the ground floor.
  - Windows 1.8–3 m tall get a transom bar at 72% of their height; taller windows get one at 78%.
- **Bands.** The bar's brick faces have a 0.8 m limestone base course, a double pale belt course at 11.1–11.3 and 12.1–12.3 m below the L3 windows, and a pale coping at 16.8–17.0 m (README rows 184 and 186). r8 had a 15.8–16.2 m band plus bands at 4.2, 8.2 and 12.2 m.
- **SE wing.** There are now two rows of single punched windows, at 1.0–3.2 m and 6.3–9.1 m, with limestone sills, heads, inner transoms and exterior transom fins. r8 had three rows. The SE face keeps 7 window bays from the south tip (pitch 3.74 m) and then blank brick with a vertical limestone edge strip by the east entrance; it had 10 bays. There is no L1/L2 belt course any more; a pale band at 10.8–11.0 m sits under the 11.45–11.95 m cap (research README §2 row 188).
  - Evidence: the ECN webcam frame of 2009-05-06 (cited in `reference_index.json`, viewed again 2026-12-07, not stored). It shows two rows of single windows in the brick block below a glass ribbon top floor and a white overhang.
  - The row heights are estimates.
- **North (Stadium Avenue) facade**, rebuilt from RESEARCH ANSWER 7 (commit fdc62b65; research README §2 row 184; `sources/annotated_north_brick_32cols.jpg`, a projective fit of the 32 L3 window centres on the NW drone photo). Positions follow the answer's module index. The module is scaled to the model's brick run. The bay widths are my **estimates** read off the annotated photo.
  - Brick run: 33.09 modules of 3.10 m from the curtain-wall joint to the NE corner (README: ~3.14 m on a 103.9 m wall). There are 32 L3 windows (0.9 m, 13.0–15.3 m) at k = 1..32, each with a limestone sill and a brick soldier head.
  - L1/L2 bays sit on a 1.5-module grid. 11 narrow single bays (1.1 m; L1 0.8–4.1 m, L2 6.5–9.8 m) sit under every third L3 window (k = 1, 4, 7, 10, 13, 19, 22, 25, 28, 31, 32). 8 wide two-storey bays (3.7 m, three panes, a dark Sea Wolf spandrel at 4.1–6.3 m, limestone lintel) sit at k = 2.5–11.5 and 20.5–29.5. L1/L2 windows have exterior transom fins.
  - The centre entry has three limestone blades (k = 14.5, 16, 17.5; up to 11.2 m) framing two glazed bays with double doors, sidelights and a flat canopy. A blank brick pier stands on each side.
  - Courses: base 0–0.8 m (broken at the entry), a double pale belt at 11.1–11.3 and 12.1–12.3 m, and a coping at 16.8–17.0 m. The NE face uses the same courses.
  - West 22 m curtain wall: 11 panes, a 0.55 m limestone curb, a 1.1 m Sea Wolf top fascia, a limestone blade fin two panes in from the brick, and a Sea Wolf strip at the brick edge (it replaces r8's pale pier). r8 had punched window pairs across the whole brick run, and the curtain-wall mullion count was applied to every punched window as well.
  - Interior: the north partitions sit on the piers between bays (`NORTH_CUTS_W/E`, room kinds `NORTH_KINDS_E`). The east stair enclosure wall moved from x 50.2 to 51.0 to clear the last narrow bay. An entrance lobby behind the outer blades (x −4.41 to 4.90) replaces the office wall at x 1.66, with a sofa and table set on each storey.
- **South curtain wall:** the horizontal blades and their outriggers cover the western ~20.5 m (about 6.25 of 7.25 structural bays). The easternmost ~3.3 m bay by the brick pier has none (RESEARCH ANSWER 7d, README row 185).
- **South (courtyard) brick run** (RESEARCH ANSWER 7c; README row 186; `sources/annotated_south_brick_15cols.jpg`):
  - 15 single-window columns (1.15 m wide; 1.0–3.2, 6.0–9.2 and 13.2–15.2 m), centred from x −12.17 to 39.17 on the interior 3.667 m grid. The grid is phased so the high-bay walls (x 8, 30) and every partition sit on piers.
  - The model's run is about 9 m longer than the ortho span because the SE wing position is a user decision, so the pitch is wider than the measured ~3.05 m. The margins match the answer in metres: west 9.8 m (answer 10.55 m), east 1.33 m (answer 1.2–1.5 m).
  - A 1.5 m Sea Wolf pier stands at the curtain-wall edge, followed by blank brick. L1/L2 windows have limestone sills, lintels and transom fins; L3 windows have a limestone sill and a brick soldier head.
  - The ground floor is windowless along the dock (x 16–21). The two columns over the dock share one grey-framed two-bay glazed assembly above the overhead door. These are columns 9–10, not the ortho's 7–8, because the dock position is a user decision.
  - r8 used the generic punched-window pattern (2.2 m pitch).
- **West wing** (README row 190): the NW face has a three-column two-storey bay with a bold limestone lintel and sill, plus a small window with a fin just east of it. On the SW face the three two-storey units lose the small paired windows above, get a lintel, sill and transom fin instead of full surrounds, and the window over the side entrance is two columns by two tiers.
- **Facade check tool:** `tools/facade_harness.py` runs the builder's facade functions outside Blender and draws each elevation with the interior partitions. After the RESEARCH ANSWER 7 changes it reports 0 window/partition conflicts on all nine faces (run 2026-12-07 ~19:35Z: north 79 openings, south 42).
- **Glazing.**
  - Curtain walls and glass faces now have mullion-cap transoms at the floor lines (5.7–6.1 m and 11.7–12.1 m) and thin transoms at mid-storey (2.95, 8.9 and 14.85 m). r8 had transoms at 4.2, 8.2 and 12.2 m, or every 2.2 m.
  - Each pane is now a single glass sheet with a Fresnel mix of a transparent and a reflective component, tinted from the r8 samples (DD_24 about (98, 106, 109); rear curtain wall about (41, 84, 86)). The r8 closed 4 cm glass boxes are gone, so the interior now shows through the windows.
- **Wall inner faces.** These are now painted plaster behind the brick, Sea Wolf and limestone skins.
- **Corrections.**
  - The rear Sea Wolf wall now runs solid up to the 17.0 m wall top (it stopped at 16.4 m).
  - The SW side-entrance steps no longer hang 0.6 m below grade.
  - The west wing roof is clipped to stay outside the bar. The r8 polygon ran under the bar and cut through its L3 floor.
  - The wing and SE roofs have openings over the stairs to the glass top floors (`WING_STAIR_HOLE`, `SE_STAIR_HOLE`).
- **Floors.** The r8 `relocate()` step and the floating `ARMS_SP_Floors` plates are replaced by the interior module.
- **File.** The asset is saved compressed.

### Interior

The interior is new in r9. `build_neil_armstrong_hall_interior.py` runs inside the exterior builder after the shell is
built. Its stages are Floors, Bar (L1/L2/L3), Atrium, Lobby, Wing, HighBay, SE and Finish; if any stage fails it raises,
so nothing is saved. `interior_layout.md` (research dossier) marks each space as evidence or estimate.

- **Slabs and ceilings** follow the exterior storey lines above: bar and SE wing L1 0.05 / L2 5.95 / L3 11.95 m; west
  wing W2 8.25 and W3 11.95 m; 0.25 m slabs whose undersides (5.70 / 8.00 / 11.70 m) sit behind the floor-line transoms.
  A built-in `window_check()` samples 0.6 m inside every glazed opening and reports any slab or ceiling across glass.
- **Signature spaces:**
  - south atrium, full height: glazed three-storey lab wall, curved L2 balcony, red sloped ceiling with six white trusses,
    cream panel east wall with slot groups, polished grey stone floor, and the suspended Apollo command-module replica;
  - NW entrance lobby with the Hall of Heroes display, gallery and feature stair;
  - ARMS 1010 lecture hall in the west wing, with the rake rising away from the stage, aisle steps and a 7.4 m ceiling;
  - high-bay studio behind the loading dock (x 16-21), double height, with an inspection platform.
- **Rooms and circulation (estimates):** corridors, office and lab bands, the core (stairs, lifts, restrooms) and the
  east lobby in the bar; room bands, two feature stairs and a W3 open office in the west wing; room bands, corridors and
  an egress stair in the SE wing.
- **First-pass objects** are all kept and re-placed from their stored r8 world matrices (custom property
  `sp_r8_world`); none is deleted. Changes to them:
  - capsule: re-finished dark matte grey (`Capsule_Grey` 0.16/0.165/0.17, roughness 0.5, metallic 0.1) with smooth
    shading and sharp edges only above 40 degrees, where the first pass had a white cone over a gold base; the
    "UNITED STATES" lettering and the flag are placed on the shell surface by ray cast at 56% of the shell height (an
    earlier WIP build placed them on a straight chord and they did not show in its atrium render; the build log
    compares that chord point with the shell radius);
  - cables re-rigged from the hatch ring to the ceiling; the four floating RCS blocks became the spot-light cans on the
    truss chords;
  - box furniture (lecture chairs, lounge sofas, ARMS 1010 screens) is rebuilt in place inside each object's own
    bounding box as seat/back/arm or frame/panel parts, keeping object names, materials and transforms;
  - stray first-pass objects that sat outside the corrected envelope are restored hidden, as in r8.
- **Repeated furniture** uses linked duplicates (shared meshes).
- **Below grade:** the lower level and the partial sub-basement are documented in `interior_layout.md` ("Below grade (not
  modelled: sp_render ground constraint)") and not modelled.


## r09 status (closed 2026-12-08, not reviewed)

r09 (asset SHA-256 98cdcb520153ca09ddbf7d3d1cf1ac5848e89022a260a666ef736f4ff2b7c543, committed 7515f36b) is closed
without a review. Its evidence is incomplete: fresh_open, the interior set (13 views), plans (4) and 11 matched views
exist; the views set never ran because a server restart killed the job at 00:53Z. It also has a known defect: hidden
first-pass strays (service module, engine nozzle) read at the origin after a fresh open, so the harness ground sits at
-1.42 m and the building floats about 1.3 m in its official views. r10 supersedes it.

## r10 (2026-12-08) — asset SHA-256 `796b4dce86dae5cf57ca5f3d4c3d8aa920c7833e6a00f801c5acd2a6f576453f`

1,393,556 bytes. Built by task-2566 (release "r10 d", `build_neil_armstrong_hall_second_pass_r10.py` +
`build_neil_armstrong_hall_interior_r10.py`) on the cache copy `cache/neil_armstrong_hall/assets/r10_cand.blend`.

### Exterior (RESEARCH ANSWER 8; README rows 187/188/203/204; sources/annotated_roof_and_east_end_req8.jpg)

All widths, pitches and heights below are estimates from photos and aerials, not measurements.

- **SE face of the SE wing.** 7 window bays from the tip (pitch 3.214 m, two rows), then blank brick and a limestone
  edge strip up to a door bay at 26.55 m from the tip. The wedge stays flush with no notch (user decision); the real
  wall bends north at the door bay.
- **East tower.** A 2.2 m door bay (two glass doors under a Sea Wolf canopy, curtain wall above, Sea Wolf pier), then a
  full-height curtain wall to the east point, wrapping 6.2 m onto the NE face. Curtain-wall caps sit at the north
  curtain wall's heights, with no caps on the panes at the point. Sea Wolf fascia, flat roof; a Sea Wolf wall above the
  wing roof on the tower's west side. The wing roof and its glass top floor stop at the tower.
- **NE face.** Curtain-wall wrap, pier, then brick with the same courses and 8 punched windows. The r09 east entrance
  doors and canopy on this face are removed: the doors are in the SE door bay now.
- **Bar south wall over the tower.** Only the strip above the tower ceiling (16.65-17.0 m) remains.
- **Main-bar top.** A long, low penthouse on the flat top (x -56.2..43.35 m, top 21.53 m) with 5 louvre banks in its north
  wall and 2 small units beside it. East of x 43.35 the flat top is open down to the 16.7 m wall-top roof as a court
  framed by the band's inner faces (Sea Wolf below the deck, red above), with a plant skid, 2 fans, a cabinet and 7
  white trusses. The r09 placeholder roof unit is removed.

### Interior

- The east tower is open to the east lobby (the r09 SE corner room wall is removed). Lamps sit on the tower's slab
  soffits at L1 and L2; it has an L3 floor and a top ceiling at 16.65 m.
- **SE wing.** The SW-side corridor is now v 5.5-7.25. Its walls meet the SE face 0.17 / 0.18 m clear of the r10
  windows. The SE-face rooms are cut at 7.3 / 12.86 / 19.29 / 22.5 / 26.4 m (lab, class, office, windowless store), with a
  wall on the tower side.
- **Strays.** The r8 strays' pose is baked into their meshes (`bake_pose`). Verified: `r10/fresh_open_r10.json`
  gives world z -0.10..22.911 (r09: -1.40).
- Also new in r10 (releases a-c): the ARMS 1010 150-seat tiered hall, rig 13, the NW vestibule and X-37B, and the NW
  doors bay with 2 door pairs and a Sea Wolf pier.

### Static checks (before the build)

- py_compile and undef_check: 0 problems on both builders.
- Facade harness: 0 conflicts on all 9 faces.
- Stub run of build_inner_roof: z 16.70..21.58 m.

### Build checks (task-2566 Blender log and `r10/fresh_open_r10.json`)

- Log: `ARMS_INT release r10 d src c694b4bf1af3`, window check 0 slab/ceiling crossings (7 slab edges hidden behind
  floor-line transoms), `ARMS_SP_DONE 1802`, no `ARMS_INT_ERROR` or `ARMS_EXT_SOFT_ERROR` lines.
- Fresh open: scene, collection and root present, root at identity, 1802 objects (1766 meshes), no linked libraries,
  no external images, no objects without a material. World bounds x -93.808..89.695, y -42.32..21.632,
  z -0.10..22.911 m.


## r10 status (closed 2026-12-09, not reviewed)

r10 (SHA-256 796b4dce86dae5cf57ca5f3d4c3d8aa920c7833e6a00f801c5acd2a6f576453f) was built and saved in the cache only
(`cache/neil_armstrong_hall/assets/r10_cand.blend`). Only its check set and fresh-open check exist
(`r10/wip/check`, `r10/fresh_open_r10.json`). It was never fully rendered, committed as the asset, or reviewed. Five
partial interior PNGs with no settings record were moved out of the tree to
`cache/neil_armstrong_hall/r10_partial_interior/`. All r10 changes are carried into r11, which supersedes it.

## r11 (2026-12-09) — asset SHA-256 `3a6e87d65e17930275d440a61fa9d1482efd01fd4bb5ddb350dfb8717f9033fc`

1,410,093 bytes, 1804 objects (1768 meshes), saved by Blender 5.2.3 LTS. The r09 asset was also saved by 5.2.3, so
there is no 5.3 overwrite issue. Built from release **"r11 b"** (`build_neil_armstrong_hall_second_pass_r11.py`
sha256 dc5bb9ad…, `build_neil_armstrong_hall_interior_r11.py` 9b178eda…), run on a fresh copy of the r09 asset.
A first build from release "r11 a" (asset e6dbf4c7…, before the smooth red and statue edits) was discarded unreviewed
and its renders were deleted.

Starting point: the independent review **review_r09** (exterior 6.20, interior 7.25; gates failed:
`no_unresolved_material_discrepancy`, `no_footprint_regression`). r10 had already fixed most of its high-priority
items: the z -1.40 strays (now z min -0.10), the roof penthouse and east roof court, the east tower and SE door bay,
the NW doors-bay glazing with its vestibule, skywalk bridges and X-37B, the ARMS 1010 150-seat hall, and the full
13-view sp_render set. r11 adds the remaining fixes below.

### Exterior

- **Red sloped band: flat and smooth (USER-CONFIRMED FACT, 2026-12-09).** Evidence: the Esri World Imagery aerial,
  confirmed by the user. The band has no ridges, seams, or tile or brick courses. The r8-r10 brick-texture panel
  joints (3.0 x 1.5 m "mortar" lines in `ARMS_SP_Mayflower_Red_ACM`) are removed. The material is now a plain
  Mayflower Red ACM with no bump or normal map. The band geometry was already a smooth triangulated surface. The
  same change is applied in the GIS variant.
- **South curtain wall sunshades** (review_r09 "heavy opaque shelves"; Kawneer Versoleil type): open slatted
  sunshades, 3 thin blades per level on outriggers. The vertical fins are removed.
- **Rear entrance** (review_r09; L1 plan vestibule 1036): 2 door pairs (modules 1-2 and 5-6). Modules 0, 3, 4 and 7
  are fixed panels with a mid-rail. The door jambs now use the frame material and stop at z 3.1, which removes the
  black corner artifact. Not done: the angled vestibule that review_r09 also mentioned (open item).
- **West wing SW face** (review_r09; DD_24): the extra middle limestone belt course is removed
  (`wing_bands(mids=())` on the NW and SW faces), and so is the stray limestone bar at c+2.4. The two small upper
  windows get a near-flush limestone head and sill, plus a fin at the transom.
- **West wing courtyard SE and NE faces:** sills and lintels added to the punched windows. On the SE face the sunshade
  fins are raised onto the window head.
- **Statue** (review_r09 "undersized recessed statue tucked under the NW bay"; 2016_01 photo): moved about 8 m out
  onto the open plaza, along the NW doors bay's outward normal, to about (-78.2, 16.8).

### Interior

- The W3 glass top floors (`wing_W3`, `se_W3`) use a dimmer lamp material (`lamp_dim`, emission 0.8 instead of 3.0).
  This fixes review_r09's "W3 light grids glare through the ribbon glazing".

### Footprint (human-review item; unchanged on purpose)

The main asset keeps the user's r3-r8 west wing: the straight 45-degree west wall, the curved glass top floor bowing
4 m, and the widened NW face. The coordinator agreed (2026-12-09). The placement audit's IoU 0.722 and 8.86 m centroid
offset against Purdue GIS FID 399 therefore remain. This is a user decision, so it is recorded as a human-review item
and not changed silently. A **GIS-aligned variant** of the west wing was built separately for comparison and is
**not** sent for review: `variants/r11_gis_west_wall/` (its README has both footprints' IoU and offset, and how to
promote it).

### Checks

- Static: undef_check 0 problems; facade harness 0 conflicts on all 9 faces.
- Build log: `ARMS_INT release r11 b`; window check 0 slab or ceiling crossings (7 slab edges hidden behind
  floor-line transoms); `ARMS_SP_DONE 1804`; no `ARMS_INT_ERROR` or `ARMS_EXT_SOFT_ERROR`.
- Fresh open (`r11/fresh_open_r11.json`): scene, collection and root present; root at identity; no libraries; no
  external images; no objects without a material. World bounds x -93.808..89.695, y -42.32..21.632,
  z -0.10..22.911 m.
- Renders (one final_pass run, 1000 px, 24 samples, Cycles CPU): interior 16, plans 4, matched 17, sp_render views 13.
  Comparison sheets: `r11/comparisons/` (39). Run record: `r11/render_meta.json`.

### Uncertainties and open items

- Blade count and spacing of the sunshades, rear door module positions, and the statue spot are estimates from photos.
- The rear entrance's angled vestibule is not modelled.
- A thin vertical white post next to the SW entrance pier (visible in `matched/close_SW_wing_curve.png`) may be a
  stray. Check it next revision.
- The west wing footprint is the user's design, not GIS (see above).

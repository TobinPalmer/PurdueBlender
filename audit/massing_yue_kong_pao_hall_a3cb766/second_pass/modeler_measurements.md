# Yue-Kong Pao Hall: modeler measurements (massing_yue_kong_pao_hall_a3cb766)

Modeler: Opus conversation 84a9606f-6b7f-4dad-9dd0-395bbd8b1654. Evidence gathered by the research lead
(conversation ac0f522a-1295-4fe3-862f-57052d10ef7d); measurements below are my own analysis of it.
"Measured" = source + method given. Everything else is labelled **estimate**.

## 1. Frame

- Asset frame: campus-local metres, identity placement (manifest assets[1922]).
- GIS footprint: Purdue GIS FID 72 (`research/second_pass/buildings/<id>/sources/purdue_gis_fid72_raw.json`),
  lon/lat -> local with x = (lon + 86.9137) * 84810.6041654, y = (lat - 40.4274) * 111040.
- Building grid: rotated -1.968 deg from local X (method: `tools/lidar_massing.py`, least-squares fit of
  GIS edge directions). Grid frame (u, v): origin O = (14.0, -570.0) local,
  e_u = (cos t, sin t), e_v = (-sin t, cos t), t = -1.968 deg. local = O + u e_u + v e_v.
- GIS ring (Douglas-Peucker simplified, 54 vertices) is axis-aligned in (u, v); see `tools/lidar_massing.py` output
  `cache/.../scratch/lidar_massing.txt`.

## 2. Massing from LiDAR (measured)

**Superseded (invalid):** the face, height-band and equipment values in this section came from
`tools/lidar_massing.py`, which has a Douglas-Peucker bug. Use sections 6 and 7 instead.

Source: Indiana 2018 3DEP QL2 LiDAR (tiles in2018_29951880_12, in2018_30001880_12, flown 2018-04-20), cropped by
the lead to `cache/<id>/refs/helper_geo/pao_lidar_cropped.npz`. Method: `tools/lidar_profiles.py` and
`tools/lidar_massing.py` (max and median of first returns in 1 m cells, profiles along u and v, run-length face
detection). Heights are above grade 187.334 m NAVD88 (class-2 median 187.340 cross-check). Faces +-0.3 m.

| Volume | u range | v range | roof (m) | parapet top (m) |
|---|---|---|---|---|
| South wing (arc facade + slanted SW/SE walls) | GIS | GIS south edge to 24.8 | 10.7 | 12.5-12.6 |
| Box C | 62.0-85.0 | 7.0-24.8 | 13.5 | 14.0 |
| Main band | west face 3.8 (v<39.25) / -0.94; east face 87.7 (v<39) / 92.7 | 24.8-50.95 | 15.6 | 16.3 |
| W glass box | -0.94-3.8 | 28.8-39.25 | 14.7 | 15.0-15.1 |
| E glass box | 87.9-92.73 | 28.7-39.0 | 14.7 | 15.0-15.1 |
| Box A | 16.25-59.5 (+ bump 16.25-32 to v 40.4) | 24.8-37.3 | 21.0 | 21.3-21.4 |
| Fly tower | 59.5-86.1 | 24.8-37.5 | 23.5 | 24.4-24.6 |
| NW block | -0.93-8.69 | 50.95-61.37 | 10.7 | 12.4-12.5 |
| NE block W | 50.93-75.2 | 50.95-59.52 | 10.8 | 11.4-11.6 |
| NE block E | 75.3-92.69 | 50.95-63.98 | 10.7 | 11.4-11.6 |
| North low structure (outside GIS) | 8.7-48.5 | 50.95-59.6 | 4.9-5.2 | - |
| NE low structure (outside GIS) | ~67.5-75.3 | 59.5-66.0 | 5.0-5.1 | - |

Roof equipment (LiDAR maxima): AHU near local (49-53, -521.5..-525) to 19.1 m; units at (29,-522.5) 17.3,
(70,-526.5) 16.6, (105,-527) 16.7, (17,-522/-528) 16.4-16.5; box A units at x~54 (22.4) and 56-59 (21.5);
south wing (70,-558.5) 12.2; fly tower smoke hatches 23.8-23.9 at u 72-78, v 29-33; duct run u 56.5-62,
v 12-24 at 12-13.3 m.

## 3. South (plaza) facade (measured from photos, method stated)

Source: `refs/direct/rea_gallery1.jpg` (1380x900, from the plaza looking N; lead's index has provenance).
South edge of the GIS ring fits a circular arc (method: hand fit from the chord u 7.06-84.85 and a sagitta
of ~2.8 m at u ~45.9; residuals at the simplified-ring vertices u 19.1, 59.9, 71.8 are 0.01-0.04 m):
radius ~272 m, centre to the south, apex v ~6.07 at u ~45.9, ends v ~3.3. The facade is concave seen from
the plaza. The builder refits the arc by least squares on the raw GIS south-edge vertices.

- 7 tall glazed bays. GIS bumps (2.84 m wide x 1.8 m deep) at u 31.55-34.39 and 57.09-59.93 are the two
  projecting glass entrance vestibules under bays 1 and 7 (photo: rea_gallery1 crops). Bays therefore at
  u = 32.97 + 4.257 k (k = 0..6); centre bay 4 at u 45.74 (plaza axis).
- Bay: 2.9 m wide (equal to the vestibule width; pier ~1.35 m). Mullions: narrow-wide-narrow
  (~0.45 / 2.0 / 0.45 m), transom (door head) at ~2.3 m, then 6 rows of ~1.27 m, top ~10.1 m.
  Method: pixel ratios in the bay-4 zoom (`cache/.../scratch/rea_gallery1_bay_zoom.jpg`) against the 12.55 m
  LiDAR parapet. Frames light silver/white aluminium; glass blue reflective.
- Doors: double doors at the base of bay 3 (visible); vestibules (2.7-3.0 m tall, white frame, flat canopy,
  double doors) at bays 1 and 7; bases of bays 2, 4, 5, 6 storefront glazing (doors there **unverified**).
- Lettering: "YUE-KONG PAO HALL of VISUAL and PERFORMING ARTS", raised light-grey letters, caps ~0.45 m,
  centre ~11.2 m, spanning about bay 2 left edge to bay 6 right edge (~20 m), centred on bay 4 (estimate
  from pixel ratios; text end hidden by a tree).
- Brick: running bond; colour reads salmon/orange-red in rea_gallery1 and buff/tan in frp_cpa_vpac_01
  (different white balance) -> **colour unresolved** (asked lead). Faint horizontal accent courses about every
  1.2-1.4 m; thin light coping.
- West of bay 1: plain brick; a dark glazed ground-floor storefront with light soffit roughly u 18-28
  (estimate). East of bay 7: box C rises behind the south wall (step in roofline visible at bay 7);
  one ground-floor window group and one upper window near the east end (estimate).

## 4. Slanted SW wall (measured from photo)

Source: `refs/direct/frp_cpa_vpac_01.jpg` (FRP architects, SW corner looking NNE). Method: 1D projective map of the
wall's ground/top edges (vanishing point x ~ -629 px; wall length 24.68 m from GIS) ->
s(x) = (690 - x) / (0.023545 x + 14.81) m from the SW corner; heights from the 12.55 m parapet at each window.

- 3 windows, ~2.9-3.2 m wide (use 2.9 m, same module as the bays), centres s ~8.0, 12.5, 16.8 m from the SW
  corner (use 4.25 m pitch: 8.2 / 12.45 / 16.7), sill ~2.45 m, head ~9.75 m.
- Same narrow-wide-narrow mullions, 6 rows; white/light frames.

## 5. Other faces (partial; estimates until the lead answers REQUEST 1-2)

- W glass box: full-height curtain wall, ~1.15-1.3 m lites, ~13 rows, light frames; interior stair and a red
  feature wall visible through it.
- Main band west face north of the glass box: beige/cream panel cladding with small paired windows on three
  levels (frp_cpa_vpac_01, left edge).
- Box A / fly tower: cream panel cladding with vertical joints (frp) and light-grey horizontally ribbed panels
  with white coping (rea_gallery1 upper right); shaded side reads dark grey.
- North side and both low northern structures: **no photos yet** (REQUEST 2 Q9).

## 6. Values used by the r01 builder (supersedes earlier estimates above where they differ)

Builder: `modular/buildings/second_pass/build_massing_yue_kong_pao_hall_a3cb766_second_pass{,_part2,_part3}.py`
(frozen copies `*_r01.py`). Lead research: RESEARCH READY 1ac8bccb, ANSWER 1, ANSWER 2.

- **Frame:** unchanged (t = -1.968 deg, O = (14, -570)). The lead's -0.37 deg compared two non-collinear walls; not used.
  `cache/.../scratch/lidar_massing.txt` (section 1) is invalid (Douglas-Peucker bug in `lidar_massing.py`);
  the ring in (u, v) comes from `tools/gis_ring_uv.py` instead.
- **South arc:** least-squares circle fit of the raw GIS south-edge vertices (`tools/arc_fit.py`): centre
  (45.675, -267.390) local, R = 273.434 m, rms 1.7 mm. Supersedes the hand fit (R ~272) in section 3. The facade
  is built as chords between the GIS vertices (max 8 mm off the true arc); lettering follows the chords.
- **South wing north edge:** v = 24.4 (section 2 said 24.8). Reason: at 24.8 the south-wing parapet stood in
  front of the L3 step-wall windows and its slanted ends overlapped the main band coplanar. The south roof is
  an open parapet ring (arc, SE, SW sides only), no parapet against the L3 wall (estimate, consistent with P1).
- **Tall bays (measured, rea_gallery1 bay-4 zoom vs the 12.55 m LiDAR parapet):** 7 bays, centres
  u = 32.974 + 4.256 k, width 2.84 m, glazing z 0.15-10.20, 3 columns 0.42 | 2.0 | 0.42 m, door-head band
  2.29-2.60, then rows 2.60-3.67 + 5 x 1.306 m. Supersedes "6 rows of ~1.27 m" and the 2-column reading in
  section 3. Doors at bays 3 and 5 (k = 2, 4), vestibules at bays 1 and 7 (GIS bumps, 1.8 m deep; 3.05 m
  tall = estimate).
- **Side bays W1-W3 / E1-E3 (lead schedule, plan-calibrated):** W u 9.88-13.68, 15.27-19.07, 20.67-24.47;
  E u 67.40-70.99, 72.49-76.09, 77.49-81.09; two storeys (5.6 m), canopy line z 3.0, transom 4.85; entrance
  doors in W3 and E3; canopies (1.1 m projection, 4.0-4.2 m wide) on W1-W3 and E3. W3/E1 seen in photo P1;
  the others are the lead's plan positions (**estimate**).
- **SW slanted wall:** 3 windows per the lead schedule (centres 6.95 / 12.35 / 17.75 m from the north end
  of the wall, 3.10 m wide, z 1.50-9.35, spandrel band 5.25-5.73). Replaces my photo estimate in section 4
  (centres 8.2 / 12.45 / 16.7 from the SW corner); the lead's values come from plans plus the same photo.
- **SE slanted wall:** 3 blind brick niches (same positions), precast jambs, dark head band (lead schedule,
  photo P3; **estimate** of depth 0.18 m).
- **Lettering:** u 35.8-55.7, letters z 10.62-11.06 (pixel ratios in P1/P2; **estimate** grade). Default
  Blender font: the real typeface is not matched.
- **Control joints:** z 1.4 / 3.9 / 6.4 / 8.9 / 11.4 (vertical profile on P1; **estimate** grade).
- **Heights where I differ from the lead:** NW block parapet 12.45 (LiDAR, section 2) vs lead 11.35; box A
  parapet 21.4 (LiDAR) vs lead 21.75. The builder uses the LiDAR values.
- **Fly-tower smoke hatches (LiDAR, measured):** two at u 70.2-73.0 and 74.2-77.0, v 29.0-33.0, top ~23.9.
- **Glass towers:** row lines ZT = 0, 1.83, 3.66, 5.49, 7.11, 8.74, 10.36, 11.81, 13.27, 14.72 (aligned to
  floors; lead photos); 6 columns on the outer face, 3 on the returns; no glazing on the face against the main
  band. Stair inside = **estimate**.
- **North side, dock, canopy, kiln shed, screen wall:** lead plans + LiDAR outlines; all openings there are
  **estimates**. The dock reaches local y -506.3, outside the manifest bound -507.40 (LiDAR 5 m structure
  and the lead's plan put the C10 dock there).

## 7. LiDAR refinements folded into r01 before its first build (supersede section 6 where they differ)

The builder committed in 4c6d5fc6 was never built. These edits were made in the working builder, checked with a
dry run plus `tools/diag_lidar_diff.py`, and then copied over the `*_r01.py` files, so r01 is the first build and
includes them. Builder sha12: main 613ce207770b, part2 25d33d985aba, part3 5f174f54b129.

**Method.** `tools/lidar_grid.py` at 0.5 m (max and median first-return height above grade in each cell), read
along u and v profiles. Edge rule: taking the max in each cell pushes an apparent face 0.25-0.5 m outward, so the
face is placed inside the last mixed cell. Rooftop objects come from `tools/lidar_roof_objects.py` (see its
docstring: cells more than 0.5 m above the deck inside each roof polygon shrunk by 0.8 m; 4-connected clusters of
at least 2 cells). Check: `tools/diag_lidar_diff.py` (model top surface vs LiDAR in 1 m cells, OVER/UNDER flags as
in its docstring). Positions are +-0.3 m (registration plus cell size); heights +-0.15 m.

| Diag (cells with LiDAR or model > 2 m: 5254) | builder 4c6d5fc6 | r01 (folded) |
|---|---|---|
| \|model - LiDAR median\| < 0.3 m | 79.4 % | 82.9 % |
| < 0.5 m / < 1.0 m | 82.4 / 85.7 % | 85.6 / 87.5 % |
| OVER clusters (model mass LiDAR does not see) | 3 (south-roof duct, fake AHU, NW 6 x 5 m unit) | 0 |
| UNDER clusters (LiDAR mass the model lacks) | 3 | 3, all outside the footprint |

Diag output: `cache/<id>/scratch/diag_lidar_r01.txt` (4c6d5fc6) and `diag_lidar_r01_folded.txt`. The three
UNDER clusters (u -4..-1 / v 56-61, ~1 m; u -4..-2 / v 1-3; u 7-10 / v 2-4, 3-7 m) lie outside the building
outline; I read them as trees or shrubs (**estimate**, not checked against photos).

**Faces (grid frame u, v; measured by the edge rule):**
- Box A (21.0 / 21.4 m): north face v 37.45 (was 37.9); the bump at the west end runs to v 41.0, east face u 32.0.
- Fly tower (23.5 / 24.5 m): u 59.5-85.65, v 24.38-37.6 (was east 86.1, north 37.9).
- Box C (13.48 / 13.92 m): u 62.0-85.0, v 6.65-24.6 (south face was 7.0). The notch at v < 13.5, where the west
  face reads about 62.5, is not modelled.
- South wing: a raised deck at 11.72 m around box C (south and east sides); LiDAR medians 11.71-11.74, which
  matches the lead's "SE strip at 11.74 m". Its outline is the parapet inner ring east of u 62.0, minus box C.

**Rooftop objects (LiDAR clusters; tops are the cluster max height):**
- Main roof (deck 15.59): 7 units, 1-2.5 m across, tops 16.6-17.95 (u 8-37, v 44-50, plus one at u 53.6,
  v 45.1), 11 small vents (tops 16.43-16.74), and 3 steel stacks 0.3 m square to 19.05 m at u 36.25-37.75,
  v 47.85-48.75.
- Box A: 2 vents at u 38.0-39.5, v 31.0-33.5, tops 22.38 / 22.15 (the lead README says 2 small vents, top 22.38).
- NW roof (deck 10.7): 8 objects, tops 11.2-15.1 (u -0.3 to 8.0, v 51.6-59.0). NE roof: 5 units, tops 11.55-11.7.
- South roof: a hatch at u 46.5-47.5, v 14.5-15.5, top 11.55. White ducts (the lead README says "white
  rectangular HVAC ductwork"): one E-W duct at u 56.5-62.0, v 10.6-13.5, and one N-S duct at u 56.2-58.5,
  v 13.5-17.0, both z 11.3-12.2, on 8 posts; an air-handling unit at u 56.0-60.3, v 17.0-24.4, top 13.2. These
  replace the duct at u 57.8-60.2, v 12-24.4, z 12-13.4, which the diag flagged OVER.
- Removed: the 4c6d5fc6 roof-equipment boxes that the LiDAR does not show.

**Knock-on change:** the 7 L3 office windows on the step wall (v 24.4) moved from u 20 + 6k to u 18.5 + 6k
(18.5-54.5) so that they clear the AHU at u 56. They stay inside the lead's office segment (u about 16.2-59.6).
The window positions are an **estimate** (the lead gives the count, not the spacing).

**Seen in the LiDAR but not modelled (open):**
- A thin element about 4.4 m tall at v 61.5-62.5, u -0.5 to 5.5, north of the NW block, with returns 5.2 m
  below grade just north of it (v 62.5-64); possibly a stair or areaway wall. There is no north photo, so it is
  left out.
- Returns at about 1.2 m inside the NW roof at u 0.5-1.5, v 55-56.5 (possibly a skylight), and a small low patch
  on the main roof at u 2.0-2.5, v 45.5-46.0.
- SE corner wedge at u 88-89.1, v 24.4-27.5: the LiDAR reads about 12 m there (about 8 m at u 89-89.5), not the
  main band's 15.6 / 16.3; the main band's east parapet there is at u 87.5-88.0. To check against photo P3 in
  the matched renders before changing.

## 8. Side bays and vertical control joints (ortho + matched photos; supersede section 6 for W1-W3, E1-E3)

**Finding.** The six two-storey side bays sit on the same 4.256 m module as the seven tall bays, have the same
width (2.84 m), and are symmetric about bay 4 (u 45.742; the arc apex is u 45.675). The lead's plan-calibrated
schedule (README 4.1: W 9.88-24.47, E 67.40-81.09, bays 3.6-3.8 m wide) is 3-5 m off at W1/W2 and E2/E3, and
the builder no longer uses it. Its registration was about 2 m off: the "x = 36.5 sidewalk" it aligns W3 to is at
u about 24.5 (campus x about 38.5) in the ortho.

| Bay | centre u | u0-u1 | canopy | door |
|---|---|---|---|---|
| W1 | 15.950 | 14.530-17.370 | yes (ortho, P4) | lower part not seen; none modelled (lead: none) |
| W2 | 20.206 | 18.786-21.626 | yes (ortho, P4) | lower part not seen; none modelled (lead: none) |
| W3 | 24.462 | 23.042-25.882 | yes (ortho, P1) | single leaf (P1) |
| E1 | 67.022 | 65.602-68.442 | no (P1) | none (P1) |
| E2 | 71.278 | 69.858-72.698 | no (**estimate**: behind a tree in P1) | none (**estimate**) |
| E3 | 75.534 | 74.114-76.954 | yes (ortho) | lead schedule; W3 layout copied (**estimate**) |

**Evidence and method.**
1. Ortho `refs/sheets/indiana_2018_ortho_pao_1600.jpg`: scale 13.82 px/m from the vestibule roofs at bays 1
   and 7 (x about 587 and 940, 25.536 m apart). Check: the door pads at bays 3 and 5 read u 41.66 / 49.97 (module
   41.486 / 49.998). The canopy roofs (light rectangles) at x about 350 / 407.5 / 467.5 read u 15.82 / 19.98 /
   24.33 (W1-W3, within 0.25 m of the module); the east canopy at x about 1180 reads u 75.9 (E3). Canopy width
   about 3.26 m (opening + about 0.2 m each side).
2. P1 through the fitted m_p1 camera (camera_fit.json, rms 1.8 px): W3 reads u 23.84-26.64 at head height; the
   E1 jambs (x 1163 / 1190) read u 65.15-68.03. The lead's E1 (67.40-70.99) would project to x 1185-1217, which
   does not match. Both bays are near the image edges, where uncorrected barrel distortion pulls points toward
   the centre (W3 reads about 0.9 m east and E1 about 0.45 m west of the module), so P1 supports the module to
   about +-1 m, not better.
3. P4 `refs/sheets/P4_rueff_banner_1600.jpg`: a camera fitted to the 14 tall-bay top corners (pitch 0, camera
   height fixed, rms 0.72 px; scratch `p4_fit2.py`) puts the W bays at u 15.1-17.9 / 19.6-21.9 / 23.55-26.2. A
   1-D homography along the head line gives 13.3-16.6 / 18.6-21.1 / 23.0-25.9. Both agree with the module to
   about 1 m, and both rule out the lead's W1 at 9.88-13.68.
4. The pier between the SW corner (u 7.062) and W1 is then about 7.5 m wide, wider than a bay; photo
   pinola_snokeh_theater_2 shows a wide pier there (qualitative check only).

**Details** (P1 W3 and E1 crops through the m_p1 camera, P4 W1 crop; **estimate** grade, +-0.15 m):
- Head z about 5.1 (E1 5.1, W3 5.08; P4 gives about 5.3 with an assumed 1.6 m camera height). Was 5.6.
- Three columns 0.45 | 1.94 | 0.45 (W3 head 0.43 | 1.90 | 0.47; P4 W1 about 0.45 | 1.9 | 0.5). Was 0.80-0.85
  side columns.
- Transom band at z about 2.63 (seen on E1, which has no canopy; on W3 the canopy covers it). Upper rail at z
  about 3.71, which gives a short row (2.73-3.71) under a tall row (3.71-5.1). The lead's "upper ~0.75 m transom
  row" is not seen. Lower rail at z about 1.25 in the fixed panels.
- W3 door: one leaf, about 0.95 m wide with its frame, directly east of the west column; the rest of the centre
  column is a fixed panel with the 1.25 rail.
- W3 canopy: top z about 2.76-2.84, bottom about 2.51; modelled z 2.55-2.80, 1.1 m deep (depth is an
  **estimate**; the ortho shows about 1 m).

**Vertical control joints (new).** At u = 32.974 + 8.512 n (15.950, 24.462, 32.974, 41.486, 49.998, 58.510,
67.022, 75.534), over the centres of W1, W3, bays 1/3/5/7, E1 and E3. Seen in P4 at x 559.6 / 645 / 716.7 /
777.6 (over bays 1/3/5/7) and x 314 / 455 (over W1 / W3), and in P1 at x about 600 / 827.6 / 978.8 (bays 1/3/5),
1172 (u 67.02), 1240 (u 75.53) and 182 (W3). They run from the coping down to the opening heads. Modelled from
grade (over openings: from the head) to just under the coping, interrupted by openings. The lead's "3.5-4.3 m
vertical joint grid" is not seen; only the 8.512 m spacing is.

**Chord breaks** re-placed so that each side bay sits on one chord (chords up to 4.4 m, sagitta up to 9 mm): 7.062,
10.8, 14.3, 18.078, 22.334, 26.59, 28.9, 31.2, the tall-bay breaks 35.102-56.382 unchanged, 60.3, 62.584,
64.894, 69.15, 73.406, 77.184, 80.684, 84.849.

**Open:** E2 is not seen from the front; the lower parts of W1 and W2 are not seen (canopy and below hidden in
P4); the E3 door layout is copied from W3.

## 9. P4 brick coursing: joint module and side-bay heights (goes into r02)

**Method.** In P4 (`refs/sheets/P4_rueff_banner_1600.jpg`, 1170 x 565) the brick courses show as a periodic
luminance pattern. Between two adjacent horizontal control joints (each joint picked as a luminance minimum
with its own slope), I took the FFT of the luminance along a short strip that follows the joint slopes
(scratch `p4_courses.py x0 hw yA yB slopeA slopeB`) and read off the number of courses between the joints.
Vertical profiles for heads, rails and canopy: scratch `p4_vprof.py` / `p4_vprof2.py` (dark minima, bright maxima).

**Joint module.** 35.7-36.6 courses between adjacent horizontal joints at x 165 / 205 / 250 / 305 / 440, so 36
courses. At the US modular course of 67.7 mm (3 courses = 8 in) that is 2.438 m (8 ft) per joint band.
- Anchor: brick top under the coping at z 12.47 (LiDAR parapet 12.55 minus the coping). At x about 455 (over W3)
  the brick top is about 17.2 courses (1.16 m) above the upper joint, so the upper joint is at about 11.29-11.31.
- Joints therefore at z 11.29 / 8.85 / 6.41 / 3.97 / 1.54 (r01: 11.4 / 8.9 / 6.4 / 3.9 / 1.4, estimated from P1).
- Cross-check: the tall-bay tops sit about 17.2 courses below the upper joint, giving z 10.13 (modelled 10.20).

**Side-bay heights**, measured against the nearest joint with the local course period as the scale (this does
not depend on the camera fit):
- W1 (x 283-305; course period 3.50 px, so 51.7 px/m; 6.41 joint at y 277 at x 305): head z 5.27-5.30, upper
  rail 3.93, canopy top 2.96.
- E1 (x 829-836; joints at y 324 / 377 / 431, so 21.9 px/m): head z about 5.17.
- P1 gave E1 5.1 and W3 5.08 (section 8). At E1, P1 resolves only about 15 px/m (+-0.3 m), and W3 sits at the
  left edge of P1, where uncorrected barrel distortion biases it low by about 0.17 m (**estimate**).

**r02 change.** All side-bay elements move up 0.15 m: head 5.10 -> 5.25, transom band 2.63 -> 2.78, canopy
2.55-2.80 -> 2.70-2.95, door leaf top 2.53 -> 2.68. The upper rail moves 3.71 -> 3.90 (measured 3.93). The lower
rail stays at 1.25. Joints move to the 8 ft module above. Not measured, carried over from W1/E1: W2, W3, E2 and E3
heights (**estimate**).

**Camera check** (fitted m_p4 camera: camera_fit.json, rms 1.78 px on 20 points: 14 tall-bay top corners, the
brick top at W3 and over bay 1, and 4 joint crossings over W1 / W3). Model minus picked, in px, for the new
heights: W1 head (+4.7, +5.6) / (+1.8, +6.4), E1 head (+2.3, +3.9), W1 upper rail (+4.7, +10.1), canopy top
(+0.6, +11.1), E1 joints +4 to +5. The lower W1 features project 6-11 px low (0.1-0.2 m at 51.7 px/m), but the
coursing measurement above is local and does not depend on the camera. I read this residual as a camera-model
limit (banner aspect stretch or lens distortion, neither modelled), not a geometry error; it is not proven.
Heading and shift_x trade off in this fit (hdg 97.5 / sx -0.705 fits about as well).

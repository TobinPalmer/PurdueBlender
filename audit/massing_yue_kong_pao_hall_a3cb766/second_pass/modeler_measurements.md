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

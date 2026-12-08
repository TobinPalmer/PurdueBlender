# PGSC modeler notes (Opus modeler, conversation 7e5fb402-7a31-4153-a328-aa02751863af)

Working notes so a restart can pick up. Measurements below are **estimates** unless a source and
method are given. The research dossier (`research/second_pass/buildings/<id>/README.md`, lead-owned)
is the authority for dimensions; these notes record where my image checks agree or disagree with it.

## Frames

- Facade frame: `u_SE = 0.6455x - 0.7638y`, `v_NE = 0.7638x + 0.6455y`; inverse
  `x = 0.6455u + 0.7638v`, `y = -0.7638u + 0.6455v` (local metres, GIS FID 526).
- FID 526 vertices (u, v): v0 (8.385, 13.384); v1 (20.443, 3.154); v2 (6.767, -12.972);
  v3 (-4.618, -12.986); v4 (-4.611, -11.798); v5 (-10.300, -11.766); v6 (-10.274, -6.788);
  v7 (-10.182, 8.986); v8 (4.622, 8.854).
- Manifest bounds x[-17.118, 15.634], y[-14.799, 13.577], z[0, 3.65] (first pass). P1's NW face
  cannot move NW of about u -10.5 without leaving the bounds.

## SW arcade layout used from r01 (all estimates; method below)

| Element | u (m) | Source / method |
| --- | --- | --- |
| Pier 1 | -10.30 .. -9.386 | NW face = FID v5 line; width 0.914 |
| Pier 2 = step wall | -2.39 .. -1.476 | REF-01 soldier counts + camera solve, fitted to the GIS span; REF-02 |
| Pier 3 | 5.856 .. 6.77 | SE face at FID v2 |
| Lobby corner brick column | -7.50 .. -7.13 | REF-01 camera solve |
| Graphics grid (2x4) | -7.13 .. -4.37 | rest of the storefront; solve puts its right edge at -4.32..-4.42 |
| Paired doors / sidelight | -4.37 .. -2.81 / -2.81 .. -2.39 | widths 1.56 / 0.42 from RESEARCH ANSWER 2 Q2 |
| Bay 2 windows | -0.69 .. -0.08 and 4.21 .. 4.82 | 9 soldiers wide; positions from the solve |
| Fascia sign | -9.40 .. -4.11 | starts at Pier 1's SE face, 5.29 m long (solve) |

Method (REF-01 = `refs/lead_geo/wp_photos/PGSC-Main-Photo.jpg`, native 1920x1080):

- Fascia soldier courses counted by FFT along the band (scale-free): P1 NW -> P2 NW 120.8
  soldiers (8.06-8.18 m), P2 NW -> P3 NW 126.8 (8.46-8.58 m). Bay ratio about 0.95-0.97.
- Course periods (FFT of row means, `cache/scripts/course_period.py`): P1 front 3.16 px/course,
  P2 front 4.16-4.20, P3 NW face 6.13. The band height h(x) extrapolates to zero near x -341,
  which is the facade vanishing point (perspective check, independent of the camera solve).
- Camera solve (`cache/scripts/cam_solve2.py`, level camera, principal point free, 23
  observations: fascia lines, pier edges, course-scale depth, soldier scale at P2). With f free it
  drifts to an implausible f 350-450 px (f/distance degeneracy), so f was fixed at 700/900/1100/1300
  px (cost 23.9/28.5/34.1/44.9). Results relative to P2 NW: P1 NW -8.37..-8.01, W 0.93..0.86,
  brick column -5.46..-4.84, graphics right edge -2.01..-2.22, W1 left 1.83..1.66, W2 right
  7.59..7.31, P3 NW at the wall 8.66..8.37, sign -7.44..-1.80. Facade vanishing point -292..-351,
  in line with the course-period check above.
- Pier width: P2's front face is 55 px at the 4.14 px soldier pitch = 0.90 m; 4.5 stretchers can
  be counted on it (0.914 m). The dossier's 0.813 m does not fit.
- Windows: both openings are about 18 courses tall (sill 12C, head 30C confirmed) and about 9
  soldiers wide (0.61 m, as in the dossier).
- Graphics grid: its panels read about 2:1 wide in REF-01 despite foreshortening, so the 2-column
  grid is about 2.7-2.9 m wide, not 1.85 m.
- REF-02 (`pgsc_2025_08.jpg`, 900x523): the step return wall runs straight into Pier 2's NW face;
  there is no facade-parallel wall between them.

Fit: the photo span P1 NW -> P3 SE is about 17.6 m, GIS v5 -> v2 is 17.07 m. The layout keeps the GIS
ends and compresses the photo positions by 3-4 % (scale factor from the solve's P1 -> P2 to the
layout's 7.91 m). The photo span was not used because P3 would then stand about 0.5-0.8 m SE of v2.

Deviation from GIS: FID edge v4-v3 puts the step at u -4.61. The photo evidence puts it at about
-2.4 (Pier 2). The lead's RESEARCH UPDATE 5346f823 reaches the same conclusion independently
(cross-ratio: P2 NW at -2.66 with a 0.813 m pier, W1 -0.71..-0.10, W2 4.00..4.61; OSM step at
46.5 % of the span). The remaining 0.27 m difference in P2 and 0.21 m in W2 comes from the
vanishing point: the lead used x -646.8, my course-period and solve checks give -292..-351.

RESEARCH ANSWER 3 (lead commit ceba6992, REF-14) re-checked the three open points independently:
pier width 0.914 m (9 headers / 4.5 stretchers on Piers 1 and 2), graphics grid 2.76 m with the
corner column at -7.50..-7.13, and the vanishing point at x -347.6 px (four-station course-period
fit; the earlier -646.8 was a 5 px read error), which puts Pier 2 at -2.39..-1.476. The dossier now
carries these values. The lead also reads the Bay 2 wall on Pier 2's SE side as recessed 2.5
stretchers (0.51 m); the model has 0.575 m (pier face VF -13.555, Bay 2 wall on the GIS line
-12.98). The 6.5 cm difference is inside the estimate tolerance and is kept for r01.

## Builder constants (second-pass builder)

- Pier face plane VF -13.555 (inside the manifest bounds; dossier outer pier line -13.60..-13.78).
- Course C = 0.2032/3 m; soffit 39C; band 3+6+1+6+3 courses (REF-13); brick top 58C; coping 4.0585 m.
- Storefront rails 0.10/0.725/1.385/2.045 m; window graphic word sizes re-estimated for 1.38 m panels.
- Downlights at u -8.2/-5.8/-3.4 (v -12.49); camera beside Pier 1 at u -9.25.
- Band underside: dark brown painted steel, not brick. Evidence: `evidence/ref02_band_underside_4x.jpg`
  (REF-02 native x 70-270, y 90-190): the strip below the lower soldier course is uniform dark brown
  (mean sRGB 45/31/31) with no mortar joints, while the soldiers above show white joints.
- Two precast concrete benches in front of the storefront, u -7.60..-6.60 and -5.65..-4.65, 1.0 x
  0.45 m, seat top 0.55 m on a recessed 0.20 m base, back 0.19 m off the glass (estimate). Evidence:
  `evidence/ref01_benches_3x.jpg` (REF-01 native x 930-1200, y 520-700): seats at x 957-996 and
  1035-1077, mapped on the storefront ruler (corner column 967-982 = u -7.50..-7.13) plus a 0.2-0.3 m
  parallax correction; REF-02 shows the same two benches.
- Bay 2 site furniture (evidence `evidence/ref01_bay2_bench_planters_2x.jpg`, REF-01 native x
  1250-1910, y 540-720, 2x): long bench u 1.03..3.26, v -13.86..-13.41, seat slab z 0.13-0.46 on
  legs u 1.22-1.64 / 2.65-3.07 set 0.06 m in; two bowl planters (profile r 0.32 at the ground to
  0.445 from z 0.18, rim 0.535, soil 0.47) centred on W1/W2 at v -13.66. Method: f 900 solve,
  camera height refit to six wall-base readings (zc 1.124 vs 0.988, residuals within 1.4 px), base
  contacts corrected by the local wall-base residual (cache `scripts/site_backproject2.py`). All
  values estimates. Planter faces are welded and smooth-shaded with edges over 30 deg kept sharp
  (bmesh, because Mesh.set_sharp_from_angle does not exist in Blender 5.2.3; express probe
  `pgsc_smooth_probe.py`: 640 welded verts, 240 sharp edges at the rim and soil, radial body normals).

## Decisions (unchanged unless noted in change_log.md)

- Walkway NE end closed with brick at the garage edge (simplification).
- No scene lights or cameras saved in the asset; AssetRoot at identity parents everything.
- Flush copings on hidden walls; corner member modelled as brick (research answer 2, Q2).
- Piers 4-6 (20.3-21.4 m SE, outside the bounds) omitted.
- Interior floor plate follows the enclosure (U_C, U_STEP); other first-pass interior objects kept.

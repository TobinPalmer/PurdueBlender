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
- Manifest bounds x[-17.118, 15.634], y[-14.799, 13.577], z[0, 3.65] (first pass).

## Builder constants (second-pass builder)

- Pier face plane VF -13.555 (kept inside manifest bounds; dossier outer pier line -13.60..-13.78).
- PIER_W 0.813; P1 at U_NW -10.30, P2 at U_STEP -4.61, P3 at U_SE - PIER_W (6.77 - 0.813).
- Course C = 0.2032/3 m; soffit 39C; band 3+6+1+6+3 courses (REF-13); brick top 58C; coping 4.0585 m.
- Windows WIN_U (-2.657, -2.047) and (3.902, 4.512); sill/head 12C..30C. These equal the dossier
  positions (W1 left jamb 1.14 m SE of P2's SE face; W2 centre about 1.75 m NW of P3).

## REF-01 photogrammetry (native 1920x1080 `refs/lead_geo/wp_photos/PGSC-Main-Photo.jpg`)

Method: ruler crops (`cache/scripts/ruler_crop.py`) at native resolution; pier height 39C = 2.6416 m
between pier base and band bottom gives a per-pier vertical scale (px per m).

| Pier | native x | base y | band-bottom y | scale |
| --- | --- | --- | --- | --- |
| P1 | about 809-859 (front 809-841, SE face 841-859) | 667 | 539 | 48.5 px/m |
| P2 | front about 1171-1227, SE face 1227-1240 | 683.75 | 512.5 | 64.8 px/m |
| right-edge pier (P3?) | about 1901 | 708 | 465 | 92 px/m |

- Scale is close to linear in x: s(x) = 48.5 + 0.0406(x - 834); facade vanishing point near native x -361.
- Implied camera (estimate): about u 3.8, v -27.9, looking about 35 deg NW of the facade normal.
  The lead's solved REF-01 camera (u about -6.2, v -29.0, about 6 deg off normal, rmse 20.4 px) does not
  fit these scales (it predicts W1 larger than W2; in the photo W2 is larger).
- Under my camera: W1 spans about u -0.49..0.10 and W2 about u 4.62..5.20 (both about 0.59 m wide,
  consistent with equal 0.61 m windows); P1 NW face to right-edge pier NW face about 16.48 m
  (model P1 to P3 16.26 m).
- Conflict: P1 NW face to P2 NW face measures about 8.07 m, the model has 5.69 m (P2 at the GIS step
  u -4.61). With P2 at -4.61 no camera can produce the photo. Possible causes: the right-edge pier is
  not P3, the GIS step position is off, or my reading of P2 is wrong. Unresolved; geometry unchanged.

## Decisions (unchanged unless noted in change_log.md)

- Walkway NE end closed at the jamb line with brick (simplification).
- No scene lights or cameras saved in the asset; AssetRoot at identity parents everything.
- Flush copings on hidden walls; corner member modelled as brick (research answer 2, Q2).
- Piers 4-6 (20.3-21.4 m SE, outside the bounds) omitted.

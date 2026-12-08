# Breezeway columns: back-projection notes (r02 late edit, ESTIMATE)

Status: **estimate**, pending RESEARCH REQUEST 9 to the research lead. These notes give the numbers and the method
behind the r02 column layout so a reviewer can check them. Photos stay in the local cache (copyright), so only the
reference ids and pixel coordinates are recorded here. Model frame: x east, y north, z up, metres (asset local frame).

## Inputs

- PURDUE_EVENTS_EAST (1200 x 801 px). Camera solved by review_r01 (cache `review_r01/cam_events_final.json`):
  C = (40.03, -19.26, -0.48), yaw 160.2 deg, pitch 31.3 deg, roll -1.9 deg, f = 528.5 px, RMS 4.4 px.
  Convention: F = (cos p cos y, cos p sin y, sin p), R0 = (sin y, -cos y, 0), roll applied about F.
- BOT2022_EXB F3 plan crop (research `refs/exhibit_b_tower_crop.png`), raster fit about +/-0.3 m.
- PURDUE_ALUMNUS_2019 breezeway photo (size of the columns compared with a person).
- Canopy V-notch centres already in the ground builder: y -16.85, -10.74, -4.63, 1.46 (E and W edges).

## Method

For each column visible in PURDUE_EVENTS_EAST I read the image column u of its centre line and, where visible, the
row v of its top. I cast the camera ray through (u, v) and intersected it with the candidate column lines
x = 14.1 / 14.15 / 17.05 (y depends only weakly on x along these rays, which run nearly east-west). Script: cache
`q_colray.py` (scratch, not committed). The feet are hidden by shrubs, so ground-plane (z = 0) intersection was
tried and rejected (it gave x 27-31, outside the building).

## Results (photo column -> y on the ray)

| Photo column | u, v_top (px) | y on the ray | Nearest plan row |
| --- | --- | --- | --- |
| P1 (front, large) | 470, 613 | -16.5 ... -16.9 | -16.85 |
| P5 | 603, top hidden (foot ray) | -10.3 ... -11.3 | -10.74 |
| P6 | 712, 622 | -4.2 (x 14.15) | -4.63 |
| P9 (in front of the E lobby wall) | 810, 625 | +1.9 (x 14.15), -0.5 (x 17.05) | lobby zone, open |

Deeper columns P2 (451, 635.5), P3 (529.5, 649.5), P4 (556, 642), P7 (732, 641) and P8 (679.5, 652) fit the inner
lines (x about 5.9 and -2.3) on the same rows; I did not solve them one by one.

- Check of the earlier layout: columns at (17.05, -19.90 / -13.83 / -7.74) project 75-80 px from the nearest photo
  column. The camera RMS is 4.4 px, so that layout does not fit this photo.
- Camera bias: photo-derived y lands about +0.4 m north of the plan positions. review_r01 finding 8 saw about 0.3 m.
- Size: PURDUE_ALUMNUS_2019 shows square columns about 0.85-1.1 m wide (judged against a person; column about
  3.6 m tall with 3 panel joints). The EVENTS widths agree. Model: 0.86 m square.
- Depth (x) is the weak part: from the column tops at z 3.60 the front columns would sit at x about 15-15.8; with an
  inner soffit at about 3.75-3.9 they would sit at x about 14.1. The model uses the plan line x 14.10.
- Plan: the F3 plan shows interior column lines at about x -2.5, 5.85 (paired squares) and 14.1, with columns between
  the window pairs, in line with the canopy V-notches.
- Fascia check: fascia-bottom points on the same photo back-project to x 18.4-19.6 at z 3.6 (consistent with the
  LiDAR canopy edge), so the camera is sound at the canopy line.

## r02 layout (ground builder, "r02 late edit")

- Breezeway: x -2.30 / 5.90 / 14.10 by y -16.85 / -10.74 / -4.63, 0.86 m square, joint rings at 0.90 / 1.80 / 2.70.
- Lobby zone: x -5.25 / 17.05 by y -1.66 / 4.45 (from the research README, unchanged position, now 0.86 m).
- Removed: the r02 first-draft columns under the pairs, y -19.90 / -13.83 / -7.74 by x -5.25 / -2.30 / 14.15 / 17.05.

## Conflicts and open points

- The research README lists the columns under the pairs (y -19.90 / -13.83 / -7.74; x -5.25 / -2.35 / 14.20 / 17.05).
  The research tick image `refs/req7_events_ground_calibrated.jpg` shows the large front column on the -16.9 tick,
  which agrees with this note, not with the README list. RESEARCH REQUEST 9 asks the research lead to resolve it.
- Lobby zone: (17.05, -1.66) projects 10-15 px left of P9. Nothing stands at (17.05, 4.45) in the photo (plain lobby
  wall at u 888-911). P9 fits (14.1, +1.46) best, which would need the E lobby wall west of 13.6. The lobby S wall
  (y -4.59, x -4.30..15.80) would cover u 594-734, v 620-714, but the photo shows sunlit foliage at u 612-642 and a
  white truck at u 640-680 there. Lobby wall and lobby column positions are therefore open (RESEARCH REQUEST 9).
- Geometry check only: the dry-run mesh drawn over the photo with the same camera (`tools/dry_match.py`, cache
  `preview_r02/mB_events_overlay.jpg`) lines up with P1, P6 and roughly P5. That overlay is not review evidence.

## RESEARCH ANSWER 9 (research commit 197de67e)

- RA9 (research lead; its overlays are in the cache `refs/req9_*`: PURDUE_EVENTS_EAST, PURDUE_ALUMNUS_2019,
  FLICKR_4062109632 NW, the BOT2022_EXB F03 and G plan grids) gives twelve freestanding 0.86 m columns at
  x -2.45 / 5.88 / 14.21 by y -16.85 / -10.74 / -4.63 / +1.46, and no columns at x -5.25 / 17.05.
- My three rows agree with RA9 within 0.15 m in x. RA9 has a column at (14.21, +1.46), where my fit above put P9
  (14.1, +1.46).
- RA9 puts the E lobby wall at x 13.30 (west of 13.6, as P9 needed) and the lobby wing S wall at y -2.45 for
  x 9.80..13.30 only. The breezeway stays open north to y 6.87 for x < 9.80. That is consistent with the foliage and
  the truck I saw at u 612-680, where the old lobby S wall would have stood.
- The ground builder follows RA9 from 03:09Z (12-08), before the r02 Blender run. The column and lobby positions are
  now research values, not my estimate. The lobby wing W wall at x 9.80 is still an estimate (no photo).

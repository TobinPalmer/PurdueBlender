# Modeler measurements, part 2: Yue-Kong Pao Hall (`massing_yue_kong_pao_hall_a3cb766`)

This file continues `modeler_measurements.md` (sections 1-9) and uses the same grid frame:
u = 0.99941 dx - 0.03434 dy, v = 0.03434 dx + 0.99941 dy, with dx = x - 14 and dy = y + 570 (campus metres).
A uv heading equals the world heading minus 1.968 deg. Heights are metres above grade (LiDAR ground 187.48).
Scripts are in `tools/ptf_sw/` (see its README).

## 10. SW wall, measured in PTF p01

Source: `PTF_p01_cover_west_twilight.jpg`, 1600 x 833 (the brochure cover in the lead's sources; cache copy in
`cache/<id>/refs/sheets/`). The SW wall is the slanted brick wall from the SW corner (7.062, 3.300) to
(2.784, 27.618), direction (-0.1732, 0.9849). Its GIS length is 24.69 m: the south-wing edge (21.42 m) plus
MAIN edge 11, from (3.350, 24.4) to (2.784, 27.618) (3.27 m), on the same line.

Method: everything in the wall plane is read through a 1-D projective map fitted to brick features. The result
does not depend on a full camera fit, so the pixel-aspect question in section 11 does not affect it.

### 10.1 Projective map of the wall plane
- Control joints (luminance minima, `joint_prof.py`) lie at y 212 / 326 / 440 / 552 / 666 at x ~ 1235, and
  at y 292 / 385 / 479 / 572 / 665 at x ~ 715. Their spacing is 114 px and 93 px.
- The joints are 36 brick courses apart (coursing FFT, `brick_fft3.py`). That is 2.44 m on the 8-inch
  modular course, so the vertical scale is 46.56 px/m at x 1235 and 38.2 px/m at x 715.
- The vertical scale is linear in (x + 1674). So the wall's vanishing point is at x = -1674. A separate check
  with `ptf_vp.py` on the coursing found -1680.
- The lowest joint (z 1.54) sits at y 665-666 at both x. The horizon is at y ~ 662, and the camera is about
  1.6 m above grade (estimate).
- Vertical map: y = 662 - (z - 1.625) * 46.56 * (x + 1674) / 2909.
- Along-wall map: s(x) = (1341 - x) / (c (x + 1674)), where s is metres from the SW corner (image x 1341).
  c = 0.01266 (range 0.01259-0.01274). It comes from the running-bond head-joint period (`vjoint_prof.py`,
  `sw_h1d.py`): 6.97-7.37 px near the corner and 4.76-5.00 px at the north pier, with a 203 mm modular
  brick.
- Check: the brick ends at x 622, against the stair tower. That gives s = 24.7 m, against 24.69 m in GIS. A
  Norman brick (305 mm) would give 37.7 m, so the brick is modular.

### 10.2 Windows
- Frame and mullion peaks, at image x (`frame_peaks.py`):
  - A: 1037.5 / 1051.5 / 1117.5 / 1132.5
  - B: 909.5 / 922.5 / 983.5 / 996.5
  - C: 795 / 806.5 / 860.5 / 873.5
- Through s(x), these give:
  - window centres at s = 7.34 / 11.67 / 15.95 m (+-0.1) from the SW corner
  - width 3.06 m; mullions at +-1.04 m from each centre, so the lites are about 0.47 | 2.07 | 0.47
  - piers 1.27 m; end piers 5.81 m (SW) and 7.21 m (north)
- Heights through the vertical map (`rail_prof.py`): glass z 3.03-10.10 (the profiles give a top at 10.07
  and a bottom at 3.07-3.09). Transoms are at z 4.01 / 5.29 / 6.45 / 7.68 / 8.875. A weaker peak at z 3.83
  is read as an element behind the glass and is not modelled.
- The wall is plain brick around the windows: no stone sill and no spandrel panel. The five horizontal
  control joints (z 1.54 / 3.97 / 6.41 / 8.85 / 11.29) cross the wall at the same heights as on the south
  facade (P4, section 9). The vertical-joint profiles found no consistent vertical joints.

### 10.3 Earlier values
- The lead's schedule (centres 6.95 / 12.35 / 17.75, sill 1.50, head 9.35, spandrel) leaves +-12 px
  residuals in the 1-D map, so it is rejected.
- The section 4 values in part 1 (8.2 / 12.45 / 16.7) are superseded.

### 10.4 Simplification and uncertainty
- At the north end of the wall, the main-band face above the brick looks set back in the photo. The model
  keeps MAIN edge 11 in the wall plane (brick to 12.47, coping to 12.55).
- Window centres are +-0.1 m: the c range moves the far window by about 0.1 m. Heights are +-0.05 m, from
  joint picks of +-1 px.

### 10.5 Matched camera m_ptf01 (square pixels)
- Fitted by `cam_fit.py` to 26 points on the wall plane, with rms 0.77 px (`camera_fit/camera_fit.json`):
  - camera x -20.995, y -612.512, z 1.604
  - heading 32.390, pitch 0, roll 0
  - lens 66.273 mm (36 mm sensor width)
  - shift sx 0, sy 0.154
- This camera is right for the wall plane only (section 11).

## 11. West stair tower check and the PTF p01 pixel aspect

### 11.1 Question
With the square-pixel m_ptf01 camera, the model's west stair tower and box A do not line up with the photo:
- the tower's SW top is predicted at (479, 163), but the photo shows it at (517, 147)
- box A is about 120 px off
Either those volumes are misplaced, or the camera is wrong.

### 11.2 Position evidence: the tower and box A are where the model has them
- **GIS ring** (`purdue_gis_fid72_raw.json` in the lead's sources, `tools/gis_ring_uv.py`, tolerance
  0.05 m). Vertices near the tower: (8.690, 61.362), (-0.929, 61.367), (-0.936, 28.803),
  (4.166, 28.798), (4.167, 27.444), (3.433, 27.444), (3.384, 27.723), (2.784, 27.618), (7.062, 3.305).
  The tower's west face lies on the u = -0.93 line shared with the main band and the NW block. Its south
  face is at v = 28.80.
- **LiDAR v-profiles** (1 m cells, `pao_lidar_cropped.npz`):
  - at u -0.5 and 1.0: ground for v 22-28, tower roof 14.6-14.9 for v 28-39, then 16.2 (main band)
  - at u 2.5: SW-wall parapet 11.7-12.5 for v 24-28
  - at u 3.5: main band 16.2-16.3 at v 24-26
  - at u 17-30: box A 21.2 at v 24, deck 20.8-21.0 to v 39-40, then 15.4
- **LiDAR u-profiles** (0.5 m bins, 90th percentile, `lidar_uprof_boxA.py`). For v 24.5-41, the height
  jumps from 15.4-16.3 to 21.0-21.2 between the bins [15.5, 16.0) and [16.0, 16.5). So box A's west face
  is at u 15.95-16.45; the model has 16.25.
- **Plan p12** (`calibrated_xy_p12.jpg`). Measured from the main band's south step wall, the stair's south
  face is at v ~ 28.0-28.1, within about 0.8 m of GIS. The plan's absolute grid registration is off by
  about 0.85 m in y and 1-2 % in scale, so only relative distances are used.
- **Decision:** GIS, LiDAR and the plan agree. The tower (u -0.936..4.166, v 28.8..39.25, top 15.0) and
  box A (SW corner (16.25, 24.38), top 21.4) are not moved.

### 11.3 The photo is horizontally squeezed
- A single plane cannot separate the horizontal pixel scale from the viewing angle (degenerate). Features
  off the plane can. Fits use a horizontal factor a, with x_photo = cx + a (x_model - cx).
- **Box A siding vanishing points** (`ptf_vp.py`, horizon y 662). These need no positions, only that
  box A's faces run along u and v:
  - south face (x 925-990): u-lines vanish at x 1690 (half-score range 1650-1730)
  - west face (x 720-845): v-lines vanish at x -900 (range -1030..-780)
- **Three vanishing points** (u 1690, v -900, wall -1680) with square pixels give:
  - camera heading 52.8 deg (uv)
  - horizontal focal length 1247 px
  - principal point x 744
- The wall's 1-D map then puts the camera about 40 m from the wall line, almost square to the SW corner.
  The wall's vertical scale (46.56 px/m at a depth of about 37.5 m) gives a vertical focal length of
  about 1745 px. **So a ~ 1247 / 1745 = 0.715.** This is a hand calculation (estimate).
- **LM fits** (`ptf_aspect_fit3.py`; free: x, y, z, heading, lens, sy; pitch = roll = 0). The checks are
  held out: box A's SW top at (858, 62) and the main band's SW top at (693, 118).

| fitted to | a | sx | wall rms px | west-face residuals px | checks px (box A; main SW) | camera x, y, z / heading / lens |
|---|---|---|---|---|---|---|
| wall only, a = 1 (current m_ptf01) | 1 | 0 | 0.77 | up to 37 | about 120; - | -20.99, -612.51, 1.60 / 32.39 / 66.27 |
| wall + vanishing points | 0.717 | 0.0171 | 0.77 | 5-13 (held out) | +24,-13; +5,-15 | -17.66, -573.75, 1.60 / 55.45 / 38.90 |
| wall + 5 west-face points | 0.757 | 0 | 1.32 | <= 6 | +59,-32; +3,-14 | -20.73, -581.36, 1.24 / 51.43 / 45.15 |
| wall + west face + vanishing points | 0.737 | -0.0407 | 1.52 | <= 5 | +36,+1; +3,-13 | -14.88, -574.01, 1.25 / 57.42 / 36.84 |
| same, a forced to 1 | 1 | -0.3405 | 19.63 | up to 64 | +162,+57; -4,+20 | (rejected) |

- The west-face points are on the GIS plane u = -0.93:
  - tower NW top (-0.936, 39.25, 15.0) at (340, 210)
  - tower SW top (-0.936, 28.8, 15.0) at (517, 147)
  - main band NW top (-0.932, 50.95, 16.3) at (195, 228)
  - NW block SW top (-0.93, 50.75, 12.45) at (195, 345)
  - NW block NW top (-0.93, 61.37, 12.45) at (90, 370)
- **Result:** a = 1 is rejected. With a free, every point set fits the wall, the west face and both
  vanishing points with a = 0.72-0.76.
- A round sign at (1281-1337, 557-628) is 56 x 73 px, a ratio of 0.77. It agrees with this but is weak
  evidence, because the sign's orientation is unknown.
- **Unresolved:** box A's SW corner still comes out 24-59 px right of the photo in every fit with a free.
  That is about 1-2.5 m at its depth, while the LiDAR puts the west face within +-0.25 m of the model. So I
  read it as a camera-model residual (possibly lens distortion; untested), not as a box A error.
- **Fixed-a scan** (`ptf_sw/ptf_a_scan.py`, same points, a held fixed, everything else refitted):

| a | 0.700 | 0.737 | 0.760 | 0.780 | 0.800 | 0.822 | 0.850 |
|---|---|---|---|---|---|---|---|
| cost (px^2) | 488 | 159 | 316 | 746 | 1466 | 2592 | 4507 |
| wall rms px | 1.95 | 1.51 | 2.39 | 3.59 | 4.98 | 6.58 | 8.68 |
| worst west-face px | 13 | 5 | 6 | 13 | 19 | 25 | 32 |
| box A check x px | +11 | +36 | +52 | +64 | +76 | +88 | +102 |

  The minimum is at a = 0.737. Box A on its own favours a lower a (0.70 or less), so the true value is
  probably somewhere in 0.70-0.76.
- **The PDF itself shows the photo wider than its pixels** (`ptf_sw/pdf_p1_rect.py`). The embedded image is
  1633 x 851 px (`refs/helper_arch/native/p01_img0_1633x851.jpeg`; the cover jpg is that image resized to
  1600 x 833). On the 1500 x 1125 page render (`PurdueTheatreFacilities_p1.png`) it fills x 137-1362,
  y 325-849, i.e. 1226 x 525 px. That is aspect 2.335 against 1.919 for the pixels, which means a = 0.822.
  The scan rules out 0.822 (wall rms 6.6 px, west face up to 25 px), so the page layout is not the true
  aspect either. It only confirms, independently of the fit, that the embedded pixels are not shown at their
  own aspect.

### 11.4 Matched view m_ptf01 (done 2026-12-07 21:25 EST, before the r02 matched step)
- Adopted the joint fit (wall + west face + vanishing points). Exact parameters (`ptf_aspect_fit3.py` PARAMS):
  camera (-14.880, -574.013, 1.252), heading 57.423, pitch = roll = 0, lens 36.840, sx -0.0407, sy 0.16286,
  a 0.73744. Stored as camera_fit.json record `m_ptf01_aspect` by `ptf_sw/ptf_aspect_record.py` (the record
  also lists every residual, the vanishing points and the two held-out checks). The old `m_ptf01` record
  (wall only, a = 1) is kept as history.
- `camera_fit/PTF_p01_unsqueezed.jpg`: the photo resized (PIL LANCZOS, q92) to round(1600 / 0.73744) x 833 =
  **2170 x 833** (2171 in the earlier plan came from the rounded a = 0.737).
- Blender (sensor_fit HORIZONTAL, sensor 36): lens = 36.840 x 1600 / 2170 = 27.163, shift_x = sx = -0.0407,
  shift_y = 0.16286 x 1600 / 2170 = 0.1201. The fit squeezes x about the shifted principal point
  (cx = W/2 - sx W), so un-squeezing about the image centre leaves shift_x = sx; Blender shifts are in units
  of the width, so shift_y scales by 1600 / 2170. Now in `tools/render_matched.py` (m_ptf01).
- Check (`ptf_sw/ptf_unsq_check.py`): a plain pinhole with these Blender values at 2170 x 833 reproduces
  the photo picks (x scaled by 2170 / 1600): wall rms 1.72 px (max 3.1 / 3.2 px), west face rms 4.90 px
  (max 6.1 px), in un-squeezed pixels. This checks the conversion arithmetic against `cam_fit.project`;
  the Blender render itself is checked when the r02 matched render exists.
- Box A's held-out residual (+36 px in the squeezed photo, about +49 px un-squeezed) stays unresolved (11.3).

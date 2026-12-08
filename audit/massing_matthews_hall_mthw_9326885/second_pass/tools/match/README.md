# Photo-matched cameras for r01+ (tools/views_match.json)

Made 2026-12-07 18:40-19:10 EST by the modeler with `match_tool.py` (numpy + PIL only, no Blender, no web).
Camera model = `sp_render.cam_at` (track -Z to the target, Y up, no roll, 36 mm sensor, fit AUTO).
Method: pick 9-14 points on a gridded copy of each source photo (brick corners at the water table / belt / 3F band,
window corners, drip-line corners), give each the builder's 3D value (GIS plan + Z levels + bay schedules), fit
X, Y, heading, pitch, lens by damped Gauss-Newton with the camera height fixed, then draw the model wireframe on
the photo (`o_*.jpg`: yellow = brick/levels, red = windows, magenta = porticos, cyan = roof, green = picks).
All values are EST camera fits, not measurements: the picks are +-3 px, the model heights are the builder's,
and a pinhole without lens distortion or shift is assumed.

| view | photo | fit | rms px (analysis width) | notes |
|---|---|---|---|---|
| m_s01 | S01 2022 frontal | lens fixed 27, Z 1.6 | 12.5 @1024 | iPhone 4032x3024 original -> 26 mm equiv main camera = Blender 27 mm. Free fit drifts to lens 40-45 / 36 m / Z~0 (rms 8); the 27 mm fit agrees with the vertical vanishing point (s01_levels) and with the research lead's viewpoint (Y -355). Largest residuals: drip corners (photo eave ~0.5 m wider each side) and portico base corners (photo portico ~8.15 m wide at this camera, model 8.61) |
| m_s02 | S02 SW oblique | Z fixed 1.5 | 13.0 @1200 | wide angle (16.8 mm), probably barrel distortion; approximate |
| m_s04 | S04 1923 SE oblique | Z fixed 1.7 | 8.1 @1200 | E face windows line up on the overlay; best match of the set |
| m_s07 | S07 historical E broadside | Z fixed 1.6 | 4.9 @960 | long lens 54.7 mm from 85 m; view camera shift is modelled as pitch |
| m_s10 | S10 2009 E / north wing | Z fixed 1.6 | 6.3 @1200 | refit 21:45 EST with one more pick, the NE corner of the flat roof deck (top edge meets the NE hip; LiDAR deck 17.91, model deck = drip inset 6.55): lens 36.4 from ~25 m further east (was 19.6: rms 5.0 on the wall picks but the deck corner came out 32 px low, so the roof looked too flat). Spec `m_s10_roof.json`, overlay `o_s10_roof.jpg` |

S12 was not matched: the visible corner could not be tied to the plan with confidence. S21 (inside Marriott Hall,
partial view through glass) and S06 (historic frontal, S01 covers it) were skipped.
S07 roof check (21:47 EST): adding the deck SE corner pick (155, 249 @960, +-5 px, partly behind a tree) gives a
vertical residual of -2.3 px with the existing camera, so m_s07 was kept unchanged.

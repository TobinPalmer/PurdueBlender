# Mechanical Engineering — LiDAR heights, roof breaklines and GIS conflicts

Source: Indiana 3DEP 2018 tile `in2018_30001885_12` (acquired 2018-04-20), research-dossier clip. Points were converted from EPSG2968 ftUS to WGS84 with pyproj, then to the project local frame (manifest origin `(66.300, 86.5)`). Heights are metres above the class-2 ground median (622.6 ftUS NAVD88). Values below are 90th-percentile or cell-maximum returns of non-ground points. They are measured roof surfaces from 2018, before the 2023–25 renovation, and include tree returns outside the roof plan.

The "1932 frame" is `u` along the mall facade toward the NE and `v` into the building toward the SE, with its origin at GIS FID857 vertex 103. See `volumes.json`. Scripts: `derive_volumes.py`, `model_dsm.py`, `lidar_compare.py`.

## Heights adopted

| Volume | Walls / eave | Roof | LiDAR evidence |
| --- | --- | --- | --- |
| 1932 north wing | eave 16.2 | truncated hip, crown 19.0. Slope bands: NW 6.0, SE 6.5, NE hip 6.5, SW hip 5.0 m | v-profile 16.2 → 18.9 by v 6; SE 18.9 at v 13.5 → 16.5 at v 19; u-profile 16.3 → 18.9 by u 63–69.7 / 0–5 |
| 1932 crown extension | 19.35 flat (u 32–47.3, v 12.4–19.6) | dark membrane | 19.1–19.5 over that rectangle |
| 1932/1929 junction box | 19.8 (u 42–47.3, v 19.6–23.6) | flat | 19.8 at v 20–24, u 42–48 |
| 1929 central lab | parapet 13.0, flat 11.7 | central gable u 31.5–43.2, ridge 14.9 at u 37.35, hipped SE end v 61–66 | 1 m u-bins 11.7 / 12.3 … 14.9 … 12.5 / 11.7; ridge 12.8 near v 65 |
| 1948 / 1942 east wing | parapet 8.3–8.4 | 1948 roof 7.6 (v < 38.8), 1942 roof 7.9, cross parapet at v 38.8 | 7.5–7.6 / 7.8–7.9 with an 8.3 line at v 39 |
| 1948 penthouse + link | 11.3 (u 58–63.5, v 33.8–37.8); link 9.8 (u 51.8–63.5, v 30.8–33.8) | flat | 11.2–11.3; 9.7–9.9 from u 52 |
| Gatewood mall wing | eave 16.0 | hip, ridge 19.0 on v ≈ 8.5; NE hip ends at u −3.76 | 16.0 at v 1.5 and 15 → 18.8–19.2 at v 7.5–9; 15.8 at u −3.5 |
| Gatewood west wing | eave 15.8 | ring: W 6.3, S 5.6, N 1.8 m to crest 19.2, inner flat 17.8 open to the east | 15.7 at x −55 → 19.2 at x −48; crest rows y −7/−8 and −18/−20; 17.8–17.9 between |
| Gatewood courtyard block | eave 20.0 | hipped ring rising to a traced light-well rim at 23.0; well floor 17.8 | rim parallelogram (−31.5, −16.6)…(−15.0, −23.8); bands W ≈ 9, N ≈ 7.5, S ≈ 8.5, E ≈ 10–12 m |
| Gatewood low connector | 13.3 coping, roof 12.7 | flat | uniform 12.7 |
| Gatewood metal box | 15.6 walls, 16.4 ridge (u 10.8–23, v 31–36.8) | ribbed gable | 16.2–16.4, rotated with the 1932 axis |
| Gatewood east service block | parapet 19.2, roof 17.8 | flat; NW parapet on v = 39.8 | 19.2 ring around 17.8 |
| East-block brick enclosure | parapet 21.7, roof 21.0 (u 18–23.2, v 43–52.6) | flat | 21.0 inside a 21.6–21.8 rim |
| Exhaust stacks | 23.3 at (3.6, −13.6), (4.6, −15.4) | — | 23.3 |

## GIS footprint vs LiDAR conflicts (resolved toward the measured LiDAR edge)

- **Courtyard block south wall.** The LiDAR eave runs from y −26.5 (x −40) to y −31.6 (x −9). The GIS FID857 south line is 1.4–1.9 m further south. Walls are set 0.6 m inside the LiDAR eave, and the GIS 1.5 m entrance recess (x −26.5 to −19.1) is carried over.
- **Courtyard block west and east walls.** The west eave is at x −38.5 (north) to −41.2 (south). The east eave slants from x −3.5 (y −12) to −7.5 (y −31). The GIS strip at x −7 to −4, y < −29.6 reads 0.2 m (open ground) and is excluded.
- **West wing south wall.** The LiDAR eave is at y −26.6 for x −54 to −42, 1.2–2.7 m south of the GIS zig-zag, and flush with the courtyard block. The GIS notch at (−40, −26) to (−36, −28) has no LiDAR support.
- **Light court between the 1929 and 1942 wings.** It is outside FID857. LiDAR shows a 4.6 m roof over most of it, which is not modelled because it is outside the owned footprint, and the 9.8 m link reaching to u ≈ 52.
- Elsewhere the GIS and LiDAR edges agree within about 0.5 m: the 1932 NW face, the NE end, and the 1929 and 1942 outer faces.

## r2 regularisation (user direction 2026-10-30)

The r2 plan intentionally departs from some LiDAR breaklines. The user directed that walls run at 0, 90 or 45 degrees to the 1932 bar and that hip bands have equal widths. Changes from the measured values above:

- 1932 bands are 6.0 m on all sides (LiDAR NW 6.0, SE 6.5, NE hip 6.5, SW hip 5.0).
- The Gatewood west wing and courtyard block are rectangles at 45 degrees to the bar.
- The courtyard ring bands are 6.5 m on all sides, with the well rim at 23.0 and floor at 17.8; the traced rim was a skewed parallelogram.
- The west-wing ring bands are 5.5 m, with crest 19.2 and sunken flat 17.8.
- The east-block south wall is a staircase of five 4.5 m segments instead of the GIS digitising steps.

The cost is a roof MAE of 0.53 m against 0.51 m for r1.

## Model vs LiDAR (cells inside FID857 eroded by 1 m, 0.5 m grid)

| Revision | mean | median | MAE | 90th pct abs | within 0.5 m | within 1 m |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| r0 (first pass) | +3.34 | +1.99 | 4.05 | 10.94 | 14.7 % | 27.5 % |
| r1 | +0.19 | +0.05 | 0.51 | 0.71 | 84.9 % | 91.7 % |
| r2 | +0.16 | +0.08 | 0.53 | 0.80 | 84.0 % | 91.3 % |
| r3 | +0.17 | +0.08 | 0.53 | 0.79 | 84.1 % | 91.3 % |
| r4 | +0.17 | +0.08 | 0.52 | 0.74 | 84.9 % | 91.5 % |

Residual differences are mostly one-cell edge aliasing at eaves and parapets, coping or overhang over open ground, and the light-well rim, which is about 1 m off on its north edge. The 2018 data cannot confirm 2023–25 rooftop changes.

# Math Sciences — second-pass exterior evidence notes (Rossen, exterior-only mode)

Local frame = asset frame (AssetRoot_math_sciences at identity; placement origin [-181.12, -126.905]).
+y = north, +x = east. Ground g0 = 190.022 m (LiDAR in2018_29951885_12, 2018-04-20).
All dimensions below are **estimates** derived from GIS ring vertices, LiDAR first returns,
z20 aerial tiles and photo proportion measurement unless stated otherwise. Source ids refer to
`audit/math_sciences/second_pass/reference_index.json`.

## Sources used
- GIS building ring (Purdue campus GIS FID 227, local frame) — footprint, canopy V-notches, projections (measured).
- LiDAR 2018 (Indiana statewide, in2018_29951885_12) — roof heights, side-zone sections, penthouse (measured, ~0.5 m spacing).
- Esri World Imagery z20 tiles (capture date unknown) — roof layout, curbs, penthouse plant, canopies.
- HIST823 (Purdue eArchives 823, SE view, undated B&W photo) — south + east faces, side-zone setback, ground storey.
- HIST824 (Purdue eArchives 824, west-face design illustration) — pair/single rhythm, louvre band, coping drops.
  A design illustration, so used for rhythm and proportions only, cross-checked against HIST823/STATS.
- STATS (Purdue Statistics department photo, west face south end, colour) — brick colour, white frames,
  two panes per floor in each strip, fascia, columns.

## Massing (measured LiDAR/GIS unless noted)
- Central block x -2.60..14.45, y -28.40..14.75, roof 36.48 (LiDAR wall top 37.1 = coping).
- Side zones (west x -5.55..-2.60, east 14.45..17.35), y -27.05..13.35, roof ~33.0, coping 33.3–33.4.
  Side zones set back ~1.35 m from the central south face; side-zone coping ~3.7 m below the central coping.
- F10 (32.37) exists only in the central block; the long-face band of the central block above the side
  zones (33.0–36.4) carries a louvre grid: 4 rows x ~30 small dark squares, band y ≈ -15.3..2.7
  (HIST824 top crop, estimate ±0.6 m).
- 35.5 m element on both side zones (LiDAR: continuous along the zone, ~1 m effective width at ~4 pts/m²,
  top ≈35.5; z20 aerial: a thin light line ~0.3 m wide at x ≈ -4.9..-4.6 west, ≈16.3..16.6 east) with low
  light "rungs" to the central block at the module boundaries (aerial). Not visible in HIST823/HIST824 ->
  later addition. Modelled as a thin light ribbed screen (0.30 m, top 35.45–35.52) plus 0.24 m rungs.
  Nature unverified (human-review item).
- Penthouse: screen walls to 40.5 around x 3.8..8.1, y -25.5..8.0, dark-roofed room at the north end.
  Plant inside (z20 aerial): a north cluster of small light units (y ≈ -2.8..4.3), a grey gap, a middle
  cluster (y ≈ -13.6..-6.8), a round fan (y ≈ -17) and a dark box (y ≈ -22); unit sizes estimated.
- Central roof membrane dark grey with 3 light cross bands ~0.9–1.1 m wide at y 5.4, -6.9, -18.8 (aerial).
- The dark rectangle at the north end of the central roof in the aerial is the penthouse shadow (aerial lean
  ≈0.21 x height, south to north), not a roof feature.

## Floor levels (m)
F02 4.602, F03 8.047, F04 11.491, F05 14.935, F06 18.379, F07 21.824, F08 25.268, F09 28.712, F10 32.370, R 36.484.

## Windows (long faces W and E, mirrored; HIST823 agrees for the east face)
- 5 paired full-height strip groups. Positions measured from HIST824 (5 pairs at 71 px = 6.1 m module;
  singles 4.55 m N / 4.2 m S of the adjacent pairs; ends 3.9 m N / 3.0 m S of the singles), checked with
  HIST823 and STATS cross-ratios (single 4.2–5.1 m south of the first pair):
  pair centres y = -19.65, -13.55, -7.45, -1.35, 4.75; single-window columns y = -23.65 and 9.3.
- The GIS canopy V-notches (centres -16.8, -10.74, -4.59, 1.48) fall on the brick piers **between** pairs
  (module boundaries -21.65, -16.6, -10.5, -4.4, 1.7, 7.0), within ~0.35 m. The canopy south end (-21.46)
  is midway between the south single and the first pair. The aerial side-zone roof "rungs" sit on the same
  module boundaries. (The first second-pass build placed pairs at the notches; corrected for r01.)
- Strip ~0.95 m wide; two strips per pair 1.75 m apart (centres), brick pier ~0.8 m between them.
  **Two panes per floor** (STATS colour photo: lower spandrel-like pane + upper vision pane) with white bars
  ~0.16 m at the floor line and mid-floor; HIST824 shows one pane per floor but is a simplified design
  illustration. White jambs.
- Coping drops per strip: slightly wider than the strip (~1.17x) and ~0.9–1.5 m tall (HIST824); modelled
  0.90 m tall, +0.08 m per side. White "foot" blocks at the strip bottoms above the fascia (HIST823 ground,
  HIST824); modelled 0.60 m.
- Single window ≈1.05 x 1.75 m (photo estimate 1.5 ± 0.3 m tall) with white frame and hopper bar, F02–F09.
- Side-zone south and north end faces: one single-window column each (8 rows F02–F09) (HIST823 + aerial).
- Central south/north faces: one centred paired strip, 9 rows (F02–F10).

## Ground storey
- Thick white fascia 2.95–4.40 on W and E; white square columns (~0.5 m) one per module at the pair
  positions; dark-bronze recessed storefront behind (mullions ~1.5 m), white solid walls at the end bays.
- West canopy edge follows the GIS line x ≈ -7.05 with V-notches (≈2.1 m wide at the edge, 0.6 m at the back,
  1.1 m deep) at the module boundaries and a half notch at 6.5–7.2 (exact GIS vertices in footprint_local.json).
  East canopy (LiDAR only, x 17.5..19.6) mirrored with notches at the module boundaries, limited to the
  manifest max x 18.58 (footprint gate).
- South projection: white one-storey box (x -2.45..12.92, y -33.96..-28.4); LiDAR 4.4–7.6 (roof units).
- SW projection: white precast low block 3.6–3.9 with raised part 5.0–5.3 (x -14..-11, y -25..-21).
- NW projection: small low glazed box (roof 2.9–3.7) at x -10.75..-5.55, y 9.0..11.9.
- Neck x -2.64..15.0, y ~14.75..18.1, roof 4.3–4.4; north wing polygon (GIS) 5.76–5.92 with
  white coping / dark band / white band top structure and brick walls with vertical joints ~3 m.

## Materials
Red-brown / orange-red brick; white precast (coping, fascia, drops, feet, columns, projections); dark glass;
white window frames; dark-bronze storefront; dark-grey roof membrane; light-grey metal (rooftop elements).

## Known uncertainties (for human review)
- Nature of the 35.5 m side-zone element (LiDAR/aerial only).
- Pair/single positions: photo cross-ratios, ±0.4 m; north single (9.3) rests on HIST824 only.
- Strip pane pattern (two panes per floor from STATS; HIST824 simplified).
- East canopy depth (LiDAR shows to x 19.6; manifest bound 18.58 kept).
- South projection height details (LiDAR 4.4–7.6; modelled 4.6 + parapet + raised units).
- Louvre band extent (HIST824 only).
- RCAC2024/RCAC2026: a 2025–26 data-centre renovation added an east-wall showcase window at ground level;
  its exact position is not documented in an exterior photo (east ground storey is modelled as storefront).

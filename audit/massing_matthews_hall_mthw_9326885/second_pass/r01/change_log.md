# r01 change log: Matthews Hall (MTHW), massing_matthews_hall_mthw_9326885

- Base: first-pass asset, SHA-256 `ce113b68201797cc1126c96424680ffb46daa86d72a49d3774968359ba16ff69` (one shell mesh, no AssetRoot).
- r01 asset SHA-256: see `r01/fresh_open.json` (filled in after the build; also in `status.json`).
- Builder: `modular/buildings/second_pass/build_massing_matthews_hall_mthw_9326885_second_pass.py` (frozen copy in the
  cache as `build_r01.py`). It replaces the first-pass shell with a new exterior built on `scripts/second_pass/sp_kit.py`.
- Evidence: dossier `research/second_pass/buildings/massing_matthews_hall_mthw_9326885/README.md` (research lead; commits
  9d2d0c79, ad81906c = answer 1, 2213a136 = answer 2; sections cited as D<x>, answer 2 as A2), reference photos S01-S21
  in `second_pass/sources/`, GIS FID 235, and the modeler's own measurements on those photos (method below).
- Express-lane dry run of this builder (in memory, not saved), 17:51 EST: 34 meshes, 14249 faces, 143 cutters, main wall
  793 faces (fail-loud floor 5 x 143 = 715), 98 bracket pairs, roof top 17.911, bounds (-241.340, -334.119, 0.000)..
  (-214.076, -255.941, 19.348); `MTHW_Main_Gold` and `MTHW_Main_White` meshes present (`r01/diag_build.json`).

## What r01 builds
| Element | r01 | Label / source |
|---|---|---|
| Footprint | FID 235 ring, campus transform of the first pass; main quad v13-v12-v11-v2 is the roof drip line | MEASURED(GIS), D1.2 |
| Brick walls | 1.05 m inside the drip line, 0-14.25 m, American bond (5 stretcher + 1 header course). Brick lengths from GIS: S 23.708, E 56.281, N 23.939, W 56.382 | MEASURED(D1.2, D5, GIS) |
| Levels | water table 0-1.40 (bevel 1.22-1.40), F1 1.40-3.79, tablets 4.72-4.96, belt 5.13-5.73, F2 5.73-8.40 (sitting on the belt, no slip sills), 3F band 10.08-10.31, F3 10.31-12.81, bed mould 13.42-13.66, soffit 14.17, eave 14.31 | WT / F1 sill / F2 / belt bottom MEASURED(STACK); rest MEASURED(D2.2) |
| Roof | truncated hip 28.8 deg, slopes run 6.55 m to a flat membrane deck at 17.91 m; clay barrel tile, hip rolls, deck-edge metal | MEASURED(D2.2, D4, LiDAR S18); tile course 0.34 m EST |
| Eave | fascia/gutter 13.90-14.35 at the drip line, coffered soffit, paired stepped brackets on a 1.72 m module, diamond mouldings, diagonal corner pairs | MEASURED(D4) module/projection; bracket profile EST |
| Roof equipment | green gable penthouse (walls to 18.60, 26.9 deg), white low hip skylight (18.15, 10.3 deg), hatch, 9 deck hoods + 1 on the E slope | D4 positions/heights; hood sizes and positions EST |
| Windows | olive-taupe sash, perimeter 0.06, mullion 0.095, bars 0.065, brick reveal 0.14; F1 2 x 2 lights, F2 and F3 2 x 3 | MEASURED(D3.1, D3.2); F1 light count s02, s06, s10 |
| South face | 5 bays on a 3.99 m module centred on the face: 3.874 / 7.864 / 11.854 / 15.844 / 19.834; 1.89 m windows; F1 only at bays 1 and 5 with louvers 0.92 x 0.30 (z 0.80-1.10) and 1.15 m soldier tablets | MEASURED(S01/S06) grid; widths D3.1; louver z EST |
| South portico | 7.544-16.164 (8.61 m) x 2.15 m: paired piers 0.62 + 0.54 at each end, wall pilasters, 2 round columns 0.46 at 10.779 / 12.929 (midway between the doors), entablature 3.65/4.08/4.46/5.23/5.73 with a 0.28 cap, frieze panels over the pier pairs; 3 double doors 1.62 x 3.72 at 9.704 / 11.854 / 14.004 with diamond-lattice transoms and grille bands; lanterns 1.85-2.50 on the inner pier of each pair (8.434 / 15.274); downspouts 5.869 / 17.839 (midway between bays 1-2 and 4-5) | MEASURED(S01/S06, S02); entablature D3.1; capitals plain (EST, see uncertainties) |
| East face | 6 + portal + 8 bays, module 3.35, S corner 3.32 (centres 3.32..20.07), portal centre 25.16 (campus Y -306.21), N centres 30.25..53.70; windows 1.68 m; 1.05 m soldier tablets over the 13 F1 windows | MEASURED(D3.2 answer 1); FIT agrees to 0.03 m |
| N7 door | 50.35 m: 1.68 x 3.79 recessed double glazed door, leaves 0-2.36, bar 2.36-2.48, 2-pane transom 2.48-3.79; one-line sign just above the bar: gold sheared "P" (0.19) + white "Matthews Hall" (Bfont 0.15) across both panes at z 2.60; water table stops at the opening | layout MEASURED(A2); bar MEASURED(S10, method below); letter size/font EST |
| East portal | 7.12 m between outer pier faces (21.60-28.72), 1.10 deep, outer piers 0.57, 2 round columns 0.45 at 25.16 +- 1.10 (0.85 from the wall), 0.48 wall pilasters behind them, cornice cap 7.50 (0.19 overhang), entablature as the S portico; 3 recessed double doors 1.56 at 23.00 / 25.16 / 27.32 (midway in each opening), transom bar 2.81-2.89, transom top 3.79; 3 small frieze reliefs over the doors | MEASURED(A2); relief size, pilasters EST |
| East stair window | round head 2.90 m wide, sill 6.65, springline 10.68, glazed crown 12.13, limestone keystone 12.11-12.72 (0.36 m at the base), 3 columns x 4 tiers + radial fanlight; 3F band gapped | MEASURED(A2) heights; width D3.2; keystone width S11 |
| East downspouts | Y_local 5.00, 18.40, 31.92, 45.32 | MEASURED(D3.2 answer 1; FIT back-projection 4.92 / 31.93) |
| West face | EST mirror of the east schedule with tablets on all 14 F1 windows; centre door 1.80 m (bar 2.81-2.89, top 3.79) with a flush limestone surround at Y_local 25.16; landing 3.5 x 2.15 m + 4 m ramp running south, 1.8 m wide, rail | D3.5 (S15 ortho, S21 trim); schedule and door heights EST (no modern W photo, A2) |
| North returns | one 1.89 m window column per floor at the NE (3.66 m) and NW (3.79 m) returns, same levels as the long faces | MEASURED(D3.3) NE; NW EST |
| North face over the wing | blank brick; junction penthouse covers X -231.4..-223.2 to 13.26 | D3.3 |
| North wing | flat roof, walls to 10.08, stone coping 10.08-10.28, EPDM deck; plinth 0-0.55; blind pairs (F1 0.55-3.10 dark frame + tan infill, F2 6.65-9.00 brick back over a stone sill) at Y -272.5 / -267.0 (E, F1+F2), -260.5 (E, F2 above the projection); W EST mirror; belt E wall to the NE projection, N end wall, W wall (EST) | MEASURED(D3.4, S10, S18) E/N; W EST; plinth / blind heights under research request 3 |
| NE projection | one storey, no openings, walls to 6.28, coping 6.28-6.48, membrane deck | MEASURED(D3.4) |
| Colours | sRGB photo estimates from D5 (brick 122/58/46, stone 208/200/184, frame 138/136/120, tile 146/78/62, ...), converted to linear; sign gold 196/160/80 EST | MEASURED(D5); gold EST |

## Modeler measurements (method)
- **East bay fit (FIT).** 1-D projective fit (numpy grid search) of 17 bay-centre / corner points on S04 (1923 photo,
  full resolution): SE corner, 6 S bay centres, portal centre P, 8 N bay centres, NE corner; rms 0.60 px. Result:
  corner 3.35, module 3.345, portal offset 5.08. Research answer 1 (cs 3.32, s 3.35, d 5.09) agrees within 0.03 m and
  is adopted.
- **South bay grid (S01/S06).** S01: 1-D projective fit of the F3 window row (corners + 5 centres) gives centres
  3.81 / 7.91 / 11.85 / 15.86 / 19.85. S06 (near-frontal): brick corners at x ~124.5 / ~594 px (23.708 m -> 19.8 px/m),
  window centres 205.3 / 282.2 / 359.5 / 436.2 / ~512 px, module 77 px = 3.89-3.93 m, bay 1 at 3.99-4.08. Both reject
  D3.1's 2.90 + 4.475 k (bay 1 would sit ~1 m too close to the SW corner). Adopted: symmetric, module 3.99.
- **South portico (S06, S01).** S06 at the portico plane (20.9 px/m from the frieze-level scale): frieze / outer pier
  faces 8.61 m, cornice cap ~9.3 m; S01 gives 8.2-9.0. Door centres 2.11 / 2.18 apart, door width 1.58-1.73 incl.
  frame; columns midway between the doors (S06 +-1.0 m at the column plane). Lanterns on the inner pier faces and
  downspouts midway between bays 1-2 / 4-5 (S02, S06).
- **Vertical stack (STACK).** On S01, S02, S06, S07, S10 and S12 the F2 windows sit directly on the belt top (no brick
  between belt and F2 sash); F2 heads read 8.05-8.66 (8.40 adopted). S10 scale: belt top 5.73 at y 626.7 and 3F band
  top 10.31 at y 448 -> 39.0 px/m; water-table top at y 795.7 -> 1.40 (range 1.34-1.43); S01 gives 1.40-1.46. The water
  table top is the F1 sill. Belt thickness 0.59-0.63 (S01, S10) -> bottom 5.13. The S07 arch sill is ~1 m above the
  F2 sills, consistent with A2's 6.65.
- **N7 transom bar (S10).** Same S10 scale: bar at y 754-759 -> 2.33-2.48 (adopted 2.36-2.48). A2's 2.58 was read at
  y 747, which is on the sign lettering just above the bar (A2 also says the sign sits right above the bar).
- **Arch window (S11, superseded by A2).** Keystone crop `cache/<id>/scratch/s11_arch_zoom.jpg` gave a keystone 0.36 m
  wide at x 462-471; r01 uses A2's heights (spring 10.68, crown 12.13, keystone top 12.72).

## Deviations from the dossier (with reasons)
1. **South grid, portico and doors** (D3.1: bays 2.90 + 4.475 k, portico 10.66 m, doors 1.82 m at 2.60). S01 and S06
   agree on module ~3.99, portico 8.61, doors ~1.62 at ~2.15 (method above). Sent to the research lead as request 3.
2. **Levels** (D2.2: water table 0.95, belt 5.23-5.73, F2 sill 6.65 on a slip sill, F2 head 9.24). Six photos show the
   F2 windows on the belt and the water table / F1 sill at ~1.40 (STACK). Request 3 asks the research lead to check.
3. **East portal and arch**: now A2 (7.12 m portal, 1.10 deep, 0.45 columns at +-1.10, 1.56 doors to 3.79; arch
   6.65 / 10.68 / 12.13, keystone to 12.72). The r01-draft values (7.00 m, 0.60 deep, arch 10.65 / 12.10) are gone.
4. **No east pavilion step.** Dossier answer 1 confirms the upper wall is flush; r01 has none.
5. **West landing** shortened to the D3.5 extents (landing to -308.0, ramp to -312.0) and centred on the EST west door.
6. **No chimney.** The 1923 photos (S04, S07) show a chimney / roof penthouse; D2/D4 say it is gone today.

## Uncertainties (also in Unverified of the final report)
- West face: schedule, downspouts, door and its heights are an EST mirror (A2: no modern west photo).
- North wing: S10 suggests its water table is also ~1.4 and the F1 blind openings start ~1.9 (r01 keeps plinth 0.55,
  blind 0.55-3.10); W wall openings, NW return windows and the penthouse plan size are EST. In request 3.
- S portico: S02 shows Corinthian capitals and a dentil cornice; r01 has plain block capitals and no dentils (EST).
- S11 seems to show brick between F2 and the belt near the portal; likely foliage / lamp occlusion (5 other photos
  agree on F2-on-belt). In request 3.
- Roof hood count/positions, bracket profile, door leaf glazing, frieze reliefs, lettering font/size are EST.

# r01 change log: Matthews Hall (MTHW), massing_matthews_hall_mthw_9326885

- Base: first-pass asset, SHA-256 `ce113b68201797cc1126c96424680ffb46daa86d72a49d3774968359ba16ff69` (one shell mesh, no AssetRoot).
- r01 asset SHA-256: see `r01/fresh_open.json` (filled in after the build; also in `status.json`).
- Builder: `modular/buildings/second_pass/build_massing_matthews_hall_mthw_9326885_second_pass.py` (frozen copy in the
  cache as `build_r01.py`). It replaces the first-pass shell with a new exterior built on `scripts/second_pass/sp_kit.py`.
- Evidence: dossier `research/second_pass/buildings/massing_matthews_hall_mthw_9326885/README.md` (research lead, commits
  9d2d0c79 and ad81906c = research answer 1; sections cited as D<x>), reference photos S01-S21 in `second_pass/sources/`,
  GIS FID 235, and the modeler's own measurements on those photos (labelled FIT / S11 / photo ratio, method below).
- Express-lane dry run of this builder (in memory, not saved): 33 meshes, 14548 faces, 143 cutters, main wall 786 faces,
  98 bracket pairs, roof top 17.911, bounds (-241.340, -334.138, 0.000)..(-214.208, -255.941, 19.348) (`r01/diag_build.json`).

## What r01 builds
| Element | r01 | Label / source |
|---|---|---|
| Footprint | FID 235 ring, campus transform of the first pass; main quad v13-v12-v11-v2 is the roof drip line | MEASURED(GIS), D1.2 |
| Brick walls | 1.05 m inside the drip line, 0-14.25 m, American bond (5 stretcher + 1 header course). Brick lengths from GIS: S 23.708, E 56.281, N 23.939, W 56.382 | MEASURED(D1.2, D5, GIS) |
| Levels | water table 0-0.95, F1 0.95-3.79, tablets 4.72-4.96, belt 5.23-5.73, F2 sills 6.49-6.65, F2 6.65-9.24, 3F band 10.08-10.31, F3 10.31-12.81, bed mould 13.42-13.66, soffit 14.17, eave 14.31 | MEASURED(D2.2) |
| Roof | truncated hip 28.8 deg, slopes run 6.55 m to a flat membrane deck at 17.91 m; clay barrel tile, hip rolls, deck-edge metal | MEASURED(D2.2, D4, LiDAR S18); tile course 0.34 m EST |
| Eave | fascia/gutter 13.90-14.35 at the drip line, coffered soffit, paired stepped brackets on a 1.72 m module, diamond mouldings, diagonal corner pairs | MEASURED(D4) module/projection; bracket profile EST |
| Roof equipment | green gable penthouse (walls to 18.60, 26.9 deg), white low hip skylight (18.15, 10.3 deg), hatch, 9 deck hoods + 1 on the E slope | D4 positions/heights; hood sizes and positions EST |
| Windows (all faces) | 2x3 olive-taupe sash, perimeter 0.06, mullion 0.095, bars 0.065, brick reveal 0.14 | MEASURED(D3.1, D3.2) |
| South face | 5 bays (2.90/7.38/11.85/16.32/20.80), F1 only at bays 1 and 5 with louvers 0.92 x 0.30 and 1.15 m soldier tablets, 1.89 m windows, 1.97 m slip sills on F2 | MEASURED(D3.1, S01) |
| South portico | 6.52-17.18 x 2.15 m: corner piers + pilasters, 2 round columns (10.377/13.323), entablature 3.65/4.08/4.46/5.23/5.73, frieze panels over the outer piers, 3 double doors 1.82 x 3.72 with diamond-lattice transoms and grille bands, 2 pier lanterns 1.85-2.50, downspouts 5.14 / 18.56 | MEASURED(D3.1); column spacing, lantern shape EST |
| East face | 6 + portal + 8 bays, module 3.35, S corner 3.32 (centres 3.32..20.07), portal centre 25.16 (campus Y -306.21), N centres 30.25..53.70; windows 1.68 m; 1.05 m soldier tablets over the 13 F1 windows; 1.76 m F2 slip sills | MEASURED(D3.2 answer 1); FIT agrees to 0.03 m |
| N7 door | 50.35 m: 1.68 x 3.79 recessed double glazed door, leaves 0-2.35, 2-pane transom 2.45-3.79 with white "Matthews Hall" lettering (Bfont, 0.17 m size); water table stops at the opening | MEASURED(D3.2); lettering size/font EST |
| East portal | 7.00 m wide (21.66-28.66), 0.60 deep, 2 square piers + 2 round columns, 3 doors 1.45 m with transoms to 3.40, entablature as the S portico, 3 small frieze reliefs over the doors | width EST (see deviation 1); depth ~D3.2; doors, relief size EST |
| East stair window | round head 2.90 m wide from 6.65, springline 10.65, glazed crown 12.10, limestone keystone 12.07-12.62 (0.36 m wide at the base), 3 columns x 4 tiers + radial fanlight; 3F band gapped | width D3.2; heights MEASURED(S11), see deviation 2 |
| East downspouts | Y_local 5.00, 18.40, 31.92, 45.32 | MEASURED(D3.2 answer 1; FIT back-projection 4.92 / 31.93) |
| West face | EST mirror of the east schedule with tablets on all 14 F1 windows; centre door 1.80 m with a flush limestone surround at Y_local 25.16; landing 3.5 x 2.15 m (Y about -304.7..-308.2) + 4 m ramp running south to about -312.2, 1.8 m wide, rail | D3.5 (S15 ortho, S21 trim); schedule EST mirror |
| North returns | one 1.89 m window column per floor at the NE (3.66 m) and NW (3.79 m) returns | MEASURED(D3.3) NE; NW EST |
| North face over the wing | blank brick; junction penthouse covers X -231.4..-223.2 to 13.26 | D3.3 |
| North wing | flat roof, walls to 10.08, stone coping 10.08-10.28, EPDM deck; blind pairs (F1 dark frame + tan infill, F2 brick back over stone sill) at Y -272.5 / -267.0 (E, F1+F2), -260.5 (E, F2 above the projection); W EST mirror. Belt on the E wall only from the main block to the NE projection (Y -263.44), on the N end wall (ends at the NE corner) and on the W wall (EST) | MEASURED(D3.4, S10, S18) E/N; W EST |
| NE projection | one storey, no openings, walls to 6.28, coping 6.28-6.48, membrane deck | MEASURED(D3.4) |
| Colours | sRGB photo estimates from D5 (brick 122/58/46, stone 208/200/184, frame 138/136/120, tile 146/78/62, ...), converted to linear | MEASURED(D5) |

## Modeler measurements (method)
- **East bay fit (FIT).** 1-D projective fit (numpy grid search) of 17 bay-centre / corner points on S04 (1923 photo,
  full resolution): SE corner, 6 S bay centres, portal centre P, 8 N bay centres, NE corner; rms 0.60 px. Result:
  corner 3.35, module 3.345, portal offset 5.08. Research answer 1 (cs 3.32, s 3.35, d 5.09) agrees within 0.03 m and
  is adopted.
- **Arch window (S11).** Crop `cache/<id>/scratch/s11_arch_zoom.jpg`. Keystone at source px x 462-471, y 501.4-514.3;
  scale from the F3 head line (y ~497, z 12.81) and the 3F band top (y ~561.6, z 10.31) at the arch. Keystone =
  0.17-0.67 m below the F3 heads -> 12.14-12.64 m; crown about 12.1 m; a semicircle fit to the visible left arc gives
  crown ~11.95, springline ~10.5. Width not measurable on S11 (oblique); D3.2's 2.90 m kept.
- **Portal width (S07 ratio).** On `s07_ruler.jpg` (source = 250 + (canvas - 617) / 2.4) the pier outer faces sit at
  canvas 630 / 805 and the S6 / N1 window centres at canvas ~593 / ~849 (2 x d = 10.18 m apart) -> portal ~6.97 m.
  The S04 fit back-projection gives 21.75..28.96 = 7.21 m.

## Deviations from the dossier (with reasons)
1. **Portal width 7.00 m** (D3.2: 6.02 m, 22.15..28.17). S07 ratio 6.97 m, S04 fit 7.21 m. RESEARCH REQUEST 2 asks
   which edges the 6.02 m spans. EST until answered.
2. **Arch heights.** Springline 10.65 / crown 12.10 / keystone 12.07-12.62 (D3.2: springline 11.36, head 12.81,
   keystone 12.70-13.12). S11 shows the keystone top below the F3 window heads (method above). Request 2 asks to check.
3. **No east pavilion step.** Dossier answer 1 confirms the upper wall is flush; r01 has none.
4. **West landing** shortened to the D3.5 extents (landing to -308.0, ramp to -312.0) and centred on the EST west door.
5. **No chimney.** The 1923 photos (S04, S07) show a chimney / roof penthouse; D2/D4 say it is gone today.

## Uncertainties (also in Unverified of the final report)
- West face: the schedule, downspouts and door are an EST mirror (S21 confirms trim only for the SW bays).
- North wing west wall openings, NW return windows and the penthouse plan size are EST.
- Roof hood count/positions, bracket profile, column spacing, portal depth, door leaf glazing, frieze reliefs,
  lettering size are EST.
- Portal width and arch heights pending research request 2.

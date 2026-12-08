# r01 change log: Matthews Hall (MTHW), massing_matthews_hall_mthw_9326885

- Base: first-pass asset, SHA-256 `ce113b68201797cc1126c96424680ffb46daa86d72a49d3774968359ba16ff69` (one shell mesh, no AssetRoot).
- r01 asset SHA-256: see `r01/fresh_open.json` (filled in after the build; also in `status.json`).
- Builder: `modular/buildings/second_pass/build_massing_matthews_hall_mthw_9326885_second_pass.py` (frozen copy in the
  cache as `build_r01.py`). It replaces the first-pass shell with a new exterior built on `scripts/second_pass/sp_kit.py`.
- Evidence: dossier `research/second_pass/buildings/massing_matthews_hall_mthw_9326885/README.md` (research lead; commits
  9d2d0c79, ad81906c = answer 1, 2213a136 = answer 2, 72377119 = answer 3, 4097d78e = answer 4; sections cited as D<x>, answers as A2 / A3 / A4), reference photos S01-S21
  in `second_pass/sources/`, GIS FID 235, and the modeler's own measurements on those photos (method below).
- Express-lane dry run of this builder (in memory, not saved), 20:18 EST, after adopting answer 4 (26 S eave consoles,
  portico 8.48): 39 meshes, 34580 faces, 47429 verts, 145 cutters, main wall 802 faces, 178 consoles (S 26, E 61, N 26,
  W 61, + 4 diagonal), roof top 17.911, same bounds as below; dsp_shifts [S +0.121 / -0.121, E1 +0.065, W1 -0.074,
  E2 0, W2 0, E3 +0.115, W3 -0.173, E4 0, W4 0] (log `.git/next30/logs/blender_<id>_20261207_201818_14952.log`).
  Then (20:21 EST) dentil teeth 0.134 tall hanging from the ovolo (A4(a); were 0.17) and the frieze relief top 4.77
  (A4(b); was 4.78); express dry run of that state 21:21 EST: exit 0, identical counts / bounds / dsp_shifts (log
  `.git/next30/logs/blender_<id>_20261207_212136_39224.log`).
- 21:28-21:34 EST, while the r01 job was still waiting in the main queue (build step not started), three detail fixes
  found on numpy z-buffer previews of a geometry probe (`tools/geom_preview.py`; previews are not evidence):
  (1) S basement louvers: the 0.10 recess back showed cut brick between the slats, and 0.02 strips of bare brick showed
  either side (water table gap u +-0.48, cut +-0.46). Added a dark back plate (`dark`), stone jambs and 0.01 stone reveal
  linings, and a white centre stile (dossier README 'white 2-panel louver'). (2) S portico scroll header: the vine and
  rosettes used `metal` (40,40,42) on the `door` ground (36,36,38), so they could not be seen. They now use a new
  `bronze` (100,86,70), EST from the S01 portico crop (header scrolls, lightest 15% of pixels ~(96,83,71); ground,
  darkest 30% ~(22,11,4)); vine bar 0.024 (was 0.018), rosettes r 0.034 (was 0.03), EST. Express dry run 21:33 EST:
  exit 0, 41 meshes (new `MTHW_Main_Bronze` 2058 faces, `MTHW_Main_Dark` 12), 34676 faces, 47557 verts, same cutters /
  main wall / consoles / bounds / dsp_shifts (log `.git/next30/logs/blender_<id>_20261207_213356_30392.log`). The
  cache copy is `scratch/build_good_a4c.py`.
- 21:50-21:55 EST, r01 build step still not started (queue position 8): N7 sign fix, found on preview `pv6_e_n7`. The
  old sign (P 0.19 + text 0.15, ~1.2 m wide) sat behind the transom's vertical centre bar and read "Matt|ews Hall". It
  is now ~0.57 m wide (P 0.11 + text 0.085) at z 2.63, centred on the door, 0.002 in front of the bar face; size and
  height MEASURED(S10, method below), font EST. Express dry run 21:54 EST: exit 0, 41 meshes, 34676 faces, 47557 verts,
  same cutters / main wall / consoles / bounds / dsp_shifts (log
  `.git/next30/logs/blender_<id>_20261207_215408_37292.log`); preview `pv7_e_n7` reads "P Matthews Hall" unbroken. The
  cache copy is `scratch/build_good_a4d.py`.
- 22:00 EST, r01 build step still not started (queue position 8): East portal and arch window brought in line with
  research answer 3 (72377119), which r01 had missed (it still used A2 / D3.1 values there). Portal: cornice top 5.73
  -> 5.38 (A3: 5.38-5.50, abutting the belt, so the belt top now shows above it as on the S portico); order heights
  as the A3 S portico (capitals 3.54-3.98, architrave 3.98-4.32, frieze 4.32-4.91, cornice 4.91-5.38; were
  3.65-4.08 / 4.08-4.46 / 4.46-5.23 / 5.23-5.73), frieze reliefs re-centred (4.445-4.785). The 0.29 m brick strip
  between the door tops (3.79) and the old soffit (4.08), seen on preview `pv6_e_portal`, is replaced by a limestone
  back wall to the 3.98 soffit with stone door reveals (EST, as the A3 S portico). Arch: glazing bottom 6.65 -> 6.60
  on a limestone slip sill 6.48-6.60 (A3; was 6.49-6.65). Express dry run 22:00 EST: exit 0, 41 meshes, 34760 faces
  (+84 = 14 stone boxes), 47669 verts, same cutters / main wall / consoles / bounds / dsp_shifts (log
  `.git/next30/logs/blender_<id>_20261207_220025_3152.log`); preview `pv7_e_portal` shows the stone lintel, the
  capitals under a 3.98 soffit and the belt above the cap. The cache copy is `scratch/build_good_a4e.py`.
- 22:08-22:14 EST, r01 build step still not started (queue position 7): pale blinds behind the glass. S01, S10 and S12
  show mostly pale panes, while the r01 glass (18,22,27, specular) renders near-black under the sp_render sky. Pane
  medians, MEASURED with numpy on the photo pixels inside the sash (blue >= red): S01 pale panes (F2 bays 2-3, F3 bays
  2-4) (137,164,172), S01 F2 bay 1 (clear, dark) (55,74,72), S01 F2 bay 4 (154,162,158), S10 E F2/F3 (119,126,128),
  S12 E F2/F3 (127,149,138). New colour `shade` (128,146,146) = mean of the three photo medians, material
  `MTHW_SP_GlassShade` (same specular glass, pale). `window(shade=f)` gives the top fraction f of the glass plane that
  colour (dossier README line 208, A3: 'pale horizontal venetian blinds ... partial venetian-blind planes behind
  glass'). South face per the S01 crop `s01_winrows`: F1 bays 1 / 5 pale; F2 bay 1 clear, bays 2-5 pale (bays 4-5
  are clear panes that read pale from reflections and lit ceilings: drawn pale for tone); F3 bays 1 / 5 pale over the
  upper two tiers (0.63), bays 2-4 pale. Other faces EST: a fixed FNV-1a hash of (face, bay, floor) draws 62 of 91
  windows fully, 14 part-way (0.35-0.65) and leaves 15 clear. Arch window and doors stay dark glass. Express dry run
  22:11 EST: exit 0, 42 meshes (new `MTHW_Main_Shade`), 34856 faces (+96 = 16 split panes), 47797 verts, same
  cutters / main wall / consoles / bounds / dsp_shifts (log `.git/next30/logs/blender_<id>_20261207_221134_34820.log`);
  previews `pv8_s_shade` / `pv8_e_shade` show the pattern. The cache copy is `scratch/build_good_a4f.py`.
- 22:15 EST, r01 build step still not started (queue position 7): the E water table is now cut across the whole portal
  between the outer piers (as on the S portico) instead of only at the 3 doors; preview `pv7_e_portal` (before) showed
  0.08 bevel stubs at every door jamb, `pv8_e_portal` (after) shows a plain limestone back wall (EST). Express dry run
  22:15 EST: exit 0, 42 meshes, 34842 faces (-14 = 2 band segments), 47777 verts, same cutters / main wall / bounds
  (log `.git/next30/logs/blender_<id>_20261207_221538_7032.log`). The cache copy is `scratch/build_good_a4g.py`.
  This is the builder state the queued r01 build will run.
- Previous express-lane dry run of this builder (in memory, not saved), 19:35 EST (after adopting research answer 3, section
  below): 39 meshes, 34178 faces, 145 cutters, main wall 802 faces (fail-loud floor 5 x 145 = 725), 172 consoles, roof
  top 17.911, bounds (-241.340, -333.802, 0.000)..(-214.007, -255.916, 19.348) (min Y: portico now 1.95 + 0.27 deep;
  max X: the eave flare reaches 0.28 past the drip line); new mesh `MTHW_Main_RoofFlare` (16 faces); `MTHW_Eave_Trim`
  11704 faces (gutters), `MTHW_Eave_Coffer` 1000; leader shifts as `dsp_shifts` (summary line in the run_blender log;
  `r01/diag_build.json` lists the objects). Earlier dry runs: 19:08 EST 38 meshes / 32580 faces; 18:27 36 / 24372.

## What r01 builds
| Element | r01 | Label / source |
|---|---|---|
| Footprint | FID 235 ring, campus transform of the first pass; main quad v13-v12-v11-v2 is the roof drip line | MEASURED(GIS), D1.2 |
| Brick walls | 1.05 m inside the drip line, 0-14.25 m, American bond (5 stretcher + 1 header course). Brick lengths from GIS: S 23.708, E 56.281, N 23.939, W 56.382 | MEASURED(D1.2, D5, GIS) |
| Levels | water table 0-1.40 (bevel 1.22-1.40), F1 1.40-3.79, tablets 4.65-4.91, belt 5.13-5.73, F2 5.73-8.40 (sitting on the belt, no slip sills), 3F band 10.08-10.31, F3 10.31-12.81, bed mould 13.42-13.66, soffit 14.17, fascia top 14.30 | WT / F1 sill / F2 / belt bottom MEASURED(STACK), confirmed by A3 (WT 1.39-1.43, F1 head 3.82, F2 5.73-8.38, F3 head 12.80: all within 0.03); tablets MEASURED(A3); rest MEASURED(D2.2) |
| Roof | truncated hip 28.8 deg, slopes run 6.55 m to a flat membrane deck at 17.91 m; clay barrel tile, hip rolls, deck-edge metal | MEASURED(D2.2, D4, LiDAR S18); tile course 0.34 m EST |
| Band courses | belt 5.13-5.73 (top down: sill projecting 0.205 with a shadow line under it, bead row, recessed carved frieze, fillet, bottom band); 3F band 10.08-10.31 (top fascia 0.10, recessed dentil course, fillet); bed mould 13.42-13.66 (egg-and-dart, bead row, plain fascia). Carving is a UV-zone stone material `MTHW_SP_StoneCarved` (zero extra faces): diamond diaper 0.10 x 0.095 with block joints every 0.46 in the belt frieze, dentils 0.045 / 0.07 / 0.05 pitch, egg-and-dart 0.15 pitch | heights / projections MEASURED(D2.2); order and proportions MEASURED(S01 6x crops, S12); pitches EST from the same crops; section offsets EST |
| Eave | fascia 13.90-14.30 at the drip line; eave reach: clay-tile flare from 0.10 inside to 0.28 past the drip line (z 14.375 to 14.24, 0.05 thick, roof barrel UVs) over a hanging half-round gutter (r 0.085, axis 0.10 past the drip line at z 14.14, run 0.085 past each corner); coffered soffit; 174 single stepped consoles 0.22 wide, centres 0.24 from each corner at an even ~0.93 pitch (S 26 at 0.929, E 61 at 0.930, N 26 at 0.938, W 61 at 0.932) with a soffit rib each; one large diagonal console per corner; between consoles a square coffer frame + inscribed diamond (0.66 x 0.65, bars 0.035) and an ochre frieze panel ~0.57 x 0.22 (z 13.73-13.95) with a dark border | reach MEASURED(A3: +0.26-0.30 past FID 235, S10 52 px = 1.34 m from brick, S06, S15, S18), flare pitch / gutter size EST; consoles MEASURED(A4(e): 26 per S face at 0.93-0.96, first ~0.24 from the corner; own S01 run count 25 panels = 26 consoles) count / pitch / corner offset / panels (deviation 8); projection D4; console profile, widths, E/W/N phase EST |
| Roof equipment | green gable penthouse (walls to 18.60, 26.9 deg), white low hip skylight (18.15, 10.3 deg), hatch, 9 deck hoods + 1 on the E slope | D4 positions/heights; hood sizes and positions EST |
| Windows | olive-taupe sash, perimeter 0.06, mullion 0.095, rails 0.065, brick reveal 0.14; F1 2 lights x 2 tiers (rail at 0.50), F2 and F3 2 lights x 3 tiers (rail centres at 0.37 / 0.72 of the height from the sill); a 0.032 cross muntin in every light x tier, so 4 panes across and 2 pane rows per tier; pale blinds behind the glass (`shade`): S face per S01 (F2 bay 1 clear, F3 bays 1 / 5 upper two tiers only, the rest pale), other faces ~70 % fully drawn / ~15 % part / ~15 % clear by a fixed hash | MEASURED(D3.1, D3.2) sizes; tiers / muntins MEASURED(S01 bay 1, S12; re-read 19:35, deviation 9); muntin size EST; S blind states MEASURED(S01 crop), E / W / N pattern EST |
| Brick details | soldier-brick flat arches 0.34 tall, 0.10 (bottom) to 0.17 (top) wider than the opening each side, 0.014 proud, over every F1 and F2 window (S, E, W, N returns; not over F3, not over doors); tablets now show a soldier-brick infill at the back of the 0.03 recess | MEASURED(S01, S12, S21) presence and size; joint pattern EST |
| South face | 5 bays on a 3.99 m module centred on the face: 3.874 / 7.864 / 11.854 / 15.844 / 19.834; 1.89 m windows; F1 only at bays 1 and 5 with white louvers 0.92 x 0.32 (z 0.65-0.97; 5 slats + centre stile on a dark back plate, stone jambs / reveals) and 1.38 m soldier tablets | MEASURED(S01/S06) grid (A3 3.864 + 3.995 k agrees within 0.01); widths D3.1; louvers, tablets MEASURED(A3) |
| South portico | 7.614-16.094 (8.48 m) x 1.95 m to the pier / frieze face, cornice cap 0.27 beyond (2.22 deep); loggia floor 0-0.18. Each end: outer pier 0.53, recessed panel 0.31 with a blue-grey carved panel + rosette at 3.58-3.93, inner pier 0.51, wall pilaster 0.53 behind; plinths 0-0.24, attic bases 0.24-0.52, shafts from 0.52; Corinthian capitals 3.54-3.98 on all piers, pilasters and the 2 columns (0.46 at 10.779 / 12.929, axis 1.65 from the wall; plinth 0-0.24, two tori 0.24-0.52, tapered shaft 0.52-3.52). Entablature: 3-step architrave 3.98-4.32, frieze 4.32-4.91, dentil course 4.91-5.09 (118 front teeth 0.043 wide x 0.134 tall at 0.0719 pitch, plus corner and flank returns), ovolo / corona / cyma, cap top 5.38 (0.35 below the belt top, which shows above the portico roof). Blue-grey frieze reliefs 1.04 x 0.34 centred 0.68 from each end (round medallion r 0.145, two horn scrolls). Limestone back wall to 3.98 with stone door reveals; 3 soffit lights; lanterns 2.04-2.81 at 8.214 / 15.494. 3 double doors 1.62 at 9.704 / 11.854 / 14.004: leaves to 2.58 (glazed 0.36-2.40, diamond lattice), bar 2.58-2.68 with the centre-door sign (gold sheared P 0.11 + white "Matthews Hall" 0.09 at 2.63), diamond-lattice transom 2.68-3.46; one continuous pierced scroll header 3.46-3.68 across the loggia (dark ground, stone fillets, bronze-toned sine vine and rosettes, colour EST from the S01 crop). Downspouts 5.869 / 17.839, built at 5.990 / 17.718 (nudged 0.121 toward the centre to clear the 26-console rhythm; EST) | depth, order heights, door / header zones, lanterns MEASURED(A3: S01 3D fit + S02); width MEASURED(A3 8.48 +- 0.12 adopted; own S06 8.47-8.68, S01 perspective fit ~8.15, method below); door spacing MEASURED(S06; A3 2.14 / 1.60 agree within 0.01 / 0.02); pier group, relief size / position, dentil pitch MEASURED(own S01 crops, method below; A3 differs, deviation 7); ornament shapes EST |
| East face | 6 + portal + 8 bays, module 3.35, S corner 3.32 (centres 3.32..20.07), portal centre 25.16 (campus Y -306.21), N centres 30.25..53.70; windows 1.68 m; 1.20 m soldier tablets over the 13 F1 windows (A3; was 1.05) | MEASURED(D3.2 answer 1); FIT agrees to 0.03 m |
| N7 door | 50.35 m: 1.68 x 3.79 recessed double glazed door, leaves 0-2.36, bar 2.36-2.48, 2-pane transom 2.48-3.79; one-line sign just above the bar, in front of the transom's centre bar: gold sheared "P" (0.11) + white "Matthews Hall" (Bfont 0.085), ~0.57 m wide at z 2.63, centred on the door; water table stops at the opening | layout MEASURED(A2); bar, sign width / height MEASURED(S10, method below); font, letter shapes EST |
| East portal | 7.12 m between outer pier faces (21.60-28.72), 1.10 deep, outer piers 0.57, 2 round columns 0.45 at 25.16 +- 1.10 (0.85 from the wall), 0.48 wall pilasters behind them, cornice cap 7.50 (0.19 overhang); order heights as the A3 S portico: capitals 3.54-3.98, architrave 3.98-4.32, frieze 4.32-4.91, cornice 4.91-5.38 (belt top shows above it); limestone back wall to the 3.98 soffit with stone door reveals; 3 recessed double doors 1.56 at 23.00 / 25.16 / 27.32 (midway in each opening), transom bar 2.81-2.89, transom top 3.79; 3 small frieze reliefs 0.60 x 0.34 over the doors | plan MEASURED(A2); cornice top MEASURED(A3 5.38-5.50); order split = S order EST; back wall material, relief size, pilasters EST |
| East stair window | round head 2.90 m wide, limestone slip sill 6.48-6.60, glazing from 6.60, springline 10.68, glazed crown 12.13, limestone keystone 12.11-12.72 (0.36 m at the base), 3 columns x 4 tiers + radial fanlight; 3F band gapped | MEASURED(A2, A3) heights (A3 keystone base 12.22 on the brick intrados; kept on the 12.13 crown, 0.09); width D3.2; keystone width S11 |
| East downspouts | Y_local 5.00, 18.40, 31.92, 45.32, built at 5.065 / 18.400 / 32.035 / 45.320 (nudged +0.065 / 0 / +0.115 / 0 so each gooseneck clears the 0.93 console rhythm by 0.01 m; W mirror nudged -0.074 / 0 / -0.173 / 0 in its own u; S leaders +-0.121). Every leader steps out 0.20 in front of the belt (z 4.90-5.98); its gooseneck leaves the wall at 13.22-13.35 and runs under the fascia into the gutter (top 14.08) | positions MEASURED(D3.2 answer 1; FIT back-projection 4.92 / 31.93); nudge EST; belt jog MEASURED(S01 r_s01_beltL, S12) presence, offsets EST |
| West face | EST mirror of the east schedule with tablets on all 14 F1 windows; centre door 1.80 m (bar 2.81-2.89, top 3.79) with a flush limestone surround at Y_local 25.16; landing 3.5 x 2.15 m + 4 m ramp running south, 1.8 m wide, rail | D3.5 (S15 ortho, S21 trim); schedule and door heights EST (no modern W photo, A2) |
| North returns | one 1.68 m window column per floor at the NE (3.66 m, 0.99 piers) and NW (3.79 m) returns, same levels as the long faces, 1.20 m soldier tablet over each F1 window | MEASURED(A3 / S10) NE; NW EST mirror (A3); tablet width EST |
| North face over the wing | blank brick; dark metal junction penthouse X -231.85..-224.25, Y -275.35 (0.17 into the N wall)..-270.22, 10.06-13.17 + cap to 13.25 | MEASURED(A3: S18 LiDAR n=132, S15, S10) |
| North wing | flat roof, walls to 10.08, stone coping 10.08-10.28, EPDM deck; limestone water table 0-1.40 (bevel 1.24-1.40, 0.08 proud) continuous with the main block; coupled blind pairs 0.96 + 0.47 pier + 0.96 = 2.39 m: F1 1.40-3.55 dark frame + tan infill, F2 brick-backed recess 6.68-9.00 over a stone sill 6.56-6.68; pair centres Y -272.4 / -266.8 (E and W, F1 + F2) and -260.4 (E F2 above the projection; W F1 + F2); belt on the E wall to the NE projection, N end wall, W wall | heights, widths MEASURED(A3: S10 36.70 px/m, S04, S18); Y centres MEASURED(D3.4, S10); W wall EST mirror |
| NE projection | one storey, no openings, limestone water table 0-1.40, walls to 6.28, coping 6.28-6.48, membrane deck | MEASURED(D3.4, A3 S18); water table A3 (screened, EST) |
| Colours | sRGB photo estimates from D5 (brick 122/58/46, stone 208/200/184, frame 138/136/120, tile 146/78/62, ...), converted to linear; sign gold 196/160/80 EST; blind-backed glass 128/146/146 | MEASURED(D5); gold EST; blind colour MEASURED (mean of the S01 / S10 / S12 pane medians, photo sRGB) |

## Footprint check (no footprint regression)
- GIS FID 235 ring (14 vertices, `audit/matthews_hall_mthw_9326885/sources/feature_235_wgs84.json` through the builder's
  `campus_xy`, computed 21:50 EST): X -240.405..-214.287, Y -332.718..-256.121. No `local_bounds_m` in `buildings.json`.
- r01 (21:33 EST dry run): X -241.340..-214.007, Y -333.802..-255.916, Z 0..19.348. Main-block brick sits 1.05 inside the
  ring's drip-line quad; wing and NE projection walls stand on ring vertices v4-v9. What reaches past the ring: the
  W entrance landing (to X -241.34, 2.15 m from the brick; D3.5, S15), the eave flare / gutter (0.28 past the drip line;
  A3), the S portico (to Y -333.80, 2.22 from the brick; A3) and the wing belt sill on the N end wall (0.205 proud, to
  Y -255.916).
- The first-pass bounds (`baseline_next30/fresh_open.json`: X -240.885..-213.807, Y -337.383..-255.641, Z 0..11.95) are
  larger only because its builder added a 0.48 m slab eave and an invented 3.5 m portico + steps
  (`modular/buildings/build_massing_matthews_hall_mthw_9326885.py` lines 233-247) outside the ring; r01 replaces them
  with the measured eave reach and the A3 portico (1.95 + 0.27 cap).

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
- **N7 sign (S10).** Gridded crop `cache/<id>/scratch/v_s10_n7.jpg` (3.48x). Door jambs at x 301.4 / 369.5 -> 68 px for
  1.68 m = 40.5 px/m across. The light sign strip runs x 325.9-348.9 (23 px = 0.57 m), centre 337.4 vs door centre
  335.5 (0.05 m right: read as centred), y 745.4-750.3 -> z 2.56-2.69 on the 39.0 px/m vertical scale above. Built
  0.57 wide at z 2.63. At this size the letters blur into one strip, so the font and the P shape are EST.
- **Arch window (S11, superseded by A2).** Keystone crop `cache/<id>/scratch/s11_arch_zoom.jpg` gave a keystone 0.36 m
  wide at x 462-471; r01 uses A2's heights (spring 10.68, crown 12.13, keystone top 12.72).
- **S01 detail pass (18:00-18:25 EST).** S01 is 2048 x 1536, taken ~20 m south of the portico at ~1.6 m. Scales: portico
  front plane 68.25 px/m (portico 8.61 m from S06), wall plane ~61.6 px/m (ratio 1.108). Heights: wall plane z = 1.6 +
  (1132 - y) / 61.6 (horizon y ~1132), portico plane z = (1241 - y) / 68.25 (z 0 at y ~1241). Crops with source-pixel
  rulers (`cache/<id>/scratch/crop_ruler.py`): r_s01_entab, r_s01_beltL, r_s01_bay1, r_s01_f2win, r_s01_f3win,
  r_s12_f2heads. Results: windows 2 lights with a cross muntin in each light (4 panes across); F2 / F3 3 tiers with
  rails at 0.38 / 0.74 of the height, F1 2 tiers; F2 2.71 tall, F3 2.32 at 10.40-12.72 (r01 keeps D2.2 10.31-12.81:
  within the ~3 % scale uncertainty, ~0.3 m at z 12). Soldier flat arches over F1 and F2 (~0.36 tall, 0.10-0.17 wider
  each side), also on the S12 E F2 heads and S21 W F1; none over F3. Tablet z ~4.88-5.16, ~1.35 x 0.28 (r01 keeps
  D3.1 4.72-4.96, 1.15). Belt y 873-912 -> z ~5.17-5.80, 0.63 tall, with a running ornament in its middle ~0.34 (not
  modelled). Portico (2x crop, ~135.7 px/m): outer pier 0.53, recess 0.31, inner pier 0.51, wall pilaster 0.53, lantern
  centres 0.60 in from the portico ends at z 2.05-2.85 (D3.1 1.85-2.50); entablature split 25 / 34 / 41 % (architrave /
  frieze / cornice incl. dentils), dentils ~0.07 wide at ~0.13 pitch; frieze panels at 0.18-1.18 from each end, z
  ~4.58-4.96. Doors: leaves 0-2.65, glazing ~0.17-2.45 with diamond cells ~0.14 x 0.21, rail 2.65-2.78 with the sign on
  the centre door, transom 2.78-3.50 (cells ~0.18 x 0.25), frame top ~3.54, door spacing ~2.21 (2.15 from S06 kept,
  request 3), width 1.62 confirmed; porch floor flush with the plaza.
- **Band / eave detail pass (18:47-19:08 EST).** Same S01 scales (wall plane ~60-61.6 px/m at the belt, ~57-60 at the
  eave from the 3.99 m bay width in px at that height); crops `r_s01_belt6x`, `r_s01_band3_6x`, `r_s01_bed6x`,
  `r_s01_eave2x`, `r_s01_eaveSW3x` and S12 `r_s12_eave`. Belt (S01 y 868-911, S12 agrees), top down: projecting sill
  ~28 %, bead row ~19 %, incised diamond-lattice frieze ~33 % (cells ~0.08-0.10, block joints every ~28 px = 0.46 m),
  fillet + bottom band ~21 %; the leaders pass in front of the belt with a jog. 3F band (y 588-610): top fascia, shadow
  line, fine dentils (~4.2 px = 0.07 m pitch), fillet (linear z 10.04-10.40, D2.2 10.08-10.31 kept). Bed mould (y
  390-410): egg-and-dart (~9 px = 0.15 m pitch), bead row, plain fascia (D README line 79 also says egg-and-dart).
  Eave: single consoles at ~57.5 px = 0.956-0.967 m (4.17 per bay; drift ~12 px per bay against the windows), first
  console foot ~15 px = 0.25 m from the SW corner, console width 12-14 px = 0.21-0.24 m, one diagonal corner console,
  ochre frieze panels ~34 px = 0.57 m wide between console feet at z ~13.73-13.95 (deviation 8).
- **A3 cross-check (19:20-19:35 EST).** S01 2048 copy, portico front plane ~68.3-68.6 px/m (the lead's sheets use the
  4032 original: divide by ~1.97). Dentil row y 893-902 (`refs/r_s01_cornice5x.jpg`): numpy FFT over x 720-1280 gives
  a 4.89-5.0 px period, ~22 teeth in 112 px by eye -> pitch 0.072, tooth ~0.6 pitch = 0.043 (A3's 72 teeth in 400 px
  of the original would be a ~2.8 px period in the copy; the 5x crop does not show it). Frieze relief 71-72 x 22 px ->
  1.04-1.05 x 0.32-0.34, centre 46.5 px = 0.68 from the frieze end. End pier group ~92 px = 1.34 (r01 0.53 + 0.31 +
  0.51 = 1.35). Window tiers re-read on `r_s01_f2win` / `r_s01_f3win`: rail centres 0.371 / 0.717 and 0.361 / 0.707
  of the frame height from the sill (r01 0.37 / 0.72).
- **A4 pass (19:45-20:15 EST): S01 camera, portico width, console count.** S01 2048 copy: F1 window module 65.41 px/m
  (bay 1 / 5 centres x 483.0 / 1528.3), F3 brick corners x 300.4 / 1722.6 (59.99 px/m), F1 centre row y ~1073; a
  pinhole solve gives f ~1526 px (27 mm equivalent, iPhone 1x), distance ~23.8 m, tilt ~13.7 deg (EST fit). With that
  camera (POR_D 1.95) the portico width / 4-module ratio is 0.5865 for 8.61, 0.5777 for 8.48, 0.5620 for 8.25; the
  photo gives 579.4 / 1045.3 px = 0.5543 -> ~8.15 m. S06 at the wall-plane scale gives 8.93 m, i.e. 8.47-8.68 at the
  portico plane depending on the (unknown) camera distance; S15 ortho (5.33 cm/px) white band x 715-892 -> ~9.4
  (rough; A3 reads the cap as 9.00). Adopted A3's 8.48 +- 0.12, which lies inside this spread. Eave: an ochre-run scan
  of S01 rows 377-382 (numpy mask r > 55, g > 42, r - b > 28; panel colour ~(95-110, 77-92, 41-54)) finds 25 frieze
  panels (x 326-356 ... 1664-1691, pitch 55.6-55.8 px = ~0.94 m) = 26 consoles, the first console foot at the SW brick
  corner (x ~309); matches A4(e). S01 leaders at the F3 rows x 643.5 / 1369.5 -> u ~5.71 / 17.83; extrapolated to
  the frieze they sit at consoles (the real goosenecks pass under a console); r01 nudges them instead (EST). Relief
  ground in `refs/r_s01_cornice5x.jpg`: 10th-25th percentile of the panel (64-91, 75-100, 80-104), scrolls ~(179, 188,
  189); r01's `relief` (78, 92, 110) kept.

## Deviations from the dossier (with reasons)
1. **South grid, portico and doors** (D3.1: bays 2.90 + 4.475 k, portico 10.66 m, doors 1.82 m at 2.60). S01 and S06
   agree on module ~3.99, portico 8.48-8.61, doors ~1.62 at ~2.15 (method above). A3 now agrees (3.864 + 3.995 k, doors
   1.60 at 2.14, portico 8.48 +- 0.12); r01 uses A3's 8.48 and keeps its own 1.62 / 2.15 (within 0.02 / 0.01).
2. **Levels** (D2.2: water table 0.95, belt 5.23-5.73, F2 sill 6.65 on a slip sill, F2 head 9.24). Six photos show the
   F2 windows on the belt and the water table / F1 sill at ~1.40 (STACK). Resolved: A3 confirms both on 7 photos.
3. **East portal and arch**: A2 plan (7.12 m portal, 1.10 deep, 0.45 columns at +-1.10, 1.56 doors to 3.79) with A3's
   cornice top 5.38 and arch slip sill 6.48-6.60 / glazing 6.60 (arch spring 10.68, crown 12.13, keystone to 12.72).
   The r01-draft values (7.00 m, 0.60 deep, arch 10.65 / 12.10) and A2's 5.73 cornice top / 6.65 sill are gone.
4. **No east pavilion step.** Dossier answer 1 confirms the upper wall is flush; r01 has none.
5. **West landing** shortened to the D3.5 extents (landing to -308.0, ramp to -312.0) and centred on the EST west door.
6. **No chimney.** The 1923 photos (S04, S07) show a chimney / roof penthouse; D2/D4 say it is gone today.
7. **S portico order (A3 adopted, three own values kept).** r01 now uses A3's depth 1.95 (+0.27 cap), deck / bases
   0.24 / 0.52, capitals 3.54-3.98, architrave to 4.32, frieze to 4.91, dentil course to 5.09, cap top 5.38, doors
   2.58 / 2.68 / 3.46 with the scroll header 3.46-3.68, lanterns 2.04-2.81. Kept from own S01 crops (method above):
   end pier group 0.53 + 0.31 recess + 0.51 (A3 0.57 + 0.11 joint + 0.57), frieze reliefs 1.04 x 0.34 centred 0.68
   from the ends (A3 0.82 x 0.40 at 0.62), dentil pitch 0.072 / tooth 0.043 (A3 0.041 / 0.024). Resolved: A4 confirms
   all three on the 4032 original (pier group 1.34-1.35, relief 1.04-1.05 x 0.33 at 0.67-0.68, dentils 0.072 / 0.043,
   tooth height 0.134 now used).
8. **Eave consoles** (D4 / A3: 15 coffers / 16 bracket PAIRS at ~1.72 m on S, ~34 on E/W). The S01 crops show SINGLE
   consoles at ~0.96 m, the first ~0.25 m from the corner, one large diagonal console per corner, a square coffer with
   an inscribed diamond between consoles and an ochre frieze panel between the console feet (method above); S12 (E
   face) also shows single consoles (~0.9 m, low precision) and the panels. r01 follows the photos. Resolved: A4(e)
   confirms 26 single wall consoles on S at 0.93-0.96, first ~0.24 m from the corners, plus one diagonal per hip corner
   (r01 now 174 + 4).
9. **Window tiers.** A3 puts the F2 / F3 sash bars at equal thirds (6.61 / 7.50, 11.14 / 11.97); the S01 bay 1 crops
   give rail centres at 0.37 / 0.72 of the height (the bottom tier is the tallest in both). Resolved: A4(d) confirms
   0.371 / 0.717 (F2, S10 0.372 / 0.718) and 0.361-0.372 / 0.707-0.734 (F3).

## Uncertainties (also in Unverified of the final report)
- West face: schedule, downspouts, door and its heights are an EST mirror (A2: no modern west photo).
- North wing: W wall openings (A3 EST mirror, all 3 pairs on both floors), N end wall (blank, EST) and the NW return
  window column (A3 EST mirror) are not visible in any photo. The NE projection water table 0-1.40 is A3 text but its
  walls are screened by shrubs in S10 (EST).
- S portico: capital, leaf, volute, medallion, scroll and rinceau shapes are EST simplifications placed at their S01
  positions. The band carving (belt lattice, dentil rows, egg-and-dart) is a material pattern at the S01 positions;
  its pitches and the north-wing belt carving are EST. E / W / N console phase (same 0.24 corner offset, even pitch)
  and the leader nudges (<= 0.173 m) are EST. Eave flare pitch / thickness and gutter radius are EST.
- S11's apparent brick under F2 near the portal: A3 explains it as foliage + a lamp post + an interior blind (closed).
- Roof hood count/positions, bracket profile, E portal capitals and frieze reliefs, lettering font/size and the
  soldier-brick joint pattern (vertical joints, no radiating skewback joints) are EST.
- E portal: the split of its 1.40 m entablature (S portico order assumed) and the limestone back wall / reveals are
  EST; no photo resolves the area behind the columns (S07 is 1923 and blurred, S11 is screened by trees).
- Blinds: the state of each blind changes day to day. The S face copies S01; the E / W / N pattern is EST (hash), and
  the blinds are a flat pale colour on the glass plane (no slats).

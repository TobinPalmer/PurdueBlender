# PSYC second pass: discrepancy checklist

Status key: **resolved** (evidence decides), **interpretation** (reasoned choice, could be wrong), **estimate** (no direct evidence; plausible fill), **open** (unresolved, not modelled).

Frame and face names: see `reference_index.json` ("frame"). Source ids are the ones in `reference_index.json`.

## D1. The 2014 sign photo (PSYC-V2), P1 and building1.jpg show Peirce Hall, not PSYC: resolved

- PSYC-V2 shows the PSYC name sign in front of a 3-storey red-brick building with white multi-light punched windows. The same window family appears in PEIRCE-P1 (Purdue Events place photo of Peirce Hall) and in the department photo `building1.jpg` (k7_001 / w006 / w027; the department offices were in Peirce Hall).
- Every photo labelled as PSYC by the department itself (w001/w022 "Psychological Sciences Bldg (PSYC)", s7_001/w031 "Psychological Sciences Building (PSYC)", w004 `Building2.jpg`, k7_006 "building front", the k7_005 cartoon) shows a different vocabulary: red-brown brick ground floor with narrow slots, buff precast upper walls with two continuous window rows, plain brick 4th floor.
- The sign stands near the PSYC/Peirce junction (the stem joins the north end of Peirce Hall, Archives record 707), so a Peirce corner behind it is expected.
- **Decision:** the white multi-light windows are not modelled on PSYC. The dossier's V2-based "facade family" paragraph is superseded (dossier update, 2026-12-07).

## D2. w004 face assignment (north face, east part, from the NE): interpretation

- The left foreground is a full-height brick mass with recessed horizontal bands and a brick pier that projects from the face. The GIS ring has exactly one such jog: the corner pier at x 31.63-32.39 that projects 0.3 m north of the north face, next to the brick NE corner (east face x=32.38).
- The south-east corner (35.36, -3.32) has no pier or jog, and the stem/vestibule area interrupts the south side, so a south-face reading does not fit.
- Two wall lanterns about ten slot spacings apart sit on the precast just above the brick. The k7_005 cartoon of the north elevation shows two lanterns in the same place.
- About 13 even slot spacings are visible along a long face. That fits the 43 m north face at about 3.15 m spacing.
- **Model (r01 builder counts):** F1 brick on the north face with slot windows on the 3.15 m module: 14 evenly spaced positions along the 43 m face (1.2 m end margins, actual spacing 3.12 m). The two that fall in the main-door keep-clear zone (x = -8.0 ± 2.7 m) are skipped, so 12 slots are built. Two lanterns sit on the precast above the brick, about ten slot spacings apart (the k7_005 cartoon shows two in the same place). The brick NE corner and pier carry recessed horizontal bands. The slot size, spacing and lantern positions are estimates (see D9).

## D3. w001/w022 face assignment (north face, west part, from the north): interpretation

- The plain brick 4th floor rises behind the precast face, and its west edge lines up with the face's right-hand (west) corner.
- A south-face reading would put the 4th floor's east edge about 7.3 m in from the SE corner (LiDAR), so the edges would not line up.
- An east-face reading would show the NE strip and the corner pier. Neither is visible.

## D4. w004 shows solid precast above the brick, w001 shows two window rows: resolved (consistent)

- In w004 the band directly above the F1 brick (with the lantern) is the solid precast spandrel below the lower window row, and the lower row appears obliquely at the upper right as fin-like mullions.
- The upper row is hidden by foliage in w004.
- **Model:** a solid precast spandrel from about 4.06 m to 6.1 m, window rows with sills at about 6.1 and 9.6 m (1.55 m tall), solid precast between and above them up to the coping.

## D5. East, south and stem-east faces: estimate

- No photograph registered to these faces was found (Wayback, Commons, Purdue Events, e-Archives, KartaView, Flickr search; see the `research/fetch*_summary.json` files).
- They are modelled with the north-face vocabulary (F1 brick slots + precast spandrel + two window rows), which k7_006 and the cartoon suggest is the building's standard upper-floor type.
- Counts and positions on these faces are **estimates**. They follow the same 3.15 m slot and 2.8 m window-row modules.

## D6. West elevations: interpretation (main block) / low confidence (stem)

- s7_001 (1995, from the WSW) shows tall plain red-brick walls rising behind the 1-storey west wing's light fascia band.
- **Model:** the main block west face above the wing is brick and windowless. The stem west faces are brick too, with F1 slots only. Stem-west confidence is low.

## D7. Storey count (first pass had five above-grade levels): resolved

- The OEP page (2026-04-06) gives 4 storeys + basement: F1 two wings, F2-F3 one wing, F4 animal facility. GIS NUM_LEVELS=5 counts the basement.
- LiDAR heights fit 3 storeys to the main deck (12.6 m), a set-back 4th floor (17.0 m), a penthouse (about 20 m) and a 1-storey west wing (4.4 m).
- **r01:** the exterior shows exactly that.
- The first-pass interior slabs are kept (exterior-only rule). They sit behind opaque glazing material, so no slab line can show in a window. The builder clips or hides any interior part that would stick out of the new massing (counts in `r01/builder_report.json`).

## D8. Entrances: interpretation

- The OSM entrance nodes give positions: north main at x=-8.0, NE at (32.92, 21.5) on the NE corner east face, and the east faces of both vestibules.
- **Sizes are estimates:** main door 3.6 x 3.0 m in a stone surround; NE door 1.5 x 2.55 m; vestibule storefronts dark bronze (PSYC-V1 colour).

## D9. Wall lanterns, F1 slot size and spacing: estimate

- These come from w004 perspective scaling: about 0.6 x 2.3 m, sill about 1.25 m, spacing about 3.15 m.
- The native photo is 400 px wide, so expect +-15 %.

## D10. Colours: measured (photo medians, sRGB to linear) with estimate tolerance

- Precast: w004 (184,166,119) to (190,165,136), and the w001 spandrel (180,156,135). The model uses linear (0.50, 0.37, 0.26).
- Brick: w001 4th floor (122,87,85). PSYC-V1 shows dark red-brown brick. The model uses linear (0.22, 0.075, 0.05) with buff-grey mortar.
- Mullions: w001 (224,220,212), so the model uses linear (0.62, 0.60, 0.55).
- Photos are low resolution and old, so the colours are approximate.

## D11. LiDAR anomalies: open (not modelled)

- About 5 m returns outside the ring at x 33.5-39.5, y 22-27.5. They are not in the GIS footprint, probably trees or a small service structure. They are not modelled, which keeps the footprint unchanged.
- A 4.7 m return at about (0, 23.5), just inside the north face. It is a single-cell feature, possibly tree or overhang noise. It is not modelled.
- A -4.2 m pit at about (-22, 20) by the west wing's north side. It is probably a below-grade areaway or dock well. It is not modelled because no photo shows it.

## D12. East stair "fire chimney" (OEP): open

- No photo or LiDAR high point identifies it. It is not modelled.

## D13. Footprint: resolved

- The GIS ring is used unchanged.
- The first-pass detail extended about 2.6 m south of the ring. r01's exterior shell follows the ring; see the bounds in `r01/fresh_open_check.json`.

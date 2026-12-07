# Lawson Computer Science Building (LWSN): exterior facade schedule

Second pass, Rossen batch, exterior-only mode (brief 1.6). Written 2026-12-07.

**Frame.** Local metres: +X east, +Y north, origin at the manifest placement origin (campus -282.5, 44.0).
**Footprint.** GIS ring `modular/buildings/target_buildings_gis.json["LWSN"]`.
**Heights.** All heights are above local grade z0 = 189.405 m NAVD88, from Indiana LiDAR tile in2018_29951885_12, aligned to the GIS (shift dx -2.50, dy -0.50, IoU 0.959).
**Status labels.** **M** = measured (GIS, LiDAR, plan scaling). **P** = read from photos (proportional reading, ±0.3 m). **E** = estimate (no direct evidence; plausible for the type and era and consistent with the other faces).

## 1. Levels and envelope

| Item | Value | Status |
|---|---|---|
| Grade (plaza and lawn) | 0.0 | M |
| L1 finished floor | 0.90 (about 7 risers at the SE entrance) | P/E |
| L2 finished floor | 5.10 | E (from the window rows and bow ledge) |
| L3 finished floor | 10.00 | E |
| Roof deck | 15.04–15.13 | M (LiDAR) |
| Typical brick parapet top | 15.76–15.87, modelled 15.85 | M |
| North end parapet (x -3.5..14.8) and SE brick block | 16.10–16.2 | M |
| Raised rooftop block (light precast, projecting cap) | top 18.62; x -11.5..+2.5, Y -30.5..+27.5, widening to x -15.5 for Y -30.5..-19.4 | M (LiDAR); walls and cap P (W23 zoom g) |
| North overrun | top 18.0; x -7.5..-1, Y 28..32 | M |
| Stone tower (SE) | top 17.1 incl. cornice; diagonal face 6.0 m wide, 3.76 m behind the SE diagonal | M (LiDAR) / P |
| SE terrace (Tolopka Terrace) paving | about 10.0 | M (LiDAR 10.7 mixed returns incl. the guard) |
| SE canopy top | 5.87 | M |
| West porch roof | 5.3; x -18..-13.3, Y 2.5..8 | M |
| SW vestibule roof | 4.25; x -17.1..-15.5, Y -33.5..-26 | M |
| North vestibule roof | 4.66; x 4.6..7.8, Y 40.6..42.1 | M / plan |

**Wall build-up (every brick face unless noted).**
- Light buff stone (cast stone) water table from 0 to about 1.2. It is about 1.5 on the south face beside the ramp.
- Red-brown running-bond brick with light grey mortar up to the parapet.
- Cast-stone belt course at the top of L1, about 3.9–4.7 (P: lawson-ext, W23 a, Flickr).
- Light grey/white metal parapet coping with a small overhang (P: W23 h, g).
- Lightning-rod air terminals on the parapets, the raised block and the tower (P: W23 h, g).
- Punched windows have cast-stone sill blocks about 0.35 m tall (P: W23 b, lawson-ext, Flickr). There are no stone bands between L2 and L3.

## 2. Window and opening schedule

Standard punched window, type **PW**:
- 1.08 m wide × 1.95 m tall, light (clear anodized or white) frame about 0.07 m;
- glass set back about 0.15 m;
- stone sill block 0.35 m tall, 0.05 m wider than the opening each side.

| Status | Source |
|---|---|
| P | W23 b: 85 × 140 px against a 2.9 m bay |
| P | lawson-ext east crop: about 0.36 of the 3.06 m bay |

### East face, north part (x ≈ 14.94–15.01, Y -0.73..35.5)
| Floor | Openings | Positions | Status |
|---|---|---|---|
| L3 | 11 × PW, sill 10.75, head 12.70 | Y = 32.6 − 3.1k, k = 0..10 (32.6 … 1.6). One per faculty office 3154F…3144C | M plan (11 offices) + P (Flickr counts 11) |
| L2 | 11 × PW, sill 5.95, head 7.90, aligned with L3 | same | P (Flickr, lawson-ext rows aligned) |
| L1 | 8 tall windows, 2.9 m wide; sill 1.0, head 3.9; 3 lights; transom at 3.25; light cast-stone surrounds; brick piers between | module 4.57 m (2 L1 windows per 3 upper bays), Y = 33.0 − 4.57j, j = 0..7 | P (lawson-ext far right, Flickr) / E (exact module) |

### NE stair tower (x 8.6..14.79, Y 35.5..40.55)
- Light cast-stone cladding, full height (P: Flickr and lawson-ext far right show a light vertical element at the north end of the east face).
- Set back 0.23 m from the east face (M: GIS jog at Y 35.5).
- Parapet 16.1 (M).
- One tall narrow glazed slot on the east face (E).

### Commons curtain wall (x 14.94 → 16.96 → 14.91, Y -0.73..-19.59)
- Curved, full height to about 15.4, with a brick parapet above.
- About 8 vertical mullion divisions across the curve and 5 transom rows. Dark blue-grey glass, light silver caps.
- Status: P (lawson-ext, W23 f, march1) / M (GIS curve).

### SE brick block, east face (x 14.66, Y -33.9..-19.6)
- Blank brick, with 3 short horizontal cast-stone bars near the middle height (P: lawson-ext).
- Parapet 16.1–16.2 (M).

### SE corner, pavilion and canopy (u/n frame: origin GIS point 50, t = (0.7085, 0.7062), n = (0.7062, −0.7085))
- **Pavilion, buff ashlar, L1–L2:**
  - flat 45° front face at n = 2.87, u 1.66–10.30 (8.6 m);
  - its side faces continue the south face (east to x 8.54) and the east face (south to y -36.24);
  - the wedge tips 51 (6.19, -42.33) and 44 (14.66, -33.89) are its back corners.
  - Status: M (GIS box front 47–48 at n 2.87) + P (lawson-ext, 2024 entrance photo, Flickr).
- **L2 front:**
  - band of 8 lights, 7.2 m wide, sill 6.0, head 7.5, light frames, blinds;
  - segmental-arch recessed panel above, spring 7.5, crown 8.65;
  - one narrow window on each side face (P).
- **Cornice and guard:** projecting moulded cornice 10.3–11.2; its top forms the terrace guard (P).
- **L1:**
  - flat storefront at the front face: two pairs of glass doors, sidelights, transom band, head about 4.2;
  - stone piers on the side faces with wall lanterns (P: 2024 photo confirms flat, not a drum).
- **Canopy:**
  - convex plan arc through (u −0.85, n 0.36), (5.98, 4.5) and (12.81, 0.36), R ≈ 7.7;
  - fascia 4.6–5.85, cast stone, downlights in the soffit;
  - raised letters "LAWSON COMPUTER SCIENCE BUILDING" (P: lawson-ext, Flickr, 2024);
  - the GIS box 46–49 is read as the canopy/landing projection (see the discrepancy checklist).
- **Steps:** about 7 risers from the plaza to L1, three central rail runs plus side rails, ramps along the south face, low planters (P).

### L3 around the SE terrace
- **Lounge 3114 east wall** (faces the terrace, x ≈ 4.9, Y -42.3..-36.7): one large window, 4 columns × 2 rows, sill about 11.0, head 13.6 (P: lawson-ext, Flickr south crop).
- **Tower** (front face from (4.79, -36.70) to (9.04, -32.47), top 17.1):
  - ashlar panels about 4 × 3;
  - deep moulded cornice about 1.2 m;
  - a glazed door/window strip about 3.6 m wide at the terrace (6 lights in the upper row) and 2 sconces (P: Flickr, W23 c and g; M: LiDAR top).
- **L3 north wall of the terrace** (Y ≈ -32.5, x 9.04..14.66): plain brick (P).

### South face (y ≈ -42.5, x -15.55..6.19)
- **L3 bow bay** (Faculty Meeting Rooms 3102A/B):
  - x -10.6..+0.3 (10.9 m), cantilevered;
  - plan arc projecting 0.3 m at the ends and 1.2 m at the centre;
  - 8 glass panels × 3 rows;
  - rows: bottom (dark spandrel) 10.20–10.97, middle with curtains 10.97–13.40, top 13.40–14.55;
  - cast-stone ledge 9.53–10.20 with a curved soffit;
  - brick above the bow to the coping (P: W23 b; M: L3 plan shows the curved wall).
- **L2:** 7 × PW, sill 5.95, head 7.75 (1.8 m), centres x = 2.5, -0.45, -3.4, -6.35, -9.3, -12.25, -15.0 (the last is E; it is outside W23 b) (P: W23 b, lawson-ext).
- **L1:**
  - brick, with a cast-stone frame zone x -9.85..-1.4 holding 2 storefront windows: x -8.55..-6.10 and -5.20..-2.35, 3 columns, transom + tall middle + bottom rows, sill about 1.1, head 3.9;
  - brick panels either side;
  - stone base to about 1.5;
  - belt 3.9–4.7;
  - 3 hemispherical silver wall sconces on the belt (P: W23 a, lawson-ext south crop).
- Ramp with steel pipe rails along the face rising east to the SE landing (P).

### West face (x ≈ -13.3, Y -19.36..40.6) and SW block (x -15.53, Y -42.5..-19.36). No photographs (gap).
- **L2, L3:** 19 × PW per floor, Y = 39.75 − 3.158k, k = 0..18. Sills and heads as on the east face. Status: E (positions from window marks on the posted plans; widths follow the photographed PW type, not the 1.83 m plan symbol).
- **L1, north group:** 8 × PW (sill 1.6, head 3.75) for offices 1179…1165: Y = 39.1, 36.3, 33.4, 30.3, 27.3, 24.4, 21.4, 17.8 (M plan / E size).
- **L1 solid wall** Y 15.8..8.0. **West porch** Y 2.5..8.0 out to x -18.0, roof 5.3, 2 piers, glass entrance doors in the wall at Y 5.3–7.7 (M plan + LiDAR / E detail).
- **L1, south group:** 7 × PW for offices 1147B…1123H: Y = 2.4, -1.0, -4.4, -7.3, -10.4, -13.4, -16.2 (M plan / E size).
- **SW block, west face:**
  - SW stair Y -19.5..-26: tall stair window (E);
  - SW vestibule Y -26..-33.5 out to x -17.1, roof 4.25, 2 door pairs (M plan, LiDAR);
  - L2 and L3 otherwise blank (plan).

### North face (y ≈ 40.6, x -13.2..14.8). No photographs (gap).
- **L1:** PW for offices 1183, 1185, 1187, 1189 at x = -5.45, -2.41, 0.57, 3.54 (sill 1.6, head 3.75), and 1179 at x -10.95 (M plan / E).
- **North vestibule** x 4.6..7.8 projecting to y 42.1: roof 4.66, glass double doors (M plan, LiDAR).
- **L2:** one corridor window, x 0.9–2.9 (M plan / E size).
- **L3:**
  - office 3183 window pair centred x -9.9;
  - corridor window x 1.0–4.2;
  - restrooms and stair blank (M plan / E size).
- **GIS north projection** x -3.0..0.96, y 40.6..42.27: drawn as a low element on the plans and not tall in LiDAR. Modelled as a 0.9 m brick exit landing with rails (E).

## 3. Materials and colours (linear RGB used in the model)

| Material | Value | Evidence |
|---|---|---|
| Brick | red-brown (0.24, 0.075, 0.05) with per-brick variation; mortar light grey (0.45, 0.43, 0.40); running bond, course 0.0677 m | W23 b, lawson-ext (P) |
| Cast stone / limestone | buff (0.62, 0.57, 0.47) | all photos (P) |
| Coping | light grey metal (0.60, 0.60, 0.58) | W23 h (P) |
| Window frames | clear anodized / white (0.55, 0.56, 0.57) | W23 b (P) |
| Glass | blue-grey, reflective, partly transmissive; curtains or blinds behind some lights | W23 b (P) |
| Canopy letters | bright metal | lawson-ext (P) |
| Rails | galvanized/stainless pipe | W23 a (P) |

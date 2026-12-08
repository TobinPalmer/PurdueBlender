# Forney Hall of Chemical Engineering (FRNY): second-pass dossier (Rossen batch)

- **Building id:** `massing_forney_hall_of_chemical_engineering_frny_d94ba3a` (queue rank 14)
- **Address:** 480 Stadium Mall Drive, Purdue University, West Lafayette, Indiana
- **Builds on:** the earlier bounded dossier `research/second_pass/buildings/forney_hall_of_chemical_engineering/README.md` (cited as **DOSSIER0**; read-only, not edited). That pass had only two photos (F01, F02) and left every face except the photographed one, plus the roof, levels and phases, "unobserved". This dossier closes most of those gaps with dated archive photos, LiDAR, aerial imagery and the Purdue campus database, and records what is still estimated.
- **Source register:** `audit/massing_forney_hall_of_chemical_engineering_frny_d94ba3a/second_pass/reference_index.json`. The source snapshots are in `.../second_pass/sources/`. Source IDs below (F01, P01, A425, D07, LIDAR, ...) refer to that index.
- **Companion files:** [coverage_matrix.md](coverage_matrix.md), [viewpoint_log.json](viewpoint_log.json), [discrepancy_checklist.md](discrepancy_checklist.md), [interior_layout.md](interior_layout.md).

**Labels used here:**
- **M (measured):** from GIS, LiDAR, or counted in photos.
- **D (derived):** photo proportions scaled to a measured length or height. Typically ±0.15 m.
- **E (estimate):** no direct evidence. Plausible for the type and era, and consistent with the exterior.

## 1. Identity and construction phases

| Phase | Facts | Sources |
| --- | --- | --- |
| 1938–40 original L-shaped building, called the "Chemical and Metallurgical Engineering" / Chemical Engineering Building | <ul><li>Architect Scholer Corp. (Walter Scholer); contractors Kettelhut / George A. Fuller Co.</li><li>80,596 sq ft.</li><li>P01 shows the "George A. Fuller Company" sign during construction; A428 shows the frame under construction.</li><li>The GIS historical feature 485 is this L.</li><li>Date: 1939 (GIS 485, School history) vs 1940 (2011–12 annual report); see DOSSIER0.</li></ul> | CAMPUSDB, P01, A428, GIS485, DOSSIER0 |
| 2002–04 addition | <ul><li>Schmidt Associates (architect), F.A. Wilhelm (contractor), $19.5M. The CAMPUSDB entry gives 177,971 sq ft for the whole building after the addition.</li><li>Five-storey addition with the 200-seat Dow multimedia auditorium (G140), classrooms, and the Robert T. Henson Atrium with multi-level balconies.</li><li>Dedicated 2004-10-22 (dedication plaque "Entra", 10/22/2004, in the campus DB); occupied January 2005.</li></ul> | CAMPUSDB, T02, T03, DOSSIER0 |
| 2004–06 MEP renovation; East Wing renovation 2014–16 | <ul><li>Interior and services work.</li><li>Every post-2004 photo (F01, F02, P02) shows the 1939 masonry, limestone and copper intact, with modern dark replacement windows.</li></ul> | CAMPUSDB, DOSSIER0, F01, F02, P02 |

**Boundary:** the FRNY building only (GIS feature 12). The Engineering Fountain balustrade, plaza, lamps and trees (F02 foreground) are site elements and are excluded.

## 2. Frames and footprint (M)

- **Placement:** manifest placement is identity. Local = campus XY in metres, z = 0 at grade. The LiDAR ground is 190.13 m NAVD88.
- **Building frame used by the builder:**
  - x′ runs along the SE facade, from the GIS S corner (−26.755, 193.22) to the E corner (17.182, 229.45). L = 56.948 m, bearing N50.5°E.
  - y′ runs along the SW facade, bearing N39.5°W, length 67.30 m.
  - campus = (Sx + C·x′ − S·y′, Sy + S·x′ + C·y′), with C = 0.77153 and S = 0.63620.
  - The SW facade is 0.23° out of square: x′ = 0.003953·y′.
  - **LiDAR-to-GIS/model registration (M):** `x′` agrees within `0–0.4 m` (`1939 SE-wing NE eave` LiDAR `57.75` = model `57.75`; `addition NE parapet` LiDAR `50.8` vs GIS12 `50.38`), while `y′` has a piecewise ortho-relief offset (`y′_LiDAR ≈ y′_model − 1.25 m` on the 1939 L; `y′_LiDAR ≈ y′_model − 0.75 m` on the 2004 addition: `NW parapet 61.65 vs 62.35`, `N tip 69.0 vs 69.77`). All plan coordinates below are stated in the **GIS/model frame**.
- **GIS 485 (1939 L):**
  - SW facade 67.30 m; SE facade 56.95 m.
  - SW wing depth 16.5 m at the NW head block. The SW wing is 12.6 m deep along most of its length; the SE wing is 16.74 m deep.
  - GIS 12 adds the 0.22–0.23 m central projection of the SW pavilion, from y′ 27.0 to 40.2.
- **GIS 12 (current):** the 2002–04 addition fills the inner corner of the L. It includes:
  - an E face at x′ 55.51 (y′ 16.74–29.69), then a set-back face at x′ 53.5;
  - a 9-segment **convex arc** (crescent) from (55.51, 29.69) to (55.84, 57.53);
  - a NW face at y′ 62.35 from x′ 19.9 to 50.3;
  - a **N tip** at x′ 42.56–50.28, y′ 62.35–69.77;
  - a **light-well notch** between the head block and the addition, x′ 16.75–19.9, y′ 50.74–62.35.
- **Area conflict in DOSSIER0, now resolved:** the GIS `Shape.STArea()` value of 6,261.1 m² is the planar area in Web Mercator (EPSG:3857). At latitude 40.43° N that projection inflates areas by sec²(40.43°) = 1.726, and 3,621.9 m² × 1.726 ≈ 6,252 m². The local ring area of 3,621.9 m² (OSM: 3,718 m²) is therefore the true footprint, and the STArea value is not a conflicting measurement.

## 3. Heights and roofs (M: LiDAR, USGS 2017 Indiana statewide, 0.5 m DSM minus ground; D08)

| Element | Height above grade | Status |
| --- | --- | --- |
| 1939 eave (top of copper gutter) & overhang | z = 15.9 m; perpendicular overhang 0.75 ± 0.15 m | M (LiDAR 0.10 m bins on tree-free SW face: roof returns end inside x′ = −0.60..−0.90 m, 0 returns beyond −1.00 m) |
| Cornice top / soffit | 15.40 / 15.45 m | D (F01 cornice band proportions scaled to the 15.9 m eave) |
| SW wing ridge (double-pitched, about 24°) | 18.6–18.66 m | M |
| Roof pitch, 1939 hips | about 24° | M (plane fit) |
| SE wing | Hipped outer slopes. Flat outer deck at 18.3 m; lower inner flat at 17.75–17.9 m (`y′ ≈ 13.5–16.7`) carrying low rooftop units at model `x′ 22–26, y′ 14–16` (19.0 m), `x′ 34–36, y′ 14–19` (19.5–19.6 m), and the 3-fan chiller bank at `x′ 44.5–48.0, y′ 13.5–16.0` (19.0 m). | M (LIDAR + D07) |
| NW head block | Hipped, ridge 18.66 m; recessed equipment well on NE half (D07) | M |
| Addition main roof & parapet coping | Deck **17.65 m** (p10 17.57, med 17.66, p90 17.74); NE/NW limestone parapet coping **18.45 m** (med 18.40, p90 18.49, p98 18.55) | M (LIDAR `ret==1` above z0 = 190.13 m; P03 coping; D07 white membrane) |
| Addition SE stair/elevator overrun | Deck **20.95–21.0 m**, east stone coping **21.1–21.3 m** at model `y′ = 16.74–24.9` (`x′ = 46.6–50.85` on `y′ 16.74–20.6`, `x′ = 47.75–50.85` on `y′ 20.6–24.9`); its red-brown brick east face projects **~0.45–0.50 m proud** (`x′ ≈ 50.85`) of the `50.38 m` NE wall plane and recessed curtain wall (P03 left edge; LiDAR 0.25 m bins `51.0–51.5` vs `50.5–51.0`) | M (LIDAR + aerial_z20 + P03) |
| Addition penthouses (model frame) | **Penthouse A (SE-central):** `x′ 25.9–47.75, y′ 20.6–28.0`, roof **22.9–23.0 m**, parapet **23.5–23.6 m**.<br>**Penthouse B (W-central):** `x′ 20.0–31.0, y′ 28.0–38.0`, roof **22.9 m**, parapet **23.5–23.6 m** (with `19.6–20.8 m` shoulder at `x′ 30–34, y′ 36–40`).<br>**Penthouse C (north):** `x′ 24.0–30.0, y′ 49.5–52.5`, roof **22.9 m**, parapet **23.5 m** (dark grey/black louvred cladding visible from NW in P02). | M (LIDAR, P02); E (louvre pitch) |
| Mechanical plenum, stacks & rooftop units (model frame) | **Plenum:** `x′ 16.8–25.9, y′ 20.8–28.0`, deck **25.7 m**, rim/stacks **26.4–26.6 m** (`3–4` thin exhaust stacks near pavilion axis in P02/F01).<br>**North white 3-fan bank:** `x′ 24.0–30.5, y′ 52.5–60.5` at **20.2–21.0 m** (D07, LIDAR).<br>**Low duct/chase:** `x′ 24–36, y′ 18.5–20.6` and `x′ 33.4–36.0, y′ 16.95–19.0` to **19.5 m**. | M |
| East 1-storey storefront vestibule | Deck **3.68 m**; brick parapet & plain smooth limestone coping **3.90–4.10 m** (7 single-return LiDAR laser shots at `4.09–4.10 m`, `max = 4.10 m`; ~0.10–0.12 m below crescent coping at `y′ = 29.69` in P03; storefront lintel at **2.58–3.08 m**, 4 brick courses below the adjacent 1939 `3.35 m` water table; **no raised parapet or sign band**) | M (LIDAR + P03) |
| Crescent (1-storey limestone drum) | Deck **3.70 m** (med 3.70); buff limestone coping **4.20–4.22 m** (`ZC ≈ 4.22 m` keeps the ~0.12 m step above the `4.10 m` vestibule coping in P03; LiDAR S-third `p98 = 4.15, max = 4.17 m`; white membrane deck in W02, D07) | M / D (LIDAR + P03 + W02) |
| N tip (1-storey brick service block) | Deck **5.06 m** (med 5.06); limestone parapet coping **5.65 m** (p90 5.63, p98 5.67; white membrane deck in W01, W02) | M (LIDAR + W01 + W02) |

**Roof materials & atrium skylight:**
- The 1939 hips are red-brown roofing (D07, P01). The exact material, flat clay tile vs architectural shingle, remains unverified (**E**).
- The hip caps, gutters and downspouts are copper with a green patina (F01, F02, P02).
- **Henson Atrium L-shaped roof deck & 5 skylight wells (model frame):** LIDAR (`400+` single-return points), **aerial_z20** and **I04** establish an **L-shaped** opaque flat atrium roof deck at **`z = 13.07 ± 0.08 m`**: narrow south leg **`x′ = 12.2–16.8, y′ = 16.9–28.0`** (beside the `26.4 m` plenum) stepping wider north of `y′ ≈ 28.0` to **`x′ = 12.2–19.9, y′ = 28.0–50.74`**, so the addition's upper west wall continues the light-well notch line **`x′ = 19.90`** (`GIS12[72–73]`) south to `y′ ≈ 28.0` (**I04** shows the atrium stepping wider in the background with side-by-side coffered skylight wells). Five raised skylight-well zones (`z = 14.1–14.8 m`, model `y′`): `x′ 12.2–16.8 / y′ 17.5–20.0` (14.8 m), `x′ 13.0–16.0 / y′ 24.0–27.5` (14.8 m, plus 14.2 m shoulder `y′ 21–23`), `x′ 13.0–19.0 / y′ 31.5–35.0` (14.6 m full-width ridge), `x′ 16.5–19.5 / y′ 36.5–40.0` (14.8 m east well), and `x′ 14.0–17.0 / y′ 40.0–46.0` (14.1–14.3 m west-centre pair). Inside (**I04**), the soffit meets the 1939 SW-wing brick wall at `z ≈ 12.0–12.2 m` above the `11.35 m` stone belt; former 1939 `F3` openings along `y′ = 17–50` are infilled.

## 4. Facade schedules (1939 building)

### 4.1 Common vertical grammar (D: F01 and F02 same-bay ruler crops scaled to the 15.9 m LiDAR eave; review_r01 ruler check, D09)

| Band or row | z (m) | Notes |
| --- | --- | --- |
| Dressed limestone base / lower water table | 0–1.00 | Continuous ~0.95–1.00 m buff limestone base course; **G windows sit directly on this band with no separate projecting sills** (F01, F02/D09) |
| G windows | 1.00–2.80, width 1.90 | 2 vertical lites below a shorter upper transom bar at ~2.30 (F01, F02) |
| Upper limestone water table | 3.35–3.75 | Continuous 0.40 m band (F01, F02, P01); stops at the SW arched portal and SE bay-8 entrance jambs |
| F1 windows | 4.35–6.75, width 1.95 | Projecting limestone sill; central mullion + shorter upper transom (~6.22), 2×2 unequal lites (F01 ruler crop) |
| Brick basket-weave spandrel panels | 6.95–8.20 | Recessed rectangular decorative-bond (basket-weave/header-group) panel (~7.06–8.09) inside a soldier/header brick frame (~6.95–8.20), **in the same warm red-brown field-brick colour** (low contrast in P02; NOT a dark diamond lattice; F01 5× crop) |
| F2 windows | 8.40–10.75, width 1.95 | Projecting limestone sill; central mullion + shorter upper transom (~10.23) |
| Lower thin limestone strip | 10.90–11.00 | Caps the brick pilasters (pilasters run 3.75–10.90 m, ~0.90 m wide × 0.10 m proud) |
| Brick dentil course | 11.00–11.25 | Field-brick dentils (~0.30 m pitch) between the two thin stone strips (F01 ruler crop) |
| Upper thin limestone strip | 11.25–11.35 | Continuous thin stone band above the dentils (replaces the earlier single thick belt) |
| Continuous limestone F3 sill course | 12.05–12.25 | Continuous stone sill band across all bays; **F3 windows sit directly on it with no separate sills** (F01 ruler crop) |
| F3 (attic) windows | 12.25–14.15, width 1.80 | Squarer; central mullion only (no transom) |
| Brick frieze with dentils | 14.35–14.75 | F01 zoom |
| Limestone cornice (bed, corona, cap) | 14.75–15.40 | Bed 14.75–14.95, corona 14.95–15.25 (projection ~0.30 m), cap 15.25–15.40 |
| Copper gutter / eave | 15.50–15.92 | Green patina |

- **Brickwork & windows:** warm red-brown running-bond brick with noticeable dark (flashed) headers and medium-dark mortar (F01 ruler crop, P02). Modern dark bronze/black replacement frames, recessed ~0.22 m, dark reflective glass in daylight.
- **Downspouts:** green-patinated copper. SW facade: near W and S corners (`y′ ≈ 1.0, 66.3`) and flanking the 3-bay pavilion (`y′ ≈ 26.9, 40.3`) (F01, A425, P02). SE facade: **no downspout at the S corner** (verified in F01 and F02); downspout near the NE corner (`x′ ≈ 56.0`).

### 4.2 Opening counts per face and floor (M: F01, F02/D09, P01/D01, P02, A425/D02, A427/D05, W03)

| Face (length) | Bays | G | F1 | F2 | F3 | Special |
| --- | --- | --- | --- | --- | --- | --- |
| **SW** (67.30 m), street facade | 17: 7 + 3-bay pavilion + 7 (spacing 3.617 m; pavilion 30.02 / 33.64 / 37.26) | 16 | 16 | 16 | 17 | <ul><li>Bay 9 = **main portal**: 3.42 m semicircular-arched opening through G+F1 (glazed double doors + arched fanlight), 4 recessed limestone orders, alternating voussoir ring, quoined jambs, 4 steps, metal rails.</li><li>**Carved limestone medallion** at F2 above the arch; F3 window above.</li><li>Pavilion bays 8 and 10 have eared limestone window surrounds; pavilion projects 0.22 m (GIS 12).</li></ul> |
| **SE** (56.95 m), facing Engineering Fountain | 15 at 3.559 m | 14 | 14 | 14 | 15 | <ul><li>Bay 8 = **SE entrance and stair bay** (calibrated in **D09** from F02 anchored on 3.75 m water table & 6.75 m F1 head, ±0.12 m): 5 steps to landing (~0.70–0.76 m) with **plain metal pipe handrails** and a cylindrical concrete planter to the right (**no stone cheek walls or domed finials** — D06 & D09 prove the three cross-hatched domed stone piers in F02 sit on the Engineering Fountain outer balustrade ring ~25–38 m S of Forney, outside the building boundary).</li><li>Paired **glazed dark-framed doors** (~1.70 m wide, z ~0.76–4.43 m, transom bar ~3.38 m) inside carved **limestone pilasters** (capitals ~4.40–4.59 m), entablature cornice (~5.18 m), **swan-neck scrolled broken pediment** (~5.18–5.88 m) and central **carved cartouche** (~5.88 m).</li><li>Black **wall lantern** mounted on brick right of right pilaster at z ~4.06–4.73 m (above the 3.75 m water table).</li><li>**Two half-landing glass-block stair windows**: F1 at z ~6.00–7.18 m (8×6 blocks in F02/D09) and F2 at z ~9.65–10.80 m (verified through spring catkins in F02/D09 and in A427/D05). F3 window above.</li></ul> |
| **NE end of the SE wing** (16.74 m, x′ = 56.95) | 5 (**E**) | 5 | 5 | 5 | 5 | **P03** shows the NE corner brick and 3.35–3.75 m limestone water table returning onto this face (`x′ = 55.51–56.95`). Full bay count is **E** (A246 is disqualified; see section 7). |
| **NW face of the head block** (16.5 m, y′ = 67.3) | 5 (2 **M**, 3 **E**) | 5 | 5 | 5 | 5 | **P02** shows the western 2 bays matching the 1939 4-row grammar; remaining 3 bays **E** by uniform bay spacing. |
| **NE face of the head block** (light-well notch, 16.6 m, x′ = 16.75) | 5 (**D/E**) | 5 | 5 | 5 | 5 | **W03** (`cam04` Feb 2003) and **W01** show the 4-row 1939 brick/limestone window grammar returning into the light-well notch; exact 5-bay count **D/E** from the 16.6 m length. |
| **Courtyard (atrium) face of the SW wing** (33.4 m, x′ = 12.2–12.6) | 9 (**M**, W03) | 8 + passage | 9 | 9 | 0 (infilled) | **M (W03, I04, LIDAR):** pre-addition webcam W03 shows 9 bays (`G–F3`); after the 2004 addition, **G, F1 and F2** open into the Henson Atrium (I04), while **F3** along `y′ = 17–50` was closed/bricked over when the `13.07 m` atrium roof deck & `~12.1 m` ceiling soffit were built against the wall above the `11.35 m` stone belt. |
| **Exposed N strip of 1939 SE-wing courtyard wall** (6.55 m, y′ = 16.74, x′ = 50.4–56.95) | 1–2 (of 12 pre-2002 bays) | 0 (inside vestibule) | 1–2 | 1–2 | 1–2 | **M/D (`cam03`, W03, aerial_z20, LIDAR):** topped by the **continuous 1939 24° hipped roof and 15.9 m copper gutter eave** (not a parapet; lower 6–10 m LiDAR multi-returns at x′ ~56 are oblique wall hits). Above the `4.10 m` East vestibule roof, 1–2 regular 1939 window bays (`F1, F2, F3`) remain exposed. |

## 5. 2002–04 addition (M/D: verified in P03, W01, W02, LIDAR, D07)

Ground and elevated photographs (**P03** from the Summer 2005 ChE Newsletter / Engineering Facilities page, and **W01–W02** from the Purdue ECN `cam04` webcam archive) together with 0.25 m LiDAR wall-step profiles establish the addition's exact wall planes, heights, and opening schedules:

- **Single coplanar 4-storey NE wall line (`x′ ≈ 50.4–50.6 m` across the entire `y′ = 16.74–62.35` length; M from LIDAR, GIS 12, aerial_z20, P03):**
  - LiDAR `H > 12 m` returns terminate sharply at `x′ = 50.4–51.0 m` along all three segments (`y′ = 17–29.5`, `30–57`, `57.5–62.3`), matching GIS 12 vertices `12[66]–12[67]` (`x′ = 50.38`) and the straight parapet shadow edge in `aerial_z20`. Both the East storefront vestibule (`x′ = 50.4–55.51`) and the limestone crescent (`x′ = 50.4–58.52`) are **1-storey projections** in front of this single 4-storey wall plane.
- **1-storey East entrance vestibule** (`x′ = 50.4–55.51, y′ = 16.74–29.69`, deck **3.68 m**, coping **4.10 m**; **P03, LIDAR**):
  - Projects ~5.1 m east of the 4-storey NE wall, set back 1.45 m from the 1939 SE-wing NE end (`x′ = 56.95`).
  - Red-brown brick, dressed buff limestone base course, plain smooth buff limestone coping at **3.90–4.10 m** (~0.10–0.12 m below the `4.22 m` crescent coping at `y′ = 29.69` in P03; no sign band or raised parapet — two ~5.0 m black lamp posts stand in the foreground of P03), and a **wide recessed dark bronze storefront entrance** (`y′ ≈ 19.15–27.75 m`, ~8.6 m wide, glazed double doors + sidelites + transoms to `2.58 m`) under a ~0.50 m buff **limestone lintel** (`z = 2.58–3.08 m`, 4 brick courses below the adjacent 1939 `3.35–3.75 m` water table in P03).
- **1-storey curved convex crescent drum** (`y′ = 29.69–57.52`, bowing east to `x′ = 58.52`, deck **3.70 m**, coping **4.20–4.22 m**; **P03, W02, LIDAR**):
  - Forms the curved NE ground-level shell/foyer concentric with the 200-seat **G140 Dow Auditorium** (I08; see `interior_layout.md` section 3: if the real auditorium rakes ~1.8 m below grade from a `G`-level rear crossover inside this `3.70 m` drum, that sunken pit is below grade and excluded under brief §1.5, so the model keeps the stage at `G` and uses the crescent as the single-storey `G`-level curved foyer entered from the East vestibule).
  - **Windowless curved buff-limestone ashlar wall** (**0 windows**): smooth ashlar base (~0.8 m), lower split-face projecting stringcourse, smooth limestone ashlar panels (~2.0 m), upper split-face stringcourse, smooth limestone frieze (~0.8 m), and split-face limestone coping (**4.20–4.22 m**) around a flat white membrane roof (W02). Returns west at `y′ = 57.52` to `x′ = 50.37` (W02).
- **4-storey main NE facade** (`x′ = 50.50 → 50.28, y′ = 16.74–62.35`, length 45.61 m, parapet coping **18.45 m**; **P03, W02, LIDAR**):
  - **Horizontal bay layout** (**D**, joint 3D camera solve on P03 including `0.22 m` window recess, `18.45 m` parapet coping, `4.10 m` vestibule coping, and `62.35 m` NE corner, mullion RMS **2.38 px**):
    1. **SE stair/elevator overrun corner pier** (`y′ = 16.74–17.85` on facade; overrun volume extends north behind curtain wall to `y′ = 24.9`): red-brown brick block projecting **~0.45–0.50 m proud** (`x′ ≈ 50.85`) of the NE wall plane and recessed curtain wall, rising to **21.1–21.3 m** (buff stone coping, white membrane deck; LIDAR, aerial_z20, P03 left edge).
    2. **South curtain wall** (`y′ ≈ 17.85–25.35`, width ~7.5 m / 24.5 ft): **4 columns wide** (~1.85 m / 6 ft per lite) dark bronze/black curtain wall rising from the vestibule deck (~3.7 m) to ~16.0 m, followed by a narrow **~0.18–0.20 m brick strip** (`y′ = 25.35–25.55`).
    3. **Wide bay 1** (`y′ = 25.55–28.70` opening, width **3.15 m** = 3 equal `1.05 m` lites with mullions at `26.60` & `27.65`; in P03 the `0.22 m` N brick reveal occludes ~0.16 m of glass at `28.54`): 3-lite window at F1 & F2, recessed field-colour **basket-weave brick spandrel** (`3×3` squares), and at F3 a **3-panel dark bronze vertical-blade mechanical louvre**; separated from Bay 2 by projecting brick pilaster `1|2` at `y′ ≈ 29.23–30.07`.
    4. **Single bays 2–9** (`8 bays` on a **3.966 m = 13 ft 0 in** structural pitch, window centres `y′_k = 31.99 + 3.966·k` for `k = 0..7`, i.e. `31.99 .. 59.75 m`, leaving a wider **2.60 m** north corner pier from Bay 9 centre to `62.35 m`; Bay 2 opening spans `31.01–32.95 m`): ~1.90–1.95 m wide 2-lite-with-transom windows framed by ~0.90–0.95 m projecting brick pilasters; **W02** confirms bays 8–9 (`y′ = 57.53–62.35`) sit over a **solid enclosed brick ground wall** (no exterior void).
  - **Calibrated vertical grammar on the `x′ ≈ 50.5` NE wall** (**D**, Euclidean pinhole solve on P03 anchored to the **18.45 m** LiDAR coping and 3.75/4.15 m stone bands, ±0.15 m):
    - **F1 windows:** **4.55–6.35 m** (transom ~5.82 m; clears the 3.68 m deck / 4.15 m foreground copings and sits above the **3.65 m** L1 slab)
    - **Basket-weave brick spandrels:** **6.80–8.65 m** (hides the **7.75 m** L2 slab)
    - **F2 limestone sills & windows:** sills **9.00–9.20 m**; windows **9.20–11.00 m** (transom ~10.42 m)
    - **Thick limestone belt course** (capping the `4.1–11.75 m` brick pilasters): **11.75–12.10 m**
    - **Plain brick spandrel:** **12.10–13.76 m** (hides the L3 slab, whether kept level at **11.75 m** with a high sill or stepped to **~12.4 m** under the higher lab roof; note I04 shows atrium balconies/bridges only at L1 and L2, with flush interior L3 windows looking into the skylight wells)
    - **Continuous limestone F3 sill band:** **13.76–14.00 m**
    - **F3 windows (bays 2–9) & 3-panel bronze louvre (bay 1):** **14.00–15.75 m** (transom ~15.20 m)
    - **Continuous limestone F3 head band:** **15.75–16.05 m**
    - **Plain brick parapet:** **16.05–18.00 m** (hides the **17.65 m** main roof deck); **limestone coping:** **18.00–18.45 m**.
- **4-storey main NW facade** (`y′ = 62.35, x′ = 19.90–50.27`, width 30.37 m, coping **18.45 m**; **W01, W02**):
  - **East ~60% (`x′ ≈ 31.0–50.27`, behind and east of the N tip):** **blind articulated brick wall with 0 windows**, divided by brick pilasters into **3 wide tall recessed brick bays** and crossed by continuous buff limestone horizontal bands plus the **18.45 m** parapet coping.
  - **West ~40% (`x′ ≈ 21.0–31.0`, beside the light-well notch):** **3-storey dark glazed curtain wall** (`G + F1 + F2`, `z ≈ 0–15.5 m`, 4 lites wide) lighting the open NW dog-leg stair and G014 high bay (I07).
  - **Light-well notch return** (`x′ = 19.90, y′ = 50.74–62.35`): unphotographed deep recess; brick/glazing **E**.
- **1-storey N tip service block** (`x′ = 42.56–50.28, y′ = 62.35–69.77`, deck **5.06 m**, coping **5.65 m**; **W01, W02, LIDAR**):
  - **Windowless red-brown brick block** on its NW (`y′ = 69.77`) and NE (`x′ = 50.28`) faces, articulated into 3 recessed brick panels on NW, with a continuous buff limestone frieze band (~4.5–4.7 m) below the **5.65 m** buff limestone parapet coping and white flat membrane roof. Service door on the SW/apron side (`x′ = 42.56`) is **E**.

## 6. Materials and colours

| Element | Observation | Source |
| --- | --- | --- |
| 1939 & 2004 brick | Warm red-brown running bond with dark flashed headers and medium-dark mortar; framed rectangular basket-weave spandrel panels and dentils in the **same field-brick colour** on both 1939 and 2004 wings | F01, F02, P02, P03 |
| Limestone | Light buff-grey Indiana limestone: 0–1.0 m base, 3.35–3.75 m water table, thin strips & F3 sill/head bands, cornice, portal orders/voussoirs, SE swan-neck pediment/cartouche, **entire 1-storey curved crescent ashlar drum**, and addition copings | F01, F02, D09, P03, W01 |
| Copper | Green patina: 1939 gutters, downspouts, hip caps | F01, F02, P02, D07 |
| Roof (1939) | Red-brown hips (tile vs shingle E); grey/tan flat inner SE deck at ~17.8 m | D07, P01 |
| Glazing & louvres | Dark bronze/black frames and curtain-wall mullions; dark reflective glass in daylight; dark bronze F3 mechanical louvre in addition NE wide bay 1 | F01, F02, P02, P03 |
| Addition roofs & penthouses | White membrane flat roofs (main, crescent, N tip); **dark grey/black** louvred penthouse (P02) and grey/tan central penthouses | D07, P02, W01, W02 |
| Interior | <ul><li>**Henson Atrium (I04, I05, I01, I03):** 1939 red-brick west wall with 9 bays of dark windows; cream horizontal-panel addition walls with **bright orange square accent piers** and gold/black hexagon cluster (I01, I05); cantilevered white-fascia balconies/bridges with steel posts, cable/glass guardrails and wood handrails (I04); cream/grey large-grid terrazzo floor; I03 Li Separations hex/banner display wall under ~3 m acoustic ceiling.</li><li>**Corridors (I02):** purple-painted wainscot, white pinboards with posters, framed art, dark VCT floor, 2×2/2×4 acoustic ceiling.</li><li>**G014 Unit Ops Lab (I06, I07; ChE YIP 2012–13 p. 51 & 2013–14 pp. 15–16):** off-white/cream painted CMU walls, medium-grey epoxy floor with yellow safety stripes, cream-painted steel mezzanine columns/beams supporting a central two-sided catwalk spine, straight medium-grey steel wall stair & grey guardrails with **woven wire-mesh panel infill**, black 3D Unistrut cages holding tall glass/stainless distillation columns, white-laminate bench tops with grey controller boxes, and powder-blue experiment boards.</li><li>**G140 Auditorium (I08):** curved raked tiers, continuous off-white fixed writing desks/modesty panels, dark upholstered chairs, 2 radial stepped aisles, cream drywall side walls with wood acoustic panels on the upper rear wall, and stepped white ceiling with radial linear fluorescent strips.</li></ul> | I01–I08 |

## 7. Conflicts and interpretation notes

- **A246 (resolved — disqualified):** the e-Archives print `pbuildings:246` (~20 bays with an off-centre white arched door) matches neither the 17/15-bay street faces nor the 12-bay pre-2002 SE-wing courtyard face now directly observed in **W03** (`cam04` Feb 2003). `A246` depicts another building and is **disqualified** (agreeing with `review_r01/viewpoint_coverage.json`).
- **F02 domed plaza piers vs SE entrance stair (resolved — site context):** **D06** and **D09** prove that the three cross-hatched domed stone piers in F02 belong to the Engineering Fountain outer concentric balustrade wall (~25–38 m south of Forney's SE facade), not to Forney's SE entrance steps (which have plain metal pipe handrails). Excluded under section 1 boundary rules.
- **Level count & below-grade exclusion:** GIS "6 levels" = B + G + 1 + 2 + 3 + penthouse. **B is fully below grade** (no basement windows or areaways on any photographed face: F01, F02, P02, P03, W01–W03) and is excluded from the model per the coordinator's 2026-12-07 `sp_render` ground-plane ruling (documented in `interior_layout.md` section 2).
- **Area figures:** Web Mercator `STArea` 6,261 m² = 3,621.9 m² true footprint × sec²(40.43°). Program areas (44,544–44,687 ASF addition; 47,110 ASF 1939 wing; ~96–100k GSF addition; 177,971 sq ft total) use different definitions.

## 8. Measured vs estimated summary

| Item | Status |
| --- | --- |
| Footprint, wing depths, pavilion projection, crescent arc, N tip, notch | **M** (GIS 12/485, OSM) |
| Eave (15.9 m), eave overhang (0.75 ± 0.15 m), ridges, pitch (24°), addition/penthouse/stack heights, 4 skylight wells | **M** (LIDAR, D07, aerial_z20) |
| 1939 SW (17 bays) & SE (15 bays) counts, courses, basket-weave spandrels, SW portal, SE swan-neck pediment & F1/F2 glass-block windows | **M / D** (F01, F02/D09, P01, P02, A425, A427) |
| 1939 SW-wing atrium wall (9 bays) & pre-2002 SE-wing courtyard wall (12 bays) | **M** (W03, I04) |
| 2004 addition NE facade (4-col curtain wall + 1 wide louvre/window bay + 8 single bays), E storefront vestibule, windowless buff-limestone crescent drum | **M / D** (P03, W02) |
| 2004 addition NW facade (3-bay blind brick east + 4-col stair curtain wall west) & windowless 1-storey N tip block | **M / D** (W01, W02) |
| Head-block NW (3 unseen bays), Head-block NE notch (5 bays), SE-wing NE end (bay count beyond corner), N-tip SW service door | **E** (grammar verified in P02, W03, P03) |
| 1939 hip roof material (clay tile vs shingle) | **E** (red-brown colour M) |
| Interior signature spaces (Henson Atrium, I03 display, G014 Unit Ops Lab, G140 Auditorium) & corridor finishes | **M** for architecture/finishes/seating/stairs (I01–I08); **E** for exact room partitions (no public floor plan) |

## 9. Gap register (remaining minor uncertainties)

| Gap | Tried | Effect / status |
| --- | --- | --- |
| Public architectural floor plans / evacuation maps | Live Purdue ChE kiosk URL (redirects), Wayback CDX/Availability APIs (`None` / 503), Purdue EHPS BEP pages (gated), 12 archived ChE reports/newsletters | Unobtainable publicly; interior room boundaries remain labelled estimates (**E**) anchored to CAMPUSDB, exterior bays, and interior photos I01–I08. |
| SE-wing NE end (`x′ = 56.95`) full bay count & deep light-well notch (`x′ = 16.75–19.9`) | Commons, e-Archives `pbuildings`, ChE PDFs, ECN webcams (`cam01–cam98`), Flickr search | Corner masonry/water-table verified in P03 and notch grammar in W03; exact obscured bay counts remain **E** (5 bays/floor). |
| 1939 hip roof exact material (flat tile vs shingle) | F01, F02, P01, P02, D07, aerial_z20 | Colour and hip geometry **M**; surface texture **E**. |

## 10. Source list

Full provenance, hashes and licences are in `audit/massing_forney_hall_of_chemical_engineering_frny_d94ba3a/second_pass/reference_index.json`:
- **Exterior photos:** F01, F02, P01, P02, **P03** (2005 ChE Newsletter / Engineering Facilities addition NE & limestone crescent), A425, A427, A428 (A246 disqualified), **W01–W03** (Purdue ECN `cam04` 2003–2004 archive of addition NW, N tip, crescent return, and 1939 courtyard).
- **Interior photos:** I01, I02, I03, **I04** (2007 Henson Atrium balconies/skylights/1939 wall), **I05** (2010–11 Henson Atrium lobby/orange pier/stair), **I06–I07** (2011–13 G014 Fox Unit Operations Lab stair, mezzanine & equipment cages), **I08** (2004 dedication inside G140 Dow Auditorium).
- **Derived crops and overlays:** D01–D08, **D09** (F02/D06 SE entrance calibration & plaza balustrade site-context proof).
- **Data & texts:** GIS485, GIS12, OSM way 117146497, LIDAR (USGS 2017), ESRI World Imagery, CAMPUSDB, ECN_WEBCAM, CHE_PUBS, T01–T03, DOSSIER0.

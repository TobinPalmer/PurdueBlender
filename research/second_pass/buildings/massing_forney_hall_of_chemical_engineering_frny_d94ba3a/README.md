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
| SE wing | Hipped outer slopes. A flat deck at 18.3 m on the outer part, with a lower inner flat at 17.75–17.9 m on the courtyard side carrying multiple rooftop units: x′ 21–27 (to 19.7 m), 33–37 (to 19.8 m), 45–51 (3-fan chiller bank in D07/aerial_z20, to 21.5 m). | M (LIDAR + D07) |
| NW head block | Hipped, ridge 18.66 m; recessed equipment well on NE half (D07) | M |
| Addition main roof | 17.0–17.5 m (white membrane; limestone parapet coping ~17.4 m) | M (LIDAR 17.5, P03 coping, D07 white membrane) |
| Addition penthouses | 23.0–23.9 m: dark grey/black louvred penthouse (P02) over y′ 47–56, x′ 23–32 (visible above SW bays 4–6 from W in P02); main central/SE penthouses over x′ 26–50, y′ 17–38 at 23.0–23.8 m | M (LIDAR heights/extents, P02 dark cladding); E (louvre blade pitch) |
| Mechanical plenum and stacks | Plenum x′ 17–26, y′ 17–29 to ~25–26.6 m; cluster of 3–4 thin exhaust stacks of varied height near the pavilion axis in P02/F01 (tops to 26.6 m); white 3-fan cluster around frame (27, 56.6) at 20.3–21.2 m (D07, LIDAR). | M |
| Crescent (1-storey limestone drum) | 4.4–4.6 m (LIDAR 3–5 m; white membrane deck behind limestone coping in P03, W02) | M / D |
| N tip (1-storey brick service block) | 6.4 m (LIDAR 5–7 m; white membrane deck behind limestone coping in W01, W02) | M |

**Roof materials & atrium skylight:**
- The 1939 hips are red-brown roofing (D07, P01). The exact material, flat clay tile vs architectural shingle, remains unverified (**E**).
- The hip caps, gutters and downspouts are copper with a green patina (F01, F02, P02).
- **Henson Atrium skylight strip** (x′ 12.6–16.8, y′ 16.9–50.7): aerial_z20, D07, LIDAR (2 m y′-bins) and interior view I04 show **four raised coffered skylight wells** (`z = 14.4–14.95 m` at y′ ≈ 17–19, 23–27, 31–35 and 39–45) set in a lower flat roof deck (`z ≈ 13.15–13.20 m` in the intervening bays y′ 19–23, 27–31, 35–39, 45–49). Representing the strip either as the four raised skylight wells or as a continuous low glazed strip at ~14.45–14.70 m preserves exterior silhouette below the 15.9 m eave.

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
| **Courtyard (atrium) face of the SW wing** (33.4 m, x′ = 12.2–13.1) | 9 (**M**, W03) | 8 + passage | 9 | 9 | 9 | **M (W03, I04):** pre-addition webcam W03 shows **9 regular window bays** along this 33.4 m wall (central ground passage + multi-pane windows preserved inside the Henson Atrium in I04). Pre-addition SE-wing courtyard wall (y′ = 16.74, 44.7 m) had 12 bays in W03 before the addition abutted it. |

## 5. 2002–04 addition (M/D: verified in P03, W01, W02, LIDAR, D07)

New ground and elevated photographs (**P03** from the Summer 2005 ChE Newsletter / Engineering Facilities page, and **W01–W02** from the Purdue ECN `cam04` webcam archive) establish the exterior architecture of the addition's NE face, East entrance vestibule, curved crescent drum, NW face, and N tip service block:

- **1-storey East entrance vestibule** (`x′ = 50.38–55.51, y′ = 16.74–29.69`, height ~4.4 m; **P03**):
  - Projects ~5.1 m east of the 4-storey main NE wall, abutting the 1939 SE wing (`x′ = 56.95`) with a 1.45 m setback.
  - Red-brown brick matching the 1939 wing, dressed buff limestone base course, smooth buff limestone parapet coping (~4.4 m), and a **wide recessed dark bronze storefront entrance** (~8.5 m wide, glazed double doors + sidelites + transoms) spanned by a thick (~0.5 m) buff **limestone lintel**.
- **1-storey curved convex crescent drum** (`y′ = 29.69–57.52`, bowing east to `x′ = 58.52`, height ~4.4–4.6 m; **P03, W02, D07**):
  - Encloses the curved rear tier shell of the 200-seat **G140 Dow Auditorium** (I08).
  - **Windowless curved buff-limestone ashlar wall** (NOT brick, and **0 windows**): smooth ashlar base (~0.8 m), lower split-face projecting stringcourse, tall smooth limestone ashlar panels (~2.0 m), upper split-face stringcourse, smooth limestone frieze (~0.8 m), and split-face limestone coping (~4.4–4.6 m) around a flat white membrane roof (W02). Terminates at `y′ = 57.52` returning west to `x′ = 50.37` (W02).
- **4-storey main NE facade** (`x′ = 50.38, y′ = 16.74–62.35`, parapet ~17.4 m; **P03, W02**):
  - **South curtain-wall zone** (`y′ ≈ 17.5–29.7`, rising above the 1-storey vestibule): full-height dark bronze/black **curtain wall, 4 columns wide × 6 transom rows high** (`z ≈ 4.4–17.0 m`), recessed slightly behind brick piers.
  - **North brick bay zone** (`y′ ≈ 29.7–62.35`, rising above the crescent roof and continuing across `y′ = 57.53–62.35` to the NE corner): **9 bays total = 1 wide 3-lite bay (south) + 8 single punched bays (north)**, separated by projecting brick pilasters (`z ≈ 4.4–10.95 m`):
    - **Wide bay 1:** F1 3-lite window (`z ≈ 4.4–6.75 m`), recessed field-colour **basket-weave brick spandrel** (`3×3` squares), F2 3-lite window on limestone sill (`z ≈ 8.4–10.75 m`), and at F3 a **3-panel dark bronze vertical-blade mechanical louvre** (`z ≈ 12.25–14.25 m`).
    - **Single bays 2–9 (8 bays):** F1 2-lite-with-transom window, recessed field-colour basket-weave brick spandrel, F2 2-lite-with-transom window on limestone sill, and F3 2-lite-with-transom window. **W02** confirms the northernmost bays (`y′ = 57.53–62.35`) sit over a **solid enclosed ground-floor wall** (no exterior void).
    - **Horizontal stone bands across all 9 brick bays:** continuous buff limestone belt capping the pilasters (~11.0–11.35 m), plain brick spandrel, continuous limestone F3 sill band (~12.1–12.3 m), continuous limestone F3 head/frieze band (~14.25–14.55 m), tall plain brick parapet, and continuous limestone parapet coping (~17.1–17.4 m).
- **4-storey main NW facade** (`y′ = 62.35, x′ = 19.90–50.27`, width 30.37 m; **W01, W02**):
  - **East ~60% (`x′ ≈ 31.0–50.27`, behind and east of the N tip):** **blind articulated brick wall with 0 windows**, divided by brick pilasters into **3 wide recessed brick bays** and crossed by **3 continuous buff limestone horizontal bands** plus the ~17.4 m limestone parapet coping.
  - **West ~40% (`x′ ≈ 21.0–31.0`, beside the light-well notch):** **full-height 4-lite dark glazed curtain wall** (`z ≈ 0–15.0 m`) lighting the open NW dog-leg stair (diagonal stringers visible in `cam04` Nov 2003) and the G014 high bay (I07).
  - **Light-well notch return** (`x′ = 19.90, y′ = 50.74–62.35`): unphotographed deep recess; brick/glazing **E**.
- **1-storey N tip service block** (`x′ = 42.56–50.28, y′ = 62.35–69.77`, height ~6.4 m; **W01, W02**):
  - **Windowless red-brown brick block** on its NW (`y′ = 69.77`) and NE (`x′ = 50.28`) faces, articulated into 3 recessed brick panels on NW, with a continuous buff limestone frieze band ~1.1 m below a buff limestone parapet coping and a white flat membrane roof. Service door on the SW/apron side (`x′ = 42.56`) is **E** (hidden behind the block in W01).

## 6. Materials and colours

| Element | Observation | Source |
| --- | --- | --- |
| 1939 & 2004 brick | Warm red-brown running bond with dark flashed headers and medium-dark mortar; framed rectangular basket-weave spandrel panels and dentils in the **same field-brick colour** on both 1939 and 2004 wings | F01, F02, P02, P03 |
| Limestone | Light buff-grey Indiana limestone: 0–1.0 m base, 3.35–3.75 m water table, thin strips & F3 sill/head bands, cornice, portal orders/voussoirs, SE swan-neck pediment/cartouche, **entire 1-storey curved crescent ashlar drum**, and addition copings | F01, F02, D09, P03, W01 |
| Copper | Green patina: 1939 gutters, downspouts, hip caps | F01, F02, P02, D07 |
| Roof (1939) | Red-brown hips (tile vs shingle E); grey/tan flat inner SE deck at ~17.8 m | D07, P01 |
| Glazing & louvres | Dark bronze/black frames and curtain-wall mullions; dark reflective glass in daylight; dark bronze F3 mechanical louvre in addition NE wide bay 1 | F01, F02, P02, P03 |
| Addition roofs & penthouses | White membrane flat roofs (main, crescent, N tip); **dark grey/black** louvred penthouse (P02) and grey/tan central penthouses | D07, P02, W01, W02 |
| Interior | <ul><li>**Henson Atrium (I04, I05, I01, I03):** 1939 red-brick west wall with 9 bays of dark windows; cream horizontal-panel addition walls with **bright orange square accent piers** and gold/black hexagon cluster (I01, I05); cantilevered white-fascia balconies/bridges with steel posts, cable/glass guardrails and wood handrails (I04); cream/grey large-grid terrazzo floor; I03 Li Separations hex/banner display wall under ~3 m acoustic ceiling.</li><li>**Corridors (I02):** purple-painted wainscot, white pinboards with posters, framed art, dark VCT floor, 2×2/2×4 acoustic ceiling.</li><li>**G014 Unit Ops Lab (I06, I07):** cream walls, grey concrete/epoxy floor, open grey steel mezzanine stair with vertical-baluster steel guardrails, black 3D Unistrut equipment cages with stainless/glass distillation columns.</li><li>**G140 Auditorium (I08):** curved raked tiers, continuous white fixed writing desks, dark upholstered chairs, 2 radial aisles, wood upper rear acoustic panels, stepped white ceiling.</li></ul> | I01–I08 |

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

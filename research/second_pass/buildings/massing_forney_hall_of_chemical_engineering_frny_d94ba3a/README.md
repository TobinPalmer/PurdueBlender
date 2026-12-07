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
| 1939 eave (top of copper gutter) | 15.9 m | M (LiDAR edge) |
| Cornice top / soffit | 15.40 / 15.45 m | D (F01 cornice band proportions scaled to the 15.9 m eave) |
| SW wing ridge (double-pitched, about 24°) | 18.6–18.66 m | M |
| Roof pitch, 1939 hips | about 24° | M (plane fit) |
| SE wing | Hipped outer slopes. A flat deck at 18.3 m on the outer part, with a lower inner flat at 17.75 m on the courtyard side, carrying rooftop units (D07 aerial: grey deck, units). | M |
| NW head block | Hipped, ridge 18.66 m | M |
| Addition main roof | 17.0–17.5 m (membrane; parapet top about 17.4) | M (LiDAR 17.5), white membrane per D07 |
| Addition penthouses | 22–23 m, three blocks with louvres | M (heights), E (louvre pattern) |
| Mechanical plenum and stacks | about 25 m; stacks to 26.5 m. A white fan cluster at frame (27, 56.6) appears in D07. | M |
| Crescent (arc strip) | 3–5 m; modelled 4.4 m | M |
| N tip | 5–7 m; modelled 6.4 m | M |

**Roof materials:**
- The 1939 hips are red-brown roofing (D07, P01). The material, clay tile or shingle, is unverified.
- The hip caps, gutters and downspouts are copper with a green patina (F01, F02, P02).
- The Henson Atrium skylight is visible in D07 as a glazed strip between the SW wing and the addition. Its pitch is E.

## 4. Facade schedules (1939 building)

### 4.1 Common vertical grammar (D: F01, P01, A425, A427, P02, scaled to the 15.9 m eave)

| Band or row | z (m) | Notes |
| --- | --- | --- |
| Limestone base course | 0–0.55 | Light limestone (F01) |
| G windows | sill 0.95, head 2.85, width 1.90 | 2 lights over transom at 2.30 |
| Limestone water table | 3.35–3.75 | Continuous (F01, P01) |
| F1 windows | 4.30–6.85, width 1.95 | Mullion, transom at 5.88, 2×3 lights (F01 zoom) |
| Brick diaper (basket-weave) spandrel panels | 6.95–8.18 | Recessed panels between F1 and F2 (F01 zoom, P02) |
| F2 windows | 8.35–10.85, width 1.95 | Transom at 9.90 |
| Brick dentil course and corbel | 10.93–11.15 | F01 zoom |
| Limestone belt | 11.15–11.55 | Caps the brick pilasters (pilasters run 3.75–11.15) |
| F3 (attic) windows | 12.40–14.30, width 1.80 | Squarer; mullion only |
| Brick frieze with dentils | 14.35–14.75 | F01 zoom |
| Limestone cornice (bed, corona, cap) | 14.75–15.40 | Projection up to 0.30 m |
| Copper gutter / eave | 15.5–15.9 | Green patina |

- **Windows:** modern black/bronze frames, recessed about 0.22 m. Limestone sills on every window.
- **Pilasters:** brick, about 0.9 m wide, projecting 0.10 m between bays (A425, D02).
- **Downspouts:** copper. They flank the SW pavilion, sit at the corners, and are spaced along the SE facade (F01, A425, P02).

### 4.2 Opening counts per face and floor (M: counted in P01/D01, A425/D02, A427/D05, F01, F02/D03)

| Face (length) | Bays | G | F1 | F2 | F3 | Special |
| --- | --- | --- | --- | --- | --- | --- |
| **SW** (67.30 m), street facade toward the W | 17: 7 + 3-bay pavilion + 7. Bay spacing 3.617 m; pavilion bays 30.02 / 33.64 / 37.26 | 16 | 16 | 16 | 17 | <ul><li>Bay 9 = **main portal**: 3.42 m semicircular-arched opening through G+F1, 4 recessed limestone orders, alternating voussoir ring, quoined jambs, 4 steps, rails.</li><li>A **carved limestone medallion** (not a window) sits at F2 above the arch (F01 zoom).</li><li>F3 window above the medallion.</li><li>Pavilion bays 8 and 10 have limestone window surrounds.</li><li>The pavilion projects 0.22 m (GIS 12).</li></ul> |
| **SE** (56.95 m), facing the Engineering Fountain plaza | 15 at 3.559 m | 14 | 14 | 14 | 15 | <ul><li>Bay 8 = **SE entrance and stair bay**: carved limestone surround with pilasters, broken scrolled pediment and cartouche, a lantern, 5 steps, rails (F02/D03).</li><li>Two glass-block stair windows at the half-landings (6.0–7.15 and 10.1–11.3).</li><li>F3 window in bay 8.</li></ul> |
| **NE end of the SE wing** (16.74 m) | 5 | 5 | 5 | 5 | 5 | Low confidence: interpreted from A246 (section 7). The NE end is partly masked by the addition junction. |
| **NW face of the head block** (16.5 m) | 5 | 5 | 5 | 5 | 5 | **E.** No photo. Same grammar assumed. |
| **NE face of the head block** (toward the light-well notch, 16.6 m) | 5 | 5 | 5 | 5 | 5 | **E.** No photo. |
| **Courtyard (atrium) face of the SW wing** | 8 openings per floor | 7 + main passage door | 8 | 8 | 8 | **E.** Now inside the Henson Atrium. The interior glazing faces the atrium. |

## 5. 2002–04 addition (mostly E: no ground photo of its own faces was found)

- **Measured:** footprint (GIS 12), heights (LiDAR) and roof colours (D07, white membrane).
- **Seen in photos:**
  - P02 and F01 show a dark louvred penthouse and exhaust stacks above the 1939 ridge.
  - D07 shows the stepped white roofs, penthouse blocks and fan cluster.
- **Estimated, consistent with the campus addition vocabulary:**
  - brick close in colour to the 1939 brick;
  - limestone bands continued at the 1939 water-table, belt and cornice levels;
  - aluminium-framed windows on the same four-row rhythm (G, F1, F2, F3/top);
  - a stone coping at 17.38 m.
- **Crescent:** a single-storey curved block (4.4 m) with a window per segment. Read as the auditorium foyer / lobby. **E.**
- **N tip:** a 6.4 m service block with a service door. **E.**
- **Henson Atrium:** a 4.2 m strip (x′ 12.6–16.8) between the SW wing's former courtyard wall and the addition, roofed with a glazed skylight (D07). LiDAR first returns over the strip lie mostly at 12–14.5 m, below the 15.9 m eave, so the skylight is modelled as a near-flat glazed mono-pitch from z 14.45 at the SW-wing side to 14.70 at the addition side, with mullions about every 1.5 m and a copper gutter on the 1939 side (**E**, consistent with LIDAR and D07). The atrium side of the addition has multi-level balcony glazing (T03 "multi-level balconies"). Balcony depth and spacing are E.

## 6. Materials and colours

| Element | Observation | Source |
| --- | --- | --- |
| 1939 brick | Red-brown, warm. Diaper/basket-weave panels and dentils in the same brick. | F01, F02, P02 |
| Limestone | Light buff-grey: base, water table, belt, cornice, portal orders and voussoirs, SE surround, sills | F01, F02 |
| Copper | Green patina: gutters, downspouts, hip caps | F01, F02, P02, D07 |
| Roof (1939) | Red-brown | D07, P01 |
| Windows | Dark bronze/black frames, mullion and transom, slightly reflective glass | F01, F02 |
| Addition roof | White membrane; grey penthouse panels, dark louvres | D07, P02 |
| Interior | <ul><li>Corridor with a purple-painted lower wall and a large white pinboard (I02).</li><li>Cream horizontal-panel wall with small gold and black hexagons and an orange pier (I01).</li><li>Research display of white hexagon tiles, black banners with a gold band, a Purdue P outline and the title "CHEMICAL ENGINEERING RESEARCH", with wood benches, under an acoustic ceiling about 3 m up (I03, at the 2023 dedication held in the Henson Atrium).</li></ul> | I01, I02, I03 |

## 7. Conflicts and interpretation notes

- **A246:** an e-Archives print titled "Chemical Engineering" shows a long plain facade (about 20 bays) with a white arched door near the far end and a short 5-bay return. That does not match the SW (17 bays plus portal) or SE (15 bays) street faces. It is read, with low confidence, as the pre-2002 courtyard face of the SE wing with the NE end, so it supports only the 5-bay NE end. It is not used for the street faces.
- **Level count:** the GIS says 6 levels, and the campus DB lists rooms on B, G, 1, 2, 3. The visible elevations show four window rows (G, F1, F2, F3) over a limestone base. B is below grade. With a penthouse, that makes the six GIS levels. "Five-storey addition" = B + G + 1 + 2 + 3. Consistent.
- **Addition area figures:** 44,687 ASF (Engineering facilities), about 96,000–100,000 GSF (news and newsletters), and 177,971 sq ft for the whole building (CAMPUSDB). These are different definitions; none is a footprint measurement.

## 8. Measured vs estimated summary

| Item | Status |
| --- | --- |
| Footprint, wing depths, pavilion projection, arc, N tip, notch | M (GIS 12/485, OSM corroboration) |
| Eave, ridge, pitch, addition and penthouse heights, stack tops | M (LiDAR) |
| Bay counts SW 17 / SE 15, portal and SE entrance positions | M (P01, A425, A427, F01, F02) |
| Window sizes, band levels, cornice profile | D (photo proportions scaled to measured heights and lengths) |
| NE end 5 bays | Low-confidence M (A246 interpretation) |
| Head-block NW and NE faces, atrium faces, all addition facade openings | E |
| Roof material of the 1939 hips (tile vs shingle) | E (colour M) |
| Interior | See interior_layout.md (room programme M from the campus DB; plan geometry E) |

## 9. Gap register (what would raise confidence)

| Gap | Tried | Would resolve |
| --- | --- | --- |
| Addition E face, crescent, N tip, NW face, notch: no ground photos | <ul><li>Commons, Purdue ChE news and facilities pages, e-Archives `pbuildings` (all Forney items reviewed), campus DB.</li><li>search_web returned no usable addition photos.</li></ul> | <ul><li>Ground photos from the Stadium Mall / Northwestern side.</li><li>Schmidt Associates portfolio images.</li><li>The 2004 dedication brochure (Archives UA 143, not digitised).</li></ul> |
| Head-block NW face | Same | A photo from the NW walk |
| Interior plans | Kiosk floor-map page now redirects (DOSSIER0) | Posted evacuation plans or room-finder maps |
| Atrium geometry | I03 (one view) | More Henson Atrium photos |
| Roof material | Aerial colour only | Close roof photo |

## 10. Source list

The full metadata is in reference_index.json. In summary:
- **Photos:**
  - F01 (Purdue Events), F02 (Commons, Okla201919, CC BY-SA 4.0, 2021-04-21)
  - P01 (ChE history, 1939–40), P02 (campus DB 253)
  - A425, A427, A246, A428 (Purdue e-Archives `pbuildings`)
  - I01, I02 (ChE "About" page interiors), I03 (Purdue Davidson School of ChE news photo of the 2023-04-14 Li Separations Area dedication, which the school reports was held in the Henson Atrium)
- **Derived crops and overlays:** D01–D08.
- **Data:** GIS485, GIS12, OSM way 117146497, LIDAR (USGS 2017), ESRI World Imagery, CAMPUSDB (collections.lib.purdue.edu/campus/buildings/253).
- **Texts:**
  - T01, WIEP student blog "My major's home" (2023), general description only: http://purduewiep.blogspot.com/2023/11/my-majors-home.html
  - T02, Purdue Engineering facilities: https://engineering.purdue.edu/Engr/AboutUs/Facilities
  - T03, Purdue news 2007-04-12: https://www.purdue.edu/uns/x/2007a/070412VarmaChe.html
  - DOSSIER0

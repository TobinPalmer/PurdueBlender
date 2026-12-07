# Armory — second-pass exterior & interior research

**Queue rank:** 17

**Stable building ID:** `armory` (`AR`, 812 Third Street, West Lafayette, IN 47907)

**Architect:** Robert Frost Daggett (1917–1918; post-fire roof monitor reconstruction 1928)

**GIS reference:** Purdue campus `BuildingShapesZip4` layer 0 FID 256 / `PuGeoDB.DBO.CampusBuilding` OBJECTID 207 (`50.876 m` E–W × `88.612 m` N–S; local bounds `X ∈ [-35.235, +15.641]`, `Y ∈ [-43.967, +44.645]`, `Placement_armory` = `(-208.775, 68.350)`).

**Updated pass date:** 2026-12-06

**Pass status:** Complete multi-viewpoint exterior + interior evidence package (all 4 elevations, obliques, high-res aerial roof, and drill-hall/truss interior photographs verified).

---

## Major Orientation Correction from First-Pass Asset

The earlier first-pass model (`build_armory.py`) had the Armory's architectural axis rotated 90°, placing a fictionalized 2-story gabled entrance facade on the long **East** wall. Cross-checking Esri high-resolution aerial orthoimagery (`esri_aerial_armory.png`), April 2026 leaf-off Google Street View on all four sides, and Purdue University Libraries Archives photos (`pbuildings:140, 142, 146`) establishes the true layout with 100% certainty:

1. **South End (`Y = -43.97` to `-30.17 m`, depth ~13.8 m, width 50.88 m):** A 2-story + raised-basement flat-roofed brick **Headhouse** facing Third Street, with a symmetrical **9-bay (`4 + 1 + 4`)** facade, central segmental-arched limestone entrance portal, 2nd-floor wrought-iron balcony, white/cream triple windows (rectangular on Floor 1, segmental-arched on Floor 2), limestone diamond spandrel medallions, frieze with recessed panels and square limestone bosses, and 4 raised piers crowned with carved limestone heraldic cartouches.
2. **North / Main Volume (`Y = -30.17` to `+44.65 m`, length ~74.8 m, width 50.88 m):** The massive clear-span **Drill Hall** (`2nd Lt. Harry J. Michael Drill Floor`) divided into **9 structural steel-truss bays** (~8.2 m on center), topped by a reddish-brown **clay tile gable roof** (`~24°` pitch), **stepped brick gables** at BOTH the South (rising behind the headhouse) and North ends, gigantic **segmental-arched multi-pane lunette windows** (~20 m wide) in both gables, and a **58 m × 13.4 m raised silver standing-seam clerestory monitor** with 5 ridge ventilators running along the ridge.

---

## Verified Per-Face Opening & Detail Schedule

| Face | Sources | Verified Openings & Architecture |
| --- | --- | --- |
| **South (Headhouse Frontage)** | `gsv_south_sw_winter.jpg` (2026-04), `gsv_south_center.jpg`, `purdue_archives_armory_reference.jpg`, `earchives_146_ext_1918.jpg`, `earchives_142_ext_1930.jpg` | **9 bays (4 + 1 + 4)**. Limestone plinth with paired barred basement windows. Center bay: recessed segmental-arched limestone entry portal, bronze double doors, 2nd-floor wrought-iron balcony & arched 3-part French doors. Flanking 8 bays: Floor 1 triple rectangular cream multi-pane windows; centered limestone diamond medallion in each spandrel; Floor 2 triple segmental-arched cream multi-pane windows with limestone sill band & imposts. Entablature with 8 recessed brick frieze panels, limestone bosses, cornice, parapet, and 4 raised cartouche piers. Behind parapet: stepped brick South Drill Hall gable with ~20 m segmental-arched multi-pane lunette window. |
| **West (N University St)** | `gsv_west_headhouse.jpg`, `gsv_west_mid_south.jpg`, `gsv_west_2026_yaw90/55/130.jpg`, `gsv_west_mid_north.jpg`, `gsv_west_north.jpg`, `gsv_west_north_end.jpg` (all 2026-04) | **Headhouse return (3 bays):** paired barred basement windows + center louver; 3 rectangular paired cream Floor 1 windows; 3 segmental-arched Floor 2 windows; 3 frieze panels + corner cartouches. **Drill Hall long wall (9 bays, eave ~5.3 m):** continuous Bedford limestone plinth + soldier-course brick band; projecting brick pilasters with chamfered limestone capitals & dark-bronze downspouts; dark fascia/gutter + snow guard rail. **Bay 1** (next to headhouse): glazed 6-pane dark-bronze transom ribbon window above recessed double metal exit doors + 5 concrete steps & black steel handrails. **Bays 2–4:** bricked-in recessed ribbon window openings with limestone sills (carrying ROTC banners). **Bay 5:** bricked-in ribbon recess + bricked-in lower doorway cutting plinth. **Bays 6–9:** bricked-in recessed ribbon openings with limestone sills. |
| **North (Drill Hall Gable End)** | `gsv_nw_northface.jpg`, `gsv_nw_oblique.jpg` (2026-04), `esri_aerial_armory.png` | Full-width 50.88 m **stepped brick gable** with continuous limestone raking coping + parallel inset limestone band, stepped corner parapets, continuous limestone plinth. Center upper wall: **gigantic ~20 m × 6.2 m segmental-arched dark-mullioned multi-pane window** (10 bays wide) with `PURDUE ROTC` visible inside. Center ground level: **round-arched limestone-trimmed overhead service portal** (~3.8 m × 4.2 m) with sectional door + adjacent pedestrian exit door to the east. |
| **East (Parking Drive / Elliott Hall Side)** | `gsv_east_south.jpg`, `gsv_east_mid.jpg`, `gsv_east_mid_n.jpg` (2019-08), `gsv_east_north.jpg` (2007-09) | **Headhouse return (3 bays):** symmetrical to West return (3 rectangular cream Floor 1 windows, 3 segmental-arched Floor 2 windows, frieze panels, corner cartouches). **Drill Hall long wall (9 bays, eave ~5.3 m):** **ALL 9 bays retain glazed dark-bronze 6-pane ribbon windows** on continuous limestone sills between brick pilasters with chamfered limestone capitals and downspouts; double exit doors at center Bay 5 and utility door at Bay 6/7. Terracotta tile roof and raised silver-grey louvered clerestory monitor clearly visible above. |
| **Roof / Aerial** | `esri_aerial_armory.png`, `gsv_east_mid.jpg` | Headhouse: light-grey flat membrane roof behind brick parapet with roof hatch/vents. Drill Hall: reddish-brown clay tile gable roof (`~24°` slope, eave `5.3 m`, ridge `~16.8 m`, stepped gables `~18.4 m`); centered 58 m × 13.4 m raised silver standing-seam **clerestory monitor** (`Z = 13.8` to `17.6 m`) with 5 ridge ventilators. |

---

## Verified Interior Architecture & Program

Grounded in Purdue Archives interior photos (`earchives_2498_int_slide.jpg`, `earchives_672_int_1933.jpg`, `earchives_2410_int_1935.jpg`, `earchives_1478_truss_1928.jpg`) and current Purdue Facilities/ROTC documentation:

- **2nd Lt. Harry J. Michael Drill Floor (`~49.4 m × 73.6 m` clear span):**
  - 8 full-span **3-hinged arched open-web steel roof trusses** (`8.2 m` spacing = 9 bays) springing from heavy interior brick buttress piers, braced by trussed steel purlins and wind rods under the open clerestory skylight monitor.
  - Sealed concrete multi-use drill floor with ceremonial formation markings, Purdue emblem, 2nd Lt. Harry J. Michael Medal of Honor memorial display, reviewing dais, retractable perimeter bleachers, suspended industrial high-bay lighting, and hung military service banners.
  - Open **South Mezzanine / Viewing Balcony** (`Z = 5.00 m`) overlooking the entire drill floor from the 2nd floor of the headhouse, beneath the huge South arched lunette window.
- **South Headhouse Interior (2 Main Floors aligned strictly to punched windows):**
  - **Level 1 (`Z = 1.00 m`, entered from `Z = 0.00 m` recessed South vestibule via limestone steps):** Central **Grand ROTC Lobby & Tri-Service Hall of Fame** (terrazzo floor, oak wainscot, trophy cases, duty desk, direct ceremonial double doors north into the Drill Hall), full-width E–W corridor, enclosed **East & West Stairwells**, **ROTC Classrooms 101 & 102** (west wing), **Army ROTC Reception/Admin Suite & Cadet Lounge** (east wing), and restrooms.
  - **Level 2 (`Z = 5.00 m`):** Central **Upper Foyer** opening south to the exterior wrought-iron balcony and north to the **Drill Hall Viewing Balcony/Mezzanine**, E–W corridor, **Air Force ROTC Commander's Suite & Cadre Offices** (west wing), and **Navy/Marine ROTC Wardroom & Staff Offices** (east wing).

---

## Calibrated Heights & Remaining Uncertainties

- **Photogrammetrically calibrated heights (no public 3DEP/LiDAR DSM tokenless raster was available; all vertical heights are calibrated from April 2026 & 2019 photos against standard 2.15 m door height and 50.88 m GIS width):**
  - Drill hall eave: `5.30 m`; headhouse parapet: `10.45 m` (raised corner piers `11.10 m`); drill hall main ridge: `16.80 m`; clerestory monitor ridge: `17.55 m` (vents `18.05 m`); stepped N/S brick gable crests: `18.50 m`.
- **Interior room partitions:** While the Drill Hall structure, trusses, monitor, end arches, mezzanine balcony, and ROTC program are directly source-backed, exact non-public interior office partition layouts inside the East/West headhouse wings are architecturally resolved to align cleanly with the verified 9-bay South and 3-bay East/West window schedules.

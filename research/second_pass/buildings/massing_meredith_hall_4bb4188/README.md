# Virginia C. Meredith Residence Hall (`MRDH`) — Second-Pass Architectural & Geospatial Dossier

- **Asset ID:** `massing_meredith_hall_4bb4188` (Rank 164)
- **Official Name:** Virginia C. Meredith Residence Hall (Purdue Building Abbreviation: `MRDH`)
- **Address:** 201 North Martin Jischke Drive, West Lafayette, IN 47906 (adjacent to First Street & North Martin Jischke Drive; companion hall Meredith South at 1225 First St sits directly south)
- **Coordinates (Campus World Frame):** `X = [-866.72, -766.28] m`, `Y = [-171.39, -70.59] m` (footprint centroid `≈ (-816.50, -121.00) m`; WGS84 `40.4263° N, 86.9233° W`)
- **Built / Opened:** Constructed 1950–1952; opened 1952 (originally designated **"Residence Hall X"** / **"X Hall"**)
- **Architect:** Walter Scholer & Associates (Purdue University campus architect)
- **Namesake:** Virginia Claypool Meredith (1848–1935), agricultural education & home economics pioneer and the first female member of Purdue University's Board of Trustees (appointed 1921).
- **Capacity & Occupancy:** Traditional all-female undergraduate residence hall housing ~620 residents.

---

## 1. Authoritative Geospatial & Structural Footprint (Purdue ArcGIS FID 253)

The building perimeter is preserved verbatim from the 20-vertex Purdue University BuildingShapes ArcGIS FeatureServer polygon (`FID 253`, `BLDG_ABBR = MRDH`, footprint area `3,810.57 m²`) extracted directly from the untouched pass-1 baseline (`baseline.blend`):

- **Plan Typology:** Iconic symmetrical **"X"-shaped residence hall** consisting of a central core (`~39.6 m E–W × 43.7 m N–S`) with four diagonal residential wings radiating at `±45° / ±135°` (**NW, NE, SW, SE**), each `~13.2 m` wide and `~40–45 m` long along the corridor sides.
- **West Main Entrance Pavilion (`v00–v01–v02–v03`):** The GIS footprint explicitly defines a `12.48 m` wide × `2.90 m` deep rectangular projection centered on the West core facade (`X = -834.34` to `-837.21`, `Y = -127.36` to `-114.88`), opening directly onto the broad West Front Lawn and **North Martin Jischke Drive** (Earhart Hall lies immediately across Martin Jischke Drive to the west at `X ≈ -911`).
- **Four Pocket Courtyards:** The X-plan creates four open lawn courts facing West (main front lawn), North (toward Third St / Wiley), East (toward Russell St / service & dining court), and South (toward First St / Meredith South).

### Exact 20-Vertex GIS Footprint Ring (CCW, Campus Meters)
| Index | X (m) | Y (m) | Segment Length (m) | Architectural Edge |
|---|---:|---:|---:|---|
| v00 | -834.31567 | -114.87198 | 2.898 | West Entrance Pavilion North Return |
| v01 | -837.21332 | -114.88099 | 12.479 | West Main Entrance Front Porch Facade |
| v02 | -837.18408 | -127.35967 | 2.837 | West Entrance Pavilion South Return |
| v03 | -834.34766 | -127.34207 | 2.519 | West Core South Shoulder |
| v04 | -834.38293 | -129.86107 | 45.264 | SW Wing NW-Facing Residential Facade |
| v05 | -866.21100 | -162.04561 | 13.230 | SW Wing Outer End Wall (Stairwell) |
| v06 | -856.84528 | -171.38948 | 39.457 | SW Wing SE-Facing Residential Facade |
| v07 | -829.22229 | -143.21469 | 24.968 | South Central Core Facade (Main Lounge) |
| v08 | -804.25708 | -142.81796 | 40.238 | SE Wing SW-Facing Residential Facade |
| v09 | -775.45959 | -170.92126 | 13.143 | SE Wing Outer End Wall (Stairwell) |
| v10 | -766.27618 | -161.51955 | 39.959 | SE Wing NE-Facing Residential Facade |
| v11 | -794.62274 | -133.35608 | 24.784 | East Central Core Facade (Dining / Kitchen) |
| v12 | -794.78802 | -108.57226 | 40.309 | NE Wing SE-Facing Residential Facade |
| v13 | -766.47516 | -79.88078 | 13.161 | NE Wing Outer End Wall (Stairwell) |
| v14 | -775.79224 | -70.58564 | 40.575 | NE Wing NW-Facing Residential Facade |
| v15 | -804.57104 | -99.18790 | 23.982 | North Central Core Facade (Music / Media / Study) |
| v16 | -828.55206 | -99.40050 | 40.401 | NW Wing NE-Facing Residential Facade |
| v17 | -857.38629 | -71.10228 | 13.306 | NW Wing Outer End Wall (Stairwell) |
| v18 | -866.72211 | -80.58307 | 45.574 | NW Wing SW-Facing Residential Facade |
| v19 | -834.31158 | -112.62321 | 2.249 | West Core North Shoulder |

---

## 2. Vertical Massing & Story Structure

Official Purdue housing documentation confirms Meredith Hall consists of **a basement, a ground floor, and floors 1 through 3** (explaining why OpenStreetMap lists `building:levels=4` above grade while Purdue GIS `NUM_LEVELS=5` counts the below-grade basement).

- **Foundation Skirt:** `Z = -0.20 m` to `0.00 m` (anchors cleanly into campus terrain without floating)
- **Floor 1 (Ground Floor / Level G):** `Z_FLR = 0.22 m` to `Z_CLG = 3.62 m` (`3.40 m` clear height for main lobby, lounges, retail dining, and ground-level wings)
- **Floor 2 (Level 1):** `Z_FLR = 3.94 m` to `Z_CLG = 7.04 m` (`3.10 m` clear height)
- **Floor 3 (Level 2):** `Z_FLR = 7.36 m` to `Z_CLG = 10.46 m` (`3.10 m` clear height)
- **Floor 4 (Level 3):** `Z_FLR = 10.78 m` to `Z_CLG = 13.88 m` (`3.10 m` clear height)
- **Flat Built-Up / EPDM Roof Deck:** `Z = 14.30 m`
- **Brick Parapet & Indiana Limestone Coping:** `Z = 14.30 m` to `15.30 m` (matches baseline roof envelope `15.20–15.66 m`)
- **Central Elevator Penthouse & Rooftop Mechanical Bulkhead:** Recessed over the central core, rising cleanly to `Z = 16.70 m` with matching brick, limestone coping, louvered intakes, and low wing-end stair/exhaust vents (`Z = 15.60 m`).

---

## 3. Exterior Architectural Character (1952 Walter Scholer Mid-Century Collegiate)

- **Primary Masonry:** Variegated mid-century Purdue red-brown brick with recessed mortar joints.
- **Indiana Limestone Accents:** Continuous ground plinth/water-table band, continuous floor-level horizontal limestone stringcourses and window sills, continuous roofline cornice band and parapet coping, and dressed limestone piers framing the West Entrance Porch and wing-end stairwells.
- **West Main Entrance Porch:** 1-story covered limestone-and-concrete front porch spanning the `12.48 m × 2.90 m` projecting West pavilion, featuring 4 limestone piers, broad front steps, recessed bronze-framed glazed vestibule doors, 3D mesh fascia signage (`MEREDITH HALL`), and **iconic Adirondack chairs** facing the front lawn. Above the porch roof, Floors 2–4 present large grouped vertical lounge windows overlooking Martin Jischke Drive.
- **Wing Fenestration:** Rhythmic double-room mid-century recessed 3-pane aluminum/cream-painted sash windows across all 4 wings and 4 stories, plus continuous tall vertical stairwell window ribbons centered on all 4 outer wing end walls.

---

## 4. Interior Architectural Program (All 4 Above-Grade Floors)

1. **Ground Floor (F1):**
   - **West Main Lobby & Front Desk:** Terrazzo flooring, L-shaped oak/limestone reception desk with monitors & mailroom cubbies, vestibule entry doors, welcome runner.
   - **South Grand Main Lounge:** Limestone fireplace hearth, mid-century sofas, armchairs, coffee tables, area rugs, bookshelves, potted plants.
   - **North Music/Piano Room & Media Lounge:** Upright/grand black piano with bench, acoustic wall paneling, widescreen TV lounge with sectional seating.
   - **East Dining Retail & Cafe (`Sushi Boss` / `1Bowl`) + Production Kitchenette:** Quarry tile floor, serving counter with display hood/sneeze guard, commercial prep counters, cafe tables & chairs along the sunny East windows.
   - **NW Wing Ground Amenities:** Student Laundry Room (front-load washers/dryers, folding counters) & Computer/Study Lab.
   - **SE Wing Ground Amenities:** Ground-floor TV Lounge & Community Kitchenette.
   - **Central Elevator Core (2 elevators) & Central Stairwell** + **4 Wing-End Egress Stairwells** + **Ground-floor Student Double Rooms & Wing Bathrooms**.
2. **Floors 2, 3, and 4 (F2–F4):**
   - **Central Hub:** Dual elevator lobby, central stairwell, **West Front-Lawn Overlook Lounge** (sofas, study bar), **North & South Group Study Lounges** (long oak study tables, whiteboards, bookshelves), and **East Kitchenette / Quiet Study Suites**.
   - **All 4 Radiating Residential Wings (NW, NE, SW, SE):** Double-loaded corridors (`2.20 m` wide) lined with furnished traditional double dorm rooms (~`3.3 m × 5.0 m`, reflecting Purdue's real 9'8" × 17' double room layout: twin/lofted wood beds, desks, desk chairs, built-in wardrobes, cozy bedding, ceiling fixtures) visible cleanly through every exterior window, plus **communal wing restrooms** (marble multi-sink vanities, mirrors, toilet stalls, tiled showers) and **wing-end staircases**.

---

## 5. Sources Referenced

1. **Purdue University BuildingShapes ArcGIS FeatureServer** — Feature `FID 253` (`BLDG_ABBR = MRDH`, Virginia C. Meredith Residence Hall), preserved via `audit/massing_meredith_hall_4bb4188/second_pass/baseline/baseline.blend`.
2. **Purdue University Residences — Meredith Hall** (`https://housing.purdue.edu/my-housing/options/residence-halls/meredith.html`) — Construction year (1952), Virginia Claypool Meredith history, X-shaped layout, traditional double room dimensions (9'8" × 17', 3'5" × 2'6" closets), community bathrooms, main lounge, piano/music room, media room, laundry, computer lab, Sushi Boss / 1Bowl ground-floor dining, front porch with Adirondack chairs and front lawn.
3. **Purdue University Emergency & Facility Documentation** — Confirmed building levels (basement, ground floor, floors 1–3; ~620 beds), ground-floor production kitchen/dining, central first-floor front desk, and NW/SE ground-floor lounges & laundry.
4. **OpenStreetMap Way 128488696** — Independent cross-check of 4 above-grade stories (`building:levels=4`) and address `201 N. Martin Jischke Drive`.

# George A. Hawkins Hall (`HAWK`) — Second-Pass Architectural Research Dossier

- **Building ID:** `massing_hawkins_hall_282335f`
- **Rank / Owner:** Rank 67 (Tobin-assigned)
- **Official Name:** George A. Hawkins Hall (`HAWK`; opened 1968 as Graduate House II / Graduate House West; renamed 1981)
- **Address:** 430 W. Wood Street, West Lafayette, IN 47906
- **GIS Reference:** Purdue BuildingShapes FeatureServer Layer 0, FID 83 (`BLDG_ABBR = HAWK`, `Extrution = 140 ft = 42.672 m`)
- **Asset / Collection:** `modular/buildings/massing_hawkins_hall_282335f.blend` / `Asset_massing_hawkins_hall_282335f`
- **Campus World Bounds (GIS FID 83):** `X ∈ [150.50, 200.96]` (`50.45 m`), `Y ∈ [-557.18, -461.29]` (`95.90 m`), `Z ∈ [0.00, 42.72 m]`
- **Local Architectural Frame:** Origin `(CX = 175.40, CY = -500.00)`, rotated **`+0.50°` CCW** (`THETA = math.radians(0.50)`).

---

## 1. Verified Massing, Wing Heights & Footprint Decomposition

Unlike the first-pass baseline (which erroneously extruded the curved SW entrance canopy up 10 full stories), multi-angle street-level photography (`sv_01..sv_14`, `purdue_hawkins_hero_exterior.jpg`) and high-resolution IndianaMap leaf-off orthophotography (`indianamap_hawkins_ortho.png`) establish four distinct architectural volumes on the exact 63-vertex GIS FID 83 footprint:

1. **Zone W — 10-Story West Wing (`u ∈ [-24.55, -7.48]`, `v ∈ [-7.10, +38.78]`, `17.07 × 45.88 m`, `z = 0.00..33.05 m`):**
   - Ground Floor (`F1`, `z = 0.00..4.10 m`) capped by a continuous pale Indiana limestone belt course (`z = 4.02..4.30 m`).
   - **9 residential upper floors** (`F2..F10`, `2.90 m` floor-to-floor -> `z = 4.10..30.20 m`), capped by an upper pale Indiana limestone belt course (`z = 30.20..30.42 m`).
   - **Mechanical Attic Frieze (`z = 30.42..32.85 m`)** with square recessed/protruding pale-aluminum exhaust louver panels aligned over every structural bay, topped by thin Indiana limestone parapet coping (`z = 32.85..33.05 m`) surrounding a **light-gray/white TPO flat roof membrane** (`z = 32.25 m`).
   - **Verified Bay Counts:**
     - **West (Sheetz St) Facade (`sv_05`, `sv_06`, `sv_04`, `sv_12`):** Wide blank red-brick shear-wall corner piers (`~6.0 m`) on both North and South ends (SW pier carries small raised metallic **`HAWKINS`** signage above the F1 belt course per `sv_12`), framing **8 single-window vertical bays** separated by slender projecting vertical brick pilasters (`0.42 × 0.10 m`) and **8 recessed square attic louvers**.
     - **North End Wall (`sv_06`):** **4 vertical window bays** + 4 recessed attic louvers.
     - **South End Wall (`sv_04`, `sv_11`, `sv_14`, `purdue_hawkins_hero_exterior.jpg`):** **4 vertical window bays** + **4 protruding angled pale-metal exhaust louver hoods** + Ground Floor 3-part dark-framed windows.
     - **East Courtyard Facade (`v ∈ [8.24, 38.78]`):** Wide NE blank brick pier + **6 vertical window bays** matching the `~4.23 m` bay module.

2. **Zone E — 13-Story East Wing (`u ∈ [+7.66, +22.98]`, `v ∈ [-57.25, +7.31]`, `15.32 × 64.56 m`, `z = 0.00..42.72 m`):**
   - Ground Floor (`F1`, `z = 0.00..4.10 m`) + continuous limestone belt course (`z = 4.02..4.30 m`).
   - **12 residential upper floors** (`F2..F13`, `2.90 m` floor-to-floor -> `z = 4.10..38.90 m`) + upper limestone belt course (`z = 38.90..39.12 m`).
   - **Mechanical Attic Frieze (`z = 39.12..42.50 m`)** + thin Indiana limestone parapet coping (`z = 42.50..42.72 m`) surrounding a **dark charcoal EPDM flat roof membrane** (`z = 41.80 m`) with clustered white rooftop equipment curbs/skylights on the north-central third, round exhaust fan, and east perimeter drains (`indianamap_hawkins_ortho.png`).
   - **Verified Bay Counts:**
     - **East (Grant St) Facade (`sv_03`, `sv_07`, `sv_09`):** Wide blank red-brick shear-wall corner piers (`~6.45 m`) on both South and North ends, framing **12 vertical window bays** separated by slender projecting brick pilasters + **12 protruding angled attic louver hoods**. Ground floor features the **SE Stairwell Exit** (`v ∈ [-50.76, -47.87]`, projecting to `u = +25.11`) with exterior concrete entry stairs, handrails, dark-bronze door, and thin cantilevered flat concrete canopy (`sv_03`), followed north by **8** vertical rectangular ground-floor windows.
     - **West (Circular Drive) Facade (`purdue_hawkins_hero_exterior.jpg`, `sv_02`, `sv_08`, `sv_11`):** Matching **12 vertical window bays** (`F2..F13`) + 12 recessed attic louver panels + wide SW blank brick pier + Ground Floor 3-part dark-framed windows & service door.
     - **South End Wall (`sv_03`, `sv_02`) & North End Wall:** **4 vertical window bays** (`F2..F13`) + 4 protruding angled attic exhaust hoods + Ground Floor 3-part windows.

3. **Zone C — Central Elevator Core Tower & 1-Story Main Entrance Lobby Pavilion:**
   - **1-Story South Main Lobby Pavilion (`u ∈ [-7.48, +7.66]`, `v ∈ [-8.77, -1.50]`, `z = 0.00..4.30 m`):** Recessed full-height bronze-framed glazed main entrance wall facing south onto the circular drive under the canopy, topped by a light-gray flat roof membrane (`indianamap_hawkins_ortho.png`) with 2 small exhaust vents.
   - **Central Elevator Core Tower (`u ∈ [-7.48, +7.66]`, `v ∈ [-1.50, +8.24]`, plus North Elevator Projection `u ∈ [-2.85, +3.02]`, `v ∈ [+8.24, +11.80]`):** Rises above the 10-story West Wing to `z ≈ 41.38 m` (just below the 13-story East Wing parapet per `sv_14_sw_central_core_tower.jpg` & `purdue_hawkins_hero_exterior.jpg`), featuring **3 vertical window columns** on its South face (Floors 2–12), a windowless brick elevator machine-room penthouse (`z = 38.90..41.20 m`), light-gray roof membrane, and the **triangular galvanized steel rooftop cellular/radio antenna mast rack** (`indianamap_hawkins_ortho.png`). Rear north ground exit opens onto the north service drive (matching OEP "front and back of the central area").

4. **Zone P — Iconic Mid-Century Modern Curved Concrete Porte-Cochere Canopy (`GIS v19..v58`, `z = 0.00..3.88 m`):**
   - Sweeping Y-shaped curved flat concrete slab canopy (`z = 3.55..3.88 m` with dark charcoal/bronze edge fascia and recessed soffit downlights) wrapping around the circular entrance turnaround drive (`sv_08`, `sv_11`, `sv_02`, `indianamap_hawkins_ortho.png`).
   - Supported by sculptural tapered & flared mid-century modern concrete mushroom/arch piers (`sv_08`, `sv_11`) with stone courtyard benches and low concrete entry curb beneath.

---

## 2. Materials & Finishes

- **Primary Masonry:** Warm variegated mid-century red-orange Purdue running-bond brick (`HAMP`/Purdue warm red-terracotta clinker tone, light-gray flush mortar) with true 4-face triplanar procedural mapping.
- **Trim & Copings:** Pale warm cream Indiana Bedford limestone continuous 1st-floor & upper-attic stringcourse belt bands, window sills, and thin parapet copings.
- **Canopy & Structural Base:** Warm architectural cast-in-place light-gray/buff exposed concrete on the curved porte-cochere slab & flared piers, SE stair & canopy, and perimeter water-table plinth; dark bronze/charcoal aluminum fascia trim on the curved canopy edge.
- **Fenestration:** Anodized silver/pewter aluminum 3-pane horizontal slider/hopper windows (residential floors, per `HAWK_double_desk.jpg` & `sv_05`) and dark anodized bronze aluminum 3-part windows & glazed double doors on Ground Floor (`sv_11`).
- **Roofs:** Light-gray TPO membrane on West Wing, Central Core, and 1-story Lobby Pavilion; dark charcoal EPDM membrane on 13-story East Wing (`indianamap_hawkins_ortho.png`).

---

## 3. Verified Interior Architecture & Program

Grounded directly in the **Purdue OEP Building Emergency Plan** (`purdue_oep_hawkins_emergency_plan_2026-10-26.html`), **Purdue University Residences Hawkins Hall page** (`purdue_residences_hawkins_2026-10-26.html`), and the **4 official dimensioned Hawkins Hall interior room layout photographs** (`HAWK_single.jpg`, `HAWK_double_bed.jpg`, `HAWK_single_desk.jpg`, `HAWK_double_desk.jpg`):

- **Vertical Circulation (exact OEP):** **4 central elevators** in the Central Core + **3 full-height stairwells** (**2 in the East Wing** at SE & NE ends, **1 in the West Wing** at NW end) + **4 ground-floor exits** (front & back of Central Core, SE East Wing exit, NW West Wing exit).
- **Floor 1 (Ground Floor):**
  - **Main Entrance Lobby & Front Desk (Room 155A):** Terrazzo floor with Purdue medallion inlay, walnut paneled backdrop wall, curved front desk & resident mailroom/key boxes, packed-PNG welcome directory plaque, mid-century modern lounge seating cluster, and 4 stainless elevator doors.
  - **Recreational Lounge & Kitchenette (East Wing Ground):** Pool/billiards table, ping-pong table, media TV sofa lounge, study tables, and full kitchenette (appliances, walnut cabinets, counter bar).
  - **Music Room & Computer/Print Station (West Wing Ground):** Upright piano, acoustic oak wall slats, music stands; ITaP computer workstations w/ packed-PNG screens & print station.
  - **8 Ground-Floor Resident Rooms** (exact OEP count!) + Main Hall Office (155A).
- **Residential Floors (`F2..F10` West Wing, `F2..F13` East Wing & Core):**
  - **Double Rooms (West Wing — exact `HAWK_double_desk.jpg` & `HAWK_double_bed.jpg`):** `140"` (`3.56 m`) wide rooms featuring continuous wall-to-wall mid-century walnut U-desk (`30"` high) under the 3-pane aluminum window with centered white louvered HVAC fan-coil cabinet, twin 3-drawer walnut desk pedestals (`59"` side returns), twin wall-mounted `47"` adjustable walnut bookcases, twin built-in walnut beds with folding cream vinyl bolster headboards, twin `23"×30.5"` 3-drawer walnut dressers, mid-century wood chairs, speckled cream `12×12"` VCT floor tiles, brown rubber cove baseboards, warm wood-valance bed sconces, and overhead window-wall fluorescent fixtures.
  - **Single Rooms (East Wing — exact `HAWK_single.jpg` & `HAWK_single_desk.jpg`):** Built-in walnut bed w/ folding cream headboard, continuous window desk & white louvered HVAC cabinet, 3-drawer walnut dresser, wall-mounted `47"` adjustable walnut bookcase, desk chair, and shared/private bathroom.
  - **Floor 13 Panoramic Sky Lounge (East Wing Top Residential Floor):** Official Purdue Residences signature amenity — panoramic corner campus-view study & social lounge with oak tables, upholstered lounge chairs, bookshelves, and kitchenette bar.
- **Uncertainties:** Exact room-by-room interior partition placement inside non-public upper floors (Floors 3–12) and private staff offices is inferred consistently from the verified `~4.25 m` exterior structural window bay grid, official OEP floor counts, and the 4 official dimensioned Purdue Housing room photographs.

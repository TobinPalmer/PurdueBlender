# Robert E. Heine Pharmacy Building (`heine_pharmacy`, RHPH) — Second-Pass Research Dossier

## Building Identity & Authoritative Placement
- **Official Name**: Robert E. Heine Pharmacy Building (`RHPH`, originally opened 1970 as Pharmacy Building; renamed 1985; designed by Scholer Corporation, 149,349 GSF).
- **Address**: 575 Stadium Mall Drive, West Lafayette, IN 47907 (bounded by Stadium Mall Drive to the NE, Pharmacy Mall / Mathematical Sciences to the SE, parking/Armory lawn to the SW, and University Street to the West).
- **Asset & Export Contract**:
  - Asset path: `modular/buildings/heine_pharmacy.blend`
  - Collection: `Asset_heine_pharmacy` (root empty `AssetRoot_heine_pharmacy` at `(0,0,0)`)
  - Local coordinate frame: meters, `X = east`, `Y = north`, `Z = up`, `F01 = 0.00 m`
  - GIS FID 606 exact footprint bounds: `X ∈ [-36.169, +36.169] m`, `Y ∈ [-33.991, +33.991] m` (`72.34 m × 67.98 m`).
  - GIS FID 606 authoritative floor datums: `F01 = 0.00 m (0.0 ft)`, `F02 = 3.72 m (12.2 ft)`, `F03 = 7.44 m (24.4 ft)`, `F04 = 11.16 m (36.6 ft)`, `F05 = 14.87 m (48.8 ft)`, `Roof = 18.59 m (61.0 ft)`, fluted precast parapet `19.55 m`, rooftop mechanical penthouse & duct screen `23.35 m`.

## Critical First-Pass Errors Corrected in Second Pass
1. **True Facade Orientation & Bay/Arch Counts (`H1`/`H2` + `RHPH-1.dgn` + Esri z19 Aerial)**:
   - The first-pass model placed a single 4-arch portico and 7 flat glazing strips on the SE face.
   - Photographic sun/shadow geometry (`H1`, 2023-10-18 10:25 AM EDT), rooftop penthouse placement, and Purdue Maps & Records CAD plan `RHPH-1.dgn` prove `H1`/`H2` depict the **Northeast (Stadium Mall Drive) facade** (`v4=(15.51,33.99) -> v5=(36.17,8.37)`, `L = 32.91 m`):
     - **6** narrow vertical dark recessed glazing stacks (outer stacks #1 & #6 extend full 5-story height to grade; inner stacks #2–#5 terminate cleanly above the portico).
     - **5-bay** slender round-headed precast concrete entrance arcade on **6** square columns with **1 side return arch** on each end, twin globe wall sconces on brick piers inside the arcade, and recessed glazed entry doors into Lobby `1H05`.
     - Continuous twin horizontal pale limestone belt lines framing rectangular limestone spandrel inserts between Floor 4 and Floor 5, with high-sill Floor 5 windows above and a **fluted vertical-ribbed pale precast concrete parapet cornice** at the roofline.
2. **True 3-Tier Stepped Massing (Esri z19 Aerial + `RHPH-1.dgn`)**:
   - **Tier 1 — Main 5-Story Tower (`Z = 0.00..18.59 m` deck / `19.55 m` parapet, dark charcoal EPDM roof)**:
     - Diagonal NE wing + curved SW inner wall (concave/convex arc rising above the auditorium roof) + NE mechanical penthouse with louvered silver duct screen, twin diagonal galvanized duct runs, 6 white lab fume-hood exhaust stacks, and NW 3-fan exhaust cluster.
     - **SE Pharmacy Mall Facade** (`v5->v6`, `L = 38.09 m`): **10** matching vertical dark glazing stacks + **second 5-bay round-arch precast concrete entrance portico (`1H04`, GIS bump `v6->v7->v8`)**.
     - **Curved 5-Story SW Wall**: **5** matching vertical narrow glazing stacks lighting the two-story renovated Collaboration Commons (`RHPH 272/372`) and upper research floors.
   - **Tier 2 — Curved SW Auditorium Wing (`Z = 0.00..4.70 m` deck / `5.05 m` parapet, dark charcoal EPDM roof)**:
     - Sweeps along GIS `v8..v72`, housing **RHPH 172** (193-seat curved fan tiered Auditorium + `172A` projection booth) and **RHPH 164** (70-seat rectangular tiered Lecture Hall) with rhythmic narrow upper stone-framed windows around its curved brick drum.
   - **Tier 3 — 3-Story West University Street Wing (`x = -33.85..-22.87 m`, `Z = 0.00..11.16 m` deck / `11.85 m` parapet, bright white TPO roof)**:
     - Houses Student Services (`156`) & classrooms on F1–F3, projecting 1-story West Entrance Vestibule (`1H06`, `x = -36.17`), and bright white TPO roof populated with AHU/chiller equipment matching Esri z19 imagery.

## Real Interior Evidence & Complete Multi-Floor Walkable Program
- **Floor 1 (`Z = 0.00 m`) — Grounded directly on official Purdue CAD `RHPH-1.dgn` (`S5`/`S6`)**:
  - `1H05` / `1H09` NE Arcade Main Entrance & Inner Lobby (with AED station, twin globe vestibule transition, directory signage)
  - `118` **Purdue University Pharmacy** (licensed retail campus pharmacy with curved prescription dispensing counter, consultation glass partition, lit OTC retail shelves, waiting seating, 3D `"PURDUE UNIVERSITY PHARMACY"` signage)
  - `1H01` Central Racetrack Corridor + `123` Dispensing & Compounding Laboratory (island lab benches, wall fume/dispensing stations)
  - `104` Dean's Suite & `106`–`112` Administrative Offices along SE facade
  - `1H04` SE 5-Bay Arcade Entrance Lobby & `1S01` Stairwell
  - `172` **193-Seat Curved Fan Tiered Auditorium** (concentric oak tiers, upholstered lecture seating, dual projection screens, AV lectern, acoustic wall slats, `172A` projection booth) & `164` **70-Seat Tiered Lecture Hall**
  - `1H03` Diagonal Spine Corridor, `156` Office of Student Academic Services, `1H06` West University Street Vestibule, `1H02` North Exit, `1E01`/`1E02` Elevators, `1S01`–`1S04` Enclosed Stairwells, and tiled restrooms.
- **Floors 2 & 3 (`Z = 3.72 m, 7.44 m`) — Grounded directly on Design Collaborative renovation photos (`S7`–`S14`)**:
  - **2-Story College of Pharmacy Collaboration Commons (`RHPH 272 / 277A / 372`)** along the sweeping curved SW exterior wall: 4 glowing white circular ring pendant chandeliers, diagonal open steel-stringer/terrazzo-tread staircase against the bold teal-blue accent wall, curved mezzanine overlook with frameless glass balustrade & stainless standoffs, 5 framed mezzanine windows with gold molecular-bond & beaker frosted graphics, glass-front F2 group study rooms with oak-framed doors & TVs/whiteboards, round wood cafe tables with sculpted blue/white shell chairs, yellow lounge armchairs, curved banquette along the curved window wall, `"WELCOME"` entry corridor (`277A`) with gold/charcoal chevron molecular graphics, `"PURDUE UNIVERSITY / College of Pharmacy"` branding wall, mustard-yellow high-top alcove, and renovated active-learning classroom (`S14`: white tables, teal perforated rolling chairs, dual displays, clock, whiteboard).
  - Remaining NE & West wing bays partitioned into classrooms, seminar rooms, faculty offices, restrooms, elevators, and enclosed stairwells.
- **Floors 4 & 5 (`Z = 11.16 m, 14.87 m`)**:
  - Medicinal Chemistry & Molecular Pharmacology (MCMP) and Industrial & Physical Pharmacy (IPPH) wet chemistry / pharmaceutical research laboratories (dark epoxy island benches with cabinets/sinks/reagent racks/glassware, illuminated fume hoods, analytical HPLC instruments, yellow flammable & blue acid safety cabinets), graduate write-up rooms, faculty offices, conference rooms, racetrack corridor, restrooms, elevators, and stairwells.

## Source Inventory
Full machine-readable source index saved in [source_index.json](file:///mnt/c/Users/Tobin/Documents/Blender/PurdueMap/audit/heine_pharmacy/second_pass/sources/source_index.json).

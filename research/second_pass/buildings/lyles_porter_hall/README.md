# Architectural Research Dossier — Lyles-Porter Hall (`LYLE`)

- **Rank / Building ID:** Rank 111 — `lyles_porter_hall`
- **Address:** 715 Clinic Drive, West Lafayette, IN 47907 (bounded by Clinic Dr. on North, S. University St. on East, W. Harrison St. on South, and Harrison Street Parking Garage on West)
- **Completed / Occupied:** August–September 2014 (`112,000 sq ft`, Purdue College of Health & Human Sciences + Department of Speech, Language, and Hearing Sciences + IU School of Medicine — West Lafayette)
- **Purdue GIS Record:** Feature ID `891` (`BLDG_ABBR: LYLE`, `CountOfFLO: 4`, `F01 = 15 ft`, `F02 = 30 ft`, `R = 45 ft = 13.716 m` eave/cornice, terracotta clay-tile hipped perimeter roofs rising to `~16.2 m`)

## 1. Exact Manifest & Coordinate Contract (`modular/manifest.json`)
- **Asset File:** `modular/buildings/lyles_porter_hall.blend`
- **Scene Name:** `Scene`
- **Export Collection:** `Asset_lyles_porter_hall` (`0` stray objects, `0` cameras, `0` preview stage objects, `0` external fonts/images)
- **Coordinate Frame:** `local_coordinates: true`, centered at `(0, 0, 0)`, `placement_origin_xy_m = [-257.675, -717.457]`
- **Dominant GIS Axis Rotation:** `THETA = -0.9549°` (derived from 16 major GIS FID 891 edges `> 5 m`)
- **Aligned Local Envelope `(u = East, v = North)`:** `U = [-45.84, +45.41]` (`91.25 m` E–W), `V = [-32.85, +32.81]` (`65.66 m` N–S), `Z_min = 0.00 m`

## 2. Verified Exterior Massing & Architectural Composition (16 Primary Sources)
Cross-referencing `indiana_current_ortho_lyle.jpg`, `official_02_iu_medicine_2014.jpg`, and 14 encircling Street View views (`sv_01..sv_14`) reveals a dramatically articulated modern Collegiate Neo-Prairie / Purdue Red-Brick & Limestone composition (completely missed by the flat-roof first-pass proxy!):

1. **Five Distinct Interlocking Architectural Volumes (exact GIS FID 891 alignment):**
   - **West Main 3-Story Clinical & Research Wing (`U = -36.28 .. -3.69`, `V = +1.81 .. +32.81`, `Z_eave = 13.72 m`, hipped clay-tile perimeter roof ridge `16.15 m`):**
     - U-shaped terracotta clay-tile hipped perimeter roof with deep dark-bronze bracketed overhangs (`1.25 m` projection) framing a recessed white-membrane mechanical well (`V = +7.5..+25.5`, housing rooftop AHU/chiller & galvanized ducts visible on ortho).
     - North Clinic Dr. facade (`sv_01`, `sv_02`, `sv_13`): 8-bay rhythmic punched brick wall, buff Indiana limestone base plinth (`0.00..1.05 m`), 1F tall paired windows beneath limestone belt (`4.35..4.68 m`), 2F punched windows w/ limestone sills & lintels, 3F shorter windows under a continuous upper limestone frieze (`12.15..13.55 m`) & wide dark-bronze overhanging soffit + dark downspouts.
     - West Garage Connector (`U = -45.84 .. -36.28`, `V = +10.41 .. +23.60`, `Z = 0.00..4.85 m`, `sv_01`, `sv_10`): 1-story flat-roofed brick link connecting directly to Harrison Street Parking Garage w/ recessed red-painted double service doors, overhead steel canopy, bollards & loading dock apron.
     - **Projecting 2-Story South-West Pediatric Clinic Block (`U = -32.22 .. -12.80`, `V = -7.33 .. +1.81`, `Z_parapet = 9.45 m`, `sv_09`, `sv_10`)**: Steps forward below the 3F recessed terrace of the West Wing, with a 1-story hipped terracotta-clay porch canopy (`V = -10.5..-7.3`, `Z_eave = 3.80 m`) overlooking the fenced **South-West Pediatric Speech-Language Playground** (`U = -32..-15`, `V = -25..-10.5`, enclosed by low brick-pier & wrought-iron fence + shade canopy sails).
   - **West-Center 2-Story Glazed Connector Bridge (`U = -3.69 .. +5.44`, `V = +1.81 .. +31.99`, `Z = 12.85 m` flat limestone parapet, `sv_02`, `sv_09`, `sv_14`):**
     - Recessed behind the West Wing North face, featuring monumental 2-story vertical champagne/limestone-fin glass curtain walls on BOTH North (`sv_02`) and South (`sv_09`, `sv_14`) faces above 1F glazed storefronts!
   - **Central Monumental 3-Story Limestone Atrium Spine (`U = +5.44 .. +13.77`, `V = -9.06 .. +27.33`, `Z_eave = 14.20 m`, pitched terracotta clay-tile N–S hipped spine roof ridge `16.45 m`, `sv_02`, `sv_03`, `sv_09`, `sv_14`):**
     - Iconic centerpiece on BOTH North (Clinic Dr. main entry) and South (Harrison St. courtyard entry): buff Indiana limestone portal towers with **3 carved square filigree limestone frieze panels** directly above tall 3-story vertical-fin recessed glass curtain walls, topped by overhanging terracotta clay-tile hipped roofs!
     - Ground floor features the recessed **North Clinic Dr. Covered Drop-Off Canopy** (`U = +5.4..+13.8`, `V = +27.3..+31.8`, supported on buff limestone piers, `sv_03`) and the **South Courtyard Entry Walk** flanked by brick gate piers (`sv_14`).
   - **East-Center Courtyard Curtain-Wall Clinical Wing (`U = +13.77 .. +22.79`, `V = -28.02 .. +23.68`, `Z_parapet = 13.05 m` flat limestone parapet, `sv_03`, `sv_08`, `sv_09`, `sv_14`):**
     - Signature **long 2-story vertical limestone-fin glass curtain wall** wrapping the entire West (courtyard-facing) and South facades above a brick & glass 1F plinth (`official_02_iu_medicine_2014.jpg`, `sv_09`, `sv_14`)!
   - **East Tall 3-Story S. University Street Wing (`U = +22.79 .. +42.20`, `V = -32.85 .. +26.12`, `Z_eave = 13.72 m`, U-shaped terracotta clay-tile hipped perimeter roof ridge `16.15 m`, `sv_04`, `sv_05`, `sv_06`, `sv_08`):**
     - Full 59 m long East facade along S. University St. featuring:
       - Stepped 2-story projecting NE corner volume (`U = +22.79..+42.20, V = +17.57..+26.12`, `sv_03`, `sv_04`) with 3F setback under overhanging roof;
       - Iconic **tall 2-story vertical limestone-fin glass stairwell/entry curtain wall** (`V = +4.89..+15.12`, `sv_04`, `sv_05`) directly above the recessed East S. University St. entrance doors & IU School of Medicine bronze monument sign;
       - Crisp 3-story punched brick facade (`sv_06`: 1F storefront bays + 2F/3F stone-lintel windows) under the limestone frieze & wide dark-bronze bracketed eave overhang;
       - South Harrison St. end elevation (`sv_08`): tall 2-story recessed vertical-fin glass bay + 3 punched brick bays under overhanging clay-tile hip roof!
     - Dark-bronze freestanding **Purdue Campus Monument Sign** (`LYLES-PORTER HALL / 715 CLINIC DRIVE`) at NE corner (`sv_04`) & East entry (`sv_05`).

## 3. Complete Walkable 3-Story Interior Program (100% Native Illumination)
- **Floor Datums:** `Z_F1 = 0.08 m` (1F Ground Level, `4.57 m` floor-to-floor), `Z_F2 = 4.65 m` (2F Clinical & Research Level, `4.57 m`), `Z_F3 = 9.22 m` (3F IU School of Medicine & Labs Level, `4.50 m` to `Z_ROOF = 13.72 m`).
- **Central 3-Story Sunlit Atrium Spine (`U = +5.44..+13.77`, full `Z = 0.08..13.40 m` triple height!):**
  - Honed cream terrazzo floor with inlaid dark-bronze & Purdue Old Gold geometric bands, curved walnut & limestone **Main Clinical Check-In Reception Desk**, waiting lounge clusters, **monumental open walnut/steel/glass Atrium Staircase** rising L1→L2→L3 with **L2 & L3 glazed overlook sky-bridges**, warm linear wood acoustic ceiling baffles, and packed commemorative signage (`LYLES-PORTER HALL / SPEECH, LANGUAGE, AND HEARING SCIENCES`).
- **Level 1 (`Z_F1 = 0.08 m`):**
  - *West Wing:* **Purdue Audiology & Speech-Language Clinic** (acoustic double-wall sound-attenuating Audiology Sound Booths w/ double observation glass & clinical audiometers, pediatric speech therapy rooms w/ round child-height tables & observation mirrors, clinic waiting lobby) + **West Garage Connector Hallway**.
  - *East Wing:* **A.H. Ismail Center for Preventive & Lifestyle Medicine / Fitness Assessment Clinic** (treadmills, ergometers, examination bays, wellness consultation desks) + **Nursing Family Health Clinic** (exam rooms w/ exam tables, cabinetry, sink counters, stools) + **Multi-Fixture Tiled ADA Restrooms** (dark grouted ceramic floor, subway-tile wainscot w/ Purdue gold stripe, Shaker oak vanity w/ 3D hollow porcelain sinks & goosenecks, urinals, partitioned stalls, mirrors).
- **Level 2 (`Z_F2 = 4.65 m`):**
  - *West Wing:* **SLHS Research Laboratories (NOISE Lab, BRAiN Lab, Aphasia & I-EaT Research Labs)** — instrumented sound booths, EEG/acoustic testing workstations, dual-monitor lab benches, overhead cable trays, glass corridor partitions.
  - *East Courtyard & University Wing:* **Sunlit 2F Student Collaboration & Atrium Lounge** (directly behind the long vertical-fin curtain wall — warm oak study tables, tufted lounge seating, floor-to-ceiling daylight!) + **Clinical Seminar Classrooms** (4-leg trestle tables, ergonomic chairs, framed whiteboards w/ lecture graphics, angled AV lecterns, ceiling projectors).
- **Level 3 (`Z_F3 = 9.22 m`):**
  - *East & West Wings:* **IU School of Medicine — West Lafayette Medical Simulation & Clinical Skills Suite** (medical simulation exam bays w/ hospital beds, vital-signs monitors, stainless exam carts, observation glass, debriefing conference room w/ 75" wall display, faculty offices, and medical library study lounge).
- **Code-Compliant Enclosed Switchback Stairwells (East & West Cores, L1→L2→L3):** Full solid sloped soffits, terrazzo treads w/ bronze nosings, dense balusters (`<= 0.10 m`), outer wall handrails w/ chrome brackets, and top-floor guardrails.

# Rank 229: West Lafayette Intermediate School (`massing_west_lafayette_intermediate_school_d72f0fa`)

## 1. Verified Identity & Manifest Contract
- **Official Name:** West Lafayette Intermediate School (WLIS), West Lafayette Community School Corporation (WLCSC), Grades 4–6 (`114,186 SF`, `$23.7M`, opened August 2019 on the former Burtsfield Elementary School site).
- **Address:** `1838 North Salisbury Street, West Lafayette, IN 47906` (bounded by N. Salisbury St. on the West, Meridian St. / Bus Drop-Off Loop on the North, and residential neighborhood on the South/East).
- **Design & Construction:** **Schmidt Associates** & **KJG Architecture** (IIDA Indiana 2019 IDEA Award Honoree; Design Team: Carrie Henriott & Jovon Rayl; Contractor: Kettelhut Construction, Inc.).
- **Manifest Contract (`modular/manifest.json`):**
  - `id`: `massing_west_lafayette_intermediate_school_d72f0fa`
  - `kind`: `massing` (**WORLD campus coordinates**, identity placement transform)
  - `file`: `modular/buildings/massing_west_lafayette_intermediate_school_d72f0fa.blend`
  - `scene`: `Building_massing_west_lafayette_intermediate_school_d72f0fa`
  - `collection`: `Asset_massing_west_lafayette_intermediate_school_d72f0fa`
  - `source_feature_ids`: `[772742586]` (exact 45-node OSM `way/772742586` connected school footprint, planar area `10,906.07 m²`, world bounds `X=[26.14, 196.25]`, `Y=[1867.34, 2020.76]`, height `Z=[0.0, 12.20]`).

## 2. Exact Rotated Orthogonal Plan Geometry (`theta = -45.0°` around X-Hub `(90.0, 1957.0)`)
Inspection of the 45-vertex OSM `way/772742586` footprint overlaid on high-resolution Esri World Imagery (`esri_z20_footprint_overlay.png`) proves the entire complex lies on an **exact `45° / 135°` orthogonal grid** (`+u` = SE `(-45°)`; `+v` = NE `(+45°)`):
1. **NW Academic Wing (Grade 4 Pod, 12 Classrooms):** `u in [-78.2..-12.8], v in [-12.0..+12.0]` + projecting NW stair/egress vestibule `u in [-81.4..-78.2], v in [-4.2..+2.2]`.
2. **SW Academic Wing (Grade 5 Pod, 12 Classrooms):** `u in [-12.8..+11.6], v in [-74.3..-12.0]` + projecting SW stair/egress vestibule `u in [-4.7..+3.1], v in [-78.3..-74.3]`.
3. **NE Academic Wing (Grade 6 Pod, 12 Classrooms):** `u in [-12.4..+11.8], v in [+12.0..+75.4]` + projecting NE stair/egress vestibule `u in [-3.8..+4.5], v in [+75.4..+79.0]`.
4. **Central X-Hub & Raised Red-Steel Clerestory Spine:** `u in [-12.8..+50.5], v in [-12.0..+12.0]` crowned by the iconic soaring **Crimson-Red Exposed Steel Open-Web Truss Clerestory Spine** (`u in [-4.0..+51.0], v in [-4.2..+4.2], Z = 4.65..8.45 m`, verified in `idea_award_p61.png` top-right & `esri_z20_footprint_overlay.png`).
5. **Main Entry Portal (`V03`, `u ≈ +50.5, v = -20.1`, facing SW toward curved parking lot & central flagpole):** Verified 1:1 from `schmidt_exterior_main_entry.jpg`:
   - Soaring **sloped cantilevered crimson-red steel open-web truss canopy** rising upward from left to right (`Z ≈ 6.8..9.4 m`) on paired **red-brown brick & pale limestone-banded entry piers** + twin red structural steel portal columns + raised **`WEST LAFAYETTE INTERMEDIATE SCHOOL`** signage above the full-height glazed vestibule.
   - **Left of Entry (`u in [+19.5..+50.5], v in [-20.1..-4.2]`):** Main Office, Principal's Suite, Administration & STEM/Science Labs (`Z_parapet ≈ 4.85 m`) clad in warm reddish-brown brick with **two crisp horizontal pale-limestone accent bands**, split-face limestone base, silver-aluminum 4×3 multi-pane windows, smooth light-gray metal spandrels & corrugated silver cornice fascia.
   - **Right of Entry (`u in [+50.5..+75.0], v in [-20.1..+12.0]`):** **Sloped Silver-Metal Shed-Roof Commons / Media Entry Hall** (`Z = 9.2 m` at entry tapering smoothly to `6.4 m` at `u = +75.0`), featuring continuous **milky translucent Kalwall polycarbonate clerestory panels** above floor-to-ceiling aluminum storefront glazing & brick piers.
6. **Sunlit Media Center / Library (`u in [+21.1..+47.0], v in [+12.0..+34.0]`):** Verified 1:1 from `schmidt_interior_media_center.jpg` & `esri_z20_footprint_overlay.png` — topped by **9 square skylight monitors (`3 × 3` grid)** and tall brick-pier windows + upper clerestory overlooking the East Playground Courtyard, anchored indoors by the **giant J.K. Rowling open glowing-book wall mural** (`"I do believe something very magical can happen when you read a book."`), low curved birch bookshelves, sculptural red & charcoal wave lounge benches, blue pouf ottomans, and red café seating!
7. **Robert "Lefty" Troyer Court Gymnasium (`u in [+47.5..+79.5], v in [+34.0..+63.2]`):** Tall clear-span athletic volume (`Z_parapet ≈ 10.6 m`), verified 1:1 from `schmidt_interior_gymnasium.jpg` — gleaming maple hardwood court w/ crimson perimeter & center **`WL`** Red Devils logo, bright crimson telescopic bleachers beneath bold **`ROBERT "LEFTY" TROYER COURT`** lettering, 6 ceiling-hung glass basketball backboards w/ red rim pads, exposed light-gray steel bar joists & LED high-bays, and crimson wall safety mats.
8. **Cafeteria, Serving Line & Performance Stage (`u in [+75.5..+99.5], v in [-27.0..+9.5]`):** Repurposed former Burtsfield Gym (`Z_parapet ≈ 7.9 m`), verified 1:1 from `schmidt_interior_cafeteria.jpg` — exposed steel trusses & silver spiral HVAC ducts, signature **white/gray/crimson checkered VCT tile border**, mobile folding lunch tables w/ black red-rimmed round stools, framed US flag, and wide **raised Performance Stage** w/ pleated dark stage curtains.
9. **Orchestra / Strings Suite & Service Court (`u in [+79.5..+93.0], v in [+28.5..+57.2]` + enclosed yard `u in [+75.5..+100.0], v in [+9.5..+28.5]`):** Verified 1:1 from `schmidt_interior_orchestra_room.jpg` — charcoal-and-red-striped carpet, wooden cello & double-bass racks lined with glossy sculpted string instruments, colorful paper violin wall border, and rolling music-stand cart.

## 3. Primary Sources Archived (`audit/massing_west_lafayette_intermediate_school_d72f0fa/second_pass/sources/`)
- Exact 45-node OSM `way/772742586` snapshot & campus-world geometry (`osm_way_772742586_full.json`, `osm_footprint_geometry.json`)
- High-resolution Esri World Imagery aerials + labeled `V0..V44` footprint overlay (`esri_z20_wlis_aerial.png`, `esri_z20_footprint_overlay.png`, `esri_world_imagery_site_aerial.jpg`)
- Official Schmidt Associates 2019–2023 photography (`schmidt_exterior_main_entry.jpg`, `schmidt_interior_media_center.jpg`, `schmidt_interior_gymnasium.jpg`, `schmidt_interior_cafeteria.jpg`, `schmidt_interior_classroom.jpg`, `schmidt_interior_science_classroom.jpg`, `schmidt_interior_orchestra_room.jpg`)
- Official 2019 IIDA Indiana IDEA Awards KJG Architecture spread (`idea_award_p61.png`)
- All indexed with SHA-256 checksums in `source_index.json`.

# Rank 183: West Lafayette Junior-Senior High School (`massing_west_lafayette_junior_senior_high_school_fa45bd1`) — Second-Pass Research Dossier

## 1. Building Identity & Manifest Contract

- **Official Name:** West Lafayette Junior-Senior High School (WLJSHS — Home of the Red Devils, Grades 7–12, ~1,100 students)
- **Address:** 1105 N. Grant Street, West Lafayette, IN 47906 (west side of N. Grant St. between Leslie Ave. on the north and Meridian St. / Straley Field on the south)
- **District:** West Lafayette Community School Corporation (WLCSC), NCES ID `181287002048`
- **Architectural History:** Original 1939 cream/buff-brick core on Grant Street; late-1990s comprehensive academic/athletic expansion; 2013 cafeteria & locker bay updates; **2018–2022 major multi-phase renovation & expansion by KJG Architecture** adding the **James R. Guy Academic Wing** (NE 3-story curved curtain-wall Learning Stair, Library/Media Center, STEM classrooms, twin limestone north entry towers), **Richard Wachs Aquatic Center** (SW 8-lane competition natatorium), and **Bob Kelly Family Center for Performing Arts** (auditorium & lobby modernization).
- **Manifest Contract (`modular/manifest.json`):**
  - `id`: `massing_west_lafayette_junior_senior_high_school_fa45bd1`
  - `kind`: `massing` (WORLD campus coordinates — identity transform at `(0, 0, 0)`)
  - `file`: `buildings/massing_west_lafayette_junior_senior_high_school_fa45bd1.blend`
  - `scene`: `Building_massing_west_lafayette_junior_senior_high_school_fa45bd1`
  - `collection`: `Asset_massing_west_lafayette_junior_senior_high_school_fa45bd1`
  - `root`: `AssetRoot_massing_west_lafayette_junior_senior_high_school_fa45bd1` at `(0.0, 0.0, 0.0)`
  - **Source Footprint:** OpenStreetMap `way 283537867` (34 unique vertices, closed CCW ring, `16,911.1 m²`, `X ∈ [83.05, 228.32]` (`145.27 m` E–W), `Y ∈ [893.34, 1032.32]` (`138.98 m` N–S), `Z ∈ [0.0, 11.40]` m envelope).

---

## 2. Multi-Wing Massing, Roof Hierarchy & Exterior Architectural Evidence

Synthesized from the exact 34-vertex OSM polygon registered over `esri_z19_wljshs_overlay.jpg`, 8 multi-angle Google Street View exterior captures (`sv_01..sv_08`), the 2018 Tippecanoe County S-4749 site survey (`tippecanoe_s4749_site_plan.pdf`), and KJG Architecture's post-renovation exterior photo (`kjg_images/1ef8ff260e0c444887bfb229d99c1537.jpg`):

| # | Wing / Zone | Campus World Bounds (X, Y) | Roof Finish (Esri Aerial) | Target Roof / Parapet Z | Photo-Verified Architectural Character |
|---|---|---|---|---|---|
| 1 | **NE James R. Guy Academic Wing & Learning Stair** | `X = 188..223`, `Y = 1002..1032` | Bright white TPO | `10.6 m` (Limestone towers to `11.35 m`) | Iconic 3-story gently curved/faceted 10-bay brushed-aluminum blue-grey glass curtain wall (`v29..v31`) over sunken concrete terrace + railings; flanked on North corner (`v31`) & `v32` by tall smooth pale-limestone precast towers (`JAMES R. GUY ACADEMIC WING`), red-brown brick classroom walls with horizontal bronze windows, cantilevered limestone North entry canopy, steps & ADA ramp (`1ef8ff260e`, `sv_04`). |
| 2 | **North Academic Wing & NW Limestone Entry Tower** | `X = 128..188`, `Y = 1012..1026` | Bright white TPO | `10.2 m` (NW tower to `11.15 m`) | Two-tone buff-brick & red-brick cornice elevation punctuated at `X = 128..138` (`v0`) by a matching limestone precast glazed stair/entry tower with cantilevered canopy, concrete steps & ADA ramp (`sv_04`, `sv_05`). |
| 3 | **Historic East Grant Street Main Wing & Portico** | `X = 195..228`, `Y = 955..1002` | Dark charcoal EPDM | `10.6 m` (Portico `4.3 m`) | Iconic 1939/1990s Grant Street front (`sv_02`): deep red-brown brick ground level (`0..3.6 m`), pale limestone stringcourse, warm tan/buff brick 2nd & 3rd stories (`3.6..9.6 m`) with 7 dark-bronze window bays (including a tall double-height center glazed bay over the portico), continuous red-brown brick upper cornice frieze (`9.6..10.4 m`), limestone coping (`10.6 m`), raised white title lettering **`WEST LAFAYETTE JUNIOR / SENIOR HIGH SCHOOL`** on South buff panel, projecting **Main Entrance Portico** (`v25..v28`) with red brick frieze, **`MAIN ENTRANCE`** plaque, twin limestone columns, ADA ramp, silver **US Flagpole**, and red-capped **`WL` digital monument marquee sign**. |
| 4 | **East Curved Performing Arts / Athletic Colonnade** | `X = 219..224`, `Y = 949..965` | Light grey / brick frieze | `4.6 m` | Projecting curved colonnade (`sv_02` left, aerial `v23`) with twin limestone columns and red-brick/limestone entablature connecting the Grant St. Main Wing to the SE Varsity Gym. |
| 5 | **SE Varsity Gymnasium** | `X = 195..221`, `Y = 901..949` | Dark charcoal EPDM (4 exhaust hatches) | `10.6 m` | High-bay windowless buff-brick athletic hall with continuous horizontal red-brown brick accent stripe (`Z = 6.2..7.0 m`), limestone coping & steel exit doors (`sv_08`, `sv_02` far left). |
| 6 | **South-Central Dining Commons / Door 12 Athletic Entry** | `X = 148..195`, `Y = 900..945` | Bright white TPO + cooling-tower screen | `7.8 m` (Chiller screen `10.8 m`) | Lower buff-brick + red-stripe wing (`sv_08`) with projecting chamfered glazed **South Entrance (Door 12)** at `v14..v17` (`X = 152..165, Y = 900`) and screened rooftop HVAC chiller/cooling-tower enclosure on SE portion. |
| 7 | **South-Center West Auxiliary Gym & Locker Wing** | `X = 116..148`, `Y = 902..945` | Dark charcoal EPDM | `10.2 m` | High-bay buff-brick + red-stripe athletic volume matching SE Varsity Gym (`sv_08` left). |
| 8 | **SW Richard Wachs Aquatic Center (2019–2020)** | `X = 83..116`, `Y = 894..946` | Bright white TPO | `10.6 m` | Brand-new `33 m × 52 m` 8-lane competition natatorium (`sv_07`, Esri aerial): deep red-brown brick walls with upper pale buff/limestone clerestory band and high vertical natatorium slit windows. |
| 9 | **Center-West Bob Kelly Performing Arts Center / Auditorium** | `X = 92..182`, `Y = 945..977` | Dark charcoal EPDM | `10.2 m` (Stage fly loft `11.35 m`) | High-bay windowless auditorium house & raised stage fly-tower block centered between the West/SW athletic wings and central academic core (corroborated by S-4749 legal description referencing west auditorium wall & Esri dark high roofs). |
| 10 | **Central 3-Story Academic Core** | `X = 134..198`, `Y = 976..1012` | Dark charcoal EPDM | `10.4 m` | Three-story core classrooms, main circulation spine, offices & rooftop RTUs matching Esri aerial. |
| 11 | **NW West Classroom, Kitchen & Loading Wing** | `X = 88..134`, `Y = 977..1021` | Light-grey membrane | `7.8 m` (Loading bay `4.6 m`) | 2-story buff-brick classroom/kitchen wing stepping down at `v0..v3` to the recessed 1-story tan-brick loading/service bay and ribbed tan-metal rooftop mechanical screen (`sv_05`). |

---

## 3. Photo-Verified Interior Program (16 KJG Architecture Photographs)

Every major interior space is grounded directly in KJG Architecture's real post-renovation photographs (`kjg_images/`):

1. **Main Grant Street Entrance Lobby & Red Devil Trophy Commons (`sv_02`, `f82d1c03f7`):** Polished terrazzo floors, glass security vestibule, reception desk, illuminated crimson/walnut **Red Devil Athletic & Academic Trophy Display Cases**, and bold `WEST LAFAYETTE JR./SR. HIGH SCHOOL` signage.
2. **James R. Guy Learning Stair Atrium (`2146ad9d46`, `3434078b21`, `838b6ac9f5`, `d552257c5d`):** Monumental 2-story oak-riser & dark-charcoal-carpet stepped amphitheater right inside the curved NE glass curtain wall, dotted with **circular crimson seat cushions**, brushed-aluminum handrails, bold black-and-white diagonal graphic mural wall with **`RED DEVIL PRIDE`** mascot emblem, triangular acoustic ceiling baffles, and glass wall opening directly into the Media Center.
3. **Library / Media Center (`d84814426e`, `259dd00b7d`):** Blonde-oak low bookstacks stocked with colorful books, dramatic alternating black-and-white triangular ceiling tiles with integrated glowing linear LED strips, white columns displaying crisp **`WL`** monograms & **`Red Devil PRIDE`**, and curved oak collaborative seating pods.
4. **Collaborative STEM & General Classrooms (`ffc0058a1b`, `b3a7973408`):** Glass-fronted learning studios with crimson header accents, whiteboards, interactive projectors, student worktables, ergonomic chairs, and lab benches.
5. **Red Devil Dining Commons / Cafeteria (`a676652c3b`, `2ea495fab0`):** Iconic **crimson corrugated/slatted recessed ceiling canopy** framed by dual continuous linear LEDs, flanked by black open-web ceilings with circular white acoustic disc clouds, swirling two-tone polished terrazzo floor, blonde-oak dining tables, arched oak banquette booths, white high-top communal bar tables with barstools, and red-cabinetry servery (`RDP SKILLET • EXPRESS • Pizzeria`).
6. **Richard Wachs Aquatic Center / Natatorium (`51d7dd4ba5`):** 8-lane 25-yard competition pool + shallow warm-up/diving bay with red-and-white floating lane lines, starting blocks, red/white backstroke pennants, diving boards, exposed white long-span steel open-web roof trusses, galvanized round HVAC ducts, white CMU walls with vertical crimson accent stripes around upper observation windows, giant **US Flag**, **`WL SWIMMING & DIVING`** graphic wall, and glass-railed spectator balcony.
7. **Bob Kelly Family Center for Performing Arts / Auditorium & Lobby (`2a004ed21b`, `e71043faab`, `f82d1c03f7`):** Sweeping 3-bank tiered theater seating (honey-oak shell backs, charcoal cushions, illuminated aisle strips), curved brick/oak orchestra apron, deep crimson velvet proscenium curtains, choral risers & acoustic shell, curved white ceiling clouds with downlights, dark slate lobby (`KELLY FAMILY PERFORMING ARTS CENTER`, illuminated poster/award display wall, recessed wood tray ceiling).
8. **Varsity Red Devils Gymnasium (`SE Wing`):** Clear-span hardwood maple competition basketball court with crimson **`WL` center-court logo**, key paint & 3-point arcs, suspended glass backboards, retractable tiered bleachers, red/black championship banners, glowing LED **`RED DEVILS`** scoreboard, and exposed white steel roof trusses.
9. **Student Locker Corridors, Stairwells & ADA Restrooms:** Crisp institutional corridors with rows of crimson/charcoal double-tier lockers, glazed stairwells, and tiled ADA restrooms with grounded granite vanities, hollow porcelain basins, mirrors, frosted glass, and floor-pilastered stalls.

---

## 4. Source Archive Inventory (`audit/massing_west_lafayette_junior_senior_high_school_fa45bd1/second_pass/sources/`)

- `osm_way_283537867_raw.json` — Raw OpenStreetMap Overpass JSON for `way 283537867` (34 unique footprint vertices).
- `esri_z19_wljshs_aerial.jpg` & `esri_z19_wljshs_overlay.jpg` — Stitched `1280×1280` Esri World Imagery z19 orthophoto + registered 34-vertex campus coordinate grid overlay.
- `sv_01_east_ne_grant.jpg` .. `sv_08_south_athletic.jpg` + `gsv_metadata.json` — 8 Google Street View multi-angle exterior photos (2016–2023) covering East Grant St., North Leslie Ave. (`JAMES R. GUY ACADEMIC WING`), NW loading bay, West Ravinia Rd., SW Aquatic Center, and South Straley Field athletic elevation.
- `kjg_contact_sheet.jpg` + `kjg_images/` (16 JPEGs) + `kjg_project_page.html` — Official KJG Architecture post-renovation exterior & interior portfolio photographs.
- `tippecanoe_s4749_site_plan.pdf` — Tippecanoe County S-4749 Minor Subdivision & ALTA/NSPS site survey (May 2018).
- `district_school_page.html` & `nces_school_record.html` — Official WLCSC and NCES identity/address/grade-span confirmations.

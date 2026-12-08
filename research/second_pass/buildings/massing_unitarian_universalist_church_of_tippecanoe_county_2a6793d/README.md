# Unitarian Universalist Church of Tippecanoe County — Second-Pass Research Dossier

- **Asset ID**: `massing_unitarian_universalist_church_of_tippecanoe_county_2a6793d`
- **Rank**: 158
- **Official Address**: 333 Meridian Street, West Lafayette, IN 47906
- **Neighborhood / District**: New Chauncey Neighborhood (Chauncey–Stadium Avenues Historic District context), bounded by Meridian St (West), Smiley St (North), south parking lot (South), and Northwestern Ave diagonal lot alignment / playground yard (East/SE).
- **OSM Source**: OpenStreetMap `way/860918857` (19-vertex closed footprint polygon, area `1,542.82 m²`).
- **Baseline Campus World Bounds**:
  - `X = [360.0464, 418.2605]` (`58.21 m` E–W)
  - `Y = [710.6449, 756.7435]` (`46.10 m` N–S)
  - `Z = [0.0000, 10.3900]` (`10.39 m` peak ridge)

---

## 1. Building History & Institutional Identity

- **Original Construction (1959)**: The building at 333 Meridian Street was originally constructed in **1959** for **St. Andrew United Methodist Church** (with local construction ties including Kettelhut Construction and long-standing community hosting such as Scouts BSA Troop 335 starting in 1960).
- **UUCTC Acquisition (October 2007)**: Founded as a fellowship in 1949 (and previously housed in Lafayette's historic 1867 Temple Israel / Ahavas Achim building on 7th Street from 1979), the **Unitarian Universalist Church of Tippecanoe County (UUCTC)** purchased and moved into the 333 Meridian Street facility in **October 2007** after St. Andrew UMC relocated.
- **Community Role**: In addition to Sunday services and Religious Exploration (RE), the facility hosts concerts, weddings, weekly forums, meditation sits, Holiday Art Fairs, and the **Lafayette Urban Ministry (LUM) Westside Food Pantry**.

---

## 2. Site Geometry & Exact 19-Vertex Footprint Analysis

The baseline footprint (`1,542.82 m²`, CCW order) decomposes cleanly into **four interlocking architectural volumes** aligned to two exact grids:
- **Primary Orthogonal Grid** (`θ = -0.75°`, aligned with Meridian St and Smiley St):
  1. **Northwest Sanctuary Wing** (`u ∈ [2.29, 34.83]`, `v ∈ [30.56, 43.25]` — **32.54 m × 12.66 m**):
     - West gable frontage (`v14 → v15`, 12.66 m wide) faces Meridian Street.
     - North flank (`v13 → v14`, 32.54 m long) runs along Smiley Street (noted in community listings as the secondary "Smiley Street entrance").
     - Tall pitched gable roof (`Z_eave = 5.40 m`, `Z_ridge = 10.25 m`, cap top `10.38 m` matching baseline `10.39 m`).
  2. **Central Narthex / Foyer & Office Connector** (`u ∈ [0.94, 34.84]`, `v ∈ [20.65, 30.56]` — **33.9 m × 9.91 m**):
     - West entrance projection (`v15 → v16 → v17`, 9.89 m wide, stepping 1.37 m west) forms the primary Meridian Street entry vestibule & canopy.
     - Long 18.59 m south courtyard wall (`v06 → v07`) opens onto the south garden/parking court.
     - Low-slope flat parapet roof (`Z_deck = 4.50 m`, coping `4.82 m`) with central glazed foyer clerestory lantern and screened rooftop HVAC units.
  3. **Southwest Education / Religious Exploration Wing** (`u ∈ [0.00, 16.41]`, `v ∈ [-0.07, 20.67]` — **16.40 m × 20.72 m** + centered south bay `v01..v04` measuring **8.00 m × 2.15 m**):
     - West wall (`v18 → v00`, 20.67 m) faces Meridian Street; south bay (`v02 → v03`, 8.00 m wide) faces the **south parking lot** as the primary accessible lot entrance.
     - Mid-century low-slope N–S gable roof (`Z_eave = 4.45 m`, `Z_ridge = 6.35 m`) with intersecting front gable over the south entry bay.
- **Rotated Diagonal Grid** (`θ = +41.57°`, aligned with the eastern parcel boundary paralleling Northwestern Ave):
  4. **East Diagonal Fellowship Hall & Commercial Kitchen Wing** (`p ∈ [0.00, 29.17]`, `q ∈ [0.00, 18.42]` — **29.17 m × 18.41 m**):
     - Long SE elevation (`v09 → v10`, 29.17 m) faces the rear playground and green lawn.
     - Broad NE gable end (`v10 → v11`, 18.41 m) and pitched gable roof (`Z_eave = 4.55 m`, `Z_ridge = 7.45 m`) harmonize beneath the Sanctuary ridge.
     - Interlocks cleanly with the orthogonal central spine between `v07`, `v08`, `v12`, and `v13`.

---

## 3. Exterior Material Palette & Architectural Character (1959 Mid-Century Ecclesiastical)

Corroborated by first-pass venue exterior photo evidence (`build_massing_unitarian_universalist_church_of_tippecanoe_county_2a6793d.py`) and 1959 West Lafayette mid-century church typology:
- **Warm Indiana Ashlar Limestone Masonry**: Primary load-bearing/veneer walls, foundation plinth, corner piers, window sills, and sanctuary gable base.
- **Pale Cream-Beige Horizontal Siding / Clerestory Infill Panels**: Upper gable accents and education-wing infill spandrels between limestone piers.
- **Dark Charcoal-Slate Shingle Pitched Roofs**: Sanctuary gable, SW education wing gable, and East diagonal Fellowship Hall gable, with crisp dark bronze fascias, soffits, ridge caps, gutters, and downspouts.
- **Dark Anodized Bronze / Aluminum Storefront Mullions & Window Frames**: Deep recessed punched and ribbon window openings looking directly into modeled interiors (zero blocked glazing).
- **West Sanctuary Stained-Glass Composition**: Iconic 7-bay tall vertical multi-pane leaded stained-glass facade rising into the west gable above paired glazed entry doors and transom — incorporating deep cobalt blue, warm amber, ruby, gold, and teal panes with a stylized **Flaming Chalice** centerpiece motif.
- **Entrances & Signage**:
  - West Main Foyer Entrance (`v16 → v17`) with cantilevered mid-century canopy, warm timber soffit, ADA ramp & limestone steps, and 3D mesh church signage (`UNITARIAN UNIVERSALIST CHURCH` + `333` + Flaming Chalice emblem).
  - West Sanctuary Gable Portal (`v14 → v15`) directly beneath the stained-glass wall.
  - South Parking-Lot Entrance (`v02 → v03`) with glazed vestibule bay, canopy, and barrier-free entry.
  - North Smiley Street Side Entrance (`v13 → v14` east end) and SE Playground Exit Doors (`v09 → v10`).

---

## 4. Documented Interior Program & Spatial Layout

Grounded directly in UUCTC facility & rental documentation (`uuctc.org`):
1. **Sanctuary / Nave (`u = 6.8..31.0`, `v = 30.9..42.9`)**:
   - Vaulted cathedral timber-plank ceiling (`Z = 5.10 m` eave to `9.65 m` ridge) supported by exposed glulam A-frame beams/trusses.
   - **Rear Balcony & Media/AV Console** (`Z = 3.25 m`) overlooking the nave, with wooden balustrade, hanging UU banner, streaming/sound console, and balcony seating.
   - Flexible sanctuary seating (wooden framed padded chairs arranged around a central carpeted aisle).
   - **Raised Chancel / Altar Platform** (`Z = 0.60 m`) with wood pulpit, chalice table with brass Flaming Chalice, grand piano, choir seating, organ pipe screen, and hanging colorful banners.
   - **West Sanctuary Narthex** (`u = 2.6..6.8`) with stair access to balcony, welcome desk, and coat rack.
2. **Main Foyer / Gallery Lobby & Administrative Core (`u = 1.3..34.4`, `v = 21.0..30.5`)**:
   - Sunlit **Main Foyer** with slate tile floor, skylight clerestory well, hospitality counter, lounge seating, and gallery wall.
   - **South Courtyard Corridor** lined with full-height windows along the 18.59 m courtyard wall.
   - **Church Administrative Office**, **Minister's Study**, and **Library / Meditation Room** (documented meditation sits).
   - **Two Multi-Stall ADA Restrooms** (ceramic tile, partitioned stalls, vanities with mirrors, grab bars).
3. **Southwest Religious Exploration & Community Wing (`u = 0.35..16.05`, `v = -1.9..20.3`)**:
   - **South Parking-Lot Vestibule & Check-In Lounge**.
   - **Room 101/103 Multi-Purpose Forum Room** (documented on `uuctc.org` with room divider, upright piano, kitchenette, AV equipment, and meeting tables/chairs).
   - **Nursery / Early Childhood Room** (children's tables, play rug, cubbies, rocking chair).
   - **RE Classrooms 102 & 104** (elementary tables/whiteboard and youth lounge).
   - **LUM Westside Food Pantry & Outreach Storage** (shelving racks, prep counter, refrigeration).
4. **East Diagonal Fellowship Hall & Commercial Kitchen (`p = 0.4..28.8`, `q = 0.4..18.0`)**:
   - **Commercial-Grade Church Kitchen** (`p = 0.4..7.2`) with stainless prep islands, 6-burner range + exhaust hood, commercial dishwasher station, reach-in coolers, and the documented **serving pass-through window + double swinging doors** into the Fellowship Hall.
   - **Fellowship Hall** (`p = 7.2..28.8`) with vaulted exposed-beam wood ceiling, warm maple floor, round dining/fellowship tables & chairs, coffee/hospitality bar, raised NE performance stage with upright piano & lectern, and tall windows facing the rear playground.

---

## 5. Primary Sources

1. Unitarian Universalist Church of Tippecanoe County official website — Building History, Facility Rental & Room Specifications (`https://www.uuctc.org`).
2. Wikipedia — *Unitarian Universalist Church of Tippecanoe County* (1959 St. Andrew UMC construction; October 2007 UUCTC move to 333 Meridian St).
3. National Park Service (NPS) — *Chauncey–Stadium Avenues / New Chauncey Historic District* West Lafayette location context (Meridian St between Smiley St and Lawn St, south of Lincoln St).
4. Lafayette Urban Ministry (LUM) — Westside Food Pantry host facility at 333 Meridian St (`https://www.lumserve.org`).
5. OpenStreetMap `way/860918857` & first-pass builder (`modular/buildings/build_massing_unitarian_universalist_church_of_tippecanoe_county_2a6793d.py`) corroborating exact 19-vertex footprint, west-facing gabled limestone sanctuary front, stained-glass composition, and height datums.

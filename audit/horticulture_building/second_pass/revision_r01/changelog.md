# Second-Pass Revision `r01` Changelog — Horticulture Building (`HORT`)

- **Asset ID:** `horticulture_building`
- **Blend File:** `modular/buildings/horticulture_building.blend`
- **Final SHA-256:** `d69336ba6e4a92820bf809abcd971cc4754de334c67a48079a56cd87ca93eb05`
- **Address / GIS:** 625 Agriculture Mall Drive, West Lafayette, IN 47907 (Purdue GIS FID 232, 14-vertex U-shaped footprint, `local_coordinates = True`, `placement_origin_xy_m = [-61.82494487966297, -630.9233289999372]`, `Scene = Scene`, `Collection = Asset_horticulture_building`, `Z_min == 0.0000`, `Z = [0.00, 17.50] m`)
- **Strict Reopened Audit (`audit_r01.json`, `PLANE_TOL = 5.5 mm`):**
  - `111` objects (`67` portable procedural PBR meshes [`323,758` verts / `75,129` faces], `43` invisible native Cycles `AREA` lights, `1` root empty `AssetRoot_horticulture_building`)
  - `52` materials + `5` self-contained packed RGBA graphics (`hort_portal_inscription.png`, `hort_lobby_directory.png`, `hort_botanical_exhibit.png`, `hort_la_masterplan.png`, `hort_chalkboard_lecture.png`)
  - `0` leaked objects, `0` stray cameras, `0 / 43` bad visible lights, `0` unpacked external images/libraries/fonts
  - **`0` exact 2D-clipped different-material SAT coplanar overlaps** (`same_dir = 0`, anti-parallel `= 0` at `<= 5.5 mm`)
  - **`0 / 966` blocked exterior glazing faces**

---

## Complete Architectural & Interior Rebuild (Replacing First-Pass `8.3/10` Shell)

### 1. Photo-Faithful 1926 Historic Exterior (Matched to 15 Primary Sources)
- **Corrected Principal Elevation (`North`, 625 Agriculture Mall Dr):** Replaced the misoriented West-facing flat-roof first-pass shell with the verified **North-facing `HORTICULTURE` carved Indiana limestone portal** (`official_north_portal_purdue_events.jpg`, `sv_north_main_center.jpg`, `sv_nw_ag_mall.jpg`, `sv_ne_ag_mall.jpg`) featuring recessed glazed dark-bronze double doors, transom, dentiled cornice, twin bronze wall lanterns, wrought-iron Juliet balcony, packed anti-aliased carved limestone `HORTICULTURE` entablature frieze, triple `1-wide-1` upper central sash windows, symmetric `1-2-1` flanking bays, and projecting NW/NE pavilions (`2+3+3` bays).
- **Symmetric Monumental West (`Hort Dr`) & East (`Marsteller St`) Staircase Portals:** Built matching carved Indiana limestone entrance portals on BOTH West (`V = +2.80`) and East (`V = +5.20`) elevations, each crowned by a wrought-iron Juliet balcony, limestone spandrel panel, and a **soaring 2-story semicircular arched staircase fanlight window** with radial dark-bronze mullions, limestone keystone, and smooth 16-segment curved exterior limestone arch voussoirs & interior white-plaster reveals (`sv_west_north.jpg`, `sv_east_mid.jpg`).
- **Authentic Terracotta Clay-Tile Hipped Roof Complex (`Z_eave = 11.73..12.04 m`, `Z_ridge = 14.63 m` matching GIS `Extrution = 48 ft`):** Built interlocking russet terracotta clay-tile hipped roof slopes over all 3 wings with deep `0.96 m` overhanging dark-brown boxed eaves & verdigris-patinated copper gutters, recessed West Wing flat gray HVAC well housing 7 rooftop units, East Wing NE flat deck with twin stainless exhaust stacks, 3 pitched terracotta courtyard roof dormers, 4 central-bar south-slope monitors, and the tall red-brick East-Wing courtyard chimney (`Z = 17.50 m`) with limestone cap (`esri_z20_aerial_hort.jpg`, `sv_se_garden_oblique.jpg`).
- **U-Shaped South Courtyard & 1-Story West-Wing Annex:** Built the South Courtyard glazed entrance portal, 1-story flat-roofed brick courtyard annex hugging the East face of the West Wing with 4 dark ribbon windows & limestone coping, South-end West Wing service door & sunken concrete egress stairwell with steel guardrail (`sv_sw_oblique.jpg`, `sv_se_garden_oblique.jpg`), and airtight concave courtyard corners.
- **Calibrated Masonry & Glazing:** Deepened variegated 1926 Purdue dark crimson-brown running-bond brick (`HORT_Brick`), warm Indiana limestone plinth/belt course/sills/pilaster capitals, dark-bronze 1-over-1 double-hung sash windows with clear anti-reflective glass and 4-sided interior white-plaster reveal liners (`0 / 966` blocked glazing).

### 2. Complete 3-Story Walkable Furnished Interior (`L1 / L2 / L3`, 100% Native Illumination)
- **Both Monumental Arched-Window Switchback Stairwells (`L1 -> L2 -> L3`):** Closed-stringer terrazzo & oak switchback staircases with smooth monolithic sloped white-plaster soffits (zero sawtooth undersides), grounded mid-landing support columns, wrought-iron balustrades & oak handrails, continuous floor-band stairwell plaster liners (zero exposed brick bands), code-compliant top-landing safety guardrails, and airtight plastered 3F ceilings.
- **Level 1 (`Z = 0.20..3.85 m`):**
  - *North Entry Lobby & Centennial Exhibit Hall:* Speckled terrazzo floor w/ brass strips, oak wainscoting & baseboards, central circular walnut botanical exhibit kiosk, glass display vitrine, packed `HORT_LobbyDirectory` & `HORT_BotanicalExhibit` wall graphics, oak benches, reception desk, lush 12-frond potted palms, brass chandeliers.
  - *South Courtyard Conservatory Vestibule:* Rich terracotta tile floor, botanical display benches lined with lush terracotta-potted specimens, glazed double doors opening to the South Courtyard.
  - *HORT 117 Historic Lecture Hall:* Solid plastered South wall mounting framed slate-green `HORT_Chalkboard`, oak professor's podium, 5 rows of solid-oak lecture tables & 45 contoured chairs.
  - *East Wing Plant Physiology & Fruit-Packing Teaching Lab:* Black chemical-resistant epoxy island lab benches with panelized oak cabinet doors, stainless pulls, recessed stainless sinks & goosenecks, compound microscopes, potted specimens, stainless fume hood, whiteboard & specimen bookcases.
  - *1F Tiled ADA Restrooms & SW Soil/Propagation Prep Lab:* Subway-tile wainscot strictly clear of exterior sills, double paneled oak/granite vanity with 2 true 3D hollow recessed white porcelain sink basins, goosenecks, glossy mirror & commercial toilet stalls, plus SW prep benches & stainless walk-in cold-storage door.
- **Level 2 (`Z = 4.05..7.65 m`):**
  - *Grand Landscape Architecture Drafting & Design Studio:* Maple hardwood floor, 12 tilted oak drafting tables with parallel rules, vellum sheets & stools, architectural site-model critique table, solid plastered North wall mounting oversized cork pin-up boards with packed `HORT_LAMasterplan` boards, flat-file blueprint drawers.
  - *HLA Department Main Office & Reception Suite* + *2 South Faculty Suites* + *HORT 222 Walnut Seminar Conference Room* (14 chairs, whiteboard, bookcases, chandeliers) + *4 East Wing Private Faculty Offices* + *2F Faculty Advising Office* + *2F Graduate Student Collaboration Lounge* + *2F Tiled ADA Restroom*.
- **Level 3 (`Z = 7.85..11.45 m`):**
  - *Herbarium & Historic Botanical Reference Library:* Reading tables with emerald glass banker's lamps & contoured chairs, brass chandeliers, floor-to-ceiling stocked oak/walnut bookstacks, framed botanical lithograph.
  - *Molecular Horticulture & Plant Genetics Research Lab:* Black epoxy research benches, recessed stainless sinks, twin upright stainless `-80°C` ultra-low freezers/incubators, lab whiteboard & linear LED troffers.
  - *Senior Landscape Architecture Studio:* 12 tilted oak drafting tables & stools.

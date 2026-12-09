# Purdue Campus Environment Data Pack (`env_data_pack`)

Authoritative Wave 0 geospatial, botanical, building-clearance, and roadway-stitching data pack for the **Purdue University West Lafayette Campus Environment, Roads & Landscaping Realism Plan** (root [`README.md`](../../README.md#campus-environment-realism-plan) Section 3).

All datasets are pre-projected into **Purdue Campus Local Metric XY** coordinates, clipped/indexed to the full **8.33 km²** campus partition (`X: [-1500, 1900] m`, `Y: [-1250, 1200] m`), and pre-tagged with exact precinct and Wave 1 road-corridor ownership so parallel Wave 1–3 swarm builders work with zero merge conflicts, zero building clipping, and zero seam cracks.

---

## 1. Coordinate Reference System (CRS) & Spatial Contract

| Parameter | Value |
| --- | --- |
| **Origin (WGS84 / EPSG:4326)** | `ORIGIN_LAT = 40.4274`, `ORIGIN_LON = -86.9137` (Central campus near WALC / Bell Tower) |
| **Latitude scale (`M_PER_LAT`)** | `111040.0` m/deg |
| **Longitude scale (`M_PER_LON`)** | `111412.84 * cos(radians(40.4274))` = `84810.60416539927` m/deg |
| **Forward projection** | `x = (lon - (-86.9137)) * 84810.60416539927`, `y = (lat - 40.4274) * 111040.0` |
| **Axes & units** | `+X` East, `+Y` North, `+Z` Up; metric meters (matching `modular/manifest.json` and `modular/AGENTS.md`) |
| **Campus bounds** | `X ∈ [-1500.0, 1900.0] m` (3,400 m), `Y ∈ [-1250.0, 1200.0] m` (2,450 m) — **8.33 km²** |
| **Seam ownership rule** | Precincts partition campus as half-open `[min_x, max_x) × [min_y, max_y)` (west/south precinct owns shared seam lines; outer east/north borders inclusive) |

---

## 2. Dataset Inventory & Provenance

| File | Description | Primary Source & Retrieval | Coverage / Counts |
| --- | --- | --- | --- |
| [`osm_campus_full.json`](osm_campus_full.json) | Full-campus OSM roads, walkways, cycleways, plazas, parking, landcover, water, barriers, bridges, multipolygons & tagged points | Live Overpass API (`overpass.kumi.systems`), bbox `40.415..40.440, -86.933..-86.890`; cross-checked vs. `purdue_roads.json`, `wabash_river.json`, `audit/engineering_precinct/osm_snapshot.xml` | **7,944 ways** (1,506 roads, 4,392 walks/cycleways, 12 plazas, 308 parking, 1,313 landcover, 27 water, 124 barriers, 57 bridges, 257 amenity ways), **12 multipolygons** (incl. Wabash River), **7,758 tagged points** |
| [`arboretum_plants_full.json`](arboretum_plants_full.json) | Complete Purdue Campus Arboretum georeferenced tree/shrub inventory + mass-planting beds | Live Purdue Arboretum ArcGIS REST `Public_Purdue_Arboretum_Plants/FeatureServer/0` & `/1` ([open-data portal](https://www.arboretum.purdue.edu/open-data/)) | **9,406 individual plants** in campus bbox (out of 12,600 service-wide) + **2,599 mass-planting polygons** (out of 2,723 service-wide) |
| [`building_footprints_mask.json`](building_footprints_mask.json) | Unified 2D clearance polygons & envelopes for all active buildings linked into `purdue_campus_master.blend` | Unified from `modular/manifest.json`, `audit/official_footprints_reference.blend` (507 GIS polygons), `purdue_campus_buildings.json` (1,274 OSM polygons), & `scripts/rebuild_master_clean_53.py` | **836 active buildings** (**533** in campus bbox; 110 detailed + 726 massing): **219** Official Purdue GIS polygons, **605** OSM polygons, **12** clean manifest envelopes (**98.6%** exact polygon coverage) + 134 supplementary unmatched GIS polygons |
| [`road_intersections.json`](road_intersections.json) | Canonical shared intersection anchors, primary corridor owners, roundabout hubs, and Purdue cross-section specs for the 5 Wave 1 road corridors | Derived deterministically from `osm_campus_full.json` road node topology + `street_view_pavement_audit.md` | **991 intersections**, **821 cross-corridor seams** (**160** major arterial seams), **75** signalized, **70** stop-controlled, **6** roundabouts, **10** canonical cross-section profiles |
| [`scripts/site_tools/verify_site_module.py`](../../scripts/site_tools/verify_site_module.py) | Automated headless Blender 5.3 site QA verifier | Project tool (`v1.0.0`) | Checks clean reopen, SHA-256, `//...` relative links, zero building clipping, Z-stack bounds, collection-instance-only foliage/props, LOD/face budgets, boundary clipping; emits structured JSON |
| [`audit/site/env_data_pack/`](../../audit/site/env_data_pack/) | Full-campus & Tier 1 Hero Core visual coverage diagnostic maps + verifier self-test JSON reports | Rendered from exact data pack via `scripts/site_tools/render_coverage_map.py` | `campus_coverage_diagnostic_map.png`, `hero_core_diagnostic_map.png`, self-test reports |

Reproducible generator scripts live in `scripts/site_tools/`:
- `scripts/site_tools/build_osm_arboretum.py`
- `scripts/site_tools/build_building_footprints_mask.py`
- `scripts/site_tools/build_road_intersections.py`
- `scripts/site_tools/render_coverage_map.py`

---

## 3. Data Dictionary

### 3.1 `osm_campus_full.json`
Top-level keys: `schema_version`, `metadata`, `crs`, `precincts`, `counts`, `features`.
- `features.roads[]`: `{id, tags, is_closed, bbox_xy_m, precincts, xy_m, node_ids}` — `primary`, `primary_link`, `secondary`, `secondary_link`, `tertiary`, `tertiary_link`, `residential`, `unclassified`, `service`, `track`, `construction` (1,506 ways).
- `features.walkways[]`: `{id, tags, is_closed, bbox_xy_m, precincts, xy_m}` — `footway` (3,771), `cycleway` (308), `steps` (258), `path` (50), `pedestrian` linear ways, `corridor` (4).
- `features.plazas[]`: Closed pedestrian plazas (`area=yes`, `area:highway`, `place=square`, and Engineering Fountain outer plaza `way 283274215`).
- `features.parking[]`: 308 `amenity=parking` / `parking_space` polygons.
- `features.landcover[]`: 1,313 polygons (`landuse=grass` 892, `natural=scrub` 156, `leisure=garden` 108, `natural=sand` 41, `leisure=pitch` 33, `leisure=park` 25, `natural=wood` 15, `natural=grassland` 14, `leisure=sports_centre` 8, `stadium` 2, `track` 2, etc.).
- `features.water[]` & `features.multipolygons[]`: Wabash River multipolygon (`relation 1603405`, `water=river`), waterway centerline (`relation 2248546`), streams, ponds, and grass/golf multipolygons with stitched `outer_rings_xy_m` and `inner_rings_xy_m`.
- `features.barriers[]` (124) & `features.bridges[]` (57) & `features.amenities_ways[]` (257): walls, retaining walls, hedges, fences, bridges (Myers Pedestrian Bridge, State St / Columbia St / South St / Harrison St bridges), bike racks, fountains, shelters.
- `features.points[]` (7,758): Tagged point nodes strictly inside campus bounds:
  - `natural:tree` (5,343), `highway:crossing` (1,369), `barrier:kerb` (354), `highway:street_lamp` (151), `amenity:bench` (147), `highway:stop` (86), `highway:traffic_signals` (70), `amenity:waste_basket` (57), `amenity:bicycle_parking` (44), `barrier:bollard` (42), `barrier:gate` (32), `highway:bus_stop` (28), `amenity:recycling` (21), `barrier:lift_gate` (7), `amenity:fountain` (3), `amenity:drinking_water` (2).

### 3.2 `arboretum_plants_full.json`
Top-level keys: `schema_version`, `metadata`, `crs`, `counts`, `plants`, `mass_plantings`.
- `plants[]` (**9,406** records inside campus bounds):
  - Identity: `objectid`, `assetid`, `campus`, `district`, `spacestatus`, `family`, `genus`, `species`, `cultivar`, `common_name`, `habit` (`Tree`: 8,356; `Shrub`: 535; `Shrub/Tree`: 490; `Liana`: 24; `Herbaceous`: 1).
  - Pre-mapped Wave 0 `lib_foliage` botanical family (`foliage_family`):
    - `broadleaf_oak_maple`: **4,503** (Northern Red Oak, Sugar/Red Maple, Swamp White Oak, American Sycamore, London Planetree, Elm, Sweetgum, Tuliptree, Black Gum, Zelkova)
    - `ornamental_flowering`: **1,982** (Eastern Redbud, Serviceberry, Flowering Crabapple, Dogwood, Hawthorn, Magnolia, Lilac, Viburnum)
    - `conifer_evergreen`: **1,398** (Eastern White Pine, Norway Spruce, Arborvitae, Juniper, Fir, Hemlock, Yew)
    - `broadleaf_feather_locust_ginkgo`: **935** (Honey Locust, Ginkgo, Common Baldcypress, River Birch, American Yellowwood, Dawn Redwood, Kentucky Coffeetree)
    - `shrub_hedge`: **563** (Boxwood, Spirea, Hydrangea, Yew/Juniper shrubs)
    - `herbaceous_liana`: **25**
  - Dimensions & unit conversions:
    - Raw source fields: `dbh_in` (8,916 measured), `spread_ft` (8,171 measured), `height_ft` (1,532 measured).
    - Precomputed metric fields: `canopy_diameter_m` & `height_m` (feet × `0.3048` when measured; conservative habit/DBH inference when absent, explicitly labeled via `canopy_status` and `height_status`).
  - Location: `lat`, `lon`, `xy_m: [x, y]`, `precinct`.
  - Legacy snapshot verification: 583 / 584 OBJECTIDs from `audit/engineering_precinct/arboretum_plants_snapshot.json` (2026-10-23) match directly; 1 record (`OBJECTID 2219`) was removed from Purdue's live inventory since Oct 2026.
- `mass_plantings[]` (**2,599** polygon beds inside campus bounds): `{objectid, assetid, district, common_name, genus, species, habit, foliage_family, plant_count, area_sqft, centroid_xy_m, bbox_xy_m, precinct, rings_xy_m}` — provides exact outlines for Purdue's campus shrub beds, hedges, foundation plantings, and bioretention rain gardens!

### 3.3 `building_footprints_mask.json`
Top-level keys: `schema_version`, `metadata`, `crs`, `counts`, `buildings`, `supplementary_gis_footprints`.
- `buildings[]` (**836** active master buildings; **533** overlapping campus bbox):
  - `id`, `kind` (`detailed`: 110; `massing`: 726), `collection`, `file`, `in_campus_bounds`, `precincts`, `footprint_source` (`official_purdue_gis_footprint`: 219, `osm_building_footprint`: 605, `manifest_bounds_world_m`: 12), `match_iou`, `official_gis_fid`, `osm_way_id`, `placement_origin_xy_m`, `centroid_xy_m`, `model_bbox_xy_m`, `footprint_bbox_xy_m`, `envelope_bbox_xy_m`, `z_bounds_m`, `area_m2`, `polygon_xy_m` (CCW open ring in campus XY meters).
- **Data hygiene fixes applied during compilation:**
  - Automatically strips origin-stretched `(0, 0)` AABB artifacts present in 8 `manifest.json` `bounds_world_m` entries (e.g., `wiley_hall`, `massing_grissom_hall_01fd0e0`, `massing_hawkins_hall_282335f`, `massing_hillel_36d2ba1`, `massing_phi_delta_theta_258cddd`, `massing_hall_of_data_science_and_ai_dsai_c8a41cc`, `massing_house_301836574_fff1661`) by selecting tight clean bounds (`source_bounds_world_m` / `exterior_bounds_world_m`) and snapping to exact Official GIS / OSM polygons.
  - Resolves `massing_purdue_football_performance_complex_f106c29` (known master location conflict at `(-5.6, 0.0)`) to its true Official Purdue GIS footprint north of Ross-Ade Stadium so it never falsely masks WALC or Bell Tower Plaza.
- **Enforced clearance policy (`clearance_policy_m`):**
  - Building interior (`0.0 m`): strictly forbidden for all raised hardscape, roads, walks, curbs, props, and plants (`verify_site_module.py` hard fail).
  - Curbs, street furniture, lampposts, benches, signs, and shrub beds: `≥ 0.5 m` outside `polygon_xy_m`.
  - Tree trunks: `≥ 1.5 m` minimum (`2.0–2.5 m` recommended for mature oaks/sycamores/maples).

### 3.4 `road_intersections.json`
Top-level keys: `schema_version`, `metadata`, `crs`, `counts`, `cross_sections`, `corridors`, `roundabouts`, `major_arterial_seams`, `intersections`.
- **5 Wave 1 Road Corridors (mutually exclusive `way_ids`, zero overlap):**
  1. `roads_mitch_daniels_state` (224 ways, 323 owned intersections): Mitch Daniels Blvd, W/E State St, Wiggins St, Fowler Ave, S/N River Rd, Tapawingo Dr, Columbia St, South St, Chauncey & river bridges.
  2. `roads_stadium_northwestern` (89 ways, 182 owned intersections): Northwestern Ave, W Stadium Ave, Stadium Mall Dr, Cherry Ln, N Steven Beering Dr, Tower Dr, John R. Wooden Dr, Vine St, Waldron St.
  3. `roads_central_ns` (92 ways, 250 owned intersections): University St, N/S Grant St, Sheetz St, N/S Russell St, Oval Dr, Marsteller St, Chauncey Ave, N/S Salisbury St, Pierce St.
  4. `roads_west_south` (162 ways, 236 owned intersections): Martin Jischke Dr, MacArthur Dr, McCormick Rd, Harrison St, Wood St, First/Second/Third St (vehicular segments), Nimitz Dr, Airport Rd, Old US 231, Williams St, Gates Rd.
  5. `roads_parking_service` (939 service/drive ways + 308 OSM parking lot polygons): Campus surface lots, ADA bays, service drives, loading aprons.
- **Cross-Corridor Stitching Protocol:**
  - At every shared intersection (`is_cross_corridor_seam = true`), `primary_owner_corridor` (ordered by `CORRIDOR_PRIORITY`) builds the intersection box asphalt, corner curb fillets (`curb_radius_m`), crosswalk bars, and signals.
  - Secondary corridors terminate their asphalt/curb ribbons cleanly at `stop_bar_offset_m` from `anchor_xy_m` along each leg's exact `bearing_deg`, preventing double-placed pavement and Z-fighting.
  - Each Wave 1 road builder exports its finalized outer curb loops to `research/campus_environment/road_curbs.json` for Wave 2–3 precinct consumption.

---

## 4. Terrain & LiDAR Elevation Reference (IndianaMap / Tippecanoe County)

For Wave 1 `terrain_campus_wabash` (`modular/site/terrain/campus_terrain.blend`):
- **Authoritative DEM Source:** IndianaMap / Indiana Geographic Information Office (IGIO) & Indiana Spatial Data Portal (ISDP) **2018 Tippecanoe County USGS 3DEP QL2 LiDAR** bare-earth hydro-flattened DEM.
  - Horizontal CRS: NAD83 / Indiana State Plane West Zone (EPSG:2966, US Survey Feet).
  - Vertical Datum: NAVD88 (GEOID12B); native DEM pixel resolution 2.5 ft (~0.76 m), pulse density ≥ 2 pts/m².
- **Project Elevation Calibration & `Z = 0.000 m` Building-Pad Lock:**
  - West Lafayette campus core plateau (`X ∈ [-1050, +350]`, `Y ∈ [-850, +600]`) lies around ~187–191 m NAVD88 (~614–627 ft) and is represented as a flat calibrated datum **`Z = 0.000 m`** beneath all active building pads (`Z_subgrade = -0.020 m` under flat pads so zero buildings float or sink; checked automatically by `verify_site_module.py`).
  - **Key Topographic Transitions Outside Flat Core Pads:**
    - **Slayter Hill (`X ∈ [-1050, -720], Y ∈ [480, 740]`):** Natural amphitheater hillside rising ~10–14 m above Slayter Center bowl to the north/northwest rim.
    - **State Street Hill & Wabash Valley Descent (`X > 480` east of Chauncey Village):** Gentle-to-moderate descent (~25–30 m total drop from ~188 m at Chauncey down to ~158 m NAVD88 normal Wabash River water surface near `X ≈ 1320–1550`).
    - **Wabash River Channel (`X ≈ 1300–1560`, `relation 1603405`):** ~130–180 m wide river channel flanked by Tapawingo Park, Wabash Heritage Trail, and riprap embankments, spanned by **John T. Myers Pedestrian Bridge**, **State St / Columbia St / South St Bridges**, and **Harrison St Bridge** (57 OSM bridge ways included in `osm_campus_full.json`).

---

## 5. Twelve-Precinct Reference Guide

Cross-referenced against [`street_view_pavement_audit.md`](../../street_view_pavement_audit.md), [`audit/engineering_precinct/README.md`](../../audit/engineering_precinct/README.md), Purdue's *Giant Leaps Master Plan* (Rundell Ernstberger Associates / Kimley-Horn), State Street Redevelopment Project documentation, and Purdue Arboretum Explorer:

| Precinct ID | Tier / Wave | Bounds `X × Y` (m) | Active Bldgs | Arboretum Plants (Beds) | Character, Hardscape Ratios & Real Purdue References |
| --- | :---: | --- | ---: | ---: | --- |
| `precinct_centennial_walc` | T1 / W2 | `[-160, 280] × [-130, 90]` | 18 | 400 (258) | **75–85% hardscape / 15–25% softscape** (`street_view_pavement_audit.md` §1): WALC west architectural concrete + red clay brick paver concourse (30.5–38.1 m wide), Bell Tower 15.2×15.2 m Flemish-bond brick terrace, ME breezeway (9.1–12.2 m), Potter Quad (13.7–18.3 m), tiered 0.46–0.61 m Bedford limestone seatwalls, sunken bioswale rain gardens, sycamore/honey locust tree grates. |
| `precinct_engineering_mall` | T1 / W2 | `[-160, 280] × [90, 380]` | 25 | 636 (213) | Formal Beaux-Arts / campus mall (`street_view_pavement_audit.md` §2; ECN Cam05 archive): 19.6 m dia flush Engineering Fountain plaza (`way 283274215`, anchor `(-7.80, 137.93)`), 6.1–7.3 m central concrete spine with brick soldier borders, 4 quadrant-wedge lawns + 2 symmetrical 60–70×22–28 m north parterres, double allées of mature Red/Shumard Oak & Honey Locust, Neil Armstrong Hall south apron & statue. |
| `precinct_memorial_mall_union` | T1 / W2 | `[-160, 280] × [-370, -130]` | 10 | 669 (238) | Historic sweeping green lawn (Memorial Mall), Oval Drive loop, Founders Park / Loeb Fountain brick plaza, Purdue Memorial Union (PMU) Grant St & State St terraces, Stewart Center & Hicks Library plaza, Purdue Arch, John Purdue's Grave, mature legacy oaks/elms/tuliptrees, historic fluted black acorn lampposts. |
| `precinct_third_street_promenade` | T1 / W2 | `[-700, -160] × [-130, 90]` | 25 | 473 (241) | 2020–21 Student Success Corridor (`street_view_pavement_audit.md` §3): 30.5–35.6 m corridor with **6.7 m (22 ft) central branded asphalt cycle track** (Motion "P", Boilermaker Special, Bell Tower, "Every Giant Leap" graphics, white stripes), flanking **3.6 m (12 ft) concrete walks** with 0.6 m red brick bands, 6" curbs, and **1.8–3.0 m linear sunken bioswales** + limestone seatwalls fronting Krach, Lawson, Bechtel, Armory, Elliott. |
| `precinct_west_academic_beering` | T2 / W3 | `[-700, -160] × [-370, -130]` | 29 | 474 (167) | Beering Hall, Math Sciences, Felix Haas, Stone, Matthews, Schleman, Honors College North & South courtyards, University St / Russell St walks, formal brick/concrete academic quads with mature canopy shade. |
| `precinct_north_central_quads` | T2 / W3 | `[-700, -160] × [90, 380]` | 30 | 380 (118) | Heine Pharmacy, Wiley Hall, Wiley Dining Court, Tarkington south lawn, Purdue Mall west edge, residential-to-academic transition lawns & diagonal concrete walks. |
| `precinct_north_athletics` | T2 / W3 | `[-700, 280] × [380, 1200]` | 95 | 1,074 (284) | Ross-Ade Stadium & north plaza, Mackey Arena & Boilermaker Statue plaza, Lambert Fieldhouse, Cary Quadrangle inner courtyards, Kozuch Football Performance Complex, wide concrete game-day concourses, tailgating lawns, and athletics parking aprons. |
| `precinct_south_campus_ag` | T2 / W3 | `[-700, 280] × [-1250, -370]` | 77 | 1,870 (630) | Krannert, Rawls, Ag Admin, Lilly, Hansen, Whistler, ABE, Vet Med, **Jules Janick Horticulture Garden** (highest botanical density on campus: 1,870 trees + 630 planting beds!), Agricultural Mall, Harrison St corridor. |
| `precinct_west_res_corec` | T2 / W3 | `[-1500, -700] × [-370, 380]` | 42 | 1,555 (262) | France A. Córdova Co-Rec, Boilermaker Aquatic Center, Earhart/Shreve/Hillenbrand/McCutcheon/Harrison/First Street Towers residential quads, Martin Jischke Dr divided boulevard, Amelia Earhart Statue, striped intramural athletic fields. |
| `precinct_discovery_park` | T3 / W3 | `[-1500, -700] × [-1250, -370]` | 12 | 1,128 (127) | Birck Nanotechnology, Bindley Bioscience, Burton D. Morgan, Convergence Center, modern campus research park with native prairie beds, stormwater detention ponds, wide multi-use paths, Harrison/Jischke roundabout. |
| `precinct_slayter_north_res` | T3 / W3 | `[-1500, -700] × [380, 1200]` | 25 | 644 (20) | Slayter Hill amphitheater slope & Slayter Center bandshell, north intramural fields, NW Greek/cooperative houses, wooded edges & Cherry Ln / McCormick corridor. |
| `precinct_chauncey_riverfront` | T3 / W3 | `[280, 1900] × [-1250, 1200]` | 170 | 103 (41) | Chauncey Village urban brick streetscape (W State St / Chauncey Ave / Northwestern Ave), State Street Hill descent, Tapawingo Park, Wabash Heritage Trail, Wabash River channel & 3 river bridges into Lafayette. |

---

## 6. Automated Site QA Verifier (`scripts/site_tools/verify_site_module.py`)

Run from the repository root (works both via `python3` wrapper on WSL/Linux/Windows and directly via `blender.exe --background ... --python ...`):

```bash
# Verify a Wave 0 library
python3 scripts/site_tools/verify_site_module.py modular/site/libraries/campus_foliage_library.blend \
  --module-type library_foliage --report audit/site/lib_foliage/verify.json

python3 scripts/site_tools/verify_site_module.py modular/site/libraries/campus_materials_library.blend \
  --module-type library_materials --report audit/site/lib_materials/verify.json

python3 scripts/site_tools/verify_site_module.py modular/site/libraries/campus_props_library.blend \
  --module-type library_props --report audit/site/lib_props/verify.json

# Verify a Wave 1 terrain or road corridor
python3 scripts/site_tools/verify_site_module.py modular/site/terrain/campus_terrain.blend \
  --module-type terrain --report audit/site/terrain_campus_wabash/verify.json

python3 scripts/site_tools/verify_site_module.py modular/site/roads/roads_mitch_daniels_state.blend \
  --module-type roads --report audit/site/roads_mitch_daniels_state/verify.json

# Verify a Wave 2/3 precinct
python3 scripts/site_tools/verify_site_module.py modular/site/precincts/precinct_centennial_walc.blend \
  --module-type precinct --precinct-id precinct_centennial_walc \
  --report audit/site/precinct_centennial_walc/verify.json
```

**Hard Pass/Fail Gates Verified Automatically:**
1. `clean_reopen` — Opens cleanly in Blender 5.3 headless; records exact file SHA-256 & byte size.
2. `portable_links` — Zero absolute paths; 100% `//...` relative links with existing targets; zero missing external images.
3. `zero_building_clipping` — Checks every raised mesh face centroid & every instance origin against `building_footprints_mask.json` (`0.0 m` interior forbidden, `≥ 0.5 m` curb/prop clearance, `≥ 1.5 m` tree trunk clearance, and `Z = 0` building-pad lock for terrain).
4. `z_stack_bounds` — Enforces Section 3.2 Z-stack ranges (and local `Z = 0` contact for Wave 0 library assets).
5. `instance_only_foliage_props` — Ensures every tree/shrub/prop in road & precinct modules is a linked collection instance (zero raw mesh duplicates).
6. `face_lod_budgets` — Checks LOD0 (`20–45k`), LOD1 (`5–15k`), LOD2 (`1–3k`), prop budgets (`≤ 6k`), and precinct static hardscape cap (`≤ 150k`).
7. `boundary_clipping` — Verifies precinct instances stay strictly within `[min_x, max_x) × [min_y, max_y)`.

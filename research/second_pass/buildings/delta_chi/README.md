# Second-Pass Research Dossier — Rank 118: Delta Chi (`delta_chi`)

## 1. Identity & manifest contract
- **Name:** Delta Chi fraternity house (Purdue chapter), 501 N. Russell St, West Lafayette, IN 47906. Since 2024–25 marketed as **"501 Russell"** private student housing (34 single/double rooms + meal plan, https://501russell.com/). July 2023 Street View still shows the brass **ΔΧ** pediment letters, a Delta Chi brick monument sign and a red "DCHI" A-frame sign; the "501" address fascia is present in both. The asset keeps the Delta Chi identity (ΔΧ letters, monument sign) and the "501" fascia, exactly as photographed in 2023.
- **Built:** 1952 (Tippecanoe County assessor, `audit/delta_chi/tippecanoe_parcel_501_russell.json`); **25,352 ft² finished** (`audit/delta_chi/finished_sqft_501_russell.json`) ≈ basement + 1st + 2nd + attic.
- **Manifest contract (`modular/manifest.json`, unchanged):** id `delta_chi`, kind `detailed`, file `buildings/delta_chi.blend`, scene `Scene`, collection `Asset_delta_chi`, object prefix `DCI_`. Placement origin (local frame = footprint area centroid) campus X = −496.6966, Y = 238.5353; local +X east, +Y north, Z up from grade, no rotation.

## 2. Primary sources (archived in `audit/delta_chi/second_pass/sources/`, SHA-256 in `source_index.json`)
1. **Indiana statewide building footprint, OBJECTID 409891** (EPSG:4326 ring; IN GIO, 2018 LiDAR-derived) → `indiana_footprint_oid409891.json`; local frame `footprint_local_frame.json`. Local vertices (m): V0 (6.997, 21.277) · V1 (7.310, −1.998) · V2 (11.963, −1.935) · V3 (12.144, −15.383) · V4 (−13.186, −15.725) · V5 (−13.354, −3.311) · V6 (−6.117, −3.214) · V7 (−6.444, 21.096). T/L plan: **south wing** E–W 25.3 m × 12.2–13.4 m; **north wing** N–S 13.4 m wide, extends 23.3 m north of the south wing. Footprint ~650 m².
2. **2018 Indiana NDHM LiDAR** (5 ft grid, IN State Plane West US-ft, heights ft→m) → `in2018_29951885_12_ndhm.tif`, sampled on a 1 m local grid in `lidar_ndhm_delta_chi.json`.
   - Eaves 6.9–7.3 m on all walls.
   - **South wing: E–W gable roof**, ridge along y ≈ −9.45 at **11.0–11.2 m**, full length → gable ends east and west (not hipped).
   - **North wing: N–S ridge** at x ≈ −0.3…+0.3, **11.0–11.1 m**; both long sides read 9.4–9.7 m at ~5 m from the ridge (continuous shed-dormer walls) and 7.1–7.2 m at the wall line.
   - **Chimneys 12.2–12.5 m:** south-wing west gable (x ≈ −12.5, y ≈ −7.5), south-wing east gable at ridge (x ≈ 11.8, y ≈ −9.3), north-wing north end (x ≈ −3, y ≈ 21.3).
   - x = 7…10, y = 5…10 at 6.1–6.6 m: east entrance pavilion + street tree canopy (overlap; pavilion modelled from photos).
3. **Esri World Imagery** z19/z20 (+ footprint overlays) → `esri_z19_*.jpg`, `esri_z20_*.jpg`: 6 gabled dormers on the south slope of the south wing; one gabled dormer on each end of the south wing's north slope (outside the north wing); shed-dormer bands on both sides of the north wing; north chimney; flat-roofed ramp/landing along the north wing east face; basketball half-court + parking west; lawn plaza with monument sign NE; concrete walks and raised planters south.
4. **Google Street View** (static thumbnails; `gsv_log.json`, `gsv_zoom_log.json` record pano id, pano local xy, yaw, pitch, FOV, date):

| file(s) | pano | date | pano local xy | view |
|---|---|---|---|---|
| gsv_02{c,l,r} | 4tJspnsapm_rCPKrXMhUww | 2023-07 | (30.2, 0.0) | east elevation from Russell |
| gsv_03{c,l,r} | 3cL9Sw1VBti99c-q69Jq6g | 2023-07 | (29.9, 20.0) | NE oblique, north wing + pavilion |
| gsv_04{c,l,r} | mYVV0WeIOegmKQaNO6CIXw | 2023-07 | (30.3, −20.3) | SE oblique, south-wing east gable + pavilion |
| gsv_05/09 | 9Ec7H…, f7rX5… | 2023-07 | (30.3, −30/−40) | south facade from SE |
| gsv_08 | nwr0bqRppKTX0541xCTq5Q | 2023-07 | (29.6, 40.1) | north end from NNE |
| gsv_z01, z16 | 1TxzZk4iekxpJaN4f01oJA | 2023-07 | (30.1, 10.0) | pavilion entry, pediment ΔΧ |
| gsv_z02/z03/z17/z18 | 3cL9…, 4tJs… | 2023-07 | | east bays, dormer band |
| gsv_z04/z19 | wUHcTRvNnZin-b-hZqgCrQ | 2023-07 | (30.3, −10.0) | south-wing east gable |
| gsv_z05/z06/z15/z21 | xxKe6p…, nwr0b… | 2023-07 | (29.6, 40–50) | north gable, stair bump-out, chimney |
| gsv_z13/z14/z20 | mYVV…, f7rX… | 2023-07 | | south facade, bay window |
| gsv_01, z07–z12, gsv_06/07 | t9N-r2…, Ky1wa…, zl6Na…, 04556…, ijWe4…, kW5eI… | **2007-09** | x ≈ −29 (Waldron St/alley) | west faces (only imagery available) |

5. **Owner photos — 501russell.com gallery** (uploads 2025-05/06; exact URLs in `photo_provenance.json`): `photo_501russell_061_south_facade_2021.jpeg` (2560×1920, EXIF 2021-08-06, south facade looking east) + 27 interior photos (formal living room, game room, lounges, attic rooms, kitchen, serving line, study, conference, gang bath, showers, laundry, double rooms). Full set of 141 gallery images is in `audit/delta_chi/gallery_ref_*` (first-pass fetch).
6. Assessor/OSM context: `audit/delta_chi/tippecanoe_parcel_501_russell.json`, `osm_501_russell_way_5330097.json`.

## 3. Massing, levels and roof (measured / estimated)
| item | value | basis |
|---|---|---|
| grade | 0.0 (site nearly flat; Russell sidewalk ~0.3 below lawn, retaining wall) | GSV |
| 1st floor | **+0.75** (4 risers at entry stoop + landing) | z01 |
| 2nd floor | +3.70 | window heads/sills in z01, gsv_04c (est.) |
| attic floor | +6.65 | eave 7.0–7.2 LiDAR (est.) |
| eave / cornice | **7.05** | LiDAR |
| north wing shed-dormer wall top | **9.65**, walls at x = xc ± 5.0 (xc = 0.28) | LiDAR 9.4–9.7 |
| ridges | **11.10** both wings | LiDAR 11.0–11.2 |
| chimneys | 12.3–12.5 | LiDAR |
| basement | −2.45 floor (game room, laundry; window wells est.) | gallery 36/43; 25,352 ft² |
| south wing roof | gable E–W, pitch ≈ 34°, 6 gabled dormers south, 2 on north slope ends | LiDAR + aerial |
| north wing roof | lower slope eave→8.0, continuous white vinyl shed-dormer wall to 9.65 with gabled dormer fronts at ~3.2 m spacing, low-pitch upper roof to ridge | LiDAR + gsv_04c, z17/z18 |
| east entrance pavilion | centred y ≈ +10.5, 6.5 m wide, projects ~2.0 m; brick piers, open semicircular rowlock-brick arch, brick pediment (apex ≈ 8.2) with white raking cornice and brass **ΔΧ**, recessed 2nd-floor balcony w/ white picket railing, white "501" fascia, aluminium storefront entry (sidelight | black double door | sidelight), concrete stoop 4 steps, 3 white pipe rails, lantern sconces | z01, z16, gsv_04c |
| north stair bump-out | x −5.5…−1.2, projects 0.9 m north of V7–V0 wall, shed roof at eave, half-level stair windows, ground door + flat gray canopy, chimney rising above ridge | z15, z21 |

## 4. Facade opening schedules (white vinyl/painted wood double-hung, limestone sills, flat brick soldier heads)
- **East – north wing (Russell St, main):** S→N: red standing-seam-roof box bay (1st floor) + 1 window above; 3 bays of 1/1; **pavilion**; 1 bay; downspout; 3 bays. 2nd floor matches bays. ADA ramp with brick parapet + white rail runs north from the stoop along the facade. Stone water-table band at ~1st-floor sill.
- **East – south wing gable end:** 2nd floor 3 × 6/6; 1st floor 2 windows (south one large 6/6, north one smaller); 2 small attic windows in gable; white raking cornice with returns; chimney at ridge.
- **South (photo 061, z13, gsv_05, Esri z20):** modelled as a **central projecting pavilion** (building-frame u −5.70…+3.40, face on the footprint line) carrying a low brick cross-gable pediment with white raking cornice; the west and east flanks are set back ~0.6 m (inside corner + return strip visible in photo 061; footprint too coarse to record it, so the recess is taken inward). West flank: 1st floor large 6/6 windows, 2nd floor 1/1 (2 of each visible in photo 061, west end hidden by trees → 3 per floor estimated). Pavilion W→E: 1st floor triple window group, white-surround entry door with 4-light transom flanked by two black lanterns, 6/6 window, narrow brick-lattice vent slot; 2nd floor 3–4 windows. East flank: **white-roofed 3-unit box bay**, 2nd floor 3 windows. Concrete stoop (3 steps). Roof: 6 gabled dormers (two of them rise from the pediment roof). Pavilion extent and pediment pitch are estimates (±0.5 m).
- **North gable end of north wing:** attic louver near apex; east half one column of windows on 2 floors; west half stair bump-out with door, staggered stair windows, chimney.
- **West (2007 only — low confidence):** north wing west face with French doors + steps to a patio, regular windows; south-wing west gable end brick with a door under a red awning, small 6-light windows, round attic vent, chimney (LiDAR), AC condensers. The north-wing west face was **white-painted brick** in 2007 and is modelled that way (latest available evidence; flagged); the south-wing west gable is red brick. A one-storey flat-roofed element with AC units seen in 2007 at the west inside corner is not in the 2018 footprint and is omitted.
- **North slope band / west dormers of north wing:** assumed symmetric with the east (LiDAR shows equal heights both sides).

## 5. Materials
Red-orange running-bond brick (light gray mortar); white painted cornice, rakes, trim and window surrounds; white vinyl lap siding on dormers; charcoal architectural asphalt shingles; rough limestone sills/water table; red standing-seam bay roof (east), white bay roof (south); black aluminium door; gray segmental block retaining walls/planters; concrete walks; black lantern sconces; brass ΔΧ letters.

## 6. Interior evidence (owner photos) and program (layout estimated)
Rooms photographed: formal living room (white fireplace with mantel, leather sofas, wingback chairs, grand piano, large multi-pane window, French doors) · dining/serving line with steam table · commercial kitchen (dark striped cabinets, stainless) · study room (carrels, printer, LVP) · conference room (wood table, black chairs) · lounge (gray sectional, Purdue pennants) · attic lounge (black leather sofas, sloped ceiling) · basement game room (red pool table, red carpet, black theatre recliners, dark wood wainscot) · double rooms (wood loft beds, dark carpet, white wardrobes, desks) · attic rooms (sloped ceilings, gray floors, bunks) · gang bathroom (brown tile, trough sinks, shower stalls) · laundry (front-load washers/dryers).
Plan placement (estimate, no public floor plan): 1st floor – entry hall at the pavilion, formal living room in the south-wing west half (west chimney = fireplace), dining + serving line in the south-wing east half (bay windows), kitchen at the wing junction, study + conference + bedrooms off a N–S corridor in the north wing, north stair. 2nd floor – double rooms on a N–S corridor + south-wing rooms, gang bathroom. Attic – sloped-ceiling rooms in the dormer bands, attic lounge, bath. Basement – game room, lounge, laundry.

## 7. Discrepancies vs first-pass asset (8.0/10)
1. Hipped roof at 9.25 m → **gable roofs, ridge 11.1 m**, gable ends E/W on the south wing, north gable on the north wing.
2. Missing north-wing **shed-dormer bands**, the 6+2 gabled dormers on the south wing, and the **3 chimneys**.
3. Missing **entrance pavilion** (arch, pediment, ΔΧ, balcony, 501 fascia, storefront, stoop, ramp).
4. Uniform window grid → real per-face rhythm, bays, south door, stair bump-out.
5. Sparse site → retaining walls, planters, walks, lawn, monument sign, flagpole, beds, trees.
6. Schematic interior → furnished rooms matched to owner photos.

## 8. Gap register
- West faces: only 2007 imagery; colour and openings low confidence.
- South-facade recess depth (~0.6 m) and break location estimated from photo 061.
- Interior plan unknown (room types photo-verified, positions estimated).
- North wing west dormer band assumed symmetric with east (LiDAR consistent).
- Floor-to-floor heights estimated from eave/sill positions (±0.2 m).
- Basement extent estimated (window wells not photographed).

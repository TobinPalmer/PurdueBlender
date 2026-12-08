# Frieda Parker Hall (`PKRF`, FID 409) — Second-Pass Research Dossier

## 1. Building Identity & Contract
- **Asset ID:** `frieda_parker_hall` (`modular/buildings/frieda_parker_hall.blend`)
- **Official Name:** Frieda Parker Hall (opened August 2020 as Griffin Residence Hall North; renamed 2021)
- **Purdue Code / GIS:** `PKRF` / BuildingShapesZip4 `FID 409`
- **Address:** 401 N. Russell Street, West Lafayette, IN 47906
- **Architects / Team:** Mackey Mitchell Architects (programming & interiors), MSKTD & Associates (architect of record), Gilbane Building Company (design-build), Plenary Group & Corvias (P3)
- **Scale & Program:** 6 stories, 570 upper-class residential beds, 149,000 GSF; ground-floor Chick-fil-A, Jersey Mike's Subs, Dining/Study Commons, Main Residence Lobby & Community Lounge, spanning over the 4th Street Pedestrian Mall breezeway.
- **Preserved Modular Contract:**
  - `Scene`: `Building_frieda_parker_hall`
  - `Collection`: `Asset_frieda_parker_hall`
  - `AssetRoot`: `AssetRoot_frieda_parker_hall` at `(0, 0, 0)`
  - `local_coordinates`: `true` (`placement_origin_xy_m = [-499.7250061035156, 97.4749984741211]`)
  - Transformed GIS FID 409 local bounds: `X [-35.413, 24.464] m`, `Y [-48.867, 49.575] m` (footprint length `98.44 m` N-S, width `59.88 m` E-W).

## 2. Massing & Footprint Fidelity (GIS FID 409 + Esri z19 Aerial)
The building forms an asymmetrical **T-bar / bridged L-plan** around a southwestern landscaped courtyard (`G4`, `esri_z19_aerial_clean.png`):
1. **`EastWing_North`:** `X [5.23, 22.50]` (stepping west to `X = 3.24` at north end `Y [39.22, 49.18]`), `Y [5.48, 49.17]`, with a central north projecting 5-story vertical glazed bay (`X [11.37, 14.42], Y = 49.57`).
2. **`WestWing`:** `X [-35.01, 5.23]`, `Y [5.55, 22.84]` (stepping south to `Y = 3.53` at west end `X [-35.02, -25.27]`), with a central west projecting 5-story vertical glazed bay (`X = -35.41, Y [11.66, 14.71]`).
3. **`EastWing_South`:** `X [5.08, 22.37]`, `Y [-48.86, -4.54]` (with a recessed SW step-back `X [5.06, 11.15], Y = -46.60` hosting a 5-story corner glazed bay, and a west-facing stair/elevator core bump-out `X = 4.54, Y [-15.31, -4.52]`).
4. **Angled 6-Story Projecting Glass Sky-Lounge Tower:** Exact GIS skew `((22.31, 12.82), (24.46, 12.36), (22.81, 4.66), (15.91, 6.14))` (~12.1° rotation), projecting east over the main Russell Street entry supported by two round architectural concrete columns (`sv_02`, `sv_12`, `18220_00_N59`). Its 6th floor rises taller (`~24.4 m`) as a clerestory crowned by a cantilevered champagne-metal cornice (`~24.8 m`).
5. **Open Ground-Floor Breezeway + 5-Story Glazed Skybridge:** Spanning `Y [-4.54, 5.48]`, `X [10.26, 15.90]`. Ground level is a fully open pedestrian/bike passage (`Z = 0..4.2 m`) supported by 4 round concrete columns; floors 2–6 form a crisp glass skybridge (2F recessed slightly under the 3F–6F spandrel plane as verified in `sv_02` and `18220_00_N59`).
6. **6-Story Exposed Glazed Switchback Stair & Precast Concrete Core Tower (`G4`):** Positioned at the NW courtyard corner of `EastWing_South` (`X [4.54, 10.26], Y [-15.31, -4.54]`), combining a transparent floor-to-ceiling curtainwall stair/lobby bay on the north half (`Y [-10.0, -4.54]`) with a towering smooth architectural precast concrete elevator shear shaft on the south half (`Y [-15.31, -10.0]`, rising to `Z ~ 24.6 m`).
7. **Rooftop Architecture (`esri_z19_aerial_clean.png`):** White TPO membrane roofs inside raised brick/coping parapets, with **three open-top louvered/screened rooftop mechanical wells** containing twin parallel grey AHUs and silver ductwork (`EastWing_North`, `EastWing_South`, `WestWing`) rather than solid opaque limestone blocks.

## 3. Elevation & Material Calibration
- **Story Heights:** Ground floor `1F = 4.20 m` (`Z = 0.00..4.20 m`); residential floors `2F–6F = 3.60 m` each (`Z = 4.20, 7.80, 11.40, 15.00, 18.60, 22.20 m`); main brick parapet top `Z = 23.00 m`; angled glass tower cornice `Z = 24.80 m`; precast core top `Z = 24.60 m`; rooftop HVAC screens `Z = 25.40 m`.
- **Brick Masonry (`sv_01..sv_05`, `purdue_housing_exterior.jpg`):** Rich, deep Purdue red-brown running-bond brick with subtle darker clinker variation (calibrated for neutral `MULTIPLE_SCATTERING` daylight so sunlit faces never wash out pink/salmon).
- **Precast Limestone / Cast-Stone Trim:** Warm light-buff Indiana limestone watertable base, wide 1F–2F continuous belt course, projecting window sills under every punched window, continuous thin 5F–6F stringcourse, and perimeter parapet coping.
- **Champagne-Silver Architectural Metal & Curtainwall:** Warm beige-taupe / champagne-silver anodized aluminum mullions, transoms, spandrel panels, and projecting 1F storefront canopy fascias (`sv_01..sv_05`, `sv_12`).
- **Fenestration Rhythm (Verified):**
  - `EastWing_North` East (Russell St.): NE 5-story vertical glazed bay + 8 punched 2-part windows (`2F–6F`); 1F = 2 tall punched windows north + floor-to-ceiling storefront & door under canopy + brick pier + recessed main entry double doors (`sv_01`, `sv_05`, `sv_12`).
  - `EastWing_South` East (Russell St.): 10 punched windows + SE 5-story vertical glazed bay (`2F–6F`); 1F = floor-to-ceiling commons storefront & door under canopy (north half) + 3 tall punched windows & bike racks (south half) (`sv_02`, `sv_03`, `sv_04`).
  - `North` & `West` End Elevations: Symmetrical `2 punched + central projecting 5-story glazed bay (over 1F vestibule) + 2 punched` (`G2`, `sv_05`, `sv_08`).
  - `South` End Elevation: `2 punched` on east face + recessed SW corner 5-story vertical glazed bay (`sv_04`, `sv_10`).
  - `WestWing` South (Courtyard): 8 punched bays along main facade + 2 bays & corner glazed bay on SW step-out (`2F–6F`); 1F = continuous Chick-fil-A & Jersey Mike's retail storefront curtainwall under champagne canopy (`G4`).
  - `EastWing_South` West (Courtyard): Precast core + exposed glazed stair tower + 8 punched bays (`2F–6F`) over 1F commons storefront & brick (`G4`).

## 4. Verified Interior Program
1. **1F Main Residence Lobby & Community Lounge (`G7`):** Polished concrete floor, round concrete columns, recessed drywall ceiling clouds, **terracotta/burnt-orange front desk alcove framed by teal-green wall** with wood-slat desk & white stone counter, navy & burnt-orange armchairs on charcoal rugs, blond-wood drum coffee tables, billiards table & blue-and-white ceramic tile kitchen lounge at north end; mailroom & laundry beyond.
2. **1F Ground-Floor Retail Dining (`WestWing` South, `G4`):** **Chick-fil-A** (west half: red/white subway-tile order counter, menu boards, wood booths & café tables, kitchen line) and **Jersey Mike's Subs** (east half: coastal wood/navy sub counter, glass sneeze guard, menu boards, dining tables & stools).
3. **1F EastWing_South Commons & Study Lounge (`18220_00_N59`, `sv_03`):** Open collaborative dining/study tables, lounge seating, restrooms, elevator lobby, and exposed glazed switchback staircase.
4. **2F–6F Angled Glass Sky-Lounges (`G9`):** 2×2 acoustic ceiling grid + two large circular white drum ceiling pendants (visible through east curtainwall), sage-green TV accent wall with Purdue Arch display, charcoal leather club chairs, and two high-top pub study tables with black barstools overlooking Russell Street.
5. **2F–6F Glazed Sky-Bridge & Exposed Switchback Stairwell (`G4`):** Walkable glass-walled bridges with study bar counters, connected directly to the 6-story exposed switchback staircase and warm-coral/wood-slat elevator lobbies.
6. **2F–6F Furnished Semi-Suites & Corner Suites (`tssn-semi-suite.jpg`, `tssn-suite.jpg`):** Double-loaded residential corridors serving semi-suites (`3.11 m × 5.00 m` bedrooms with grounded beds, desks, pedestals, ergonomic chairs, built-in closets; shared dual-sink recessed hollow porcelain vanities; private WC & clear-glass tiled shower rooms) and corner suites with shared living rooms behind the vertical corner glass bays.

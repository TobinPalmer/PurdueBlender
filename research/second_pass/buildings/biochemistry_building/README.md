# Rank 82: Biochemistry Building (`biochemistry_building`, `BCHM`) — Second-Pass Research Dossier

## 1. Authoritative Identity & Manifest Contract
- **Building Name:** Biochemistry Building (`BCHM`) — historic *Agricultural Chemistry Building*
- **Address:** 175 S. University Street, West Lafayette, IN 47907
- **Manifest ID:** `biochemistry_building` (`kind = detailed`, **LOCAL coordinates around `(0, 0, 0)`**)
- **Manifest Contract (strictly preserved):**
  - `file`: `modular/buildings/biochemistry_building.blend`
  - `scene`: `Scene`
  - `collection`: `Asset_biochemistry_building`
  - `root`: `AssetRoot_biochemistry_building` at `(0.0, 0.0, 0.0)`
  - `placement_origin_xy_m`: `[-233.02125685161437, -509.4598104037796]`
  - **Purdue GIS Feature ID:** `FID 238` (`BLDG_ABBR = BCHM`, 34-vertex stepped L-plan footprint, `X = [-40.9390, +23.5321]`, `Y = [-26.2793, +36.9215]`, area `~2,145 m²`)

## 2. Historical & Architectural Synthesis (Ground-Truthed to 18 Indexed Primary Sources)
Constructed in three distinct eras (**1938 Historic South/SE Wing**, **1952 North-East Wing Expansion**, and **1981 Late-Modernist West Research Addition**, with 1985–87 and subsequent lab renovations), BCHM is one of Purdue University's most distinctive Collegiate Georgian Revival + Late-Modernist science complexes. Primary sources (`audit/biochemistry_building/second_pass/sources/source_index.json` — 18 SHA-256-indexed files including Esri z19/z20 aerials, labeled `V0..V33` GIS overlay, 2018 Indiana 5-ft 3DEP LiDAR NDHM GeoTIFF `in2018_29951880_12_ndhm.tif`, and 10 full-color 1200×800 Google Street View captures `sv_01..05`) reveal dramatic ground-truth corrections over the legacy `8.5/10` flat-box model:

1. **Historic 1938 & 1952 L-Shaped Collegiate Georgian Revival Wing (`V3..V16`, East-North & South Wings):**
   - **LiDAR-Calibrated Heights:** Raised Indiana limestone daylight basement (`Z = 0.0..1.65 m`), 2 tall principal brick stories (`L1: 1.65..5.65 m`, `L2: 5.65..9.65 m`), continuous Indiana limestone belt course (`Z = 9.65..9.95 m`), compact `L3` attic-frieze story (`Z = 9.95..12.60 m`) capped by a limestone/brick cornice (`Z = 12.60..12.95 m`), and a **sloped terracotta-red clay-tile hipped mansard roof (`Z = 12.95..15.30 m`)** enclosing a recessed dark-membrane mechanical flat deck (`LiDAR p50 = 14.64–14.73 m, p90 = 15.53–15.59 m`).
   - **Iconic Verdigris-Green Copper Roof Dormers & Central Belfry Cupola (`sv_01..05`, `gis_footprint_overlay_z20.jpg`):**
     - **Arched barrel-vaulted verdigris-copper louvered dormers** marching along the terracotta mansard slopes (`4` South, `5` East facing S. University St, `6` inner West court).
     - **Central square brick & verdigris-copper Belfry Cupola Tower** rising proudly over the East-North wing (`Z = 15.30..24.10 m`, matching `LiDAR max = 24.11 m` and the red peak on `ndhm_bchm_heatmap.png`): red-brick base w/ arched fanlight windows, louvered verdigris-copper lantern belfry, and pyramidal copper spire cap.
   - **Twin Monumental 4-Pilaster Indiana Limestone Classical Entry Pavilions:**
     - **East Hero Portico (facing S. University St, `sv_01`, `sv_02`):** 4 giant-order fluted/chamfered Indiana limestone pilasters spanning L1–L2, carved Art Deco/Classical relief spandrel panels, engraved Indiana limestone entablature (`BIOCHEMISTRY`), recessed dark-bronze main doorway w/ transom, wide limestone stairs w/ wrought-iron handrails, and **twin carved Indiana limestone pedestals topped by globe lanterns**.
     - **South Hero Portico (`V10..V13`, `sv_04`, `sv_05`):** Matching 4-pilaster giant-order Indiana limestone pavilion emblazoned **`AGRICULTURAL CHEMISTRY`**, flanking bronze wall lanterns, limestone entry steps w/ wrought-iron rails, and a **low red-brick & limestone seating terrace patio** with outdoor café tables.
   - **Secondary Entries & Glass-Block Stair Stacks (`sv_01`, `sv_02`, `sv_04`):** Recessed dark-bronze side doors topped by distinctive vertical **translucent glass-block stairwell window stacks**, plus verdigris-green vertical rainwater downspouts and galvanized/terracotta rooftop lab fume-hood exhaust stacks.

2. **1981 Late-Modernist Red-Brick West Research Addition (`V17..V25`, `sv_04`, `sv_05`, `ndhm_bchm_heatmap.png`):**
   - **LiDAR-Calibrated Heights:** Monolithic warm red-brick cubic lab block rising to `Z = 13.20 m` (`LiDAR p25 = 11.95 m, p50 = 13.02 m`), crowned by a **large inset dark-bronze louvered rooftop mechanical penthouse (`Z = 13.20..17.85 m`, matching `LiDAR p90 = 17.72 m, max = 17.94 m`)**, plus the projecting **West stair/connector bay (`V19..V22`, `Z = 14.85 m`, matching `LiDAR p50 = 14.81 m`)**.
   - **Facade Articulation (`sv_05`):** Tall vertical blind brick relief channels, 5 deeply recessed narrow dark-bronze upper-story slit windows, and a **recessed dark-bronze glass entrance connector vestibule (`V15..V17`)** uniting the 1938 and 1981 wings.

3. **Low 1-Story North-West & Inner-Court Service Annexes (`V0..V2` & `V27..V30`, `sv_03`, `ndhm_bchm_heatmap.png`):**
   - **NW 1-Story Brick Receiving Annex (`V0..V2`):** Flat white-membrane roof at **`Z = 4.65 m`** (`LiDAR p50 = 3.93 m, p90 = 4.68 m`, correcting legacy `17.624 m` hallucination!) with 4 white North-facing windows (`sv_03`).
   - **Inner-Court 1-Story Service/Cold-Room Annex (`V27..V30`):** Flat roof at **`Z = 5.30 m`** (`LiDAR p10 = 5.20 m, p25 = 5.32 m`).

## 3. Coherent 3-Story Walkable Interior Program (BCHM 175 S. University St.)
- **Level 1 (`Z = 1.65..5.55 m`, Raised Main Ground Floor matching entry stoops):**
  - **East S. University Heritage Entry Lobby & Grand Terrazzo Stair Hall** (terrazzo floor, walnut/limestone paneling, illuminated `DEPARTMENT OF BIOCHEMISTRY • EST. 1937` heritage plaque & historical equipment display case, grand oak/terrazzo switchback staircase, elevator core).
  - **South Agricultural Chemistry Vestibule & Room 120 Department Office Suite** (reception counter, department head suite, conference table, composite/faculty board).
  - **Tiered Biochemistry Seminar & Lecture Auditorium (1981 West Wing L1)** (raked walnut/navy auditorium seating, presenter lectern w/ biochemical pathway projection screen `PURDUE BIOCHEMISTRY • ENZYME KINETICS`, acoustic wall baffles & recessed downlights).
  - **Shared Core Instrument & Cold-Room Prep Suite** (HPLC/FPLC chromatography benches, `-80°C` ultra-low freezer bank, walk-in `4°C` stainless cold-room door w/ digital temp display, safety shower/eyewash).
  - **4-Wall Subway-Tiled 1F ADA Restrooms** (hollow porcelain double vanity, mirror + linear LED bar, brushed-stainless towel dispenser & open-chute waste bin, wide-open ADA stall w/ 3D toilet & grab bars, frosted daylight glazing).
- **Level 2 (`Z = 5.65..9.55 m`):**
  - **Flagship Molecular Biochemistry Wet Research Labs (East-North & South Historic Wings):** Black epoxy-resin island lab benches w/ reagent shelving, pipettors, analytical balances & microcentrifuges, twin **glass-sash ducted chemical fume hoods** w/ glowing internal work-lights, bio-safety cabinet, emergency shower/eyewash, acid/flammable yellow safety cabinets, and laboratory whiteboards (`BCHM 561 • PROTEIN STRUCTURE`).
  - **Departmental Biochemistry Library & Graduate Study Commons (South Central Portico Bay):** Stocked walnut journal bookcases, collaborative oak study tables w/ emerald bankers lamps & molecular-viewer laptops, framed Purdue/DNA artwork.
  - **West Wing 1981 Proteomics & Mass-Spectrometry Core Facility:** High-precision Orbitrap MS & NMR spectrometer stations, computational workstations, server rack, and glazed corridor observation windows.
  - **Faculty Offices & Stacked 2F ADA Restroom.**
- **Level 3 (`Z = 9.95..12.65 m` — Attic-Frieze Research & Seminar Level):**
  - **Undergraduate Teaching Biochemistry Lab** (6 student wet-lab stations w/ glassware, microscopes, fume hoods & safety signage).
  - **BCHM Conference & Thesis Defense Colloquium Room (South-East Corner)** (long walnut boardroom table w/ 14 leather executive chairs, large 4K presentation screen, framed Purdue campus art & linear architectural pendants).
  - **Graduate Student & Postdoc Computational Office Suite** + **Stacked 3F Restroom**.

## 4. Source Index Summary
All 18 SHA-256-indexed primary files are archived in `audit/biochemistry_building/second_pass/sources/source_index.json` (`bchm_fid238_frame.json`, `esri_z19_bchm_aerial.jpg`, `esri_z20_bchm_aerial.jpg`, `gis_footprint_overlay_z20.jpg`, `in2018_29951880_12_ndhm.tif`, `lidar_ndhm_heights.json`, `ndhm_bchm_heatmap.png`, `gsv_panos_discovered.json`, and 10 Google Street View captures `sv_01..05` wide & zoom).

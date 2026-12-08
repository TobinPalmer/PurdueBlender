# Second-Pass Architectural Research Dossier — Pi Beta Phi (Indiana Delta Chapter House, Rank 99)

- **Stable Building ID:** `massing_house_301838781_891384f`
- **Official Name:** Pi Beta Phi — Indiana Delta Chapter House (Purdue University, Founded 1921)
- **Address:** 1012 W. State Street (NE corner of Mitch Daniels Blvd / W. State St. & N. Russell St.), West Lafayette, IN 47906
- **Purdue ArcGIS FID:** `774` (`BLDG_ABBR = SOPBF`, `Shape__Area = 1,200.90 m²`, 39-vertex footprint)
- **Authoritative Manifest Contract (`modular/manifest.json`):**
  - `local_coordinates: true` (local meters, identity `AssetRoot_massing_house_301838781_891384f` at `(0, 0, 0)`)
  - `placement_origin_xy_m = [-429.57778493112545, -311.88038117902056]`
  - Scene: `Building_massing_house_301838781_891384f`
  - Export Collection: `Asset_massing_house_301838781_891384f`
  - Principal Building Axis Angle: `THETA = +0.865°` CCW from `+X/+Y` (all 39 GIS FID 774 vertices align orthogonally to `< 1 cm`)
- **Baseline Backup:** `audit/massing_house_301838781_891384f/second_pass/baseline/massing_house_301838781_891384f.blend`

---

## Verified Primary Photographic & Aerial Sources (`audit/massing_house_301838781_891384f/second_pass/sources/`)

1. **`esri_z20_aerial_clean.png` & `esri_z20_fid774_overlay.png`** — Esri World Imagery zoom 20 aerial & exact 39-vertex GIS FID 774 overlay confirming the T-shaped truncated-hip dark-shingle roof enclosing a central flat dark-EPDM mechanical well, semicircular South portico, West veranda, North-center sunroom, NE 3-story projection, and SE courtyard patio.
2. **`sv_01_south_front_state_st.jpg` & `sv_02_south_portico_closeup.jpg`** (May 2026) — South front elevation along W. State St. / Mitch Daniels Blvd showing 5 symmetrical bays, 1F/2F red brick w/ white shutters & 1F cream limestone keystones, deep projecting white Georgian cornice, continuous white vertical-paneled 3F attic story, and truncated-hip dark roof.
3. **`sv_03_sw_oblique_state_russell.jpg` & `sv_03b_sw_portico_leafoff_zoom.jpg`** (March 2026, 100% leaf-off!) — Crystal-clear hero views of the iconic 2-story semicircular white-columned South portico (4 tall fluted columns + curved entablature + curved white wrought-iron roof balcony railing), ornate white broken-pediment front doorway w/ wreath & flanking sidelights, 2F portico French window, 2-story West Russell St colonnade, and twin-pot roof chimney.
4. **`sv_04_se_oblique_state_st.jpg` & `sv_09_south_portico_east_angle.jpg`** (May 2026) — SE & East views showing the monumental full-height red-brick exterior chimney in the East notch, SE brick-and-iron fenced courtyard patio, 3-bay South face of the East rear wing, and 4-bay East face overlooking the East parking lot.
5. **`sv_05_west_russell_south.jpg` & `sv_06_west_russell_mid.jpg`** (Aug 2019) — West Russell St closeups showing the carved brick-and-limestone SW corner monument sign (`PI BETA PHI / INDIANA DELTA CHAPTER / FOUNDED 1921`), SW 2-bay wing, and the monumental 2-story open colonnaded West veranda with **6 colossal square white pillars arranged in 3 pairs**, flat white parapet balcony, concrete deck/steps, and white double French porch doors.
6. **`sv_07_west_nw_russell_clear.jpg`, `sv_08_nw_oblique_russell.jpg`, `sv_10_ne_rear_first_st.jpg`** (Aug 2019 & Apr 2026) — NW, North rear & NE views revealing the **6-bay** North wing (2F & 3F shuttered windows), the **1-story white multi-pane glazed North-center sunroom** (`U = -4.22..+1.63, V = 13.78..16.02`) beneath a low dark-shingle roof, the **3-story NE projecting wing** (`U = 8.88..15.52, V = 13.71..16.30`) with West-facing rear service entry door + concrete steps & metal handrails, and the 4-bay NW Russell St wing.
7. **Pennington & Co. Indiana Delta Chapter House Capital Campaign (`audit/pi_beta_phi/sources/pennington_house_campaign.html`)** — Documents real interior spaces: Grand Entry Foyer & rebuilt main staircase/banister, First-Floor Living Room, Lounge, Alcove, and Library, Renovated House Director's Suite, Commercial Kitchen & Dining Hall, Basement Study Space, Reconfigured Guest Room, 2F & 3F Individual Sister Study Rooms, 3F Cold Dorm, and West Porch.

---

## Exact Architectural Specification (Aligned `(U, V, Z)` Local Frame, `THETA = +0.865°`)

### Footprint Blocks (Matching Exact 39-Vertex FID 774 Polygon)
- **South Front Stem:** `U = -10.875 .. +6.235`, `V = -18.18 .. -11.43` (`17.11 × 6.75 m`)
  - **Semicircular South Portico:** Center `(-2.285, -18.18)`, `R_U = 2.505 m`, `R_V = 2.68 m` (`V = -18.18 .. -20.86`)
- **Central Spine:** `U = -10.70 .. +3.40`, `V = -11.43 .. +1.07` (`14.10 × 12.50 m`)
  - **2-Story Open Colonnaded West Veranda:** `U = -11.935 .. -10.70`, `V = -11.62 .. +1.07` (`1.24 × 12.69 m`)
  - **East Chimney & Service Step-Out:** `U = +3.40 .. +4.61`, `V = -11.43 .. -8.30` (`1.21 × 3.13 m`)
- **North Main Wing:** `U = -10.70 .. +15.81`, `V = +0.60 .. +13.78` (`26.51 × 13.18 m`)
  - **North-Center 1-Story White Glazed Sunroom:** `U = -4.22 .. +1.63`, `V = +13.78 .. +16.02` (`5.85 × 2.24 m`, `Z = 0.45 .. 3.95 m`)
  - **North-East 3-Story Projecting Wing:** `U = +8.88 .. +15.52`, `V = +13.71 .. +16.30` (`6.64 × 2.59 m`, full 3 stories!)

### Verified Story Heights & Roof Datum
- **Basement Study & Chapter Level:** `Z_BSM = -2.65 .. +0.35 m` (airtight concrete slab, brick foundation plinth `0.00..0.45 m`)
- **1F Main Public Floor:** `Z1_FLR = 0.45 m`, `Z1_CLG = 3.80 m` (slab `3.80..4.05 m`)
- **2F Sister Study Suites:** `Z2_FLR = 4.05 m`, `Z2_CLG = 7.05 m` (slab `7.05..7.30 m`)
- **Main Projecting White Georgian Entablature / Cornice:** `Z = 7.15 .. 7.75 m`
- **3F Continuous White Vertical-Paneled Attic Story (Cold Dorm + Suites):** `Z3_FLR = 7.30 m`, `Z3_CLG = 9.95 m`, `Z_EAVE = 10.15 m`
- **Truncated-Hip Charcoal-Slate Roof + Central Flat Dark-EPDM Well:** Eave `Z = 10.15 m`, hip slopes rising inward to `Z = 11.72 m` surrounding central flat EPDM deck (`Z = 11.45 m`) w/ rooftop HVAC units & vents; tall East exterior brick chimney (`Z = 12.75 m`) + SW ridge twin-pot brick chimney (`Z = 12.65 m`).

### Verified Elevation Bay Counts
- **South (State St):** 5 symmetrical bays (2 West + Semicircular Portico + 2 East) across 1F, 2F & 3F white attic.
- **West (Russell St):** SW Wing 2 bays (1F–3F) + 2-Story Open Colonnaded Veranda (6 paired square white pillars, 3 porch bays w/ central French doors, flat white balcony parapet) + NW Wing 4 bays (1F–3F).
- **North (Parking Lot):** Main North Wall 6 bays on 2F & 3F (on 1F: 2 West bays + 1-story multi-pane white glazed Sunroom + 1 East bay) + NE 3-Story Projection (1 West-return bay w/ rear service door & steps/rails + 2 North bays).
- **East & SE Courtyard:** South Stem East 2 bays + full-height exterior brick chimney (`V=-11.4..-8.3`) + Connector East 2 bays + East Wing South Courtyard 3 bays (w/ courtyard door & brick/iron patio fence) + East Wing East Face 4 bays (1F–3F).

---

## Complete Walkable 4-Level Interior Program (100% Native Illumination)
- **Basement (`Z = -2.65 m`):** Chapter Meeting & Ritual Hall (oak dais, Pi Beta Phi wine-and-silver-blue crest banner, podium, seating), Expanded Basement Study Lounge (study carrels, library tables, laptops, bookcases), Commercial Laundry & Mechanical Room.
- **Level 1 (`Z = 0.45 m`):**
  - Grand Georgian Entry Foyer (checkered marble/hardwood floor, rebuilt grand switchback staircase w/ walnut handrails, dense white balusters & smooth sloped plaster soffits, packed Pi Beta Phi composite wall, brass chandelier).
  - Formal Living Parlor (SW wing: Georgian fireplace on SW chimney w/ glowing embers, tufted wine & cream sofas, ebony baby grand piano, woven rug, framed campus art).
  - Formal Study Library & Reading Alcove (SE wing: floor-to-ceiling walnut bookcases, reading tables w/ glowing emerald banker's lamps, armchair alcove, fireplace on East chimney).
  - West Veranda Lounge (central West wing opening via double French doors onto the 2-story colonnaded West veranda).
  - Grand Banquet Dining Hall + North Glazed Sunroom Conservatory (NW & North-center wing: oak banquet tables w/ wine-and-blue runners, porcelain settings, sunlit 1-story multi-pane sunroom dining alcove).
  - Commercial Sorority Kitchen (NE wing: speckled tile floor, subway-tile backsplash, 6-burner red-knob gas range w/ hood, carved recessed double stainless sink w/ gooseneck sprayer, stainless prep island, twin commercial refrigerators, rear service entry).
  - Renovated House Director's Suite (East wing: parlor, bedroom, private bath), Guest Room (former Treasurer's Office), Powder Room, and North/East Egress Stairwell.
- **Level 2 (`Z = 4.05 m`):**
  - 2F Portico Lounge & Study Landing (guarded 3-sided stairwell, sofa, media credenza, TV, French window onto portico).
  - 12 Furnished Sister Study Suites (4-legged oak beds w/ wine/silver-blue/cream bedding, study desks w/ laptops & lamps, wardrobes, framed art, rugs, zero blocked windows).
  - 2 Tiled Multi-Fixture Community Bathrooms (wall-to-wall ceramic floor tile, level glazed subway-tile wainscot strictly below window sills, punched quartz 3-basin vanity w/ real hollow recessed porcelain sinks, chrome drains, curved goosenecks & walnut-framed mirror, floor-pilastered toilet stalls w/ hinged doors, and clear-glass walk-in tiled showers strictly on solid interior walls).
- **Level 3 (`Z = 7.30 m`, Full-Height White Vertical-Paneled Attic Story):**
  - Signature Open **Cold Dorm** (South & Central wings: rows of 14 grounded 4-legged oak beds w/ nightstands, wine/silver-blue duvets, carpeted aisles, bright warm ceiling luminaires, airtight finished plaster ceilings below truncated hip roof!).
  - 6 Upper Sister Study Suites (North & East wings), 3F Community Bathroom, and guarded stairwell landings.

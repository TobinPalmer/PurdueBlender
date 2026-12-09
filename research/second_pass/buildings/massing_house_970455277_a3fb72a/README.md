# R214 Research Dossier — Alpha Omicron Pi (`massing_house_970455277_a3fb72a`)

## 1. Verified Identity & Location Conflict Resolution
- **Official Building Name:** Alpha Omicron Pi (`ΑΟΠ`), Phi Upsilon Chapter House
- **Verified Address:** **242 S. Grant Street, West Lafayette, IN 47906** (NE corner of S. Grant St & Harrison St)
- **Architect / Case:** Krittenbrink Architecture — Tippecanoe County APC Planned Development Rezone `Z-2618` (*Alpha Omicron Pi PDRS*)
- **Authoritative Geospatial Records:**
  - **Purdue GIS `FID 929`:** `BLDG_ABBR = PR88`, `ADDRESS = 242 GRANT ST`, `Shape__Area = 996.58 m²`, `17` vertices (`18.71 m` E–W × `34.46 m` N–S).
  - **OSM Way `970455222`:** Explicitly tagged `{"amenity": "fraternity", "building": "yes"}`, centroid `(40.420614, -86.910074)`, campus `XY = (307.5, -753.6)`.
  - **Resolved Location Conflict (`README.md:510`):** The previous master marker `(308.7, -720.0)` / OSM Way `970455277` (`15.9 m × 19.5 m`) is actually **`238 S. Grant St`** (Sorola Properties private student apartments, visible immediately north of the AOII house in `krittenbrink_aoii_00` & `krittenbrink_aoii_02`). Per coordinator direction (`#221`), this second-pass upgrade builds the **true 242 S. Grant St Alpha Omicron Pi chapter house** (`FID 929`, `18.7 m × 34.5 m` + east concrete parking deck) in **local coordinates** centered at `(0, 0, 0)` inside `modular/buildings/massing_house_970455277_a3fb72a.blend`, preserving `Building_massing_house_970455277_a3fb72a` / `Asset_massing_house_970455277_a3fb72a` / `AssetRoot_massing_house_970455277_a3fb72a`. Master sync should relocate `Placement_` to `(307.5, -753.6)` and retire/replace `massing_house_970455222_90fa014`.

## 2. Architectural Summary
- **Style:** Neo-Georgian / Classical Revival 3-story brick sorority chapter house elevated atop a partially submerged rusticated cream-limestone parking podium (4 full levels: `L0` grade/parking + `L1` public chapter floor + `L2` residential floor + `L3` residential floor).
- **Vertical Datum (`local_coordinates: true`, `Z = 0.00 m` sidewalk grade):**
  - `L0` Grade Vestibule & Partially Submerged Parking Structure: `Z = 0.00 .. 3.05 m`
  - `L1` Public Chapter Floor & Elevated Wrap-Around Terrace Deck: `Z = 3.05 .. 6.25 m` (`3.20 m` floor-to-floor)
  - `L2` Sisters' Residential Floor: `Z = 6.25 .. 9.45 m` (`3.20 m` floor-to-floor)
  - `L3` Upper Residential Floor: `Z = 9.45 .. 12.60 m` (`3.15 m` floor-to-floor; white bracketed roof cornice at `12.60 m`)
  - Stepped Hipped Asphalt-Shingle Roof & Central West Gable Pediment: `Z = 12.60 .. 15.15 m`
- **Signature Exterior Features (Directly Verified from 12 Krittenbrink Photos + 7 AOII Photos + z20 Aerials):**
  - **West S. Grant St Facade:** Symmetrical 5-bay multi-tone russet-red brick elevation (`L1–L3`) with projecting N/S end wings, central triangular white clapboard roof pediment, **6 monumental smooth pale-limestone Tuscan columns** (`[1]–[1+1]–DOOR–[1+1]–[1]`) supporting a wide cream-white classical entablature w/ recessed soffit lights, **cardinal-red double entry doors** w/ wide transom & twin black carriage lanterns, **triple-arched cream-limestone grade entry vestibule** beneath large 3D bronze **`Α Ο Π`** letters & `242` address plaque, flanked by **twin symmetrical red-brick grand staircases** w/ white vertical-picket railings!
  - **Parking Podium & Terraces:** Coursed rusticated pale cream-limestone podium walls (`Z = 0..3.05 m`) with ventilated white-railed openings on West/South/East, 2 wide East vehicular garage drive-in bays, open East concrete surface parking deck w/ SE & NE exterior deck stairs, white vertical-picket railings around all deck perimeters, **North/NW outdoor wicker lounge terrace** (`krittenbrink_aoii_03`), and the iconic red wooden **`ALPHA OMICRON PI`** sorority porch bench (`aoii_official_01`)!
  - **SE Mechanical Wing & Roof:** 1-story red-brick SE kitchen/mechanical projection (`Z = 3.05..7.15 m`) w/ white limestone coping screening 4 rooftop HVAC units (`google_z20_242_grant_fid929_overlay.png`).
  - **Fenestration:** `L1` tall white-trimmed limestone-cased windows (no shutters) on West + 4 pairs of white glazed French patio doors on East; `L2/L3` 5-bay shuttered windows (dark charcoal louvered shutters, limestone sills & keystone lintels) on West, 6-bay unshuttered windows on East, and 1-bay end windows on North & South.

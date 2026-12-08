# Rank 186 — Sigma Alpha Epsilon Fraternity (Indiana Beta Chapter)

**Asset ID:** `massing_sigma_alpha_epsilon_fid849`  
**Address:** 406 Littleton St, West Lafayette, IN 47906  
**Purdue GIS Feature ID:** `FID 849` (Tippecanoe County Parcel `79-07-20-107-017.000-026`)  
**Chapter:** Indiana Beta Chapter of Sigma Alpha Epsilon (`ΣΑΕ`), founded at Purdue University on May 18, 1893  
**Coordinate Space:** True Campus World Coordinates (`kind: "massing"`, `local_coordinates: false`)  
**GIS Footprint Bounds (World m):** `X ∈ [984.009, 1016.364]`, `Y ∈ [49.240, 99.252]` (16-vertex polygon, `683.17 m²` footprint area, rotated `+72.32°` from East / `-17.68°` building cross-axis)  
**Baseline Elevation Bounds:** `Z ∈ [0.00, 11.95 m]` (3-story historic chapter house + central raised pavilion/attic & chimneys)

---

## 1. Site & Orientation Verification (Aerial Ortho + OSM + Photography)

Overlaying the exact 16-vertex GIS FID 849 polygon onto Zoom-19 Esri World Imagery (`audit/massing_sigma_alpha_epsilon_fid849/second_pass/sources/esri_gis_fid849_overlay.png`) and OpenStreetMap (`osm_context_z17.png`) confirms the site and facade orientations:

- **West-Northwest Facade (Parking & Main Entry Courtyard — Littleton St approach):**  
  A long private drive curves east from the corner of Littleton Street and Quincy Street into a wooded 3+ acre estate parking court along the building's west side (edges `00→01` through `07→08`). The recessed **West Entry Courtyard** (`edges 01→02→03→04`, `6.99 m` wide, recessed `2.64 m` inward) frames the formal gabled **Entry Portico**, backed by the elevated 3-story **Central Pavilion** (matching the architect's renovation rendering in the 2024 SAE Recruitment Brochure).
- **East-Southeast Facade (Hilltop / Bluff Showcase Facade — overlooking North River Road):**  
  The historic east elevation (`edges 14→15` South Wing + `edge 12→13` `24.64 m` Central Showcase Facade + `edges 10→11→12` North Wing) overlooks the steep landscaped bluff descending toward North River Road and the Wabash River valley, fronted by the iconic carved limestone **`ΣΑΕ / INDIANA BETA / FOUNDED MAY 18, 1893`** lawn monument.
- **South Wing (`v ∈ [0.0, 19.0 m]`):** Narrower residential wing (`9.3–9.8 m` deep × `19.0 m` long) running SSW toward Quincy Street, characterized by a red-brick ground floor, two warm off-white stucco upper stories, regular multi-lite sash windows, and a prominent exterior red-brick chimney rising up the East-Southeast wall.
- **North / Northeast Wing (`v ∈ [43.7, 50.7 m]`):** Wider wing (`16.5 m` across) housing dining, commercial kitchen, service stairwell, and upper-floor residential suites & communal baths.

---

## 2. Verified Real Architectural Style & Material Palette

Cross-referencing real chapter photographs (`sae_purdue_house.jpg`, `sae_fall_lodge.jpg`, `sae_video_still.png`, `sae_alumni_home.jpg`, `sae_painting.jpg`) and the official *"Tradition of Excellence"* renovation rendering (`sae_brochure_2024.png`) reveals a distinguished **1920s Eclectic Georgian / Mediterranean-Classical Revival Chapter Lodge** in the New Chauncey Historic District:

1. **Two-Tone Masonry Envelope:**
   - **Ground Story (`1F`, `Z = 0.00–3.65 m`):** Deep rose-red/Purdue running-bond brick masonry (`SAE_Brick`) resting on a crisp Indiana limestone water-table plinth (`Z = 0.00–0.42 m`) and capped by a continuous projecting **Indiana limestone belt course / cornice band** (`Z = 3.55–3.75 m`).
   - **Upper Stories (`2F` & `3F`, `Z = 3.75–9.85 m`):** Warm off-white / cream sand-textured **stucco** (`SAE_Stucco`) divided by a subtle limestone string course and crowned by a boxed cream-painted wood/limestone **eave cornice & closed soffit** (`Z = 9.75–10.05 m`) with continuous fascia-mounted half-round/K-style gutters, gooseneck elbows, and grounded downspouts on concrete splash blocks.
2. **East-Southeast Bluff Showcase Facade (`edge 12→13`):**
   - **1F Arched Arcade:** Five signature **semicircular arched openings** in the brick ground story — three prominent central arched French doors with radial white fanlights opening onto the Great Hall terrace, flanked on either side by matching arched French windows.
   - **Belt Course Signage:** Smooth beveled 3D metallic gold Greek letters **`ΣΑΕ`** centered over the middle arch beneath the 2F Juliet balcony.
   - **2F Fenestration & Juliet Balconies:** Paired and tripled white-cased 6-over-6 / multi-lite windows and French doors accented with **black wrought-iron Juliet balcony balustrades** mounted cleanly across the central and flanking bays.
   - **Roofline & Attic Dormers:** Low-to-moderate pitched **warm dark-brown / charcoal architectural shingle hipped roof** (`Z_eave = 9.95 m` rising to `Z_ridge = 11.45–11.95 m`), punctuated on the East bluff elevation by the signature **central cream-stucco pedimented attic dormer** (3-bay white multi-lite window under a classical triangular pediment with molded raking cornice) flanked by two smaller recessed attic dormers, plus a **red-brick chimney with limestone cap & terracotta flues** rising through the roof slope.
3. **West-Northwest Main Entry Courtyard (`edges 01→02→03→04`):**
   - **Gabled Limestone & Timber Entry Portico:** Two rusticated Indiana limestone entry piers supporting a framed limestone segmented-arch portal with carved shield/keystone motif, walnut double entry doors with multi-lite sidelights/transom & brass pull handles, flanked by black bronze carriage lanterns, granite/limestone entry steps with wrought-iron handrails, and a gabled dark-shingle portico roof carrying smooth beveled 3D gold **`ΣΑΕ`** lettering in the tympanum and **`406`** / **`SIGMA ALPHA EPSILON`** limestone frieze plaques.
   - **Elevated Central 3F Stucco Pavilion:** Rising above the central core (`Z = 9.95–11.95 m`, matching the GIS `11.95 m` peak datum) with clerestory/attic multi-lite windows and a hipped architectural shingle cap.
4. **Authentic Chapter House Interior (3 Complete Floors):**
   - Guided by `sae_alumni_home.jpg` (honey-oak strip flooring, warm cream plaster walls, medium-oak door casings & French double doors, brass dual-arm wall sconces, framed chapter composites, illuminated red EXIT signs) and the chapter brochure ("39 sleep/study rooms, huge social rooms, dining & commercial kitchen"):
   - **Floor 1 (`Z = 0.42–3.50 m`):** Grand Entry Foyer & Main Oak Staircase (west entry court), Great Hall / Living Room along the East arched-window showcase wall (carved limestone fireplace with grate/logs/embers, leather & tufted sofas with throw pillows, woven Persian rug, glazed illuminated trophy cases, packed RGBA Purdue SAE Shield & historic lodge painting), Chapter Library (NW wing, full open-front bookcases, reading tables, study lamps), Formal Alumni Lounge / Chapter Room (South wing, framed composite wall, podium & seating), Formal Dining Hall (NE wing, banquet tables with place settings & sideboard), Commercial Kitchen (North wing, 6-burner range + ceiling-ducted stainless hood on solid wall, prep island, 3-compartment sink w/ gooseneck faucet, stainless double-door coolers), 1F Restroom, and Enclosed Rear Service Stairwell.
   - **Floor 2 (`Z = 3.78–6.68 m`):** Full central circulation corridor linking South, Central, NW, and North wings with guarded Main Stairwell (balustrades on ALL open sides) & Enclosed Rear Service Stairwell, Laundry Room (front-load washers & dryers with circular glass doors & folding counter), Tiled Communal Men's Bathroom (double-vanity counter clear of door swing with recessed hollow porcelain sinks & arched chrome faucets, reflective mirror, floor-anchored toilet stalls w/ hinged doors & sculpted 2-piece porcelain toilets, grab bars, tiled showers w/ pleated curtains & frosted privacy exterior glazing), and Furnished Brothers' Bedrooms (twin/full beds w/ draped bedding & pillows, desks w/ 5-star caster chairs & monitors, seamed wardrobes — zero door obstructions).
   - **Floor 3 (`Z = 6.96–9.52 m` + Central Pavilion Alcove):** Complete enclosed upper residential floor strictly inside the roof/eave envelope with flat gypsum ceilings (`Z = 9.52 m`) below the hipped roof structure (zero exposed roof underside or exterior stucco indoors!), guarded 2F→3F main & rear stair landings, Furnished Brothers' Bedrooms, Upper Study / Dormer Lounge beneath the East pedimented dormer, and 3F Tiled Communal Bathroom.

---

## 3. Coordinate & Audit Contract

- **Scene:** `Building_massing_sigma_alpha_epsilon_fid849` (sole scene)
- **Collection:** `Asset_massing_sigma_alpha_epsilon_fid849` (sole collection; 0 stray objects)
- **Root Empty:** `AssetRoot_massing_sigma_alpha_epsilon_fid849` at `(0.0, 0.0, 0.0)`
- **Baseline Backup:** `audit/massing_sigma_alpha_epsilon_fid849/second_pass/baseline/baseline.blend`
- **Technical Gates:** `0` diff-mat SAT overlaps (4mm & 6mm), `0` cross-obj same-mat SAT overlaps (4mm & 6mm), `0` same-obj same-mat SAT overlaps (4mm & 6mm), `0` interior protrusions, `0` blocked exterior glazing (3×3 inward/outward raycast), `0` cameras, `0` font objects/datablocks, `0` unpacked images, `0` external libs, `0` visible Cycles light surfaces.

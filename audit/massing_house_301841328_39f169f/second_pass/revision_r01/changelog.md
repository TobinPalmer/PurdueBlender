# R220 Theta Chi (Alpha Delta Chapter) — Second Pass `revision_r01` Changelog

- **Stable Asset ID:** `massing_house_301841328_39f169f`
- **Asset Path:** `modular/buildings/massing_house_301841328_39f169f.blend`
- **Build Script:** `modular/buildings/build_massing_house_301841328_39f169f_second_pass.py`
- **Address / GIS Feature:** 800 David Ross Rd, West Lafayette, IN 47906 (Purdue GIS `FID 760`)
- **Verified Asset Size & SHA-256:** `6,710,516` bytes · `a47b46f38f6098e4a24cc9bf478531bbd5e9a359ee68d607d7e76da406021dea`

---

## Summary of Second-Pass Upgrade (`revision_r01`)

### 1. Research & Orientation Resolution
- Cross-registered Purdue GIS `FID 760` onto Esri World Imagery (`z=19`) + Esri World Street Map (`z=18`), definitively resolving the first-pass orientation uncertainty: the photographed facade with the projecting `ΘΧ` pedimented tower, 3 arched porch bays, concrete flagpole plaza, and stepped West 3-story wing faces **South-Southwest toward Tower Drive**, with the rear parking lot along the North facade off David Ross Rd.
- Preserved all pre-existing `audit/theta_chi/` records untouched while archiving new primary aerial/street/official chapter photos in `audit/massing_house_301841328_39f169f/second_pass/sources/` and documenting full architectural & interior findings in `research/second_pass/buildings/massing_house_301841328_39f169f/README.md` and `interior_layout.md`.

### 2. Museum-Grade Photographically Grounded Exterior
- **Exact Campus World-Space Identity Contract:** Preserved `Scene = Building_massing_house_301841328_39f169f`, sole `Collection = Asset_massing_house_301841328_39f169f`, identity `AssetRoot_massing_house_301841328_39f169f` at `(0, 0, 0)`, zero stray cameras or sun lights, and exact GIS `FID 760` orientation (`-10.1215°`).
- **Two Interlocking Peaked Dark-Charcoal Hip Roofs:** Replaced the first-pass single low flat hip (`Z = 7.1 -> 8.8 m`) with photo-calibrated stepped hip roofs — higher 3-story West residential block (`eave Z = 10.65 m`, `ridge Z = 13.45 m` with white center roof vent cap visible in Esri aerial) and lower 2-story Front/East public wing (`eave Z = 8.95 m`, `ridge Z = 12.10 m`), complete with generous boxed overhanging soffits and corner downspouts.
- **Iconic Front Facade & East Chimney Landmarks:**
  - Projecting cream-limestone **`ΘΧ` Entrance Risalit** with classical triangular pediment, arched `2F` multi-pane window, square `1F` multi-pane window, and real 3D carved limestone **`Θ`** & **`Χ`** relief letters inside a molded tablet frame.
  - **2 South + 1 East Corner Smooth 16-Segment Curved Segmental Porch Arches** recessed `1.38 m` behind the East wall, enclosing glazed double entrance doors, porch-side multi-pane foyer window, slatted teak & linen porch armchairs, warm soffit lanterns, and a 2×-supersampled bronze `THETA CHI FRATERNITY · 800 DAVID ROSS ROAD` address plaque.
  - **Massive East Brick Chimney** with recessed cream louver panel and flared classical cream-limestone cornice cap rising to `Z = 13.98 m`.
  - **Walkout West CMU Lower Level (`Z = 0.00..3.25 m`)** with arched walkout entry door, multi-pane sidelight, glowing wall sconce, curved cream retaining cheek wall, 3 full stories of West brick windows with smooth curved `2F` limestone lintels + 4th peeking `3F` window, and Rear North parking entrance with concrete steps & limestone hood.
  - **Brick-Faced SE Flagpole Terrace & Organic Landscaping:** Tall `14.34 m` silver aluminum flagpole, brick-faced concrete entry terrace with broad steps, smoothly feathered green front lawn berm, sculpted fluted conical Blue Spruce conifer, and multi-lobed organic shrubs (zero bread-loaf boxes).

### 3. Full Walkable 4-Level Interior (Grounded in Real Chapter Interior Photos)
- **Double-Height Grand Atrium Foyer (`housing_IMG_0426_2021.jpg`):** Honed travertine floor, deep white coffered ceiling with LED downlights & glowing red `EXIT` sign, sweeping walnut grand staircase with true sloped butter-cream fascia parapet & brushed-stainless tubular handrail, seamless Gothic **`Theta Chi / Alpha Delta`** fascia mural, framed chapter composite, and curved `2F` mezzanine balcony drum emblazoned with the true-aspect full-color **Theta Chi Coat of Arms**.
- **Formal Living Room, Fireplace & Illuminated 3-Bay Trophy Gallery (`image1743`, `1744`, `1747`, `1749`):** Painted sage-green plaster walls, velvety crimson-burgundy carpet, walnut baseboards & coffered walnut ceiling beams, monumental walnut fireplace surround with cream ceramic tile & glowing gas hearth, framed Alpha Delta Charter & archival house print, sculpted 3-cushion rolled-arm espresso leather sofas, round iron-and-walnut coffee table with golden floral centerpiece, full-wall illuminated 3-bay mahogany glass-front trophy cases (flared gold/silver loving cups & wooden `ΘΧ` paddles), rectangular walnut formal table with 6 olive-green bentwood leather armchairs, and carved walnut grandfather clock with moon-phase brass dial & triple weights.
- **Formal Chapter Dining Hall & Commercial-Grade Kitchen:** Oak banquet floor, 4 hardwood dining tables (24 chairs), buffet counter, brass pendant chandeliers, pass-through portal & serving window into quarry-tiled commercial kitchen with stainless prep island (stock pot & cutting board), 6-burner cast-iron grate commercial range under stainless exhaust hood, and double reach-in commercial refrigerators.
- **Walkout `0F` Game Room & Multi-Floor Living Quarters (`1F-W`, `2F`, `3F-W`):** Green-baize tournament billiard table with racked balls, cue stick & 3-shade brass light, ping-pong table, leather sectional facing glowing Purdue Boilermakers TV, sunlit `2F` Chapter Library with open 5-shelf walnut bookcases filled with colorful hardcover books & brass banker's lamps, 21 furnished double brother suites across `1F-W`/`2F`/`3F-W`, tiled communal baths, and split-level + West fire stairwells.

---

## Verifier-Parity Fresh-Open Forensic Audit Results

Verified on fresh-open in Blender 5.3.1 (`metadata.json`):
- **Contract:** `scene_ok = true`, `sole_collection_ok = true`, `root_identity_ok = true`, `stray_cameras = 0`, `stray_suns = 0`, `29` objects (`16` meshes, `12` ray-invisible AREA lights, `1` root), `2,679` mesh islands.
- **Geometry & Grounding:** `non_manifold_edges = 0`, `inverted_closed_shells = 0`, `sat_4mm_cross = 0`, `sat_4mm_intra = 0`, `sat_6mm_cross = 0`, `sat_6mm_intra = 0`, `bfs_floating_18mm = 0`, `bfs_floating_25mm = 0`.
- **Walkability & Enclosure:** `blocked_doorways = 0` (`8/8` open circulation portals verified), `sky_leaks = 0` (`7/7` interior rooms watertight).
- **Materials & Packed Textures:** `52` rich multi-node PBR materials (`flat_2node_shaders = 0`, `tex_wave_shaders = 0`, `obj_coord_texbrick = 0`, `mirrored_image_uvs = 0`, `visible_lights = 0`), `10/10` 2×-supersampled RGBA images packed with portable `//textures/TC_*.png` in both `img.filepath` and `img.packed_files[*].filepath` (`bad_image_paths = 0`).

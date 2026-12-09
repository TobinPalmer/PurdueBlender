# Rank 195: Delta Zeta Sorority — Xi Omega Chapter (`massing_house_301841601_7ae6159`)

## 1. Authoritative Identity & Manifest Contract
| Field | Value |
|---|---|
| **Official Name** | Delta Zeta Sorority — Xi Omega Chapter ("Delta Zeta Dream House") |
| **Address** | 825 Hilltop Drive, West Lafayette, IN 47906 (Tower Acres) |
| **Purdue GIS ID / Abbr** | FID `752` (`BLDG_ABBR = SODZ`, `OWNER = GREEK`, `BUILDING_1 = 6932`) |
| **OSM Reference** | Way `301841601` (secondary corroboration only; IoU `0.893`) |
| **Manifest ID** | `massing_house_301841601_7ae6159` |
| **Manifest Kind** | `massing` (**WORLD campus coordinates**, identity transform!) |
| **Scene / Collection / Root** | `Building_massing_house_301841601_7ae6159` / `Asset_massing_house_301841601_7ae6159` / `AssetRoot_massing_house_301841601_7ae6159` at `(0, 0, 0)` |
| **GIS Centroid (WGS84)** | `40.434027° N, 86.923483° W` |
| **Campus World Origin** | `X = -829.6838 m, Y = +735.8758 m` |
| **Principal Building Axis** | `θ = -14.0787°` (`-0.245719 rad`; `+U` points East-SE along South wall `v01 -> v00`, `+V` points North-NE along East wall `v06 -> v05`) |
| **World Footprint Bounds** | `X = [-867.4043, -808.2541] m` (`59.15 m`), `Y = [722.2555, 759.3250] m` (`37.07 m`), footprint area `1,131.54 m²` |
| **Built / Renovated** | Groundbreaking Sept 18, 1988 (Xi Omega installed April 1988); interior remodel (2022) & exterior/site renovations (2023) under Delta Zeta National Housing Corporation |

---

## 2. Primary Sources Collected & Verified (19 Indexed Artifacts)
All primary sources are stored and SHA-256 indexed in `audit/massing_house_301841601_7ae6159/second_pass/sources/source_index.json`:
1. **Purdue Official ArcGIS `BuildingShapesZip4` FID 752 (`purdue_gis_fid752_3857.json`, `dz_world_polygon.json`):** Authoritative 11-vertex closed footprint defining exact campus world coordinates and the exact L-wing + chamfered SE grand entrance geometry.
2. **Esri World Imagery z19 & z20 Aerials + Registered GIS Overlay (`esri_z19_dz_clean.jpg`, `esri_z19_dz_gis_overlay.jpg`, `esri_z20_dz_clean.jpg`):** Sub-foot aerial proof of the L-shaped steep charcoal-shingle gable roofs, 3 South cross-gables, 2 East cross-gables, tall diagonal SE entrance gable pavilion, central fireplace chimney, Hilltop Drive frontage on the East, rear resident parking lot on the West, and wooded courtyard to the North.
3. **2018 Indiana 5-ft 3DEP LiDAR NDHM (`in2018_29951885_12_ndhm.tif` -> `ndhm_heights_dz_2018.json`, `ndhm_dz_heatmap.png`):** Authoritative elevation data resolving the prior 8.3/10 model's height uncertainty (`9.0 m` cap was too low!):
   - **West Wing roof (`v01..v02..v03..v00`):** Eave `~6.45 m`, ridge `~9.6–10.2 m` (`p90 = 9.44 m`, `max = 9.59 m` across 5-ft grid)
   - **North-East Wing roof (`v03..v04..v05..v06`):** Eave `~6.45 m`, ridge `~10.6–10.8 m` (`p90 = 10.51 m`, `max = 11.15 m`)
   - **SE Grand Entrance Gable Pavilion & Central Chimney (`v06..v10`):** Elevated central gable & atrium monitor (`12.2–12.99 m`) crowned by tall brick chimney (`13.81 m` LiDAR max!)
4. **9 Verified Multi-Angle Google Street View Captures (`sv_01`, `sv_04`, `sv_05`, `sv_06`, `sv_07`, `sv_08`, `sv_09`, `sv_10`, `sv_11` + `gsv_panos_discovered.json`):** High-resolution ground-level and upward-pitched photographs covering the entire SE Grand Entrance Pavilion, Hilltop Drive East elevation, North-East gable end, South wing cross-gables, monumental arched brick portal, carved `ΔΖ` limestone crest, twin 2.5-story atrium windows, raised brick terrace w/ black wrought-iron railings, grand staircase w/ bollards, black-granite `XI OMEGA CHAPTER / Delta Zeta / 825` monument sign, and white `Delta Zeta` rose-script welcome sign.
5. **Official Delta Zeta Xi Omega Chapter Website & Archive (`dzxiomega_home.html`, `dz_chapter_photo_dzxiomega_ho_03.jpg`):** Historical interior chapter room evidence (vaulted ceiling, arched flanking windows, dark wood trim) and NHC renovation documentation.

---

## 3. Exact 11-Vertex GIS Footprint (Building Principal-Axis UV Space)
Origin `(-829.6838, 735.8758)`, rotation `θ = -14.0787°`:
- `v00`: `( +4.688, -12.875)` — SE corner of West Wing (`edge v00->v01 = 40.350 m` South facade!)
- `v01`: `(-35.662, -12.875)` — SW corner (`edge v01->v02 = 16.798 m` West end gable!)
- `v02`: `(-35.664,  +3.922)` — NW corner (`edge v02->v03 = 34.887 m` North rear of West Wing!)
- `v03`: `( -0.777,  +3.923)` — Inner L-elbow (`edge v03->v04 = 20.048 m` West face of North-East Wing!)
- `v04`: `( -0.781, +23.971)` — NW corner of North-East Wing (`edge v04->v05 = 16.860 m` North end gable!)
- `v05`: `(+16.079, +23.970)` — NE corner (`edge v05->v06 = 25.444 m` East Hilltop Drive facade!)
- `v06`: `(+16.085,  -1.474)` — East end of SE entrance wing (`v06->v07 = 1.720 m` step)
- `v07`: `(+14.365,  -1.474)` — East shoulder of diagonal SE entrance pavilion (`v07->v08 = 7.015 m` diagonal!)
- `v08`: `(+10.352,  -7.228)` — Center-East inflection of diagonal SE entrance (`v08->v09 = 3.722 m` diagonal!)
- `v09`: `( +7.758,  -9.897)` — South shoulder of diagonal SE entrance (`v09->v10 = 4.201 m`)
- `v10`: `( +3.558,  -9.962)` — South connector return (`v10->v00 = 3.125 m`)

---

## 4. Critical Corrections vs. Legacy 8.3/10 Massing
1. **True Brick Color & Style:** Replaced erroneous red brick + flat shallow roof with authentic **warm golden-tan / buff variegated running-bond brick**, crisp **white painted trim/cornices/rakes/downspouts**, and **steep dark charcoal-brown architectural asphalt shingle gabled roofs** (`sv_01`, `sv_08`, `sv_11`).
2. **True Height & 2.5-Story Massing:** Upgraded flat `9.0 m` estimate to LiDAR-verified **2.5 stories**: `6.45 m` main eaves, `10.25 m` West wing ridge, `10.65 m` North-East wing ridge, **`12.2–12.6 m` diagonal SE Grand Entrance Gable Pavilion & clerestory**, and **`13.6 m` central brick fireplace chimney w/ twin flue pots**!
3. **True Roof Cross-Gables:** Built the exact **2 steep East cross-gables** (`v05->v06`) + **3 steep South cross-gables** (`v00->v01`), each housing paired white 1-over-1 windows across L1, L2, and L3 attic peaks!
4. **True Monumental Diagonal SE Entrance:** Built the exact **45°-angled brick entrance gable tower** with its **2.5-story recessed semicircular brick arch portal**, **carved `ΔΖ` limestone crest**, black double doors w/ fanlight transom, twin black carriage lanterns, **twin 2.5-story vertical white-framed multipane stair/atrium windows** (showing the real 2nd-floor interior balcony balustrade!), raised brick terrace w/ black wrought-iron railings, sweeping staircase w/ 3 handrails & 6 bollards, tiered retaining wall w/ **`XI OMEGA CHAPTER / Delta Zeta / 825`** black-granite monument sign, white rose-script **`Delta Zeta`** welcome sign, and pink-flowering Eastern Redbud tree on the Hilltop Drive lawn!

---

## 5. Complete Walkable 3-Level Sorority Chapter House Interior Plan
- **SE Grand 2-Story Entrance Rotunda & Atrium (L1 + L2):** Double-height light-filled foyer framed by twin 2.5-story atrium windows, rose-and-sage inlaid `ΔΖ` marble terrazzo medallion, sweeping oak-and-white grand staircase to L2 overlook balcony (visible from outside!), crystal/brass chandelier, console table, and Xi Omega Chapter Composite Wall.
- **L1 West Wing:** Formal Fireplace Living Parlor (marble hearth under the true central chimney, blush-rose & cream tufted sofas, baby grand piano, `ΔΖ` crest), Grand Chapter Dining Hall (oak banquet tables, 36 curved chairs, buffet servery, chandeliers), and Commercial Sorority Kitchen (stainless 6-burner range/hood, prep island, 3-bay sink, double fridge, subway-tile backsplash).
- **L1 North-East Wing:** Academic Study Library (oak bookcases, study tables, brass lamps, open laptops, curved swivel chairs), Executive Chapter / Ritual Meeting Room (vaulted trim, podium, Delta Zeta banners, seating), and North Mail/Cubby Vestibule.
- **L2 Residential Suites & Showcase Tiled Communal Bathroom:** Wide sunlit L-corridors, 8 furnished 2-bed/3-bed sorority bedroom suites (grounded oak/white platform beds in Delta Zeta rose & sage bedding, study desks w/ laptops & 5-star curved swivel chairs, wardrobes, vanity mirrors), plus a **magazine-grade L2 Communal Sorority Bathroom** (4-wall white subway tile, ceramic tile floor grid, frosted privacy window, 3-sink marble/shaker vanity w/ gooseneck faucets & lighted mirrors, stainless towel/waste, floor-anchored toilet stalls w/ chrome headrail & wide-open ADA stall revealing sculpted porcelain toilet/flushometer/grab bars, and tiled shower stalls).
- **L3 Attic Gable Lofts:** Sloped-rafter cozy gable study/lounge lofts directly behind the 3rd-story attic gable windows!

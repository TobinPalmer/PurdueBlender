# LSPS Second-Pass Build & Verification Plan

## 1. Manifest & Technical Contract
- `id`: `life_science_plant_and_soils_laboratory` | `kind`: `detailed` (LOCAL coords, origin `[-426.819, -466.398]`)
- `scene`: **`Scene`** | `collection`: **`Asset_life_science_plant_and_soils_laboratory`** | `root`: **`AssetRoot_life_science_plant_and_soils_laboratory`** at `(0, 0, 0)`
- Remove all 4 legacy `Preview_Rig` external lights & consolidate 646 fragmented legacy meshes into 4 clean semantic meshes (`LSPS_Exterior`, `LSPS_Site`, `LSPS_Int_Shell`, `LSPS_Int_Furn`) + invisible native Cycles `AREA` lights (`0` visible to camera/glossy/transmission/shadow) + 100% packed 2×-supersampled TrueType RGBA textures.
- Enforce `0` SAT overlaps (inter & intra), `0` blocked exterior glazing (outward & inward), `0` NaN verts, `0` leaked cameras/fonts/libs/strays, and strict adherence to LSPS's exact 12-vertex GIS footprint & West entry apron (no unverified encroachment onto separate campus buildings).

## 2. Calibrated Vertical Datums (2018 3DEP LiDAR + `sv_01`/`sv_02`)
- `Z_B = -3.45 .. -0.18 m` (Basement Climate-Controlled Seed Storage Vault & Mechanical Room)
- `Z_L1 = 0.00 .. 3.62 m` (1F Entry Lobby, Room 101 PPDL, 15 Sample Dryers, 4 Soil Grinders w/ Dust Arresters, Soil Chemistry Lab, 1F ADA Bath, Greenhouse Headhouse Connector)
- `Z_L2 = 3.80 .. 7.38 m` (2F Plant Genetics Lab, 4 Illuminated Plant Growth Chambers, Agronomy Seminar Room, Faculty Offices, 2F Bath, Lilly Hall 2F Connector)
- `Z_ROOF = 7.62 m`, `Z_PARAPET = 7.86 m`, `Z_NLINK = 8.38 m`, `Z_SLINK = 3.64 m`, `Z_STACKS = 10.45 m` (matching LiDAR `p50=7.63`, `NLink=8.42`, `SLink=3.61`, `max=10.61 m`).

## 3. Modular Builder Architecture (`<= 450` lines/file)
1. `generate_lsps_textures.py` — 20 packed 2×-supersampled RGBA textures (1950 Purdue brick, pale Indiana limestone ashlar, white TPO roof, galvanized louvered metal, terrazzo, lab epoxy, subway tile, `LIFE SCIENCE PLANT AND SOILS LABORATORY` plaque, `PLANT & PEST DIAGNOSTIC LABORATORY` wall sign, LSPS directory, PPDL diagnostic chart, Agronomy genomics seminar screen, laptop/microscope UI, seed-vault climate monitor, safety/GHS signage, Purdue campus prints).
2. `lsps_common.py` — Exact `-0.7708°` `A_FRM`, materials (with alpha/glass/bump), `MeshBuilder`, `add_area_light`.
3. `lsps_exterior.py` — 12-vertex cruciform brick & limestone shell, 4-bay West portal & louver (`sv_02`), continuous North/South mid-century ribbon windows (`sv_01`/`sv_04`), East loading dock, 2-story North Lilly Bridge, 1-story South Greenhouse Link, white TPO roof w/ 14 fume-hood stacks & 4 hatches/curbs.
4. `lsps_site.py` — West concrete entry walk, 2 dark-green transformers + 6 safety-yellow bollards, red hydrant, gooseneck light pole, NW shrubs & East loading apron.
5. `lsps_furniture.py` — Articulated microscopes, fume hoods, 15 sample dryers, 4 cyclone soil grinders, Conviron illuminated growth chambers w/ green seedlings, ICP analyzers, lab stools, seminar/office desks, wardrobes/bookcases, seed-vault shelving racks, 6-panel doors.
6. `lsps_interior_l1.py` — Level 1 partitions, Lobby, Room 101 PPDL, Drying Room, Grinding Lab, Chemistry Lab, Greenhouse Potting Link, 1F ADA Bath, L1→L2 & B→L1 stairs.
7. `lsps_interior_upper.py` — Level 2 Genetics Lab, Growth Chamber Suite, Seminar Room, Faculty Offices, 2F Bath + Basement 1,163 sq ft Climate-Controlled Seed Storage Vault.
8. `audit_and_render_lsps.py` — Fresh-open audit + 25 OPTIX GPU review views (`ext_01..10`, `int_01..12` incl. Basement Seed Vault, `plan_01..03` L1/L2/Basement cutaways).
9. `modular/buildings/build_life_science_plant_and_soils_laboratory_second_pass.py` — Thin entrypoint saving packed `.blend`.

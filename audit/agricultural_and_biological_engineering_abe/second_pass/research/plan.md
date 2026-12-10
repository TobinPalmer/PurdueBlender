# Second-Pass Build Plan — Rank 80: Agricultural & Biological Engineering (`agricultural_and_biological_engineering_abe`, `ABE`)

## 1. Exact Manifest & Coordinate Contract
- **File:** `modular/buildings/agricultural_and_biological_engineering_abe.blend`
- **Scene:** `Scene` | **Collection:** `Asset_agricultural_and_biological_engineering_abe` | **Root:** `AssetRoot_agricultural_and_biological_engineering_abe` at `(0, 0, 0)`
- **Coordinate System:** `kind = detailed` (**LOCAL meters** centered on `(0, 0, 0)`, rotated orthogonal build frame `THETA = -1.85060°` matching all 22 vertices `V00..V21` of `baseline_footprint_local.json` within `< 0.005 m`!).
- **Vertical Calibration (GIS FID 406 + Manifest `Z_max = 20.25 m`):**
  - `L1 = 0.20..3.96 m` (High-Bay & Atrium double-height to `7.50 m`)
  - `L2 = 4.10..7.50 m` (Mezzanine Gallery, Student Advisory Lounge, Drone Lab, Classroom)
  - `L3 = 7.64..10.90 m` (Bioprocess & Fermentation Wet Labs, 1928 Top Floor)
  - `1928 North Wing Eave = 11.80 m` | `Clay-Tile Hipped Roof Peak = 15.20 m`
  - `L4 = 11.04..13.95 m` | `L5 = 14.09..16.85 m` (Upper 2021 Research Suites)
  - `2021 Addition Eave = 17.20 m` | `Perimeter Clay-Tile Hipped Roof Peak = 20.25 m` | `Central White TPO Roof Well = 16.90 m` (w/ silver AHU + strobic lab exhaust stacks `<= 20.10 m`).

## 2. Modular Builder Architecture (`<= 450` lines per script)
1. `audit/agricultural_and_biological_engineering_abe/second_pass/generate_abe_textures.py` — 24+ packed 2×-supersampled TrueType RGBA textures (Purdue russet running-bond brick + bump, Indiana limestone + bump, clay-tile roof + bump, hexagonal charcoal/teal/white mezzanine carpet, warm oak slats, living-moss `AGRICULTURAL AND BIOLOGICAL ENGINEERING` wall sign, transparent-alpha white canopy sign, SW Purdue monument sign, `1928` carved limestone lintel, Purdue ABE heritage/drone/bioprocess displays, glowing lab monitors, red EXIT sign).
2. `audit/agricultural_and_biological_engineering_abe/second_pass/scripts/abe_core.py` — Exact `THETA = -1.85060°` local transform, 22-vertex ring loader, PBR & Backfacing glazing material library.
3. `audit/agricultural_and_biological_engineering_abe/second_pass/scripts/abe_mesh.py` — `MeshBuilder`, convex `bevel_box(..., profile=0.5, segments=3)`, branching organic street trees & potted plants (`0` floating triangles), true hollow recessed sinks, sculpted porcelain toilets, lab benches, fume hoods, agricultural tractor/rover, chairs, sofas & invisible Cycles AREA lights.
4. `audit/agricultural_and_biological_engineering_abe/second_pass/scripts/abe_exterior.py` — Full 22-vertex dual-volume exterior (1928 North brick/limestone wing + `1928` portal + hipped clay roof; 2021 5-story brick/limestone/curtain-wall addition + perimeter clay-tile hipped roof ring + white TPO mechanical roof well w/ silver AHU & strobic stacks; glass atrium connector & East `AGRICULTURAL AND BIOLOGICAL ENGINEERING` canopy; SW Purdue monument sign, East S. University St promenade, West concrete machinery court & branching street trees).
5. `audit/agricultural_and_biological_engineering_abe/second_pass/scripts/abe_interior_l1.py` — Level 1 Atrium w/ oak-slat wall & Living-Moss `ABE` sign, Reception, 2-Story West High-Bay Machine Lab (steel joists, yellow bridge crane, tractor & rover), Lime-Green Makerspace, Breakroom Quartz Island, Terracotta-Accent ADA Restroom & 1928 North Corridor.
6. `audit/agricultural_and_biological_engineering_abe/second_pass/scripts/abe_interior_upper.py` — Level 2 Hexagonal-Carpet Mezzanine Gallery (glass railing overlooking Atrium + cobalt-blue lounge armchairs), Student Advisory Lounge (lime/yellow ottomans), Autonomous Drone & Sensors Lab, Level 3 Bioprocess/Fermentation Wet Labs, Level 4–5 research floors.
7. `modular/buildings/build_agricultural_and_biological_engineering_abe_second_pass.py` — Orchestrator verifying `Scene` / `Asset_agricultural_and_biological_engineering_abe` / `AssetRoot_agricultural_and_biological_engineering_abe`, packing all textures, and saving cleanly.
8. `audit/agricultural_and_biological_engineering_abe/second_pass/render_abe_review.py` — Quadruple-zero fresh-open audit (`PASS_ALL=True`, `0/0` SAT, `0` blocked glazing outward & inward, `0` bad lights, `100%` packed images, `0` leaked cameras/fonts/libs) + 25-view OPTIX GPU Cycles review suite (`ext_01..10`, `int_01..12`, `plan_01..03`).

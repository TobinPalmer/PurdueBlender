# Physics Building (`physics_building`, PHYS — 525 Northwestern Ave) Second-Pass Changelog (`r03`)

## Asset Identity & Verification Summary
- **Building ID**: `physics_building` (Purdue GIS FID 273)
- **Asset Path**: `modular/buildings/physics_building_phys_3bf42f3.blend`
- **Revision**: `r03`
- **SHA-256**: `5cbc704d0dd7eb82d9208963659f312e56fed5ba074ba6f2d890bbf9a1aa48f7`
- **Scene / Exported Collection**: `Scene` / `Asset_physics_building` (`AssetRoot_physics_building` at origin `(0, 0, 0)`)
- **Object Inventory**: `404` total objects (`403` meshes + `1` identity Empty), `0` stray objects outside collection, `0` unpacked external images (100% procedural PBR materials)
- **Preserved World-Aligned Bounds (meters)**: `min = [-54.212, -61.142, -0.180]`, `max = [54.174, 61.212, 19.910]`, `size = [108.387, 122.353, 20.090]` (aligned `-50.80°` NW–SE to FID 273; 2018 Indiana 3DEP LiDAR heights preserved)
- **Baseline Backup**: `audit/physics_building/second_pass/baseline/physics_building_phys_3bf42f3.blend` (`SHA-256: 7dc4f484c84cb0f7c5e6c5c676cf4d3e0e7fb80f434fe4862c1efd4fb342a7f5`)
- **Source Index**: `audit/physics_building/second_pass/sources/source_index.json`

## Evidence Grounding
- **Exterior**: Purdue GIS FID 273 33-vertex orthogonal footprint (`purdue_footprint.json`), 2018 Indiana 3DEP LiDAR (`lidar_crop_summary.json`: tile 30001885 p90=17.60 m, tile 29951885 p99=19.97 m), Esri World Imagery aerial (`aerial_world_imagery.png`, `aerial_footprint_overlay.png`), Wikimedia 2016 close-up (`wiki_phys_2016_01.jpg`), Henneman 2019 NE–SE oblique (`henneman_2019_phys.jpg`), 1940s archival SE postcard (`wiki_phys_historic_77516.jpg`), Purdue Physics facade contact sheet (`purdue_physics_facade_contact.jpg`), and Purdue 2022 event photo (`purdue_physics_event_2022.jpg`). Excluded mislabeled `registrar.jpg`.
- **Interior**: Purdue PRIME Lab official Tandem Van de Graaff Accelerator photos (`primelab_interior_w2.jpg`, `primelab_interior_2.jpg`), Purdue Registrar specs for twin auditoriums `PHYS 112` (269 seats, 30-ft projection screen) & `PHYS 114` (276 seats, 30-ft screen), Purdue Physics directory/program inventories (`PHYS 290` Help Center, `PHYS 236` SPS Student Lounge, 1F Student Commons & Lark-Horovitz Physics History display cases, 2F former Physics Library / Quiet Reading Room & glazed diagonal-truss MSEE skybridge, 3F true-to-size CERN CMS particle detector mural gallery, NW corner ADA platform-lift vestibule, and SW loading docks).

## Revision Progression (`r01 -> r02 -> r03`)
### `r01` (Full Second-Pass Ground-Up Exterior + Walkable 4-Story Interior)
- Rebuilt complete multi-wing exterior matching all 33 FID 273 vertices: 19-bay 1941 Collegiate Moderne NE frontage (3 soaring fluted glass-block towers, `PHYSICS` incised limestone frieze, 4 stepped Art Deco stone crests, 4 Greek-key square medallions, 3 fluted door hoods, verdigris copper dentil cornice), 15-bay SE elevation with 2F diagonal-truss glazed MSEE skybridge, 1960s NW research addition with NE notch, NW ADA platform-lift vestibule, and raised central mechanical penthouse, stepped lower PHYS 112/114 lecture hall block, open central brick courtyard, and SW stepped mall entrance pavilion with white cantilevered concrete canopy & sectional steel loading dock.
- Built complete walkable 4-story interior (Ground `Z=0.00`, 1F `2.65`, 2F `6.75`, 3F `11.15`) strictly aligned with every exterior punched window & portal, 100% native ceiling LED lighting (zero helper lamps).

### `r02` (11 Self-Audit Visual & Architectural Fixes)
1. **True-Scale Rotated Masonry Shaders**: Rotated `PHYS_Ext_Brick`, `PHYS_Ext_GlassBlock`, and `PHYS_Roof_RedClayTile` mapping nodes by `+50.80°` so running-bond brick, square glass blocks, and barrel clay tiles align true-to-scale on all 4 elevations.
2. **Unified 12-Vertex Mitered Hipped Clay-Tile Roof**: Replaced colliding rectangular roof skirts with one continuous mitered 12-vertex hipped red clay-tile roof, verdigris fascia/soffit/dentils, non-overlapping ridge coping ribbon, and flush flat membrane decks (zero interior V-valleys or corner overlap dots).
3. **Sealed Upper SW Wall Above SW Pavilion**: Added punched brick 2F/3F wall, windows, and continuous limestone bands along `v=-21.93, u in [-19.49, -14.68]`.
4. **Butt-Jointed SW Annex Roof & Open 1F SW Lobby**: Eliminated roof overlap Z-fighting between SW Pavilion and SW Annex and removed redundant interior brick wall at `v=-21.93` so the SW canopy opens directly into the 1F SW Mall Lobby.
5. **NW ADA 1F Window & Glare-Free 3F Stairwell Lighting**: Installed glazed 1F window above the NW ADA vestibule canopy and balanced 3F stairwell LEDs inward to eliminate external glare.
6. **Open-Center Art Deco Grand Stairwell**: Re-engineered Ground->1F->2F->3F flights strictly clear of limestone balustrades with open central daylight well and brushed-stainless + crystal-clear glass guardrails.
7. **Hollow Recessed Walnut 1F Physics History Display Case**: Replaced freestanding corridor block with a 4-bay hollow recessed dark-walnut gallery case mounted flush on the south lobby wall (`v=7.75..8.38`) with overhead LEDs, oak shelves, clear glass, brass galvanometers, and oscilloscopes.
8. **Fully Enclosed 4-Story Secondary Stairwells**: Enclosed both NW and SE secondary stairwells in full 4-story drywall shafts with framed oak vision-lite doors on every floor and clean floor-slab/ceiling cutouts (eliminating floating stair inside PRIME Lab).
9. **PRIME Lab Accelerator Vault Polish**: Lowered Tandem Accelerator vessel to `zc=1.18, R=0.84` (34 cm clear below ceiling), added beamline stanchions, yellow/black safety perimeter guardrail, and cream vault wall liners.
10. **Partitioned & Furnished Ground Under-Lecture & Ground/1F SW Annex**: Built Ground Demo Prep/Cryogenics rooms (with liquid-helium dewars), SW Loading/Receiving Bay, Cryo/Machine Shop, 1F SW Mall Welcome Lobby, and Computational Physics Labs.
11. **Upgraded Optics Lab, Help Center & 3F CERN CMS Mural**: Upgraded optical benches to circular dark-metal kinematic ring lens mounts + red He-Ne laser + green laser beam + photodetector; framed whiteboards + oak credenza; upgraded 3F CERN CMS mural to 12-sector segmented red iron muon return yoke + gold solenoid + blue HCAL + green ECAL + reconstructed particle tracks + museum plaques + glare-free gallery track light.

### `r03` (Final 4 Pre-Verification Micro-Polish Fixes)
1. **Strictly Non-Overlapping Interior SW Annex Slabs**: Split Ground & 1F SW annex floor slabs along exact FID 273 interior boundaries (`u <= -2.8` north of `-3.2`, `u in [-2.8, -0.3]` south of `-3.2`), eliminating the small black slab overlap strip in `cutaway_01`/`cutaway_02` and courtyard poke-out.
2. **Grand Stairwell Side Glass Balustrades**: Added brushed-stainless & crystal-clear glass guardrails along both `u=13.6` and `u=24.8` flanks of the Grand Stairwell on 1F, 2F, and 3F separating Student Commons, Help Center, and Reading Room cleanly from the 3-story stairwell drop-off.
3. **1F NW Optics Lab Proud Whiteboard Frame**: Adjusted dark-metal whiteboard perimeter frame proud of the interior wall face so the border reads cleanly in `int_07_1f_nw_optics_lab.png`.
4. **First-Floor Cutaway Plane Refinement**: Adjusted `cutaway_02_first_floor` cut height to `Z=5.95 m` so the PHYS 112/114 rear accessible concourse deck carpet renders cleanly above the step.

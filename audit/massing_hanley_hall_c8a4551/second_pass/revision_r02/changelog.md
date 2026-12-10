# R152 Bill and Sally Hanley Hall (`HNLY`, `massing_hanley_hall_c8a4551`) — Second-Pass `revision_r02` Changelog

- **Registry ID / Asset:** `R152` · `modular/buildings/massing_hanley_hall_c8a4551.blend` (`3,901,620` bytes, verified SHA-256 `c97a56e2ba164934002ed8d139037dddce3a02b3efb58c81184984cbfdeaab91`, `88` objects = `9` semantic meshes [`95,124` verts / `74,092` polys / `158,668` tris / `7,890` closed shells] + `78/78` ray-invisible AREA lights + identity root)
- **Address / Facility:** 1202 Mitch Daniels Blvd, West Lafayette, IN (Purdue Facility `#163`, GIS `OBJECTID 310`, VOA Associates / Pepper Construction, dedicated Oct 2011, 32,770 GSF, 3 stories above grade, zero basement)
- **Responds to:** Independent `review_r01` (`ext=7.9/10`, `int=6.8/10`, `overall=7.35/10`, `accepted=false` — findings `R01-F01` through `R01-F07`)
- **Builder Script:** `modular/buildings/build_massing_hanley_hall_c8a4551_second_pass.py`
- **Texture Generator:** `audit/massing_hanley_hall_c8a4551/second_pass/revision_r02/generate_textures.py` (`9/9` portable packed 2×-supersampled RGBA `//textures/hnly_*.png`)
- **Audit & Render Suite:** `audit/massing_hanley_hall_c8a4551/second_pass/revision_r02/audit_and_render.py` (`30` fresh `stale=0` Cycles Metal GPU renders: `9` exterior + `10` interior + `3` floorplan cutaways + `8` exact 1:1 `review_r01` verification probes)

---

## Forensic Gate Summary (27 / 27 Literal Zeroes on Fresh-Open Blender 5.3.1)

| Forensic Gate | `review_r01` | `revision_r02` |
|---|---|---|
| Scene / Collection / Root Identity | `Building_...` / sole `Asset_...` / `(0,0,0)` | **Preserved exact** |
| Bounds (`X`, `Y`, `Z` m) | `[-805.79, -752.84] × [-318.57, -278.57] × [0.00, 15.76]` | **Exact preserved (`Z_min = 0.0000`, `X_max <= -752.84`)** |
| `sat_4mm` (`diff_mesh / cross_mat / same_mat`) | `0 / 0 / 0` | **`0 / 0 / 0`** |
| `sat_6mm` (`diff_mesh / cross_mat / same_mat`) | `1` (`4.83 mm` West concrete landing vs limestone) | **`0 / 0 / 0`** |
| `bfs_floating_18mm` & `bfs_floating_25mm` | `0 / 0` | **`0 / 0`** |
| `non_manifold_edges` & `inverted_closed_shells` | `0 / 0` | **`0 / 0`** |
| `mirrored_uv_face_count` (ALL image-textured faces) | `285` | **`0 / 1,989`** |
| `f3_hinge_open_exterior_rays` (3F North inside corner) | `30` | **`0`** |
| `f1_ceiling_hole_grid_hits` (1F upward ray grid) | `3` | **`0`** |
| `sealed_rooms_count` (`2F Coding Lab`, `2F Copy Room`, `3F Aging Lounge`) | `3` sealed | **`0`** (all open: `11.43 m`, `7.71 m`, `12.87 m`) |
| `blocked_glazing` & `sky_leaks` | `0 / 0` | **`0 / 0`** |
| `packed_images` / `unpacked` / `tmp_image_paths` | `8 / 0 / 0` | **`9 / 0 / 0`** (`//textures/hnly_*.png`) |
| `flat_2node_shaders` / `obj_coord_texbrick` / `wave_wood` / `visible_lights` | `0 / 0 / 0 / 0` | **`0 / 0 / 0 / 0`** |

---

## Finding-by-Finding Resolution (`R01-F01`–`R01-F07`)

### `R01-F01` [CRIT — Ext + Int]: Watertight 3F North `15°` Inside Corner + Zero Mirrored UVs
- Computed exact intersection of the `V1a North` recessed 3F clerestory (`v_sp = 17.535`) and `V2 West` recessed 3F clerestory (`u_b = 0.092`), extending the 3F North ribbon to 10 continuous glazed bays (`u_sp_3f_in - 0.04`) and the 3F West Return down to `v_gb_3f_in + 0.28`, joined by a solid watertight cream-metal + interior drywall miter post (`f3_hinge_open_exterior_rays`: `30 -> 0`).
- Extended the `V2 West` 2F upper brick pier cleanly down to `v_gb_in_n + 0.002` and added exact polygonal brick, limestone belt, and drywall corner seals closing the 2F corner crack (`probe_01`, `probe_04`, `ext_04`).
- Updated `GeomBuilder._add_face` & `add_beveled_box` to guarantee strictly positive 2D UV signed winding on every auto-projected face across all image-textured materials (`mirrored_uv_face_count`: `285 -> 0 / 1,989`).

### `R01-F02` [HIGH — Ext]: Missing 2F North Spine Windows, West Turnaround Entry Cracks, Guardrail & SW Corner Notch
- Extended the 2F North Main Spine punched window rhythm above `V3` all the way to the East Wing hinge (`u_sp_n_max ≈ 40.79 m`), adding Group 3 (`28.88..36.80`) + Bay 10 (`37.76..39.76`) to match `src_03` (`ext_04`, `probe_01`).
- Closed the 3F SW Nose NW corner notch with a flush cream-metal corner closure (`1.594..1.732 × 11.552..11.819`, `ext_08`).
- Sealed both West Turnaround Entry vertical cracks (`V1a` NW brick pier `17.821..18.085` + flush `1F North` closure to `V3 West` `-30.927`; flush `V1b/V1a` inside-corner brick `Z=0.36..9.40`).
- Pulled the West concrete entry landing back to `u_sp = 9.144` (eliminating the `4.83 mm` `6 mm` SAT overlap), added a continuous matte-black steel 3-rail perimeter guardrail around the unguarded `0.55 m` West landing drop-off, and upgraded stair cheek walls to sloped brick + sloped Indiana limestone coping + sloped black-steel picket handrails matching `src_05` (`ext_05`, `probe_02`).

### `R01-F03` [MED-HIGH — Ext]: Complete Parallel Standing-Seam Roof Ribs & Darker EPDM Roof Well
- Replaced facet rib generators with a universal 2D polygon scanline rib clipper (`add_parallel_ribs_on_poly`) and triangulated the East Wing valley crest into two strictly planar facets aligned with the adjacent East Wing rib grid, giving ALL 12 roof slopes (including NE and NW valley triangles) crisp parallel standing-seam ribs with zero ribless facets, zero stray ribs, and zero SAT (`probe_03`, `ext_08`, `ext_09`).
- Darkened `Mat_Roof_Well_Gray` to authentic charcoal-gray commercial EPDM (`(0.052..0.082)`) matching `src_08` (`ext_08`, `ext_09`, `probe_03`).

### `R01-F04` [CRIT — Int]: Continuous Floor-to-Roof Stairwell Shaft Enclosures & Sealed 1F Corridor Ceiling Bulkhead
- Sealed the `1.30 m` inter-floor plenum gaps (`Z_C1..Z_F2` and `Z_C2..Z_F3`) around BOTH the East Core Stairwell and SW Fire Stairwell with continuous 4-wall drywall shaft liners cleanly inside the notched floor/ceiling slabs (eliminating the exposed 2F oak slab underside in `r01_probe_int_05`), thickened the 2F stairwell landing soffit (`f1_ceiling_hole_grid_hits`: `3 -> 0`), and added bright stairwell shaft lighting across all 3 floors (`probe_08`).
- Added both orthogonal vertical white drywall ceiling step bulkheads (`v_sp = 17.748..17.790` and `u_b = -0.116..-0.070`) sealing the 30 cm step between `V3` (`3.85 m`) and `V1a/V2` (`3.55 m`) ceilings, completely eliminating the black ceiling hole in `r01_probe_int_02` (`probe_05`).

### `R01-F05` [HIGH — Int]: Complete Spatial Partitioning, Glass Storefronts, East-Central Suites, Open Portals, Kitchen & Mech Room
- Enclosed `2F MFRI Suite 210` (`u_b = 0.08`) and `3F Executive Boardroom` (`u_b = 0.42`) with full-height silver-framed interior glass storefront partitions and wide open double doorways aligned to the main spine corridor (`probe_04`, `int_09`, `int_cut_02`, `int_cut_03`).
- Extended South & North spine corridor walls east to meet the East Wing and furnished ALL THREE previously empty East-Central Spine wedges: `1F` MCDLS Parent Welcome Lounge (rug, twin beveled leather loveseats, oak coffee table, storybook shelf), `2F` North MFRI Research Offices (`Room 214`, `Room 216`) + South HDFS Advising Office, and `3F` North Center for Families Suite + Graduate Study Collaborative Commons + South Faculty Office (`int_cut_01`–`03`, `probe_05`).
- Cut wide cased open portals (`1.20–1.30 m`) connecting `2F North Coding Lab`, `2F North Copy/Mail Room`, and `3F North Center on Aging Lounge` (`sealed_rooms_count = 0`; `int_10`, `int_cut_02`, `int_cut_03`).
- Upgraded `1F West Mechanical Room` with sealed gray epoxy flooring (`Mat_Int_EpoxyMech`), AHU + intake louver plenum, twin vertical ducts, cylindrical hot-water boiler + expansion tank, and switchgear (`int_cut_01`), and upgraded `1F Commercial Prep Kitchen` with quarry ceramic tile flooring (`Mat_Int_KitchenTile`), 4-leg stainless prep island w/ lower shelf, commercial 6-burner range + cast-iron grates + ceiling-anchored stainless exhaust hood, double reach-in refrigerator w/ handles, and shaker base cabinets w/ hollow sink (`int_cut_01`).

### `R01-F06` [MED-HIGH — Int]: Organic Leafy Ficus, Plush Beveled Chairs, Articulated Pedestals, Open Laptops & Distinct 3F Display
- Replaced the 1F Lobby stacked-cone ficus with a ceramic planter, soil mound, branching walnut trunk (stem + 4 angled boughs), and 22 smooth organic `subdiv=2` ellipsoid foliage clusters in two-tone deep/sunlit ficus greens (`int_01`, `probe_06`).
- Upgraded 1F Lobby leather club armchairs with plump beveled seat/backrest cushions, beveled rolled armrests, and tapered chrome legs (`int_01`), upgraded ALL `add_5star_chair` office & boardroom seating to contoured dual-cushion beveled ergonomic chairs (`int_06`, `int_08`, `int_09`, `probe_04`), added 3-drawer shaker fronts + reveal gaps + brass pulls to desk pedestals (`int_08`, `int_10`), and added open 110°-angled brushed-aluminum laptops on conference tables (`int_06`, `int_09`).
- Generated a new publication-grade Purdue HDFS Research Poster (`hnly_hdfs_displays.png` BL quadrant: `"2,480+"`, `"42"`, `"96%"` KPI cards + dual charts, `int_01`, `probe_06`) and a distinct 9th packed RGBA texture `hnly_boardroom_3f.png` (`"CENTER FOR FAMILIES • CENTER ON AGING & THE LIFE COURSE — PURDUE HHS EXECUTIVE BOARDROOM"`) eliminating 2F MFRI chart duplication in `int_09` & `probe_04`.

### `R01-F07` [MED — Int]: 4-Wall Restroom Wainscot Tile, Shaker Vanity & Deep Mullion Window Jambs
- Lined all 4 interior walls of every ADA restroom (1F, 2F, 3F) from floor to `1.35 m` with gridded porcelain wainscot tile + dark stone bullnose cap (`1.35..1.39 m`), upgraded vanities with recessed dark toe-kicks, 4 walnut shaker cabinet doors w/ vertical chrome pulls, and granite backsplashes, and mounted framed mirrors & towel dispensers cleanly above the bullnose trim (`int_04`, `probe_07`).
- Deepened exterior window/curtainwall mullions (`md = 0.12 m`) to meet interior drywall reveals flush at `0.261 m` (`int_02`, `int_08`).

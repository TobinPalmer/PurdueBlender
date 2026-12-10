# R230 Village Bottle Shoppe #4 (`massing_village_bottle_shoppe_6a17e23`) — `revision_r01` Changelog

- **Asset:** `modular/buildings/massing_village_bottle_shoppe_6a17e23.blend` (`3,407,420` bytes)
- **Verified SHA-256:** `4192cd7361d2322057235a39128bc2f5b3f824b5577e4d660c09c43624b3eb24`
- **Builder Script:** `modular/buildings/build_massing_village_bottle_shoppe_6a17e23_second_pass.py`
- **Blender Version:** `5.3.1` (fresh-open verified; preserved exact `Building_massing_village_bottle_shoppe_6a17e23` / sole `Asset_massing_village_bottle_shoppe_6a17e23` / identity `AssetRoot_massing_village_bottle_shoppe_6a17e23` at `(0,0,0)` in campus world space)

---

## Forensic Verification Summary (ALL 24 Verifier-Parity Gates = LITERAL ZEROES)

| Gate | Value | Status |
|---|---:|---|
| `bounds_world.z` (`z_ge_0_ok`) | `[0.0000, 7.9698]` (`true`) | PASS |
| `sat_aabb_2d_4mm_count` (exact 2D-clipped SAT) | **`0`** | PASS |
| `sat_aabb_2d_6mm_count` (exact 2D-clipped SAT) | **`0`** | PASS |
| `bvh_bfs_floating_18mm_count` (`2,345` shells) | **`0`** | PASS |
| `bvh_bfs_floating_25mm_count` (`2,345` shells) | **`0`** | PASS |
| `non_manifold_edges` / `inverted_shells_count` / `smooth_gt65_edges` | **`0 / 0 / 0`** | PASS |
| `mirrored_img_uvs_count` / `sky_leaks` | **`0 / 0`** | PASS |
| `packed_images` / `unpacked_images` / `bad_image_paths` | **`8 / 0 / 0`** (`//textures/vbs_*.png`) | PASS |
| `flat_2node_mats` / `obj_tex_brick` / `tex_wave_wood` | **`0 / 0 / 0`** | PASS |
| `visible_area_lights` (`13` lights) / `stray_cameras` / `unparented_objects` | **`0 / 0 / 0`** | PASS |
| `stale_renders_count` (`19` fresh Cycles Metal GPU PNGs) | **`0 / 19`** | PASS |

---

## Primary-Source Architectural Upgrade (`D01`–`D08` Resolved)

- **`D01` Watertight 4-Slope Hip Roof + NW Entry Cross-Gable (`ext_01`, `ext_03`, `ext_07`, `ext_08`):** Replaced first-pass flat membrane box with exact photogrammetrically matched 4-slope weathered dark charcoal-brown asphalt-shingle hip roof (`4.5:12` pitch, `Z_eave=4.15 m`, `Z_ridge=7.97 m`), seamless NW white triangular front entry cross-gable pediment (`u=13.0..18.4 m`, exact `45°` valleys), deep `0.62 m` boxed white aluminum soffits/fascia, white K-style gutters & 4 corner downspouts, and 2 dark-metal SE roof vents (`S08`).
- **`D02` Real Punched Commercial Entry & Receiving Doors (`ext_03`, `ext_06`, `int_08`):** Added dark-bronze commercial double glass entry doors (one leaf gently ajar `34°`) + sidelite + transom under the NW cross-gable with stainless push/pull bars, `"OPEN"` / `"WE CARD — MUST BE 21"` / `"1832 NORTHWESTERN AVE"` hours decals, and centered dark-gray LED gable wall-pack matching `P02`; plus light-tight astragal-sealed NE steel receiving double doors flanked by yellow protective pipe bollards.
- **`D03` Bold Title Case 3D Red Channel Letters (`ext_01`, `ext_02`):** Replaced inaccurate all-caps lettering with bold condensed Title Case 3D ruby-red channel letters **`Village Bottle Shoppe`** mounted on a metallic electrical raceway on the SW brick wing matching `P01`.
- **`D04` Punched Bronze Transom Display Windows, Soldier Brick Sill, ADA Plaque & Neon Signs (`ext_02`, `int_02`):** Built 3-bay dark-bronze anodized aluminum transom display windows over tan split-face CMU block wainscot + vertical red-brown soldier-course brick sill + packed blue/white ADA `"PARKING"` plaque, with double-sided glowing neon beer signs (`Shiner BOCK BEER`, `BUD LIGHT`, `Yuengling`) and 4-sided walnut interior jamb reveal liners (`0` exposed exterior brick indoors).
- **`D05`–`D06` Site Context, SW HVAC Condensers & Organic Multi-Puff Landscaping (`ext_04`, `ext_05`, `ext_07`):** Grounded strictly at `Z=0.0000 m` with brushed concrete NW/NE sidewalk apron, sloped ADA curb ramp & 6 wheel stops, SW concrete equipment pad with 3 louvered HVAC condensers screened by 6 wide rounded multi-puff boxwood shrubs, and 15 trimmed upright arborvitae shrubs hugging the entire SE rear wall (`S04`/`S08`).
- **`D07`–`D08` Museum-Grade Walkable 5-Zone Retail Interior (`int_01`–`int_10`, `cut_01`):**
  1. **Front Entry & Dual-POS Checkout:** Charcoal walk-off mat, stacked red shopping baskets, walnut/granite L-shaped checkout counter with twin touchscreen POS terminals (`vbs_pos_cctv_screens.png`), `"CHECKOUT / WE CARD — MUST BE 21+"` apron sign, and burgundy/walnut Top-Shelf Rare Bourbon & Scotch back-bar.
  2. **Main Retail Sales Floor & West Wine Reserve:** 5 double-sided retail gondolas with suspended category header signs (`AISLE 1 BOURBON & WHISKEY` – `AISLE 5 CRAFT BEER & SELTZERS`), hundreds of lathed 3D tapered-neck bottles, colorful 6-design textured beverage cartons (`vbs_case_labels.png`) on endcaps & double-sided window platforms, and West Wall walnut wine showcase.
  3. **South 12-Door Illuminated Reach-In Cooler Bank:** 12 clear glass doors with stainless pulls, bright-white lit shelves stocked with chilled 12-packs & chilled wine, topped with 3 properly proportioned illuminated burgundy/gold header panels (`vbs_cooler_header.png`).
  4. **Signature Walk-In `"ICE COLD BEER CAVE"`:** Insulated stainless cold-room wall with glowing `34°F` marquee (`vbs_beer_cave_marquee.png`), ajar cold-room door, twin viewing windows, ceiling dual-fan evaporator unit, chrome wire rack, 4 pallets stacked high with textured cases, and 8 gleaming 16-seg stainless half-barrel kegs.
  5. **Back-of-House Receiving Stockroom, Manager's Office & 4-Wall Tiled ADA Restroom:** Industrial pallet racking with cartons, red steel hand-truck dolly, slop sink, electrical panel & fire extinguisher; Manager's Office with walnut desk, POS monitor, contoured `profile=0.5` 5-star swivel chair, filing cabinet, safe & 4-camera CCTV quad monitor; and 4-wall glossy 3×6 white subway-tiled ADA Restroom with bullnose cap, smooth 24-seg porcelain toilet, stainless grab bars cleanly clear of tank, hollowed porcelain lavatory with chrome faucet/P-trap, mirror, vanity sconce, dispensers & true 5-wall hollow stainless waste bin.

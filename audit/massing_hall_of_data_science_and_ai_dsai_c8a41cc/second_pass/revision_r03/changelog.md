# Revision r03 Changelog — Hall of Data Science and AI (`massing_hall_of_data_science_and_ai_dsai_c8a41cc`)

- **Asset Path:** `modular/buildings/massing_hall_of_data_science_and_ai_dsai_c8a41cc.blend`
- **Asset SHA-256:** `5b17f875675c49f0d9927f5eac22fbb4d676c2900cabe83e0c6cefd41993d5c0`
- **Exported Collection:** `Asset_massing_hall_of_data_science_and_ai_dsai_c8a41cc` (119 objects: 102 meshes + 17 embedded native Cycles area lights with `visible_camera=False`, `visible_glossy=False`; 0 leaked objects; 3 packed PNG textures; 0 external/unpacked dependencies)
- **Bounds (campus world meters):** `[-131.1525, 138.3660, 0.0000]` to `[-64.6043, 212.2318, 17.6400]` (`66.55 × 73.87 × 17.64 m`, GIS FID 196 verified)
- **Builder:** `modular/buildings/build_massing_hall_of_data_science_and_ai_dsai_c8a41cc_second_pass.py`

## Complete Resolution of `review_r02` Findings (`EXT-R02-1`–`2`, `INT-R02-1`–`4`)

- **EXT-R02-1 (Crisp Running-Bond Brick on 1929 NW Level 3 + 100% Outward Face Normals):**
  - Removed the erroneous `bmesh.ops.recalc_face_normals()` call on unshared quads in `MeshBucket.build()` (which had randomly inverted ~50% of outer masonry face normals, corrupting Cycles OIDN normal-pass denoising under deep eave shadow on 1929 NW L3 and chimneys); verified `38/38` (`100%`) outward `+V` normals on 1929 NW wall and strictly upward `+Z` normals on all hipped roof slopes & skirts.
  - Enhanced `DSAI_Brick` contrast & course definition (`Scale=2.35`, `Mortar Size=0.036`, `Mortar Smooth=0.02`, `Bump Strength=0.44`) so crisp running-bond brick renders uniformly across L1, L2, L3, and chimneys even at grazing angles in shadow.
- **EXT-R02-2 (Organic Rounded/Mounded Green Roof Sedum Foliage):**
  - Added smooth-shaded multi-ring ellipsoidal foliage dome helper (`Builder.dome()`) and replaced all flat-topped 7-sided sedum cylinder drums with lush overlapping organic mounded foliage cushions across all 6 planter beds (`schleman_green_roof_north_2019.jpg`).
- **INT-R02-1 (Bright Open L3 East Historic Stairwell Skylight Shaft & Framed Storefront Door):**
  - Cut the 1929 roof dark-bronze soffit (`add_hip_roof`) cleanly into 4 perimeter strips around `skylight_uv=(43.20, 45.60, 24.50, 27.10)` — eliminating the solid black soffit plate that had blocked the skylight opening.
  - Added `DSAI_SkylightGlass` (pure unobstructed daylight passage + sky-lit appearance) over the bright white hollow lightwell shaft, plus calibrated native daylight skylight area light (`DSAI_Light_L3_EastStair`, `680 W`, `(0.94, 0.98, 1.0)`) and stairwell fill (`DSAI_Light_L3_EastStairWell`, `320 W`).
  - Framed the L3 East Stairwell glass wall & oak door (`U=42.0, V=23.2..28.4`) with full dark-charcoal aluminum vertical mullions, top/bottom rails, transom bar, glass transom above the door, and vertical stainless pull handle (eliminating the freestanding tan slab).
- **INT-R02-2 (L1 Data Center NEMA Switchgear Strictly Clear of Exterior Windows):**
  - Relocated all 3 west-wall grey NEMA electrical switchgear cabinets + vertical silver EMT conduit banks to `V = 34.45, 36.15, 37.85` (strictly on the solid masonry wall pier, leaving `0.90 m` clear before the exterior tripartite window at `V = 39.45..43.75`), plus 2 panelboards on the solid interior South wall (`V=33.62`).
  - Added detailed breaker cabinet double-door seams, louvered cooling vents, rotary disconnect handles, green pilot indicators, and top steel conduit junction boxes (`msktd_blog_03.jpg`).
- **INT-R02-3 (Smooth Sculpted Curved Café, Lobby & Colloquium Chairs):**
  - Added arbitrary-axis tapered cylinder helper (`Builder.rod()`) and per-face smooth shading (`poly.use_smooth = True`) on curved furniture geometry.
  - Rebuilt all L2 Green Roof Lounge, L3 Work Café, and L1 Lobby café chairs (`add_round_cafe_set`) into smooth 8-segment curved molded white bucket shells on 4 slender tapered splayed oak legs (`r=0.019 -> 0.012 m`, zero 90° boards or corner step blocks).
  - Replaced L1 Lobby boxy teal armchairs with dedicated curved high-back teal lounge chairs (`add_lobby_teal_lounge_chair`, 12-segment smooth wrap-around shell on slender chrome tubular wireframe sled legs, `msktd_exterior_wide.jpg`).
  - Rebuilt Colloquium navy swivel wingbacks (`add_sculpted_wingback`) as continuous smooth 12-segment curved wingback shells sweeping seamlessly from tall headrest into armrests (zero horizontal stepped notch) atop tapered 4-star stainless bases.
- **INT-R02-4 (L2 Research Neighborhood Corner Trim & Coplanar Deck/Slab Hygiene):**
  - Pulled exterior limestone pier at `(10.88, 38.34)` strictly clear of interior rooms and widened the NW step-back interior white drywall L-liner (`U=10.22..11.06`) — eliminating the vertical beige limestone strip in L2 Research Neighborhood.
  - Offset `IntCeilDeck` (`9 mm`), `IntFloorL1` (`+8 mm` off `Z=0.0`, continuous SE lobby slab), `IntFloorL2/L3` (`3 mm` micro-seams), `IntCore`/`IntWall` partitions (`±6 mm` vertical clearance), window sills (`za - 0.014`), office steel headers, desk dividers, and exterior steps (`+5 mm` off `Z=0.0`) to clear diff-material coplanar overlaps.

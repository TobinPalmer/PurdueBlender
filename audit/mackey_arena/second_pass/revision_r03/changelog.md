# Mackey Arena (`mackey_arena`) — Second-Pass `revision_r03` Changelog

- **Asset Path:** `modular/buildings/mackey_arena.blend`
- **Asset SHA-256:** `42ac0153bd93f3a9b3eab155a360ecfa976320bf9099731adbc1afc4a5c184bc`
- **Builder Script:** `modular/buildings/build_mackey_arena_second_pass.py`
- **Render Script:** `audit/mackey_arena/second_pass/scripts/render_mackey_review.py`
- **Strict Audit Script & Report:** `audit/mackey_arena/second_pass/revision_r03/sat_audit_r03.py`, `sat_audit_r03.json`
- **Manifest Contract:** `local_coordinates: true`, placement origin `(-209.590004, 671.837494)`, Scene `Building_mackey_arena`, Export Collection `Asset_mackey_arena`, Root Empty `AssetRoot_mackey_arena` at `(0, 0, 0)` identity.

## Strict Reopened Technical Audit Summary (`sat_audit_r03.json`, Verifier-Exact Thresholds)
- **Objects:** `111` total (`84` portable procedural PBR meshes [`187,213` verts / `53,567` faces], `26` invisible native Cycles `AREA` lights, `1` root empty `AssetRoot_mackey_arena`).
- **Hygiene:** `0` stray/leaked objects, `0` cameras, **`0 / 26` bad visible lights** (`visible_camera = visible_glossy = visible_transmission = False` on all 26).
- **Portability:** **`22` self-contained packed RGBA textures**, `0` unpacked images, `0` external libraries, `0` external fonts.
- **Exact Bounds:** `min = [-64.2409, -73.9290, 0.0000]`, `max = [66.0333, 139.5329, 28.5269]` (`130.274 × 213.462 × 28.527 m`).
- **Geometry & Glazing Gates:** **`non_ground_diff_mat_coplanar_total: 0`** (strict `<= 4.0 mm, >= 0.005 m²` exact 2D-clipped SAT); **`blocked_glazing_count: 0 / 198`** (zero blocked exterior or tower glazing panes).

## All 5 `review_r02` Findings 100% Resolved (#177)
1. **`EXT-1` (Neutral-Daylight Brick/Copper/Bronze Calibration & Limestone Belt Courses — `ext_match_sw_2016_02.png`, `ext_match_east_curved.png`, `ext_match_ne_north_apse.png`, `ext_match_west_annex.png`, `ext_match_se_2016_01.png`):**
   - Replaced UV brick with a **True 3D Triplanar Procedural Running-Bond Brick Shader** (`MACK_Brick_Purdue`: deepened variegated burnt Purdue terracotta `(0.125, 0.032, 0.016)` / `(0.062, 0.016, 0.009)`, `Roughness=0.91`, `Specular=0.13`, `Bump=0.44`) eliminating salmon washout under neutral `AgX exposure=0.0, bg=0.16` daylight and eliminating all flat untextured brick patches.
   - Deepened `MACK_Dome_Copper` `(0.29, 0.165, 0.082)`, `MACK_Dome_Seam` `(0.17, 0.095, 0.046)`, `MACK_Fascia_Bronze` `(0.19, 0.105, 0.045)`, and warmed `MACK_Limestone` `(0.46..0.60)`.
   - Added signature horizontal warm-limestone belt courses wrapping the curved lower concourse ring, South Block, and West Annex (cleanly segmented around tall West Annex windows).
2. **`EXT-2` (Exterior Roof/Wall Junction Gaps, SE Roof Tab & Blocked P1 Tower Glazing — `ext_match_se_2016_01.png`, `ext_match_sw_drone04.png`, `ext_match_weist_plaza_sdac.png`, `ext_nw_aerial_oblique.png`, `ext_roof_ortho.png`):**
   - Clipped the East Wing 2F `ceiling_act` & `concrete_int` slabs cleanly to `y >= -30.5` — 100% eliminating the protruding white triangular slab tab at the SE prow / South Block junction.
   - Sealed the open dark tunnel gap and protruding roof wedge between the SDAC curved glass atrium and brick drum with a full-height recessed brick-and-glazed 2-story connector wall (`(17.8, 37.7) -> (17.8, 30.1)`) tucked cleanly into `drum_arc`.
   - Sealed the West Annex-to-concourse North and South junctions with brick return walls and continuous `roof_ring` flashing (zero dark gaps or protruding arc lips).
   - Punched full-height `"void"` openings through the East Wing brick wall across all 4 P-tower spans (`SE`, `E_entry_N`, `E_mid`, `N`) so all tower curtain walls open straight into sunlit interior tower bays (`0 / 198` blocked glazing panes), and renamed `MACK_Mirror_Glass` -> `MACK_Mirror_Chrome`.
3. **`INT-1` (360° Concourse Ring Lighting/Completeness, Open SDAC Stair Top Rail, Spurgeon East Wall & Practice Gym Brick — `cutaway_f1_complex.png`, `int_concourse_ring.png`, `int_sdac_curved_atrium.png`, `int_spurgeon_club_2f.png`, `int_cardinal_practice_gym.png`):**
   - Programmed and illuminated the entire **360° Arena Concourse Ring**, South Block Concourse, West Annex Entry Gallery, and **1F North Apse Reception Lobby** (walnut reception desk, lounge chairs, terrazzo floors, ceiling LEDs, 4 Boilermaker Concessions stands, illuminated `SECTIONS 101 - 124 / KEADY COURT` wayfinding signs, and 12 additional invisible native Cycles `AREA` lights -> `26` total); added eye-level **`int_concourse_ring.png`**.
   - Split the SDAC 2F mezzanine stainless guardrail & glass balustrade cleanly into `y=38.8..43.95` and `y=46.45..58.6`, leaving the grand stair top landing (`y=44.0..46.4`) 100% open for walkable passage onto 2F.
   - Sealed the solid Spurgeon Club East wall (`y=-26.2..12.6`) full-height in warm plaster + walnut wainscot + 3 framed Purdue Championship heritage displays (zero raw brick cutout).
   - Eliminated the flat-brown brick patch on the Practice Gym East wall via the new True 3D Triplanar Purdue Brick shader.
4. **`INT-2` (Enlarged Center-Court `P`, Crisp Gold Bowl Rows, Contoured Chairs, Textured Carpets, Dark-UI Laptops, Sculpted Locker Jerseys & Sculpted Porcelain Urinals — `int_arena_bowl_hero.png`, `int_keady_court_floor.png`, `int_spurgeon_club_2f.png`, `int_locker_room.png`, `int_north_apse_lounge_2f.png`, `int_public_restroom.png`):**
   - Enlarged center-court Motion-`P` on `MACK_KeadyCourt_Tex` to authentic ~6.5 m Mackey scale (`scale=420`) and positioned `BOILERMAKERS` lettering cleanly clear of the scorer's table.
   - Articulated all **gold lower-bowl seating tiers** with dark charcoal structural seat risers and crisp seat-back top rims so horizontal stadium rows read sharply across both gold and black wedges.
   - Upgraded `add_court_chair` (Spurgeon Club dining & Keady Court team benches) to sculpted 4-legged splayed chairs with 5-segment curved wrap backrests and rounded seat cushions.
   - Replaced flat gray carpets with procedural **60×60 cm commercial carpet-tile weave shaders** (`MACK_Int_Carpet_Dark` & `MACK_Int_Carpet_Gold`) across Spurgeon Club, Locker Room & 2F North Apse Lounge.
   - Packed and mapped **`MACK_LaptopUI_Tex`** dark-UI academic & film analytics screens onto all 6 North Apse laptops (zero blown-out white screens).
   - Sculpted all 14 hanging Locker Room basketball jerseys with wooden coat hangers, shoulder straps, open U-neck collars, contrasting side trim stripes & chest numbers.
   - Sculpted all 3 Public Restroom wall urinals with rounded porcelain bowls, curved upper hoods, side cheeks, stainless drain strainers, and chrome flushometer valves w/ handles.
5. **`TECH-1` (Zero Exact 2D-Clipped SAT Overlaps — `sat_audit_r03.json`):**
   - Increased `wall_seg` perimeter frame inset to `22 mm` and inset North Apse inner glass wall to `NORTH_CAP_R - 2.65`, and switched dome radial standing-seam ribs to crisp folded pitched ridge crests (zero dome-parallel flat top faces) — reducing exact 2D-clipped SAT (`<= 4 mm, >= 0.005 m²`) from `3` to **`0`**.

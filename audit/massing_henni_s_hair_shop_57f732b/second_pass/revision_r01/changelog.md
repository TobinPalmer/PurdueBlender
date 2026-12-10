# R136 Henni's Hair Shop (`massing_henni_s_hair_shop_57f732b`) — Second-Pass `revision_r01` Changelog

- **Building:** R136 Henni's Hair Shop (`121 Northwestern Avenue, West Lafayette, IN 47906-3501`, OSM `way/116427257`)
- **Asset:** `modular/buildings/massing_henni_s_hair_shop_57f732b.blend`
- **Builder Script:** `modular/buildings/build_massing_henni_s_hair_shop_57f732b_second_pass.py`
- **Verified Asset SHA-256:** `99dfd99033ed681efea4af13468f9291a77612cd3deb5558d610065733a524c7`
- **Blender Version:** Blender 5.3.1 (fresh-open verified; Cycles Metal GPU)
- **Manifest Contract:**
  - Scene: `Building_massing_henni_s_hair_shop_57f732b`
  - Collection: `Asset_massing_henni_s_hair_shop_57f732b`
  - Root Empty: `AssetRoot_massing_henni_s_hair_shop_57f732b` at `(0.0, 0.0, 0.0)`, scale `(1.0, 1.0, 1.0)`
  - World-space identity placement retained strictly on OSM `way/116427257` (`X ∈ [462.0975, 475.7145]`, `Y ∈ [-309.9017, -302.4826]`, `Z ∈ [0.0000, 9.6294]`)
  - `23` objects (`1` root Empty, `9` meshes [`22,648` verts / `17,573` polys], `13` ray-invisible Cycles AREA lights), `61` non-flat PBR materials, `23/23` packed RGBA PNG textures (`0` `/tmp/` paths), `0` stray cameras/fonts/curves/libraries.

## All 11 First-Pass Discrepancies Resolved (`S01`–`S10`)

1. **Hierarchy & World Contract:** Added `AssetRoot_massing_henni_s_hair_shop_57f732b` at `(0, 0, 0)` parenting all objects; removed stray `Review camera`; enforced strict `Z >= 0.0000 m`.
2. **Symmetrical ~28.4° Front-Gabled Asphalt Shingle Roof (`S01`, `S02`, `S03`):** Replaced flat/mis-proportioned massing roof with accurate pitched gable roof (`Z_WALL_EAVE = 7.50 m`, outer eave `7.384 m`, `Z_RIDGE = 9.22 m`), seamless 16-course architectural asphalt shingles + bump, white boxed horizontal eave soffits, K-style aluminum gutters, grounded NW alley downspout, and classical `0.38 m` horizontal cornice returns at both SE and NE front-gable corners.
3. **Corrected Side Elevations (Fixed Mirrored Baseline N/S Walls — `S05`):**
   - **South Party Wall (`v = 0.00`):** Strictly zero-lot-line blank wall (`0` windows, `0` doors, `0` awnings) with warm buff-tan lower masonry (`0..3.88 m`) and continuous horizontal cream lap siding (`3.88..7.50 m`).
   - **North Alley Elevation (`v = 6.35`):** Exact `2.35 m` cream-brick corner return (`u = 9.42..11.77 m`) with `Win N1_1` & dark rowlock sill, `2.35 m` North awning return with `www.hennishairshop.com` valance, single 2F white double-hung sash window `Win N2_1`, vertical butt-joint siding trim strip at `u = 9.37 m`, and unbroken buff-tan masonry + cream lap siding westward.
4. **Flush Coplanar Black-Bronze East Storefront (`S04`, `S05`):** Exact `Win E1_1`, flush (non-recessed) `Door E1_2` with aluminum threshold, stainless exterior pull & interior push bar, clear transom, and right-reading white alpha-vinyl door lettering (`121 / henni's hairshop / Walk-ins Welcome / Tel: 743-3121 / Open 7 days a week / hours` + Visa/MasterCard decals), `Win E1_3` with ceiling-hung glowing neon red/blue `OPEN` oval, dark painted rowlock brick sills, and opaque lower black storefront service bands (`cut • color • perm • eyebrow` & `straightening • conditioning • up-do`).
5. **Open-Truss Sloped Black Fabric Awning (`S04`, `S05`):** `10°` sloped black awning wrapping SE-to-NE corner and returning `2.35 m` along North alley with mitered NE hip, right-reading white valance text (`121 Northwestern   henni's hairshop   743-3121   www.hennishairshop.com` & `www.hennishairshop.com`), **open underside exposing 7 cream-painted steel triangular trusses** and **6 stepped cylindrical recessed warm LED drum soffit lights** (`4` East + `2` North).
6. **Projecting Double-Sided Backlit `"henni's / hairshop"` Blade Sign (`S05`, `S06-D`):** Mounted at `s = 2.72 m` North of SE corner (`Z = 4.18..4.96 m`, `+0.22..+1.52 m` East) on twin heavy black steel brackets with wall anchor plates and lower black J-shaped electrical conduit; right-reading translucent white acrylic faces with bold `henni's`, signature crimson bar, and `hairshop` on BOTH South and North sides.
7. **NE Brick Corner Pier Paul Mitchell `"the color"` Vertical Banners (`S04`, `S05`):** Red-bordered East vertical banner and amber-bordered North vertical banner with black cap & accent dot motif.
8. **East 2F & 3F Openings (`S04`, `S05`):** Protruding cream brick header cap ledge (`Z = 3.812..3.88 m`), two symmetrical curved **segmental-arched 2F white-framed 2-lite windows** (`Win E2_S`, `Win E2_N`), protruding louvered white metal window AC unit on diagonal steel wall brackets directly below `Win E2_N`, and centered 3F East attic gable window `Win E3_Attic`.
9. **West Rear Elevation (`S01`, `S05`):** Verified `Win W1_SC`, rear staff exit door `Door W1_NW`, clear 2F bedroom `Win W2_2`, and milky translucent frosted privacy 2F bathroom `Win W2_1`.
10. **Rooftop Skylights & Vents (`S01`, `S03`):** Two true cut-through curbed glass skylights (`SKYLIGHT_S` & `SKYLIGHT_N`) penetrating both shingle roof deck and 2F vaulted interior drywall ceiling with framed lightwells, `3` dark plumbing vent stacks near the ridge, and `6` dark sloped static attic box vents (`4` North + `2` South).
11. **Full-Depth Window Reveals:** All exterior window frames span full `0.24 m` wall depth so zero raw exterior brick or lap siding leaks into interior reveals.

## Complete Furnished 2-Story Interior (`S04`, `S06-A/B/C`)

- **Floor 1 — Real Henni's Hairshop Salon:** Straight honey-oak plank flooring + ceramic tile wash/restroom zones; **NE Waiting Lounge (`S06-A`)** with 3 smooth-beveled black-leather & dark mahogany chairs, corner table, and ribbed gray ceramic pot with multi-blade snake plant; **SE Reception & Retail Wall (`S06-B`)** with dark espresso/quartz L-counter, POS monitor, swivel stool, 4-tier espresso shelving stocked with colorful Paul Mitchell bottles, and hanging black **`HAIR CUTS: SHORT 22.95 MIDDLE 24.95 LONG 26.95 / SHAMPOO $3 W/CUT BLOW DRY $7 UP`** price board; **Main Styling Floor (`S06-C`)** with 6 dark-espresso styling stations (3 South + 3 North) with backlit mirrors, 6 smooth-beveled black-leather & polished-chrome hydraulic swivel chairs, 3 rolling trolleys, central freestanding double-sided Paul Mitchell display kiosk, 2 hooded dryer chairs with smooth 24-segment domes, 2 reclining shampoo chairs with carved hollow jet-black porcelain bowls & chrome gooseneck sprayers, folded white towel shelves, West color-mixing counter (shaker doors/pulls, carved hollow stainless sink, 3-part coffee brewer, mini-fridge, upper color shelves strictly clear of `Win W1_SC`), enclosed SW ADA restroom (closed walnut door, tactile `RESTROOM` plaque, subway-tile wet walls, wall-hung hollow porcelain sink + mirror + towel dispenser, contoured rounded porcelain toilet + stainless grab bars), ceiling track lights & storefront pendants.
- **Grounded NW Oak-and-Steel Staircase:** 16 walnut treads & espresso risers climbing cleanly (`Z = 0.06 -> 3.85 m`) from a grounded starter plinth through cleanly cut Floor 1 ceiling & Floor 2 floor slabs, flanked by twin continuous sloped black steel stringers, sloped walnut handrail, and Floor 2 safety guardrail with continuous top rail, horizontal mid-rail, and balusters.
- **Floor 2 — Sunlit Chauncey Village Studio / Owner's Loft:** Vaulted drywall ceiling cut cleanly around both skylights with framed lightwells and 3 exposed walnut collar-tie beams + globe pendants; **East Living Room & Owner's Office** (teal woven rug, smooth-beveled 3-seat slate sofa with mustard/crimson throw pillows, mustard accent armchair, walnut coffee table, 3-door media credenza + TV, framed loft art, executive desk/monitor/chair, stocked bookcase, potted snake plant); **Central Kitchenette & Dining** (shaker walnut lower/upper cabinets with chrome pulls, quartz countertop, carved hollow stainless sink + gooseneck faucet, subway-tile backsplash, 4-burner stainless electric range with oven glass window/handle/knobs & hood, split-door stainless refrigerator, 4-seat oak dining table & chairs); **SW Private Bedroom** (queen walnut platform bed with smooth-beveled mattress, folded crimson throw & pillows, twin 2-drawer nightstands + brass lamps, 4-drawer walnut dresser + mirror); **NW Full Tiled Bath** (shaker vanity with hollow porcelain sink & mirror, contoured rounded porcelain toilet, 3-wall subway-tiled walk-in shower with quartz curb, chrome showerhead & rod, sunlit by frosted `Win W2_1`).

## 17-Gate Fresh-Open Forensic Audit (`inspection_report.json`)

- **ALL 17 GATES PASS AT LITERAL ZEROES (`all_17_gates_pass = true`):**
  - Strict BVH SAT (`4 mm` & `6 mm`): **`0 / 0 / 0`** (`4 mm`) & **`0 / 0 / 0`** (`6 mm`)
  - Inverted closed shells (centroid-referenced): **`0`**
  - Non-manifold edges: **`0`** | Smooth `>65°` edges: **`0`**
  - True BFS ground-connectivity floating (`>18 mm` from `Z <= 0.12 m`): **`0`**
  - Blocked exterior glazing (windows & skylights): **`0`**
  - Mirrored signage/art UVs: **`0`** | Sky leaks: **`0`**
  - Stairwell ceiling blocks: **`0`** | Starter tread grounded: **`true`** | Floor 2 guardrail misses: **`0`**
  - Packed RGBA images: **`23 / 23`** (`0` `/tmp/` paths) | Flat 2-node shaders: **`0`** | Object-coord `TexBrick`: **`0`** | Visible AREA lights: **`0 / 13`** | Stray cameras/fonts/curves/libs/unparented: **`0`**.

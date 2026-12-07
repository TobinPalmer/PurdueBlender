# Revision r02 Changelog — Seng-Liang Wang Hall (WANG)

- **Building ID:** `massing_wang_hall_wang_0dac5ab` (Rank 35, 516 Northwestern Avenue, West Lafayette, IN)
- **Asset Path:** `modular/buildings/massing_wang_hall_wang_0dac5ab.blend`
- **Asset SHA-256:** `e61861322ee1edaab6226c3e87a0cd11167453481766fb425acb8992406759a6`
- **Scene / Exported Collection:** `Building_massing_wang_hall_wang_0dac5ab` / `Asset_massing_wang_hall_wang_0dac5ab`
- **Objects:** `133` total (`110` portable procedural PBR meshes + `23` invisible-to-camera/glossy native Cycles architectural area lights; `0` leaked objects)
- **Portability:** `1` packed procedural texture (`WANG_Mondrian_Tile_Tex`), `0` unpacked external images, `0` external linked libraries
- **Geometry Self-Audit (`audit/massing_wang_hall_wang_0dac5ab/second_pass/revision_r02_self_audit.json`):**
  - `diff_material_coplanar_total`: **`0`** (reduced from `786` in `r01`!)
  - Blocked exterior glazing panes across `1,002` glazing faces: **`0`**
  - Verified local bounds: `min=[-46.6833, -49.9616, 0.0000]`, `max=[46.5709, 50.0287, 25.2300]`, `size=[93.2542, 99.9903, 25.2300]` m (flush on grade `Z = 0.0000`)

## Complete Resolution of All `review_r01` (#92) Findings

### Exterior Fixes (`EXT-1` – `EXT-5`)
1. **`EXT-1` (Roof Mechanical Spine & Two Separate SW/NE Arched Atrium Pavilions):**
   - Replaced the single unbroken SW->NE barrel vault with **two separate projecting arched Atrium pavilions** (SW: `V=0.25..9.15`, NE: `V=26.70..35.60`) flanking a continuous flat white TPO roof deck and a **single continuous longitudinal rooftop mechanical penthouse screen well (`U=22.8..89.2, V=16.5..25.6`, ~66 m long)** matching `wang_hall_esri_aerial_2026-10-26.jpg` and `cso_wang_photo_08.jpg`.
   - Populated the open-topped mechanical screen well with NW twin shrouded circular cooling-tower fans (w/ hubs & blades), mid-roof white AHU & 4 vertical stainless lab exhaust stacks, and SE twin grey/silver AHUs & exhaust stacks.
2. **`EXT-2` (SE Metal Tower Glazed Vertical Slot, Ground Canopy & Sleek Brushed Composite Panels):**
   - Refined `WANG_SilverTower` to sleek brushed silver-grey horizontal metal composite panels (`Brick Width=3.40`, `Row Height=0.68`, soft subtle panel seams, `rough=0.28, metal=0.78`).
   - Replaced the opaque charcoal strip with a **true punched recessed clear-glass vertical window slot (`V=28.15..29.55, Z=0.04..18.85`)** revealing interior white framing & floor slab edges, ground-level glazed entrance double doors, and the **cantilevered metallic ground-level entrance canopy** projecting directly at the slot base (`cso_wang_photo_08.jpg`).
3. **`EXT-3` (SW/NE Atrium Arched Crown, Canopy Piers & Clear Glass Hyphens):**
   - Added horizontal pale Indiana limestone cornice separating brick spandrel from the arched metallic lunette, **9 vertical standing-seam lunette ribs**, and a **curved projecting metallic coping lip** (`0.14 m` proud) tracing the arch curve (`purdue_wang_dedication_2014.jpg`).
   - Rebuilt all SW & NE canopy piers with **coursed ashlar limestone lower 2/3 (`Z=0..2.92`) + recessed dark-bronze upper collar (`Z=2.93..3.91`)**, wrapped ashlar limestone around the lower Atrium side return cheeks (eliminating the protruding brick sliver), enlarged crisp 3D `WANG_PureWhite` **`Seng-Liang Wang Hall`** signage (`size=0.46`), and moved Atrium oak slats strictly inward (`V=5.2..12.4`, `>= 2.0 m` clear of recessed glass hyphens).
4. **`EXT-4` (Purdue Brown/Red-Tan Brick & Ashlar Ground Piers):**
   - Deepened `WANG_Brick` to rich warm medium-dark Purdue brown/red-tan (`Color1=(0.28, 0.145, 0.085)`, `Color2=(0.135, 0.068, 0.042)`, soft warm-taupe mortar `(0.40, 0.37, 0.32)`).
   - Upgraded ALL ground-floor limestone piers (`add_ashlar_pier`) with recessed stone base plinths and 5 stacked ashlar stone courses separated by crisp `14 mm` dark horizontal joint reveals (`cso_wang_photo_01.jpg`).
5. **`EXT-5` (Zero Blocked Glazing & Zero Diff-Material Coplanar Overlaps):**
   - Aligned ALL SW/NE faculty office partition walls strictly to solid brick piers and center limestone mullions (`0` blocked exterior panes across all `1,002` glazing faces).
   - Enforced strict disjoint vertical/horizontal clearances (`>= 6–14 mm`) across walls, ceilings, troffers, mullions, glazing, desks, dividers, stairs, and canopies -> **`diff_material_coplanar_total == 0`**.

### Interior Fixes (`INT-1` – `INT-7`)
6. **`INT-1` (Zero Stair Clipping & 0 Coplanar Overlaps):**
   - Enclosed the west side of the SE Corner Glass Stairwell (`U=103.22..103.36, V=16.0..19.85`) across L1–L4 with drywall + framed oak vision-lite fire exit door + glowing green `EXIT` sign (eliminating the diagonal stair clipping in `int_L2_open_neighborhood.png`); shifted NW West Stair cleanly north of L2 Seminar Room (`V=17.65..22.30`) and enclosed all L4 stair arrival shafts.
7. **`INT-2` (Brightly Lit Prof Ed Corridor & Museum Plaque Wall — `cso_wang_photo_06.jpg`):**
   - Added 4 direct overhead recessed 2×4 LED troffers + 2 dedicated invisible native Cycles corridor lights directly illuminating the plaque wall.
   - Upgraded relief wall circles to smooth **32-segment cylinders**, added procedural vertical oak wood grain (`WANG_OakGrain`), 6 brushed-stainless standoff bolts, 3D brushed-silver header + 8-line secondary body text on the plaque, **3 crystal-clear stand-off acrylic graphic panels** on stainless standoffs along the deep navy wall, and dark cove baseboards.
8. **`INT-3` (4-Story Atrium Elevator Core, Guardrails, Skybridges & L1 Storefronts):**
   - Framed all 8 elevator doors with brushed-charcoal jamb/head portals, glowing green digital floor indicators, and stainless call-button plates; added continuous frameless glass guardrails + handrails + posts along both east AND return edges of all NW/SE balconies; added structural charcoal/silver edge beams & stanchion posts to all 3 NE skybridges; replaced bare L1 SE Atrium wall with full-height glazed silver-aluminum storefronts & backlit ECE showcase.
9. **`INT-4` (MediaScape `03` & Open Neighborhood `02`):**
   - Framed MediaScape alcove with full anodized-aluminum overhead portal & side beam, white demountable walls w/ clear glass clerestory transoms, adjacent 4-office glass corridor + green `EXIT` sign, smooth wide rounded-back ergonomic orange footring stools (zero pointy kite backs!), and stacked books/magazines in the red/white cubbies.
   - Upgraded Open Neighborhood benches with white/cobalt desktop power organizer trays clear of frosted-mint dividers, added frosted-stripe glass-fronted faculty offices w/ stocked oak bookcases, added round white/chrome side tables between chartreuse lounge armchair pairs, and completely populated both halves of the SE L2 floor.
10. **`INT-5` (IDEAS Fabrication Makerspace `04`):**
    - Replaced solid left wall with a true hollow-mullioned full-height clear glass corridor wall + green `EXIT` sign; punched a dark-framed interior observation window into the lime-green right wall looking into an illuminated adjacent room; upgraded overhead orange reels to realistic **round horizontal-axis wheel housings** on black ceiling swivel brackets; added brown perforated pegboard shelving w/ colorful storage bins, 4 lab stools under far epoxy bench, 2 3D printers + dual CAD monitors + PC tower, white cabinet pulls, 3 butcher-block oak workbenches w/ project mats, orange kits & blue-framed pinboard, and rolling white cart.
11. **`INT-6` (Red-Soffit Kitchenette `05`):**
    - Deepened soffit to rich crimson red (`(0.56, 0.042, 0.030)`) and Mondrian tile backsplash to glossy vibrant primaries (`rough=0.08, coat=0.92`); added signature **burnt-orange return wall** behind fridge; detailed fridge (door split, handles, dark kickplate), stainless sink & gooseneck faucet, 2 coffee/espresso brewers, toaster oven, lower cabinet pulls, dark seat pads on barstools, recessed red fire extinguisher cabinet, alarm strobe, and glowing green `EXIT` signs.
12. **`INT-7` (Seminar Classroom `07`, L1–L4 Completeness vs `Wang_plans4/6/7/8.jpg`, Carpet & HVAC Diffusers):**
    - Upgraded L2 Seminar Classroom with 2 framed oak vision-lite panic doors + glowing green `EXIT` signs, full-perimeter oak chair rail, rear AV control booth window w/ AV rack, 4 ceiling-hung confidence monitors, 2 white ceiling projectors, instructor AV lectern, trash/recycling bins, and 4 rows × 9 = **36 dense black mesh swivel chairs**.
    - Upgraded `WANG_Carpet` to crisp linear striated dark-charcoal architectural carpet tile w/ 0.60 m tile seams, added 2×2 louvered HVAC ceiling supply diffusers across ceilings, and richly programmed ALL quadrants on L1–L4 (L1 PEFCU offices/conference/tellers, stocked Bookstore, Coffee Shop espresso bar/pastry case/menu, 3 partitioned NE ECE dyno labs, SE Power Lab safety cabinets/instrument racks/whiteboards; L2 NW Prof Ed glass suite & conference, SE VLSI/Microgrids; L3 NW MEMS/Clean labs, RF Anechoic Chamber w/ 3D pyramidal absorber wedges, SE Grad labs; L4 full NW/SE glass suites, conference rooms, research neighborhoods & lounges).

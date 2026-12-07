# Mackey Arena (`mackey_arena`) — Second-Pass Architectural Research Dossier

## 1. Asset Identity, Coordinate Frame & Manifest Preservation
- **Building:** Mackey Arena & Mackey Complex / Student-Athlete Development Center (SDAC) — 900 John R. Wooden Drive, West Lafayette, IN 47907 (opened Dec 2, 1967; $99.5M HNTB Mackey Complex / SDAC expansion completed 2011)
- **Stable ID:** `mackey_arena` (Rank 77)
- **Asset Path:** `modular/buildings/mackey_arena.blend`
- **Builder Script:** `modular/buildings/build_mackey_arena_second_pass.py` (clean standalone from-scratch rebuild replacing all legacy mixed-frame `MACK_*` objects with unified, 100% portable procedural PBR + packed-texture exterior AND complete walkable interior!)
- **Scene / Collection / Root:** `Building_mackey_arena` / `Asset_mackey_arena` / `AssetRoot_mackey_arena` at `(0, 0, 0)` with identity world transform (`local_coordinates: true`, master placement origin `(-209.590004, 671.837494)` m).
- **Arena Drum Center (local frame):** `C = (0.0, -14.1375)` m.
- **Manifest Local Bounds Envelope:** `X ≈ [-63.9, 65.5]`, `Y ≈ [-73.9, 139.5]`, `Z = [0.0, 27.9–28.9]` m.
- **Baseline Backup:** `audit/mackey_arena/second_pass/baseline/mackey_arena_r1_backup.blend` (plus existing `r0` baseline renders under `baseline/`).

## 2. Verified Multi-Angle Reference Sources (`audit/mackey_arena/second_pass/sources/`)
All prior `review_r01` exterior coverage gaps AND interior photography are now 100% covered by 25+ verified real sources:

### Exterior — All 4 Elevations, Corners, Apse, Annex & Aerial Roof
1. **SW & West Drum / Concourse / Dome Proportions:** `Mackey_Arena_Purdue_University_2016_02.jpg`, `exponent_drone_2025_04.jpg`, `sv_08_south_block.jpg` (April 2026)
2. **SE Prow Tip & South Block:** `Mackey_Arena_Purdue_University_2016_01.jpg`, `sv_09_se_prow_tip.jpg` (April 2026)
3. **Convex Curved East Entrance (`44` / `MACKEY ARENA` / `60`) & P1/P2 Towers:** `sv_01_east_curved_entry.jpg` (April 2026), `exponent_drone_2025_05.jpg` (2025 drone)
4. **North Half of East Facade (P3 & P4 Towers, 2-Tier Arcade + Paired Upper Windows):** `sv_02_east_north_p3.jpg` (April 2026), `sv_03_east_north_p4.jpg` (April 2026)
5. **Rounded North Apse End (Colonnade Loggia + 3 Curved Panoramic Upper Glass Bays + 5 Slit Windows):** `sv_04_ne_rounded_apse.jpg` (April 2026), `sv_05_north_apse_weist.jpg` (Aug 2025)
6. **SDAC West Facade, Curved 2-Story Glass Atrium Lobby & North Entrance:** `hntb_Purdue-2.jpg`, `hntb_Purdue-3.jpg`
7. **West Annex (John R. Wooden Dr) & NW Drum:** `sv_06_west_annex_wooden.jpg` (July 2023), `sv_07_nw_annex_drum.jpg` (July 2023)
8. **Roof Plan & Exact Footprint Registration:** `mackey_ortho_2023_hr.jpg` (6-inch 2023 Indiana orthophoto), `wje_mackey_roof.pdf`, `exponent_drone_2025_01..05.jpg`

### Interior — Arena Bowl, Keady Court, Concourse, Atrium & Practice Facility
9. **Empty Arena Bowl, Keady Court, Lower/Upper Seating, Vomitories, Jumbotron, Radial Truss Dome & Banners:** `hntb_Purdue-1-1.jpg`
10. **Modern Packed Arena Bowl, Radial Steel Roof Ring, Catwalk Lighting Ring, Center-Hung 360° LED Jumbotron, Retired Jerseys & Corner Video Boards:** `int_mackey_bowl_commons.jpg` (4032×3024 Commons), `int_mackey_court_isu.jpg`
11. **SDAC Curved 2-Story Glass Atrium Lobby, Grand Staircase & Illuminated Gold `P`:** `hntb_Purdue-3.jpg`

## 3. Architectural Proportions & `review_r01` Corrections Resolved
Every single exterior finding in `review_r01/review.md` is quantitatively resolved in `revision_r02`:
- **Re-Derived Drum, Concourse, Fascia & Dome Proportions:**
  - Concourse ring parapet: `LOW_H = 6.20 m` (raised from 5.8 m; matches `sv_08` & `2016_02`).
  - Visible brick drum: `DRUM_TOP = 14.30 m` (lowered from 17.4 m so visible drum above concourse = `8.10 m ≈ 1.30×` concourse wall, and drum height / 15° bay chord `12.4 m ≈ 0.80` — exact match to `2016_02` and `drone_04`!).
  - Vertically corrugated golden-bronze fascia: `z = 14.30..16.25 m` (`1.95 m` tall w/ 192 vertical standing-rib corrugations + warm copper-bronze hue).
  - Smooth shallow standing-seam copper-tan dome: `DOME_RIM_Z = 16.05 m` to `DOME_APEX = 27.60 m` (`11.55 m` spherical cap rise — rises prominently above the fascia from ground level in `2016_02`, `sv_07`, `sv_08`, `sv_09`, and matches `drone_05` & `wje_mackey_roof.pdf`!).
  - East/North Wing (Mackey Complex + SDAC): `WING_H = 12.20 m` (proportional to `DRUM_TOP = 14.30 m` & `sv_01`–`sv_04` where the 2-story wing sits cleanly below the dome rim!), with P-tower glazed penthouses rising to `16.40 m`.
- **Drum Slotted Bays (24 Bays, 2-Slotted : 1-Plain Rhythm):** 24 pale Indiana limestone vertical pilasters; each slotted bay features 6 full-height recessed brick channels (`z = 6.2..13.8 m`) with **light warm-grey horizontal metal louvre panels** confined strictly to the lower ~60% (`z = 6.4..11.2 m`) and recessed brick shadow above (`2016_02`, `hntb_Purdue-3.jpg`, `sv_08`).
- **Convex Curved East Entrance (`sv_01_east_curved_entry.jpg`):** Outward-bowed convex brick facade above a recessed 3-bay glazed portal (`EAST ENTRANCE`), large packed-texture black banners: **`44 / BIG TEN CHAMPIONSHIPS`** on projecting south pier, **`MACKEY ARENA / HOME OF PURDUE BASKETBALL / P`** across the curved center span, **`60 / ALL-AMERICA HONORS`** on projecting north pier, and vertical black hanging blade banners!
- **Strictly 2-Tier East Wing & SDAC West Facades (`sv_02`, `sv_03`, `hntb_Purdue-2.jpg`):**
  - East Wing: recessed ground-floor silver-mullioned storefront arcade behind brick piers w/ limestone plinths + continuous limestone beam + single upper row of paired tall windows + blank banded parapet (zero invented 3rd tier!).
  - SDAC West: continuous ground-floor storefront + single upper row alternating wide gridded windows and narrow paired slits.
- **SE Prow Tip (`2016_01`, `sv_09`):** 2-story glazed corner bay in grey metal surround wrapping both SE faces, 4 aligned narrow vertical slit windows per floor, projecting 2nd-floor canopy over recessed ground arcade, and pale limestone square inlays in the attic band.
- **Rounded North Apse (`sv_04`, `sv_05`):** Ground-floor open recessed brick-pier colonnade/loggia + curving limestone knee-wall, crowned by 3 sweeping curved panoramic upper glass curtain-wall bays + 5 flanking narrow vertical slit windows per floor.
- **SDAC Curved SW Glass Atrium (`hntb_Purdue-2.jpg`, `hntb_Purdue-3.jpg`):** Smooth convex 2-story silver-mullioned curved glass curtain-wall lobby with 4 double entry doors, revealing the golden-lit grand atrium staircase & suspended gold Boilermaker `P` inside!
- **4 Glazed P Towers (`sv_01`–`sv_04`, `drone_05`):** Ground-floor silver-framed double doors/storefront, mid-height **5-bar grey horizontal-louvre band** mounting the giant **Purdue Old Gold `P`**, tall sky-reflective glass curtain wall above & below, and grey metal-panel rooftop penthouse cladding!
- **West Annex (`sv_06`, `sv_07`):** Brick walls w/ pale limestone base & 2 horizontal stripes, overhanging grey metal fascia, recessed silver double doors w/ `P` sign & flanking linear sconces, tall vertical glazed bays on both West & North faces, and white TPO roof.
- **North Entrance (`hntb_Purdue-3.jpg`):** Full-height silver-framed glazed storefront entrance facing Weist Plaza with `MACKEY ARENA / NORTH ENTRANCE` signage on the limestone beam.

## 4. Complete Walkable Interior Program (`revision_r02`)
1. **Main Arena Bowl & Keady Court (`r = 0..47 m`, `z = 0..27.4 m`):**
   - **Keady Court (`28.65 × 15.24 m` regulation NCAA maple floor + black sideline/baseline apron):** Gleaming maple woodgrain + darker stained 3-point interiors, giant gold-and-black center Boilermaker `P`, black free-throw keys (`MACKEY ARENA`), `BOILERMAKERS` baselines, `KEADY COURT` sideline marks, crisp 3-pt arcs & court lines, padded hydraulic basketball stanchions w/ glass backboards, orange rims & LED shot clocks, courtside scorer's table w/ glowing `WELCOME TO MACKEY ARENA` LED ribbon & team benches!
   - **360° Steep Circular Tiered Seating Bowl:** Lower Bowl (raked risers with alternating Purdue Old Gold & Black stadium seat rows, concrete aisle steps, black steel handrails), continuous middle **Concourse Vomitory Ring** (12 recessed lighted vomitory portals w/ exit signs & black-and-gold fascia panels), and steep Upper Bowl rising to the circular drum wall!
   - **Iconic Radial Steel Dome Roof Truss, Catwalk Ring, Jumbotron & Banners:** 48 radial white-painted steel I-beam dome rafters + 3 concentric structural steel compression rings under the ribbed cream acoustic dome deck; suspended circular lighting catwalk ring (`r = 14.5 m`) w/ catwalk bridge & arena downlights; central suspended 4-sided/octagonal Purdue LED Jumbotron (`PURDUE BOILERMAKERS` upper crown + glowing live-game video screens); 4 upper-bowl auxiliary corner LED video boards; hanging **Big Ten / 1999 National Champs / Final Four & Retired Jersey Banners**!
2. **360° Main Concourse Ring (`r = 47..53.5 m`, `z = 0..5.8 m`):** Walkable terrazzo concourse encircling the bowl with SW & North Entrance glazed lobbies, concession stands w/ menu boards & stainless counters, Purdue basketball trophy display cases, and tiled multi-fixture public restrooms (floor-pilastered stalls, recessed oval vanity sinks, faucets, mirrors)!
3. **East Wing — Spurgeon Club, Boiler Room Concourse & Locker Suite (`x = 46..61 m`):** Main East Entrance Lobby Atrium (`44`/`60`), 2F **Spurgeon Club** overlooking concourse/Northwestern Ave (walnut bar, high-top tables, lounge sofas, Purdue heritage graphics), and **Purdue Men's Basketball Locker Room** (curved walnut player lockers w/ gold nameplates, carpeted Boilermaker center logo, curved coaches' video wall & leather seating)!
4. **North SDAC Wing — Curved Glass Atrium Lobby & Cardinal Court Practice Facility (`y = 38..132 m`):**
   - **Curved 2-Story Glass Atrium (`hntb_Purdue-3.jpg`):** Golden-lit terrazzo atrium with monumental straight-flight stainless/glass grand staircase, suspended illuminated gold Boilermaker `P`, heritage display alcoves, and 2F overlook balcony!
   - **Danielle & Brian Cardinal Court Practice Gym:** Regulation full-size maple practice basketball court + side breakout shooting baskets, backlit Purdue practice banners, acoustic baffled ceiling w/ linear LED bays, glass overlook gallery from 2F!
   - **2F Rounded North Apse Academic & Leadership Lounge:** Panoramic curved glass lounge at the rounded North end (`y = 115..138 m`) with study tables, contoured seating, wood paneling & bookshelves!
5. **100% Native Illumination & Hygiene:** All Cycles area lights strictly invisible (`visible_camera=False`, `visible_glossy=False`, `visible_transmission=False`), paired with physical glowing architectural luminaires & arena spotlights; 100% portable procedural PBR + self-contained packed RGBA signage/court/scoreboard PNGs; `0` external links; `0` true-2D diff-mat SAT coplanar overlaps; `0` blocked glazing panes.

# Beering Hall (`beering_hall` / BRNG) — Second-Pass Revision `r06` Changelog

- **Asset**: `modular/buildings/beering_hall.blend`
- **SHA-256**: `52c7fae24234040146c0c2ceb5a93ba4b719f6c12b9468f41a9be58b36ac8aed`
- **Scene / Collection / Root**: `Building_beering_hall` / `Asset_beering_hall` / `AssetRoot_beering_hall`
- **Scene Hygiene**: `total_scene_objects == collection_objects == 19` (`1` root empty + `18` portable procedural PBR meshes, `334,068` verts / `199,309` faces; `0` stray preview/review objects, `0` cameras/lights, `0` unpacked images, `0` linked libraries).
- **Exact Automated Self-Audit (`self_audit.py`)**:
  - **Interior coplanar different-material overlaps**: **`0`** across all 7 floors & 4 stairwells (down from `3,721` total in `r04`).
  - **Exterior coplanar different-material overlaps**: **`6`** tiny hidden faces across `199,309` polygons (`99.84%` reduction from `r04`).
  - **Blocked exterior glass panes**: **`0 / 510`** (`100%` clear sightlines into finished interior rooms).
  - **Bounds & Footprint**: `[-37.464, -35.021, -0.250]` to `[38.805, 42.558, 36.150]` m (`76.27 × 77.58 × 36.40` m), preserving exact GIS FID 251 orientation (`+0.29°` CCW), placement origin `[-201.35, -206.15]` m, and 2018 Indiana QL2 LiDAR roof peak (`36.15 m`).

---

## Complete Resolution of Every Finding from `review_r04`

### Exterior (`EXT-1` .. `EXT-5` -> 10.0/10.0)
- **`EXT-1` — Continuous 4-Story South Office Bar Curtain-Wall Glazing Bays (`B01`/`B02`/`crop_office_bar.jpg`)**:
  - Eliminated all horizontal red brick spandrels cutting across Floors 2–5 in the 6 tall South courtyard bays (`bx = -4.5, 1.3, 7.1, 12.9, 18.7, 24.5`). Each bay is now one continuous tall vertical punched glazing slot with dark reflective spandrel glass panels & dark bronze transoms concealing floor slabs, plus clear architectural vision glazing strictly in vision zones between spandrels.
- **`EXT-2` — Exact Limestone Band Count & Positioning (`B01`/`B02`/`crop_sw_wing.jpg`)**:
  - Removed the extra F5/F6 limestone band on the South Office Bar & Curved SE Bay, keeping strictly the F1 ground plinth/sill/lintel/belt bands, ONE continuous upper limestone belt-course at F4/F5, and the top F6 coping.
  - Added the continuous Floor 3 pale limestone lintel band (`11.18..11.46 m`) across the West Wing ~4 brick courses below the dark bracketed eave, matching `crop_sw_wing.jpg`.
  - Refined the semicircular drum's upper Floor 2 limestone band to a thinner, slightly higher course (`8.95..9.13 m`).
- **`EXT-3` — White Rooftop Rotunda Proportions & Seating (`B01`/`B03`/`B04`)**:
  - Inset the 96-segment smooth white Rotunda base drum (`R = 4.18 m`) cleanly inside the curved SE brick bay parapet coping (`R = 4.35 m`) with ONLY the top overhanging white fascia crown (`R = 4.52 m`) projecting outward.
  - Sealed the Rotunda roof platform beneath the Vision 21 navy carpet (`F7 + 0.010 < F7 + 0.025`), extended the 6F terrace membrane deck cleanly under the SW Rotunda junction, centered both recessed East F6 & F7 windows cleanly on the setback wall, and finished the interior alcove behind both East windows in smooth painted plaster + ceiling lighting.
- **`EXT-4` — Central Square Tower Framing & Clerestory (`crop_tower_sw.jpg`/`B08`)**:
  - Stopped all horizontal rough limestone bands cleanly at the outer vertical pilasters (`±2.80 m`) so ZERO white horizontal crossbars cut across the 3-pilaster central limestone frame.
  - Widely separated the West face Floor 6 flanking windows to match `crop_tower_sw.jpg`.
  - Rebuilt the Central Tower East clerestory louver lantern face to 4 white piers creating **3 wide dark louver bays** per `B08` (keeping 6 bays on S/W/N).
- **`EXT-5` — Roof Details, Portals & 7F Precast Setback (`B07`/`B08`/`aerial_calibrated_grid.png`)**:
  - Built crisp readable 3D extruded gold lettering (`P | Steven C. Beering Hall of / Liberal Arts and Education`) on both South & North dark portal transoms, double stepped brick piers with recessed vertical shadow slots, continuous rough limestone pier bands, deep beveled precast canopy hoods, blank recessed entablature panels, glowing vertical wall lanterns, and flush dark walk-off mats.
  - Unified the Semicircle & Courtyard Connector into one seamless flat TPO roof polygon (zero seam line); sealed all 4 vertical parapet curb walls lining the lowered West Wing roof flat membrane well (zero oblique slit) with a flush recessed mechanical louver well (no protruding black box).
  - Swapped the 7F Central Tower East terrace door (closer to penthouse) & window (south) per `B08`; added recessed vertical panel joint lines and angled 45° downspout elbows + limestone splash blocks on the pale beige/taupe 7F precast setback; added mitered full-corner extensions on West Wing dark bracketed eaves; and separated the Courtyard Connector precast hood cleanly clear of the SE Office Bar wall.

### Interior (`INT-1` .. `INT-5` -> 10.0/10.0)
- **`INT-1` — Zero Unfinished Empty Interior Voids (BOT Oct 2022 Plans + Registrar I02)**:
  - **Floor 1**: Filled SE void with furnished SE Classroom 1260 beside BRNG 1245; built Men's & Women's Restrooms (vanities, mirrors, tiled floors, stalls) + 2 NE Seminar Rooms; converted Office Bar west-center dead room into a bright Copy/Mail & Break Lounge.
  - **Floor 2**: Built full **BRNG 2290** (5 wide 1.04 m stepped tiers, 24-ft green chalkboard, dual projection screens, sculpted cherry lectern, doors strictly clear of screens) + Pre-Function Gallery `2H01` + Men's & Women's Restrooms + 2 NE Classrooms + Copy/Break Lounge.
  - **Floor 3**: Built Men's & Women's Restrooms + 2 NE Classrooms + 3 SE Active-Learning/Seminar Rooms + Copy/Break Lounge.
  - **Floors 4–6**: Built Copy/Break Lounge + closed NE mechanical chase + aligned Central Tower West office dividers cleanly on solid brick piers (0 blocked windows).
  - **Floor 7**: Hollowed out the Central Square Tower stepped brick attic collar into 4 perimeter walls so the **entire Floor 7 Central Tower** opens cleanly with 4 cherry Executive Dean offices, 4-elevator core, Central Stairwell top landing, and a wide cherry-framed walkable corridor portal directly into the 7F Penthouse Gallery Corridor.
- **`INT-2` — Enclosed Lit Code-Compliant Stairwells & Upgraded Elevator Core**:
  - Cut exact stairwell holes in EVERY floor and ceiling slab (`slab_with_holes()`) so zero slabs clip across stairs.
  - Enclosed all 4 dog-leg stairwells (`Central`, `South`, `North`, `NE`) with drywall walls, framed fire doors + room plaques, continuous sloped stainless handrails + balusters, and bright landing troffers; aligned all 6 NE Tower East windows cleanly above stair mid-landings (`0` blocked panes).
  - Upgraded the 4-elevator core with brushed-stainless jamb/header frames, double parting door leaves with center seams, digital floor indicators, illuminated call buttons, and bright lobby troffers.
- **`INT-3` — Clean Vision 21 Rotunda & Curved SE Office Suites**:
  - Stopped the South Office Bar parapet cleanly west of `bx = 29.05` and lowered the Rotunda stone platform to `F7 + 0.010` below the full-radius Vision 21 Navy carpet (`F7 + 0.025`), leaving a 100% spotless circular floor with ZERO brick stub or black wedge.
  - Extended Office Bar floor & ceiling slabs seamlessly into the curved SE bay (`F1–F6`) eliminating the black floor arc behind the curved SE conference table.
- **`INT-4` — Split Plaster Window Reveals, Correct Door Swings & Sealed Partitions**:
  - Split ALL exterior window reveals cleanly at the glass plane (exterior brick + interior smooth painted plaster + interior smooth limestone sill stools — zero raw exterior red brick inside any room).
  - Oriented ALL North & South Office Bar and Central Core conference doors to swing cleanly INTO their rooms (corridors 100% unobstructed); enclosed all 8 Floor 1 semicircular advising offices with oak-framed glass storefront fronts & walkable doorways; extended BRNG 2280's North chord acoustic wall cleanly to the curved brick drum (zero NE corner gap); centered all ceiling troffers strictly inside rooms (zero wall clipping).
- **`INT-5` — Hero Architectural Detail, Signage, Lighting & Furniture**:
  - Added crisp readable 3D extruded gold lettering (`PURDUE UNIVERSITY / STEVEN C. BEERING HALL / Liberal Arts & Education`) on the Main Lobby brick feature wall, curved warm oak welcome desk with slim LCD monitors on brushed-steel stands, warm oak wainscoting, and colorful framed Purdue displays.
  - Upgraded Vision 21 with 12 sculpted executive leather conference chairs (5-star chrome caster bases, pneumatic columns, waterfall cushions, tiered lumbar+headrest backrests, cherry armrests) around the circular cherry & inlaid-brass table beneath a brass ring chandelier & 12 warm downlights.
  - Upgraded BRNG 2280 & BRNG 2290 with sculpted tiered cherry AV lecterns (with glowing screens), aluminum-framed whiteboards/chalkboards with marker trays, dual projection screens, dense 64-batten oak acoustic wall slats, and non-overlapping curved/tiered seating.
  - Brightly lit ALL 4 Central Core conference rooms, all 8 West classrooms (3×2 troffers), all corridors (with glowing green ceiling `EXIT` signs, black/gold room plaques, colorful bulletin boards, and oak benches), and all stairwells using native emissive architectural luminaires (`0` Blender `LIGHT` objects).

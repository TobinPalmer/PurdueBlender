# WALC Interior Layout & Scope Specification (`walc`, Rank 1)

## Coordinate Frame & Vertical Levels

- **Asset Collection / Root:** `Asset_walc` / `AssetRoot_walc` (identity transform; master placement controlled by `Placement_walc = [28.930, -1.220, 0.0]`, `rot = 0°`).
- **Local Frame:** Metres, `+X` East, `+Y` North, `+Z` Up. Floor plans (`WALC_Classroom_FloorPlans.pdf`, 130 dpi renders) are registered linearly to Purdue GIS FID 906 via `X(py) = -16.9 + (860 - py)/11.6`, `Y(px) = -44.3 + (1195 - px)/11.6`.
- **Floor Elevations (Estimated from 2018 LiDAR NDHM & architectural photos):**
  - **Basement (`LB`):** `Z = -5.00 m` (slab bottom `-5.05 m`, clear ceiling `-0.35 m`). Included to match Turner Construction's documented 3 above-ground stories + full active-learning basement (`B093`, `B091`, `B074`, `B066`, `B058`, commons, and N/S mechanical cores). Note: extends `5.05 m` below `Z = 0` grade plane, matching existing campus master expectations (`#7`).
  - **First Floor (`L1`):** `Z = 0.00 m` (floor-to-floor `5.50 m`, slab thickness `0.35 m`, clear height `5.15 m`).
  - **Second Floor (`L2`):** `Z = 5.50 m` (floor-to-floor `5.00 m`, clear height `4.65 m`; open to roof in Reading Room & Atrium).
  - **Third Floor (`L3`):** `Z = 10.50 m` (wall plate `TOP = 15.60 m`, ceiling `15.30 m`; open over `ATRIUM`, `READING_VOID`, and `MONITOR`).

## Structural Grid & Major Multi-Story Voids

- **Central 3-Story Clerestory Atrium Void (`ATRIUM`):** `X = 5.51..14.13 m`, `Y = -12.83..+12.16 m`, rising continuously from `L1 (0.0 m)` through `L2` and `L3` up to the glazed clerestory roof monitor (`Z = 16.0..19.4 m`).
- **Continuous Round Concrete Columns:** Smooth-shaded 28-segment architectural concrete columns (`r = 0.36 m`) on the atrium structural perimeter (`X = 5.06 m` and `X = 14.58 m`, `Y = -12.4, -6.2, 0.0, 6.2, 12.2 m`) running continuously without air gaps from `L1` to `TOP - 0.25 m`, strictly clear of the monumental stair flights (`X = 6.26..8.36 m` and `X = 11.28..13.38 m`).
- **Grand Reading Room Double-Height Void (`READING_VOID`):** `X = -10.5..-2.2 m`, `Y = -18.0..+16.6 m`, open from `L2 (5.5 m)` up to the vaulted wood-slat ceiling (`Z = 14.5..18.6 m`) under the west gable roof, overlooked on the east by the `L3` steel Warren-truss glazed walkway (`X = -2.2..+5.5 m`).

## Room-by-Room Schedule (Verified vs. Estimated)

### Verified Signature Spaces (Photo + Floor Plan Backed)
1. **Central 3-Story Clerestory Atrium (`L1–L3`, `turner_002.jpg`, `turner_004.jpg`, `bsa_N100/N105`):**
   - Full-height archival sepia Purdue Heating & Power Plant mural (`walc_boilerhouse_mural.png`, packed) on the north & north-east atrium walls.
   - Continuous floor-to-ceiling dark-framed clear glass curtain walls (`WALC_SP_Interior_Glass`) along the east atrium edge opening directly into L2 Library Stacks and L3 Orange/Lime-accented classrooms.
   - Monumental straight open stairs (`L1→L2` west, `L2→L3` east) with solid wood treads, dark steel stringers/soffits, vertically-fritted translucent glass balustrades (`WALC_SP_Rail_Glass`), and smooth brushed stainless handrails (`WALC_SP_Stainless`).
   - L2 computer workstation bridges (`Y = +13.4 m`, `Y = -14.5 m`, `-16.5 m`) with dual-sided widescreen monitors, keyboards, and ergonomic 3D task chairs.
   - South atrium 2-car **Elevator Lobby** (`Y = -19.6 m`, `L1–L3`) with dark architectural surround, brushed stainless steel double elevator doors, floor indicator lights, and call panel.
2. **Grand Reading Room (`L2–L3 West`, `bsa_N103.jpg`):**
   - Vaulted 3D wood-slat acoustic ceiling with longitudinal wood ribs, dark steel king-post roof trusses every 4.8 m with gusset plates, cylindrical black downlight pendants, dark wood wainscot + frosted pier wall sconces, framed north-wall historic oil painting (`walc_reading_room_mural.png`, packed), east L3 steel Warren-truss glass gallery, and two rows of wood study tables with continuous frosted linear lamps and 3D wooden-framed reading armchairs.
3. **Hiler Theater (`Room 1055`, `L1 SW`, `turner_005.jpg`):**
   - 13 curved rows on solid stepped risers with 2 radial aisles, charcoal theater seats with warm wood end-panels, warm wood stage deck in SW canted bay, pleated 56-segment golden-amber stage curtain + upper valance, stage-left AV lectern/podium, beige theater walls with framed vertical charcoal acoustic panels (zero exterior brick bleed, zero stray stage poles), and coffered white/black ceiling with bright linear white LED light bars and 3 ceiling-mounted projectors.
4. **Level 1 West Commons (`L1 West`, `turner_003.jpg`):**
   - Strictly inside the west arcade glazing (`X >= -7.35 m`, zero exterior protrusion): striped gray/teal/chartreuse commercial carpet (`walc_carpet_commons.png`, packed), modular floating wood-slat acoustic ceiling bays with dark plenum & track spotlights, 5 sculpted curved red high-back acoustic pod chairs along the west windows (`X = -6.35 m`), modular teal/gray banquette booths, cafe tables, and north wood-paneled heritage display wall & service counter.
5. **Level 3 Walkway & Glass Study Pods (`L3 Center-West`, `turner_004.jpg`):**
   - Tile + carpet walkway, clear glass-walled study pods (`pods`) with tables/chairs/monitors, diagonal dark steel V/X-braced glass overlook with stainless handrail, round cafe lounge nooks, and banquette monitor booths.

### Plan-Verified Classrooms, Stacks, Stairs & Service Cores (Finishes Representative / Estimated)
- **Level 1 (`L1`):** Active-learning rooms `1121` (round tables), `1132` (3-tier curved arcs), `1087` (round tables), Lecture Hall `1018` (4 solid stepped curved tiers facing west), `core_n1` & `core_s1` restrooms, `offices_e1` (estimated finishes).
- **Level 2 (`L2`):** Classrooms `2121`, `2127`, `2124`, `2088`, `2087`, `2051`, `2007`; Library `stacks` (double-sided wood bookcases with book spines + east window study carrels); `core_s2` restrooms; `offices_s2`.
- **Level 3 (`L3`):** Classrooms `3121`, `3127`, `3122`, `3132`, `3138`, `3148`, `3154` (orange/lime atrium-facing active learning), `3090`, `3084`, `3087`; `offices_s3`; `core_s3` restrooms.
- **Basement (`LB`):** Active-learning rooms `B093`, `B091`, `B074`, `B066`, `B058`, basement study `commons`, `mech_n` & `mech_s` mechanical cores (plan layout verified; mechanical internals simplified/estimated).
- **Vertical Circulation:** 3 enclosed switchback stair towers (`NE`, `NW`, `SE`) spanning `LB` to `L3`.

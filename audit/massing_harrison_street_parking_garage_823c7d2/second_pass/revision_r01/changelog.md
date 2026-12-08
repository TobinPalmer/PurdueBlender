# Revision r01 Changelog — Harrison Street Parking Garage (`PGH`)

- **Asset ID:** `massing_harrison_street_parking_garage_823c7d2`
- **Building:** Harrison Street Parking Garage (`PGH`, 719 Clinic Dr., West Lafayette, IN 47907; Purdue GIS `FID 892`, built 2014 — WGI / F.A. Wilhelm Construction)
- **Builder:** `@builder-4`
- **Blend Path:** `modular/buildings/massing_harrison_street_parking_garage_823c7d2.blend`
- **Blend SHA-256:** `75ad84c306bc90f9b276e4f412d6cd054c6b63ce2844b7bbd54aa9ac99b41e56`
- **Build Script:** `modular/buildings/build_massing_harrison_street_parking_garage_823c7d2_second_pass.py`
- **Texture Generator:** `audit/massing_harrison_street_parking_garage_823c7d2/second_pass/gen_pgh_textures.py`
- **Strict Reopened Audit:** `audit/massing_harrison_street_parking_garage_823c7d2/second_pass/audit_r01.json` (`audit_sha256_match: true`)
- **Review Renders:** `audit/massing_harrison_street_parking_garage_823c7d2/second_pass/revision_r01/renders/` (`12` exterior PNGs) & `renders_interior/` (`14` interior & cutaway PNGs: `int_01..10`, `plan_00..03`)

---

## 1. Manifest & Master Placement Contract

- **Scene:** `Building_massing_harrison_street_parking_garage_823c7d2`
- **Collection:** `Asset_massing_harrison_street_parking_garage_823c7d2`
- **Root Empty:** `AssetRoot_massing_harrison_street_parking_garage_823c7d2` at `(0.0, 0.0, 0.0)` (identity world placement)
- **World Bounds (m):** `X [-362.6779, -303.1536]` (`59.52 m`), `Y [-748.2751, -662.6541]` (`85.62 m`), `Z [-3.5400, 19.8700]` (`23.41 m` total incl. `B1` subterranean deck `-3.30 m`, `L5` roof deck `+13.43 m`, East Lyles-Porter penthouse roof `+18.35 m`, and roof light poles `+19.87 m`)
- **Campus Orientation:** `CX = -332.3828`, `CY = -704.9396`, `ANG_U = -0.945°` matching the 70-vertex Purdue GIS `FID 892` polygon and 2018 5-ft 3DEP LiDAR DSM (`in2018_29951880_12_dsm.tif`).

---

## 2. Strict Reopened Verification Metrics (`audit_r01.json`)

| Check | Result |
|---|---|
| `scene_ok` / `collection_ok` / `root_ok` | `True` / `True` / `True` |
| Objects | `158` (`69` procedural PBR meshes [`155,270` verts / `45,183` faces], `88` native `AREA` lights, `1` root empty) |
| Materials | `43` (100% procedural Cycles PBR + `8/8` packed RGBA TrueType signage PNGs) |
| External Dependencies (`unpacked`, `libs`, `fonts`) | `0` / `0` / `0` |
| Leaked Objects / Cameras | `0` / `0` |
| `bad_visible_lights` (`camera`, `glossy`, `transmission`, `shadow`) | **`0 / 88`** |
| Polygon SAT Same-Facing Overlap (`<= 6.0 mm`) | **`diff_mat = 0`**, **`same_mat = 0`** |
| Exterior Thin-Sheet Glazing Blocked (`0.45 m` inward probe) | **`0 / 44`** (`PGH_Glass` & `PGH_GlassClear` non-TIR `Facing`-blended shaders) |

---

## 3. Complete Second-Pass Architectural Rebuild (vs. 14 Primary Sources)

Replaces the legacy gray bare-precast massing (which had guessed a `17.1 m` height and misread the dark shadow of the central ramp opening in the aerial as a fake rooftop canopy) with a faithful Collegiate Traditional Purdue red-brick & buff Indiana limestone 6-level parking structure verified against 10 encircling rectilinear Google Street View captures (`sv_01..sv_10`), Esri z19 aerial imagery, GIS `FID 892`, and 2018 5-ft 3DEP LiDAR:

### Exterior Architecture
- **Collegiate Purdue Brick & Indiana Limestone Envelope:** Multi-tone red-brown brick coursing (`PGH_Brick`) over a `0.85 m` rusticated buff limestone water-table base, rhythmic collegiate brick piers dividing triplet and pair punched ventilation openings on L2–L4 with individual precast limestone sills, lintels, spandrel bands, and 3-bar dark-bronze aluminum safety guardrails.
- **Buff Limestone Attic Parapet & Roofline (`+14.78 m`):** Smooth `1.35 m` buff limestone parapet wrapping all four elevations with recessed belt courses, raised limestone coping, subtle mid-elevation West limestone crest (`+15.50 m`), and raised SE/NE limestone tower crowns (`+15.50 m` / `+15.55 m`).
- **Four Distinct Glazed Vertical Circulation Towers:**
  - **SW Glazed Stair Tower (`+17.30 m`):** Corner curtain-wall bay with limestone cornice crown, dark-bronze mullions, visible multi-flight interior stairs, and the **`HARRISON STREET GARAGE`** red-brick & limestone monument sign framed by evergreen plantings at the Harrison St. & Clinic Dr. corner.
  - **NW 45°-Chamfered Hero Lobby & Stair Tower (`+18.05 m`):** Exact 45° beveled GIS footprint corner wrapped in 4-story panoramic clear-anodized aluminum curtain-wall glazing, full-height limestone pilasters, and cantilevered corner roof canopy opening onto the NW L5 roof-deck lobby.
  - **East Lyles-Porter Elevator Core (`+18.35 m`):** Projecting East pedestrian pavilion serving Lyles-Porter Hall (`LYLE`), featuring ground-level covered glass entry portal, multi-story ribbon glazing, masonry elevator shaft crown, and wide-open glazed L5 roof-deck lobby entrance.
  - **SE & NE Corner Stair Towers (`+15.50 m` / `+15.55 m`):** Full-height glazed vertical slots with precast surrounds, limestone crowns, and continuous multi-level stair runs.
- **Dual Automated Vehicle Portals (West & North Clinic Dr.):** Deeply recessed multi-lane vehicle entries/exits featuring limestone entry surrounds, illuminated green **`ENTER`** & red **`EXIT`** LED overhead signs, double-sided hanging **`CLEARANCE 8'-2"`** & **`DO NOT ENTER`** bars, black/white striped automated barrier gate arms, ticket/proximity card kiosks, and concrete safety bollards.
- **Open L5 Roof Deck (`+13.43 m`) & 5.3% Sloped Central Ramp:** Faithful open-air roof deck with zero fake pavilion, continuous two-way central ramp diving cleanly from `+13.43 m` down to L4 (`+10.17 m`) beneath the North cross-aisle, low concrete ramp guard walls, 12 architectural dark-bronze twin-head LED light poles, blue Purdue Emergency Call Boxes at both L5 elevator vestibules, white stall striping, blue ADA stalls, and painted directional arrows.
- **Perimeter Site & Stormwater Landscaping:** Concrete sidewalks, curb aprons, dark-mulched stormwater bioretention beds, sculpted multi-frond evergreen boxwood shrubs, and ornamental grasses hugging the South, West, and North street frontages.

### Full 6-Level Walkable Interior (`B1`, `L1`, `L2`, `L3`, `L4`, `L5`)
- **Complete Structural Concrete Frame:** Coffered concrete deck slabs, longitudinal post-tensioned beams, transverse double-T ceiling ribs, chamfered concrete columns with yellow/black hazard base wraps, concrete wheel stops, overhead LED vapor-tight linear light strips, and 88 strictly invisible native Cycles `AREA` lights illuminating every level cleanly at neutral exposure.
- **Continuous Sloped Two-Way Central Parking Ramp:** True 3D sloped structural deck plates connecting `B1 (-3.30 m) <-> L1 (0.00 m) <-> L2 (+3.63 m) <-> L3 (+6.90 m) <-> L4 (+10.17 m) <-> L5 (+13.43 m)` with continuous concrete ramp guardrails, yellow center double-lines, and directional pavement arrows.
- **L1 West & North Automated Gate Lanes (`int_01`):** Readable interior & exterior hanging `CLEARANCE 8'-2"` and `DO NOT ENTER` signage, automated lift arms, ticket kiosks, guard booth, and yellow safety bollards.
- **L1 EV Charging & Clinical Patient Zone (`int_02`):** 4 green-accented ChargePoint-style EV charging pedestals with coiled cables, painted green EV stalls, overhead `EV CHARGING` & `CLINICAL PATIENT PARKING` signs, and ADA stalls.
- **L1–L5 Glazed Elevator Lobbies (`int_03`, `int_04`, `int_10`):** Ceramic tiled floors, warm plaster walls, cove baseboards, twin brushed-stainless passenger elevator portals with floor indicators and hall call buttons, framed `HARRISON STREET GARAGE` level directories (`B1`–`L5`), glowing green `EXIT` signs, and unobstructed views through panoramic glass curtain walls.
- **Multi-Flight Glazed Concrete Stairwells (`int_08`):** Continuous stepped stair flights, intermediate landings, brushed steel pipe handrails, yellow nosings, and glass-enclosed exterior views across all four corner stair towers.
- **Subterranean `B1` Deck (`int_05`) & Typical Upper Decks (`int_06`, `int_07`, `int_09`):** Full perimeter retaining walls on `B1`, yellow structural column guards, concrete wheel stops, directional lane arrows, overhead conduit/lighting runs, and unobstructed sightlines down every drive aisle and across every punched brick exterior window bay.

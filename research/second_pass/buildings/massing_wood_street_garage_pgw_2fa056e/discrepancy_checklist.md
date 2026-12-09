# Exterior Discrepancy Checklist — Wood Street Parking Garage (`massing_wood_street_garage_pgw_2fa056e`)

**Baseline Asset:** `modular/buildings/massing_wood_street_garage_pgw_2fa056e.blend`  
**Baseline SHA-256:** `ec96675691a6fad923bd564bf04fd8be3817bb5af2f79825b266dfaf9966d4e1` (`79` objects: `29` meshes, `28` curves, `2` `FONT` objects, `20` `POINT` lights; saved by Blender 5.2.3 on `2026-10-26`)  
**First-Pass Script Inspected:** `modular/buildings/build_massing_wood_street_garage_pgw_2fa056e.py`  
**Known Baseline Renders Inspected:** `audit/purdue_wood_street_garage_pgw/preview_exterior_dusk.png`, `audit/purdue_wood_street_garage_pgw/preview_top_down.png`  
**Mode:** `exterior_only` (target ≥ `9.5 / 10.0` on official exterior rubric, all 7 gates passing)

---

## 1. Baseline Gate Status & Structural Warnings (Check First)

| Gate | Baseline Status | Concrete Finding in `ec96675691a6...` | Required Action for Modeler |
|---|---|---|---|
| **`collection` (`Asset_massing_wood_street_garage_pgw_2fa056e` with `AssetRoot` at identity as parent of everything)** | **FAIL** | `build_massing_wood_street_garage_pgw_2fa056e.py` creates `Asset_massing_wood_street_garage_pgw_2fa056e` **with ZERO `AssetRoot` object** — all `79` objects have `parent = None`! It also leaves a second collection `Preview_Environment` (`Preview Ground`, 4 area lights, 2 cameras) linked to the scene. | Create `AssetRoot` (`EMPTY` at `(0, 0, 0)`, identity rotation/scale) inside `Asset_massing_wood_street_garage_pgw_2fa056e`, parent **100% of asset objects** to `AssetRoot` (`sp_kit.Asset` handles this automatically), remove stray `Preview_Environment` objects if rebuilding clean, and verify with `fresh_open_check.py`. |
| **`no_footprint_regression` (GIS `FID 254` 18-vertex perimeter & anchor)** | **PASS (Preserve!)** | Deck polygon matches all `18` Purdue GIS `FID 254` vertices to `< 0.0001 m` (`X = [-19.372, +19.372] m`, `Y = [-60.413, +60.413] m`, anchor `[313.530608, -503.852303] m`). However, the baseline builder placed axis-aligned pier/spandrel boxes at hardcoded `west_x = -16.5, east_x = +18.7` that **drift up to `0.67 m` off the `179.45°`-rotated GIS walls**, and extruded flat parking decks into the 3 perimeter stair/elevator tower footprints (`v01`–`v07`, `v10`–`v13`, `v15`–`v17`)! | **Preserve the exact 18-vertex GIS `FID 254` perimeter and local origin `(0, 0)`**, separate the main `115.0 m × 34.9 m` double-tee garage rectangle (`v02`–`v07`–`v08`–`v09`–`v10`–`v14`–`v15`–`v00`) from the 3 perimeter tower footprints (`T1`, `T2`, `T3`), and align all columns/spandrels strictly to the exact `179.45°` GIS wall bearings. Keep all geometry at **`z >= 0.00 m`** (`sp_render.py` ground rule). |
| **`portability`** | **PASS** | `0` external images, `0` linked libraries (`9` procedural materials; `2` `FONT` objects use built-in font). Note: `build_report.json` & `independent_grade/result.json` confirm Blender `5.2.3` save; still check `bpy.data.version` on open per `2026-12-09` directive. | Keep `100%` procedural materials with `0` external dependencies or linked libraries; convert any text signage to clean meshes or packed procedural textures. |
| **`no_unresolved_material_discrepancy`** | **FAIL (Severe)** | Current asset (`preview_exterior_dusk.png`, `preview_top_down.png`) is a schematic wireframe-like stick cage with flat pancake slabs, pitch-black asphalt roof, wrong uniform `7.6 m` column spacing, missing NW `+27.83 m` elevator core, missing SW `+22.34 m` glazed stair tower, missing Mid-West `+23.78 m` perimeter glazed tower (placed inside the north deck instead!), missing `3.3%` split-sloped decks & `G06`/`G09` 1-story parapet steps, and wrong vehicular portals. | Rebuild the complete exterior shell, split-sloped decks, roof layout, portals, and all three perimeter stair/elevator towers to this dossier. |

---

## 2. Ranked Visual & Architectural Discrepancies Against Real References

### Priority 1 — Split-Sloped Massing, Parapet Steps, & Three Perimeter Circulation Towers (*Proportions, massing and roof* — `2.0` pts; *Signature architecture* — `2.5` pts)

1. **D-01: Missing All Three Projecting Perimeter Stair/Elevator Towers (`T1`, `T2`, `T3`) — Replaced by Fictional Interior Boxes!**
   - *Baseline (`preview_top_down.png`, `build_...py` lines 205, 279):* Extruded open parking decks through the GIS tower projections and dropped a fictional cyan glass box **inside** the northern deck at `(-1.8, +35.5) m` (`6.6 × 12.0 × 23.77 m`) plus a dark cube at `(+12.0, +42.0) m` (`7.0 × 7.0 × 23.77 m`).
   - *Evidence (`S01`–`S05`, `S10`–`S13`, `D01`, `D02`):* Remove both fictional interior boxes! Build the **three real perimeter circulation towers** on their exact GIS `FID 254` vertex projections:
     - **`T2` — Northwest Elevator & Stair Core (`v01`–`v07`, `X = -16.87..-6.91 m, Y = +57.34..+60.41 m`):** PGW's tallest mass! Twin-panel warm-buff precast elevator machine penthouse rising to **`+27.83 m` (`91.3 ft`)** (`X ≈ -16.5..-11.9 m`), **two vertical `2`-pane smoked-bronze curtainwall slots** (`7` lit stair/lobby landings) on the North face, a **`35°` raked/chamfered precast eastern shoulder** (`+21.8 -> +23.6 m`), a narrow vertical glazed slot on the West return (`v02`–`v03`), and the official **`PGW1` ADA pedestrian lobby entrance** at `(-15.46, +60.39) m` (`S02`, `S03`, `S13`).
     - **`T1` — Mid-West Glazed Elevator/Stair Tower (`v00`–`v17`–`v16`–`v15`, `X = -19.37..-16.30 m, Y = -2.58..+2.86 m`):** Projects `3.03 m` onto S. Grant St in `Bay W07` and rises to **`+23.78 m` (`78.02 ft` = exact GIS `R = 78`!)** (`S01`, `S03`–`S05`, `S13`). Features flanking `~1.4 m` stepped warm-buff precast cheek piers (`~+23.0 m`), a central `~2.6 m` smoked-bronze West curtainwall shaft (`7` lit landings + ground glazed lobby door), and full-height narrow smoked-bronze **North & South glass return slots**.
     - **`T3` — Southwest Glazed Stair Tower (`v10`–`v14`, `X = -15.25..-9.86 m, Y = -60.41..-57.77 m`):** Projects `2.63 m` toward W. Wood St and rises to **`+22.34 m` (`73.3 ft`)** (`S01`, `S10`, `S13`). Features a **corner-wrapping smoked-bronze curtainwall** (`2` West panes × `2` South panes × `7` tiers + ground pedestrian door), a `~1.6 m` central precast pier (`+22.34 m`), a recessed **`1`-pane full-height East glass slot** on the South face, and a stepped `~+21.9 m` eastern precast flank pier.

2. **D-02: Flat Horizontal Pancake Decks (`0..24.09 m`) vs. Antisymmetric `3.3%` Split-Sloped Double-Helix Decks & `G06`/`G09` 1-Story Parapet Steps.**
   - *Baseline:* Models `8` completely flat horizontal slabs (`z = 0, 3.048, ..., 21.336 m`) plus a flat `+24.09 m` floating rail (`3.7 m` too tall at N/S corners!).
   - *Evidence (`S01`–`S05`, `S10`–`S13` 37,770-pt 3DEP LiDAR):* PGW is a **point-symmetric (`180°` rotational) continuous sloped-floor split-ramp garage** on an exact **`3.048 m` (`10'-0"`)** vertical story module (`parapet height above deck = 1.08 m [42.5 in]`):
     - **Flat North (`Y = +45..+57.5 m`) & South (`Y = -57.7..-45 m`) Turnarounds:** Top `Deck 8` horizontal at **`+19.20 m`**, perimeter parapet top horizontal at **`+20.35 m`** (`-3.74 m` lower than baseline!).
     - **Central High Crown (`Y = -4..+4 m`):** Both West & East bays meet level at **`+20.70 m`** (`parapet +21.80 m` = half-story `+1.50 m [5'-0"]` crown above N/S ends).
     - **West Facade (`S. Grant St`) Ramp Step at Column `G06` (`Y = +10.97 m`):** `Bays W01–W05` (`+57.3 -> +11.0 m`) slope **downward `-3.3%`** (`parapet +20.28 -> +19.05 m`, **5 upper spandrel bands**), then **STEP UP `+2.75 m` (`1` full spandrel band!) right at `G06`** (backed by a visible `+22.1 m` concrete ramp bulkhead in `S02`/`S03`) into **6-spandrel `Bays W06–W13`**, which peak at `+21.76 m` (`W06`–`W08`) and slope **downward `-3.3%`** southward to `+20.35 m` at `v14`!
     - **East Facade (`Lot 15`) Antisymmetric Ramp Step at Column `G09` (`Y = -10.97 m`):** Exact `180°` mirror (`S11`, `S12`, `S13`)! **6-spandrel `Bays E01–E08`** (`+57.6 -> -11.0 m`) slope up from `+20.39 m` to `+21.85 m` (`Y = 0`) and slightly down to `+21.55 m` at `G09`, then **STEP DOWN `-2.80 m` (`1` full band) right at `G09`** into **5-spandrel `Bays E09–E13`**, which slope **upward `+3.3%`** southward to `+20.35 m` at `v09`!

---

### Priority 2 — Facade Proportions, Column Rhythm, & Vehicular Portals (*Windows and openings* — `3.0` pts)

3. **D-03: Thin `0.44 m` Wireframe Sticks vs. Bold `1.35 m`-Tall Architectural Precast Spandrel Panels Recessed Behind Proud Pilasters.**
   - *Baseline (`preview_exterior_dusk.png`):* Uses `0.44 m`-thin horizontal beams with thin floating metal bars above them, leaving `~2.6 m` gaping holes that look like raw scaffolding.
   - *Evidence (`S01`–`S05`, `S07`):* Each precast concrete spandrel panel is **`~1.35 m` (`4'-5"`) tall** (`~44%` solid band vs. `~1.70 m` [`5'-7"`] open ventilation slot, NO exterior metal bar above the concrete spandrel!), with beveled top/bottom arrises and smooth outer faces **recessed `~0.18 m` behind the proud `~0.65 m`-wide × `~0.55 m`-deep exterior precast columns** (whose tops project `~0.18–0.22 m` proud above the roof parapet coping in `S01`–`S04`)!

4. **D-04: Wrong Column Counts (`16` Long × `5` Short) & Axis-Aligned Drift vs. Exact `13`-Bay Longitudinal (`G01`–`G14`) & `2`-Bay Clear-Span Transverse Grid.**
   - *Baseline:* Places `16` columns at arbitrary `7.6 m` intervals on East/West and `5` columns across North/South, ignoring the `179.45°` wall azimuth.
   - *Evidence (`S01`, `S02`, `S10`–`S12`):*
     - **West & East Elevations (`115.02 m`):** Exactly **`14` column lines (`G01`–`G14`) = `13` bays** on the symmetric imperial module **`24' (7.315 m) + 4×32' (9.754 m) + 3×24' (7.315 m) + 4×32' (9.754 m) + 24' (7.315 m) = 376'-0"`**!
     - **South & North End Elevations (`~34.9 m`):** Strictly **2 clear-span (`~17.4 m = 57'-0"`) double-tee bays** with **ONLY ONE proud intermediate exterior column** at the central spine (`X = +1.75 m` on South, `X = +0.78 m` on North)! Each `~17.4 m` clear span carries two flush `~8.7 m` precast spandrel panels separated by a narrow `0.04 m` vertical caulk/expansion joint (`S01`, `S10`).

5. **D-05: Wrong Vehicular Portals, Missing Ground Retaining Walls, & Giant Floating Font Text.**
   - *Baseline:* Fictional portal at `(west_x, -38.0)` and giant `0.70 m` floating `WOOD STREET GARAGE` text at `(2.1, -58.48, 4.04)`.
   - *Evidence (`S01`–`S04`, `S09`, `S10`, `D03`, `D04`):* Remove the fictional `-38 m` portal and giant floating letters; model the **four verified vehicular portals** and ground walls:
     1. **South (`W. Wood St`) Inbound `ENTER` Portal (`X = -9.89..-4.8 m`, `OSM 6660736080`):** Single-lane inbound opening immediately east of SW Tower `T3`, with `7'-2" CLEARANCE` hanging bar, gate arm, and directional header sign.
     2. **South (`W. Wood St`) 2-Lane Outbound `EXIT` Portal & Kiosk (`X = +6.8..+14.8 m`, `OSM 6660736077`):** Two-lane exit opening in the East South bay divided by a concrete gate island, plus the **freestanding white rectangular exit booth** (`~2.2 × 1.8 × 2.5 m`) on the apron at `(+16.5, -60.0) m` (`S10`).
     3. **West (`S. Grant St`) Bay `W01` (`Y = +57.34..+50.03 m`) 2-Lane Portal:** Full-bay ground opening immediately south of NW Core `T2` (`Deck 2` level at northern grade), with two yellow steel pipe bollards, white curved steel pipe guardrails, and hanging clearance bar (`S02`, `S03`, `S10`).
     4. **West (`S. Grant St`) Bay `W08` (`Y = -3.66..-10.97 m`) Lower-Level Ramp Portal:** Vehicular entry opening immediately south of Mid-West Tower `T1` with yellow steel bollards (`S04`, `S05`, `S10`).
     5. **Solid SW Precast Retaining Wall (`Bays W11–W13`, `Y = -30.48..-57.78 m`):** Ground tier (`z = 0..+3.4 m`) is a **solid flush precast concrete wall** (`S01`), opening into a dark ground-level ventilation slot across `Bays W09–W10`!

---

### Priority 3 — Open-Air Roof Deck, Through-Slot Interior Structure, & Materials (*Materials and colour* — `1.5` pts; *Consistency* — `1.0` pt)

6. **D-06: Pitch-Black Asphalt Roof & Fictional `5×4` Point-Light Cubes vs. Bare Light-Grey Concrete Deck, Ramp Guardwalls, Bollards, `~65°` Striping, & `8` Central Light Poles.**
   - *Baseline (`preview_top_down.png`):* Covers `Deck 2`–`8` in black asphalt (`0.105, 0.115, 0.12`), sparse yellow dashes, and `20` tiny floating metal cubes.
   - *Evidence (`S06`–`S08`, `S10`, `S13`):* **Every deck including `Deck 8` is bare weathered light-grey concrete** (`NO black asphalt!`). On `Deck 8`, model the **`~1.08 m` central concrete ramp divider shear wall** (`X ≈ +1.26 m`, `Y = -45..-4 m` & `+4..+45 m`) + **L-shaped 1-story ramp pit return guardwalls** (`at Y = +11 m West & Y = -11 m East`) with pale concrete cap blocks (`S06`, `S07`), **paired white vertical steel pipe bollards** at central stall heads, black longitudinal expansion joint, **4 rows of crisp white `~65°` angled stall stripes** (`~114` roof stalls + N/S U-turn arcs), and **8 tapered dark-bronze twin-head light poles** (`reaching +24.1..+26.5 m`) along the central spine at `Y ≈ -50, -40, -30, -10, +10, +30, +40, +50 m`!

7. **D-07: Cluttered Interior Column Grid & Floating Diagonal Plates Visible Through Open Slots vs. Clear-Span Double-Tee Ceilings.**
   - *Baseline:* Places `28` columns inside the parking bays (`x = -12, -4.4, +3.2, +10.8`) and `7` narrow `6 m`-wide floating diagonal ramp rectangles (`visible sticking across open slots in preview_exterior_dusk.png`!).
   - *Evidence (`S08`):* Remove all mid-bay columns and narrow floating ramp plates! Both `~17.4 m` West and East parking bays are **100% clear-span**, supported solely on the exterior column lines and **1 central spine column/inverted-T girder line along `X ≈ +1.26 m`**, with ribbed precast double-tee soffits and subtle warm ceiling luminaires (`~2800K`, non-blown-out) so oblique exterior views into the open slots match `S04`, `S05`, and `S08`.

8. **D-08: Cyan-Teal Stair Glass & Cool Grey Concrete vs. Smoked Dark-Bronze Glazing & Warm Sand-Buff Precast Concrete.**
   - *Baseline:* Bright teal glass (`0.08, 0.29, 0.31`) and uniform mid-grey concrete.
   - *Evidence (`S01`–`S04`):* Calibrate primary precast concrete to **warm sand-buff / limestone-tan architectural precast** (`sRGB ~(198, 188, 170)` in neutral daylight `S01`/`S02`, `Roughness ~0.78`), tower curtainwalls to **dark smoked-bronze tinted reflective glass** (`sRGB ~(52, 44, 38)`, `Transmission ~0.35`, `Roughness ~0.06`) in **dark-bronze anodized aluminum mullions** (`sRGB ~(46, 40, 36)`, `Roughness ~0.35`), with visible interior switchback stairs and subtle warm-amber landing illumination behind the glass.

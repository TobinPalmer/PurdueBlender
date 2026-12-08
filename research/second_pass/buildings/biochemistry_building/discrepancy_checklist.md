# Exterior Discrepancy Checklist — Biochemistry Building (`biochemistry_building`)

**Baseline Asset:** `modular/buildings/biochemistry_building.blend`  
**Baseline SHA-256:** `dec85d7132a459aec02d2db49a322d6f18df16a1498248f0b38266901ae4098f` (12,259,966 bytes; 2,049 objects: 2,048 meshes + 1 `FONT` object)  
**Baseline Builder:** `modular/buildings/build_biochemistry_building.py`  
**Known Baseline Renders Inspected:** `audit/biochemistry_building/biochemistry_building_preview.png` (SW elevated overview) and `audit/biochemistry_building/biochemistry_building_south_portico_preview.png` (South portico elevation)  
**Mode:** `exterior_only` (target ≥ 9.5 / 10.0 on official exterior rubric, all 7 gates passing)

---

## 1. Critical Gate Failures in Current Baseline Asset (Must Fix First)

| Gate | Baseline Status | Concrete Defect in `dec85d71...` | Required Fix for Second Pass |
|---|---|---|---|
| **`collection` (`AssetRoot` at identity)** | **FAIL** | `Asset_biochemistry_building` has **no `AssetRoot` empty object**; all 2,049 objects sit unparented at top level (`build_biochemistry_building.py` lines 81–92). | Create `AssetRoot` (`EMPTY` at `(0,0,0)`, identity rotation/scale) inside `Asset_biochemistry_building` and parent every exported object to `AssetRoot` (`sp_kit.py` `Asset` helper does this automatically). |
| **`portability` (no linked libraries or external images)** | **FAIL** | `buildings.json` `prepared_scan` flags two external references inside `biochemistry_building.blend`: (1) linked library `essentials_brushes-gp_draw.blend`, and (2) external image `C:\Users\gotse\...\biochemistry_building_preview.png`. | Purge all orphan/linked `.blend` libraries and external `bpy.data.images` datablocks; verify `fresh_open_check.py` reports `0` linked libraries and `0` external images. |
| **`no_unresolved_material_discrepancy`** | **FAIL** | Baseline extrudes all 34 GIS vertices into a single uniform `17.624 m` flat-topped 5-story brick box, omitting the pitched clay-tile hipped roof, 17 copper dormers, `+24.66 m` two-stage cupola, 1-story annexes (`+4.39 m`, `+5.50 m`), `+18.39 m` 1981 penthouse, `+15.35 m` West stair tower, and `BIOCHEMISTRY` East entrance. | Rebuild multi-wing massing, roofs, entrances, cupola, dormers, and per-face fenestration from the exact GIS 34-vertex footprint (`0.000002 m` match preserved) to this dossier's specifications. |

---

## 2. Prioritized Architectural & Visual Discrepancies (Ranked by Rubric Impact)

### Priority 1 — Overall Massing, Story Count, Wing Heights, and Roof Form (Rubric: *Proportions, massing and roof* — 2.0 pts)

1. **D-01: Wrong Story Count on All Wings (5 Uniform Stories Modeled vs. 3 Above-Grade Stories + Raised Basement + Attic/Penthouse).**
   - *Baseline:* `build_biochemistry_building.py` misinterpreted GIS `NUM_LEVELS=5` as five full above-grade brick stories (`floor_datums = [0, 3.68, 7.36, 11.05, 14.73] m`, flat parapet at `17.90 m`).
   - *Evidence (`D02` BEP, `S01`, `S07` LiDAR, `S08`–`S14`):* Both the 1938/1952 Main Building and the 1981 Annex have **3 above-grade brick stories** (Floors 1, 2, 3) over a **Basement** (`NUM_LEVELS=5` counts Basement + F1 + F2 + F3 + Attic). Main building brick eave sits at **`+12.60 to +12.85 m`** above East sidewalk `Z0` (not `17.9 m`!).
2. **D-02: Missing Deck-on-Hip Clay-Tile Roof on 1938/1952 L-Wing (Wing A & Wing B).**
   - *Baseline:* Modeled as a completely flat gray membrane roof across the entire footprint.
   - *Evidence (`S03`–`S15`):* Wing A (`X=[4.4, 23.5], Y=[-23.3, 36.9]`) and Wing B (`X=[-12.7, 21.5], Y=[-26.3, -6.0]`) carry a **steep hipped terra-cotta red clay-tile perimeter roof** (`~25°–30°` pitch, rising from overhanging eave at `~+12.75 m` across a `~4.8–5.3 m` horizontal run to a **flat dark-gray membrane upper deck at `+15.54 m`**). Note that at `E05` (`0.77 m`) and `E07` (`0.85 m`) the East central pavilion roof steps out slightly with hipped returns (`S03`, `S05`, `S08`–`S11`).
3. **D-03: Missing Two-Stage Brick-and-Copper Cupola / Exhaust Bell-Tower (`+24.66 m`).**
   - *Baseline:* Completely absent (only 3 tiny `1.25 m` schematic cubes on a flat roof).
   - *Evidence (`S03`–`S11`, `S15`):* Centered on the ridge axis of `E06` at local **`(X = +14.23 m, Y = +6.57 m)`**, rising from the `+15.54 m` deck:
     - **Stage 1 (Brick Drum):** `~4.6 m × 4.6 m` square red-brown brick tower (`+15.54 m` to **`+20.32 m`**) with limestone cap cornice, **1 large round-arched white/stone-trimmed multi-pane window on each of the 4 faces**, plus a secondary stepped brick exhaust chimney block (`~2.0 m` E-W projection) attached to its west face (`X ≈ [9.9, 11.9] m`, visible in `S05`, `S07`, `S11`).
     - **Stage 2 (Verdigris Copper Lantern & Spire):** `~2.73 m × 2.73 m` stepped-in dark-bronze/patinated-green-copper lantern (`+20.32 m` to **`+24.00 m`**) with rectangular exhaust louvers on all 4 sides, pyramidal/hipped bright verdigris green copper roof, and central vertical spire/lightning finial reaching **`+24.66 m`**.
4. **D-04: Missing 17 Barrel-Vaulted Patinated-Copper Attic Dormers.**
   - *Baseline:* Zero dormers modeled.
   - *Evidence (`S01`, `S03`–`S06`, `S08`–`S15`):* Exactly **17 round-headed barrel-vaulted copper dormers** pierce the clay-tile slopes of the 1938/1952 L-wing:
     - **East central pavilion (`E06`):** **3 dormers** aligned over the 3 central limestone bays (`Y ≈ +3.4, +6.6, +9.8 m`).
     - **South facade (`Wing B`):** **5 dormers** evenly spaced across the main South hipped slope (`X ≈ -7.5, -1.6, +4.4, +10.4, +16.3 m`).
     - **Courtyard West slope (`E30`):** **7 dormers** evenly spaced along the inner West slope (`Y ≈ +0.5` to `+31.5 m` at `~5.1 m` intervals).
     - **Courtyard North slope (`E27`):** **2 dormers** on the North courtyard slope of Wing B (`X ≈ -9.0, -4.8 m`).
     - **North end slope (`E03`) & West hip end of Wing B:** **0 dormers**.
5. **D-05: Wrong Heights on NW 1-Story Annex (`Wing D`), Inner-Corner 1-Story Block (`Wing C`), Hyphen (`Wing E`), and 1981 Annex (`Wing F`).**
   - *Baseline:* Extruded every single sub-wing uniformly to `17.624 m`!
   - *Evidence (`S03`–`S07`, `D02`, `S15`, `S17`):*
     - **Wing D (`NW Annex`, `E00–E01–E31–E33`):** **1-story flat white membrane roof at `+4.39 m`** (parapet `+5.06 m`), NOT `17.6 m` (`-13.2 m` error!).
     - **Wing C (`Inner L-Corner`, `E28–E29`):** **1-story flat dark/white membrane roof at `+5.50 m`**, NOT `17.6 m` (`-12.1 m` error!).
     - **Wing E (`Recessed Hyphen`, `E14–E16` & `E24–E26`):** **3-story flat gray membrane roof at `+11.93 m`** (recessed below both adjacent wings).
     - **Wing F (`1981 SW Annex`, `E17–E18–E22–E24`):** **3-story flat white membrane roof at `+12.54 m`** (parapet `~+13.0 m`), topped by a **`14.9 m × 11.2 m` dark ribbed-metal mechanical penthouse (`X=[-31.1, -16.2], Y=[-15.4, -4.2]`) at `+18.39 m`** (with 4 north exhaust flues), and a **projecting West Stairwell Tower (`E19–E21`, `4.90 m × 3.47 m`) rising to `+15.35 m`**.

---

### Priority 2 — Signature Entrances, Limestone Reliefs, and Inscriptions (Rubric: *Signature architecture* — 2.5 pts)

6. **D-06: Completely Missing Principal East Entrance (`175 S University St`, `E06`).**
   - *Baseline:* Treats `E06` as an undifferentiated plain brick wall with 8 generic windows per floor and **no East entrance at all**!
   - *Evidence (`S01`, `S05`, `S08`–`S11`):* `E06` (`175 S University St`) is the **official address and main street-front monumental entrance**! Its central 3 bays are framed by **4 two-story engaged Indiana limestone pilasters** with Art Deco carved capitals supporting a stepped limestone entablature below Floor 3, **carved `BIOCHEMISTRY` lintel + scroll crest** over a recessed dark-bronze glass entrance door + tall transom, **2 carved laboratory-glassware spandrel panels** between F1 & F2 in the outer bays, **4 vertical carved stone relief panels** on F3, and **wide limestone approach stairs flanked by 2 freestanding fluted Art Deco limestone globe-lantern pedestals**!
7. **D-07: Wrong Geometry & Placement of the Historic South Portico (`E10–E11–E12`).**
   - *Baseline (`biochemistry_building_south_portico_preview.png`):* Modeled as a tiny 1-story (`4.9 m` tall) two-post porch pasted onto the center of `E11` with 2 random windows per floor above it and 4 continuous horizontal stone bands wrapping the whole building.
   - *Evidence (`S02`, `S11`–`S14`):* `E11` (`10.05 m` wide, projecting `3.37 m` south via 1-bay returns `E10` & `E12`) is a **full-width 3-bay, 2-story monumental Indiana limestone colossal pilaster portico**!
     - **4 colossal limestone pilasters** span Floors 1 & 2 across the full `10.05 m` face.
     - **`AGRICULTURAL CHEMISTRY` flanked by 2 circular rosette medallions** is carved across the **full-width entablature frieze below Floor 3** (`z ≈ +8.8–9.5 m`), NOT on a low 1-story lintel!
     - Above the ground-floor central dark-bronze door + transom is a molded limestone surround with the **triple-fluted keystone (`|||`)**, dentiled cornice, and scroll crest, flanked on the inner two pilasters by **two hanging black hexagonal wall lanterns** (`S02`, `S12`) and wide limestone steps with 3 black pipe handrails.
8. **D-08: Invented Continuous Story Belts vs. Actual Single F2/F3 Entablature Belt + Tall Limestone Plinth.**
   - *Baseline:* Wraps 4 identical thin stone bands under every floor (`F01`–`F04`) around all 34 edges (including the 1981 Annex!).
   - *Evidence (`S01`, `S08`–`S14`, `S17`):*
     - **1938/1952 Wings (A & B):** Have a **tall buff Indiana limestone raised-basement plinth** (`z = 0.0` to `~+1.35 m` on East/South, pierced by rectangular basement windows), continuous brick piers spanning Floors 1 & 2 **without** a stone belt between F1 and F2 (individual projecting limestone window sills only!), a **continuous double-banded limestone belt course / architrave ONLY between Floor 2 and Floor 3 (`z ≈ +8.8–9.2 m`)**, and a **dark-bronze/copper overhanging eave cornice (`z ≈ +12.6–12.85 m`)**.
     - **1981 Annex (Wing F):** Has **NO horizontal limestone story belts**; instead it uses **full-height vertical red-brick pilaster strips** over a **chamfered/battered brick base plinth** (`S17`).
9. **D-09: Missing Secondary Doors (East `E08` Bay 3 Door, East `E04` Basement Entry, South Hyphen ADA `BCHM7`, West Stair Tower Entry).**
   - *Baseline:* Only models 1 door on the entire 297 m perimeter.
   - *Evidence:* Must include (a) **East `E08` Bay 3** limestone-surrounded ground-floor pedestrian entrance + lanterns (`S08`–`S10`), (b) **East `E04` Bay 4** basement plinth doorway (`S08`–`S09`), (c) **South Hyphen `E15`** grade-level ADA entrance (`Door BCHM7` at `(-14.41, -22.85)` m, `D01`, `S03`), and (d) **West Stairwell Tower `E19`** base entrance + full-height vertical stair glazing slot (`D04`, `S17`).

---

### Priority 3 — Window Placement, Counts, Reveals, Frames, and Through-Glazing Integrity (Rubric: *Windows and openings* — 3.0 pts)

10. **D-10: Outward-Pasted Solid Window Cubes Without Wall Cutouts or Recessed Reveals.**
    - *Baseline:* `add_wall_window` places opaque blue cubes *outside* (`+outward * 0.09 m`) an uncut solid brick polygon, surrounded by chunky pale stone picture-frame boxes (`+outward * 0.16 m`).
    - *Evidence (`S01`, `S02`):* Windows on the 1938/1952 wings are **recessed `~0.12–0.18 m` into crisp brick jamb/head reveals** with **NO stone jambs or stone heads** (brick soldier/flat-arch lintels above, **projecting buff limestone lug/slip sills ONLY at the bottom**!), fitted with **dark-bronze anodized aluminum frames** (`3-horizontal-pane lab sash` on F1/F2; shorter `1- or 2-pane sash` on F3) and **faintly transmissive/reflective glass backed by interior floor slabs and pale horizontal venetian blinds** so no voids, black boxes, or slab-cuts appear (`AGENT_BRIEF.md` section 1.6).
11. **D-11: Wrong Bay Counts Across Principal Elevations.**
    - *Baseline:* Uses an arbitrary formula `int((length - 2.0) // 3.3)` yielding `4 + 7 + 4 = 15` bays on East (instead of **19**) and `3 + 2 + 3 = 8` bays on South (instead of **11** + 2 side-return bays)!
    - *Evidence (`S08`–`S14`):*
      - **East Elevation (`E08 + E06 + E04`):** Strictly **`5 + 9 + 5 = 19 bays`** (`~3.14 m` module).
      - **South 1938 Elevation (`E13 + E11 + E09`):** Strictly **`4 + 3 + 4 = 11 front bays`**, PLUS **`1 bay` on each portico side return (`E10` & `E12`)**.

---

### Priority 4 — Material & Color Fidelity (Rubric: *Materials and colour* — 1.5 pts)

12. **D-12: Washed-Out Salmon/Terracotta Noise Shader & Blue Opaque Doors/Windows.**
    - *Baseline:* Uniform salmon-pink noise surface, bright blue-teal opaque entrance doors and window panes, gray roof membrane everywhere.
    - *Evidence (`S01`, `S02`, `S03`, `S05`, `S14`):*
      - **Brickwork:** Rich warm red-brown multi-tone Midwestern collegiate wire-cut brick in running/common bond with pale mortar joints (`S01`, `S02`).
      - **Indiana Limestone:** Warm cream-buff smooth ashlar limestone (`S01`, `S02`) with carved low-relief spandrel and frieze panels.
      - **Window/Door Metalwork:** Deep dark-bronze / espresso anodized aluminum (`S01`, `S02`), NOT stone-colored frames or teal doors.
      - **Pitched Roof & Dormers/Cupola:** Warm terra-cotta red clay tile on outer slopes; weathered dark gray-black EPDM/modified-bitumen on `+15.54 m` upper deck; oxidized verdigris pale-green patinated sheet copper on all 17 barrel dormers and the cupola lantern roof (`S03`, `S05`, `S14`); bright white TPO membrane on 1981 Annex (`+12.54 m`) and NW Annex (`+4.39 m`); dark charcoal/bronze standing-seam/ribbed metal cladding on the `+18.39 m` 1981 mechanical penthouse (`S05`, `S17`).

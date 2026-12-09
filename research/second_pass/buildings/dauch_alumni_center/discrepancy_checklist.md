# Exterior Discrepancy Checklist — Dauch Alumni Center (`dauch_alumni_center`)

**Baseline Asset:** `modular/buildings/dauch_alumni_center.blend`  
**Baseline SHA-256:** `de1e3735f6b9f206f53cc1affb13c208ae62e96f1322eea6aeed378af9d37d14` (`418,027` bytes; `663` objects: `659` meshes + `4` non-mesh objects including `2` `FONT` objects)  
**First-Pass Scripts Inspected:** `modular/buildings/build_dauch_alumni_center_refinements.py`, `modular/buildings/revise_dauch_alumni_center_r3.py`, `audit/dauch_alumni_center/independent_grade_r3/probe.py`  
**Known Baseline Renders Inspected:** `audit/dauch_alumni_center/dauch_alumni_center_r3_overview.png`, `dauch_alumni_center_r3_roof_profile.png`, `dauch_alumni_center_r3_sign_detail.png`  
**Mode:** `exterior_only` (target ≥ `9.5 / 10.0` on official exterior rubric, all 7 gates passing)

---

## 1. Baseline Gate Status & Structural Warnings (Check First)

| Gate | Baseline Status | Concrete Finding in `de1e3735f6b9...` | Required Action for Modeler |
|---|---|---|---|
| **`collection` (`Asset_dauch_alumni_center` with `AssetRoot` at identity as parent of everything)** | **FAIL / AT RISK** | `build_dauch_alumni_center_refinements.py` (lines 47–60, 79–80) links `DAUC_site_sign_*` (`10` objects including `2` `FONT` curves) directly into `Asset_dauch_alumni_center` **with `parent = None`**, bypassing `AssetRoot`. | Ensure a single `AssetRoot` (`EMPTY` at `(0,0,0)`, identity rotation/scale) exists in `Asset_dauch_alumni_center` and **parent every object** (including preserved interior objects and site/sign meshes) to `AssetRoot`; verify with `fresh_open_check.py`. |
| **`no_footprint_regression` (GIS `FID 71` 109-vertex wall match)** | **PASS (Preserve!)** | Structural shell matches all 109 Purdue GIS `FID 71` vertices within `0.00000146 m` (`centroid = [241.198987, -618.185206] m`). Note: `manifest.json` `local_bounds_m` already matches `r3` (`X=[-30.669, 29.908], Y=[-25.125, 16.931]`), whereas adding the real NE corner sign wall & North entrance portal (`Y ≈ +18.5..+24.5 m`) will expand north/east decorative bounds slightly while keeping the 109-vertex structural wall shell exact. | **Preserve the exact 109-vertex GIS `FID 71` ground-floor wall perimeter and local origin `(0,0)`**, decompose it into its real 1-story / 2-story / 3-story sub-volumes, and record updated decorative bounds in `TODO_handoff.md`. |
| **`portability`** | **PASS** | `0` external images, `0` linked libraries (`29` procedural node materials). | Maintain `100%` procedural materials with `0` external dependencies; convert any `FONT` text objects to clean meshes or keep self-contained default Blender font without external `.ttf` paths. |
| **`no_unresolved_material_discrepancy`** | **FAIL (Severe)** | Current asset is an inverted-orientation schematic extrusion: wrong cardinal side for main entrance & sign (placed on SE instead of N/NE!), wrong uniform 4-story height across 1-/2-/3-story wings, fictional barrel-arched whole-building roof, missing North brick arch portal, missing 3-story Spurgeon Hall glass atrium & cantilevered roof, missing 26-bay North fin curtainwall, missing 14 round-arched F1 windows, and missing South courtyard enclosure. | Rebuild the complete exterior architecture to this dossier while carrying over the `69` existing interior objects cleanly inside the 3-story/2-story envelope. |

---

## 2. Ranked Visual & Architectural Discrepancies Against Real References

### Priority 1 — Building Orientation, Stepped Multi-Wing Massing, Story Count, and Roof Form (*Proportions, massing and roof* — `2.0` pts)

1. **D-01: Inverted Principal Frontage (Entrance, Curtainwall, Flagpoles & Sign Modeled on South-East Instead of North / North-East!).**
   - *Baseline (`dauch_alumni_center_r3_overview.png`):* Places the blue glass entrance box, 3 flagpoles, and freestanding limestone sign at the **Southeast (`+X, -Y`)** corner, leaving the actual **North (`403 W Wood Street`, `+Y`)** and **Northeast (`W Wood St & S Grant St`)** street fronts unseen/generic!
   - *Evidence (`S01`–`S08`, `D01`, `D02`):* The principal architectural frontage faces **North (`W Wood St`, `Y ≈ +15.5 m`)** and **Northeast/East (`S Grant St`, `X ≈ +29.0 m`)**!
     - **North Main Entrance (`DAUC1`, `403 W Wood St`)** + freestanding brick segmental-arch portal + soaring 3-story glass atrium sit at **`X = +8.1..+17.3 m, Y = +14.1..+18.5 m`**.
     - **3 Flagpoles + Diagonal Brick/Limestone Identity Sign Wall** sit at the **Northeast corner (`X = +20..+32 m, Y = +15..+25 m`)** outside the `R = 9.139 m` curved NE drum!
     - The Southeast (`X = +16..+28.5 m, Y = -23.2..-19.3 m`) actually holds a **walled mechanical chiller yard**, while **`DAUC2` (`(+9.21, -13.33) m`)** and the **walled South Courtyard Patio (`X = -20.5..+6.5 m`)** occupy the South side!

2. **D-02: Uniform `14.4 m` Extrusion Across Entire Footprint vs. 5-Tier Stepped Massing (`+4.76 m` / `+4.99 m` / `+9.63 m` / `+13.93 m` / `+14.91 m`).**
   - *Baseline:* Extrudes all `109` GIS vertices uniformly from `z = 0.35 m` to `z = 14.40 m`.
   - *Evidence (`S01`–`S05`, `S07`–`S10` 2018 QL2 LiDAR):* Dauch Alumni Center has **five distinct roof elevations** relative to South Lawn `Z0 = 185.054 m`:
     - **East Curved Wing (`X = +17.3..+29.0 m`) & South-Central Block (`X = +5.4..+17.3 m, Y = -19.5..-12.5 m`):** **2 stories** only! Flat roof membrane at **`+9.63 m`**, bullnose limestone parapet coping at **`+9.85 m`** (`-4.6 m` lower than baseline!).
     - **East Grant Street Projecting 1-Story Arcade (`v022`–`v024`, `0.914 m` step-out):** **1 story** only, capped by limestone coping at **`+4.99 m`** (`-9.4 m` lower than baseline!).
     - **Southwest 1-Story Pavilion (`X = -27.0..-20.3 m, Y = -18.2..-10.9 m`):** **1 story** only (`+4.76 m` flat membrane roof), while ONLY the narrow `3.8 m`-wide westernmost **SW Stairwell Leg (`X = -30.4..-26.6 m`)** rises the full 3 stories (`+14.19 m` roof / `+14.94 m` parapet)!
     - **West 3-Story Main Wing (`X = -30.4..+8.1 m, Y = -11.3..+16.8 m`):** **3 above-grade stories** (over full basement `B = -16 ft`); flat dark-gray roof membrane at **`+13.93 m`**, perimeter bullnose limestone cornice/parapet at **`+14.94 m`**.
     - **Central Spurgeon Hall 3-Story Monitor Spine (`X = +6.5..+17.3 m, Y = -12.5..+15.5 m`):** Rises one full clerestory level above the `+9.63 m` East Wing to a **cantilevered flat roof (`~1.8–2.0 m` overhang on N & E) at `+14.91 m`**, continuous with the `+14.94 m` North cornice!

3. **D-03: Wrong Story Count (`4` Equal Window Rows Modeled vs. `3` Above-Grade Stories on West/Spine & `2` Above-Grade Stories on East).**
   - *Baseline:* Stamps **4 rows of square windows** on every wall (`F01`–`F04`), misinterpreting GIS `NUM_LEVELS=4`.
   - *Evidence (`D01`–`D03`, `S01`–`S05`, `S10`):* GIS `NUM_LEVELS=4` counts **Full Basement (`B = -16 ft`) + Floor 1 (`0 ft`) + Floor 2 (`+15.3 ft = +4.66 m`) + Floor 3 (`+29.3 ft = +8.93 m`)**, totaling `69,154 GSF` on a `19,405 SF` footprint! Above grade, the building is strictly **3 stories** on the West Wing/Atrium and **2 stories** on the East Curved Wing. Also note `shell` bottom cap in baseline starts at `z = +0.35 m` floating/stepped on a grey plinth, whereas `sp_render.py` places ground at `min_z` (`-0.05 m`). Ensure structural walls/plinths meet `z = 0.0 m` cleanly with no below-grade geometry dropping `SP_Ground`.

4. **D-04: Fictional Parabolic Barrel-Arched Roof Membrane (`z = 14.40..15.30 m`) & Fictional Solid Rooftop Screen Box.**
   - *Baseline (`revise_dauch_alumni_center_r3.py`):* Bent the entire roof into an east-west parabolic arch (`+0.90 m` crown) and placed a long solid rectangular mechanical screen box near the NE corner plus 4 tiny `0.2 m` pipes.
   - *Evidence (`S01`, `S07`–`S10`):* **Every roof on Dauch Alumni Center is FLAT** (`dark charcoal/gray EPDM/modified-bitumen membrane` with light-gray concrete ballasted maintenance walk strips)! What the first-pass author mistook for a "curved roofline" in oblique photos is the **horizontal plan curve (`R = 9.139 m`) of the 2-story NE drum cornice**! Furthermore, `S01` and `S07`–`S10` prove there is **NO solid rooftop screen wall** — instead, **4 prominent silver cylindrical upblast exhaust fans on square curbs** (`reaching +15.83 to +16.37 m` along `X ≈ +3.6..+5.1 m, Y ≈ -6.9, -2.6, +2.6, +9.6 m`) plus **1 low rectangular silver RTU (`X ≈ +1.5 m, Y ≈ +2.6 m`)** and **1 small white unit near SW (`X ≈ -28.2 m, Y ≈ -9.0 m`)** sit openly on the `+13.93 m` flat roof!

---

### Priority 2 — Signature Architecture, Arches, Curtainwalls, Signage & Courtyard (*Signature architecture* — `2.5` pts)

5. **D-05: Missing Projecting North Red-Brick Segmental-Arch Entrance Portal (`403 W Wood St`).**
   - *Baseline:* Completely absent.
   - *Evidence (`S01`–`S04`, `S07`–`S10`):* Centered on the North Atrium entry (`X ≈ +8.0..+14.5 m, Y ≈ +17.5..+18.5 m`) stands a **signature freestanding red-brick segmental-arch gateway** (`+7.07 m` high) with **soldier-brick voussoirs**, buff limestone pier bases, impost blocks, and **bullnose limestone cap coping**, sheltering an **inner flat silver/stone canopy (`+3.96 m`)** supported on **round buff limestone columns**, approached by a **Y-shaped concrete stair and west ADA ramp with black pipe handrails**!

6. **D-06: Missing Soaring 3-Story Spurgeon Hall Glass Atrium, Cantilevered White Soffit, & Interior Round Columns.**
   - *Baseline:* Completely absent on North/East; only a small blue box pasted on SE.
   - *Evidence (`S01`–`S05`, `S11`–`S14`):* Model the transparent 3-story **Spurgeon Hall of Spirit** curtainwall (`6 vertical bays × 6 tiers` on North + `1 recessed 2-pane dark-glass hyphen slot`; `19 vertical lights × 2 tiers` on the East clerestory above `+9.63 m`; `~6 lights × 2 tiers` on South clerestory), crowned at **`+14.91 m`** by the **`~1.8–2.0 m` cantilevered roof overhang** (bright white soffit + bullnose buff limestone fascia), with **5 white cylindrical interior columns** and the **2-story arched interior West atrium wall** faintly visible behind clear/pale-green reflective glazing!

7. **D-07: Missing Cantilevered 26-Bay Aluminum-Fin Curtainwall Box & Wall Signage on North West Wing.**
   - *Baseline:* Plain brick wall with sparse tiny square teal windows.
   - *Evidence (`S01`–`S04`, `S14`):* Floors 2 & 3 of the North West Wing (`X ≈ -28.89..-0.89 m`) feature a **projecting pewter/sage-gray aluminum-framed curtainwall box** (`~0.75–0.90 m` projection) divided into **`26` front vertical bays** (`24` bays aligned 2-per-stone beneath the `12` bullnose limestone cornice blocks from `X = -0.89 m` to `-26.73 m`, plus `2` cantilevered NW bays projecting in front of the `R = 0.907 m` rounded NW brick step-back to `X = -28.89 m`) **+ `1` glazed West return bay** (`5` horizontal glass tiers per bay) by **deep projecting vertical aluminum mullion fins**! Immediately east of it (`X ≈ -0.89..+8.11 m`), model the **two-line dark-bronze serif wall inscription** (`DICK & SANDY DAUCH` / `ALUMNI CENTER`) and the **1-bay full-height recessed slot window** interrupted near the top by a **square buff limestone `[ O ]` circle-medallion panel**!

8. **D-08: Wrong Location & Form of the Freestanding `DAUCH ALUMNI CENTER` Identity Sign (`SE Tombstone` vs. `NE Diagonal Brick & Limestone Wall`).**
   - *Baseline (`dauch_alumni_center_r3_sign_detail.png`):* Tiny `2.5 m` white tombstone slab in a brown mulch box with 6 green icospheres at `(13.7, -24.6)` on the South side.
   - *Evidence (`S02`, `S05`–`S09`):* Remove the fictional SE tombstone! Build the actual **`~11 m`-long diagonal (`~45°`) red-brick garden wall** across the **Northeast corner (`X ≈ +22..+30 m, Y ≈ +16..+24 m`)** with stepped red-brick end piers, buff Indiana limestone pier caps and wall coping, and a long recessed buff limestone tablet incised with **`DAUCH ALUMNI CENTER`** over **`PURDUE UNIVERSITY`**, backed by the **3 tall dark-bronze tapered flagpoles**!

9. **D-09: Missing South Enclosed Courtyard Patio, 3 Iron Arbors, Courtyard Canopies, & SE Chiller Screen Wall.**
   - *Baseline:* Has only 2 white sticks and 3 pink/tan cubes in front of the South wall (`dauch_alumni_center_r3_overview.png`).
   - *Evidence (`S07`–`S10`):* Model the **`4×3` buff-concrete & brick-banded South Courtyard Patio** (`X = -20.3..+5.5 m, Y = -20.8..-11.2 m`), enclosed by **8 red-brick/limestone piers**, **black wrought-iron picket fencing**, and **3 semicircular arched black iron arbors** along the south edge; add the **2 symmetrical horizontal sunshade/canopy bars** on the South courtyard facade (`Zone D2`), the **`DAUC2` South entrance doors & walk**, and the **`~3.4 m`-tall red-brick/limestone SE mechanical chiller screen enclosure** (`X = +16.0..+28.5 m, Y = -23.2..-19.3 m`)!

---

### Priority 3 — Per-Face Window Openings, Round Arches, Circle Medallions & Reveals (*Windows and openings* — `3.0` pts)

10. **D-10: Missing 14 Ground-Floor Round-Arched Windows, 7 Curved-Drum 2-Story Slots, 6 `[ O ]` Circle-Transom Windows, & 8 West Elevation Stacks.**
    - *Baseline:* Generic flat-pasted square teal boxes (`4` high) everywhere, including `3×4` square boxes wrapped around the NE curve and `2×4` sparse boxes on South.
    - *Evidence (`S01`–`S05`, `S09`):* Every opening must be cut/recessed (`~0.15–0.22 m` brick reveals) with accurate geometry:
      - **North West Wing F1 (`S02`):** **8 brick-voussoir round-arched windows** under the 26-bay curtainwall box (aligned on a 3-bay = `3.23 m` rhythm: 1 bay east overhang + 7×[2 arch + 1 pier] + 2 arch + 2 NW cantilever bays = 26 bays).
      - **East Grant St F1 & F2 (`S01`, `S02`, `S05`, `S14`):** **6 brick-voussoir round-arched windows** in the `+4.99 m` projecting 1-story arcade (`v023`–`v024`) + **6 set-back rectangular F2 windows** each crowned above the continuous `z ≈ +7.65 m` limestone belt by a **buff limestone transom panel with a circular ring medallion (`[ O ]`)**, plus **1 recessed 2-story glazed hyphen bay (`v024`–`v025`, `1.52 m` wide)** and the **4.40 m-wide SE 2-story projecting brick corner pavilion (`v025`–`v026`)** containing an upper horizontal-louvered intake grille and recessed F1 opening!
      - **Curved NE Drum (`S01`, `S02`, `S05`):** **7 tall 2-story vertical glazed slots** (`2` panes × `4` tiers below a continuous buff limestone transom band + `2`-pane clerestory transom above).
      - **West Elevation (`S09`):** **7 three-story recessed window bays (`W1`–`W7`)** + **1 SW stairwell vertical slot (`W8`)**.

---

### Priority 4 — Material & Color Calibration (*Materials and colour* — `1.5` pts)

11. **D-11: Salmon-Orange Oversized Procedural Brick, Opaque Teal Window Cubes, and Flat Grey Cornices.**
    - *Baseline:* High-contrast salmon/peach oversized brick pattern (`dauch_alumni_center_r3_sign_detail.png`), opaque bright-cyan window plates, thin grey roof cap strips.
    - *Evidence (`S01`–`S05`):*
      - **Brickwork:** Warm medium red-brown wire-cut collegiate brick (`sRGB ~ (138, 76, 62)` to `(156, 88, 70)` in neutral daylight) at true course scale (`~0.068 m` course height × `0.203 m` brick length) with fine buff-gray mortar joints and soldier-brick arch rings.
      - **Indiana Limestone:** Warm cream-buff smooth honed limestone (`sRGB ~ (214, 202, 180)`) with **distinctive rounded bullnose cornice profiles** (`~0.45 m` tall) at `+9.85 m` and `+14.94 m`.
      - **Curtainwall & Window Framing:** Two distinct metal finishes: (a) **champagne / warm silver-beige anodized aluminum** on the East Grant St windows, NE curved drum, and Spurgeon Hall atrium mullions (`S01`, `S03`, `S05`), and (b) **darker pewter / sage-charcoal anodized aluminum** on the projecting 22-bay North West Wing fin curtainwall (`S03`, `S04`).
      - **Glazing:** Reflective, faintly transmissive architectural glass (`pale blue-green low-E tint` on the 22-bay North curtainwall; `clearer pale-green low-iron glass` on Spurgeon Hall atrium so interior white columns and arched wall read naturally).

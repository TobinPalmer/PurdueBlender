# Discrepancy Checklist — Bill and Sally Hanley Hall (`massing_hanley_hall_c8a4551`)

Comparison target:
- **Existing Asset:** `modular/buildings/massing_hanley_hall_c8a4551.blend` (`Git LFS sha256: 625665d6bd4b17b12ce43ef6ba200221ad45e35025160317c2fc4a892b76d7bf`, Blender `5.2`, `1` joined mesh `"Hanley Hall"`, `3,138` verts, `2,320` faces, `interior_status: "none"`).
- **Existing Builder & Renders:** `modular/buildings/build_massing_hanley_hall_c8a4551.py`; `audit/massing_hanley_hall_c8a4551/renders/hanley_hall_facade.png` (NE view) and `hanley_entry_review.png` (N playground view); legacy grader `r3/result.json` (`8.1/10`).

---

## Priority P0 — Catastrophic Massing, Roof & Scene-Hierarchy Defects (Must Fix First)

1. **`DISC-01` — 1-Story North Playground Classroom Wing (`V3`) Falsely Extruded to 3 Stories (`+9.80 m` Height Error):**
   - **Current Asset:** `build_massing_hanley_hall_c8a4551.py` sets `MAIN_ROOF_Z = 14.80 m` across the entire OSM footprint (`MAIN_FOOTPRINT_2D`), turning the `1-story` North MCDLS Classroom Wing (`X = -796.27..-765.53 m, Y = -296.72..-284.57 m`) into a massive 3-story brick cliff in `hanley_hall_facade.png`!
   - **Real Building (`SP-SRC-03, 04, 11, 12`):** `V3` is **1 story tall** (`flat black EPDM roof deck Z = 4.79 m`, smooth champagne-silver composite metal parapet fascia `Z = 4.10..5.00 m`), stepping back `9.1–12.8 m` southwards to the angled 3-story Main Spine (`V1a`) at `v_sp = 18.09 m`.

2. **`DISC-02` — Flat Box Parapet Roof (`14.80 m` + Fake `16.08 m` Penthouse) Instead of `5:12` Standing-Seam Hipped Roofs + `15.20 m` Recessed Mechanical Well:**
   - **Current Asset:** Flat gray gravel roof at `Z = 14.80 m` with a fabricated box penthouse (`10.2 m × 5.2 m` up to `Z = 16.08 m`), zero roof overhang, and zero standing-seam slopes.
   - **Real Building (`SP-SRC-01, 03, 08..12`):** All 3-story volumes (`V1a, V1b, V2`) carry **deeply overhanging (`1.30–1.85 m`) `5:12` (`22.2–22.8°`) dark-bronze standing-seam metal hipped roofs** (`outer drip Z = 12.80 m`, `soffit Z = 13.45 m`, `ridge ring Z = 15.55–15.58 m`) framing a **recessed central flat EPDM mechanical roof well (`V1c`, `Z = 15.20 m`)** containing two low white RTU curbs (`Z = 15.55–15.70 m`).

3. **`DISC-03` — Missing `AssetRoot` Hierarchy & Single Monolithic Joined Mesh:**
   - **Current Asset:** Only a single joined mesh `"Hanley Hall"` inside `Asset_massing_hanley_hall_c8a4551` with **no `AssetRoot` empty** (flagged in `r3/result.json`), preventing clean multi-part inspection.
   - **Required Fix:** Create empty `AssetRoot` at `(0.0, 0.0, 0.0)` inside `Asset_massing_hanley_hall_c8a4551` and parent cleanly named architectural sub-objects (`Walls_Brick_3F`, `Wing_1F_Classroom`, `Roof_StandingSeam_3F`, `Roof_Well_And_1F_EPDM`, `Clerestory_3F_And_Columns`, `Canopies_East_West_North`, `Skybridge_Fowler_Collar`, `Windows_And_Mullions`, `Stairs_West_Entry`) in direct campus world coordinates with **`Z_min == 0.000 m`**.

---

## Priority P1 — Major Facade, Canopy, Entry & Skybridge Omissions

4. **`DISC-04` — Entire South & East Primary Architecture Missing or Uniformly Stamped:**
   - **Current Asset:** Uniform generic `1.70 m` punched rectangles stamped blindly across flat brick walls; misses the `15.0°` (`13.86°` vs `-1.14°`) curtainwall hinge articulation, misses the **SE 3-bay 2-story flush cream metal-spandrel curtainwall (`S42`)**, and misses the **Angled South Spine's `4 × 3-bay` (`7.920 m` group / `1.219 m` wide brick pier / `0.610 m` limestone-accented slender pier) hierarchy**.
   - **Required Fix:** Build exact VOA CAD bay schedule (`README.md` §5.1–5.2).

5. **`DISC-05` — Missing Recessed 3rd-Floor Clerestory Ribbon, Cylindrical Steel Columns & Deep White Soffit:**
   - **Current Asset:** 3rd floor is flush red brick with generic punched windows up to a flat parapet coping (`hanley_hall_facade.png`).
   - **Real Building (`SP-SRC-01b, 01c, 03`):** Above the continuous `Z = 9.65 m` cream limestone belt course, the entire 3rd floor (`Z = 9.65..13.45 m`) is **recessed `-0.55 m`** as a continuous silver-framed clerestory ribbon (glazed on S, N, and SE; flush cream insulated metal blind panels over the East elevator/stair core `S21–S33`) fronted by **free-standing cylindrical painted steel columns (`Ø 0.26 m`)** under a `1.30–1.85 m` overhanging white paneled soffit!

6. **`DISC-06` — Missing East Courtyard Cantilevered Canopy (`V4`), Blind Core Brick Bays (`S20–S33`), and 2F Fowler Skybridge Collar (`V6`):**
   - **Current Asset:** Extrudes East Canopy footprint (`O17–19`) as a **3-story solid brick wall** (`!`), completely omits the 2nd-floor Fowler Skybridge, and punches fake windows into the East core wall.
   - **Required Fix (`SP-SRC-01c, 02`):** Separate `V4` as a cantilevered `Z = 4.05..5.00 m` champagne-silver composite metal canopy (`3.25 m` projection to `X = -752.80 m`) over `"Hanley Hall"` double doors (`S37`) + 2 storefront bays (`S35`); model `S23, S27, S31` as `-0.076 m` **recessed blind brick panels with limestone bands**; and model `V6` (`Z = 4.85..9.31 m`, `Y = -293.59..-290.07 m`, `X = -755.82..-752.80 m`) as the medium-gray composite-metal 2F skybridge collar with South 2-pane window.

7. **`DISC-07` — Misplaced/Misscaled North Playground Alcove & Missing West Turnaround Canopy, Louvers & Stairs:**
   - **Current Asset:** Places a fake `3-story` archway/canopy on the North 3F cliff (`hanley_entry_review.png`) and extrudes the West Turnaround canopy (`O08–11`) into the 3-story brick mass!
   - **Required Fix (`SP-SRC-03, 04, 05`):**
     - On **North `V3` (`Z <= 5.00 m`):** Build the `14.47 m` 7-bay classroom storefront (`S06`), the `5.56 m × 2.13 m` recessed metal-clad Playground Entry Alcove (`S03–S05`) with `1.15 m` overhanging `Z = 5.00 m` canopy, and the North-projecting 3-story East Wing (`V2`, projecting `4.81 m` N with `3` 2-pane bays per floor).
     - On **West `V5` & `S01`:** Separate the cantilevered champagne-silver West Canopy (`Z = 4.05..4.95 m`) over the recessed `"Hanley Hall"` double doors (`S89`) + sidelight (`S93`), add the `Z >= 0.000 m` concrete stair flight with limestone-coped brick cheek walls & black steel railing, and add the paired terracotta mechanical louver + punched window on `S01`.

---

## Priority P2 — Material & Trim Refinements

8. **`DISC-08` — Procedural Noise Shaders & Missing Indiana Limestone Pier Blocks:**
   - **Current Asset:** Uses unbaked procedural noise nodes on brick/limestone and omits the signature buff limestone accent blocks inlaid into every `0.610 m (2'-0")` slender brick pier (`Z = 1.35..1.82 m` and `6.75..7.22 m`).
   - **Required Fix:** Use baked/image PBR running-bond variegated red/flashed brick (`#9E4B37` / `#52342C` / `#C9BEA9` mortar), distinct champagne (`#CFCBC2`) vs cool medium-gray skybridge (`#8E9398`) vs off-white spandrel (`#E6E3DA`) metal materials, dark-bronze ribbed standing-seam metal roof (`#4B4039`), and explicit limestone pier accent blocks, water table, sills, lintels, and `Z = 9.65 m` belt course.

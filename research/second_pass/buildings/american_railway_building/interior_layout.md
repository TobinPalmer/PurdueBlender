# American Railway Building (`american_railway_building`) — Interior Layout & Evidence Brief

**Queue rank:** 22 · **Stable ID:** `american_railway_building` (`RAIL`, 500 3rd Street) · **Compiled:** 2026-12-09  
**Source index:** [reference_index.json](../../../../audit/american_railway_building/second_pass/reference_index.json) (`S01`–`S25`) · **Scale diagram:** [diagram_asbuilt_2017_interior_floorplans.jpg](../../../../audit/american_railway_building/second_pass/sources/diagram_asbuilt_2017_interior_floorplans.jpg) (`S24`)

Every claim carries an explicit provenance tag:
- **`[E]`** — Direct documentary or photographic evidence (cited by `S01`–`S25`).
- **`[M]`** — Measured from metric-registered plans (`76.7 px/m`), 2018 LiDAR (`S07`), or 4K/interior brick course counts (`0.0715 m/course`).
- **`[Est]`** — Bounded architectural estimate where an enclosed room's internal partition split or furniture count is unphotographed; consistent with exterior openings, plumbing/BDF cores, and 2015/2017 program records.

---

## 1. Coordinate Frame & Orientation Conventions

Plan coordinates use the verified GIS `FID 107` primary brick shell (`L = 15.8547 m` long axis SW→NE rotated `+39.3718°` CCW from `+X` East; `W = 8.2821 m` width SE→NW; brick wall thickness `T ≈ 0.40 m`; asset-local centroid `ORG = (-0.4781, -0.6579) m`, `z = 0.00 m` at exterior grade `189.668 m` NAVD88) `[M: S07, S08]`:

- **`x_sw` (`0.00 .. 15.855 m`):** Distance along the long axis from the outer **SW** entrance wall (`D -> C`, `x_sw = 0`) to the outer **NE** wall (`A -> B`, `x_sw = 15.855`; builder frame `x_bldg = x_sw - 7.9273`). Interior brick faces sit at `x_sw ≈ 0.40 m` and `15.455 m` (clear interior length `~15.05 m`).
- **`v_se` (`0.00 .. 8.282 m`):** Distance across the building from the outer **SE** storefront wall (`C -> B`, `v_se = 0`) to the outer **NW** alley wall (`D -> A`, `v_se = 8.282`; builder frame `y_bldg = v_se - 4.1411`). Note on SW face (`D -> C`): `u_SW = 8.282 - v_se`; on NE face (`B -> A`): `u_NE = v_se`; on NW face (`A -> D`): `u_NW = 15.855 - x_sw`. Interior brick faces sit at `v_se ≈ 0.40 m` and `7.882 m` (clear interior width `~7.48 m`).
- **Four corners:** **Corner C (South)** `(0, 0)`, **Corner B (East, toward ME)** `(15.855, 0)`, **Corner A (North, alley/ME)** `(15.855, 8.282)`, **Corner D (West, 3rd St/alley)** `(0, 8.282)`.

---

## 2. Floor Count, Vertical Levels & Slab Constraints (`S05, S07, S11, S21–S25`)

The building has **exactly two (2) storeys above grade, zero basements, zero mezzanines, and zero elevators** (`~1,250 GSF` / `131.3 m²` gross per floor, `~2,500 GSF` total) `[E: S02 pp. 25, 97, 101, 104, 204; S08; S23; S25]`.

> [!IMPORTANT]
> **Critical Correction vs First-Pass / `r02` Placeholder Slab (`I01`):** Revision `r02` inherited `RAIL_Interior_Second_Floor` at `z = 3.33–3.52 m`, which collides with the `z = 3.48 m` upper window sills (leaving zero brick dado wall) and makes Floor 1 `0.65 m` too tall. Brick course counts (`0.0715 m/course`) in `S21a` (`spoint_00`), `S21d` (`spoint_03`), and `S22b` (`Re-Envisioning` p. 11) prove the true 2nd-floor finished carpet sits at **`z ≈ 2.84 m`** (`8` brick courses + `0.09 m` cove base below `z = 3.48 m` sills), and the 1st-floor soffit sits just `2` brick courses (`0.15 m`) above the `z = 2.35 m` ground window heads — matching American Structurepoint's design note on *"coordinating with MEP consultants to achieve the highest ceiling attainable due to constraints of a low floor structure"* `[E/M: S05, S21a, S21d, S22b]`.

| Level / Datum | Asset `z` (m) | Height AFF | Evidence & Window-Clearance Constraint |
| --- | ---: | ---: | --- |
| **Exterior grade (`SP_Ground`)** | `0.00` | — | `[M: S07]` 2018 LiDAR ground median (`189.668 m`). **Never place any mesh below `z = 0.00 m`.** |
| **First Floor (`1F`) slab** | `0.02 .. 0.08` | `0.00 m` (`1F`) | `[M: S10, S11]` Matches SW door threshold (`z = 0.08 m`) and `0.05–0.08 m` concrete foundation lip. |
| **1F window sills & heads** | `1.39 .. 2.35` | `1.31 .. 2.27 m` | `[M: S05, S10, S21d]` `14.5` brick courses above `0.25 m` baseboard heater in `spoint_03`; SE storefront `0.00–2.35 m`. |
| **Switchback stair mid-landing** | `1.46` (top) | `+1.38 m` above 1F | `[M: S11 4K, S21c, S21d]` `8 + 8 = 16` risers × `0.1725 m` (`6.79"`); aligns with `z = 1.39 m` SW ground-left sill (`u_SW = 1.91 m`). |
| **1F dropped gypsum soffit & baffles** | `2.48 .. 2.58` | `2.40 .. 2.50 m` | `[M: S21c, S21d]` `~2` brick courses above `z = 2.35 m` window/door heads; **clears every 1F opening by `≥ 0.13 m`**. |
| **1F open structural ceiling plenum** | `2.68` (soffit) | `2.60 m` (`8'-6"`) | `[M: S21c, S21d, S22a]` Underside of 2F structure painted matte white, with white conduits & sprinkler mains. |
| **Second Floor (`2F`) slab** | `2.68 .. 2.84` | `0.00 m` (`2F`) | `[M: S21a, S22b]` `2.76 m` (`9'-1"`) floor-to-floor; **clears 1F heads (`2.35 m`) by `+0.33 m` and 2F sills (`3.48 m`) by `-0.64 m`**. |
| **2F window sills, bars & crowns** | `3.48 .. 6.06` | `0.64 .. 3.22 m` | `[M: S05, S11 4K, S21a]` `0.64 m` brick dado + dark base below sill (`0.74 m` white desks sit `+0.10 m` above `3.48 m` sill); lower bar `4.12 m`, transom `5.37 m` (`5.43 m` SW/NE), crown `6.06 m` (`6.19 m` SW/NE). |
| **2F acoustic baffles & linear LEDs** | `5.98 .. 6.35` | `3.14 .. 3.51 m` | `[M: S21a, S21b, S22b]` White hanging baffles & LED bars suspended on thin cables; faintly visible upward through SW clear arch (`S11 4K`). |
| **2F matte-black open ceiling deck** | `6.85 .. 7.00` | `4.01 m` (`13'-2"`) | `[M: S21a, S21b]` `~8` brick courses (`0.57 m`) above `z = 6.28 m` outer rowlock arch crowns; black steel joists & spiral ducts (`z ≈ 6.35–6.75 m`). |
| **Unconditioned attic / truss void** | `7.00 .. 9.25` | — | `[M: S07, S11 4K]` Ventilated by active dark 8-blade louver in NW frieze (`z = 7.105–7.605 m`, `u_NW = 13.81 m`); enclosed below `9.25 m` membrane & `9.66 m` coping. |

---

## 3. Below Grade (Not Modelled: Slab-on-Grade Building & `sp_render` Ground Constraint)

Per `AGENT_BRIEF.md` section 1.5, `scripts/second_pass/sp_render.py` places `SP_Ground` at the lowest `z` of `Asset_american_railway_building`. Unlike neighboring Mechanical Engineering and Potter Engineering, **American Railway Building has NO basement, crawlspace, tunnel, or below-grade room**:
1. **Code Study (`S23`, `ME-RAIL-HAMP Study` p. 25):** Lists *"American Rail — 1926 Two (2) story building"* (contrasting with ME's *"with a basement"* entries on the same page) `[E]`.
2. **Area & Cost Schedules (`S02` pp. 97, 101, 204; `S23`):** `First Floor: 1,250 GSF`, `Second Floor: 1,250 GSF`, `Basement: N/A` (`0 SF`) `[E]`.
3. **Electrical Narrative (`S02` p. 115):** Explicitly references *"within the building above slab on grade"* `[E]`.
4. **Purdue OEP Building Emergency Plan (`S25`, rev. 2026-03-30):** Confirms no lower level; severe-weather shelter is in adjacent ME or *"on the first floor in the area directly underneath the stairway"* `[E]`.
5. **Exterior Survey (`S03, S05, S10, S11, S15`):** Zero basement windows, areaways, or light wells on all four faces `[E]`.

Keep all interior slabs, partitions, and door frames strictly at **`z ≥ 0.00 m`** (`1F` slab bottom at `z = 0.02 m`).

---

## 4. Public Plans, Emergency Documentation & 2015-vs-2017 Reconciliation

### 4.1 Published Plans & Safety Documents Consulted
- **2015 Existing Floor Plans & SMAS Schedules (`S23`, `ME-RAIL-HAMP Study` pp. 98–99, 102–103, 109–110):** Show pre-2017 layout: `1F` (`1,165 ASF`) had `1S01` straight stair (`49 SF`) at SW-NW, `101` Women's Restroom (`56 SF`) + `103` Men's Restroom (`75 SF`) + `105` Mechanical/Janitor (`22 SF`, water heater + service sink) in SW-SE **Corner C**, `109` BDF (`97 SF`) in SE-NE **Corner B**, `1H01` central corridor (`241 SF`), and small offices `102, 106, 107, 108, 110`; `2F` (`1,188 ASF`) had `2S01` stair (`46 SF`), `2H01` corridor (`92 SF`), and 6 shared GA offices `201–206` (`19` GAs) `[E/M]`.
- **2015 MSKTD Conceptual Proposed Plans (`S02`, pp. 105–106, 111–112):** Conceptually proposed moving the stair and a single unisex restroom to the NE end alongside a new Mech room while keeping `BDF EXIST` in Corner B `[E]`.
- **Purdue OEP Building Emergency Plan & Exit Map (`S04`, `S25`, rev. 2026-03-30):** Publishes the exterior egress/EAA map (`RAIL-EAA-1.jpg`: exits at SW main entrance and SE storefront; primary EAA at ME Loading Dock, secondary EAA in ME Gatewood Atrium; no AED inside RAIL) and confirms current post-2017 occupancy (`1F`: student org office, focus booth, touchdown desks, work café; `2F`: 20 mixed resident and hot desks; card-access only). Floor-by-floor interior evacuation placards are not posted publicly online `[E]`.
- **2017 As-Built Photographic Proof (`S21a–d` Structurepoint + `S22a–b` Purdue CoE *Re-Envisioning* p. 11):** Six post-renovation wide interior photographs cover **every quadrant of Floor 2 and three of the four quadrants of Floor 1**, proving how American Structurepoint's 2017 construction documents refined the 2015 concept `[E/M]`:

### 4.2 Camera-to-Campus Registration of All Six Post-2017 Interior Photos
Cross-matching exterior buildings visible through the windows against `S06` (`aerial_esri_z19_overlay.jpg`) fixes every interior camera without ambiguity (correcting an earlier exterior-only note that flipped NE and SW on `spoint_00/04`):
1. **`S21a` (`spoint_00`, 2F):** Near **Corner A** `(x_sw ≈ 14.2, v_se ≈ 6.8)` looking **SSW** — left wall is **SE** (`B -> C`, showing Potter Engineering's grey precast panels, conifer tree, and red sloped areaway lean-to outside `SE bay 6`); far short wall is **SW** (`C -> D`, showing **WALC's** brick/limestone north gable `13.7 m` away outside the central arch); right edge shows the **Teal Shaft & stair guardrail at Corner D** `[E/M]`.
2. **`S21b` (`spoint_04`, 2F):** Near **Corner B** `(x_sw ≈ 13.8, v_se ≈ 1.5)` looking **WSW** — far-left is **Corner C** (`4` vertical grey pipes) and **SW** wall (`rect - arch - rect` with WALC outside); middle-right is the **full-height Teal Shaft & stair opening at Corner D**; right wall is **NW** (`D -> A`, showing **Gatewood Wing's** sunlit flat brick wall `~4.5 m` across the NW alley) `[E/M]`.
3. **`S22b` (`Re-Envisioning` p. 11 `Im3`, 2F):** In the **2F NW aisle** `(x_sw ≈ 9.8, v_se ≈ 6.6)` looking **SW (`-x_sw`)** — right wall is **NW** (`NW bay 4` hot desk at `x_sw = 6.85 m`, white pilaster at `x_sw = 5.51 m` with green `EXIT` sign, then `NW bays 5–6` at `x_sw = 4.17, 2.05 m` to Corner D); ahead-right is the descending **Corner D switchback stair** behind the **Teal Shaft**; straight ahead is the **SW central arch** showing WALC `[E/M]`.
4. **`S21d` (`spoint_03`, 1F):** Near `(x_sw ≈ 8.8, v_se ≈ 3.4)` looking **NNW** at **Corner D** — left shows the **SW entry LVT/walk-off mat**, the **8+8 steel-and-cable switchback stair** at Corner D (mid-landing in front of `SW ground-left window u_SW = 1.91 m`, matching exterior view `S11 4K`), under-stair oak sink cabinet, and **Teal Shaft**; right shows **NW ground bays 4 & 3** (`x_sw = 6.85, 9.01 m`, looking at Gatewood brick wall), the **Work Cafe waterfall high-top table**, and edge of the **Touchdown Desks** `[E/M]`.
5. **`S22a` (`Re-Envisioning` p. 11 `Im1`, 1F):** Near `(x_sw ≈ 9.6, v_se ≈ 4.6)` looking **ENE** at **Corner A & NE wall** — foreground-left shows the **Touchdown Desks** and `NW bay 2` (`x_sw = 11.68 m`); left brushed-aluminium glass pod in **Corner A** is the **Teaming Room** (`NW bay 1` + blank north half of NE brick wall); right brushed-aluminium glass pod at **NE center** (`u_NE = 4.18 m`, drawn white shade) is the **Focus Booth**, abutting the white north partition of the Corner B suite at `v_se ≈ 2.85 m` `[E/M]`.
6. **`S21c` (`spoint_01`, 1F):** Standing **inside** the **Corner A Teaming Room** `(x_sw ≈ 13.6, v_se ≈ 6.0)` looking **SW** through its double sliding glass doors across the **6-station Touchdown Desk Island** toward: (right) Work Cafe table + **Corner D Teal Stair risers**; (center-right) **SW full-lite entrance door (`u_SW = 4.14 m`) with `EXIT` sign** + grey lockers; (center-left) **Corner C cream drywall core** with **3 flush medium-oak doors**, upper oak cabinets & printer counter; and (far left) sunlit **SE Storefront vestibule** & vertical corner `(x_sw ≈ 9.25, v_se ≈ 2.85 m)` of the **Corner B Student Org / BDF suite** `[E/M]`.

---

## 5. Room-Use Zoning, Circulation, Stair & Dimensions per Floor (`S21–S25`)

### 5.1 Signature Vertical Circulation & Teal Mechanical Riser (`Both Floors, Corner D`)
- **Dog-Leg / Switchback Steel Stair (`x_sw = 0.40 .. 3.75 m, v_se = 4.95 .. 7.88 m`) `[M: S11 4K, S21a, S21c, S21d, S22b]`:**
  - **Flight 1 (lower, `v_se = 4.95 .. 6.40 m`):** Starts at `x_sw ≈ 3.55 m` (`z = 0.08 m`) and rises **west (`-x_sw`)** in **8 risers** (`0.1725 m` rise × `~0.275 m` tread) to the full-width intermediate landing (`x_sw = 0.40 .. 1.45 m, v_se = 4.95 .. 7.88 m, z_top = 1.46 m`), aligned right at the sill of the **SW ground-left window (`u_SW = 1.91 m`, `v_se = 6.37 m`)** `[M: S11 4K, S21d]`.
  - **Flight 2 (upper, `v_se = 6.44 .. 7.88 m`):** Turns 180° and rises **east (`+x_sw`)** along the NW brick wall in **8 risers** from `x_sw = 1.45 m` (`z = 1.46 m`) to the 2nd-floor landing at `x_sw = 3.75 m` (`z = 2.84 m`) `[M: S21c, S22b]`.
  - **Construction & Guardrails:** Painted slate-blue steel C-channel stringers (`~0.26 m` deep), dark concrete-filled steel pan treads, square slate-blue steel posts (`~45 mm`), **6 horizontal stainless-steel tensioned cables**, and a **warm medium-oak rectangular top handrail** (`z_rail ≈ +0.92 m` above nosings; `1.07 m` guardrail around the 2F floor opening along `x_sw = 3.75 m` and `v_se = 4.95 m`, `S21a, S21d, S22b`) `[E/M]`.
- **Signature Teal Shaft / Under-Stair Alcove (`x_sw = 3.45 .. 4.35 m, v_se = 4.55 .. 5.45 m`) `[M: S21a–d, S22b]`:**
  - Full-height (`z = 0.08 .. 6.85 m`) accent-teal painted gypsum shaft (`~0.90 × 0.90 m` column on 2F; extended on 1F by a teal header beam/portal over the under-stair opening to the NW wall, framing the severe-weather shelter / storage alcove under Flight 2) `[E/M: S21d, S25]`.

### 5.2 First Floor (`1F`, `z_top = 0.08 m`, `~1,250 GSF`)
1. **SW Entrance Landing & Circulation Spine (`x_sw = 0.40 .. 9.25 m, v_se = 3.45 .. 4.95 m` + SE Vestibule `x_sw = 6.35 .. 9.25 m, v_se = 0.40 .. 3.45 m`) `[M: S10, S21c, S21d]`:**
   - Enters through **SW single full-lite door** (`u_SW = 4.14 m`, `v_se = 4.14 m`, `0.98 × 2.28 m`, illuminated green/white `EXIT` sign overhead) onto **warm taupe wood-look LVT planks** (`x_sw = 0.40 .. 3.55 m, v_se = 3.45 .. 4.95 m`) with a brown walk-off carpet mat at the threshold, and through **SE 2.44 m storefront** (`x_sw = 6.62 .. 9.06 m`, `v_se = 0.00 m`, single door `7.47 .. 8.32 m` + 2 sidelights) `[E/M]`.
   - Against the north face of the Corner C partition near the SW door (`x_sw ≈ 0.55 .. 1.95 m, v_se ≈ 3.45 .. 3.92 m`) stands a **cool-grey 2-tier metal locker bank** (`~1.40 m` W × `0.46 m` D × `1.85 m` H) `[M: S21c]`.
2. **Under-Stair Kitchenette & Work Cafe (`x_sw = 1.65 .. 7.05 m, v_se = 4.85 .. 7.88 m`) `[M: S21c, S21d, S25]`:**
   - **Kitchenette (`x_sw ≈ 1.65 .. 3.45 m, v_se ≈ 4.85 .. 5.55 m`, tucked against Flight 1):** Medium-oak laminate base cabinets (`0.91 m` H × `0.62 m` D), white/grey veined countertop, inset stainless sink + gooseneck faucet, and **patchwork square ceramic tile backsplash** (teal, burnt orange, cream, slate blue) `[E/M: S21d]`.
   - **Work Cafe Island (`x_sw ≈ 4.65 .. 7.05 m, v_se ≈ 5.15 .. 6.25 m`):** Counter-height (`~0.98 m` H) taupe/greige wood-grain waterfall-leg table (`~2.40 × 1.05 m`) with recessed silver tabletop power module and **6 high stools** (`3` per long side, light-grey molded shells with **burnt-orange** seat cushions on silver sled frames) `[E/M: S21c, S21d]`.
3. **Touchdown Desk Island (`x_sw ≈ 7.45 .. 11.55 m, v_se ≈ 5.05 .. 7.45 m`) `[M: S21c, S21d, S22a, S25]`:**
   - **6 back-to-back touchdown workstations** (`2` rows × `3` desks, each `~1.37 × 0.75 × 0.74 m` white laminate top on silver metal legs), shared translucent frosted-aqua center privacy screen (`top z ≈ 1.22 m`), white desktop power/USB cubbies, articulated silver dual-arm LED task/monitor mounts, and **6 black-and-teal mesh swivel chairs** `[E/M]`.
4. **Corner A Glass Teaming / Collaboration Room (`x_sw ≈ 12.25 .. 15.45 m, v_se ≈ 4.65 .. 7.88 m`, `~10.3 m²`) `[M: S21c, S22a]`:**
   - Enclosed on NW (`x_sw = 13.81 m` window) and NE (blank brick north half) by exposed brick, on the south (`v_se ≈ 4.65 m`) by a full-height white gypsum divider wall, and on the west (`x_sw ≈ 12.25 m`, height `z = 0.08 .. 2.50 m`) by a **dark-grey anodized aluminium storefront with center-parting sliding clear glass doors** (vertical stainless ladder pulls + black room-scheduling touch panel on outside mullion) `[E/M: S21c, S22a]`.
   - **Furniture:** `~1.52 m` (`5'-0"`) diameter **round pale-ash/light-oak table** on a matte-black cylindrical drum pedestal (`dia ~0.55 m`, `0.74 m` H) with recessed brushed-aluminium flip-top AV/power trough and **4 light-grey ribbed-mesh conference chairs** `[E/M: S21c, S22a]`.
5. **NE Center Glass Focus Booth (`x_sw ≈ 12.95 .. 15.45 m, v_se ≈ 2.85 .. 4.65 m`, `~4.5 m²`) `[M: S22a, S25]`:**
   - Bounded on the north (`v_se = 4.65 m`) by the white gypsum wall shared with the Teaming Room, on the south (`v_se = 2.85 m`) by the white gypsum wall of the Corner B suite, on the east (`x_sw = 15.45 m`) by exposed NE brick with **`NE ground window #2` (`u_NE = 4.18 m`, white roller shade drawn)**, and on the west (`x_sw ≈ 12.95 m`) by a **2-bay dark-grey aluminium glass storefront** (sliding glass door on north half, fixed glass lite on south half) `[E/M: S22a]`.
   - **Furniture:** Compact white T-leg height-adjustable desk (`~1.10 × 0.65 × 0.74 m`) against the north divider wall, wall-mounted black flat-screen monitor (`z ≈ 1.25–1.55 m`), and **burnt-orange cushion guest chair** `[E/M: S22a]`.
6. **Corner C Restrooms & Mechanical/Janitor Core (`x_sw ≈ 0.40 .. 6.35 m, v_se ≈ 0.40 .. 3.45 m`) `[E/M: S21c, S23; internal split Est]`:**
   - Cream-painted full-height gypsum enclosure (`z = 0.08 .. 2.50 m`) retaining the building's SW-SE sanitary/water plumbing stack (`S23` `idx98`: Restrooms `101`/`103` + Mech `105`).
   - **Photographed North & East Faces (`S21c`):** Two **flush warm medium-oak wood doors (`0.91 × 2.13 m`) in dark charcoal hollow-metal frames** on the north wall (`v_se = 3.45 m`, at `x_sw ≈ 2.1 m` and `4.7 m`) separated by a built-in **white laminate printer/copy counter with medium-oak upper wall cabinets** (`x_sw ≈ 3.1 .. 4.3 m`), plus a **third matching medium-oak door** on the east return wall (`x_sw = 6.35 m`, facing the SE storefront vestibule) with a recessed stainless fire-extinguisher cabinet and exposed red fire-sprinkler riser `[E/M: S21c]`.
   - **Internal Partition Split `[Est]`:** Two single-user ADA/unisex restrooms (`x_sw ≈ 0.40 .. 2.35 m` behind `u_SW = 6.37 m` frosted/shaded window, and `x_sw ≈ 2.35 .. 4.45 m` behind `SE bay 1`) with toilet/lavatory/mirror, plus Mechanical/Electrical/Janitor closet (`x_sw ≈ 4.45 .. 6.35 m` behind `SE bay 2`, housing the new 120/208V panelboard & hydronic heat exchanger `HX-1` per `S02` pp. 107, 113).
7. **Corner B Student Org Office (`OMEGA RAIL 114`) & Retained `BDF 109` (`x_sw ≈ 9.25 .. 15.45 m, v_se ≈ 0.40 .. 2.85 m`) `[E: S02 p.116, S23, S25; split Est]`:**
   - Full-height gypsum enclosure (`v_se = 2.85 m` north wall seen at right edge of `S22a`; `x_sw = 9.25 m` west corner seen at far left of `S21c`; interior window backing seen from outside in `S05` on `SE bays 5–6`).
   - **`BDF 109` (`x_sw ≈ 12.35 .. 15.45 m, v_se ≈ 0.40 .. 2.85 m`, `~8.8 m²` / `95 SF`):** Retained intact in Corner B per `S02` p. 116 & `S23` (`idx98`, `97 SF`), containing telecom rack & plywood backboard `[E/Est]`.
   - **Student Org Office (`RAIL 114`, OMEGA, `x_sw ≈ 9.25 .. 12.35 m, v_se ≈ 0.40 .. 2.85 m`, `~8.8 m²`):** Daylit by `SE ground bay 5` (`x_sw = 11.68 m`), accessed by a flush medium-oak door (`[Est]` on west or north wall), furnished with 2–3 desks/storage `[E: S25; layout Est]`.

### 5.3 Second Floor (`2F`, `z_top = 2.84 m`, `~1,250 GSF` Open Concept)
- **Zero Enclosed Rooms on 2F `[E: S21a, S21b, S22b, S25]`:** Entire `~15.05 × 7.48 m` floor plate (outside the `3.35 × 2.93 m` Corner D stairwell cutout and `0.90 × 0.90 m` Teal Shaft) is **one open-concept graduate studio** housing **20 mixed resident cubicles and perimeter hot desks** `[E: S25]`:
  1. **Four Structural White Drywall Pilasters (`z = 2.84 .. 6.85 m` — and matching piers on `1F`):** Located at the two inter-pair brick piers on **NW** and **SE** (`x_sw ≈ 5.51 m` and `10.35 m`, each `~0.66 m` wide × `~0.26 m` deep, off-white painted gypsum; `NW` pilaster at `x_sw = 5.51 m` carries a white/green LED `EXIT` sign at `z ≈ 5.85 m`) `[M: S21a, S21b, S22b]`.
  2. **Central Resident Workstation Spine (`x_sw ≈ 4.85 .. 13.85 m, v_se ≈ 2.25 .. 5.75 m`):** Modular L-shaped `~1.8 × 1.8 m` cubicles arranged in **two back-to-back clusters** (`12–16` resident stations), enclosed by **`~1.37 m` (`54"`) tall warm-grey laminate/fabric panels topped with `~0.30 m` (`12"`) translucent frosted-glass stackers** (`total panel height ~1.67 m`, `z_top ≈ 4.51 m`), overhead white metal flipper/open shelf bins, dual silver articulating monitor arms, mobile pedestals, and teal/grey mesh task chairs `[E/M: S21a, S21b]`.
  3. **Two Banks of Cool-Grey 2-Tier Metal Storage Lockers (`~1.05 m` tall, `z_top ≈ 3.89 m`, `~0.46 m` deep):** Backing the western cubicle cluster along **both** the NW aisle (`x_sw ≈ 4.85 .. 8.85 m, v_se ≈ 5.75 .. 6.21 m`, `S22b`) and the SE aisle (`x_sw ≈ 4.85 .. 8.85 m, v_se ≈ 1.79 .. 2.25 m`, `S21a`), with brushed-chrome recessed pulls `[M: S21a, S22b]`.
  4. **Perimeter Hot / Touchdown Desks (`4–8` stations, bringing 2F total to `20` desks per `S25`):** Simple white rectangular tables (`0.74 m` H, `z_top = 3.58 m`) with frosted modesty/divider screens placed beneath the **NW** arched windows (`S22b` right foreground) and **SW** right window (`S21a` right background), keeping `~1.1–1.4 m` clear circulation aisles around all four sides `[E/M: S21a, S22b, S25]`.

---

## 6. Interior Materials, Colours, Ceilings & Lighting (`S21, S22`)

*(Photographic sRGB/linear-RGB values sampled from `S21a–d` are uncalibrated reference guides; keep emissive strengths low so interiors read naturally and never blow out in Cycles exterior renders.)*

| Element | Observed Material & Geometry (`S21`, `S22`) | Target Procedural Linear RGB & Roughness |
| --- | --- | --- |
| **Exposed interior brick walls** (`1F` & `2F` outer shell) | Original 1926 red-orange/brown running-bond brick (`71.5 mm` course pitch) with flush buff-grey mortar; warmer/cleaner indoors than weathered exterior (`S21a, S21d`). | Base blend `[0.18, 0.068, 0.045]` to `[0.30, 0.115, 0.082]`, mortar `[0.42, 0.40, 0.37]`, `roughness ~0.82`. |
| **Carpet tiles** (`1F` main workspace & pods; all of `2F`) | `24" × 24"` (`0.61 m`) quarter-turn parquet-laid striated loop carpet tiles: cool medium grey/slate on `2F` (`S21a`), slightly warmer grey-taupe striation on `1F` (`S21c, S21d`), `10 cm` charcoal vinyl cove base (`[0.03, 0.03, 0.035]`). | `2F`: `[0.11, 0.11, 0.125]`; `1F`: `[0.12, 0.10, 0.085]` with subtle checker/striation bump, `roughness ~0.92`. |
| **1F SW entry / sink flooring** | Smooth warm taupe/greige wood-look LVT vinyl planks (`S21d` left) + dark brown walk-off mat at SW door. | LVT `[0.17, 0.15, 0.14]`, `roughness ~0.55`; mat `[0.06, 0.045, 0.035]`, `roughness ~0.95`. |
| **Gypsum partitions & pilasters** | Smooth matte off-white/warm cream drywall on `1F` cores, divider walls, and all `4` structural pilasters (`S21b, S21c`). | Linear RGB `[0.55, 0.50, 0.46]`, `roughness ~0.85`. |
| **Signature Teal Shaft** (`Corner D`, `1F` & `2F`) | Saturated medium petrol/ocean teal painted drywall (`S21a, S21b, S21c, S21d, S22b`) with white corner bead trim on 1F. | Linear RGB `[0.045, 0.175, 0.215]`, `roughness ~0.68`. |
| **2F open ceiling plenum** (`z = 6.85 m`) | Matte charcoal-black painted roof deck, steel beams, and black spiral round HVAC ducts (`S21a, S21b, S22b`). | Linear RGB `[0.025, 0.025, 0.028]`, `roughness ~0.75`. |
| **1F open ceiling & soffit** (`z = 2.50 / 2.68 m`) | Matte off-white painted 2F deck/conduits (`z = 2.68 m`) + cool light-grey dropped gypsum soffit over stair/Work Cafe (`z = 2.50 m`, `S21c, S21d`). | Deck `[0.52, 0.50, 0.48]`; soffit `[0.36, 0.37, 0.39]`, `roughness ~0.85`. |
| **Suspended acoustic baffles & linear LEDs** (`1F` & `2F`) | Crisp white vertical felt/fiberglass rectangular baffles (`~1.2–2.4 m` L × `0.30 m` H × `0.04 m` thick) interleaved with slim white linear LED pendant bars (`~2.4 m` L, `3500–4000 K` neutral-warm white) & rectangular white-louvered slot diffusers (`S21a–d`). | Baffles `[0.72, 0.72, 0.72]`, `roughness ~0.90`; LED diffuser `[0.85, 0.82, 0.76]` with **restrained emission strength `1.5–2.5`** (never blow out exterior views!). |
| **Stair stringers, rails & oak doors** | Slate-blue steel stringers/posts (`[0.09, 0.11, 0.14]`, `metal 0.4, rough 0.45`), stainless cables (`[0.55, 0.57, 0.58]`, `metal 0.85`), warm golden-oak handrail, sink cabinets & `1F` flush wood doors (`[0.38, 0.19, 0.06]`, `rough 0.48`) in charcoal frames (`[0.04, 0.04, 0.045]`). | See left (`S21c, S21d`). |
| **Glass pod frames, cubicles, lockers & seating** | Clear glass (`IOR 1.50, trans 0.88`) in satin grey aluminium frames (`[0.24, 0.25, 0.26]`, `metal 0.6`); cubicle panels `[0.30, 0.31, 0.30]` + frosted aqua glass stackers (`[0.62, 0.76, 0.76]`, `trans 0.65, rough 0.28`); cool-grey metal lockers (`[0.14, 0.15, 0.18]`, `metal 0.35`); white desks (`[0.72, 0.72, 0.70]`); **teal chair fabric** (`[0.01, 0.14, 0.19]`) & **burnt-orange stool pads** (`[0.42, 0.11, 0.025]`). | Calibrated on `S21a–d, S22a`. |
| **Perimeter MEP details** | White painted low-profile finned-tube hydronic baseboard heaters (`h ~0.22 m, d ~0.09 m`, `[0.62, 0.60, 0.57]`) along brick bases (`S21d, S22a`); grey vertical steam/riser pipes at corners (`S21a, S21b`). | Subtle realism cue in interior views. |

---

## 7. What Is Visible Through Exterior Glazing (`S03, S05, S10, S11 4K, S17`)

| Exterior Face & Openings | Real Post-2017 Through-Glazing Appearance | Required Interior / Shade Backing |
| --- | --- | --- |
| **SW upper storey** (`u_SW = 1.91, 4.14, 6.37 m`) | Clear reflective Low-E vision glass (`dark clear fanlight` above `5.43 m`); **partially drawn (~35%) off-white translucent roller shades**; through central arch (`4.14 m`) and flanking rects, the **Teal Shaft (left/north side)**, **white hanging acoustic baffles**, and **black ceiling plenum** read faintly (`S10, S11 4K`, `D26`). | Clear Low-E glass + partial white roller shades (`z ≈ 4.75–5.37 m`); `2F` Teal Shaft & white baffles positioned per Section 5 appear naturally in the exact right spot! |
| **SW ground-left window** (`u_SW = 1.91 m`, Corner D) | **Roller shade fully open; clear Low-E glass directly reveals the horizontal `z = 1.46 m` mid-landing and diagonal slate-blue steel/cable stair railing** right behind the window (`S03, S11 4K`). | Placing the Corner D dog-leg stair per Section 5.1 automatically matches `S03` & `S11 4K` through-window geometry! |
| **SW entrance door** (`u_SW = 4.14 m`) | Full-lite clear glass door showing `1F` LVT entry zone, edge of Teal Stair/Work Cafe on left, and Corner C lockers/partition on right (`S03, S10, S11 4K, S21c`). | Clear glass door lite opening into `1F` entry spine. |
| **SW ground-right window** (`u_SW = 6.37 m`, Corner C) | **Full-height opaque/translucent white roller shade / frosted backing** (`S03, S10, S11 4K`), concealing Corner C Restroom 1. | Clear outer glass + drawn off-white roller shade (`0.04 m` behind glass) in front of Restroom 1 wall. |
| **SE upper arches 1–6** (`x_sw = 2.05 .. 13.81 m`) | Dark clear semicircular fanlights (`z > 5.37 m`); pale-green Low-E vision panes with **partially drawn (~30–50%) white roller shades** and faint `2F` cubicles/baffles behind (`S05, S10`). | Clear Low-E vision glass + varied partial white roller shades (`z ≈ 4.50–5.37 m`) in front of `2F` open workspace. |
| **SE ground bays 1–2 (`2.05, 4.17`) & bays 5–6 (`11.68, 13.81`)** | Single-pane Low-E glass backed by **translucent frosted film / drawn shades** concealing Corner C Restrooms/Mech (`bays 1–2`) and Corner B Student Org `114` / `BDF 109` (`bays 5–6`) (`S05, S10`). | Clear outer glass + drawn shade / frosted backing plane so enclosed core walls never touch or clip the glass. |
| **SE 2.44 m storefront** (`x_sw = 6.62 .. 9.06 m`) | Clear dark-tinted glass door + 2 sidelights looking into the `1F` SE vestibule toward the `6-desk` Touchdown Island & Work Cafe (`S05, S10, S21c`). | Open `1F` vestibule behind `6.62 .. 9.06 m` (Corner C core ends at `x_sw = 6.35 m`, Corner B suite starts at `x_sw = 9.25 m` — zero wall clash!). |
| **NW upper arches 1–6 & NW ground bays 1–6** | Identical post-2017 black sash, clear Low-E glass, and top-mounted white roller shades (`partially drawn on 2F and 1F bays 1–5; open/partial over Corner D stair at bay 6`, `S11 4K, S21b, S21d, S22a`). | Clear Low-E glass + partial white shades; `1F` bays 1–5 open directly into Teaming Room, Touchdown Desks, and Work Cafe! |
| **NE upper (`rect-arch-rect`) & NE ground (`u_NE = 1.89, 4.18 m`)** | Upper `3` bays open into `2F` studio (`partial white shades`, `S17`); `NE ground #2` (`u_NE = 4.18 m`) has **drawn white roller shade** inside Focus Booth (`S22a`); `NE ground #1` (`u_NE = 1.89 m`) has shaded/frosted backing inside `BDF 109` (`S17`). | Matches `S17` and `S22a` with zero partition-across-window clashes. |

---

## 8. Discrepancies vs Current `r02` Interior (`I01`–`I08`) & Explicit Remaining Gaps

### 8.1 Active Discrepancies in `r02`'s Inherited 291 First-Pass Interior Objects
1. **`I01` (Critical — 2F Slab Datum):** `r02` places `RAIL_Interior_Second_Floor` at `z = 3.33–3.52 m` (overlapping `3.48 m` upper sills); must move to **`z = 2.68–2.84 m`** (`Section 2`).
2. **`I02` (Critical — Stair Position & Form):** `r02` has a single straight 13-tread concrete flight (`x_bldg = -6.2..-2.5, y_bldg = -1.8`) with no shaft; real building has the **8+8 slate-blue steel/cable/oak dog-leg switchback stair in Corner D** (`x_sw = 0.40..3.75, v_se = 4.95..7.88`) + **full-height Teal Shaft** (`x_sw = 3.45..4.35, v_se = 4.55..5.45`).
3. **`I03` (High — Missing 1F Enclosed Rooms & Glass Pods):** `r02` has zero full-height rooms or restrooms (`only 0.64 m low curbs`); real `1F` has the **Corner A brushed-aluminium glass Teaming Room**, **NE glass Focus Booth**, **Corner C 3-oak-door Restrooms/Mech core**, and **Corner B Student Org (`RAIL 114`) + `BDF 109` suite**.
4. **`I04` (High — Ceiling Plenums, Acoustic Baffles & Lighting):** `r02` has a flat white `z = 6.40 m` cap, no `1F` ceiling, and 8 orange glowing discs; real building has **1F matte-white plenum (`2.68 m`) + grey soffit (`2.50 m`)**, **2F matte-black open plenum (`6.85 m`) + black spiral ducts**, and **suspended white rectangular acoustic baffles + slim linear LED bars** on both floors.
5. **`I05` (Medium — 1F Work Cafe & Under-Stair Kitchenette):** Replace green ottomans/wood block in wrong quadrant with **under-stair oak sink cabinet + colorful tile backsplash** and **taupe waterfall high-top table + 6 orange-pad stools** in front of the Teal Shaft (`S21d`).
6. **`I06` (Medium — 2F Cubicles, Lockers & Structural Pilasters):** Replace bare floating white tables (`16` desks) with **20 mixed resident grey/frosted-glass cubicles + perimeter hot desks**, **two 2-tier grey metal locker banks**, and the **four off-white drywall structural pilasters** (`x_sw = 5.51, 10.35 m`).
7. **`I07` (Medium — Exposed Interior Brick & Flooring Zones):** Inner faces of exterior shell should read as **exposed red-brown brick** (not plain white plaster) with hydronic baseboard heaters, paired with grey/taupe parquet carpet tiles + `1F` SW entry wood-look LVT.
8. **`I08` (Low — Through-Glazing Roller Shades):** Add discrete interior off-white roller-shade planes matching `S03/S05/S10/S11 4K/S22a` (open at `u_SW = 1.91 m` to show the stair; drawn at `u_SW = 6.37 m` and `u_NE = 4.18 m`; partially drawn on `2F`).

### 8.2 Explicit Remaining Interior Gaps & Assumptions
1. **Post-2017 As-Built Architectural Floor-Plan CAD Sheet (`Unobtainable publicly`):** Purdue Space Management (`SMAS`) / internal ME BEP floor maps require Purdue login. Resolved ~90% visually via 6 overlapping wide photos (`S21a–d, S22a–b`), 2015 scaled plans (`S02, S23`), and exterior glazing cross-checks; partition coordinates carry `±0.20–0.35 m` photogrammetric uncertainty.
2. **Internal Layout of Closed-Door `1F` Support Suites (`Corner C` Restrooms/Mech & `Corner B` `RAIL 114` / `BDF 109`):** Exterior walls and corridor doors (`S21c, S22a`) are photographed, and `BDF 109` (`97 SF`) + plumbing stack locations are fixed by `S23` (`idx98`) and `S02` p. 116, but interior fixtures behind closed oak doors are **labelled estimates (`[Est]`)**.
3. **Exact Structural Member Sizes inside `2F` Black Open Plenum (`z = 6.85 m`):** Photos (`S21a, S21b`) show painted-black steel wide-flange beams at the two pilaster lines (`x_sw = 5.51, 10.35 m`), open-web joists/decking, and black spiral round ducts; exact beam depths (`~0.30–0.35 m`) are estimated from photos.

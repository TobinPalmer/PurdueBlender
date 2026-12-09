# Discrepancy Checklist: `brees_student_athletic_academic_center` (First-Pass Baseline vs. Second-Pass Evidence)

**Baseline Asset Inspected:** `modular/buildings/brees_student_athletic_academic_center.blend` (SHA-256 `7e5f8b8c953911749e2b9f13453b9f6813657b45f4bfb55934c42bc5a5c4fc44`, first-pass independent grade `8.5/10`, built by `modular/buildings/build_brees_student_athletic_academic_center.py`).
**Note:** The baseline `.blend` is **not** a source of architectural truth; every discrepancy below is established by independent primary sources (`S01–S11`, `FID 255`, 2018 USGS/Indiana LiDAR, and the 2018 Purdue Board of Trustees `Exhibit A` plan). Ranked by visual and second-pass rubric impact.

---

## Priority 1 — Critical Massing, Orientation, and Facade-Assignment Defects

- [ ] **D01 (CRITICAL — Wrong Facade Bearing for Signature Brees Sign, Banner & Ivy):**
  - *Baseline defect:* `build_brees_student_athletic_academic_center.py` (`line 480: longest_edge(ring)`) placed the Boston ivy bay, `CHAMPIONS / P / SCHOLARS / CITIZENS` banner, and gold `DREW and BRITTANY BREES` signage onto edge **`E06` (`V06->V07`, `52.78 m` East wall of Holloway Gymnasium facing Mackey Arena)** because `E06` is longer than `E22` (`41.18 m` West wall)!
  - *Real building (`S01, S03, S06A–B`):* All three signature elements are on **`E22` (`V22->V23`, `41.18 m` West facade facing 1000 N. John R. Wooden Drive)**: ivy & banner on the **North half** (`V ≈ +3.2..+19.5 m`, left side when looking ENE from Wooden Dr) and gold two-line signage on the **South-Central span** (`V_center ≈ -0.8 m`, right of the ivy).
- [ ] **D02 (CRITICAL — Uniform 11.5 m Single-Block Extrusion Instead of 3-Tier Stepped Massing):**
  - *Baseline defect:* Extruded the entire 26-vertex `FID 255` ring uniformly from `Z = 0.0 m` to `Z = +11.50 m` (`11.92 m` bounds with cap), missing both Holloway Gymnasium's taller high-bay mass and the 1-story North/South/SE setbacks.
  - *Real building (`S03, S05, S06A–C`):* Segmented 2018 LiDAR (`118,446` pts) proves **three distinct roof tiers** above `Z0 = 193.673 m NAVD88`:
    1. **Holloway Gymnasium High Bay (`M1`, East `37.98 × 52.78 m`):** Roof deck **`+14.16 m`**, parapet coping **`+14.67 m`** (`GIS R = 47.6 ft = 14.51 m`).
    2. **Brees 2-Story West Wing + NW 2F Vestibule (`M2`):** Roof deck **`+9.05 m`**, parapet coping **`+9.49 m`**.
    3. **1-Story North Entry Vestibule/Offices (`M3A`), Central-SE Pocket (`M3B`), and South/SW Concourse Apron (`M3C`):** Roof deck **`+4.62..+4.68 m`**, parapet coping **`+5.02..+5.05 m`**.
- [ ] **D03 (CRITICAL — False 52-Window Uniform Perimeter Grid Across Windowless Arena & Bermed Walls):**
  - *Baseline defect:* `make_windows()` (`pitch = 8.5 m`) stamped 52 evenly spaced single `0.50 × 2.35 m` slit windows across `F1` and `F2` of **every** polygon edge `>= 5 m`, punching dozens of fake windows into Holloway Gymnasium's windowless competition bowl (`N, E, S`) and into Brees's hillside-buried `1F` NW walls!
  - *Real building (`S01, S02, S06A–C, S07, S11`):* Holloway's upper brick walls have **zero** windows (`preventing court glare, verified in S11`); Brees's `1F` West wall north of `V = -4.0 m` and `1F` North wall `V01->V02` have **zero** windows (`verified on S07 & S01`). Real Brees windows on `E22` (`West`) consist of **1 single `F2` slit (`V≈+2.35m`) + paired `0.61 m`-wide slits (`0.71 m` pier between pair)** with `F1` pairs only south of `V = -4.0 m` where the hillside berm drops!
- [ ] **D04 (HIGH — Invented Classical Stone-Jamb & Columned Canopy on North Wall):**
  - *Baseline defect:* `lines 507–523` placed a `3.2 m` classical pale-limestone jamb portal with a flat `8.5 × 2.5 m` white-trimmed two-column portico and 3 steps on the north wall.
  - *Real building (`S03, S05, S07`):* The North entrance (`V03->V04`, `U_center ≈ -7.3 m` on the 1-story `ENTRY / MENTOR LOCKERS` vestibule) has **dark-bronze storefront double doors sheltered by a `~3.0 m × 3.8 m` dark curved barrel-vaulted metal canopy** (`crown Z ≈ +4.1 m`), plus a single side egress door on `V04->V05` and two pairs of flush double exit doors on Holloway's North wall just east of `V05` (`S07`).

---

## Priority 2 — Architectural Profiles, Rooftop Equipment, and Material Fidelity

- [ ] **D05 (HIGH — Missing Holloway Barrel-Vaulted Rooftop Exhaust Penthouses & Brees SW L-Ductwork):**
  - *Baseline defect:* Completely bare flat roof slab (`no rooftop penthouses or mechanical units`).
  - *Real building (`S03, S05, S06A`):* Holloway's `+14.16 m` roof carries **two prominent `3.1 × 6.8 m` dark-charcoal arched/barrel-top exhaust penthouses** (`crests at +16.80 m` and `+16.74 m`) with white louver end-hoods (`clearly visible in NW aerials S06A and orthos S03/S04`), and Brees's `+9.05 m` roof carries silver/white insulated L-shaped HVAC ductwork at `U=[-21.1,-12.2], V=[-14.8,-6.3]` (`+10.0..+10.6 m`).
- [ ] **D06 (HIGH — False Continuous White/Limestone Horizontal Story Bands Around Perimeter):**
  - *Baseline defect:* `bands(ring, [base+.32+i*h ...], .20, trim)` wrapped two continuous `0.20 m` pale-limestone horizontal bands around the entire building at mid-height (`Z ≈ +6.07 m`) and roof (`Z ≈ +11.82 m`), slicing across the red brick in `brees_student_athletic_academic_center_oblique.png`!
  - *Real building (`S01, S02, S06A–C`):* There is **no** mid-wall limestone belt course anywhere on BRES or Holloway! Brick runs uninterrupted from base plinth/grade up to the bottom drip edge of the dark-bronze ribbed fascia.
- [ ] **D07 (MEDIUM-HIGH — Window Proportion, Reveal Depth, Precast Sill, and Fascia-Notched Lintel Hood):**
  - *Baseline defect:* Slit windows were `0.50 m` wide, mounted `+0.035 m` **proud** (`outward`) of the brick shell (`floating sticker glass!`), with uniform perimeter trim and `0.05 m` gap below the fascia.
  - *Real building (`S02`):* Windows are **`0.61 m` (`3 bricks`) wide**, **recessed `0.105 m` (`4 in`) inward** behind the brick face (casting crisp jamb/head reveal shadows), with sloped grey precast sills (`0.07 m` thick over `0.20 m` soldier brick), `F2` height `2.25 m` whose **dark-bronze head flashing hood notches `0.14 m` (`1 rib`) UP into the bottom plank of the fascia**, and `F1` height `1.55 m` (`Z = +1.05..+2.60 m`).
- [ ] **D08 (MEDIUM — Fascia Color, Rib Pitch & Coping Cap):**
  - *Baseline defect:* Fascia material was near-blackslate `(0.027, 0.032, 0.038)` with `0.20 m` coarse rib pitch and no distinct top metal coping.
  - *Real building (`S01, S02`):* Fascia is **warm dark architectural bronze (`#3B322E` diffuse daylight, satin fluoropolymer)** with **16 crisp horizontal ribs @ `0.140 m` pitch (`2.24 m`) + `0.17 m` smooth top metal coping (`2.41 m` total)** on `M1` & `M2`, and `~1.25–1.30 m` (`8 ribs + 0.17 m coping`) on 1-story `M3A/C`.
- [ ] **D09 (MEDIUM — Brick Color & Clinker Variation):**
  - *Baseline defect:* Procedural brick used only two close red tones `(0.37, 0.055, 0.029)` and `(0.48, 0.085, 0.044)` with oversize `0.58 × 0.16 m` brick dimensions (`nearly 3× real brick size!`).
  - *Real building (`S02`):* Modular brick (`0.203 m` stretcher × `0.0677 m` course pitch) with **3-tone flashed variation** (`70%` warm red-russet `#7E2F26`, `18%` deep burgundy `#59211B`, `12%` dark manganese/clinker `#322423`) and recessed tan-grey mortar (`#8E8378`).
- [ ] **D10 (MEDIUM — Missing Entrances on NW `2F` Vestibule, SW Guest Wing, and SE Weist Plaza):**
  - *Baseline defect:* Only modeled the single invented north portico; `V24->V25` (NW 2F walk-in entry), `V20->V21` (SW Recruit/Guest entry behind Wooden Statue), `V07->V08` (SE Main Holloway Fan Entrance off Weist Plaza), and `V15->V16` (South recessed egress) had zero doors.
  - *Real building (`S03, S06B, S07`, Purdue Athletics Venue Guide):* Model all five documented entrance/egress bays in dark-bronze aluminum storefront framing.

---

## Priority 3 — Glazing Support, Interior Alignment, and Asset Hygiene

- [ ] **D11 (MEDIUM — First-Pass Schematic Interior Unregistered & Overlapping `2F` Slab/Gym Zone):**
  - *Baseline defect:* `add_interiors()` placed uncalibrated `SCHEMATIC_ONLY_` boxes with `story_h = 5.75 m` (`putting the 2F slab at Z = +5.83 m` instead of `+4.55 m`!) and guessed `Vanguard Study Hall` in the east gym half (`hall = (east, cy)` overlapping Holloway's court!).
  - *Real building (`S07–S11`):* `2F` slab is at **`Z = +4.55 m`** (strictly inside `M2` west of `U = -2.46 m`, below `F2` `+4.83 m` sills), `Holloway Gymnasium` (`Belin Court`) occupies the full `37.98 × 52.78 m` eastern block (`U = -2.46..+35.52 m`) with zero `2F` slab, and `1F` academic zones (`Vanguard`, `Open Study`, `Group Study`, `Tutoring`, `Dividable Classroom`, `Newell`, `West Perimeter Corridor`) follow the exact `±0.15 m` georegistered `Exhibit A` coordinates in [`interior_layout.md`](interior_layout.md).
- [ ] **D12 (LOW-MEDIUM — Custom Property `building_id` & Scene Hygiene):**
  - *Baseline defect:* Custom property `asset['building_id']` on `Asset_brees_student_athletic_academic_center` still read `'massing_drew_and_brittany_brees_student_athletic_academic_center_bres_da89033'`, and there was no `AssetRoot` empty parent at identity transform (`objects sat in subcollections Structure / Facade_Details / Schematic_Interior`).
  - *Second-pass rule (`AGENT_BRIEF.md` section 5):* Ensure `AssetRoot` at `(0,0,0)` identity transform parents all asset objects inside `Asset_brees_student_athletic_academic_center`, set `building_id = 'brees_student_athletic_academic_center'`, keep 0 external images/libraries, and keep all geometry at `Z >= 0.00 m` (`baseline had local Z min = -0.075 m`).

# Coverage Matrix: `brees_student_athletic_academic_center` (Second Pass, 2026-12-09)

**Legend**

| Mark | Meaning |
| :---: | :--- |
| **M** | Measured (Purdue GIS `FID 255`, 2018 USGS/Indiana QL2 LiDAR, 2023 3-in orthophoto, brick-course photogrammetry, or calibrated `Exhibit A` CAD plan) |
| **P** | Photographed as built (official Purdue, Wikimedia CC BY-SA, Mahlmann aerial, HNTB, or Garmong CMc photography) |
| **T** | Authoritative Purdue text/venue/BEP record (dimensions, room IDs, entrance function, renovation history) |
| **E** | Estimate / architectural inference where direct visual proof is occluded |
| **—** | Not covered by that source class |

Source IDs (`S01–S11`) are indexed with SHA-256 hashes and provenance in [`audit/brees_student_athletic_academic_center/second_pass/reference_index.json`](../../../../audit/brees_student_athletic_academic_center/second_pass/reference_index.json).

---

## 1. Exterior Faces, Massing, and Signature Details

| Exterior Face or Feature | GIS (`FID 255`) | 2018 LiDAR (`S05`) | 2023 3-in Ortho & Esri (`S03, S04`) | Calibrated 2018 Plan (`S07`) | Exterior Photos & Obliques (`S01, S02, S06`) | Overall Status & Precision |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **26-vertex footprint & `+2.735°` rectilinear bearing** | **M** | **M** | **M** | **M** (`1F` West/North) | **P** (`S06A–C`) | **Verified (`±0.05–0.15 m`)** |
| **3-tier roof heights (`+4.65m`, `+9.05m`, `+14.16m`) & parapets (`+5.02m`, `+9.49m`, `+14.67m`)** | `R=47.6ft` | **M** (`118k` pts) | **M** (shadow/coping) | — | **P** (`S01, S06A–C`) | **Measured (`±0.08 m` vertical)** |
| **West 2-story Brees facade (`E22: V22->V23`): brick, `16-rib` bronze fascia, notched lintel hoods, paired/single slit windows** | **M** (`41.18 m`) | **M** (berm & parapet) | **M** (berm & wall line) | **M** (`0` N-2/3 `1F` windows) | **P + M** (`S01, S02, S06A–B`) | **Measured (`±0.02 m` brick-course module)** |
| **West signage (`DREW and BRITTANY BREES`), Boston ivy & `CHAMPIONS` banner (`E22`)** | — | — | **M** (berm extent) | — | **P + M** (`S01, S02, S06A`) | **Verified & calibrated on `E22`** |
| **NW `2F` walk-in vestibule (`V23..V00->V01`) off Wooden Dr** | **M** (`3.26×3.67 m`) | **M** (`+5.08m` walk, `+9.49m` top) | **M** (sidewalk lead) | **M** (`NW Stair` core) | **P** (`S06A` upper walls; door **E**) | **Massing/walk M; door mullions E** |
| **West 1-story SW Guest/Recruit wing (`E20: V20->V21`)** | **M** (`16.32 m`) | **M** (`+4.62/+5.02 m`) | **M** (plaza walk) | — | **P** (`S06A–C`: recessed entry bay) + **T** | **Massing & recessed entry P/M** |
| **North 2-story Brees wall (`E01: V01->V02`)** | **M** (`19.70 m`) | **M** (`+3.75m` berm, `+9.49m` top) | **M** | **M** (`1F` windowless) | **P** (`S06A`, partly tree-screened) | **`1F` M; `2F` 2–3 slit bays P/E (`Gap G2`)** |
| **North 1-story Entry Vestibule (`V02..V05`) + `3.0×3.8m` barrel canopy** | **M** (`9.69×4.73 m`) | **M** (`+4.67m` roof, `+4.1m` canopy) | **M** (canopy & walk) | **M** (N double + E single doors) | **P** (interior door `S08A`; ext trees `S06A`) | **Footprint, canopy & doors M (`Gap G2`)** |
| **Holloway North High-Bay wall (`E05: V05->V06`) & 2 double exit doors** | **M** (`37.98 m`) | **M** (`+14.67 m`) | **M** | **M** (2 double exit doors at W end) | **P** (`S06A` upper; `S11` int windowless) | **Verified (`±0.15 m`)** |
| **Holloway East High-Bay wall (`E06: V06->V07`) & SE Weist Plaza Fan Entrance (`E07: V07->V08`)** | **M** (`52.78 m` & `13.02 m`) | **M** (`+14.67 m`) | **M** (concourse & Weist radials) | — | **P** (`S06D` plaza, `S11` int solid brick) + **T** | **Upper wall M/P; SE & E doors E (`Gap G1`)** |
| **South 1-story concourse (`E11–E19: V11..V20`) & Mackey SE interface (`V08..V11`)** | **M** | **M** (`+4.62/+5.02 m`) | **M** (recessed `V15->V16` walk) | — (`crops at V=-17.3m`) | **P** (`S06B–C` west bays `V16..V20`) | **West bays & plinth/fascia P/M; `V11->V12` E (`Gap G3`)** |
| **Holloway 2 barrel rooftop exhaust penthouses (`+16.80 m`) & Brees SW L-ducts (`+10.0 m`)** | — | **M** (exact `UV` & `Z`) | **M** (`3-in` planform) | — | **P** (`S06A` barrel profile & white louvers) | **Measured & photographed (`±0.15 m`)** |

---

## 2. Interior Spaces, Finishes, and Glazing-Visibility Block

| Interior Space or Element | Floor / `Z` (m) | 2018 BoT Plan (`S07`) | Interior Photos (`S08–S11`) | Purdue Text / BEP / LiDAR (`S05, T`) | Glazing Visibility from Exterior | Overall Status |
| :--- | :---: | :---: | :---: | :---: | :--- | :--- |
| **Floor count (`2` levels on W, `1` on N/S aprons, `1` high-bay on E) & `Z=0.00 / +4.55 m` slabs** | `1F` (`0.00`), `2F` (`+4.55`) | **M** (`1F` + 2 stairs) | **P** (`S08–S11`) | **M + T** (`FID 255 SB=0, B=0`, `S05`, BEP) | Zero slab-across-window conflict (`F2` sill `+4.83 m`) | **Measured (`±0.10 m`)** |
| **`1F` Entry / Mentor Lockers Vestibule (`469 SF`)** | `1F` (`0.00..+1.65`) | **M** (`V02..V05`) | **P** (`S08A` inner glazed door) | **T** (`ps_beneath_surface.txt`) | **Visible** through North `V03->V04` & `V04->V05` doors | **Plan + Photo verified** |
| **`1F` Vanguard Study Hall (`2,442 SF`) & `Office / Learning Specialist` (`149 + 170 SF`)** | `1F` (`0.00`, ceiling `2.58/2.82`) | **M** (`U=[-12.4,-2.75]`) | **P** (`S08A–B`: curved sofa, carrels, Old Gold wall, linear LEDs) | **T** (`2018 BoT PDF`, `Garmong`) | Indirect warm glow through North vestibule doors (`S08A`) | **Plan + Photo verified** |
| **`1F` Open Study Area (`1,055 SF`) & `iTAP Video` (`198 SF`)** | `1F` (`0.00`) | **M** (`U=[-21.7,-12.4]`) | **P** (`S08C`: Old Gold TV wall, booths, plank carpet) | **T** | Windowless (`north hillside berm`) | **Plan + Photo verified** |
| **`1F` Group Study Suite (`8 rooms`, `97–256 SF`) & Corridor** | `1F` (`0.00`) | **M** | **P** (`S09A–B`: black glass storefronts, dual-monitor desks) | **T** (`includes C.A.V.E.`) | Windowless interior core | **Plan + Photo verified** |
| **`1F` Tutoring (`813 SF`, `20 spaces`), Restrooms (`233+209 SF`) & West Perimeter Corridor (`2.68 m` wide)** | `1F` (`0.00`) | **M** | — (matches `S08/S09` palette) | **T** | **West Perimeter Corridor visible** dimly through West `F1` slit pair (`V=-4.35/-5.67m`) | **Plan M; finishes matched** |
| **`1F` Dividable Flexible Classroom (`470 + 740 = 1,210 SF`, `46–60` seats)** | `1F` (`0.00`, `2.82` ACT) | **M** (`operable partition`) | **P** (`S10A`: stacked grey accordion wall, hex tables, dual TVs) | **T** (`Populous` highlight) | Windowless interior bay | **Plan + Photo verified** |
| **`1F` Newell Training Room (`1,091 SF` + Hydro + Office `137` + Exam `97 SF`)** | `1F` (`0.00`) | **M** | — | **T** (`2018 BoT PDF`) | Separated from West `F1` slits by `2.68 m` West Corridor | **Plan M; finishes E** |
| **`1F` Unrenovated South/SW Concourse (`Volleyball & Wrestling Locker Suites`, Guest Lobby)** | `1F` (`0.00`) | Edge only (`EXISTING`) | — | **T** (`ps_holloway.txt` 2012 suite) | Vestibule backing visible behind SW `V20->V21`, S `V15->V16` & SE `V07->V08` doors | **Program T; partitions E** |
| **`2F` Brees Academic Performance Center (`5,350+ SF`: Drew Brees Lounge, `Rm 230` 74-seat Ribnek Lab, `Rm 240` Student Services)** | `2F` (`+4.55`, `2.68` ACT) | Stairs only (`NW, SW`) | **P** (`S10B`: Drew Brees `#15` mural, wood bar tables, `2×4` ACT) | **T** (`ps_brees_acad.txt`, BEP `BRES 240`) | **Advising/study bays visible** through West & North `F2` slit windows (`S01`) | **Program & lounge P/T; room walls E (`Gap G4`)** |
| **Holloway Gymnasium (`Belin Court`, `2,288` bleachers, brick walls, trusses, scoreboard)** | `1F` (`0.00..+14.16`) | **M** (west wall, cols, N exits, wrestling circles) | **P** (`S11`: maple court, black bleachers, tan trusses, banners) | **M + T** (`S05`, `ps_holloway.txt`) | Windowless bowl (faint lobby backing behind N/SE exit doors) | **Measured + Photo verified** |

# Helen R. Johnson Hall of Nursing (JNSN) — Second-Pass Construction Dossier (Exterior + Interior)

**Queue rank:** 50 · **Stable asset ID:** `massing_johnson_hall_of_nursing_jnsn_823fca7` · **Model owner:** Rossen · **Mode:** `exterior + interior` (`AGENT.md` 10/10 target)  
**Updated:** 2026-12-09 (interior layout & `PID 14397` CAD extension added to 2026-12-08 exterior brief) · **Status:** **Build-ready exterior + interior specification** (see [`interior_layout.md`](interior_layout.md) for full interior architecture).  
**Phase:** Research lead pass (`AGENT_BRIEF.md` §1.7 & §6; `SESSION_2026-12-08.md` §C). No `.blend`, builder, placement, or master files touched.

---

## 1. Identity, Architect, and Resolved 2026 Standing Status

- **Official Name & Code:** **Helen R. Johnson Hall of Nursing (`JNSN`)**, Building `#1134`, Purdue GIS `BuildingShapes` **FID 218**, **502 N. University Street**, West Lafayette, IN 47907.
- **Architect & Dates:** Designed by **Scholer Corporation** (Lafayette, IN); constructed **1975–1977** (occupied autumn 1977, dedicated October 2, 1977 as the *Nursing and Allied Health Sciences Building*); renamed in 1990/1991 for founding nursing department head Helen R. Johnson (`HIST_DB_58`).
- **Architectural Vocabulary:** Late-Modernist / Brutalist institutional composition characteristic of Scholer's mid-1970s Purdue work (compare Class of 1950 Lecture Hall): a crisp **white/cream exposed-aggregate architectural precast concrete 2nd-floor box** punctuated by closely spaced beveled vertical precast fins and recessed dark-bronze fixed windows, **cantilevered** over a shadowed, recessed **dark red-russet running-bond brick 1st floor** and deep corner entrance loggias, and anchored at its NW and SE ends by **two higher, nearly windowless full-height red-russet brick service/stair cores**.
- **Lifecycle Ambiguity Resolved (Standing & Active in 2026):** The 2026-10-30 provisional dossier noted that 2023 CHE authorization planned eventual demolition of JNSN and that ECN webcams (`cam87`, `cam92`) showed the new Nursing & Pharmacy Education Building nearing completion. Multi-source verification proves:
  1. The new **Darr-Chaney Hall of Pharmacy and Dauch Hall of Nursing** is located ~600 m SW at Mitch Daniels Blvd & Russell St (scheduled for Jan 2027 completion), **not** on FID 218.
  2. Official 2023 3-inch leaf-off orthophotography (`ORTHO23_SSW` / live Esri World Imagery `z20`) and Purdue Office of Emergency Preparedness's live **JNSN Building Emergency Plan (`OEP_BEP_2026`, Revision Date `03/23/2026`)** confirm **legacy JNSN at 502 N. University St remains intact, standing, and actively occupied throughout 2026**. Model the standing legacy building shell on FID 218.

---

## 2. Coordinate Convention & Authoritative 12-Segment Footprint (`FID 218`)

- **Direct Campus-World Frame (`placement_origin_xy_m: null`):** Unlike origin-centered assets, `massing_johnson_hall_of_nursing_jnsn_823fca7` stores geometry directly in **Purdue campus-world coordinates** (`+X` East, `+Y` North, `Z = 0.00 m` at local median grade `189.851 m NAVD88 = 622.87 ftUS`):
  $$X = (\text{lon} + 86.9137) \times 111412.84 \cos(40.4274^\circ), \qquad Y = (\text{lat} - 40.4274) \times 111040.0$$
- **`sp_render.py` Ground-Plane Rule (`z >= 0.00 m`):** `sp_render.py` places `SP_Ground` at `min_z` of the mesh. **Never place any mesh vertex below `z = 0.00 m`**; model exterior sunken stairwell/courtyard perimeter curbs at `z >= 0.00 m` with dark horizontal void caps at `z = 0.01–0.03 m`.
- **Plan Bounds & Orientation:** `X ∈ [-176.384, -133.981]` (`42.403 m`), `Y ∈ [201.421, 244.141]` (`42.720 m`), shoelace area **`984.01 m²` (`10,591.8 sq ft`)**, matching GIS `GIS_AREA = 10,597.06 sq ft` (`Shape__Area = 1701.02` is a Web Mercator distortion artifact and is ignored). Building principal axes are rotated **`39.2°` W of N** (`long axis azimuth = 320.8° NW / 140.8° SE`; `cross axis = 50.8° NE / 230.8° SW`).
- **Outer Envelope Interpretation:** FID 218 represents the **outer 2nd-floor precast face** on `Seg 0, 1, 5, 6, 7, 11` and the **full-height brick core outer face** on `Seg 2, 3, 4` (NW core) and `Seg 8, 9, 10` (SE core). Cross-check against `OSM_117146488` (`1005.86 m²`) confirms agreement within `0.88 m`, with OSM's extra 4 vertices on `Seg 7` capturing the `4.42 × 2.62 m` exterior sunken basement stairwell.

| Seg | Start -> End (`CW`) | Start `(X, Y)` (m) | End `(X, Y)` (m) | Length (m) | Outward Normal | Envelope Zone |
| --- | --- | --- | --- | --- | --- | --- |
| **`Seg 0`** | `V0 -> V1` | `(-157.852, 203.689)` | `(-176.384, 226.407)` | **`29.318`** | `230.8°` (SW) | Precast L2 (`16 bays`) over recessed L1 brick + `V1` loggia |
| **`Seg 1`** | `V1 -> V2` | `(-176.384, 226.407)` | `(-170.266, 231.404)` | **`7.899`** | `320.8°` (NW) | Precast L2 (`4 bays`) over deep West Entrance Loggia (`JNSN1`) |
| **`Seg 2`** | `V2 -> V3` | `(-170.266, 231.404)` | `(-171.865, 233.363)` | **`2.529`** | `230.8°` (SW) | NW Brick Core SW step-out cheek (full-height brick) |
| **`Seg 3`** | `V3 -> V4` | `(-171.865, 233.363)` | `(-158.668, 244.141)` | **`17.038`** | `320.8°` (NW) | NW Brick Core end wall (full-height brick) |
| **`Seg 4`** | `V4 -> V5` | `(-158.668, 244.141)` | `(-155.167, 239.845)` | **`5.542`** | `50.8°` (NE) | NW Brick Core NE cheek (full-height brick, `1` L2 window) |
| **`Seg 5`** | `V5 -> V6` | `(-155.167, 239.845)` | `(-152.552, 241.980)` | **`3.376`** | `320.8°` (NW) | Precast L2 return (`2 bays`) + sunken basement stairwell curb |
| **`Seg 6`** | `V6 -> V7` | `(-152.552, 241.980)` | `(-133.981, 219.210)` | **`29.383`** | `50.8°` (NE) | Precast L2 (`16 bays`) over recessed L1 brick + `V7` loggia |
| **`Seg 7`** | `V7 -> V8` | `(-133.981, 219.210)` | `(-140.123, 214.192)` | **`7.931`** | `140.8°` (SE) | Precast L2 (`4 bays`) over East Entrance Loggia (`JNSN2`) + stair |
| **`Seg 8`** | `V8 -> V9` | `(-140.123, 214.192)` | `(-138.473, 212.168)` | **`2.612`** | `50.8°` (NE) | SE Brick Core NE step-out cheek (full-height solid brick) |
| **`Seg 9`** | `V9 -> V10` | `(-138.473, 212.168)` | `(-151.633, 201.421)` | **`16.990`** | `140.8°` (SE) | SE Brick Core end wall + `5.2 × 3.2 m` brick sunken courtyard |
| **`Seg 10`** | `V10 -> V11` | `(-151.633, 201.421)` | `(-155.228, 205.829)` | **`5.689`** | `230.8°` (SW) | SE Brick Core SW cheek (`1` L2 window + `3` L1 slit windows) |
| **`Seg 11`** | `V11 -> V0` | `(-155.228, 205.829)` | `(-157.852, 203.689)` | **`3.387`** | `140.8°` (SE) | Precast L2 return (`2 bays`) over recessed L1 brick alcove |

---

## 3. Floor Structure & LiDAR-Calibrated Vertical Datums

- **Three Total Floors = Basement + 1st Floor + 2nd Floor:** `OEP_BEP_2026`, `WB09_LOBBY_SIGN`, and Purdue GIS (`GSF = 30,503 sq ft` across `10,592 sq ft` plan = `2.88×`; `F01 = 12.7 ft [3.87 m]`, `F02 = 25.4 ft [7.74 m]`, `F03 = 0`) confirm **only 2 stories rise above grade**, over a full below-grade Basement (`z ≈ -4.02 m` at `Seg 7` exterior stair bottom in `LIDAR18`).
- **Surrounding Grade Flatness (`LIDAR18`, `cls=2`, 5–12 m buffer, `n = 1,948`):** Median `189.851 m NAVD88` (`z = 0.00 m`); side-by-side medians vary by less than `±0.10 m` (`-0.06 m` SE turnaround, `+0.02 m` SW walk, `+0.12 m` NW lawn). Model site apron flat at `z = 0.00 m`.

| Datum / Architectural Feature | Elevation `z` (m) | Basis & Verification |
| --- | --- | --- |
| **Local surrounding grade / entrance walks** | **`0.000`** | `LIDAR18` `cls=2` median `189.851 m NAVD88` (`622.87 ftUS`) |
| **1st-floor slit-window sill / recessed brick dado top** | **`0.75`** `[Est. ±0.08]` | Course & pixel proportion on `LOCALIST_SSW` (`Seg 10` & `Seg 0` dado panels) |
| **SE sunken-courtyard brick enclosure wall + coping** | **`1.85`** (`1.75` brick + `0.10` cap) | `LIDAR18` returns `1.85–2.02 m` on `Seg 9` courtyard wall + `LOCALIST_SSW` |
| **Brick core tall vertical soldier-course belt** | **`2.85 – 3.15`** (`0.30 m` tall) | `LOCALIST_SSW` (`Seg 10` & `Seg 9`); aligns at top with precast cantilever soffit |
| **1st-floor clear head / 2nd-floor precast soffit** | **`3.15`** `[Est. ±0.10]` | Pixel calibration on `LOCALIST_SSW` (`z = 0.00..8.55 m` at `V0`) & `WB03_W_CORNER` |
| **Precast vertical fin 45° beveled undercut base** | **`3.30`** (`+0.15 m` above soffit) | `LOCALIST_SSW` & `WB03_W_CORNER`: fins stop ~`0.15 m` above soffit with 45° chamfer |
| **2nd-floor window sill (precast box & brick cores)** | **`4.95`** `[Est. ±0.10]` | `LOCALIST_SSW`: window sill aligns across `Seg 0`, `Seg 11`, `Seg 10`, and `Seg 9` |
| **2nd-floor window head / top of vertical precast fins** | **`5.83`** (`0.88 m` window height) | `LOCALIST_SSW` & `WB03_W_CORNER`: fins terminate flush under upper spandrel at head |
| **Main flat interior roof membrane (`TPO/PVC`)** | **`8.135`** | **Measured (`LIDAR18`):** 3 m eroded interior median `8.135 m` (`p10 = 8.096 m` sumps, `p90 = 8.172 m`, `n = 2,497`) |
| **2nd-floor precast concrete fascia / parapet top** | **`8.55`** (`+0.415 m` parapet) | **Measured (`LIDAR18`):** perimeter `p90 = 8.50–8.59 m` along `Seg 0, 1, 6, 7, 11` |
| **NW & SE red-brick core parapet tops** | **`8.95`** (`+0.815 m` above roof) | **Measured (`LIDAR18`):** `p75 = 8.91–8.95 m`, `p90 = 8.96–9.04 m` on `Seg 2–4` & `Seg 8–10`; `+0.40 m` step above precast verified in `LOCALIST_SSW` & `EA2613` |
| **SE-central rooftop RTU & spun-aluminum exhaust fan** | **`9.05 – 9.15`** (`+0.91–1.01 m`) | **Measured (`LIDAR18`):** cluster at `(-149.2, 212.3)` reaches `8.82–9.15 m` |

---

## 4. Per-Face & Per-Floor Opening Schedule (`Seg 0` – `Seg 11`)

### Precast Curtain-Box Module (applies to `Seg 0, 1, 5, 6, 7, 11`, `z = 3.15–8.55 m`)
- **Panel Pitch:** **`1.764 m`** center-to-center (`16 × 1.7636 m = 28.218 m` + `2 × 0.550 m` corner piers = **`29.318 m`** on `Seg 0`; `4 × 1.764 m = 7.056 m` + `0.55 m` corner pier + `0.30 m` brick-junction margin = **`7.906 m`** on `Seg 1` & `Seg 7`; `2 × 1.42 m`–`1.50 m` bays + `0.55 m` corner pier = **`3.38 m`** on `Seg 11` & `Seg 5`).
- **Fin & Window Geometry:** At each bay boundary stands a **`0.18 m` wide × `0.25 m` projecting vertical precast fin** spanning **`z = 3.30 m` to `z = 5.83 m`** (45° undercut bevel from `z = 3.30` to `3.55 m`; subtle centerline panel joint down each fin). Between adjacent fins: flush lower spandrel (`z = 3.15–4.95 m`, recessed `0.25 m` behind fin nose), **recessed dark-bronze anodized aluminum fixed single-pane window (`sill z = 4.95 m, head z = 5.83 m`, glass set `~0.12 m` behind spandrel face = `~0.37 m` behind fin nose, frame width `0.06 m`)**, and a tall **flush upper precast fascia (`z = 5.83–8.55 m`)** divided only by `0.015 m` vertical panel joints every `1.764 m` up to a thin `0.05 m` cap seam.

| Segment | 2nd Floor (`z = 3.15–8.55 / 8.95 m`) | 1st Floor & Attached Grade Features (`z = 0.00–3.15 m`) |
| --- | --- | --- |
| **`Seg 0` (`29.32 m` SW)** | **Verified (`LOCALIST_SSW` homography + `ORTHO23`):** `0.55 m` flush precast pier at `V1` + **17 beveled fins framing 16 dark-bronze fixed windows** (Bays 1–16, NW->SE) + `0.55 m` pier at `V0`. | **Verified (`LOCALIST_SSW` shadow lift + `WB02` + `WB03`):** At `V1` (under Bays 1–2, `u = 0.0..3.8 m`): **`0.65 × 0.65 m` freestanding red-brick corner column** with open covered corner passage into West Loggia. From `u = 3.8 m` to `28.67 m` (Bays 3–16): red-brick running-bond wall recessed **`0.65 m`** behind precast face, containing **4 groups of tall narrow vertical slit windows** (`0.38 m` wide × `2.35 m` tall, `z = 0.75–3.10 m`, `0.28 m` brick mullions, recessed brick dado panels `z = 0.00–0.75 m`) at **Bays 4–5 (3 slits)**, **Bays 6–7 (3 slits)**, **Bays 9–10 (3 slits)**, and **Bays 12–13 (3 slits)**; Bays 14–16 solid brick to `0.65 m` inside `V0`. |
| **`Seg 1` (`7.90 m` NW-W)** | **Verified (`WB01_WSW`, `WB03`):** `0.55 m` corner pier at `V1` + **5 beveled fins framing 4 dark-bronze windows** + `0.30 m` margin into `V2` brick cheek. | **Verified (`WB01`, `WB03`, `GIS_ADA` `JNSN1`, `WB07`):** Deep (**`~3.2 m` setback**) covered **West Entrance Loggia** behind `V1` brick column under flat light-grey/white concrete soffit (`z = 3.15 m`). Back wall (`parallel to Seg 1`) carries dark-bronze aluminum glazed **double entrance doors + sidelights/transom** (`JNSN1` at `(-167.86, 228.74)`). |
| **`Seg 2` (`2.53 m` SW)** | **Verified (`ORTHO23`, `WB01`):** Full-height (`z = 8.95 m`) solid red-russet brick step-out cheek; soldier belt `z = 2.85–3.15 m`. | Solid red-russet brick cheek (no openings observed). |
| **`Seg 3` (`17.04 m` NW)** | **Gap (`D9` L2 only):** Full-height (`z = 8.95 m`) red-russet brick core end wall with continuous soldier belt (`z = 2.85–3.15 m`). L2 openings unseen due to ortho tilt & tree/shelter cover; keep solid brick (or optional `[Est.]` single corner stair window matching `Seg 9`). | **Verified (`PLAN_2014_PID14397_CAD`):** Vector architectural CAD plan proves `Seg 3` Level 1 is **100% solid windowless brick (`0` doors, `0` windows)**, corroborating `OEP_BEP_2026` & `GIS_ADA_2026`. |
| **`Seg 4` (`5.54 m` NE)** | **Verified (`ORTHO13_NE`):** Full-height (`z = 8.95 m`) brick cheek with **1 horizontal L2 dark-bronze window** (`~1.65 × 0.88 m`, sill `z = 4.95 m`) centered ~`2.2 m` SE of `V4` (rotational twin of `Seg 10`). | Brick cheek with soldier belt (`z = 2.85–3.15 m`); **`3` vertical L1 slit windows** `[Est. matching rotational twin Seg 10]` or conservative solid brick behind `Seg 5` stairwell curb. |
| **`Seg 5` (`3.38 m` NW-N)** | **Verified (`ORTHO13_NE` plan/coping + `Seg 11` module):** White precast L2 return (`z = 3.15–8.55 m`) with **3 fins framing 2 dark-bronze windows** + `0.55 m` pier at `V6`. | Recessed L1 brick return (`0.65 m` setback); in front of `Seg 5` (abutting `Seg 4`) sits a **`3.2 × 2.2 m` exterior sunken concrete basement stairwell curb** (`z = 0.00–0.45 m`, dark cap at `z = 0.02 m`). |
| **`Seg 6` (`29.38 m` NE)** | **Verified (`ORTHO13_NE`, `DERIVED_16BAY`):** `0.55 m` corner pier at `V6` + **17 beveled fins (`F1..F17` directly counted) framing 16 dark-bronze windows** + `0.55 m` pier at `V7`. | **Verified (`PLAN_2014_PID14397_CAD` + `ORTHO13_NE`):** At `V7` (SE end): corner brick piers opening into East Entrance Loggia (`JNSN2`). Along recessed NE brick wall: **12 narrow vertical slit windows arranged in 4 symmetric triplets (`3+3+3+3`)** mirroring `Seg 0` (`3` in Sim Lab 3, `1+2` in Control 2 Stor/Sim Lab 4, `2+1` in Sim Lab 5/Control 3 Stor, `3` in Home Sim Lab). |
| **`Seg 7` (`7.93 m` SE-E)** | **Verified (`EA2613_SSE_AERIAL` + `WB00`):** `0.55 m` corner pier at `V7` + **5 beveled fins framing 4 dark-bronze windows** + `0.30 m` return into `V8` brick cheek. | **Verified (`WB00`, `ORTHO13_NE`, `OSM`, `GIS_ADA` `JNSN2`):** Deep (`~3.2 m`) covered **East Entrance Loggia** behind `V7` brick column; dark-bronze glazed double doors (`JNSN2` at `(-142.23, 217.38)`) in SW half. Outside NE half (`near V7`, projecting `2.6 m` SE × `4.4 m` SW): **exterior sunken basement stairwell** enclosed by `~1.05 m` brick/concrete cheek wall (`z = 0.00–1.05 m`, dark void cap at `z = 0.02 m`). |
| **`Seg 8` (`2.61 m` NE)** | **Verified (`ORTHO13_NE`, `EA2613`, `WB00`):** Full-height (`z = 8.95 m`) solid red-russet brick cheek. | Solid red-russet brick cheek with soldier belt (`z = 2.85–3.15 m`). |
| **`Seg 9` (`16.99 m` SE)** | **Verified (`LOCALIST_SSW`, `WB00`, `EA2613`):** Full-height (`z = 8.95 m`) red-russet brick wall. At `1.9–2.9 m` NE of `V10`: **1 small near-square dark-bronze window (`1.00 × 0.88 m`, sill `z = 4.95 m`, brick soldier lintel)**. From `2.9–16.99 m`: **unbroken solid brick** with vertical expansion joints at `~5.5 m` and `~11.5 m`. | **Verified (`LOCALIST_SSW`, `ORTHO13/23`, `GIS_ADA` `JNSN3`):** Continuous soldier belt (`z = 2.85–3.15 m`). At `1.6–3.4 m` NE of `V10`: **3 narrow vertical slit windows** (`0.35 m` wide, `z = 0.75–2.85 m`). At `5.0–10.2 m` NE of `V10`: **`5.2 m` wide × `3.2 m` projecting sunken courtyard enclosure** bounded by **`1.85 m` tall red-brick wall** with `0.10 m` pale limestone/precast coping; on main wall behind courtyard: recessed service/ADA entry alcove (`JNSN3`), pale concrete lintel panel, and 2 dark rectangular wall-pack lights (`z ≈ 2.6 m`). Remaining NE span (`10.2–16.99 m`): solid brick with small white building plaque near `V9`. |
| **`Seg 10` (`5.69 m` SW)** | **Verified (`LOCALIST_SSW`):** Full-height (`z = 8.95 m`) red-russet brick cheek; **1 horizontal dark-bronze single-pane window (`1.65 × 0.88 m`, sill `z = 4.95 m`, brick soldier lintel)** centered at `1.85–3.50 m` NW of `V10`. | **Verified (`LOCALIST_SSW`):** Continuous `0.30 m` soldier belt (`z = 2.85–3.15 m`); directly below L2 window (`1.75–3.45 m` NW of `V10`): **3 tall vertical slit windows (`0.38 m` wide × `2.10 m` tall, `z = 0.75–2.85 m`, `0.28 m` brick mullions)** above 3 recessed vertical brick sill panels (`z = 0.00–0.75 m`, inset `0.05 m`). |
| **`Seg 11` (`3.39 m` SE-S)** | **Verified (`LOCALIST_SSW`):** White precast L2 return (`z = 3.15–8.55 m`): `0.55 m` corner pier at `V0` + **3 beveled fins framing 2 dark-bronze windows** (`~1.20 × 0.88 m` each) + tight return into `Seg 10` brick at `V11`. | **Verified (`LOCALIST_SSW`):** Recessed L1 red-brick wall (`0.65 m` setback behind `Seg 11` face, turning corner `0.65 m` inside `V0`) with a `~0.55 m` wide dark recessed vertical window/alcove slot immediately adjacent to `V11`. |

---

## 5. Defining Profiles, Depths, Roof Plant, and Attached Site Enclosures

### 5.1 Precast Concrete Curtain-Box Profile (`Seg 0, 1, 5, 6, 7, 11`)
- **Cantilever Overhang & Soffit (`z = 3.15 m`):** Along `Seg 0` (Bays 3–16), `Seg 6` (Bays 1–14), `Seg 11`, and `Seg 5`, the 2nd-floor precast spandrel cantilevers **`0.65 m`** proud of the recessed 1st-floor brick wall, forming a continuous horizontal flat concrete soffit at `z = 3.15 m`.
- **Corner Entrance Loggias (`V1` West & `V7` East):**
  - **West Loggia (`JNSN1`, under `Seg 1` and Bays 1–2 of `Seg 0`):** A freestanding **`0.65 × 0.65 m` square red-russet brick column** (`z = 0.00–3.15 m`) stands flush inside the outer corner `V1`. Behind `Seg 1`, the 1st-floor entrance wall (`glazed dark-bronze aluminum double doors + sidelights/transom`) is recessed **`~3.2 m` SE** of `Seg 1`, creating a covered `~7.9 × 3.2 m` corner porch open on both `Seg 1` and Bays 1–2 (`~3.8 m`) of `Seg 0`.
  - **East Loggia (`JNSN2`, under `Seg 7` and Bays 15–16 of `Seg 6`):** Rotational counterpart at `V7` with a **`0.65 × 0.65 m` square red-russet brick column** at `V7` and a **`~3.2 m` NW setback** behind `Seg 7` to the recessed East double entrance doors (`JNSN2` in the SW half near `V8`).
- **Vertical Precast Fins (`z = 3.30–5.83 m`):** Width **`0.18 m`**, outward projection **`0.25 m`** ahead of the flush spandrel/fascia face (`FID 218` line = flush fascia plane; fins project `+0.25 m` outward, or `FID 218` = fin nose with fascia `-0.25 m` inward — keep outer envelope tightly within `±0.20 m` of `FID 218`). Bottom `0.25 m` (`z = 3.30–3.55 m`) tapers back at **45°** (`WB03_W_CORNER`, `LOCALIST_SSW`). Top terminates squarely under the flush upper fascia at `z = 5.83 m`. Each fin has a `0.012 m` vertical panel-joint reveal down its centerline, continuing up the flush upper fascia (`z = 5.83–8.55 m`) to the parapet top.
- **2nd-Floor Recessed Windows (`z = 4.95–5.83 m`):** Clear frame opening **`~1.58 m` wide × `0.88 m` tall** on `Seg 0/6/1/7` (`~1.20 × 0.88 m` on `Seg 11/5`). Dark-bronze anodized aluminum perimeter frame (`0.06 m` face × `0.08 m` depth) set **`0.12 m` inward** from the flush precast spandrel plane, with a slightly sloped precast concrete sill (`0.05 m` tall).

### 5.2 Red-Brick Service/Stair Cores (`Seg 2–4` NW & `Seg 8–10` SE)
- **Masonry Relief:**
  - **Continuous Tall Soldier Belt (`z = 2.85–3.15 m`):** Vertical brick soldier course (`0.30 m` tall, flush or `+0.015 m` proud) wrapping all brick core faces and aligning at its top (`z = 3.15 m`) with the precast soffit (`LOCALIST_SSW`).
  - **1st-Floor Slit-Window Assemblies (`Seg 10`, `Seg 9`, `Seg 0`):** Narrow `0.38 m` wide fixed dark-bronze windows spanning `z = 0.75–2.85 m` (or `3.10 m` under the `Seg 0` soffit), separated by `0.28 m` (1.3-brick) running-bond piers; below each slit (`z = 0.00–0.75 m`) sits a **recessed brick dado panel** inset `0.05 m` behind the main wall face, capped by a brick rowlock sill (`LOCALIST_SSW`).
  - **2nd-Floor Core Windows (`Seg 10`, `Seg 9`, `Seg 4`):** Recessed `0.12 m` into brick wall (`sill z = 4.95 m, head z = 5.83 m`), topped by a `0.20 m` vertical brick soldier lintel (`z = 5.83–6.03 m`).
  - **U-Shaped Raised Roof Parapets (`z = 8.95 m`):** Double-wythe brick parapet walls (`~0.45 m` thick, capped with flush dark-brown/bronze or weathered stone coping) follow `Seg 2–3–4` (NW) and `Seg 8–9–10` (SE) AND **continue ~`2.4 m` inward across the roof** along the extensions of `Seg 2`/`Seg 4` and `Seg 8`/`Seg 10` past re-entrant corners `V2, V5, V8, V11` (`ORTHO13_NE`, `ORTHO23_SSW`, `LIDAR18`).

### 5.3 Roof Membrane, Internal Drains, and Mechanical Equipment (`z = 8.135–9.15 m`)
- **Flat Roof Plane (`z = 8.135 m`):** Light grey/off-white single-ply TPO/PVC membrane (`~0.415 m` below precast parapet top `8.55 m`, `~0.815 m` below brick core parapets `8.95 m`).
- **Six Internal Roof-Drain Sumps:** Arranged in a symmetrical **2 × 3 grid** parallel to the long walls (`~6 m` inside `Seg 0` and `Seg 6` at NW, center, and SE thirds; visible in `ORTHO13_NE`, `ORTHO18_NADIR`, `ORTHO23_SSW`; `LIDAR18` `p10 = 8.096 m`), each a shallow `~0.8 × 0.8 m` dark drain strainer recess.
- **SE-Central Curb-Mounted RTU / Exhaust Hood:** Centered at campus **`(-149.2, 212.3)`**, footprint **`3.2 m` (along NE-SW cross axis) × `1.8 m` (along NW-SE long axis)** rotated `39.2°` with the building; sheet-metal curb + ribbed top housing rising to **`z = 9.05 m`** (`LIDAR18` `8.82–9.15 m`).
- **Spun-Aluminum Round Exhaust Fan:** Centered at campus **`(-151.2, 212.4)`**, diameter **`0.90 m`**, mushroom dome top at **`z = 9.10 m`** (`ORTHO13_NE`, `LIDAR18`).
- **Plumbing / Fume Vent Stacks:** Small vertical pipes (`Ø 0.15–0.25 m`, `z ≈ 8.75 m`) near SE core **`(-147.5, 211.6)`** and NW core **`(-153.6, 238.5)`**.

### 5.4 Attached Grade Enclosures (`Model at z >= 0.00 m Only`)
1. **`Seg 9` SE Sunken Courtyard Enclosure (`JNSN3`):** Centered ~`7.6 m` NE of `V10` (`span 5.0–10.2 m` along `Seg 9`, projecting **`3.2 m` SE** toward turnaround; approx center `(-145.0, 204.5)`): **`0.30 m` thick red-russet brick perimeter wall rising to `z = 1.75 m`** topped by a **`0.10 m` pale limestone/precast coping (`z = 1.85 m`)**, enclosed by a `~1.0 m` tall U-shaped evergreen boxwood/yew hedge (`LOCALIST_SSW`, `ORTHO13/23`). Cap interior floor at `z = 0.02 m` in dark shadow-grey.
2. **`Seg 7` NE-Half Sunken Basement Stairwell Curb:** Outside the NE `4.4 m` of `Seg 7` (`from V7 SW-ward 4.4 m`, projecting **`2.6 m` SE**, matching `OSM_117146488`): **`0.25 m` thick red-brick/concrete cheek wall (`z = 0.00–1.05 m`, concrete cap)** seen in `WB00_JNSN1_ESE` and `ORTHO13_NE`, with a dark horizontal void cap at `z = 0.02 m`. Keep the SW `3.5 m` of `Seg 7` open at `z = 0.00 m` for the concrete ADA entrance walk (`JNSN2`).
3. **`Seg 5` NW Sunken Basement Areaway Curb:** Directly outside `Seg 5` along `Seg 4` (`~3.2 × 2.2 m`, center `(-154.6, 242.0)` in `ORTHO13_NE`): low **`0.25 m` wide concrete curb (`z = 0.00–0.40 m`)** with dark horizontal grating/void cap at `z = 0.02 m`.

---

## 6. Multi-View Material and Color Comparison

Colors were cross-checked across modern unfiltered daylight (`LOCALIST_SSW`), leaf-off aerials (`ORTHO13_NE`, `ORTHO23_SSW`), 2007 campus aerials (`EA2613`, `EA2617`), and 2001–2010 ground photos (`WB00..WB03`) so transient warm low-sun highlights (`Seg 9` morning sun in `LOCALIST_SSW`) and rainwater streaking (`Seg 0` upper fascia) are separated from intrinsic albedo:

| Material Zone | Direct Sun Sample (`sRGB`) | Open Sky Shade Sample (`sRGB`) | Recommended Albedo (`sRGB` / Hex) | Roughness / Metallic | Surface Notes |
| --- | --- | --- | --- | --- | --- |
| **Exposed-Aggregate Precast Concrete** (`Seg 0,1,5,6,7,11` L2 box & fins) | `(248, 238, 225)` on `Seg 11` (`LOCALIST`); bright cream-white in `WB03`, `EA2613` | `(152, 151, 147)` on weathered `Seg 0` (`LOCALIST`) | **`(214, 208, 198)` `#d6d0c6`** (warm off-white / light buff concrete with subtle rain-wash variation) | `Roughness 0.82`, `Metallic 0.0` | Fine exposed-aggregate matte finish; subtle vertical rain-streaking below parapet cap on `Seg 0`/`Seg 6` |
| **Red-Russet Running-Bond Brick** (NW/SE cores, recessed L1 walls, `V1`/`V7` columns, `Seg 9` courtyard) | `(215, 170, 140)` grazing sun on `Seg 9` (`LOCALIST`) | `(127, 92, 78)` open shade on `Seg 10` (`LOCALIST`); russet-brown in `WB01..03` | **`(138, 84, 68)` `#8a5444`** with `±15%` brick-to-brick russet/dark-header variation & warm buff-grey mortar `#9e9388` | `Roughness 0.86`, `Metallic 0.0` | Modular running bond (`~67.7 mm` course height); same brick family on cores, L1 recessed walls, columns, and courtyard wall |
| **Dark-Bronze Anodized Window & Door Frames** | `(72, 56, 46)` (`LOCALIST` `Seg 10`) | `(46, 38, 33)` (`LOCALIST` `Seg 11`, `WB03`) | **`(56, 45, 38)` `#382d26`** | `Roughness 0.42`, `Metallic 0.65` | 1970s dark architectural bronze aluminum mullions, frames, and entrance doors |
| **Architectural Tinted Glazing** (L2 rectangular panes & L1 vertical slits) | `(168, 166, 162)` sky reflection (`LOCALIST`) | `(32, 36, 38)` unlit interior transmission | **`(38, 44, 46)` `#262c2e`** (`IOR 1.50`, `Roughness 0.08`) | `Roughness 0.08`, `Specular 0.5` | Smoked bronze-grey insulated glass; avoid bright saturated cartoon blue (`r2` error) |
| **Courtyard Wall Coping & Lintel Panels** (`Seg 9`) | `(225, 216, 202)` (`LOCALIST`) | `(175, 170, 162)` (`ORTHO13`) | **`(206, 199, 188)` `#cec7bc`** | `Roughness 0.78`, `Metallic 0.0` | Pale limestone / smooth architectural precast concrete |
| **Flat Roof Membrane (`z = 8.135 m`)** | `(182, 181, 185)` (`ORTHO13`, `ORTHO23`) | — | **`(180, 180, 183)` `#b4b4b7`** | `Roughness 0.75`, `Metallic 0.0` | Light cool-grey weathered TPO/PVC single-ply membrane |
| **Rooftop RTU & Exhaust Dome** | `(198, 200, 204)` | — | **`(172, 176, 180)` `#acb0b4`** | `Roughness 0.45`, `Metallic 0.75` | Galvanized / spun-aluminum mechanical housings |

---

## 7. Full Interior Specification (`interior_layout.md`)

Because `AGENT.md` requires **both exterior and interior** 10/10 fidelity, full interior architectural evidence, calibrated room coordinates, material/lighting targets, and through-glazing visibility rules are documented in **[`interior_layout.md`](interior_layout.md)**:
- **Above-Grade Floors Modeled (`Z >= +0.02 m`):** **Level 1 (`1F`, `Z = +0.02..+2.88 m`)** is locked to sub-decimeter precision by two official Purdue floor plans (`PLAN_2014_PID14397_CAD` at `1/8" = 1'-0"` + `PLAN_2008_L1_GIF`), capturing the `4 × 3` structural column grid (`20'-0"/25'-0"/20'-0" × 20'-2"`), `JNSN1` West & `JNSN2` East brick/drywall lobbies, NW & SE dogleg stairwells, single Passenger Elevator, Main E–W Corridor (`2.17 m` wide), the `$1.0M` 2015 CNES suite (`6` hospital simulation labs, `3` one-way-mirror control rooms, *The Dr. Pamela Aaltonen Student Learning & Engagement Space*, `Collaboration Space`, `Break Area`, `IT Office`, `10-PC Computer Lab`, `Debriefing 1 & 2`, `134P`, `A/V Closet`), `109` Student Services, `117` Main Admin (`117B` Head's corner office), and restrooms. **Level 2 (`2F`, `Z = +3.45..+6.20 m`)** specifies mullion-locked perimeter faculty offices (`206–250` even, suites `226A–H`, `256A–H`), windowless central tornado-shelter rooms (`221` Graduate Student Office, `229` Conference Room, stacked 2-room `Women's Restroom`), and `Interaction Room` (`OEP_BEP_2026`, `NUR_DIR_2016_2017`, `NUR_GRAD_HANDBOOK_2022`).
- **Below-Grade Basement (`B002`, `B-5/B88` ex-NCFH, `B12` Sim Lab, `B21–B78`):** Fully documented in [`interior_layout.md` §2](interior_layout.md) and **excluded from 3D geometry below `Z = 0.00 m`** to preserve `sp_render.py` ground-plane elevation.

---

## 8. Explicit Remaining Gaps and Modeling Precautions

1. **`Seg 3` (`17.04 m` NW Brick Core Wall — L2 Upper Face Only):** `PLAN_2014_PID14397_CAD` resolves **Level 1** of `Seg 3` as 100% solid windowless brick (`0` doors, `0` windows), and `OEP_BEP_2026` confirms west-side basement rooms have no windows. Only the **2nd-floor** upper portion of `Seg 3` tilts away from all four off-nadir orthophotos (`2005–2023`); model `Seg 3` as full-height (`z = 8.95 m`) red-russet running-bond brick with the continuous `z = 2.85–3.15 m` soldier belt and no invented doorway (an optional single small corner stair window near `V4` matching `Seg 9` must be documented as `[Est.]` if included).
2. **Level 2 Interior Partition Sheet (`[Gap -> Est]` in `interior_layout.md` §4):** While Level 1 has exact CAD (`PID 14397`), Level 2 has no public CAD plan; partition positions are constrained by the fixed NW/SE stairs, SE elevator, stacked 2-room Women's Restroom, `OEP_BEP_2026` windowless core rooms (`221`, `229`), `NUR_DIR_2016_2017` room roster (`206–256H`), and the `1.764 m` precast window fins (never bisect a window pane; keep `2F` slab in `z = 3.15–3.45 m` and `2F` ACT ceiling at `z = 6.20 m`).
3. **Zero Negative-Z Geometry (`sp_render.py` Compatibility):** Keep all exterior and interior vertices at `z >= 0.00 m` (`1F` finished floor at `z = +0.02 m`); represent the `Seg 9` courtyard, `Seg 7` stairwell, and `Seg 5` stairwell via their above-grade curbs (`z = 0.00–1.85 / 1.05 / 0.40 m`) with dark void caps at `z = 0.02 m`.

---

## 9. Package Cross-Links & Retained 2026-10-30 Provenance

- **Second-pass source index & SHA-256 hashes:** [`audit/massing_johnson_hall_of_nursing_jnsn_823fca7/second_pass/reference_index.json`](../../../../audit/massing_johnson_hall_of_nursing_jnsn_823fca7/second_pass/reference_index.json) (27 permitted exterior + interior source snapshots/floor plans & verification sheets in `audit/massing_johnson_hall_of_nursing_jnsn_823fca7/second_pass/sources/` + 9 retained/metadata institutional records).
- **Companion second-pass files:** [`interior_layout.md`](interior_layout.md) · [`coverage_matrix.md`](coverage_matrix.md) · [`viewpoint_log.json`](viewpoint_log.json) · [`discrepancy_checklist.md`](discrepancy_checklist.md) · [`research_report.md`](research_report.md) · legacy checkpoint [`source_register.json`](source_register.json).
- **Retained 2026-10-30 Checkpoint Summary:** The October 30, 2026 checkpoint established the `FID 218` (`984.01 m²`) vs `OSM 117146488` (`1005.86 m²`, `0.876 m` Hausdorff) footprint validation, the `in2018_29951885_12.copc.laz` central roof median (`8.135 m` above `622.87 ftUS` median ground), the `HIST_DB_58` Scholer Corporation / 1975–77 / `30,503 GSF` institutional record, and separated the new Darr-Chaney/Dauch webcam frames (`P4a`, `P4b`) from legacy JNSN geometry. All 2026-10-30 gaps (`current standing lifecycle`, `West/East entrances`, `all-face bay counts`, `precast vs. brick material distribution`, and `stepped parapet/rooftop LiDAR segmentation`) are now resolved above except for the two minor occlusion items in Section 8.

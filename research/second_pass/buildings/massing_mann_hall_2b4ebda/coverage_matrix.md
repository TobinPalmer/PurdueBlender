# Exterior Evidence Coverage Matrix — `massing_mann_hall_2b4ebda`

- **Building:** Gerald D. and Edna E. Mann Hall (`MANN`, `203 S. Martin Jischke Drive`, GIS `FID 635` / SMAS `FID 687`)
- **Queue Rank / Mode:** Rank `156` · Mode `exterior_only`
- **Legend:**
  - `M` = **Measured** directly (`±0.03 m` horizontal from Purdue GIS `FID 635` / `FID 687`; `±0.05 m` vertical from `55,097`-pt 2018 3DEP QL2 LiDAR `L1` or `0.06773 m/course` brick ruler `P01`)
  - `V` = **Verified visually** (direct non-AI photographic or 3-inch orthophoto confirmation from distinct camera viewpoint)
  - `C` = **Corroborated** (oblique, planimetric `PLAN1`/`MAP1`, or interior-through-glazing confirmation `P05..P08`)
  - `E` = **Estimated** (bounded interpolation from adjacent measured architectural bays/datums; explicitly flagged in `README.md` §4 & §8)
  - `Q` = **Quarantined** (`purdue_official_mann_hall_photo.jpg` / `Mann-Building-Night.webp` and `Mann-Building-Purdue-University.webp` depict **other** Brenner Design buildings; `Mann-Building-PU.webp` is AI-upscaled — all excluded per Brief §6)

## 1. Per-Face & Per-Feature Source Coverage Table

| Building Face / Sub-Assembly | `G1..G3` GIS | `L1` LiDAR 2018 | `PLAN1` Plan | `A01` 2023 3-in | `A02` 2018 Ortho | `A03` Esri z20 | `P01` NE/E 2007 | `P02` W/NW Elev | `P03` W/N 2009 | `P04` NW Eye | `P05..P08` Int | Net Confidence & Remaining Gap |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **40-Vertex Campus-World Footprint (`V00..V39`)** | `M` (`0.9994` IoU) | `M` | `V` | `V` | `V` | `V` | `C` | `C` | `C` | `C` | — | **High (`±0.03 m`)** — `FID 635` & `FID 687` match across every step & notch. |
| **Continuous `0.86 m` (`2`-Course) Buff Limestone Plinth** | — | — | — | — | — | — | `M/V` | `V` | `V` | `V` | — | **High (`±0.02 m`)** — `12.7` brick courses (`2 × 0.43 m` ashlar courses) on all faces. |
| **North 2-Story `7`-Bay Curtain Wall (`V34→V33`) & `MANN-6`** | `M` (`G1,G3`) | `M` (`+10.00`) | `C` | `C` | `C` | `C` | `M/V` | — | `C` | — | `C` (`P06`) | **High** — `MANN-6` double doors + narrow sidelite + `5 × 2`-lite bays locked in `P01` + `G3`. |
| **Post-2007 North Entrance Canopy (`X ∈ [-766.5, -760.5] m`)** | `C` (`OSM1`) | `M` (`+4.1..+4.8`) | — | `V/M` | `V` | `V` | *(pre-canopy)* | — | — | — | — | **Medium-High (`GAP-2`)** — Plan (`6.0 × 2.9 m`), `Z` (`+4.1..+4.8 m`), & dark-grey roof measured (`L1,A01`); underside posts estimated (`E`). |
| **North 2-Story Red-Brick Tower (`V36..V34`) & Sign Zone** | `M` | `M` (`+9.90..10.08`) | `V` | `V` | `V` | `V` | `M/V` | — | — | — | — | **High (massing) / `GAP-3` (post-2007 sign)** — Brick courses (`130`) & parapet locked (`P01`); post-2007 sign text/presence unphotographed close-up. |
| **NE 1-Story Red-Brick Wing (`V37→V38→V39`) & Pipe Rail** | `M` | `M` (`+5.02/+5.89`) | `V` | `V` | `V` | `V` | `M/V` | — | — | — | — | **High** — `6×3` North window, `4×3` East window, `+5.89 m` silver fascia, & `+6.25 m` white pipe rail (`P01`). |
| **East Stepped 1-Story Brick Bays (`V02→V03`, `V06→V07`)** | `M` | `M` (`+5.16/+5.89`) | `V` | `V` | `V` | `V` | `M/V` | — | — | — | — | **High** — Both `12.19 m` bays have centered `4×3` (`6.10 × 2.18 m`) windows & `+5.89 m` silver fascias (`P01`). |
| **East Courtyard Recesses (`V39..V02`, `V03..V06`, `V07..V10`)** | `M` | `M` | `V` | `V` | `V` | `C` | `C` (returns) | — | — | — | — | **Medium (`GAP-4`)** — `4.57 × 3.05 m` pocket geometry measured; inner `3.05 m` cheek glazing estimated (`E`) from `P01` North return. |
| **East-Central 2-Story Brick Mass (`X ∈ [-760.5, -750.9] m`)** | — | `M` (`+9.48/+10.00`) | `V` | `V` | `V` | `V` | `V` | — | — | — | — | **High** — F2 `4`-lite ribbon window overlooking NE 1-story terrace + silver coping (`P01, L1`). |
| **SE 1-Story Glazed Bay (`V10→V11`, `13.22 m`)** | `M` | `M` (`+5.17/+5.89`) | `V` | `V` | `V` | `V` | `V` (far left) | — | — | — | — | **Medium-High** — `1`-story white TPO roof (`+5.17 m`) + green-tinted curtain wall confirmed in `P01` & `A01`. |
| **South 1-Story `18`-Bay Curtain Wall (`V20→V19→V11`) & `MANN-8`** | `M` (`G1,G3`) | `M` (`+5.17/+5.89`) | `V` | `V/M` (`18` bays) | `V` | `C` | `C` (SE rail) | — | `C` (SW rail) | — | — | **Medium-High (`GAP-1`)** — `4` angled + `14` straight mullions (`1.524 m` module) & `MANN-8` door XY measured (`A01,G1,G3`); sunken basement dock `<Z0` excluded per `sp_render` rule. |
| **West `7`-Part Sawtooth Curtain-Wall & `5×4` Metal Facade (`V33→V20`)** | `M` | `M` (`+9.46/+10.00`) | `V` | `V` | `V` | `C` | — | `M/V` | `V` (full!) | `V` | `V` (`P07`) | **High** — Every bay (`8`-col CW, `2`×`5×4` silver metal panels, `3`×`3.05 m` recessed slots, stepped SW `8`-col CW) verified across `P02..P04, L1`. |
| **North-Rising Sloped Clerestory Monitor (`+10.52 → +11.88 m`)** | `M` (`R=37ft`) | `M` (`1,172` pts) | `V` | `V` | `V` | `V` | `V` | `V` | — | — | `V` (`P07`) | **High (`±0.05 m`)** — `1.8°` northward pitch (`median +11.28 m = 37.0 ft` GIS `R`), West/North/East clerestory ribbons locked. |
| **`14.33 m` Cylindrical Glass Rotunda Drum (`+13.62 → +15.43 m`)** | — | `M` (`372` pts) | `V` | `V/M` | `V` | `V` | `V` | `V` | — | — | `V` (`P05..P08`) | **High (`±0.05 m`)** — Center `(-764.48, -473.48) m`, `R = 7.163 m`, `7.28°` south-rising silver fascia, `4` glass rings × `24` facets locked. |

## 2. Multi-Viewpoint Independence Summary (Research Standard §2)
- **Distinct Exterior Camera Positions:** **`4` independent ground/elevated exterior photographs** (`VP-01` NE ground oblique `225°`, `VP-02` West elevated from Bindley `95°`, `VP-03` North overhead from Burton Morgan `180°`, `VP-04` WNW eye-level from McGinley Fountain `118°`) + **`3` independent aerial sensor collects** (`VP-A01` IGIO 2023 3-in with northward lean exposing South mullions, `VP-A02` IGIO 2018 leaf-off, `VP-A03` Esri z20 nadir) + **`4` interior glazing-verification cameras** (`VP-05..VP-08`).
- **Open Street-Level APIs Checked & Logged:** Panoramax (`api.panoramax.xyz` `0` items within Discovery Park bbox) and Wikimedia Commons (`0` Mann Hall files) have no street-level sequences on S. Martin Jischke Drive or Gates Road; compensated via native `2400 px` Purdue News Service archival photography (`P01, P03, P04`), un-upscaled architect documentation (`P02, PLAN1`), 3-inch leaf-off aerial orthophotography (`A01`), and `55,097` 2018 3DEP QL2 LiDAR returns (`L1`).

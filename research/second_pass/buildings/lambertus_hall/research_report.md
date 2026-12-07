STATUS: DONE

Changed:
- research/second_pass/buildings/lambertus_hall/research_report.md: all 8 initial gaps and `RESEARCH REQUEST 1..9` closed; `interior_layout.md` synchronized to `r02` (`74f6708a050b`)
- research/second_pass/buildings/lambertus_hall/interior_layout.md: updated all `"Modelled as"` tables, circulation bullets, signature spaces, finishes, and explicit `r02` East-Alcove gap notes (`REQ 6` / `REQ 9`, GAP-08) to match committed `r02` (`153` rooms)
- research/second_pass/buildings/lambertus_hall/discrepancy_checklist.md: updated all 11 rows to `built r02`
- research/second_pass/buildings/lambertus_hall/README.md: added Split-research verification section (`REQ 2`, `REQ 1`, `REQ 4`) and reconciled East Notch `FID 433` back-wall coordinates (`x = 18.754..18.775 m` N, `x = 18.844..18.866 m` S; curtainwall on `FID 433` line)
- audit/lambertus_hall/second_pass/sources/plan_BC_east_alcoves_grid.jpg: calibrated `0.5 m` local-grid crop of BSA Plans B & C across both East Notch alcoves (`reference_index.json` `66` entries total)
- research/second_pass/buildings/lambertus_hall/coverage_matrix.md: updated exterior & interior coverage marks with 2023 Indiana 6-in ortho, `purdue_leed_2023_ext`, `purdue_ie_l1_cad_plan`, `bsa_n292` and `ennead_dsc6339`
- research/second_pass/buildings/lambertus_hall/viewpoint_log.json: added 5 verified exterior/ortho/interior viewpoints (`15` total)
- research/second_pass/buildings/lambertus_hall/discrepancy_checklist.md: fixed stale row 3 (double-height ~8.3 m NW projection with flat dark membrane, no skylight) and updated rows 1–11 to `built r01` with measured bounds
- audit/lambertus_hall/second_pass/reference_index.json: backfilled exact URLs on 8 existing entries, updated verified Dudley-vs-Lambertus attributions on 10 interior photos, and added 8 new sources (`65` entries total)
- audit/lambertus_hall/second_pass/sources/indiana_ortho_2023_lmbs.jpg: State of Indiana 2023 6-inch leaf-off orthophoto (`in2023_30001885_06`, public domain) + `FID 433` & 2 m local grid
- audit/lambertus_hall/second_pass/sources/purdue_leed_2023_ext.jpg: Sept 2023 Purdue Sustainable Operations SW/W exterior photo (`2023JG09-507`)
- audit/lambertus_hall/second_pass/sources/purdue_dedication_highbay_0067.jpg: April 14, 2023 Build@Scale high-bay dedication photo
- audit/lambertus_hall/second_pass/sources/purdue_ie_l1_cad_plan.jpg: Purdue School of Industrial Engineering Level 1 architectural CAD plan (`lmbs.png`)
- audit/lambertus_hall/second_pass/sources/purdue_ie_lightsout.jpg: Build@Scale Lights Out Manufacturing interior photo
- audit/lambertus_hall/second_pass/sources/purdue_ie_airobotics.jpg: Build@Scale AI & Robotics Lab interior photo
- audit/lambertus_hall/second_pass/sources/ennead_0007_vertical_scale.jpg: `37.40 px/m` modular-brick & GIS-pier vertical measurement ruler on `ennead_exterior_0007.jpg`
- audit/lambertus_hall/second_pass/sources/plan_B_cores_canopy_grid.jpg: `0.5 m` local-grid crop of BSA Plan B L1 cores and East M canopy/doors

Verified:
- **Vertical datum (`REQ 2`, GAP-02):** Three independent measurements agree within `0.01 m` on parapet top **`21.44 ± 0.12 m`**: (1) GIS S-pier width `7.474 m / 279.5 px = 37.40 px/m` on perspective-rectified `ennead_exterior_0007.jpg`, (2) Glen-Gery 160-M modular brick unit pitch (`3 courses = 1 stretcher = 0.2032 m = 7.60 px -> 37.40 px/m`), and (3) 2023 Indiana 6-in ortho north shadow (`13.20 m / 0.616 = 21.43 ± 0.45 m`, calibrated on 2018 LiDAR-measured Knoy Hall `18.73 m` & `22.40 m`). Measured every West band, spandrel (`6.70–8.52 m` and `10.76–13.03 m`), L5 lower transom (`17.15 m`), L1 narrow mid-transom (`2.19–2.79 m`), and `LAMBERTUS HALL` sign (`z = 2.37–2.66 m, y = -34.05..-30.42 m`).
- **North & East schedules (`REQ 1`, GAP-01):** Verified `bsa_n292` as an interior-to-exterior photo of Lambertus's double-height L1–L2 East Notch; exported public-domain 2023 Indiana 6-in ortho `indiana_ortho_2023_lmbs.jpg` confirming flat dark-membrane NW projection roof and East M canopy (`x 21.9..24.65, y -3.85..2.80, z ~4.1–4.4 m`); verified on BSA Plans B–F + `purdue_ie_l1_cad_plan.jpg` that North `x 12.6..15.7` has **no exterior door on L1** (2 fixed lites + interior bench), NE stair core has an **L1 east exterior egress door** (`x 20.6, y 30.80..31.85`) and **L2–L5 stair windows**, and East M L1 has **3 windows + 3.5 m overhead coiling door (`y -3.20..0.30`) + 0.95 m service door (`y 0.65..1.60`)**.
- **Interior photo attribution (`REQ 3`, GAP-03):** Proved `bsa_n277`, `ennead_4994` (Dudley SW atrium L1/L2), `bsa_n284`, `ennead_4872` (Dudley East Grant St lobby L1), `bsa_n283`, `ennead_int0007` (Dudley SW lounge L1), `bsa_n298` (Dudley L2 East 2×2 glass pod) and `bsa_n299` (Dudley upper lounge behind terracotta louvers) all depict **Dudley Hall (`FID 432`)**, whereas **`bsa_n292`** (L1–L2 double-height East Notch alcove) and **`ennead_dsc6339`** (L4/L5 West lab looking WSW at Bell Tower) depict **Lambertus Hall (`LMBS`)** alongside the 11 high-bay photos.
- **L1 cores & south labs (`REQ 5`, GAP-04):** Measured on Plan B + `purdue_ie_l1_cad_plan.jpg`: L1 North Core = **`ELECTRICAL`** (`x 10.94..13.95, y 5.45..8.95`, **east door `y 7.50..8.55`**), L1 South Core = **`IDF`** (`x 10.85..13.95, y -9.65..-6.45`, **east door `y -7.85..-6.65`**), L1 South rooms (`y -33.6..-27.6`) = **`NANO-BIO LAB`** (`x -3.4..7.06`) and **`LASER ADDITIVE LAB`** (`x 7.06..13.8`).
- **Roof equipment (`REQ 4`, GAP-05):** Measured lean `(+2.50 m E, +0.40 m N)` and shadow heights (`dy/h = 0.616`): South RTU `x 1.35..10.45, y -33.25..-27.65, h 3.0–3.5 m` (correcting shadow-inflated `y -32..-24`), SE box `x 17.3..21.5, y -34.2..-32.0, h ~1.8 m`, N–S trunk `x -0.4..+0.5, y -30.9..21.4, h 1.6–1.9 m`, and 4 E–W north branch plenums (`y 20.9..25.2, h 1.9–2.5 m`).
- **Room numbers & L3–L5 search (`REQ 7`, GAP-06):** Confirmed `LMBS B257, 1263, 2235, 2246, 3229, 3239, 3261, 3285, 4247, 5281`.

Unverified:
- Ground-level exterior photos of the North and East facades: unobtainable from public web/archives/Wikimedia/Flickr (documented; openings measured from BSA Plans B–F + IE CAD L1, East Notch brick/glazing verified via `bsa_n292`, roofs/canopy verified via 2023 6-in Indiana ortho).
- Post-2018 LiDAR/DSM over Tippecanoe County: unobtainable (USGS 3DEP and Indiana GIO serve only 2013 and 2017–2018 LPC/DEM).
- Interior photos inside `LMBS` L3 active-learning classrooms (`3229/3239/3261/3285`) or L5 Nuclear Engineering suite (`5281`): unobtainable (`itap.purdue.edu/learning/spaces` 404; NE dedication photo `Kim_Blattners.png` is outside `DUDL B317`).

Skipped (out of scope):
- Asset `.blend`, builders, renders, `status.json`, `HANDOFF.md`, `change_log.md` (modeler write set).

Concerns:
- Four minor L1–L2 East-Notch alcove details from `RESEARCH ANSWER 8` landed just after the `r02` asset build (`74f6708a050b`): (1) L1 corridor doors vs open corridor edge, (2) `1.67/1.76 m` vs `2.10 m` clear width with glazing on `FID 433`, (3) N–S mirroring of the south alcove's teal wall/banquette + 4-chair groups, and (4) L2 glass vs solid header wall above `z ≈ 3.4–4.1 m`. All four are explicitly labelled as known `r02` differences in `interior_layout.md` and queued by the modeler for `r03`.

---

# Ranked Evidence Gap Register (Updated Status)

| Rank / ID | Request | Face or feature | Resolution status | Summary of evidence & remaining limits |
| --- | --- | --- | --- | --- |
| **GAP-01** | REQ 1 | North & East exterior elevations | **Closed to public limit** | No ground-level N/E exterior photo exists publicly. Added public-domain 2023 6-in Indiana ortho (`indiana_ortho_2023_lmbs.jpg`), `purdue_ie_l1_cad_plan.jpg`, and attributed `bsa_n292` to East Notch (proving Glen-Gery brick returns & double-height clear curtainwall). Verified exact N & E per-floor opening counts, L1 NE stair east egress door (`y 30.80..31.85`), L1 North fixed 2-lite window (no north door), and East M L1 `3.5 m` overhead door + `0.95 m` service door under `2.75×6.65 m` canopy (`z ~4.1–4.4 m`). |
| **GAP-02** | REQ 2 | Parapet & floor-to-floor heights | **Closed (measured ±0.12 m)** | Parapet top **`21.44 ± 0.12 m`** verified by 3 independent methods (GIS pier rectilinear scale `37.40 px/m`, Glen-Gery 160-M modular brick count `37.40 px/m`, and Knoy-2018-LiDAR-calibrated 2023 ortho shadow `21.43 ± 0.45 m`). Measured all West transom/spandrel/brick-band heights (`ennead_0007_vertical_scale.jpg`), confirming `r01` slabs (`0 / 4.4 / 8.4 / 12.4 / 16.2 / 20.3 m`) within `0.06–0.23 m`, plus L5 lower transom (`17.15 m`) and L1 narrow mid-transom (`2.19–2.79 m`). |
| **GAP-03** | REQ 3 | Interior photo attribution | **Closed** | Proved `bsa_n277, n283, n284, n298, n299` and `ennead_4872, 4994, int0007` are all in **Dudley Hall (`FID 432`)**; proved `bsa_n292` (L1–L2 double-height East Notch alcove) and `ennead_dsc6339` (L4/L5 West lab) are in **Lambertus Hall (`LMBS`)**, plus added 3 more L1 Build@Scale photos. |
| **GAP-04** | REQ 5 | Plan B L1 cores & `discrepancy_checklist.md` | **Closed** | Plan B + IE CAD L1 confirm L1 North Core = `ELECTRICAL` (`x 10.94..13.95, y 5.45..8.95`, **east door `y 7.50..8.55`**), L1 South Core = `IDF` (`x 10.85..13.95, y -9.65..-6.45`, **east door `y -7.85..-6.65`**), L1 south rooms = `NANO-BIO LAB` & `LASER ADDITIVE LAB`. Updated stale `discrepancy_checklist.md` row 3 & statuses. |
| **GAP-05** | REQ 4 | Roof equipment positions & heights | **Closed (measured ±0.35 m)** | Measured lean `(+2.50 E, +0.40 N)` and shadow heights (`dy/h = 0.616`) on 2023 6-in ortho: South RTU `x 1.35..10.45, y -33.25..-27.65, h 3.0–3.5 m` (sightline-bounded `z <= 23.9 m`), SE penthouse `x 17.3..21.5, y -34.2..-32.0, h ~1.8 m`, N–S trunk `x -0.4..+0.5, y -30.9..21.4, h 1.6–1.9 m`, 4 E–W north branch plenums `y 20.9..25.2, h 1.9–2.5 m`. |
| **GAP-06** | REQ 7 | L3–L5 interior photos & room directory | **Closed to public limit** | Confirmed `LMBS B257, 1263, 2235, 2246, 3229/3239/3261/3285, 4247, 5281`; verified `ennead_dsc6339` for L4/L5 West lab; confirmed no public L3 classroom or L5 lab photos exist. |
| **GAP-07** | — | West signage measurement & `reference_index.json` URLs | **Closed** | Measured `LAMBERTUS HALL` letters (`z = 2.37–2.66 m`, `0.294 m` tall, `y = -34.05..-30.42 m`); backfilled all missing URLs in `reference_index.json`. |
| **GAP-08** | REQ 6 / REQ 9 | Sync `interior_layout.md` `"Modelled as"` rows with `r02` | **Closed** | Updated all `interior_layout.md` circulation, level tables, signature spaces and finishes to match committed `r02` (`74f6708a050b`, 153 rooms), with the 4 `REQ 8` East-Alcove refinements explicitly labelled as known `r02` differences queued for `r03`. |

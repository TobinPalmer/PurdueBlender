# Lambertus Hall: coverage matrix (second pass, 2026-12-07)

**Legend**

| Mark | Meaning |
| --- | --- |
| **M** | measured (GIS or scaled plan) |
| **P** | photo shows it (as built) |
| **D** | design rendering only (design intent) |
| **E** | estimate |
| — | no coverage |

Source ids are in `audit/lambertus_hall/second_pass/reference_index.json`.

## Exterior

| Face or feature | GIS (FID 433/432) | Plans (BSA A–F + IE CAD L1) | Photos | Renderings | Aerial / Ortho (2023 6-in + Esri z20) | Status |
| --- | --- | --- | --- | --- | --- | --- |
| West face, S segment (pier, letters, bay) | M | M | P (`ennead_ext_0007`, `purdue_dedication_2023`, `purdue_leed_2023_ext`, `ennead_0007_vertical_scale`) | D (`safti_render`) | brick top edge | **M (±0.12 m horizontal & vertical)** |
| West face, M segment | M | M | P (`purdue_dedication_2023`, `purdue_leed_2023_ext`) | D | | **M (heights anchored to S bay)** |
| West face, N segment | M | M | P (`purdue_dedication_2023`, `purdue_leed_2023_ext`) | D | | **M (heights anchored to S bay)** |
| West notches (glazed slots) | M | M | P (`purdue_dedication_2023`, `purdue_leed_2023_ext`) | | | **covered** |
| North face: NW vestibule/meeting projection, 7-lite band, 2-lite slot, NE stair core | M | M (`Plans B–F`, `purdue_ie_l1_cad_plan`) | — | — | M (`indiana_ortho_2023_lmbs`: flat dark membrane roof & coping on NW projection) | **positions/counts M; sill/head heights transferred from West** |
| East face: N (4+door/stair), M (3+doors on L1; 6 on L2–L5), S (6/floor) | M | M (`Plans B–F`, `purdue_ie_l1_cad_plan`) | P (`bsa_n292`: East Notch brick return & clear double-height glazing from inside) | D (`brickworks_render_a`, `zoom_bwa_lmbs`) | | **positions/counts M; notch materials P; punched sill/heads E** |
| East canopy, overhead loading door, service door & bollards | | M (`Plan B`, `purdue_ie_l1_cad_plan`, `plan_B_cores_canopy_grid`) | — | — | M (`indiana_ortho_2023_lmbs`: canopy `x 21.9..24.65, y -3.85..2.80`, shadow `z ~4.2 m` + pad) | **footprint & height M** |
| South (party wall with the Dudley hinge) | M | M | P (hinge photos show junction) | D | M | **covered (party wall)** |
| Roof: membrane, crickets, N–S duct + 4 E–W branches, south RTU, SE penthouse, coping | | | — (sightline bound `z <= 23.9 m` on RTU in `ennead_ext_0007`) | D | M (`indiana_ortho_2023_lmbs` + `aerial20_ring`: lean `+2.50 E, +0.40 N` & `0.616` shadow heights) | **positions M (±0.35 m), heights M (±0.35 m)** |
| Total height, parapet (21.44 m) and floor levels | | | M (`ennead_0007_vertical_scale`: 37.40 px/m modular brick + GIS pier scale) | | M (`indiana_ortho_2023_lmbs`: 13.2 m north shadow calibrated via 2018 LiDAR Knoy -> 21.43 m) | **M (parapet 21.44 ± 0.12 m; West bands ±0.10 m)** |
| Brick and frame materials | | | P (`ennead_ext_0007`, `purdue_leed_2023_ext`, `bsa_n292`) | product (`brickworks_160m`) | | **covered** |

## Interior

| Space | Plans (BSA A–F + IE CAD L1) | Photos | Status |
| --- | --- | --- | --- |
| Build@Scale high bay (`LMBS 1263`: crane, runway, catwalk, glass corridor wall) | M (`B, C`, `purdue_ie_l1_cad_plan`) | P (`bsa_n248`, `bsa_n266`, `bsa_n290`, `ennead_6866`, `ennead_6919`, `ennead_int0001`, `ennead_int0028`, `ennead_dsc5014`, `purdue_dedication_highbay_0067`, `purdue_ie_lightsout`, `purdue_ie_airobotics`) | **well covered** |
| North double-height lobby and lounge | M (`B, C`, `purdue_ie_l1_cad_plan`) | — (`bsa_n277`, `bsa_n284`, `ennead_4872`, `ennead_4994` verified as **Dudley Hall** lobbies; used only for complex finish palette) | **layout M; finishes complex-palette E** |
| L1 cores (`ELECTRICAL`, `IDF`), south labs (`NANO-BIO`, `LASER ADDITIVE`), east rooms & double-height east notches | M (`B`, `purdue_ie_l1_cad_plan`, `plan_B_cores_canopy_grid`) | P (`bsa_n292`: L1–L2 double-height East Notch alcove) | **layout/uses/doors M; notch finishes P** |
| L2 offices (`LMBS 2235, 2246`), meeting rooms, south collab | M (`C`) | — (`bsa_n298`, `bsa_n299` verified as **Dudley Hall**; finish palette context) | **layout & room numbers M** |
| L3 active-learning classrooms (`LMBS 3229, 3239, 3261, 3285`) & lounge | M (`D`) | — | **layout & room numbers M; furniture from plan symbols** |
| L4 offices, conference room, capstone/teaching labs (`LMBS 4247`) | M (`E`) | P (`ennead_dsc6339`: L4/L5 west lab looking WSW at Bell Tower) | **layout M; west lab finishes P** |
| L5 Nuclear Engineering labs (`LMBS 5281`, shielded room) & classrooms | M (`F`) | — | **layout & suite number M; fit-out E** |
| NE stair | M (all) | — | **M (L1 east exterior egress door; L2–L5 stair windows)** |
| Basement (`LMBS B257` fabrication lab + mechanical/labs) | M (`A`) | — | **documented exclusion (below grade, brief 1.5)** |
| Yellow feature and SAFTI stairs | in the hinge (`FID 432`) | P | **not in Lambertus (documented)** |
| Floor-to-floor heights | — | M (`ennead_0007_vertical_scale`: West spandrel & brick shelf-angle joints) | **slab zones anchored ±0.15 m (`0 / 4.4 / 8.3–8.4 / 12.2–12.4 / 16.0–16.2 / roof 20.3 m`)** |

## Gaps that limit confidence

1. No published exterior ground-level photograph of the **North** or **East** elevation (East Notch brick/glazing is photographed from inside out in `bsa_n292`, and overhead geometry is confirmed in the 2023 6-in State of Indiana orthophoto `indiana_ortho_2023_lmbs`; sill/head heights of East punched windows and North glazed bays remain transferred from the measured West elevation).
2. No published interior photos specifically inside the L3 active-learning classrooms (`LMBS 3229/3239/3261/3285`) or L5 Nuclear Engineering suite (`LMBS 5281`); layouts and table/bench groupings follow the BSA floor-plan furniture symbols and complex finish palette.

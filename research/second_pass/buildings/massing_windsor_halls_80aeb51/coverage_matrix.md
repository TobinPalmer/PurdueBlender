# Facade & Feature Coverage Matrix — Windsor Halls (`massing_windsor_halls_80aeb51`, Rank #102)

- **Mode:** `exterior_only` (`AGENT_BRIEF.md` §1.6 & `SESSION_2026-12-08.md` §C)
- **Included components (`Purdue GIS FIDs 63–66`):**
  - **`FID 63` (`WARN`):** Martha E. & Eugene K. Warren Residence Hall (1951 Walter Scholer; 2011 A2SO4/Scholer renovation)
  - **`FID 64` (`WOOD`):** Elizabeth G. & William R. Wood Residence Hall (1939 Walter Scholer; c. 2008–2009 RGCollaborative renovation; includes 1-story flat-roofed SW wing `D14–D20`)
  - **`FID 65` (`VAWT`):** Everett B. Vawter Residence Hall (1951 Walter Scholer; includes 1-story NW vestibule `VAWT7` at `V48–V50`)
  - **`FID 66` (`WDC`):** Windsor Dining Court (1951 substructure; 2005 Scholer Corporation `$10M` expansion with `+2.12 m` terrace decks, `+9.83/+11.09 m` E–W slate gable pavilion, and 1-story NW entrance vestibule)
- **Excluded adjacent assets (do NOT duplicate):** `FID 277` Shealy Hall (`massing_shealy_frances_m_residence_hall_a210e50`) and `FID 278` Duhme Hall (`massing_duhme_ophelia_residence_hall_1bb4e9c`).

**Legend:**
- **M** = Measured (`Purdue GIS FIDs 63–66` / `2018 USGS 3DEP QL2 LiDAR` / `2023 3-inch orthophoto` / pixel-calibrated ratio)
- **O** = Directly observed in contemporary or unchanged post-2004 color photograph
- **P** = Partially observed / partly occluded by trees, distance, or oblique foreshortening
- **H** = Historic 1940–1958 photograph confirming enduring Walter Scholer masonry/fenestration (with 2005 `WDC` changes reconciled)
- **E** = Estimated from Scholer mirror-twin hall symmetry, GIS step geometry, OSM door/step nodes, and LiDAR constraints (no close exterior ground photo)
- **—** = Not visible in source

| Component / Elevation / Defining Feature | `S01 / S02` (2023 3-in Ortho) | `S03` (2018 3DEP LiDAR) | `S04 / S06–S09` (Wood East Views) | `S05` (East Mall Vista) | `S10 / S11` (Warren SW + S) | `S12` (Warren S + SE Snow) | `S13 / S17` (Vawter N Gable) | `S14 / S15` (1952 E Aerial & Gate) | `S16 / S18` (`WDC` Arch, GIS, OSM) | Overall Evidence Status |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|---|
| **Base Footprints (`FIDs 63–66`) & Exclusion of `277–278`** | **M / O** | **M** | P | P | P | P | P | O | **M** | **Verified** (`63 + 62 + 57 + 51` CCW vertices; exact GIS rings) |
| **Uniform `48.0°–48.2°` (`13.35:12`) Slate Roofs & `+17.7 m` Ridges** | **M / O** | **M** (`RMSE 5–7cm`) | **O** | **O** | **O** | H | **O** | **H / O** | M (`R=53'`) | **Verified** (all 3 halls peak `+17.70..+17.76 m` above `g_ref`; chimneys to `+19.21 m`) |
| **`FID 63` Warren — South Central Gable (`W19`) & 2F–3F Oriel** | **M / O** | **M** | P (`S06` edge) | — | **O / M** | **H** | — | H (left) | **M** (`OSM door`) | **Verified** (arched S lobby portal, `1+2+1` 2-story stone oriel, flanking bays, F4 twin lights) |
| **`FID 63` Warren — SW Outer Wing (`W01–W18`) & Copper Bay** | **M / O** | **M** | — | — | **O / M** | — | — | — | **M** | **Verified** (`1F` 5-sided patinated-copper bay, `3` wall dormers, shield parapet + chimney, NW cross-gable `W03`) |
| **`FID 63` Warren — SE Outer Wing (`W24–W40`) & `W30` 1F Bay** | **M / O** | **M** | — | **O** (`W38–W40`) | **O** (`W24`) | **H / M** (all bays) | — | **H** (all bays) | **M** | **Verified** (`3` dormers w/ central F3 stone oriel, `2-bay` parapet `W30` + `1F` rect. stone bay, cross-gable `W35–W36`) |
| **`FID 63` Warren — NE (`W41`) & NW (`W60`) Gable Ends** | **M / O** (`W41`) | **M** | — | **O / M** (`W41`) | — | — | — | **H** (`W41` full) | **M** | **Verified (`W41`: 2-story stone oriel + F4 twin lights) / Mirrored-Estimated (`W60`: 2-col gable end)** |
| **`FID 63` Warren — Inner North Courtyard (`W42–W59`)** | P (eave/ridge) | **M** | — | — | — | — | — | **H / M** (all bays) | **M** (`W50` door) | **Verified** (`W50` N lobby door + symmetric `7-bay` arms w/ `2-bay` cross-gables; `W51–W55` L1 joins `WDC` in 2005) |
| **`FID 65` Vawter — North Central Gable (`V36`) & Split Stairs** | **M / O** | **M** | — | — | — | — | **O / M** | P | **M** (`OSM steps`) | **Verified** (stepped stone portal, split concrete stairs, flanking `3-wide` F1 windows, `3×2` F2/F3, F4 twin + 3-shield plaque) |
| **`FID 65` Vawter — NE Outer Wing (`V19–V35`) & `V28` 2F–3F Oriel** | **M / O** | **M** | — | — | — | — | — | **H / M** (all bays) | **M** (`OSM door`) | **Verified** (`3` wall dormers, `V28` 2-story stone oriel over NE entry, crenellated parapet, NE cross-gable, end bay) |
| **`FID 65` Vawter — SE Gable End (`V18`) & Courtyard Gate** | **M / O** | **M** | — | — | — | — | — | **H / O** (`S14, S15`) | **M** | **Verified** (`2` columns of `2-light` casements `F1–F4` + basement bulkhead; curved brick/iron gate to `W41`) |
| **`FID 65` Vawter — NW Outer Wing (`V37–V55`) & `VAWT7` (`V48–V50`)** | **M / O** | **M** (`+4.28m`) | — | — | — | — | **O** (`V37` bay) | — | **O / M** (`S16, VAWT7`) | **Partially Verified (`VAWT7` 1F plinth + stone bay in `S16`, `V37` in `S13`, plan/LiDAR in `S01–S03`; mid-wing bays `E`, Gap G3)** |
| **`FID 65` Vawter — Inner South Courtyard (`V01–V17`)** | **M / O** (sunlit!) | **M** | — | — | — | — | — | **H / M** (all bays) | **M** (`V10` door) | **Verified** (`V10` S lobby door + semicircular terrace; symmetric `7-bay` arms w/ `2-bay` cross-gables; `V05–V09` L1 joins `WDC`) |
| **`FID 64` Wood — East Central Gable (`D34–D40`) & `2+3+2` Oriel** | **M / O** | **M** | **O / M** (`S04, S07–S09`) | P | — | — | — | — | **M** (`OSM door`) | **Verified** (4-centered Tudor arch, `5-baluster` rails, `2+3+2` 7-light diamond-leaded bay, F4 statue niche, finial) |
| **`FID 64` Wood — SE (`D25–D33`) & NE (`D43–D58`) Inner Courtyard** | **M / O** (sunlit `D43–58`) | **M** | **O / M** (`S04, S06, S08`) | P | — | — | — | P (`D53–D58`) | **M** | **Verified** (asymmetric wings fully resolved: `D29` shoulder chimney + cross-gable vs `D48` 1F stone bay + oculus cross-gable) |
| **`FID 64` Wood — NE (`D59`) & SE (`D24`) Gable Ends** | **M / O** (`D24` sunlit) | **M** | — | — | — | — | — | **H** (`D59` full) | **M** | **Verified (`D59` 2-col gable end in `S14`; `D24` sunlit gable end in `S01/S02`)** |
| **`FID 64` Wood — West/NW/SW N. Russell St Outer Walls (`D01–D13`)** | **M / P** (roof/steps) | **M** (`48.1°` + eaves) | — | — | — | — | — | — | **M** (`OSM W door`) | **Unverified Close Elevation (Gap G1)** (plan steps `D01–D13`, W door/stairs at `(-55.1, -24.1)`, & LiDAR roof measured; bays `E`) |
| **`FID 64` Wood — 1-Story Flat-Roofed SW Wing (`D14–D20`)** | **M / O** (EPDM + SE vest.) | **M** (`+2.01/+2.57m`) | **O** (`S07b` int. windows) | — | — | — | — | — | **M** | **Verified Massing & Window Type / Estimated Exterior Spacing (Gap G1)** (`+2.01m` dark EPDM deck, white coping, `2×2` transomed casements) |
| **`FID 66` `WDC` — `+2.12m` Plaza Decks & `+9.83/+11.09m` E–W Slate Gable** | **M / O** | **M** (`2,409` deck pts) | — | — | — | — | — | H (1951 base) | **M** (`2005 Scholer`) | **Verified** (`48.0°` E–W slate gable `Y=19.7..35.6m`, ridge `Y=27.85m`, central `+5.72m` recessed HVAC court, concrete paver decks) |
| **`FID 66` `WDC` — NW Entrance Vestibule (`C44–C47`) & Iron Arch** | **M / O** | **M** (`+2.1..+4.5m`) | — | — | — | — | — | — | **O / M** (`S16`) | **Verified** (1F brick/limestone slate-gabled vestibule, multi-pane doors, stone-coped ramp walls, `'WINDSOR DINING'` brick-pier arch) |
| **`FID 66` `WDC` — Sunken East Dining Facade (`C15–C29`) & SW Service** | **M / P** | **M** (`WDC1, WDC3`) | — | — | — | — | — | — | **M** (`WDC1/3`, int. photos) | **Partially Verified / Estimated Close Detail (Gap G2)** (doors `WDC1/WDC3` & brick/limestone storefront bays constrained by GIS/LiDAR + interior views) |

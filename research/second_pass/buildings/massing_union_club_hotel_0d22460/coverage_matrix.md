# Coverage matrix: Union Club Hotel (exterior only)

Rows are faces/features in research-local metres (`campus = (235.802 + x, -284.826 + y)`). Columns are source IDs from `audit/massing_union_club_hotel_0d22460/second_pass/reference_index.json`. `P` = clear post-2020 photo, `p` = partial/oblique/distant post-2020 photo, `H` = pre-2020 photo (massing/fenestration cross-check), `A` = leaf-off Esri z20 orthophoto + oblique lean, `L` = 2018 QL2 LiDAR (registered `dx=-0.43 m, dy=+0.50 m`), `F` = 16-wall GIS-calibrated 2019 BoT architectural plans (`L01-L05`, `RMS 0.216 m`).

| Face / feature (research-local m) | MARR-02 / CDG | MARR-01 / SHIEL | PFL-PATIO-360 (2020) | FLICKR-52518027190 (2022) | FLICKR-3667506224 / 4176911402 / 143788689 / DD33 (pre-2020) | ESRI-Z20 (leaf-off) | LIDAR-2018 | BOT-2019 (L01-L05) | Coverage |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Block A east face + north gable (`x 25.2, y 0.4-4.8`) | P | p (SHIEL-2) | - | - | H | A | L | N.I.C. | **strong** |
| C link east face (`x 20.24, y 4.7-8.8`) | P | - | - | - | H (altered 2020) | A | L | N.I.C. | **good** |
| D front-gable bay (`x 21.7, y 8.78-12.60`) | P | p (SHIEL) | - | p | H | A | L | F | **strong** |
| E_part roof, south gable, 6-pane skylight (`x 21.4-30, y 8.9-26.2`) | P | P (SHIEL) | - | p | H (glowing 1x6 skylight) | A (post-2020 6-pane) | L | F | **strong** |
| E_part east wall (`x 30.0`) & north gable wall (`y 26.2`) | p | - | - | p | H (leaf-off windows) | A | L | F | **good** |
| Porte-cochere S, E & N faces (`x 33.0-40.75, y 11.1-17.7`) | P | P | - | P | H (north roof slope) | A | L | F | **strong** |
| Entrance vestibule S & E doors (`x 30.0-33.0, y 11.1-17.7`) | P | P | - | p | H | - | L | F | **strong** |
| S_body east face (`x 21.35, y 12.6-40.85`) + 2 dormers + F bay | P | p | - | p | H (full F1-F3 leaf-off) | A | L | F | **strong** |
| S_body west face (`x 5.22, y 8.8-41.6`) + 2-storey 8Eleven glazed screen + WBay | - | - | **P (close 360)** | - | - | A (lean + patio) | L | F | **strong** |
| SouthEnd west (`x 4.71, y 4.3-8.8`) & 3-storey limestone CantedBay (`x 3.5-4.7, y 0.4-4.3`) | - | - | **P (close 360)** | - | - | A | L | F | **strong** |
| Tower S & E faces + 3-storey limestone Oriel (`x 24.5-32.2, y 40.9-47.3`) | p (S face) | P | - | P | H | A | L | F (L01-L04) | **strong** |
| Tower N & W upper parapet (`z 12.8-15.1`; lower wall abuts MidBlock mansard) | - | - | - | - | - | A (coping + W peak shadow) | L | F (L04) | **good** |
| Middle block east face (`x 30.62, y 47.3-77.0`) + 2 dormers + NE gable bay | - | P | - | P | H | A | L | F | **strong** |
| Middle block west face (`x 14.16, y 44.2-77.0`) + 2 dormers + NW step-out gable | - | - | p (roof/step) | - | - | A (sunlit W wall + dormers) | L | F | **moderate-good** |
| Connector (`y 77.0-82.9`) & StairTower (`x 4.55-17.5, y 76.7-82.6, z 21.5`) | - | P (E crown in MARR-01) | P (S/W upper in 360) | P (E crown parallax) | - | A (S windows + 2 skylights) | L | F (L01-L05) | **good** |
| 1955 North block west face (`x 0.02, y 78.6-115.2`, 12 lights/floor + 2 cross gables) | - | - | p (partial S part) | - | - | A (full 5-storey sunlit lean) | L | F (L01-L05) | **moderate-good** |
| 1955 North block courtyard E face (`x 15.33, y 82.9-103.9`) | - | - | - | p | H (night lit windows) | A | L | F (L01-L05) | **fair-moderate** |
| N_cross south courtyard face (`y 103.9, x 15.3-32.5`) + NCrossBay (`x 27.9-32.3`) | - | P (upper F4-F5 + gable) | - | P (daylight brick + gable) | H | A (full 5-storey sunlit lean) | L | F (L01-L05) | **good** |
| N_proj east stair wing (`x 32.5-34.9, y 106.5-116.6`) | - | P (coped mansard end) | - | P | - | A (mansard + S return) | L | F (N.I.C. stair) | **good** |
| 1955 North block north face (`y 119.38, x 6.6-32.2`, 12 lights/floor + 2 cross gables) | - | - | - | - | - | A (2 N cross gables & eave) | L | F (exact L02-L05 jambs) | **fair (plan + aerial + LiDAR; no street-level photo)** |
| South face (`y 0.4`, party wall with PMU FID 644) | - | - | - | - | - | A | L | N.I.C. | **n/a (party wall)** |
| Materials (common/running-bond red-orange brick, buff limestone, variegated slate, frames) | P | P | **P (1.2 m daylight)** | P (daylight) | H | A | - | - | **strong** |

Remaining limitation: no unobstructed public ground-level photograph was found for the **north street/alley face (`y = 119.38`)** or the lower floors of **Middle Block west (`x = 14.16`, facing the enclosed PMU service court)** after exhausting Purdue e-Archives (`pbuildings`, `php`, `debris`, `msa5`, `puhistphot`), Purdue for Life 360 tour, Wikimedia Commons, Flickr, architect/contractor portfolios, and public press (Ball State `dmr.bsu.edu`, `loc.gov`, and `purdueexponent.org` were Cloudflare/timeout/429 gated). Both faces are tightly constrained by the 16-wall GIS-calibrated 2019 BoT architectural plans (`RMS 0.216 m`), 2018 QL2 LiDAR, and leaf-off Esri z20 oblique lean.

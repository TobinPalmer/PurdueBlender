# Beta Sigma Psi (`massing_house_301841254_29ab02d`) — Second-Pass Research Report

STATUS: DONE_WITH_CONCERNS

Changed:
- research/second_pass/buildings/massing_house_301841254_29ab02d/README.md: created construction-ready exterior dossier resolving the 180-degree first-pass orientation reversal, two-phase 1920s AXO / 1965 Beta Sigma Psi architectural chronology, `(u, v, z)` coordinate/footprint specification, 2018 QL2 LiDAR roof/massing table, per-face/per-floor opening schedules, 14-dormer & 4-column portico details, calibrated multi-view material map, interior evidence inventory, and explicit gap register.
- research/second_pass/buildings/massing_house_301841254_29ab02d/coverage_matrix.md: created face-by-face and feature-by-feature exterior source coverage matrix.
- research/second_pass/buildings/massing_house_301841254_29ab02d/viewpoint_log.json: logged 11 distinct ground, close-up porch, alley oblique, and multi-angle 3-inch/6-inch leaf-off aerial viewpoints with camera/sensor geometry and visibility limits.
- research/second_pass/buildings/massing_house_301841254_29ab02d/discrepancy_checklist.md: documented `D1`–`D7` against the saved first-pass asset (`cff5859c632a08...`, `beta_sigma_psi_exterior.png` & `build_massing_house_301841254_29ab02d.py`).
- research/second_pass/buildings/massing_house_301841254_29ab02d/research_report.md: recorded verified proofs, unverified North/South fine sub-items, skipped items, and modeling concerns.
- audit/massing_house_301841254_29ab02d/second_pass/reference_index.json: indexed all 16 primary/neighbor/newsletter/ortho/Sanborn/LiDAR/GIS reference entries with URLs, providers, dates, SHA-256 hashes, faces, and viewpoints.
- audit/massing_house_301841254_29ab02d/second_pass/sources/sv_2026_04_east_front_525_univ.jpg: `900x600` April 2026 frontal East streetscape snapshot (`SV-EAST-FRONT`).
- audit/massing_house_301841254_29ab02d/second_pass/sources/sv_2026_04_univ_st_north_context.jpg: `900x600` April 2026 northward N. University St context view (`SV-UNIV-NORTH`).
- audit/massing_house_301841254_29ab02d/second_pass/sources/sv_2026_04_se_oblique_from_519.jpg: `1200x780` April 2026 SE oblique showing SE front-gable wing and brick chimney (`AXD-SE-OBLIQUE`).
- audit/massing_house_301841254_29ab02d/second_pass/sources/sv_2026_04_nw_west_alley_elevation.jpg: `1200x780` April 2026 close eye-level view of the entire `21.29 m` West rear brick elevation and 4 West dormers (`AXD-NW-WEST`).
- audit/massing_house_301841254_29ab02d/second_pass/sources/sv_2026_04_west_alley_facade_zoom.jpg: `1200x780` zoomed detail of West rear brick bond, white louvered shutters, F2 paired sash, and F1 sliding windows (`AXD-WEST-ZOOM`).
- audit/massing_house_301841254_29ab02d/second_pass/sources/sv_2026_04_sw_alley_south_gable_dormer.jpg: `1200x780` April 2026 SW alley view resolving South Zone S1 F2 windows, 1-story SW brick vestibule, and South arched dormer `D-S1` (`AXD-SW-ALLEY`).
- audit/massing_house_301841254_29ab02d/second_pass/sources/sv_2026_04_north_6th_st_canopy_oblique.jpg: `1200x800` April 2026 oblique across W. 6th St showing North brick wall, white cornice, F1/F2 windows, and 1-story hipped North side-entry canopy (`AGR-NW-NORTH`).
- audit/massing_house_301841254_29ab02d/second_pass/sources/beta_rays_winter2023_p3_porch_crest.jpg: downscaled `1237x1600` (`1800x2329` native) *Beta Rays* Winter 2023 p. 3 close-up of fluted white portico column, polychrome `ΒΣΨ` crest shield, and white F1 shutter (`BSP-PORCH-2022`).
- audit/massing_house_301841254_29ab02d/second_pass/sources/beta_rays_spring2025_p2_axo_1965_history.jpg: downscaled `1237x1600` (`1800x2329` native) *Beta Rays* Spring 2025 p. 2 documenting 1965 acquisition from Alpha Chi Omega (`BSP-HIST-2025`).
- audit/massing_house_301841254_29ab02d/second_pass/sources/indiana_gio_2023_ortho_3in_south_lean.jpg: `1600x1200` `EPSG:3857` registered 3-inch IGIO `2023-02-11` ortho exposing full sunlit South elevation and white TPO flat roof (`ORTHO-2023`).
- audit/massing_house_301841254_29ab02d/second_pass/sources/indiana_gio_2018_ortho_6in_nadir.jpg: `1600x1200` `EPSG:3857` registered 6-inch IGIO true-nadir ortho (`ORTHO-2018`).
- audit/massing_house_301841254_29ab02d/second_pass/sources/indiana_gio_2013_ortho_3in_east_lean.jpg: `1600x1200` `EPSG:3857` registered 3-inch IGIO leaf-off ortho exposing West wall and all 14 roof dormers (`ORTHO-2013`).
- audit/massing_house_301841254_29ab02d/second_pass/sources/indiana_gio_2005_ortho_6in_roof_deck.jpg: `1600x1200` `EPSG:3857` registered 6-inch IGIO leaf-off ortho showing former sun-deck and false-mansard braces (`ORTHO-2005`).
- audit/massing_house_301841254_29ab02d/second_pass/sources/indiana_gio_2023_wide_site_context.jpg: `1600x1200` `EPSG:3857` wide site context ortho (`ORTHO-2023-WIDE`).
- audit/massing_house_301841254_29ab02d/second_pass/sources/loc_sanborn_1951_sheet61_525_university.jpg: `1120x1140` Library of Congress 1951 Sanborn Map Sheet 61 crop (`SANBORN-1951`).
- audit/massing_house_301841254_29ab02d/second_pass/sources/evidence_ortho_4way_and_uv_ruler.jpg: `1590x1180` 4-epoch registered ortho comparison with `2 m` `(u, v)` grid and `FID 793` overlay.
- audit/massing_house_301841254_29ab02d/second_pass/sources/evidence_lidar_2018_and_footprint_uv.jpg: `1500x980` 2018 QL2 LiDAR height map + `FID 793` 14-vertex `(u, v)` plan diagram.
- audit/massing_house_301841254_29ab02d/second_pass/sources/evidence_east_facade_ruler.jpg: `1590x1030` calibrated pixel-grid ruler sheet for East facade, SE oblique, yard retaining wall, and portico crest/column close-up.
- audit/massing_house_301841254_29ab02d/second_pass/sources/evidence_south_west_north_rulers.jpg: `1590x1230` `1 m` `(u, v)` ruler sheet for South elevation, SW ground view, West/Inner dormers, and North W. 6th St canopy view.
- audit/massing_house_301841254_29ab02d/second_pass/sources/evidence_material_swatches_calibrated.jpg: `1600x940` multi-view sRGB swatch verification sheet (`M1`–`M12`).
- audit/massing_house_301841254_29ab02d/second_pass/sources/lidar_2018_ql2_metrics.json: structured 2018 QL2 LiDAR (`in2018_29951885_12`, `21,955` pts) ground and roof elevation metrics.

Verified:
- Direct visual inspection via `read_file` of `beta_sigma_psi_exterior.png`, `beta_sigma_psi_interior.png`, all ground-level street/alley/porch references (`SV-EAST-FRONT`, `SV-UNIV-NORTH`, `AXD-SE-OBLIQUE`, `AXD-NW-WEST`, `AXD-WEST-ZOOM`, `AXD-SW-ALLEY`, `AGR-NW-NORTH`, `BSP-PORCH-2022`, `BSP-HIST-2025`), `SANBORN-1951` Sheet 61, and all 5 annotated diagnostic/swatch sheets (`evidence_ortho_4way_and_uv_ruler.jpg`, `evidence_lidar_2018_and_footprint_uv.jpg`, `evidence_east_facade_ruler.jpg`, `evidence_south_west_north_rulers.jpg`, `evidence_material_swatches_calibrated.jpg`).
- `python ...\fetch_all_data.py` & `analyze_geometry_lidar_photogrammetry.py` -> live Purdue GIS `FID 707` (`SOBSY`) matches cached `FID 793` (`14` vertices, `410.59 m²`) with `max vertex diff = 0.000000 m`; `in2018_29951885_12.copc.laz` COPC clip (`21,955` pts, `Z_ref = 190.80 m NAVD88`) establishes `Mass A/B/B1` ridges at `10.14 m` (`eaves 6.80 m`), `Mass C` SE Front-Gable ridge at `9.27 m` (`eave 6.60 m`), SE Brick Chimney cap/pots at `11.04 m / 11.26 m`, and `Mass D` white TPO flat roof sloping from `7.36 m` to `6.95 m` behind `6.65 m` portico entablature & `7.45–7.55 m` shingled false-mansard/dormers.
- `python ...\save_sources_and_indexes.py` -> verified all 21 source files in `audit/massing_house_301841254_29ab02d/second_pass/sources/` (`max file size = 497.1 KB <= 2 MB`), verified `8.24 px/course` (`~67 mm` brick course pitch), and verified pixel-box sRGB statistics `M1`–`M12`.

Unverified:
- `[G1]` Exact window count on the eastern half (`u = 9..15.6 m`) of the North brick wall (`v = 21.29 m` facing W. 6th St) — seen only obliquely through bare branches/cars in `AGR-NW-NORTH` and in north self-shadow in `ORTHO-2013/2018`.
- `[G2]` Fine sash muntin subdivisions on `Zone S2` (white-clad South Cross-Gable `u = 8.29..11.98 m`) and `Zones S3–S4` F1 windows — narrow private drive alongside `519 University St` lacks frontal eye-level photography east of `u = 9 m`, and bright winter sun on `ORTHO-2023` (`0.076 m` native GSD) clips white-on-white sash bars.

Skipped (out of scope):
- Asset `.blend` editing, builder creation/editing, and Blender renders (research-only assignment, addendum section C).
- Detailed interior layout modeling/research (`exterior_only` mode, brief 1.6; existing schematic interior and public *Beta Rays* interior photos documented in `README.md` Section 7.1).

Concerns:
- **180-degree first-pass orientation reversal (`D1`):** The current first-pass builder and `.blend` placed the entire public street facade (portico, red door, front gable, shutters, dormers) on the **West rear alley wall (`X = -297.99 m`)** instead of the **East N. University St frontage (`X = -280.28 / -276.48 m`)**, and also joined schematic 1st-floor furniture into the single `House_301841254` mesh. Rebuilding in the true orientation will require adjusting or replacing interior backing/slabs behind the `u = 15.60 m` recessed East portico wall per brief 1.6.
- **Portico recess inside `FID 793` (`D2`):** `FID 793` `v03–v04` (`u = 17.18 m`) traces the **outer colonnade line** of the 4-column portico, while the enclosed brick wall of `Mass D` steps `1.58 m` west inside the portico to `u = 15.60 m`; building this recess keeps the asset 100% faithful to `FID 793` outer bounds (`no_footprint_regression`).

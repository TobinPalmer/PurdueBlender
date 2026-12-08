STATUS: DONE_WITH_CONCERNS

Changed:
- research/second_pass/buildings/massing_university_book_store_717bf2c/README.md: created construction-ready exterior research dossier to research_standard.md resolving the baseline 90-degree facade/turret misorientation, dual-parcel identity (360 & 356 W State St), 5-part LiDAR roof/parapet metrology, calibrated West & South opening/bay schedules, octagonal SW turret tiers, multi-view material comparison, exterior-only interior glazing note, and gap register
- research/second_pass/buildings/massing_university_book_store_717bf2c/coverage_matrix.md: added face- and sub-volume-by-source coverage matrix across S01-S19
- research/second_pass/buildings/massing_university_book_store_717bf2c/viewpoint_log.json: logged 15 distinct exterior camera/sensor viewpoints (S01-S14, S16) plus explicit missing viewpoints
- research/second_pass/buildings/massing_university_book_store_717bf2c/discrepancy_checklist.md: ranked 9 concrete exterior discrepancies (D01-D09) between baseline asset 3d28146e3ec9... and verified real-building evidence
- research/second_pass/buildings/massing_university_book_store_717bf2c/research_report.md: recorded think-like-claude section 10 verification report per brief 1.8
- audit/massing_university_book_store_717bf2c/second_pass/reference_index.json: indexed S01-S19 with URLs, providers, authors, licenses, capture/retrieval dates, viewpoints, pixel sizes, and SHA-256 hashes
- audit/massing_university_book_store_717bf2c/second_pass/sources/s01_flickr_55031235923_west_full_2025.jpg: downscaled 2025-12-20 5K full-length West (N. Grant St) facade reference (2048x1363)
- audit/massing_university_book_store_717bf2c/second_pass/sources/s02_loc8_west_south_turret_frontal.jpg: close West (Bays W3-W4) & SW Corner Glazed Turret reference proving Grant St orientation opposite Rawls Hall (2000x1500)
- audit/massing_university_book_store_717bf2c/second_pass/sources/s03_flickr_4427165647_west_north_entry_2010.jpg: Purdue Admissions close-up of West Bay W1 raised sign parapet, Door D_W1 + transom & Window W2a (800x600)
- audit/massing_university_book_store_717bf2c/second_pass/sources/s04_flickr_5836012320_west_sign_brick_2011.jpg: close frontal view of West Bay W4 modular brick bond, white serif lettering & concrete curb (1024x683)
- audit/massing_university_book_store_717bf2c/second_pass/sources/s05_flickr_3117372778_west_soffit_north_2008.jpg: under-awning West soffit close-up showing recessed downlight & pilaster gap (1024x768)
- audit/massing_university_book_store_717bf2c/second_pass/sources/s06_flickr_1262058632_south_frontal_2007.jpg: CC BY-NC-SA 2.0 frontal South (W. State St) elevation of 360 W State St & SW Turret (1024x768)
- audit/massing_university_book_store_717bf2c/second_pass/sources/s07_flickr_27284073620_south_oblique_356_2016.jpg: SSW oblique showing full SW Turret pyramidal roof, 360 W State St, #348/356 W State St 1F awning/storefront & 2F D1 brick wing (1024x708)
- audit/massing_university_book_store_717bf2c/second_pass/sources/s08_loc8_south_canopy_soffit_closeup.jpg: upward close-up of South Pilaster SP2, tall Bay S2 canopy vs Bay S3 soffit, downlights, fire strobe & masonry (1440x1920)
- audit/massing_university_book_store_717bf2c/second_pass/sources/s09_flickr_15296581719_state_st_turret_silhouette_2014.jpg: distant State St silhouette confirming see-through octagonal cupola & pyramidal cap (1023x685)
- audit/massing_university_book_store_717bf2c/second_pass/sources/s10_commons_happy_hollow_state_st_context_2018.jpg: CC BY-SA 4.0 post-2018 State St north curb context in front of UBS with bus-window awning reflection (2048x1536)
- audit/massing_university_book_store_717bf2c/second_pass/sources/s11_arsee_nw_aerial_parapet_roof_oblique.jpg: elevated NW aerial oblique showing freestanding West EIFS parapet back, North brick parapet, white TPO roof B + RTUs & 2F wing D1 (1440x1080)
- audit/massing_university_book_store_717bf2c/second_pass/sources/s12_flickr_46643440915_varsity_east_context_2018.jpg: downscaled 5K view past 101 Andrew Pl capturing East tan CMU wall & window (V3->V4) + grey upper D1 wall (V5->V6) at far left (2048x1232)
- audit/massing_university_book_store_717bf2c/second_pass/sources/s13_indiana_gio_2023_leafoff_ortho_close.jpg: Indiana GIO 2023 leaf-off orthophoto of roof sub-volumes, awnings, chimney & HVAC units (1600x1300)
- audit/massing_university_book_store_717bf2c/second_pass/sources/s14_indiana_gio_2018_ortho_close.jpg: Indiana GIO 2018 orthophoto contemporaneous with 3DEP LiDAR (1600x1300)
- audit/massing_university_book_store_717bf2c/second_pass/sources/s15_esri_z20_osm_parcel_overlay.jpg: Esri z20 mosaic registered with OSM way/117396621 V0-V8 & Tippecanoe County 360/356 W State St parcels (1100x1000)
- audit/massing_university_book_store_717bf2c/second_pass/sources/s16_indiana_3dep_2018_lidar_dsm_sections.jpg: 4-panel 2018 USGS 3DEP QL2 LiDAR DSM & metric E-W / N-S cross-sections (1600x1150)
- audit/massing_university_book_store_717bf2c/second_pass/sources/s17_loc8_interior_retail_ceiling_context.jpg: interior retail ceiling/troffer context for exterior-only glazing backing (1000x750)

Verified:
- `python step1_all_gis_lidar_aerials.py` & `python step11_check_356_and_lidar_exact.py` -> extracted 135,462 native EPSG:2968 points (`in2018_30001880_12.copc.laz` + `in2018_30001885_12.copc.laz`, 2,462 inside `way/117396621`); measured SW reference sidewalk `186.975 m NAVD88`, SW Turret cupola base `10.95 m` (`n=52`) & pyramidal peak `12.71 m` at `local (-12.00, -14.49) m`, tall brick chimney `8.35 m` at `(+3.3, +6.0) m`, West Bay W1 raised parapet `7.64 m` (`n=21`), standard West/South EIFS parapets `7.02 m` / `6.98 m` (`n=52` single-return pts), East 2F wing D1 deck `6.75 m` (`n=281`) & RTUs `7.55-7.75 m`, Main EPDM deck A `5.11 m` (S) -> `4.44 m` (N) (`n=1,069`), North white TPO strip B `4.66 m` (`n=199`) & RTUs `5.68 m`, and SE 1F wing D2 deck `4.06 m` (`n=192`)
- `python step12_subpixel_facade_schedules.py`, `python step13_prepare_sources_and_verify_numbers.py`, & `python step14_vertical_z_check.py` -> calibrated `5120x3407` `S01` (`117.58 px/m`, agreeing with LiDAR `7.02 m` / `7.64 m` parapets within `0.04-0.12 m`) and `1024x768` `S06` (`59.31 px/m`, agreeing with `0.56-0.64 m` pilaster widths and LiDAR `Y_min = -18.05 m` = `1.65 m` deeper Bay S2 canopy projection); verified all 17 saved source JPEGs in `audit/massing_university_book_store_717bf2c/second_pass/sources/` are `<= 2048 px` and `113.9-1008.1 KB` (`<= 1.01 MB`) with recorded SHA-256 digests

Unverified:
- Street-level glazing/pier division along the eastern `~9.9 m` (`local X = +9.80 .. +19.74 m`) of the 1-story `356 W State St` (`D2`) South facade beneath the LiDAR-verified `AW_D2` standing-seam awning (`S07` frames `X = +4.95 .. +9.80 m`; no public authorized ground photo frames `X = +9.80 .. +19.74 m`)
- Ground-level service doors/windows inside the private `356 W State St` East parking cutout (`V4->V5`, `V5->V6` 1F, `V6->V7` 1F, `V7->V8` 1F) and tree-screened lower North wall (`V8->V0` below `Z = 3.2 m`; upper walls and copings are verified in `S01`, `S11`, `S12`)

Skipped (out of scope):
- Detailed interior room/floor-plan research beyond documenting `S17` ceiling/lighting glazing support (`exterior_only` mode, brief 1.6)
- Editing `.blend` assets, editing builders, launching Blender, or spawning subagents (prohibited by user prompt & addendum section C)

Concerns:
- Baseline asset `3d28146e...` has a 90-degree facade orientation error (`D01`: `S02` Grant St photo was misread as State St, placing a rectangular glass tower on the 1-story SE corner instead of the 45-degree SW chamfer `V1-V2`); the second-pass modeler must rebuild the exterior massing (`A, B, C, D1, D2`) from scratch rather than patching the baseline storefront walls.
- Real perimeter sidewalk grade drops `-0.35 m` from SW (`186.975 m`) to SE (`186.63 m` at Andrew Pl), so the modeler must clamp all `D2` base vertices to `Z >= 0.000 m` to prevent dropping `SP_Ground` in `sp_render.py`.

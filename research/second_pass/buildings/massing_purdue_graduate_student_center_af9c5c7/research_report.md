STATUS: DONE_WITH_CONCERNS

Changed:
- research/second_pass/buildings/massing_purdue_graduate_student_center_af9c5c7/README.md: updated vertical schedule to 58 standard modular courses (39 pier + 19 fascia = 3.94 m + 0.13 m coping = 4.07 m, 0.203 m soldier bands), refined NW return (5.12 m portal + 1.06 m brick jamb pier + u_SE=-8.69 m lobby NW wall), verified u_SE=-8.69..-8.44 m lobby corner pier, added REF-12 CAD ground-plan proof and solved REF-01/REF-02 cameras
- research/second_pass/buildings/massing_purdue_graduate_student_center_af9c5c7/coverage_matrix.md: updated coverage rows with REF-12 CSO CAD ground-floor plan and REF-13 58-course modular brick recount
- research/second_pass/buildings/massing_purdue_graduate_student_center_af9c5c7/viewpoint_log.json: updated solved eye-level camera positions/lenses for REF-01 and REF-02 and added REF-12 CAD ground plan
- research/second_pass/buildings/massing_purdue_graduate_student_center_af9c5c7/discrepancy_checklist.md: updated target heights and soldier-band heights to the 58-course modular brick recount (4.07 m coping top, 0.203 m soldier bands) and refined Bay 1/NW return spans
- research/second_pass/buildings/massing_purdue_graduate_student_center_af9c5c7/research_report.md: recorded RESEARCH REQUEST 2 verification runs and REF-12/REF-13 additions
- audit/massing_purdue_graduate_student_center_af9c5c7/second_pass/reference_index.json: added REF-12 (CSO Architects ground-floor CAD plan crop) and REF-13 (7x modular brick course recount), totaling 18 indexed sources
- audit/massing_purdue_graduate_student_center_af9c5c7/second_pass/sources/ref12_cso_siteplan_pgsc_garage_ground_cad.jpg: 1468x954 crop from CSO Architects Wang Hall site plan showing exact PGSC 9-vertex perimeter, 6-pier colonnade, abutting parking stalls, and v1 stair/elevator core
- audit/massing_purdue_graduate_student_center_af9c5c7/second_pass/sources/ref13_pgsc_7x_modular_course_recount.jpg: 1300x1020 7x pixel-ruler recount proving 4.170 px/course (39 pier courses in 8:1 common bond + 19 fascia courses)

Verified:
- `python C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\massing_purdue_graduate_student_center_af9c5c7\refs\lead_geo\verify_q1_q2_q3.py` -> `Q3 Exact DFT brick course period on Pier 2 (1920x1080): 4.1700 px/course -> 163px / 4.170 = 39.09 courses!` (lag-4 autocorrelation = `0.840`)
- `python C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\massing_purdue_graduate_student_center_af9c5c7\refs\lead_geo\add_ref12_and_cameras.py` -> `Saved REF-12: ref12_cso_siteplan_pgsc_garage_ground_cad.jpg (1468, 954)` and solved eye-level matched cameras (`REF-01 RMSE 20.43 px`, `REF-02 RMSE 20.10 px`)
- `python audit/second_pass_rossen_next30/tools/git_sync.py --building massing_purdue_graduate_student_center_af9c5c7 --status` -> verified exact 8 modified/added research files match `Changed:` above

Unverified:
- Close-up ground-level opening details on the 21.14 m South face (`v2-v1`) - occluded by courtyard trees in aerials (`REF-04`, `REF-06`) and zero ground-level public photos exist across Purdue, e-Archives, Commons, Flickr, or KartaView (`REF-12` CAD plan shows continuous exterior wall line ending at `v1` stair/elevator core)
- Surface finish of interior-of-garage partition walls (`v1-v0`, `v0-v8`, `v8-v7`, `v7-v6`) and exact NW inner glazing-to-brick transition (`v_NE = -9.75 m ± 0.35 m` along `u_SE = -8.69 m`) - `REF-12` CAD plan proves `60°` parking stalls and drive aisles directly abut the interior garage walls (confirming windowless fire-separation walls), but zero public interior garage photos show surface finish; Mapillary v4 API requires OAuth token (not allowed) and KartaView returned 0 photos
- Original 1973/1985/2014 architect and contractor names - not published in public Purdue Board of Trustees, Physical Facilities, or firm portfolio pages (only CE Solutions 2007 garage structural repair documented)

Skipped (out of scope):
- Interior layout modeling and room dimensions (`exterior_only` mode per `AGENT_BRIEF.md` §1.6)
- Asset `.blend` inspection in Blender, builder edits, and `status.json`/`HANDOFF.md` updates (owned by Opus modeler partner per `AGENT_BRIEF.md` §1.7)

Concerns:
- The 3-bay freestanding brick arcade (`Piers 4-6`, `Bays 3-5`) continues dead-straight SE from `v2` (`Pier 3`) for `20.5-21.4 m` to local `(7.3, -29.2)` in reality (`REF-02`, `REF-06`, `REF-07`, `REF-09`), but lies outside both `FID 526` (`PGSC`) and `FID 550` (`PGNW`) and `14.4 m` south of `buildings.json` `local_bounds_m` (`ymin = -14.799 m`); default chosen in the dossier is to terminate `Asset_massing_purdue_graduate_student_center_af9c5c7` cleanly at `Pier 3` (`v2`) so `no_footprint_regression` passes, and flag the unassigned plaza screen wall for master integration.

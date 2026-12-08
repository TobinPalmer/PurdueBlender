STATUS: DONE_WITH_CONCERNS

Changed:
- research/second_pass/buildings/massing_purdue_graduate_student_center_af9c5c7/README.md: answered RESEARCH REQUEST 3 — verified 0.914 m (4.5-stretcher / 9-header = 36 in) square pier width, 4-station DFT course-period vanishing point x_VP = -347.6 px (P2 at u_SE = -2.39 .. -1.476 m), and 2.76 m 2x4 landscape storefront grid (u_SE = -7.13 .. -4.37 m) with lobby corner column at -7.50 .. -7.13 m
- research/second_pass/buildings/massing_purdue_graduate_student_center_af9c5c7/coverage_matrix.md: updated pier width (0.914 m), Bay 1 storefront span (4.74 m), and REF-14 provenance
- research/second_pass/buildings/massing_purdue_graduate_student_center_af9c5c7/discrepancy_checklist.md: updated target pier width to 0.914 m and Bay 1/Bay 2 opening schedules to match REF-14
- research/second_pass/buildings/massing_purdue_graduate_student_center_af9c5c7/research_report.md: recorded RESEARCH REQUEST 3 verification commands and outputs
- audit/massing_purdue_graduate_student_center_af9c5c7/second_pass/reference_index.json: added REF-14 (6x-8x multi-pier stretcher/header count and vanishing-point verification sheet), totaling 19 indexed sources
- audit/massing_purdue_graduate_student_center_af9c5c7/second_pass/sources/ref14_pgsc_9header_pier_and_vp_proof.jpg: 1480x960 multi-pier verification sheet from REF-01 and unoccluded REF-02 proving 9-header (0.914 m) pier faces and x_VP = -347.6 px

Verified:
- `python C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\massing_purdue_graduate_student_center_af9c5c7\refs\lead_geo\verify_r3_p1_p2_p3.py` -> `Outer colonnade linear fit: px_per_course(x) = 0.002718 * x + (0.9449) -> x_VP = -347.6 px!` (`P1=3.1650`, `Fascia_950=3.5800`, `P2=4.1700`, `P3=6.1300 px/course`; `(P1..P2)/(P1..P3) = 49.55%`)
- `python audit/second_pass_rossen_next30/tools/git_sync.py --building massing_purdue_graduate_student_center_af9c5c7 --status` -> verified exact 6 modified/added research files match `Changed:` above

Unverified:
- Close-up ground-level opening details on the 21.14 m South face (`v2-v1`) - occluded by courtyard trees in aerials (`REF-04`, `REF-06`) and zero ground-level public photos exist across Purdue, e-Archives, Commons, Flickr, or KartaView (`REF-12` CAD plan shows continuous exterior wall line ending at `v1` stair/elevator core)
- Surface finish of interior-of-garage partition walls (`v1-v0`, `v0-v8`, `v8-v7`, `v7-v6`) and exact NW inner glazing-to-brick transition (`v_NE = -9.75 m ± 0.35 m` along `u_SE = -8.69 m`) - `REF-12` CAD plan proves `60°` parking stalls and drive aisles directly abut the interior garage walls (confirming windowless fire-separation walls), but zero public interior garage photos show surface finish; Mapillary v4 API requires OAuth token (not allowed) and KartaView returned 0 photos
- Original 1973/1985/2014 architect and contractor names - not published in public Purdue Board of Trustees, Physical Facilities, or firm portfolio pages (only CE Solutions 2007 garage structural repair documented)

Skipped (out of scope):
- Interior layout modeling and room dimensions (`exterior_only` mode per `AGENT_BRIEF.md` §1.6)
- Asset `.blend` inspection in Blender, builder edits, and `status.json`/`HANDOFF.md` updates (owned by Opus modeler partner per `AGENT_BRIEF.md` §1.7)

Concerns:
- The 3-bay freestanding brick arcade (`Piers 4-6`, `Bays 3-5`) continues dead-straight SE from `v2` (`Pier 3`) for `20.5-21.4 m` to local `(7.3, -29.2)` in reality (`REF-02`, `REF-06`, `REF-07`, `REF-09`), but lies outside both `FID 526` (`PGSC`) and `FID 550` (`PGNW`) and `14.4 m` south of `buildings.json` `local_bounds_m` (`ymin = -14.799 m`); default chosen in the dossier is to terminate `Asset_massing_purdue_graduate_student_center_af9c5c7` cleanly at `Pier 3` (`v2`) so `no_footprint_regression` passes, and flag the unassigned plaza screen wall for master integration.

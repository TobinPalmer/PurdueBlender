STATUS: DONE_WITH_CONCERNS

Changed:
- research/second_pass/buildings/massing_purdue_graduate_student_center_af9c5c7/README.md: resolved Pier 2 GIS-vs-photo spacing conflict via vanishing-point cross-ratio (x_VP=-646.8 px) and rectified header-brick DFT (P1_NW to P2_NW = 47.0% of P1..P3 = 7.64 m, u_SE=-2.66..-1.85 m vs FID526 v4-v3 at -4.61 m)
- research/second_pass/buildings/massing_purdue_graduate_student_center_af9c5c7/research_report.md: recorded projective cross-ratio & rectified brick-count verification for Pier 2 spacing

Verified:
- `python -c "... rectified header DFT ..."` -> `Exact rectified header width = 21.160 rect_px -> total fascia 809..1910 = 151.2 headers = 75.61 bricks = 15.365 m!` (`P1_NW` to `P2_NW` = `47.0%` of `P1_NW..P3_NW` = `7.64 m` out of `16.26 m`)
- `python audit/second_pass_rossen_next30/tools/git_sync.py --building massing_purdue_graduate_student_center_af9c5c7 --status` -> verified exact 2 modified research files match `Changed:` above

Unverified:
- Close-up ground-level opening details on the 21.14 m South face (`v2-v1`) - occluded by courtyard trees in aerials (`REF-04`, `REF-06`) and zero ground-level public photos exist across Purdue, e-Archives, Commons, Flickr, or KartaView (`REF-12` CAD plan shows continuous exterior wall line ending at `v1` stair/elevator core)
- Surface finish of interior-of-garage partition walls (`v1-v0`, `v0-v8`, `v8-v7`, `v7-v6`) and exact NW inner glazing-to-brick transition (`v_NE = -9.75 m ± 0.35 m` along `u_SE = -8.69 m`) - `REF-12` CAD plan proves `60°` parking stalls and drive aisles directly abut the interior garage walls (confirming windowless fire-separation walls), but zero public interior garage photos show surface finish; Mapillary v4 API requires OAuth token (not allowed) and KartaView returned 0 photos
- Original 1973/1985/2014 architect and contractor names - not published in public Purdue Board of Trustees, Physical Facilities, or firm portfolio pages (only CE Solutions 2007 garage structural repair documented)

Skipped (out of scope):
- Interior layout modeling and room dimensions (`exterior_only` mode per `AGENT_BRIEF.md` §1.6)
- Asset `.blend` inspection in Blender, builder edits, and `status.json`/`HANDOFF.md` updates (owned by Opus modeler partner per `AGENT_BRIEF.md` §1.7)

Concerns:
- The 3-bay freestanding brick arcade (`Piers 4-6`, `Bays 3-5`) continues dead-straight SE from `v2` (`Pier 3`) for `20.5-21.4 m` to local `(7.3, -29.2)` in reality (`REF-02`, `REF-06`, `REF-07`, `REF-09`), but lies outside both `FID 526` (`PGSC`) and `FID 550` (`PGNW`) and `14.4 m` south of `buildings.json` `local_bounds_m` (`ymin = -14.799 m`); default chosen in the dossier is to terminate `Asset_massing_purdue_graduate_student_center_af9c5c7` cleanly at `Pier 3` (`v2`) so `no_footprint_regression` passes, and flag the unassigned plaza screen wall for master integration.

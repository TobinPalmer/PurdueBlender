# Second-Pass Revision `r06` Changelog — Purdue University Student Health Center (PUSH)

- **Building ID:** `massing_student_health_center_push_1200c3b` (Rank 43, GIS FID 274)
- **Asset:** `modular/buildings/massing_student_health_center_push_1200c3b.blend`
- **Final `r06` SHA-256:** `5fc6f6610bf93ba21a5e6dc569897d4db22e67724f4e675adee8168d35bbc15a`
- **Scene / Collection / Root:** `Building_massing_student_health_center_push_1200c3b` / `Asset_massing_student_health_center_push_1200c3b` / `AssetRoot_massing_student_health_center_push_1200c3b`
- **Verification:** `67` objects (`1` identity Empty root + `3` portable procedural PBR meshes [`85,998` verts, `63,019` faces] + `63` camera/glossy-invisible native Cycles area lights); `7` self-contained packed signage/chart/art textures (`0` unpacked images, `0` external libraries); all 13 GIS FID 274 vertices verified at `mean_err_m = 0.0241 m`, `max_err_m = 0.1142 m`; **`SELF_AUDIT_DIFF_MAT_TOTAL = 0`**.

## Complete `review_r04` (#139) Resolution (`r05` + `r06` Self-QA Polish)

1. **EXT-1 (Unblocked NE Entrance Bay 3):** Shifted the 3 monumental limestone-framed glazed NE entrance bays (`+18.90..+27.60`), widened the Main Block Floor 1 NE Lobby opening to `+17.00..U_MAIN_SE - T_EXT`, and moved the Floor 1 Nurses' Triage East partition + West Lobby structural column to `+17.10` / `+17.28` behind the solid flanking brick pier. All 3 glazed entrance bays now open 100% unobstructed into the sunlit Main Entrance Lobby.
2. **EXT-2 (SW Rear Overhead Directional Sign):** Self-contained packed graphic texture (`PUSH_Sign_Rear_Img`) reading `PURDUE STUDENT HEALTH / MAIN ENTRANCE / <-- FRONT OF BUILDING` with Purdue gold border matching `gsv_nw_stadium_ave.jpg`.
3. **INT-1 (Zero Raw Interior Brick, Labcorp Window Clearance & Door Vision-Lite Seam):**
   - Extended the Main Lobby Navy reception wall cleanly to `+13.715` and added full-height painted-plaster corner trims at both Lobby NE corners.
   - Added crisp 3-sided painted-plaster interior jamb & head reveal liners inside every exterior window (`add_push_window_v`, `add_push_window_u`) and all 3 monumental NE Entrance storefront bays so zero raw red brick shows inside interior window reveals.
   - Raised the SE Far End & SE SW clinic windows to `Z = 2.42..3.92 m` (8 cm above the Labcorp counter) and centered the Labcorp diagnostics bench strictly on the solid pier (`v = -11.15..-7.35`, clear of both `-12.0` and `-6.5` windows).
   - Closed the 5 mm oak stile/rail gap beside `add_framed_door_v` vision lites and added a crisp 4-bar dark-bronze vision-lite frame.
4. **INT-2 (Packed Crisp Signage & Clinical Graphics — Upright Vertex-Keyed UVs in `r06`):**
   - Keyed `uv_quad` UVs directly by vertex reference and excluded `custom_uvs` faces from `bmesh.ops.recalc_face_normals`, guaranteeing strictly upright, un-rotated, un-mirrored graphics on `sign_rear`, `sign_lobby`, `sign_pharmacy`, `chart_exam`, and `art_caps_1..3`.
   - Shifted the Main Lobby gold-framed `PURDUE UNIVERSITY / STUDENT HEALTH CENTER` plaque (`+7.20..+10.80`) completely clear of the structural column and placed the vertical oak slats cleanly to its North (`+11.20..+13.10`).
5. **INT-3 (Sculpted Chairs, Exam Upper Cabinet Doors/Pulls, CAPS Wall Decor, Potted Plants & Silky Oak Wood Grain):**
   - Refined `make_wood_mat` wave scaling (`(0.65, 3.8, 0.65)`, `Distortion=2.4`) for natural quarter-sawn white oak grain across all desks, doors, slats, cabinets, and conference tables.
   - Sculpted 2-tier cushioned lounge armchairs with sloped armrests and 3-segment contoured ergonomic swivel chairs with waterfall seats.
   - Added 4 recessed vertical oak upper cabinet doors and stainless bar pulls to `add_medical_sink_cabinet_v`.
   - Added 3 framed calming botanical art prints along CAPS Suite 224's long left wall plus sculpted ceramic-potted indoor architectural plants flanking CAPS Check-In and the Main Lobby Welcome Desk.

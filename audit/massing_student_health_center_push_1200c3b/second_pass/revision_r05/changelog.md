# Second-Pass Revision `r05` Changelog — Purdue University Student Health Center (PUSH)

- **Building ID:** `massing_student_health_center_push_1200c3b` (Rank 43, GIS FID 274)
- **Asset:** `modular/buildings/massing_student_health_center_push_1200c3b.blend`
- **Final `r05` SHA-256:** `7127a254d474a0b63efe192976f6ffaea1557650c8ecc289b4cc0b7aa1d91a6e`
- **Scene / Collection / Root:** `Building_massing_student_health_center_push_1200c3b` / `Asset_massing_student_health_center_push_1200c3b` / `AssetRoot_massing_student_health_center_push_1200c3b`
- **Verification:** `67` objects (`1` identity Empty root + `3` portable procedural PBR meshes [`85,998` verts, `63,019` faces] + `63` invisible native area lights); `7` self-contained packed signage/chart/art textures (`0` unpacked images, `0` external libraries); all 13 GIS FID 274 vertices verified at `mean_err_m = 0.0241 m`, `max_err_m = 0.1142 m`; **`SELF_AUDIT_DIFF_MAT_TOTAL = 0`**.

## All 5 `review_r04` (#139) Findings Resolved

1. **EXT-1 (Unblocked NE Entrance Bay 3):** Shifted the 3 monumental limestone-framed glazed NE entrance bays (`+0.95 m` SE to `+18.90..+27.60`, matching `purdue_push_exterior_2020.jpg`), widened the Main Block Floor 1 NE Lobby opening to `+17.00..U_MAIN_SE - T_EXT`, moved the Floor 1 Nurses' Triage East partition and West Lobby plaster column cleanly West to `+17.10` / `+17.28` behind the solid flanking brick pier. All 3 glazed entrance bays now open 100% unobstructed into the sunlit Main Entrance Lobby.
2. **EXT-2 (SW Rear Directional Canopy Sign):** Replaced the 4 blank bronze bars on the overhead rear canopy sign with a self-contained packed procedural bitmap texture (`PUSH_Sign_Rear_Img`) reading `PURDUE STUDENT HEALTH / MAIN ENTRANCE / <-- FRONT OF BUILDING` with Purdue gold border matching `gsv_nw_stadium_ave.jpg`.
3. **INT-1 (Zero Raw Interior Brick, Labcorp Window Clearance & Door Vision-Lite Seam):**
   - Extended the Main Lobby Navy reception wall cleanly into the NE-SE corner (`+13.715`) and added full-height painted-plaster corner trims at both Lobby NE corners.
   - Added crisp 3-sided painted-plaster interior jamb & head reveal liners inside every exterior window (`add_push_window_v`, `add_push_window_u`) and all 3 monumental NE Entrance storefront bays so zero raw red brick appears inside any interior window reveal.
   - Raised the SE Far End & SE SW clinic windows to `Z = 2.42..3.92 m` (8 cm above the Labcorp counter) and centered the Labcorp diagnostics bench strictly on the solid pier (`v = -11.15..-7.35`, clear of both `-12.0` and `-6.5` windows).
   - Closed the 5 mm oak stile/rail gap beside `add_framed_door_v` vision lites and added a crisp 4-bar dark-bronze vision-lite frame (eliminating the vertical white slit next to the Radiology door glass).
4. **INT-2 (Packed Crisp Signage & Clinical Graphics):** Added self-contained packed textures (zero external deps) for the Main Lobby gold-framed navy sign (`PURDUE UNIVERSITY / STUDENT HEALTH CENTER`), Pharmacy overhead bulkhead (`PURDUE PHARMACY +`), and Exam Room clinical health & anatomy poster (`PURDUE HEALTH SERVICES` w/ anatomical heart/lungs diagram and preventive care bars).
5. **INT-3 (Sculpted Chairs, Exam Upper Cabinet Seams/Pulls, CAPS Wall Decor, Plants & Oak Grain):**
   - Upgraded `warm_oak`, `oak_panel`, and `dark_oak` to procedural wave-band oak wood grain shaders (`make_wood_mat`).
   - Upgraded `add_lounge_armchair` with 2-tier beveled plush seat cushions, tapered gently sloped upholstered armrests with rounded caps, and contoured 2-tier reclined backrests; upgraded `add_ergo_chair` with 2-tier waterfall seat and 3-segment contoured lumbar/mid-back/shoulder backrest.
   - Added 4 recessed vertical oak upper cabinet doors (`oak_panel`) and stainless bar pulls to `add_medical_sink_cabinet_v`.
   - Added 3 framed calming botanical art prints (`PUSH_Art_CAPS_1..3`) along the long left wall of CAPS Suite 224 plus sculpted ceramic-potted indoor architectural plants flanking CAPS Check-In and the Main Lobby Welcome Desk.

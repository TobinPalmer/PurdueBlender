# Second-Pass Revision Changelog — Purdue University Student Health Center (PUSH)

- **Building ID:** `massing_student_health_center_push_1200c3b` (Rank 43, GIS FID 274)
- **Address:** 601 Stadium Mall Drive, West Lafayette, IN 47907 (Completed 1961)
- **Asset:** `modular/buildings/massing_student_health_center_push_1200c3b.blend`
- **Scene / Collection:** `Building_massing_student_health_center_push_1200c3b` / `Asset_massing_student_health_center_push_1200c3b`
- **Placement:** Exact identity campus world-space coordinates preserved per `modular/manifest.json` (`bounds_min=[-229.5036, 294.0197, 0.0000]`, `bounds_max=[-172.6153, 365.2190, 17.4400]`, size `56.89 × 71.20 × 17.44 m`).
- **GIS Footprint Verification (`self_audit_push.py`):** All 13 GIS FID 274 vertices verified at `mean_err_m = 0.0241 m` (`2.4 cm`), `max_err_m = 0.1142 m`.
- **Geometry & Portability Verification:** `67` objects (`1` identity `AssetRoot` + `3` portable procedural PBR meshes [`74,370` verts, `53,776` faces] + `63` camera/glossy-invisible native Cycles architectural area lights); `0` external libraries; `0` unpacked images; **`0` different-material coplanar face overlaps (`SELF_AUDIT_DIFF_MAT_TOTAL = 0`)**.
- **Final `r04` SHA-256:** `23aaee5f3cd78d2c04906aa258ae5ef1911f747f4e37bf547d92d4c5e6b50bda`

## Revision History

### Baseline (`adf3077b85225167a52771009f44571da24e8204290b125e6e3352be83c7bdec`)
- Single hollow 1-object massing mesh with broken floating roof triangles, flat brown walls, sticker windows, missing SE entrance pavilion, missing NW glass-block stair tower, missing covered ramp/loading dock, and no interior.

### `r01` (`3f06f47c48b890ecbf8e4f12b099069ed179a138c34c57b479cc99f1b7d0258a`)
- Full second-pass architectural exterior and complete 3-story + SE Entrance/Clinic Wing walkable interior rebuilt from scratch in `modular/buildings/build_massing_student_health_center_push_1200c3b_second_pass.py`.
- Grounded in Purdue Today 2020 NE Stadium Mall plaza photo, IGIO Spring 2023 leaf-off orthophoto, Esri World Imagery, 5 April 2026 Google Street View panoramas (NW/SW/SE/ramp), GIS FID 274 polygon, and Purdue PUSH/CAPS/Radiology/Labcorp service documentation.
- Drove different-material coplanar face overlaps from `178` -> `0`.

### `r02` (`126fc97c1ac25874012d0b606505998ac79d362997068fcf0ccdb19a43be5666`)
- Warmed Purdue red-brown brick and Indiana buff limestone albedos and sharpened the 20×20 cm greenish-grey glass-block mortar grid on the NW stair tower.
- Trimmed the NW Stair/Elevator Tower penthouse depth (`V_MAIN_S + 4.10`) so its hipped terracotta cap kisses the SW roof ridge cleanly clear of the recessed central flat roof well (matching `indiana_2023_push_orthophoto.jpg`).
- Shortened the Extended Care covered ramp brick retaining wall to `+14.20..+20.24` to reveal the glazed dark-bronze covered ramp walkway (`gsv_sw_ramp_closeup.jpg`); lowered the loading dock brick screen wall with pale limestone coping cleanly clear of the 3rd SW clinic window; added yellow dock curb and 3 black rubber dock bumpers.
- Upgraded the 3 monumental NE entrance bays with dark-bronze storefront mullions, white center double doors, and corner-aligned 3D brushed-silver Caduceus (`purdue_push_exterior_2020.jpg`); added graphic stripes on the NW rear canopy overhead sign.
- Furnished and lit the South-East corner offices on Floors 1–3 (`+25.35..+28.35`) so all far-SE upper windows illuminate evenly.
- Calibrated neutral daylight sky in `render_interior_push.py` to match `sp_render.py`.

### `r03` (`aa05eb18eefaec0c9d9a57c7c0de0815116cadeb2aeb00ae78f2a1ee8a354e73`)
- Unified the entire SE Main Entrance Lobby (`u = +18.22..+33.97, v = +6.30..+13.70`) onto one continuous level `Z = 0.56 m` terrazzo floor with `4.35 m` acoustic ceiling, eliminating the Floor 1 slab/brick wall intrusion; added monolithic terrazzo Grand Steps + solid-curb ADA Accessibility Ramp with supported stainless handrails and glass-and-stainless balustrade overlooking the Lobby.
- Made Spine Corridor warm-oak healthcare bumper handrails strictly doorway-aware on both North and South walls and sealed the `10 mm` ceiling edge seam along `V_CORR_S`.
- Shifted all Exam Room oak/quartz medical sink cabinets clear of corridor doorways and added framed Purdue clinical charts and biohazard sharps containers.
- Replaced the Radiology observation window frame with a 4-bar hollow dark-bronze frame around clear lead glass looking cleanly into the Technologist Control Room and shifted Radiology Exam troffers clear of the overhead X-ray gantry rails.
- Wrapped the Main Block SE interior brick pier in plaster inside the Pharmacy and upgraded the Pharmacy back wall to stocked 5-tier open medicine shelves, glass transaction screen, and Purdue Navy/Gold bulkhead signage.
- Removed the transverse divider at `u = +12.6` on Floor 2 so **CAPS Suite 224** opens into a single sunlit 15 m reception and waiting lounge (sage accent wall, vertical oak slats, Check-In Desk, lounge pods, and 4-legged oak coffee tables).
- Added full-height plaster liners along the NW Glass-Block Stairwell shaft (eliminating upper brick corner exposure), dark-bronze whiteboard frames + marker trays in Boardroom/Group Therapy, and stall partitions + porcelain toilets in all Men's and Women's restrooms.

### `r04` (`23aaee5f3cd78d2c04906aa258ae5ef1911f747f4e37bf547d92d4c5e6b50bda`)
- Switched Exam Room wall biohazard sharps containers from emissive `exit_sign` to non-emissive matte medical red plastic (`safety_red`), removing unwanted red window glow.
- Added painted plaster jacket wrapping the interior brick pier visible through the Radiology lead-glass observation window (`U_SW_WING + T_EXT .. U_SW_WING + 1.24`).
- Re-verified `0` different-material coplanar overlaps (`SELF_AUDIT_DIFF_MAT_TOTAL = 0`), `mean_err_m = 0.0241 m` across all 13 GIS FID 274 vertices, and rendered the complete synchronized `r04` exterior (13 `sp_render.py` + 5 matched probes) and interior (8 eye-level 100%-native views + 3 orthographic floor-plan cutaways) review set.

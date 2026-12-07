# Grissom Hall (`massing_grissom_hall_01fd0e0`) — Second-Pass Revision `r03` Changelog

- **Revision:** `r03`
- **Asset:** `modular/buildings/massing_grissom_hall_01fd0e0.blend`
- **SHA-256:** `fc65da3b76c621c849d8af078c40b036966daab0abfae57c627afaabdadcca6f`
- **Scene / Collection:** `Building_massing_grissom_hall_01fd0e0` / `Asset_massing_grissom_hall_01fd0e0` (`121` total objects: `AssetRoot` + `58` procedural PBR meshes [`119,596` verts, `74,117` faces] + `62` calibrated invisible-to-camera native Cycles architectural area lights; `2` packed procedural graphic textures `GRIS_WaveMural_Tex` & `GRIS_WelcomeWall_Tex`; `0` leaked objects, `0` external dependencies)
- **Bounds (campus world meters):** `min = [212.7836, -140.3412, -0.0700]`, `max = [258.3257, -74.4298, 20.6000]` (`45.54 × 65.91 × 20.67 m`, locked to Purdue GIS FID 236 + 1906 South portico & West canopy + 2018 3DEP LiDAR hipped slate roof ridge `19.35 m` & masonry chimney cap `20.60 m`)

## Changes from `r02` -> `r03` (Final Pre-Submission Self-Audit Polish)
1. **100% Seamless Historic Red-Brick Exterior Corners:** Inset the inner plaster/dado layer (`d_in..d_mid`) by `0.24 m` from exterior corners inside `add_punched_exterior_wall()` (`inset_in_start=0.24, inset_in_end=0.24`, `0.0` at collinear upper-3F joints) and removed the protruding corner boxes — completely eliminating the vertical plaster end-cap stripe near convex exterior corners across all 4 elevations & obliques.
2. **Crystal-Clear Grazing-Angle Architectural Glass & Warmly Lit 3F Faculty Offices:** Capped `GRIS_Glass_Clear` Fresnel glossy reflection factor via `ShaderNodeMath(MULTIPLY, 0.24)` so grazing-angle interior sliding-glass office doors stay crystal-clear instead of turning dark mirror-black; aligned 3F lime-green corridor soffits cleanly to glass headers (`26.52..27.55` and `29.65..30.70`), terminated teal partition walls flush at `26.54`/`30.68`, and added suspended linear LED luminaires inside all 14 3F faculty offices.
3. **Eliminated `0.17 m` Floor 2 Carpet Seam Overlap (`v = 19.60..19.77`):** Matched Floor 2 South-East lobby carpet and Open Grad Hub carpet cleanly at `v_col_s_in = V_COLON_S - WALL_T`, removing the thin horizontal overlap seam in `cutaway_f2_second.png`.
4. **Completed Floor 1 Behind-Alcove Courtyard Niche (`u = 10.36..16.34, v = 18.34..23.56`):** Laid disjoint pale porcelain plank floor and furnished the sunlit courtyard niche with a round maple study table & 4 chairs.

See `audit/massing_grissom_hall_01fd0e0/second_pass/revision_r02/changelog.md` for the full `r01 -> r02` 11-item exterior + interior upgrade log.

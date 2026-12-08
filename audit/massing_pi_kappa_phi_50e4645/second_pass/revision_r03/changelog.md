# Revision r03 — Pi Kappa Phi (`massing_pi_kappa_phi_50e4645`)

- **Asset Path:** `modular/buildings/massing_pi_kappa_phi_50e4645.blend`
- **SHA-256:** `4a55858c4dbfc57ccd0ef0ef30ddd9111b2a3e5019f1e35aabed4034a4c34665`
- **Export Collection:** `Asset_massing_pi_kappa_phi_50e4645` (`100` objects: `65` procedural PBR meshes [`57,997` polygons / `205,717` vertices] + `35` invisible native Cycles area lights, `39` procedural PBR materials)
- **Strict Reopened Geometry Audit (`geometry_audit_r03.json` & `self_audit_pkp.py`):**
  - `0` leaked objects, `0` external images/libraries, `0` materialless meshes
  - **`0 / 35` visible lights** (`visible_camera=False`, `visible_glossy=False`, `visible_transmission=False` on all 35 area lights)
  - **`0` exact 2D-clipped diff-material SAT coplanar overlaps** (reduced from `14` to `0`)
  - **`0 / 110` blocked glazing panes**
  - Exact GIS FID 799 world bounds: `X=[300.0027, 318.5401]`, `Y=[-89.3995, -65.5544]`, `Z=[0.0000, 10.5500]`

## Resolution of All 3 `review_r02` Findings

1. **`EXT-1` (Neutral-Daylight Roof Shingle & Ashlar Stone Calibration):**
   - Calibrated `PKP_RoofShingle` for neutral physical daylight (`MULTIPLE_SCATTERING` Nishita sky, `bg=0.16`, `AgX`, `exposure=0.0`): deepened linear base colors to `(0.024..0.044)` weathered dark charcoal-brown/slate with `(0.010, 0.008, 0.007)` shadow grooves, raised `Roughness = 0.94`, lowered `Specular IOR Level = 0.16`, and boosted shingle course bump (`Strength = 0.52`), eliminating all grazing sky washout across every roof slope.
   - Deepened `PKP_DarkTrim` (`(0.042, 0.032, 0.026)`, `Roughness = 0.58`, `Specular IOR Level = 0.25`) so dormer cheeks, bargeboards, and window mullions hold rich dark espresso-bronze in full sun.
   - Deepened and variegated `PKP_AshlarStone` (`Color1/Color2` calibrated for crisp warm buff-taupe stone contrast against the bright pale cut-limestone 3-arch entry porch, heraldic crest, sills, and barrel dormer lunettes).
2. **`INT-1` (Rec Room UV-Sphere Pool Balls, Dark Recessed Pockets & Crisp Interior `PKP_Glass`):**
   - Added smooth 3D welded `UV-Sphere` builder (`MeshBucket.add_uv_sphere_uvz` / `Builder.sphere`) and replaced all cylinder pool balls with a full 15-ball regulation racked triangle + white cue ball of smooth 3D spheres (`r = 0.0285 m`).
   - Replaced solid beige rail-top pocket discs with dark matte-charcoal recessed pocket drop openings (`PKP_Charcoal`) framed by dark-bronze corner/side pocket castings (`PKP_DarkBronze`).
   - Rebuilt `PKP_Glass` reflection curve (`0.03 + 0.16 * Facing^3` over clear `(0.84, 0.90, 0.94)` transparent BSDF) so interior daylight windows stay crystal-clear with zero ghostly room reflections while keeping subtle sky-blue oblique exterior Fresnel reflections.
3. **`TECH-1` (Zero Exact 2D-Clipped SAT Overlaps & `visible_transmission=False` on All 35 Lights):**
   - Set `visible_transmission = False` alongside `visible_camera = False` and `visible_glossy = False` on all 35 native Cycles area lights (`visible_lights = []`).
   - Eliminated all 14 exact 2D-clipped SAT diff-material overlaps (`true_2d_diff_mat_coplanar_total = 0`):
     - Porch soffit (`PKP_CeilingWhite`) started strictly behind stone arches at `u_inner + 0.012` (`2` hits cleared).
     - Crest brass emblem shrunk to `z = 5.348..5.412, r = 0.048` at `u_proj - 0.172` (`2` hits cleared).
     - Bay window rear vertical mullions shifted cleanly outside `U = 0.00` to `(-0.065, v_lo + 0.055 / v_hi - 0.055)` (`3` hits cleared).
     - Front gable rake bargeboards (`u_eave - 0.035`, `segs=8`), front gable ridge caps (`Z_RIDGE + 0.045`, `r=0.055`, `segs=8`), and main N-S ridge cap (`V = 3.340..19.760`, `Z = Z_RIDGE + 0.010..0.10`) offset cleanly from roof planes (`3` hits cleared).
     - East rear alley door frame & leaf inset cleanly inside `11.05..12.35` plaster opening (`1` hit cleared).
     - Split L2 Suite 207/208 West baseboards cleanly outside spine doorways (`1` hit cleared) and shifted L3 Cross-Gable beds inward (`u0 + 0.59, v0 + 1.00`) clear of baseboards & chairs (`2` hits cleared).

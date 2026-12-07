# Beering Hall (`beering_hall` / BRNG) — Second-Pass Revision `r07` Changelog

- **Asset**: `modular/buildings/beering_hall.blend`
- **SHA-256**: `0320b21b1b4414b230c528113e65bdc76fdb9a03691927e1bdc1d2c5f4461a8b`
- **Scene / Collection / Root**: `Building_beering_hall` / `Asset_beering_hall` / `AssetRoot_beering_hall`
- **Scene Hygiene**: `total_scene_objects == collection_objects == 19` (`1` root empty + `18` portable procedural PBR meshes, `333,740` verts / `198,471` faces; `0` stray objects, `0` cameras/lights, `0` unpacked images, `0` linked libraries).
- **Exact Automated Self-Audit (`self_audit.py`)**:
  - **Interior coplanar different-material overlaps**: **`0`** across all 7 floors & 4 stairwells.
  - **Exterior coplanar different-material overlaps**: **`9`** tiny hidden underside/reveal faces across `198,467` polygons.
  - **Blocked exterior glass panes**: **`0 / 510`**.
  - **Bounds & Footprint**: `[-37.464, -35.021, -0.250]` to `[38.805, 42.558, 36.150]` m (`76.27 × 77.58 × 36.40` m).

## Resolution of All 3 Remaining Interior Items from `review_r06` (Exterior Already Locked at 10.0/10.0)

1. **`INT-R06-1` — Curved SE Conference Suite Floor & Ceiling Continuous Polygon (`probe_r07_f4_se_curved_suite.png`)**:
   - Replaced the overlapping rectangular box + circular annulus sector east of `bx = 33.35` on Floors 1–6 with ONE unified non-overlapping `mb.prism()` polygon for both `int_carpet_office` floor and `int_ceiling` acoustic grid, completely eliminating the Cycles same-material coplanar triangular black sliver on both floor and ceiling.
   - Sealed the 64 cm vertical return wall (`bx = 36.48..37.54, by = 9.70, z = 0..F6`) connecting the curved SE brick bay (`a = +18°`) to the recessed East Office Bar wall (`OB_X_EAST_REC = 36.90`) with brick exterior + smooth plaster interior, closing the vertical daylight sliver watertight on Floors 1–5.
2. **`INT-R06-2` — Floor 7 Penthouse Gallery West Portal & Central Tower Upper Plaster Liner (`probe_r07_f7_corridor_west.png`)**:
   - Lined the East-facing interior corridor end-wall of the 7F Penthouse Gallery (`bx = -7.84, by = 8.90..11.50`) with smooth painted plaster + rich cherry wood portal casing framing the walkable opening into the Floor 7 Central Tower elevator lobby, and extended the 7F corridor terrazzo 2 cm south to `by = 8.90` flush with the South wall.
   - Converted all 4 hollow Floor 7 Central Square Tower stepped attic collar walls (`z = 26.73..28.83 m`) from brick boxes to `punched_wall(..., ext_mat="brick", int_mat="int_wall")` so the entire Floor 7 Central Tower interior visible through the cherry portal is finished in smooth painted plaster up to the ceiling (zero exposed brick).
3. **`INT-R06-3` — Vision 21 Rotunda NW Doorway Ceiling Soffit (`probe_r07_f7_rotunda_door.png`)**:
   - Sealed the small rectangular ceiling notch above the white pier beside the cherry entry door frame with a clean white plaster soffit (`bx = 29.75..30.88, by = 9.10..12.25, z = c_rot - 0.036..c_rot + 0.150`), trimmed strictly clear of the circular inner coffer tray.

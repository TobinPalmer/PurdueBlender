# Independent Visual Review: Union Club Hotel (`massing_union_club_hotel_0d22460`) — `r02`

- **Rank:** 32 (Wave 2, `exterior_only`)
- **Asset:** `modular/buildings/massing_union_club_hotel_0d22460.blend`
- **SHA-256 (verified on disk):** `eb2f11307edb67b0ba97b2124ea9833edba84fb792a6855ca4c71339e5052ce2`
- **Reviewer:** `rev-w2-b` (independent review of committed `r02` asset; supersedes `CANCELLED.md` note so the saved asset on disk has an honest recorded grade)
- **Exterior Score:** **6.60 / 10.0** (`accepted: false`)
- **Interior Score:** `null` (`interior_status: "none"`, exterior shells only with opaque glass)

## Score Breakdown

| Criterion | Awarded | Max | Summary |
| --- | ---: | ---: | --- |
| Windows & openings | 2.05 | 3.00 | Major east-elevation fixes (`S_body` 4 pairs, `middle block` 4 pairs + gable bay, `F bay` position, broad dormers, 1955 north block dark-bronze quoined windows). Deducted for empty `UCH_CantedBay_Walls` (-0.35), unphotographed/unrendered W/N/courtyard (-0.45), and simplified vestibule/C-link glazing (-0.15). |
| Signature architecture | 1.55 | 2.50 | Strong improvements on flat coped tower parapet with carved panels, stair tower open deck + east stone strips/vent, and oriel. Deducted for missing SW canted bay walls (-0.45), porte-cochere south lettering colliding with lanterns (-0.25), extra mid-triangle limestone band on `E_part` south gable (-0.15), and minor porte-cochere eave/leader omissions (-0.10). |
| Proportions, massing & roof | 1.30 | 2.00 | Wing massing and cross-gables improved, but 0-vertex `UCH_CantedBay_Walls` at `(0,0,0)` corrupts collection `world_bounds` to `x [0, 277.9], y [-284.9, 0]` (-0.45), clipping `roof.png` and preventing full inspection of roof/W/N massing (-0.20), plus minor roof junction details (-0.05). |
| Materials, colour & depth | 1.25 | 1.50 | Fixed variegated `UCH_Slate` shader and 5:1 American / running brick bonds render well. Deducted for flat opaque glass & C-link stone tone (-0.15) and missing canted bay masonry / unrendered W/N finishes (-0.10). |
| Whole-building consistency | 0.45 | 1.00 | Matched east views (`ref_marr02`, `ref_cdg`, `ref_marr01`, `ref_shiel`, `ref_dd33`) are coherent, but origin-bounds corruption breaks all 13 standard views (`eye_north` shows empty horizon, `roof.png` clips south half) and 10 planned close-up views were never rendered (-0.55). |
| **Total** | **6.60** | **10.00** | **Not accepted (`failed_gates`: `reference_coverage`, `no_unresolved_material_discrepancy`, `no_footprint_regression`)** |

## Key Findings

1. **Critical — Empty `UCH_CantedBay_Walls` mesh (`0` verts / `0` faces) & corrupted bounds:** Caused by overlapping full-length frieze cutters in the EXACT boolean (`r02/canted_probe.txt`). Leaves the SW canted bay wallless and drags `world_bounds` to `(0,0,0)`, mis-framing every standard render (`eye_north.png` is blank). Must rebuild with the `r03` shortened-cutter fix and fail-closed empty-mesh checks.
2. **High — Porte-cochere south lettering collision:** `UNION CLUB HOTEL` on the south beam is too wide and collides directly with both lanterns (`c_porte_se.png`, `ref_shiel.jpg`), obscuring `EL` on the right and touching `U` on the left.
3. **Medium — `E_part` south gable band:** Remove the extraneous mid-triangle limestone band (`ref_shiel.jpg` vs `SHIEL-EXT`).
4. **Medium — West/North/Courtyard coverage & renders:** Render full west, north, and courtyard views after fixing bounds in `r03`, and seek elevation photos for the unphotographed west/north/courtyard faces.

# Mechanical Engineering — second-pass exterior record

| | |
| --- | --- |
| Stable ID | `mechanical_engineering` |
| Asset | `modular/buildings/mechanical_engineering.blend` |
| Collection | `Asset_mechanical_engineering` |
| Root | `AssetRoot_mechanical_engineering` |
| Local frame | unchanged; placement origin `(66.300, 86.5)` |
| Queue position | rank 2 of the central-campus second-pass ranking; owner Rossen |
| Research dossier | [`research/second_pass/buildings/mechanical_engineering/`](../../../research/second_pass/buildings/mechanical_engineering/README.md) |

Builder: [`modular/buildings/build_mechanical_engineering_second_pass.py`](../../../modular/buildings/build_mechanical_engineering_second_pass.py). It is idempotent and headless, and reads `volumes.json`.

```
python audit/mechanical_engineering/second_pass/derive_volumes.py          # needs shapely; writes volumes.json
blender -b modular/buildings/mechanical_engineering.blend --python modular/buildings/build_mechanical_engineering_second_pass.py
blender -b <asset> --python audit/mechanical_engineering/second_pass/review_render.py -- <outdir> <prefix>
blender -b <asset> --python audit/mechanical_engineering/second_pass/model_dsm.py -- <dsm.npy>
python audit/mechanical_engineering/second_pass/lidar_compare.py <dsm.npy> <out_prefix>   # laspy[lazrs], pyproj, shapely
blender -b <asset> --python audit/mechanical_engineering/second_pass/validate_reopen.py -- <out.json>
```

| Path | Content |
| --- | --- |
| `reference_index.json` | Sources with URL, provider, date, face, viewpoint, licence and SHA-256 |
| `coverage_matrix.md` | Per-face status and viewpoint log |
| `discrepancy_checklist.md` | r0 discrepancies and r1 status |
| `change_log.md` | Revision changes |
| `lidar_profiles.md` | Heights, roof breaklines, GIS/LiDAR conflicts, DSM error table |
| `volumes.json`, `derive_volumes.py` | Plan polygons (GIS + LiDAR) used by the builder |
| `aerial_local_frame.png` | Esri imagery resampled to the local frame |
| `baseline/` | r0 renders, ortho top, LiDAR comparison |
| `r1/` … `r5/` | Renders, ortho top, render settings, LiDAR comparison/stats, reopen validation per revision (`r5_rail_*` show the detached block) |
| `comparisons_r1/` … `comparisons_r5/` | Reference / revision matched strips |
| `review_rNN/` | Independent reviewer outputs only |

| Rev | Asset SHA-256 | Roof vs LiDAR (MAE / within 1 m) | Independent score | Review |
| --- | --- | --- | --- | --- |
| r0 (first pass) | `06dd926bcd5c71edcb54a9f7a2073f88048b31664e7e423b9b64bcfed54d561b` | 4.05 m / 27.5 % | — (first-pass 8.0, other rubric) | `../../complete_me/independent_review_r3.md` |
| r1 | `78ad49c8ba0d34ae346430ee037d0807dd3316706f4c64466d1d63f4a55185f7` | 0.51 m / 91.7 % | 5.90 / 10 (not accepted; 2 gates failed) | `review_r01/` |
| r2 | `9ec68a182b326fa15f84abca92a8f523e912c6fe1a6f163245981efe2fa3b2c6` | 0.53 m / 91.3 % | not reviewed (user chose not to run a review for r2) | — |
| r3 | `baf4e77d6c75cdc6b7eeaf2ba9d2715d5423b85540838ab925f2b341c8c87a91` | 0.53 m / 91.3 % | not reviewed | — |
| r4 | `caba5cd3d46bdc1e127aa54a0b223e461f52d917fb83c15c1e9b3b134ef78779` | 0.52 m / 91.5 % | not reviewed | — |
| r5 | `3fdad4c3601eab430733d55ea3ebc51fa8489476b719a12ef92b41ed1eca5ef3` | 0.52 m / 91.5 % (FID857 only) | not reviewed | — |

r2 carries the user's plan corrections from 2026-10-30, applied even where the 2018 LiDAR suggested skewed edges:

- Every wall runs at 0, 90 or 45 degrees to the 1932 bar.
- Every hip roof has equal band widths and 45-degree hips.
- The Gatewood ring roofs keep sunken light wells.
- The east-block south wall is the user's equal 4.5 m staircase.

It also fixes the r01 reviewer's bug list. See `change_log.md`.

From r5 the asset also contains the detached block that the GIS lists as the American Railway Building (FID 107), modelled here at the user's direction. The separate `american_railway_building` asset needs to be hidden or retired in the master to avoid a duplicate.

Integration: the master is Tobin-owned. Once a revision passes review, `modular/manifest.json` needs its object list and bounds regenerated, because the object names changed. The `Placement_mechanical_engineering` marker and origin are unchanged.

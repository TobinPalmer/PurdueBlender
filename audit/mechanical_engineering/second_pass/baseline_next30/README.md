# Mechanical Engineering: baseline for the Rossen next30 batch (2026-12-07)

## Asset on disk when this batch started

- Path: `modular/buildings/mechanical_engineering.blend`
- SHA-256: `e8439df6be091ad681ee535df571e692758734c0f6e50d8cfba9bda6ba569bc9` (Tobin master run r02, reviewed 2.80/10, rejected; see `../review_r02_2026-11-03/result.json`)
- Fresh-open check (Blender 5.2.3 LTS, `tools/fresh_open_check.py`): `fresh_open_tobin_r02.json`
  - scene `Building_mechanical_engineering`, collection `Asset_mechanical_engineering`, `AssetRoot_mechanical_engineering` present at identity
  - 106 objects, 104 meshes; no linked libraries, no external images, no objects without material
  - world bounds x[-54.329, 62.831] y[-34.063, 58.033] z[0, 18.915] (manifest local bounds x[-54.33, 62.83] y[-34.06, 58.03] z[0, 18.75]; footprint unchanged, roof props add 0.165 m)

## Why no new 13-view baseline render

A second-pass baseline already exists for both lines, so the batch does not spend a Blender slot re-rendering it:

- `../review_baseline_2026-11-03/` - Tobin's baseline review of the first-pass asset (SHA `06dd926b...`, 2.45/10).
- `../review_r02_2026-11-03/` - renders of the current asset (north, south, east, west, ne, sw, top, elevations, portal and NW close-ups).
- `../rossen_local_2026-10-30/baseline/` - Rossen's local baseline renders of the first-pass asset.

## Interior present in the asset at baseline

Tobin's r02 kept the first-pass interior unchanged (inventory from a fresh open of the first-pass asset `first_pass_546c12c_R3.blend`, SHA `06dd926bcd5c71edcb54a9f7a2073f88048b31664e7e423b9b64bcfed54d561b`, cache copy):

| Object(s) | What it is | Notes |
| --- | --- | --- |
| `ME_Official_857_Estimated_Floor_0 / _4.5 / _9 / _13.5` | full-footprint floor slabs of GIS FID 857 at 0, 4.5, 9, 13.5 m | estimated, uniform 4.5 m storey; ignore the real wing levels (1932 bar G/1/2/3 + attic, 1929 wing G/1/2, 1942 wing B/G/1, Gatewood B/1/2/3) |
| `ME_Official_108_Estimated_Floor_0` | slab of the FID 108 equipment block | estimated |
| 36 x `ME_Slide12_Partition_*` | 3.8 m partitions traced from "Purdue2025 Safety slide12" (ground floor ME + first floor Gatewood) | first-pass affine registration failed an independent containment check (`audit/complete_me/REVIEW.md`); one level only |
| material `ME_Interior_Concrete_Estimated`, `ME_PlanBased_Interior_Painted.001` | interior materials | flat colours |

Plan for this batch: keep the lineage, but supersede these objects with per-wing slabs at evidence-based levels and re-registered partitions for every level (see `research/second_pass/buildings/mechanical_engineering/interior_layout.md` and `../change_log.md` once written).

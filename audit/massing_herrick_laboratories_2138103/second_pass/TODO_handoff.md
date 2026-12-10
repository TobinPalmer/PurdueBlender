# Master Sync Handoff Note — R146 Herrick Laboratories / Herrick Acoustics (`massing_herrick_laboratories_2138103`)

When Tobin runs the next `purdue_campus_master.blend` sync after R146 (`HERL`) is accepted:

1. **Duplicate Unranked OSM Fallback Massing Blocks:** As documented in `research/second_pass/buildings/massing_herrick_laboratories_2138103/README.md`, two small unranked OSM fallback massing entries overlap the historic `FID 246` footprint of Herrick Laboratories (`HERL`):
   - `massing_house_117396616_13da063`
   - `massing_house_117396597_757136b`
   Both should be retired/unlinked in `purdue_campus_master.blend` and `modular/manifest.json` during master sync so they do not clip through the rebuilt `HERL` complex.
2. **Coordinate Frame Preservation:** `massing_herrick_laboratories_2138103.blend` retains exact campus world-space identity placement (`AssetRoot_massing_herrick_laboratories_2138103` at `(0, 0, 0)`, `Z >= 0.000 m`), matching `modular/manifest.json` (`placement_transform: "identity; object coordinates retained in campus world space"`).

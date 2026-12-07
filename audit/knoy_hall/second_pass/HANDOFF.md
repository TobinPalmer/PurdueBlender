# knoy_hall second pass (Rossen next30): handoff

- Agent: a13ac93f-37d1-4e5b-b2b7-fd857a1ca218 (coordinator caedf53d-cd98-484b-9f9e-864ecb70a98c)
- Brief: `audit/second_pass_rossen_next30/AGENT_BRIEF.md` (re-read after any restart)
- Asset: `modular/buildings/knoy_hall.blend`, collection `Asset_knoy_hall`, scene `Building_knoy_hall`, root `AssetRoot_knoy_hall`
- Base asset (first pass, graded 8.1): sha256 `45e8c72b96205df43fc0bd89251e2766fc4c754ce14d6e4b257eccf33cbe1016`, 158 objects, 0 images, 0 libraries
- Cache: `C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\knoy_hall\` (assets/, sources/, scripts/, renders/)
- Always pass ABSOLUTE output paths to sp_render.py and any Blender render/save call (coordinator notice 2026-12-07).

## State

- Phase: research (baseline renders in `baseline_next30/`).
- No revisions or reviews yet.

## Key findings so far

- First-pass exterior is a generic uniform 5-storey shell with full-length dark ribbon glass and pale bands; the real building is red-brown brick with narrow strip windows, stepped terraces and parapets.
- Indiana 2018 QL2 LiDAR (CC0) shows roof terraces at ~5.2 / ~9.7 / ~14.2 / ~18.7 m above ground (1/2/3/4 storeys at 14'-8" = 4.47 m floor-to-floor), parapets ~19.5-20 m, penthouses 21-25 m.
- Terraces: west bar 4 storeys (x -16..-9); NE wing = four 45-degree bars stepping 4/3/2/1 storeys to the SE; south block 4 storeys (x -9..17) with a 3-storey strip on its west side (x -15.5..-9.5); main penthouse at x -17..-1, y -4.5..4.5; NW stair/elevator tower penthouse near (-12..-6, 24..32).

## Next steps

1. Commit baseline; research (photos, elevations, interior plans); write reference_index, coverage, viewpoint log, discrepancy checklist, interior_layout.md.
2. Build r01 (rebuild exterior massing from LiDAR terraces; brick + strip windows; keep/fix first-pass interior).

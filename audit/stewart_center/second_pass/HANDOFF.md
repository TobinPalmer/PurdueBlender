# Stewart Center (stewart_center): second-pass handoff

- **Agent:** Rossen second-pass agent, conversation `19ed0924-9357-433e-8825-73d38311f26b`. Coordinator: `caedf53d-cd98-484b-9f9e-864ecb70a98c`.
- **Brief:** `audit/second_pass_rossen_next30/AGENT_BRIEF.md` (reread after any restart).
- **Base asset:** first pass r4, SHA-256 `a10c5e28e0e90f83352e871c3deda5a747198d2398969f4491c756cf95a72b9a` (1,186,109 bytes); exact copy in `cache/stewart_center/assets/base_firstpass_a10c5e28e0e9.blend`.
- **Cache:** `C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\stewart_center\` (full-size refs in `refs/`, LiDAR in `lidar2017_zoom_dsm.npy`, scripts in `scripts/`).

## State

- Phase: **research**. Baseline render set + fresh-open check done (`baseline_next30/`).
- Source snapshots in `sources/` (Purdue PCED / PMU pages: 5 floor plans, Loeb and Fowler photos, drone view from the west, 4 interior photos; LiDAR 2017 height maps; Esri z20 overlay).

## Key findings so far (details go into the dossier)

- First pass put Loeb Playhouse and its fly loft in the NE block and a Corinthian portico on the south face. Both contradict the PMU floor plans and the 2017 LiDAR: Loeb is in the NW (fly tower X -38.8..-24.5, Y 8..42, roof 23-24 m), the NE block is the old University Library (stacks), and there is no portico (the portico photo is almost certainly Hovde Hall).
- Main block: brick, flat deck at 16 m with a red clay-tile hip band (eave about 13 m). West wing and Fowler: low, flat at 9-10 m. NE block: two N-S tile-roof wings (ridges about 17 m). Raised penthouse 20-21 m at X -24..8, Y -29..-19.
- Interiors to build: Loeb (1,011 seats, two levels, stage at the east of the house), Fowler Hall (388 seats, single level, stage at the west), West Foyer with the 58 ft Savage mural, terrazzo main corridor, HSSE Library with oval rotunda, Ringel Gallery, Welcome Center, meeting rooms.

## Next steps

1. Finish exterior evidence (south, east, north faces), register PMU plans to local coordinates.
2. Write dossier, interior_layout.md, coverage matrix, viewpoint log, discrepancy checklist. Commit.
3. Build r01 (`modular/buildings/build_stewart_center_second_pass.py` + `_r01.py`), render, compare, change log, commit.
4. Primary review r01.

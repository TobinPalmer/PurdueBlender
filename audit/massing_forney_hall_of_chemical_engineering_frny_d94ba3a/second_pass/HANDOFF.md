# Forney Hall (FRNY) second pass: handoff

- Building id: `massing_forney_hall_of_chemical_engineering_frny_d94ba3a` (rank 14, Rossen batch)
- Agent conversation: `84b45220-dcde-41a1-b050-857cb5494761`; coordinator `caedf53d-cd98-484b-9f9e-864ecb70a98c`
- Brief: `audit/second_pass_rossen_next30/AGENT_BRIEF.md` (authority; reread after restart)
- Cache: `C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\massing_forney_hall_of_chemical_engineering_frny_d94ba3a\`

## State

- Phase: **research** (baseline done).
- Base asset (first pass, graded 8.2): SHA-256 `24d28f5617a7b9a9604812a49f7c9e855d75257ac4832ea44d7e8eed6d51b216`, 21 objects (16 mesh, 5 font), no `AssetRoot`, nothing parented, flat 13.9 m extrusion of the 22-point GIS ring, uniform 5-row window grid, schematic interior collection `FRNY_Schematic_Interior` (4 floor plates, atrium/tower block, auditorium block, lab benches, 3 floating FONT labels). Scene `render.filepath = //forney_render.png` (to clear), engine EEVEE (to set to Cycles).
- Baseline renders: `baseline_next30/` (13 views, contact sheet, fresh-open check).
- Rendering note: always pass ABSOLUTE output paths to `sp_render.py` (relative paths resolve against the drive root `C:\audit\...`).

## Research so far (cache)

- GIS rings 12 (current, 85 pts) and 485 (1938-39 L, 8 pts) in campus XY: `cache/.../research/gis_rings_xy.json`.
- Esri z19/z20 tiles + overlays; Indiana 2017 LiDAR tiles 29951885 and 30001885 clipped to `cache/.../lidar/frny_points.npz`.
- Photos: F01 (Purdue events calendar, S corner oblique), F02 (Commons, Okla201919, CC BY-SA 4.0), P01 (Purdue ChE history page, 1939 construction photo).

## Next steps

1. Finish research: LiDAR roof profiles, facade bay counts, more photos (addition, atrium, auditorium), dossier in `research/second_pass/buildings/<id>/`.
2. Build r01 with `modular/buildings/second_pass/build_<id>_second_pass.py`.

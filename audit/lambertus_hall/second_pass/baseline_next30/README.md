# Lambertus Hall: second-pass baseline (next30 batch)

- Asset: `modular/buildings/lambertus_hall.blend` (first pass, graded 8.0 in `audit/lambertus_hall/independent_grade/`)
- SHA-256: `2dfe8e5ea016a29f5ee11228d8b0ba62c654be7661dd103452bccf56165fd7b4` (matches `buildings.json` base_asset_sha256)
- Renders: `scripts/second_pass/sp_render.py`, 13 views, Cycles CPU, 1100 px, 24 samples (`render_settings.json`). PNG output converted to JPEG q90 to keep git history light.
- Contact sheet: `contact_baseline.jpg`

## Inspection (`inspect_base.json`, `fresh_open_base.json`, `inspection.json`)

- 102 objects, all MESH; 14 materials; collection `Asset_lambertus_hall`; scene `Building_lambertus_hall`.
- **No `AssetRoot` object** and no parenting (0 parented objects): the root gate would fail as-is.
- World bounds x[-4.457, 24.673] y[-35.996, 35.695] z[0, 16.0] m (matches `local_bounds_m`).
- Footprint object `Lambertus Hall | GIS perimeter shell`, 78 vertices, digest `3a59ac3a...689b`.
- `bpy.data.libraries` reads empty after a factory-startup load, but a raw scan of the decompressed file finds a **library block** pointing at
  `//..\..\..\..\..\..\..\Program Files\Blender Foundation\Blender 5.2\5.2\datafiles\assets\brushes\essentials_brushes-gp_draw.blend`
  (Blender's bundled grease-pencil brush asset, machine-specific path). The second-pass builder starts from factory settings, so the link is not carried over; each revision is re-scanned for the string.

## What the first pass has

- Exterior: GIS extrusion to 16 m, generic repeated curtain-wall glazing with mullions and brick-red piers on every edge, terracotta fins on east/south edges, 4 entry portals with canopies, parapet, mechanical box.
- Interior: five levels (slabs at 0.25 / 3.35 / 6.45 / 9.55 / 12.65 m), high-bay lab floor and partitions, 4 machine cells, crane beams with a yellow bridge crane, catwalks with green rails, commons tables, a wood wall, stair flights, glass dividers, fifth-floor bench and seats.
- Main visible problems: every face is the same glass grid; the real building is a warm brick bar with grouped tall glazing, strip windows, a pale metal entry box and a louvre screen; the roof and north/east faces are generic.

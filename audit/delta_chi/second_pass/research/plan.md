# Second-Pass Build Plan — Rank 118: Delta Chi (`delta_chi`)

Dossier: `research/second_pass/buildings/delta_chi/README.md`. Sources: `audit/delta_chi/second_pass/sources/` (source_index.json).

## 1. Modular architecture (every script ≤ ~450 lines)
- `scripts/dc_core.py` — mesh helpers (box, prism, polygon extrude, wall-with-openings), material helper, collection linking, constants (footprint, levels, roof heights).
- `scripts/dc_mats.py` — procedural + packed-image materials (brick, mortar, white trim, vinyl siding, shingles, limestone, concrete, glass, carpet, LVP, tile, wood).
- `scripts/dc_textures.py` — generates PNG textures into `textures/` (brick, shingle, siding, ΔΧ/501/monument/DCHI signs, Purdue pennants, artwork) — packed into the .blend.
- `scripts/dc_exterior.py` — exact 8-vertex footprint shell with per-face opening schedules, south-facade 0.6 m recess, raised first floor, water table, cornices, gable roofs (ridge 11.10, eave 7.05), north-wing shed-dormer bands with gabled fronts, 6+2 gabled dormers, 3 chimneys, east pavilion (piers, arch, pediment ΔΧ, balcony, 501 fascia, storefront, stoop, rails, sconces, ramp), box bays, south entry, north stair bump-out with canopy, west doors/awning.
- `scripts/dc_interior.py` — floor slabs (basement, 1, 2, attic), partitions with door openings, ceilings, stairs, room lights.
- `scripts/dc_furniture.py` — furniture kit (loft beds, desks, chairs, wardrobes, sofas, wingbacks, piano, fireplace, pool table, recliners, kitchen line, steam table, carrels, conference table, washers/dryers, trough sinks, stalls).
- `scripts/dc_site.py` — ground, lawns, walks, retaining walls/planters, beds/shrubs, trees, flagpole, monument sign, DCHI A-frame, parking context strip.
- `modular/buildings/build_delta_chi_second_pass.py` — entrypoint; builds into scene `Scene`, collection `Asset_delta_chi`, root `DCI_AssetRoot` at (0,0,0); 0 cameras; saves `modular/buildings/delta_chi.blend` with images packed.
- `scripts/render_delta_chi_review.py` — opens the saved .blend, adds temporary cameras/sun/world (not saved), renders 1440×900 Cycles low samples + denoise.
- `scripts/fresh_open_check.py` — fresh Blender process: sha256, scene/collection/root, 0 cameras, 0 libs, all images packed, no absolute paths, bounds vs footprint, LiDAR heights, glazing ray checks, light visibility → `rNN/fresh_open_check.json`.

## 2. Review render set (rNN/)
01 hero SE (gsv_04c match) · 02 hero NE (gsv_03c match) · 03 east elevation (gsv_02c) · 04 pavilion entry closeup (gsv_z01) · 05 pediment ΔΧ closeup (z16) · 06 south facade oblique (photo 061 match) · 07 south elevation · 08 north end (z15/z21) · 09 west elevation · 10 aerial (esri_z20 match) · 11 SW oblique roof.
Interiors: 12 formal living room (photo 132–138) · 13 dining/serving line (30) · 14 kitchen (06) · 15 study (12) · 16 conference (48) · 17 double room (00) · 18 attic room (121) · 19 attic lounge (34) · 20 gang bath (38) · 21 game room (36) · 22 lounge (52) · 23 laundry (43) · 24 entry hall/stair.
Plans: 25 cutaway plan 1st floor · 26 cutaway plan 2nd floor · 27 cutaway iso.

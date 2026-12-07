# Hicks Library (hicks_library): second-pass change log (Rossen batch, exterior-only mode)

Mode: exterior-only (AGENT_BRIEF.md 1.6). Interior objects are kept; changes to them are listed below.

## r01 (2026-12-07)

- **Base:** `modular/buildings/hicks_library.blend` at branch base, SHA-256 `3fc4a157b3ee6ce863edcb74155c1463706f75e7b7fb9170e2849b25cde48cf0` (cache copy `cache/hicks_library/assets/base_3fc4a157b3ee.blend`).
- **Result:** SHA-256 `c8fefc15785e5308c9db92a72a73533572d97f37cb05df5b62541c0220d2faa8` (cache copy `cache/hicks_library/assets/r01_c8fefc15785e.blend`).
- **Builder:** `modular/buildings/build_hicks_library_second_pass.py` with helper modules `build_hicks_library_sp_geo.py` and `build_hicks_library_sp_mats.py`. Frozen copies `build_hicks_library_second_pass_r01.py`, `build_hicks_library_sp_geo_r01.py`, `build_hicks_library_sp_mats_r01.py` (the frozen main builder imports the frozen modules). Run: `run_blender.py --building hicks_library -- <base copy> --python <builder> -- <out.blend> <build_log.json>`; r01 was built and rendered in one Blender session by `tools/pipeline.py` with `tools/jobs/job_r01.json` (see `r01/render_meta.json`).

### Removed (first-pass exterior, contradicted by the 2023 orthophoto, 2018 LiDAR and PHYS23)
- 28 objects (list in `r01/build_log.json`): first-pass masonry shell (2.9 m box), limestone parapet/base, entrance framing, canopy and piers, illuminated signage, entrance glazing, five pyramidal skylights (framing, glazing, curbs), gravel roof deck, lawn beds, plaza paving and seat walls, sunken lightwells (glazing and retaining walls), the R2 sloped apron and R2/Review lights and areas.
- 6 collections: `01_AboveGround_Masonry_Shell`, `02_Entrance_Pavilion_Vestibule`, `03_Roof_Deck_and_Pyramids`, `06_Plaza_Lightwells_Site`, `HIKS_R2_Sloped_Masonry_Envelope`, `HIKS_R2_Review`.

### Built (new collections `HIKS_SP_Exterior`, `HIKS_SP_Site`, `HIKS_SP_GlazingSupport`)
- **Box:** 26.21 x 13.90 m (E 13.13, W -13.08, S -7.55, N 6.35 in the ring frame, rotated 0.38 deg with the GIS ring), walls 0.35 m, top of wall 4.75 m, dark coping 4.75-4.80 m (LiDAR roof edges and parapet height). White membrane roof with no skylights (orthophoto).
- **Recesses:** one per side, glazing line 1.6 m behind the face (estimate, D4): N x -8.567..8.503 with two 0.55 m brick piers (D5), S x -3.72..3.376, E y -2.42..4.755, W y -2.405..4.675 (GIS ring notch lines). Brick lintel above a dark bronze fascia band 2.40-2.50 m, light soffit at 2.40 m (D3/D4), dark bronze storefronts with 1.5 m bays, a central door pair with transom in each recess (D10), brick return walls.
- **East small opening:** y -5.95..-3.60, z 1.88-2.64, deep-set dark glazing without mullion (D6).
- **Corner berms:** four hipped brick berms filling the GIS ring corners up to 1.75 m on the box (LiDAR 1.47-1.69 m, slopes ~30-35 deg): running-bond brick-on-edge pavers with their length down the fall line, hip bands of pavers laid perpendicular to the hip, toe band and brick curb (0.08 m), 0.3 m brick cheek walls at the notches, 0.2 m light stone caps at the hip toes with a 0.10 m top rising to 0.13 m along the hip (PHYS23 4x zoom, D13). Paver colour is light salmon, set so the berm/wall brightness ratio approaches PHYS23 (mean sRGB in the matched view: photo berm (221,195,183)/(207,151,120), render (206,168,147)/(170,139,123)).
- **Site:** olive lawn (PHYS23 colour: photo (78,84,12), render (78,87,25)) and concrete paving per the 2023 orthophoto (walks into all four notches, north plaza strip, E walk y -2.4..4.9, W walk y -2.35..-0.6, S walk; D12, D14, D16), soil plinth (x +-20.2, y -14.7..14.85, z -10.05..0) that encloses the existing underground floor.
- **Glazing support (exterior-only rule 1.6):** pavilion floor at 0.03 m, ceiling at 3.0 m with 20 emissive panels, core volume x -7.98..8.03, y -2.45..1.25, so the recess glazing does not look into a void.

### Other changes
- Cameras `Cam_HIKS_01`-`07` moved by -(88.32, -317.9, 0) into the local frame; `Cam_HIKS_08_PHYS23_NE_Match` added (pose fitted to PHYS23 by `tools/cam_fit.py`, research/cam_fit_phys23_v2.json).
- Interior clamps (so nothing pokes through the new pavilion floor/plinth top): 12 `LuminaireSuspension` objects and `Concrete_Columns` clamped to z <= -0.30 m. `FloorSlab` parented to the asset root. Render output path reset; scene camera `Cam_HIKS_02`.
- Header prepended to the `EVIDENCE_AND_INTERIOR_NOTES.txt` text block marking the first-pass exterior notes as superseded. Orphan data purged.

### Evidence used
PHYS23_NE (matched view, 4x/5x zooms), ESRI_Z20_Z21 orthophoto (1 m grid zooms), LIDAR18 (heights, roof edges, berm slopes), GIS_FID197 (ring), MASTERPLAN23 (context only). See `reference_index.json` and `research/second_pass/buildings/hicks_library/`.

### Remaining uncertainties
Recess depth and head height (D3, D4), pier count/positions (D5), the east small opening (D6), door positions in the N/S recesses (D10), the east-walk paving difference between PHYS23 and the orthophoto (D12), lawn shapes (D16), and the 2026 berm metal coverings (D9). The S and W faces have no photo coverage; they follow the same family as the photographed N and E faces, the ring and LiDAR.

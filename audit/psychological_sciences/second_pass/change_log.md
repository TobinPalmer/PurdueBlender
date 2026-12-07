# psychological_sciences (PSYC): second-pass change log

Exterior-only mode (batch brief 1.6). Every revision is built by `modular/buildings/build_psychological_sciences_second_pass.py` (per-revision copies `..._rNN.py`) through `audit/psychological_sciences/second_pass/tools/rev_pipeline.py`, which also does the fresh-open check, the official 13-view set and the matched views in one Blender session.

## r01 (2026-12-07)

- **Asset SHA-256:** `3e2648a40998623975a577ac57243449a93e7eb2928f2a05831184567c3c3c28` (289,360 bytes). Exact copy: `cache/psychological_sciences/assets/r01_3e2648a40998.blend`.
- **Base asset:** first pass, SHA-256 `d7ea1a71cb285196c42962bea253f90332fd42746cf13ab22402852267030909` (recoverable from git history; cache copy `r00_baseline_d7ea1a71cb28.blend`). The builder refuses any other base.
- **Builder:** `modular/buildings/build_psychological_sciences_second_pass_r01.py` (identical to the main builder at this revision). Report: `r01/builder_report.json`.
- **Fresh-open check** (`r01/fresh_open_check.json`): collection `Asset_psychological_sciences` in scene `Building_psychological_sciences`; `AssetRoot` present at identity (new; the first pass had none) and parent of every object; 150 objects (109 meshes, 40 text objects, 1 empty); no linked libraries; no external images; no mesh without a material. World bounds x [-38.918, 38.908], y [-24.465, 24.547], z [0, 20.31]. The GIS ring spans x [-38.86, 38.86], y [-24.35, 24.34]; the extra 0.05-0.2 m is bands, sills, copings and the corner pier. The first pass reached y = -26.95 (2.6 m south of the ring); that overshoot is gone.
- **Portability:** `scene.render.filepath` held `C:\Users\Tobin\Documents\Blender\PurdueMap\audit\new_psyc\interior_cutaway.png` (a render output path, not an image datablock). It is reset to `//` in every scene. No image datablocks were removed or packed.

### Exterior changes (all evidence ids in `reference_index.json`)

1. **Massing rebuilt to the LiDAR zones on the unchanged GIS ring:** 3-storey main block + stem (deck 12.6 m, parapet to 13.2 m), set-back brick 4th floor (deck 17.0 m), brick penthouse (20.0 m), brick NE strip (16.0 m), 1-storey west wing (4.4 m) and SW bump (4.8 m), two stem vestibules (3.3 m). The first pass was a uniform 5-storey, 15 m block.
2. **North face** (w004, w001, k7_005, k7_006): red-brown brick F1 with 12 tall slot windows; buff precast F2-F3 with a solid spandrel and two continuous window rows (15 wide + 14 narrow panes per row, light mullions); precast band at the F2 line; two bronze wall lanterns; main entrance at x = -8.0 (OSM) with a stone surround; full-height brick NE corner pier and NE corner east face with recessed horizontal bands; NE door (OSM).
3. **NE strip:** brick, 2 small stair windows on the north face (k7_005), 5 slots.
4. **East and south faces of the main block, stem east:** north-face vocabulary (estimate, D5): 7 + 13 + 4 slots; window rows of 7+6, 14+13 and 5/1/3 panes per row.
5. **West elevations** (s7_001): main block and stem west faces brick and windowless above the west wing (stem west keeps 3 F1 slots; low confidence, D6).
6. **West wing + SW bump:** brick with 21 + 4 slots and a light precast fascia band (s7_001).
7. **Vestibules:** dark bronze storefronts on the OSM entrance faces (PSYC-V1 colour).
8. **Roof:** flat membrane roofs with precast or brick copings per zone; approximate rooftop units at LiDAR high points (estimates).
9. **Materials:** procedural modular brick (linear 0.22, 0.075, 0.05, buff-grey mortar), stack-bond buff precast panels (0.50, 0.37, 0.26), light mullions (0.62, 0.60, 0.55), dark bronze storefronts and lanterns, opaque dark glazing.

### Interior objects (kept; exterior-defect fixes only, brief 1.6)

- Kept: 31 first-pass interior meshes and 40 room-label text objects (`builder_report.json` `kept_interior_objects`). Nothing interior was added or improved.
- The five first-pass floor slabs (z 0.28 / 3.24 / 6.20 / 9.16 / 12.12) were re-cut to the new massing (each slab only inside the volumes that reach its height), so no slab sticks out of the 1-storey wing or the vestibules.
- Mesh parts lying outside the new massing were removed per mesh (counts in `builder_report.json`); `PSYC_Research_Chair_S4` lost all its parts and is hidden; 6 room labels of floors that no longer exist at that place are hidden (`fonts_hidden`).
- The glazing material is opaque, so no slab, wall or furniture shows through any window.

### Remaining uncertainties

- East, south, stem-east and NE-strip side faces have no registered photograph (vocabulary carried over from the north face).
- Slot size and spacing, window-row sills and heads, the F2 line, door sizes and rooftop units are scaled from 1995-2003 photos (400 px at best, about +-15 %).
- The east-stair fire chimney (OEP) is not modelled (no evidence of its form or position).
- The stem's south face is the party wall to Peirce Hall (a separate asset) and is modelled plain.
- Colours are photo medians from old, low-resolution images.

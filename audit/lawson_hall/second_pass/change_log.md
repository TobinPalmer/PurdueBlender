# lawson_hall second pass: change log

## r01 (2026-12-07, built 14:57Z)

- **Asset:** `modular/buildings/lawson_hall.blend`
  - SHA-256 `d403c2ca0d69d88a21b8f9228255b28947a4f2c899e916310119d6557a25e23e`, 973,142 bytes (compressed)
  - 584 objects (582 meshes)
  - exact copy `cache/lawson_hall/assets/r01_d403c2ca0d69.blend`
- **Base:** the first-pass asset, SHA `7a190341cef8c612672c6460850abddfd0f4b1b45165ef9dcbd4e41b1e5cc0eb` (graded 8.1; recoverable from git history at 885ff52).
- **Builder:** `modular/buildings/build_lawson_hall_second_pass.py`, plus `modular/buildings/second_pass/build_lawson_hall_lib.py`, `_p1_walls.py`, `_p2_se.py` and `_p3_misc.py`.
  - Frozen copies: `build_lawson_hall_second_pass_r01.py` and the `*_r01.py` parts.
  - It is deterministic, opens the base copy and saves compressed.
- **Fresh open** (`r01/fresh_open_r01.json`, reopened from disk):
  - scene, collection and root present; root at identity;
  - no linked libraries, no external images, no mesh without a material;
  - world bounds X [-19.6, 19.0], Y [-45.087, 44.3], Z [-0.345, 19.25].
- **Footprint:** the wall ring is the GIS FID 59 ring (53 points) used by the first pass. Outer wall faces sit on the ring, so there is no footprint regression.
  - Bounds grew in X/Y only for the site apron and the SE steps.
  - The first-pass site lawn (±27.5 × ±54) was removed, so the overall bounds are smaller than the base.

### Removed (first-pass exterior shell, 60 objects; full list in `r01/build_report.json` "deleted")

- Foundation base, exterior brick, limestone bands, window glazing and frames.
- Rotunda curtain glass, spandrels, mullions and coping.
- Mechanical penthouse and rooftop units; entrance canopies and plazas; the site lawn; the first-floor surface.
- The R7 north vestibule set (glass panels, mullions, doors, pulls, sign text, approach treads, rails, footprint closure).
- Every one of these is rebuilt by the second-pass builder; see "Added".

### Kept interior (exterior-only mode, brief 1.6): every first-pass interior object

- **Whole-group z shifts** so that floor slabs sit at the photographed floor lines (L1 0.90, L2 5.10, L3 10.00) and no slab crosses a window row (counts by shift in `build_report.json` "shifts"):

  | Shift (m) | Objects | Groups |
  |---:|---:|---|
  | +0.5 | 522 | default group |
  | +0.9 | 18 | first-floor lights / R5 Kurz and Echo display group |
  | +0.1 | 14 | R3 group |
  | +1.1 | 2 | R8 L2 slab and partitions |
  | +2.8 | 2 | R8 L3 slab and partitions |

- **Facade-clearance audit** (`build_report.json` "audit", summary `{moved 78, hidden 4, log_only 6, near_wall_kept 2, opening_overlap 13}`):
  - Objects whose footprint came within 0.42 m of the outer ring were moved inward by the smallest axis offset that clears 0.45 m. A 2D offset is used for larger corner objects (`LWSN_R3_Stair_Landing_Lower_1`).
  - The largest move is `LWSN_Table_Leg.004`, +1.6 m in x.
  - **Hidden** (not deleted; `hide_render`/`hide_viewport`) because they sat outside the building ring at the NW corner: `LWSN_Table_Leg`, `LWSN_Table_Leg.001`, `LWSN_Table_Leg.003`, `LWSN_Chair_Base.063`.
  - **Logged only:** the full-floor slabs and partition meshes, and two partitions. These are larger than 12 m and sit inside the ring.
- **Portability:** `scene.render.filepath` was reset from `c:\Users\Tobin\Documents\Blender\PurdueMap\modular\buildings\renders\lwsn_topdown_footprint.png` to `//`. It was a render path string, not an image datablock.
- **Left as found:** the area light `LWSN_Lobby_Glow` (450 W) sits at (-272, 34, 9.4), far west of the building, as in the base file. It has no visible effect in the review views.

### Added (exterior, from `research/second_pass/buildings/lawson_hall/facade_schedule.md`)

- **Walls:**
  - GIS-ring walls 0.40 m thick; red-brown modular brick with a procedural running bond;
  - light cast-stone water table, a belt course at 3.9–4.7 m with drip, and copings.
- **Punched windows:** per face and floor, as in the facade schedule.
  - Aluminium frames, stone sills, dark glass.
  - Blinds and curtains vary deterministically.
- **SE pavilion (ashlar):**
  - Storefront: white aluminium, two double doors with wide stiles, a door-head rail, vertical pulls and a dark glass transom band (Purdue Science 2024 photo).
  - 2nd floor: an 8-light band window under a segmental arch.
  - Side windows with lanterns, a cornice, and the Tolopka Terrace slab and guard.
- **Curved entrance canopy:** pale fascia with "LAWSON COMPUTER SCIENCE BUILDING" lettering, 7.45 m wide, metal; soffit downlights.
- **Entrance steps:** 6 risers, cheek walls and pipe rails.
- **Stone tower:** stacked ashlar, a 6-light window with transom, a cornice and lanterns.
- **South L3 bow bay:** 8 panels × 3 rows, with stone ledge and coping.
- **East Commons curtain wall:**
  - 13 resampled panels over GIS points 12–40;
  - glass rows 0.95–15.35 m with spandrels at 4.80–5.25 and 9.75–10.20 m;
  - mullions, transoms, stone curb and brick parapet.
- **Roof:**
  - membrane deck at 15.08 m behind parapets at 15.85–16.1 m (LiDAR p50 14.83 m);
  - raised precast block 15.08–18.2 m with coping to 18.62 m (LiDAR p95 18.58 m);
  - overrun; lightning rods.
- **Entrances:** west porch, SW vestibule, north vestibule, north landing, and the south ramp with rail; wall sconces.
- **Site:** concrete apron at grade 0.0 and a red-brown paver fan with grey bands on a 3 m grid at the SE entrance.
- **Materials:** all procedural (brick, ashlar, precast, cast stone, metal, glass); no image textures.

### Evidence used

- See `reference_index.json`: Purdue News 2006 exterior, Flickr tim1522 (2018), Wikimedia Commons W23 Commons (CC BY-SA), and the 2023 Commons photo.
- Also: Purdue Science 2024 entrance photo, CS building-update photos 2005/2006, Purdue floor plans L1–L3, LiDAR IN2018 tile (roof heights), Esri imagery and the GIS footprint.

### Uncertainties

- Window counts on the north and west faces rely on oblique photos and the floor plans; the facade schedule marks them as estimates.
- Mullion patterns of a few ground-floor windows are estimated.
- Rooftop equipment is simplified: the block, the overrun and the rods only.
- World-bounds Z minimum is -0.345 m: some object reaches below grade. Investigate in r02.

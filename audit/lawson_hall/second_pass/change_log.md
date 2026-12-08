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

## r02 (2026-12-07, built about 23:44Z in one build-and-render job)

- **Asset:** built to the cache as `cache/lawson_hall/assets/r02_build.blend`.
  - SHA-256 `2bdcb617ee5e30b64f891cb9ce97a274ea7c5627763ecdbaf42301a7afe2f92a`, 984,696 bytes, 588 objects (586 meshes)
  - exact copy `cache/lawson_hall/assets/r02_2bdcb617ee5e.blend`
  - Not yet copied to `modular/buildings/lawson_hall.blend`: the r01 review is still running and re-checks the r01 SHA at the end.
- **Builder:** the same five files; frozen copies `build_lawson_hall_second_pass_r02.py` and the `*_r02.py` parts.
- **Fresh open** (`r02/fresh_open_r02.json`, reopened from disk):
  - scene, collection and root present; root at identity;
  - no linked libraries, no external images, no mesh without a material;
  - world bounds X [-26, 22], Y [-55, 52], Z [-0.345, 19.25].
- **Renders:** 13 official views plus 11 matched/close-up views in `r02/renders/` (1100 px, 24 samples; matched views at 0.8 scale). Sheets are in `r02/comparisons/`.

### Changed

Evidence labels: **R** = `facade_schedule.md` / `research_report.md` at research commit 0337e88c (answers to RESEARCH REQUEST 1-7); **P** = my own measurement on a reference photo; **E** = estimate.

- **Wall datums (R):**
  - water table 0-1.43 m (0-1.2 m on the east-north face);
  - belt course 4.07-4.88 m (r01: 3.9-4.7 m);
  - punched windows on 0.36 m sill blocks, frame width 1.09 m; L2 frames 6.43-8.07 m, L3 frames 11.11-12.75 m.
- **West face:**
  - 19 L2/L3 bays at Y = 38.6 - 3.13k (R: plans and ortho);
  - 15 L1 windows with a transom at 3.25 m (positions R, transom E);
  - porch doors at Y 5.3-7.5.
  - The stair window on the SW block's ground floor was removed.
- **North face (R, Gap 3):**
  - L1 windows at x -5.45, -2.41, 0.57 and 3.54; the exit door was removed;
  - one 2-column window on L2 (x 2.4) and one on L3 (x 2.6);
  - NE stair glazed slot 1.3 m wide, z 1.0-13.5 m.
- **East-north L1 (R):** 8 storefront bays from z 1.0 to 4.07 m: 7 bays 2.8 m wide with 3 columns, plus a northernmost bay 1.8 m wide with 2 columns.
- **SE brick block:** 3 flush cast-stone bars at z 7.0, 9.9 and 12.8 m (P; R gives about 6.3, 9.4 and 12.5). Lounge window 10.9-13.7 m with 4 columns and a transom at 12.3 m.
- **South face (R):**
  - 6 L2 windows centred at x 3.49, 0.08, -3.33, -6.73, -10.05 and -13.42;
  - two 3×3 storefronts (x -9.53..-6.33 and -4.90..-1.70) from z 1.1 to 4.07 m, inside a cast-stone zone x -10.21..0.03;
  - bow opening 10.45-14.50 m.
- **Copings:** 0.18 m profile. No parapet over the Commons (R: the r01 brick parapet was wrong).
- **Commons curtain wall:**
  - 10 bays, all glass with no spandrel bands (R), on a 0.2 m concrete curb, with a silver cap at 15.45-15.63 m;
  - transom heights 0.2, 1.95, 4.45, 6.75, 8.7, 11.1, 13.1 and 15.45 m (P). These differ from the research rows (2.40/4.70/7.50/10.10/12.75): see Uncertainties.
- **Rooftop (R):**
  - precast penthouse 15.08-18.25 m with a coping cap to 18.62 m, a dark membrane top, and the L-leg widened to x -15.2;
  - 2 dark louvers on its south wall and 2 cylindrical flues to 19.0 m (positions E);
  - overrun x -7.5..-1.5, Y 27.5..32.0, top 18.0 m.
- **Entrances (R):**
  - west porch roof slab;
  - SW vestibule at Y -33.6..-26.2 with a cast-stone fascia to 4.46 m;
  - north vestibule fascia to 4.51 m;
  - the north brick landing replaced by a flush areaway grate (z 0-0.08);
  - second rail on the south ramp; 3 sconces.
- **SE entrance** (builder part 2 rewritten):
  - **Storefront:**
    - flanking recessed windows with a knee rail;
    - a central glazed box projecting 0.5 m (R about 0.65; reduced to keep a 0.7 m landing, E);
    - 2 pairs of silver-framed doors with push bars, sidelights, and a 4-light transom at 3.05-4.15 m.
  - **Pavilion (R):** walls to 10.1 m; band window 6.35-7.85 m; recessed segmental-arch panel to 8.8 m; cornice 10.1-10.75 m; 2-rail silver terrace guard to 11.15 m.
  - **Canopy (R):** fascia 4.60-5.87 m with 6 downlights.
  - **Steps:**
    - 7 risers;
    - trapezoidal planted stone planters, flat at 1.05 m then sloping to 0.55 m (my reading of R's "z 0.55-1.05", E);
    - 4 full-flight pipe rails plus a short centre U-rail.
    - This fixes an r01 bug where the top rail ran back over the landing.
  - **South L3 bow:** ledge 9.95-10.45 m, spandrel to 11.28 m, glass 11.28-14.50 m, top slab 14.50-14.70 m.
- **Site (R, section 3):** concrete apron; north plaza; west drive (x < -17.6); south lawn; Third Street walk; east grass parkway; SE paver fan with concrete bands.
- **Materials:**
  - **Brick:** two-tone (0.30, 0.155, 0.092)/(0.20, 0.104, 0.060), with the same hue ratios as the R median (0.22, 0.115, 0.068); mortar (0.52, 0.49, 0.42).
  - **Stone:** cast stone (0.56, 0.51, 0.41) as in R. Ashlar (0.63, 0.575, 0.46) and precast (0.66, 0.64, 0.57) are lighter than R (E).
  - **Metal and glass:** clear-anodized frames (0.56, 0.58, 0.58) as in R; darker window and curtain-wall glass.
  - **Roof and louvers:** roof membrane (0.03, 0.031, 0.034); louvers (0.16, 0.17, 0.18).
- **Below-grade check:**
  - The builder's check (evaluated bounds of MESH/CURVE/FONT) found nothing below 0, but the fresh open still reports z -0.345.
  - The probe `tools/lwsn_probe_lowz.py` (express lane, on the r02 file; output `cache/lawson_hall/scratch/probe_lowz_r02.json`) found the cause: the four audit-hidden interior items outside the ring. `LWSN_Table_Leg`, `.001` and `.003` reach -0.345; `LWSN_Chair_Base.063` reaches -0.025.
  - The build-session check misses them because viewport-hidden objects are not evaluated there.
  - Effect in r02: sp_render puts its ground plane at -0.345, so the site apron shows a dark 0.345 m edge (`c_north`, `c_northwest`, `c_southwest`).
  - Fix planned for r03.

### Uncertainties

- Commons transom heights: my photo measurement differs from the research rows. Re-check on matched views.
- Louver and flue positions on the penthouse, and the storefront box projection, are estimates.
- West and north faces: no street-level photos exist in public sources (research Gaps 1 and 3). Counts come from the plans, the ortho and the corner photos.

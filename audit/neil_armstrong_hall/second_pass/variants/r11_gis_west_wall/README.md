# Neil Armstrong Hall: r11 GIS-aligned west-wall variant (comparison only)

**Status:** comparison artifact only. Nobody has reviewed it, and it is **not** the shipped asset.
The shipped asset (`modular/buildings/neil_armstrong_hall.blend`, r11, SHA-256
`3a6e87d65e17930275d440a61fa9d1482efd01fd4bb5ddb350dfb8717f9033fc`) keeps the user's own
45-degree west wall from r3-r8. Those user decisions are authoritative. This variant only shows how far the
modeled footprint sits from Purdue GIS FID 399, and what a GIS-aligned west wall would look like.
Whether to promote it is a **coordinator/user decision**. It is a human-review item.

- Variant blend: `neil_armstrong_hall_r11_gis.blend`, SHA-256
  `d36430c6a06be260d621203095a6eb7ff50936f327d1ce1b15a0e2a8660317b1` (1,304,978 B), saved by Blender 5.2.3
- Builder release tag: `r11_gis a` (built on an r09 copy, the same way as main r11 release `r11 b`). Log: `ARMS_SP_DONE 1724`
- Fresh-open check: `fresh_open_r11_gis.json` (bounds x -87.25..89.70, y -37.16..21.71, z -0.10..22.78)

## Parameter differences vs main r11 (see `variant.patch` / `make_variant.py`)
| param | variant value |
|---|---|
| W_W0 (west tip) | (-80.97, -8.04) = GIS west extreme |
| W_S | (-57.14, -37.06) |
| W_N | (-59.28, 10.62) |
| EC (NW entry corner) | (-59.75, 10.22), EC_SHIFT ≈ (6.49, 0.08) |
| SW_SAG / SW_CURVE | 0 / [W_W, W_S] (the SW face is straight, which avoids the divide-by-zero in `inset()`) |
| NORTH_GLASS | adjusted so the north glazing harness clears the moved corner |
| STATUE_OFFSET | += EC_SHIFT |
| RELEASE | `r11_gis a` |

## Footprint metrics (ray-cast raster, 0.25 m grid, vs GIS FID 399, area 5086.9 m²)
| | IoU | centroid offset | x_min world (GIS -189.97) | west overshoot | area outside GIS | model area |
|---|---|---|---|---|---|---|
| main r11 | 0.774 | 9.19 m | -201.75 | 11.78 m | 1048.8 m² | 5797.6 m² |
| r11_gis variant | **0.850** | **2.44 m** | -190.75 | 0.78 m | 505.2 m² | 5261.0 m² |

The method is in `footprint_metrics.json` and `footprint_raycast.py`. The placement audit's own earlier method gave
the main model IoU 0.722 with an 8.86 m offset (same trend). Overlay: `footprint_overlay.jpg`. Masks: `footprint_r11_*.png`.

## Caveats (must be fixed before promotion)
1. **Roof prow vs ortho:** the red roof's NW point moves east with the entry corner. The real roof prow in the
   orthophoto overhangs farther NW (about local (-79, 26)), so the variant's roof prow may fit the
   ortho *worse* than main, even though the wall footprint fits better.
2. **Interior poke-through:** some interior items (lit desks, partitions) poke out through the moved NW face
   (visible in `comparisons/cmp_match_2016_01_NW.jpg`). The interior module was not re-fitted.
3. **Window check:** 5 slab/ceiling crossings (wing_W2 etc. near (-65.8, 4.1), (-76.8, -5.5), arms1010_ceiling).
4. The entry corner cannot move more than 28.63 m along the NW face, because of the wing/bar gap.

## Files
- `renders/` (variant) and `renders_main/` (main r11): 6 matched views each, with the same cameras (`cams_variant.json`)
- `comparisons/cmp_*.jpg`: side-by-side sheets (main | variant)
- `footprint_metrics.json`, `footprint_overlay.jpg`, `footprint_r11_main.png`, `footprint_r11_gis.png`, `gis_fid399_local.json`
- Tooling: `make_variant.py`, `variant.patch`, `build_neil_armstrong_hall_second_pass_r11_gis.py`,
  `variant_pass.py`, `footprint_raycast.py`, `footprint_compare.py`, `make_sheets.py`

## Regenerate
1. `python make_variant.py`: writes the variant builder from the r11 builder.
2. `run_blender.py --building neil_armstrong_hall` on an r09 asset copy, with the variant builder, then `footprint_raycast.py`.
3. `variant_pass.py` (fresh-open, footprint, renders; never saves) on the variant blend and on main r11.
4. `python footprint_compare.py`, then `python make_sheets.py`.

## How to promote (only after the coordinator/user decides)
1. Apply `variant.patch` to `build_neil_armstrong_hall_second_pass.py`, or copy the generated builder and restore the
   normal `load_interior` path / INTERIOR_MODULE.
2. Fix caveats 1-3 (extend the roof prow to match the ortho, re-fit the interior west rooms, clear the window-check crossings).
3. Freeze a new release (mk_release), rebuild on an r09 copy, run the full final_pass renders, replace the asset, and send it for independent review.

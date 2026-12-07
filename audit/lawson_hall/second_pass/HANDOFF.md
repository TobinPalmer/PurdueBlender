# lawson_hall second pass: HANDOFF

- **Agent:** Rossen second-pass agent, conversation `fb59ef2e-8bc2-491e-aef0-28f4f892c1a6`; coordinator `caedf53d-cd98-484b-9f9e-864ecb70a98c`.
- **Brief:** `audit/second_pass_rossen_next30/AGENT_BRIEF.md` (exterior-only mode, section 1.6). Rank 26.
- **Asset:** `modular/buildings/lawson_hall.blend`, collection `Asset_lawson_hall`, scene `Building_lawson_hall`,
  root object **`AssetRoot_lawson_hall`** (EMPTY, identity). Base/first-pass SHA `7a190341cef8c612672c6460850abddfd0f4b1b45165ef9dcbd4e41b1e5cc0eb` (553,854 bytes), cached as `cache/lawson_hall/assets/base_7a190341cef8.blend`.

## State (2026-12-07 06:57Z)

- Phase: research (baseline). Nothing committed yet. The shell was gated by the harness permission prompt; see `pending_shell.md` for the exact command queue.
- Baseline fresh-open: SHA ok, 619 objects (616 meshes), no libraries, no external images, no material-less objects, bounds X[-27.5,27.5] Y[-54,54] Z[-0.01,19.0] (includes the site lawn plane). Must be re-run with root `AssetRoot_lawson_hall`.
- Deep inspect (cache `deep_inspect_baseline.json`): only ~130 objects are parented to the root; ~491 are unparented inside the collection. `scene.render.filepath` holds `c:\Users\Tobin\...\lwsn_topdown_footprint.png` (the portability string; reset it to `//`). The scene also has `LWSN_Previous_Interior_Reference` (outside Asset), 4 cameras, 3 lights and a text block.
- Provisional interior level: **partial** (see status.json).

## Key evidence notes

- South face (2023 Commons photo): 3 storeys of red-brown brick on a light precast base; ground floor wide 3-light windows plus transoms; stone belt course above the ground floor; 2nd-floor single punched windows with stone sills; projecting curved glazed bow bay on the 3rd floor (8 panels x 3 rows); light coping.
- Centre-south pale stone "tower" with cornice; 7-light window band under a segmental arch on the 2nd floor; Tolopka Terrace (label "Tolonga" on the L3 plan) on the 3rd floor with stone parapet and a back wall with a window strip and terrace door.
- SE entrance: curved pale fascia lettered "LAWSON COMPUTER SCIENCE BUILDING", aluminium storefront, two pairs of doors, broad steps, pipe rails, ramp; taller SE brick block.
- East face: tall 3-storey curved dark glass curtain wall (Commons) plus the long brick office wing to the north with punched windows on 3 floors.
- Roof: LiDAR p50 14.83 m, p95 18.58 m (main roof ~14.8 m, raised strip/penthouse ~18.5 m). Footprint GIS FID 59 matched to 0.00002 m; do not regress it.
- Corner of Third Street and University Street (Purdue sources).

## Next steps

1. Run the `pending_shell.md` queue (sync, reopen check, baseline render, commit).
2. Research downloads and per-face opening schedules; update the dossier files; commit.
3. Build r01 (builder `modular/buildings/second_pass/build_lawson_hall_second_pass.py` plus `_r01.py`), keeping every interior object; reopen, cache copy, renders, comparisons, change log, commit.
4. Primary review r01 (fresh `self` reviewer, exterior-only mode).

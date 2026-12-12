# Lambertus Hall r07 checkpoint

Baseline: r06, SHA-256 `3670518ac2beec4b62dda4c8a6470a1eeb6434546e175333677ebc90a606fe30`, reviewed in `audit/lambertus_hall/second_pass/review_r06/review.md`. Last origin/master asset commit found: `865ff2441f2fdadf32d78273ebffc71fd90b1a87` (r06). Scratch input was the frozen r06 builder and matching hashed standalone asset; r07 rebuilds using the same GIS JSON and local frame. No campus master or placement used.

Revision SHA-256 `8ca98ad1bf8d2ee2c8aa38497a43d2869b921c6b20f61d00485a099fbe47e1c6`.

## Evidence and changes

- [Purdue ECN cam68, 2023-06-20 13:40](https://engineering.purdue.edu/ECN/WebCam/cam68/2023_06_20_13_40.jpg), north/elevated oblique: silver portal roof, light returns, dark door hood. Changed projection roof material from dark membrane to silver and modestly narrowed added surround trim. Roof and returns still need close independent comparison; original underlying projection wall geometry is retained, so the trim change does not fully reshape the returns. Snapshot: `sources/lmbs_cam68.jpg`.
- [Purdue ECN cam67, 2023-06-20 13:40](https://engineering.purdue.edu/ECN/WebCam/cam67/2023_06_20_13_40.jpg), west/elevated oblique: dark reflective western glazing. Raised reflection contribution and reflection brightness on the shared exterior glass material; this affects other uses of that material too and should be checked from other sides. Snapshot: `sources/lmbs_cam67.jpg`.
- Ennead interior photograph `ennead_int0028.jpg` and Purdue dedication high-bay photo `purdue_dedication_highbay_0067.jpg`, referenced in r06 review: exposed deck and longitudinal services. Added repetitive secondary deck ribs and cross members. Spacing and sections are visual estimates, not measurements; the services and existing fixtures remain approximate. Prior image comparison `sources/prior_interior_source_comparison.jpg` includes the published photographs.
- East facade retained unchanged: existing plan-based pattern and unobstructed model view are not a substitute for a comprehensive current outdoor photograph. Additional photographic coverage needed. Alcove and teaching lab remain as r06 and need further photograph-supported work.

## Reopen and views

`views/fresh_open.json` records a fresh Blender 5.3 open, original collection `Asset_lambertus_hall`, identity root, matching r06 bounds, no linked libraries or unpacked external images. `views/review_render_meta.json` gives exact camera, render and lighting settings. The north, east and west views use the same settings as [r06](../review_r06/review.md); high bay uses the prior interior camera. Render lighting is a controlled approximation and does not reproduce adjacent real-world reflection sources. No independent r07 review or score has been performed.

The [r07 builder](../../../../modular/buildings/build_lambertus_hall_second_pass_r07.py) runs from a project working copy and accepts `-- --out <asset.blend>` for a separate output. Reopen the saved r07 asset for the review render scripts in `views/`.

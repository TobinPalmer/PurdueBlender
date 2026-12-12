# Mechanical Engineering r08 checkpoint

Baseline: frozen r07 SHA-256 `8199925d3460870e50ce2b1517477050aebc071cb3d72d5159797ff98e62681a`. On 2026-12-11 remote master `3fc58f3a3337dd27cb1c57183d615136b79145bf` contains asset blob `19bfeba0c77874843cac0947be358f6e25a29fe0`, identical to the frozen baseline blob.

The saved r08 library has SHA-256 `6373312ecb0852bad399a8e8e3dd73fd26928e238e5ca7ffc297a62463972070`. Run [build_r08.py](build_r08.py) in Blender 5.3 with the frozen r07 asset and a separate output path after `--`. [Reopen report](reopen_check.json)

- M24 (`audit/mechanical_engineering/second_pass/additional_sources_2026-11-03/schooldesigns_01.jpg`; source index and [targeted visual verification](../review_r07/targeted-verification/targeted_findings.md)) shows textured, less red return masonry. Modestly shift the existing procedural Gatewood brick colors toward brown. Lighting and photograph age do not allow calibrated color claims; texture already existed. This change affects the shared Gatewood exterior brick material.
- I14 (`audit/mechanical_engineering/second_pass/sources/scholer/scholer_0727-24_atrium.jpg`) shows pale white ceiling and light well. Brighten the light-well finish and make isolated copies of the two atrium ceiling tile materials with paler tile and grid. The light-well material is assigned to one mesh; the ceiling copies are restricted to the atrium objects. This changes finish, not openings or lighting, and has not yet been visually compared with a fresh matched render.
- I27 (`audit/mechanical_engineering/second_pass/sources/msktd_2025/msktd_v15_portal_stair.jpg`) continues to support an open, daylight stair, but the camera mismatch does not establish exact geometry; leave stair untouched pending matched view and section evidence. I28 corridor identity and I39 Gatewood connector remain unresolved.

Reopened in Blender 5.3.0: `Asset_mechanical_engineering`, 312 objects / 302 meshes, identity root, no linked libraries or unpacked external file images. No independent visual review, acceptance claim, master or alignment work was performed.

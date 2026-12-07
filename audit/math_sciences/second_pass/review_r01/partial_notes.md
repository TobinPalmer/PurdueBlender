# Math Sciences review r01 — partial notes (paused 2026-12-07T15:11Z on modeler request)

Reviewer: Math Sciences Independent Reviewer r01 (primary, exterior-only mode, brief 1.6).
No Blender task was running at pause time (none launched yet). No .blend copied or opened yet.

## Done so far

- SHA-256 of `modular/buildings/math_sciences.blend` at start: `604fd8fde85ff247fceafd373f29cf74bb493bf40f1da2fca6e84abe5e292a77`
  (869,285 bytes, mtime 2026-12-07 05:49) = expected. OK.
- Read: AGENT_BRIEF.md (all), modular/AGENTS.md second-pass sections, research_standard.md, dossier README,
  source_register.json, reference_index.json, evidence_notes.md, opening_schedule.md, coverage_matrix.md,
  discrepancy_checklist.md, viewpoint_log.json, change_log.md, r01 contact sheet.
- Inspected the local references: HIST823 (381x510 B&W photo), HIST824 (618x510 design illustration), STATS
  (196x258 colour). eArchives IIIF info.json confirms 381x510 / 618x510 are the maximum available sizes
  (no higher-resolution copy exists on the public IIIF endpoint).
- Enlarged crops for inspection in the cache folder (`cache/math_sciences/review_r01/z823_full3x.jpg`,
  `z824_tower3x.jpg`, `zstats4x.jpg`).
- Own searches started: Wikimedia Commons full-text search (no relevant file), Commons geosearch 250 m around the
  footprint centroid (40.426204, -86.915863): returned no files; search_web (no new photo pages yet).

## Early observations (to verify with renders; not yet scored)

- HIST823 (SE view): left face = central south face with one centred full-height strip pair (matches model).
  The setback side-zone part of the long face shows TWO columns of single windows before the first strip pair
  (9 rows visible), then 5 pairs, then a single column at the far (north) end. Need to verify against the model's
  one single column at y -23.65 plus the side-zone end-face single column.
- Coping at the SE corner and the upper central band above the side zone need a matched render to check.
- Evidence base is thin: two undated historic images (one is a design illustration) and one 196x258 px colour photo;
  no north-face, NW-vestibule or current (post-2009) ground-level photos in the package.

## Next steps when resumed

1. Continue reference search (Flickr individual pages, Purdue news/department pages, Street-level public photos).
2. Copy the .blend to the cache folder, write one Blender batch script (fresh-open gate data + N/E/S/W, obliques,
   roof, matched views for HIST823/HIST824/STATS, glazing close-ups, one cutaway per axis), run once via
   run_blender.py --building math_sciences -- ... --timeout 7200.
3. Comparison sheets, window-count tables, viewpoint_coverage.json, evaluator.py, result.json, review.md.
4. Re-check SHA, message the modeler.

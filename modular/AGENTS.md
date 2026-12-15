# Exterior and interior photographic review

> [!CAUTION]
> **MASTER BLEND & ALIGNMENT ALERT — TOBIN ONLY:** If you are **NOT `Tobin`** (including **`Rossen`** and **`Tobin Mac`**), **DO NOT touch `purdue_campus_master.blend`, DO NOT edit master placement markers, and DO NOT perform any building position/alignment verification** from Section 2 of `README.md`. All 232 master-blend position/alignment tasks are strictly **Tobin-only**.
>
> **`Tobin Mac` rules (non-Tobin user):** `Tobin Mac` is assigned 48 buildings (even ranks 132–230 excluding unavailable 180/210) for **building upgrades only** (Section 1 of `README.md`), never for master alignment. `Tobin Mac` follows the exact same guidance as any non-Tobin user: edit only `Tobin Mac`-assigned building files, commit and push to `origin/master` (the repository's default main branch) without force-pushing, and **never touch `purdue_campus_master.blend`**.

**Subagent policy — user direction December 6, 2026.** Never spawn any SOL agents anywhere in this project, and keep the repository free of references to SOL agents. Whenever spawning subagents or swarm workers (including builders, researchers, and independent visual reviewers/graders), spawn **Gemini agents running whatever model is currently orchestrating** (defaulting to **Opus 5.5 Max hosted on Gemini** when no active orchestrator model is inherited).

**Official building goal · December 13, 2026.** Every building, including previously accepted assets, must score **at least 9/10 separately on exterior and interior**. Follow the [photographic review method](../METHODOLOGY.md) for evidence, scoring and independent acceptance. This supersedes all older research phases, grade thresholds and exterior-only completion rules. Use current [README ownership](../README.md#second-pass-exterior-ranking). Keep master access restricted to Tobin.

Commit and push substantive research, revisions and reviews to `origin/master` in scoped commits. Serialize parallel commits. Save review views and evidence, update `audit/campus_photo_review/results.json` and run `python3 scripts/update_readme_10_of_10.py` from the root. For independently verified perfect scores also publish the curated multi-angle exterior, interior and cutaway gallery in `finished_buildings/<building_id>/` and follow the naming policy below.

**Completed-building `massing` removal policy — user direction December 8, 2026.** Every time a building reaches an independently verified **10/10** (both exterior and interior), **remove all mentions of the word `massing` (case-insensitive) from that completed building as part of its 10/10 completion commit**:
- Strip the leading `massing_` prefix from the building's stable ID (`massing_<id>` -> `<id>`, verifying no filename/ID collision first) and rename its `.blend` file (`modular/buildings/<id>.blend`), gallery folder (`finished_buildings/<id>/`), audit/review folder(s) (`audit/<id>/`), research dossier folder (`research/second_pass/buildings/<id>/`), and dedicated builder/render `.py` scripts (updating internal path/ID references in those scripts and in `review_r*/result.json` + `review.md`).
- Clean the saved `.blend` in Blender 5.3 so **0** datablocks (`Scene`, `Collection` e.g. `Building_<id>` / `Asset_<id>`, `Object`, `Mesh`, `Material`, `Image`, custom properties) and **0** image filepaths (`img.filepath`, `img.filepath_raw`, and `img.packed_files[i].filepath`, keeping packed pixel data 100% intact) contain `massing`.
- Update `modular/manifest.json` (`id`, `file`, `scene`, `collection`, `objects`, setting `kind: "detailed_world"` for world-coordinate completed buildings to preserve direct-linking without coordinate shifts, keeping localized buildings as `kind: "detailed"`, and removing any stale `massing_<id>` entry from `excluded_assets`), plus `README.md` (via `python3 scripts/update_readme_10_of_10.py`), `finished_buildings/README.md`, `research/second_pass/queue.json`, and `modular/BUILDINGS.md`.
- **Tobin only** rebuilds and verifies `purdue_campus_master.blend` (`scripts/rebuild_master_clean_53.py` + `modular/check_linked_master.py`, ensuring 0 missing libraries and no superseded `massing_*` ghost collection). Non-Tobin contributors (`Tobin Mac`, `Rossen`) still never touch `purdue_campus_master.blend` and record the renamed `<id>` in `TODO.md` for Tobin's master sync. Keep the `massing_` prefix until both scores are independently verified at 10/10. The broader building goal still applies to these assets.

Use the current README owner for each asset. First-pass grades and historical research assignments do not establish photographic acceptance.

## Building modeler

Refine both the exterior and interior using the photographic method. Confirm identity, owner, path and collection before editing. Work only on the assigned asset and its evidence.

### Research the actual exterior before modeling

**Emphasize broad viewpoint coverage for the highest possible exterior visual accuracy.** Gather as many useful, distinct real-building views as available, varying camera height/elevation, perspective, distance, building face, and the position from which the building is viewed. The four principal elevations are a starting point, not a stopping point. Seek low and eye-level views, elevated views from surrounding public viewpoints where available, and roof/aerial views; combine near detail views, medium-distance facade views, and distant views of the complete silhouette. Inspect faces straight on and obliquely from both directions, move along each facade, and look back from different corners and positions to expose recessed openings, returns, roof edges, entrance depth, side/rear details, and features hidden in another view. Use this variety to cross-check proportions, window placement, architectural detail, material distribution, and color under different lighting conditions. Do not substitute many crops, zoom levels, or rotations of one photograph/panorama for distinct camera locations or independent source views.

Maintain a viewpoint coverage log alongside the facade coverage matrix. For each useful source, record the building face/features, camera position or reproducible panorama/location, view direction, approximate camera height/elevation and distance when supportable, frontal/oblique perspective, source/capture date, and visibility limits. Mark unknown camera information unknown rather than inventing measurements. Identify missing height, distance, face, or viewing-position coverage and actively seek alternate sources to resolve it; document unavailable views and leave concealed details unverified. Generate matched model views at the observed heights, distances, perspectives, faces, and camera positions where feasible. The independent visual reviewer must assess this breadth of evidence, request additional viewpoints when necessary, and avoid treating one flattering angle as proof of whole-building accuracy.

1. Read the current audit, prior grader findings, builder, and saved model. Establish the correct building, wings, additions, facade orientations, and reference date. Resolve current-versus-historic imagery and renovation differences explicitly; do not combine incompatible eras into one facade. An unresolved identity or shared-structure conflict must be documented and escalated to the coordinator.
2. Collect and inspect real exterior photographs from multiple angles. Seek all four principal elevations (or every distinct facade on an irregular building), at least two corner/oblique views, a roof/aerial view, and close-ups of entrances and signature details. Record the facade/direction and feature shown by each image. Several crops of one photo do not count as independent views. Use available authorized street-view captures or published photos; do not claim to have taken on-site photographs. Never use AI-generated images as evidence of the real building.
3. Cross-check imagery with other useful sources: Purdue facilities and departmental pages, architect/project portfolios, preservation or historical records, elevations, floor plans where they clarify exterior openings, GIS footprints, aerial imagery, and measured dimensions when available. Plans and footprint agreement alone cannot establish window placement or facade accuracy. Prefer current, correctly identified evidence, and use historic material only for features still present or a documented historical target.
4. Preserve source snapshots or permitted screenshots in `audit/<building_id>/second_pass/sources/`. Record URL, provider/photographer, retrieval date, image/source date if known, facade/view direction, relevant feature, source identifiers and CRS where applicable, measurement method, and uncertainty. For sources that cannot be saved, retain a reproducible citation/view location and explain the limitation. Label photo-derived dimensions as estimates. Keep a reference index and a facade-by-facade coverage matrix marking observed, estimated, conflicting, and unseen features.
5. Produce an exterior discrepancy checklist before editing. Compare actual reference images with baseline renders at similar camera angles, framing, and focal length. Include every visible elevation and roof; a flattering front render alone is insufficient. List missing evidence explicitly and search for alternate viewpoints rather than inventing hidden architecture.

### Model the details that determine visual identity

- **Windows and glazing:** verify count and placement per floor and facade, bay spacing, alignments, sizes/aspect ratios, setbacks, reveals, sills/lintels, mullions, frame thickness/color, glass tint, curtain-wall divisions, and solid-versus-glazed areas. Do not apply one repeated window grid across elevations that differ in the references.
- **Distinctive architecture:** match arches and their profiles/depth, arcades, columns/pilasters, entrance portals, canopies, stairs/ramps, balconies, cornices, parapets, stone bands, ornament, clock faces, towers, spires, inscriptions, and other building-specific features. Include only features supported by evidence; keep adjacent monuments or landscaping within the existing ownership boundary and ask the coordinator to handle shared assets.
- **Overall exterior:** preserve or correct evidence-backed proportions, floor heights, setbacks, wings, courtyards, roof slopes/ridges, dormers, rooftop volumes, chimneys, and the recognizable silhouette. Preserve verified footprint and campus placement; do not move or rescale an entire building merely to make one photograph line up.
- **Materials and facade composition:** match brick/stone/concrete/metal distribution, panel and masonry scale, trim, color, roughness, glazing, entrance positions, and depth relationships under neutral daylight. Model architectural depth where it changes the silhouette, shadows, or oblique appearance; textures must not conceal missing geometry.

Edit only the assigned source library, dedicated build script, and building-specific evidence. Preserve the stable ID, asset path, collection name, local coordinate frame, and portable dependencies. Keep the builder consistent with the saved library, document intentional manual edits, and avoid changes to unrelated assets. The campus master remains Tobin-owned.

Save and reopen the exact `.blend` after each revision. Render a consistent review set: all principal elevations, two oblique views, roof/top view, and close-ups of windows, entries, and distinctive details. Use comparable neutral lighting and cameras across iterations; do not hide defects with shadows, foliage, depth of field, cropping, or low resolution. Store before/after comparisons, revision ID and asset SHA-256, camera/render settings, the change log, and known uncertainties under `audit/<building_id>/second_pass/`.

## Independent second-pass visual review agent

**Role:** independently judge the saved building’s exterior and interior against real source evidence. Once a revision is ready, spawn a separate reviewer subagent that did not author or edit that revision. The modeler must not self-approve. Give the reviewer the stable building ID, exact saved asset path and SHA-256, source index/coverage matrix, prior findings, and review renders. The reviewer must open the asset, inspect the sources directly, verify the hash, and generate or request additional views when needed. Assess the current revision before consulting the modeler's proposed score; neither queue importance, current first-pass score, mesh density, nor the builder's claims may influence the visual grade.

The reviewer may write only its building-specific review/evaluator outputs; it must not repair the geometry it is grading. Inspect all principal elevations, roof silhouette, and distinctive details, using side-by-side source/render comparisons at matched viewpoints. Check window counts and bay spacing explicitly and identify concrete discrepancies by facade, floor, and feature. Review the asset as saved, not an earlier render or unsaved Blender state.

Implement and run an evaluator that sums independently assessed criterion points. Each award/deduction must cite source evidence and a model view; automated geometry checks may support, but cannot replace, visual inspection. Save the evaluator and its result in `audit/<building_id>/second_pass/review_rNN/`.

| Exterior visual criterion | Maximum points |
| --- | ---: |
| Window/opening placement, counts, rhythm, proportions, frames and glazing divisions on all elevations | 3.0 |
| Signature architecture: arches, entrances, columns, towers, ornament and other defining details | 2.5 |
| Overall proportions, wings/setbacks, roof form and silhouette | 2.0 |
| Material/color fidelity, surface scale, trim and facade depth | 1.5 |
| Whole-building visual consistency across all elevations and matched oblique views | 1.0 |
| **Total** | **10.0** |

Score interior accuracy separately using [the interior rubric](../METHODOLOGY.md). Geometry count earns no visual credit. Document unseen or inapplicable features explicitly.

Record the two scores, criterion breakdowns, evidence, findings, uncertainty and review gates in the [required review record](../METHODOLOGY.md#publication).

Any failed gate blocks independent acceptance. Master placement remains a separate Tobin-only check.

## Second-pass iteration and completion

1. If either grade is 9.0 or lower or any gate fails, record the gap and repeat the review after correction.
2. Retain each round’s evidence, renders, evaluator, both grades and findings. Preserve failed results and rubric weights. If evidence is missing, identify the needed source and leave acceptance pending.
3. After the source asset passes, commit/push only assigned building files. Follow the existing root `TODO.md` handoff rule for non-Tobin contributors, including the exact revision, asset path, second-pass score, review path, and integration needed. Only Tobin edits/saves the master. Tobin verifies the reviewed revision is integrated and fresh-opens the master to check links, placement, and affected close views.
4. Report both scores, hash, review path, remaining uncertainty and before/after views.

---


# Building asset work rules

These rules apply to this directory and its building files. Read the README and the generated building manifest before editing.

## File ownership and merge-conflict prevention

- Use the owner assignment in the root `README.md`. An agent may edit only the assigned building's source library, dedicated build script, and building-specific evidence/audit folder whose names identify that building. Do not edit any unassigned building file.
- The root campus master `../purdue_campus_master.blend` is Tobin Palmer-owned. Only Tobin may edit, save, or commit that master file. Contributors may commit and push their assigned building work. After pushing, each non-Tobin contributor must add an entry to the repository-root `TODO.md` describing the building, pushed commit or branch, asset path, and master-blend integration needed. When Tobin merges that work into the master blend, Tobin removes its entry from `TODO.md`.
- `README.md`, `AGENT.md`, `modular/AGENTS.md`, `BUILDINGS.md`, `manifest.json`, shared placement data, and integration scripts are shared coordinator-owned files. Request changes through the coordinator rather than editing them in parallel.
- Contributors may commit and push only their assigned building files. Shared files remain coordinator-owned. Keep each task's write set limited to its assigned paths.

## Assigned building agent

- Own one manifest building at a time. Edit only its asset and its evidence record. Ask the coordinating agent to assign adjacent assets when a shared feature needs changes.
- Keep the manifest asset path, building ID, and exported collection name stable. Do not rename the exported collection or add unrelated buildings to it.
- Coordinates are meters: X east, Y north, Z up. Geographic origin is latitude 40.4274, longitude -86.9137. Detailed building libraries use local geometry coordinates. Their `Placement_<id>` collection-instance marker in the master supplies campus XY placement from `manifest.json`; keep the marker and manifest origin in sync. Do not change the campus origin. Simple massing libraries still use campus coordinates and are linked directly.
- Use the project's conversion for compatibility: X = (longitude + 86.9137) * 111412.84 * cos(radians(40.4274)); Y = (latitude - 40.4274) * 111040.0. This is a local approximate geographic conversion, not a surveyed coordinate reference system. Record any comparison projection and transform explicitly.
- Preserve object parenting and world matrices when moving geometry between collections. Inspect evaluated geometry, modifiers, roofs, and collection instance transforms before measuring.
- Keep dependencies portable. Pack textures or use project-relative paths. Do not introduce external absolute asset paths or Python auto-run dependencies.
- Compare identifiable structural walls with a suitable footprint. Decorative overhangs, steps, landscaping, and plazas are not wall footprints. Do not rescale an entire building to fit a bounding box unless independent evidence supports that geometry change.
- Evidence must include source URL, provider, feature identifier, retrieval date, source CRS, relevant source date if available, measurement method, and uncertainty. Preserve the raw source snapshot. Check that a polygon represents the correct building, including wings, additions, and interior courtyards.
- Verify position, plan dimensions, orientation, and height separately. GIS footprint agreement cannot verify height, roof shape, facade details, or an interior. Story-count estimates remain estimates. Do not label them measured heights.
- An unchanged original model is not verified. Record unavailable evidence as `unverified`; explain ambiguous source matches rather than guessing.
- Save and reopen the individual asset. For an existing detailed building, preserve its local coordinate frame and make placement changes on its master marker. Include before/after measurements and a list of geometry edits in the evidence record.

## Master review agent

Review every manifest asset, including unnamed massing and residential buildings. Keep one review row per stable building ID. At minimum record source match, position error in meters, orientation difference in degrees, footprint comparison method and result, length/width evidence, height evidence, action taken, and unresolved uncertainty.

1. Confirm manifest coverage: no source building objects lost, multiply assigned, or silently left in environment collections. Inspect shared structures, duplicates, and unrecognized names manually.
2. Confirm every file opens and exports the expected collection. Detailed building collections must be local-coordinate instances at their manifest origin; simple massing collections retain campus coordinates and link directly. All library paths must be relative to the project.
3. Inspect source matching before accepting metrics. Nearest-neighbor location alone cannot establish identity. Record ambiguous and unmatched buildings individually.
4. Review geometry comparisons with top-down overlays. For rotation and footprint shape, use structural geometry rather than the aggregate bounding box of windows, trees, stairs, or signs. Distinguish a translation correction from an actual dimensional correction.
5. Check neighboring buildings, roads, and courtyards after changes. A source may be outdated; resolve conflicting evidence explicitly.
6. Track each criterion as verified within a stated tolerance, corrected and rechecked, estimated, unverified, or source conflict. A partially verified building must retain that limitation in the final report.
7. Reload the complete master and inspect overview plus affected close views. Confirm no missing links, duplicated buildings, changed origin, or displaced environment. A detailed building's campus position is controlled by its `Placement_<id>` marker.
8. Publish coverage totals and remaining exceptions. Claim all buildings fully accurate only if every applicable dimension and placement criterion has sufficient evidence and passes its documented tolerance. Otherwise report exactly what was checked and what remains uncertain.

Do not use the legacy sector fidelity percentages as evidence: `audit_all_30_sectors.py` assigns those scores from mesh density, without comparison to geography.


## Commit completed building work

After a building is finished and its evidence is complete, commit the changed files for that building. Keep the commit limited to that building's assigned files, and follow the root TODO.md handoff rule when the work needs integration into the master blend.

> [!CAUTION]
> **MASTER BLEND & ALIGNMENT ALERT — TOBIN ONLY:** If you are **NOT `Tobin`** (including **`Rossen`** and **`Tobin Mac`**), **DO NOT touch `purdue_campus_master.blend`, DO NOT edit master placement markers, and DO NOT perform any building position/alignment verification** from Section 2 of `README.md`. All 232 master-blend position/alignment tasks are strictly **Tobin-only**.
>
> **`Tobin Mac` rules (non-Tobin user):** `Tobin Mac` is assigned 48 buildings (even ranks 132–230 excluding unavailable 180/210) for **building upgrades only** (Section 1 of `README.md`), never for master alignment. `Tobin Mac` follows the exact same guidance as any non-Tobin user: edit only `Tobin Mac`-assigned building files, commit and push to `origin/master` (the repository's default main branch) without force-pushing, and **never touch `purdue_campus_master.blend`**.

**Subagent policy — user direction December 6, 2026.** Never spawn any SOL agents anywhere in this project, and keep the repository free of references to SOL agents. Whenever spawning subagents or swarm workers (including builders, researchers, and independent visual reviewers/graders), spawn **Gemini agents running whatever model is currently orchestrating** (defaulting to **Opus 5.5 Max hosted on Gemini** when no active orchestrator model is inherited).

**Official building goal · December 13, 2026.** Every building, including previously accepted assets, must score **above 9/10 separately on exterior and interior**. Follow the [photographic review method](METHODOLOGY.md) for evidence, scoring and independent acceptance. This supersedes all older research phases, grade thresholds and exterior-only completion rules. Use current [README ownership](README.md#second-pass-exterior-ranking). Keep master access restricted to Tobin.

Commit and push substantive research, revisions and reviews to `origin/master` in scoped commits. Serialize parallel commits. Save review views and evidence, update `audit/campus_photo_review/results.json` and run `python3 scripts/update_readme_10_of_10.py` from the root. For independently verified perfect scores also publish the curated multi-angle exterior, interior and cutaway gallery in `finished_buildings/<building_id>/` and follow the naming policy below.

**Completed-building `massing` removal policy — user direction December 8, 2026.** Every time a building reaches an independently verified **10/10** (both exterior and interior), **remove all mentions of the word `massing` (case-insensitive) from that completed building as part of its 10/10 completion commit**:
- Strip the leading `massing_` prefix from the building's stable ID (`massing_<id>` -> `<id>`, verifying no filename/ID collision first) and rename its `.blend` file (`modular/buildings/<id>.blend`), gallery folder (`finished_buildings/<id>/`), audit/review folder(s) (`audit/<id>/`), research dossier folder (`research/second_pass/buildings/<id>/`), and dedicated builder/render `.py` scripts (updating internal path/ID references in those scripts and in `review_r*/result.json` + `review.md`).
- Clean the saved `.blend` in Blender 5.3 so **0** datablocks (`Scene`, `Collection` e.g. `Building_<id>` / `Asset_<id>`, `Object`, `Mesh`, `Material`, `Image`, custom properties) and **0** image filepaths (`img.filepath`, `img.filepath_raw`, and `img.packed_files[i].filepath`, keeping packed pixel data 100% intact) contain `massing`.
- Update `modular/manifest.json` (`id`, `file`, `scene`, `collection`, `objects`, setting `kind: "detailed_world"` for world-coordinate completed buildings to preserve direct-linking without coordinate shifts, keeping localized buildings as `kind: "detailed"`, and removing any stale `massing_<id>` entry from `excluded_assets`), plus `README.md` (via `python3 scripts/update_readme_10_of_10.py`), `finished_buildings/README.md`, `research/second_pass/queue.json`, and `modular/BUILDINGS.md`.
- **Tobin only** rebuilds and verifies `purdue_campus_master.blend` (`scripts/rebuild_master_clean_53.py` + `modular/check_linked_master.py`, ensuring 0 missing libraries and no superseded `massing_*` ghost collection). Non-Tobin contributors (`Tobin Mac`, `Rossen`) still never touch `purdue_campus_master.blend` and record the renamed `<id>` in `TODO.md` for Tobin's master sync. Keep the `massing_` prefix until both scores are independently verified at 10/10. The broader building goal still applies to these assets.

# Building review and ownership

Use the [current assignments](README.md#second-pass-exterior-ranking) and [modular work rules](modular/AGENTS.md). Check the weakest score first. A solo grade remains provisional. An independent reviewer must inspect the saved file and photographs for both scores. Preserve prior findings and document uncertainty.

For second-pass research and review, emphasize as many useful distinct real viewpoints as available: different camera heights/elevations, near/medium/far distances, frontal and oblique perspectives, all building faces, and different positions along and around each facade. Follow the viewpoint coverage log and matched-view requirements in `modular/AGENTS.md`; four principal elevations alone are not sufficient evidence of complete visual accuracy. Repeated crops or rotations of one image/panorama do not replace distinct camera positions. Keep all missing or occluded coverage explicit.

---

# AGENT.md — Add a detailed building

Follow this workflow for each new building. The project-specific rules in [modular/AGENTS.md](modular/AGENTS.md) and [modular/README.md](modular/README.md) apply as well.

## 0. File ownership and shared-file boundaries

- Follow the building owner shown in `README.md`. Before editing, confirm the assignment and stable building ID. Modify only files explicitly associated with your assigned building: its dedicated source/build script and its building-specific evidence or audit folder. Do not edit other buildings' files, even to make a seemingly related improvement; ask the coordinator to reassign or handle shared work.
- The master Blender file `purdue_campus_master.blend` is owned by Tobin Palmer. Only Tobin may edit, save, or commit changes to the master `.blend` file. Contributors may commit and push their assigned building work. After pushing, each non-Tobin contributor must add an entry to the root `TODO.md` describing the building, pushed commit or branch, asset path, and master-blend integration needed. When Tobin merges that work into the master blend, Tobin removes its entry from `TODO.md`.
- Shared files—including `README.md`, `AGENT.md`, `modular/AGENTS.md`, `modular/BUILDINGS.md`, `modular/manifest.json`, placement markers, and integration/verification scripts—are coordinator-owned. Subagents should report proposed changes instead of editing these files.
- Contributors may commit and push only their assigned building files. Shared files remain coordinator-owned. Before pushing, keep edits confined to the assigned file set so parallel work cannot overlap.

## Sync the master branch before each commit

The coordinating/master agent must pull the latest `origin/master` before every commit, including commits that contain only shared indexes or the master Blender file. Use `git pull --rebase --autostash origin master` after the intended files are ready. Review the result and resolve any conflicts according to file ownership; preserve other contributors' changes. If the pull cannot complete cleanly, stop before committing and resolve the conflict first. Never force-push shared history.

## 1. Scope the work

1. Choose one backlog building. Confirm its stable ID, asset path, footprint, and campus placement in `modular/manifest.json` and `modular/buildings/target_buildings_gis.json`.
2. Create a dedicated module at `modular/buildings/build_<building_id>.py`. Keep this building's geometry and export logic in that module; do not fold it into a shared campus assembly script.
3. Preserve the manifest asset path, ID, exported collection name, local coordinate frame, and placement marker.

## 2. Gather evidence from varied sources

Use multiple independent source types where available: official Purdue maps, facilities pages and plans; GIS or survey footprints; current aerial and street-level imagery; published elevations, photographs, and building descriptions. Prefer authoritative sources for identity and dimensions. Verify that the footprint represents the correct building, including wings and courtyards.

Save raw source snapshots in a building-specific evidence folder. Record URL, provider, feature ID, retrieval date, source date, CRS, measurement method, and uncertainty for each source. Label estimated heights as estimates, never measurements.

## 3. Build and export the modular library

Build only this building in its dedicated module, using the documented local coordinate frame. The module should create geometry from the collected sources, including the footprint, orientation, floors, roof silhouette, facade rhythm, entrances, and distinctive features supported by evidence. Keep the campus position controlled by the corresponding `Placement_<id>` marker and manifest entry. Use portable relative paths or pack textures.

Export the expected named collection to the manifest asset path. Include a preview render and structured evidence record. Do not alter the campus origin or unrelated assets. After the building is finished and its evidence is complete, commit the changed files for that building.

## 4. Validate

Reopen the saved `.blend` and inspect evaluated geometry, modifiers, and collection transforms. Check footprint, placement, orientation, dimensions, height, roof, facade, and neighboring context separately. Confirm the master links the detailed asset once at the intended location and removes/replaces any corresponding massing block. Record checks, edits, results, and remaining uncertainty.

## 5. Check asset readiness before photographic grading

Use these checks for technical readiness. Record them separately from the two visual grades.

| Criterion | Points |
|---|---:|
| Correct identity and source-backed footprint | 2 |
| Position, orientation, and scale/dimensions | 2 |
| Evidence-backed height, floors, and roof form | 2 |
| Facade, entrances, and distinctive architecture | 2 |
| Modular export, portability, and complete evidence | 2 |

Passing this checklist alone cannot establish visual acceptance. Apply [both photographic rubrics](METHODOLOGY.md).

## 6. Iterate and finish

Resolve findings and repeat independent photographic review until both scores exceed 9/10 and all gates pass. Keep each building visible in the README and update the applicable modular indexes.

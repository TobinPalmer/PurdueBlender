> [!CAUTION]
> **MASTER BLEND & ALIGNMENT ALERT — TOBIN ONLY:** If you are **NOT `Tobin`** (including **`Rossen`** and **`Tobin Mac`**), **DO NOT touch `purdue_campus_master.blend`, DO NOT edit master placement markers, and DO NOT perform any building position/alignment verification** from Section 2 of `README.md`. All 232 master-blend position/alignment tasks are strictly **Tobin-only**.
>
> **`Tobin Mac` rules (non-Tobin user):** `Tobin Mac` is assigned 35 buildings (~30% of Rossen's original share) for **building upgrades only** (Section 1 of `README.md`), never for master alignment. `Tobin Mac` follows the exact same guidance as any non-Tobin user: edit only `Tobin Mac`-assigned building files, commit and push to `origin/master` (the repository's default main branch) without force-pushing, and **never touch `purdue_campus_master.blend`**.

**Subagent policy — user direction December 6, 2026.** Never spawn any SOL agents anywhere in this project, and keep the repository free of references to SOL agents. Whenever spawning subagents or swarm workers (including builders, researchers, and independent visual reviewers/graders), spawn **Gemini agents running whatever model is currently orchestrating** (defaulting to **Opus 5.5 Max hosted on Gemini** when no active orchestrator model is inherited).

**Modeling scope update — user direction December 6–7, 2026.** Complete every Tobin-assigned building to an independently verified **10/10** on **both exterior and interior** (working in parallel batches of up to 10 buildings at a time). **Commit and push every time there is substantive progress on a building** (research/dossier checkpoints, each saved modeling revision `rNN`, each independent review round, and final 10/10 acceptance — keeping every commit strictly scoped to that specific building's files, serialized through the swarm committer when running in parallel so git index locks never collide, and pushing each commit immediately to `origin master` without force-pushing). **Every time a building is independently rated 10/10**, export/copy a curated set of multiple exterior angles (hero obliques, principal facade/entrance closeup, roof/aerial) and interior/cutaway pictures into `finished_buildings/<building_id>/` (at the repository root), **always update the `README.md` 10/10 progress summary table and per-building ranking row** (updating how many buildings are verified 10/10, how many remain to reach 10/10, and the building's `10.0/10` review/gallery status), and include both the gallery and updated `README.md` in that building's 10/10 commit and push. All evidence, exact saved-asset review, ownership, portability, and Tobin-only master rules remain.

**Completed-building `massing` removal policy — user direction December 8, 2026.** Every time a building reaches an independently verified **10/10** (both exterior and interior), **remove all mentions of the word `massing` (case-insensitive) from that completed building as part of its 10/10 completion commit**:
- Strip the leading `massing_` prefix from the building's stable ID (`massing_<id>` -> `<id>`, verifying no filename/ID collision first) and rename its `.blend` file (`modular/buildings/<id>.blend`), gallery folder (`finished_buildings/<id>/`), audit/review folder(s) (`audit/<id>/`), research dossier folder (`research/second_pass/buildings/<id>/`), and dedicated builder/render `.py` scripts (updating internal path/ID references in those scripts and in `review_r*/result.json` + `review.md`).
- Clean the saved `.blend` in Blender 5.3 so **0** datablocks (`Scene`, `Collection` e.g. `Building_<id>` / `Asset_<id>`, `Object`, `Mesh`, `Material`, `Image`, custom properties) and **0** image filepaths (`img.filepath`, `img.filepath_raw`, and `img.packed_files[i].filepath`, keeping packed pixel data 100% intact) contain `massing`.
- Update `modular/manifest.json` (`id`, `file`, `scene`, `collection`, `objects`, setting `kind: "detailed_world"` for world-coordinate completed buildings to preserve direct-linking without coordinate shifts, keeping localized buildings as `kind: "detailed"`, and removing any stale `massing_<id>` entry from `excluded_assets`), plus `README.md` (via `python3 scripts/update_readme_10_of_10.py`), `finished_buildings/README.md`, `research/second_pass/queue.json`, and `modular/BUILDINGS.md`.
- **Tobin only** rebuilds and verifies `purdue_campus_master.blend` (`scripts/rebuild_master_clean_53.py` + `modular/check_linked_master.py`, ensuring 0 missing libraries and no superseded `massing_*` ghost collection). Non-Tobin contributors (`Tobin Mac`, `Rossen`) still never touch `purdue_campus_master.blend` and record the renamed `<id>` in `TODO.md` for Tobin's master sync. Leave unfinished (non-10/10) `massing_*` buildings untouched until they achieve verified 10/10.

**Modeling scope update — user direction November 3, 2026.** Resume exterior upgrades for the most-needed buildings in README priority order, skipping user-handled WALC. Use separate modeling and independent evaluation subagents. The user explicitly sets the acceptance target to **9.5/10** for this upgrade run, superseding the earlier research-only restriction and 9.9 default for these upgrades. Continue revisions toward 9.5 rather than applying the earlier two-review move-on limit. Begin with Mechanical Engineering (rank 2), then Bell Tower and Wetherill. All evidence, exact saved-asset review, ownership, portability and Tobin-only master rules remain. Preserve research progress and unresolved gaps; do not claim acceptance before independent scoring and gates pass.

**Modeling resumed for the ranked queue — user direction 2026-10-31.** Work down the README second-pass ranking from rank 2 (WALC, PMU and Felix Haas are already done). Per building: reuse existing research and add your own, rebuild the exterior with a dedicated second-pass builder, run one full independent exterior review, apply its changes, run one shorter independent review, apply its changes, record the building in `research/second_pass/human_review.json` as marked for human review, commit, then move on. This supersedes the research-only restriction for the queue. The 9.9 threshold still defines acceptance; buildings below it remain unaccepted pending human review. Tobin-only master editing is unchanged.

# Second-pass agents — use for the ranked completed-building queue

**Modeling resumed for Purdue Memorial Union — user direction 2026-10-30.** The user authorized additional research followed by exterior construction for the next execution-log building, PMU (`purdue_memorial_union`, rank 13, Rossen). Reuse old and new research, follow the full second-pass modeling and independent-review process below, and commit checkpoints. This building-specific direction supersedes the earlier research-only restriction for PMU; other buildings retain their existing scope and ownership. Preserve the 9.9 threshold, honest gaps, exact saved-asset reviews and Tobin-only master editing.

**Research execution update — user direction 2026-10-29.** WALC is already handled by the user; skip its additional research without inventing a review score or changing asset ownership. Continue from the next ranked building recorded in the [research execution log](research/second_pass/depth_progress.json); do not restart completed focused passes at each turn. Use focused, bounded research passes: retain substantive source-backed observations and schedules, seek the important missing views/details, document unsuccessful sources and unresolved gaps, then advance rather than exhaustively chasing one building. The in-depth standard still applies; moving on does not certify research readiness. Commit and push substantive checkpoints as work proceeds.

**Research depth clarification — user direction 2026-10-29.** Research must be as thorough as the exterior agent would do before building the model itself. Follow the [exterior research standard](research/second_pass/research_standard.md): source-linked per-face/per-floor opening schedules, defining architectural profiles and depth, roof/wing/level constraints, multi-view material/color comparisons, and a usable construction brief with explicit gaps. Seek varied real viewpoints and actively resolve missing evidence. Earlier dossiers must meet the same standard; `Prepared with gaps` is provisional and does not establish readiness to build. Revisit them in central-campus rank order before advancing to untouched buildings. Preserve existing contents and remain research-only.

**Current phase — research only (user direction 2026-10-28).** Follow the reordered central-campus research queue in the root README, starting at new rank 1 and working down all buildings that have not yet received a modeled second pass. Produce one substantive research document per building in `research/second_pass/buildings/<stable_id>/README.md`, with many distinct real viewpoints/heights/distances, all faces and defining details, source snapshots/dates, footprints, available LiDAR/elevation datasets with CRS/units/acquisition dates and limitations, and explicit evidence gaps. Do not create or revise building models, builders, placements or the master during this phase. Resume modeling only after user direction. Existing second-pass work and its independent review history remain preserved; research completion does not imply visual acceptance. The original 90 Rossen assignments are preserved by building/asset ID; a new rank does not reassign ownership. Research-only authorization covers all rows, including unassigned future modeling assets.


For every building selected from the [README second-pass exterior ranking](README.md#second-pass-exterior-ranking), use the [Second-pass exterior agent](modular/AGENTS.md#second-pass-exterior-agent) and a separate [Independent second-pass visual review agent](modular/AGENTS.md#independent-second-pass-visual-review-agent). Follow the full research, modeling, review, iteration, and handoff instructions at the top of `modular/AGENTS.md`.

- **Second-pass exterior agent:** work on one assigned queue building at a time, in rank order. Research real exterior photographs from multiple angles and additional authoritative sources, then refine window placement, arches, entrances, roof silhouette, materials, and defining architectural details. Preserve source evidence, matched before/after renders, and uncertainty.
- **Independent second-pass visual review agent:** a separate subagent independently inspects the exact saved asset against real references from all sides and scores exterior fidelity on a 0–10 rubric emphasizing windows and distinctive architecture. The default acceptance threshold is **9.9/10**; below it, revise and independently regrade. After more than two genuine independently reviewed attempts (the third or a later unsuccessful attempt), agents may [protest and ask the user for a lower bar](modular/AGENTS.md#protest-process-after-more-than-two-attempts) with score history, remaining discrepancies, and a justified proposed target. Only explicit user approval changes the threshold; agents cannot self-approve an exception.

Use the queue's `Second-pass owner` column for second-pass assignments: all 232 built buildings are split evenly 50/50 between Tobin (116) and Rossen (116) — in the 231-row queue, odd ranks (1, 3, …, 231) belong to Tobin (116) and even ranks (2, 4, …, 230) belong to Rossen (115), with Felix Haas Hall remaining Rossen (1) — and assignments stay attached to their assets. The older first-pass rubric and 8/10 threshold below do not accept a second pass. Existing file ownership, sync-before-commit, portability, Tobin-only master editing, and TODO handoff rules remain in effect. Independent review, all applicable review gates, and master-integration verification are still required under an approved threshold exception.

The original first-pass instructions follow unchanged.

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

## 5. Spawn an independent grader subagent

Once the first complete model and evidence are ready, spawn a separate subagent whose task is to grade the building against the source evidence and rubric below. The grader must implement and run an evaluator function returning a score from 0 to 10, criterion-level evidence, and findings. Give it the model path, source/evidence paths, and rendered views. The grader must assess evidence directly rather than repeat the builder's claims.

| Criterion | Points |
|---|---:|
| Correct identity and source-backed footprint | 2 |
| Position, orientation, and scale/dimensions | 2 |
| Evidence-backed height, floors, and roof form | 2 |
| Facade, entrances, and distinctive architecture | 2 |
| Modular export, portability, and complete evidence | 2 |

The evaluator function must return at least `{ score, max_score: 10, criteria, evidence, findings }`. **Minimum passing standard: 8/10.** Mark unsupported criteria uncertain and deduct the corresponding points; appearance alone is not evidence.

## 6. Iterate and finish

If the grade is below 8/10, address the findings, rebuild, and request a fresh independent grade. Repeat until the evaluator returns at least 8/10. Save the final evaluator result with the building evidence. Then remove the building from the pending table in `README.md` and update `modular/BUILDINGS.md` and other applicable indexes. Report the score and any unresolved uncertainty.

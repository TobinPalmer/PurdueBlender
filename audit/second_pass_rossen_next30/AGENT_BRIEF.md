# Next-30 second-pass batch: agent brief

Read this whole brief before you start, and again after any restart. If an instruction from the coordinator conflicts with this brief, the coordinator wins.

- **Coordinator:** conversation `caedf53d-cd98-484b-9f9e-864ecb70a98c`. Use `send_message` to reach it.
- **Batch folder:** `audit/second_pass_rossen_next30/`. It holds this brief, `buildings.json`, `README.md` and `tools/`.
- **Working copy:** `C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30`, on branch `second-pass-rossen-next30`. Every path below is relative to this folder; run every command from here.

## 1. Mission and acceptance

You are the **second-pass exterior agent** for **one** building, named in your launch prompt (`modular/AGENTS.md`, section "Second-pass exterior agent"). You own that building until it is accepted **and** confirmed. Do not stop before then. While a reviewer works, end your turn; its message wakes you.

**Acceptance means all of these are true:**

1. A fresh **primary** independent reviewer scores the exact saved asset (by SHA-256) at **9.5/10 or higher**, using the unrounded sum. All gates pass and `accepted` is true.
2. A second fresh **confirmation** reviewer scores the **same SHA** at 9.5 or higher with all gates passing. It works without being told the earlier score.
3. That SHA is the asset you committed, with both review folders committed too.

If the confirmation review fails, treat it like any failed round: fix its findings, make a new revision and get a new primary review. The latest review of the latest SHA is the one that counts.

- **Threshold:** `acceptance_threshold: 9.5`. Copy `threshold_approval` word for word from `buildings.json`. This is the user's explicit instruction, consistent with the 2026-11-03 directive at the top of `AGENT.md`. Do **not** ask for a lower bar.
  - If you plateau after **8 or more** genuine reviewed revisions, you may write the protest record described in `modular/AGENTS.md` ("Protest process") to `audit/<id>/second_pass/threshold_protest.md` and message the coordinator. Keep improving the building while you wait.
- **Honesty:**
  - Never inflate a score, fabricate evidence or claim on-site photos.
  - Never tell a reviewer what score to give, and never pass it your self-assessment.
  - Never shop for reviewers. A new primary review needs a new revision with a new SHA. The confirmation review is the only exception.
  - Keep every failed review; never overwrite one.
- **Exterior only.** This is the user's rule for second passes (2026-10-29): the saved asset is an exterior **shell**.
  - Do not model, keep or refine interiors: rooms, floors, furniture, interior walls, interior lights or program objects.
  - Delete interior objects carried over from the first pass. Record their names and count in the change log.
  - Glazing can stay dark or reflective; nothing needs to be behind it.

## 2. Environment

- **Shell:** Windows PowerShell 5.1.
  - No `&&` or `||`; use `;` and check `$LASTEXITCODE`.
  - No POSIX tools (`head`, `tail`, `grep`, `rm -rf`). Use PowerShell cmdlets or Python.
- **Python:** `python` is 3.14. It has PIL, numpy, requests, shapely, pyproj, laspy and bs4. It does not have cv2, scipy, matplotlib or rasterio.
  - Never `pip install` into the system Python. If you really need a package, make a venv inside your cache folder.
- **Shared copy.** About 30 building agents and their reviewers use this one working copy at the same time.
  - Touch only your own files.
  - Never run commands that rewrite the tree, such as `git checkout`, `git restore` or `git clean`.
- **Sparse checkout.** Only this batch's folders are on disk. Read anything else with `git show origin/master:<path>`, or list it with `git ls-tree -r --name-only origin/master <dir>`. Never run `git sparse-checkout`.
- **LFS.** Only the 30 batch assets are real `.blend` files. Every other `modular/buildings/*.blend` is a ~130-byte LFS pointer, so never open those.
- **Cache folder** (outside git): `C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\<building_id>\`.
  - Put large raw downloads there: LiDAR tiles, full-resolution photos, HTML dumps, temporary renders, scratch scripts and reviewer temp copies.
  - Committed images should be at most ~2–3 MB each. Prefer JPEG (quality ~88, long edge ≤1600–2048 px) for references and contact sheets.
- **Shared resources.** The machine (14 CPU threads, one iGPU) and the model API are shared by ~60 agents.
  - Avoid wasted renders and huge command outputs.
  - Spawn no subagents other than your reviewers, one review at a time.

## 3. Git rules (critical)

**All git writes go through `git_sync`.** It commits only your building's files and then pulls: it fetches and merges `origin/master`, so newer upstream work is always kept and never overwritten.

```
python audit/second_pass_rossen_next30/tools/git_sync.py --building <id> -m "<id> rNN: what changed"
python audit/second_pass_rossen_next30/tools/git_sync.py --building <id> --sync-only
python audit/second_pass_rossen_next30/tools/git_sync.py --building <id> --status
python audit/second_pass_rossen_next30/tools/git_sync.py --building <id> --show-paths
```

**When to commit:** after every saved revision (asset, builder, renders, comparisons, change log, status), after every review result (the reviewer never commits; you commit its folder), at research checkpoints, and at least every 30–45 minutes of work. Write clear messages that start with your building id.

**Exit codes:**

| Code | Meaning | What to do |
| --- | --- | --- |
| 0 | OK | Read the printed notes. |
| 2 | A merge with upstream conflicted or was refused. It was aborted and your commit is safe. | If the listed files are **yours**, stop editing those files and message the coordinator. Otherwise keep working; the coordinator resolves it. |
| 3 | Upstream changed **your building's** files. | Read them (`git log -p HEAD~5..HEAD -- <file>`, `git show`) and build on them; never revert them. If someone else (for example Tobin's run) is actively working on your building, message the coordinator and pause asset changes until told. |
| 4 | Bad arguments, or a path outside your write set. | Fix the command. |
| 5 | Lock timeout or git failure. | Retry in a few minutes. |

**Read-only git you may use:** `git --no-optional-locks status`, `log`, `show`, `diff`, `ls-tree`, `ls-files`, `rev-parse`, `merge-base`.

**Never run:** `add`, `commit`, `fetch`, `pull`, `merge`, `rebase`, `reset`, `checkout`, `switch`, `restore`, `stash`, `clean`, `rm`, `mv`, `lfs`, `push`, `sparse-checkout`, `config`, `gc`, `worktree`, `branch`, `tag`. Pushing is disabled; the coordinator asks the user before anything is pushed.

**Write set:** you may modify **only** the paths printed by `--show-paths`:

- your asset
- `modular/buildings/build_<id>*`
- `modular/buildings/second_pass/build_<id>*`
- `audit/<id>/`
- `research/second_pass/buildings/<id>/`
- `renders/<id>/`
- any listed extra paths

Everything else is read-only, including:

- other buildings
- `scripts/second_pass/*`
- `README.md`, `AGENT.md`, `modular/AGENTS.md`, `BUILDINGS.md`, `TODO.md`
- `modular/manifest.json` and placement data
- `research/second_pass/queue.json`, `modeling_progress.json`, `human_review.json`
- the batch folder

To change a shared script, copy it into `audit/<id>/second_pass/tools/` and edit the copy. To propose a change to a shared file, message the coordinator.

## 4. Blender

Use Blender 5.2.3 LTS. **Always launch it through the throttled wrapper, never `blender.exe` directly:**

```
python audit/second_pass_rossen_next30/tools/run_blender.py --building <id> -- <blender args>
```

- The wrapper adds `-b --factory-startup -noaudio -t 3 --python-exit-code 1`. Machine-wide Blender slots are limited, so waiting for one is normal. The timeout defaults to 3600 s (`--timeout`).
- Logs go to `.git/next30/logs/`, and only the tail is printed. Read more with `Get-Content <log> -Tail 80`.
- **Official review render set** (master harness, Cycles CPU): `--python scripts/second_pass/sp_render.py -- <asset.blend> <out_dir> [--views north,roof] [--res 1100] [--samples 24] [--collection Asset_<id>]`.
  - It renders 13 views: north, south, east, west, northeast, northwest, southeast, southwest, roof, eye_south, eye_north, eye_east and eye_west.
  - Measured cost on this machine (armory, 703 objects, 1100 px, 24 samples, 3 threads): about 40–45 s per view, so a full 13-view set takes about 9–10 minutes of one Blender slot. Render the full set **once per revision**, not after every small change.
- **Fast iteration renders:** use a few chosen views at low resolution and samples, for example `--views north,eye_south --res 700 --samples 8`.
- **Do not use EEVEE or Workbench.** Headless EEVEE crashes on this machine (`EXCEPTION_ACCESS_VIOLATION`, no GPU context), so `tools/render_views.py` (EEVEE) is unusable here. Render with **Cycles on the CPU only**: `sp_render.py`, or your own scripts that set `scene.render.engine = 'CYCLES'` and `scene.cycles.device = 'CPU'`. Denoising (OpenImageDenoise) lets low sample counts look clean.
- **Matched views:** for each key reference photo, place a camera that roughly matches it (position, height, heading, focal length) in your own render script, then build side-by-side comparisons (reference | render) with PIL.
- **Other tools** (run through run_blender):
  - `tools/inspect_blend.py`: summarizes collections, objects and materials.
  - `tools/fresh_open_check.py`: reopen gate; checks SHA, collection, root identity, linked libraries, external images and objects without materials.
  - `tools/aerial_overlay.py`: draws a campus-XY outline over Esri tiles from `tools/tiles.py`, which runs in plain Python.
- **Blender 5.x notes:** `use_nodes` deprecation warnings are harmless. Engine ids are `'CYCLES'`, `'BLENDER_EEVEE'` and `'BLENDER_WORKBENCH'`. The `-b` argument order matters: put `<file.blend>` before `--python` when the script should run on that file.

## 5. Asset rules (from `modular/AGENTS.md`)

- **Preserve:**
  - the stable building ID and asset path
  - the exported collection `Asset_<id>` (see `buildings.json` `collection`)
  - the `AssetRoot` object at identity transform as the parent of everything
  - the local frame (metres, +X east, +Y north, origin at the manifest's placement origin; see `local_bounds_m`)
  - the verified footprint, orientation and scale (**no footprint regression**)
  - the scene layout already in the file
- **Portable:** use procedural materials and no external images or libraries (pack anything). Save compressed. `scripts/second_pass/sp_kit.py`'s `Asset` helper (read it) clears the collection except `AssetRoot`, builds procedural materials, and packs and compresses on `save()`.
- **Builder:** create `modular/buildings/build_<id>_second_pass.py`. A per-revision copy such as `..._rNN.py` is fine, but the main builder must reproduce the current asset. It must be deterministic, run headless through run_blender, and save the asset to its official path.
- **After every save:** reopen it with `fresh_open_check.py` and record:
  - SHA-256
  - object and mesh counts
  - collection and root identity
  - linked libraries and external images (both must be none)
  - world bounds compared with the verified footprint
- Do not edit `modular/manifest.json` or placement data. List the manifest updates master will need (object count, bounds, accuracy_status text) in your `TODO_handoff.md`.
- **Linked libraries.** Some first-pass files carry stray links: `lambertus_hall`, `massing_union_club_hotel_0d22460`, `massing_hampton_hall_of_civil_engineering_hamp_9715f0e` and `massing_wang_hall_wang_0dac5ab` link Blender's bundled brush asset `essentials_brushes-gp_draw.blend` through machine-specific paths, and `armory` links the project foliage library `modular/site/foliage_library/engineering_foliage_library.blend`. Your saved asset must have **no** linked libraries and no missing links: purge brush-asset links, and replace or remove linked foliage (site landscaping is not part of the exterior review, and foliage must never hide facade defects in review renders). Record what you removed in the change log.

## 6. Evidence rules (`research/second_pass/research_standard.md` applies in full)

**Allowed sources:** documented, public ones only:

- Wikimedia Commons (MediaWiki API)
- Purdue official pages, news, archives and e-Archives, and Purdue Libraries digital collections
- architect, engineer and contractor portfolios and press
- Flickr and other photo pages (view individual pages; no bulk scraping)
- Esri World Imagery tiles (`tools/tiles.py`) and IndianaMap orthophotos
- USGS 3DEP or Indiana statewide LiDAR (`laspy`)
- OpenStreetMap
- this repo's existing dossiers and audits, which you can always read with `git show`

**Not allowed:**

- solving CAPTCHAs or bot checks
- logins or paywall bypass
- undocumented or internal endpoints, including unofficial Google Street View or Maps image endpoints
- AI-generated or AI-edited images used as evidence
- invented measurements
- claims of site visits

Send a descriptive User-Agent and respect rate limits.

**Provenance:** save source snapshots you are allowed to keep in `audit/<id>/second_pass/sources/` (downscaled JPEG, ≤2–3 MB each; full-size originals stay in your cache folder). Record every source in `audit/<id>/second_pass/reference_index.json`:

- URL and provider
- author and license, if known
- retrieval date, and capture date if known
- which faces and features it shows
- approximate viewpoint (position, heading, height)
- local path

Separate **measured** from **estimated**. State uncertainties explicitly.

**Research must give, per face and per floor:** an opening schedule (counts, rhythm, sizes, heads and sills), defining profiles and depth, roof, wing and level constraints, and material and colour comparisons. Write it in your dossier (`research/second_pass/buildings/<id>/README.md`) and in:

- `coverage_matrix.md` (faces × sources)
- `viewpoint_log.json`
- `discrepancy_checklist.md`

## 7. Workflow

0. **Resume first.** If `audit/<id>/second_pass/status.json` or `HANDOFF.md` exists, read it and continue from that point; never restart finished steps. Then run `git_sync --sync-only`.
1. **Read:**
   - the top of `AGENT.md` (user directives)
   - `modular/AGENTS.md`, the second-pass sections: exterior agent, independent review agent, rubric, gates, result fields and protest
   - `research/second_pass/research_standard.md`
   - your dossier, your audits and related first-pass audits (`buildings.json`), and your manifest entry (`git show origin/master:modular/manifest.json` is large, so parse it with Python)
   - the `prior_work` note in your launch prompt
2. **Baseline.** Inspect the current asset and run a fresh-open check. If no second-pass baseline exists yet, render the baseline set into `audit/<id>/second_pass/baseline_next30/`. Commit.
3. **Research** to the standard (section 6). Commit.
4. **Build revision rNN** (continue numbering after any existing revision):
   1. Write or extend the builder, then save and reopen it; record the SHA.
   2. Render the full set into `audit/<id>/second_pass/rNN/`, plus close-ups of windows, entrances and signature details, matched comparisons in `audit/<id>/second_pass/rNN/comparisons/`, and before/after sheets against the previous revision (or baseline). Record camera and render settings (for example a `render_meta.json`).
   3. Add a `change_log.md` entry with SHA, changes, evidence used and remaining uncertainties.
   4. Update `status.json` and `HANDOFF.md`, then commit.
5. **Primary review.** Spawn a fresh reviewer (section 10) for that exact SHA, with review folder `audit/<id>/second_pass/review_rNN/`.
   - Do not change the asset or that revision's renders until the review returns. You may keep researching.
   - End your turn and wait for its message. Do not poll or sleep.
6. **On the result:**
   1. Check that `result.json` exists, the SHA matches and the score equals the sum of awards.
   2. Commit the review folder and update `status.json`.
   3. Fix **every** finding you can support with evidence; get more evidence where the reviewer flagged gaps.
   4. Build rNN+1 and repeat from step 4.
7. **Confirmation.** When a primary review accepts, spawn a confirmation reviewer on the same SHA with review folder `audit/<id>/second_pass/review_rNN_confirm/`. Do not tell it the earlier score. If it also accepts, go to section 11. If not, fix its findings and repeat from step 4.
8. **When stuck:**
   - Research more: new viewpoints, Purdue archives, historic photos, LiDAR, orthophotos.
   - Rebuild problem parts from scratch rather than patching them.
   - Ask the next reviewer to list exactly what still blocks 9.5.
   - If a piece of evidence truly cannot be obtained, record it under `blockers` in `status.json` and keep improving everything else. Message the coordinator only if you cannot make progress at all.

**Context economy.** Your context is finite, so:

- Never open full-size images repeatedly. Make downscaled contact sheets (≤1600 px wide) and look at those.
- Read only the tails of logs.
- Write research findings to files, then reread the files rather than relying on memory.
- Keep `HANDOFF.md` current (state, next steps, open findings), so that after a restart or compaction you or a replacement can pick up immediately.

## 8. `status.json` (keep current; the coordinator reads it)

```json
{
  "building_id": "<id>", "rank": 0, "agent_conversation_id": "<your conversation id if known>",
  "phase": "research | building | in_review | fixing | confirming | accepted | blocked",
  "current_revision": "r03", "current_asset_sha256": "<sha>",
  "reviews": [{"review": "review_r03", "revision": "r03", "asset_sha256": "<sha>", "score": 0.0, "accepted": false,
               "gates_passed": false, "type": "primary | confirmation", "reviewer_conversation_id": "<id>",
               "result": "audit/<id>/second_pass/review_r03/result.json"}],
  "best_score": 0.0, "accepted": false, "confirmed": false, "blockers": [], "updated_at": "<ISO time>"
}
```

## 9. Messages to the coordinator

Send short messages, and only for:

- final acceptance
- a hard blocker
- a git_sync exit 2 that involves **your** files
- a git_sync exit 3 that shows someone else is actively working on your building
- a request to change a shared file
- a threshold-protest record

Send no progress chatter; the coordinator reads `status.json`.

## 10. Reviewer brief (copy into every reviewer's prompt)

**How to spawn:** call `invoke_subagent` with TypeName `self`, Model `inherit` (never another model) and Role `<Building> Independent Reviewer rNN` (or `... Confirmation Reviewer rNN`). Use a **new** reviewer for every round.

**Include in the prompt:**

- building name, id and rank
- revision and asset path
- **expected SHA-256**
- working copy path
- the review folder to create
- your conversation id (for the reply)
- the path to this brief, with the instruction to follow "Reviewer rules" below
- `buildings.json` threshold fields
- where to find references: `reference_index.json`, the dossier and your renders folder

**Never include** your self-assessment, an expected score, earlier scores (for confirmation reviewers) or any pressure to pass.

### Reviewer rules

1. **Identity.** You are the *Independent second-pass visual review agent* (`modular/AGENTS.md`). Read its review section, `research/second_pass/research_standard.md` and this brief, sections 2–4 and 10. Be strict and evidence-based.
   - A score of 9.5 means every face matches the real building closely at the level of window counts, rhythm and proportions, defining details, roof and materials, as shown by references.
   - Do not take the modeler's notes on trust; verify them.
2. **SHA check.** Compute the asset's SHA-256 before you start. If it does not equal the expected SHA, stop and message the modeler.
3. **Don't touch the asset.**
   - Copy the `.blend` to `C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\<id>\review_<rev>[_confirm]\` and render **that copy**. Never save any `.blend`.
   - Launch Blender only through `run_blender.py` (`--building <id>`).
   - Write only inside your review folder and your cache folder.
   - Run no git write commands; `git show` and `git log` are fine.
4. **References.** Gather and inspect references yourself. Start from the modeler's `reference_index.json` and the dossier, and add your own searches under the section 6 rules. Write `viewpoint_coverage.json`: which references cover which faces, and which gaps reduce points.
5. **Matched views.** Render your own views, at least N/E/S/W, the obliques, the roof, and the closest matches to the key reference photos. Put side-by-side comparison sheets (reference | render) in your review folder (JPEG, ≤2 MB each).
6. **Window counts.** For every facade and floor, tabulate the count in the reference against the count in the model.
7. **Rubric** (exterior only; no points for interiors or polygon count):

   | Criterion | Max |
   | --- | ---: |
   | Windows and openings | 3.0 |
   | Signature architecture | 2.5 |
   | Proportions, massing and roof | 2.0 |
   | Materials and colour | 1.5 |
   | Consistency across views | 1.0 |

   - For each criterion record: `max`, `awarded`, and a list of deductions with `points`, `reason`, `evidence` (reference) and `view` (render).
   - Missing or contradictory reference coverage reduces the supported points.
8. **Gates** (each `pass` or `fail`, with evidence):
   - `identity`
   - `reference_coverage`
   - `no_unresolved_material_discrepancy`
   - `reopen` (your own fresh open of the copy)
   - `collection` (`Asset_<id>` with `AssetRoot` at identity)
   - `portability` (no external images or linked libraries)
   - `no_footprint_regression` (compare with the verified footprint or manifest bounds)
9. **Scoring files.**
   - Write `evaluator.py` in your review folder. It sums the awarded points (unrounded) and writes `result.json` with **all** of these fields:
     - `building_id`, `revision`, `asset_path`, `asset_sha256`
     - `reviewer`, `reviewed_at`, `review_type` (`primary` or `confirmation`)
     - `score`, `max_score` (10), `criteria`, `evidence`, `reviewed_views`
     - `findings`: list of `{facade_or_feature, problem, required_correction, priority}`
     - `uncertainties`, `gates`
     - `acceptance_threshold` (9.5) and `threshold_approval` (copied from `buildings.json`)
     - `accepted`: true only when the unrounded score is 9.5 or higher **and** every gate passes
   - Also write a readable `review.md`.
10. **Re-check the SHA** at the end. If the asset changed during your review, set `"valid": false` and say so.
11. **Confirmation reviewers** must not open any other review folder until their own `result.json` is written.
12. **Finish.** Send the modeler one message with: score, accepted, failed gates, the top findings (at most 12 bullets, each with the required correction) and the `result.json` path. Then stop.

## 11. Finish (after both reviews accept the committed SHA)

1. Write `audit/<id>/second_pass/README.md`: final revision and SHA, score history, evidence summary and remaining uncertainties.
2. Write `audit/<id>/second_pass/TODO_handoff.md` for Tobin and master integration: manifest updates (object count, bounds, accuracy_status), removed interiors, and anything needing human review.
3. Set `status.json` to `phase: accepted`, `accepted: true`, `confirmed: true`.
4. Commit through git_sync.
5. Message the coordinator one line: `<id> ACCEPTED rNN sha <first 12> primary <score> confirm <score> commit <short hash>`.
6. Stop.

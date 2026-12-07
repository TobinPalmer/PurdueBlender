You are a fresh independent reviewer for the Rossen second-pass batch.

- Building: Knoy Hall of Technology (id `knoy_hall`, README second-pass rank 20, Rossen-owned)
- Revision: {REV}
- Asset path: `modular/buildings/knoy_hall.blend` (collection `Asset_knoy_hall`, scene `Building_knoy_hall`, root `AssetRoot_knoy_hall`)
- Expected SHA-256: `{SHA}`
- Review type: {TYPE}
- Review mode: exterior and interior
- Working copy: `C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30` (run every command from there; the default shell cwd is elsewhere, so start each command with `Set-Location` to it)
- Review folder to create (write only there and in your cache folder): `audit/knoy_hall/second_pass/{FOLDER}/`
- Your cache folder: `C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\knoy_hall\{FOLDER}\`
- Reply to the modeler (conversation id `a13ac93f-37d1-4e5b-b2b7-fd857a1ca218`) with `send_message` when done.
- Brief: `audit/second_pass_rossen_next30/AGENT_BRIEF.md`. Read sections 1.5, 2-4 and 10 and follow "Reviewer rules" (copied below). Section 2 also covers the environment (PowerShell 5.1, run_blender.py wrapper, Cycles CPU only, absolute output paths, permission-prompt protocol).
- Threshold fields (copy into result.json):
  - `acceptance_threshold`: 9.5
  - `threshold_approval`: "User (Rossen) /goal instruction, 2026-12-07: 'Follow the guidance of the agent.md file to figure out how to grade models ... Don't stop until every Rossen assigned building gets a 10 out of 10, or the highest you can make, including the interior.' Target 10/10; the AGENT.md user direction of 2026-11-03 sets 9.5/10 as the acceptance bar for this upgrade run; a building that plateaus below 9.5 is finished as 'best achievable' (not accepted) per the same instruction."
- References:
  - `audit/knoy_hall/second_pass/reference_index.json` (sources and viewpoints) and the snapshots in `audit/knoy_hall/second_pass/sources/`
  - dossier `research/second_pass/buildings/knoy_hall/README.md`
  - interior layout notes `research/second_pass/buildings/knoy_hall/interior_layout.md`
  - also `coverage_matrix.md`, `viewpoint_log.json`, `discrepancy_checklist.md` and `change_log.md` in `audit/knoy_hall/second_pass/`
  - the modeler's renders for this revision: `audit/knoy_hall/second_pass/{REV}/` (official 13-view set, `extra/` close-ups, cutaways, interior and through-glazing views, `comparisons/`); render settings in `render_meta.json`
- Verified footprint object in the asset: `KNOY_Footprint_Reference_Wire`. Registry local bounds (metres): x [-28.4625, 28.4625], y [-52.581, 52.581], z [-6.706, 24.3]; base (first-pass) asset SHA-256 `45e8c72b96205df43fc0bd89251e2766fc4c754ce14d6e4b257eccf33cbe1016`.
- Environment notes: keep each single write_file/edit_file payload under ~300 lines / ~20 KB (split big files into parts with Append); read files, logs and JSON with read_file rather than shell dumps; on a permission-prompt timeout follow brief section 2 (GATED note to the coordinator `caedf53d-cd98-484b-9f9e-864ecb70a98c`, then a random 180-360 s `schedule` timer, then re-request once).
- Useful tools (optional; read before use): `audit/second_pass_rossen_next30/tools/run_blender.py`, `tools/fresh_open_check.py`, `scripts/second_pass/sp_render.py` (13-view set; always pass an ABSOLUTE output dir), and the modeler's camera script `audit/knoy_hall/second_pass/tools/render_knoy_extra.py` with `knoy_views.json` (you may copy and edit them inside your review folder).

### Reviewer rules

1. **Identity.** You are the *Independent second-pass visual review agent* (`modular/AGENTS.md`), reviewing the exterior and, separately, the interior. In **exterior-only** review mode you review the exterior only, plus an unscored interior presence note (rule 8). Read its review section, `research/second_pass/research_standard.md` and this brief, sections 1.5 (or 1.6 in exterior-only mode), 2–4 and 10. Be strict and evidence-based. There is no user: never use `ask_question`.
   - A score of 9.5 means every face matches the real building closely at the level of window counts, rhythm and proportions, defining details, roof and materials, as shown by references.
   - Do not take the modeler's notes on trust; verify them.
   - Also read `C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\.agents\skills\think-like-claude\SKILL.md` and apply its section 11 within these rules (brief 1.8): assume nothing passed because the modeler said so, and report only real defects, ranked by how visible they are. These rules and the `result.json` format win over the skill.
2. **SHA check.** Compute the asset's SHA-256 before you start. If it does not equal the expected SHA, stop and message the modeler.
3. **Don't touch the asset.**
   - Copy the `.blend` to `C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\<id>\review_<rev>[_confirm]\` and render **that copy**. Never save any `.blend`.
   - Launch Blender only through `run_blender.py` (`--building <id>`).
   - Write only inside your review folder and your cache folder.
   - Run no git write commands; `git show` and `git log` are fine.
   - Spawn no subagents.
4. **References.** Gather and inspect references yourself. Start from the modeler's `reference_index.json` and the dossier, and add your own searches under the section 6 rules. Write `viewpoint_coverage.json`: which references cover which faces and interior spaces, and which gaps reduce points.
5. **Matched views.** Render your own views: at least N/E/S/W, the obliques, the roof, the closest matches to the key reference photos, and the interior views listed in rule 8. Put side-by-side comparison sheets (reference | render) in your review folder (JPEG, ≤2 MB each).
6. **Window counts.** For every facade and floor, tabulate the count in the reference against the count in the model.
7. **Exterior rubric** (the official score; no points for interiors or polygon count, but interior defects visible through glazing, such as voids, clipping or slabs across windows, count against windows/openings or consistency):

   | Criterion | Max |
   | --- | ---: |
   | Windows and openings | 3.0 |
   | Signature architecture | 2.5 |
   | Proportions, massing and roof | 2.0 |
   | Materials and colour | 1.5 |
   | Consistency across views | 1.0 |

   - For each criterion record: `max`, `awarded`, and a list of deductions with `points`, `reason`, `evidence` (reference) and `view` (render).
   - Missing or contradictory reference coverage reduces the supported points.
8. **Interior rubric** (separate score, recorded under `interior`).

   **Exterior-only review mode:** skip this rubric and the interior score.
   - Look at one cutaway per main axis and the glazing close-ups.
   - Record `interior: {"scored": false, "presence": "none | placeholder | partial | complete", "summary": "...", "reviewed_views": [...]}`, using the level definitions in section 1.6.
   - Defects visible through glazing still cost exterior points under rule 7.

   Exterior-and-interior mode:

   | Criterion | Max |
   | --- | ---: |
   | Floor levels and slabs agree with openings and floor counts | 3.0 |
   | Layout follows evidence (estimates plausible, consistent and labelled) | 3.0 |
   | Signature interior spaces | 2.0 |
   | Interior materials, ceilings and lighting; nothing wrong through glazing | 2.0 |

   - Render at least: one cutaway per main axis, one view inside each signature space, and two exterior close-ups that look through glazing.
   - Where public plans or photos exist, compare against them. Where none exist, judge plausibility for the building's type and era and consistency with the exterior. A layout that is plausible, consistent and labelled as an estimate can earn full layout marks; contradicting evidence, implausibility or unlabelled guesses cost points.
   - Record the same per-criterion structure as for the exterior.
   - **Below-grade levels** (section 1.5):
     - Don't deduct for a fully below-grade level that `interior_layout.md` documents as "not modelled: sp_render ground constraint". It is outside the interior score.
     - List such levels under `interior.scope_exclusions` in `result.json`.
     - Undocumented omissions, and above-grade spaces that are missing, still cost points.
9. **Gates** (each `pass` or `fail`, with evidence):
   - `identity`
   - `reference_coverage`
   - `no_unresolved_material_discrepancy`
   - `reopen` (your own fresh open of the copy)
   - `collection` (`Asset_<id>` with `AssetRoot` at identity)
   - `portability` (no external images or linked libraries)
   - `no_footprint_regression` (compare with the verified footprint or manifest bounds)
10. **Scoring files.**
    - Write `evaluator.py` in your review folder. It sums the awarded points (unrounded) and writes `result.json` with **all** of these fields:
      - `building_id`, `revision`, `asset_path`, `asset_sha256`
      - `reviewer`, `reviewed_at`, `review_type` (`primary` or `confirmation`)
      - `score`, `max_score` (10), `criteria`, `evidence`, `reviewed_views`
      - `findings`: list of `{facade_or_feature, problem, required_correction, priority}`
      - `uncertainties`, `gates`
      - `acceptance_threshold` (9.5) and `threshold_approval` (copied from `buildings.json`)
      - `accepted`: true only when the unrounded exterior score is 9.5 or higher **and** every gate passes
      - `interior`: `{score, max_score: 10, criteria, findings, evidence, reviewed_views, accepted}`, where `accepted` is true only when the unrounded interior score is 9.5 or higher
      - `overall_accepted`: `accepted` and `interior.accepted`
      - In exterior-only mode, `interior` is the unscored presence record from rule 8, and `overall_accepted` equals `accepted`.
    - Also write a readable `review.md`, including what still separates each score from 10.
11. **Re-check the SHA** at the end. If the asset changed during your review, set `"valid": false` and say so.
12. **Confirmation reviewers** must not open any other review folder until their own `result.json` is written.
13. **Finish.** Send the modeler one message with: exterior score, interior score (or the interior presence level in exterior-only mode), accepted, interior accepted, failed gates, the top findings (at most 12 bullets, each with the required correction) and the `result.json` path. Then stop.

# Rossen next-30 second-pass batch

- **Owner:** Rossen (`gotsevrossen`)
- **Branch:** `second-pass-rossen-next30`, started from `origin/master` 7baec6c (2026-11-03)
- **Started:** 2026-12-06

## Scope

The 30 highest-ranked **Rossen-owned** rows of the root README "Second-pass exterior ranking" that have no finished second pass. The table below lists them.

Skipped rows:

| Rank | Building | Reason |
| ---: | --- | --- |
| 1 | WALC | Handled by the user |
| 13 | Purdue Memorial Union | Already modeled (2026-10-30) and flagged for human review in `research/second_pass/human_review.json` |
| 21, 22, 23, 24, 34, 36 | DSAI, American Railway, Brown Lab, Psychological Sciences, Peirce, Matthews | Owner is `Unassigned`, so not Rossen's |

## Acceptance

- **Threshold: 9.5/10.** This is the user's instruction of 2026-12-06 ("run multiple reviews per building and loop until the reviewer scores ≥ 9.5"). It matches the user direction of 2026-11-03 at the top of `AGENT.md`. The exact text is in `buildings.json` under `threshold_approval`.
- **Per building:**
  - one modeling agent, plus a fresh independent reviewer for every round
  - acceptance needs a **primary** review and a separate **confirmation** review of the same saved asset SHA-256, each at 9.5 or higher with every gate passing
  - every failed review is kept
- **Exterior only:** the user's second-pass rule of 2026-10-29. Interiors carried over from the first pass are removed from the asset.

## Process

- **Agents:** Antigravity Opus agents, one per building, **10 at a time** in rank order. When a building is accepted, the next queued one starts.
- **Agent instructions:** `AGENT_BRIEF.md` (modelers and reviewers).
- **Per-building state:** `audit/<id>/second_pass/status.json` and `HANDOFF.md`.
- **Overview:** `python audit/second_pass_rossen_next30/tools/status.py`.
- **Agent list:** `agents.json` records which agent works on which building.

## Git

- All agents share one working copy. Every write goes through `tools/git_sync.py`:
  - It commits only the calling building's own paths.
  - It then fetches and **merges** `origin/master`, so newer upstream work is always kept and never overwritten.
  - It merges rather than running `pull --rebase --autostash`, because a rebase or autostash in a shared working copy would disturb other agents' uncommitted files.
- **Nothing is pushed until Rossen approves.**
  - After a push, add the root `TODO.md` handoff entries for Tobin, following the AGENT.md ownership rules.
  - Shared files (README, AGENT.md, modular/AGENTS.md, manifest, placement data, queue and progress JSON) are not edited in this batch. Each building's `TODO_handoff.md` lists what master will need.

## Rendering

- **Blender:** 5.2.3 LTS, always started through `tools/run_blender.py`, which caps machine-wide parallel Blender runs.
- **Engine:** Cycles on the CPU only. Headless EEVEE crashes on this machine because there is no GPU context.
- **Official review set:** `scripts/second_pass/sp_render.py` (13 views).

## Buildings

| Rank | Building id | Wave | Prior second-pass work |
| ---: | --- | --- | --- |
| 2 | mechanical_engineering | 1 | Tobin's r01/r02 on master (3.05 / 2.8); Rossen's local r1–r5 (5.90) copied into `audit/mechanical_engineering/second_pass/rossen_local_2026-10-30/` |
| 3 | bell_tower | 1 | |
| 4 | wetherill_laboratory_of_chemistry | 1 | |
| 5 | university_hall | 1 | |
| 6 | hovde_hall | 1 | |
| 7 | electrical_engineering | 1 | |
| 8 | potter_engineering | 1 | |
| 9 | stanley_coulter_hall | 1 | |
| 10 | lambertus_hall | 1 | |
| 11 | beering_hall | 1 | |
| 12 | materials_science_and_electrical_engineering_msee | queued | |
| 14 | massing_forney_hall_of_chemical_engineering_frny_d94ba3a | queued | |
| 15 | dudley_hall | queued | |
| 16 | stewart_center | queued | |
| 17 | armory | queued | |
| 18 | neil_armstrong_hall | queued | Rossen's r1–r8 from `origin/second-pass-rossen-1-30` |
| 19 | massing_stone_hall_ston_d3f479a | queued | |
| 20 | knoy_hall | queued | |
| 25 | class_of_1950 | queued | |
| 26 | lawson_hall | queued | |
| 27 | massing_grissom_hall_01fd0e0 | queued | |
| 28 | hicks_library | queued | |
| 29 | massing_schleman_hall_schm_ad4b05b | queued | Arjav's unmerged first pass, as a reference only |
| 30 | math_sciences | queued | |
| 31 | massing_union_club_hotel_0d22460 | queued | |
| 32 | physics_building | queued | Rossen's research start from `origin/codex/physics-exterior-second-pass` |
| 33 | massing_hampton_hall_of_civil_engineering_hamp_9715f0e | queued | |
| 35 | massing_wang_hall_wang_0dac5ab | queued | |
| 37 | heine_pharmacy | queued | |
| 38 | agricultural_administration_building | queued | |

Results are added here as buildings are accepted.

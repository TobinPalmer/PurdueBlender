# HANDOFF: Purdue Graduate Student Center (massing_purdue_graduate_student_center_af9c5c7)

Rank 42, Rossen second-pass next30 batch. Exterior-only mode (brief 1.6), split research mode (1.7),
worker mindset (1.8). Modeler: Opus conversation 7e5fb402-7a31-4153-a328-aa02751863af. Research lead
(Gemini): 138fff30-2476-4c49-8c87-9969b5edd67b. Coordinator: caedf53d-cd98-484b-9f9e-864ecb70a98c.
Work lands on master via the coordinator (no per-building branch); commit only through git_sync.

## State (2026-12-07 20:10 EST)

- Baseline: first-pass asset sha256 f3133fc447a1d9cc29db970dd286e417ac08b9ced6cdcb07c031bba1d878b25b,
  fresh-open check passed (`baseline_next30/fresh_open_check.json`). Exact copy kept at
  `cache/massing_purdue_graduate_student_center_af9c5c7/assets/baseline_f3133fc447a1.blend`
  (cache dir is outside the repo, next to the working copy).
- Main Blender lane (2 tickets, re-queued again after the 00:53Z restart, queue 18 and 20 of 20 at
  20:07 EST):
  1. r01 job = `tools/pgsc_job.py` with spec `cache/.../tmp/dev_spec.json`: build r01 into the
     official asset path (report `r01/build_report.json`), official 13-view sp_render into `r01/`,
     pgsc_views close-ups + matched views (photo light) into `r01/comparisons/`.
  2. Baseline 13-view sp_render of the cached baseline copy into `baseline_next30/`.
- Builder: `modular/buildings/build_massing_purdue_graduate_student_center_af9c5c7_second_pass.py`
  (`-- --out <abs .blend> --rev rNN --report <abs json>`). Layout revised to the photo evidence
  (see `modeler_notes.md`): pier 0.914 m, Pier 2 / step wall at u -2.39 (GIS step -4.61),
  lobby corner -7.50, grid 2.76 m, windows 9C at -0.69 and 4.21, sign -9.40 + 5.29 m.
  Commit 9acc3f8c added the dark brown steel band underside (REF-02) and two precast benches at
  the storefront (REF-01/REF-02); evidence crops in `evidence/`. At 19:45 EST (job still queued)
  the Bay 2 long bench and two bowl planters were added (REF-01; see modeler_notes and
  change_log), so r01 includes them. Offline mock geometry test passes (19 objects, bounds
  unchanged inside the manifest, z 0..4.0585, no new overlaps):
  `python cache/.../scripts/mock_geom_test.py <builder> <abs png> [<repo root if builder copied>]`.
- Research: dossier and research answers in
  `research/second_pass/buildings/massing_purdue_graduate_student_center_af9c5c7/`; the lead's
  RESEARCH UPDATE 5346f823 independently moved Pier 2 to -2.66; RESEARCH ANSWER 3 (ceba6992,
  REF-14) then confirmed pier 0.914, grid 2.76 / corner -7.50 and Pier 2 at -2.39 (VP -347.6 px).
- Compare sheets: `python cache/.../scripts/compare.py <render> <ref> <out.jpg> [x0 y0 x1 y1]`.
- `change_log.md` drafted for r01 (baseline description, all r01 changes, deviations, interior
  note); fill in sha / fresh-open / review lines after the build. Reviewer prompt template (brief
  section 10 fields, rule 1 skill line, threshold fields): `cache/.../tmp/reviewer_prompt_template.md`.

## Next steps

1. When the r01 job finishes: build report, renders, express-lane fresh-open check on the new
   asset, copies `cache/assets/r01_<sha12>.blend` + builder `_second_pass_r01.py`, change_log.md,
   render_meta, before/after sheet vs the baseline renders, commit. `python cache/.../scripts/
   post_rev.py r01` does the SHA checks, cache copy, builder freeze, contact sheets and
   render_meta.json in one go.
2. Spawn the primary reviewer for r01 (brief section 10 rules; exterior-only).
3. Baseline render: contact sheet, commit.

## Open findings

- GIS step deviation (u -4.61 -> -2.39) and 3-4 % compression of photo positions to the GIS span:
  must go into change_log.md and TODO_handoff.md.

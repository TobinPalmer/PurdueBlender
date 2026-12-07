# lawson_hall: pending shell work

Written by the lawson_hall agent (conversation fb59ef2e-8bc2-491e-aef0-28f4f892c1a6). The harness permission gate blocked
run_command at 06:28-06:47Z and again at 06:55Z (the coordinator is asking the user to approve real commands).
Run every command from
`C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30`.

## Uncommitted (nothing of lawson_hall has been committed yet)

- `audit/lawson_hall/second_pass/status.json`, `HANDOFF.md`, this file
- `audit/lawson_hall/second_pass/baseline_next30/fresh_open_baseline.json` (baseline reopen check; it was run with root
  name `AssetRoot` by mistake, so `root_present` reads false. The real root is `AssetRoot_lawson_hall`. Re-run below.)
- `audit/lawson_hall/second_pass/tools/{contact_sheet,commons_search,commons_geo,deep_inspect}.py`
- Cache (outside git, done before the gate): `cache/lawson_hall/assets/base_7a190341cef8.blend` (SHA verified).

## Commands needed once the shell returns, in order

1. `python audit/second_pass_rossen_next30/tools/git_sync.py --building lawson_hall --sync-only`
2. Baseline reopen check with the right root:
   `python audit/second_pass_rossen_next30/tools/run_blender.py --building lawson_hall -- modular/buildings/lawson_hall.blend --python audit/second_pass_rossen_next30/tools/fresh_open_check.py -- Asset_lawson_hall Building_lawson_hall AssetRoot_lawson_hall C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30\audit\lawson_hall\second_pass\baseline_next30\fresh_open_baseline.json`
3. Baseline render (13 views, about 10 min, background):
   `python audit/second_pass_rossen_next30/tools/run_blender.py --building lawson_hall -- --python scripts/second_pass/sp_render.py -- modular/buildings/lawson_hall.blend C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30\audit\lawson_hall\second_pass\baseline_next30\renders --collection Asset_lawson_hall`
4. Contact sheet of the baseline renders (`tools/contact_sheet.py out.jpg width cols imgs...`).
5. Commit: `python audit/second_pass_rossen_next30/tools/git_sync.py --building lawson_hall -m "lawson_hall baseline: fresh-open check, 13-view baseline renders, status, handoff"`
6. Research downloads: Purdue News 2006 photos (`https://www.purdue.edu/uns/images/+2006/kurz-lawsontour.jpg`,
   `lawson-lobby.jpg`, `lawsons-sculpture.jpg`), the Gibraltar Design project page, the Flickr lead (Tim_1522), the
   Purdue CS 2005/2006 building-update and dedication pages, Esri tiles of the roof, LiDAR roof levels.
7. r01 builder (`modular/buildings/second_pass/build_lawson_hall_second_pass.py`), then save, reopen, render, commit and
   the first primary review.

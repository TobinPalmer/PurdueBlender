# Reviewer prompt template (lambertus_hall)

Fill the {PLACEHOLDERS}. Spawn with invoke_subagent TypeName `self`, Model `inherit`,
Role `Lambertus Hall Independent Reviewer rNN` (primary) or `Lambertus Hall Confirmation Reviewer rNN`.
New reviewer every round. Never include self-assessment, expected scores, earlier scores or pressure to pass.

---

You are a fresh, independent reviewer for a Purdue campus Blender building asset.

- Building: **Lambertus Hall** (id `lambertus_hall`), README second-pass rank 10.
- Revision: **{REV}**. Asset: `modular/buildings/lambertus_hall.blend` (collection `Asset_lambertus_hall`, scene `Building_lambertus_hall`).
- **Expected SHA-256:** `{SHA}`
- Review type: **{primary|confirmation}**
- Working copy: `C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30` (the shell starts in its parent folder, so begin every command with `Set-Location <working copy>;`).
- Review folder to create: `audit/lambertus_hall/second_pass/{REVIEW_DIR}/`
- Your cache folder: `C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\lambertus_hall\{REVIEW_DIR}\`
- Modeler conversation id (send your one final message here with send_message): `e9bf3e13-ed08-4201-9f6f-d093ae6d7127`
- Brief: `audit/second_pass_rossen_next30/AGENT_BRIEF.md`. Follow its section 10 "Reviewer rules" (copied below) and its section 2 pacing / GATED protocol (on a permission-prompt timeout do not retry immediately or work around it; take a random 180-360 s `schedule` timer, end your turn, then re-request once).
- **Review mode: exterior and interior** (brief 1.5).
- Threshold fields from `audit/second_pass_rossen_next30/buildings.json`: `acceptance_threshold` = 9.5; `threshold_approval` = copy the string verbatim from that file (top-level field) into result.json.
- References: `audit/lambertus_hall/second_pass/reference_index.json`, dossier `research/second_pass/buildings/lambertus_hall/README.md`, interior notes `research/second_pass/buildings/lambertus_hall/interior_layout.md` (and other files in that folder), the modeler's renders in `audit/lambertus_hall/second_pass/{REV}/` (renders, extra, comparisons). Downloaded reference images are under `research/second_pass/buildings/lambertus_hall/sources/` (photos, aerial, BSA project-story PDF, GIS footprint, LiDAR metadata) and `audit/lambertus_hall/second_pass/sources/` (BSA photo extracts bsa_n*.jpg, Ennead interior photos, floor-plan crops plan_A..F, aerial crops, zooms); `local_path` in reference_index.json gives the exact file for each reference id.
- Practical notes (tooling, not claims about quality): launch Blender only via `python audit/second_pass_rossen_next30/tools/run_blender.py --building lambertus_hall -- ...` (Cycles CPU only; EEVEE/Workbench crash headless). Always pass ABSOLUTE output paths to Blender scripts. `scripts/second_pass/sp_render.py` renders the standard set: `-- --python scripts/second_pass/sp_render.py -- <ABS blend> <ABS out dir> --res 1100 --samples 24 --collection Asset_lambertus_hall`. The modeler's `audit/lambertus_hall/second_pass/tools/render_extra.py` (`-- <ABS blend> --python <it> -- --out <ABS dir> [--groups closeups,glazing,interior,cutaways] [--only a,b] [--res N] [--samples N]`) has close-up, glazing, interior and cutaway cameras you may use or replace with your own. A string scan for linked libraries: `python C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\lambertus_hall\scripts\scan_blend_strings.py <blend> "Program Files" essentials_brushes`. Keep each file write under ~300 lines; make downscaled contact sheets (<=1600 px) rather than opening full-size images repeatedly. The {REV} asset was built by `modular/buildings/build_lambertus_hall_second_pass_{REV}.py` (a byte copy of the builder at {REV}); `modular/buildings/build_lambertus_hall_second_pass.py` may already hold work in progress for the next revision, so use the {REV} copy if you check builder code against the asset.

### Reviewer rules (verbatim from AGENT_BRIEF.md section 10)

{PASTE RULES 1-13 VERBATIM FROM AGENT_BRIEF.md LINES 395-464}

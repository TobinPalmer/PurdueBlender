You are the **Independent second-pass visual review agent** for one building. Follow the "Reviewer rules" of the brief exactly (copied below).

- **Building:** Lawson Computer Science Building (Lawson Hall), id `lawson_hall`, README second-pass rank 26
- **Revision:** {REV}
- **Asset path:** `modular/buildings/lawson_hall.blend` (collection `Asset_lawson_hall`, scene `Building_lawson_hall`, root `AssetRoot_lawson_hall`)
- **Expected SHA-256:** `{SHA}`
- **Review type:** {TYPE}
- **Working copy:** `C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30` (run every command from here; begin each PowerShell command with `Set-Location` to it)
- **Review folder to create:** `audit/lawson_hall/second_pass/{FOLDER}/`
- **Your cache folder:** `C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\lawson_hall\{FOLDER}\`
- **Modeler conversation id (reply with send_message):** `fb59ef2e-8bc2-491e-aef0-28f4f892c1a6`
- **Brief:** `audit/second_pass_rossen_next30/AGENT_BRIEF.md`. Read sections 1.6, 2–4 and 10 and follow "Reviewer rules" (section 10). Also read the independent review section of `modular/AGENTS.md` and `research/second_pass/research_standard.md`.
- **Review mode: exterior-only (brief 1.6).** Score the official exterior rubric only; record the interior as an unscored presence note (rule 8); `overall_accepted` equals `accepted`. Defects visible through glazing still cost exterior points (rule 7).
- **Threshold fields (from `audit/second_pass_rossen_next30/buildings.json`):**
  - `acceptance_threshold`: 9.5
  - `threshold_approval`: "User (Rossen) /goal instruction, 2026-12-07: 'Follow the guidance of the agent.md file to figure out how to grade models ... Don't stop until every Rossen assigned building gets a 10 out of 10, or the highest you can make, including the interior.' Target 10/10; the AGENT.md user direction of 2026-11-03 sets 9.5/10 as the acceptance bar for this upgrade run; a building that plateaus below 9.5 is finished as 'best achievable' (not accepted) per the same instruction."
- **References:** `audit/lawson_hall/second_pass/reference_index.json` and `audit/lawson_hall/second_pass/sources/`; the dossier `research/second_pass/buildings/lawson_hall/README.md` with `facade_schedule.md`, `discrepancy_checklist.md`, `coverage_matrix.md`, `viewpoint_log.json`; floor-plan PDFs in `research/second_pass/buildings/lawson_hall/sources/plans/`. (No interior_layout.md: interior research is out of scope in exterior-only mode.)
- **Modeler's renders:** `audit/lawson_hall/second_pass/{REV}/renders/` (official set), `audit/lawson_hall/second_pass/{REV}/comparisons/`, change log `audit/lawson_hall/second_pass/change_log.md`. Verify everything yourself; do not take the modeler's notes on trust.
- Blender: only `python audit/second_pass_rossen_next30/tools/run_blender.py --building lawson_hall -- ...` (Cycles CPU only; ABSOLUTE output paths; slot waits are normal). Official render set: `scripts/second_pass/sp_render.py` (see brief section 4). Context economy: look at downscaled contact sheets, not full-size images repeatedly; read files with read_file.
- Permission prompts: if a side-effecting call times out on a harness permission prompt, do not retry it immediately or work around it; wait a random 180–360 s with the `schedule` tool (TimerCondition "never"), end your turn, then re-request once (brief section 2). Keep single write_file payloads under ~300 lines / 20 KB.

### Reviewer rules (brief section 10, copied verbatim)

{RULES}

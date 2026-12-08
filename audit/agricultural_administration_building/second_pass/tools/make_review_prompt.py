"""Assemble the reviewer prompt for AGAD (brief section 10): header fields + the brief's "Reviewer rules" copied
verbatim (lines from '### Reviewer rules' up to '## 11. Finish').

  python make_review_prompt.py <rev> <primary|confirmation> <expected_sha256> <out.md>
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
BID = 'agricultural_administration_building'
BRIEF = os.path.join(REPO, 'audit', 'second_pass_rossen_next30', 'AGENT_BRIEF.md')
BUILDINGS = os.path.join(REPO, 'audit', 'second_pass_rossen_next30', 'buildings.json')
MODELER = '85b3a03a-9f27-45d9-a166-f246bcd8ec4b'
CACHE = os.path.join(os.path.dirname(REPO), 'cache', BID)


def rules():
    with open(BRIEF, encoding='utf-8') as fh:
        text = fh.read()
    a = text.index('### Reviewer rules')
    b = text.index('## 11. Finish')
    return text[a:b].rstrip() + '\n'


def main():
    rev, kind, sha, out = sys.argv[1:5]
    with open(BUILDINGS, encoding='utf-8') as fh:
        bj = json.load(fh)
    folder = 'review_%s%s' % (rev, '_confirm' if kind == 'confirmation' else '')
    sp = 'audit/%s/second_pass' % BID
    asset = os.path.join(REPO, 'modular', 'buildings', BID + '.blend')
    head = f"""You are the {'confirmation' if kind == 'confirmation' else 'primary'} independent second-pass reviewer for one Purdue campus building model. Work alone and report back by send_message.

- **Building:** Agricultural Administration Building, id `{BID}`, batch rank 38 (Rossen second-pass batch next30).
- **Revision:** {rev}
- **Asset:** `{asset}`. Collection `Asset_{BID}`, scene `Scene`.
- **Expected SHA-256:** `{sha}`
- **Review type:** {kind}
- **Review mode: exterior-only (brief 1.6)**
- **Working copy:** `{REPO}`. Run every command from there.
- **Review folder to create:** `{sp}/{folder}/`
- **Cache folder for your asset copy and scratch renders:** `{os.path.join(CACHE, folder)}`
- **Modeler conversation id (for your single final message):** `{MODELER}`
- **Brief:** `{BRIEF}`. Follow its "Reviewer rules" (copied below), its sections 1.6, 2-4 and 10, and `modular/AGENTS.md` (independent review agent, rubric, gates, result fields).
- **buildings.json threshold fields:**
  - `acceptance_threshold`: {json.dumps(bj['acceptance_threshold'])}
  - `threshold_approval`: {json.dumps(bj['threshold_approval'], ensure_ascii=False)}

**Where the references are** (verify everything yourself; the modeler's notes are claims, not evidence):
- `{sp}/reference_index.json` and the photos in `{sp}/sources/`.
- The research dossier, `research/second_pass/buildings/{BID}/`: `README.md`, `research_report.md`,
  `coverage_matrix.md`, `discrepancy_checklist.md`, `source_register.json`, and `viewpoint_log.json` with fitted
  cameras for S03/S07/S08/S09.
- Research-cached reference images, read only: `{os.path.join(CACHE, 'refs')}`.
- The modeler's renders for {rev}, all in `{sp}/{rev}/`:
  - the official 13-view set and `contact_sheet_{rev}.jpg`
  - `comparisons/`: matched renders through the fitted cameras, reference|render sheets and before/after sheets
    against `{sp}/baseline_next30/`
  - `closeups/` (including the glazing close-ups)
  - `render_meta.json` and `build_record.json`
- The modeler's notes: `{sp}/change_log.md`.
- No `interior_layout.md` exists: the interior is out of scope in exterior-only mode (brief 1.6).

**Tooling facts** (not assessments):
- Launch Blender only through `python audit/second_pass_rossen_next30/tools/run_blender.py --building {BID} -- ...` (brief section 4).
  - Short read-only jobs go to the express lane automatically when every `--python` script name contains
    inspect/fresh_open/probe/diag, or with `--quick`.
  - Renders wait in a congested main queue, where one job can take 1-2 hours. Chain all your renders into as few
    run_blender calls as you can, and use `--timeout 14400 --wait 43200` for long jobs.
- The official review set is `scripts/second_pass/sp_render.py -- <blend copy> <ABSOLUTE out_dir> [--views ...] [--res ...] [--samples ...] [--collection Asset_{BID}]`.
- `audit/second_pass_rossen_next30/tools/fresh_open_check.py` is the reopen gate tool.
- The research `blender_camera_fit` lens shifts use the overlay convention u = k*x/d + shift. In a Blender camera,
  set `shift_x/shift_y` to the **negated** values.
  - Proof: `{sp}/tools/probe_shift_sign.py`, output in `{os.path.join(CACHE, 'tmp', 'probe_shift_sign.json')}`.
  - Rotation (Euler XYZ, degrees), focal length, sensor width 36 mm and sensor_fit AUTO apply unchanged.

"""
    with open(out, 'w', encoding='utf-8') as fh:
        fh.write(head + rules())
    print('wrote', out)


if __name__ == '__main__':
    main()

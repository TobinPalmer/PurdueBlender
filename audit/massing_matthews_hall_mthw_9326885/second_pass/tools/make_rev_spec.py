"""Write the one-Blender-call chain spec for a revision (build -> reopen check -> 13 views -> close-ups).

  python make_rev_spec.py <rev> [--no-build] [--cutaways] [--views <abs views.json>]

Writes audit/<id>/second_pass/<rev>/chain_spec.json for tools/chain.py and prints the run_blender command.
Steps: (1) second-pass builder on the real asset (skipped with --no-build); (2) reopen the saved asset and run
the batch fresh_open_check.py (gates evidence for the exact SHA, after the last save); (3) sp_render.py, all 13
standard views; (4) views_extra.py close-ups / photo-matched cameras (tools/views_rev.json by default);
(5) optional cutaways.py section renders (interior status).
"""
import argparse
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..')).replace('\\', '/')
BID = 'massing_matthews_hall_mthw_9326885'
COLL = 'Asset_' + BID
SCENE = 'Building_' + BID
ASSET = REPO + '/modular/buildings/' + BID + '.blend'
BUILDER = REPO + '/modular/buildings/second_pass/build_' + BID + '_second_pass.py'
SP = REPO + '/audit/' + BID + '/second_pass'
TOOLS = SP + '/tools'
BATCH = REPO + '/audit/second_pass_rossen_next30/tools'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('rev')
    ap.add_argument('--no-build', action='store_true')
    ap.add_argument('--cutaways', action='store_true')
    ap.add_argument('--views', default=TOOLS + '/views_rev.json')
    a = ap.parse_args()
    out = SP + '/' + a.rev
    os.makedirs(out, exist_ok=True)
    steps = []
    if not a.no_build:
        steps.append({'script': BUILDER, 'argv': [], 'open': None})
    steps.append({'script': BATCH + '/fresh_open_check.py',
                  'argv': [COLL, SCENE, 'AssetRoot', out + '/fresh_open.json', 'Matthews Hall (MTHW)'], 'open': ASSET})
    steps.append({'script': REPO + '/scripts/second_pass/sp_render.py', 'argv': [ASSET, out, '--collection', COLL],
                  'open': None})
    steps.append({'script': TOOLS + '/views_extra.py', 'argv': [ASSET, out + '/closeups', COLL, a.views], 'open': None})
    if a.cutaways:
        steps.append({'script': TOOLS + '/cutaways.py', 'argv': [ASSET, out + '/cutaways', COLL], 'open': None})
    spec = out + '/chain_spec.json'
    with open(spec, 'w', encoding='utf-8') as f:
        json.dump({'steps': steps}, f, indent=1)
    print('wrote', spec)
    print('python audit/second_pass_rossen_next30/tools/run_blender.py --building %s --tail 40 -- --python "%s" -- "%s"'
          % (BID, TOOLS + '/chain.py', spec))


if __name__ == '__main__':
    main()

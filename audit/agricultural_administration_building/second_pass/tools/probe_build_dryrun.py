"""Express-lane dry run of the AGAD second-pass builder: builds everything in memory, never saves.

    python audit/second_pass_rossen_next30/tools/run_blender.py --building agricultural_administration_building -- \
        --python audit/agricultural_administration_building/second_pass/tools/probe_build_dryrun.py -- <abs out.json>
"""
import importlib.util
import json
import os
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
BUILDER = os.path.join(REPO, 'modular', 'buildings', 'build_agricultural_administration_building_second_pass.py')
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else None

t0 = time.time()
res = {'builder': BUILDER, 'ok': False}
try:
    spec = importlib.util.spec_from_file_location('agad_builder_probe', BUILDER)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    res['summary'] = mod.main(save=False)
    res['ok'] = True
except Exception:
    res['error'] = traceback.format_exc()
    print(res['error'])
res['seconds'] = round(time.time() - t0, 1)
print('PROBE_DRYRUN ok=%s seconds=%s' % (res['ok'], res['seconds']))
if OUT:
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as fh:
        json.dump(res, fh, indent=1, sort_keys=True, default=str)

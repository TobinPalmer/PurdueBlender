"""MSEE second pass: one Blender session = builder (saves the asset) + msee_views inspection renders.

Why: each run_blender.py main-queue call waits behind the shared queue, so the build and the
inspection renders share one slot. The views part re-opens the SAVED asset from disk
(msee_views.py calls wm.open_mainfile) and never saves. Official sets still use the stock
scripts/second_pass/sp_render.py in a separate call.

Usage (main queue):
  python audit/second_pass_rossen_next30/tools/run_blender.py --building materials_science_and_electrical_engineering_msee
      --timeout 3300 -- <r00 base.blend> --python <this file> --
      <out.blend> <builder_log.json> <rev> <views_out_dir> <only,csv> <res> <samples> <int_samples>

Stops (exit 3) before rendering if the builder log reports a below-grade warning or z_min < -0.021.
The build step goes through msee_ensure_build.ensure(): it reuses a valid build that another job already
made (same rules as there) and holds build.lock while building, so two jobs never build at once.
Views render in PRIORITY order, so a timeout cuts the least important ones.
"""
import calendar
import json
import os
import runpy
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
WC = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
BID = 'materials_science_and_electrical_engineering_msee'
BUILDER = os.path.join(WC, 'modular', 'buildings', 'build_%s_second_pass.py' % BID)
VIEWS = os.path.join(HERE, 'msee_views.py')
T0_R02 = calendar.timegm((2026, 12, 7, 18, 9, 0, 0, 0, 0))  # r02 build window start (UTC)
PRIORITY = ['e_NE', 'm_WANG_NE', 'i_ne_vestibule', 'i_lobby', 'p_1F', 'i_stair_1s04', 'i_sw_vestibules',
            'x_ne_entrance', 'i_atrium_arch', 'm_ECE2019_BROWN', 'i_brown', 'i_cafe', 'i_lobby_axis',
            'i_atrium_ne', 'x_ne_portal_glazing', 'x_roof_oblique']


def main():
    argv = sys.argv[sys.argv.index('--') + 1:]
    out, blog, rev, vout, only, res, smp, ismp = argv
    exe = sys.argv[0]
    sys.path.insert(0, HERE)
    import msee_ensure_build
    msee_ensure_build.ensure(out, blog, rev, float(os.environ.get('MSEE_T0', T0_R02)), base=None)
    names = [v for v in only.split(',') if v]
    names.sort(key=lambda v: PRIORITY.index(v) if v in PRIORITY else len(PRIORITY))
    only = ','.join(names)
    with open(blog, encoding='utf-8') as fh:
        log = json.load(fh)
    zmin = log.get('stats', {}).get('z_min')
    bad = [w for w in log.get('warnings', []) if 'below grade' in w]
    print('MSEE2 wrapper: z_min', zmin, 'warnings', log.get('warnings'))
    if bad or zmin is None or zmin < -0.021:
        print('MSEE2 wrapper: ABORT before renders (below-grade geometry)')
        sys.exit(3)
    sys.argv = [exe, '--', out, vout, '--only', only, '--res', res, '--samples', smp,
                '--int-samples', ismp]
    runpy.run_path(VIEWS, run_name='__main__')
    print('MSEE2 wrapper: views done')


main()

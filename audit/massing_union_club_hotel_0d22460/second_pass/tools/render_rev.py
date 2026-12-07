"""One Blender session: the standard 13-view sp_render set, then the matched-camera views.

usage (via run_blender.py, no .blend before --python):
  -- --python audit/massing_union_club_hotel_0d22460/second_pass/tools/render_rev.py --
     <asset.blend> <ABS out_dir> [--res 1100] [--samples 24] [--match-res 1400] [--match-samples 16]
     [--views a,b] [--match-views a,b] [--no-match]
Writes the sp_render outputs to <out_dir> and the matched views to <out_dir>/match.
"""
import argparse
import importlib.util
import os
import runpy
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
COL = 'Asset_massing_union_club_hotel_0d22460'

i = sys.argv.index('--')
base, argv = sys.argv[:i + 1], sys.argv[i + 1:]
ap = argparse.ArgumentParser()
ap.add_argument('blend')
ap.add_argument('out')
ap.add_argument('--res', default='1100')
ap.add_argument('--samples', default='24')
ap.add_argument('--match-res', default='1400')
ap.add_argument('--match-samples', default='16')
ap.add_argument('--views', default='')
ap.add_argument('--match-views', default='')
ap.add_argument('--no-match', action='store_true')
a = ap.parse_args(argv)

spec = importlib.util.spec_from_file_location(
    'sp_render_mod', os.path.join(REPO, 'scripts', 'second_pass', 'sp_render.py'))
sp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sp)

sys.argv = base + [a.blend, a.out, '--res', a.res, '--samples', a.samples, '--collection', COL]
if a.views:
    sys.argv += ['--views', a.views]
sp.main()
print('SP_RENDER DONE')

if not a.no_match:
    sys.argv = base + [os.path.join(a.out, 'match'), '--res', a.match_res, '--samples', a.match_samples]
    if a.match_views:
        sys.argv += ['--views', a.match_views]
    runpy.run_path(os.path.join(HERE, 'match_render.py'), run_name='match_render')
    print('MATCH DONE')

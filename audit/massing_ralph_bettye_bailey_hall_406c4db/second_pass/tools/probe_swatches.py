"""Express-lane dry run of tools/render_swatches.py: builds the swatch scene in memory, checks the camera
directions and the panel boxes, writes swatches.json and renders nothing (never saves a .blend).

run_blender.py --building massing_ralph_bettye_bailey_hall_406c4db -- --python <this> -- <spec.json> <abs out_dir>
"""
import os
import runpy
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[sys.argv.index('--') + 1:]
sys.argv = [sys.argv[0], '--'] + args + ['--dry']
runpy.run_path(os.path.join(HERE, 'render_swatches.py'), run_name='__main__')

"""Run several existing batch tools in ONE Blender process, to save Blender-queue waits.

Usage (through run_blender.py, which adds -b --factory-startup):
  run_blender.py --building <id> -- --python <abs>/chain.py -- <abs spec.json>

spec.json: {"steps": [{"script": "<abs .py>", "argv": [...], "open": "<abs .blend>" | null}, ...]}
For each step: optionally reopen a .blend from disk (bpy.ops.wm.open_mainfile), then run the
script unchanged with sys.argv = ['blender', '--', *argv] and __name__ == '__main__'.
A failing step raises, so run_blender reports a non-zero exit (no silent fallback).
"""
import json
import runpy
import sys

import bpy

spec_path = sys.argv[sys.argv.index('--') + 1]
with open(spec_path, encoding='utf-8-sig') as f:   # PowerShell 5.1 writes a UTF-8 BOM
    spec = json.load(f)

for k, st in enumerate(spec['steps']):
    if st.get('open'):
        bpy.ops.wm.open_mainfile(filepath=st['open'])
        print('CHAIN reopened', bpy.data.filepath, flush=True)
    sys.argv = ['blender', '--'] + [str(x) for x in st.get('argv', [])]
    print('CHAIN step %d: %s %s' % (k, st['script'], sys.argv[2:]), flush=True)
    runpy.run_path(st['script'], run_name='__main__')
    print('CHAIN step %d done' % k, flush=True)
print('CHAIN all %d steps done' % len(spec['steps']), flush=True)

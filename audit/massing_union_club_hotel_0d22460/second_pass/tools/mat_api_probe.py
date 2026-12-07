"""Express-lane diagnostic for massing_union_club_hotel_0d22460 (no geometry, never saves a file).

Builds the builder's material set (lib.setup_materials) in a factory-startup session and reports
the node wiring: what feeds Base Color / Roughness / Normal on each Principled BSDF, the Brick
Texture settings, and any node whose outputs feed nothing (a sign of a mis-wired link).

run through run_blender.py (express lane picks itself from the 'probe' in the name):
  python audit/second_pass_rossen_next30/tools/run_blender.py --building massing_union_club_hotel_0d22460 \
      -- --python audit/massing_union_club_hotel_0d22460/second_pass/tools/mat_api_probe.py -- <out.json>
"""
import importlib.util
import json
import os
import sys
import types

import bpy

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
if len(argv) != 1 or not os.path.isabs(argv[0]):
    raise SystemExit('usage: ... -- <absolute out.json>')
OUT = argv[0]

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..'))
LIB = os.path.join(REPO, 'modular', 'buildings', 'second_pass', 'build_massing_union_club_hotel_0d22460_lib.py')
spec = importlib.util.spec_from_file_location('uch_lib_probe', LIB)
lib = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lib)

A = types.SimpleNamespace(prefix='UCHPROBE', mats={})
mats = lib.setup_materials(A)


def val(s):
    v = getattr(s, 'default_value', None)
    if v is None:
        return None
    try:
        return [round(float(x), 4) for x in v]
    except TypeError:
        return round(float(v), 4) if isinstance(v, (int, float)) else str(v)


def feed(sock):
    if not sock.is_linked:
        return {'default': val(sock)}
    lk = sock.links[0]
    return {'from': lk.from_node.bl_idname, 'node': lk.from_node.name, 'socket': lk.from_socket.identifier}


report = {'blender': bpy.app.version_string, 'lib': LIB, 'materials': {}}
problems = []
for key, m in mats.items():
    nt = m.node_tree
    e = {'name': m.name, 'nodes': len(nt.nodes), 'links': len(nt.links)}
    outs = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL']
    if not outs or not outs[0].inputs['Surface'].is_linked:
        problems.append('%s: material output Surface not linked' % key)
    bs = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED']
    if bs:
        b = bs[0]
        e['base_color'] = feed(b.inputs['Base Color'])
        e['roughness'] = feed(b.inputs['Roughness'])
        e['normal'] = feed(b.inputs['Normal'])
    e['bricks'] = [{'offset': round(n.offset, 3), 'offset_frequency': n.offset_frequency,
                    'squash': round(n.squash, 3), 'squash_frequency': n.squash_frequency,
                    'inputs': {s.identifier: (feed(s) if s.is_linked else val(s)) for s in n.inputs}}
                   for n in nt.nodes if n.bl_idname == 'ShaderNodeTexBrick']
    e['math'] = [{'node': n.name, 'op': n.operation,
                  'inputs': [feed(s) for s in n.inputs if s.enabled]}
                 for n in nt.nodes if n.bl_idname == 'ShaderNodeMath']
    dangling = [n.name for n in nt.nodes
                if n.type != 'OUTPUT_MATERIAL' and n.outputs and not any(o.is_linked for o in n.outputs)]
    e['dangling'] = dangling
    if dangling:
        problems.append('%s: nodes feeding nothing: %s' % (key, dangling))
    report['materials'][key] = e

for key in ('brick', 'brick55', 'slate', 'roof', 'glass', 'carved'):
    bc = report['materials'][key].get('base_color', {})
    if 'from' not in bc:
        problems.append('%s: Base Color is not driven by a node (%s)' % (key, bc))

report['problems'] = problems
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, 'w', encoding='utf-8') as f:
    json.dump(report, f, indent=1)
print('MAT_PROBE materials=%d problems=%d -> %s' % (len(mats), len(problems), OUT))
for p in problems:
    print('MAT_PROBE PROBLEM', p)

"""Validate the sweep's wall targets on the saved libraries, without saving.

Run with Blender from the repository root. For a subset pass -- ID ...
The 54 samples test the area in front of a fixture, not a full player path.
"""
import hashlib
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector

specs = json.loads(Path('scripts/photo_upgrades/sweep8.json').read_bytes())
libraries = json.loads(Path('game/interactions.json').read_bytes())['libraries']
ids = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else specs
up = Vector((0, 0, 1))
for rank in ids:
    spec = specs[rank]
    path = Path(spec['asset']).resolve()
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    record = libraries[spec['asset']]
    assert digest == record['sha256'], path
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    scene = bpy.context.scene
    graph = bpy.context.evaluated_depsgraph_get()
    key = path.stem+'/wall/'+spec['kind']
    item, = [r for r in record['objects'] if r.get('id') == key]
    obj = scene.objects[item['object']]
    assert obj['campus_id'] == key and obj['campus_action'] == item['action']
    assert obj.name in bpy.data.collections['Asset_'+path.stem].all_objects
    assert not bpy.data.libraries
    assert not [im for im in bpy.data.images if im.source == 'FILE' and not im.packed_file]
    for mesh in bpy.data.meshes:
        copy = mesh.copy()
        assert not copy.validate(), (rank, mesh.name)
        bpy.data.meshes.remove(copy)
    a, n = Vector(spec['anchor']), Vector(spec['normal'])
    assert (obj.matrix_world.translation-a).length < .001
    right = up.cross(n)
    for x in (-.35, 0, .35):
        for z in (-.16, 0, .16):
            eye = a + right*x + up*z + n*1.1
            assert scene.ray_cast(graph, eye, -n, distance=1.13)[4] == obj, (rank, x, z)
    for i in range(-4, 5):
        for j in range(8, 14):
            base = a + right*(i*.1) + n*(j*.1) - up*1.47
            assert scene.ray_cast(graph, base, -up, distance=.13)[0], (rank, i, j)
            assert not scene.ray_cast(graph, base, up, distance=1.97)[0], (rank, i, j)
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    print('PASS', rank, digest, '9 picks and 54 floor and clearance samples', flush=True)

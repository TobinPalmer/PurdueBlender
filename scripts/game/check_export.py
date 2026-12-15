"""Smoke-test authored interaction nodes through Blender's bundled glTF exporter."""
import json
from pathlib import Path
import struct
from tempfile import TemporaryDirectory

import bpy

root = Path(__file__).resolve().parents[2]
libraries = json.loads((root / 'game/interactions.json').read_bytes())['libraries']
total = 0
for path, record in libraries.items():
    targets = {o['id']: o for o in record['objects'] if 'id' in o}
    if not targets:
        continue
    bpy.ops.wm.open_mainfile(filepath=str(root / path), load_ui=False, use_scripts=False)
    bpy.ops.object.select_all(action='DESELECT')
    for item in targets.values():
        obj = bpy.context.scene.objects[item['object']]
        obj.select_set(True)
        assert obj['campus_id'] == item['id']
    with TemporaryDirectory() as tmp:
        glb = Path(tmp) / 'nodes.glb'
        bpy.ops.export_scene.gltf(filepath=str(glb), export_format='GLB', use_selection=True,
                                  export_extras=True, export_materials='NONE', export_yup=False)
        data = glb.read_bytes()
        magic, version, length, size, chunk = struct.unpack_from('<4sIII4s', data)
        assert (magic, version, length, chunk) == (b'glTF', 2, len(data), b'JSON')
        nodes = json.loads(data[20:20+size])['nodes']
        found = set()
        for node in nodes:
            extras = node.get('extras', {})
            if 'campus_id' not in extras:
                continue
            key = extras['campus_id']
            assert key not in found
            found.add(key)
            for prop in ('role', 'action', 'axis', 'open_deg', 'midi_note'):
                assert extras.get('campus_' + prop) == targets[key].get(prop), (key, prop)
            if targets[key]['action'] in {'swing', 'score', 'sit', 'play_note'}:
                assert 'mesh' in node
                assert all(abs(x-y) < .0001 for x, y in zip(node['translation'], targets[key]['pivot']))
        assert set(targets) == found, path
        total += len(found)
assert total > 0
print('Verified glTF extras for', total, 'authored nodes')

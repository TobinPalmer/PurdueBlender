"""Check the Slayter grand from above, with the standalone stage library open."""
import bpy
from mathutils import Vector

scene = bpy.context.scene
graph = bpy.context.evaluated_depsgraph_get()
keys = [o for o in scene.objects if o.get('campus_role') == 'piano_key']
assert len(keys) == 88
keys.sort(key=lambda k: k['campus_midi_note'])
across = (keys[-1].location - keys[0].location).normalized()
forward = Vector((across.y, -across.x, 0))
for midi, key in enumerate(keys, start=21):
    assert key['campus_midi_note'] == midi and key['campus_action'] == 'play_note'
    black = midi % 12 in (1, 3, 6, 8, 10)
    start = key.location + forward * (.05 if black else .13) + Vector((0,0,.1))
    hit = scene.ray_cast(graph, start, (0,0,-1), distance=.12)
    assert hit[4] == key, (midi, hit[4])
print('88 unobstructed key targets from A0 to C8')

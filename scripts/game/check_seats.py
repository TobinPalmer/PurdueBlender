"""Check BRNG 2280 against Purdue's seating chart, with Beering Hall open."""
import bpy
from mathutils import Vector

scene = bpy.context.scene
room = scene.objects['BRNG_Int_BRNG2280_Auditorium']
inverse = room.matrix_world.inverted()
prefix = 'beering_hall/2280/'
chairs = [o for o in scene.objects if o.get('campus_role') == 'seat'
          and o.get('campus_id', '').startswith(prefix)]
expected = {prefix + row + str(j+1) for row, size in zip('ABCDEFG', [8,14,16,20,22,26,24])
            for j in range(size)}
assert {o['campus_id'] for o in chairs} == expected and len(chairs) == len(expected)
for chair in chairs:
    assert chair['campus_action'] == 'sit'
    center = chair.matrix_world.translation
    forward = chair.matrix_world.to_quaternion() @ Vector((-1,0,0))
    toward_stage = Vector((-4.84121,-17.554728,center.z)) - center
    assert forward.dot(toward_stage.normalized()) > .999
    for x in (-.162,.162):
        for y in (-.167,.167):
            foot = chair.matrix_world @ Vector((x,y,-.475))
            hit, point, _, _ = room.ray_cast(
                inverse @ (foot+Vector((0,0,.06))), inverse.to_3x3() @ Vector((0,0,-1)), distance=.08)
            assert hit and abs(foot.z-(room.matrix_world @ point).z) < .002, chair.name
print('Verified 130 seat IDs, orientations and 520 floor contacts')

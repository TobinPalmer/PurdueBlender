"""Adjust the four clock silhouettes using the June 2024 Commons view."""
import hashlib
import sys
from pathlib import Path

import bpy
from mathutils import Vector

source, target = map(Path, sys.argv[-2:])
assert source.resolve() != target.resolve()
assert hashlib.sha256(source.read_bytes()).hexdigest() == (
    'a495d282652591b88afc87bcf67bb74f4c79822e84869cd614ffd407a72d3977'
)
bpy.ops.wm.open_mainfile(filepath=str(source), load_ui=False, use_scripts=False)


def lighten(mesh):
    # The original glyphs are groups of eight-vertex rectangular strokes.
    # Preserve each stem axis and endpoints. Keep the serifs wider than the stems.
    verts = list(mesh.vertices)
    assert len(verts) % 8 == 0
    for k in range(0, len(verts), 8):
        stroke = verts[k:k+8]
        along = stroke[2].co - stroke[0].co
        width = stroke[6].co - stroke[0].co
        assert abs(along.dot(width)) < 1e-5 and .013 < width.length < .033
        center = sum((v.co for v in stroke), Vector()) / 8
        normal = width.normalized()
        for v in stroke:
            delta = v.co - center
            v.co -= normal * delta.dot(normal) * (.32 if along.length > .2 else .19)
            if along.length < .2:
                axis = along.normalized()
                v.co -= axis * delta.dot(axis) * .18


def reshape_hand(mesh, axis):
    def dial(v):
        return Vector((v.co[axis], v.co.z - 33.78))

    tip = dial(mesh.vertices[24])
    assert abs(tip.length - .65) < .001 or abs(tip.length - .975) < .001
    forward = tip.normalized()
    across = Vector((-forward.y, forward.x))
    for v in mesh.vertices:
        p = dial(v)
        distance = p.dot(forward)
        p = forward * (distance if distance >= 0 else distance * .52) + across * p.dot(across) * .88
        v.co[axis], v.co.z = p.x, 33.78 + p.y
    assert (dial(mesh.vertices[24]) - tip).length < .00001


for side in range(4):
    prefix = f'Clock_S{side}_'
    parts = [o for o in bpy.context.scene.objects if o.name.startswith(prefix + 'Roman_')]
    assert len(parts) == 12
    for obj in parts + [bpy.data.objects[prefix + n] for n in ('HourHand', 'MinuteHand')]:
        mesh = obj.data
        assert mesh.users == 1 and not mesh.shape_keys
        if 'Roman_' in obj.name:
            lighten(mesh)
        else:
            reshape_hand(mesh, side % 2)
        mesh.update()
        assert not mesh.validate()
bpy.ops.wm.save_as_mainfile(filepath=str(target), compress=True)

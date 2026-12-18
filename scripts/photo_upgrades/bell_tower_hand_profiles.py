"""Fit the four pairs of clock hands to the June 2024 photograph (source E)."""

import hashlib
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

source, target = map(Path, sys.argv[-2:])
assert source.resolve() != target.resolve()
assert hashlib.sha256(source.read_bytes()).hexdigest() == (
    "151199aa55926ab87785b82f2f084875f41eec0b441c8cdd651bc7633bff1aa1"
)
bpy.ops.wm.open_mainfile(filepath=str(source), load_ui=False, use_scripts=False)

# Approximate the photographed pose. Keep the hour hand geared to the minute
# hand and preserve both tip radii, the counterweights and the depth offsets.
minute = 51
for side in range(4):
    axis = side % 2
    right = -1 if side < 2 else 1
    for name, degrees, radius in (
        ("HourHand", 30 * 7 + minute / 2, 0.65),
        ("MinuteHand", 6 * minute, 0.975),
    ):
        mesh = bpy.data.objects[f"Clock_S{side}_{name}"].data
        assert mesh.users == 1 and len(mesh.vertices) == 48
        tip = mesh.vertices[24].co
        old = Vector((tip[axis], tip.z - 33.78))
        assert abs(old.length - radius) < 0.0001
        old.normalize()
        theta = math.radians(degrees)
        new = Vector((right * math.sin(theta), math.cos(theta)))
        for vertex in mesh.vertices:
            point = Vector((vertex.co[axis], vertex.co.z - 33.78))
            along = point.dot(old)
            width = old.cross(point)
            # A fuller root tapers into the neck before the leaf-shaped tip.
            if along > 0:
                weight = max(0.0, 1.0 - along / (0.72 * radius))
                width *= 1 + weight * (0.66 if name == "MinuteHand" else 0.35)
            point = new * along + Vector((-new.y, new.x)) * width
            vertex.co[axis], vertex.co.z = point.x, 33.78 + point.y
        mesh.update()
        assert not mesh.validate()

bpy.ops.wm.save_as_mainfile(filepath=str(target), compress=True)

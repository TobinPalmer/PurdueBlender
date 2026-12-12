"""Identify the visible saved-library faces under the Theta Chi NW render camera."""

import json
import bpy
from mathutils import Vector


def l2w(u, v, z):
    return Vector(
        (
            -1100.333722 + u * 0.98443730 + v * 0.17573616,
            674.566003 - u * 0.17573616 + v * 0.98443730,
            z,
        )
    )


scene = bpy.context.scene
scene.render.resolution_x = 800
scene.render.resolution_y = 500
scene.render.resolution_percentage = 100
data = bpy.data.cameras.new("Roof ray audit")
data.lens = 32
camera = bpy.data.objects.new("Roof ray audit", data)
scene.collection.objects.link(camera)
camera.location = l2w(-20, 36, 9)
camera.rotation_euler = (
    (l2w(14, 14, 6) - camera.location).to_track_quat("-Z", "Y").to_euler()
)
bpy.context.view_layer.update()
corners = data.view_frame(scene=scene)
left, right = min(co.x for co in corners), max(co.x for co in corners)
bottom, top = min(co.y for co in corners), max(co.y for co in corners)
depsgraph = bpy.context.evaluated_depsgraph_get()
rows = []
for x, y in [(380, 130), (435, 123), (490, 133), (550, 142), (635, 147), (380, 154)]:
    vector = Vector(
        (
            left + (right - left) * (x + 0.5) / 800,
            top - (top - bottom) * (y + 0.5) / 500,
            corners[0].z,
        )
    )
    heading = camera.matrix_world.to_3x3() @ vector.normalized()
    hit, location, normal, face, obj, matrix = scene.ray_cast(
        depsgraph, camera.location, heading, distance=200.0
    )
    if not hit or face < 0:
        continue
    mesh = obj.evaluated_get(depsgraph).data
    material = mesh.materials[mesh.polygons[face].material_index]
    rows.append(
        {
            "pixel": [x, y],
            "object": obj.name,
            "polygon": face,
            "material": material.name,
            "z_m": round(location.z, 3),
        }
    )
print("THETA_ROOF_PROBE " + json.dumps(rows))

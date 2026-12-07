"""Render georeferenced aerial tiles with a campus-XY outline and numbered edges.

blender -b --factory-startup --python aerial_overlay.py -- <tiles.json> <ring.json> <out.png> [res=2000]
ring.json: [[x, y], ...] in campus XY (closed implicitly). Edge i runs from vertex i to i+1.
"""
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector

a = sys.argv[sys.argv.index("--") + 1:]
tiles_meta = json.loads(Path(a[0]).read_text())
ring = [Vector((p[0], p[1], 0.3)) for p in json.loads(Path(a[1]).read_text())]
out = a[2]
res = int(a[3].split("=")[1]) if len(a) > 3 else 2000
tdir = Path(a[0]).parent

for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob)
scene = bpy.context.scene


def emission_mat(name, img=None, color=(1, 0.1, 0.1, 1)):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    outn = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    if img:
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(str(img))
        tex.interpolation = "Closest"
        nt.links.new(tex.outputs[0], em.inputs[0])
    else:
        em.inputs[0].default_value = color
    nt.links.new(em.outputs[0], outn.inputs[0])
    return m


for t in tiles_meta["tiles"]:
    me = bpy.data.meshes.new(t["file"])
    me.from_pydata([(t["x_min"], t["y_min"], 0), (t["x_max"], t["y_min"], 0), (t["x_max"], t["y_max"], 0), (t["x_min"], t["y_max"], 0)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for li, c in zip(range(4), [(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv.data[li].uv = c
    me.materials.append(emission_mat(t["file"], tdir / t["file"]))
    scene.collection.objects.link(bpy.data.objects.new(t["file"], me))

red = emission_mat("Ring", color=(1, 0.05, 0.05, 1))
yel = emission_mat("Label", color=(1, 1, 0.1, 1))
n = len(ring)
for i in range(n):
    p, q = ring[i], ring[(i + 1) % n]
    d = (q - p)
    if d.length < 1e-3:
        continue
    nrm = Vector((-d.y, d.x, 0)).normalized() * 0.12
    me = bpy.data.meshes.new(f"e{i}")
    me.from_pydata([p - nrm, q - nrm, q + nrm, p + nrm], [], [(0, 1, 2, 3)])
    me.materials.append(red)
    scene.collection.objects.link(bpy.data.objects.new(f"e{i}", me))
    cu = bpy.data.curves.new(f"t{i}", "FONT")
    cu.body = str(i)
    cu.size = 1.6
    cu.align_x = "CENTER"
    t = bpy.data.objects.new(f"t{i}", cu)
    mid = (p + q) / 2
    out_n = Vector((d.y, -d.x, 0)).normalized()  # ring is clockwise -> outward is right-hand normal
    t.location = mid + out_n * 1.8 + Vector((0, -0.6, 0.5))
    t.data.materials.append(yel)
    scene.collection.objects.link(t)

xs = [t["x_min"] for t in tiles_meta["tiles"]] + [t["x_max"] for t in tiles_meta["tiles"]]
ys = [t["y_min"] for t in tiles_meta["tiles"]] + [t["y_max"] for t in tiles_meta["tiles"]]
bx = tiles_meta["box_campus_xy"]
cam_d = bpy.data.cameras.new("C")
cam_d.type = "ORTHO"
cam_d.ortho_scale = max(bx[2] - bx[0], bx[3] - bx[1])
cam = bpy.data.objects.new("C", cam_d)
cam.location = ((bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2, 100)
scene.collection.objects.link(cam)
scene.camera = cam
for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
    try:
        scene.render.engine = eng
        break
    except TypeError:
        pass
scene.view_settings.view_transform = "Standard"
w, h = bx[2] - bx[0], bx[3] - bx[1]
scene.render.resolution_x = res if w >= h else int(res * w / h)
scene.render.resolution_y = int(res * h / w) if w >= h else res
scene.render.filepath = out
bpy.ops.render.render(write_still=True)
print("OVERLAY", out)

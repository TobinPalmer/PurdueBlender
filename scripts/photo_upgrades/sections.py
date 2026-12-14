"""Blender -b -P scripts/photo_upgrades/sections.py -- RANK LIBRARY OUTPUT_DIRECTORY

Render four orthographic elevations and a horizontal section in a clean process.
The opened library is never saved. The report binds each view to the input hash.
"""
import hashlib
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector

rank, library, output = sys.argv[sys.argv.index("--") + 1:]
library = Path(library).resolve()
folder = Path(output)
folder.mkdir(parents=True, exist_ok=True)
digest = hashlib.sha256(library.read_bytes()).hexdigest()
bpy.ops.wm.open_mainfile(filepath=str(library), load_ui=False, use_scripts=False)
scene = bpy.context.scene
for obj in scene.objects:
    if obj.name in {'AEPi_Preview_Ground', 'AQUA R2 | preview ground plane',
                    'AGAD_agricultural_administration_building_render_ground_details'}:
        obj.hide_render = True
corners = [o.matrix_world @ v.co for o in scene.objects if o.type == 'MESH' and not o.hide_render
           for v in o.data.vertices]
# Many libraries leave the viewport material grey. Use shader swatches for
# inspection only. Where a texture drives the color, distinguish its material.
for m in bpy.data.materials:
    if not m.use_nodes:
        continue
    shader = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'),None)
    if not shader:
        continue
    socket = shader.inputs['Base Color']
    if not socket.is_linked:
        m.diffuse_color = socket.default_value
    elif max(m.diffuse_color[:3])-min(m.diffuse_color[:3]) < .01:
        value = int(hashlib.sha256(m.name.encode()).hexdigest()[:2],16)/255
        m.diffuse_color = (.1+value*.4,.11+value*.33,.16+value*.21,1)

lo, hi = (Vector(f(p[k] for p in corners) for k in range(3)) for f in (min, max))
center = (lo + hi) / 2
w, d, h = hi - lo
height = {"110": 5.79, "31": 4.57, "8": 2.26, "140": 26.8, "67": 5.62, "210": 5.22,
          "9": 4.21, "121": 7.25, "3": 37.95, "13": 5.45, "5": 4.25,
          "6": 5.55, "16": 2.7, "135": 2.2, "45": 6.05, "26": 2.4,
          "11": 5.95, "97": 2.15, "10": 1.62, "15": 1.62, "7": 5.12,
          "20": 1.88, "28": -3.76, "25": 4.0, "17": 2.55, "130": 5.86,
          "38": 4.05}.get(rank, 1.86)
cam = bpy.data.objects.new("Orthographic inspection", bpy.data.cameras.new("Inspection"))
scene.collection.objects.link(cam)
scene.camera = cam
cam.data.type = 'ORTHO'
cam.data.clip_end = 2000
scene.render.engine = 'BLENDER_WORKBENCH'
scene.render.use_border = False
scene.render.use_compositing = False
scene.render.film_transparent = False
scene.render.resolution_percentage = 100
scene.render.resolution_x = 960
scene.render.resolution_y = 600
scene.render.image_settings.file_format = 'JPEG'
scene.render.image_settings.quality = 94
scene.display.render_aa = '8'
shading = scene.display.shading
shading.light = 'STUDIO'
shading.show_shadows = False
shading.color_type = 'MATERIAL'
shading.show_cavity = True
shading.cavity_type = 'BOTH'
shading.show_object_outline = False
scene.view_settings.view_transform = 'Standard'
scene.view_settings.exposure = 0
views = []
for label, offset, span in [
        ('north', (0,500,0), max(w,h*1.6)), ('south',(0,-500,0),max(w,h*1.6)),
        ('east',(500,0,0),max(d,h*1.6)), ('west',(-500,0,0),max(d,h*1.6)),
        ('section',(0,0,500),max(w,d*1.6))]:
    cam.location = center + Vector(offset)
    cam.rotation_euler = (center-cam.location).to_track_quat('-Z','Y').to_euler()
    if label == 'section' and d>w:
        cam.rotation_euler.z = 1.57079632679
        span = max(d,w*1.6)
    cam.data.ortho_scale = span*1.07
    cam.data.clip_start = cam.location.z-height if label == 'section' else .1
    scene.render.filepath = str((folder/(label+'.jpg')).resolve())
    bpy.ops.render.render(write_still=True)
    views.append(dict(label=label,eye=list(cam.location),rotation=list(cam.rotation_euler),
                      scale=cam.data.ortho_scale,clip_start=cam.data.clip_start))
# Outline all polygon intersections at the clipping plane. The original meshes
# and library remain unchanged. Narrow walls disappear in a straight top view
# without these strokes.
import bmesh
from bpy_extras.object_utils import world_to_camera_view

strokes = []
for obj in list(scene.objects):
    if obj.type != 'MESH' or obj.hide_render:
        continue
    zs = [(obj.matrix_world @ Vector(b)).z for b in obj.bound_box]
    if min(zs) >= height or max(zs) <= height:
        continue
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.transform(obj.matrix_world)
    cut = bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:],
                                 plane_co=(0,0,height),plane_no=(0,0,1),dist=.00001)
    for edge in cut["geom_cut"]:
        if not isinstance(edge,bmesh.types.BMEdge) or edge.calc_length() < .035:
            continue
        segment = []
        for vert in edge.verts:
            v = world_to_camera_view(scene,cam,vert.co)
            segment.extend([round(v.x*960,2),round((1-v.y)*600,2)])
        strokes.append(segment)
    bm.free()
(folder/'cuts.json').write_text(json.dumps(strokes))

assert hashlib.sha256(library.read_bytes()).hexdigest() == digest
report = dict(rank=int(rank),sha256=digest,version=bpy.app.version_string,
              engine=scene.render.engine,section_colors="material swatches with section outlines",elevations="shader swatches with contrast fallback",section_z_m=height,views=views)
(folder/'sections.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8', newline='\n')

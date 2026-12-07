"""Render the Mechanical Engineering second-pass review set from a saved library.

    blender -b <asset.blend> --python review_render.py -- <outdir> <prefix> [view,view,...]

Cameras are given in the 1932-bar frame (u along the mall facade toward NE, v toward SE; see volumes.json) so the
matched views stay attached to the building. Positions of photo-matched cameras are estimates from the photographs
(no camera poses were published). Neutral daylight, no depth of field, no foliage.
"""
import bpy, sys, math, json, os
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:]
outdir, prefix = args[0], args[1]
only = args[2].split(',') if len(args) > 2 else None
HERE = os.path.dirname(os.path.abspath(__file__))
F = json.load(open(os.path.join(HERE, 'volumes.json')))['frame']
O, U, V = Vector(F['O']), Vector(F['U']), Vector(F['V'])


def P(u, v, z):
    p = O + U * u + V * v
    return Vector((p.x, p.y, z))


# name: (eye(u,v,z), target(u,v,z), lens mm, resolution, matched reference)
VIEWS = {
    'mall_nw_elev': ((35, -95, 9), (35, 10, 9), 30, (1800, 900), 'NW (mall) elevation, 1932 bar + Gatewood mall wing'),
    'ne_corner_2015': ((84, -16, 1.7), (40, 2, 8), 24, (1500, 900), 'MSKTD 2015 study, ME Building NE corner (north wing)'),
    'old_portal_m01': ((49.5, -8.5, 1.4), (54.5, 0, 8.0), 18, (1350, 900), 'M01 Purdue 2025 current entrance'),
    'old_portal_m11': ((55.0, -14, 1.7), (54.0, 0, 3.4), 22, (1600, 800), 'M11 Pepper completed exterior'),
    'gatewood_m02': ((-33.0, -7.0, 1.5), (-10.0, 2.3, 8.5), 20, (1500, 1000), 'M02 Commons 2024 / M12 Purdue tour'),
    'aerial_m13': ((48, -62, 78), (30, 26, 0), 30, (1600, 1100), 'M13 Purdue five-wing aerial diagram'),
    'south_se': ((10, 95, 30), (5, 30, 8), 30, (1600, 1000), 'SE/S faces: Gatewood south, 1929 and 1942 ends (no current photo)'),
    'east_ne': ((115, 45, 22), (55, 40, 6), 30, (1600, 1000), '1942/1948 NE face and 1932 NE end (2015 study only)'),
    'west_sw': ((-70, 50, 20), (-20, 30, 8), 30, (1600, 1000), 'Gatewood west and south faces (aerial only)'),
    'top': ((20, 30, 260), (20, 30, 0), 35, (1400, 1100), 'M10 Esri orthophoto / LiDAR'),
}
sc = bpy.context.scene
for c in bpy.data.collections:
    for o in c.objects:
        if all(cc.name != 'Asset_mechanical_engineering' for cc in o.users_collection):
            o.hide_render = True
for o in sc.objects:
    if o.type == 'LIGHT':
        o.hide_render = True
try:
    sc.render.engine = 'BLENDER_EEVEE'
except TypeError:
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
w = bpy.data.worlds.get('ME_Review_World') or bpy.data.worlds.new('ME_Review_World')
w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
bg.inputs[0].default_value = (0.55, 0.66, 0.85, 1)
bg.inputs[1].default_value = 0.7
sc.world = w
ld = bpy.data.lights.new('ME_Review_Sun', 'SUN')
ld.energy = 2.6
ld.angle = math.radians(2)
sun = bpy.data.objects.new('ME_Review_Sun', ld)
sc.collection.objects.link(sun)
sun.rotation_euler = (math.radians(42), 0, math.radians(215))
bpy.ops.mesh.primitive_plane_add(size=800, location=(0, 0, -0.03))
g = bpy.context.object
gm = bpy.data.materials.new('ME_Review_Ground')
gm.use_nodes = True
next(n for n in gm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs[0].default_value = (0.30, 0.30, 0.28, 1)
g.data.materials.append(gm)
cd = bpy.data.cameras.new('ME_Review_Cam')
cam = bpy.data.objects.new('ME_Review_Cam', cd)
sc.collection.objects.link(cam)
sc.camera = cam
cd.clip_end = 2000
log = {}
for name, (e, tgt, lens, res, ref) in VIEWS.items():
    if only and name not in only:
        continue
    eye, t = P(*e), P(*tgt)
    cam.location = eye
    cam.rotation_euler = (t - eye).to_track_quat('-Z', 'Y').to_euler()
    cd.lens = lens
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.filepath = os.path.join(outdir, f'{prefix}_{name}.png')
    bpy.ops.render.render(write_still=True)
    log[name] = dict(eye_local=list(eye), target_local=list(t), lens_mm=lens, sensor_mm=cd.sensor_width,
                     resolution=list(res), reference=ref)
json.dump(dict(engine=sc.render.engine, sun_rotation_deg=[42, 0, 215], sun_energy=2.6, world=[0.55, 0.66, 0.85, 0.7],
               views=log), open(os.path.join(outdir, f'{prefix}_render_settings.json'), 'w'), indent=1)

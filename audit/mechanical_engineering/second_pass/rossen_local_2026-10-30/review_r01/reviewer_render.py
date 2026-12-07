"""Reviewer r01 renders of the saved ME asset (read-only; never saves the .blend).

    blender -b modular/buildings/mechanical_engineering.blend --python reviewer_render.py -- <outdir> [view,view]

Cameras are in the 1932-bar frame of volumes.json (u along the mall facade toward NE, v toward SE, z up).
Views marked 'ortho' are orthographic elevations used for window/bay counting. Neutral daylight, no foliage,
no depth of field; lighting equals the modeler's review_render.py so results are comparable.
"""
import bpy, sys, math, json, os
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:]
outdir = args[0]
only = args[1].split(',') if len(args) > 1 else None
HERE = os.path.dirname(os.path.abspath(__file__))
F = json.load(open(os.path.join(HERE, '..', 'volumes.json')))['frame']
O, U, V = Vector(F['O']), Vector(F['U']), Vector(F['V'])


def P(u, v, z):
    p = O + U * u + V * v
    return Vector((p.x, p.y, z))


def W(x, y, z):  # world coordinates passthrough marker
    return ('w', x, y, z)


# name: (eye, target, lens_mm or ('ortho', scale), (resx, resy), note)
VIEWS = {
    # straight elevations (orthographic)
    'ortho_nw_mall_full': ((20, -200, 9), (20, 0, 9), ('ortho', 104), (2400, 520), 'NW mall elevation 1932 + Gatewood mall wing'),
    'ortho_nw_1932': ((35, -200, 9), (35, 0, 9), ('ortho', 72), (2400, 640), 'NW elevation 1932 bar only'),
    'ortho_nw_gatewood': ((-16, -200, 9), (-16, 0, 9), ('ortho', 30), (1800, 1000), 'NW elevation Gatewood mall wing'),
    'ortho_ne_end': ((220, 33, 9), (0, 33, 9), ('ortho', 72), (2400, 700), 'NE elevation: 1932 NE end + 1942/1948 east face'),
    'ortho_se_rear': ((10, 250, 10), (10, 0, 10), ('ortho', 100), (2400, 560), 'SE rear elevation (1929/1942 ends, gw_east)'),
    # close-ups
    'close_old_portal': ((54.07, -16, 5.0), (54.07, 0, 6.0), 35, (1400, 1100), 'historic portal straight-on'),
    'close_old_portal_m01': ((49.0, -8.0, 1.4), (54.5, 0, 8.5), 18, (1350, 900), 'M01-like upward oblique'),
    'close_gw_portal': ((-23.4, -14, 3.0), (-23.4, 2.3, 7.5), 30, (1200, 1300), 'Gatewood portal bay straight-on'),
    'close_gw_m02': ((-34.0, -6.0, 1.6), (-12.0, 2.3, 8.0), 22, (1500, 1000), 'M02/M12-like oblique of Gatewood frontage'),
    'close_ne_corner_2015': ((86, -18, 1.7), (45, 2, 8), 24, (1500, 900), '2015 NE corner photo match'),
    'close_1942_entry': ((84, 58, 2.0), (69.4, 52, 3.5), 30, (1300, 1000), '1942 east entry / glass block'),
    'close_1932_ne_bays': ((62, -10, 9), (66, 0, 9), 28, (1300, 1000), '1932 NE bays near corner'),
    # obliques / roofs
    'obl_north_aerial': ((48, -62, 78), (30, 26, 0), 30, (1600, 1100), 'M13-like aerial from N/NW'),
    'obl_west_aerial': ((-90, 10, 55), (0, 30, 5), 30, (1600, 1100), 'aerial from W over Gatewood'),
    'obl_south_aerial': ((10, 120, 60), (5, 30, 5), 30, (1600, 1100), 'aerial from S/SE'),
    'obl_east_aerial': ((130, 30, 60), (30, 35, 5), 30, (1600, 1100), 'aerial from E/NE'),
    'obl_sw_ground': ((-60, 60, 2.0), (-20, 30, 9), 28, (1600, 1000), 'Gatewood west/south faces, eye level'),
    'obl_s_ground': ((20, 95, 2.0), (10, 50, 8), 28, (1600, 1000), 'SE rear at eye level'),
    'roof_gw_court': ((-40, 0, 45), (-12, 33, 18), 30, (1600, 1100), 'Gatewood ring roof + light well'),
    'roof_junction': ((30, -5, 40), (35, 30, 14), 30, (1600, 1100), '1932/1929/1942 roof junctions'),
    'top_ortho': ((15, 28, 300), (15, 28, 0), ('ortho', 125), (1400, 1400), 'top orthographic (compare M10)'),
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
w = bpy.data.worlds.new('RV_World')
w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
bg.inputs[0].default_value = (0.55, 0.66, 0.85, 1)
bg.inputs[1].default_value = 0.7
sc.world = w
ld = bpy.data.lights.new('RV_Sun', 'SUN')
ld.energy = 2.6
ld.angle = math.radians(2)
sun = bpy.data.objects.new('RV_Sun', ld)
sc.collection.objects.link(sun)
sun.rotation_euler = (math.radians(42), 0, math.radians(215))
bpy.ops.mesh.primitive_plane_add(size=900, location=(0, 0, -0.03))
g = bpy.context.object
gm = bpy.data.materials.new('RV_Ground')
gm.use_nodes = True
next(n for n in gm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs[0].default_value = (0.30, 0.30, 0.28, 1)
g.data.materials.append(gm)
cd = bpy.data.cameras.new('RV_Cam')
cam = bpy.data.objects.new('RV_Cam', cd)
sc.collection.objects.link(cam)
sc.camera = cam
cd.clip_end = 3000
log = {}
for name, (e, tgt, lens, res, ref) in VIEWS.items():
    if only and name not in only:
        continue
    eye, t = P(*e), P(*tgt)
    cam.location = eye
    cam.rotation_euler = (t - eye).to_track_quat('-Z', 'Y').to_euler()
    if isinstance(lens, tuple):
        cd.type = 'ORTHO'
        cd.ortho_scale = lens[1]
    else:
        cd.type = 'PERSP'
        cd.lens = lens
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.filepath = os.path.join(outdir, f'rv_{name}.png')
    bpy.ops.render.render(write_still=True)
    log[name] = dict(eye_uvz=list(e), target_uvz=list(tgt), lens=lens, resolution=list(res), note=ref)
json.dump(dict(engine=sc.render.engine, sun_rotation_deg=[42, 0, 215], views=log),
          open(os.path.join(outdir, 'rv_render_settings.json' if not only else f'rv_render_settings_{len(log)}.json'), 'w'), indent=1)
print('RV done', len(log))

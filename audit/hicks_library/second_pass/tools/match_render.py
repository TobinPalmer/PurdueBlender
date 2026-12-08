# Hicks Library second pass - matched-view / close-up / cutaway renderer (never saves the .blend).
# blender -b ASSET --python match_render.py -- OUT_DIR [--views a,b] [--scale 2] [--res 1100] [--samples 32]
#        [--sun az,el] [--sun_phys az,el]
import bpy, sys, os, math, argparse, json
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument('out_dir')
ap.add_argument('--views', default='phys23')
ap.add_argument('--scale', type=float, default=2.0)
ap.add_argument('--res', type=int, default=1100)
ap.add_argument('--samples', type=int, default=32)
ap.add_argument('--sun', default='145,40')       # sp_render sun: from SE, 40 deg
ap.add_argument('--sun_phys', default='150,60')  # PHYS23 lighting estimate (shadow of the NE box corner falls NNW onto the N berm)
ap.add_argument('--phys_exposure', type=float, default=-0.1)  # brighter, to approach the photo's exposure (documented)
ap.add_argument('--sun_plan', default='175,33')  # orthophoto 2023-02-11 ~midday: sun from the south, low
ap.add_argument('--world', type=float, default=0.6)
# r04: optional PHYS23-only lighting (defaults keep the r01-r03 behaviour: sun 2.6, world = --world). A clear-day
# estimate is sun 4.0 / world 0.3 (horizontal sun:sky about 5:1; same total on the sunlit E wall as 2.6 / 0.6)
ap.add_argument('--sun_energy', type=float, default=2.6)
ap.add_argument('--phys_sun_energy', type=float, default=None)
ap.add_argument('--phys_world', type=float, default=None)
a = ap.parse_args(argv)
os.makedirs(a.out_dir, exist_ok=True)

V = {  # name: (loc, target, lens) in asset-local metres
    'ne_eye': ((24, 18, 1.6), (6, 1, 2.0), 22), 'sw_eye': ((-24, -18, 1.6), (-6, -2, 2.0), 22),
    'nw_eye': ((-24, 18, 1.6), (-6, 1, 2.0), 22), 'se_eye': ((24, -18, 1.6), (6, -2, 2.0), 22),
    'n_elev': ((0, 45, 2.4), (0, 0, 2), 35), 'e_elev': ((48, -0.6, 2.4), (0, -0.6, 2), 35),
    'aerial': ((40, 40, 35), (0, 0, 0), 35),
    'c_nrecess': ((0, 16, 1.7), (0, 5, 1.6), 28), 'c_erecess': ((24, 1.2, 1.7), (12, 1.2, 1.6), 28),
    'c_hiptoe': ((17.5, 12.5, 1.2), (14.5, 8.5, 0.5), 35), 'c_coping': ((16, 10, 6.5), (13.1, 6.35, 4.7), 35),
    'c_herring': ((15.5, 10, 2.2), (14.2, 7.5, 0.9), 50), 'c_door_n': ((0.5, 9.5, 1.5), (0, 4.75, 1.2), 35),
    # r02 views: S / W elevations at eye height (framing of 1982 e-Archives 150 / 151, approximate), slot,
    # toe and island close-ups
    's_elev': ((0.4, -46, 1.6), (0.4, -0.6, 2.2), 35), 'w_elev': ((-48, -0.6, 1.6), (0, -0.6, 2.2), 35),
    'c_sslot': ((-8.5, -17, 1.7), (-8.5, -7.55, 2.0), 35), 'c_wslot': ((-23, -4.6, 1.7), (-13.08, -4.6, 2.0), 35),
    'c_eslot': ((23, -4.8, 1.7), (13.13, -4.8, 2.0), 35), 'c_island': ((0.3, -26, 5.5), (0.3, -12.5, 0.0), 30),
    'c_toeS': ((-17.5, -14, 1.0), (-15.3, -10.0, 0.2), 40), 'c_erecess2': ((20, -1.0, 1.7), (13.0, 0.5, 1.4), 30),
}
CUT = {  # ortho section: loc, target, ortho_scale, clip_start (distance to section plane)
    'cut_y': ((0, 60, -4.5), (0, 0, -4.5), 44, 60.0), 'cut_x': ((60, -0.6, -4.5), (0, -0.6, -4.5), 34, 60.0),
    'cut_z': ((0, -0.6, 60), (0, -0.6, 0), 44, 63.6),
}

sc = bpy.context.scene
sc.render.engine = 'CYCLES'
try:
    sc.cycles.device = 'CPU'
except Exception:
    pass
sc.cycles.samples = a.samples
sc.cycles.use_denoising = True
try:
    sc.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception:
    pass
sc.cycles.max_bounces = 4
sc.view_settings.view_transform = 'Standard'
sc.view_settings.look = 'None'
sc.view_settings.exposure = -0.4
sc.render.image_settings.file_format = 'JPEG'
sc.render.image_settings.quality = 90
sc.render.resolution_percentage = 100
w = bpy.data.worlds.new('MR_World'); w.use_nodes = True
bg = w.node_tree.nodes.get('Background')
bg.inputs['Color'].default_value = (0.62, 0.72, 0.85, 1); bg.inputs['Strength'].default_value = a.world
sc.world = w
sd = bpy.data.lights.new('MR_Sun', 'SUN'); sd.energy = 2.6
sun = bpy.data.objects.new('MR_Sun', sd); sc.collection.objects.link(sun)

def set_sun(spec):
    az, el = (float(x) for x in spec.split(','))
    sun.rotation_euler = (math.radians(90 - el), 0, math.radians(180 - az))

def look(cam, loc, tgt):
    cam.location = loc
    d = Vector(tgt) - Vector(loc)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

cd = bpy.data.cameras.new('MR_Cam'); cam = bpy.data.objects.new('MR_Cam', cd); sc.collection.objects.link(cam)
cd.sensor_width = 36; cd.sensor_fit = 'HORIZONTAL'; cd.clip_end = 1000
meta = {}
site_objs = [o for o in bpy.data.objects if o.name in ('HIKS_SP_Earth_Plinth',)]
# temporary ground plane (never saved) so views from outside the 40 m site do not see the soil plinth sides
gm = bpy.data.meshes.new('MR_Ground')
gm.from_pydata([(-400, -400, -0.02), (400, -400, -0.02), (400, 400, -0.02), (-400, 400, -0.02)], [], [(0, 1, 2, 3)])
gmat = bpy.data.materials.new('MR_Ground_Mat'); gmat.use_nodes = True
gmat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.24, 0.24, 0.23, 1)
gbs = gmat.node_tree.nodes['Principled BSDF']; gbs.inputs['Roughness'].default_value = 1.0
for _k in ('Specular IOR Level', 'Specular'):  # matte ground: no glossy sky streak in the eye views
    if _k in gbs.inputs:
        gbs.inputs[_k].default_value = 0.1
        break
gm.materials.append(gmat); gobj = bpy.data.objects.new('MR_Ground', gm); sc.collection.objects.link(gobj)
for name in [v for v in a.views.split(',') if v]:
    cd.type = 'PERSP'; cd.clip_start = 0.1; cd.shift_x = cd.shift_y = 0
    for o in bpy.data.objects:
        if o.type == 'MESH':
            o.visible_shadow = True
    for o in site_objs:
        o.hide_render = False
    gobj.hide_render = False
    sc.view_settings.exposure = -0.4
    sd.energy = a.sun_energy; bg.inputs['Strength'].default_value = a.world
    if name == 'phys23':
        sc.view_settings.exposure = a.phys_exposure
        if a.phys_sun_energy is not None:
            sd.energy = a.phys_sun_energy
        if a.phys_world is not None:
            bg.inputs['Strength'].default_value = a.phys_world
        c8 = bpy.data.objects.get('Cam_HIKS_08_PHYS23_NE_Match')
        sc.camera = c8
        sc.render.resolution_x = int(round(616 * a.scale)); sc.render.resolution_y = int(round(409 * a.scale))
        set_sun(a.sun_phys)
    elif name == 'plan':  # ortho top view covering exactly the +-30 m orthophoto mosaic (north up)
        cd.type = 'ORTHO'; cd.ortho_scale = 60.0; cd.clip_start = 1.0
        look(cam, (0, 0, 80), (0, 0, 0)); sc.camera = cam
        sc.render.resolution_x = sc.render.resolution_y = 1060
        set_sun(a.sun_plan)
    elif name in CUT:
        loc, tgt, osc, clip = CUT[name]
        cd.type = 'ORTHO'; cd.ortho_scale = osc; cd.clip_start = clip
        look(cam, loc, tgt); sc.camera = cam
        sc.render.resolution_x = a.res; sc.render.resolution_y = int(a.res * 0.62)
        set_sun(a.sun)
        for o in bpy.data.objects:
            if o.type == 'MESH':
                o.visible_shadow = False
        for o in site_objs:
            o.hide_render = True
        gobj.hide_render = True
    else:
        loc, tgt, lens = V[name]
        cd.lens = lens; look(cam, loc, tgt); sc.camera = cam
        sc.render.resolution_x = a.res; sc.render.resolution_y = int(a.res * 0.667)
        set_sun(a.sun)
    sc.render.filepath = os.path.join(a.out_dir, name + '.jpg')
    bpy.ops.render.render(write_still=True)
    meta[name] = {'camera': sc.camera.name, 'res': [sc.render.resolution_x, sc.render.resolution_y],
                  'sun': a.sun_phys if name == 'phys23' else (a.sun_plan if name == 'plan' else a.sun), 'samples': a.samples,
                  'exposure': sc.view_settings.exposure, 'sun_energy': sd.energy,
                  'world_strength': bg.inputs['Strength'].default_value}
with open(os.path.join(a.out_dir, 'match_render_meta.json'), 'a') as f:
    f.write(json.dumps({'file': bpy.data.filepath, 'views': meta}) + '\n')
print('MATCH_RENDER_DONE', list(meta))

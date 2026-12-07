# Reviewer renders of the UNSAVED cache copy (Cycles CPU). Never saves the .blend.
# usage: blender -b copy.blend --python review_render.py -- OUT_DIR [--views a,b] [--samples 16] [--scale 1.0]
import bpy, sys, os, json, math
from mathutils import Vector, Matrix, Euler

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(argv[0])
opts = {'--views': 'all', '--samples': '16', '--scale': '1.0'}
i = 1
while i < len(argv):
    opts[argv[i]] = argv[i + 1]; i += 2
SAMPLES = int(opts['--samples']); SCALE = float(opts['--scale'])
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene
L, W = 15.85466274666689, 8.282116078126856
ROT = math.radians(39.37181979057327)
ORG = Vector((-0.4781379699707031, -0.6578778028488159, 0.0))
M = Matrix.Translation(ORG) @ Matrix.Rotation(ROT, 4, 'Z')
FACES = {'SE': ((-L / 2, -W / 2), (1, 0), (0, -1)), 'NW': ((L / 2, W / 2), (-1, 0), (0, 1)),
         'SW': ((-L / 2, W / 2), (0, -1), (-1, 0)), 'NE': ((L / 2, -W / 2), (0, 1), (1, 0))}

def Fw(face, u, z, d):
    p0, t, n = FACES[face]
    return M @ Vector((p0[0] + u * t[0] + d * n[0], p0[1] + u * t[1] + d * n[1], z))

def Bw(x, y, z):
    return M @ Vector((x, y, z))

for o in sc.objects:
    if o.type == 'LIGHT':
        o.hide_render = True
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = True
try:
    sc.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception:
    pass
sc.cycles.max_bounces = 6
sc.render.film_transparent = False
sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
sc.render.image_settings.file_format = 'PNG'
world = bpy.data.worlds.new('RV_World')
try:
    world.use_nodes = True
except Exception:
    pass
bg = world.node_tree.nodes.get('Background')
bg.inputs['Color'].default_value = (0.62, 0.72, 0.85, 1)
sc.world = world
sun_d = bpy.data.lights.new('RV_Sun', 'SUN'); sun_d.angle = math.radians(3.0)
sun = bpy.data.objects.new('RV_Sun', sun_d); sc.collection.objects.link(sun)
gme = bpy.data.meshes.new('RV_Ground'); gs = 90.0
gme.from_pydata([(-gs, -gs, -0.005), (gs, -gs, -0.005), (gs, gs, -0.005), (-gs, gs, -0.005)], [], [(0, 1, 2, 3)])
gm = bpy.data.materials.new('RV_Ground')
try:
    gm.use_nodes = True
except Exception:
    pass
gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.30, 0.30, 0.29, 1)
gm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.95
gme.materials.append(gm)
ground = bpy.data.objects.new('RV_Ground', gme); sc.collection.objects.link(ground)
ilights = []
for nm, z in (('RV_IntG', 3.2), ('RV_IntU', 6.33)):
    ld = bpy.data.lights.new(nm, 'AREA'); ld.shape = 'RECTANGLE'; ld.size = 14.0; ld.size_y = 6.8; ld.energy = 2500
    lo = bpy.data.objects.new(nm, ld); sc.collection.objects.link(lo)
    lo.matrix_world = Matrix.Translation(Bw(0, 0, z)) @ Matrix.Rotation(ROT, 4, 'Z')
    try:
        lo.visible_camera = False
    except Exception:
        pass
    lo.hide_render = True
    ilights.append(lo)

def lighting(az, el, energy=2.4, sky=0.75, interior=False, exposure=-0.3):
    a, e = math.radians(az), math.radians(el)
    d = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))
    sun.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    sun_d.energy = energy; bg.inputs['Strength'].default_value = sky
    for lo in ilights:
        lo.hide_render = not interior
    sc.view_settings.exposure = exposure

cd = bpy.data.cameras.new('RV_Cam'); cam = bpy.data.objects.new('RV_Cam', cd)
sc.collection.objects.link(cam); sc.camera = cam

def setup(res, lens=35.0, shift=(0.0, 0.0), ortho=None, clip=0.05):
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = int(round(100 * SCALE))
    cd.sensor_fit = 'HORIZONTAL'; cd.sensor_width = 36.0
    if ortho:
        cd.type = 'ORTHO'; cd.ortho_scale = ortho
    else:
        cd.type = 'PERSP'; cd.lens = lens
    cd.shift_x, cd.shift_y = shift
    cd.clip_start = clip; cd.clip_end = 600.0

def look(loc, target):
    cam.location = loc
    cam.rotation_euler = (target - loc).to_track_quat('-Z', 'Y').to_euler()

V = {}
def view(name):
    def deco(fn):
        V[name] = fn; return fn
    return deco

def nvec(face):
    n = FACES[face][2]
    return Matrix.Rotation(ROT, 4, 'Z') @ Vector((n[0], n[1], 0))

def elev(face, sun_az):
    flen = L if face in ('SE', 'NW') else W
    c = Fw(face, flen / 2, 4.8, 0.0)
    if face in ('SE', 'NW'):
        setup((1400, 784), ortho=19.0)
    else:
        setup((1100, 1080), ortho=11.0)
    look(c + nvec(face) * 40.0, c)
    lighting(sun_az, 40, 2.4, 0.8)

FAZ = {'SE': 140.6, 'NW': 320.6, 'SW': 230.6, 'NE': 50.6}
for f in FAZ:
    V['elev_' + f] = (lambda f=f: elev(f, FAZ[f] - 40))

CORN = {'S_cornerC': (-1, -1), 'E_cornerB': (1, -1), 'N_cornerA': (1, 1), 'W_cornerD': (-1, 1)}
for nm, (sx, sy) in CORN.items():
    def _f(sx=sx, sy=sy):
        setup((1300, 806), lens=30.0)
        corner = Bw(sx * L / 2, sy * W / 2, 0)
        dvec = (Matrix.Rotation(ROT, 4, 'Z') @ Vector((sx, sy, 0))).normalized()
        look(corner + dvec * 21.0 + Vector((0, 0, 7.5)), Bw(0, 0, 3.6))
        az = math.degrees(math.atan2(dvec.x, dvec.y))
        lighting(az - 35, 40, 2.4, 0.8)
    V['obl_' + nm] = _f

@view('roof')
def _():
    setup((1400, 1000), ortho=24.0)
    cam.location = Bw(1.0, 0.0, 45.0); cam.rotation_euler = Euler((0, 0, ROT), 'XYZ')
    lighting(160, 50, 2.4, 0.8)

@view('match_s03')
def _():
    setup((1396, 930), lens=29.295)
    cam.location = Vector((-7.832, -17.383, 1.360))
    cam.rotation_euler = Euler([math.radians(v) for v in (101.664, 0.222, -18.744)], 'XYZ')
    lighting(200, 40, 0.9, 1.0)

@view('match_s05')
def _():
    setup((2096, 1034), lens=43.204, shift=(0.4825, 0.1666))
    cam.location = Vector((30.829, -5.503, 1.152))
    cam.rotation_euler = Euler((math.radians(90), 0, math.radians(103.37)), 'XYZ')
    lighting(105, 38, 2.6, 0.8)

@view('match_p104')
def _():
    setup((660, 758), lens=43.86, shift=(0.0, 0.239))
    cam.location = Vector((-21.09, -9.25, 1.48))
    cam.rotation_euler = Euler((math.radians(90), 0, math.radians(-69.8)), 'XYZ')
    lighting(230, 45, 1.2, 1.0)

@view('approx_s01_1926')
def _():
    setup((1132, 856), lens=35.0)
    look(Fw('SE', 10.5, 1.7, 24.0), Fw('SE', 8.2, 4.3, 0.0))
    lighting(170, 45, 2.4, 0.8)

CL = {
    'close_sw_upper': ((1200, 800), 40.0, ('SW', 4.14, 2.0, 10.0), ('SW', 4.14, 6.5, 0.0), 200),
    'close_sw_entrance': ((1200, 800), 35.0, ('SW', 4.6, 1.6, 6.5), ('SW', 4.14, 1.7, 0.0), 200),
    'close_se_corner_frieze': ((1200, 800), 45.0, ('SE', 11.0, 1.6, 9.0), ('SE', 14.2, 6.9, 0.0), 120),
    'close_se_door': ((1200, 800), 35.0, ('SE', 7.93, 1.6, 5.5), ('SE', 7.93, 1.7, 0.0), 120),
    'close_ne_face': ((1200, 800), 30.0, None, None, 105),
    'close_nw_alley': ((1200, 800), 28.0, ('NW', 1.0, 1.6, 2.6), ('NW', 6.0, 4.0, 0.0), 300),
    'glaze_se_ground': ((1200, 800), 35.0, ('SE', 3.3, 1.6, 2.5), ('SE', 4.17, 1.9, 0.0), 120),
    'glaze_nw_upper': ((1200, 800), 35.0, ('NW', 7.6, 1.6, 3.2), ('NW', 6.85, 4.8, 0.0), 300),
    'glaze_sw_arch': ((1200, 800), 40.0, ('SW', 4.6, 1.7, 6.0), ('SW', 4.14, 4.7, 0.0), 200),
    'close_cornice_cornerC': ((1200, 800), 35.0, None, None, 185),
}
for nm, (res, lens, cpos, ctgt, saz) in CL.items():
    def _f(res=res, lens=lens, cpos=cpos, ctgt=ctgt, saz=saz, nm=nm):
        setup(res, lens=lens)
        if nm == 'close_ne_face':
            look(Bw(L / 2 + 10.0, -W / 2 - 4.0, 1.6), Fw('NE', 3.6, 3.6, 0.0))
        elif nm == 'close_cornice_cornerC':
            look(Bw(-L / 2 - 3.4, -W / 2 - 3.4, 4.4), Bw(-L / 2, -W / 2, 7.6))
        else:
            look(Fw(*cpos), Fw(*ctgt))
        lighting(saz, 40, 2.4, 0.8)
    V[nm] = _f

@view('cut_long')
def _():
    setup((1400, 784), ortho=19.0, clip=30.55)
    c = Bw(0, 0, 4.8); look(c + nvec('SE') * (W / 2 + 30.0), c)
    lighting(140, 40, 1.0, 0.5, interior=True, exposure=0.0)

@view('cut_cross')
def _():
    setup((1100, 1080), ortho=11.0, clip=30.0)
    c = Bw(0, 0, 4.8); look(c + nvec('SW') * 30.0, c)
    lighting(230, 40, 1.0, 0.5, interior=True, exposure=0.0)

for nm, zc in (('plan_ground', 2.6), ('plan_upper', 5.6)):
    def _f(zc=zc):
        setup((1400, 784), ortho=19.0, clip=45.0 - zc)
        cam.location = Bw(0.0, 0.0, 45.0); cam.rotation_euler = Euler((0, 0, ROT), 'XYZ')
        lighting(160, 50, 1.0, 0.5, interior=True, exposure=0.0)
    V[nm] = _f

names = list(V) if opts['--views'] == 'all' else opts['--views'].split(',')
meta = {'engine': 'CYCLES CPU', 'samples': SAMPLES, 'views': {}}
for nm in names:
    V[nm]()
    sc.render.filepath = os.path.join(OUT, nm + '.png')
    bpy.ops.render.render(write_still=True)
    meta['views'][nm] = {'loc': [round(v, 3) for v in cam.location], 'rot_deg': [round(math.degrees(a), 3) for a in cam.rotation_euler],
                         'type': cd.type, 'lens': cd.lens, 'ortho': cd.ortho_scale if cd.type == 'ORTHO' else None,
                         'shift': [cd.shift_x, cd.shift_y], 'clip_start': cd.clip_start,
                         'res': [sc.render.resolution_x, sc.render.resolution_y]}
    print('RENDERED', nm, flush=True)
    json.dump(meta, open(os.path.join(OUT, 'review_render_meta.json'), 'w'), indent=1)
print('ALL_DONE')

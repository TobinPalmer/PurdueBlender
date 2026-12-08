"""MSEE second-pass extra views: matched reference views, ortho elevations, close-ups,
shader cutaways, plan cuts and interior cameras (headless bpy, Cycles CPU only).

Run (absolute out dir; the asset is opened read-only and NEVER saved):
  python audit/second_pass_rossen_next30/tools/run_blender.py --building materials_science_and_electrical_engineering_msee -- \
      --python audit/materials_science_and_electrical_engineering_msee/second_pass/tools/msee_views.py -- \
      <asset.blend> <ABS out dir> [--only a,b] [--res 1000] [--samples 16] [--int-samples 24]

Cameras are given in the building frame F'' (X'' along the long axis, + = SE, bay 1 at the NW end;
Y' across, + = NE; z = local metres, 1st floor at 0).  The affine frame is re-fitted from the official
GIS shell exactly as the builder does.  Ground: grey plane at z = -0.02 (finished grade at the walls).
Cutaways: every material gets a "section" mix (Transparent BSDF beyond a plane), so the camera sees
and the sun shines through the removed part; sections are uncapped.  Plans: top-down ortho, NE up.
Sun bearing/elevation per view (true-north degrees).  Outputs JPEG q90 + views_meta.json.
"""
import bpy, sys, os, json, math, hashlib, argparse, time
from mathutils import Vector, Matrix

BID = 'materials_science_and_electrical_engineering_msee'
COL = 'Asset_' + BID
SHELL = BID + '_official_GIS_shell'
L, D = 37.5, 17.335
FR = {}


def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def fit_frame(shell):
    mw = shell.matrix_world
    pts = [mw @ v.co for v in shell.data.vertices]
    zmin = min(p.z for p in pts)
    ring = [p for p in pts if p.z < zmin + 0.05]
    ah = Vector((0.632, -0.775)); bh = Vector((0.775, 0.632))

    def corner(sp, sq):
        return max(ring, key=lambda p: sp * (p.x * ah.x + p.y * ah.y) + sq * (p.x * bh.x + p.y * bh.y))
    W, S, E, N = corner(-1, -1), corner(1, -1), corner(1, 1), corner(-1, 1)
    a = ((S - W) + (E - N)) / (4 * L)
    b = ((N - W) + (E - S)) / (4 * D)
    O = (W + N + E + S) / 4
    FR['a'] = (a.x, a.y); FR['b'] = (b.x, b.y); FR['O'] = (O.x, O.y)
    cab = a.x * b.y - a.y * b.x
    FR['ux'] = (b.y / cab, -b.x / cab)          # X''(P) = (P-O).ux
    FR['uy'] = (-a.y / cab, a.x / cab)          # Y'(P)  = (P-O).uy


def P(x, y, z):
    a, b, O = FR['a'], FR['b'], FR['O']
    return Vector((O[0] + x * a[0] + y * b[0], O[1] + x * a[1] + y * b[1], z))


def cut_coeffs(spec):
    """Return (w, w0): geometry where w.P + w0 > 0 is made transparent."""
    if not spec:
        return (0.0, 0.0, 0.0), -1.0
    kind, c = spec
    if kind == 'z_gt':
        return (0.0, 0.0, 1.0), -c
    if kind == 'z_lt':
        return (0.0, 0.0, -1.0), c
    u = FR['ux'] if kind[0] == 'x' else FR['uy']
    ou = FR['O'][0] * u[0] + FR['O'][1] * u[1]
    if kind.endswith('_gt'):
        return (u[0], u[1], 0.0), -ou - c
    return (-u[0], -u[1], 0.0), ou + c


def make_cut_group():
    ng = bpy.data.node_groups.new('SPV_Cut', 'ShaderNodeTree')
    ng.interface.new_socket(name='Fac', in_out='OUTPUT', socket_type='NodeSocketFloat')
    go = ng.nodes.new('NodeGroupOutput')
    geo = ng.nodes.new('ShaderNodeNewGeometry')
    w = ng.nodes.new('ShaderNodeCombineXYZ'); w.name = 'W'
    dot = ng.nodes.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'
    add = ng.nodes.new('ShaderNodeMath'); add.operation = 'ADD'; add.name = 'W0'
    gt = ng.nodes.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'
    gt.inputs[1].default_value = 0.0
    ng.links.new(geo.outputs['Position'], dot.inputs[0])
    ng.links.new(w.outputs[0], dot.inputs[1])
    ng.links.new(dot.outputs['Value'], add.inputs[0])
    ng.links.new(add.outputs[0], gt.inputs[0])
    ng.links.new(gt.outputs[0], go.inputs[0])
    return ng


def set_cut(ng, spec):
    (wx, wy, wz), w0 = cut_coeffs(spec)
    W = ng.nodes['W']
    W.inputs[0].default_value = wx; W.inputs[1].default_value = wy; W.inputs[2].default_value = wz
    ng.nodes['W0'].inputs[1].default_value = w0


def wrap_material(m, ng):
    nt = m.node_tree
    if nt is None:
        return False
    outs = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL']
    if not outs:
        return False
    out = next((n for n in outs if n.is_active_output), outs[0])
    sock = out.inputs['Surface']
    if not sock.links:
        return False
    src = sock.links[0].from_socket
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (1, 1, 1, 1)
    mx = nt.nodes.new('ShaderNodeMixShader')
    g = nt.nodes.new('ShaderNodeGroup'); g.node_tree = ng
    nt.links.new(g.outputs[0], mx.inputs[0])
    nt.links.new(src, mx.inputs[1])
    nt.links.new(tr.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], sock)
    return True


def setup(sc):
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception:
        pass
    sc.cycles.max_bounces = 6
    sc.cycles.transparent_max_bounces = 128
    try:
        sc.cycles.sample_clamp_indirect = 10.0
    except Exception:
        pass
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = False
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    sc.render.image_settings.file_format = 'JPEG'
    sc.render.image_settings.quality = 90
    w = bpy.data.worlds.new('SPV_World')
    w.use_nodes = True
    nt = w.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    bg = nt.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value = (0.62, 0.72, 0.85, 1); bg.inputs[1].default_value = 0.6
    out = nt.nodes.new('ShaderNodeOutputWorld'); nt.links.new(bg.outputs[0], out.inputs[0])
    sc.world = w
    sd = bpy.data.lights.new('SPV_Sun', 'SUN'); sd.energy = 2.6; sd.angle = math.radians(2)
    sun = bpy.data.objects.new('SPV_Sun', sd); sc.collection.objects.link(sun)
    me = bpy.data.meshes.new('SPV_Ground')
    s = 400.0
    me.from_pydata([(-s, -s, -0.02), (s, -s, -0.02), (s, s, -0.02), (-s, s, -0.02)], [], [(0, 1, 2, 3)])
    gm = bpy.data.materials.new('SPV_GroundMat')
    gm.use_nodes = True
    gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.32, 0.33, 0.3, 1)
    me.materials.append(gm)
    g = bpy.data.objects.new('SPV_Ground', me); sc.collection.objects.link(g)
    return sun, gm


def set_sun(sun, bearing, elev):
    sun.rotation_euler = (math.radians(90.0 - elev), 0.0, math.radians(180.0 - bearing))


def make_cam(sc, v):
    for o in list(bpy.data.objects):
        if o.name.startswith('SPV_Cam'):
            bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new('SPV_Cam'); cd.clip_start = 0.05; cd.clip_end = 5000
    c = bpy.data.objects.new('SPV_Cam', cd); sc.collection.objects.link(c)
    c.location = P(*v['cam'])
    if v.get('plan'):
        cd.type = 'ORTHO'; cd.ortho_scale = v['ortho']
        au = Vector((FR['a'][0], FR['a'][1], 0.0)).normalized()
        bu = Vector((0.0, 0.0, 1.0)).cross(au).normalized()
        M = Matrix(((au.x, bu.x, 0.0), (au.y, bu.y, 0.0), (0.0, 0.0, 1.0)))
        c.rotation_euler = M.to_euler()
    else:
        if v.get('ortho'):
            cd.type = 'ORTHO'; cd.ortho_scale = v['ortho']
        else:
            cd.lens = v['lens']
        d = P(*v['tgt']) - P(*v['cam'])
        c.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.camera = c
    return c


SW_SUN = (230, 35)
VIEWS = {
    # matched reference viewpoints (reference_index.json: M01, M04, M05, DD19)
    'm_M01': dict(cam=(0, -D - 92, 1.6), tgt=(0, -D, 6.5), lens=40, sun=SW_SUN, exp=-0.4),
    'm_M04': dict(cam=(0, -D - 22, 1.6), tgt=(0, -D, 5.0), lens=26, sun=SW_SUN, exp=-0.4),
    'm_M05': dict(cam=(-38.8, -85.6, 1.6), tgt=(-8, -D, 6.0), lens=32, sun=SW_SUN, exp=-0.4),
    'm_DD19': dict(cam=(0, -D - 128, 2.0), tgt=(0, -D, 11.2), lens=26.2, sun=SW_SUN, exp=-0.4),
    # EARCHIVES_PB1137 (cache only): the fanlight seen from inside, 2F gallery height, looking SW
    'm_PB1137': dict(cam=(0.0, -9.0, 7.9), tgt=(0.0, -D, 6.6), lens=32, sun=SW_SUN, exp=0.4, interior=True),
    # r02b: WANG2013 photos from Wang Hall (cache refs). Pinhole cameras fitted to hand-read NE-face window centres
    # (cache r02/work/fit_cam.py; IMG_1763 rms 2.5 px over 35 eq, IMG_1748 rms 0.5 px over 20 eq). Estimates, not survey.
    'm_WANG_NE': dict(cam=(-49.13, 91.6, 5.87), tgt=(-26.22, 58.87, 7.87), lens=60.5, aspect=0.667, sun=(50, 35), exp=-0.4),
    'm_WANG_NW': dict(cam=(-55.07, 88.01, 21.92), tgt=(-41.71, 50.52, 17.97), lens=71.0, aspect=0.667, sun=(50, 35), exp=-0.4),
    # EARCHIVES_PB2751 (2005, before the ring chandeliers): atrium looking SW from the 2F gallery edge (portrait; estimate)
    'm_PB2751': dict(cam=(0.0, -2.0, 7.9), tgt=(0.0, -D, 3.2), lens=40, aspect=1.5, sun=SW_SUN, exp=0.6, interior=True),
    # orthographic elevations (each face lit square-on)
    'e_SW': dict(cam=(0, -D - 100, 9.6), tgt=(0, -D, 9.6), ortho=82, aspect=0.34, sun=SW_SUN, exp=-0.4),
    'e_NE': dict(cam=(0, D + 100, 9.6), tgt=(0, D, 9.6), ortho=82, aspect=0.34, sun=(50, 35), exp=-0.4),
    'e_SE': dict(cam=(L + 100, 0, 9.6), tgt=(L, 0, 9.6), ortho=42, aspect=0.62, sun=(141, 35), exp=-0.4),
    'e_NW': dict(cam=(-L - 100, 0, 9.6), tgt=(-L, 0, 9.6), ortho=42, aspect=0.62, sun=(321, 35), exp=-0.4),
    # exterior close-ups (details and two through-glazing views)
    'x_arch_detail': dict(cam=(0, -D - 12, 2.0), tgt=(0, -D, 5.5), lens=35, sun=SW_SUN, exp=-0.4),
    'x_sw_upper_glazing': dict(cam=(-22, -D - 14, 4.5), tgt=(-22, -D, 9.6), lens=40, sun=SW_SUN, exp=-0.4),
    'x_sw_gf_glazing': dict(cam=(22.3, -D - 9, 1.6), tgt=(22.3, -D, 2.0), lens=30, sun=SW_SUN, exp=-0.4),
    'x_eave_corner_w': dict(cam=(-L - 9, -D - 9, 1.6), tgt=(-L + 2, -D + 2, 13.5), lens=30, sun=SW_SUN, exp=-0.4),
    'x_portal_se': dict(cam=(L + 18, 10.0, 4.0), tgt=(L, 9.5, 7.5), lens=35, sun=(141, 35), exp=-0.4),
    'x_portal_nw': dict(cam=(-L - 18, 7.4, 4.0), tgt=(-L, 7.4, 7.5), lens=35, sun=(321, 35), exp=-0.4),
    'x_se_alcove': dict(cam=(L + 14, -4.5, 1.8), tgt=(L, 2.5, 2.4), lens=30, sun=(141, 35), exp=-0.4),
    'x_nw_alcove': dict(cam=(-L - 14, 4.5, 1.8), tgt=(-L, -1.5, 2.4), lens=30, sun=(321, 35), exp=-0.4),
    'x_ne_entrance': dict(cam=(0.0, D + 24, 1.6), tgt=(0.0, D, 4.0), lens=30, sun=(50, 35), exp=-0.4),
    'x_ne_portal_glazing': dict(cam=(-6.0, D + 10, 1.6), tgt=(0.0, D, 2.6), lens=30, sun=(50, 35), exp=-0.4),
    'x_roof_oblique': dict(cam=(-60, -70, 45), tgt=(0, 0, 14), lens=35, sun=SW_SUN, exp=-0.4),
    # cutaways (shader section planes, uncapped)
    'c_long_sw': dict(cam=(0, -D - 75, 1.5), tgt=(0, -D, 1.5), lens=30, cut=('y_lt', -16.2), sun=SW_SUN, exp=-0.2),
    'c_long_mid': dict(cam=(0, -D - 75, 1.5), tgt=(0, -D, 1.5), lens=30, cut=('y_lt', -0.6), sun=SW_SUN, exp=-0.2),
    'c_cross_atrium': dict(cam=(L + 20, 0, 3.8), tgt=(2.0, 0, 3.8), lens=40, cut=('x_gt', 2.0), sun=(141, 35), exp=-0.2),
    'c_cross_rice': dict(cam=(40.0, 0, 3.8), tgt=(-20.0, 0, 3.8), lens=40, cut=('x_gt', 22.0), sun=(141, 35), exp=-0.2),
    'c_stair_se': dict(cam=(26.0, -25.0, 3.8), tgt=(26.0, 3.0, 3.8), lens=24, aspect=1.0, cut=('y_lt', 1.45), sun=SW_SUN, exp=-0.2),
    # plan cuts (top-down ortho, NE up, SE right; cut 1.4-1.5 m above each floor; B / SB are not modelled, brief 1.5)
    'p_1F': dict(cam=(0, 0, 80), plan=True, ortho=80, cut=('z_gt', 1.4), sun=(230, 65), exp=-0.4),
    'p_2F': dict(cam=(0, 0, 80), plan=True, ortho=80, cut=('z_gt', 7.7), sun=(230, 65), exp=-0.4),
    'p_3F': dict(cam=(0, 0, 80), plan=True, ortho=80, cut=('z_gt', 12.2), sun=(230, 65), exp=-0.4),
    # interior eye-level cameras (signature spaces, ECE2019 / ECN photo viewpoints where known)
    'i_atrium_ne': dict(cam=(3.0, -15.0, 1.6), tgt=(-1.0, 1.5, 2.6), lens=20, sun=SW_SUN, exp=1.0, interior=True),
    'i_atrium_arch': dict(cam=(0.5, -4.6, 1.6), tgt=(0.5, -D, 5.2), lens=18, sun=SW_SUN, exp=0.8, interior=True),
    'i_atrium_gallery': dict(cam=(-6.4, -0.8, 7.91), tgt=(5.0, -12.0, 4.0), lens=20, sun=SW_SUN, exp=1.0, interior=True),
    'i_rice': dict(cam=(16.2, -3.8, 1.6), tgt=(27.5, -14.2, 1.4), lens=20, sun=SW_SUN, exp=1.4, interior=True),
    'i_cafe': dict(cam=(1.0, -4.6, 1.6), tgt=(12.5, -3.4, 1.5), lens=22, sun=SW_SUN, exp=1.4, interior=True),
    'i_brown': dict(cam=(-2.0, -7.0, 1.6), tgt=(7.42, -8.5, 2.6), lens=22, sun=SW_SUN, exp=1.0, interior=True),
    'i_lobby': dict(cam=(0.0, 5.3, 1.6), tgt=(0.0, 16.0, 2.5), lens=20, sun=SW_SUN, exp=1.4, interior=True),
    'i_lobby_axis': dict(cam=(0.0, 14.0, 1.6), tgt=(0.0, -12.0, 2.5), lens=20, sun=SW_SUN, exp=1.2, interior=True),
    'i_corridor_1F': dict(cam=(13.5, 0.0, 1.6), tgt=(36.0, 0.0, 1.4), lens=24, sun=SW_SUN, exp=1.6, interior=True),
    'i_corridor_2F': dict(cam=(-18.8, 0.0, 7.91), tgt=(18.0, 0.0, 7.6), lens=24, sun=SW_SUN, exp=1.6, interior=True),
    'i_corridor_3F': dict(cam=(-18.8, 0.0, 12.39), tgt=(30.0, 0.0, 12.0), lens=24, sun=SW_SUN, exp=1.6, interior=True),
    'i_rack_2F': dict(cam=(7.8, 7.75, 7.91), tgt=(14.0, 8.15, 7.5), lens=22, sun=SW_SUN, exp=1.5, interior=True),
    'i_rice_band': dict(cam=(22.3, -15.6, 1.6), tgt=(22.3, -1.4, 2.7), lens=20, sun=SW_SUN, exp=1.4, interior=True),
    # r02 (BEP 1F plan E1): NE vestibule, stair 1S04 guard, SW vestibules; ECE2019_BROWN viewpoint estimate (cache-only photo)
    'i_ne_vestibule': dict(cam=(-1.5, 10.5, 1.6), tgt=(5.8, 15.5, 2.2), lens=22, sun=SW_SUN, exp=1.4, interior=True),
    'i_stair_1s04': dict(cam=(-5.5, -4.5, 1.7), tgt=(0.0, 0.5, 0.6), lens=22, sun=SW_SUN, exp=1.0, interior=True),
    'i_sw_vestibules': dict(cam=(0.0, -6.0, 1.6), tgt=(0.0, -D, 2.0), lens=18, sun=SW_SUN, exp=0.8, interior=True),
    # r04 (RA9/RQ10 Case A): Nikon D4S 38 mm EXIF-calibrated camera framing Brown wall (0..5.30 m), 1S04 guard, & charcoal column
    'm_ECE2019_BROWN': dict(cam=(-2.35, -4.80, 1.50), tgt=(7.336, -2.313, 2.65), lens=38.0, aspect=0.665, sun=SW_SUN,
                            exp=1.0, interior=True),
    # r03/r04: Brown wall lettering, Starbucks, recess and elevator lobby, NE passage, 2F upper elevator lobby, 3F corridor jog, core stair
    'i_brown_r03': dict(cam=(-2.0, -7.0, 1.6), tgt=(7.22, -2.98, 2.85), lens=20, sun=SW_SUN, exp=1.0, interior=True),
    'i_starbucks': dict(cam=(8.0, 5.0, 1.6), tgt=(13.5, 14.5, 1.5), lens=22, sun=SW_SUN, exp=1.4, interior=True),
    'i_recess': dict(cam=(2.5, -9.0, 1.6), tgt=(12.0, -6.6, 1.5), lens=22, sun=SW_SUN, exp=1.2, interior=True),
    'i_passage': dict(cam=(6.0, 3.0, 1.6), tgt=(14.5, 6.0, 1.5), lens=22, sun=SW_SUN, exp=1.4, interior=True),
    'i_core_2F': dict(cam=(5.5, -7.2, 7.91), tgt=(14.0, -7.0, 7.6), lens=20, sun=SW_SUN, exp=1.2, interior=True),
    'i_jog_3F': dict(cam=(3.8, -0.3, 12.39), tgt=(12.5, 2.8, 12.2), lens=20, sun=SW_SUN, exp=1.6, interior=True),
    'c_core_stair': dict(cam=(9.4, -25.0, 8.0), tgt=(9.4, 3.0, 8.0), lens=35, aspect=1.0, cut=('y_lt', -2.8), sun=SW_SUN,
                         exp=-0.2),
}


def main():
    env_args = os.environ.get('MSEE_VIEWS_ARGS')
    if env_args:  # chained after sp_render.py in one job (see msee_ensure_build.py): own args, '|'-separated
        argv = env_args.split('|')
    else:
        argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument('blend'); ap.add_argument('out')
    ap.add_argument('--only', default='')
    ap.add_argument('--res', type=int, default=1000)
    ap.add_argument('--samples', type=int, default=16)
    ap.add_argument('--int-samples', type=int, default=24)
    a = ap.parse_args(argv)
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)
    digest = sha256(a.blend)
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a.blend))
    sc = bpy.context.scene
    col = bpy.data.collections[COL]
    fit_frame(bpy.data.objects[SHELL])
    sun, gm = setup(sc)
    ng = make_cut_group()
    mats = set()
    for o in col.all_objects:
        for s in getattr(o, 'material_slots', []):
            if s.material:
                mats.add(s.material)
    mats.add(gm)
    wrapped = sum(1 for m in mats if wrap_material(m, ng))
    sel = [v for v in a.only.split(',') if v] or list(VIEWS)
    xf = os.path.join(out, 'extra_views.txt')  # names appended after --only (a queued job picks up views added later)
    if os.path.exists(xf):
        with open(xf) as fh:
            sel += [n.strip() for n in fh.read().replace('\n', ',').split(',') if n.strip() and n.strip() not in sel]
    meta = {'asset_path': a.blend, 'asset_sha256': digest, 'script': 'audit/' + BID + '/second_pass/tools/msee_views.py',
            'engine': 'CYCLES CPU (OpenImageDenoise), Standard view transform, sky 0.6 (0.62,0.72,0.85), sun 2.6 angle 2 deg',
            'frame': {k: list(v) for k, v in FR.items()}, 'materials_wrapped_for_sections': wrapped,
            'ground': 'plane z=-0.02 (finished grade), section-cut with the building', 'views': {}}
    mp = os.path.join(out, 'views_meta.json')
    if os.path.exists(mp):
        try:
            old = json.load(open(mp))
            if old.get('asset_sha256') == digest:
                meta['views'] = old.get('views', {})
        except Exception:
            pass
    skip_done = os.environ.get('MSEE_VIEWS_SKIP_DONE') == '1'
    for nm in sel:
        if nm not in VIEWS:
            print('unknown view, skipped:', nm, flush=True)
            continue
        if skip_done and nm in meta['views'] and os.path.exists(os.path.join(out, nm + '.jpg')):
            print('already rendered for this SHA, skipped:', nm, flush=True)
            continue
        v = VIEWS[nm]
        t0 = time.time()
        make_cam(sc, v)
        set_sun(sun, *v['sun'])
        sc.view_settings.exposure = v['exp']
        set_cut(ng, v.get('cut'))
        sc.cycles.samples = a.int_samples if v.get('interior') else a.samples
        sc.render.resolution_x = a.res
        sc.render.resolution_y = int(a.res * v.get('aspect', 0.62))
        sc.render.filepath = os.path.join(out, nm + '.jpg')
        bpy.ops.render.render(write_still=True)
        meta['views'][nm] = {'camera_Fpp': list(v['cam']), 'target_Fpp': list(v['tgt']) if 'tgt' in v else 'plan (down, NE up)',
                             'camera_local': list(P(*v['cam'])), 'lens_mm': v.get('lens'), 'ortho_scale': v.get('ortho'),
                             'sun_bearing_elev_deg': list(v['sun']), 'exposure': v['exp'], 'section': v.get('cut'),
                             'samples': sc.cycles.samples, 'res': [sc.render.resolution_x, sc.render.resolution_y],
                             'seconds': round(time.time() - t0, 1)}
        print('rendered', nm, round(time.time() - t0, 1), flush=True)
        with open(os.path.join(out, 'views_meta.json'), 'w') as fh:
            json.dump(meta, fh, indent=1)


if __name__ == '__main__':
    main()

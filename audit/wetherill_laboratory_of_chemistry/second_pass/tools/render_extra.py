"""Wetherill second pass: extra review views (Cycles CPU): interior views, cutaways, glazing and detail close-ups.

Never saves anything. Run on the asset (the .blend goes BEFORE --python):
  python audit/second_pass_rossen_next30/tools/run_blender.py --building wetherill_laboratory_of_chemistry -- \
      <asset.blend> --python audit/wetherill_laboratory_of_chemistry/second_pass/tools/render_extra.py -- \
      --out <ABSOLUTE dir> [--views a,b] [--scale 1.0] [--samples N]
Cutaways re-open the file and slice an unsaved copy in memory with bmesh.bisect_plane.
"""
import bpy, bmesh, math, os, sys, json, time, argparse
from mathutils import Vector

ID = 'wetherill_laboratory_of_chemistry'
COLL = 'Asset_' + ID
THETA = math.radians(0.38)
FFL = {1: -0.6, 2: 2.6, 3: 6.6, 4: 10.6, 5: 14.5}
T0 = time.time()


def log(*a):
    print('[XR %6.1fs]' % (time.time() - T0), *a, flush=True)


def L(p):
    x, y, z = p
    c, s = math.cos(THETA), math.sin(THETA)
    return Vector((x * c - y * s, x * s + y * c, z))


def Ln(n):
    return (L(n) - L((0.0, 0.0, 0.0))).normalized()


# name: dict(kind, pos, tgt, lens | scale, res, spp, exp, cut, sun=(azimuth from north, elevation))
INT = dict(kind='persp', res=(1200, 800), spp=48, exp=2.0, cut=None, sun=(200, 40))
EXT = dict(kind='persp', res=(1200, 800), spp=32, exp=0.0, cut=None, sun=(200, 40))
VIEWS = {
    'int_lobby': dict(INT, pos=(-3.6, -27.3, 2.45), tgt=(1.5, -21.0, 4.6), lens=18),
    'int_lobby_upper': dict(INT, pos=(3.4, -19.2, 4.2), tgt=(-1.5, -29.5, 2.4), lens=18),
    'int_hall200': dict(INT, pos=(4.3, -15.7, 4.55), tgt=(-1.5, 3.0, 0.6), lens=16),
    'int_hall200_front': dict(INT, pos=(6.5, 4.0, 1.15), tgt=(-2.0, -12.0, 2.6), lens=16),
    'int_commons': dict(INT, pos=(5.6, -18.2, 4.2), tgt=(12.5, -27.5, 3.3), lens=18),
    'int_room120': dict(INT, pos=(22.0, -3.3, 1.05), tgt=(14.0, -13.0, 0.3), lens=18),
    'int_lab_n3': dict(INT, pos=(-7.65, 20.0, 8.25), tgt=(-7.65, 27.6, 7.3), lens=18),
    'int_lab_w3': dict(INT, pos=(-30.0, -2.51, 8.25), tgt=(-37.5, -6.5, 7.4), lens=18),
    'int_attic_a9': dict(INT, pos=(-14.28, 20.05, 16.15), tgt=(-6.0, 24.8, 15.7), lens=16),
    'int_corridor_f3': dict(INT, pos=(-23.0, 18.65, 8.2), tgt=(20.0, 18.65, 7.9), lens=22),
    'glz_south_wing': dict(EXT, pos=(-25.5, -44.0, 1.7), tgt=(-25.5, -28.3, 6.0), lens=50),
    'glz_north': dict(EXT, pos=(2.0, 44.0, 1.7), tgt=(2.0, 28.5, 7.0), lens=50, sun=(320, 35)),
    'int_corridor_f2': dict(INT, pos=(20.0, 18.65, 4.2), tgt=(-20.0, 18.65, 3.9), lens=22),
    'glz_east': dict(EXT, pos=(52.0, -8.0, 1.7), tgt=(38.5, -8.0, 6.5), lens=50, sun=(110, 35)),
    'det_portico': dict(EXT, pos=(0.0, -47.0, 1.7), tgt=(0.0, -31.0, 6.5), lens=40),
    'det_cornice_sw': dict(EXT, pos=(-46.0, -40.0, 6.0), tgt=(-38.4, -28.3, 15.0), lens=50),
    'det_dock': dict(EXT, pos=(13.35, 40.0, 1.7), tgt=(13.35, 28.5, 2.0), lens=35, sun=(320, 35)),
    # Leighty Commons photo 1 (sources/leighty_commons_1.jpg): from the Commons behind the study bar, due west across
    # the void to the 281 lounge portal (position / lens ESTIMATED from the photo)
    'm_commons': dict(INT, pos=(8.4, -26.8, 4.05), tgt=(-20.0, -26.8, 5.3), lens=45, res=(1200, 798),
                      ref='leighty_commons_1.jpg'),
    # busts against the wall under WTHR 200, seen from the foot of the centre flight (1S01)
    'int_busts': dict(INT, pos=(0.0, -24.2, 1.0), tgt=(0.0, -17.45, 0.75), lens=22),
    # curved multimedia display between the WTHR 200 doors, from the 2nd-floor lobby edge
    'int_display': dict(INT, pos=(0.0, -22.9, 4.2), tgt=(0.1, -17.5, 4.1), lens=18),
    # 2H01 looking east: booths on the hall wall (left), Commons storefront (right)
    'int_2h01_east': dict(INT, pos=(2.5, -18.6, 4.2), tgt=(12.0, -18.1, 3.6), lens=20),
}
for n, zc in ((1, 0.85), (2, 4.05), (3, 8.05), (4, 12.05), (5, 15.9)):
    VIEWS['cut_plan_f%d' % n] = dict(kind='top', pos=(0.0, -3.0, 60.0), scale=84.0, res=(1600, 1440), spp=24,
                                     exp=0.0, cut=((0.0, 0.0, zc), (0.0, 0.0, 1.0)), sun=(200, 62))
VIEWS['cut_axo_f2'] = dict(kind='persp', pos=(-55.0, -75.0, 70.0), tgt=(0.0, -5.0, 2.6), lens=35, res=(1400, 1000),
                           spp=24, exp=0.0, cut=((0.0, 0.0, 4.05), (0.0, 0.0, 1.0)), sun=(210, 55))
VIEWS['cut_axo_f3'] = dict(kind='persp', pos=(60.0, -70.0, 70.0), tgt=(0.0, 0.0, 6.6), lens=35, res=(1400, 1000),
                           spp=24, exp=0.0, cut=((0.0, 0.0, 8.05), (0.0, 0.0, 1.0)), sun=(160, 55))
VIEWS['cut_long_y-6'] = dict(kind='ortho', pos=(0.0, -70.0, 10.5), tgt=(0.0, 0.0, 10.5), scale=84.0,
                             res=(1600, 520), spp=24, exp=0.0, cut=((0.0, -6.0, 0.0), (0.0, -1.0, 0.0)),
                             sun=(180, 35))
VIEWS['cut_cross_x0.5'] = dict(kind='ortho', pos=(-70.0, -3.0, 10.5), tgt=(0.0, -3.0, 10.5), scale=74.0,
                               res=(1600, 580), spp=24, exp=0.0, cut=((0.5, 0.0, 0.0), (-1.0, 0.0, 0.0)),
                               sun=(270, 35))
VIEWS['top_roof'] = dict(kind='top', pos=(0.0, -3.0, 80.0), scale=84.0, res=(1600, 1440), spp=24, exp=0.0, cut=None,
                         sun=(200, 62))


def match(ref, pos, hdg, h, lens, res, pitch=0.0, sun=(200, 40)):
    """Matched view in ASSET-LOCAL coords (viewpoint_log.json): compass heading, height above grade (-0.62)."""
    hd, pt = math.radians(hdg), math.radians(pitch)
    z = h - 0.62
    tgt = (pos[0] + 50 * math.sin(hd) * math.cos(pt), pos[1] + 50 * math.cos(hd) * math.cos(pt), z + 50 * math.sin(pt))
    return dict(EXT, pos=(pos[0], pos[1], z), tgt=tgt, lens=lens, res=res, local=True, sun=sun, ref=ref)


# rough matches of the key reference photos (positions from viewpoint_log.json; lens/pitch estimated from the photos)
VIEWS['m_southwest'] = match('oep_wthr_southwest_view.jpg', (-75.0, -60.0), 50, 4.0, 24, (1600, 757), pitch=4)
VIEWS['m_southeast'] = match('southeast_andrew_2019_crop.jpg', (52.7, -38.9), 315, 2.5, 22, (1272, 945), pitch=6)
# north views: camera solved from the street-view frames (vanishing points, column pitch per row, corner height):
# all three Street View frames share f ~395 px at 1280 px width (HFOV ~117 deg, lens ~11.1 mm on 36 mm);
# sun placed as in the photos: north face in shade (north service), west face sunlit (NW), backlit from the SW (NE)
VIEWS['m_north_service'] = match('streetview_north_service_2017.png', (-0.9, 39.7), 180, 2.5, 11.1, (1280, 720),
                                 pitch=10.8, sun=(180, 40))
VIEWS['m_northwest'] = match('streetview_northwest_2017.png', (-43.9, 43.0), 135.8, 2.5, 11.1, (1280, 720),
                             pitch=8.4, sun=(250, 35))
VIEWS['m_northeast'] = match('streetview_northeast_connection_2017.png', (66.6, 42.9), 226, 2.5, 11.1, (1280, 720),
                             pitch=8.0, sun=(230, 30))
VIEWS['m_far_south'] = match('maps_far_front_georgeon_2017.png', (10.0, -125.0), 352, 1.6, 30, (1280, 720), pitch=4)


def P(v, key):
    return Vector(v[key]) if v.get('local') else L(v[key])


def setup_scene(asset_coll):
    sc = bpy.context.scene
    keep = set(o.name for o in asset_coll.all_objects)
    for o in sc.objects:
        if o.name not in keep:
            o.hide_render = True
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception:
        pass
    sc.cycles.max_bounces = 6
    sc.cycles.transparent_max_bounces = 24
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.cycles.sample_clamp_indirect = 4.0
    sc.render.film_transparent = False
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'JPEG'
    sc.render.image_settings.quality = 90
    try:
        sc.view_settings.view_transform = 'AgX'
    except Exception:
        pass
    w = bpy.data.worlds.new('XR_Sky')
    sc.world = w
    try:
        w.use_nodes = True
    except Exception:
        pass
    nt = w.node_tree
    bg = next((n for n in nt.nodes if n.type == 'BACKGROUND'), None) or nt.nodes.new('ShaderNodeBackground')
    out = next((n for n in nt.nodes if n.type == 'OUTPUT_WORLD'), None) or nt.nodes.new('ShaderNodeOutputWorld')
    nt.links.new(bg.outputs[0], out.inputs[0])
    bg.inputs[0].default_value = (0.60, 0.70, 0.86, 1.0)
    bg.inputs[1].default_value = 1.0
    me = bpy.data.meshes.new('XR_Ground')
    g = 300.0
    me.from_pydata([(-g, -g, -0.64), (g, -g, -0.64), (g, g, -0.64), (-g, g, -0.64)], [], [(0, 1, 2, 3)])
    gm = bpy.data.materials.new('XR_Ground')
    gm.diffuse_color = (0.20, 0.22, 0.17, 1.0)
    try:
        gm.use_nodes = True
        bsdf = next(n for n in gm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        bsdf.inputs['Base Color'].default_value = (0.20, 0.22, 0.17, 1.0)
        bsdf.inputs['Roughness'].default_value = 0.95
    except Exception:
        pass
    me.materials.append(gm)
    go = bpy.data.objects.new('XR_Ground', me)
    sc.collection.objects.link(go)
    sd = bpy.data.lights.new('XR_Sun', 'SUN')
    sd.energy = 3.5
    sd.angle = math.radians(1.0)
    so = bpy.data.objects.new('XR_Sun', sd)
    sc.collection.objects.link(so)
    cd = bpy.data.cameras.new('XR_Cam')
    cd.sensor_width = 36.0
    cd.clip_start = 0.05
    cd.clip_end = 600.0
    co = bpy.data.objects.new('XR_Cam', cd)
    sc.collection.objects.link(co)
    sc.camera = co
    return sc, so, co


def slice_asset(asset_coll, cut):
    co_w, n_w = L(cut[0]), Ln(cut[1])
    deps = bpy.context.evaluated_depsgraph_get()
    nb = nr = 0
    for o in list(asset_coll.all_objects):
        if o.type in ('FONT', 'CURVE'):
            bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
            if max((p - co_w).dot(n_w) for p in bb) > 0.0:
                o.hide_render = True
            continue
        if o.type != 'MESH' or o.data is None:
            continue
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        d = [(p - co_w).dot(n_w) for p in bb]
        if min(d) >= 0.0:
            o.hide_render = True
            nr += 1
            continue
        if max(d) <= 0.0:
            continue
        if len(o.modifiers):
            me = bpy.data.meshes.new_from_object(o.evaluated_get(deps))
            o.modifiers.clear()
            o.data = me
        elif o.data.users > 1:
            o.data = o.data.copy()
        M = o.matrix_world
        co_o = M.inverted() @ co_w
        n_o = (M.to_3x3().transposed() @ n_w).normalized()
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5, plane_co=co_o,
                               plane_no=n_o, clear_outer=True)
        bm.to_mesh(o.data)
        bm.free()
        nb += 1
    log('sliced', nb, 'objects, hid', nr)


def render_view(sc, sun, cam, name, v, out, spp_override, scale):
    az, el = math.radians(v['sun'][0]), math.radians(v['sun'][1])
    travel = Ln((-math.cos(el) * math.sin(az), -math.cos(el) * math.cos(az), -math.sin(el)))
    sun.rotation_euler = travel.to_track_quat('-Z', 'Y').to_euler()
    cd = cam.data
    pos = P(v, 'pos')
    cam.location = pos
    if v['kind'] == 'top':
        cd.type = 'ORTHO'
        cd.ortho_scale = v['scale']
        cam.rotation_euler = (0.0, 0.0, THETA)
    else:
        cd.type = 'ORTHO' if v['kind'] == 'ortho' else 'PERSP'
        if cd.type == 'ORTHO':
            cd.ortho_scale = v['scale']
        else:
            cd.lens = v['lens']
        cam.rotation_euler = (P(v, 'tgt') - pos).to_track_quat('-Z', 'Y').to_euler()
    sc.render.resolution_x = int(v['res'][0] * scale)
    sc.render.resolution_y = int(v['res'][1] * scale)
    sc.cycles.samples = spp_override or v['spp']
    sc.view_settings.exposure = v['exp']
    path = os.path.join(out, name + '.jpg')
    sc.render.filepath = path
    t = time.time()
    bpy.ops.render.render(write_still=True)
    log('rendered', name, '%.1fs' % (time.time() - t))
    meta = dict(v, samples=sc.cycles.samples, resolution=[sc.render.resolution_x, sc.render.resolution_y],
                engine='CYCLES', device='CPU', denoiser='OIDN', view_transform='AgX',
                coords=('asset local (viewpoint_log.json frame)' if v.get('local') else
                        'building frame (asset local = BF turned 0.38 deg CCW)'), file=os.path.basename(path))
    return meta


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--views', default='')
    ap.add_argument('--scale', type=float, default=1.0)
    ap.add_argument('--samples', type=int, default=0)
    a = ap.parse_args(argv)
    if not os.path.isabs(a.out):
        raise SystemExit('--out must be absolute')
    os.makedirs(a.out, exist_ok=True)
    asset = bpy.data.filepath
    names = [n for n in a.views.split(',') if n] or list(VIEWS)
    names = [n for n in names if VIEWS[n]['cut'] is None] + [n for n in names if VIEWS[n]['cut'] is not None]
    mp = os.path.join(a.out, 'render_meta_extra.json')
    meta = json.load(open(mp)) if os.path.exists(mp) else {}
    meta['_asset'] = asset
    state = None                      # None: file as opened; 'setup': lights and camera added; 'cut': sliced
    sc = sun = cam = None
    for name in names:
        v = VIEWS[name]
        if v['cut'] is not None:
            if state is not None:
                bpy.ops.wm.open_mainfile(filepath=asset, load_ui=False)
            ac = bpy.data.collections[COLL]
            sc, sun, cam = setup_scene(ac)
            slice_asset(ac, v['cut'])
            state = 'cut'
        else:
            if state == 'cut':
                bpy.ops.wm.open_mainfile(filepath=asset, load_ui=False)
                state = None
            if state is None:
                sc, sun, cam = setup_scene(bpy.data.collections[COLL])
                state = 'setup'
        meta[name] = render_view(sc, sun, cam, name, v, a.out, a.samples, a.scale)
        with open(mp, 'w') as f:
            json.dump(meta, f, indent=1)
    log('done', len(names), 'views ->', a.out)


if __name__ == '__main__':
    main()

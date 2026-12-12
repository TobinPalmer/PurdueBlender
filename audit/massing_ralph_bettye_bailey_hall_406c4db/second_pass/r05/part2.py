# Ralph & Bettye Bailey Hall (BALY), massing_ralph_bettye_bailey_hall_406c4db: second-pass builder part 2 (bpy).
# Materials, AssetRoot, first-pass interior carry-over, wall wings with openings, buff faces, south recess
# infills, watertable, frieze bands, parapets, copings and the SE well deck (r02: the MAIN / high-bay membranes
# moved to part 4 as tapered solids).
# exec'd by modular/buildings/build_massing_ralph_bettye_bailey_hall_406c4db_second_pass*.py after the geom part.
import bpy
import bmesh
import sp_kit as K

PFX = 'BALY'
OLD_NAME = 'Ralph & Bettye Bailey Hall'
INTERIOR_NAME = PFX + '_Interior_FirstFloorSchematic'
KEEP_REGEX = r'^(Ralph & Bettye Bailey Hall|BALY_Interior_FirstFloorSchematic)$'
OLD_PROPS = ('asset_id', 'gis_feature_id', 'interior_status', 'interior_source', 'documented_first_floor_spaces')
DEPTH = {'win': 0.17, 'door': 0.12, 'storefront': 0.14, 'cw': 0.14, 'glassdoor': 0.12, 'overhead': 0.15}


def make_materials(A):
    # r02 colour calibration against the r01 matched views (brick read pinker / greyer than photos P1, P2:
    # render chromaticity ~(0.38, 0.31, 0.31) vs photos (0.47, 0.30, 0.23) / (0.40, 0.32, 0.29); buff slightly
    # bluer): warmer brick and mortar, less blue in the buff. r01 values: red (0.33, 0.105, 0.065), mortar
    # (0.50, 0.49, 0.46), buff (0.60, 0.48, 0.31).
    # r03: in the official lighting the shaded N / W walls get a blue sky sheen from the default specular
    # (Specular IOR Level 0.5), which made the r01 red brick read mauve (linear b/g 0.95-0.97 against 0.64-0.88
    # in photos P4 / P5 / P6 / P8; change_log r03). The red brick and soldier course now use Specular IOR Level
    # BRICK_SPEC with a lighter, less saturated albedo (estimate from an r01 two-material fit; the r03 job renders
    # calibration swatches to check it) and more per-brick variation (P8 close-up). r02 red (0.37, 0.095, 0.050),
    # var 0.14, specular 0.5. r03 AHU: painted grey, not metallic; D4 shows its top at 0.60 of the membrane
    # brightness (linear G 0.41 vs 0.69) and slightly cooler, so 0.60 x the membrane albedo (r02: 0.40 grey,
    # metallic 0.5). r04 (RESEARCH ANSWER 6, D5): sunlit AHU cabinet linear (0.420, 0.435, 0.456) = 0.64-0.67 x
    # the sunlit white TPO luminance, cool grey (B/R 1.086) -> 0.65 x the membrane luminance with that tint
    # (r03: 0.45, 0.47, 0.46); the SE well deck is the same white TPO as MAIN / LR1 (it reads darker in aerials
    # only from shadow and sky occlusion), so it takes the membrane colour (r03: 0.30 grey).
    p = PFX + '_SP_'
    red, mortar = RED_BRICK, (0.47, 0.44, 0.38)
    pl = K.mat_plain
    A.mats.update({
        'brick': K.mat_brick(p + 'RedBrick', red, mortar, RED_VAR, 0.2032, 0.0677, 0.85),
        'buff': K.mat_brick(p + 'BuffBrick', (0.62, 0.50, 0.29), (0.62, 0.58, 0.48), 0.05, 0.2032, 0.0677, 0.82),
        'soldier': K.mat_brick(p + 'SoldierCourse', red, mortar, RED_VAR, 0.0677, 50.0, 0.85),
        'stone': pl(p + 'CastStone', (0.70, 0.63, 0.49), 0.78),
        'frame': pl(p + 'AnodizedAluminium', (0.55, 0.56, 0.57), 0.35, 0.8),
        'glass': K.mat_glass(p + 'Glazing', (0.035, 0.05, 0.05), 0.05),
        'membrane': pl(p + 'RoofMembrane', (0.78, 0.78, 0.76), 0.85),
        'deck': pl(p + 'WellDeck', (0.78, 0.78, 0.76), 0.85),     # r04: white TPO (ANSWER 6)
        'rtu': pl(p + 'RooftopUnit', (0.49, 0.51, 0.53), 0.5),   # r04: 0.65 x membrane luminance (ANSWER 6 D5)
        'canopy': pl(p + 'CanopyWhite', (0.80, 0.80, 0.78), 0.35),
        'black': pl(p + 'MatteBlack', (0.025, 0.025, 0.028), 0.4, 0.3),
        'white': pl(p + 'SculptureWhite', (0.75, 0.76, 0.77), 0.35, 0.2),
        'concrete': pl(p + 'Concrete', (0.52, 0.51, 0.48), 0.9),
        'overhead': pl(p + 'OverheadDoor', (0.62, 0.63, 0.64), 0.5, 0.3),
        'doormetal': pl(p + 'DoorMetal', (0.45, 0.46, 0.47), 0.5, 0.3),
        'rail': pl(p + 'Handrail', (0.80, 0.80, 0.80), 0.4, 0.2),
        'mulch': pl(p + 'PlanterMulch', (0.12, 0.08, 0.05), 0.95),
    })
    for key in ('brick', 'soldier'):
        A.mats[key].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = BRICK_SPEC


def _cut_flush(A, ob):
    """r03: boolean the pockets of the flush F2 windows (geom S2_WINDOWS) out of the south notch infill, with the
    same profile and depth as the Wing cutters on the MAIN walls (sp_kit Wing.opening / Wing.build)."""
    cb = bmesh.new(); n = 0
    for o in OPENINGS:
        if not o.get('flush'):
            continue
        a, t, nn, L = K.edge_frame(PL['MAIN'], o['edge'])
        prof = [(o['u0'], o['zb']), (o['u1'], o['zb']), (o['u1'], o['zt']), (o['u0'], o['zt'])]
        K.bm_profile_extrude(cb, a, t, nn, prof, -.53, 0.5, 0)
        n += 1
    if n != len(S2_WINDOWS):
        raise RuntimeError('expected %d flush openings, found %d' % (len(S2_WINDOWS), n))
    bmesh.ops.recalc_face_normals(cb, faces=cb.faces)
    cut = A.add_mesh(PFX + '_tmp_FlushCutter', cb, [A.mat('brick')])
    nf0 = len(ob.data.polygons)
    mod = ob.modifiers.new('cut', 'BOOLEAN'); mod.operation = 'DIFFERENCE'; mod.object = cut
    mod.solver = 'EXACT'
    dg = bpy.context.evaluated_depsgraph_get()
    newme = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    old = ob.data
    ob.modifiers.clear()
    ob.data = newme
    bpy.data.meshes.remove(old)
    bpy.data.objects.remove(cut, do_unlink=True)
    if len(newme.polygons) <= nf0:
        raise RuntimeError('flush window cut left the infill unchanged (%d -> %d faces)' % (nf0, len(newme.polygons)))
    print('BALY flush F2 window pockets cut into %s: %d -> %d faces' % (ob.name, nf0, len(newme.polygons)))


def ensure_root(A):
    """The first-pass file has no AssetRoot (fresh-open baseline): create one at identity."""
    if A.root is None:
        if bpy.data.objects.get('AssetRoot') is not None:
            raise RuntimeError('an AssetRoot object exists outside Asset_' + BID)
        A.root = bpy.data.objects.new('AssetRoot', None)
        A.root.empty_display_type = 'PLAIN_AXES'
        A.col.objects.link(A.root)
        print('BALY: created AssetRoot')
    M = A.root.matrix_world
    if any(abs(M[i][j] - (1.0 if i == j else 0.0)) > 1e-9 for i in range(4) for j in range(4)):
        raise RuntimeError('AssetRoot is not at identity')


def _inside(x, y, P):
    c = False
    for i in range(len(P)):
        (x0, y0), (x1, y1) = P[i], P[(i + 1) % len(P)]
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            c = not c
    return c


def _keep_interior(A, ob):
    """Rebuild of a second-pass file (r02+): the interior carried by an earlier revision is kept unchanged."""
    if ob.type != 'MESH' or ob.parent != A.root or A.col not in ob.users_collection:
        raise RuntimeError('%s is not a mesh under AssetRoot in Asset_%s' % (ob.name, BID))
    M = ob.matrix_world
    if any(abs(M[i][j] - (1.0 if i == j else 0.0)) > 1e-9 for i in range(4) for j in range(4)):
        raise RuntimeError('%s is not at identity' % ob.name)
    names = [m.name for m in ob.data.materials if m is not None]
    zs = [v.co.z for v in ob.data.vertices]
    if not ob.data.polygons or not names or not all(n.startswith('Bailey_Schematic') for n in names):
        raise RuntimeError('%s does not look like the carried schematic interior: %s' % (ob.name, names))
    if min(zs) < -1e-6:
        raise RuntimeError('kept interior reaches below z=0')
    print('BALY interior kept from the previous revision: %d faces, materials %s, z %.3f..%.3f, props %s'
          % (len(ob.data.polygons), names, min(zs), max(zs), sorted(ob.keys())))
    return ob


def carry_interior(A):
    """Keep the first-pass first-floor schematic room zones (faces with Bailey_Schematic* materials inside
    the GIS ring) as their own object; the old exterior shell faces are dropped. On a second-pass file the
    interior object carried by r01 is kept as is (KEEP_REGEX keeps it through the Asset() purge)."""
    old = bpy.data.objects.get(OLD_NAME)
    kept = bpy.data.objects.get(INTERIOR_NAME)
    if old is None and kept is not None:
        return _keep_interior(A, kept)
    if kept is not None:
        raise RuntimeError('both %r and %r exist' % (OLD_NAME, INTERIOR_NAME))
    if old is None or old.type != 'MESH':
        raise RuntimeError('first-pass object %r missing' % OLD_NAME)
    mats = list(old.data.materials)
    keep = [i for i, m in enumerate(mats) if m is not None and m.name.startswith('Bailey_Schematic')]
    remap = {i: k for k, i in enumerate(keep)}
    bm = bmesh.new(); bm.from_mesh(old.data); bm.transform(old.matrix_world)
    kill = []
    for f in bm.faces:
        c = f.calc_center_median()
        if f.material_index in remap and _inside(c.x, c.y, V):
            f.material_index = remap[f.material_index]
        else:
            kill.append(f)
    bmesh.ops.delete(bm, geom=kill, context='FACES')
    loose = [v for v in bm.verts if not v.link_faces]
    if loose:
        bmesh.ops.delete(bm, geom=loose, context='VERTS')
    if not bm.faces:
        raise RuntimeError('no first-pass schematic interior faces found')
    nf = len(bm.faces); zmin = min(v.co.z for v in bm.verts); zmax = max(v.co.z for v in bm.verts)
    props = {}
    for k in OLD_PROPS:
        if k in old.keys():
            v = old[k]
            props[k] = v.to_list() if hasattr(v, 'to_list') else (v.to_dict() if hasattr(v, 'to_dict') else v)
    oldme = old.data
    bpy.data.objects.remove(old, do_unlink=True)
    if oldme.users == 0:
        bpy.data.meshes.remove(oldme)
    ob = A.add_mesh(INTERIOR_NAME, bm, [mats[i] for i in keep])
    for k, v in props.items():
        ob[k] = v
    for k in ('asset_id', 'gis_feature_id'):
        if k in props:
            A.root[k] = props[k]
    print('BALY interior carried: %d faces, materials %s, z %.3f..%.3f, props %s'
          % (nf, [mats[i].name for i in keep], zmin, zmax, sorted(props)))
    if zmin < -1e-6:
        raise RuntimeError('carried interior reaches below z=0')
    return ob


def _grid(W, o, gd, deep, mw=0.065):
    a, t, n, L = W.edge(o['edge']); fr = W.part('frame')
    u0, u1, zb, zt = o['u0'], o['u1'], o['zb'], o['zt']
    for c in o['cols']:
        K.bm_box_oriented(fr, a, t, n, u0 + c - mw / 2, u0 + c + mw / 2, zb, zt, gd - 0.005, gd + deep)
    for r in o['rows']:
        K.bm_box_oriented(fr, a, t, n, u0, u1, r - mw / 2, r + mw / 2, gd - 0.005, gd + deep)


def _leaves(W, o, gd):
    """Glass door leaves: 0.10 stiles, 0.20 bottom rail, push bar ~1.0 m above the threshold."""
    a, t, n, L = W.edge(o['edge']); fr = W.part('frame')
    u0, zb, top = o['u0'], o['zb'], o['leaf_top']
    for la, lb in o['leaves']:
        for s0, s1 in ((la, la + 0.10), (lb - 0.10, lb)):
            K.bm_box_oriented(fr, a, t, n, u0 + s0, u0 + s1, zb, top, gd - 0.005, gd + 0.05)
        K.bm_box_oriented(fr, a, t, n, u0 + la, u0 + lb, zb, zb + 0.20, gd - 0.005, gd + 0.05)
        K.bm_box_oriented(fr, a, t, n, u0 + la + 0.10, u0 + lb - 0.10, zb + 0.98, zb + 1.03, gd + 0.05, gd + 0.09)


def add_openings(W, wing):
    for o in OPENINGS:
        if o['wing'] != wing:
            continue
        k = o['kind']; dep = DEPTH[k]; gd = -dep + 0.03
        u = 0.5 * (o['u0'] + o['u1']); w = o['u1'] - o['u0']; h = o['zt'] - o['zb']
        kw = dict(depth=dep, mull=(1, 1), frame_w=0.065, sill=False)
        if k == 'door':
            kw.update(glass_mat='doormetal', frame_mat='doormetal', frame_w=0.05)
        elif k == 'overhead':
            kw.update(glass_mat='overhead', frame_mat='doormetal', frame_w=0.06)
        W.opening(o['edge'], u, o['zb'], w, h, **kw)
        a, t, n, L = W.edge(o['edge'])
        if k in ('win', 'storefront', 'glassdoor'):
            _grid(W, o, gd, 0.05)
        if k == 'cw':
            _grid(W, o, gd, 0.10)
            K.bm_box_oriented(W.part('stone'), a, t, n, 0.0, L, 0.53, o['zb'] + 0.005, -0.12, 0.04)
        if 'leaves' in o:
            _leaves(W, o, gd)
        if k == 'win':
            if o.get('sill'):
                K.bm_box_oriented(W.part('stone'), a, t, n, o['u0'], o['u1'], o['zb'] - 0.09, o['zb'] + 0.005, -0.10, 0.04)
            K.bm_box_oriented(W.part('soldier'), a, t, n, o['u0'], o['u1'], o['zt'], o['zt'] + 0.20, 0.0, 0.004)
        if k == 'overhead':
            z = o['zb'] + 0.60
            while z < o['zt'] - 0.15:
                K.bm_box_oriented(W.part('doormetal'), a, t, n, o['u0'] + 0.06, o['u1'] - 0.06,
                                  z - 0.0125, z + 0.0125, gd, gd + 0.02)
                z += 0.60


def build_walls(A):
    walls = {}
    for wing, nm in (('MAIN', 'Main'), ('LR1', 'HighBay'), ('WELL', 'Well')):
        W = K.Wing(A, nm, PL[wing], 0.0, Z_ROOF[wing], wall_mat='brick')
        if [tuple(p) for p in W.P] != [tuple(p) for p in PL[wing]]:
            raise RuntimeError(wing + ' polygon was reordered by ccw()')
        add_openings(W, wing)
        W.cutters=[(a,t,n,profile,max(depth,.53)) for a,t,n,profile,depth in W.cutters]
        walls[wing] = W.build()
    me = walls['MAIN'].data
    bi = len(me.materials); me.materials.append(A.mat('buff'))
    nb = 0
    for p in me.polygons:
        c = p.center
        if (abs(p.normal.z) < 0.1 or 0.05 < c.z < Z_ROOF['MAIN'] - 0.05) and \
                any(x0 < c.x < x1 and y0 < c.y < y1 for (x0, x1), (y0, y1) in BUFF_BOXES):
            p.material_index = bi; nb += 1
    if nb == 0:
        raise RuntimeError('no buff faces assigned')
    build_infill(A)
    print('BALY walls built; buff faces', nb)
    return walls


def build_infill(A):
    """Fill both south recesses from the canopy soffit level (Z_NOTCH) to the MAIN deck, so the F2 wall is flush
    over them (D4); the bottom faces use the canopy material. r03 cuts the flush F2 window pockets into it."""
    bm = bmesh.new()
    for q in NOTCHES:
        K.bm_prism(bm, q, Z_NOTCH, Z_ROOF['MAIN'], 0)
    for f in bm.faces:
        if all(abs(v.co.z - Z_NOTCH) < 1e-6 for v in f.verts):
            f.material_index = 1
    infill = A.add_mesh(PFX + '_SouthRecessInfill', bm, [A.mat('brick'), A.mat('canopy')])
    _cut_flush(A, infill)
    K.uv_walls(infill)
    return infill


def _strip_obj(A, name, items, mat):
    bm = bmesh.new()
    for pts, d0, d1, z0, z1 in items:
        K.bm_prism(bm, strip(pts, d0, d1), z0, z1, 0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = A.add_mesh(PFX + '_' + name, bm, [A.mat(mat)])
    K.uv_walls(ob)
    return ob


def build_trims(A):
    zr = Z_ROOF['MAIN']
    _strip_obj(A, 'Watertable', [(r, -0.02, 0.012, 0.0, Z_WT) for r in WT_RUNS], 'buff')
    _strip_obj(A, 'WatertableCap', [(r, -0.02, 0.04, Z_WT, Z_WT_CAP) for r in WT_RUNS], 'stone')
    bands = [(r, -0.02, 0.025, z0, z1) for r in (RUN_A, RUN_B) for z0, z1 in BANDS_MAIN]
    bands += [(RUN_1ST, -0.02, 0.025, z0, z1) for z0, z1 in BANDS_1ST]
    _strip_obj(A, 'FriezeBands', bands, 'stone')
    par = [(r, -0.30, 0.0, zr, Z_PAR) for r in (RUN_A, RUN_B)]
    par += [(RUN_LR1, -0.30, 0.0, Z_ROOF['LR1'], Z_PAR1), (RUN_WELL, -0.30, 0.0, Z_ROOF['WELL'], Z_PAR1)]
    _strip_obj(A, 'Parapets', par, 'brick')
    cop = [(r, -0.33, 0.03, Z_PAR, Z_COP) for r in (RUN_A, RUN_B)]
    cop += [(r, -0.33, 0.03, Z_PAR1, Z_COP1) for r in (RUN_LR1, RUN_WELL)]
    cop += [(r, -0.33, 0.03, Z_BUFF_COP[0], Z_BUFF_COP[1]) for r in BUFF_RUNS]
    _strip_obj(A, 'Copings', cop, 'stone')
    # r02: the MAIN deck dropped to 10.00 under the tapered membrane, so the buff walls (e16, e21: no parapet)
    # are closed up to the underside of their coping.
    _strip_obj(A, 'BuffParapetFill', [(r, -0.30, 0.0, zr, Z_BUFF_COP[0]) for r in BUFF_RUNS], 'buff')
    bm = bmesh.new()
    K.bm_prism(bm, inset_poly(MEMBRANE_POLY['WELL'], MEMBRANE['WELL']), Z_ROOF['WELL'], Z_ROOF['WELL'] + 0.02, 0)
    A.add_mesh(PFX + '_WellDeck', bm, [A.mat('deck')])

# Ralph & Bettye Bailey Hall (BALY), massing_ralph_bettye_bailey_hall_406c4db: second-pass builder part 3 (bpy).
# N logo panel, lettering, wall sculptures, west and south canopies, south pier columns, concrete apron / recess
# floors / east stoops, the air-handling unit and duct bridges in the SE well, cleanup and main() (r02: the west
# steps, landing and handrails moved to part 4 as the ANSWER 3 site works; r03: the two r01 rooftop-unit boxes
# became the one 4-fan AHU of ANSWER 5; r04: AHU, hood, fan shrouds, ducts and plenum re-dimensioned from the
# LiDAR points of ANSWER 6).
# exec'd by modular/buildings/build_massing_ralph_bettye_bailey_hall_406c4db_second_pass*.py after part 2.
import json
import math
import os
import bpy
import bmesh
import sp_kit as K

# N logo-field sculpture outlines in (x east, z up) (dossier 4.6, P7 rectified): black wedge 0.28 proud,
# white note 0.16 proud, white disk 0.30 proud. The W entrance copy is the same group scaled 0.947.
SC_N = {'black': [(5.87, 6.90), (4.82, 6.43), (4.88, 3.94), (5.37, 3.66)],
        'white': [(4.81, 7.24), (3.87, 6.25), (4.81, 3.49), (4.95, 3.70), (4.95, 6.50)]}
SC_DISK = (5.08, 4.20, 0.29)
SC_PROUD = {'black': 0.28, 'white': 0.16, 'disk': 0.30}
SC_N_C = (4.87, 5.365)                   # N group centre (x, z)
SC_W_C, SC_W_K = (2.1367, 7.475), 0.947  # W group centre (u on e16, z) and scale
# Lettering boxes on MAIN edges (edge, text, u0, u1, z0, z1, d0, d1): W entrance buff wall e16, N logo field e1.
LETTERS = [(E_WE, 'BAILEY HALL', 0.3117, 3.9617, 4.50, 5.00, 0.03, 0.07),
           (E_WE, 'RALPH & BETTYE', 0.5417, 3.7317, 5.15, 5.45, 0.03, 0.07),
           (E_LOGO, 'RALPH & BETTYE', 1.340, 4.530, 2.77, 3.10, 0.042, 0.082),
           (E_LOGO, 'BAILEY HALL', 1.110, 4.760, 2.08, 2.58, 0.042, 0.082)]
# N logo panel on e1 (u = 7.8302 - x): 0.18 cast-stone border around a buff field, x 2.69-7.07, z 1.54-8.63.
LOGO_BORDER = [(0.76, 0.94, 1.54, 8.63), (4.96, 5.14, 1.54, 8.63), (0.94, 4.96, 1.54, 1.72), (0.94, 4.96, 8.45, 8.63)]
LOGO_FIELD = (0.94, 4.96, 1.72, 8.45)
# W entrance canopy: flat top 4.35, segmental soffit 3.80 at the ends -> 4.02 centre, projects 1.25 m.
WC_TOP, WC_END, WC_MID, WC_PROJ = 4.35, 3.80, 4.02, 1.25
# S canopy slab and its two columns (buff pier 0-1.15, cast-stone cap 1.15-1.25, white steel column).
S_CANOPY = ((-3.45, 5.55), (-21.30, -16.60), (4.74, 5.12))
S_PIERS = [(-2.52, -20.38), (4.03, -20.38)]
# r04: the SE well holds ONE packaged air-handling unit (ANSWER 5 / D4; dimensions from RESEARCH ANSWER 6, commit
# 9305a94b: L4 LiDAR points + D5 lossless PNG overlay, README 2.3 / 4.4 / 6.7). All parts stand on the deck slab
# (top 5.47; bases 1 cm into it) and overlap their neighbours by 1-2 cm, so no coplanar faces touch.
#   cabinet x 9.05..12.65, y -13.85..-8.85: west fan deck x < 10.40 top 8.28, east part top 8.33 (L4 n=43 median
#     8.31; east half p75 8.33);
#   4 fan shrouds 0.90 m across at x 9.73, y -9.45 / -10.68 / -11.91 / -13.14: bellmouth lips to 8.34 over the
#     8.28 fan deck (L4 maxima 8.29..8.35), black grilles inside;
#   south step / intake hood x 10.00..12.65, y -14.95..-13.85, top 8.16 at the cabinet -> 8.10 at the south edge
#     (L4 n=7, ~3 deg south pitch); the SW corner x 9.05..10.00 stays open deck (L-notch);
#   west duct bridge into MAIN y -12.05..-11.20, top 7.95 (ANSWER 6 estimate +-0.25 from a shadow edge);
#   lower NW side branch into MAIN y -10.00..-8.90, top 6.57 (L4 n=3);
#   north duct bridge into LR1 x 10.30..11.45, y -8.85..-5.30, top 8.07 (L4 n=4 at the parapet crossing);
#   lower stepped plenum x 8.75..10.00, y -8.85..-6.40, top 7.10 stepping down to 6.57 (L4 n=3 / n=4).
# Estimates (no measurement): the duct depths (bottoms 7.10 / 5.97 / 7.07) and the plenum step at y -7.10.
AHU_CAB = [((9.05, 10.41), (-13.85, -8.85), 8.28), ((10.40, 12.65), (-13.85, -8.85), 8.33)]
Z_AHU_BASE = 5.46
AHU_HOOD = ((10.00, 12.65), (-13.84, -14.95), (5.46, 8.16, 8.10))  # x; y cabinet -> S edge; z bottom, top N, top S
AHU_FANS = [(9.73, y) for y in (-9.45, -10.68, -11.91, -13.14)]
FAN_R, FAN_GRILLE_R, Z_FAN, Z_GRILLE = 0.45, 0.39, (8.27, 8.34), (8.335, 8.345)
DUCTS = [((7.83, 9.07), (-12.05, -11.20), (7.10, 7.95)),     # west duct bridge (2 cm into MAIN and the cabinet)
         ((7.83, 9.07), (-10.00, -8.90), (5.97, 6.57)),      # lower NW side branch
         ((10.30, 11.45), (-8.87, -5.28), (7.07, 8.07))]     # north duct bridge (2 cm into the cabinet and LR1)
PLENUM = [((8.75, 10.00), (-8.86, -7.10), 7.10), ((8.75, 10.00), (-7.11, -6.40), 6.57)]


def _rect(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def _sq(cx, cy, h):
    return _rect(cx - h, cx + h, cy - h, cy + h)


# S apron + the two recess floors (into the walls), and 1.5 x 0.9 stoops at the E doors (grade +0.18).
CONCRETE = [_rect(-3.45, 5.55, -21.30, -16.60), _rect(-2.06, 0.43, -16.60, -15.82), _rect(1.39, 3.88, -16.60, -16.24),
            _rect(13.95, 14.89, -4.955, -3.455), _rect(13.95, 14.89, -11.41, -9.91)]
Z_PAVE = 0.18


def _main_edge(i):
    return K.edge_frame(PL['MAIN'], i)


def _logo_panel(bm_stone, bm_buff):
    a, t, n, L = _main_edge(E_LOGO)
    for u0, u1, z0, z1 in LOGO_BORDER:
        K.bm_box_oriented(bm_stone, a, t, n, u0, u1, z0, z1, -0.02, 0.025)
    u0, u1, z0, z1 = LOGO_FIELD
    K.bm_box_oriented(bm_buff, a, t, n, u0, u1, z0, z1, -0.02, 0.012)


def _conv_n(x, z):
    return ux('MAIN', E_LOGO, x), z


def _conv_w(x, z):
    du = ux('MAIN', E_LOGO, x) - ux('MAIN', E_LOGO, SC_N_C[0])
    return SC_W_C[0] + SC_W_K * du, SC_W_C[1] + SC_W_K * (z - SC_N_C[1])


def _sculpture(bm_black, bm_white, edge, conv, base):
    """Extrude the sculpture group onto MAIN edge `edge`; base = face it sits on (d)."""
    a, t, n, L = _main_edge(edge)
    for key, bm in (('black', bm_black), ('white', bm_white)):
        K.bm_profile_extrude(bm, a, t, n, [conv(x, z) for x, z in SC_N[key]], 0.0, base + SC_PROUD[key])
    x0, z0, r = SC_DISK
    ring = [conv(x0 + r * math.cos(2 * math.pi * k / 32), z0 + r * math.sin(2 * math.pi * k / 32)) for k in range(32)]
    K.bm_profile_extrude(bm_white, a, t, n, ring, 0.0, base + SC_PROUD['disk'])


def _text(bm, s, edge, u0, u1, z0, z1, d0, d1):
    """Bfont text -> mesh via a temporary FONT curve (probed API, tools/probe_api.py), fitted to the box."""
    cu = bpy.data.curves.new('BALY_tmp_text', 'FONT')
    cu.body = s
    cu.extrude = 0.1
    ob = bpy.data.objects.new('BALY_tmp_text', cu)
    bpy.context.scene.collection.objects.link(ob)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.curves.remove(cu)
    co = [v.co.copy() for v in me.vertices]
    if len(co) < 50 or not me.polygons:
        raise RuntimeError('text %r produced no usable mesh (%d verts)' % (s, len(co)))
    lo = [min(c[k] for c in co) for k in range(3)]
    hi = [max(c[k] for c in co) for k in range(3)]
    a, t, n, L = _main_edge(edge)
    vs = []
    for c in co:
        u = u0 + (c.x - lo[0]) / (hi[0] - lo[0]) * (u1 - u0)
        z = z0 + (c.y - lo[1]) / (hi[1] - lo[1]) * (z1 - z0)
        d = d0 + (c.z - lo[2]) / (hi[2] - lo[2]) * (d1 - d0)
        vs.append(bm.verts.new((a.x + t.x * u + n.x * d, a.y + t.y * u + n.y * d, z)))
    for p in me.polygons:
        bm.faces.new([vs[i] for i in p.vertices])
    nf = len(me.polygons)
    bpy.data.meshes.remove(me)
    print('BALY text %r: %d verts %d faces, box u %.3f-%.3f z %.2f-%.2f' % (s, len(co), nf, u0, u1, z0, z1))


def _west_canopy(bm):
    a, t, n, L = _main_edge(E_WE)
    c, s = L / 2, WC_MID - WC_END
    R = (c * c + s * s) / (2 * s)
    soffit = []
    for k in range(25):
        u = -0.01 + (L + 0.02) * k / 24
        soffit.append((u, WC_MID - (R - math.sqrt(R * R - (u - c) ** 2))))
    K.bm_profile_extrude(bm, a, t, n, soffit + [(L + 0.01, WC_TOP), (-0.01, WC_TOP)], -0.02, WC_PROJ)


def _circle(cx, cy, r, n=20):
    return [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def _hood_block(bm, x0, x1, ya, yb, zb, za, zt):
    """Closed block over x0..x1, ya..yb with a flat bottom zb and a top sloping from za (at ya) to zt (at yb).
    (Named apart from part 4's _wedge_y: all parts share one namespace and part 4 is exec'd last.)"""
    v = [bm.verts.new(c) for c in ((x0, ya, zb), (x1, ya, zb), (x1, yb, zb), (x0, yb, zb),
                                   (x0, ya, za), (x1, ya, za), (x1, yb, zt), (x0, yb, zt))]
    for q in ((0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
        bm.faces.new([v[i] for i in q])


def _well_ahu(A):
    """r04 SE well AHU cabinet, south hood, fan shrouds (black grilles = material 1), duct bridges and the stepped
    plenum as one object (separate closed shells)."""
    bm = bmesh.new()
    for (x0, x1), (y0, y1), zt in AHU_CAB:
        K.bm_prism(bm, _rect(x0, x1, y0, y1), Z_AHU_BASE, zt)
    (hx0, hx1), (ya, yb), (hz0, hza, hzb) = AHU_HOOD
    _hood_block(bm, hx0, hx1, ya, yb, hz0, hza, hzb)
    for cx, cy in AHU_FANS:
        K.bm_prism(bm, _circle(cx, cy, FAN_R), Z_FAN[0], Z_FAN[1])
        K.bm_prism(bm, _circle(cx, cy, FAN_GRILLE_R), Z_GRILLE[0], Z_GRILLE[1], mat_index=1)
    for (dx0, dx1), (dy0, dy1), (dz0, dz1) in DUCTS:
        K.bm_prism(bm, _rect(dx0, dx1, dy0, dy1), dz0, dz1)
    for (px0, px1), (py0, py1), zt in PLENUM:
        K.bm_prism(bm, _rect(px0, px1, py0, py1), Z_AHU_BASE, zt)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    nf = len(bm.faces)
    K.uv_walls(A.add_mesh(PFX + '_WellAHUAndDucts', bm, [A.mat('rtu'), A.mat('black')]))
    print('BALY well AHU: %d faces, %d cabinet blocks, %d fans, %d ducts, %d plenum blocks'
          % (nf, len(AHU_CAB), len(AHU_FANS), len(DUCTS), len(PLENUM)))


def _south_canopy(bm_can, bm_buff, bm_stone):
    (x0, x1), (y0, y1), (z0, z1) = S_CANOPY
    K.bm_prism(bm_can, _rect(x0, x1, y0, y1), z0, z1)
    for cx, cy in S_PIERS:
        K.bm_prism(bm_buff, _sq(cx, cy, 0.38), 0.0, 1.15)
        K.bm_prism(bm_stone, _sq(cx, cy, 0.43), 1.15, 1.25)
        K.bm_prism(bm_can, _sq(cx, cy, 0.11), 1.25, z0)


def build_details(A):
    keys = ('logo_stone', 'logo_buff', 'letters', 'sc_black', 'sc_white', 'canopy', 'pier_buff', 'pier_stone',
            'paving')
    B = {k: bmesh.new() for k in keys}
    _logo_panel(B['logo_stone'], B['logo_buff'])
    _sculpture(B['sc_black'], B['sc_white'], E_LOGO, _conv_n, 0.012)
    _sculpture(B['sc_black'], B['sc_white'], E_WE, _conv_w, 0.0)
    for spec in LETTERS:
        _text(B['letters'], spec[1], spec[0], *spec[2:])
    _west_canopy(B['canopy'])
    _south_canopy(B['canopy'], B['pier_buff'], B['pier_stone'])
    for P in CONCRETE:
        K.bm_prism(B['paving'], P, 0.0, Z_PAVE)
    out = [('logo_stone', 'LogoPanelFrame', 'stone'), ('logo_buff', 'LogoPanelField', 'buff'),
           ('letters', 'Lettering', 'black'), ('sc_black', 'SculptureBlack', 'black'),
           ('sc_white', 'SculptureWhite', 'white'), ('canopy', 'CanopiesAndColumns', 'canopy'),
           ('pier_buff', 'SouthPierBases', 'buff'), ('pier_stone', 'SouthPierCaps', 'stone'),
           ('paving', 'SouthAndEastPaving', 'concrete')]
    for key, nm, mat in out:
        bm = B[key]
        if not bm.faces:
            raise RuntimeError('detail part %s is empty' % key)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        K.uv_walls(A.add_mesh(PFX + '_' + nm, bm, [A.mat(mat)]))
    _well_ahu(A)
    print('BALY details built:', [nm for _, nm, _ in out] + ['WellAHUAndDucts'])


def cleanup(A):
    """No linked libraries; drop unused datablocks; any external (unpacked) image still in use is an error."""
    if len(bpy.data.libraries):
        raise RuntimeError('linked libraries present: %s' % [lib.filepath for lib in bpy.data.libraries])
    for blk in (bpy.data.meshes, bpy.data.curves, bpy.data.materials, bpy.data.fonts):
        for d in list(blk):
            if d.users == 0:
                blk.remove(d)
    for im in list(bpy.data.images):
        if im.source == 'FILE' and im.packed_file is None:
            if im.users:
                raise RuntimeError('external image still in use: %s %s' % (im.name, im.filepath))
            print('BALY removed unused external image', im.name, im.filepath)
            bpy.data.images.remove(im)


def _summary(A):
    obs = list(A.col.all_objects)
    lo, hi = [1e9] * 3, [-1e9] * 3
    nv = nf = 0
    for o in obs:
        if o != A.root and o.parent != A.root:
            raise RuntimeError('object %s is not parented to AssetRoot' % o.name)
        if o.type != 'MESH':
            continue
        M = o.matrix_world
        nv += len(o.data.vertices); nf += len(o.data.polygons)
        for v in o.data.vertices:
            w = M @ v.co
            for k in range(3):
                lo[k] = min(lo[k], w[k]); hi[k] = max(hi[k], w[k])
    if lo[2] < -1e-6:
        raise RuntimeError('geometry below z=0: %.4f' % lo[2])
    return {'objects': len(obs), 'mesh_objects': sum(o.type == 'MESH' for o in obs), 'verts': nv, 'faces': nf,
            'bounds_min': [round(x, 4) for x in lo], 'bounds_max': [round(x, 4) for x in hi],
            'materials': sorted(m.name for m in bpy.data.materials), 'images': [im.name for im in bpy.data.images]}


def main():
    errs = check_plan(False)
    if errs:
        raise RuntimeError('plan check failed: %s' % errs)
    with open(SOURCE,"rb") as baseline:
        if hashlib.sha256(baseline.read()).hexdigest()!=SOURCE_SHA:
            raise ValueError("Bailey R05 requires the exact R01 asset")
    A = K.Asset(SOURCE, BID, prefix=PFX)
    A.path=ASSET
    bpy.context.preferences.filepaths.save_version=0
    ensure_root(A)
    make_materials(A)
    walls=build_walls(A)
    build_trims(A)
    build_details(A)
    build_site(A)
    build_roofs(A)
    import build_interior
    build_interior.build(A,K,walls,V,PL,MAIN_HI,Z_ROOF,inset_poly)
    cleanup(A)
    info = _summary(A)
    A.save()
    info['file_bytes'] = os.path.getsize(ASSET)
    info['suffix'] = SUFFIX
    print('BALY_BUILD_SUMMARY ' + json.dumps(info))

"""Forney Hall of Chemical Engineering (FRNY) - second-pass builder (Rossen batch).

Run (through the throttled wrapper, Cycles-only project):
  python audit/second_pass_rossen_next30/tools/run_blender.py --building massing_forney_hall_of_chemical_engineering_frny_d94ba3a -- \
      <ABS base.blend> --python modular/buildings/second_pass/build_massing_forney_hall_of_chemical_engineering_frny_d94ba3a_second_pass.py -- <ABS out.blend>

Base asset: first-pass file sha256 24d28f5617a7b9a9604812a49f7c9e855d75257ac4832ea44d7e8eed6d51b216.
The 11 first-pass exterior objects are deleted; the 10 first-pass interior objects
(FRNY_Schematic_Interior collection) are KEPT and their meshes rebuilt (brief 1.5).
All geometry is generated in a building frame (x' along the SE facade from the S corner,
y' along the SW facade) and baked into campus/local XY (placement identity, z=0 at grade).
Evidence and estimates: research/second_pass/buildings/<id>/README.md, interior_layout.md.
Revision history: audit/<id>/second_pass/change_log.md; per-revision copies build_<id>_second_pass_rNN.py.
"""
import bpy, bmesh, math, sys, os

BID = 'massing_forney_hall_of_chemical_engineering_frny_d94ba3a'
COLN = 'Asset_' + BID
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
if not argv:
    raise SystemExit('usage: ... -- <ABS out.blend>')
OUT = os.path.abspath(argv[0])

# ------------------------------------------------------------------ frame
SX, SY, EX, EY = -26.755, 193.22, 17.182, 229.45          # GIS S and E corners (campus XY)
_L = math.hypot(EX - SX, EY - SY)
CC, SS = (EX - SX) / _L, (EY - SY) / _L


def W3(p):
    return (SX + CC * p[0] - SS * p[1], SY + SS * p[0] + CC * p[1], p[2])


K = math.tan(math.radians(24.0))       # roof pitch (LiDAR fit)
SKEW = 0.003953                         # SW facade line x' = SKEW*y'


def xsw(y):
    return SKEW * y


# ------------------------------------------------------------------ mesh accumulator
def newell(pts):
    nx = ny = nz = 0.0
    n = len(pts)
    for i in range(n):
        a = pts[i]; b = pts[(i + 1) % n]
        nx += (a[1] - b[1]) * (a[2] + b[2]); ny += (a[2] - b[2]) * (a[0] + b[0]); nz += (a[0] - b[0]) * (a[1] + b[1])
    l = math.sqrt(nx * nx + ny * ny + nz * nz)
    return (0, 0, 1) if l < 1e-12 else (nx / l, ny / l, nz / l)


def auto_uv(pts):
    nx, ny, nz = newell(pts)
    if abs(nz) > 0.985:
        return [(p[0], p[1]) for p in pts]
    h = math.hypot(nx, ny)
    hx, hy = (nx / h, ny / h) if h > 1e-9 else (1.0, 0.0)
    tx, ty = -hy, hx
    sn = max(0.2, math.sqrt(max(0.0, 1 - nz * nz)))
    return [(p[0] * tx + p[1] * ty, p[2] / sn) for p in pts]


class MB:
    def __init__(self, name, mats=(), local=False, smooth_angle=None):
        # local=True: vertices stay in object space (prototype meshes for linked duplicates)
        self.name = name; self.mk = list(mats); self.v = []; self.f = []; self.fm = []; self.uv = []
        self.local = local; self.smooth_angle = smooth_angle

    def mi(self, key):
        if key not in self.mk:
            self.mk.append(key)
        return self.mk.index(key)

    def poly(self, pts, mat):
        if len(pts) < 3:
            return
        m = self.mi(mat)
        b = len(self.v)
        self.v.extend(pts); self.f.append(tuple(range(b, b + len(pts)))); self.fm.append(m)
        self.uv.extend(auto_uv(pts))

    def prism(self, P, z0, z1, mat, top=True, bot=True):
        n = len(P)
        for i in range(n):
            a = P[i]; b = P[(i + 1) % n]
            self.poly([(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)], mat)
        if top:
            self.poly([(p[0], p[1], z1) for p in P], mat)
        if bot:
            self.poly([(p[0], p[1], z0) for p in reversed(P)], mat)

    def box(self, x0, x1, y0, y1, z0, z1, mat, top=True, bot=True):
        self.prism([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1, mat, top, bot)

    def obox(self, O, t, n, s0, s1, d0, d1, z0, z1, mat):
        def c(s, d):
            return (O[0] + t[0] * s + n[0] * d, O[1] + t[1] * s + n[1] * d)
        self.prism([c(s0, d0), c(s1, d0), c(s1, d1), c(s0, d1)], z0, z1, mat)

    def cyl(self, cx, cy, r, z0, z1, mat, seg=16, top=True):
        P = [(cx + r * math.cos(2 * math.pi * i / seg), cy + r * math.sin(2 * math.pi * i / seg)) for i in range(seg)]
        self.prism(P, z0, z1, mat, top, True)

    def build(self, parent, col, obj=None):
        if not self.f:
            return obj
        me = bpy.data.meshes.new(self.name)
        me.from_pydata([tuple(p) if self.local else W3(p) for p in self.v], [], self.f)
        for k in self.mk:
            me.materials.append(MATS[k])
        me.polygons.foreach_set('material_index', self.fm)
        uvl = me.uv_layers.new(name='UVMap')
        uvl.data.foreach_set('uv', [c for uv in self.uv for c in uv])
        me.update()
        try:
            bm = bmesh.new(); bm.from_mesh(me)
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0004)
            if self.smooth_angle is not None:
                lim = math.radians(self.smooth_angle)
                for f in bm.faces:
                    f.smooth = True
                sharp = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > lim]
                if sharp:
                    bmesh.ops.split_edges(bm, edges=sharp)
            bm.to_mesh(me); bm.free(); me.update()
        except Exception as e:  # pragma: no cover
            print('remove_doubles failed', self.name, e)
        if obj is None:
            obj = bpy.data.objects.new(self.name, me)
            col.objects.link(obj)
        else:
            old = obj.data
            obj.data = me
            me.name = self.name
            if old is not None and old.users == 0 and isinstance(old, bpy.types.Mesh):
                bpy.data.meshes.remove(old)
        obj.parent = parent
        obj.matrix_parent_inverse.identity()
        obj.location = (0, 0, 0); obj.rotation_euler = (0, 0, 0); obj.scale = (1, 1, 1)
        return obj


# ------------------------------------------------------------------ open / clean
EXTERIOR_OLD = ['Forney Hall of Chemical Engineering (FRNY)', 'FRNY_Limestone_Belts_and_Window_Trim',
                'FRNY_Window_Glazing_and_Bronze_Frames', 'FRNY_Subtle_Brick_Pilaster_Bays', 'FRNY_Aged_Green_Roof_Coping',
                'FRNY_Southwest_Stone_Entrance_Portal', 'FRNY_Entrance_Identification', 'FRNY_Entrance_Subtitle',
                'FRNY_Entrance_Steps_and_Rails', 'FRNY_Roof_Exhaust_Vents', 'FRNY_Roof_Laboratory_HVAC_Units']
KEPT_INTERIOR = {
    'FRNY_Schematic_Floor_Plate_2', 'FRNY_Schematic_Floor_Plate_3', 'FRNY_Schematic_Floor_Plate_4',
    'FRNY_Schematic_Floor_Plate_5', 'FRNY_Schematic_Henson_Atrium_and_Distillation_Tower',
    'FRNY_Schematic_200_Seat_Auditorium', 'FRNY_Schematic_Lab_Benches_and_Partitions',
    'FRNY_Atrium_Interior_Label', 'FRNY_Auditorium_Interior_Label', 'FRNY_Laboratory_Interior_Label',
}
col = bpy.data.collections[COLN]
for nm in EXTERIOR_OLD:
    o = bpy.data.objects.get(nm)
    if o is not None:
        bpy.data.objects.remove(o, do_unlink=True)
# r04: idempotent rebuild — remove any prior second-pass generated objects while keeping AssetRoot + KEPT_INTERIOR
for o in list(col.all_objects):
    if o.name != 'AssetRoot' and o.name not in KEPT_INTERIOR:
        bpy.data.objects.remove(o, do_unlink=True)
for m in list(bpy.data.materials):
    if m.name.startswith('FRNY2_'):
        bpy.data.materials.remove(m, do_unlink=True)
root = bpy.data.objects.get('AssetRoot')
if root is None:
    root = bpy.data.objects.new('AssetRoot', None)
    col.objects.link(root)
if root.name not in col.objects:
    col.objects.link(root)
root.parent = None
root.location = (0, 0, 0); root.rotation_euler = (0, 0, 0); root.scale = (1, 1, 1)
icol = bpy.data.collections.get('FRNY_Schematic_Interior')
if icol is None:
    icol = bpy.data.collections.new('FRNY_Schematic_Interior'); col.children.link(icol)
ecol = bpy.data.collections.get('FRNY_SP_Exterior')
if ecol is None:
    ecol = bpy.data.collections.new('FRNY_SP_Exterior'); col.children.link(ecol)

# ------------------------------------------------------------------ materials (procedural)
MATS = {}


def base_mat(key, rgb, rough=0.6, metal=0.0):
    m = bpy.data.materials.new('FRNY2_' + key)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value = (*rgb, 1)
    p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    m.diffuse_color = (*rgb, 1)
    MATS[key] = m
    return m, nt, p


def tex_brick(nt, w, h, c1, c2, mortar, msize=0.009, offset=0.5):
    tc = nt.nodes.new('ShaderNodeTexCoord')
    bt = nt.nodes.new('ShaderNodeTexBrick')
    bt.offset = offset; bt.squash = 1.0
    bt.inputs['Scale'].default_value = 1.0
    bt.inputs['Brick Width'].default_value = w
    bt.inputs['Row Height'].default_value = h
    bt.inputs['Mortar Size'].default_value = msize
    bt.inputs['Color1'].default_value = (*c1, 1)
    bt.inputs['Color2'].default_value = (*c2, 1)
    bt.inputs['Mortar'].default_value = (*mortar, 1)
    nt.links.new(tc.outputs['UV'], bt.inputs['Vector'])
    return bt, tc


def _math(nt, op, a, b=None):
    n = nt.nodes.new('ShaderNodeMath'); n.operation = op
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = float(v)
        else:
            nt.links.new(v, n.inputs[i])
    return n.outputs[0]


def _mix(nt, a, b, fac, blend='MIX'):
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = blend
    if isinstance(fac, (int, float)):
        mx.inputs['Factor'].default_value = float(fac)
    else:
        nt.links.new(fac, mx.inputs['Factor'])
    for idx, v in ((6, a), (7, b)):
        if isinstance(v, tuple):
            mx.inputs[idx].default_value = (v[0], v[1], v[2], 1)
        else:
            nt.links.new(v, mx.inputs[idx])
    return mx.outputs[2]


def mat_brick(key, rgb, var=0.16, w=0.2032, h=0.0677, mortar=(0.24, 0.22, 0.19), flash=0.13, mottle=0.18):
    """r02: darker mortar, ~13 % flashed (dark-burnt) stretchers and large-scale mottling
    (F01/F02/P02 read a mottled dark-red field with recessed grey-brown joints)."""
    m, nt, p = base_mat(key, rgb, 0.86)
    c1 = tuple(min(1, x * (1 + var)) for x in rgb); c2 = tuple(x * (1 - var) for x in rgb)
    bt, tc = tex_brick(nt, w, h, c1, c2, mortar)
    out = bt.outputs['Color']
    if flash > 0:
        vm = nt.nodes.new('ShaderNodeVectorMath'); vm.operation = 'ADD'
        vm.inputs[1].default_value = (0.0, 38 * h, 0.0)
        nt.links.new(tc.outputs['UV'], vm.inputs[0])
        b2 = nt.nodes.new('ShaderNodeTexBrick'); b2.offset = 0.5; b2.squash = 1.0
        b2.inputs['Scale'].default_value = 1.0
        b2.inputs['Brick Width'].default_value = w
        b2.inputs['Row Height'].default_value = h
        b2.inputs['Mortar Size'].default_value = 0.0
        b2.inputs['Color1'].default_value = (1, 1, 1, 1)
        b2.inputs['Color2'].default_value = (0, 0, 0, 1)
        nt.links.new(vm.outputs[0], b2.inputs['Vector'])
        flag = _math(nt, 'MULTIPLY', _math(nt, 'LESS_THAN', b2.outputs['Color'], flash),
                     _math(nt, 'SUBTRACT', 1.0, bt.outputs['Fac']))
        out = _mix(nt, out, (rgb[0] * 0.45, rgb[1] * 0.42, rgb[2] * 0.40), flag)
    if mottle > 0:
        nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.8
        nz.inputs['Detail'].default_value = 3.0
        nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
        out = _mix(nt, out, nz.outputs['Fac'], mottle, 'MULTIPLY')
    nt.links.new(out, p.inputs['Base Color'])


def mat_basket(key, rgb, var=0.18, S=0.4064, mortar=(0.24, 0.22, 0.19)):
    """r02 spandrel panels: basket-weave brick (3 courses per square, alternating horizontal and
    vertical), as read in the F01/F02 close-ups; replaces the r01 diamond lattice."""
    m, nt, p = base_mat(key, rgb, 0.86)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['UV'], sep.inputs[0])

    def M(op, a, b=None):
        return _math(nt, op, a, b)
    a = M('DIVIDE', sep.outputs[0], S); b = M('DIVIDE', sep.outputs[1], S)
    fa = M('FRACT', a); fb = M('FRACT', b); ia = M('FLOOR', a); ib = M('FLOOR', b)
    par = M('MULTIPLY', M('FRACT', M('MULTIPLY', M('ADD', ia, ib), 0.5)), 2.0)
    c = M('ADD', fb, M('MULTIPLY', M('SUBTRACT', fa, fb), par))
    c3 = M('MULTIPLY', c, 3.0)
    line = M('LESS_THAN', M('FRACT', c3), 0.07)
    edge = M('MINIMUM', M('MINIMUM', fa, fb), M('MINIMUM', M('SUBTRACT', 1.0, fa), M('SUBTRACT', 1.0, fb)))
    mort = M('MAXIMUM', line, M('LESS_THAN', edge, 0.012))
    cx = nt.nodes.new('ShaderNodeCombineXYZ')
    nt.links.new(ia, cx.inputs[0]); nt.links.new(ib, cx.inputs[1]); nt.links.new(M('FLOOR', c3), cx.inputs[2])
    wn = nt.nodes.new('ShaderNodeTexWhiteNoise')
    nt.links.new(cx.outputs[0], wn.inputs['Vector'])
    c1 = tuple(min(1, x * (1 + var)) for x in rgb); c2 = tuple(x * (1 - var) for x in rgb)
    col = _mix(nt, c2, c1, wn.outputs['Value'])
    nt.links.new(_mix(nt, col, mortar, mort), p.inputs['Base Color'])


def mat_terrazzo(key, rgb, chip=(0.30, 0.29, 0.27), scale=45.0):
    m, nt, p = base_mat(key, rgb, 0.3)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = scale
    nt.links.new(tc.outputs['Object'], vo.inputs['Vector'])
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 8.0
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    base = _mix(nt, tuple(x * 0.94 for x in rgb), tuple(min(1, x * 1.05) for x in rgb), nz.outputs['Fac'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (*chip, 1); ramp.color_ramp.elements[1].color = (0.86, 0.84, 0.79, 1)
    nt.links.new(vo.outputs['Color'], ramp.inputs['Fac'])
    out = _mix(nt, base, ramp.outputs['Color'], _math(nt, 'LESS_THAN', vo.outputs['Distance'], 0.30))
    nt.links.new(out, p.inputs['Base Color'])


def mat_noise(key, rgb, rough=0.7, scale=6.0, var=0.12, metal=0.0, detail=4.0):
    m, nt, p = base_mat(key, rgb, rough, metal)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = detail
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (*[x * (1 - var) for x in rgb], 1)
    ramp.color_ramp.elements[1].color = (*[min(1, x * (1 + var)) for x in rgb], 1)
    nt.links.new(nz.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], p.inputs['Base Color'])


def mat_grid(key, rgb, w, h, line_rgb, msize=0.01, rough=0.7, var=0.04, offset=0.0, metal=0.0):
    m, nt, p = base_mat(key, rgb, rough, metal)
    c1 = tuple(min(1, x * (1 + var)) for x in rgb); c2 = tuple(x * (1 - var) for x in rgb)
    bt, tc = tex_brick(nt, w, h, c1, c2, line_rgb, msize, offset)
    nt.links.new(bt.outputs['Color'], p.inputs['Base Color'])


def mat_glass(key, tint=(0.62, 0.68, 0.70), refl=0.10):
    m = bpy.data.materials.new('FRNY2_' + key); m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n)
    outn = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0]
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (*tint, 1)
    gl = nt.nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.04
    gl.inputs['Color'].default_value = (0.85, 0.88, 0.9, 1)
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = refl; mr.inputs['To Max'].default_value = 0.65
    nt.links.new(lw.outputs['Facing'], mr.inputs['Value'])
    mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(mr.outputs['Result'], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(gl.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], outn.inputs['Surface'])
    m.diffuse_color = (0.2, 0.25, 0.28, 0.4)
    try:
        m.blend_method = 'BLEND'
    except Exception:
        pass
    MATS[key] = m


def mat_emit(key, rgb, strength):
    m = bpy.data.materials.new('FRNY2_' + key); m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n)
    outn = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0]
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (*rgb, 1); em.inputs[1].default_value = strength
    nt.links.new(em.outputs[0], outn.inputs['Surface'])
    m.diffuse_color = (*rgb, 1)
    MATS[key] = m


def mat_ceiling_light(key, rgb, strength, through_glass=0.35):
    """Emissive ceiling panel; seen through window glass (transparent depth > 0) it is dimmed to
    35 % so daylight exterior views read the glazing dark/reflective as in F01/P02 (documented)."""
    mat_emit(key, rgb, strength)
    nt = MATS[key].node_tree
    em = [n for n in nt.nodes if n.type == 'EMISSION'][0]
    lp = nt.nodes.new('ShaderNodeLightPath')
    gt = _math(nt, 'GREATER_THAN', lp.outputs['Transparent Depth'], 0.5)
    f = _math(nt, 'MULTIPLY', _math(nt, 'SUBTRACT', 1.0, _math(nt, 'MULTIPLY', gt, 1.0 - through_glass)), strength)
    nt.links.new(f, em.inputs[1])


def mat_bump_noise(nt, p, scale=18.0, detail=6.0, strength=0.35, dist=0.012):
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = detail
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = strength; bp.inputs['Distance'].default_value = dist
    nt.links.new(nz.outputs['Fac'], bp.inputs['Height'])
    nt.links.new(bp.outputs['Normal'], p.inputs['Normal'])


mat_brick('brick', (0.36, 0.115, 0.065))
mat_basket('brick_diaper', (0.35, 0.115, 0.066))
mat_brick('brick_frame', (0.39, 0.13, 0.075), 0.10, 0.1016, 0.0677, flash=0.0)   # spandrel soldier/header frame
# r05 P03: brighter warm sunlit orange-red brick + warm cream mortar on the 2004 addition
mat_brick('brick_new', (0.52, 0.21, 0.11), var=0.14, mortar=(0.48, 0.44, 0.37), flash=0.05, mottle=0.12)
mat_basket('brick_diaper_new', (0.51, 0.21, 0.11), var=0.15, mortar=(0.48, 0.44, 0.37))
mat_noise('stone', (0.62, 0.56, 0.45), 0.72, 3.0, 0.10)
mat_noise('stone_carve', (0.55, 0.49, 0.39), 0.74, 9.0, 0.22)
mat_bump_noise(MATS['stone_carve'].node_tree, MATS['stone_carve'].node_tree.nodes['Principled BSDF'], 24.0, 6.0, 0.35, 0.009)
mat_noise('stone_carve_dk', (0.37, 0.32, 0.25), 0.78, 12.0, 0.20)   # r05: deeper shadowed carved medallion dish
mat_bump_noise(MATS['stone_carve_dk'].node_tree, MATS['stone_carve_dk'].node_tree.nodes['Principled BSDF'], 28.0, 6.0, 0.40, 0.010)
# r04 P03: warm golden-buff Indiana limestone for 2004 addition bands, lintel, coping, crescent ashlar & split-face courses
mat_noise('stone_add', (0.79, 0.71, 0.53), 0.72, 3.0, 0.08)
mat_noise('stone_split', (0.74, 0.66, 0.48), 0.85, 16.0, 0.14, detail=8.0)
mat_bump_noise(MATS['stone_split'].node_tree, MATS['stone_split'].node_tree.nodes['Principled BSDF'], 30.0, 8.0, 0.60, 0.018)
base_mat('frame', (0.018, 0.018, 0.017), 0.42, 0.35)
base_mat('frame_alu', (0.05, 0.045, 0.04), 0.4, 0.6)
mat_glass('glass', (0.45, 0.49, 0.51), 0.14)     # r02: darker/more reflective (F01, P02 windows read dark with sky reflections)
mat_glass('glass_vest', (0.24, 0.26, 0.28), 0.16) # r05 P03: deep shadow dark glazing inside the recessed East vestibule
mat_glass('glass_sky', (0.90, 0.93, 0.94), 0.04)  # r04: ultra-clear atrium skylight to flood Henson Atrium with daylight (I04)
mat_glass('glass_int', (0.85, 0.88, 0.90), 0.05)
mat_grid('glassblock', (0.62, 0.68, 0.66), 0.2, 0.2, (0.5, 0.5, 0.48), 0.012, 0.25)
# r04 D07: variegated weathered clay-tile hipped roofs with macro weathering + tile bump
_tm, _tnt, _tp = base_mat('tile', (0.33, 0.115, 0.062), 0.68)
_tbt, _ttc = tex_brick(_tnt, 0.32, 0.24, (0.39, 0.14, 0.075), (0.26, 0.088, 0.048), (0.17, 0.058, 0.032), 0.016, 0.5)
_tnz = _tnt.nodes.new('ShaderNodeTexNoise'); _tnz.inputs['Scale'].default_value = 0.25; _tnz.inputs['Detail'].default_value = 4.0
_tnt.links.new(_ttc.outputs['Object'], _tnz.inputs['Vector'])
_tout = _mix(_tnt, _tbt.outputs['Color'], _tnz.outputs['Fac'], 0.22, 'MULTIPLY')
_tnt.links.new(_tout, _tp.inputs['Base Color'])
_tbp = _tnt.nodes.new('ShaderNodeBump'); _tbp.inputs['Strength'].default_value = 0.28; _tbp.inputs['Distance'].default_value = 0.012
_tnt.links.new(_tbt.outputs['Fac'], _tbp.inputs['Height']); _tnt.links.new(_tbp.outputs['Normal'], _tp.inputs['Normal'])
mat_noise('copper', (0.16, 0.34, 0.27), 0.55, 4.0, 0.22, 0.25)
mat_noise('copper_ridge', (0.17, 0.23, 0.19), 0.62, 5.0, 0.18, 0.32)   # r04 D07: weathered dark bronze-verdigris hip/ridge seams
mat_noise('membrane', (0.62, 0.62, 0.60), 0.92, 2.0, 0.05)
mat_noise('deck', (0.42, 0.42, 0.41), 0.9, 2.0, 0.06)
mat_grid('louvre', (0.40, 0.42, 0.43), 4.0, 0.12, (0.06, 0.06, 0.065), 0.035, 0.5, 0.02, 0.0, 0.4)
mat_grid('louvre_dk', (0.12, 0.125, 0.13), 4.0, 0.12, (0.03, 0.03, 0.032), 0.035, 0.5, 0.02, 0.0, 0.4)   # P02: dark louvred penthouse
mat_grid('louvre_v', (0.30, 0.23, 0.15), 0.12, 4.0, (0.09, 0.07, 0.045), 0.035, 0.42, 0.03, 0.0, 0.55)  # r05 P03: warm anodized bronze vertical louver (NE wide bay F3)
# r04 P03: warm golden-buff ashlar limestone for the curved crescent drum (with subtle large-scale stone variation)
_am, _ant, _ap = base_mat('ashlar', (0.82, 0.74, 0.56), 0.72)
_abt, _atc = tex_brick(_ant, 1.35, 0.62, (0.86, 0.78, 0.60), (0.77, 0.69, 0.51), (0.64, 0.58, 0.44), 0.005, 0.5)
_anz = _ant.nodes.new('ShaderNodeTexNoise'); _anz.inputs['Scale'].default_value = 1.4; _anz.inputs['Detail'].default_value = 3.0
_ant.links.new(_atc.outputs['Object'], _anz.inputs['Vector'])
_ant.links.new(_mix(_ant, _abt.outputs['Color'], _anz.outputs['Fac'], 0.08, 'MULTIPLY'), _ap.inputs['Base Color'])
mat_noise('metal_panel_dk', (0.075, 0.078, 0.082), 0.5, 1.0, 0.04, 0.3)
mat_noise('metal_panel', (0.55, 0.56, 0.56), 0.5, 1.0, 0.04, 0.3)
mat_noise('unit', (0.54, 0.55, 0.54), 0.45, 1.0, 0.05, 0.45)
base_mat('steel', (0.58, 0.60, 0.62), 0.28, 0.88)
base_mat('railing', (0.03, 0.03, 0.03), 0.4, 0.6)
mat_noise('concrete', (0.46, 0.45, 0.42), 0.85, 4.0, 0.08)
base_mat('door', (0.035, 0.03, 0.025), 0.45, 0.3)
base_mat('lamp', (0.03, 0.03, 0.03), 0.4, 0.5)
mat_emit('lamp_glow', (1.0, 0.88, 0.65), 4.5)
# interior
mat_noise('plaster', (0.79, 0.76, 0.69), 0.85, 2.0, 0.025)
mat_noise('plaster_white', (0.88, 0.87, 0.83), 0.80, 2.0, 0.015)
base_mat('wall_cut', (0.28, 0.27, 0.25), 0.90)     # r04: internal wall-core cap visible only in orthographic plan cuts
mat_grid('ceiling', (0.82, 0.82, 0.79), 0.6, 0.6, (0.62, 0.62, 0.60), 0.008, 0.88, 0.02)
mat_ceiling_light('ceiling_light', (1.0, 0.96, 0.88), 5.2, through_glass=0.18)
mat_ceiling_light('atrium_room_light', (1.0, 0.96, 0.88), 4.6, through_glass=0.80)  # r05 I05: bright interior-only G rooms seen through atrium glass
mat_ceiling_light('atrium_pendant', (1.0, 0.95, 0.84), 7.5, through_glass=0.18)   # r04 I04: bright cylindrical white pendants
mat_ceiling_light('atrium_skylight_fill', (0.95, 0.97, 1.0), 3.6, through_glass=0.05)  # r04: soft daylight diffuser in skylight wells
mat_ceiling_light('aud_light', (1.0, 0.92, 0.76), 5.2, through_glass=0.20)        # r04 I08: warm 3600K auditorium linear strips
mat_terrazzo('terrazzo', (0.74, 0.71, 0.65), chip=(0.45, 0.43, 0.39))             # r04 I03/I04/I05: bright cream terrazzo
mat_grid('vct', (0.56, 0.53, 0.47), 0.3048, 0.3048, (0.47, 0.45, 0.40), 0.004, 0.5, 0.05)
mat_grid('vct_dark', (0.19, 0.18, 0.17), 0.3048, 0.3048, (0.14, 0.135, 0.13), 0.004, 0.5, 0.07)   # corridor floor strips
mat_noise('membrane_lt', (0.80, 0.80, 0.78), 0.9, 2.0, 0.04)   # D07: penthouse roofs read white
mat_noise('carpet', (0.08, 0.09, 0.12), 0.95, 40.0, 0.2)
mat_noise('wood', (0.42, 0.24, 0.10), 0.42, 3.0, 0.16)
base_mat('seat', (0.08, 0.11, 0.22), 0.8)
base_mat('wainscot', (0.22, 0.09, 0.27), 0.5)
base_mat('atrium_ochre', (0.70, 0.50, 0.15), 0.55)          # r04 I04: signature golden-ochre/mustard Henson Atrium piers
base_mat('atrium_bronze', (0.16, 0.13, 0.10), 0.40, 0.65)   # r04 I04: dark bronze balcony fascia beam & posts
mat_noise('foliage', (0.11, 0.30, 0.08), 0.62, 18.0, 0.22)  # r05 I05: crisp natural ficus leaves (mid green)
base_mat('foliage_dk', (0.06, 0.20, 0.045), 0.65)           # r05 I05: deep shade ficus leaves
base_mat('foliage_lt', (0.19, 0.42, 0.11), 0.55)            # r05 I05: sunlit young ficus leaves
base_mat('accent_orange', (0.85, 0.34, 0.06), 0.55)
base_mat('accent_orange_dk', (0.64, 0.22, 0.04), 0.55)      # I01: orange surface at the far left
base_mat('accent_orange_lt', (0.95, 0.48, 0.18), 0.55)      # I01: lighter part of the pier
base_mat('frame_art', (0.05, 0.04, 0.035), 0.4)             # I02: corridor picture frames
base_mat('art_a', (0.50, 0.34, 0.14), 0.55)                 # I02: pinned photos / framed art (colour only)
base_mat('art_b', (0.20, 0.34, 0.46), 0.55)
base_mat('display_white', (0.86, 0.85, 0.82), 0.4)
base_mat('dark_panel', (0.035, 0.035, 0.04), 0.4)
base_mat('gold', (0.74, 0.56, 0.20), 0.32, 0.8)
base_mat('screen', (0.80, 0.81, 0.82), 0.55)        # auditorium projection screen (light)
base_mat('hex_grout', (0.55, 0.56, 0.56), 0.6)     # I03 hexagon tile wall: grout
base_mat('title_silver', (0.95, 0.95, 0.96), 0.28, 0.25)   # r05 I03: high-contrast bright satin-white metallic title
base_mat('poster', (0.24, 0.45, 0.56), 0.5)
base_mat('bench_top', (0.035, 0.035, 0.04), 0.3)
base_mat('cabinet', (0.58, 0.59, 0.55), 0.5)
base_mat('sign_ink', (0.03, 0.03, 0.03), 0.4)
base_mat('blind', (0.70, 0.69, 0.64), 0.7)
mat_grid('panel_cream', (0.90, 0.86, 0.76), 2.4, 0.47, (0.48, 0.44, 0.38), 0.006, 0.45, 0.015)   # r04 I01: bright cream horizontal strips
mat_noise('gold_hex', (0.72, 0.58, 0.14), 0.35, 14.0, 0.28, 0.45)  # r04 I01: veined warm gold hex tiles
base_mat('safety', (0.82, 0.60, 0.05), 0.5, 0.2)          # G014 yellow safety-lane floor stripes (RESEARCH ANSWER 8 c2)
# r03/r04 G014 (I06 / I07) and G140 (I08) finishes
base_mat('rig_grey', (0.26, 0.27, 0.28), 0.45, 0.35)       # medium-grey stair, decks, guard frames
base_mat('unistrut', (0.03, 0.03, 0.035), 0.55, 0.3)       # matte-black strut cages
base_mat('steel_cream', (0.78, 0.73, 0.58), 0.48, 0.18)    # warm cream-painted wide-flange frames, joists, deck
mat_grid('cmu', (0.82, 0.78, 0.65), 0.406, 0.203, (0.68, 0.64, 0.52), 0.008, 0.78, 0.03, 0.5)   # warm painted cream CMU
mat_noise('epoxy', (0.28, 0.29, 0.29), 0.35, 3.0, 0.04)    # medium-grey epoxy floor
# r04 I06: procedural woven diamond wire-mesh guard infill (visible steel wire lattice over transparent gaps)
_gm, _gnt, _gp = base_mat('guard_mesh', (0.22, 0.23, 0.24), 0.40, 0.75)
_gtc = _gnt.nodes.new('ShaderNodeTexCoord')
_gmap = _gnt.nodes.new('ShaderNodeMapping'); _gmap.inputs['Rotation'].default_value = (0.0, 0.0, math.radians(45.0))
_gnt.links.new(_gtc.outputs['UV'], _gmap.inputs['Vector'])
_gbt = _gnt.nodes.new('ShaderNodeTexBrick'); _gbt.offset = 0.0; _gbt.squash = 1.0
_gbt.inputs['Scale'].default_value = 1.0; _gbt.inputs['Brick Width'].default_value = 0.055; _gbt.inputs['Row Height'].default_value = 0.055
_gbt.inputs['Mortar Size'].default_value = 0.011
_gbt.inputs['Color1'].default_value = (0, 0, 0, 1); _gbt.inputs['Color2'].default_value = (0, 0, 0, 1)
_gbt.inputs['Mortar'].default_value = (1, 1, 1, 1)
_gnt.links.new(_gmap.outputs['Vector'], _gbt.inputs['Vector'])
_gnt.links.new(_gbt.outputs['Fac'], _gp.inputs['Alpha'])
try:
    _gm.blend_method = 'CLIP'
except Exception:
    pass
base_mat('board_blue', (0.30, 0.47, 0.68), 0.5)           # powder-blue experiment boards
base_mat('chair_dk', (0.09, 0.095, 0.11), 0.78)           # G140 charcoal upholstered swivel chairs
mat_noise('carpet_taupe', (0.34, 0.31, 0.27), 0.92, 40.0, 0.14)   # r04 I08: warm taupe-beige carpet
mat_noise('wood_light', (0.68, 0.52, 0.33), 0.48, 3.0, 0.12)      # r04 I08: warm honey-birch rear acoustic panels
mat_noise('aud_wall', (0.84, 0.79, 0.68), 0.80, 2.0, 0.02)        # r04 I08: warm cream auditorium side/front walls
base_mat('aud_desk', (0.88, 0.85, 0.77), 0.38)                    # r04 I08: warm ivory writing desks & modesty panels
mat_grid('aud_ceiling', (0.86, 0.83, 0.75), 0.6, 0.6, (0.68, 0.65, 0.59), 0.007, 0.85, 0.015)  # r04 I08: warm cream ceiling

# ------------------------------------------------------------------ helpers: polylines
def unit(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy)
    return (dx / l, dy / l), l


def rnorm(t):
    return (t[1], -t[0])


def line_int(p, t, q, u):
    den = t[0] * u[1] - t[1] * u[0]
    if abs(den) < 1e-9:
        return None
    s = ((q[0] - p[0]) * u[1] - (q[1] - p[1]) * u[0]) / den
    return (p[0] + t[0] * s, p[1] + t[1] * s)


def offpoly(pts, d, closed=False):
    n = len(pts); out = []
    for i in range(n):
        segs = []
        if i > 0 or closed:
            a, b = pts[i - 1], pts[i]; t, _ = unit(a, b); segs.append((a, t))
        if i < n - 1 or closed:
            a, b = pts[i], pts[(i + 1) % n]; t, _ = unit(a, b); segs.append((a, t))
        if len(segs) == 1:
            a, t = segs[0]; nn = rnorm(t)
            out.append((pts[i][0] + nn[0] * d, pts[i][1] + nn[1] * d))
        else:
            (a0, t0), (a1, t1) = segs
            n0, n1 = rnorm(t0), rnorm(t1)
            q = line_int((a0[0] + n0[0] * d, a0[1] + n0[1] * d), t0, (a1[0] + n1[0] * d, a1[1] + n1[1] * d), t1)
            out.append(q if q else (pts[i][0] + n1[0] * d, pts[i][1] + n1[1] * d))
    return out


def band_chain(mb, pts, z0, z1, d0, d1, mat, closed=False, caps=True, gaps=None):
    """Mitred horizontal band along a polyline (outward = right side), depth d0..d1 from the wall line.
    gaps: {segment index: [(s0, s1), ...]} openings (s measured from the segment start), capped."""
    A = offpoly(pts, d0, closed); B = offpoly(pts, d1, closed)
    n = len(pts); m = n if closed else n - 1
    gaps = gaps or {}

    def cap(a, b):
        mb.poly([(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)], mat)
    for i in range(m):
        j = (i + 1) % n
        st = [(A[i], B[i])]
        if i in gaps:
            t, _ = unit(pts[i], pts[j]); nn = rnorm(t)

            def at(s, d):
                return (pts[i][0] + t[0] * s + nn[0] * d, pts[i][1] + t[1] * s + nn[1] * d)
            for g0, g1 in sorted(gaps[i]):
                st += [(at(g0, d0), at(g0, d1)), (at(g1, d0), at(g1, d1))]
        st.append((A[j], B[j]))
        for k in range(0, len(st), 2):
            (a0, b0), (a1, b1) = st[k], st[k + 1]
            mb.poly([(b0[0], b0[1], z0), (b1[0], b1[1], z0), (b1[0], b1[1], z1), (b0[0], b0[1], z1)], mat)
            mb.poly([(a0[0], a0[1], z1), (b0[0], b0[1], z1), (b1[0], b1[1], z1), (a1[0], a1[1], z1)], mat)
            mb.poly([(a1[0], a1[1], z0), (b1[0], b1[1], z0), (b0[0], b0[1], z0), (a0[0], a0[1], z0)], mat)
            if k > 0:
                cap(a0, b0)
            if k + 2 < len(st):
                cap(a1, b1)
    if caps and not closed:
        for i in (0, n - 1):
            cap(A[i], B[i])


def fprism(mb, F, sz, d0, d1, mat):
    """Extrude an (s, z) outline of facade F between depths d0..d1 (front face outward)."""
    n = len(sz)
    area = sum(sz[i][0] * sz[(i + 1) % n][1] - sz[(i + 1) % n][0] * sz[i][1] for i in range(n))
    if area < 0:
        sz = list(reversed(sz))
    mb.poly([F.P(s, d1, z) for s, z in sz], mat)
    mb.poly([F.P(s, d0, z) for s, z in reversed(sz)], mat)
    for i in range(n):
        (s0, z0), (s1, z1) = sz[i], sz[(i + 1) % n]
        mb.poly([F.P(s0, d0, z0), F.P(s1, d0, z1), F.P(s1, d1, z1), F.P(s0, d1, z0)], mat)


def ellipse(sc, zc, a, b, seg=20):
    return [(sc + a * math.cos(2 * math.pi * i / seg), zc + b * math.sin(2 * math.pi * i / seg)) for i in range(seg)]


def seg_box(mb, p0, p1, r, mat, r2=None):
    """Bar between two frame points: half-width r (horizontal side) and r2 (default r) across it."""
    d = [p1[k] - p0[k] for k in range(3)]; L = math.sqrt(sum(c * c for c in d))
    if L < 1e-6:
        return
    u = [c / L for c in d]
    ref = (0.0, 0.0, 1.0) if abs(u[2]) < 0.9 else (1.0, 0.0, 0.0)
    a = [u[1] * ref[2] - u[2] * ref[1], u[2] * ref[0] - u[0] * ref[2], u[0] * ref[1] - u[1] * ref[0]]
    la = math.sqrt(sum(c * c for c in a)); a = [c / la * r for c in a]
    b = [u[1] * a[2] - u[2] * a[1], u[2] * a[0] - u[0] * a[2], u[0] * a[1] - u[1] * a[0]]
    if r2:
        b = [c * r2 / r for c in b]
    cs = [(1, 1), (-1, 1), (-1, -1), (1, -1)]
    P0 = [tuple(p0[k] + sa * a[k] + sb * b[k] for k in range(3)) for sa, sb in cs]
    P1 = [tuple(p1[k] + sa * a[k] + sb * b[k] for k in range(3)) for sa, sb in cs]
    for i in range(4):
        j = (i + 1) % 4
        mb.poly([P0[i], P0[j], P1[j], P1[i]], mat)
    mb.poly(list(reversed(P0)), mat); mb.poly(P1, mat)


def hcyl(mb, x0, x1, y, z, r, mat, seg=12):
    """Horizontal cylinder along x' (frame)."""
    ring = [(y + r * math.cos(2 * math.pi * i / seg), z + r * math.sin(2 * math.pi * i / seg)) for i in range(seg)]
    for i in range(seg):
        (y0, z0), (y1, z1) = ring[i], ring[(i + 1) % seg]
        mb.poly([(x0, y0, z0), (x0, y1, z1), (x1, y1, z1), (x1, y0, z0)], mat)
    mb.poly([(x0, yy, zz) for yy, zz in reversed(ring)], mat); mb.poly([(x1, yy, zz) for yy, zz in ring], mat)


def dome(mb, cx, cy, r, z, h, mat, seg=16, rings=3):
    """Elliptical dome cap (vessel heads) on a circle of radius r at height z, rise h."""
    prev = [(cx + r * math.cos(2 * math.pi * i / seg), cy + r * math.sin(2 * math.pi * i / seg), z) for i in range(seg)]
    for k in range(1, rings + 1):
        ang = (math.pi / 2) * k / rings
        rr = r * math.cos(ang); zz = z + h * math.sin(ang)
        if k == rings:
            for i in range(seg):
                mb.poly([prev[i], prev[(i + 1) % seg], (cx, cy, zz)], mat)
        else:
            cur = [(cx + rr * math.cos(2 * math.pi * i / seg), cy + rr * math.sin(2 * math.pi * i / seg), zz) for i in range(seg)]
            for i in range(seg):
                j = (i + 1) % seg
                mb.poly([prev[i], prev[j], cur[j], cur[i]], mat)
            prev = cur


def pipe(mb, p0, p1, r, mat, seg=8):
    """Open round pipe between two frame points."""
    d = [p1[k] - p0[k] for k in range(3)]; L = math.sqrt(sum(c * c for c in d))
    if L < 1e-6:
        return
    u = [c / L for c in d]
    ref = (0.0, 0.0, 1.0) if abs(u[2]) < 0.9 else (1.0, 0.0, 0.0)
    a = [u[1] * ref[2] - u[2] * ref[1], u[2] * ref[0] - u[0] * ref[2], u[0] * ref[1] - u[1] * ref[0]]
    la = math.sqrt(sum(c * c for c in a)); a = [c / la for c in a]
    b = [u[1] * a[2] - u[2] * a[1], u[2] * a[0] - u[0] * a[2], u[0] * a[1] - u[1] * a[0]]
    R = [[tuple(p[k] + r * (math.cos(2 * math.pi * i / seg) * a[k] + math.sin(2 * math.pi * i / seg) * b[k]) for k in range(3))
          for i in range(seg)] for p in (p0, p1)]
    for i in range(seg):
        j = (i + 1) % seg
        mb.poly([R[0][i], R[0][j], R[1][j], R[1][i]], mat)


def rail_run(mb, pa, pb, z, mat, h=1.07):
    """Industrial guardrail along pa-pb (frame XY) at deck level z: posts <= 1.8 m, top / mid rail, toe board."""
    L = math.hypot(pb[0] - pa[0], pb[1] - pa[1]); n = max(1, int(math.ceil(L / 1.8)))
    for k in range(n + 1):
        px = pa[0] + (pb[0] - pa[0]) * k / n; py = pa[1] + (pb[1] - pa[1]) * k / n
        mb.box(px - 0.025, px + 0.025, py - 0.025, py + 0.025, z, z + h, mat)
    seg_box(mb, (pa[0], pa[1], z + h - 0.02), (pb[0], pb[1], z + h - 0.02), 0.025, mat)
    seg_box(mb, (pa[0], pa[1], z + 0.53), (pb[0], pb[1], z + 0.53), 0.018, mat)
    seg_box(mb, (pa[0], pa[1], z + 0.05), (pb[0], pb[1], z + 0.05), 0.008, mat, 0.05)

# ------------------------------------------------------------------ facade (grid wall)
class Facade:
    def __init__(self, name, a, b, T=0.45, z0=0.0, z1=15.45, s_in=None):
        self.name = name; self.a = a; self.b = b
        self.t, self.L = unit(a, b); self.n = rnorm(self.t)
        self.T = T; self.z0 = z0; self.z1 = z1
        self.s_in = s_in if s_in else (0.0, self.L)
        self.cells = []      # (s0, s1, z0, z1, kind) kind: void | recess
        self.arches = []     # (sc, w, zs) semicircular heads inside a void rect
        self.circles = []    # (sc, zc, r) round openings inside a void square

    def P(self, s, d, z):
        return (self.a[0] + self.t[0] * s + self.n[0] * d, self.a[1] + self.t[1] * s + self.n[1] * d, z)

    def s_of(self, p):
        return (p[0] - self.a[0]) * self.t[0] + (p[1] - self.a[1]) * self.t[1]

    def build(self, mb, mat_out='brick', mat_in='plaster', mat_recess='brick_diaper', R=0.05):
        L, T = self.L, self.T
        sb = sorted(set([0.0, L] + [c[0] for c in self.cells] + [c[1] for c in self.cells]))
        zb = sorted(set([self.z0, self.z1] + [c[2] for c in self.cells] + [c[3] for c in self.cells]))
        sb = [s for s in sb if -1e-6 <= s <= L + 1e-6]
        ns, nz = len(sb) - 1, len(zb) - 1

        def kind(sm, zm):
            k = None
            for c in self.cells:
                if c[0] < sm < c[1] and c[2] < zm < c[3]:
                    if c[4] == 'void':
                        return 'void'
                    k = c[4]
            return k
        G = [[kind((sb[i] + sb[i + 1]) / 2, (zb[j] + zb[j + 1]) / 2) for j in range(nz)] for i in range(ns)]

        def front(k):
            return None if k == 'void' else (-R if k == 'recess' else 0.0)
        P = self.P
        for i in range(ns):
            s0, s1 = sb[i], sb[i + 1]
            i0 = self.s_in[0] if i == 0 else s0
            i1 = self.s_in[1] if i == ns - 1 else s1
            for j in range(nz):
                z0, z1 = zb[j], zb[j + 1]
                k = G[i][j]; f = front(k)
                if f is not None:
                    mo = mat_recess if k == 'recess' else mat_out
                    mb.poly([P(s0, f, z0), P(s1, f, z0), P(s1, f, z1), P(s0, f, z1)], mo)
                    mb.poly([P(i1, -T, z0), P(i0, -T, z0), P(i0, -T, z1), P(i1, -T, z1)], mat_in)
                # connections to the right neighbour (s = s1) and the upper neighbour (z = z1)
                if i < ns - 1:
                    f2 = front(G[i + 1][j])
                    if f is None and f2 is not None:
                        mb.poly([P(s1, f2, z0), P(s1, -T, z0), P(s1, -T, z1), P(s1, f2, z1)], mat_out)
                    elif f2 is None and f is not None:
                        mb.poly([P(s1, f, z0), P(s1, -T, z0), P(s1, -T, z1), P(s1, f, z1)], mat_out)
                    elif f is not None and abs(f - f2) > 1e-6:
                        mb.poly([P(s1, f, z0), P(s1, f2, z0), P(s1, f2, z1), P(s1, f, z1)], mat_out)
                if j < nz - 1:
                    f2 = front(G[i][j + 1])
                    if f is None and f2 is not None:
                        mb.poly([P(s0, f2, z1), P(s1, f2, z1), P(s1, -T, z1), P(s0, -T, z1)], mat_out)
                    elif f2 is None and f is not None:
                        mb.poly([P(s0, f, z1), P(s1, f, z1), P(s1, -T, z1), P(s0, -T, z1)], mat_out)
                    elif f is not None and abs(f - f2) > 1e-6:
                        mb.poly([P(s0, f, z1), P(s1, f, z1), P(s1, f2, z1), P(s0, f2, z1)], mat_out)
        si0, si1 = self.s_in
        mb.poly([P(0, 0, self.z1), P(L, 0, self.z1), P(si1, -T, self.z1), P(si0, -T, self.z1)], mat_out)
        # arch heads: fill the corners of the void rectangle outside the semicircle
        for sc, w, zs in self.arches:
            r = w / 2; seg = 12
            for side in (-1, 1):
                corner = (sc + side * r, zs + r)
                arc = [(sc + r * math.cos(math.pi / 2 + side * (-1) * 0 + (math.pi / 2) * k / seg * (1 if side < 0 else -1)),
                        zs + r * math.sin(math.pi / 2 + (math.pi / 2) * k / seg * (1 if side < 0 else -1))) for k in range(seg + 1)]
                for k in range(seg):
                    (u0, v0), (u1, v1) = arc[k], arc[k + 1]
                    for d in (0.0, -T):
                        mb.poly([P(corner[0], d, corner[1]), P(u0, d, v0), P(u1, d, v1)], mat_out if d == 0 else mat_in)
                    mb.poly([P(u0, 0, v0), P(u1, 0, v1), P(u1, -T, v1), P(u0, -T, v0)], mat_out)
        for sc, zc, r in self.circles:
            seg = 24
            pts = [(sc + r * math.cos(2 * math.pi * k / seg), zc + r * math.sin(2 * math.pi * k / seg)) for k in range(seg + 1)]
            for k in range(seg):
                (u0, v0), (u1, v1) = pts[k], pts[k + 1]
                ang = 2 * math.pi * (k + 0.5) / seg
                cu = sc + r * math.copysign(1, math.cos(ang)); cv = zc + r * math.copysign(1, math.sin(ang))
                for d in (0.0, -T):
                    mb.poly([P(cu, d, cv), P(u0, d, v0), P(u1, d, v1)], mat_out if d == 0 else mat_in)
                mb.poly([P(u0, 0, v0), P(u1, 0, v1), P(u1, -T, v1), P(u0, -T, v0)], mat_out)
            # fill the square corners exactly (triangles above cover only octant fans; add side quads)


def window(F, sc, w, z0, z1, mb_g, mb_f, mb_s, transom=None, mull=True, sill=True, gd=0.22, glass='glass',
           frame='frame', muntins=0, fw=0.065, sill_mat='stone'):
    F.cells.append((sc - w / 2, sc + w / 2, z0, z1, 'void'))
    P = F.P; s0, s1 = sc - w / 2, sc + w / 2
    mb_g.poly([P(s0, -gd, z0), P(s1, -gd, z0), P(s1, -gd, z1), P(s0, -gd, z1)], glass)
    d0, d1 = -gd - 0.03, -gd + 0.045
    O, t, n = F.a, F.t, F.n
    mb_f.obox(O, t, n, s0, s0 + fw, d0, d1, z0, z1, frame)
    mb_f.obox(O, t, n, s1 - fw, s1, d0, d1, z0, z1, frame)
    mb_f.obox(O, t, n, s0, s1, d0, d1, z0, z0 + fw, frame)
    mb_f.obox(O, t, n, s0, s1, d0, d1, z1 - fw, z1, frame)
    if mull:
        mw = 0.04 if fw >= 0.055 else 0.025
        mb_f.obox(O, t, n, sc - mw, sc + mw, d0, d1 + 0.01, z0, z1, frame)
    if transom is not None:
        tw = 0.035 if fw >= 0.055 else 0.022
        mb_f.obox(O, t, n, s0, s1, d0, d1 + 0.01, transom - tw, transom + tw, frame)
    for k in range(1, muntins + 1):
        zz = z0 + (min(z1, transom if transom else z1) - z0) * k / (muntins + 1)
        mb_f.obox(O, t, n, s0, s1, d0 + 0.01, d1 - 0.01, zz - 0.015, zz + 0.015, frame)
    if sill:
        mb_s.obox(O, t, n, s0 - 0.07, s1 + 0.07, -gd + 0.02, 0.06, z0 - 0.11, z0 + 0.012, sill_mat)


# ------------------------------------------------------------------ OLD BUILDING (1939 CMET / Forney)
Hm = 15.45                 # wall top (under soffit)
pH2, pH1, pW = (16.752, 50.739), (16.762, 67.326), (0.266, 67.283)
pP1, pP2 = (xsw(40.2), 40.2), (xsw(40.2) - 0.22, 40.2)
pP3, pP4 = (xsw(27.0) - 0.22, 27.0), (xsw(27.0), 27.0)
# r03: the SE wing's N face (JOG) runs to the 2004 NE wall plane x' 50.5 (README 5 / LiDAR: one coplanar NE wall)
pS, pE, pJ1, pJ0 = (0.0, 0.0), (56.949, 0.0), (56.95, 16.74), (50.5, 16.74)
CHAIN = [pH2, pH1, pW, pP1, pP2, pP3, pP4, pS, pE, pJ1, pJ0]
NAMES = ['hNE', 'NW', 'SWa', 'PR1', 'PAV', 'PR2', 'SWb', 'SE', 'NE', 'JOG']
INNER = offpoly(CHAIN, -0.45)
FAC = {}
for k, nm in enumerate(NAMES):
    a, b = CHAIN[k], CHAIN[k + 1]
    F = Facade(nm, a, b)
    F.s_in = (F.s_of(INNER[k]), F.s_of(INNER[k + 1]))
    FAC[nm] = F

mbG = MB('FRNY_SP_Window_Glass'); mbFr = MB('FRNY_SP_Window_Frames'); mbSt = MB('FRNY_SP_Limestone_Trim')
mbBr = MB('FRNY_SP_Brick_Details'); mbCu = MB('FRNY_SP_Copper_Gutters_Downspouts')

ROWS_OLD = [  # (z0, z1, width, transom, muntins); r02: G sits on the base course, F3 on its sill course
    (1.00, 2.80, 1.90, 2.30, 0),
    (4.35, 6.75, 1.95, 6.22, 1),
    (8.40, 10.75, 1.95, 10.23, 1),
    (12.25, 14.15, 1.80, None, 1),
]
SW_C = [3.617 * k for k in range(1, 8)] + [30.02, 33.64, 37.26] + [42.0 + 3.617 * i for i in range(7)]
SE_C = [3.559 * k for k in range(1, 16)]
NE_C = [2.27, 5.32, 8.37, 11.42, 14.47]


def sw_face_for(y):
    if y >= 40.2:
        return FAC['SWa']
    if y <= 27.0:
        return FAC['SWb']
    return FAC['PAV']


def spandrel(F, sc, w):
    """r02: basket-weave brick panel (recess) inside a soldier/header brick frame (F01/F02 close-ups)."""
    F.cells.append((sc - w / 2 + 0.11, sc + w / 2 - 0.11, 7.06, 8.09, 'recess'))
    s0, s1 = sc - w / 2, sc + w / 2
    for a, b, z0, z1 in ((s0, s1, 6.95, 7.06), (s0, s1, 8.09, 8.20), (s0, s0 + 0.11, 7.06, 8.09), (s1 - 0.11, s1, 7.06, 8.09)):
        mbBr.obox(F.a, F.t, F.n, a, b, -0.01, 0.015, z0, z1, 'brick_frame')


def put_row_windows(F, centres, rows, pilasters=True, spandrels=True, skip=()):
    for sc in centres:
        for ri, (z0, z1, w, tr, mu) in enumerate(rows):
            if (round(sc, 2), ri) in skip:
                continue
            window(F, sc, w, z0, z1, mbG, mbFr, mbSt, transom=tr, muntins=mu, sill=ri in (1, 2))
            if spandrels and ri == 1:
                spandrel(F, sc, w)
    if pilasters:
        cs = sorted(centres)
        for c0, c1 in zip(cs[:-1], cs[1:]):
            m = (c0 + c1) / 2
            if c1 - c0 < 2.9:
                continue
            mbBr.obox(F.a, F.t, F.n, m - 0.45, m + 0.45, -0.02, 0.10, 3.75, 10.90, 'brick')


# SW facade (17 bays; bay 9 = main portal on the projecting pavilion)
for y in SW_C:
    F = sw_face_for(y)
    sc = F.s_of((xsw(y) - (0.22 if F.name == 'PAV' else 0.0), y))
    if abs(y - 33.64) < 0.01:
        continue
    surround = F.name == 'PAV'
    for ri, (z0, z1, w, tr, mu) in enumerate(ROWS_OLD):
        window(F, sc, w, z0, z1, mbG, mbFr, mbSt, transom=tr, muntins=mu, sill=ri in (1, 2))
        if ri == 1 and not surround:
            spandrel(F, sc, w)
        if surround and ri in (1, 2, 3):      # pavilion windows carry limestone surrounds (F01 zoom)
            zt = min(z1 + 0.2, 10.88) if ri == 2 else z1 + 0.2     # stop under the 10.90 stone strip
            for s0, s1 in ((sc - w / 2 - 0.2, sc - w / 2), (sc + w / 2, sc + w / 2 + 0.2)):
                mbSt.obox(F.a, F.t, F.n, s0, s1, -0.02, 0.065, z0 - 0.1, zt, 'stone')
            mbSt.obox(F.a, F.t, F.n, sc - w / 2 - 0.2, sc + w / 2 + 0.2, -0.02, 0.075, z1, zt if ri == 2 else z1 + 0.22, 'stone')
for nm in ('SWa', 'SWb'):
    F = FAC[nm]
    cs = sorted(F.s_of((xsw(y), y)) for y in SW_C if (y >= 40.2 if nm == 'SWa' else y <= 27.0))
    for c0, c1 in zip(cs[:-1], cs[1:]):
        m = (c0 + c1) / 2
        mbBr.obox(F.a, F.t, F.n, m - 0.45, m + 0.45, -0.02, 0.10, 3.75, 10.90, 'brick')
# SE facade (15 bays; bay 8 = SE entrance)
F = FAC['SE']
for i, x in enumerate(SE_C):
    if i == 7:
        continue
    for ri, (z0, z1, w, tr, mu) in enumerate(ROWS_OLD):
        window(F, x, w, z0, z1, mbG, mbFr, mbSt, transom=tr, muntins=mu, sill=ri in (1, 2))
        if ri == 1:
            spandrel(F, x, w)
for c0, c1 in zip(SE_C[:-1], SE_C[1:]):
    m = (c0 + c1) / 2
    if abs(m - SE_C[7]) < 2.0:
        continue
    mbBr.obox(F.a, F.t, F.n, m - 0.45, m + 0.45, -0.02, 0.10, 3.75, 10.90, 'brick')
# SE entrance bay (D03, F02 crop): paired glazed doors + transom, glass-block stair windows, F3 window
xe = SE_C[7]
DW, DH = 0.85, 4.45      # r02: door head ~ F1 sill level (F02 crop scale; estimate)
F.cells.append((xe - DW, xe + DW, 0.76, DH, 'void'))
O, t, n = F.a, F.t, F.n
for s0, s1 in ((xe - DW, xe - DW + 0.09), (xe + DW - 0.09, xe + DW), (xe - 0.035, xe + 0.035)):
    mbFr.obox(O, t, n, s0, s1, -0.36, -0.28, 0.76, DH, 'door')        # stiles + meeting stile
mbFr.obox(O, t, n, xe - DW, xe + DW, -0.36, -0.29, 0.76, 1.15, 'door')    # bottom rails / kick panels
mbFr.obox(O, t, n, xe - DW, xe + DW, -0.36, -0.27, 3.35, 3.45, 'door')    # transom bar
mbFr.obox(O, t, n, xe - DW, xe + DW, -0.36, -0.28, DH - 0.08, DH, 'door') # head
for s0, s1, z0, z1 in ((xe - DW + 0.09, xe - 0.035, 1.15, 3.35), (xe + 0.035, xe + DW - 0.09, 1.15, 3.35),
                       (xe - DW + 0.09, xe + DW - 0.09, 3.45, DH - 0.08)):
    mbG.poly([F.P(s0, -0.32, z0), F.P(s1, -0.32, z0), F.P(s1, -0.32, z1), F.P(s0, -0.32, z1)], 'glass')
for u in (-0.13, 0.13):
    mbFr.obox(O, t, n, xe + u - 0.015, xe + u + 0.015, -0.28, -0.24, 1.55, 2.45, 'steel')     # pull bars
for z0, z1 in ((6.0, 7.15), (9.55, 10.75)):
    F.cells.append((xe - 0.95, xe + 0.95, z0, z1, 'void'))
    mbG.poly([F.P(xe - 0.95, -0.2, z0), F.P(xe + 0.95, -0.2, z0), F.P(xe + 0.95, -0.2, z1), F.P(xe - 0.95, -0.2, z1)], 'glassblock')
    mbSt.obox(F.a, F.t, F.n, xe - 1.02, xe + 1.02, -0.18, 0.06, z0 - 0.11, z0 + 0.012, 'stone')
window(F, xe, 1.80, 12.25, 14.15, mbG, mbFr, mbSt, muntins=1, sill=False)
# NE end face (5 bays, low confidence) and head block faces (5 bays each, estimate)
put_row_windows(FAC['NE'], NE_C, ROWS_OLD)
FN = FAC['NW']
put_row_windows(FN, [FN.L - c for c in [2.27, 5.30, 8.33, 11.36, 14.39]], ROWS_OLD)
FH = FAC['hNE']
put_row_windows(FH, [2.0, 5.0, 8.0, 11.0, 14.3], ROWS_OLD)
# r03: SE-wing N face above the 2004 vestibule: one bay on the SE facade's last bay line (estimate), F1-F3 only
FJ = FAC['JOG']; xj = FJ.s_of((SE_C[14], 16.74))
for ri, (z0, z1, w, tr, mu) in enumerate(ROWS_OLD):
    if ri == 0:
        continue          # G sits behind the 1-storey vestibule (x' 50.5-55.51)
    window(FJ, xj, w, z0, z1, mbG, mbFr, mbSt, transom=tr, muntins=mu, sill=ri in (1, 2))
spandrel(FJ, xj, ROWS_OLD[1][2])

# ---- main SW portal (F01 zoom, GIS stepped jambs): bay 9, y'=33.64
FP = FAC['PAV']
scp = FP.s_of((xsw(33.64) - 0.22, 33.64))
WO = 3.42; ZS = 6.85 - WO / 2
FP.cells.append((scp - WO / 2, scp + WO / 2, 0.0, 6.85, 'void'))
FP.arches.append((scp, WO, ZS))
mbP = MB('FRNY_SP_Main_Portal_SW', smooth_angle=35.0)
O, t, n = FP.a, FP.t, FP.n
orders = [(1.71, 0.00, -0.15), (1.56, -0.15, -0.30), (1.41, -0.30, -0.45), (1.26, -0.45, -0.58)]
for hw, dA, dB in orders:   # recessed stone orders with semicircular heads
    seg = 16
    for side in (-1, 1):
        mbP.obox(O, t, n, scp + side * hw - (0.15 if side > 0 else 0) * 0 - (0.15 if side < 0 else 0) + (0 if side < 0 else -0.0),
                 scp + side * hw + (0.0 if side < 0 else 0.0), dB, dA, 0.0, ZS, 'stone') if False else None
        s_a, s_b = (scp - hw, scp - hw + 0.15) if side < 0 else (scp + hw - 0.15, scp + hw)
        mbP.obox(O, t, n, s_a, s_b, dB, dA, 0.0, ZS, 'stone')
    r0, r1 = hw - 0.15, hw
    for k in range(seg):
        a0 = math.pi * k / seg; a1 = math.pi * (k + 1) / seg
        q = [(scp + r1 * math.cos(a0), ZS + r1 * math.sin(a0)), (scp + r1 * math.cos(a1), ZS + r1 * math.sin(a1)),
             (scp + r0 * math.cos(a1), ZS + r0 * math.sin(a1)), (scp + r0 * math.cos(a0), ZS + r0 * math.sin(a0))]
        for d in (dA, dB):
            mbP.poly([FP.P(u, d, v) for u, v in q], 'stone')
        mbP.poly([FP.P(q[0][0], dA, q[0][1]), FP.P(q[1][0], dA, q[1][1]), FP.P(q[1][0], dB, q[1][1]), FP.P(q[0][0], dB, q[0][1])], 'stone')
        mbP.poly([FP.P(q[3][0], dA, q[3][1]), FP.P(q[2][0], dA, q[2][1]), FP.P(q[2][0], dB, q[2][1]), FP.P(q[3][0], dB, q[3][1])], 'stone')
# outer voussoir ring + quoined jambs projecting from the pavilion face
seg = 13
for k in range(seg):
    a0 = math.pi * k / seg; a1 = math.pi * (k + 1) / seg
    r0, r1 = WO / 2, WO / 2 + (0.55 if k % 2 == 0 else 0.42)
    q = [(scp + r1 * math.cos(a0), ZS + r1 * math.sin(a0)), (scp + r1 * math.cos(a1), ZS + r1 * math.sin(a1)),
         (scp + r0 * math.cos(a1), ZS + r0 * math.sin(a1)), (scp + r0 * math.cos(a0), ZS + r0 * math.sin(a0))]
    for d in (-0.02, 0.07):
        mbP.poly([FP.P(u, d, v) for u, v in q], 'stone')
    for i0, i1 in ((0, 1), (1, 2), (2, 3), (3, 0)):
        mbP.poly([FP.P(q[i0][0], -0.02, q[i0][1]), FP.P(q[i1][0], -0.02, q[i1][1]), FP.P(q[i1][0], 0.07, q[i1][1]), FP.P(q[i0][0], 0.07, q[i0][1])], 'stone')
for side in (-1, 1):
    for qi in range(7):
        z0 = 0.5 + qi * (ZS - 0.5) / 7; z1 = z0 + (ZS - 0.5) / 7 - 0.02
        wq = 0.55 if qi % 2 == 0 else 0.40
        s_a, s_b = (scp - WO / 2 - wq, scp - WO / 2) if side < 0 else (scp + WO / 2, scp + WO / 2 + wq)
        mbP.obox(O, t, n, s_a, s_b, -0.02, 0.07, z0, z1, 'stone')
    s_a, s_b = (scp - WO / 2 - 0.6, scp - WO / 2) if side < 0 else (scp + WO / 2, scp + WO / 2 + 0.6)
    mbP.obox(O, t, n, s_a, s_b, -0.02, 0.09, 0.0, 0.5, 'stone')
# door, fanlight, threshold platform, steps, rails
DD = -0.62
mbP.obox(O, t, n, scp - 1.11, scp + 1.11, DD - 0.06, DD, 0.5, ZS, 'door')
mbG.poly([FP.P(scp - 0.85, DD + 0.005, 3.0), FP.P(scp + 0.85, DD + 0.005, 3.0), FP.P(scp + 0.85, DD + 0.005, 3.55), FP.P(scp - 0.85, DD + 0.005, 3.55)], 'glass')
for k in range(12):
    a0 = math.pi * k / 12; a1 = math.pi * (k + 1) / 12; r = 1.11
    mbG.poly([FP.P(scp, DD + 0.005, ZS), FP.P(scp + r * math.cos(a0), DD + 0.005, ZS + r * math.sin(a0)), FP.P(scp + r * math.cos(a1), DD + 0.005, ZS + r * math.sin(a1))], 'glass')
for u in (-0.55, 0.0, 0.55):
    mbP.obox(O, t, n, scp + u - 0.03, scp + u + 0.03, DD + 0.0, DD + 0.04, ZS, ZS + 1.0 * math.cos(math.asin(min(0.99, abs(u) / 1.11))), 'frame')
mbP.obox(O, t, n, scp - 1.11, scp + 1.11, DD + 0.0, DD + 0.04, ZS - 0.05, ZS + 0.03, 'frame')
mbP.obox(O, t, n, scp - 0.02, scp + 0.02, DD + 0.0, DD + 0.03, 0.5, 3.0, 'frame')
mbP.obox(O, t, n, scp - 1.7, scp + 1.7, DD, 0.0, 0.0, 0.5, 'stone')
for i in range(4):
    mbP.obox(O, t, n, scp - 2.3, scp + 2.3, 0.0, 1.6 - i * 0.4, 0.0, 0.125 * (i + 1), 'stone')
for side in (-1.25, 1.25):
    for zz, dd in ((1.4, 0.0), ):
        pass
    p0 = FP.P(scp + side, 1.55, 0.95); p1 = FP.P(scp + side, 0.1, 1.42)
    mbP.obox(O, t, n, scp + side - 0.025, scp + side + 0.025, 0.1, 1.55, 0.0, 0.0, 'railing') if False else None
    mbP.obox(O, t, n, scp + side - 0.025, scp + side + 0.025, 1.45, 1.5, 0.0, 0.95, 'railing')
    mbP.obox(O, t, n, scp + side - 0.025, scp + side + 0.025, 0.1, 0.15, 0.5, 1.42, 'railing')
    mbP.obox(O, t, n, scp + side - 0.03, scp + side + 0.03, 0.1, 1.5, 0.98, 1.02, 'railing')
# r04: carved roundel medallion relief at F2 level (F01/P02/D04): stepped molded ring, bead collar, recessed dish,
# raised ChE heraldic shield + distillation retort/flask motif + flanking laurel wreath leaves
mc = (scp, 9.6)
fprism(mbP, FP, ellipse(mc[0], mc[1], 0.76, 0.76, 36), -0.02, 0.075, 'stone')          # outer stone rim
fprism(mbP, FP, ellipse(mc[0], mc[1], 0.65, 0.65, 32), 0.075, 0.115, 'stone')          # stepped inner collar
for k in range(28):                                                                    # molded bead-and-reel ring
    ang = 2 * math.pi * k / 28
    fprism(mbP, FP, ellipse(mc[0] + 0.695 * math.cos(ang), mc[1] + 0.695 * math.sin(ang), 0.036, 0.036, 10),
           0.075, 0.125, 'stone_carve')
# recessed inner dish ring (hollow groove between collar and central seal relief)
for k in range(32):
    a0, a1 = 2 * math.pi * k / 32, 2 * math.pi * (k + 1) / 32
    r_o, r_i = 0.59, 0.50
    for dA, dB, m_ in ((0.065, 0.115, 'stone'),):
        q = [(mc[0] + r_o * math.cos(a0), mc[1] + r_o * math.sin(a0)),
             (mc[0] + r_o * math.cos(a1), mc[1] + r_o * math.sin(a1)),
             (mc[0] + r_i * math.cos(a1), mc[1] + r_i * math.sin(a1)),
             (mc[0] + r_i * math.cos(a0), mc[1] + r_i * math.sin(a0))]
        mbP.poly([FP.P(u, dB, v) for u, v in q], m_)
        mbP.poly([FP.P(q[3][0], dA, q[3][1]), FP.P(q[2][0], dA, q[2][1]),
                  FP.P(q[2][0], dB, q[2][1]), FP.P(q[3][0], dB, q[3][1])], 'stone_carve')
fprism(mbP, FP, ellipse(mc[0], mc[1], 0.50, 0.50, 28), 0.040, 0.058, 'stone_carve_dk') # r05: deep shadowed carved dish
# flanking laurel wreath leaves inside the recessed field (deeper relief projection for crisp shadow contrast)
for side in (-1, 1):
    for j in range(9):
        ang = math.radians(-68 + 17 * j)
        lx = mc[0] + side * 0.39 * math.cos(ang)
        lz = mc[1] + 0.39 * math.sin(ang)
        fprism(mbP, FP, ellipse(lx, lz, 0.052, 0.033, 8), 0.056, 0.120, 'stone')
# central carved heraldic shield + stylized chemical flask / retort & top scroll bar
shield = [
    (mc[0] - 0.24, mc[1] + 0.24), (mc[0] + 0.24, mc[1] + 0.24),
    (mc[0] + 0.24, mc[1] - 0.02), (mc[0] + 0.16, mc[1] - 0.20),
    (mc[0], mc[1] - 0.32), (mc[0] - 0.16, mc[1] - 0.20), (mc[0] - 0.24, mc[1] - 0.02),
]
fprism(mbP, FP, shield, 0.056, 0.125, 'stone')
fprism(mbP, FP, [(mc[0] + (u - mc[0]) * 0.78, mc[1] + (v - mc[1]) * 0.78) for u, v in shield], 0.125, 0.142, 'stone_carve_dk')
fprism(mbP, FP, ellipse(mc[0], mc[1] - 0.06, 0.115, 0.115, 16), 0.140, 0.175, 'stone') # flask bulb relief
fprism(mbP, FP, [(mc[0] - 0.048, mc[1] + 0.02), (mc[0] + 0.048, mc[1] + 0.02),
                 (mc[0] + 0.048, mc[1] + 0.19), (mc[0] - 0.048, mc[1] + 0.19)], 0.140, 0.175, 'stone')  # flask neck
fprism(mbP, FP, [(mc[0] - 0.18, mc[1] + 0.26), (mc[0] + 0.18, mc[1] + 0.26),
                 (mc[0] + 0.14, mc[1] + 0.34), (mc[0] - 0.14, mc[1] + 0.34)], 0.058, 0.132, 'stone')    # crest crown
window(FP, scp, 1.80, 12.25, 14.15, mbG, mbFr, mbSt, muntins=1, sill=False)
for s0, s1 in ((scp - 1.1, scp - 0.9), (scp + 0.9, scp + 1.1)):
    mbSt.obox(O, t, n, s0, s1, -0.02, 0.06, 12.25, 14.15, 'stone')

# ---- SE entrance surround (D03, F02 crop x3): pilasters, entablature, broken scroll pediment, cartouche,
#      wall lantern, five steps with pipe rails, planter.  Heights are estimates (+-0.15 m).
FS = FAC['SE']; O, t, n = FS.a, FS.t, FS.n
mbE = MB('FRNY_SP_SE_Entrance', smooth_angle=35.0)
for side in (-1, 1):
    a, b = sorted((xe + side * DW, xe + side * 1.21))
    mbE.obox(O, t, n, a - 0.02, b + 0.02, -0.02, 0.20, 0.76, 1.05, 'stone')      # plinth
    mbE.obox(O, t, n, a, b, -0.02, 0.15, 1.05, 4.37, 'stone')                     # shaft
    for fl in range(3):                                                           # r04: crisp classical pilaster flutes
        fs0 = a + 0.04 + fl * (b - a - 0.08) / 3
        mbE.obox(O, t, n, fs0, fs0 + 0.045, 0.15, 0.172, 1.15, 4.28, 'stone')
    mbE.obox(O, t, n, a - 0.04, b + 0.04, -0.02, 0.22, 4.37, 4.55, 'stone')       # capital
mbE.obox(O, t, n, xe - DW, xe + DW, -0.02, 0.12, DH, 4.55, 'stone')               # lintel
mbE.obox(O, t, n, xe - 1.30, xe + 1.30, -0.02, 0.22, 4.55, 4.75, 'stone')         # architrave
mbE.obox(O, t, n, xe - 1.27, xe + 1.27, -0.02, 0.20, 4.75, 4.99, 'stone_carve')   # frieze
mbE.obox(O, t, n, xe - 1.44, xe + 1.44, -0.02, 0.31, 4.99, 5.15, 'stone')         # cornice
for side in (-1, 1):   # r04: smooth 24-seg swan-neck broken pediment with stepped classical moldings & spiral volutes (D03)
    ps_o, ps_i = xe + side * 1.44, xe + side * 0.36
    N_OG = 24
    ps_top = [(ps_o + (ps_i - ps_o) * k / N_OG, 5.26 + 0.48 * (3 * (k / N_OG) ** 2 - 2 * (k / N_OG) ** 3)) for k in range(N_OG + 1)]
    fprism(mbE, FS, [(ps_o, 5.15), (ps_i, 5.15)] + ps_top[::-1], -0.02, 0.21, 'stone')             # recessed tympanum half
    fprism(mbE, FS, [(s, z - 0.14) for s, z in ps_top] + [(s, z - 0.06) for s, z in ps_top[::-1]],
           0.20, 0.26, 'stone_carve')                                                              # bed molding
    fprism(mbE, FS, [(s, z - 0.07) for s, z in ps_top] + [(s, z + 0.03) for s, z in ps_top[::-1]],
           -0.02, 0.32, 'stone')                                                                   # projecting cyma corona
    fprism(mbE, FS, [(s, z + 0.02) for s, z in ps_top] + [(s, z + 0.055) for s, z in ps_top[::-1]],
           0.24, 0.34, 'stone')                                                                    # crown fillet
    # sculpted volute scroll + concentric spiral eye
    fprism(mbE, FS, ellipse(ps_i, 5.71, 0.145, 0.145, 24), 0.0, 0.32, 'stone')
    fprism(mbE, FS, ellipse(ps_i + side * 0.015, 5.70, 0.095, 0.095, 20), 0.31, 0.345, 'stone_carve')
    fprism(mbE, FS, ellipse(ps_i + side * 0.02, 5.70, 0.048, 0.048, 16), 0.34, 0.365, 'stone')
    # carved swag/scroll relief inside tympanum flanking the cartouche
    fprism(mbE, FS, ellipse(xe + side * 0.68, 5.33, 0.22, 0.08, 16), 0.20, 0.245, 'stone_carve')
mbE.obox(O, t, n, xe - 0.18, xe + 0.18, -0.02, 0.22, 5.15, 5.23, 'stone')                          # cartouche plinth
fprism(mbE, FS, ellipse(xe, 5.51, 0.23, 0.30, 28), -0.02, 0.26, 'stone')                           # baroque cartouche frame
fprism(mbE, FS, ellipse(xe, 5.51, 0.16, 0.22, 24), 0.25, 0.295, 'stone_carve')                     # recessed carved field
fprism(mbE, FS, [(xe - 0.09, 5.60), (xe + 0.09, 5.60), (xe + 0.07, 5.44), (xe, 5.36), (xe - 0.07, 5.44)],
       0.29, 0.325, 'stone')                                                                       # central crest shield
fprism(mbE, FS, ellipse(xe, 5.83, 0.075, 0.055, 16), 0.08, 0.25, 'stone')                          # finial urn cap (< sill 5.89)
LX = xe + 1.62     # wall lantern right of the right pilaster, above the water table (F02 crop)
mbE.obox(O, t, n, LX - 0.07, LX + 0.07, 0.0, 0.03, 4.00, 4.56, 'lamp')            # back plate
mbE.obox(O, t, n, LX - 0.02, LX + 0.02, 0.03, 0.20, 4.38, 4.42, 'lamp')           # arm
mbE.obox(O, t, n, LX - 0.10, LX + 0.10, 0.11, 0.31, 4.06, 4.14, 'lamp')           # base
mbE.obox(O, t, n, LX - 0.085, LX + 0.085, 0.125, 0.295, 4.14, 4.54, 'lamp_glow')  # lantern glass
mbE.obox(O, t, n, LX - 0.11, LX + 0.11, 0.10, 0.32, 4.54, 4.62, 'lamp')           # cap
mbE.obox(O, t, n, LX - 0.03, LX + 0.03, 0.18, 0.24, 4.62, 4.68, 'lamp')           # finial
for i in range(5):                                                                 # 5 risers x 0.152
    mbE.obox(O, t, n, xe - 1.6, xe + 1.6, 0.0, 1.9 - i * 0.38, 0.0, 0.152 * (i + 1), 'stone')
for side in (-1, 1):   # sloped pipe rails with posts (F02 crop: light painted pipe)
    s = xe + side * 1.45
    for d, zb in ((1.80, 0.152), (0.40, 0.76)):
        seg_box(mbE, FS.P(s, d, zb), FS.P(s, d, zb + 0.92), 0.022, 'steel')
    seg_box(mbE, FS.P(s, 1.80, 1.072), FS.P(s, 0.40, 1.68), 0.022, 'steel')
    seg_box(mbE, FS.P(s, 0.40, 1.68), FS.P(s, 0.08, 1.68), 0.022, 'steel')
    seg_box(mbE, FS.P(s, 1.80, 0.62), FS.P(s, 0.40, 1.22), 0.016, 'steel')       # mid rail
mbE.obox(O, t, n, xe + 1.85, xe + 3.05, 0.25, 1.45, 0.0, 0.70, 'stone')           # planter (F02 crop)
mbE.obox(O, t, n, xe + 1.93, xe + 2.97, 0.33, 1.37, 0.70, 0.72, 'deck')           # planter soil

# ---- continuous limestone / brick courses around the old building (r02 course schedule, F01/F02/P01)
mbBand = MB('FRNY_SP_Limestone_Courses')
GAP_LO = {NAMES.index('SE'): [(xe - 1.22, xe + 1.22)], NAMES.index('PAV'): [(scp - 2.11, scp + 2.11)]}
band_chain(mbBand, CHAIN, 0.0, 1.00, -0.02, 0.06, 'stone', gaps=GAP_LO)    # dressed base course (to the G sills)
band_chain(mbBand, CHAIN, 3.35, 3.75, -0.02, 0.09, 'stone', gaps=GAP_LO)   # water table (stops at the portals)
band_chain(mbBand, CHAIN, 10.90, 11.00, -0.02, 0.07, 'stone')              # thin stone strip
band_chain(mbBr, CHAIN, 11.00, 11.25, -0.02, 0.02, 'brick')                # brick dentil course
band_chain(mbBand, CHAIN, 11.25, 11.35, -0.02, 0.07, 'stone')              # thin stone strip
band_chain(mbBand, CHAIN, 12.05, 12.25, -0.02, 0.09, 'stone')              # F3 sill course
band_chain(mbBand, CHAIN, 14.75, 14.95, -0.02, 0.10, 'stone')              # cornice bed
band_chain(mbBand, CHAIN, 14.95, 15.25, -0.02, 0.30, 'stone')              # corona
band_chain(mbBand, CHAIN, 15.25, 15.40, -0.02, 0.22, 'stone')
band_chain(mbBr, CHAIN, 14.35, 14.75, -0.02, 0.025, 'brick')               # frieze
# brick dentils (F01 zoom): in the 11.00-11.25 brick course and in the frieze
for k, nm in enumerate(NAMES):
    F = FAC[nm]
    if F.L < 1.0:
        continue
    nd = int(F.L / 0.30)
    for i in range(nd):
        s = (i + 0.5) * F.L / nd
        mbBr.obox(F.a, F.t, F.n, s - 0.06, s + 0.06, 0.02, 0.06, 11.03, 11.22, 'brick')
        mbBr.obox(F.a, F.t, F.n, s - 0.06, s + 0.06, 0.02, 0.07, 14.42, 14.70, 'brick')

# ---- build old facades
mbWall = MB('FRNY_SP_Walls_1939')
for nm in NAMES:
    FAC[nm].build(mbWall)
# courtyard (now atrium) faces of the 1939 wings: SW wing inner wall, SE end, NW end
ATR = (12.6, 16.8, 16.9, 50.74)


def courtyard_face(name, a, b, centres, rows, z1, door_at=None):
    F = Facade(name, a, b, T=0.40, z1=z1)
    for sc in centres:
        for ri, (z0, zz1, w, tr, mu) in enumerate(rows):
            if door_at is not None and abs(sc - door_at) < 0.1 and ri == 0:
                F.cells.append((sc - 1.0, sc + 1.0, 0.15, 3.0, 'void'))
                continue
            window(F, sc, w * 0.9, z0, zz1, mbG, mbFr, mbSt, transom=tr, muntins=0, glass='glass_int')
    F.build(mbWall, 'brick', 'plaster')
    return F


# outer (brick) faces point INTO the atrium (Facade normal = right of a->b)
A_sw = (12.6 + xsw(50.74), 50.74); B_sw = (12.6 + xsw(16.9), 16.9)
F_at = Facade('tmp', B_sw, A_sw)
cent = [F_at.s_of((12.6 + xsw(y), y)) for y in [18.085, 21.702, 25.319, 30.02, 33.64, 37.26, 42.0, 45.617]]
courtyard_face('ATSW', B_sw, A_sw, cent, ROWS_OLD[:3], 15.2, door_at=F_at.s_of((12.6 + xsw(33.64), 33.64)))   # r03: F3 infilled (README 4)
courtyard_face('ATSE', (16.8, 16.9), B_sw, [], ROWS_OLD, 17.72)      # rises to just under the SE wing deck (17.75)
courtyard_face('ATNW', A_sw, (16.8, 50.74), [], ROWS_OLD, 16.2)      # rises to just under the head block eave
for (x0c, y0c) in ((B_sw[0] - 0.4, 16.5), (A_sw[0] - 0.4, 50.74)):   # corner fillers (Facade has no end caps)
    mbWall.box(x0c, x0c + 0.4, y0c, y0c + 0.4, 0.0, 15.2, 'plaster')
mbWall.box(12.6, 16.8, 16.84, 16.98, 17.62, 17.8, 'copper')           # cap at the ATSE wall / SE deck junction

# ---- roof: max over terms of lower envelopes of planes (24 deg hips, LiDAR-fitted)
def plane(a, b, c):
    return (a, b, c)            # z = a x' + b y' + c


P_sw = plane(K, -SKEW * K, 15.9 + 0.8 * K)
P_insw = plane(-K, SKEW * K, 18.66 + 5.35 * K)
P_se = plane(0.0, K, 15.9 + 0.8 * K)
P_ne = plane(-K, 0.0, 15.9 + 57.75 * K)
P_nw = plane(0.0, -K, 15.9 + 68.13 * K)
P_neh = plane(-K, 0.0, 15.9 + 17.57 * K)
P_seh = plane(0.0, K, 15.9 - 49.94 * K)
F1866 = plane(0, 0, 18.66); F183 = plane(0, 0, 18.3); F1775 = plane(0, 0, 17.75)
Q_se = plane(0.0, -K, 18.3 + 10.5 * K)
YS = 10.5 + 0.55 / K
P_n = plane(0.0, -K, 15.9 + 17.49 * K)     # r03: SE wing N slope east of the overrun (LiDAR eave y' 17.49, x' 48-57.75)


def swq(d0, d1, y0, y1):
    return [(d0 + SKEW * y0, y0), (d1 + SKEW * y0, y0), (d1 + SKEW * y1, y1), (d0 + SKEW * y1, y1)]


TERMS = [
    ('SW', swq(-0.8, 12.75, -0.8, 68.13), [P_sw, P_insw, P_se, P_nw]),
    ('SE1', [(-0.8, -0.8), (57.75, -0.8), (57.75, YS), (-0.8, YS)], [P_se, P_ne, P_sw, F183, Q_se]),
    ('SE2', [(-0.8, YS), (48.0, YS), (48.0, 16.9), (-0.8, 16.9)], [P_se, P_ne, P_sw, F1775]),
    ('SE3', [(48.0, YS), (57.75, YS), (57.75, 16.74), (48.0, 16.74)], [P_se, P_ne, P_sw, F1775, P_n]),
    ('SE4', [(50.5, 16.74), (57.75, 16.74), (57.75, 17.49), (50.5, 17.49)], [P_se, P_ne, P_sw, F1775, P_n]),
    ('HD', [(-0.8 + SKEW * 49.94, 49.94), (17.57, 49.94), (17.57, 68.13), (-0.8 + SKEW * 68.13, 68.13)], [P_sw, P_nw, P_neh, P_seh, F1866]),
]


def pz(pl, p):
    return pl[0] * p[0] + pl[1] * p[1] + pl[2]


def clip(poly, labels, f, lab):
    """Keep f(p) <= 0. poly: list of points; labels[i] = label of edge i->i+1."""
    out, ol = [], []
    n = len(poly)
    if n == 0:
        return [], []
    for i in range(n):
        p, q = poly[i], poly[(i + 1) % n]
        fp, fq = f(p), f(q)
        if fp <= 1e-9:
            out.append(p); ol.append(labels[i] if fq <= 1e-9 else labels[i])
        if (fp <= 1e-9) != (fq <= 1e-9):
            tt = fp / (fp - fq)
            x = (p[0] + (q[0] - p[0]) * tt, p[1] + (q[1] - p[1]) * tt)
            if fp <= 1e-9:
                out.append(x); ol.append(lab)        # leaving: edge from x continues along cut
            else:
                out.append(x); ol.append(labels[i])  # entering
    # fix labels: edge k goes out[k]->out[k+1]
    if len(out) < 3:
        return [], []
    return out, ol


def area(poly):
    return 0.5 * sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly)))


def ccwp(p):
    return p if area(p) > 0 else list(reversed(p))


def hp(pa, pb, eps=0.0):
    # region where plane pa <= plane pb (+eps): f = pa - pb - eps <= 0
    return lambda p: pz(pa, p) - pz(pb, p) - eps


pieces = []     # (term index, plane, poly, labels)
for ti, (tn, dom, pls) in enumerate(TERMS):
    dom = ccwp(dom)
    for j, pl in enumerate(pls):
        poly, lab = dom[:], [('dom', ti)] * len(dom)
        for k2, pl2 in enumerate(pls):
            if k2 == j:
                continue
            f = hp(pl, pl2, 0.0 if k2 > j else -1e-7)
            poly, lab = clip(poly, lab, f, ('pl', ti, min(j, k2), max(j, k2)))
            if not poly:
                break
        if poly and abs(area(poly)) > 1e-4:
            pieces.append((ti, pl, poly, lab))


def same_plane(a, b):
    return abs(a[0] - b[0]) < 1e-9 and abs(a[1] - b[1]) < 1e-9 and abs(a[2] - b[2]) < 1e-6


def subtract(poly, lab, cpoly, labc):
    """poly minus convex cpoly -> list of (poly, labels)."""
    res = []
    rem, reml = poly, lab
    c = ccwp(cpoly); n = len(c)
    for i in range(n):
        a, b = c[i], c[(i + 1) % n]
        ex, ey = b[0] - a[0], b[1] - a[1]
        f_in = lambda p, a=a, ex=ex, ey=ey: -((ex) * (p[1] - a[1]) - (ey) * (p[0] - a[0]))   # <=0 inside (left)
        f_out = lambda p, f_in=f_in: -f_in(p)
        o, ol = clip(rem, reml, f_out, ('vis',))
        if o and abs(area(o)) > 1e-5:
            res.append((o, ol))
        rem, reml = clip(rem, reml, f_in, ('vis',))
        if not rem:
            break
    return res


visible = []
for idx, (ti, pl, poly, lab) in enumerate(pieces):
    cur = [(poly, lab)]
    for jdx, (tk, pk, pk_poly, pk_lab) in enumerate(pieces):
        if tk == ti:
            continue
        if same_plane(pl, pk):
            if tk < ti:
                region = pk_poly
            else:
                continue
        else:
            region, _ = clip(pk_poly, pk_lab, hp(pl, pk, 1e-6), ('x',))   # where pk > pl
            region, _ = clip(region, _, lambda p, pl=pl, pk=pk: pz(pl, p) - pz(pk, p) + 1e-6, ('x',)) if region else ([], [])
            if not region or abs(area(region)) < 1e-5:
                continue
        nxt = []
        for (pp, ll) in cur:
            nxt.extend(subtract(pp, ll, region, None))
        cur = nxt
        if not cur:
            break
    for pp, ll in cur:
        visible.append((ti, pl, pp, ll))

mbRoof = MB('FRNY_SP_Roof_Tile_Hips')
for ti, pl, pp, ll in visible:
    flat = math.hypot(pl[0], pl[1]) < 0.05
    pts = [(p[0], p[1], pz(pl, p) + (0.0 if not flat else 0.0)) for p in ccwp(pp)]
    mbRoof.poly(pts, 'deck' if flat else 'tile')
# copper hips / ridges: r04 D07 weathered dark bronze-verdigris slimmer caps (less bright teal)
for ti, pl, pp, ll in visible:
    n = len(pp)
    for i in range(n):
        if ll[i][0] != 'pl':
            continue
        a, b = pp[i], pp[(i + 1) % n]
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        if L < 0.3:
            continue
        za, zb2 = pz(pl, a), pz(pl, b)
        tx, ty = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        nx, ny = -ty * 0.075, tx * 0.075
        q = [(a[0] - nx, a[1] - ny, za + 0.015), (b[0] - nx, b[1] - ny, zb2 + 0.015), (b[0], b[1], zb2 + 0.08), (a[0], a[1], za + 0.08)]
        q2 = [(a[0], a[1], za + 0.08), (b[0], b[1], zb2 + 0.08), (b[0] + nx, b[1] + ny, zb2 + 0.015), (a[0] + nx, a[1] + ny, za + 0.015)]
        mbCu.poly(q, 'copper_ridge'); mbCu.poly(q2, 'copper_ridge')
# eave line, soffit, gutters (outer eaves of the 1939 wings)
EAVE = [(17.57, 49.94), (17.57, 68.13), (-0.8 + SKEW * 68.13, 68.13), (-0.8, -0.8), (57.75, -0.8), (57.75, 17.49), (50.5, 17.49)]
WALLS_S = [(16.752, 49.94), (16.762, 67.326), pW, pS, pE, (56.95, 16.74), (50.5, 16.74)]     # r03: N eave to the NE wall
mbSoff = MB('FRNY_SP_Soffit_Fascia')
for i in range(len(EAVE) - 1):
    a, b = WALLS_S[i], WALLS_S[i + 1]; c, d = EAVE[i + 1], EAVE[i]
    mbSoff.poly([(a[0], a[1], 15.45), (d[0], d[1], 15.45), (c[0], c[1], 15.45), (b[0], b[1], 15.45)], 'plaster_white')
# r04 F01: 3-step molded classical ogee copper gutter profile (bottom belly + main fascia + rolled crown bead, max d=0.16)
band_chain(mbCu, EAVE, 15.50, 15.65, 0.0, 0.095, 'copper', caps=True)
band_chain(mbCu, EAVE, 15.65, 15.84, 0.0, 0.135, 'copper', caps=True)
band_chain(mbCu, EAVE, 15.84, 15.93, 0.0, 0.160, 'copper', caps=True)
# r03: step between the flat SE deck (x' < 48) and the N slope (SE3), brick closure on x' 48
mbWall.poly([(48.0, 16.74, 15.9 + 0.75 * K), (48.0, 16.74, 17.75), (48.0, 17.49 - 1.85 / K, 17.75)], 'brick')
# inner (atrium-side) eave fascia of the SW wing
mbSoff.prism(swq(12.70, 12.80, 16.9, 49.94), 15.25, pz(P_insw, (12.75, 20)), 'copper')
# downspouts (F01/D04): molded leader-head collector boxes, tapered hoppers, wall-clamp straps, discharge shoes
DS = [(-0.25 + xsw(1.0), 1.0, -1, 0), (-0.25 + xsw(26.6), 26.6, -1, 0), (-0.25 + xsw(40.6), 40.6, -1, 0),
      (-0.25 + xsw(66.28), 66.28, -1, 0), (55.95, -0.25, 0, -1), (56.4, 16.99, 0, 1), (1.2, 67.55, 0, 1)]
for x, y, nx_, ny_ in DS:
    mbCu.cyl(x, y, 0.072, 0.42, 15.05, 'copper', 12)                                        # main round conductor pipe
    # angled discharge shoe elbow near grade
    seg_box(mbCu, (x, y, 0.46), (x + nx_ * 0.18, y + ny_ * 0.18, 0.26), 0.065, 'copper')
    # molded architectural leader-head box (crowned cornice + paneled body + tapered funnel throat + gutter swan-neck)
    mbCu.box(x - 0.17, x + 0.17, y - 0.17, y + 0.17, 15.56, 15.65, 'copper')                # collector cornice rim
    mbCu.box(x - 0.14, x + 0.14, y - 0.14, y + 0.14, 15.22, 15.56, 'copper')                # collector body
    mbCu.box(x - 0.155, x + 0.155, y - 0.155, y + 0.155, 15.32, 15.46, 'copper')            # decorative raised panel belt
    mbCu.box(x - 0.105, x + 0.105, y - 0.105, y + 0.105, 15.08, 15.22, 'copper')            # tapered funnel throat
    seg_box(mbCu, (x, y, 15.58), (x + nx_ * 0.55, y + ny_ * 0.55, 15.62), 0.06, 'copper')   # goose-neck drop from eave gutter
    for zs in (2.2, 4.8, 7.4, 10.0, 12.6, 14.5):                                            # copper wall-clamp straps
        mbCu.cyl(x, y, 0.090, zs - 0.025, zs + 0.025, 'copper', 12)
        xa, xb = (x - 0.095, x + 0.095) if ny_ else sorted((x - 0.02 * nx_, x - 0.24 * nx_))
        ya, yb = (y - 0.095, y + 0.095) if nx_ else sorted((y - 0.02 * ny_, y - 0.24 * ny_))
        mbCu.box(xa, xb, ya, yb, zs - 0.02, zs + 0.02, 'copper')

# ---- roof closures at the atrium (vertical steps between roof terms)
mbWall.poly([(7.4607, 16.9, 17.75), (12.667, 16.9, 17.75), (12.667, 16.9, 15.432)], 'brick')     # SE deck vs SW inner slope
mbWall.poly([(12.947, 49.94, 15.37), (12.947, 49.94, 15.9), (11.75, 49.94, 15.9)], 'brick')      # head block eave vs SW inner slope
band_chain(mbCu, [(12.947, 49.94), (16.8, 49.94)], 15.50, 15.92, 0.0, 0.16, 'copper')            # head block south eave fascia
mbSoff.poly([(12.8, 50.74, 15.45), (16.8, 50.74, 15.45), (16.8, 49.94, 15.45), (12.947, 49.94, 15.45)], 'plaster_white')

# ------------------------------------------------------------------ ATRIUM roof (Henson Atrium)
# r03 (README 4; LiDAR QC = modeler estimate): an opaque deck at ~13.0 over the atrium and over the 2004 strip
# x' 16.8-19.9 (the addition F3 steps back to x' 19.9 there), daylit by raised hipped skylight wells with coffered
# openings. Replaces the r02 mono-pitch glass roof at 14.45-14.70 (LiDAR: deck 12.9-13.1, lanterns 14.4-14.9).
def rect_minus(r, holes):
    out = [r]
    for h in holes:
        nxt = []
        for (x0, x1, y0, y1) in out:
            hx0, hx1, hy0, hy1 = h
            if hx1 <= x0 or hx0 >= x1 or hy1 <= y0 or hy0 >= y1:
                nxt.append((x0, x1, y0, y1)); continue
            if hy0 > y0: nxt.append((x0, x1, y0, hy0))
            if hy1 < y1: nxt.append((x0, x1, hy1, y1))
            yy0, yy1 = max(y0, hy0), min(y1, hy1)
            if hx0 > x0: nxt.append((x0, hx0, yy0, yy1))
            if hx1 < x1: nxt.append((hx1, x1, yy0, yy1))
        out = nxt
    return out


mbSky = MB('FRNY_SP_Atrium_Skylight')
ZD0, ZD1, ZSOF, ZCURB, ZRID = 12.95, 13.07, 12.1, 14.4, 14.88
WELLS = [(13.0, 16.4, 18.0, 20.0), (13.2, 16.2, 24.0, 28.0), (13.2, 16.4, 32.0, 35.4), (13.6, 16.4, 40.0, 46.0)]
WELL_S = (17.4, 19.4, 37.2, 39.8)          # small lantern over the strip roof (exterior only: the strip is G-L2)
for r in rect_minus((12.6, 16.8, 16.9, 50.74), WELLS) + [(16.8, 19.9, 28.0, 50.74)]:      # ANSWER 6 b: L-shaped deck
    mbSky.box(*r, ZD0, ZD1, 'membrane')
for r in rect_minus((12.6, 16.8, 16.9, 50.74), WELLS):
    mbSky.box(*r, ZSOF - 0.04, ZSOF, 'ceiling', top=False)          # atrium soffit


def sky_well(x0, x1, y0, y1, open_=True, t=0.06, c=0.25):
    if open_:
        for b in ((x0 - t, x0, y0 - t, y1 + t), (x1, x1 + t, y0 - t, y1 + t), (x0, x1, y0 - t, y0), (x0, x1, y1, y1 + t)):
            mbSky.box(*b, ZSOF - 0.04, ZCURB, 'plaster_white')           # r04 I04: bright white coffered well lining
        nx, ny = max(1, int(round((x1 - x0) / 1.0))), max(1, int(round((y1 - y0) / 1.0)))
        for i in range(1, nx):
            x = x0 + (x1 - x0) * i / nx
            mbSky.box(x - 0.06, x + 0.06, y0, y1, ZSOF, ZSOF + 0.6, 'plaster_white')      # bright white coffer beams
        for j in range(1, ny):
            y = y0 + (y1 - y0) * j / ny
            mbSky.box(x0, x1, y - 0.06, y + 0.06, ZSOF, ZSOF + 0.6, 'plaster_white')
        # r04 I04: soft downward-facing daylight diffuser tucked inside the upper skylight well (through_glass=0.05)
        mbSky.poly([(x0 + 0.12, y0 + 0.12, ZCURB - 0.10), (x0 + 0.12, y1 - 0.12, ZCURB - 0.10),
                    (x1 - 0.12, y1 - 0.12, ZCURB - 0.10), (x1 - 0.12, y0 + 0.12, ZCURB - 0.10)], 'atrium_skylight_fill')
    else:
        mbSky.box(x0 - t, x1 + t, y0 - t, y1 + t, ZD1, ZD1 + 0.004, 'plaster_white')
    for b in ((x0 - c, x0 - t, y0 - c, y1 + c), (x1 + t, x1 + c, y0 - c, y1 + c),
              (x0 - t, x1 + t, y0 - c, y0 - t), (x0 - t, x1 + t, y1 + t, y1 + c)):
        mbSky.box(*b, ZD1, ZCURB, 'metal_panel')                         # raised curb
    X0, X1, Y0, Y1, z0 = x0 - t, x1 + t, y0 - t, y1 + t, ZCURB
    C = [(X0, Y0, z0), (X1, Y0, z0), (X1, Y1, z0), (X0, Y1, z0)]
    if X1 - X0 >= Y1 - Y0:          # hipped glass lantern, ridge along the long axis
        a, ym = (Y1 - Y0) / 2, (Y0 + Y1) / 2
        r0, r1 = (X0 + a, ym, ZRID), (max(X0 + a, X1 - a), ym, ZRID)
        faces = [[C[0], C[1], r1, r0], [C[2], C[3], r0, r1], [C[3], C[0], r0], [C[1], C[2], r1]]
        hips = (r0, r1, r1, r0)
        raf = [((x, Y0, z0), (x, ym, ZRID), (x, Y1, z0)) for x in [r0[0] + (r1[0] - r0[0]) * k / max(1, round(r1[0] - r0[0])) for k in range(1, max(1, round(r1[0] - r0[0])))]]
    else:
        a, xm = (X1 - X0) / 2, (X0 + X1) / 2
        r0, r1 = (xm, Y0 + a, ZRID), (xm, max(Y0 + a, Y1 - a), ZRID)
        faces = [[C[1], C[2], r1, r0], [C[3], C[0], r0, r1], [C[0], C[1], r0], [C[2], C[3], r1]]
        hips = (r0, r0, r1, r1)
        raf = [((X0, y, z0), (xm, y, ZRID), (X1, y, z0)) for y in [r0[1] + (r1[1] - r0[1]) * k / max(1, round(r1[1] - r0[1])) for k in range(1, max(1, round(r1[1] - r0[1])))]]
    for f in faces:
        mbSky.poly(f, 'glass_sky')
    for k in range(4):
        seg_box(mbSky, C[k], C[(k + 1) % 4], 0.04, 'frame_alu')            # sill frame
        seg_box(mbSky, C[k], hips[k], 0.035, 'frame_alu')                  # hip bars
    seg_box(mbSky, r0, r1, 0.04, 'frame_alu')                              # ridge
    for pa, pm, pb in raf:
        seg_box(mbSky, pa, pm, 0.025, 'frame_alu'); seg_box(mbSky, pm, pb, 0.025, 'frame_alu')


for w_ in WELLS:
    sky_well(*w_)
sky_well(*WELL_S, open_=False)

# ------------------------------------------------------------------ 2002-04 ADDITION
# r02 facade grammar from P03 (NE face, left/right 2x crops) and W01/W02; heights from LiDAR (frny_points.npz,
# H = z - ground raster): coping ~18.45, deck ~17.65, crescent coping ~4.3, N tip coping ~5.7. Window/spandrel
# ratios are read from P03 (estimate); the jogged r01 footprint and interior levels are kept for r02.
mbAW = MB('FRNY_SP_Walls_2004_Addition'); mbAT = MB('FRNY_SP_Addition_Trim'); mbAG = MB('FRNY_SP_Addition_Glass_Frames')
# (z0, z1, width, transom, muntins): r03 heights from the README 5 vertical grammar (P03 / LiDAR): F1 4.55-6.35,
# F2 9.20-11.00, F3 14.00-15.75; 1.95 m two-lite windows with a transom (P03)
ROWS_NEW = [(1.0, 2.8, 1.65, 2.22, 0), (4.55, 6.35, 1.95, 5.82, 0), (9.20, 11.00, 1.95, 10.42, 0),
            (14.00, 15.75, 1.95, 15.20, 0)]
# limestone bands (z0, z1, projection): base; belt 11.75-12.10; F3 sill band 13.76-14.00; head band 15.75-16.05
BANDS_NEW = ((0.0, 0.5, 0.04), (11.75, 12.10, 0.10), (13.76, 14.00, 0.07), (15.75, 16.05, 0.07))
ZA = 18.00          # r03: brick parapet top; coping 18.00-18.45 (README 5; LiDAR NE/NW edge p90 18.42-18.44)
_COP = [0]


def add_bands(F, z0, z1, bands=BANDS_NEW, spans=None, d0=-0.02, mat='stone_add'):
    for zb0, zb1, pr in bands:
        if zb0 >= z0 - 0.01 and zb1 <= z1 + 0.01:
            for s0, s1 in (spans or [(0.0, F.L)]):
                mbAT.obox(F.a, F.t, F.n, s0, s1, d0, pr, zb0, zb1, mat)


def add_coping(F, T, z1, h=0.45, s0=-0.05, s1=None, mat='stone_add'):
    _COP[0] += 1    # staggered coping tops so corner overlaps of adjacent faces never z-fight
    mbAT.obox(F.a, F.t, F.n, s0, F.L + 0.05 if s1 is None else s1, -T - 0.05, 0.06, z1, z1 + h + 0.004 * (_COP[0] % 3), mat)


def add_face(name, a, b, z0, z1, rows, n_bays=None, centres=None, T=0.40, coping=True, trim=True, end_margin=1.2,
             cop_h=0.45):
    F = Facade(name, a, b, T=T, z0=z0, z1=z1)
    L = F.L
    if centres is None and n_bays:
        step = (L - 2 * end_margin) / n_bays
        centres = [end_margin + step * (k + 0.5) for k in range(n_bays)]
    for sc in centres or []:
        for (r0, r1, w, tr, mu) in rows:
            if r1 <= z0 + 0.2 or r0 >= z1 - 0.3:
                continue
            zz0 = max(r0, z0 + 0.2)
            window(F, sc, w, zz0, r1, mbAG, mbAG, mbAT, transom=tr if tr and tr > zz0 + 0.3 else None,
                   mull=True, sill=r0 < 12.0, frame='frame_alu', fw=0.055, gd=0.16, sill_mat='stone_add')
    F.build(mbAW, 'brick_new', 'plaster')
    if trim:
        add_bands(F, z0, z1)
    if coping:
        add_coping(F, T, z1, h=cop_h)
    return F


def ne_bays(F, bays, z0):
    """P03 brick bays: windows on F1-F3 (stone sills on F1/F2, the sill band under F3), recessed basket-weave
    spandrels between F1 and F2, brick pilasters up to the belt course; the wide bay has 4-lite windows and a
    dark vertical-blade louvre on F3 (P03 left crop)."""
    O, t, n = F.a, F.t, F.n
    edges = []
    for sc, w in bays:
        edges.append((sc - w / 2, sc + w / 2))
        for (r0, r1, _w, tr, mu) in ROWS_NEW:
            if r0 < z0 + 0.2:
                continue
            if w > 2.0 and r0 > 12.0:
                F.cells.append((sc - w / 2, sc + w / 2, r0, r1, 'void'))
                mbAG.poly([F.P(sc - w / 2, -0.20, r0), F.P(sc + w / 2, -0.20, r0), F.P(sc + w / 2, -0.20, r1),
                           F.P(sc - w / 2, -0.20, r1)], 'louvre_v')
                for u in (-w / 2 + 0.04, -w / 6, w / 6, w / 2 - 0.04):
                    mbAG.obox(O, t, n, sc + u - 0.04, sc + u + 0.04, -0.24, -0.12, r0, r1, 'frame_alu')
                for zz in (r0, r1 - 0.06):
                    mbAG.obox(O, t, n, sc - w / 2, sc + w / 2, -0.24, -0.12, zz, zz + 0.06, 'frame_alu')
                continue
            window(F, sc, w, r0, r1, mbAG, mbAG, mbAT, transom=tr, mull=True, sill=r0 < 12.0,
                   frame='frame_alu', fw=0.06, gd=0.16)
            if w > 2.0:
                for u in (-w / 4, w / 4):
                    mbAG.obox(O, t, n, sc + u - 0.03, sc + u + 0.03, -0.19, -0.105, r0, r1, 'frame_alu')
        F.cells.append((sc - w / 2 - 0.1, sc + w / 2 + 0.1, 6.80, 8.65, 'recess'))
    F.build(mbAW, 'brick_new', 'plaster', mat_recess='brick_diaper', R=0.06)
    for (a0, a1), (b0, b1) in zip(edges[:-1], edges[1:]):
        m = (a1 + b0) / 2
        hw = min(0.25, (b0 - a1) / 2 - 0.25)
        if hw > 0.05:
            mbAW.obox(O, t, n, m - hw, m + hw, -0.02, 0.10, z0, 11.75, 'brick_new')
    add_bands(F, z0, F.z1)
    add_coping(F, F.T, F.z1)
    return F


def build_A_NE():
    """r03 NE elevation (README 5 grammar; jambs per RESEARCH ANSWER 7, 8d898833, from the modeler's P03 camera fit):
    ONE straight brick wall x' 50.5 -> 50.28 from the SE wing to the NW corner: corner pier, a four-column curtain wall
    (6 rows) y' 17.85-25.35 over the stair / elevator hall, a 0.20 m brick strip, the wide bay y' 25.55-28.70 (3-lite
    F1/F2, louvre F3), off-centre pilaster 1|2 at y' 29.23-30.07, then eight 1.94 m bays on the 3.966 m pitch (centres
    31.99 + 3.966 k) with basket-weave spandrels and 0.95 m pilasters, and a 1.63 m N corner pier.
    At G the single-storey vestibule and crescent stand in front of it, so its G openings lead into them (estimate)."""
    F = Facade('A_NE', (50.5, 16.74), (50.28, 62.347), T=0.40, z0=0.0, z1=ZA)
    O, t, n, P = F.a, F.t, F.n, F.P
    sy = lambda y: (y - 16.74) / t[1]
    # r03: README 119-121 after RESEARCH ANSWER 7 (8d898833): curtain wall 17.85-25.35 (4 x 1.85 m lites), brick strip
    # 25.35-25.55, wide-bay opening 25.55-28.70 (mullions 26.60 / 27.65), bays 2-9 at 31.99 + 3.966 k
    CW0, CW1, CZ0, CZ1 = sy(17.85), sy(25.35), 3.75, 16.0
    F.cells.append((CW0, CW1, CZ0, CZ1, 'void'))
    bays = [(sy(27.125), 3.15)] + [(sy(31.99 + 3.966 * k), 1.94) for k in range(8)]      # wide bay 25.55-28.70
    edges = []
    for sc, w in bays:
        edges.append((sc - w / 2, sc + w / 2))
        for (r0, r1, _w, tr, mu) in ROWS_NEW[1:]:
            if w > 2.0 and r0 > 12.0:            # wide bay F3: dark vertical-blade louvre (P03)
                F.cells.append((sc - w / 2, sc + w / 2, r0, r1, 'void'))
                mbAG.poly([P(sc - w / 2, -0.20, r0), P(sc + w / 2, -0.20, r0), P(sc + w / 2, -0.20, r1),
                           P(sc - w / 2, -0.20, r1)], 'louvre_v')
                for u in (-w / 2 + 0.04, -w / 6, w / 6, w / 2 - 0.04):
                    mbAG.obox(O, t, n, sc + u - 0.04, sc + u + 0.04, -0.24, -0.12, r0, r1, 'frame_alu')
                for zz in (r0, r1 - 0.06):
                    mbAG.obox(O, t, n, sc - w / 2, sc + w / 2, -0.24, -0.12, zz, zz + 0.06, 'frame_alu')
                continue
            # r04 P03: single NE windows have sleek dark frames & subtle transom without heavy vertical cross-mullion
            window(F, sc, w, r0, r1, mbAG, mbAG, mbAT, transom=tr, mull=False, sill=r0 < 12.0,
                   frame='frame_alu', fw=0.045, gd=0.18, sill_mat='stone_add')
            if w > 2.0:                            # three-lite wide bay
                for u in (-w / 6, w / 6):
                    mbAG.obox(O, t, n, sc + u - 0.028, sc + u + 0.028, -0.21, -0.125, r0, r1, 'frame_alu')
        F.cells.append((sc - w / 2 - 0.1, sc + w / 2 + 0.1, 6.80, 8.65, 'recess'))
    # G: glazed door from the vestibule to the stair hall; open corridor ends into the crescent foyer (estimate)
    window(F, sy(25.3), 1.2, 0.15, 2.3, mbAG, mbAG, mbAT, transom=None, mull=False, sill=False,
           glass='glass_int', frame='frame_alu', fw=0.06, gd=0.20)
    for y0g, y1g in ((32.3, 34.4), (53.6, 55.6)):
        F.cells.append((sy(y0g), sy(y1g), 0.15, 2.3, 'void'))
    F.build(mbAW, 'brick_new', 'plaster', mat_recess='brick_diaper_new', R=0.06)
    mbAG.poly([P(CW0, -0.20, CZ0), P(CW1, -0.20, CZ0), P(CW1, -0.20, CZ1), P(CW0, -0.20, CZ1)], 'glass')
    for k in range(5):
        s = CW0 + (CW1 - CW0) * k / 4
        mbAG.obox(O, t, n, max(CW0, s - 0.05), min(CW1, s + 0.05), -0.26, -0.08, CZ0, CZ1, 'frame_alu')
    for k in range(7):
        z = CZ0 + (CZ1 - CZ0) * k / 6
        mbAG.obox(O, t, n, CW0, CW1, -0.25, -0.10, max(CZ0, z - 0.04), min(CZ1, z + 0.04), 'frame_alu')
    for i, ((a0, a1), (b0, b1)) in enumerate(zip(edges[:-1], edges[1:])):
        if i == 0:                    # pilaster 1|2 sits off-centre at y' 29.23-30.07 (RESEARCH ANSWER 7)
            p0, p1 = sy(29.23), sy(30.07)
        else:
            m = (a1 + b0) / 2
            hw = min(0.475, (b0 - a1) / 2 - 0.1)
            if hw <= 0.05:
                continue
            p0, p1 = m - hw, m + hw
        mbAW.obox(O, t, n, p0, p1, -0.02, 0.10, 4.1, 11.75, 'brick_new')
    add_bands(F, 11.0, ZA, spans=[(0.0, CW0), (CW1, F.L)])
    add_bands(F, 0.0, 0.5, spans=[(sy(57.525), F.L)])      # base course where the G wall is exposed (W02)
    add_coping(F, 0.40, ZA, s0=sy(24.9))                    # the overrun carries on above s 0-8.16
    return F


def build_vestibule():
    """r04 P03: single-storey East entrance vestibule with DEEPLY recessed dark entry storefront (~1.15 m alcove),
    brick jamb returns, dark-bronze porch soffit with downlights, paired double entry doors + narrower sidelites
    under a warm golden-buff limestone lintel z 2.58-3.08 and smooth coping 3.90-4.10."""
    F = Facade('A_vest', (55.51, 16.74), (55.51, 29.69), T=0.30, z0=0.0, z1=3.90)
    SF0, SF1, SZ1 = 2.41, 11.01, 2.58
    RD = -1.15                                 # r04 P03: deep recessed dark entry alcove (1.15 m behind outer brick)
    F.cells.append((SF0, SF1, 0.0, SZ1, 'void'))
    F.build(mbAW, 'brick_new', 'plaster')
    O, t, n, P = F.a, F.t, F.n, F.P
    # recessed porch return walls (brick outside, plaster inside), dark-bronze ceiling soffit, and stone threshold
    mbAW.obox(O, t, n, SF0 - 0.25, SF0, RD - 0.05, -0.30, 0.0, SZ1, 'brick_new')
    mbAW.obox(O, t, n, SF1, SF1 + 0.25, RD - 0.05, -0.30, 0.0, SZ1, 'brick_new')
    mbAW.obox(O, t, n, SF0, SF1, RD - 0.05, -0.02, SZ1 - 0.05, SZ1 + 0.04, 'metal_panel_dk')   # dark recessed soffit
    mbAT.obox(O, t, n, SF0, SF1, RD, 0.05, 0.0, 0.06, 'dark_panel')                             # dark recessed entry mat (P03)
    for s_dl in (SF0 + 1.8, (SF0 + SF1) / 2, SF1 - 1.8):                                       # 3 subtle soffit cans
        c_dl = P(s_dl, RD * 0.52, SZ1 - 0.055)
        mbAG.cyl(c_dl[0], c_dl[1], 0.09, SZ1 - 0.06, SZ1 - 0.045, 'lamp', 12)
    # deeply recessed glazing plane at d = RD (deep dark shadow glazing per P03)
    mbAG.poly([P(SF0, RD, 0.06), P(SF1, RD, 0.06), P(SF1, RD, SZ1 - 0.04), P(SF0, RD, SZ1 - 0.04)], 'glass_vest')
    # P03 storefront rhythm: narrow outer sidelites (0.85 m) + two paired double-door entries + narrow centre mullion pier
    W_SF = SF1 - SF0                           # 8.60 m
    S_MULL = [SF0, SF0 + 0.85, SF0 + 1.80, SF0 + 2.75, SF0 + 3.65,
              SF0 + 4.95, SF0 + 5.85, SF0 + 6.80, SF0 + 7.75, SF1]
    for s in S_MULL:
        mbAG.obox(O, t, n, max(SF0, s - 0.042), min(SF1, s + 0.042), RD - 0.06, RD + 0.05, 0.06, SZ1 - 0.04, 'frame')
    # dark center panel/mullion post between the two double-door bays
    mbAG.obox(O, t, n, SF0 + 3.65, SF0 + 4.95, RD - 0.04, RD + 0.03, 0.06, 0.30, 'frame')
    for z in (0.06, 2.13, SZ1 - 0.10):         # base rail, door-head transom bar, head rail
        mbAG.obox(O, t, n, SF0, SF1, RD - 0.06, RD + 0.05, z, z + 0.06, 'frame')
    # double-door kick plates, dark push rails & brushed-steel pull bars on the two paired door bays
    for d_a, d_b in ((SF0 + 0.85, SF0 + 2.75), (SF0 + 5.85, SF0 + 7.75)):
        dm = (d_a + d_b) / 2
        mbAG.obox(O, t, n, d_a + 0.04, d_b - 0.04, RD - 0.04, RD + 0.04, 0.06, 0.28, 'door')          # kick plate
        mbAG.obox(O, t, n, d_a + 0.04, d_b - 0.04, RD - 0.03, RD + 0.06, 1.00, 1.06, 'frame')         # push bar rail
        for side_ in (-0.11, 0.11):
            mbAG.obox(O, t, n, dm + side_ - 0.015, dm + side_ + 0.015, RD + 0.04, RD + 0.09, 0.92, 1.38, 'steel')
    mbAT.obox(O, t, n, SF0 - 0.32, SF1 + 0.32, -0.02, 0.08, SZ1, 3.08, 'stone_add')   # warm buff limestone lintel 2.58-3.08
    add_bands(F, 0.0, 0.5, spans=[(0.0, SF0), (SF1, F.L)], mat='stone_add')
    add_coping(F, 0.30, 3.90, h=0.20, mat='stone_add')         # smooth warm limestone coping 3.90-4.10 (ANSWER 7)


def build_A_NWup():
    """NW face (W01/W02): blind brick with three tall recessed bays to the E, a three-storey curtain wall to the W."""
    F = Facade('A_NWup', (50.28, 62.347), (19.904, 62.347), T=0.40, z0=0.0, z1=ZA)
    NW0, NW1 = 19.28, 29.28
    for s0, s1 in ((0.9, 6.6), (7.5, 13.2), (14.1, 18.4)):
        F.cells.append((s0, s1, 0.6, 15.0, 'recess'))
    F.cells.append((NW0, NW1, 0.6, 15.0, 'void'))
    F.build(mbAW, 'brick_new', 'plaster', mat_recess='brick_new', R=0.10)
    O, t, n, P = F.a, F.t, F.n, F.P
    mbAG.poly([P(NW0, -0.22, 0.6), P(NW1, -0.22, 0.6), P(NW1, -0.22, 15.0), P(NW0, -0.22, 15.0)], 'glass')
    for k in range(6):
        s = NW0 + (NW1 - NW0) * k / 5
        mbAG.obox(O, t, n, max(NW0, s - 0.05), min(NW1, s + 0.05), -0.26, -0.10, 0.6, 15.0, 'frame_alu')
    for z in (0.6, 3.35, 3.95, 7.45, 8.05, 11.45, 12.05, 14.94):
        mbAG.obox(O, t, n, NW0, NW1, -0.25, -0.11, z, z + 0.06, 'frame_alu')
    for zs0, zs1 in ((3.41, 3.95), (7.51, 8.05), (11.51, 12.05)):
        mbAG.obox(O, t, n, NW0, NW1, -0.23, -0.19, zs0, zs1, 'metal_panel_dk')     # floor-edge spandrels
    add_bands(F, 0.0, ZA, spans=[(0.0, NW0 - 0.3), (NW1 + 0.3, F.L)], d0=-0.12)
    add_coping(F, 0.40, ZA)


build_A_NE()
build_vestibule()
build_A_NWup()
add_face('A_notchE', (19.904, 62.347), (19.882, 50.739), 0.0, ZA, ROWS_NEW, 3, end_margin=1.0)
# r03: the strip x' 16.8-19.9 north of y' 28.0 (ANSWER 6 b) is G-L2 only (atrium deck 12.95-13.07): low N parapet
add_face('A_notchS', (19.882, 50.739), (16.752, 50.739), 0.0, 13.45, ROWS_NEW, None, centres=[], trim=True, cop_h=0.12)
# crescent (single-storey G140 lecture hall along the GIS arc): windowless limestone ashlar drum with plinth, string
# courses and frieze (P03 right crop, W01/W02)
# r03: deck 3.70; coping 4.10-4.22, ~0.12 above the 4.10 vestibule coping (RESEARCH ANSWER 7, 8d898833: P03
# calibration, LiDAR S-third p98 4.15 / max 4.17); the drum spans from the NE wall (x' 50.5) out to the GIS arc
# r04 P03: smooth 36-segment curved limestone crescent drum (Catmull-Rom interpolation through the exact GIS ARC
# control points so zero footprint regression and zero chord faceting, plus smooth shading & split-face stringcourses)
ZC = 4.10
ARC_GIS = [(55.51, 29.69), (55.97, 30.04), (56.76, 32.29), (57.70, 35.81), (58.28, 39.35), (58.53, 43.84),
           (58.34, 47.31), (57.79, 51.01), (56.80, 54.84), (55.837, 57.525)]


def smooth_arc(ctrl, sub=4):
    """Centripetal Catmull-Rom subdivision passing through every GIS vertex (endpoints exact)."""
    n = len(ctrl)
    out = [ctrl[0]]
    for i in range(n - 1):
        p0 = ctrl[max(0, i - 1)]; p1 = ctrl[i]; p2 = ctrl[i + 1]; p3 = ctrl[min(n - 1, i + 2)]
        for k in range(1, sub + 1):
            t = k / sub
            t2, t3 = t * t, t * t * t
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2
                       + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2
                       + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            out.append((x, y))
    out[-1] = ctrl[-1]
    return out


ARC = smooth_arc(ARC_GIS, sub=4)               # 36 smooth chords preserving exact GIS arc envelope
mbArc = MB('FRNY_SP_Addition_Crescent', smooth_angle=35.0)


def build_smooth_crescent(pts, z1=ZC, T=0.35):
    """Smooth curved buff-limestone ashlar crescent with continuous arc-length UVs, rusticated split-face
    stringcourses (z 0.80-0.98 and 2.98-3.16), base plinth, frieze, and smooth coping (P03)."""
    n = len(pts)
    # outward normals at each vertex via averaged adjacent segment normals (mitred smooth offsets)
    P_in = offpoly(pts, -T, closed=False)
    # cumulative arc length for seamless ashlar UV wrapping
    S = [0.0]
    for i in range(n - 1):
        S.append(S[-1] + math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]))

    def quad_uv(a, b, z0_, z1_, s0_, s1_, mat):
        m = mbArc.mi(mat); idx = len(mbArc.v)
        mbArc.v.extend([(a[0], a[1], z0_), (b[0], b[1], z0_), (b[0], b[1], z1_), (a[0], a[1], z1_)])
        mbArc.f.append((idx, idx + 1, idx + 2, idx + 3)); mbArc.fm.append(m)
        mbArc.uv.extend([(s0_, z0_), (s1_, z0_), (s1_, z1_), (s0_, z1_)])

    for i in range(n - 1):
        # main smooth ashlar outer face + plaster inner face + top/bottom wall shell
        quad_uv(pts[i], pts[i + 1], 0.0, z1, S[i], S[i + 1], 'ashlar')
        quad_uv(P_in[i + 1], P_in[i], 0.0, z1, S[i + 1], S[i], 'plaster')
        mbArc.poly([(pts[i][0], pts[i][1], z1), (pts[i + 1][0], pts[i + 1][1], z1),
                    (P_in[i + 1][0], P_in[i + 1][1], z1), (P_in[i][0], P_in[i][1], z1)], 'stone_add')
    # end cap at S end (meets vestibule) and N end (meets A_E2lo)
    mbArc.poly([(P_in[0][0], P_in[0][1], 0.0), (pts[0][0], pts[0][1], 0.0),
                (pts[0][0], pts[0][1], z1), (P_in[0][0], P_in[0][1], z1)], 'stone_add')
    mbArc.poly([(pts[-1][0], pts[-1][1], 0.0), (P_in[-1][0], P_in[-1][1], 0.0),
                (P_in[-1][0], P_in[-1][1], z1), (pts[-1][0], pts[-1][1], z1)], 'stone_add')
    # projecting warm buff plinth, two prominent rusticated split-face stringcourses, frieze & smooth coping
    for zb0, zb1, d0_, d1_, mat in (
            (0.0, 0.80, -0.02, 0.055, 'stone_add'),
            (0.80, 0.98, -0.02, 0.095, 'stone_split'),
            (2.98, 3.16, -0.02, 0.095, 'stone_split'),
            (3.50, z1, -0.02, 0.038, 'stone_add'),
            (z1, z1 + 0.12, -T - 0.05, 0.075, 'stone_add')):
        band_chain(mbArc, pts, zb0, zb1, d0_, d1_, mat, closed=False, caps=True)


build_smooth_crescent(ARC, ZC)
# straight north return of the crescent drum (x' 55.837 -> 50.5 at y' 57.525)
F_E2 = Facade('A_E2lo', (55.837, 57.525), (50.5, 57.525), T=0.40, z0=0.0, z1=ZC)
F_E2.build(mbAW, 'ashlar', 'plaster')
for zb0, zb1, pr, m_ in ((0.0, 0.80, 0.055, 'stone_add'), (0.80, 0.98, 0.095, 'stone_split'),
                         (2.98, 3.16, 0.095, 'stone_split'), (3.50, ZC, 0.038, 'stone_add')):
    mbAT.obox(F_E2.a, F_E2.t, F_E2.n, 0.0, F_E2.L, -0.02, pr, zb0, zb1, m_)
add_coping(F_E2, 0.40, ZC, h=0.12, mat='stone_add')
# N tip (single-storey service block; W01/W02: windowless brick, recessed panels, limestone frieze; LiDAR deck ~5.06,
# coping ~5.7); the service door on the W face is an estimate
ZT = 5.58


def build_tip():
    FE_ = add_face('A_tipE', (50.28, 62.347), (50.28, 69.765), 0.0, ZT, ROWS_NEW, None, centres=[], trim=False, cop_h=0.12)
    FN_ = Facade('A_tipN', (50.28, 69.765), (42.56, 69.767), T=0.40, z0=0.0, z1=ZT)
    pw = (FN_.L - 1.2) / 3
    for k in range(3):
        s0 = 0.6 + k * pw
        FN_.cells.append((s0 + 0.15, s0 + pw - 0.15, 0.6, 4.1, 'recess'))
    FN_.build(mbAW, 'brick_new', 'plaster', mat_recess='brick_new', R=0.08)
    add_coping(FN_, 0.40, ZT, h=0.12)
    FW_ = add_face('A_tipW', (42.56, 69.767), (42.557, 62.347), 0.0, ZT, ROWS_NEW, None, centres=[], trim=False, cop_h=0.12)
    for F in (FE_, FN_, FW_):
        mbAT.obox(F.a, F.t, F.n, 0.0, F.L, -0.10, 0.04, 0.0, 0.5, 'stone_add')
        mbAT.obox(F.a, F.t, F.n, 0.0, F.L, -0.10, 0.05, 4.35, 4.6, 'stone_add')
    mbAT.box(42.50, 42.58, 64.6, 66.4, 0.0, 2.6, 'door')


build_tip()
# r03 atrium side of the addition (approach 1; modeler estimate from README 4 + LiDAR QC): below the deck (12.95) the
# x' 16.8 wall carries glazed G/L1/L2 bays into the atrium (floor-level balcony doors at the bridges, the open G
# passage on the portal axis y' 33.64); above the deck the S part (y' 16.9-28.0) is exterior with F3 windows, and
# north of y' 28.0 the F3 storey steps back to x' 19.9 behind the strip deck (ANSWER 6 b: L-shaped atrium roof)
mbAWi = MB('FRNY_SP_Addition_Atrium_Wall')


def atrium_bays(F, bays, rows, passage=None):
    for y0, y1, door in bays:
        s0, s1 = sorted((F.s_of((16.8, y0)), F.s_of((16.8, y1))))
        sc, w = (s0 + s1) / 2, s1 - s0
        nl = max(2, int(round(w / 1.35)))
        for zz0, zz1 in rows:
            G = zz0 < 1
            if G and passage is not None and abs((y0 + y1) / 2 - passage) < 0.5:
                F.cells.append((s0, s1, zz0, zz1, 'void'))
                continue
            zb = zz0 if (G or door) else zz0 + 1.0
            window(F, sc, w, zb, zz1, mbAWi, mbAG, mbAT, mull=False, sill=False, gd=0.15,
                   glass='glass_int', frame='frame_alu', fw=0.05)
            for i in range(1, nl):
                u = s0 + w * i / nl
                mbAG.obox(F.a, F.t, F.n, u - 0.03, u + 0.03, -0.18, -0.10, zb, zz1, 'frame_alu')


IROWS = ((0.15, 3.2), (3.65, 7.0), (7.75, 11.0))
FAS = Facade('A_atrS', (16.8, 28.0), (16.8, 16.9), T=0.3, z0=0.0, z1=ZA)
atrium_bays(FAS, [(17.6, 22.6, False), (23.4, 27.6, True)], IROWS)
for yc in (20.09, 24.06):          # exterior F3 windows above the deck on the 3.966 m NE-wall rhythm (estimate)
    window(FAS, FAS.s_of((16.8, yc)), 1.95, 14.00, 15.75, mbAG, mbAG, mbAT, transom=15.20, mull=True, sill=False,
           frame='frame_alu', fw=0.06, gd=0.16)
FAS.build(mbAWi, 'brick_new', 'plaster')
add_bands(FAS, 13.0, ZA)
add_coping(FAS, 0.3, ZA)
FAN = Facade('A_atrN', (16.8, 50.74), (16.8, 28.0), T=0.3, z0=0.0, z1=ZD0)
atrium_bays(FAN, [(31.0, 36.3, True), (36.9, 39.8, False), (40.4, 45.7, True), (46.4, 50.1, False)], IROWS, passage=33.65)
FAN.build(mbAWi, 'brick_new', 'plaster')
add_face('A_atr3N', (19.9, 50.74), (19.9, 28.0), 11.1, ZA, ROWS_NEW, centres=[50.74 - (31.99 + 3.966 * k) for k in range(5)])
add_face('A_atrR', (19.9, 28.0), (16.8, 28.0), 11.1, ZA, ROWS_NEW, None, centres=[])
# flat roofs + parapets
mbAR = MB('FRNY_SP_Addition_Roofs')


def flat_poly_rects(mb, rects, z, mat, th=0.25):
    for x0, x1, y0, y1 in rects:
        mb.box(x0, x1, y0, y1, z - th, z, mat)


# r03: main deck inside the straight NE wall and behind the F3 set-back at x' 19.9 (LiDAR deck 17.6-17.7)
flat_poly_rects(mbAR, [(17.1, 50.2, 16.9, 28.0), (20.0, 50.2, 28.0, 62.347)], 17.65, 'membrane')
mbAR.box(16.8, 50.5, 16.88, 16.92, 17.5, 17.85, 'copper')     # flashing strip at old/new roof junction
arc_poly = [(50.5, 29.69)] + ARC + [(50.5, 57.525)]
for i in range(len(arc_poly) - 1):
    a, b = arc_poly[i], arc_poly[i + 1]
    mbAR.poly([(50.5, 43.6, 3.70), (a[0], a[1], 3.70), (b[0], b[1], 3.70)], 'membrane')      # r03: crescent deck 3.70
mbAR.box(50.5, 55.51, 16.74, 29.69, 3.43, 3.68, 'membrane')       # r03: vestibule deck (LiDAR QC ~3.68)
mbAR.box(42.56, 50.28, 62.347, 69.766, 4.85, 5.10, 'membrane')   # r02: N tip deck (LiDAR ~5.06)
# r03: stair / elevator overrun on the NE wall line (README 5: the corner pier rises to ~21.1-21.3; LiDAR QC:
# x' 46.6-50.5 for y' 16.74-20.6, x' 47.75-50.5 for y' 20.6-24.9, top ~21.0) - modeler estimate
ZO = 21.0
OV = [(50.5, 16.74), (50.5 - 0.22 * (24.9 - 16.74) / 45.607, 24.9), (47.75, 24.9), (47.75, 20.6), (46.6, 20.6), (46.6, 16.74)]
for k in range(len(OV)):
    Fo = Facade('OV%d' % k, OV[k], OV[(k + 1) % len(OV)], T=0.30, z0=ZA if k == 0 else (16.2 if k == len(OV) - 1 else 17.4), z1=ZO)
    Fo.build(mbAW, 'brick_new', 'plaster')
    add_coping(Fo, 0.30, ZO, h=0.2)
mbAR.prism(OV, ZO - 0.25, ZO - 0.05, 'membrane_lt')
# r03: the overrun's brick east face projects ~0.45 m proud of the NE wall and recessed curtain wall, carried down to
# the vestibule deck as the corner pier at y' 16.74-17.78 (ANSWER 6 c / README 56, 118: LiDAR + P03 left edge; my
# LiDAR QC agrees, ~0.5 m); the band base at ZA is a modeler estimate
Fp = Facade('OVp', OV[0], OV[1], T=0.30, z0=ZA, z1=ZO)       # frame only (collinear with the NE wall), never built
OVP = 0.45
mbAW.obox(Fp.a, Fp.t, Fp.n, 0.0, 1.07, 0.0, OVP, 3.68, ZA, 'brick_new')              # corner pier on the vestibule deck
mbAW.obox(Fp.a, Fp.t, Fp.n, 0.0, Fp.L, 0.0, OVP, ZA, ZO - 0.02, 'brick_new')          # proud band, soffit at ZA
mbAT.obox(Fp.a, Fp.t, Fp.n, -0.08, Fp.L + 0.08, -0.36, OVP + 0.05, ZO - 0.02, ZO + 0.25, 'stone_add')   # coping ~21.25
# rooftop plenum / penthouses / duct / units / stacks (r03/r04 extents from LiDAR + F01/P02/D07)
mbPH = MB('FRNY_SP_Rooftop_Penthouses_Units')


def penthouse(x0, x1, y0, y1, zr, ze, dark_top=False):
    mbPH.box(x0, x1, y0, y1, 17.4, zr - 2.6, 'metal_panel_dk', top=False, bot=False)
    mbPH.box(x0, x1, y0, y1, zr - 2.6, ze - 0.15 if dark_top else zr - 0.3, 'louvre_dk', top=False, bot=False)
    mbPH.box(x0, x1, y0, y1, ze - 0.15 if dark_top else zr - 0.3, ze, 'metal_panel_dk' if dark_top else 'metal_panel',
             top=False, bot=False)
    mbPH.box(x0 + 0.05, x1 - 0.05, y0 + 0.05, y1 - 0.05, zr - 0.05, zr, 'membrane_lt', bot=False)   # D07: light roofs


def exhaust_stack(cx, cy, r, zb, zt, curb=True):
    """r04: slender galvanized lab exhaust stack with roof curb, guy-ring flange and high-velocity conical nozzle cap."""
    if curb:
        mbPH.box(cx - r * 1.65, cx + r * 1.65, cy - r * 1.65, cy + r * 1.65, zb - 0.15, zb + 0.55, 'unit')
    mbPH.cyl(cx, cy, r, zb, zt - 0.45, 'steel', 14)
    mbPH.cyl(cx, cy, r * 1.22, zb + (zt - zb) * 0.58, zb + (zt - zb) * 0.58 + 0.07, 'metal_panel', 14)   # flange collar
    mbPH.cyl(cx, cy, r * 1.15, zt - 0.48, zt - 0.42, 'metal_panel', 14)                                   # nozzle collar
    mbPH.cyl(cx, cy, r * 0.78, zt - 0.42, zt, 'steel', 14)                                                # high-velocity discharge tip
    mbPH.cyl(cx, cy, r * 0.65, zt - 0.02, zt + 0.005, 'dark_panel', 14)                                   # dark bore opening


penthouse(16.8, 25.9, 20.8, 28.0, 25.7, 26.4, dark_top=True)  # r04 P02: dark louvred plenum visible over SW roof
penthouse(25.9, 47.75, 20.6, 28.0, 22.9, 23.5)                # penthouse A
penthouse(20.0, 31.0, 28.0, 38.0, 22.9, 23.5)                 # penthouse B
mbPH.box(24.0, 36.0, 19.0, 20.6, 17.4, 19.5, 'metal_panel')   # duct along penthouse A
for cx, cy, r, zt in ((20.2, 24.0, 0.28, 26.9), (21.4, 24.6, 0.26, 27.5), (20.6, 25.8, 0.30, 27.2), (21.6, 26.2, 0.25, 26.6)):
    exhaust_stack(cx, cy, r, 25.7, zt, curb=False)            # D07/P02: clustered exhaust stacks on the plenum
# r04 F01/P02/D04/D07: 5 slender vertical metallic lab exhaust stacks on the 17.75 m SE-wing inner flat deck
# (triangulated to match BOTH F01 above bays 2-3 AND P02/D04 above bays 5-7, plus D07 shadows)
for cx, cy, r, zt in ((8.3, 12.6, 0.16, 23.1), (8.7, 13.5, 0.17, 23.9), (9.2, 14.3, 0.16, 24.2),
                      (9.7, 12.8, 0.15, 23.5), (10.3, 15.0, 0.17, 24.0)):
    exhaust_stack(cx, cy, r, 17.75, zt, curb=True)
# r04 D04/P02: single short metallic exhaust stack visible above the W head-block roof (far left of P02)
exhaust_stack(5.2, 61.5, 0.20, 18.66, 21.1, curb=True)
# r04 D07: SE-wing flat deck equipment, galvanized horizontal supply/return ductwork runs, vents & fan housings
for x0, x1, y0, y1, z1 in ((38.3, 44.3, 6.0, 11.0, 17.6), (33.4, 36.0, 16.95, 19.0, 19.5),
                           (19.0, 23.0, 12.6, 15.8, 18.7), (25.5, 29.5, 12.6, 15.8, 18.9), (38.5, 41.5, 12.8, 15.6, 18.6),
                           (13.2, 16.8, 13.4, 15.6, 18.55), (31.5, 35.8, 13.0, 15.4, 18.65)):
    mbPH.box(x0, x1, y0, y1, 17.0 if y0 > 16 else 16.5, z1, 'unit')
# galvanized rectangular ductwork runs + r05 D07 fine insulated overhead process pipe runs on stanchions (SE flat deck)
for x0_, x1_, y0_, y1_, z0_, z1_ in (
        (10.8, 43.5, 13.8, 14.5, 18.05, 18.55), (14.5, 29.0, 15.4, 16.0, 18.05, 18.50),
        (20.5, 21.3, 14.5, 20.8, 18.10, 18.65), (34.2, 35.0, 14.5, 19.2, 18.10, 18.65),
        (22.2, 24.0, 52.5, 59.5, 17.85, 18.45), (30.5, 32.8, 52.0, 58.0, 17.85, 18.35)):
    mbPH.box(x0_, x1_, y0_, y1_, z0_, z1_, 'metal_panel')
for yp_, zp_, r_p in ((12.55, 18.25, 0.09), (12.90, 18.25, 0.075), (16.22, 18.30, 0.085)):
    hcyl(mbPH, 11.2, 44.8, yp_, zp_, r_p, 'steel', 10)
    for xs_p in range(12, 45, 4):
        mbPH.box(xs_p - 0.04, xs_p + 0.04, yp_ - 0.05, yp_ + 0.05, 17.75, zp_ - r_p, 'rig_grey')
for xb_p in (15.0, 22.0, 28.0, 36.0, 42.0):
    pipe(mbPH, (xb_p, 12.55, 18.25), (xb_p, 16.22, 18.25), 0.065, 'steel', 8)
# D07: 3 white cylindrical exhaust fan housings near east end of SE deck + 4-fan cluster + secondary roof vents
for cx in (45.5, 46.9):
    for cy in (13.7, 15.1):
        mbPH.cyl(cx, cy, 0.55, 17.6, 18.95, 'unit', 16)
        mbPH.cyl(cx, cy, 0.42, 18.95, 19.0, 'dark_panel', 16)
for cx_, cy_ in ((41.8, 14.2), (43.1, 14.2), (44.3, 14.2)):      # 3-unit row visible on D07 SE deck
    mbPH.cyl(cx_, cy_, 0.48, 17.75, 19.15, 'membrane_lt', 16)
    mbPH.cyl(cx_, cy_, 0.36, 19.15, 19.20, 'dark_panel', 16)
for cx_, cy_ in ((12.2, 14.2), (17.5, 14.8), (24.0, 14.2), (37.0, 14.2), (34.5, 45.0), (42.5, 48.0), (38.0, 56.5)):
    mbPH.cyl(cx_, cy_, 0.32, 17.65, 18.45, 'unit', 12)          # mushroom/curb roof vents (D07)
    mbPH.cyl(cx_, cy_, 0.42, 18.45, 18.58, 'metal_panel', 12)
# r03/r04: penthouse C, the white 3-fan bank north of it, secondary NW roof curb vents and the penthouse B shoulder
penthouse(24.0, 30.0, 49.5, 52.5, 22.9, 23.5, dark_top=True)    # penthouse C (dark louvred cladding, P02)
mbPH.box(24.0, 30.5, 52.5, 60.5, 17.4, 20.2, 'unit', bot=False) # north white 3-fan bank (D07, LiDAR 20.2-21.0)
for cy in (53.85, 56.5, 59.15):
    mbPH.cyl(27.25, cy, 1.1, 20.2, 20.95, 'unit', 20)
    mbPH.cyl(27.25, cy, 0.9, 20.95, 21.0, 'dark_panel', 20)
mbPH.box(31.0, 34.0, 36.0, 40.0, 17.4, 20.2, 'metal_panel_dk', bot=False)   # B shoulder (19.6-20.8: mean, estimate)
mbPH.box(34.5, 39.0, 48.5, 51.5, 17.65, 18.8, 'unit')                       # D07: secondary NW rooftop unit + hatch
mbPH.box(43.5, 46.2, 34.0, 36.5, 17.65, 18.4, 'metal_panel')                # D07: roof access hatch near NE wall
for cx, cy in ((36.4, 11.2), (30.5, 10.4)):
    exhaust_stack(cx, cy, 0.24, 17.0, 21.5, curb=True)

# ------------------------------------------------------------------ INTERIOR (estimate unless noted; interior_layout.md)
mbSl = {k: MB(n) for k, n in (('G', 'FRNY_Schematic_Floor_Plate_G'), ('1', 'FRNY_Schematic_Floor_Plate_2'), ('2', 'FRNY_Schematic_Floor_Plate_3'),
                               ('3', 'FRNY_Schematic_Floor_Plate_4'), ('C', 'FRNY_Schematic_Floor_Plate_5'))}
OLD_RECTS = [(0.50, 12.4, 0.30, 51.1), (0.50, 12.15, 51.1, 67.0), (12.4, 56.62, 0.30, 16.5), (12.15, 16.45, 51.1, 67.0)]
# r03: the addition ends at the NE wall (inner face x' ~50.1); the strip west of A_atr3N is G-L2 only (deck 12.95 above)
STRIP = (17.1, 20.2, 28.0, 50.589)          # from y' 28.0 (ANSWER 6 b)
ADD_RECTS = [(17.1, 50.1, 16.9, 28.0), STRIP, (20.2, 50.1, 28.0, 50.589), (20.2, 50.1, 50.589, 62.05)]
ADD_RECTS_HI = [r for r in ADD_RECTS if r != STRIP]          # L3 and the roof underside
ATR_RECT = (12.4, 17.1, 16.5, 51.1)
AUD = (32.875, 50.2, 34.5, 52.5)        # G140: flat front table row + 9 curved tiers (I08), ~200 seats (CAMPUSDB capacity)
UOL = (20.2, 32.8, 43.8, 62.05)         # G014 double-height unit operations lab


STAIRS = [  # (x0, x1, y0, y1, axis) dog-leg stairs: SE hall (D03 landings 5.7/9.75), head block W, addition NE, SW wing S
    # r03: the addition stair sits behind the NE curtain wall (P03; position estimated)
    (26.75, 30.2, 0.55, 6.6, 'y'), (1.0, 5.4, 61.0, 66.7, 'x'), (47.4, 50.0, 18.2, 23.3, 'y'), (1.0, 5.4, 1.0, 5.6, 'x')]
LEVELS = {'G': (0.0, 0.15), '1': (3.35, 3.65), '2': (7.45, 7.75), '3': (11.45, 11.75)}
for key, (z0, z1) in LEVELS.items():
    holes = [] if key == 'G' else [s[:4] for s in STAIRS]
    old = [r2 for r in OLD_RECTS for r2 in rect_minus(r, holes)]
    add_h = holes + ([AUD, UOL] if key == '1' else [])
    add = [r2 for r in (ADD_RECTS_HI if key == '3' else ADD_RECTS) for r2 in rect_minus(r, add_h)]
    for r in old:
        mbSl[key].box(*r, z0, z1, 'concrete')
        mbSl[key].poly([(r[0], r[2], z1 + 0.002), (r[1], r[2], z1 + 0.002), (r[1], r[3], z1 + 0.002), (r[0], r[3], z1 + 0.002)], 'vct')
    for r in add:
        mbSl[key].box(*r, z0, z1, 'concrete')
        mbSl[key].poly([(r[0], r[2], z1 + 0.002), (r[1], r[2], z1 + 0.002), (r[1], r[3], z1 + 0.002), (r[0], r[3], z1 + 0.002)], 'terrazzo' if key == 'G' else 'vct')
    if key == 'G':
        mbSl[key].box(*ATR_RECT, z0, z1 + 0.001, 'terrazzo')
        for i in range(len(arc_poly) - 1):
            a, b = arc_poly[i], arc_poly[i + 1]
            mbSl[key].poly([(50.5, 43.6, 0.15), (a[0], a[1], 0.15), (b[0], b[1], 0.15)], 'terrazzo')
        mbSl[key].box(42.9, 49.9, 62.4, 69.4, 0.0, 0.15, 'concrete')
        mbSl[key].box(50.5, 55.21, 16.74, 29.69, 0.0, 0.15, 'concrete', top=False)      # r03: vestibule floor
        mbSl[key].poly([(50.5, 16.74, 0.15), (55.21, 16.74, 0.15), (55.21, 29.69, 0.15), (50.5, 29.69, 0.15)], 'terrazzo')
        for ya, yb in ((24.7, 25.9), (32.3, 34.4), (53.6, 55.6)):                  # thresholds in the NE wall openings
            mbSl[key].box(49.85, 50.55, ya, yb, 0.0, 0.152, 'terrazzo')
# r02: darker VCT runs in the corridors (I02 shows a dark corridor floor; tone estimated), 2 mm above the room VCT
CORR_O = [(12.3, 56.4, 7.675, 10.125), (6.675, 8.925, 6.0, 60.6)]
CORR_N = [(17.1, 50.125, 27.675, 29.725), (17.1, 50.125, 39.575, 41.925), (20.2, 50.125, 54.675, 56.725)]
for key, (z0, z1) in LEVELS.items():
    holes = [] if key == 'G' else [s[:4] for s in STAIRS] + ([AUD, UOL] if key == '1' else []) + ([STRIP] if key == '3' else [])
    for r in CORR_O + ([] if key == 'G' else CORR_N):
        for r2 in rect_minus(r, holes):
            mbSl[key].poly([(r2[0], r2[2], z1 + 0.004), (r2[1], r2[2], z1 + 0.004), (r2[1], r2[3], z1 + 0.004),
                            (r2[0], r2[3], z1 + 0.004)], 'vct_dark')
# attic / roof undersides as the top "plate"
for r in OLD_RECTS:
    mbSl['C'].box(*r, 14.55, 14.75, 'concrete')
for r in ADD_RECTS_HI:
    mbSl['C'].box(*r, 16.6, 16.75, 'concrete')

# ---- ceilings with emissive panels (just above window heads, so no slab crosses glazing)
mbCe = MB('FRNY_SP_Interior_Ceilings_Lights')
CEIL_OLD = [3.05, 7.05, 11.0, 14.45]
CEIL_NEW = [3.15, 7.05, 11.1, 15.85]     # r03: just above the README 5 window heads (F2 11.00, F3 15.75)
STAIR_H = [s[:4] for s in STAIRS]          # stair shafts stay open through the ceilings below the attic
for li, zc in enumerate(CEIL_OLD):
    for r in OLD_RECTS:
        for r2 in rect_minus(r, STAIR_H if li < 3 else []):
            mbCe.box(r2[0], r2[1], r2[2], r2[3], zc, zc + 0.03, 'ceiling', top=False)
for li, zc in enumerate(CEIL_NEW):
    holes = [ATR_RECT] + (STAIR_H if li < 3 else [])
    if li <= 1:          # AUD / UOL are double height (G-F1) with their own ceilings at 7.05
        holes += [AUD, UOL]
    for r in (ADD_RECTS_HI if li == 3 else ADD_RECTS):
        for r2 in rect_minus(r, holes):
            mbCe.box(r2[0], r2[1], r2[2], r2[3], zc, zc + 0.03, 'ceiling', top=False)
mbCe.box(*AUD, 7.05, 7.08, 'aud_ceiling', top=False) # r04 I08: warm cream acoustic tile ceiling in G140
for yb0, yb1 in ((AUD[2] + 0.1, AUD[2] + 1.2), (AUD[3] - 1.2, AUD[3] - 0.1)):   # r03/r04 G140: stepped warm cream bulkheads
    mbCe.box(AUD[0] + 0.012, AUD[1], yb0, yb1, 6.75, 7.05, 'aud_wall', top=False)
for i in range(len(arc_poly) - 1):
    a, b = arc_poly[i], arc_poly[i + 1]
    mbCe.poly([(b[0], b[1], 3.2), (a[0], a[1], 3.2), (50.5, 43.6, 3.2)], 'ceiling')       # r03: crescent foyer
mbCe.box(50.5, 55.21, 16.74, 29.69, 3.2, 3.23, 'ceiling', top=False)                     # r03: vestibule
light_mesh = MB('FRNY_SP_Light_Panels')


def panel(cx, cy, zc, along='y', H=(), mat='ceiling_light'):
    """0.6 x 1.2 m emissive ceiling panel; skipped over open stair shafts and double-height voids."""
    if zc < 12.0 and any(s[0] - 0.7 < cx < s[1] + 0.7 and s[2] - 0.7 < cy < s[3] + 0.7 for s in STAIR_H):
        return
    if any(h[0] - 0.7 < cx < h[1] + 0.7 and h[2] - 0.7 < cy < h[3] + 0.7 for h in H):
        return
    hx, hy = (0.3, 0.6) if along == 'y' else (0.6, 0.3)
    light_mesh.poly([(cx - hx, cy - hy, zc - 0.01), (cx - hx, cy + hy, zc - 0.01), (cx + hx, cy + hy, zc - 0.01), (cx + hx, cy - hy, zc - 0.01)], mat)


def lights(x0, x1, y0, y1, zc, step=3.0, mat='ceiling_light'):
    if x1 - x0 < 1.4 or y1 - y0 < 1.4:          # r02: no panels on slivers (r01 put two into the G140 front wall)
        return
    nx = max(1, int((x1 - x0) / step)); ny = max(1, int((y1 - y0) / step))
    for i in range(nx):
        for j in range(ny):
            panel(x0 + (i + 0.5) * (x1 - x0) / nx, y0 + (j + 0.5) * (y1 - y0) / ny, zc, 'y', mat=mat)


# r02: 1939-wing panels follow the rooms and corridors (window-bay centres), so none straddles a partition;
# the r01 grid missed both corridors
for zc in CEIL_OLD:
    for c in [c for c in SW_C if 0.9 < c < 66.4]:
        panel(3.5, c, zc, 'x'); panel(10.7, c, zc, 'x')
        if c > 6.6 and abs(c - 60.6) > 0.7:
            panel(7.8, c, zc, 'y')
        if c > 51.6:
            panel(14.3, c, zc, 'x')
    for c in [c for c in SE_C if 12.9 < c < 56.0]:
        panel(c, 4.0, zc, 'y'); panel(c, 8.9, zc, 'x'); panel(c, 13.35, zc, 'y')
# r03: vestibule and crescent foyer panels (ceiling 3.2), atrium soffit panels between the light wells (estimate)
for cy in (19.2, 22.2, 25.2, 28.2):
    panel(52.85, cy, 3.2, 'y')
for cy in (31.0, 34.0, 37.0, 40.0, 43.0, 46.0, 49.0, 52.0, 55.0):
    panel(53.0, cy, 3.2, 'y')
for cy in (37.5, 41.0, 44.5, 48.0):
    panel(56.0, cy, 3.2, 'y')
for cy in (21.2, 22.8, 29.4, 30.9, 36.6, 38.3, 47.4, 49.2):
    for cx in (13.5, 15.9):
        panel(cx, cy, 12.06, 'x', WELLS)

# ---- partitions: corridors with doors, cross walls on pier lines (estimate, era-typical double-loaded plan)
mbPa = MB('FRNY_Schematic_Lab_Benches_and_Partitions')
FLOORS = [(0.15, 3.05), (3.65, 7.05), (7.75, 11.0), (11.75, 14.45)]
FLOORS_N = [(0.15, 3.15), (3.65, 7.05), (7.75, 11.1), (11.75, 15.85)]


def wall_x(mb, x, y0, y1, z0, z1, doors=(), th=0.18, mat='plaster', dw=1.0, dh=2.15, wains=False):
    ys = [y0]
    for dy in sorted(doors):
        ys += [dy - dw / 2, dy + dw / 2]
    ys.append(y1)
    zc = min(z0 + 1.25, z1 - 0.12)
    for k in range(0, len(ys), 2):
        a, b = ys[k], ys[k + 1]
        if b - a > 0.05:
            mb.box(x - th / 2, x + th / 2, a, b, z0, z1, mat)
            # r04: internal wall-core section plane at z0+1.25 (enclosed inside solid wall; renders crisp wall cuts in plan_G..F3)
            if zc > z0 + 0.1:
                mb.poly([(x - th / 2 + 0.004, a + 0.004, zc), (x + th / 2 - 0.004, a + 0.004, zc),
                         (x + th / 2 - 0.004, b - 0.004, zc), (x - th / 2 + 0.004, b - 0.004, zc)], 'wall_cut')
            if wains:      # r02: True = both faces; '+' / '-' = corridor face only (I02, interior_layout.md)
                mb.box(x + th / 2 if wains == '+' else x - th / 2 - 0.01, x - th / 2 if wains == '-' else x + th / 2 + 0.01,
                       a, b, z0, z0 + 1.0, 'wainscot', top=True, bot=False)
    for dy in doors:
        mb.box(x - th / 2, x + th / 2, dy - dw / 2, dy + dw / 2, z0 + dh, z1, mat)
        mb.box(x - 0.03, x + 0.03, dy - dw / 2 + 0.01, dy + dw / 2 - 0.01, z0, z0 + dh - 0.01, 'wood')


def wall_y(mb, y, x0, x1, z0, z1, doors=(), th=0.18, mat='plaster', dw=1.0, dh=2.15, wains=False):
    xs = [x0]
    for dx in sorted(doors):
        xs += [dx - dw / 2, dx + dw / 2]
    xs.append(x1)
    zc = min(z0 + 1.25, z1 - 0.12)
    for k in range(0, len(xs), 2):
        a, b = xs[k], xs[k + 1]
        if b - a > 0.05:
            mb.box(a, b, y - th / 2, y + th / 2, z0, z1, mat)
            if zc > z0 + 0.1:
                mb.poly([(a + 0.004, y - th / 2 + 0.004, zc), (b - 0.004, y - th / 2 + 0.004, zc),
                         (b - 0.004, y + th / 2 - 0.004, zc), (a + 0.004, y + th / 2 - 0.004, zc)], 'wall_cut')
            if wains:
                mb.box(a, b, y + th / 2 if wains == '+' else y - th / 2 - 0.01, y - th / 2 if wains == '-' else y + th / 2 + 0.01,
                       z0, z0 + 1.0, 'wainscot', top=True, bot=False)
    for dx in doors:
        mb.box(dx - dw / 2, dx + dw / 2, y - th / 2, y + th / 2, z0 + dh, z1, mat)
        mb.box(dx - dw / 2 + 0.01, dx + dw / 2 - 0.01, y - 0.03, y + 0.03, z0, z0 + dh - 0.01, 'wood')


def _clip_iv(a, b, holes_iv):
    segs = [(a, b)]
    for h0, h1 in holes_iv:
        nxt = []
        for s0, s1 in segs:
            if h1 <= s0 or h0 >= s1:
                nxt.append((s0, s1)); continue
            if h0 > s0:
                nxt.append((s0, h0))
            if h1 < s1:
                nxt.append((h1, s1))
        segs = nxt
    return [s for s in segs if s[1] - s[0] >= 0.3]


def wall_x_h(mb, x, y0, y1, z0, z1, H=(), doors=(), **kw):
    # wall_x clipped against hole rects (double-height volumes); keeps only doors that fit in a piece
    for a, b in _clip_iv(y0, y1, [(h[2], h[3]) for h in H if h[0] < x < h[1]]):
        wall_x(mb, x, a, b, z0, z1, doors=[d for d in doors if a + 0.65 < d < b - 0.65], **kw)


def wall_y_h(mb, y, x0, x1, z0, z1, H=(), doors=(), **kw):
    for a, b in _clip_iv(x0, x1, [(h[0], h[1]) for h in H if h[2] < y < h[3]]):
        wall_y(mb, y, a, b, z0, z1, doors=[d for d in doors if a + 0.65 < d < b - 0.65], **kw)


# the 1939 SE wing's former courtyard wall survives as the party wall to the 2002-04 addition (GIS jog y' 16.74):
# brick toward the addition, plaster toward the old rooms; connecting doors near the E end (estimate)
mbCW = MB('FRNY_SP_Old_Courtyard_Wall')
for z0, z1 in ((0.15, 3.35), (3.65, 7.45), (7.75, 11.45), (11.75, 16.75)):     # r03: ends at the NE wall (x' ~50.1)
    wall_y(mbCW, 16.8, 16.8, 50.1, z0, z1, doors=[47.9], th=0.2, mat='brick', dw=1.2, dh=2.3, wains=False)
    wall_y(mbCW, 16.6, 16.8, 50.1, z0, z1, doors=[47.9], th=0.2, mat='plaster', dw=1.2, dh=2.3, wains=False)
for z0, z1 in ((0.0, 0.15), (3.35, 3.65), (7.45, 7.75), (11.45, 11.75)):
    mbCW.box(16.8, 50.5, 16.5, 16.9, z0, z1, 'concrete')

def _gaps(a0, a1, doors, dw=1.0, need=2.8):
    ds = [d for d in sorted(doors) if a0 + 0.5 < d < a1 - 0.5]
    cuts = [a0] + [v for d in ds for v in (d - dw / 2, d + dw / 2)] + [a1]
    return [((cuts[k] + cuts[k + 1]) / 2, cuts[k + 1] - cuts[k]) for k in range(0, len(cuts) - 1, 2) if cuts[k + 1] - cuts[k] >= need]


PIN = [(-0.85, 0.30, 0.28, 0.20, 'art_a'), (-0.45, 0.62, 0.22, 0.30, 'poster'), (0.05, 0.25, 0.30, 0.22, 'art_b'),
       (0.55, 0.70, 0.26, 0.20, 'accent_orange'), (0.80, 0.30, 0.20, 0.28, 'art_a'), (-0.10, 0.85, 0.40, 0.25, 'art_b')]
PIN_M = ('art_a', 'art_b', 'poster', 'accent_orange', 'gold_hex', 'frame_art', 'art_b', 'art_a')


def corridor_board(ax, f, sg, c, w, z0, k):
    """I02: white pinboard with pinned sheets (even k) or two framed pictures (odd k) on corridor wall face f."""
    def bx(s0, s1, d0, d1, za, zb, mat):
        q0, q1 = sorted((f + sg * d0, f + sg * d1))
        if ax == 'y':
            mbPa.box(s0, s1, q0, q1, za, zb, mat)
        else:
            mbPa.box(q0, q1, s0, s1, za, zb, mat)
    if w < 1.2:
        return
    if k % 2 == 0:
        bx(c - w / 2, c + w / 2, 0.0, 0.02, z0 + 1.05, z0 + 2.35, 'display_white')
        # r03: denser I02 collage (photos, flyers, posters) on a jittered grid, deterministic per board (estimate)
        nc = max(3, int((w - 0.16) / 0.27)); sp = (w - 0.16) / nc; sd = 7 + 13 * k
        for i in range(nc):
            for j in range(4):
                sd = (sd * 1103515245 + 12345) % 2147483648
                if sd % 7 == 0:
                    continue
                pw = min(sp - 0.06, 0.15 + 0.07 * ((sd >> 8) % 4) / 3); ph = 0.14 + 0.10 * ((sd >> 12) % 4) / 3
                u = -w / 2 + 0.08 + (i + 0.5) * sp + 0.015 * (((sd >> 16) % 3) - 1)
                v = 0.06 + j * 0.30 + 0.03 * (((sd >> 20) % 3) - 1)
                bx(c + u - pw / 2, c + u + pw / 2, 0.02, 0.026 + 0.002 * (j % 2), z0 + 1.05 + v, z0 + 1.05 + v + ph,
                   PIN_M[(sd >> 24) % len(PIN_M)])
    else:
        for u in (-0.55, 0.55):
            bx(c + u - 0.42, c + u + 0.42, 0.0, 0.03, z0 + 1.35, z0 + 2.05, 'frame_art')
            bx(c + u - 0.34, c + u + 0.34, 0.03, 0.034, z0 + 1.43, z0 + 1.97, 'art_a' if (k // 2) % 2 else 'art_b')


SE_P = [(SE_C[i] + SE_C[i + 1]) / 2 for i in range(len(SE_C) - 1)]
SW_P = [(SW_C[i] + SW_C[i + 1]) / 2 for i in range(len(SW_C) - 1)]
for fi, (z0, z1) in enumerate(FLOORS):
    # r04: full bay-aligned cross-partition walls across G and F1-F3 (1-bay faculty offices & 2-bay conference/research suites)
    # SE wing: corridor y' 7.6-10.2
    se_out_d = [SE_C[i] for i in range(3, 15) if i != 7 and not (i in (5, 11) and fi >= 1)]   # door per office/suite
    se_in_d = [SE_C[i] for i in range(3, 15, 2)]
    d76 = [d for d in se_out_d if not 26.5 < d < 30.5]
    wall_y(mbPa, 7.6, 9.0, 56.4, z0, z1, doors=d76, wains='+')
    wall_y(mbPa, 10.2, 9.0, 55.3, z0, z1, doors=se_in_d, wains='-')
    for k, p in enumerate(SE_P):
        if p < 12.5 or 26.0 < p < 31.0:
            continue
        # plaza side: divide into 1-bay faculty offices & 2-bay conference rooms (skipping k=5,11 on F1-F3, clear of SEX bookcases)
        if not (fi >= 1 and k in (5, 11)):
            wall_x(mbPa, p, 0.45, 7.6, z0, z1)
        # courtyard side: divide into 2-bay labs / suites
        if k % 2 == 1:
            wall_x(mbPa, p, 10.2, 16.5, z0, z1)
    wall_x(mbPa, 12.4, 0.45, 7.6, z0, z1)                                # S corner room / corridor junction partition
    wall_x(mbPa, 26.6, 0.45, 7.6, z0, z1); wall_x(mbPa, 30.35, 0.45, 7.6, z0, z1)
    # SW wing: corridor x' 6.6-9.0 (r04: close the open corner bay y' 10.2-16.4 seen in r03 int_corridor_sw!)
    sw_out_d = [SW_C[i] for i in range(2, 16) if not (28.0 < SW_C[i] < 39.5) and not (i in (3, 13) and fi >= 1)]
    if fi == 0:
        sw_out_d.append(33.64)
    else:
        sw_out_d += [30.02, 37.26]
    d66 = sorted(d for d in sw_out_d if 6.6 < d < 60.0)
    d90_hi = sorted([SW_C[i] for i in range(4, 15, 2) if 17.0 < SW_C[i] < 50.0] + ([33.64] if fi == 0 else [33.64]))
    wall_x(mbPa, 6.6, 6.0, 60.6, z0, z1, doors=d66, dw=1.0, wains='+')
    wall_x(mbPa, 9.0, 10.2, 16.4, z0, z1, doors=[13.3], wains='-')       # r04: closes corner office next to int_corridor_sw
    wall_y(mbPa, 16.4, 9.0, 12.6, z0, z1)                                # divides corner office from atrium wall
    wall_x(mbPa, 9.0, 16.4, 50.9, z0, z1, doors=d90_hi, wains='-')
    for k, p in enumerate(SW_P):
        if p < 6.5 or p > 60.0 or 28.0 < p < 39.5:
            continue
        # street side: 1-bay faculty offices + 2-bay suites (skipping k=2,12 on F1-F3)
        if not (fi >= 1 and k in (2, 12)):
            wall_y(mbPa, p, 0.45, 6.6, z0, z1)
        # atrium side: 2-bay offices / conference rooms
        if k % 2 == 0 and 17 < p < 50:
            wall_y(mbPa, p, 9.0, 12.35, z0, z1)
    wall_y(mbPa, 28.2, 0.45, 6.6, z0, z1); wall_y(mbPa, 39.1, 0.45, 6.6, z0, z1)
    if fi >= 1:                                                          # F1-F3 pavilion office suite divider (1060 etc.)
        wall_y(mbPa, 33.64, 0.45, 6.6, z0, z1)
    # S stair enclosure (1.0-5.4, 1.0-5.6) & W stair enclosure (1.0-5.4, 61.0-66.7)
    wall_y(mbPa, 5.8, 0.45, 6.6, z0, z1, doors=[3.6])
    wall_x(mbPa, 5.6, 0.45, 5.8, z0, z1)
    wall_y(mbPa, 60.8, 0.45, 6.6, z0, z1, doors=[3.6])
    wall_x(mbPa, 5.6, 60.8, 66.9, z0, z1)
    # head block: corridor continues, distinct north seminar / research labs
    wall_y(mbPa, 60.6, 6.6, 16.3, z0, z1, doors=[11.0])
    wall_x(mbPa, 9.0, 51.1, 60.6, z0, z1, doors=[55.5], wains='-')
    wall_y(mbPa, 55.8, 9.0, 16.3, z0, z1)
    wall_x(mbPa, 11.4, 60.6, 66.9, z0, z1)
    # r02/r04: I02 pinboards and framed art on the corridor faces, between the doors
    for ax, wl, sg, a0, a1, ds in (('y', 7.6, 1, 12.3, 56.4, d76), ('y', 10.2, -1, 12.3, 55.3, se_in_d),
                                   ('x', 6.6, 1, 6.0, 60.6, d66), ('x', 9.0, -1, 16.4, 50.9, d90_hi)):
        for gi, (c, g) in enumerate(_gaps(a0, a1, ds)):
            corridor_board(ax, wl + sg * 0.092, sg, c, min(2.4, g - 1.2), z0, gi + fi)
# addition plan (estimate from CAMPUSDB room types: F1-F3 offices, conference rooms and labs; G classrooms,
# Mader labs, G140, G014): S labs y' 16.9-27.6 | corridor | office block 29.8-39.5 | central corridor 39.5-42.0 |
# N labs 42.0-54.6 | corridor | N offices 56.8-62.05 (one per A_NWup window bay); r03: no E strip (the NE wall is the
# east edge), the S-row bay x' 46.4-50.1 is the NE stair hall behind the curtain wall
OFF_X = [20.75 + 3.65 * i for i in range(8)]
OFF_D = [18.9] + [x + 1.8 for x in OFF_X]
LABX = (24.5, 31.8, 39.1, 46.4)
LAB_D = [20.8, 28.15, 35.45, 42.75, 48.3]
NOFF_X = [21.23, 24.85, 28.47, 32.09, 35.71, 39.33, 42.95, 46.57]
NOFF_D = [23.04, 26.66, 30.28, 33.9, 37.52, 41.14, 44.76, 48.38]
H1 = [(32.85, 50.25, 34.55, 54.7), (17.0, 32.85, 41.9, 62.1)]      # F1: auditorium + unit-ops voids
# r02: addition ceiling panels follow the estimated plan (labs, offices, corridors, E strip), not a blind grid
LABW = [17.1, 24.5, 31.8, 39.1, 46.4, 50.2]
for li, zc in enumerate(CEIL_NEW):
    if li == 0:
        LOBBY = (17.1, 33.4, 29.4, 43.8)
        G_CLASS = (17.1, 33.4, 16.9, 29.4)      # r05 I05: G124/G125 interior-only classrooms seen through atrium glass
        for r in ADD_RECTS:
            for r2 in rect_minus(r, [AUD, UOL, LOBBY, G_CLASS]):
                lights(*r2, zc, 3.4)
        lights(17.5, 33.0, 17.3, 29.0, zc, 2.5, mat='atrium_room_light')   # warm bright classroom behind atrium glass (I05)
        lights(17.5, 33.0, 29.8, 43.4, zc, 2.2, mat='atrium_room_light')   # bright I03 lobby & G passage
        continue
    HV = [AUD, UOL] if li == 1 else ([STRIP] if li == 3 else [])
    for a, b in zip(LABW[:-1], LABW[1:]):
        for cx in ([(a + b) / 2] if b - a < 5.0 else [a + (b - a) / 4, b - (b - a) / 4]):
            for cy in (19.6, 22.25, 24.9, 45.0, 48.3, 51.6):
                if not (cx < 20.2 and cy > 50.6):          # r03: x' < 20.2 north of y' 50.6 is the open notch
                    panel(cx, cy, zc, 'y', HV)
    for cx in [18.925] + [x + 1.825 for x in OFF_X]:
        panel(cx, 32.2, zc, 'x', HV); panel(cx, 37.1, zc, 'x', HV)
    for k in range(11):
        cx = 18.6 + 3.0 * k
        panel(cx, 28.7, zc, 'x', HV); panel(cx, 40.75, zc, 'x', HV)
        if cx > 21.0:
            panel(cx, 55.7, zc, 'x', HV)
    for cx in NOFF_D:
        panel(cx, 59.4, zc, 'x', HV)
# r03 G140: radial linear strips converging toward the stage and small round cans between them (I08, RESEARCH
# ANSWER 8 b; layout estimate); the G014 strips are in the G014 block
def strip_y(k, x):
    yb = 34.5 + 1.4 + k * (18.0 - 2.8) / 8; ya = 43.6 + (yb - 43.6) * 0.55
    return ya + (yb - ya) * (x - 34.2) / 15.4


for k in range(9):
    ya, yb = strip_y(k, 34.2), strip_y(k, 49.6)
    light_mesh.poly([(34.2, ya - 0.065, 7.04), (34.2, ya + 0.065, 7.04), (49.6, yb + 0.065, 7.04), (49.6, yb - 0.065, 7.04)],
                    'aud_light')
for k in range(8):
    for xc in (36.5, 40.5, 44.5, 48.5):
        ym = (strip_y(k, xc) + strip_y(k + 1, xc)) / 2
        mbCe.cyl(xc, ym, 0.10, 7.038, 7.05, 'lamp', 12)
        light_mesh.cyl(xc, ym, 0.075, 7.032, 7.039, 'aud_light', 12)      # r04 I08: glowing warm recessed ceiling cans


def addition_upper(z0, z1, H):
    wall_y_h(mbPa, 27.6, 17.1, 50.2, z0, z1, H, doors=LAB_D, wains='+')
    for x in LABX:
        wall_x_h(mbPa, x, 16.9, 27.6, z0, z1, H)
    wall_y_h(mbPa, 29.8, 17.1, 50.2, z0, z1, H, doors=OFF_D, wains='-')
    for x in OFF_X:
        if not (STRIP in H and x < 21.0):          # r03 L3: the first office starts at the A_atr3N wall (x' 20.2)
            wall_x_h(mbPa, x, 29.8, 39.5, z0, z1, H)
    wall_y_h(mbPa, 34.65, 17.1, 50.2, z0, z1, H, wains=False)
    wall_y_h(mbPa, 39.5, 17.1, 50.2, z0, z1, H, doors=OFF_D, wains='+')
    wall_y_h(mbPa, 42.0, 17.1, 50.2, z0, z1, H, doors=LAB_D, wains='-')
    for x in LABX:
        wall_x_h(mbPa, x, 42.0, 54.6, z0, z1, H)
    wall_y_h(mbPa, 54.6, 20.2, 50.2, z0, z1, H, doors=[22.0, 29.5, 37.0, 44.0], wains='+')
    wall_y_h(mbPa, 56.8, 20.2, 50.0, z0, z1, H, doors=NOFF_D, wains='-')
    for x in NOFF_X:
        wall_x_h(mbPa, x, 56.8, 62.05, z0, z1, H)


for fi, (z0, z1) in enumerate(FLOORS_N):
    if fi >= 1:
        addition_upper(z0, z1, H1 if fi == 1 else ([STRIP] if fi == 3 else []))
        continue
    # G: G124 / G125 classrooms, G111 / G118 Mader labs, lobby (I03 display), corridors to G140 and the crescent foyer
    wall_y(mbPa, 29.4, 17.1, 33.4, z0, z1, doors=[22.0, 30.0])
    wall_x(mbPa, 25.2, 16.9, 29.4, z0, z1)
    wall_x(mbPa, 33.4, 16.9, 32.2, z0, z1, doors=[30.8])
    wall_y(mbPa, 32.2, 33.4, 44.0, z0, z1, doors=[36.0])      # r03: the NE stair hall (x' 44.0-50.1) opens onto the corridor
    wall_x(mbPa, 44.0, 16.9, 32.2, z0, z1)
    wall_y(mbPa, 43.8, 20.15, 32.8, z0, 3.65, doors=[24.0], dw=1.8, dh=2.4, wains=False)   # G014 (double height)
    wall_x(mbPa, 32.8, 43.8, 62.0, z0, 7.05, doors=[55.0], th=0.14, dw=1.8, dh=2.4, wains=False)   # r05: stays <= 32.87 clear of G140 lining
    wall_x(mbPa, 20.15, 43.8, 50.74, z0, 7.05, doors=[47.0], dw=1.8, dh=2.4, wains=False)
    wall_y(mbPa, 56.8, 32.8, 50.2, z0, z1, doors=[36.0, 41.0, 46.0])
    for x in (39.33, 46.57):
        wall_x(mbPa, x, 56.8, 62.05, z0, z1)
# F1 viewing window from the gallery into G014 (UOL south wall above the G door)
for x0, x1, z0, z1 in ((20.15, 32.8, 3.65, 4.6), (20.15, 21.0, 4.6, 6.4), (31.8, 32.8, 4.6, 6.4), (20.15, 32.8, 6.4, 7.05)):
    mbPa.box(x0, x1, 43.725, 43.875, z0, z1, 'plaster')
mbPa.poly([(21.0, 43.8, 4.6), (31.8, 43.8, 4.6), (31.8, 43.8, 6.4), (21.0, 43.8, 6.4)], 'glass_int')
for x in (21.0, 23.7, 26.4, 29.1, 31.8):
    mbPa.box(x - 0.04, x + 0.04, 43.76, 43.84, 4.6, 6.4, 'frame_alu')
# lab benches (linked duplicates) in addition labs F1-F3: r05 benchtop ChE apparatus (flasks, reagent bottles, ring stands, instrument)
bench = MB('FRNY_Lab_Bench_Unit', local=True)
bench.box(-0.75, 0.75, -1.8, 1.8, 0.0, 0.88, 'cabinet'); bench.box(-0.8, 0.8, -1.85, 1.85, 0.88, 0.92, 'bench_top')
for sy_d in (-1.35, -0.45, 0.45, 1.35):                   # cabinet drawer fronts & pulls on both bench sides
    for sx_d in (-0.755, 0.755):
        bench.box(sx_d - 0.008, sx_d + 0.008, sy_d - 0.38, sy_d + 0.38, 0.12, 0.82, 'display_white')
        bench.box(sx_d - 0.022, sx_d + 0.022, sy_d - 0.08, sy_d + 0.08, 0.70, 0.73, 'steel')
bench.box(-0.08, 0.08, -1.8, 1.8, 0.92, 1.75, 'cabinet'); bench.box(-0.3, 0.3, -1.8, 1.8, 1.45, 1.48, 'cabinet')
# benchtop apparatus: stainless ring stands, glass flasks/beakers, reagent bottles on shelf, analytical balance & PC monitor
for ys_r in (-1.15, 0.85):
    bench.box(0.32, 0.56, ys_r - 0.14, ys_r + 0.14, 0.92, 0.945, 'rig_grey')              # ring-stand base
    bench.cyl(0.44, ys_r, 0.010, 0.945, 1.56, 'steel', 8)                                 # vertical rod
    bench.box(0.30, 0.46, ys_r - 0.012, ys_r + 0.012, 1.24, 1.26, 'steel')                # clamp arm
    bench.cyl(0.38, ys_r, 0.058, 0.945, 1.12, 'glass_int', 12)                            # beaker / flask
    bench.cyl(0.38, ys_r, 0.028, 1.12, 1.22, 'glass_int', 10)                             # flask neck
for xb_b, yb_b, m_b in ((-0.46, -1.25, 'poster'), (-0.42, -1.02, 'art_a'), (-0.50, -0.82, 'glass_int'),
                        (0.42, -0.35, 'glass_int'), (-0.45, 0.35, 'art_b'), (-0.48, 0.62, 'poster')):
    bench.cyl(xb_b, yb_b, 0.048, 0.92, 1.07, m_b, 10)
    bench.cyl(xb_b, yb_b, 0.022, 1.07, 1.13, 'dark_panel', 8)
# reagent bottles along the upper reagent shelf (z=1.48)
for k_rb in range(8):
    yr_ = -1.55 + k_rb * 0.44
    bench.cyl(-0.14 if k_rb % 2 else 0.14, yr_, 0.042, 1.48, 1.66, ('art_a', 'poster', 'glass_int', 'gold')[k_rb % 4], 10)
    bench.cyl(-0.14 if k_rb % 2 else 0.14, yr_, 0.020, 1.66, 1.71, 'dark_panel', 8)
# analytical instrument + LCD monitor on benchtop
bench.box(-0.58, -0.24, 1.12, 1.58, 0.92, 1.16, 'display_white')                          # analytical balance / analyzer
bench.box(-0.59, -0.57, 1.20, 1.50, 1.00, 1.12, 'dark_panel')                             # digital display face
bench.box(0.35, 0.42, -0.18, 0.32, 1.06, 1.42, 'dark_panel')                              # lab PC monitor
bench.box(0.36, 0.44, 0.04, 0.10, 0.92, 1.08, 'rig_grey')                                 # monitor stand
# r05: detailed individual chemical fume hoods along the S labs' party wall (bright white surrounds, glass sashes, gauges, base cabinets)
for zf in (3.65, 7.75, 11.75):
    for a, b in zip(LABW[:-1], LABW[1:]):
        if a > 46.0:                               # r03: x' 46.4-50.1 is the NE stair hall
            continue
        nh = max(2, int(round((b - a - 0.6) / 2.2)))
        hw_h = (b - a - 0.6) / nh
        for hi in range(nh):
            hx0 = a + 0.30 + hi * hw_h + 0.05
            hx1 = a + 0.30 + (hi + 1) * hw_h - 0.05
            # base chemical storage cabinet + recessed toe-kick + dark epoxy deck
            mbPa.box(hx0, hx1, 16.95, 17.85, zf, zf + 0.88, 'display_white')
            mbPa.box(hx0, hx1, 16.95, 17.88, zf + 0.88, zf + 0.93, 'bench_top')
            # upper hood side cheeks, back plenum, and white canopy header
            mbPa.box(hx0, hx0 + 0.12, 16.95, 17.85, zf + 0.93, zf + 2.40, 'display_white')
            mbPa.box(hx1 - 0.12, hx1, 16.95, 17.85, zf + 0.93, zf + 2.40, 'display_white')
            mbPa.box(hx0 + 0.12, hx1 - 0.12, 16.95, 17.12, zf + 0.93, zf + 2.40, 'plaster_white')
            mbPa.box(hx0, hx1, 16.95, 17.85, zf + 1.98, zf + 2.45, 'display_white')
            # framed sliding glass sash + brushed steel pull bar + air-flow monitor gauge
            mbPa.poly([(hx0 + 0.13, 17.83, zf + 1.24), (hx1 - 0.13, 17.83, zf + 1.24),
                       (hx1 - 0.13, 17.83, zf + 1.98), (hx0 + 0.13, 17.83, zf + 1.98)], 'glass_int')
            mbPa.box(hx0 + 0.11, hx1 - 0.11, 17.82, 17.88, zf + 1.20, zf + 1.25, 'steel') # sash handle rail
            mbPa.box(hx1 - 0.10, hx1 - 0.02, 17.85, 17.88, zf + 1.55, zf + 1.72, 'dark_panel')  # airflow monitor
            mbPa.box(hx0 + 0.12, hx1 - 0.12, 17.18, 17.50, zf + 1.93, zf + 1.97, 'ceiling_light')  # internal hood task light

# ---- atrium: r04 overhaul per I04 & I05 (golden-ochre piers with warm sconces, cantilevered bright-white soffits
# with dark-bronze fascia beams, horizontal-bar/wood-top guardrails, cylindrical white pendant lights, glass display
# cases, potted ficus trees, spaced I01 hex wall, bright terrazzo)
mbAt = MB('FRNY_Schematic_Henson_Atrium_and_Distillation_Tower')


def atrium_rail(pa, pb, z):
    """I04/I05 guardrail: dark-bronze vertical posts, 4 horizontal stainless bars, clear glass, warm hardwood top cap."""
    L = math.hypot(pb[0] - pa[0], pb[1] - pa[1])
    if L < 0.05:
        return
    n = max(1, int(math.ceil(L / 1.35)))
    for k in range(n + 1):
        t_ = k / n
        px, py = pa[0] + (pb[0] - pa[0]) * t_, pa[1] + (pb[1] - pa[1]) * t_
        mbAt.box(px - 0.025, px + 0.025, py - 0.025, py + 0.025, z, z + 1.05, 'atrium_bronze')
    for zr in (0.20, 0.44, 0.68, 0.90):
        seg_box(mbAt, (pa[0], pa[1], z + zr), (pb[0], pb[1], z + zr), 0.011, 'steel')
    mbAt.poly([(pa[0], pa[1], z + 0.06), (pb[0], pb[1], z + 0.06),
               (pb[0], pb[1], z + 0.96), (pa[0], pa[1], z + 0.96)], 'glass_int')
    seg_box(mbAt, (pa[0], pa[1], z + 1.06), (pb[0], pb[1], z + 1.06), 0.036, 'wood', 0.024)


for zf in (3.65, 7.75):          # r03/r04: bright cantilevered white balcony & bridge soffits + dark bronze fascia beams (I04)
    mbAt.box(15.2, 16.8, 16.9, 50.74, zf - 0.30, zf, 'plaster_white')               # bright white cantilevered soffit
    mbAt.box(15.12, 15.22, 16.9, 50.74, zf - 0.24, zf + 0.02, 'atrium_bronze')      # dark bronze fascia edge beam
    mbAt.box(15.2, 16.8, 16.9, 50.74, zf, zf + 0.005, 'terrazzo', bot=False)
    atrium_rail((15.17, 16.95), (15.17, 50.65), zf)
    for yb in (24.4, 33.64, 43.0):
        mbAt.box(12.6, 15.2, yb - 1.2, yb + 1.2, zf - 0.30, zf, 'plaster_white')    # bright white bridge soffit
        mbAt.box(12.6, 15.2, yb - 1.23, yb - 1.15, zf - 0.24, zf + 0.02, 'atrium_bronze')
        mbAt.box(12.6, 15.2, yb + 1.15, yb + 1.23, zf - 0.24, zf + 0.02, 'atrium_bronze')
        mbAt.box(12.6, 15.2, yb - 1.2, yb + 1.2, zf, zf + 0.005, 'terrazzo', bot=False)
        for yy in (yb - 1.18, yb + 1.18):
            xr = [(12.65, 12.96), (14.64, 15.15)] if (zf < 4.0 and yb < 25.0 and yy < yb) else [(12.65, 15.15)]
            for xa, xb in xr:
                atrium_rail((xa, yy), (xb, yy), zf)
# r04 I04: signature golden-ochre architectural piers rising full height on atrium bridge bays + warm glowing wall sconces
for yp in (22.9, 25.9, 32.1, 35.15, 41.5, 44.5):
    # west-side ochre pier framing the 1939 bridge openings
    mbAt.box(12.55, 13.15, yp - 0.36, yp + 0.36, 0.15, 12.06, 'atrium_ochre')
    # east-side ochre pier along the addition balcony edge
    mbAt.box(15.20, 15.65, yp - 0.30, yp + 0.30, 0.15, 12.06, 'atrium_ochre')
    # warm wall sconces mounted on ochre piers (I04)
    for zs in (2.45, 5.80, 9.75):
        mbAt.box(13.15, 13.24, yp - 0.10, yp + 0.10, zs - 0.14, zs + 0.14, 'atrium_bronze')
        light_mesh.box(13.22, 13.34, yp - 0.08, yp + 0.08, zs - 0.10, zs + 0.10, 'atrium_pendant')
        mbAt.box(15.11, 15.20, yp - 0.09, yp + 0.09, zs - 0.12, zs + 0.12, 'atrium_bronze')
        light_mesh.box(15.03, 15.13, yp - 0.07, yp + 0.07, zs - 0.09, zs + 0.09, 'atrium_pendant')
# r04 I04: crisp bright-white cantilevered upper fascia beams along both sides of the atrium soffit + ochre spandrel cheeks
mbAt.box(12.6, 13.25, 16.9, 50.74, 11.20, 12.06, 'plaster_white')
mbAt.box(15.35, 16.8, 16.9, 50.74, 11.20, 12.06, 'plaster_white')
# r04 I04: 18 glowing cylindrical white pendant lights suspended on rods from the atrium soffit / skylight bays
for cx_p, cy_p, z_bot in (
        (13.9, 19.0, 10.2), (14.8, 19.0, 10.2),
        (13.9, 25.0, 10.2), (14.8, 25.0, 10.2), (14.2, 28.8, 9.2),
        (13.8, 32.8, 9.5), (14.8, 32.8, 9.5), (14.2, 36.2, 9.2), (14.8, 36.8, 10.0),
        (13.9, 41.2, 9.6), (14.8, 41.2, 9.6), (13.9, 44.5, 10.2), (14.8, 44.5, 10.2),
        (14.5, 21.8, 6.0), (14.5, 38.2, 6.0)):
    mbAt.cyl(cx_p, cy_p, 0.014, z_bot + 0.56, 12.06, 'steel', 8)
    mbAt.cyl(cx_p, cy_p, 0.125, z_bot + 0.50, z_bot + 0.57, 'atrium_bronze', 16)
    light_mesh.cyl(cx_p, cy_p, 0.12, z_bot, z_bot + 0.50, 'atrium_pendant', 16)
# r04 I05: ground-floor atrium lobby recessed glass display cases + warm orange accent trim + potted indoor ficus trees
for y_dc0, y_dc1 in ((28.0, 30.6), (36.8, 39.4), (46.2, 49.0)):
    mbAt.box(16.28, 16.78, y_dc0, y_dc1, 0.15, 0.85, 'accent_orange')               # warm orange-ochre display plinth
    mbAt.box(16.28, 16.78, y_dc0, y_dc1, 2.38, 2.52, 'atrium_bronze')               # top header canopy
    mbAt.box(16.72, 16.78, y_dc0, y_dc1, 0.85, 2.38, 'panel_cream')                 # bright cream back panel
    for y_s in (y_dc0, y_dc1 - 0.04):
        mbAt.box(16.28, 16.76, y_s, y_s + 0.04, 0.85, 2.38, 'steel')
    mbAt.poly([(16.30, y_dc0 + 0.04, 0.85), (16.30, y_dc1 - 0.04, 0.85),
               (16.30, y_dc1 - 0.04, 2.38), (16.30, y_dc0 + 0.04, 2.38)], 'glass_int')
    for zs_ in (1.28, 1.72, 2.10):                                                  # internal glass shelves + brochures/awards
        mbAt.box(16.34, 16.70, y_dc0 + 0.06, y_dc1 - 0.06, zs_, zs_ + 0.015, 'glass_int')
        for k_it in range(3):
            yi_ = y_dc0 + 0.35 + k_it * (y_dc1 - y_dc0 - 0.70) / 2
            mbAt.box(16.46, 16.64, yi_ - 0.11, yi_ + 0.11, zs_ + 0.015, zs_ + 0.28,
                     ('gold', 'poster', 'art_a')[k_it % 3])
    light_mesh.poly([(16.36, y_dc0 + 0.10, 2.365), (16.36, y_dc1 - 0.10, 2.365),
                     (16.64, y_dc1 - 0.10, 2.365), (16.64, y_dc0 + 0.10, 2.365)], 'atrium_pendant')


mbTrees = MB('FRNY_SP_Indoor_Ficus_Trees')     # r05: flat-shaded crisp multi-leaf branching foliage (zero clay spheres!)


def add_potted_tree(mb, cx, cy, z0=0.15):
    """r05 I05: realistic architectural ficus tree — stone planter, forked multi-stem woody trunk,
    12 spreading branches, and 260 crisp angled individual pointed ficus leaves in 3 natural greens."""
    mb.cyl(cx, cy, 0.34, z0, z0 + 0.54, 'stone_add', 20)
    mb.cyl(cx, cy, 0.36, z0 + 0.50, z0 + 0.56, 'stone_add', 20)                           # planter lip
    mb.cyl(cx, cy, 0.30, z0 + 0.52, z0 + 0.57, 'dark_panel', 16)                          # potting soil
    # multi-stem forked trunk & spreading woody limbs
    stems = [
        ((cx, cy, z0 + 0.55), (cx + 0.04, cy - 0.03, z0 + 1.38), 0.042),
        ((cx - 0.03, cy + 0.02, z0 + 0.55), (cx - 0.14, cy + 0.10, z0 + 1.48), 0.030),
        ((cx + 0.02, cy + 0.03, z0 + 0.55), (cx + 0.12, cy + 0.14, z0 + 1.44), 0.028),
    ]
    for p0, p1, rad in stems:
        pipe(mb, p0, p1, rad, 'wood', 8)
    # 12 secondary angled branches radiating into a natural crown
    branch_tips = []
    for k in range(12):
        ang = k * 2.399963                                                                 # golden angle distribution
        r_b = 0.28 + 0.24 * ((k % 3) / 2.0)
        z_b = z0 + 1.48 + 0.58 * (k / 11.0)
        base_ = stems[k % 3][1]
        tip_ = (cx + r_b * math.cos(ang), cy + r_b * math.sin(ang), z_b)
        pipe(mb, base_, tip_, 0.015, 'wood', 6)
        branch_tips.append((base_, tip_, ang))
    # 260 crisp individual pointed diamond/oval ficus leaves clustered naturally along & around branch tips
    leaf_mats = ('foliage_dk', 'foliage', 'foliage', 'foliage_lt')
    sd = int(round((cx * 17 + cy * 31) * 100)) & 0x7fffffff
    for bi, (b0, tip, bang) in enumerate(branch_tips):
        for li in range(22):
            sd = (sd * 1103515245 + 12345) & 0x7fffffff
            u1 = ((sd >> 8) & 1023) / 1023.0
            sd = (sd * 1103515245 + 12345) & 0x7fffffff
            u2 = ((sd >> 8) & 1023) / 1023.0
            sd = (sd * 1103515245 + 12345) & 0x7fffffff
            u3 = ((sd >> 8) & 1023) / 1023.0
            # sample position around the outer 60% of the branch with natural twig scatter
            f_ = 0.45 + 0.65 * u1
            lx = b0[0] + (tip[0] - b0[0]) * f_ + (u2 - 0.5) * 0.28
            ly = b0[1] + (tip[1] - b0[1]) * f_ + (u3 - 0.5) * 0.28
            lz = b0[2] + (tip[2] - b0[2]) * f_ + ((li % 5) - 2) * 0.055
            yaw = bang + (u2 - 0.5) * 2.4
            pitch = -0.35 + (u3 - 0.4) * 0.85
            roll = (u1 - 0.5) * 0.7
            L_len = 0.115 + 0.045 * u1; L_wid = 0.045 + 0.018 * u2
            ca, sa = math.cos(yaw), math.sin(yaw)
            cp, sp = math.cos(pitch), math.sin(pitch)
            cr, sr = math.cos(roll), math.sin(roll)
            fwd = (ca * cp, sa * cp, sp)
            side = (-sa * cr + ca * sp * sr, ca * cr + sa * sp * sr, -cp * sr)
            p_base = (lx, ly, lz)
            p_l = (lx + fwd[0] * L_len * 0.42 + side[0] * L_wid, ly + fwd[1] * L_len * 0.42 + side[1] * L_wid, lz + fwd[2] * L_len * 0.42 + side[2] * L_wid)
            p_tip = (lx + fwd[0] * L_len, ly + fwd[1] * L_len, lz + fwd[2] * L_len)
            p_r = (lx + fwd[0] * L_len * 0.42 - side[0] * L_wid, ly + fwd[1] * L_len * 0.42 - side[1] * L_wid, lz + fwd[2] * L_len * 0.42 - side[2] * L_wid)
            mb.poly([p_base, p_l, p_tip, p_r], leaf_mats[(bi + li) % 4])


add_potted_tree(mbTrees, 16.05, 31.15)
add_potted_tree(mbTrees, 15.95, 45.55)
# r02/r04: open stair in the atrium (G -> F1 bridge at y' 23.2-25.6): terrazzo treads, bronze stringers, glass + wood rail (I05)
for i in range(20):
    zt = 0.15 + (i + 1) * 0.175; y0 = 17.9 + i * 0.28
    mbAt.box(13.02, 14.58, y0 - 0.02, y0 + 0.28, zt - 0.045, zt, 'terrazzo')
for xs, xg in ((13.0, 12.96), (14.6, 14.64)):
    seg_box(mbAt, (xs, 17.95, 0.156), (xs, 23.2, 3.44), 0.025, 'atrium_bronze', 0.16)
    mbAt.poly([(xg, 17.9, 0.375), (xg, 23.2, 3.69), (xg, 23.2, 4.59), (xg, 17.9, 1.275)], 'glass_int')
    seg_box(mbAt, (xg, 17.85, 1.30), (xg, 23.2, 4.64), 0.032, 'wood', 0.024)
# r04 I01: bright cream horizontal-panel wall | vibrant two-tone orange pier | widely spaced vertical gold/black hex tiles
mbHex = MB('FRNY_SP_Atrium_Display_Wall')
mbHex.box(13.0, 16.75, 50.64, 50.72, 0.15, 7.0, 'panel_cream')
mbHex.box(12.81, 13.0, 50.50, 50.74, 0.15, 7.0, 'accent_orange_dk')
mbHex.box(14.95, 15.45, 50.45, 50.64, 0.15, 7.0, 'accent_orange')
mbHex.box(15.45, 15.65, 50.45, 50.64, 0.15, 7.0, 'accent_orange_lt')
# r04 I01: wider spaced arrangement (generous cream wall gaps between tiles matching I01 photo) + bright overhead wall wash
HEXC_I01 = [
    (13.52, 1.62, 'gold_hex'), (13.86, 1.88, 'gold_hex'), (13.36, 2.26, 'dark_panel'),
    (13.80, 2.48, 'gold_hex'), (14.24, 2.38, 'gold_hex'), (14.62, 2.66, 'dark_panel'),
    (13.38, 2.86, 'gold_hex'), (14.12, 2.98, 'dark_panel'),
]
for cx_, cz_, mat_h in HEXC_I01:
    hexp = [(cx_ + 0.15 * math.cos(math.pi / 3 * j + math.pi / 6),
             cz_ + 0.21 * math.sin(math.pi / 3 * j + math.pi / 6)) for j in range(6)]
    mbHex.poly([(u, 50.618, v) for u, v in hexp], mat_h)
    for j in range(6):
        (u0, v0), (u1, v1) = hexp[j], hexp[(j + 1) % 6]
        mbHex.poly([(u0, 50.635, v0), (u1, 50.635, v1), (u1, 50.618, v1), (u0, 50.618, v0)], mat_h)
# dedicated warm overhead wash behind the int_i01_wall camera (out of frame, evenly lighting the I01 wall)
light_mesh.poly([(13.4, 47.4, 3.60), (13.4, 48.8, 3.60), (15.8, 48.8, 3.60), (15.8, 47.4, 3.60)], 'ceiling_light')
# atrium clock high on the SE end wall (ATSE, y' 16.9; size and height estimated)
for rr, yy, mat in ((0.66, 16.93, 'dark_panel'), (0.6, 16.96, 'display_white')):
    for k in range(24):
        a0 = 2 * math.pi * k / 24; a1 = 2 * math.pi * (k + 1) / 24
        mbHex.poly([(14.2, yy, 9.0), (14.2 + rr * math.cos(a1), yy, 9.0 + rr * math.sin(a1)), (14.2 + rr * math.cos(a0), yy, 9.0 + rr * math.sin(a0))], mat)
mbHex.box(14.18, 14.22, 16.97, 16.99, 9.0, 9.45, 'sign_ink'); mbHex.box(14.2, 14.55, 16.97, 16.99, 8.98, 9.02, 'sign_ink')
# I03: lobby research display on the G014 (UOL) south wall (I03 photo): white hexagon tile wall, nine black banners,
# gold band, large Purdue P outline behind the banners, lettering (add_text below), long wood bench run
LDX0, LDX1, LDY, LHR = 25.0, 32.7, 43.67, 0.19       # r02: hexagons ~0.35 m across, banners 0.40 m at 0.62 m (I03)
mbHex.box(LDX0, LDX1, LDY, 43.72, 0.15, 3.14, 'hex_grout')
for r in range(16):
    cz = 0.38 + r * 1.5 * LHR
    if cz > 3.0:
        break
    for c in range(40):
        cx = LDX0 + 0.2 + c * math.sqrt(3) * LHR + (math.sqrt(3) * LHR / 2 if r % 2 else 0)
        if cx > LDX1 - 0.2:
            break
        mbHex.poly([(cx + 0.92 * LHR * math.cos(math.pi / 3 * k + math.pi / 6), LDY - 0.004,
                     cz + 0.92 * LHR * math.sin(math.pi / 3 * k + math.pi / 6)) for k in range(6)], 'display_white')
for i in range(9):                                    # banners centred on the display (I03: nine visible)
    bx0 = 26.17 + 0.62 * i
    if i == 4:                                        # centre banner: longer, carries the separations-area poster
        mbHex.box(bx0, bx0 + 0.40, 43.645, 43.652, 0.85, 2.0, 'dark_panel')
        mbHex.box(bx0 + 0.03, bx0 + 0.37, 43.642, 43.645, 0.95, 1.9, 'poster')
        mbHex.box(bx0 + 0.05, bx0 + 0.35, 43.640, 43.642, 1.74, 1.84, 'display_white')    # poster heading
    else:
        mbHex.box(bx0, bx0 + 0.40, 43.645, 43.652, 1.05, 2.0, 'dark_panel')
        lz = 1.36 + 0.05 * (i % 3)                    # outlined white word label with its word (I03)
        for u0, u1, v0, v1 in ((0.06, 0.34, lz, lz + 0.012), (0.06, 0.34, lz + 0.10, lz + 0.112),
                               (0.06, 0.072, lz, lz + 0.112), (0.328, 0.34, lz, lz + 0.112)):
            mbHex.box(bx0 + u0, bx0 + u1, 43.642, 43.645, v0, v1, 'display_white')
        mbHex.box(bx0 + 0.11, bx0 + 0.29, 43.642, 43.645, lz + 0.04, lz + 0.072, 'display_white')
        if i in (0, 2, 6, 8):                         # white copy blocks near the top of the outer banners
            for t in range(4):
                mbHex.box(bx0 + 0.05, bx0 + 0.35 - 0.07 * (t % 2), 43.642, 43.645, 1.86 - 0.05 * t, 1.88 - 0.05 * t, 'display_white')
        if i in (1, 7):                               # logo / icon block (Purdue mark on the I03 outer banners)
            mbHex.box(bx0 + 0.12, bx0 + 0.28, 43.642, 43.645, 1.70, 1.86, 'gold')
            mbHex.box(bx0 + 0.15, bx0 + 0.25, 43.640, 43.642, 1.73, 1.83, 'dark_panel')
mbHex.box(LDX0, LDX1, 43.656, 43.66, 1.78, 1.85, 'gold')


def _stroke(mb, pts, w, y, mat):
    for (x0, z0), (x1, z1) in zip(pts[:-1], pts[1:]):
        l = math.hypot(x1 - x0, z1 - z0); ux, uz = (x1 - x0) / l * w / 2, (z1 - z0) / l * w / 2
        x0, z0, x1, z1 = x0 - ux, z0 - uz, x1 + ux, z1 + uz
        mb.poly([(x0 - uz, y, z0 + ux), (x1 - uz, y, z1 + ux), (x1 + uz, y, z1 - ux), (x0 + uz, y, z0 - ux)], mat)


_P = [(27.85, 0.95), (27.85, 2.10), (29.55, 2.10)] + \
     [(29.55 + 0.4 * math.cos(math.radians(90 - 18 * k)), 1.70 + 0.4 * math.sin(math.radians(90 - 18 * k))) for k in range(1, 11)] + \
     [(27.85, 1.30)]   # r02: whole P below the subtitle (I03)
_P = [(x + 0.15 * (z - 0.95), z) for x, z in _P]                              # slanted 'motion P' (approximate)
_stroke(mbHex, _P, 0.2, 43.663, 'dark_panel'); _stroke(mbHex, _P, 0.06, 43.6615, 'gold')
# atrium: emissive panels under the balcony slabs
for zf in (3.65, 7.75):
    for j in range(11):
        cy = 18.4 + 3.0 * j
        light_mesh.poly([(15.8, cy - 0.5, zf - 0.31), (15.8, cy + 0.5, zf - 0.31), (16.2, cy + 0.5, zf - 0.31), (16.2, cy - 0.5, zf - 0.31)], 'ceiling_light')
    for yb in (24.4, 33.64, 43.0):                                              # under the bridges
        light_mesh.poly([(13.2, yb - 0.3, zf - 0.31), (13.2, yb + 0.3, zf - 0.31), (14.6, yb + 0.3, zf - 0.31), (14.6, yb - 0.3, zf - 0.31)], 'ceiling_light')
# bubble-cap distillation column display (first-pass feature kept; estimate)
mbAt.cyl(14.6, 47.3, 0.38, 0.15, 9.2, 'glass_int', 20)
for i in range(16):
    mbAt.cyl(14.6, 47.3, 0.36, 0.6 + i * 0.52, 0.64 + i * 0.52, 'steel', 20)
mbAt.cyl(14.6, 47.3, 0.5, 0.15, 0.45, 'steel', 20)
# benches (wood, I03) as linked duplicates
benchA = MB('FRNY_Atrium_Bench_Unit', local=True)    # r02: 80 mm hardwood top on braced steel U-frames (I03)
benchA.box(-0.24, 0.24, -1.1, 1.1, 0.38, 0.46, 'wood')
for yl in (-0.85, 0.85):
    for xs in (-0.20, 0.17):
        benchA.box(xs, xs + 0.03, yl - 0.02, yl + 0.02, 0.0, 0.38, 'steel')
    benchA.box(-0.20, 0.20, yl - 0.02, yl + 0.02, 0.34, 0.38, 'steel')
    benchA.box(-0.20, 0.20, yl - 0.02, yl + 0.02, 0.0, 0.03, 'steel')
seg_box(benchA, (0.0, -0.85, 0.05), (0.0, 0.85, 0.32), 0.015, 'steel')
seg_box(benchA, (0.0, 0.85, 0.05), (0.0, -0.85, 0.32), 0.015, 'steel')

# ---- G140 Dow multimedia auditorium. r03 per I08 (dossier I4; RESEARCH ANSWER 8, d3d98d88 b): a flat front table row
# and 9 curved stepped tiers concentric with the crescent (arc centre x' 23.1, y' 43.6), continuous white fixed desks
# with modesty panels, dark upholstered swivel chairs, 2 radial stepped aisles / 3 banks, grey-taupe carpet, warm cream
# side walls, light wood acoustic panels on the upper rear wall, white ceiling with converging linear strips (lights).
# Datum: the front stays at G and the rake rises NE to the F1 cross-aisle (3.65), per brief 1.5 (the real hall probably
# rakes down below grade; README 114, interior_layout rows 66-67). Radii, rise, chair pitch and counts are estimates.
mbAu = MB('FRNY_Schematic_200_Seat_Auditorium')
ax0, ax1, ay0, ay1 = AUD
ty0, ty1 = ay0 + 0.1, ay1 - 0.1                                           # inside the side walls
ACX, ACY = 23.1, 43.6                                                     # tier arc centre (concentric with the GIS arc)
R_FRONT, T_FRONT, T_DEPTH, T_RISE, NT = 14.6, 1.2, 1.05, 0.35, 9
AISLE_S, AISLE_HW = math.sin(math.radians(10.0)), 0.55                   # radial aisles at +-10 deg, 1.1 m wide
XIN = lambda y: 50.10 - 0.004824 * (y - 16.74)                            # inner face of the NE wall (T 0.40)


def t_front(r):
    """Front radius of tier r (0 = the flat front table row on the floor)."""
    return R_FRONT if r == 0 else R_FRONT + T_FRONT + (r - 1) * T_DEPTH


def t_z(r):
    return 0.15 + r * T_RISE


def arc_x(R):
    return lambda y: ACX + math.sqrt(max(R * R - (y - ACY) ** 2, 0.0))


def band_y(mb, fin, fout, y0, y1, z0, z1, mat, n=None, ends=True):
    """Prism between the curves x = fin(y) (front, toward the stage) and x = fout(y) for y0..y1, z0..z1 (frame)."""
    n = n or max(2, int(math.ceil((y1 - y0) / 0.6)))
    ys = [y0 + (y1 - y0) * k / n for k in range(n + 1)]
    A = [(fin(y), y) for y in ys]; Bq = [(fout(y), y) for y in ys]
    for k in range(n):
        (xa, ya), (xb, yb) = A[k], A[k + 1]
        (xc, yc), (xd, yd) = Bq[k], Bq[k + 1]
        mb.poly([(xa, ya, z1), (xc, yc, z1), (xd, yd, z1), (xb, yb, z1)], mat)            # top
        mb.poly([(xa, ya, z0), (xa, ya, z1), (xb, yb, z1), (xb, yb, z0)], mat)            # front (riser)
        mb.poly([(xd, yd, z0), (xd, yd, z1), (xc, yc, z1), (xc, yc, z0)], mat)            # back
    if ends:
        for (xa, ya), (xc, yc), s in ((A[0], Bq[0], 1), (A[-1], Bq[-1], -1)):
            q = [(xa, ya, z0), (xc, yc, z0), (xc, yc, z1), (xa, ya, z1)]
            mb.poly(q if s > 0 else q[::-1], mat)


def bank_spans(R, margin=0.1):
    """y-intervals of the three seating banks at radius R (the two aisles are radial)."""
    ya = AISLE_S * R
    return [(ty0 + margin, ACY - ya - AISLE_HW), (ACY - ya + AISLE_HW, ACY + ya - AISLE_HW), (ACY + ya + AISLE_HW, ty1 - margin)]


R_END = t_front(NT) + T_DEPTH                                             # rear edge of the last tier (25.25)
mbAu.poly([(ax0, ty0, 0.154), (ax1 - 0.3, ty0, 0.154), (ax1 - 0.3, ty1, 0.154), (ax0, ty1, 0.154)], 'carpet_taupe')
for r in range(1, NT + 1):                                                # carpeted tiers (risers face the stage)
    band_y(mbAu, arc_x(t_front(r)), arc_x(t_front(r) + T_DEPTH), ty0, ty1, 0.15, t_z(r), 'carpet_taupe', ends=False)
band_y(mbAu, arc_x(R_END), lambda y: XIN(y) + 0.02, ty0, ty1, 0.15, t_z(NT + 1), 'carpet_taupe', ends=False)   # cross-aisle
for r in range(1, NT + 2):                                                # aisle half-steps (2 x 175 mm per riser)
    Rr = t_front(r) if r <= NT else R_END
    for sgn in (-1, 1):
        yc = ACY + sgn * AISLE_S * (Rr - 0.26)
        band_y(mbAu, arc_x(Rr - 0.525), arc_x(Rr), yc - AISLE_HW, yc + AISLE_HW, t_z(r - 1), t_z(r - 1) + T_RISE / 2,
               'carpet_taupe', n=2)
# desks (white fixed tops + modesty panels; front row: loose tables on steel legs) and chair positions
chair = MB('FRNY_Auditorium_Chair_Unit', local=True)      # dark upholstered swivel chair on a pedestal, faces local -x
chair.cyl(0.0, 0.0, 0.21, 0.0, 0.025, 'dark_panel', 10)
chair.cyl(0.0, 0.0, 0.028, 0.025, 0.40, 'steel', 8)
chair.box(-0.25, 0.20, -0.24, 0.24, 0.40, 0.49, 'chair_dk')
chair.box(0.17, 0.25, -0.23, 0.23, 0.52, 0.96, 'chair_dk')
chair.box(0.06, 0.18, -0.03, 0.03, 0.42, 0.62, 'steel')
CHAIRS = []
for r in range(NT + 1):
    R0, z0 = t_front(r), t_z(r)
    Rc = R0 + 0.78
    for ya_, yb_ in bank_spans(R0 + 0.27):
        if yb_ - ya_ < 0.8:
            continue
        band_y(mbAu, arc_x(R0 + 0.03), arc_x(R0 + 0.50), ya_, yb_, z0 + 0.72, z0 + 0.75, 'aud_desk')     # r04 I08: warm ivory desk top
        if r:
            band_y(mbAu, arc_x(R0 + 0.03), arc_x(R0 + 0.06), ya_, yb_, z0, z0 + 0.72, 'aud_desk')        # warm ivory modesty panel
            band_y(mbAu, arc_x(R0 + 0.02), arc_x(R0 + 0.04), ya_, yb_, z0, z0 + 0.08, 'wainscot')        # I08: purple riser base trim
        else:
            nlg = max(1, int(round((yb_ - ya_) / 1.8)))
            for k in range(nlg + 1):
                yl = ya_ + 0.05 + (yb_ - ya_ - 0.1) * k / nlg
                for Rl in (R0 + 0.08, R0 + 0.45):
                    xl = arc_x(Rl)(yl)
                    mbAu.box(xl - 0.02, xl + 0.02, yl - 0.02, yl + 0.02, z0, z0 + 0.72, 'steel')
        t0 = math.asin(max(-1.0, min(1.0, (ya_ + 0.35 - ACY) / Rc)))
        t1 = math.asin(max(-1.0, min(1.0, (yb_ - 0.35 - ACY) / Rc)))
        nc = int((t1 - t0) * Rc / 0.75) + 1                                # 0.75 m chair pitch (estimate)
        for k in range(nc):
            th = (t0 + t1) / 2 if nc == 1 else t0 + (t1 - t0) * k / (nc - 1)
            CHAIRS.append(((ACX + Rc * math.cos(th), ACY + Rc * math.sin(th), z0), math.degrees(th)))
print('FRNY r03 G140 chairs:', len(CHAIRS))
# teaching wall: low platform, screen, whiteboards, lectern, ceiling projector (r05: unified front lining clear of G014 wall -> zero seam)
mbAu.box(ax0, ax0 + 2.3, 38.6, 48.6, 0.15, 0.45, 'carpet_taupe')
mbAu.box(ax0 + 0.07, ax0 + 0.14, 40.2, 46.8, 1.9, 5.6, 'screen')
for y0_, y1_ in ((35.6, 39.6), (47.4, 51.4)):
    mbAu.box(ax0 + 0.035, ax0 + 0.068, y0_ - 0.04, y1_ + 0.04, 1.81, 3.09, 'frame_alu')
    mbAu.box(ax0 + 0.068, ax0 + 0.075, y0_, y1_, 1.85, 3.05, 'display_white')
mbAu.box(ax0 + 1.0, ax0 + 1.55, 40.4, 41.1, 0.45, 1.52, 'wood')
mbAu.box(ax0 + 0.95, ax0 + 1.6, 40.35, 41.15, 1.52, 1.56, 'dark_panel')
mbAu.box(41.3, 41.8, 43.2, 43.8, 6.75, 7.05, 'dark_panel')
for y, dF1 in ((ay0 + 0.05, []), (ay1 - 0.05, [48.6])):     # r04 I08: warm cream side walls (aud_wall)
    wall_y(mbAu, y, ax0, ax1, 0.15, 3.65, doors=[36.9], th=0.14, mat='aud_wall', dw=1.2, dh=2.3, wains=False)
    wall_y(mbAu, y, ax0, ax1, 3.65, 7.05, doors=dF1, th=0.14, mat='aud_wall', dw=1.2, dh=2.3, wains=False)
mbAu.box(32.725, 32.875, 34.5, 43.8, 0.15, 7.05, 'aud_wall')                # front wall (N part is the G014 east wall <= 32.87)
mbAu.box(32.875, 32.905, ty0, ty1, 0.15, 7.05, 'aud_wall')                  # r05: seamless full-width stage wall lining (proud of 32.87)


def wood_wall(y0, y1, z0, z1):
    """Light wood acoustic panels (1.2 m modules) on the inner face of the NE wall."""
    n = max(1, int(round((y1 - y0) / 1.2)))
    for k in range(n):
        a = y0 + (y1 - y0) * k / n + 0.008; b = y0 + (y1 - y0) * (k + 1) / n - 0.008
        if b - a > 0.05 and z1 - z0 > 0.05:
            mbAu.poly([(XIN(a) - 0.015, a, z0), (XIN(a) - 0.015, a, z1), (XIN(b) - 0.015, b, z1), (XIN(b) - 0.015, b, z0)],
                      'wood_light')


WC_AU = [c for c in (31.99 + 3.966 * k for k in range(8)) if ty0 - 0.97 < c < ty1 + 0.97]   # F1 windows (4.55-6.35)
ed = [ty0] + [v for c in WC_AU for v in (max(ty0, c - 1.02), min(ty1, c + 1.02))] + [ty1]
for k in range(0, len(ed), 2):
    wood_wall(ed[k], ed[k + 1], 3.75, 7.0)                                  # piers between the window openings
for c in WC_AU:
    wood_wall(max(ty0, c - 1.02), min(ty1, c + 1.02), 3.75, 4.50)
    wood_wall(max(ty0, c - 1.02), min(ty1, c + 1.02), 6.40, 7.0)

# ---- G014 unit operations laboratory (double height). r03 per RESEARCH ANSWER 8 c (d3d98d88) and photos I06 / I07
# (+ CHE year-in-pictures 2012-13 p51, 2013-14 p15 / p16): cream-painted CMU to the roof, no suspended ceiling (exposed
# cream steel joists and deck, linear strip lights), medium-grey epoxy floor with yellow safety-lane stripes, a straight
# grey steel stair along the W window wall to a level-1 crossover feeding a freestanding two-sided catwalk spine on cream
# wide-flange portal frames, grey square-tube guards with wire-mesh infill and pipe handrails, matte-black strut cages
# holding glass / stainless distillation columns with small base reboilers, white bench decks with variac rows, black
# computer tables, powder-blue experiment boards. All positions, sizes and counts are estimates.
mbUO = MB('FRNY_SP_Unit_Ops_Rig')
PZ = 3.48                                                                  # catwalk deck (18 x 185 mm risers)
SX0, SX1, SY0, SY1 = 25.6, 27.4, 45.6, 59.0                                # central spine
STX0, STX1, STY0, STY1 = 20.45, 21.35, 52.3, 57.3                          # stair along the W window wall
UNI, TF, TW = 0.021, 0.014, 0.009                                          # strut half-width; flange / web thickness


def h_beam_x(mb, x0, x1, y, zc, d, b, mat):
    mb.box(x0, x1, y - b / 2, y + b / 2, zc + d / 2 - TF, zc + d / 2, mat)
    mb.box(x0, x1, y - b / 2, y + b / 2, zc - d / 2, zc - d / 2 + TF, mat)
    mb.box(x0, x1, y - TW / 2, y + TW / 2, zc - d / 2 + TF, zc + d / 2 - TF, mat)


def h_beam_y(mb, y0, y1, x, zc, d, b, mat):
    mb.box(x - b / 2, x + b / 2, y0, y1, zc + d / 2 - TF, zc + d / 2, mat)
    mb.box(x - b / 2, x + b / 2, y0, y1, zc - d / 2, zc - d / 2 + TF, mat)
    mb.box(x - TW / 2, x + TW / 2, y0, y1, zc - d / 2 + TF, zc + d / 2 - TF, mat)


def h_col(mb, x, y, z0, z1, d, b, mat):
    """Wide-flange column, web in the x-z (portal) plane."""
    mb.box(x - d / 2, x - d / 2 + TF, y - b / 2, y + b / 2, z0, z1, mat)
    mb.box(x + d / 2 - TF, x + d / 2, y - b / 2, y + b / 2, z0, z1, mat)
    mb.box(x - d / 2 + TF, x + d / 2 - TF, y - TW / 2, y + TW / 2, z0, z1, mat)


def mesh_guard(mb, pa, pb, za, zb, h=1.07):
    """Grey square-tube guard with woven wire-mesh infill and a pipe handrail (I06 / I07), base za at pa to zb at pb."""
    L = math.hypot(pb[0] - pa[0], pb[1] - pa[1]); n = max(1, int(math.ceil(L / 1.5)))
    for k in range(n + 1):
        t = k / n
        px, py, pz = pa[0] + (pb[0] - pa[0]) * t, pa[1] + (pb[1] - pa[1]) * t, za + (zb - za) * t
        mb.box(px - 0.022, px + 0.022, py - 0.022, py + 0.022, pz, pz + h - 0.03, 'rig_grey')
    for zr in (0.10, h - 0.10):
        seg_box(mb, (pa[0], pa[1], za + zr), (pb[0], pb[1], zb + zr), 0.02, 'rig_grey')
    pipe(mb, (pa[0], pa[1], za + h), (pb[0], pb[1], zb + h), 0.021, 'rig_grey', 10)
    mb.poly([(pa[0], pa[1], za + 0.12), (pb[0], pb[1], zb + 0.12), (pb[0], pb[1], zb + h - 0.12),
             (pa[0], pa[1], za + h - 0.12)], 'guard_mesh')


def strut_cage(mb, x0, x1, y0, y1, nx, ny, levels):
    """Matte-black 3D strut cage (I06 / I07): posts on a grid, ties at each level, diagonals on the end frames."""
    xs = [x0 + (x1 - x0) * i / nx for i in range(nx + 1)]
    ys = [y0 + (y1 - y0) * j / ny for j in range(ny + 1)]
    for x in xs:
        for y in ys:
            mb.box(x - UNI, x + UNI, y - UNI, y + UNI, 0.15, levels[-1], 'unistrut')
    for z in levels[1:]:
        for x in xs:
            mb.box(x - UNI, x + UNI, y0, y1, z - UNI, z + UNI, 'unistrut')
        for y in ys:
            mb.box(x0, x1, y - UNI, y + UNI, z - UNI, z + UNI, 'unistrut')
    for y in (y0, y1):
        for za, zb in zip(levels[1:-1], levels[2:]):
            seg_box(mb, (x0, y, za), (x1, y, zb), UNI * 0.8, 'unistrut')
    return xs, ys


def dist_column(mb, cx, cy, zb, zt, stainless=False):
    """Glass (or stainless) column: small cylindrical base reboiler, flanged sections, coil condenser, reflux head."""
    mb.cyl(cx, cy, 0.19, zb, zb + 0.40, 'steel', 18)
    mb.cyl(cx, cy, 0.21, zb + 0.40, zb + 0.43, 'steel', 18)
    z, k = zb + 0.43, 0
    while z < zt - 1.05:                                                   # float-safe: z grows >= 0.02 per pass
        z1 = min(z + 0.90, zt - 1.05)
        mb.cyl(cx, cy, 0.055, z, z1, 'steel' if (stainless or k % 3 == 2) else 'glass_int', 12, top=False)
        mb.cyl(cx, cy, 0.095, z1 - 0.02, z1 + 0.02, 'steel', 12)          # flange pair
        z, k = z1 + 0.02, k + 1
    mb.cyl(cx, cy, 0.09, z, zt - 0.12, 'glass_int', 12, top=False)        # condenser jacket
    zc = z + 0.06
    while zc < zt - 0.15:
        mb.cyl(cx, cy, 0.075, zc, zc + 0.012, 'steel', 12); zc += 0.075    # coil seen through the jacket
    mb.cyl(cx, cy, 0.11, zt - 0.12, zt, 'steel', 12)                        # reflux head
    pipe(mb, (cx, cy, zt - 0.06), (cx + 0.35, cy, zt - 0.06), 0.015, 'steel')


def variacs(mb, pts, z):
    """Small grey variac boxes with black knobs (I06 / I07)."""
    for vx, vy in pts:
        mb.box(vx - 0.09, vx + 0.09, vy - 0.07, vy + 0.07, z, z + 0.15, 'cabinet')
        mb.cyl(vx, vy, 0.035, z + 0.15, z + 0.18, 'dark_panel', 10)


# floor: medium-grey epoxy with ~0.10 m yellow safety-lane stripes around the rigs (ANSWER 8 c2)
mbUO.poly([(20.25, 43.9, 0.156), (32.7, 43.9, 0.156), (32.7, 61.9, 0.156), (20.25, 61.9, 0.156)], 'epoxy')
for x0_, x1_, y0_, y1_ in ((22.85, 22.95, 45.9, 56.8), (25.25, 25.35, 45.9, 58.8), (27.75, 27.85, 45.9, 58.8),
                           (30.95, 31.05, 45.9, 58.8), (21.45, 31.05, 45.85, 45.95)):
    mbUO.poly([(x0_, y0_, 0.158), (x1_, y0_, 0.158), (x1_, y1_, 0.158), (x0_, y1_, 0.158)], 'safety')
# strut cages flanking the spine, columns, bench decks with variacs, experiment boards (ANSWER 8 c5)
LEV = (0.15, 0.40, 0.95, 2.2, 3.48, 4.8, 6.2)
GRID = {'W': strut_cage(mbUO, 23.0, 25.2, 46.2, 56.6, 2, 7, LEV), 'E': strut_cage(mbUO, 27.9, 30.9, 46.2, 58.6, 2, 8, LEV)}


def cell(key, i, j):
    xs, ys = GRID[key]
    return xs[i], xs[i + 1], ys[j], ys[j + 1]


for key, i, j, zt, ss in (('W', 0, 1, 6.0, False), ('W', 1, 3, 5.6, False), ('W', 0, 5, 6.0, True), ('E', 1, 1, 6.0, False),
                          ('E', 0, 2, 5.4, False), ('E', 1, 4, 6.0, True), ('E', 0, 6, 5.8, False)):
    xa, xb, ya, yb = cell(key, i, j)
    cx, cy = (xa + xb) / 2, (ya + yb) / 2
    mbUO.box(cx - 0.30, cx + 0.30, cy - 0.30, cy + 0.30, 0.36, 0.40, 'unistrut')      # base plate on the 0.40 ties
    dist_column(mbUO, cx, cy, 0.40, zt, ss)
for key, i, j in (('W', 1, 0), ('W', 0, 2), ('W', 1, 5), ('W', 1, 6), ('E', 0, 0), ('E', 0, 3), ('E', 1, 5), ('E', 0, 7)):
    xa, xb, ya, yb = cell(key, i, j)
    mbUO.box(xa, xb, ya, yb, 0.93, 0.96, 'display_white')                  # white laminate bench deck
    variacs(mbUO, [((xa + xb) / 2, ya + 0.25 + k * 0.32) for k in range(4)], 0.96)
for xb0, xb1, yb0, yb1 in ((22.955, 22.975, 47.2, 48.4), (25.225, 25.245, 51.6, 52.8), (30.925, 30.945, 48.6, 49.8),
                           (30.925, 30.945, 53.3, 54.5)):
    mbUO.box(xb0, xb1, yb0, yb1, 1.1, 2.9, 'board_blue')                   # powder-blue experiment boards
# black computer tables with monitors (operators face S) and a white bench with variacs on the S wall
for x0_ in (25.6, 28.4):
    mbUO.box(x0_, x0_ + 2.4, 44.1, 44.9, 0.74, 0.77, 'bench_top')
    for lx in (x0_ + 0.05, x0_ + 2.31):
        for ly in (44.15, 44.81):
            mbUO.box(lx, lx + 0.04, ly, ly + 0.04, 0.15, 0.74, 'unistrut')
    for mx in (x0_ + 0.6, x0_ + 1.8):
        mbUO.box(mx - 0.30, mx + 0.30, 44.36, 44.39, 0.86, 1.20, 'dark_panel')
        mbUO.box(mx - 0.03, mx + 0.03, 44.31, 44.36, 0.77, 0.88, 'unistrut')
mbUO.box(20.4, 22.9, 44.05, 44.8, 0.90, 0.93, 'display_white')
for lx in (20.45, 22.81):
    for ly in (44.08, 44.73):
        mbUO.box(lx, lx + 0.04, ly, ly + 0.04, 0.15, 0.90, 'unistrut')
variacs(mbUO, [(20.75 + k * 0.6, 44.4) for k in range(4)], 0.93)
# catwalk: crossover + spine decks on cream wide-flange portal frames (ANSWER 8 c3)
mbUO.box(STX0, SX0, STY1, SY1, PZ - 0.04, PZ, 'rig_grey')
mbUO.box(SX0, SX1, SY0, SY1, PZ - 0.04, PZ, 'rig_grey')
for xb in (SX0 + 0.1, SX1 - 0.1):
    h_beam_y(mbUO, SY0, SY1, xb, PZ - 0.19, 0.30, 0.15, 'steel_cream')
for yb in (STY1 + 0.1, SY1 - 0.1):
    h_beam_x(mbUO, STX0, SX0 + 0.1, yb, PZ - 0.19, 0.30, 0.15, 'steel_cream')
for yc in (46.0, 50.3, 54.6, 58.9):
    for xc in (SX0 + 0.1, SX1 - 0.1):
        h_col(mbUO, xc, yc, 0.15, PZ - 0.34, 0.25, 0.25, 'steel_cream')
    h_beam_x(mbUO, SX0 + 0.1, SX1 - 0.1, yc, PZ - 0.19, 0.30, 0.15, 'steel_cream')
for xc in (21.45, 23.5):
    h_col(mbUO, xc, SY1 - 0.1, 0.15, PZ - 0.34, 0.25, 0.25, 'steel_cream')
# guards (ANSWER 8 c4): spine E / W / S, N edge, crossover S edge and W end
mesh_guard(mbUO, (SX1 - 0.03, SY0 + 0.03), (SX1 - 0.03, SY1 - 0.03), PZ, PZ)
mesh_guard(mbUO, (SX0 + 0.03, SY0 + 0.03), (SX0 + 0.03, STY1), PZ, PZ)
mesh_guard(mbUO, (SX0 + 0.03, SY0 + 0.03), (SX1 - 0.03, SY0 + 0.03), PZ, PZ)
mesh_guard(mbUO, (STX0 + 0.03, SY1 - 0.03), (SX1 - 0.03, SY1 - 0.03), PZ, PZ)
mesh_guard(mbUO, (STX1 + 0.05, STY1 + 0.03), (SX0, STY1 + 0.03), PZ, PZ)
mesh_guard(mbUO, (STX0 + 0.03, STY1 + 0.03), (STX0 + 0.03, SY1 - 0.03), PZ, PZ)
# straight grey steel stair along the W window wall (I06): 18 x 185 mm risers, 278 mm going, top riser to the deck
for i in range(17):
    zt = 0.15 + (i + 1) * 0.185; yt = STY0 + (i + 1) * 0.278
    mbUO.box(STX0, STX1, yt - 0.30, yt, zt - 0.04, zt, 'rig_grey')
for xs in (STX0 - 0.03, STX1 + 0.03):
    seg_box(mbUO, (xs, STY0 - 0.05, 0.17), (xs, STY1, PZ - 0.15), 0.02, 'rig_grey', 0.12)    # stays above z 0
# r04 I06: full grey steel wire-mesh guards on BOTH sides of the stair (E open side AND W window-wall side)
mesh_guard(mbUO, (STX1 + 0.06, STY0 + 0.28), (STX1 + 0.06, STY1), 0.335, PZ, 0.95)
mesh_guard(mbUO, (STX0 - 0.04, STY0 + 0.28), (STX0 - 0.04, STY1), 0.335, PZ, 0.95)
for zp in (5.0, 5.3, 5.6):                                                 # pipe rack on the E wall (kept from r01)
    pipe(mbUO, (32.5, 44.5, zp), (32.5, 61.5, zp), 0.06, 'steel')
for yb_ in (45.0, 48.0, 51.0, 54.0, 57.0, 60.0):
    mbUO.box(32.38, 32.705, yb_ - 0.03, yb_ + 0.03, 4.88, 4.93, 'rig_grey')
# cream-painted CMU linings to the deck (ANSWER 8 c1), clear of the door / viewing-window openings
for x0_, x1_, y0_, y1_, z0_, z1_ in (
        (20.227, 20.245, 43.9, 46.1, 0.15, 7.45), (20.227, 20.245, 47.9, 50.74, 0.15, 7.45), (20.227, 20.245, 46.1, 47.9, 2.55, 7.45),
        (32.705, 32.723, 43.9, 54.1, 0.15, 7.45), (32.705, 32.723, 55.9, 61.9, 0.15, 7.45), (32.705, 32.723, 54.1, 55.9, 2.55, 7.45),
        (20.25, 23.1, 43.877, 43.895, 0.15, 4.6), (24.9, 32.7, 43.877, 43.895, 0.15, 4.6), (23.1, 24.9, 43.877, 43.895, 2.55, 4.6),
        (20.25, 21.0, 43.877, 43.895, 4.6, 6.4), (31.8, 32.7, 43.877, 43.895, 4.6, 6.4), (20.25, 32.7, 43.877, 43.895, 6.4, 7.45),
        (20.3, 21.0, 61.925, 61.94, 0.15, 7.45), (31.0, 32.7, 61.925, 61.94, 0.15, 7.45), (21.0, 31.0, 61.925, 61.94, 0.15, 0.6)):
    mbUO.box(x0_, x1_, y0_, y1_, z0_, z1_, 'cmu')
# r03 QC: the W notch wall (A_notchE, inner face x' ~20.28-20.30) is CMU around its F1 windows too (p51), so it gets the
# same lining (face 20.325, clear of the 20.36 stair wall rail), clear of its 3 G (1.65 m, z 1.0-2.8) and 3 F1 (1.95 m,
# z 4.55-6.35) openings; bay centres as add_face (3 bays, 1.0 m end margins, wall y' 50.739-62.347)
NOTCH_C = sorted(62.347 - (1.0 + (62.347 - 50.739 - 2.0) / 3 * (k + 0.5)) for k in range(3))
for z0_, z1_ in ((0.15, 1.0), (2.8, 4.55), (6.35, 7.45)):
    mbUO.box(20.29, 20.325, 50.74, 61.92, z0_, z1_, 'cmu')
for hw_, z0_, z1_ in ((0.825, 1.0, 2.8), (0.975, 4.55, 6.35)):
    edges_ = [50.74] + [e for c in NOTCH_C for e in (c - hw_, c + hw_)] + [61.92]
    for ya_, yb_ in zip(edges_[0::2], edges_[1::2]):
        mbUO.box(20.29, 20.325, ya_, yb_, z0_, z1_, 'cmu')
# r04 (I07 shows painted cream CMU reveals around ALL G014 W windows): extend returns to x'=20.095 (back of frames)
for hw_, z0_, z1_ in ((0.825, 1.0, 2.8), (0.975, 4.55, 6.35)):
    for c in NOTCH_C:
        mbUO.box(20.095, 20.325, c - hw_, c - hw_ + 0.018, z0_, z1_, 'cmu')
        mbUO.box(20.095, 20.325, c + hw_ - 0.018, c + hw_, z0_, z1_, 'cmu')
        mbUO.box(20.095, 20.325, c - hw_ + 0.018, c + hw_ - 0.018, z0_, z0_ + 0.018, 'cmu')
        mbUO.box(20.095, 20.325, c - hw_ + 0.018, c + hw_ - 0.018, z1_ - 0.018, z1_, 'cmu')
# exposed roof structure: cream deck soffit, wide-flange joists, suspended linear strip lights (ANSWER 8 c1)
mbUO.box(20.25, 32.7, 43.9, 61.95, 7.43, 7.449, 'steel_cream', top=False)
for k in range(9):
    h_beam_x(mbUO, 20.25, 32.7, 44.6 + k * 2.15, 7.255, 0.35, 0.17, 'steel_cream')
for xl in (21.8, 24.2, 26.5, 28.8, 31.2):
    mbUO.box(xl - 0.09, xl + 0.09, 44.4, 61.4, 6.92, 6.98, 'cabinet')
    light_mesh.poly([(xl - 0.07, 44.45, 6.915), (xl - 0.07, 61.35, 6.915), (xl + 0.07, 61.35, 6.915), (xl + 0.07, 44.45, 6.915)],
                    'ceiling_light')
    light_mesh.poly([(xl - 0.07, 44.45, 6.985), (xl + 0.07, 44.45, 6.985), (xl + 0.07, 61.35, 6.985), (xl - 0.07, 61.35, 6.985)],
                    'ceiling_light')               # r03 QC: open strips also light the cream deck (p51 bright ceiling)
    for k in range(9):
        yh = 44.6 + k * 2.15
        mbUO.box(xl - 0.006, xl + 0.006, yh - 0.006, yh + 0.006, 6.98, 7.08, 'rig_grey')   # hanger rods

# ---- stairs (dog-leg): flights + landings, in the slab holes
mbSt2 = MB('FRNY_SP_Interior_Stairs')
LV = [0.15, 3.65, 7.75, 11.75]
for x0, x1, y0, y1, ax in STAIRS:
    for li in range(3):
        za, zb_ = LV[li], LV[li + 1]; zm = (za + zb_) / 2
        nst = 11
        if ax == 'y':
            xm = (x0 + x1) / 2
            for i in range(nst):
                f = i / nst
                mbSt2.box(x0, xm - 0.05, y1 - 1.3 - (y1 - y0 - 2.6) * (f + 1 / nst), y1 - 1.3 - (y1 - y0 - 2.6) * f, za, za + (zm - za) * (i + 1) / nst, 'concrete')
                mbSt2.box(xm + 0.05, x1, y0 + 1.3 + (y1 - y0 - 2.6) * f, y0 + 1.3 + (y1 - y0 - 2.6) * (f + 1 / nst), zm, zm + (zb_ - zm) * (i + 1) / nst, 'concrete')
            mbSt2.box(x0, x1, y0, y0 + 1.3, zm - 0.2, zm, 'concrete')
            mbSt2.box(x0, x1, y1 - 1.3, y1, zb_ - 0.3, zb_, 'concrete')         # r03: floor landing in the slab hole
        else:
            ym = (y0 + y1) / 2
            for i in range(nst):
                f = i / nst
                mbSt2.box(x1 - 1.3 - (x1 - x0 - 2.6) * (f + 1 / nst), x1 - 1.3 - (x1 - x0 - 2.6) * f, y0, ym - 0.05, za, za + (zm - za) * (i + 1) / nst, 'concrete')
                mbSt2.box(x0 + 1.3 + (x1 - x0 - 2.6) * f, x0 + 1.3 + (x1 - x0 - 2.6) * (f + 1 / nst), ym + 0.05, y1, zm, zm + (zb_ - zm) * (i + 1) / nst, 'concrete')
            mbSt2.box(x0, x0 + 1.3, y0, y1, zm - 0.2, zm, 'concrete')
            mbSt2.box(x1 - 1.3, x1, y0, y1, zb_ - 0.3, zb_, 'concrete')         # r03: floor landing in the slab hole
# entrance vestibules: SW main entrance passage to the atrium (T01), SE stair landing platform (D03)
mbSt2.box(0.7, 12.2, 31.9, 35.4, 0.15, 0.5, 'terrazzo')
for i in range(2):
    mbSt2.box(12.2 + i * 0.3, 12.5 + i * 0.3, 31.9, 35.4, 0.15, 0.5 - (i + 1) * 0.12, 'terrazzo')
mbSt2.box(26.75, 30.2, 0.5, 2.0, 0.15, 0.76, 'terrazzo')

# ------------------------------------------------------------------ build objects
built = {}


def B(mb, collection=None, reuse=None):
    ob = bpy.data.objects.get(reuse) if reuse else None
    o = mb.build(root, collection or ecol, ob)
    if o is not None:
        built[o.name] = o
    return o


for mb in (mbWall, mbBr, mbBand, mbG, mbFr, mbSt, mbP, mbE, mbRoof, mbCu, mbSoff, mbSky, mbAW, mbArc, mbAT, mbAG, mbAWi, mbAR, mbPH):
    B(mb)
for k, nm in (('1', 'FRNY_Schematic_Floor_Plate_2'), ('2', 'FRNY_Schematic_Floor_Plate_3'), ('3', 'FRNY_Schematic_Floor_Plate_4'), ('C', 'FRNY_Schematic_Floor_Plate_5')):
    B(mbSl[k], icol, nm)
B(mbSl['G'], icol)
B(mbAt, icol, 'FRNY_Schematic_Henson_Atrium_and_Distillation_Tower')
B(mbAu, icol, 'FRNY_Schematic_200_Seat_Auditorium')
B(mbPa, icol, 'FRNY_Schematic_Lab_Benches_and_Partitions')
for mb in (mbCe, light_mesh, mbSt2, mbHex, mbCW, mbUO):
    B(mb, icol)
# linked duplicates (shared meshes)
BASE_RZ = math.atan2(SS, CC)
proto_bench = bench.build(root, icol); proto_bench.name = 'FRNY_Lab_Bench_000'
benches = []
for fi, zf in enumerate((3.65, 7.75, 11.75)):
    for bx, dxs in ((20.8, (-1.4, 1.4)), (28.15, (-1.4, 1.4)), (35.45, (-1.4, 1.4)), (42.75, (-1.4, 1.4)), (48.3, (0.0,))):
        for by in (22.25, 48.3):                      # S labs (y' 16.9-27.6) and N labs (42.0-54.6); F1 N labs are voids
            if (fi == 0 and by > 40) or (bx == 48.3 and by < 30):      # r03: x' 46.4-50.1 S is the NE stair hall
                continue
            for dx in ((1.55,) if (fi == 2 and bx == 20.8 and by > 40) else dxs):   # r03 L3: N lab from x' 20.2
                if benches:
                    o = bpy.data.objects.new('FRNY_Lab_Bench_%03d' % len(benches), proto_bench.data)
                    icol.objects.link(o); o.parent = root
                else:
                    o = proto_bench
                o.location = W3((bx + dx, by, zf)); o.rotation_euler = (0, 0, BASE_RZ)
                benches.append(o)
for bx in (35.9, 38.7, 41.5):                  # r02: G111 / G118 Mader teaching labs at G (estimate; r03: x' 33.4-44.0)
    for by in (20.6, 26.4):
        o = bpy.data.objects.new('FRNY_Lab_Bench_%03d' % len(benches), proto_bench.data)
        icol.objects.link(o); o.parent = root
        o.location = W3((bx, by, 0.15)); o.rotation_euler = (0, 0, BASE_RZ)
        benches.append(o)
proto_ab = benchA.build(root, icol); proto_ab.name = 'FRNY_Atrium_Bench_000'
BENCH_AT = [((14.0, yb, 0.15), 0.0) for yb in (26.5, 29.5, 38.0, 41.0)] + [((xb, 43.15, 0.15), 90.0) for xb in (26.65, 28.85, 31.05)] + \
    [((53.6, yb, 0.15), 90.0) for yb in (31.2, 55.8)]          # r04: benches at S & N foyer entries, clear of lounge clusters
for i, (p, rz) in enumerate(BENCH_AT):
    o = proto_ab if i == 0 else bpy.data.objects.new('FRNY_Atrium_Bench_%03d' % i, proto_ab.data)
    if i:
        icol.objects.link(o); o.parent = root
    o.location = W3(p); o.rotation_euler = (0, 0, BASE_RZ + math.radians(rz))


# ---- r02: room furniture as linked duplicates (estimate: era-typical offices, classrooms and write-up desks)
def dup_set(mb, pname, places):
    pr = mb.build(root, icol)
    for i, (p, rz) in enumerate(places):
        o = pr if i == 0 else bpy.data.objects.new(pname % i, pr.data)
        if i:
            icol.objects.link(o); o.parent = root
        o.name = pname % i
        o.location = W3(p); o.rotation_euler = (0, 0, BASE_RZ + math.radians(rz))
    return pr


desk = MB('FRNY_Desk_Unit', local=True)          # 1.5 x 0.75 m desk (back on local -x), task chair on local +x
desk.box(-0.375, 0.375, -0.75, 0.75, 0.72, 0.75, 'wood')
for sy in (-1, 1):
    desk.box(-0.36, 0.36, sy * 0.735 - 0.015, sy * 0.735 + 0.015, 0.0, 0.72, 'cabinet')
desk.box(-0.36, -0.33, -0.72, 0.72, 0.30, 0.72, 'cabinet')                       # modesty panel
desk.box(-0.33, 0.33, 0.30, 0.72, 0.04, 0.71, 'cabinet')                         # drawer pedestal
desk.box(0.50, 0.95, -0.23, 0.23, 0.44, 0.50, 'seat')                            # chair seat
desk.box(0.93, 0.99, -0.21, 0.21, 0.56, 0.98, 'seat')                            # chair back
desk.box(0.945, 0.975, -0.03, 0.03, 0.47, 0.58, 'steel')
desk.cyl(0.725, 0.0, 0.028, 0.09, 0.44, 'steel', 8)
desk.box(0.47, 0.98, -0.025, 0.025, 0.04, 0.09, 'steel'); desk.box(0.70, 0.75, -0.255, 0.255, 0.04, 0.09, 'steel')
DESKS = []
for z0, _z1 in FLOORS:                 # 1939 wing: a desk per window bay in the outer rooms (offices / write-up)
    DESKS += [((1.95, c, z0), 0.0) for c in SW_C if 6.6 < c < 27.5 or 39.8 < c < 60.0]
    DESKS += [((c, 1.95, z0), 90.0) for c in SE_C if 12.9 < c < 56.0 and not 26.0 < c < 31.0]
OFF_C = [(a + b) / 2 for a, b in zip([17.1] + OFF_X, OFF_X + [50.2])]
NOFF_C = [(a + b) / 2 for a, b in zip(NOFF_X, NOFF_X[1:] + [50.0])]
for fi, (z0, _z1) in enumerate(FLOORS_N[1:], 1):      # 2004 addition offices (F1: auditorium / G014 voids)
    for c in OFF_C:
        if fi == 3 and c < 20.2:                       # r03: no L3 over the strip
            continue
        DESKS.append(((c, 33.95, z0), -90.0))
        if fi > 1 or c < 32.85:
            DESKS.append(((c, 35.15, z0), 90.0))
    for c in NOFF_C:
        if fi > 1 or c > 32.85:
            DESKS.append(((c, 61.0, z0), -90.0))
dup_set(desk, 'FRNY_Desk_%03d', DESKS)
dup_set(chair, 'FRNY_Auditorium_Chair_%03d', CHAIRS)      # r03 G140 chairs (I08)

# r03: office dressing (estimate, era-typical): a bookcase with books plus a 4-drawer filing cabinet against each
# cross wall of the 1939 outer offices (r01 review: the generic rooms read as empty shells)
bcase = MB('FRNY_Bookcase_Unit', local=True)     # 0.9 m wide, 0.34 m deep, 1.95 m tall; back on local y 0, opens to +y
bcase.box(-0.45, -0.43, 0.0, 0.34, 0.0, 1.95, 'wood'); bcase.box(0.43, 0.45, 0.0, 0.34, 0.0, 1.95, 'wood')
bcase.box(-0.43, 0.43, 0.0, 0.02, 0.0, 1.95, 'wood')
for zs in (0.0, 0.08, 0.52, 0.96, 1.40, 1.93):
    bcase.box(-0.43, 0.43, 0.02, 0.34, zs, zs + 0.02, 'wood')
BOOKS = ('art_a', 'art_b', 'poster', 'accent_orange', 'dark_panel', 'art_b')
for si, zs in enumerate((0.10, 0.54, 0.98, 1.42)):
    u = -0.42
    for bi in range(6):
        w = (0.11, 0.17, 0.09, 0.14, 0.12)[(bi + si) % 5]
        h = (0.30, 0.26, 0.33, 0.28, 0.24)[(bi + 2 * si) % 5]
        if u + w > 0.42:
            break
        bcase.box(u, u + w, 0.05, 0.28, zs, zs + h, BOOKS[(bi + si) % 6])
        u += w + 0.03
bcase.box(0.55, 1.0, 0.0, 0.6, 0.0, 1.32, 'cabinet')
for zd in (0.33, 0.66, 0.99):
    bcase.box(0.56, 0.99, 0.6, 0.605, zd - 0.01, zd + 0.01, 'steel')
SHELF = []
SWX = [(SW_P[k], (1, -1)) for k in (1, 3, 5, 11, 13)] + [(28.2, (-1,)), (SW_P[9], (1,))]
SEX = [(SE_P[k], (1, -1)) for k in (4, 8, 10, 12)] + [(26.6, (-1,)), (30.35, (1,))]
for z0, _z1 in FLOORS:
    for p, sides in SWX:
        SHELF += [((3.6, p + 0.075 * s, z0), 0.0 if s > 0 else 180.0) for s in sides]
    for p, sides in SEX:
        SHELF += [((p + 0.075 * s, 3.6, z0), -90.0 if s > 0 else 90.0) for s in sides]
dup_set(bcase, 'FRNY_Bookcase_%03d', SHELF)

tset = MB('FRNY_Classroom_Table_Unit', local=True)   # 1.8 x 0.6 m table on steel end frames, two sled chairs on local +x
tset.box(-0.3, 0.3, -0.9, 0.9, 0.72, 0.75, 'wood')
for sy in (-1, 1):
    tset.box(-0.26, 0.26, sy * 0.84 - 0.02, sy * 0.84 + 0.02, 0.0, 0.04, 'steel')
    tset.box(-0.02, 0.02, sy * 0.84 - 0.02, sy * 0.84 + 0.02, 0.04, 0.68, 'steel')
    tset.box(-0.26, 0.26, sy * 0.84 - 0.02, sy * 0.84 + 0.02, 0.68, 0.72, 'steel')
tset.box(-0.02, 0.02, -0.82, 0.82, 0.60, 0.64, 'steel')                          # stretcher
for cy in (-0.45, 0.45):
    tset.box(0.40, 0.82, cy - 0.21, cy + 0.21, 0.44, 0.48, 'seat')
    tset.box(0.79, 0.83, cy - 0.20, cy + 0.20, 0.52, 0.86, 'seat')
    for sy in (-1, 1):
        yl = cy + sy * 0.18
        tset.box(0.42, 0.82, yl - 0.012, yl + 0.012, 0.0, 0.025, 'steel')
        tset.box(0.42, 0.445, yl - 0.012, yl + 0.012, 0.025, 0.44, 'steel')
        tset.box(0.80, 0.825, yl - 0.012, yl + 0.012, 0.025, 0.52, 'steel')
TABLES = [((x0c + dx, 19.6 + 1.6 * j, 0.15), 90.0) for x0c in (17.1, 25.2) for dx in (1.35, 4.05, 6.75) for j in range(6)]
dup_set(tset, 'FRNY_Classroom_Table_%03d', TABLES)      # G124 / G125: 6 rows x 3 tables facing the S wall
mbFu = MB('FRNY_SP_Classroom_Fittings')          # G124 / G125 front walls (1939 courtyard brick): whiteboards, instructor table
for x0c, x1c in ((17.1, 25.2), (25.2, 33.4)):
    xm = (x0c + x1c) / 2
    mbFu.box(xm - 2.45, xm + 2.45, 16.90, 16.93, 1.00, 2.30, 'frame_alu')
    mbFu.box(xm - 2.40, xm + 2.40, 16.93, 16.935, 1.05, 2.25, 'display_white')
    mbFu.box(xm - 2.40, xm + 2.40, 16.93, 17.00, 1.00, 1.03, 'frame_alu')
    mbFu.box(xm + 1.4, xm + 3.0, 17.7, 18.4, 0.15, 0.89, 'wood')
    mbFu.box(xm + 1.42, xm + 2.98, 17.72, 18.38, 0.89, 0.92, 'dark_panel')
# r04: richly furnished curved crescent pre-function foyer (int_crescent_foyer) — golden-ochre architectural
# pilasters along the arc, oak wainscot rail, lounge seating clusters, cafe round tables + stools, illuminated ChE
# exhibit boards on the inner NE brick wall, and potted ficus trees (layout estimate matching Forney's palette)
mbFoy = MB('FRNY_SP_Crescent_Foyer_Furniture')
P_foy_in = offpoly(ARC, -0.36, closed=False)
for k_p in range(4, len(P_foy_in) - 3, 5):                   # golden-ochre architectural pilasters along curved outer wall
    px, py = P_foy_in[k_p]
    mbFoy.box(px - 0.24, px + 0.04, py - 0.20, py + 0.20, 0.15, 3.20, 'atrium_ochre')
# continuous oak chair-rail / wood dado molding along the curved foyer wall
band_chain(mbFoy, P_foy_in, 0.92, 1.02, -0.06, 0.01, 'wood', closed=False, caps=True)
band_chain(mbFoy, P_foy_in, 0.15, 0.27, -0.04, 0.01, 'atrium_bronze', closed=False, caps=True)
# 3 lounge seating clusters (warm area rug + modern 2-seat sofa + armchair + low oak coffee table)
for lx, ly in ((54.2, 36.5), (54.8, 43.6), (54.0, 50.8)):
    mbFoy.box(lx - 1.35, lx + 1.35, ly - 1.80, ly + 1.80, 0.152, 0.162, 'carpet_taupe')   # area rug
    # sofa facing west toward the NE brick exhibit wall
    mbFoy.box(lx + 0.35, lx + 1.15, ly - 1.05, ly + 1.05, 0.16, 0.46, 'seat')             # sofa seat cushion
    mbFoy.box(lx + 0.95, lx + 1.20, ly - 1.05, ly + 1.05, 0.46, 0.88, 'seat')             # sofa backrest
    for sy_ in (-1.05, 0.90):
        mbFoy.box(lx + 0.35, lx + 1.20, ly + sy_, ly + sy_ + 0.15, 0.46, 0.68, 'seat')    # armrests
    # low oak coffee table with steel legs
    mbFoy.box(lx - 0.55, lx + 0.10, ly - 0.70, ly + 0.70, 0.42, 0.47, 'wood')
    for tx_ in (lx - 0.48, lx + 0.03):
        for ty_ in (ly - 0.62, ly + 0.62):
            mbFoy.box(tx_ - 0.02, tx_ + 0.02, ty_ - 0.02, ty_ + 0.02, 0.16, 0.42, 'steel')
    # lounge armchair facing south
    mbFoy.box(lx - 0.60, lx + 0.15, ly + 0.95, ly + 1.65, 0.16, 0.46, 'accent_orange')
    mbFoy.box(lx - 0.60, lx + 0.15, ly + 1.48, ly + 1.70, 0.46, 0.86, 'accent_orange')
# 4 circular cafe / study high-top tables with paired stools along the arc
for cx_t, cy_t in ((52.3, 39.8), (52.4, 47.2), (55.5, 39.8), (55.4, 47.2)):
    mbFoy.cyl(cx_t, cy_t, 0.46, 0.74, 0.78, 'wood', 18)
    mbFoy.cyl(cx_t, cy_t, 0.04, 0.19, 0.74, 'steel', 10)
    mbFoy.cyl(cx_t, cy_t, 0.26, 0.15, 0.19, 'atrium_bronze', 14)
    for dy_s in (-0.68, 0.68):
        mbFoy.cyl(cx_t, cy_t + dy_s, 0.19, 0.46, 0.51, 'chair_dk', 12)
        mbFoy.cyl(cx_t, cy_t + dy_s, 0.025, 0.15, 0.46, 'steel', 8)
# illuminated Purdue ChE alumni & research exhibit boards mounted on the inner NE brick wall (x'=50.52)
for yb_e, m_e in ((36.5, 'poster'), (40.5, 'art_a'), (44.5, 'poster'), (48.5, 'art_b')):
    mbFoy.box(50.52, 50.57, yb_e - 1.15, yb_e + 1.15, 1.05, 2.35, 'atrium_bronze')        # frame
    mbFoy.box(50.57, 50.59, yb_e - 1.07, yb_e + 1.07, 1.13, 2.27, 'display_white')        # matted board
    mbFoy.box(50.59, 50.60, yb_e - 0.92, yb_e + 0.92, 1.32, 2.12, m_e)                    # poster graphic
    mbFoy.box(50.59, 50.60, yb_e - 0.92, yb_e + 0.92, 1.18, 1.25, 'gold')                 # Purdue gold accent rule
    mbFoy.box(50.60, 50.85, yb_e - 0.85, yb_e + 0.85, 2.48, 2.52, 'atrium_pendant')  # exhibit wash bar
add_potted_tree(mbTrees, 55.6, 33.4)
add_potted_tree(mbTrees, 55.2, 54.0)
B(mbFu, icol)
B(mbFoy, icol)
B(mbTrees, icol)

# ---- first-pass labels become interior wall signs (kept objects)
SIGNS = {
    'FRNY_Atrium_Interior_Label': ('ROBERT T. HENSON ATRIUM', (14.7, 16.97, 2.6), 0.22, 180),
    'FRNY_Auditorium_Interior_Label': ('G140  DOW CHEMICAL COMPANY FOUNDATION\nMULTIMEDIA AUDITORIUM', (36.9, 52.505, 2.95), 0.16, 180),
    'FRNY_Laboratory_Interior_Label': ('G014\nALAN H. FOX UNIT OPERATIONS LABORATORY', (24.0, 43.70, 2.80), 0.075, 0),
}
for nm, (txt, p, size, rot) in SIGNS.items():
    o = bpy.data.objects.get(nm)
    if o is None or o.type != 'FONT':
        continue
    o.data.body = txt; o.data.size = size; o.data.align_x = 'CENTER'
    o.data.extrude = 0.004
    o.data.materials.clear(); o.data.materials.append(MATS['sign_ink'])
    o.parent = root; o.matrix_parent_inverse.identity()
    o.location = W3(p)
    base = math.atan2(SS, CC)
    o.rotation_euler = (math.radians(90), 0, base + math.radians(rot))
    if o.name not in icol.objects:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        icol.objects.link(o)

# ---- I03 lobby display headline (wording as read from the I03 snapshot; see reference_index.json)
def add_text(name, body, p, size, rot, mat='sign_ink', ext=0.003):
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body = body; cu.size = size; cu.align_x = 'CENTER'; cu.extrude = ext
    cu.materials.append(MATS[mat])
    o = bpy.data.objects.new(name, cu)
    icol.objects.link(o); o.parent = root
    o.location = W3(p); o.rotation_euler = (math.radians(90), 0, math.atan2(SS, CC) + math.radians(rot))
    return o


t1 = add_text('FRNY_Lobby_Display_Title', 'CHEMICAL ENGINEERING RESEARCH', (28.85, 43.58, 2.50), 0.40, 0, 'title_silver', 0.026)
t2 = add_text('FRNY_Lobby_Display_Title_Shadow', 'CHEMICAL ENGINEERING RESEARCH', (28.872, 43.622, 2.480), 0.40, 0, 'sign_ink', 0.012)
for o in (t1, t2):      # r05 I03: bold full-width condensed italic headline (~4.2 m wide) with strong charcoal drop-shadow
    o.data.shear = 0.18; o.data.space_character = 1.08; o.scale = (0.74, 1.0, 1.0)
t3 = add_text('FRNY_Lobby_Display_Subtitle', 'PUSHING THE BOUNDARIES OF KNOWLEDGE', (28.85, 43.59, 2.31), 0.155, 0, 'sign_ink', 0.008)
t3.data.space_character = 1.18      # r05 I03: bold crisp full-width subtitle

# ------------------------------------------------------------------ hygiene, scene, save
for o in list(col.all_objects):
    if o is not root and o.parent is None:
        o.parent = root
for o in col.all_objects:
    if o.type == 'MESH' and len(o.data.materials) == 0:
        o.data.materials.append(MATS['plaster'])
for img in list(bpy.data.images):
    bpy.data.images.remove(img)
for lib in list(bpy.data.libraries):
    bpy.data.libraries.remove(lib)
for blk in (bpy.data.meshes, bpy.data.materials, bpy.data.curves, bpy.data.node_groups, bpy.data.textures):
    for d in list(blk):
        if d.users == 0:
            blk.remove(d)
for sc in bpy.data.scenes:
    sc.render.filepath = ''
    sc.render.engine = 'CYCLES'
    try:
        sc.cycles.device = 'CPU'
    except Exception:
        pass
print('FRNY build: objects', len(col.all_objects), 'meshes', len([o for o in col.all_objects if o.type == 'MESH']))
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('saved', OUT)

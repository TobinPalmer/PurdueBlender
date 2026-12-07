# American Railway Building (american_railway_building): second-pass exterior builder.
# Rossen second pass, exterior-only mode (brief 1.6). Deterministic; run headless through
#   python audit/second_pass_rossen_next30/tools/run_blender.py --building american_railway_building -- --python <this file>
# Starts from the first-pass asset (cache copy, SHA checked), keeps the 291 first-pass interior objects,
# removes the first-pass exterior and the linked foliage library, and builds a new exterior shell on the
# GIS FID 107 rectangle from the measured opening schedule and heights (see the dossier addendum and
# audit/american_railway_building/second_pass/discrepancy_checklist.md).
import bpy, bmesh, math, json, hashlib, os, shutil, random
from mathutils import Vector, Matrix

REV = "r02"
WC = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30"
CACHE = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\american_railway_building"
BASE = os.path.join(CACHE, "assets", "r00_baseline_27999a009409.blend")
BASE_SHA = "27999a009409f21f6c7eead9f7749e2707831154df4a72f069fd29d47c50aa9a"
# ARB_OUT / ARB_SUMMARY: dev builds into the cache (never set for a revision build), so the committed asset is
# untouched while a review of it is running.
OUT = os.environ.get("ARB_OUT") or os.path.join(WC, "modular", "buildings", "american_railway_building.blend")
SUMMARY = os.environ.get("ARB_SUMMARY") or os.path.join(WC, "audit", "american_railway_building", "second_pass", REV, "build_summary.json")
COLL = "Asset_american_railway_building"
SCENE = "Building_american_railway_building"
RNG = random.Random(1926)


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


assert sha256(BASE) == BASE_SHA, "base asset SHA mismatch"
bpy.ops.wm.open_mainfile(filepath=BASE)
scene = bpy.data.scenes[SCENE]
coll = bpy.data.collections[COLL]
LOG = {"revision": REV, "base_asset_sha256": BASE_SHA, "notes": []}
if bpy.context.scene is not scene:
    try:
        bpy.context.window.scene = scene
    except Exception as ex:
        LOG["notes"].append("could not switch context scene: %r" % ex)
LOG["context_scene"] = bpy.context.scene.name
LOG["scenes"] = [s.name for s in bpy.data.scenes]

# ---------------------------------------------------------------- keep interior, drop old exterior
KEEP = ("RAIL_DeskChair", "RAIL_Worktable", "RAIL_TablePedestal", "RAIL_Monitor", "RAIL_Interior_",
        "RAIL_TaskLamp", "RAIL_Teaming_", "RAIL_GlassPartition", "RAIL_Lounge_", "RAIL_FocusBooth", "RAIL_Cafe_")
objs = list(coll.all_objects)
keep = [o for o in objs if o.name.startswith(KEEP)]
drop = [o for o in objs if not o.name.startswith(KEEP)]
assert len(objs) == 693, len(objs)
assert len(keep) == 291, len(keep)
LOG["removed_first_pass_exterior_objects"] = len(drop)
LOG["kept_first_pass_interior_objects"] = len(keep)
kept_mw = {o.name: o.matrix_world.copy() for o in keep}
for o in drop:
    bpy.data.objects.remove(o, do_unlink=True)
for o in keep:   # flatten: keep every interior object exactly where it was in world space
    o.parent = None
    o.matrix_world = kept_mw[o.name]
bpy.context.view_layer.update()
libs = [lib.filepath for lib in bpy.data.libraries]
for lib in list(bpy.data.libraries):
    bpy.data.libraries.remove(lib)
LOG["removed_libraries"] = libs

# ---------------------------------------------------------------- building frame (GIS FID 107)
A = Vector((3.024857, 7.573456)); B = Vector((8.275253, 1.16824))
C = Vector((-3.981125, -8.889172)); D = Vector((-9.231537, -2.484035))
L = (B - C).length; W = (A - B).length; T = 0.40
ROT = math.atan2((B - C).y, (B - C).x)
ORG = (A + B + C + D) / 4.0
M = Matrix.Translation((ORG.x, ORG.y, 0.0)) @ Matrix.Rotation(ROT, 4, 'Z')
MI = M.inverted()
LOG["frame"] = {"L": L, "W": W, "T": T, "rot_deg": math.degrees(ROT), "origin": [ORG.x, ORG.y]}

FACES = {
    "SE": ((-L / 2, -W / 2), (1, 0), (0, -1)),
    "NW": ((L / 2, W / 2), (-1, 0), (0, 1)),
    "SW": ((-L / 2, W / 2), (0, -1), (-1, 0)),
    "NE": ((L / 2, -W / 2), (0, 1), (1, 0)),
}


def F(face, u, z, d):
    p0, t, n = FACES[face]
    return Vector((p0[0] + u * t[0] + d * n[0], p0[1] + u * t[1] + d * n[1], z))


# ---------------------------------------------------------------- materials
def _in(node, names, val):
    for nm in names:
        if nm in node.inputs:
            node.inputs[nm].default_value = val
            return


def material(name, color, rough=0.8, metal=0.0, trans=0.0, ior=1.45, kind=None, var=0.0, vscale=3.0, rot90=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes.get("Principled BSDF")
    _in(bs, ["Base Color"], (*color, 1.0))
    _in(bs, ["Roughness"], rough)
    _in(bs, ["Metallic"], metal)
    _in(bs, ["IOR"], ior)
    if trans:
        _in(bs, ["Transmission Weight", "Transmission"], trans)
    m.diffuse_color = (*color, 1.0)
    tc = None
    col_socket = None
    if kind == "brick":
        tc = nt.nodes.new("ShaderNodeTexCoord")
        br = nt.nodes.new("ShaderNodeTexBrick")
        br.offset = 0.5
        br.offset_frequency = 2
        # r02: the Color output carries a per-unit random value t (Color1 black, Color2 white); a ramp maps t to
        # four unit classes seen in S03 close range (dark purple-brown ~20 %, dark red ~17 %, red ~40 %, light
        # red-orange ~21 %), keeping the r01 mean albedo (0.2425, 0.0725, 0.04) calibrated on S03.
        _in(br, ["Color1"], (0.0, 0.0, 0.0, 1))
        _in(br, ["Color2"], (1.0, 1.0, 1.0, 1))
        _in(br, ["Mortar"], (0.5, 0.5, 0.5, 1))
        _in(br, ["Scale"], 1.0)
        _in(br, ["Mortar Size"], 0.0042)   # r02: thinner joints (S05/S03 close range: thin light-grey mortar; reviewer r01)
        _in(br, ["Mortar Smooth"], 0.1)
        _in(br, ["Bias"], 0.0)
        _in(br, ["Brick Width"], 0.2032)
        _in(br, ["Row Height"], 0.0715)
        if rot90:   # r02 frieze band: vertical running bond (S05 corner B / S03: staggered columns of units on end)
            mp = nt.nodes.new("ShaderNodeMapping")
            _in(mp, ["Rotation"], (0.0, 0.0, math.pi / 2))
            nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
            nt.links.new(mp.outputs["Vector"], br.inputs["Vector"])
        else:
            nt.links.new(tc.outputs["UV"], br.inputs["Vector"])
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        # r02d: the two dark classes lifted (r02c S05 match read as purple-black checkering; S03 ratios 1.1-1.4)
        # r02e: chroma eased (r02d S03 lin-ratios photo/render R 1.05-1.17, G 1.16-1.23, B 1.21-1.30): R x1.03, G x1.10, B x1.14
        stops = [(0.0, (0.134, 0.0473, 0.0365)), (0.20, (0.1545, 0.055, 0.041)), (0.21, (0.1854, 0.0627, 0.0399)),
                 (0.38, (0.206, 0.0704, 0.0433)), (0.39, (0.2678, 0.0858, 0.0502)), (0.78, (0.3193, 0.1023, 0.0581)),
                 (0.79, (0.3502, 0.1188, 0.0661)), (1.0, (0.3914, 0.132, 0.0741))]
        els = ramp.color_ramp.elements
        while len(els) < len(stops):
            els.new(0.5)
        for el, (pos, c) in zip(els, stops):
            el.position = pos
            el.color = (*c, 1.0)
        nt.links.new(br.outputs["Color"], ramp.inputs["Fac"])
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        sock = lambda socks, nm: [s for s in socks if s.name == nm and s.type == "RGBA"][0]
        sock(mx.inputs, "B").default_value = (0.40, 0.39, 0.37, 1)   # r02: mid-grey mortar (S03/S05; reviewer r01)
        nt.links.new(br.outputs["Fac"], mx.inputs[0])
        nt.links.new(ramp.outputs["Color"], sock(mx.inputs, "A"))
        col_socket = sock(mx.outputs, "Result")
        bump = nt.nodes.new("ShaderNodeBump")
        bump.invert = True   # r02: joints recessed (Fac = 1 in the mortar)
        _in(bump, ["Strength"], 0.35)
        _in(bump, ["Distance"], 0.004)
        nt.links.new(br.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bs.inputs["Normal"])
    if var > 0:
        if tc is None:
            tc = nt.nodes.new("ShaderNodeTexCoord")
        nz = nt.nodes.new("ShaderNodeTexNoise")
        _in(nz, ["Scale"], vscale)
        _in(nz, ["Detail"], 4.0)
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        mr = nt.nodes.new("ShaderNodeMapRange")
        _in(mr, ["From Min"], 0.3)
        _in(mr, ["From Max"], 0.7)
        _in(mr, ["To Min"], 1.0 - var)
        _in(mr, ["To Max"], 1.0 + var)
        nt.links.new(nz.outputs["Fac"], mr.inputs["Value"])
        vm = nt.nodes.new("ShaderNodeVectorMath")
        vm.operation = "SCALE"
        if col_socket is not None:
            nt.links.new(col_socket, vm.inputs[0])
        else:
            vm.inputs[0].default_value = color
        nt.links.new(mr.outputs["Result"], vm.inputs["Scale"])
        nt.links.new(vm.outputs["Vector"], bs.inputs["Base Color"])
    elif col_socket is not None:
        nt.links.new(col_socket, bs.inputs["Base Color"])
    return m


MAT = {
    "brick": material("RAIL2 | Brick running bond", (0.2425, 0.0725, 0.04), 0.88, kind="brick", var=0.10, vscale=2.0),
    "brick_v": material("RAIL2 | Brick frieze band vertical bond", (0.2425, 0.0725, 0.04), 0.88, kind="brick", var=0.10, vscale=2.0, rot90=True),
    "shadow": material("RAIL2 | Frieze joint shadow", (0.035, 0.03, 0.025), 0.95),
    "base_dark": material("RAIL2 | Grade line dark", (0.10, 0.095, 0.085), 0.95),
    # r02d: modelled units (soldier/rowlock courses) use the four unit classes of the wall's brick ramp
    "brickA": material("RAIL2 | Brick unit A", (0.3605, 0.121, 0.0684), 0.85, var=0.08, vscale=40),   # r02e: same chroma easing as the ramp
    "brickB": material("RAIL2 | Brick unit B", (0.2936, 0.0941, 0.0542), 0.85, var=0.08, vscale=40),
    "brickC": material("RAIL2 | Brick unit C", (0.1957, 0.0666, 0.0416), 0.85, var=0.08, vscale=40),
    "brickD": material("RAIL2 | Brick unit D", (0.1442, 0.0512, 0.0388), 0.85, var=0.08, vscale=40),
    "mortar": material("RAIL2 | Mortar", (0.40, 0.39, 0.37), 0.95),
    "curtain": material("RAIL2 | Curtain sheer white", (0.78, 0.77, 0.74), 0.9),
    "stone": material("RAIL2 | Limestone", (0.70, 0.64, 0.53), 0.75, var=0.06, vscale=6),
    "stone_dark": material("RAIL2 | Limestone incised letter shadow", (0.42, 0.38, 0.31), 0.9),
    "concrete": material("RAIL2 | Concrete", (0.56, 0.54, 0.50), 0.92, var=0.06, vscale=4),
    "frame": material("RAIL2 | Frame dark bronze", (0.035, 0.032, 0.03), 0.42, metal=0.55),
    "glass_film": material("RAIL2 | Glass film pale green", (0.64, 0.81, 0.80), 0.12, trans=0.40),
    "glass_clear": material("RAIL2 | Glass clear dark", (0.22, 0.25, 0.26), 0.02, trans=0.95),
    "glass_view": material("RAIL2 | Glass clear", (0.82, 0.86, 0.86), 0.02, trans=1.0),   # untinted vision glass (S03: curtain/interior visible)
    "glass_frost": material("RAIL2 | Glass frosted mint", (0.66, 0.84, 0.78), 0.35, trans=0.45),
    "plaster": material("RAIL2 | Plaster", (0.80, 0.78, 0.74), 0.92),
    "membrane": material("RAIL2 | Roof membrane", (0.62, 0.62, 0.60), 0.85, var=0.04, vscale=1.5),
    "metal": material("RAIL2 | Metal light grey", (0.55, 0.56, 0.57), 0.40, metal=0.7),
    "grille": material("RAIL2 | Metal dark grille", (0.06, 0.06, 0.06), 0.6, metal=0.5),
    "fence": material("RAIL2 | Fence bronze khaki slats", (0.20, 0.15, 0.09), 0.5, metal=0.3),   # r02: S05 light bronze/khaki
    "fence_dark": material("RAIL2 | Fence dark bronze pickets", (0.03, 0.03, 0.028), 0.5, metal=0.3),   # r02: NE/NW yard return (S10, S03, S15)
    "mat": material("RAIL2 | Door mat", (0.04, 0.04, 0.04), 0.95),
    "sign": material("RAIL2 | Sign white", (0.85, 0.85, 0.84), 0.5),
}
GLASS_MATS = {MAT["glass_film"].name, MAT["glass_clear"].name, MAT["glass_view"].name, MAT["glass_frost"].name}


# ---------------------------------------------------------------- mesh helpers
NEW = []


class MB:
    def __init__(self, mats):
        self.bm = bmesh.new()
        self.mats = list(mats)

    def mi(self, key):
        m = MAT[key]
        if m not in self.mats:
            self.mats.append(m)
        return self.mats.index(m)

    def face(self, vs, key):
        f = self.bm.faces.new(vs)
        f.material_index = self.mi(key)
        return f

    def prism(self, front, back, key):
        fv = [self.bm.verts.new(p) for p in front]
        bv = [self.bm.verts.new(p) for p in back]
        n = len(fv)
        self.face(fv, key)
        self.face(bv[::-1], key)
        for i in range(n):
            j = (i + 1) % n
            self.face([fv[i], bv[i], bv[j], fv[j]], key)

    def ring(self, of, inf, ob, ib, key):
        of = [self.bm.verts.new(p) for p in of]
        inf = [self.bm.verts.new(p) for p in inf]
        ob = [self.bm.verts.new(p) for p in ob]
        ib = [self.bm.verts.new(p) for p in ib]
        n = len(of)
        for i in range(n):
            j = (i + 1) % n
            self.face([of[i], of[j], inf[j], inf[i]], key)
            self.face([ob[i], ib[i], ib[j], ob[j]], key)
            self.face([of[i], ob[i], ob[j], of[j]], key)
            self.face([inf[i], inf[j], ib[j], ib[i]], key)

    # face-coordinate helpers
    def fprism(self, face, pts, d0, d1, key):
        self.prism([F(face, u, z, d1) for u, z in pts], [F(face, u, z, d0) for u, z in pts], key)

    def fbox(self, face, u0, u1, z0, z1, d0, d1, key):
        self.fprism(face, [(u0, z0), (u1, z0), (u1, z1), (u0, z1)], d0, d1, key)

    def fring(self, face, outer, inner, d0, d1, key):
        self.ring([F(face, u, z, d1) for u, z in outer], [F(face, u, z, d1) for u, z in inner],
                  [F(face, u, z, d0) for u, z in outer], [F(face, u, z, d0) for u, z in inner], key)

    # plan helpers (building frame)
    def pprism(self, pts, z0, z1, key):
        self.prism([Vector((x, y, z1)) for x, y in pts], [Vector((x, y, z0)) for x, y in pts], key)

    def pbox(self, x0, x1, y0, y1, z0, z1, key):
        self.pprism([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1, key)

    def rect_ring(self, off_out, off_in, z0, z1, key):
        def rc(o, z):
            a, b = L / 2 + o, W / 2 + o
            return [Vector((-a, -b, z)), Vector((a, -b, z)), Vector((a, b, z)), Vector((-a, b, z))]
        self.ring(rc(off_out, z1), rc(off_in, z1), rc(off_out, z0), rc(off_in, z0), key)

    def cone(self, cx, cy, z0, r0, z1, r1, key, nseg=20):
        bot = [Vector((cx + r0 * math.cos(2 * math.pi * k / nseg), cy + r0 * math.sin(2 * math.pi * k / nseg), z0)) for k in range(nseg)]
        top = [Vector((cx + r1 * math.cos(2 * math.pi * k / nseg), cy + r1 * math.sin(2 * math.pi * k / nseg), z1)) for k in range(nseg)]
        self.prism(top, bot, key)

    def finish(self, name, uv=False, shadow=True):
        bm = self.bm
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        bm.normal_update()
        if uv:
            box_uv(bm)
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        for m in self.mats:
            me.materials.append(m)
        ob = bpy.data.objects.new(name, me)
        coll.objects.link(ob)
        ob.matrix_world = M
        if not shadow:
            ob.visible_shadow = False
        NEW.append(ob)
        return ob


def box_uv(bm, sc=1.0):
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for lp in f.loops:
            c = lp.vert.co
            if az >= ax and az >= ay:
                lp[uv].uv = (c.x * sc, c.y * sc)
            elif ax >= ay:
                lp[uv].uv = (c.y * sc, c.z * sc)
            else:
                lp[uv].uv = (c.x * sc, c.z * sc)


def outline(uc, w, zb, zs=None, zt=None, inset=0.0, nseg=24):
    """Opening outline in (u, z), counter-clockwise; arched if zs is given (semicircle springing at zs)."""
    u0, u1 = uc - w / 2 + inset, uc + w / 2 - inset
    pts = [(u0, zb + inset), (u1, zb + inset)]
    if zs is not None:
        R = w / 2 - inset
        for k in range(nseg + 1):
            a = math.pi * k / nseg
            pts.append((uc + R * math.cos(a), zs + R * math.sin(a)))
    else:
        pts += [(u1, zt - inset), (u0, zt - inset)]
    return pts


# ---------------------------------------------------------------- opening schedule (measured; see dossier)
LONG_U = [2.05, 4.17, 6.85, 9.01, 11.68, 13.81]
UP_SILL = 3.48
OPEN = []
for fc in ("SE", "NW"):
    for u in LONG_U:
        OPEN.append(dict(face=fc, kind="arch", uc=u, w=1.17, zb=UP_SILL, zs=5.475, transom=5.37, bar=4.12, key_top=6.675))
for u in (2.05, 4.17, 11.68, 13.81):
    OPEN.append(dict(face="SE", kind="ground", uc=u, w=1.17, zb=1.39, zt=2.35))
for u in LONG_U:
    OPEN.append(dict(face="NW", kind="ground", uc=u, w=1.17, zb=1.39, zt=2.35))
OPEN.append(dict(face="SE", kind="store", uc=7.84, w=2.44, zb=0.0, zt=2.35))   # r02 S05 u-ruler: storefront frame u 6.62-9.06
for fc, aw in (("SW", 1.52), ("NE", 1.50)):
    for u in (1.91, 6.37):
        OPEN.append(dict(face=fc, kind="rect", uc=u, w=0.87, zb=UP_SILL, zt=5.40, bar=4.15))
    OPEN.append(dict(face=fc, kind="arch", uc=W / 2, w=aw, zb=UP_SILL, zs=5.43, transom=5.37, bar=4.12, key_top=6.675))
for u in (1.91, 6.37):
    OPEN.append(dict(face="SW", kind="ground", uc=u, w=0.87, zb=1.39, zt=2.35))
OPEN.append(dict(face="SW", kind="door1", uc=W / 2, w=0.98, zb=0.08, zt=2.36))   # S03 fit: w 0.97, head 2.31-2.36, sill ~0
for u in (1.91, 4.14):
    OPEN.append(dict(face="NE", kind="ground", uc=u, w=0.90, zb=1.39, zt=2.35))
LOG["openings"] = OPEN

# ---------------------------------------------------------------- shell with openings (one exact boolean)
Z_ROOF, Z_TOP = 9.25, 9.54
sh = MB([MAT["brick"], MAT["plaster"], MAT["membrane"]])
levels = [0.0, Z_ROOF, Z_TOP]


def rect_pts(o, z):
    a, b = L / 2 + o, W / 2 + o
    return [Vector((-a, -b, z)), Vector((a, -b, z)), Vector((a, b, z)), Vector((-a, b, z))]


Ov = [[sh.bm.verts.new(p) for p in rect_pts(0.0, z)] for z in levels]
Iv = [[sh.bm.verts.new(p) for p in rect_pts(-T, z)] for z in levels]
for k in range(len(levels) - 1):
    for i in range(4):
        j = (i + 1) % 4
        sh.face([Ov[k][i], Ov[k][j], Ov[k + 1][j], Ov[k + 1][i]], "brick")
        sh.face([Iv[k][i], Iv[k + 1][i], Iv[k + 1][j], Iv[k][j]], "brick")
for i in range(4):
    j = (i + 1) % 4
    sh.face([Ov[0][i], Iv[0][i], Iv[0][j], Ov[0][j]], "brick")
    sh.face([Ov[-1][i], Ov[-1][j], Iv[-1][j], Iv[-1][i]], "brick")
shell = sh.finish("RAILX_Shell_Brick")

cut = MB([MAT["brick"]])
for op in OPEN:
    zb_cut = op["zb"] - (0.10 if op["kind"] == "store" else (0.0 if op["kind"] == "door1" else 0.01))
    if op["kind"] == "arch":
        pts = outline(op["uc"], op["w"], zb_cut, zs=op["zs"])
    else:
        pts = outline(op["uc"], op["w"], zb_cut, zt=op["zt"])
    cut.fprism(op["face"], pts, -T - 0.10, 0.10, "brick")
cutter = cut.finish("RAILX_tmp_cutter")
NEW.remove(cutter)
mod = shell.modifiers.new("openings", "BOOLEAN")
mod.operation = "DIFFERENCE"
mod.solver = "EXACT"
mod.object = cutter
dg = bpy.context.evaluated_depsgraph_get()
me_new = bpy.data.meshes.new_from_object(shell.evaluated_get(dg))
shell.modifiers.clear()
old = shell.data
shell.data = me_new
bpy.data.meshes.remove(old)
cme = cutter.data
bpy.data.objects.remove(cutter, do_unlink=True)
bpy.data.meshes.remove(cme)
me_new.materials.clear()
for m in (MAT["brick"], MAT["plaster"], MAT["membrane"]):
    me_new.materials.append(m)
bm = bmesh.new()
bm.from_mesh(me_new)
bm.normal_update()
xi, yi = L / 2 - T, W / 2 - T
n_inner = 0
for f in bm.faces:
    c = f.calc_center_median()
    n = f.normal
    inner = ((abs(abs(c.x) - xi) < 0.004 and abs(n.x) > 0.9 and n.x * c.x < 0 and abs(c.y) <= yi + 0.004) or
             (abs(abs(c.y) - yi) < 0.004 and abs(n.y) > 0.9 and n.y * c.y < 0 and abs(c.x) <= xi + 0.004))
    if inner:
        f.material_index = 1 if c.z < Z_ROOF else 2
        n_inner += 1
    else:
        f.material_index = 0
box_uv(bm)
bm.to_mesh(me_new)
bm.free()
LOG["shell"] = {"faces": len(me_new.polygons), "inner_faces": n_inner, "openings_cut": len(OPEN)}

# ---------------------------------------------------------------- windows, doors, sills, lintels, arches
FW = 0.06          # frame face width
DF0, DF1 = -0.12, -0.04   # window frame depth range (d < 0 is inside the wall face); S03 zoom: frames sit ~4 cm behind the brick face
DG0, DG1 = -0.082, -0.078  # window glass
DDF0, DDF1 = -0.19, -0.11  # door frame depth range
DDG = (-0.152, -0.148)     # door glass
frames = MB([MAT["frame"]])
glass = MB([MAT["glass_film"]])
stone = MB([MAT["stone"]])
soldier = MB([MAT["mortar"]])
rowlock = MB([MAT["mortar"]])


def brick_key():
    return RNG.choice(("brickA", "brickB", "brickB", "brickC", "brickD"))


def soldier_course(face, u0, u1, z0, h=0.22, mb=None):
    mb = mb or soldier
    mb.fbox(face, u0, u1, z0, z0 + h, -0.01, 0.0045, "mortar")   # r02d: near-flush joints (S05 lintels read light-jointed)
    n = max(1, round((u1 - u0) / 0.0715))
    bw = (u1 - u0) / n
    for k in range(n):
        a = u0 + k * bw + 0.0045
        mb.fbox(face, a, a + bw - 0.009, z0 + 0.0045, z0 + h - 0.0045, -0.01, 0.006, brick_key())


def rowlock_ring(face, uc, zs, r0, r1, skip_half_angle):
    nseg = 24
    pts_o = [(uc + r1 * math.cos(math.pi * k / nseg), zs + r1 * math.sin(math.pi * k / nseg)) for k in range(nseg + 1)]
    pts_i = [(uc + r0 * math.cos(math.pi * k / nseg), zs + r0 * math.sin(math.pi * k / nseg)) for k in range(nseg + 1)]
    rowlock.fprism(face, pts_o + pts_i[::-1], -0.01, 0.002, "mortar")
    n = max(8, round(math.pi * (r0 + r1) / 2 / 0.076))
    da = math.pi / n
    gap = 0.0045 / ((r0 + r1) / 2)
    for k in range(n):
        a0, a1 = k * da + gap, (k + 1) * da - gap
        mid = (a0 + a1) / 2
        if abs(mid - math.pi / 2) < skip_half_angle:
            continue
        q = [(uc + r0 * math.cos(a0), zs + r0 * math.sin(a0)), (uc + r1 * math.cos(a0), zs + r1 * math.sin(a0)),
             (uc + r1 * math.cos(a1), zs + r1 * math.sin(a1)), (uc + r0 * math.cos(a1), zs + r0 * math.sin(a1))]
        rowlock.fprism(face, q, -0.01, 0.006, brick_key())


def window_sill(face, uc, w, ztop, h=0.18):
    stone.fbox(face, uc - w / 2 - 0.08, uc + w / 2 + 0.08, ztop - h, ztop, -0.26, 0.05, "stone")


def hbar(face, uc, w, z, hh=0.03):
    frames.fbox(face, uc - w / 2 + FW, uc + w / 2 - FW, z - hh, z + hh, DF0 + 0.02, DF1 - 0.01, "frame")


def pane(face, pts, key, d=None):
    g0, g1 = d if d else (DG0, DG1)
    glass.fprism(face, pts, g0, g1, key)


for op in OPEN:
    fc, uc, w, zb, kind = op["face"], op["uc"], op["w"], op["zb"], op["kind"]
    u0, u1 = uc - w / 2, uc + w / 2
    if kind == "arch":
        zs, zt_ = op["zs"], op["transom"]
        frames.fring(fc, outline(uc, w, zb, zs=zs), outline(uc, w, zb, zs=zs, inset=FW), DF0, DF1, "frame")
        hbar(fc, uc, w, zt_)
        hbar(fc, uc, w, op["bar"])
        lowg = "glass_view" if fc == "SW" else "glass_film"   # S03 (2026): SW centre arch is clear glass (curtain inside)
        pane(fc, [(u0 + FW, zb + FW), (u1 - FW, zb + FW), (u1 - FW, op["bar"] - 0.03), (u0 + FW, op["bar"] - 0.03)], lowg)
        pane(fc, [(u0 + FW, op["bar"] + 0.03), (u1 - FW, op["bar"] + 0.03), (u1 - FW, zt_ - 0.03), (u0 + FW, zt_ - 0.03)], lowg)
        R = w / 2 - FW
        fan = [(u0 + FW, zt_ + 0.03), (u1 - FW, zt_ + 0.03)]
        fan += [(uc + R * math.cos(math.pi * k / 24), zs + R * math.sin(math.pi * k / 24)) for k in range(25)]
        pane(fc, fan, "glass_clear")
        window_sill(fc, uc, w, zb)
        r0, r1 = w / 2, w / 2 + 0.22
        rowlock_ring(fc, uc, zs, r0, r1, skip_half_angle=0.115 / r1)
        for sgn in (-1, 1):   # limestone impost blocks at the spring line (S03 fit z 5.42-5.56; spoint_02; 1926 photo)
            ua, ub = uc + sgn * r0, uc + sgn * (r1 + 0.02)
            stone.fbox(fc, min(ua, ub), max(ua, ub), zs - 0.01, zs + 0.13, -0.01, 0.03, "stone")
        crown = zs + r0
        kb = 0.11   # r02: narrow rectangular keystone (p.104 ~0.22 m) from the crown up to the frieze band bottom (S05 6.673)
        zbk = zs + math.sqrt(r0 * r0 - kb * kb)
        stone.fprism(fc, [(uc - kb, zbk), (uc, crown), (uc + kb, zbk), (uc + kb, op["key_top"]), (uc - kb, op["key_top"])], -0.01, 0.035, "stone")
    elif kind in ("rect", "ground"):
        zt = op["zt"]
        frames.fring(fc, outline(uc, w, zb, zt=zt), outline(uc, w, zb, zt=zt, inset=FW), DF0, DF1, "frame")
        if kind == "rect":
            hbar(fc, uc, w, op["bar"])
            pane(fc, [(u0 + FW, zb + FW), (u1 - FW, zb + FW), (u1 - FW, op["bar"] - 0.03), (u0 + FW, op["bar"] - 0.03)], "glass_film")
            pane(fc, [(u0 + FW, op["bar"] + 0.03), (u1 - FW, op["bar"] + 0.03), (u1 - FW, zt - FW), (u0 + FW, zt - FW)], "glass_film")
        else:
            pane(fc, outline(uc, w, zb, zt=zt, inset=FW), "glass_frost")
        window_sill(fc, uc, w, zb)
        soldier_course(fc, u0 - 0.10, u1 + 0.10, zt)
    elif kind == "store":   # r02 SE storefront (S05 u-ruler): sidelight | single door, pull on its left stile | sidelight
        zt = op["zt"]
        fw = 0.05
        frames.fring(fc, outline(uc, w, zb, zt=zt), outline(uc, w, zb, zt=zt, inset=fw), DDF0, DDF1, "frame")
        frames.fbox(fc, u0 + fw, u1 - fw, 0.0, 0.02, -T - 0.02, 0.02, "frame")  # threshold plate
        m0, m1 = 7.44, 8.35   # mullion centres either side of the door leaf (S05: dark mullion band u 8.23-8.39)
        for mc in (m0, m1):
            frames.fbox(fc, mc - 0.03, mc + 0.03, 0.0, zt - fw, DDF0, DDF1, "frame")
        for a, b in ((u0 + fw, m0 - 0.03), (m1 + 0.03, u1 - fw)):   # fixed sidelights with a bottom rail
            frames.fbox(fc, a, b, 0.0, 0.15, DDF0 + 0.01, DDF1 - 0.01, "frame")
            pane(fc, [(a, 0.15), (b, 0.15), (b, zt - fw), (a, zt - fw)], "glass_clear", d=DDG)
        a, b = m0 + 0.03, m1 - 0.03
        st, tr, brl = 0.06, 0.07, 0.13
        outer = [(a + 0.003, 0.02), (b - 0.003, 0.02), (b - 0.003, zt - fw), (a + 0.003, zt - fw)]
        inner = [(a + st, 0.02 + brl), (b - st, 0.02 + brl), (b - st, zt - fw - tr), (a + st, zt - fw - tr)]
        frames.fring(fc, outer, inner, -0.17, -0.13, "frame")
        pane(fc, inner, "glass_clear", d=DDG)
        px = a + 0.035   # S05: offset pull on the left stile at u ~7.5, z ~0.85-1.15
        frames.fbox(fc, px - 0.012, px + 0.012, 0.85, 1.15, -0.105, -0.085, "metal")
        for zz in (0.87, 1.13):
            frames.fbox(fc, px - 0.008, px + 0.008, zz - 0.008, zz + 0.008, -0.13, -0.085, "metal")
        soldier_course(fc, 6.40, 9.25, zt)   # S05: soldier lintel u 6.40-9.25
    elif kind == "door1":   # SW entrance: full-lite black aluminium door in a limestone surround
        zt = op["zt"]
        fw = 0.05
        frames.fring(fc, outline(uc, w, zb, zt=zt), outline(uc, w, zb, zt=zt, inset=fw), DDF0, DDF1, "frame")
        a, b = u0 + fw + 0.003, u1 - fw - 0.003
        outer = [(a, zb), (b, zb), (b, zt - fw), (a, zt - fw)]
        inner = [(a + 0.11, zb + 0.22), (b - 0.11, zb + 0.22), (b - 0.11, zt - fw - 0.11), (a + 0.11, zt - fw - 0.11)]
        frames.fring(fc, outer, inner, -0.17, -0.13, "frame")
        pane(fc, inner, "glass_clear", d=DDG)   # S03: dark lite
        frames.fbox(fc, a + 0.05, a + 0.08, 0.95, 1.75, -0.13, -0.07, "frame")
        frames.fbox(fc, a + 0.11, b - 0.11, 0.92, 0.98, -0.13, -0.10, "metal")   # horizontal push bar across the lite (S03 zoom: z 0.92-0.98)
        frames.fbox(fc, (a + b) / 2 - 0.10, (a + b) / 2 + 0.10, 1.01, 1.12, -0.147, -0.144, "sign")   # small white sign on the glass above the bar (S03)
        SJ = 0.29   # limestone surround jamb width (S03 fit: surround outer ~1.59 m, top 2.54-2.64)
        stone.fbox(fc, u0 - SJ, u1 + SJ, zb - 0.01, zb + 0.012, -T + 0.05, 0.04, "stone")  # stone threshold
        stone.fbox(fc, u0 - SJ, u0, zb, zt, -0.01, 0.04, "stone")
        stone.fbox(fc, u1, u1 + SJ, zb, zt, -0.01, 0.04, "stone")
        stone.fbox(fc, u0 - SJ, u1 + SJ, zt, zt + 0.24, -0.01, 0.045, "stone")

# ---------------------------------------------------------------- stone trim, cornice, coping, base
for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):   # corner blocks (r02: S05 corner B ~0.33 m per face, z 6.675-7.095)
    p, e, a = 0.02, 0.05, 0.33
    pts = [(sx * (L / 2 + p), sy * (W / 2 + p)), (sx * (L / 2 - a), sy * (W / 2 + p)), (sx * (L / 2 - a), sy * (W / 2 - e)),
           (sx * (L / 2 - e), sy * (W / 2 - e)), (sx * (L / 2 - e), sy * (W / 2 - a)), (sx * (L / 2 + p), sy * (W / 2 - a))]
    if sx * sy < 0:
        pts = pts[::-1]
    stone.pprism(pts, 6.675, 7.095, "stone")
stone.rect_ring(0.05, -0.10, 7.83, 8.15, "stone")   # cornice fascia
stone.rect_ring(0.12, -0.10, 8.15, 8.23, "stone")   # bed moulding
stone.rect_ring(0.20, -0.10, 8.23, 8.31, "stone")   # corona
stone.rect_ring(0.05, -T - 0.05, Z_TOP, 9.66, "stone")   # coping
# SW tablet: three jointed stones (r02: S03 fit z 7.12-7.58; joints from the S03 v2 ray/plane, tablet-relative; p.104 shows
# no joint between AMERICAN and RAILWAY) and the date blocks
TZ0, TZ1 = 7.12, 7.58
TAB = [W / 2 - 2.84, W / 2 - 2.84 + 2.704, W / 2 - 2.84 + 4.386, W / 2 + 2.84]
for k in range(3):
    stone.fbox("SW", TAB[k] + (0.003 if k else 0.0), TAB[k + 1] - (0.003 if k < 2 else 0.0), TZ0, TZ1, -0.01, 0.02, "stone")
for uj in TAB[1:3]:
    stone.fbox("SW", uj - 0.004, uj + 0.004, TZ0 + 0.002, TZ1 - 0.002, -0.01, 0.012, "stone_dark")   # recessed joint
for u in (1.91, 6.37):   # date blocks (r02: both incised "1926"; 2 stretchers x ~4 courses, centred on the windows; S11/S12 count, 405cde47)
    stone.fbox("SW", u - 0.205, u + 0.205, 5.96, 6.25, -0.01, 0.02, "stone")
# tablet margin (r02: S10/S11 ~3.5-4 cm raised flat border on the outer edges, inner panel ~1 cm lower; cut by the joints)
BM_W, BM_D = 0.038, 0.030
for k in range(3):
    a_, b_ = TAB[k] + (0.003 if k else 0.0), TAB[k + 1] - (0.003 if k < 2 else 0.0)
    stone.fbox("SW", a_, b_, TZ0, TZ0 + BM_W, 0.015, BM_D, "stone")
    stone.fbox("SW", a_, b_, TZ1 - BM_W, TZ1, 0.015, BM_D, "stone")
stone.fbox("SW", TAB[0], TAB[0] + BM_W, TZ0 + BM_W, TZ1 - BM_W, 0.015, BM_D, "stone")
stone.fbox("SW", TAB[3] - BM_W, TAB[3], TZ0 + BM_W, TZ1 - BM_W, 0.015, BM_D, "stone")
stone_ob = stone.finish("RAILX_Limestone_Trim", uv=True)

# r02 frieze belts on all four faces (S05 corner B dark-line profile: z 6.67-6.68, 7.03-7.04, 7.61, 7.69-7.70, 7.82-7.83;
# S03 and p.104 show them running from corner block to corner block and round the building)
fb = MB([MAT["brick_v"]])
for fc, ln in (("SE", L), ("NW", L), ("SW", W), ("NE", W)):
    fb.fbox(fc, 0.33, ln - 0.33, 6.68, 7.03, -0.01, 0.004, "brick_v")   # lower band, vertical running bond, between corner blocks
    for z0, z1 in ((6.668, 6.68), (7.03, 7.042)):
        fb.fbox(fc, 0.33, ln - 0.33, z0, z1, -0.01, 0.002, "shadow")
    ext = 0.0125 if fc in ("SE", "NW") else 0.0   # long faces run past the corners (no coplanar overlaps)
    ua, ub = -ext, ln + ext
    for z0, z1 in ((7.605, 7.615), (7.695, 7.705)):
        fb.fbox(fc, ua, ub, z0, z1, -0.01, 0.002, "shadow")
    fb.fbox(fc, ua, ub, 7.615, 7.695, -0.01, 0.008, "mortar")   # stretcher course, units ~12 mm proud
    n = max(1, round((ub - ua) / 0.2032))
    bw = (ub - ua) / n
    for k in range(n):
        a = ua + k * bw + 0.0045
        fb.fbox(fc, a, a + bw - 0.009, 7.6195, 7.6905, -0.01, 0.012, brick_key())
    soldier_course(fc, ua, ub, 7.705, h=0.125)   # rowlock course under the cornice (units ~0.06 x 0.12 on end)
fb.finish("RAILX_Frieze_Belts", uv=True)

# r02 NW frieze louver (S11 2018 + proof sheet; RESEARCH ANSWER 1, 405cde47): dark bronze 8-blade louver ~0.41 x 0.50 m,
# z 7.10-7.60, centred over the 6th NW arch (u_NW 13.81 from corner A = 2.05 m from corner D)
lv = MB([MAT["frame"]])
LU0, LU1, LZ0, LZ1 = 13.81 - 0.205, 13.81 + 0.205, 7.10, 7.60
lv.fbox("NW", LU0, LU1, LZ0, LZ1, -0.01, 0.002, "shadow")   # dark recess behind the blades
lv.fring("NW", [(LU0, LZ0), (LU1, LZ0), (LU1, LZ1), (LU0, LZ1)],
         [(LU0 + 0.03, LZ0 + 0.03), (LU1 - 0.03, LZ0 + 0.03), (LU1 - 0.03, LZ1 - 0.03), (LU0 + 0.03, LZ1 - 0.03)], -0.005, 0.014, "frame")
LP = (LZ1 - LZ0 - 0.06) / 8
for k in range(8):   # blades sloping down and out, section in (d, z), run along u between the jambs
    zt_ = LZ1 - 0.03 - k * LP - 0.004
    sec = [(-0.004, zt_), (-0.004, zt_ - 0.006), (0.012, zt_ - 0.046), (0.012, zt_ - 0.040)]
    lv.prism([F("NW", LU0 + 0.03, z, d) for d, z in sec], [F("NW", LU1 - 0.03, z, d) for d, z in sec], "frame")
lv.finish("RAILX_NW_Frieze_Louver")

# r02 water table (S10/S11; RESEARCH ANSWER 4, 405cde47; D14): thin concrete foundation edge z 0-0.05 and a soldier
# course z 0.05-0.26 on all four faces, stopping at the SE storefront and the SW door surround
base = MB([MAT["concrete"]])
DOOR1_HALF = 0.49 + 0.29   # half door width + surround jamb
for fc, ln in (("SE", L), ("NW", L), ("SW", W), ("NE", W)):
    e1, e2 = (0.010, 0.006) if fc in ("SE", "NW") else (0.0, 0.0)   # long faces run past the corners
    spans = [(0.0, ln)]
    if fc == "SE":
        spans = [(0.0, 6.62), (9.06, ln)]
    if fc == "SW":
        spans = [(0.0, W / 2 - DOOR1_HALF), (W / 2 + DOOR1_HALF, ln)]
    for a, b in spans:
        a0, b0 = (a - e1 if a == 0.0 else a), (b + e1 if b == ln else b)
        a1, b1 = (a - e2 if a == 0.0 else a), (b + e2 if b == ln else b)
        base.fbox(fc, a0, b0, 0.0, 0.05, -0.03, 0.010, "concrete")
        soldier_course(fc, a1, b1, 0.05, h=0.21, mb=base)
base_ob = base.finish("RAILX_Base_WaterTable", uv=True)
# SW stoop: low concrete pad, asymmetric as in S03 (from the surround's right edge toward corner D), and doormat
stp = MB([MAT["concrete"]])
stp.fbox("SW", 0.70, W / 2 + DOOR1_HALF, 0.0, 0.08, 0.0, 1.50, "concrete")
stp.fbox("SW", W / 2 - 1.20, W / 2 + 0.49, 0.08, 0.09, 0.06, 0.80, "mat")
stp.finish("RAILX_SW_Stoop_Mat", uv=True)
# r02 SE landing pad (S10, S14 ortho; RESEARCH ANSWER 4, 405cde47): concrete ~2.6 m wide centred on the storefront x ~1.7 m
# deep, dark entrance mat ~1.5 x 0.9 m. Top kept at the threshold (z 0.02): the scene ground is z 0 and nothing goes below it.
pad = MB([MAT["concrete"]])
pad.fbox("SE", 7.84 - 1.30, 7.84 + 1.30, 0.0, 0.02, 0.02, 1.70, "concrete")
pad.fbox("SE", 7.84 - 0.75, 7.84 + 0.75, 0.02, 0.028, 0.05, 0.95, "mat")
pad.finish("RAILX_SE_Landing_Pad_Mat", uv=True)

frames.finish("RAILX_Window_Door_Frames")
glass.finish("RAILX_Glazing", shadow=False)
soldier.finish("RAILX_Soldier_Lintels")
rowlock.finish("RAILX_Rowlock_Arch_Rings")

# ---------------------------------------------------------------- lettering (r02: system serif font -> mesh; font datablock removed)
FONT_PATH = next((p for p in (r"C:\Windows\Fonts\pala.ttf", r"C:\Windows\Fonts\BKANT.TTF", r"C:\Windows\Fonts\times.ttf",
                              r"C:\Windows\Fonts\georgia.ttf") if os.path.exists(p)), None)
FONT = bpy.data.fonts.load(FONT_PATH) if FONT_PATH else None


def text_extent(body):   # natural (width, height) of one line at size 1
    cu = bpy.data.curves.new("tmp_measure_crv", "FONT")
    cu.body = body
    cu.size = 1.0
    if FONT:
        cu.font = FONT
    tob = bpy.data.objects.new("tmp_measure", cu)
    scene.collection.objects.link(tob)
    me = bpy.data.meshes.new_from_object(tob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tob, do_unlink=True)
    bpy.data.curves.remove(cu)
    xs = [v.co.x for v in me.vertices]
    ys = [v.co.y for v in me.vertices]
    bpy.data.meshes.remove(me)
    return max(xs) - min(xs), max(ys) - min(ys)


def text_object(name, body, face, uc, zc, d, width=None, height=None, stretch=False, scale=None):
    cu = bpy.data.curves.new(name + "_crv", "FONT")
    cu.body = body
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    cu.size = 1.0
    if FONT:
        cu.font = FONT
    tob = bpy.data.objects.new(name + "_tmp", cu)
    scene.collection.objects.link(tob)
    deps = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tob.evaluated_get(deps))
    bpy.data.objects.remove(tob, do_unlink=True)
    bpy.data.curves.remove(cu)
    xs = [v.co.x for v in me.vertices]
    ys = [v.co.y for v in me.vertices]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    s = 1e9
    if width:
        s = min(s, width / (max(xs) - min(xs)))
    if height:
        s = min(s, height / (max(ys) - min(ys)))
    sx = sy = s
    if stretch and width and height:   # condensed lettering: fit width and height independently
        sx, sy = width / (max(xs) - min(xs)), height / (max(ys) - min(ys))
    if scale:   # explicit (sx, sy): one condensing factor shared by several lines
        sx, sy = scale
    for v in me.vertices:
        v.co = F(face, uc + sx * (v.co.x - cx), zc + sy * (v.co.y - cy), d)
    me.materials.clear()
    me.materials.append(MAT["stone_dark"])
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    ob.matrix_world = M
    NEW.append(ob)
    return ob, sy * (max(ys) - min(ys)), sx * (max(xs) - min(xs))


WORDS = ("AMERICAN RAILWAY", "ASSOCIATION", "BUILDING")   # one word group per stone (p.104 / S03)
TXT_H = 0.32   # ~70 % of the 0.46 m tablet (reviewer r01: 70-80 %; p.104/S03 measure ~60-72 %)
ext_ = [text_extent(wd) for wd in WORDS]
sy_t = TXT_H / max(h for _, h in ext_)
sx_t = min((TAB[k + 1] - TAB[k] - 0.20) / ext_[k][0] for k in range(3))   # one condensing factor for all three stones
for k, wd in enumerate(WORDS):
    text_object("RAILX_Tablet_Inscription_%d" % (k + 1), wd, "SW", (TAB[k] + TAB[k + 1]) / 2, (TZ0 + TZ1) / 2, 0.0215, scale=(sx_t, sy_t))
dw_, dh_ = text_extent("1926")
dsy = 0.18 / dh_   # r02: ~62 % of the 0.29 m block (proof sheet, 405cde47)
dsx = min(dsy, 0.30 / dw_)
for k, u in enumerate((1.91, 6.37)):   # r02: both blocks carry "1926" (S11 grazing light; S03 glare hid the left one)
    text_object("RAILX_Date_1926_%s" % ("L", "R")[k], "1926", "SW", u, (5.96 + 6.25) / 2, 0.0215, scale=(dsx, dsy))
if FONT:
    bpy.data.fonts.remove(FONT)
LOG["lettering"] = {"font": FONT_PATH or "Blender built-in (no serif system font found)", "words": WORDS, "stone_edges_u": TAB,
                    "text_height": TXT_H, "condense_sx_over_sy": sx_t / sy_t, "word_widths": [sx_t * e[0] for e in ext_],
                    "date_height": 0.18, "date_width": dsx * dw_}

# ---------------------------------------------------------------- lights, card reader
fx = MB([MAT["frame"]])


def tube(p0, p1, r, key, nseg=8):   # round bar between two building-frame points (ends overlap by r/2)
    ax = p1 - p0
    ax.normalize()
    ref = Vector((0, 0, 1)) if abs(ax.z) < 0.9 else Vector((1, 0, 0))
    e1 = ax.cross(ref)
    e1.normalize()
    e2 = ax.cross(e1)
    a, b = p0 - ax * (r / 2), p1 + ax * (r / 2)
    ring = lambda c: [c + r * (math.cos(2 * math.pi * k / nseg) * e1 + math.sin(2 * math.pi * k / nseg) * e2) for k in range(nseg)]
    fx.prism(ring(b), ring(a), key)


def gooseneck(face, u, zp, reach=0.34):   # r02 barn light (S05): round wall plate, gooseneck arm, dome shade with flared rim
    fx.fprism(face, [(u + 0.075 * math.cos(2 * math.pi * k / 20), zp + 0.075 * math.sin(2 * math.pi * k / 20)) for k in range(20)],
              -0.005, 0.02, "frame")
    arm = [(0.02, 0.0), (0.08, 0.04), (0.14, 0.14), (0.22, 0.20), (0.30, 0.19), (reach, 0.14), (reach, 0.12)]
    P = [F(face, u, zp + dz, d) for d, dz in arm]
    for a, b in zip(P[:-1], P[1:]):
        tube(a, b, 0.012, "frame")
    c = F(face, u, 0.0, reach)
    # r02d: convex dome profile (S03 / S05 shades read as domes, not straight cones): neck, shoulder, dome, rim
    # r02e: radii x0.79 (r02d S03 matched crop: shades 1.3-1.4x too wide; S10 ~0.30 m across)
    for z0, r0, z1, r1 in ((0.085, 0.022, 0.12, 0.022), (0.072, 0.059, 0.085, 0.022), (0.045, 0.099, 0.072, 0.059),
                           (0.010, 0.125, 0.045, 0.099), (-0.035, 0.141, 0.010, 0.125), (-0.080, 0.149, -0.035, 0.141),
                           (-0.100, 0.150, -0.080, 0.149)):
        fx.cone(c.x, c.y, zp + z0, r0, zp + z1, r1, "frame", nseg=24)
    fx.cone(c.x, c.y, zp - 0.102, 0.142, zp - 0.1005, 0.142, "sign", nseg=24)   # white shade interior seen from below


for u in (3.11, 5.41):   # S03 fit: lamps at u 3.07 / 5.37, shade mid z 1.90
    gooseneck("SW", u, 1.89)
for u in (6.44, 9.19):   # r02 S05 u-ruler: wall plates at the storefront frame edges, plate centre z ~1.92
    gooseneck("SE", u, 1.92)
fx.fbox("SW", W / 2 - 0.94, W / 2 - 0.86, 0.84, 0.99, -0.005, 0.03, "frame")   # card reader (S03 fit z 0.91)
fx.finish("RAILX_Lights_CardReader")

# ---------------------------------------------------------------- SW centre arch curtain (glazing support; S03 2026: sheer curtain gathered at the right)
crt = MB([MAT["curtain"]])


def curtain(face, ua, ub, z0, z1, dc, amp=0.03, pitch=0.05, arch=None):
    n = max(2, int(round((ub - ua) / pitch)))
    lo, hi = [], []
    for k in range(n + 1):
        u = ua + k * (ub - ua) / n
        d = dc + (amp if k % 2 else -amp)
        zt = z1
        if arch:   # keep the top under the arch intrados (uc, zs, r)
            uc_, zs_, r_ = arch
            zt = min(z1, zs_ + math.sqrt(max(r_ * r_ - (u - uc_) ** 2, 0.0)) - 0.03)
        lo.append(crt.bm.verts.new(F(face, u, z0, d)))
        hi.append(crt.bm.verts.new(F(face, u, zt, d)))
    for k in range(n):
        crt.face([lo[k], lo[k + 1], hi[k + 1], hi[k]], "curtain")


# hung just behind the frame (glass at -0.08, frame back at -0.12) so it reads through the right of the lite as in S03
curtain("SW", W / 2 + 0.30, W / 2 + 0.73, 3.56, 5.95, -0.17, amp=0.025, arch=(W / 2, 5.43, 0.76))
crt.finish("RAILX_SW_Arch_Curtain")

# ---------------------------------------------------------------- roof, ceiling (glazing support)
rf = MB([MAT["membrane"]])
rf.pbox(-L / 2 + T - 0.005, L / 2 - T + 0.005, -W / 2 + T - 0.005, W / 2 - T + 0.005, 9.05, Z_ROOF, "membrane")
# r02 roof (RESEARCH ANSWER 3, 405cde47: 2023/2025 orthos + 2018 LiDAR): no hatch, no RTUs; two dark pipe vents
# (dia ~0.22 m, ~0.40 m above the membrane) and a low drain strainer; membrane kept flat at the LiDAR median 9.25
for vx, vy in ((-2.0075, -0.201), (1.3025, -0.431)):
    rf.cone(vx, vy, Z_ROOF, 0.16, Z_ROOF + 0.06, 0.13, "grille", nseg=16)   # flashing boot
    rf.cone(vx, vy, Z_ROOF, 0.11, Z_ROOF + 0.40, 0.11, "grille", nseg=16)
rf.cone(-6.1875, -0.411, Z_ROOF, 0.12, Z_ROOF + 0.015, 0.12, "grille", nseg=16)   # drain flange
rf.cone(-6.1875, -0.411, Z_ROOF + 0.015, 0.08, Z_ROOF + 0.06, 0.05, "grille", nseg=16)   # strainer dome
rf.finish("RAILX_Roof_Membrane_Vents", uv=True)
cl = MB([MAT["plaster"]])
cl.pbox(-L / 2 + T - 0.005, L / 2 - T + 0.005, -W / 2 + T - 0.005, W / 2 - T + 0.005, 6.40, 6.45, "plaster")
cl.finish("RAILX_Upper_Ceiling")

# ---------------------------------------------------------------- equipment yard (estimate)
yd = MB([MAT["fence"]])
def fence_run(x0, x1, y, gate=None, h=1.95, key="fence", pw=0.066, pitch=0.08):   # r02: S05 NE ground window heads above the fence
    n = int((x1 - x0) / pitch)
    for k in range(n):
        a = x0 + 0.015 + k * pitch
        if gate and abs(a + 0.025 - gate) < 0.02:
            continue
        yd.pbox(a, a + pw, y - 0.012, y + 0.012, 0.06, h, key)
    for z in (0.12, h - 0.10):
        yd.pbox(x0, x1, y + 0.012, y + 0.05, z, z + 0.06, key)
def fence_run_y(y0, y1, x, h=1.95, key="fence", pw=0.066, pitch=0.08):
    n = int((y1 - y0) / pitch)
    for k in range(n):
        a = y0 + 0.015 + k * pitch
        yd.pbox(x - 0.012, x + 0.012, a, a + pw, 0.06, h, key)
    for z in (0.12, h - 0.10):
        yd.pbox(x + 0.012, x + 0.05, y0, y1, z, z + 0.06, key)
YF = -W / 2 - 0.40
X0 = L / 2 + 0.05
XE = X0 + 3.65
fence_run(X0, XE, YF, gate=X0 + 1.85)   # SE double gate, tan/khaki slats (S05, S10)
fence_run_y(YF, -W / 2 - 0.01, X0)
for x in (X0, X0 + 0.65, X0 + 3.05, XE):
    yd.pbox(x - 0.04, x + 0.04, YF - 0.04, YF + 0.04, 0.0, 2.02, "fence")
yd.pbox(X0 + 1.20, X0 + 1.50, YF - 0.035, YF - 0.025, 1.15, 1.55, "sign")
YN = W / 2 - 0.10
DK = dict(key="fence_dark", pw=0.025, pitch=0.11)   # r02: NE/NW return, dark bronze pickets (S10 far right, S03, S15; 405cde47)
fence_run(X0, XE, YN, **DK)
fence_run_y(YF + 0.05, YN, XE, **DK)   # NE end of the FID 110 enclosure
for x in (X0, X0 + 1.80, XE):
    yd.pbox(x - 0.04, x + 0.04, YN - 0.04, YN + 0.04, 0.0, 2.02, "fence_dark")
yd.pbox(L / 2 + 0.02, L / 2 + 3.30, 0.97, 4.00, 0.0, 0.10, "concrete")
for y in (3.35, 2.15):
    cx = L / 2 + 1.10
    yd.pbox(cx - 0.475, cx + 0.475, y - 0.475, y + 0.475, 0.10, 1.15, "metal")
    yd.cone(cx, y, 1.15, 0.36, 1.17, 0.36, "grille")
    yd.pbox(L / 2 + 0.005, cx - 0.475, y - 0.03, y + 0.03, 0.55, 0.61, "grille")   # line set to the wall
yd.finish("RAILX_Equipment_Yard_Estimate", uv=True)

# ---------------------------------------------------------------- interior fixes (glazing support only)
def bframe_bbox(o):
    pts = [MI @ (o.matrix_world @ Vector(c)) for c in o.bound_box]
    return (min(p.x for p in pts), max(p.x for p in pts), min(p.y for p in pts), max(p.y for p in pts),
            min(p.z for p in pts), max(p.z for p in pts))


slab_log = {}
for nm in ("RAIL_Interior_Ground_Floor", "RAIL_Interior_Second_Floor"):
    o = bpy.data.objects[nm]
    x0, x1, y0, y1, z0, z1 = bframe_bbox(o)
    mats = list(o.data.materials)
    tmp = MB([])
    tmp.mats = mats if mats else [MAT["concrete"]]
    tmp.pbox(-L / 2 + T - 0.005, L / 2 - T + 0.005, -W / 2 + T - 0.005, W / 2 - T + 0.005, z0, z1, "concrete") if not mats else None
    if mats:
        bmx = tmp.bm
        e = 0.005
        a, b = L / 2 - T + e, W / 2 - T + e
        top = [bmx.verts.new(Vector((x, y, z1))) for x, y in ((-a, -b), (a, -b), (a, b), (-a, b))]
        bot = [bmx.verts.new(Vector((x, y, z0))) for x, y in ((-a, -b), (a, -b), (a, b), (-a, b))]
        bmx.faces.new(top)
        bmx.faces.new(bot[::-1])
        for i in range(4):
            j = (i + 1) % 4
            bmx.faces.new([top[i], bot[i], bot[j], top[j]])
        bmesh.ops.recalc_face_normals(bmx, faces=bmx.faces[:])
    me = bpy.data.meshes.new(nm + "_rect")
    tmp.bm.to_mesh(me)
    tmp.bm.free()
    for m in tmp.mats:
        me.materials.append(m)
    oldme = o.data
    o.data = me
    o.matrix_world = M
    if oldme.users == 0:
        bpy.data.meshes.remove(oldme)
    slab_log[nm] = {"old_bframe_bbox": [x0, x1, y0, y1], "z": [z0, z1], "new": "rectangle offset -0.395 from the outer wall planes"}
LOG["slabs_remeshed"] = slab_log

nudges = []
lim_x, lim_y = L / 2 - T - 0.01, W / 2 - T - 0.01
for o in keep:
    if o.name.startswith("RAIL_Interior_Ground_Floor") or o.name.startswith("RAIL_Interior_Second_Floor"):
        continue
    x0, x1, y0, y1, z0, z1 = bframe_bbox(o)
    dx = (-lim_x - x0 if x0 < -lim_x else 0.0) + (lim_x - x1 if x1 > lim_x else 0.0)
    dy = (-lim_y - y0 if y0 < -lim_y else 0.0) + (lim_y - y1 if y1 > lim_y else 0.0)
    if (x0 < -lim_x and x1 > lim_x) or (y0 < -lim_y and y1 > lim_y):
        nudges.append({"object": o.name, "action": "none (spans wall to wall)", "bbox": [x0, x1, y0, y1]})
        continue
    if abs(dx) > 1e-4 or abs(dy) > 1e-4:
        dw = M.to_3x3() @ Vector((dx, dy, 0.0))
        o.location = o.location + dw
        nudges.append({"object": o.name, "shift_building_frame_m": [round(dx, 3), round(dy, 3)]})
LOG["interior_nudges"] = nudges
bpy.context.view_layer.update()

cords = MB([MAT["frame"]])
n_c = 0
for o in keep:
    if o.name.startswith("RAIL_Interior_Pendant"):
        x0, x1, y0, y1, z0, z1 = bframe_bbox(o)
        top = 6.40 if z1 > 3.6 else 3.33
        if top - z1 > 0.01:
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            cords.pbox(cx - 0.006, cx + 0.006, cy - 0.006, cy + 0.006, z1 - 0.005, top + 0.005, "frame")
            n_c += 1
if n_c:
    cords.finish("RAILX_Pendant_Cords")
LOG["pendant_cords"] = n_c

# ---------------------------------------------------------------- AssetRoot, purge, save
root = bpy.data.objects.new("AssetRoot", None)
coll.objects.link(root)
root.matrix_world = Matrix.Identity(4)
for o in list(coll.all_objects):
    if o is root:
        continue
    mw = o.matrix_world.copy()
    o.parent = root
    o.matrix_parent_inverse = Matrix.Identity(4)
    o.matrix_world = mw
try:
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
except Exception as ex:
    LOG["notes"].append("orphans_purge failed: %r" % ex)
os.makedirs(os.path.dirname(SUMMARY), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
digest = sha256(OUT)
dst = None
if not os.environ.get("ARB_OUT"):
    dst = os.path.join(CACHE, "assets", "%s_%s.blend" % (REV, digest[:12]))
    shutil.copy2(OUT, dst)

mins = Vector((1e9, 1e9, 1e9)); maxs = Vector((-1e9, -1e9, -1e9))
for o in coll.all_objects:
    if o.type != "MESH":
        continue
    for c in o.bound_box:
        p = o.matrix_world @ Vector(c)
        mins = Vector((min(mins.x, p.x), min(mins.y, p.y), min(mins.z, p.z)))
        maxs = Vector((max(maxs.x, p.x), max(maxs.y, p.y), max(maxs.z, p.z)))
LOG.update({
    "asset_path": "modular/buildings/american_railway_building.blend",
    "asset_sha256": digest, "size_bytes": os.path.getsize(OUT), "cache_copy": dst,
    "objects_in_collection": len(coll.all_objects),
    "new_exterior_objects": sorted(o.name for o in NEW),
    "meshes": len(bpy.data.meshes), "materials": sorted(m.name for m in bpy.data.materials),
    "libraries": [lib.filepath for lib in bpy.data.libraries], "images": [i.name for i in bpy.data.images],
    "world_bounds": {"min": list(mins), "max": list(maxs)},
})
with open(SUMMARY, "w", encoding="utf-8") as f:
    json.dump(LOG, f, indent=1, default=str)
print("BUILD_OK", digest, LOG["objects_in_collection"], os.path.getsize(OUT))

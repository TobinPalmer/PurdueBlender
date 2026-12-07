"""Mechanical Engineering second-pass exterior rebuild (rank 2 of the central-campus ranking, Rossen).

Run headless on the saved library, which it edits in place and saves:
    blender -b modular/buildings/mechanical_engineering.blend --python modular/buildings/build_mechanical_engineering_second_pass.py

Idempotent: deletes every object in Asset_mechanical_engineering except AssetRoot_mechanical_engineering (the
first-pass single 18.5 m extrusion, its orthophoto-textured roof, uniform window grid and floor slabs) and rebuilds
the five connected wings as separate volumes:

* 1932 north wing along Purdue Mall: 4 floors + basement, pilaster piers, hipped red tile roof with a flat
  membrane crown and vents, carved historic portal in the 4th bay from the NE corner.
* 1929 central laboratory strip: 3 floors + basement, flat roofs behind a parapet and a central red gable.
* 1942/1948 east wing: 2 floors + basement, flat roof, brick penthouse.
* 2011/2012 Gatewood addition: hipped mall wing with its own stone portal and GIS pilaster rhythm, hipped west
  wing, hipped-ring courtyard block, low connector and east service block with brick rooftop enclosures.

Plan polygons come from audit/mechanical_engineering/second_pass/volumes.json (derive_volumes.py: Purdue GIS
FID857 + 2018 Indiana 3DEP LiDAR); heights from lidar_profiles.md; facade families from the photographs indexed in
audit/mechanical_engineering/second_pass/reference_index.json. Collection, root and local frame are unchanged.
All heights and opening sizes are estimates, not survey values. Unseen rear/court faces reuse the observed family
of their own wing and are flagged as estimated in coverage_matrix.md.
"""
import bpy, bmesh, json, math, os
from mathutils import Vector

COLL = "Asset_mechanical_engineering"
ROOT = "AssetRoot_mechanical_engineering"
PFX = "ME_SP_"
HERE = os.path.dirname(os.path.abspath(__file__))
VOL = json.load(open(os.path.join(HERE, "..", "..", "audit", "mechanical_engineering", "second_pass", "volumes.json")))
FR = VOL["frame"]
O2, U2, V2 = Vector(FR["O"]), Vector(FR["U"]), Vector(FR["V"])


def uv(u, v):
    return O2 + U2 * u + V2 * v


# ---------------------------------------------------------------- materials
def principled(name, color, rough=0.6, metal=0.0, spec=0.5):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Specular IOR Level"].default_value = spec
    nt.links.new(b.outputs[0], out.inputs[0])
    m.diffuse_color = (*color, 1)
    return m, nt, b


def brick(name, c1, c2, mortar, w=0.2032, h=0.0677, bump=0.25, rot=0.0):
    m, nt, b = principled(name, c1, rough=0.92, spec=0.15)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick")
    if rot:
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Rotation"].default_value = (0.0, 0.0, rot)
        nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    br.offset = 0.5
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Brick Width"].default_value = w
    br.inputs["Row Height"].default_value = h
    br.inputs["Mortar Size"].default_value = 0.0045
    br.inputs["Color1"].default_value = (*c1, 1)
    br.inputs["Color2"].default_value = (*c2, 1)
    br.inputs["Mortar"].default_value = (*mortar, 1)
    br.inputs["Bias"].default_value = 0.0
    nt.links.new((mp.outputs["Vector"] if rot else tc.outputs["UV"]), br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = bump
    nt.links.new(br.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def tile(name, c1, c2):
    """Clay roof tile: courses 0.33 m along the slope (UV v), interlocking 0.25 m pans (UV u)."""
    m, nt, b = principled(name, c1, rough=0.7, spec=0.3)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.0
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Brick Width"].default_value = 0.25
    br.inputs["Row Height"].default_value = 0.33
    br.inputs["Mortar Size"].default_value = 0.012
    br.inputs["Color1"].default_value = (*c1, 1)
    br.inputs["Color2"].default_value = (*c2, 1)
    br.inputs["Mortar"].default_value = (c1[0] * 0.45, c1[1] * 0.45, c1[2] * 0.45, 1)
    nt.links.new(tc.outputs["UV"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.35
    nt.links.new(br.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def mats():
    M = {}
    # old wings: darker variegated red-brown with light mortar (M01, M11, NE-corner study photo)
    M["brick_old"] = brick(PFX + "Brick_1930s_RedBrown", (0.19, 0.06, 0.038), (0.14, 0.045, 0.03), (0.42, 0.39, 0.34))
    # Gatewood: brighter orange-red blend (M02 daylight, M12)
    M["brick_gw"] = brick(PFX + "Brick_Gatewood_Red", (0.27, 0.075, 0.04), (0.20, 0.055, 0.032), (0.46, 0.43, 0.38))
    # patterned spandrel panels: herringbone read as darker, finer brick
    M["brick_pat"] = brick(PFX + "Brick_Patterned_Panel", (0.13, 0.042, 0.028), (0.24, 0.08, 0.05), (0.40, 0.37, 0.32),
                           w=0.2032, h=0.0677, bump=0.6, rot=math.radians(45))
    M["stone"] = principled(PFX + "Limestone_Smooth", (0.50, 0.42, 0.30), rough=0.8, spec=0.2)[0]
    M["stone_old"] = principled(PFX + "Limestone_Weathered_Carved", (0.40, 0.34, 0.25), rough=0.9, spec=0.15)[0]
    M["copper"] = principled(PFX + "Copper_Patina_Gutter", (0.20, 0.31, 0.25), rough=0.6, metal=0.3)[0]
    M["frame"] = principled(PFX + "Window_Frame_DarkBronze", (0.035, 0.03, 0.025), rough=0.45, metal=0.5)[0]
    M["glass"] = principled(PFX + "Glass_BlueGray", (0.05, 0.07, 0.09), rough=0.06, metal=0.4)[0]
    M["glassblock"] = principled(PFX + "Glass_Block", (0.30, 0.36, 0.38), rough=0.35, spec=0.6)[0]
    M["tile_old"] = tile(PFX + "Roof_Tile_1932", (0.28, 0.055, 0.035), (0.24, 0.045, 0.03))
    M["tile_gw"] = tile(PFX + "Roof_Tile_Gatewood", (0.30, 0.07, 0.04), (0.26, 0.06, 0.035))
    M["memb_dark"] = principled(PFX + "Roof_Membrane_Dark", (0.10, 0.105, 0.11), rough=0.9)[0]
    M["memb_gray"] = principled(PFX + "Roof_Membrane_Gray", (0.30, 0.30, 0.29), rough=0.9)[0]
    M["memb_white"] = principled(PFX + "Roof_Membrane_White", (0.72, 0.72, 0.70), rough=0.85)[0]
    M["metal_dark"] = principled(PFX + "Eave_Gutter_Dark", (0.06, 0.06, 0.055), rough=0.4, metal=0.6)[0]
    M["metal_panel"] = principled(PFX + "Rooftop_Metal_Panel", (0.55, 0.57, 0.58), rough=0.4, metal=0.6)[0]
    M["vent"] = principled(PFX + "Roof_Vent_Terracotta", (0.33, 0.10, 0.06), rough=0.6)[0]
    M["door_glass"] = principled(PFX + "Entry_Glass_Warm", (0.10, 0.09, 0.07), rough=0.08, metal=0.3)[0]
    M["letter"] = principled(PFX + "Engraved_Lettering", (0.30, 0.28, 0.23), rough=0.9)[0]
    return M


# ---------------------------------------------------------------- mesh accumulation
class MB:
    """Accumulates polygons per material; vertical faces get metre-scaled planar UVs, slopes get slope UVs."""

    def __init__(self):
        self.parts = {}

    def poly(self, mat, pts):
        self.parts.setdefault(mat, []).append([Vector(p) for p in pts])

    def box(self, mat, origin, ax, ay, sx, sy, z0, z1, skip=()):
        o = Vector((origin[0], origin[1]))
        a = Vector((ax[0], ax[1])) * sx
        b = Vector((ay[0], ay[1])) * sy
        c = [o, o + a, o + a + b, o + b]
        if a.cross(b) < 0:
            c = [o, o + b, o + a + b, o + a]
        lo = [Vector((p.x, p.y, z0)) for p in c]
        hi = [Vector((p.x, p.y, z1)) for p in c]
        faces = {"bottom": [lo[0], lo[3], lo[2], lo[1]], "top": [hi[0], hi[1], hi[2], hi[3]],
                 "f0": [lo[0], lo[1], hi[1], hi[0]], "f1": [lo[1], lo[2], hi[2], hi[1]],
                 "f2": [lo[2], lo[3], hi[3], hi[2]], "f3": [lo[3], lo[0], hi[0], hi[3]]}
        for k, f in faces.items():
            if k not in skip:
                self.poly(mat, f)

    def build(self, name, M, parent):
        objs = []
        for mat, polys in self.parts.items():
            bm = bmesh.new()
            uvl = bm.loops.layers.uv.new("UVMap")
            for q in polys:
                n = Vector((0, 0, 0))
                for i in range(len(q)):
                    n += q[i].cross(q[(i + 1) % len(q)])
                if n.length < 1e-9:
                    continue
                try:
                    f = bm.faces.new([bm.verts.new(p) for p in q])
                except ValueError:
                    continue
                n.normalize()
                if abs(n.z) > 0.97:
                    for l in f.loops:
                        l[uvl].uv = (l.vert.co.x, l.vert.co.y)
                elif abs(n.z) > 0.08:
                    h = Vector((n.x, n.y, 0)).normalized()
                    t = Vector((-h.y, h.x, 0))
                    s = t.cross(n).normalized()  # up-slope direction
                    for l in f.loops:
                        l[uvl].uv = (l.vert.co.dot(t), l.vert.co.dot(s))
                else:
                    t = Vector((-n.y, n.x, 0)).normalized()
                    for l in f.loops:
                        l[uvl].uv = (l.vert.co.dot(t), l.vert.co.z)
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)
            me = bpy.data.meshes.new(f"{name}_{mat}")
            bm.to_mesh(me)
            bm.free()
            me.materials.append(M[mat])
            ob = bpy.data.objects.new(f"{name}_{mat}", me)
            bpy.data.collections[COLL].objects.link(ob)
            ob.parent = parent
            objs.append(ob)
        self.parts = {}
        return objs


# ---------------------------------------------------------------- volumes & coverage
def pip(p, poly):
    x, y = p
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            inside = not inside
    return inside


VOLUMES = []  # (name, poly, wall_top) used to hide walls/windows behind neighbouring masses


def covered(p, ignore=()):
    h = 0.0
    for name, poly, top in VOLUMES:
        if name not in ignore and pip(p, poly):
            h = max(h, top)
    return h


def per_edge(P, d):
    """d: list (per edge of the ccw polygon) or callable(outward unit vector, edge start, edge end) -> inset."""
    if not callable(d):
        return list(d)
    out = []
    for i in range(len(P)):
        a, b = Vector(P[i]), Vector(P[(i + 1) % len(P)])
        t = (b - a).normalized()
        out.append(d(Vector((t.y, -t.x)), a, b))
    return out


def ccw(poly):
    a = sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly)))
    return poly if a > 0 else poly[::-1]


# ---------------------------------------------------------------- facade families
# rows: (label, sill z, head z, width, vertical mullions, transom fraction or None)
FAM = {
    # basement below a heavy stone water table, two tall six-light floors, short top floor (2015 NE-corner photo, M01)
    "old": dict(pitch=3.49, end=1.7, mat="brick_old", rows=[("b", 0.45, 2.2, 1.6, 1, [0.5]), ("1", 4.45, 7.55, 1.75, 1, [0.34, 0.67]),
                                                            ("2", 9.1, 12.05, 1.75, 1, [0.34, 0.67]), ("3", 13.45, 15.1, 1.5, 1, [0.5])],
                pier=(0.55, 0.10, 3.3, 15.45)),
    "gw16": dict(pitch=3.25, end=1.2, mat="brick_gw", rows=[("1", 0.9, 4.2, 1.0, 0, 0.8), ("2", 5.6, 9.4, 1.6, 2, 0.75),
                                                            ("3", 10.6, 13.0, 1.4, 1, None)], pier=(1.02, 0.12, 0.6, 14.8)),
    "gw20": dict(pitch=3.4, end=1.4, mat="brick_gw", rows=[("1", 0.9, 4.2, 1.0, 0, 0.8), ("2", 5.6, 9.4, 1.6, 2, 0.75),
                                                           ("3", 10.6, 13.0, 1.5, 1, None), ("4", 14.2, 16.6, 1.5, 1, None)],
                 pier=(1.0, 0.12, 0.6, 18.6)),
    "gw18": dict(pitch=3.4, end=1.4, mat="brick_gw", rows=[("1", 0.9, 4.2, 1.0, 0, 0.8), ("2", 5.6, 9.4, 1.6, 2, 0.75),
                                                           ("3", 10.6, 13.0, 1.5, 1, None), ("4", 14.0, 16.4, 1.5, 1, None)],
                 pier=(1.0, 0.12, 0.6, 16.9)),
    "gw13": dict(pitch=3.4, end=1.4, mat="brick_gw", rows=[("1", 0.9, 4.2, 1.0, 0, 0.8), ("2", 5.6, 9.4, 1.6, 2, 0.75),
                                                           ], pier=(1.0, 0.12, 0.6, 12.0)),
    "1929": dict(pitch=4.5, end=1.4, mat="brick_old", rows=[("b", 0.3, 1.1, 2.3, 2, None), ("1", 1.9, 4.6, 2.6, 3, 0.7),
                                                            ("2", 5.4, 8.1, 2.6, 3, 0.7), ("3", 8.9, 11.3, 2.6, 3, 0.7)],
                 pier=(0.8, 0.12, 1.4, 12.4)),
    "1942": dict(pitch=3.4, end=1.3, mat="brick_old", rows=[("b", 0.3, 1.0, 1.7, 1, None), ("1", 1.7, 4.2, 2.0, 1, 0.7),
                                                            ("2", 4.9, 7.2, 2.0, 1, 0.7)], pier=(0.5, 0.08, 1.3, 7.6)),
    # detached two-storey block (1926 American Railway Building): bay count and window sizes are estimated
    "rail": dict(pitch=3.2, end=1.3, mat="brick_old", rows=[("1", 1.0, 3.6, 1.6, 1, 0.7), ("2", 5.3, 7.6, 1.6, 1, None)]),
}
WALL_T = 0.35


def bays(L, fam):
    p, e = fam["pitch"], fam["end"]
    n = max(1, int((L - 2 * e) / p + 0.5)) if L > 2 * e + 1.2 else 0
    if n == 0:
        return [], 0
    pitch = (L - 2 * e) / n
    return [e + pitch * (i + 0.5) for i in range(n)], pitch


def window(mb, A, t, out, u0, u1, za, zb, nm, transom, inset=0.2, glass="glass"):
    inw = -out
    mb.box(glass, A + t * u0 + inw * inset, t, inw, u1 - u0, 0.04, za, zb)
    p = A + inw * (inset - 0.06)
    fw = 0.07
    mb.box("frame", p + t * u0, t, inw, fw, 0.06, za, zb)
    mb.box("frame", p + t * (u1 - fw), t, inw, fw, 0.06, za, zb)
    mb.box("frame", p + t * u0, t, inw, u1 - u0, 0.06, za, za + fw)
    mb.box("frame", p + t * u0, t, inw, u1 - u0, 0.06, zb - fw, zb)
    w = u1 - u0
    for k in range(1, nm + 1):
        uu = u0 + w * k / (nm + 1) - 0.03
        mb.box("frame", p + t * uu, t, inw, 0.06, 0.06, za, zb)
    for tr in (transom if isinstance(transom, (list, tuple)) else ([transom] if transom else [])):
        zt = za + (zb - za) * tr
        mb.box("frame", p + t * u0, t, inw, w, 0.06, zt, zt + 0.06)
    # stone sill
    mb.box("stone", A + t * (u0 - 0.08) + out * 0.06, t, inw, w + 0.16, 0.3, za - 0.10, za + 0.03)


def rect_fill(u0, u1, z0, z1, holes):
    zs = sorted({z0, z1, *[h[2] for h in holes if z0 < h[2] < z1], *[h[3] for h in holes if z0 < h[3] < z1]})
    out = []
    for za, zb in zip(zs, zs[1:]):
        zm = (za + zb) / 2
        hs = sorted([(h[0], h[1]) for h in holes if h[2] <= zm <= h[3]])
        u = u0
        for a, b in hs:
            if a > u:
                out.append((u, a, za, zb))
            u = max(u, b)
        if u < u1:
            out.append((u, u1, za, zb))
    return out


def runs(A, t, out, L, step=0.75, ignore=()):
    """Split a wall edge into runs of equal 'covered-to' height (neighbouring mass in front of the face)."""
    n = max(1, int(L / step))
    cov = []
    for i in range(n):
        uc = (i + 0.5) * L / n
        p = A + t * uc + out * 0.6
        cov.append(covered((p.x, p.y), ignore))
    res = []
    for i, c in enumerate(cov):
        u0, u1 = i * L / n, (i + 1) * L / n
        if res and abs(res[-1][2] - c) < 1e-6:
            res[-1][1] = u1
        else:
            res.append([u0, u1, c])
    return res


def facade(mb, A, B, z_top, fam, openings_extra=(), skip_bay=lambda i, u: False, mat=None, piers=True,
           wall_mat=None, bands=(), z_bottom=0.0, ignore=(), gaps=(), gaps_z=8.0, skip_row=lambda uc, lab: False):
    """Exterior wall from A to B (counter-clockwise polygon edge => outward is to the right of A->B).
    gaps: (u0, u1) spans along the wall with no piers, and no bands below gaps_z (entrance surrounds)."""
    A, B = Vector(A), Vector(B)
    d = B - A
    L = d.length
    if L < 0.4:
        return
    t = d / L
    out = Vector((t.y, -t.x))
    wm = wall_mat or fam["mat"]
    holes = []
    if fam is not None:
        centers, pitch = bays(L, fam)
        for i, uc in enumerate(centers):
            if skip_bay(i, uc):
                continue
            for (lab, za, zb, w, nm, tr) in fam["rows"]:
                if zb > z_top - 0.4 or skip_row(uc, lab):
                    continue
                holes.append((uc - w / 2, uc + w / 2, za, zb, nm, tr))
    for o in openings_extra:
        holes.append(o)
    for (u0, u1, cov) in runs(A, t, out, L, ignore=ignore):
        zb0 = max(z_bottom, cov)
        if zb0 >= z_top - 1e-3:
            continue
        hh = [h for h in holes if h[0] >= u0 - 1e-3 and h[1] <= u1 + 1e-3 and h[2] >= zb0 - 1e-6]
        for (a, b, za, zb) in rect_fill(u0, u1, zb0, z_top, [h[:4] for h in hh]):
            mb.box(wm, A + t * a, t, -out, b - a, WALL_T, za, zb)
        for h in hh:
            if len(h) > 6 and h[6] == "void":
                continue
            window(mb, A, t, out, h[0], h[1], h[2], h[3], h[4], h[5], glass=h[6] if len(h) > 6 else "glass")
        if fam is not None and piers:
            pw, pp, pz0, pz1 = fam["pier"]
            centers, pitch = bays(L, fam)
            edges = [c - pitch / 2 for c in centers] + ([centers[-1] + pitch / 2] if centers else [])
            for ue in edges:
                if any(g0 - pw / 2 <= ue <= g1 + pw / 2 for g0, g1 in gaps):
                    continue
                if u0 + pw / 2 <= ue <= u1 - pw / 2:
                    z0 = max(pz0, zb0)
                    z1 = min(pz1, z_top)
                    if z1 > z0:
                        mb.box(wm, A + t * (ue - pw / 2), t, out, pw, pp, z0, z1)
        for (bz0, bz1, proj, bmat) in bands:
            if bz0 >= zb0 and bz1 <= z_top + 0.01:
                segs = [(u0, u1)]
                for g0, g1 in gaps:  # bands stop at entrance surrounds
                    if bz0 < gaps_z:
                        segs = [s for a, b in segs for s in ((a, min(b, g0)), (max(a, g1), b)) if s[1] - s[0] > 0.01]
                for a, b in segs:
                    mb.box(bmat, A + t * a, t, out, b - a, proj, bz0, bz1)


# ---------------------------------------------------------------- roofs
def inset_poly(poly, d):
    """Offset each edge of a convex CCW polygon inward by d[i] and intersect neighbouring lines."""
    n = len(poly)
    P = [Vector(p) for p in poly]
    lines = []
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        t = (b - a).normalized()
        nin = Vector((-t.y, t.x))
        lines.append((a + nin * d[i], t))
    out = []
    for i in range(n):
        (p1, t1), (p2, t2) = lines[i - 1], lines[i]
        den = t1.x * t2.y - t1.y * t2.x
        if abs(den) < 1e-9:
            out.append(p2)
            continue
        s = ((p2.x - p1.x) * t2.y - (p2.y - p1.y) * t2.x) / den
        out.append(p1 + t1 * s)
    return out


def ring_between(mb, mat, outer, zo, inner, zi):
    n = len(outer)
    for i in range(n):
        a, b = outer[i], outer[(i + 1) % n]
        c, d = inner[(i + 1) % n], inner[i]
        q = [Vector((a.x, a.y, zo)), Vector((b.x, b.y, zo)), Vector((c.x, c.y, zi)), Vector((d.x, d.y, zi))]
        if (Vector(q[1]) - Vector(q[0])).length < 1e-4 and (Vector(q[2]) - Vector(q[3])).length < 1e-4:
            continue
        mb.poly(mat, q)


def flat(mb, mat, poly, z, down=False):
    P = [Vector((p[0], p[1], z)) for p in poly]
    mb.poly(mat, P[::-1] if down else P)


def eave_fascia(mb, poly, z, depth=0.35, mat="metal_dark", over=0.0):
    n = len(poly)
    P = [Vector(p) for p in poly]
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        mb.poly(mat, [Vector((a.x, a.y, z - depth)), Vector((b.x, b.y, z - depth)), Vector((b.x, b.y, z)), Vector((a.x, a.y, z))])
    # soffit
    inner = inset_poly(poly, [over] * n) if over > 0 else None
    if inner:
        for i in range(n):
            a, b, c, d = P[i], P[(i + 1) % n], inner[(i + 1) % n], inner[i]
            mb.poly(mat, [Vector((a.x, a.y, z - depth)), Vector((d.x, d.y, z - depth)), Vector((c.x, c.y, z - depth)), Vector((b.x, b.y, z - depth))])


def hip_roof(mb, poly, z_eave, ridge_d, z_ridge, roof_mat, top_mat=None, over=0.45, well=None, fascia="metal_dark"):
    """Hipped / truncated-hip / hipped-ring roof on a convex quad.
    ridge_d: per-edge inset of the crest polyline; well=(per-edge inset, z_inner_eave, z_floor) for a light well."""
    poly = ccw([Vector(p) for p in poly])
    n = len(poly)
    ridge_d = per_edge(poly, ridge_d)
    outer = inset_poly(poly, [-over] * n)
    crest = inset_poly(poly, ridge_d)
    # slope rises z_eave->z_ridge between eave line (wall face + overhang) and crest
    pos = [x for x in ridge_d if x > 0.3]
    ze = z_eave - over * (z_ridge - z_eave) / max(0.5, min(pos))
    ring_between(mb, roof_mat, outer, ze, crest, z_ridge)
    eave_fascia(mb, outer, ze, over=over, mat=fascia)
    if well is None:
        if top_mat:
            flat(mb, top_mat, crest, z_ridge)
        return crest
    wd, zi, zf = well
    inner = inset_poly(poly, per_edge(poly, wd))
    ring_between(mb, roof_mat, crest, z_ridge, inner, zi)
    for i in range(n):
        a, b = inner[i], inner[(i + 1) % n]
        mb.poly("brick_gw", [Vector((b.x, b.y, zf)), Vector((a.x, a.y, zf)), Vector((a.x, a.y, zi)), Vector((b.x, b.y, zi))])
    flat(mb, top_mat or "memb_white", inner, zf)
    return crest


def flat_parapet(mb, poly, z_roof, z_par, roof_mat, coping="stone", t=0.3):
    inner = inset_poly(poly, [t] * len(poly))
    flat(mb, roof_mat, [(p.x, p.y) for p in inner], z_roof)
    n = len(poly)
    P = [Vector(p) for p in poly]
    for i in range(n):
        a, b = inner[i], inner[(i + 1) % n]
        mb.poly("brick_old" if coping == "stone" else "brick_gw",
                [Vector((b.x, b.y, z_roof)), Vector((a.x, a.y, z_roof)), Vector((a.x, a.y, z_par)), Vector((b.x, b.y, z_par))])
        # coping slab on top of the wall
        oa, ob = P[i], P[(i + 1) % n]
        mb.poly(coping, [Vector((oa.x, oa.y, z_par + 0.08)), Vector((ob.x, ob.y, z_par + 0.08)),
                         Vector((b.x, b.y, z_par + 0.08)), Vector((a.x, a.y, z_par + 0.08))])
        tt = (ob - oa).normalized()
        nn = Vector((tt.y, -tt.x))
        mb.box(coping, oa + nn * 0.05, tt, -nn, (ob - oa).length, 0.1, z_par, z_par + 0.08)


def octa(mb, mat, C, t, out, zc, r, d0, d1):
    """Octagonal prism on a wall face: centre C (wall plane), radius r, from d0 to d1 in front of the wall."""
    pts = [(r * math.cos(math.radians(22.5 + 45 * i)), r * math.sin(math.radians(22.5 + 45 * i))) for i in range(8)]
    P = lambda x, z, d: Vector(((C + t * x + out * d).x, (C + t * x + out * d).y, zc + z))
    front = [P(x, z, d1) for x, z in pts]
    mb.poly(mat, front[::-1])
    for i in range(8):
        (x0, z0), (x1, z1) = pts[i], pts[(i + 1) % 8]
        mb.poly(mat, [P(x0, z0, d0), P(x0, z0, d1), P(x1, z1, d1), P(x1, z1, d0)])


def cyl(mb, mat, c, r, z0, z1, n=14, cap=True):
    pts = [Vector((c[0] + r * math.cos(2 * math.pi * i / n), c[1] + r * math.sin(2 * math.pi * i / n))) for i in range(n)]
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        mb.poly(mat, [Vector((a.x, a.y, z0)), Vector((b.x, b.y, z0)), Vector((b.x, b.y, z1)), Vector((a.x, a.y, z1))])
    if cap:
        mb.poly(mat, [Vector((p.x, p.y, z1)) for p in pts])


# ---------------------------------------------------------------- 1932 north wing
def build_1932(mb):
    poly = VOL["w1932"]  # [uv(0,0), uv(69.73,0), uv(69.73,19.55), uv(0,19.55)]
    fam = FAM["old"]
    L = 69.73
    # pavilion = bays 3+4 from the NE end (u 50.58..57.56), centred u 54.07
    pc = 54.07
    old_bands = [(0.0, 0.3, 0.06, "stone"), (2.65, 3.3, 0.2, "stone"), (15.45, 15.8, 0.10, "brick_old"),
                 (15.8, 16.2, 0.32, "stone")]

    # NW (mall) facade: walk from NE corner to SW corner so the outward normal faces the mall.
    A, B = Vector(uv(L, 0)), Vector(uv(0, 0))
    t = (B - A).normalized()
    out = Vector((t.y, -t.x))
    s_pc = L - pc  # pavilion centre measured from A

    def skip(i, uc):
        return abs(uc - s_pc) < 3.5

    extra = []
    for side in (-1, 1):  # narrow pavilion windows flanking the portal
        c = s_pc + side * 2.85
        for (lab, za, zb, w, nm, tr) in fam["rows"]:
            extra.append((c - 0.33, c + 0.33, za, zb, 0, tr))
    for k in (-0.62, 0.0, 0.62):  # triple short windows above the crest (M01, 2015 photo)
        extra.append((s_pc + k - 0.22, s_pc + k + 0.22, 13.45, 15.1, 0, None))
    extra.append((s_pc - 1.35, s_pc + 1.35, 0.0, 6.72, 0, None, "void"))  # portal opening (built separately)
    facade(mb, A, B, 16.2, fam, openings_extra=extra, skip_bay=skip, bands=old_bands,
           gaps=[(s_pc - 2.4, s_pc + 2.4)], gaps_z=8.0)
    # pavilion edges: brick pilasters outside the narrow flanking windows (2015 photo, M01)
    for (a, b) in ((s_pc - 3.49, s_pc - 3.22), (s_pc + 3.22, s_pc + 3.49)):
        mb.box("brick_old", A + t * a, t, out, b - a, 0.18, 3.3, 15.45)
    old_portal(mb, A + t * s_pc, t, out)
    # crest above the portal: octagonal carved stone panel (M01 close view), raised inner octagon and boss
    C = A + t * s_pc
    octa(mb, "stone_old", C, t, out, 10.7, 0.78, 0.0, 0.16)
    octa(mb, "stone_old", C, t, out, 10.7, 0.55, 0.16, 0.24)
    octa(mb, "stone", C, t, out, 10.7, 0.2, 0.24, 0.3)
    # herringbone spandrel panels between floors 1 and 2, framed panels under floor-1 sills (2015 photo)
    centers, pitch = bays(L, fam)
    for i, uc in enumerate(centers):
        if skip(i, uc):
            continue
        mb.box("brick_pat", A + t * (uc - 0.85), t, out, 1.7, 0.03, 7.85, 8.85)
        mb.box("stone", A + t * (uc - 0.95), t, out, 1.9, 0.06, 7.75, 7.85)
        mb.box("brick_old", A + t * (uc - 0.8), t, out, 1.6, 0.04, 3.55, 3.6)
        mb.box("brick_old", A + t * (uc - 0.8), t, out, 1.6, 0.04, 4.15, 4.2)
    # copper downpipes (M01 left of the pavilion, 2015 photo)
    for uu in (s_pc - 3.75, s_pc + 3.75, 2.2, L - 2.2):
        mb.box("copper", A + t * (uu - 0.08) + out * 0.05, t, out, 0.16, 0.14, 0.0, 15.6)
    # NE end (u = L): 4 bays (2015 NE-corner photo: three bays visible near the corner, the rest behind a tree)
    facade(mb, uv(L, 19.55), uv(L, 0), 16.2, dict(fam, pitch=4.0), bands=old_bands)
    A2, B2 = Vector(uv(L, 19.55)), Vector(uv(L, 0))
    t2 = (B2 - A2).normalized()
    o2 = Vector((t2.y, -t2.x))
    for uc in bays(19.55, dict(fam, pitch=4.0))[0]:
        mb.box("brick_pat", A2 + t2 * (uc - 0.85), t2, o2, 1.7, 0.03, 7.85, 8.85)
        mb.box("stone", A2 + t2 * (uc - 0.95), t2, o2, 1.9, 0.06, 7.75, 7.85)
    # SE face (court side): same family where it rises above neighbours
    facade(mb, uv(0, 19.55), uv(L, 19.55), 16.2, fam, bands=old_bands)
    # SW end (u = 0): mostly behind Gatewood; the exposed 2.3 m strip carries one window column (M02, M12)
    sw_ops = [(0.55, 1.75, za, zb, 1, tr) for (lab, za, zb, w, nm, tr) in fam["rows"]]
    facade(mb, uv(0, 0), uv(0, 19.55), 16.2, None, openings_extra=sw_ops, wall_mat="brick_old", bands=old_bands)
    # roof: truncated hip, eave 16.2, crest 19.0 (LiDAR), equal 6.0 m slope bands with 45-degree hips (user
    # direction 2026-10-30), flat crown membrane at the crest height, terracotta vents
    rp = [Vector(p) for p in poly]
    crest = hip_roof(mb, rp, 16.25, [6.0] * 4, 19.0, "tile_old", "memb_dark", over=0.5, fascia="copper")
    # flat-roofed extension of the crown toward the 1929 wing and a brick stair/lift box at the junction
    # (LiDAR 19.3-19.8 at u 32-48, v 13.5-23; dark flat area on the M10/M13 aerials)
    q = [uv(32.0, 12.4), uv(47.3, 12.4), uv(47.3, 19.6), uv(32.0, 19.6)]
    for i in range(4):
        facade(mb, q[i], q[(i + 1) % 4], 19.35, None, wall_mat="brick_old", z_bottom=16.2)
    flat(mb, "memb_dark", q, 19.35)
    coping(mb, q, 19.45)
    q = [uv(42.0, 19.6), uv(47.3, 19.6), uv(47.3, 23.6), uv(42.0, 23.6)]
    for i in range(4):
        facade(mb, q[i], q[(i + 1) % 4], 19.8, None, wall_mat="brick_old", z_bottom=11.7)
    flat(mb, "memb_dark", q, 19.8)
    coping(mb, q, 19.9)
    for u in (11.0, 23.0, 37.0, 49.5, 55.5):
        c = uv(u, 10.6)
        cyl(mb, "vent", c, 0.42, 18.95, 19.75)
        cyl(mb, "vent", c, 0.55, 19.75, 19.9)


def old_portal(mb, C, t, out):
    """Historic 1932 entrance (M01, M11, 2015 NE-corner photo): broad carved limestone arch, gridded fanlight,
    engraved name panel, rectangular transom over paired glazed doors."""
    inw = -out
    r_in, r_out = 1.35, 2.3
    zs = 5.35  # spring line
    depth = 0.55
    # jambs (stone blocks, slightly stepped)
    for side in (-1, 1):
        a = C + t * (side * r_in) if side > 0 else C + t * (-r_out)
        mb.box("stone_old", a, t, out, r_out - r_in, depth, 0.0, zs)
        mb.box("stone_old", (C + t * (side * (r_out - 0.15)) if side > 0 else C + t * (-r_out - 0.12)), t, out,
               0.27, depth + 0.1, 0.0, 0.9)  # plinth
        # carved spring blocks
        mb.box("stone", (C + t * (r_in - 0.05)) if side > 0 else (C + t * (-r_out + 0.0)), t, out,
               r_out - r_in + 0.05, depth + 0.08, zs - 0.55, zs)
    # arch ring (segmented solid)
    n = 18
    for i in range(n):
        a0 = math.pi * i / n
        a1 = math.pi * (i + 1) / n
        p = []
        for (r, a) in ((r_in, a0), (r_out, a0), (r_out, a1), (r_in, a1)):
            p.append((C + t * (r * math.cos(a)), zs + r * math.sin(a)))
        for dd, mat in ((0.0, "stone_old"),):
            q_front = [Vector((pp.x + out.x * depth, pp.y + out.y * depth, z)) for pp, z in p]
            q_back = [Vector((pp.x, pp.y, z)) for pp, z in p]
            mb.poly(mat, q_front[::-1])
            for k in range(4):
                a_, b_ = q_front[k], q_front[(k + 1) % 4]
                c_, d_ = q_back[(k + 1) % 4], q_back[k]
                mb.poly(mat, [a_, d_, c_, b_])
    # inner carved band (second, thinner ring proud of the first)
    for i in range(n):
        a0 = math.pi * i / n
        a1 = math.pi * (i + 1) / n
        p = [(C + t * (r * math.cos(a)), zs + r * math.sin(a)) for (r, a) in ((r_in + 0.32, a0), (r_in + 0.62, a0), (r_in + 0.62, a1), (r_in + 0.32, a1))]
        q = [Vector((pp.x + out.x * (depth + 0.07), pp.y + out.y * (depth + 0.07), z)) for pp, z in p]
        mb.poly("stone", q[::-1])
    # keystone field
    mb.box("stone", C - t * 0.32, t, out, 0.64, depth + 0.12, zs + r_in - 0.1, zs + r_out + 0.12)
    # recessed opening: doors, transom, name panel, fanlight
    rec = 0.45
    D = C + inw * rec
    mb.box("frame", D - t * r_in, t, inw, 2 * r_in, 0.08, 0.0, 0.12)
    for (u0, u1) in ((-1.0, -0.03), (0.03, 1.0)):
        window(mb, D, t, out, u0, u1, 0.12, 3.1, 0, 0.5, inset=0.0, glass="door_glass")
    window(mb, D, t, out, -1.0, 1.0, 3.2, 4.45, 1, None, inset=0.0, glass="door_glass")
    for side in (-1, 1):  # stone frame between recess edge and door/transom
        mb.box("stone_old", D + (t * 1.0 if side > 0 else -t * r_in), t, inw, r_in - 1.0, 0.1, 0.0, 4.55)
    mb.box("stone", D - t * r_in + out * 0.02, t, inw, 2 * r_in, 0.1, 4.55, zs)  # engraved name panel
    # fanlight: half-disc glass with grid
    m = 14
    fan = [Vector((D.x + t.x * (r_in * math.cos(math.pi * i / m)), D.y + t.y * (r_in * math.cos(math.pi * i / m)),
                   zs + r_in * math.sin(math.pi * i / m))) for i in range(m + 1)]
    mb.poly("door_glass", fan)
    for k in (-0.6, -0.2, 0.2, 0.6):
        hgt = math.sqrt(max(0.0, r_in * r_in - (k * r_in) ** 2))
        mb.box("frame", D + t * (k * r_in - 0.025) + out * 0.03, t, inw, 0.05, 0.05, zs, zs + hgt)
    for zz in (0.35, 0.7):
        w = math.sqrt(max(0.0, 1 - zz * zz)) * r_in
        mb.box("frame", D - t * w + out * 0.03, t, inw, 2 * w, 0.05, zs + zz * r_in, zs + zz * r_in + 0.05)
    # jamb reveals and arch intrados through the 0.45 m recess
    mb.box("stone_old", C - t * r_in, t, inw, 0.08, rec, 0.0, zs)
    mb.box("stone_old", C + t * (r_in - 0.08), t, inw, 0.08, rec, 0.0, zs)
    for i in range(n):
        a0, a1 = math.pi * i / n, math.pi * (i + 1) / n
        p0 = C + t * (r_in * math.cos(a0))
        p1 = C + t * (r_in * math.cos(a1))
        z0, z1 = zs + r_in * math.sin(a0), zs + r_in * math.sin(a1)
        q0, q1 = p0 + inw * rec, p1 + inw * rec
        mb.poly("stone_old", [Vector((p0.x, p0.y, z0)), Vector((q0.x, q0.y, z0)), Vector((q1.x, q1.y, z1)), Vector((p1.x, p1.y, z1))])
    # stone filling the corners between the semicircle and the rectangular wall void
    zt = zs + r_in + 0.02
    arc = [C + t * (r_in * math.cos(math.pi * i / n)) for i in range(n + 1)]
    pts = [Vector((C.x - t.x * r_in, C.y - t.y * r_in, zs)), Vector((C.x - t.x * r_in, C.y - t.y * r_in, zt)),
           Vector((C.x + t.x * r_in, C.y + t.y * r_in, zt)), Vector((C.x + t.x * r_in, C.y + t.y * r_in, zs))]
    pts += [Vector((pp.x, pp.y, zs + r_in * math.sin(math.pi * i / n))) for i, pp in enumerate(arc)][1:-1]
    pts = [pp + Vector((out.x * 0.002, out.y * 0.002, 0)) for pp in pts]
    mb.poly("stone_old", pts[::-1])
    # carved rosettes on the ring face (M01 shows foliate panels at the haunches and crown)
    for ang in (35, 70, 110, 145):
        a = math.radians(ang)
        rm = (r_in + r_out) / 2
        cc = C + t * (rm * math.cos(a))
        mb.box("stone", cc - t * 0.18, t, out, 0.36, depth + 0.09, zs + rm * math.sin(a) - 0.18, zs + rm * math.sin(a) + 0.18)


# ---------------------------------------------------------------- Gatewood
GW_BANDS16 = [(0.0, 0.6, 0.06, "stone"), (4.6, 4.9, 0.10, "stone"), (10.15, 10.32, 0.08, "stone")]
GW_BANDS20 = [(0.0, 0.6, 0.06, "stone"), (4.6, 4.9, 0.10, "stone"), (10.15, 10.32, 0.08, "stone"), (17.4, 17.6, 0.16, "stone")]


def build_g1(mb):
    """Gatewood mall wing: NW face uses the GIS pilaster rhythm (piers at v=2.30, bays at v=2.50)."""
    fam = FAM["gw16"]
    z = 16.0
    rows = fam["rows"]

    def bay_windows(u0, u1, rows_sel=(0, 1, 2)):
        c = (u0 + u1) / 2
        o = []
        for k in rows_sel:
            lab, za, zb, w, nm, tr = rows[k]
            o.append((c - w / 2, c + w / 2, za, zb, nm, tr))
        return o

    # segments along the NW face in u (SW -> NE), with their v offset
    segs = [(-28.61, -26.09, 2.30, "corner"), (-26.09, -25.87, 2.50, None), (-25.87, -20.91, 3.82, "portal"),
            (-20.91, -20.71, 2.50, None), (-20.71, -18.27, 2.30, "pier"), (-18.27, -16.04, 2.50, "bay"),
            (-16.04, -15.02, 2.30, None), (-15.02, -12.79, 2.50, "bay"), (-12.79, -11.77, 2.30, None),
            (-11.77, -9.54, 2.50, "bay"), (-9.54, -8.53, 2.30, None), (-8.53, -6.29, 2.50, "bay"),
            (-6.29, -3.76, 2.30, "pier")]
    # facade is walked NE -> SW so the outward normal faces the mall: reverse each segment
    for (u0, u1, v, kind) in segs:
        A, B = uv(u1, v), uv(u0, v)
        L = u1 - u0
        if kind == "portal":
            gw_portal(mb, uv(u1, 2.30), uv(u0, 2.30), v)
            continue
        ex = []
        if kind == "bay":
            ex = [(o[0] - u0, o[1] - u0, *o[2:]) for o in bay_windows(u0, u1)]
            ex = [(L - b, L - a, *rest) for (a, b, *rest) in ex]
        elif kind == "corner":
            mb.box("stone", A + (B - A).normalized() * 0.85 + (Vector((-(B - A).y, (B - A).x)).normalized() * -0.05),
                   (B - A).normalized(), Vector((-(B - A).y, (B - A).x)).normalized() * -1, 0.8, 0.06, 0.7, 1.5)  # 2011 stone
        facade(mb, A, B, z, None, openings_extra=ex, wall_mat="brick_gw", ignore=("g1",),
               bands=[(0.0, 0.6, 0.06, "stone"), (4.6, 4.9, 0.10, "stone"), (10.15, 10.32, 0.08, "stone")])
        # side returns between the 2.30 and 2.50 planes
    for u in (-26.09, -20.71, -18.27, -16.04, -15.02, -12.79, -11.77, -9.54, -8.53, -6.29):
        a = uv(u, 2.30)
        mb.box("brick_gw", a, V2, U2, 0.2, 0.001, 0.0, 14.8)
    # stone blocks on the piers at the ground-floor window heads (commons 2024 photo)
    for (u0, u1, v, kind) in segs:
        if v == 2.30 and kind in (None, "pier"):
            c = (u0 + u1) / 2
            mb.box("stone", uv(c - 0.5, v - 0.14), U2, V2, 1.0, 0.34, 3.85, 4.35)
    # NE end (u -3.76, above the low connector), SE and SW faces
    facade(mb, uv(-3.76, 2.30), uv(-3.76, 14.30), z, FAM["gw16"], bands=GW_BANDS16, ignore=("g1",))
    facade(mb, uv(-28.61, 14.30), uv(-3.76, 14.30), z, FAM["gw16"], bands=GW_BANDS16)
    facade(mb, uv(-28.61, 2.30), uv(-28.61, 14.30), z, FAM["gw16"], bands=GW_BANDS16)
    # roof: eaves 16.0, ridge 19.0 on the centre line (LiDAR); equal 6.0 m bands give 45-degree hips at both ends
    A, B = Vector(uv(-3.76, 2.30)), Vector(uv(-28.61, 2.30))
    q = [Vector(uv(-28.61, 2.30)), Vector(uv(-3.76, 2.30)), Vector(uv(-3.76, 14.30)), Vector(uv(-28.61, 14.30))]
    hip_roof(mb, q, 16.0, [6.0] * 4, 19.0, "tile_gw", "tile_gw", over=0.6)


def gw_portal(mb, A, B, v_door):
    """Gatewood portal bay (M02/M03/M12), walked NE -> SW: limestone arch (square piers with banding, spring cap,
    lintel, voussoir ring, projecting keystone, brick tympanum) over a recessed glazed entry, a glazed side entry
    SW of the arch, a continuous stone sill and two windows on each upper floor."""
    A, B = Vector(A), Vector(B)
    L = (B - A).length
    t = (B - A) / L
    out = Vector((t.y, -t.x))
    inw = -out
    rec = v_door - 2.30
    La = 3.7                   # arch part (NE); the rest is the side entry
    pw = 0.62
    zs = 3.7
    r_in, r_out = La / 2 - pw, La / 2 - 0.02
    zc = zs + 0.28
    ztop = zc + r_out + 0.25
    D = A + inw * rec
    # recess: back wall with entry glazing, side returns, soffit
    for a_ in (0.0, L - 0.001):
        mb.box("brick_gw", A + t * a_, t, inw, 0.001, rec, 0.0, 4.2)
    mb.box("brick_gw", D, t, inw, L, 0.3, 4.2, ztop)
    window(mb, D, t, out, pw + 0.1, La - pw - 0.1, 0.06, 3.6, 2, 0.72, inset=0.05, glass="door_glass")
    mb.box("brick_gw", D, t, inw, pw + 0.1, 0.3, 0.0, 4.2)
    mb.box("brick_gw", D + t * (La - pw - 0.1), t, inw, pw + 0.2, 0.3, 0.0, 4.2)
    window(mb, D, t, out, La + 0.1, L - 0.1, 0.06, 4.0, 1, 0.72, inset=0.05, glass="door_glass")  # side entry
    mb.box("stone", A, t, inw, L, rec, 4.2, 4.32)
    # piers
    for a_ in (0.0, La - pw):
        mb.box("stone", A + t * a_, t, out, pw, 0.5, 0.0, zs)
        mb.box("stone", A + t * (a_ - 0.05), t, out, pw + 0.1, 0.58, 0.0, 0.45)
        mb.box("stone", A + t * (a_ - 0.07), t, out, pw + 0.14, 0.62, zs, zs + 0.28)
        for zb_ in (1.4, 2.5):
            mb.box("stone", A + t * (a_ - 0.03), t, out, pw + 0.06, 0.55, zb_, zb_ + 0.1)
    mb.box("stone", A + t * pw, t, out, La - 2 * pw, 0.42, zs, zs + 0.4)  # lintel
    C = A + t * (La / 2)
    n = 16
    for i in range(n):
        a0, a1 = math.pi * i / n, math.pi * (i + 1) / n
        p = [(C + t * (r * math.cos(a)), zc + r * math.sin(a)) for (r, a) in ((r_in, a0), (r_out, a0), (r_out, a1), (r_in, a1))]
        qf = [Vector((pp.x + out.x * 0.48, pp.y + out.y * 0.48, z)) for pp, z in p]
        qb = [Vector((pp.x, pp.y, z)) for pp, z in p]
        mb.poly("stone", qf[::-1])
        for k in range(4):
            mb.poly("stone", [qf[k], qb[k], qb[(k + 1) % 4], qf[(k + 1) % 4]])
    mb.box("stone", C - t * 0.3, t, out, 0.6, 0.62, zc + r_in - 0.12, zc + r_out + 0.2)  # keystone
    tym = [Vector((C.x + t.x * r_in * math.cos(math.pi * i / n) + out.x * 0.1,
                   C.y + t.y * r_in * math.cos(math.pi * i / n) + out.y * 0.1, zc + r_in * math.sin(math.pi * i / n)))
           for i in range(n + 1)]
    mb.poly("brick_gw", tym[::-1])
    mb.box("brick_gw", C - t * r_in, t, out, 2 * r_in, 0.1, zs + 0.4, zc)
    # front wall: spandrels beside the ring, brick over the side entry, then the two upper floors
    spand = [Vector((A.x, A.y, zc)), Vector((A.x, A.y, ztop)), Vector(((A + t * La).x, (A + t * La).y, ztop)),
             Vector(((A + t * La).x, (A + t * La).y, zc))]
    spand += [Vector(((C + t * (r_out * math.cos(math.pi * i / n))).x, (C + t * (r_out * math.cos(math.pi * i / n))).y,
                      zc + r_out * math.sin(math.pi * i / n))) for i in range(1, n)]
    mb.poly("brick_gw", spand[::-1])
    mb.box("brick_gw", A + t * La, t, inw, L - La, WALL_T, 4.2, ztop)
    c1, c2 = L / 2 - 1.18, L / 2 + 1.18
    holes = [(c1 - 0.75, c1 + 0.75, 6.75, 9.4), (c2 - 0.75, c2 + 0.75, 6.75, 9.4),
             (c1 - 0.7, c1 + 0.7, 10.6, 13.0), (c2 - 0.7, c2 + 0.7, 10.6, 13.0)]
    for (a_, b_, za, zb) in rect_fill(0.0, L, ztop, 16.0, holes):
        mb.box("brick_gw", A + t * a_, t, inw, b_ - a_, WALL_T, za, zb)
    for (a_, b_, za, zb) in holes:
        window(mb, A, t, out, a_, b_, za, zb, 2 if zb < 10 else 1, 0.75 if zb < 10 else None)
    mb.box("stone", A + t * 0.05 + out * 0.04, t, inw, L - 0.1, 0.3, 6.45, 6.66)   # continuous floor-2 sill
    mb.box("stone", A + t * 0.0, t, out, L, 0.1, 10.15, 10.32)


def up(mb, mat, pts):
    """Polygon with its normal turned upward (roof slopes and caps)."""
    P = [Vector(p) for p in pts]
    nz = sum(P[i].x * P[(i + 1) % len(P)].y - P[(i + 1) % len(P)].x * P[i].y for i in range(len(P)))
    mb.poly(mat, P if nz > 0 else P[::-1])


def subtract_prism(mb, mats, H, z_min):
    """Cut the plan region of convex CCW polygon H out of existing faces of `mats` that rise above z_min."""
    H = [Vector(p) for p in H]

    def side(p, a, b):
        return (b.x - a.x) * (p.y - a.y) - (b.y - a.y) * (p.x - a.x)

    def split(poly, a, b):
        ins, outs = [], []
        for i in range(len(poly)):
            p, q = poly[i], poly[(i + 1) % len(poly)]
            sp, sq = side(p, a, b), side(q, a, b)
            (ins if sp >= 0 else outs).append(p)
            if (sp >= 0) != (sq >= 0):
                x = p + (q - p) * (sp / (sp - sq))
                ins.append(x)
                outs.append(x)
        return ins, outs

    for mat in mats:
        keep = []
        for poly in mb.parts.get(mat, []):
            if max(p.z for p in poly) <= z_min:
                keep.append(poly)
                continue
            rest = poly
            for i in range(len(H)):
                rest, out = split(rest, H[i], H[(i + 1) % len(H)])
                if len(out) >= 3:
                    keep.append(out)
                if len(rest) < 3:
                    break
        mb.parts[mat] = keep


def roof_g2(mb, P):
    """West-wing roof (user review of r3 against the aerial): equal 5.5 m hip bands on the west and south sides rising
    from the 15.8 eave to a 19.2 rim. The sunken flat (17.8) runs east to the courtyard block's wall and north to a
    thin rim on the north wall, and its north-west corner is cut at 45 degrees (parallel to the 1932 bar) where the
    mall wing's roof meets it. P is the CCW quad [SW, SE, NE, NW]."""
    band, z_e, z_c, z_f, over, rim, cut = 5.5, 15.8, 19.2, 17.8, 0.55, 0.3, 3.2
    P = [Vector(p) for p in P]
    ze = z_e - over * (z_c - z_e) / band
    o_sw, o_se, o_ne, o_nw = inset_poly(P, [-over, 0.0, 0.0, -over])  # eaves on S and W only
    h_sw, h_se, h_ne, h_nw = inset_poly(P, [band, 0.0, rim, band])
    h_w = h_nw + (h_sw - h_nw).normalized() * cut
    t = (h_nw - h_ne).normalized()
    den = U2.x * t.y - U2.y * t.x
    h_n = h_w + U2 * (((h_ne.x - h_w.x) * t.y - (h_ne.y - h_w.y) * t.x) / den)
    r_n = P[2] + (P[3] - P[2]).normalized() * (h_n - P[2]).dot((P[3] - P[2]).normalized())
    H = [h_sw, h_se, h_ne, h_n, h_w]
    subtract_prism(mb, ("tile_gw", "metal_dark"), H, z_f + 0.01)  # mall-wing roof faces inside the well
    V3 = lambda p, z: Vector((p.x, p.y, z))
    up(mb, "tile_gw", [V3(o_sw, ze), V3(o_se, ze), V3(h_se, z_c), V3(h_sw, z_c)])            # south band
    up(mb, "tile_gw", [V3(o_nw, ze), V3(o_sw, ze), V3(h_sw, z_c), V3(h_w, z_c)])             # west band
    up(mb, "tile_gw", [V3(o_nw, ze), V3(h_w, z_c), V3(h_n, z_c)])                            # NW hip at the cut
    up(mb, "tile_gw", [V3(o_nw, ze), V3(h_n, z_c), V3(r_n, z_c)])
    mb.poly("brick_gw", [V3(r_n, z_e), V3(P[3], z_e), V3(o_nw, ze), V3(r_n, z_c)])           # north gable under it
    mb.poly("brick_gw", [V3(P[2], z_e), V3(r_n, z_e), V3(r_n, z_c), V3(P[2], z_c)])          # north rim wall
    up(mb, "metal_dark", [V3(P[2], z_c), V3(r_n, z_c), V3(h_n, z_c), V3(h_ne, z_c)])         # rim cap
    for i in range(5):
        a, b = H[i], H[(i + 1) % 5]
        if i != 1:  # the east side is the courtyard block's wall
            mb.poly("brick_gw", [V3(b, z_f), V3(a, z_f), V3(a, z_c), V3(b, z_c)])
    flat(mb, "memb_white", H, z_f)
    for (a, b, wa, wb) in ((o_sw, o_se, P[0], P[1]), (o_nw, o_sw, P[3], P[0])):  # fascia and soffit, S and W
        mb.poly("metal_dark", [V3(a, ze - 0.35), V3(b, ze - 0.35), V3(b, ze), V3(a, ze)])
        mb.poly("metal_dark", [V3(a, ze - 0.35), V3(wa, ze - 0.35), V3(wb, ze - 0.35), V3(b, ze - 0.35)])


def build_quad_block(mb, poly, z, fam, bands, roof):
    P = ccw([tuple(p) for p in poly])
    for i in range(len(P)):
        facade(mb, P[i], P[(i + 1) % len(P)], z, fam, bands=bands)
    roof([Vector(p) for p in P])


def build_gatewood(mb):
    build_g1(mb)
    # west wing: GIS north-south west wall, other walls on the courtyard block's 45-degree frame; eave 15.8
    g2 = ccw([tuple(p) for p in VOL["g2_west"]])
    build_quad_block(mb, g2, 15.8, FAM["gw16"], GW_BANDS16, lambda P: roof_g2(mb, P))
    # courtyard block: rectangle at 45 deg to the 1932 bar, GIS south entrance recess, eave 20.0, equal 6.5 m hip
    # bands rising straight to the 23.0 light-well rim, sunken well floor 17.8
    g3 = ccw([tuple(p) for p in VOL["g3_court"]])
    S = [Vector(p) for p in VOL["g3_south"]]
    fam = FAM["gw20"]
    facade(mb, S[0], S[1], 20.0, fam, bands=GW_BANDS20, ignore=("g3",))
    facade(mb, S[1], S[2], 20.0, None, wall_mat="brick_gw", bands=GW_BANDS20, ignore=("g3",))
    # recessed south entrance: storefront glazing across the recess on the ground floor
    rec_ops = [(0.5, 6.9, 0.0, 4.3, 5, 0.7, "door_glass")]
    facade(mb, S[2], S[3], 20.0, dict(fam, rows=fam["rows"][1:]), openings_extra=rec_ops, bands=GW_BANDS20, ignore=("g3",))
    facade(mb, S[3], S[4], 20.0, None, wall_mat="brick_gw", bands=GW_BANDS20, ignore=("g3",))
    facade(mb, S[4], S[5], 20.0, fam, bands=GW_BANDS20, ignore=("g3",))
    P = [Vector(p) for p in g3]
    for i in range(4):
        a, b = P[i], P[(i + 1) % 4]
        if a.y < -25 and b.y < -25:
            continue  # south edge handled above
        facade(mb, a, b, 20.0, fam, bands=GW_BANDS20)
    hip_roof(mb, P, 20.0, [6.5] * 4, 23.0, "tile_gw", "memb_white", over=0.6, well=([6.5] * 4, 23.0, 17.8))
    # low connector (12.7) and east service block (17.8)
    for poly in VOL["gw_low"]:
        P = ccw([tuple(p) for p in poly])
        for i in range(len(P)):
            facade(mb, P[i], P[(i + 1) % len(P)], 13.3, FAM["gw13"], bands=GW_BANDS16[:2])
        flat(mb, "memb_white", P, 12.7)
        coping(mb, P, 13.3)
    for poly in VOL["gw_east"]:
        P = ccw([tuple(p) for p in poly])
        for i in range(len(P)):
            # short GIS steps on the south face still carry one window bay each (finer pitch, small end piers)
            facade(mb, P[i], P[(i + 1) % len(P)], 19.2, dict(FAM["gw18"], end=0.45, pitch=2.9),
                   bands=GW_BANDS16)
        flat(mb, "memb_white", P, 17.8)
        coping(mb, P, 19.2)
    # brick rooftop enclosure on the east service block (LiDAR parapet 21.7, roof 21.0; aligned with the 1932 axis)
    q = [uv(18.0, 43.0), uv(23.2, 43.0), uv(23.2, 52.6), uv(18.0, 52.6)]
    for i in range(4):
        facade(mb, q[i], q[(i + 1) % 4], 21.7, None, wall_mat="brick_gw", z_bottom=17.8)
    flat(mb, "memb_white", [(p.x, p.y) for p in inset_poly([Vector(p) for p in q], [0.3] * 4)], 21.0)
    coping(mb, q, 21.75)
    for k in range(2):  # louvres (M13 shows dark openings on the enclosure)
        mb.box("metal_dark", uv(18.6 + k * 2.5, 43.0), U2, -V2, 1.6, 0.04, 18.6, 19.8)
    # ribbed metal-clad box parallel to the 1932 bar (M13; LiDAR 16.3 zone u 10.2-23, v 30.4-36.8)
    q = [uv(10.8, 31.0), uv(23.0, 31.0), uv(23.0, 36.8), uv(10.8, 36.8)]
    for i in range(4):
        facade(mb, q[i], q[(i + 1) % 4], 15.6, None, wall_mat="metal_panel", z_bottom=12.7)
    a, b, c, d = [Vector((p.x, p.y, 15.6)) for p in q]
    r0, r1 = Vector((*uv(10.8, 33.9), 16.4)), Vector((*uv(23.0, 33.9), 16.4))
    mb.poly("metal_panel", [a, b, r1, r0])
    mb.poly("metal_panel", [c, d, r0, r1])
    mb.poly("metal_panel", [d, a, r0])
    mb.poly("metal_panel", [b, c, r1])
    for k in range(1, 21):
        mb.box("metal_dark", uv(10.8 + k * 0.6, 31.0), U2, -V2, 0.04, 0.03, 13.0, 15.5)
    for c in ((3.6, -13.6), (4.6, -15.4)):  # exhaust stacks (LiDAR 23.3)
        cyl(mb, "metal_panel", c, 0.42, 17.8, 23.3)
    build_side_entry(mb)
    build_dock(mb)


def build_side_entry(mb):
    """Single-storey Gatewood side entrance in the inside corner under the third stair tread (user review;
    LiDAR 4.4-5.0 m): brick with a stone base, glazed doors and transom on its south face, flat roof."""
    P = ccw([tuple(p) for p in VOL["side_entry"]])
    A_, B_ = Vector(VOL["gframe"]["A"]), Vector(VOL["gframe"]["B"])
    for i in range(4):
        a, b = Vector(P[i]), Vector(P[(i + 1) % 4])
        t = (b - a).normalized()
        o = Vector((t.y, -t.x))
        if o.dot(B_) > 0.9 or o.dot(A_) < -0.9:
            continue  # attached to the east service block (tread 3 and riser 2)
        L = (b - a).length
        ops = []
        if o.dot(B_) < -0.9:
            c = L / 2
            ops = [(c - 1.3, c + 1.3, 0.0, 3.0, 1, [0.78], "door_glass"), (c - 1.3, c + 1.3, 3.15, 3.85, 1, None, "door_glass")]
        else:
            ops = [(0.6, L - 0.6, 0.9, 3.85, 2, None)]
        facade(mb, a, b, 4.6, None, openings_extra=ops, wall_mat="brick_gw", ignore=("side_entry",),
               bands=[(0.0, 0.6, 0.06, "stone")])
    flat(mb, "memb_white", P, 4.35)
    coping(mb, P, 4.6)


def build_dock(mb):
    """Loading dock on the 1929 SW face (user review; LiDAR 3.6-4.1 m canopy, 4.1 x 8.2 m): concrete platform,
    flat steel canopy on two posts; the overhead door is cut into the 1929 wall in build_1929."""
    P = [Vector(p) for p in VOL["dock"]]  # uv(22.7,54.9), uv(26.8,54.9), uv(26.8,63.1), uv(22.7,63.1)
    mb.box("stone", uv(23.6, 55.6), U2, V2, 3.2, 6.8, 0.0, 1.2, skip=("bottom",))
    mb.box("metal_dark", uv(22.7, 54.9), U2, V2, 4.1, 8.2, 3.7, 3.95)
    for (u, v) in ((22.9, 55.1), (22.9, 62.7)):
        mb.box("metal_dark", uv(u, v), U2, V2, 0.2, 0.2, 0.0, 3.7)
    for k in range(4):  # rubber bumpers on the platform edge
        mb.box("metal_dark", uv(23.45, 56.3 + k * 1.8), U2, V2, 0.15, 0.25, 0.6, 1.15)


def coping(mb, P, z):
    n = len(P)
    for i in range(n):
        a, b = Vector(P[i]), Vector(P[(i + 1) % n])
        L = (b - a).length
        if L < 0.05:
            continue
        t = (b - a) / L
        nn = Vector((t.y, -t.x))
        mb.box("stone", a + nn * 0.05, t, -nn, L, 0.45, z - 0.10, z + 0.06)


def pent(mb, p0, p1, z0, z1, mat):
    (x0, y0), (x1, y1) = p0, p1
    mb.box(mat, (x0, y0), (1, 0), (0, 1), x1 - x0, y1 - y0, z0, z1, skip=("bottom", "top"))
    flat(mb, "memb_white", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z1)
    coping(mb, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z1 + 0.25)
    if mat == "metal_panel":
        # standing seams / louvres
        for k in range(1, int((x1 - x0) / 0.6)):
            mb.box("metal_dark", (x0 + k * 0.6, y0 - 0.03), (1, 0), (0, 1), 0.04, 0.03, z0 + 0.4, z1 - 0.2)
            mb.box("metal_dark", (x0 + k * 0.6, y1), (1, 0), (0, 1), 0.04, 0.03, z0 + 0.4, z1 - 0.2)
    else:
        for (xa, ya, xb, yb) in ((x0, y0, x1, y0), (x1, y1, x0, y1)):
            A, B = Vector((xa, ya)), Vector((xb, yb))
            L = (B - A).length
            t = (B - A) / L
            out = Vector((t.y, -t.x))
            for k in range(int(L / 3.0)):
                c = (k + 0.5) * L / int(L / 3.0)
                mb.box("metal_dark", A + t * (c - 0.6) + out * 0.02, t, out, 1.2, 0.04, z0 + 0.4, z0 + 1.3)


# ---------------------------------------------------------------- 1929 and 1942/1948
def build_1929(mb):
    poly = ccw([tuple(p) for p in VOL["w1929"]])
    for i in range(4):
        a, b = Vector(poly[i]), Vector(poly[i + 1 - 4 * (i == 3)])
        t = (b - a).normalized()
        o = Vector((t.y, -t.x))
        if o.dot(U2) < -0.9:  # SW face: loading dock (v 54.9..63.1) with an overhead door
            d0, d1 = sorted(((uv(26.8, 54.9) - a).dot(t), (uv(26.8, 63.1) - a).dot(t)))
            dc = (d0 + d1) / 2
            door = [(dc - 1.6, dc + 1.6, 1.2, 3.55, 0, None, "void")]
            facade(mb, poly[i], poly[(i + 1) % 4], 13.0, FAM["1929"], openings_extra=door,
                   skip_row=lambda uc, lab, d0=d0, d1=d1: lab in ("b", "1") and d0 - 1.4 < uc < d1 + 1.4,
                   bands=[(1.25, 1.45, 0.1, "stone")])
            mb.box("metal_panel", a + t * (dc - 1.6) - o * 0.15, t, -o, 3.2, 0.06, 1.2, 3.55)  # overhead door
            for k in range(1, 8):
                mb.box("metal_dark", a + t * (dc - 1.6) - o * 0.12, t, o, 3.2, 0.02, 1.2 + k * 0.29, 1.22 + k * 0.29)
            continue
        facade(mb, poly[i], poly[(i + 1) % 4], 13.0, FAM["1929"], bands=[(1.25, 1.45, 0.1, "stone")])
    P = [Vector(p) for p in poly]
    flat(mb, "memb_gray", [(p.x, p.y) for p in inset_poly(P, [0.3] * 4)], 11.7)
    coping(mb, P, 13.0)
    for i in range(4):
        a, b = inset_poly(P, [0.3] * 4)[i], inset_poly(P, [0.3] * 4)[(i + 1) % 4]
        mb.poly("brick_old", [Vector((b.x, b.y, 11.7)), Vector((a.x, a.y, 11.7)), Vector((a.x, a.y, 12.9)), Vector((b.x, b.y, 12.9))])
    # central red gable along v, hipped at the SE end (LiDAR ridge 14.9 at u 37.35, eaves 11.7 at u 31.5 / 43.2)
    u0, u1, ur = 31.5, 43.2, 37.35
    v0, v1, vh = 19.55, 66.0, 61.0
    a, b, c, d = uv(u0, v0), uv(u1, v0), uv(u1, v1), uv(u0, v1)
    r0, r1 = uv(ur, v0), uv(ur, vh)

    def P3(p, z):
        return Vector((p.x, p.y, z))
    zr, ze = 14.9, 11.75
    mb.poly("tile_old", [P3(a, ze), P3(d, ze), P3(r1, zr), P3(r0, zr)][::-1])
    mb.poly("tile_old", [P3(b, ze), P3(r0, zr), P3(r1, zr), P3(c, ze)][::-1])
    mb.poly("tile_old", [P3(d, ze), P3(c, ze), P3(r1, zr)][::-1])
    mb.poly("brick_old", [P3(a, ze), P3(r0, zr), P3(b, ze)][::-1])


def build_1942(mb):
    poly = ccw([tuple(p) for p in VOL["w1942"]])
    P = [Vector(p) for p in poly]
    # east entrance with glass-block panel (2015 study photo, location on the NE face is estimated)
    for i in range(4):
        a, b = P[i], P[(i + 1) % 4]
        ex, skip = [], (lambda i_, u_: False)
        ne_face = (b - a).normalized().dot(Vector(V2)) < -0.9 or (b - a).normalized().dot(Vector(V2)) > 0.9
        if ne_face and (a + b).dot(Vector(U2)) / 2 > Vector(uv(69.0, 0)).dot(Vector(U2)) - 1:
            Lf = (b - a).length
            c = Lf * 0.5
            ex = [(c - 0.95, c + 0.95, 0.35, 2.75, 1, 0.82, "door_glass"), (c - 0.9, c + 0.9, 3.4, 5.9, 4, [0.2, 0.4, 0.6, 0.8], "glassblock")]
            skip = (lambda i_, u_, c=c: abs(u_ - c) < 1.8)
        facade(mb, a, b, 8.4, FAM["1942"], openings_extra=ex, skip_bay=skip, bands=[(1.15, 1.35, 0.1, "stone")])
        if ex:
            t = (b - a).normalized()
            out = Vector((t.y, -t.x))
            for x0 in (c - 1.3, c + 0.97):
                mb.box("stone", a + t * x0, t, out, 0.33, 0.18, 0.0, 3.05)
            mb.box("stone", a + t * (c - 1.3), t, out, 2.6, 0.18, 2.78, 3.12)
    # 1948 (v < 38.8) roof 7.6, 1942 roof 7.9, parapet 8.3 with a cross parapet between them (LiDAR)
    ip = inset_poly(P, [0.3] * 4)
    for (va, vb, zr) in ((19.85, 38.65, 7.6), (38.95, 67.03, 7.9)):
        flat(mb, "memb_gray", [uv(54.5, va), uv(69.12, va), uv(69.12, vb), uv(54.5, vb)], zr)
    coping(mb, P, 8.4)
    for i in range(4):
        a_, b_ = ip[i], ip[(i + 1) % 4]
        mb.poly("brick_old", [Vector((b_.x, b_.y, 7.6)), Vector((a_.x, a_.y, 7.6)), Vector((a_.x, a_.y, 8.3)), Vector((b_.x, b_.y, 8.3))])
    mb.box("brick_old", uv(54.5, 38.65), U2, V2, 14.62, 0.3, 7.6, 8.3)
    mb.box("stone", uv(54.5, 38.6), U2, V2, 14.62, 0.4, 8.3, 8.4)
    # 1948 lift/stair penthouse (11.3) and a 9.8 m link across the light court to the 1929 wing (LiDAR u >= 52)
    q = [uv(58.0, 33.8), uv(63.5, 33.8), uv(63.5, 37.8), uv(58.0, 37.8)]
    for i in range(4):
        facade(mb, q[i], q[(i + 1) % 4], 11.3, None, wall_mat="brick_old", z_bottom=7.6)
    flat(mb, "memb_gray", q, 11.3)
    coping(mb, q, 11.4)
    q = [uv(51.8, 30.8), uv(63.5, 30.8), uv(63.5, 33.8), uv(51.8, 33.8)]
    for i in range(4):
        facade(mb, q[i], q[(i + 1) % 4], 9.8, FAM["1942"] if i in (0, 2) else None, wall_mat="brick_old", z_bottom=4.6, piers=False)
    flat(mb, "memb_gray", q, 9.8)
    coping(mb, q, 9.9)
    for (u, v) in ((60.5, 45.0), (64.0, 52.0), (59.5, 58.0), (65.0, 62.5)):  # skylight hatches (M13)
        c = uv(u, v)
        mb.box("metal_panel", c - U2 * 0.45 - V2 * 0.45, U2, V2, 0.9, 0.9, 7.92, 8.4)


def build_rail(mb):
    """Detached two-storey block SW of the 1929 wing (user direction: part of ME; GIS FID 107, 1926 American Railway
    Building). LiDAR: flat roof 9.15, parapet 9.65, cornice line about 8.2. The SE entrance follows the 2025 Exponent
    photo: dark-framed glass storefront between brick piers on limestone bases, limestone lintel; it is centred on
    the SE face as the aerial suggests. Window bays are estimated."""
    P = ccw([tuple(p) for p in VOL["rail"]])
    P = [Vector(p) for p in P]
    bands = [(0.0, 0.9, 0.06, "stone"), (4.4, 4.6, 0.08, "stone"), (8.0, 8.25, 0.45, "stone")]
    for i in range(4):
        a, b = P[i], P[(i + 1) % 4]
        t = (b - a).normalized()
        o = Vector((t.y, -t.x))
        if o.dot(V2) > 0.9:  # SE face: entrance
            L = (b - a).length
            c = L / 2
            ops = [(c - 1.9, c + 1.9, 0.0, 3.4, 3, 0.78, "door_glass")]
            facade(mb, a, b, 9.65, FAM["rail"], openings_extra=ops,
                   skip_row=lambda uc, lab, c=c: lab == "1" and abs(uc - c) < 2.4,
                   piers=False, bands=bands, gaps=[(c - 2.6, c + 2.6)], gaps_z=4.0)
            for x0 in (c - 2.6, c + 1.9):  # brick piers with limestone base and cap blocks
                mb.box("brick_old", a + t * x0, t, o, 0.7, 0.2, 0.0, 4.0)
                mb.box("stone", a + t * (x0 - 0.04), t, o, 0.78, 0.26, 0.0, 1.0)
                mb.box("stone", a + t * (x0 - 0.04), t, o, 0.78, 0.26, 3.6, 4.0)
            mb.box("stone", a + t * (c - 1.9), t, o, 3.8, 0.12, 3.4, 3.85)  # lintel
            continue
        facade(mb, a, b, 9.65, FAM["rail"], piers=False, bands=bands)
    ip = inset_poly(P, [0.3] * 4)
    flat(mb, "memb_gray", ip, 9.15)
    coping(mb, P, 9.65)
    for i in range(4):
        a, b = ip[i], ip[(i + 1) % 4]
        mb.poly("brick_old", [Vector((b.x, b.y, 9.15)), Vector((a.x, a.y, 9.15)), Vector((a.x, a.y, 9.55)), Vector((b.x, b.y, 9.55))])


# ---------------------------------------------------------------- main
def main():
    coll = bpy.data.collections[COLL]
    root = bpy.data.objects[ROOT]
    for ob in list(coll.objects):
        if ob.name != ROOT:
            bpy.data.objects.remove(ob, do_unlink=True)
    for me in list(bpy.data.meshes):
        if me.users == 0:
            bpy.data.meshes.remove(me)
    for cu in list(bpy.data.curves):
        if cu.users == 0:
            bpy.data.curves.remove(cu)
    for mat in list(bpy.data.materials):
        if mat.users == 0:
            bpy.data.materials.remove(mat)
    for img in list(bpy.data.images):
        if img.users == 0:
            bpy.data.images.remove(img)
        elif img.packed_file and os.path.isabs(img.filepath_raw):
            img.filepath_raw = "//" + bpy.path.basename(img.filepath_raw)
    M = mats()
    VOLUMES.clear()
    VOLUMES.extend([("w1932", VOL["w1932"], 16.2), ("w1929", VOL["w1929"], 13.0), ("w1942", VOL["w1942"], 8.4),
                    ("g1", VOL["g1_mall"], 16.0), ("g2", VOL["g2_west"], 15.8), ("g3", VOL["g3_court"], 20.0)] +
                   [("gw_low", p, 13.3) for p in VOL["gw_low"]] + [("gw_east", p, 19.2) for p in VOL["gw_east"]] +
                   [("side_entry", VOL["side_entry"], 4.6)])
    mb = MB()
    build_1932(mb)
    mb.build(PFX + "1932_North_Wing", M, root)
    build_1929(mb)
    mb.build(PFX + "1929_Central_Lab", M, root)
    build_1942(mb)
    mb.build(PFX + "1942_1948_East_Wing", M, root)
    build_gatewood(mb)
    mb.build(PFX + "Gatewood", M, root)
    build_rail(mb)
    mb.build(PFX + "Detached_Block_RAIL", M, root)
    # engraved name over the historic doors (M01: two lines, MECHANICAL / ENGINEERING)
    A, B = Vector(uv(69.73, 0)), Vector(uv(0, 0))
    t = (B - A).normalized()
    out = Vector((t.y, -t.x))
    C = A + t * (69.73 - 54.07) - out * 0.45 + out * 0.026
    for k, (txt, z) in enumerate((("MECHANICAL", 5.0), ("ENGINEERING", 4.7))):
        cu = bpy.data.curves.new(f"{PFX}Name_{k}", "FONT")
        cu.body = txt
        cu.size = 0.22
        cu.align_x = "CENTER"
        cu.extrude = 0.01
        ob = bpy.data.objects.new(f"{PFX}Entrance_Name_{k}", cu)
        coll.objects.link(ob)
        ob.parent = root
        ob.location = (C.x, C.y, z)
        ob.rotation_euler = (math.pi / 2, 0, math.atan2(t.y, t.x))
        ob.data.materials.append(M["letter"])
    print(PFX + "DONE", len(coll.objects))


main()
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath, compress=True)

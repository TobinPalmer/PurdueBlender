"""Mechanical Engineering second-pass rebuild, revision r07 (rank 2, Rossen; exterior and interior).

Run headless on the saved library, which it edits in place and saves:
    blender -b <r06 asset copy.blend> --python modular/buildings/build_mechanical_engineering_second_pass_r07.py

Assembled by audit/mechanical_engineering/second_pass/tools/assemble_r03.py from the Rossen local r5 builder
(audit/mechanical_engineering/second_pass/rossen_local_2026-10-30/, r5 asset sha256 3fdad4c3...) and the r05 parts
in audit/mechanical_engineering/second_pass/tools/r05_parts/. Base asset for this run: the Tobin second-pass r02
library (sha256 e8439df6be091ad681ee535df571e692758734c0f6e50d8cfba9bda6ba569bc9), which still carries the
first-pass interior (first-pass asset sha256 06dd926b...).

What it does:
* keeps AssetRoot_mechanical_engineering, the collection, scene and local frame unchanged;
* moves the first-pass interior objects (estimated floor plates, slide-12 partitions) unchanged into the hidden
  child collection ME_FirstPass_Interior_Superseded_r03 (brief 1.5: never delete interiors), deletes every other
  object of the collection and rebuilds:
  - the exterior of the five connected wings (1932 bar, 1929 laboratory strip, 1942/1948 east wing, 2011 Gatewood
    mall wing, west wing, court block, atrium connector and east block) from volumes.json (Purdue GIS FID857 +
    2018 Indiana 3DEP LiDAR) and the r03 re-measured facade families; the detached RAIL block of r5 is dropped;
  - a full interior per wing (floor plates at the levels read from the sill/head lines, corridors, rooms, labs,
    classrooms, stairs, the Gatewood atrium with its balconies, columns, skylights and the Heavilon clock).
r07 continues r06 with the 2025 historic bar room topology and a stepped link
between the bar F1 and 1929 F1 at 1023. See the revision evidence notes for the
underlying plan schematics and the geometric assumptions.

All heights, opening sizes and estimated rooms are labelled in research/second_pass/buildings/mechanical_engineering/
interior_layout.md and the dossier; nothing here is a survey value.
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


# ---------------------------------------------------------------- mesh accumulation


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
WALL_T = 0.35


def bays(L, fam):
    p, e = fam["pitch"], fam["end"]
    n = max(1, int((L - 2 * e) / p + 0.5)) if L > 2 * e + 1.2 else 0
    if n == 0:
        return [], 0
    pitch = (L - 2 * e) / n
    return [e + pitch * (i + 0.5) for i in range(n)], pitch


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


# ---------------------------------------------------------------- Gatewood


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


# ---------------------------------------------------------------- main


# ======================================================================== r03 overrides: exterior
# Appended by audit/mechanical_engineering/second_pass/tools/assemble_r03.py after the Rossen local r5 base.
# Every top-level name defined again in this section replaces the r5 definition (the assembler removes the
# earlier copy), so the code below is the authoritative r03 exterior.
BAR_DEG = math.degrees(math.atan2(U2.y, U2.x))
TEXTS = []  # (name, body, size, (x, y, z), heading, material key) created in main()


def glass_mat(name, tint, refl=(0.9, 0.92, 0.95), rough=0.03, add=0.10, dark=(0.06, 0.08, 0.10)):
    """Daylight glazing: Fresnel-weighted mix of a lightly tinted transparent BSDF and a sharp glossy reflection,
    so a lit interior reads faintly through the glass (brief 1.5 'through the glazing')."""
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (*tint, 1)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Color"].default_value = (*refl, 1)
    gl.inputs["Roughness"].default_value = rough
    fr = nt.nodes.new("ShaderNodeFresnel")
    fr.inputs["IOR"].default_value = 1.52
    ad = nt.nodes.new("ShaderNodeMath")
    ad.operation = "ADD"
    ad.use_clamp = True
    ad.inputs[1].default_value = add
    mx = nt.nodes.new("ShaderNodeMixShader")
    # r06 (review_r05 I3): the Fresnel node inverts the IOR on back faces, so every ray leaving a thin pane past
    # ~41 degrees was totally reflected and the guard panels rendered near-black; reflect on front faces only
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    fb = nt.nodes.new("ShaderNodeMath")
    fb.operation = "SUBTRACT"
    fb.inputs[0].default_value = 1.0
    nt.links.new(geo.outputs["Backfacing"], fb.inputs[1])
    fm = nt.nodes.new("ShaderNodeMath")
    fm.operation = "MULTIPLY"
    nt.links.new(fr.outputs[0], fm.inputs[0])
    nt.links.new(fb.outputs[0], fm.inputs[1])
    nt.links.new(fm.outputs[0], ad.inputs[0])
    nt.links.new(ad.outputs[0], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(gl.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    m.diffuse_color = (*dark, 1)
    return m


def noise_mat(name, c1, c2, scale, rough):
    """Speckled floor finish (terrazzo, vinyl, carpet, concrete): noise between two colours on metre UVs."""
    m, nt, b = principled(name, c1, rough=rough, spec=0.35)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = 3.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.38
    cr.color_ramp.elements[0].color = (*c1, 1)
    cr.color_ramp.elements[1].position = 0.62
    cr.color_ramp.elements[1].color = (*c2, 1)
    nt.links.new(tc.outputs["UV"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], b.inputs["Base Color"])
    m.diffuse_color = (*[(x + y) / 2 for x, y in zip(c1, c2)], 1)
    return m


def ceiling_tile(name, rot_deg, c=(0.80, 0.80, 0.78), line=(0.50, 0.50, 0.49), size=0.6):
    """Suspended acoustic ceiling: 0.6 m tile grid rotated onto the wing's axes."""
    m, nt, b = principled(name, c, rough=0.9, spec=0.1)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(rot_deg))
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.0
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Brick Width"].default_value = size
    br.inputs["Row Height"].default_value = size
    br.inputs["Mortar Size"].default_value = 0.012
    br.inputs["Color1"].default_value = (*c, 1)
    br.inputs["Color2"].default_value = (*[x * 0.97 for x in c], 1)
    br.inputs["Mortar"].default_value = (*line, 1)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    return m


def checker_mat(name, light, dark, size, rot_deg=0.0, loc=(0.0, 0.0), rough=0.3, spec=0.45, scale=40.0):
    """r04: two-tone checkerboard floor (terrazzo squares of 'size' metres) on rotated metre UVs; each tone is a
    speckled noise ramp between the two colours of its pair (light, dark = (colour_a, colour_b))."""
    m, nt, b = principled(name, light[0], rough=rough, spec=spec)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Location"].default_value = (loc[0], loc[1], 0.0)
    mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(rot_deg))
    ck = nt.nodes.new("ShaderNodeTexChecker")
    ck.inputs["Scale"].default_value = 1.0 / size
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = 3.0
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], ck.inputs["Vector"])
    nt.links.new(tc.outputs["UV"], nz.inputs["Vector"])
    for pair, slot in ((light, "Color1"), (dark, "Color2")):
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].position = 0.38
        cr.color_ramp.elements[0].color = (*pair[0], 1)
        cr.color_ramp.elements[1].position = 0.62
        cr.color_ramp.elements[1].color = (*pair[1], 1)
        nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], ck.inputs[slot])
    nt.links.new(ck.outputs["Color"], b.inputs["Base Color"])
    m.diffuse_color = (*[(x + y) / 2 for x, y in zip(light[0], dark[0])], 1)
    return m


def gloss(m, rough, spec=0.5, offset=None):
    """r04: retune a brick() material - glazed finish (lower roughness) and an optional bond offset (0 = stack)."""
    for n in m.node_tree.nodes:
        if n.type == "BSDF_PRINCIPLED":
            n.inputs["Roughness"].default_value = rough
            n.inputs["Specular IOR Level"].default_value = spec
        elif n.type == "TEX_BRICK" and offset is not None:
            n.offset = offset
    return m


def emit(name, color=(1.0, 0.96, 0.88), strength=1.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (*color, 1)
    e.inputs["Strength"].default_value = strength
    nt.links.new(e.outputs[0], out.inputs[0])
    m.diffuse_color = (*color, 1)
    return m


def mats():
    M = {}
    # old wings: darker variegated red-brown with light mortar (M01, M11, NE-corner study photo)
    M["brick_old"] = brick(PFX + "Brick_1930s_RedBrown", (0.132, 0.044, 0.030), (0.077, 0.024, 0.018), (0.225, 0.204, 0.174))
    # Gatewood: brighter orange-red blend (M02 daylight, M12); soldier-course heads over the windows
    # r05 (review_r04 E5): deeper, more variegated Gatewood red-brown (M02/M12 closeups, scholer photo)
    M["brick_gw"] = brick(PFX + "Brick_Gatewood_Red", (0.166, 0.053, 0.033), (0.094, 0.031, 0.021), (0.280, 0.245, 0.201))
    M["brick_soldier"] = brick(PFX + "Brick_Gatewood_Soldier_Course", (0.176, 0.055, 0.033), (0.105, 0.035, 0.022),
                               (0.279, 0.246, 0.204), rot=math.radians(90))
    M["brick_pat"] = brick(PFX + "Brick_Patterned_Panel", (0.13, 0.042, 0.028), (0.24, 0.08, 0.05), (0.40, 0.37, 0.32),
                           w=0.2032, h=0.0677, bump=0.6, rot=math.radians(45))
    # the 1932 court facade kept inside the Gatewood atrium is painted (atrium photos)
    M["brick_paint"] = brick(PFX + "Brick_Painted_Atrium_Wall", (0.60, 0.53, 0.42), (0.56, 0.49, 0.39),
                             (0.64, 0.59, 0.50), bump=0.12)
    M["stone"] = principled(PFX + "Limestone_Smooth", (0.50, 0.42, 0.30), rough=0.8, spec=0.2)[0]
    M["stone_old"] = principled(PFX + "Limestone_Weathered_Carved", (0.40, 0.34, 0.25), rough=0.9, spec=0.15)[0]
    # r05 (E4): the gutters/downpipes read as dark weathered bronze-patina, not bright verdigris
    M["copper"] = principled(PFX + "Copper_Patina_Gutter", (0.07, 0.10, 0.085), rough=0.55, metal=0.4)[0]
    M["frame"] = principled(PFX + "Window_Frame_DarkBronze", (0.035, 0.03, 0.025), rough=0.45, metal=0.5)[0]
    M["glass"] = glass_mat(PFX + "Glass_Clear_Window", (0.80, 0.84, 0.86))
    M["glass_dark"] = principled(PFX + "Glass_Dark_Basement", (0.05, 0.07, 0.09), rough=0.06, metal=0.4)[0]
    M["door_glass"] = glass_mat(PFX + "Entry_Glass_Warm", (0.82, 0.80, 0.74), refl=(0.9, 0.88, 0.84))
    # r05 (review_r04 I1): clearer balustrade glass - lighter tint, weaker glancing reflection
    # I14/I27: low-iron balustrades retain visibility even at grazing angles. Limit
    # reflection on the two modeled glass faces to avoid dark stacked reflections.
    M["rail_glass"] = glass_mat(PFX + "Int_Balcony_Glass", (0.992, 0.998, 0.997), rough=0.07, add=0.0)
    nt = M["rail_glass"].node_tree
    reflection = next(node for node in nt.nodes if node.type == "MATH")
    reflection.operation = "MULTIPLY_ADD"
    reflection.inputs[1].default_value = 0.14
    reflection.inputs[2].default_value = 0.018
    M["gw_glass"] = glass_mat(PFX + "Gatewood_Neutral_Reflective_Glazing", (0.82, 0.87, 0.91), add=0.21)
    M["case_light"] = emit(PFX + "Int_Display_Case_LED", (1.0, 0.88, 0.68), 4.0)
    M["glassblock_unit"] = principled(PFX + "Glass_Block_Unit", (0.52, 0.58, 0.60), rough=0.22, spec=0.7)[0]
    M["glassblock"] = principled(PFX + "Glass_Block", (0.30, 0.36, 0.38), rough=0.35, spec=0.6)[0]
    # r05 (E8): lighter gridded glass-block panel for the NE end basement row (M05, 2015)
    M["glassblock_grid"] = brick(PFX + "Glass_Block_Grid", (0.46, 0.52, 0.53), (0.40, 0.46, 0.48), (0.62, 0.62, 0.60),
                                 w=0.19, h=0.19, bump=0.2)
    M["tile_old"] = tile(PFX + "Roof_Tile_1932", (0.158, 0.074, 0.051), (0.115, 0.050, 0.035))
    # r05 (E7): 1929 roof band reads darker brown-red than the 1932 tile in M13/M14
    M["tile_1929"] = tile(PFX + "Roof_Tile_1929", (0.105, 0.071, 0.052), (0.077, 0.051, 0.037))
    M["tile_gw"] = tile(PFX + "Roof_Tile_Gatewood", (0.176, 0.084, 0.059), (0.125, 0.058, 0.042))
    M["memb_dark"] = principled(PFX + "Roof_Membrane_Dark", (0.04, 0.042, 0.045), rough=0.9)[0]
    M["memb_gray"] = principled(PFX + "Roof_Membrane_Gray", (0.30, 0.30, 0.29), rough=0.9)[0]
    M["memb_weathered"] = noise_mat(PFX + "Roof_Weathered_Charcoal", (0.065, 0.061, 0.056),
                                      (0.145, 0.135, 0.119), 1.6, 0.91)
    M["memb_white"] = principled(PFX + "Roof_Membrane_White", (0.72, 0.72, 0.70), rough=0.85)[0]
    M["metal_dark"] = principled(PFX + "Eave_Gutter_Dark", (0.06, 0.06, 0.055), rough=0.4, metal=0.6)[0]
    M["metal_panel"] = principled(PFX + "Rooftop_Metal_Panel", (0.55, 0.57, 0.58), rough=0.4, metal=0.6)[0]
    M["vent"] = principled(PFX + "Roof_Vent_Terracotta", (0.33, 0.10, 0.06), rough=0.6)[0]
    M["letter"] = principled(PFX + "Engraved_Lettering", (0.30, 0.28, 0.23), rough=0.9)[0]
    M["bronze"] = principled(PFX + "Bronze_Lettering", (0.50, 0.34, 0.14), rough=0.3, metal=0.9)[0]
    M["bronze_dark"] = principled(PFX + "Bronze_Plaque", (0.10, 0.065, 0.035), rough=0.4, metal=0.8)[0]
    # ---- r04 exterior additions: portal limestone and carving (M20, M21, M23), Gatewood light-well precast (M19),
    # 1942 roof duct (M16, M17), entrance ramps and guards (M21, M16)
    M["stone_portal"] = principled(PFX + "Limestone_Portal_Smooth", (0.55, 0.51, 0.42), rough=0.85, spec=0.2)[0]
    M["stone_carved"] = carved_mat(PFX + "Limestone_Portal_Carved", (0.53, 0.49, 0.40), (0.33, 0.30, 0.24))
    M["precast_buff"] = principled(PFX + "Precast_Buff_Light_Well", (0.62, 0.55, 0.42), rough=0.85, spec=0.2)[0]
    M["duct"] = principled(PFX + "Rooftop_Duct_Galvanized", (0.66, 0.67, 0.66), rough=0.35, metal=0.85)[0]
    M["steel"] = principled(PFX + "Ramp_Guard_Steel", (0.62, 0.63, 0.62), rough=0.3, metal=0.9)[0]
    M["concrete_ext"] = principled(PFX + "Ramp_Concrete", (0.55, 0.54, 0.51), rough=0.85, spec=0.2)[0]
    # ---- interior finishes (atrium, lab and classroom photos; see interior_layout.md)
    M["int_wall"] = principled(PFX + "Int_Wall_Cream_Plaster", (0.72, 0.68, 0.58), rough=0.85, spec=0.2)[0]
    M["int_wall_gw"] = principled(PFX + "Int_Wall_Gatewood_Beige", (0.70, 0.62, 0.50), rough=0.85, spec=0.2)[0]
    M["chalkboard"] = principled(PFX + "Int_Chalkboard_Slate", (0.035, 0.045, 0.062), rough=0.85, spec=0.15)[0]  # r05 I2
    M["int_white"] = principled(PFX + "Int_Wall_Lab_White", (0.80, 0.80, 0.78), rough=0.85, spec=0.2)[0]
    M["wainscot"] = principled(PFX + "Int_Wainscot_GrayGreen", (0.25, 0.30, 0.26), rough=0.45, spec=0.4)[0]
    M["terrazzo"] = noise_mat(PFX + "Int_Floor_Terrazzo", (0.52, 0.50, 0.46), (0.74, 0.72, 0.67), 38.0, 0.35)
    M["vinyl"] = noise_mat(PFX + "Int_Floor_Vinyl_Speckled", (0.48, 0.48, 0.47), (0.62, 0.62, 0.60), 60.0, 0.5)
    M["carpet"] = noise_mat(PFX + "Int_Floor_Carpet_Gray", (0.24, 0.24, 0.26), (0.31, 0.31, 0.33), 90.0, 1.0)
    M["concrete"] = noise_mat(PFX + "Int_Floor_Sealed_Concrete", (0.40, 0.39, 0.37), (0.50, 0.49, 0.46), 6.0, 0.7)
    M["ceil_bar"] = ceiling_tile(PFX + "Int_Ceiling_Tile_Bar_Axis", -BAR_DEG)
    M["ceil_g3"] = ceiling_tile(PFX + "Int_Ceiling_Tile_Court_Axis", -BAR_DEG - 45.0)
    M["plaster_ceil"] = principled(PFX + "Int_Ceiling_Plaster", (0.80, 0.79, 0.76), rough=0.9, spec=0.1)[0]
    M["wood"] = principled(PFX + "Int_Wood_Handrail", (0.33, 0.19, 0.09), rough=0.45, spec=0.4)[0]
    M["column"] = principled(PFX + "Int_Column_DarkBrown", (0.13, 0.075, 0.045), rough=0.4, spec=0.4)[0]
    M["metal_rail"] = principled(PFX + "Int_Metal_Rail", (0.09, 0.09, 0.09), rough=0.35, metal=0.7)[0]
    M["int_light"] = emit(PFX + "Int_Ceiling_Light_Panel", (1.0, 0.96, 0.88), 2.4)   # r05 I1: brighter (was 1.0)
    M["desk"] = principled(PFX + "Int_Desk_Top", (0.55, 0.45, 0.32), rough=0.5)[0]
    M["furn_dark"] = principled(PFX + "Int_Furniture_Dark_Base", (0.10, 0.10, 0.10), rough=0.6, metal=0.3)[0]
    M["chair"] = principled(PFX + "Int_Chair_Black", (0.03, 0.03, 0.03), rough=0.6)[0]
    M["lab_top"] = principled(PFX + "Int_Lab_Bench_Wood_Top", (0.45, 0.30, 0.16), rough=0.5)[0]
    M["lab_base"] = principled(PFX + "Int_Lab_Bench_Steel", (0.45, 0.47, 0.46), rough=0.45, metal=0.5)[0]
    M["machine"] = principled(PFX + "Int_Machine_Tool_Green", (0.30, 0.38, 0.33), rough=0.5, metal=0.3)[0]
    M["board"] = principled(PFX + "Int_Whiteboard", (0.88, 0.88, 0.88), rough=0.2, spec=0.5)[0]
    M["sofa"] = principled(PFX + "Int_Leather_Sofa", (0.20, 0.10, 0.05), rough=0.45)[0]
    M["clock_face"] = principled(PFX + "Int_Clock_Face", (0.90, 0.90, 0.88), rough=0.3)[0]
    # r04 clock and finish additions (I25 / I26 clock close-ups)
    M["iron_green"] = principled(PFX + "Int_Clock_Cast_Iron_Green", (0.05, 0.15, 0.08), rough=0.45, metal=0.2)[0]
    M["brass"] = principled(PFX + "Int_Clock_Brass_Wheels", (0.66, 0.48, 0.17), rough=0.25, metal=0.95)[0]
    M["oak"] = principled(PFX + "Int_Oak_Light", (0.58, 0.42, 0.24), rough=0.5)[0]
    M["frame_brown"] = principled(PFX + "Int_Clock_Frame_Brown", (0.16, 0.085, 0.06), rough=0.45, metal=0.3)[0]
    M["door"] = principled(PFX + "Int_Door_Wood", (0.40, 0.25, 0.12), rough=0.5)[0]
    # r04 renovated bar corridor (I28 post-2025 photo): light grey speckled resilient floor with dark grey inlay
    # bands, white 2x2 lay-in ceiling with linear LED slots, red-oak doors with vision lites in light grey
    # hollow-metal frames, light grey aluminium storefronts with a frosted film band
    M["vinyl_corr"] = noise_mat(PFX + "Int_Floor_Resilient_LightGray", (0.60, 0.60, 0.58), (0.72, 0.72, 0.70), 140.0, 0.3)
    M["inlay_dark"] = principled(PFX + "Int_Floor_Inlay_DarkGray", (0.11, 0.11, 0.115), rough=0.35, spec=0.4)[0]
    M["ceil_corr"] = ceiling_tile(PFX + "Int_Ceiling_LayIn_2x2_White", -BAR_DEG, c=(0.86, 0.86, 0.85),
                                  line=(0.64, 0.64, 0.63), size=0.6096)
    M["led_slot"] = emit(PFX + "Int_Linear_LED_Slot", (1.0, 0.98, 0.94), 5.0)   # r05 I1: brighter (was 3.0)
    M["oak_door"] = principled(PFX + "Int_Door_Red_Oak_Veneer", (0.42, 0.18, 0.06), rough=0.45, spec=0.4)[0]
    M["frame_grey"] = principled(PFX + "Int_Frame_Hollow_Metal_LightGray", (0.42, 0.44, 0.45), rough=0.4, metal=0.5)[0]
    M["frost"] = principled(PFX + "Int_Glass_Frosted_Film", (0.78, 0.80, 0.80), rough=0.3, spec=0.5)[0]
    # ---- r04 finishes from the post-2025 corridor and room photos (I28, I31, I32/I42, I35, I38, I40; research
    # ANSWER 9/11); colours are photo estimates. Terrazzo squares 3 ft on the bar axis, a square edge on the
    # corridor centre line (b 10.15): Location maps world xy to (u, 10.15 - v) after the -BAR_DEG rotation.
    o, c, s = uv(0, 0), U2.x, U2.y
    tz_loc = (-(c * o.x + s * o.y), (s * o.x - c * o.y) + 10.15)
    M["terrazzo_check"] = checker_mat(PFX + "Int_Floor_Terrazzo_Checkerboard", ((0.58, 0.57, 0.54), (0.70, 0.69, 0.66)),
                                      ((0.33, 0.33, 0.32), (0.43, 0.43, 0.41)), 0.9144, -BAR_DEG, tz_loc)
    M["brick_glazed"] = gloss(brick(PFX + "Int_Brick_Salt_Glazed_Buff", (0.50, 0.30, 0.10), (0.42, 0.24, 0.08),
                                    (0.45, 0.42, 0.36), bump=0.15), 0.25, 0.6)
    M["tile_navy"] = gloss(brick(PFX + "Int_Tile_Navy_Vertical_Stack", (0.015, 0.03, 0.09), (0.02, 0.04, 0.11),
                                 (0.05, 0.06, 0.08), w=0.075, h=0.30, bump=0.1), 0.2, 0.6, offset=0.0)
    M["brick_slate"] = brick(PFX + "Int_Brick_Painted_Slate_Blue", (0.10, 0.13, 0.15), (0.09, 0.115, 0.135),
                             (0.085, 0.11, 0.13), bump=0.3)
    M["donor_black"] = principled(PFX + "Int_Donor_Wall_Black", (0.018, 0.02, 0.024), rough=0.35, spec=0.5)[0]
    M["panel_black"] = principled(PFX + "Int_Exhibit_Panel_Black", (0.025, 0.025, 0.025), rough=0.6)[0]
    M["letter_white"] = principled(PFX + "Int_Wall_Letters_White", (0.85, 0.85, 0.83), rough=0.5)[0]
    M["letter_gold"] = principled(PFX + "Int_Wall_Letters_Gold", (0.62, 0.45, 0.15), rough=0.3, metal=0.9)[0]
    M["red_box"] = principled(PFX + "Int_Exhibit_Case_Red", (0.45, 0.04, 0.03), rough=0.5)[0]
    M["royal_blue"] = principled(PFX + "Int_Wall_Royal_Blue", (0.01, 0.07, 0.40), rough=0.8, spec=0.2)[0]
    M["sage"] = principled(PFX + "Int_Wall_Sage_Green", (0.19, 0.35, 0.16), rough=0.8, spec=0.2)[0]
    M["carpet_blue"] = noise_mat(PFX + "Int_Carpet_Blue_Marbled", (0.01, 0.03, 0.20), (0.14, 0.18, 0.34), 4.0, 1.0)
    M["carpet_marble"] = noise_mat(PFX + "Int_Carpet_Grey_Marbled", (0.16, 0.16, 0.17), (0.34, 0.34, 0.35), 5.0, 1.0)
    M["chair_yellow"] = principled(PFX + "Int_Chair_Yellow", (0.80, 0.50, 0.03), rough=0.5)[0]
    M["chair_grey"] = principled(PFX + "Int_Chair_Grey", (0.24, 0.25, 0.26), rough=0.6)[0]
    M["cabinet_yellow"] = principled(PFX + "Int_Safety_Cabinet_Yellow", (0.85, 0.62, 0.02), rough=0.4, metal=0.3)[0]
    M["pipe_red"] = principled(PFX + "Int_Sprinkler_Main_Red", (0.45, 0.03, 0.02), rough=0.4, metal=0.3)[0]
    M["col_grey"] = principled(PFX + "Int_Steel_Column_Grey", (0.33, 0.35, 0.36), rough=0.45, metal=0.3)[0]
    M["duct_white"] = principled(PFX + "Int_Duct_White", (0.82, 0.82, 0.80), rough=0.5, metal=0.2)[0]
    M["tv_black"] = principled(PFX + "Int_TV_Bezel_Black", (0.01, 0.01, 0.012), rough=0.3, spec=0.6)[0]
    M["tv_screen"] = emit(PFX + "Int_TV_Screen", (0.30, 0.42, 0.62), 0.8)
    M["bench_blue"] = principled(PFX + "Int_Bench_Blue_Upholstery", (0.03, 0.10, 0.30), rough=0.8)[0]
    return M


# ---------------------------------------------------------------- mesh accumulation (r03: per-face materials)
class MB:
    """Accumulates polygons per material; vertical faces get metre-scaled planar UVs, slopes get slope UVs.
    r03: box(..., fm={face key: material}) gives single faces (e.g. the inner wall face 'f2') another material."""

    def __init__(self):
        self.parts = {}

    def poly(self, mat, pts):
        self.parts.setdefault(mat, []).append([Vector(p) for p in pts])

    def box(self, mat, origin, ax, ay, sx, sy, z0, z1, skip=(), fm=None):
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
                self.poly((fm or {}).get(k, mat), f)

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


# ---------------------------------------------------------------- facade families (r03 re-measured)
# rows: (label, sill z, head z, width, vertical mullions, transom fraction(s) or None[, glass material])
FAM = {
    # 1932 bar: basement row under the stone water table, two tall floors of three-transom sash pairs, short top
    # floor; sills/heads re-measured on the ruler-scaled 2015 NE-corner photo and the 2015 study sections (r03)
    "old": dict(pitch=3.49, end=1.7, mat="brick_old",
                rows=[("b", 0.4, 2.25, 1.6, 1, [0.5]), ("1", 4.3, 7.2, 1.75, 1, [0.25, 0.5, 0.75]),
                      ("2", 8.75, 11.45, 1.75, 1, [0.25, 0.5, 0.75]), ("3", 13.15, 15.05, 1.5, 1, [0.5])],
                pier=(0.55, 0.10, 3.4, 15.45)),
    # Gatewood: tall floor-1 windows, blank band at the high-bay labs, floor-2 and floor-3 rows (2024 photos)
    "gw16": dict(pitch=3.25, end=1.2, mat="brick_gw", heads="brick_soldier",
                 rows=[("1", 0.6, 3.8, 1.2, 1, [0.8]), ("2", 8.5, 11.7, 1.6, (0.2, 0.8), [0.3, 0.72]),
                       ("3", 13.25, 15.35, 1.5, (0.2, 0.8), [0.45, 0.8])], pier=(1.02, 0.12, 0.6, 15.6)),
    "gw20": dict(pitch=3.4, end=1.4, mat="brick_gw", heads="brick_soldier",
                 rows=[("1", 0.6, 3.8, 1.2, 1, [0.8]), ("2", 8.5, 11.7, 1.6, (0.2, 0.8), [0.3, 0.72]),
                       ("3", 13.25, 15.35, 1.5, (0.2, 0.8), [0.45, 0.8]), ("4", 16.7, 18.9, 1.5, (0.2, 0.8), [0.45, 0.8])],
                 pier=(1.0, 0.12, 0.6, 19.35)),
    "gw18": dict(pitch=3.4, end=1.4, mat="brick_gw", heads="brick_soldier",
                 rows=[("1", 0.6, 3.8, 1.2, 1, [0.8]), ("2", 8.5, 11.7, 1.6, (0.2, 0.8), [0.3, 0.72]),
                       ("3", 13.25, 15.35, 1.5, (0.2, 0.8), [0.45, 0.8])], pier=(1.0, 0.12, 0.6, 15.6)),
    "gw13": dict(pitch=3.4, end=1.4, mat="brick_gw", heads="brick_soldier",
                 rows=[("1", 0.6, 3.8, 1.2, 1, [0.8]), ("2", 8.5, 11.7, 1.6, (0.2, 0.8), [0.3, 0.72])],
                 pier=(1.0, 0.12, 0.6, 12.7)),
    # 1929 / 1942: basement rows sit below the raised ground floors (crawl space), so they get dark glass
    "1929": dict(pitch=4.5, end=1.4, mat="brick_old",
                 rows=[("b", 0.3, 1.1, 2.3, 2, None, "glass_dark"), ("1", 1.9, 4.6, 2.6, 3, 0.7),
                       ("2", 5.4, 8.1, 2.6, 3, 0.7), ("3", 8.9, 11.3, 2.6, 3, 0.7)],
                 pier=(0.8, 0.12, 1.4, 12.4)),
    "1942": dict(pitch=3.4, end=1.3, mat="brick_old",
                 rows=[("b", 0.3, 1.0, 1.7, 1, None, "glass_dark"), ("1", 1.7, 4.2, 2.0, 1, 0.7),
                       ("2", 4.9, 7.2, 2.0, 1, 0.7)], pier=(0.5, 0.08, 1.3, 7.6)),
}
# Gatewood bands: stone base, floor-3 stringcourse, brick eave frieze (the r5 4.6/10.15 courses are not in the photos)
GW_BANDS16 = [(0.0, 0.6, 0.06, "stone"), (12.95, 13.25, 0.18, "stone"), (15.5, 15.75, 0.06, "brick_gw")]
GW_BANDS20 = [(0.0, 0.6, 0.06, "stone"), (12.95, 13.25, 0.18, "stone"), (16.45, 16.7, 0.10, "stone"),
              (19.35, 19.6, 0.06, "brick_gw")]
INNER = {"brick_old": "int_wall", "brick_gw": "int_wall_gw", "brick_paint": "int_wall"}
GI = 0.2  # glass line: window() puts the frames at 0.14-0.20 and the glass at 0.20-0.24 behind the wall face


def wbox(mb, wm, im, A, t, out, a, b, za, zb, ru0, ru1, zlo, zhi, th=WALL_T, gi=GI, voids=()):
    """Wall piece u a..b, z za..zb of a run u ru0..ru1, z zlo..zhi, in two layers (r03 revision): the outer
    gi metres keep the wall material on every face (exterior reveals, returns at the pier steps); the inner layer
    takes the interior finish im on its inner side and on the jambs, heads and sills behind the glass, on a raised
    run base and on run ends that open into a building volume at least as tall as the piece (re-entrant corners,
    pier steps); convex corners keep the wall material so nothing z-fights with the neighbouring outer face.
    voids: openings built separately (portal), whose reveals stay in the wall material."""
    inw = -out
    P = A + t * a
    if not im:
        mb.box(wm, P, t, inw, b - a, th, za, zb)
        return
    e = 1e-4

    def at_void(face):
        for (v0, v1, vz0, vz1) in voids:
            zo = min(zb, vz1) - max(za, vz0) > e
            uo = min(b, v1) - max(a, v0) > e
            if (face == "f1" and abs(b - v0) < e and zo) or (face == "f3" and abs(a - v1) < e and zo) or \
                    (face == "bottom" and abs(za - vz1) < e and uo) or (face == "top" and abs(zb - vz0) < e and uo):
                return True
        return False

    def opens(u, s, d):
        q = A + t * (u + s * 0.05) + inw * d
        return covered((q.x, q.y)) >= zb - 1e-3

    raised = zlo > 0.05
    fo, fi = {}, {"f2": im}
    for key, u, s, ru in (("f1", b, 1.0, ru1), ("f3", a, -1.0, ru0)):
        if at_void(key):
            fo[key] = fi[key] = wm
        elif abs(u - ru) < 1e-6:  # run end: corner, pier step or the edge of a covered stretch
            fi[key] = im if opens(u, s, (gi + th) / 2) else wm
            fo[key] = im if (opens(u, s, gi / 2) and opens(u, s, -0.10)) else wm
        else:  # window jamb
            fi[key] = im
    if za <= zlo + 1e-6:
        fo["bottom"] = fi["bottom"] = im if raised else wm
    else:
        fi["bottom"] = wm if at_void("bottom") else im
    fi["top"] = wm if (zb >= zhi - 1e-6 or at_void("top")) else im
    mb.box(wm, P, t, inw, b - a, gi, za, zb, skip=("f2",), fm=fo)
    mb.box(wm, P + inw * gi, t, inw, b - a, th - gi, za, zb, skip=("f0",), fm=fi)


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
    # r05: nm may be a tuple of mullion fractions (Gatewood narrow side lights) instead of an even count
    fr = list(nm) if isinstance(nm, (list, tuple)) else [k / (nm + 1) for k in range(1, nm + 1)]
    for f in fr:
        uu = u0 + w * f - 0.03
        mb.box("frame", p + t * uu, t, inw, 0.06, 0.06, za, zb)
    for tr in (transom if isinstance(transom, (list, tuple)) else ([transom] if transom else [])):
        zt = za + (zb - za) * tr
        mb.box("frame", p + t * u0, t, inw, w, 0.06, zt, zt + 0.06)
    if za >= 0.5:  # stone sill (doors at grade get none, so nothing drops below z = 0)
        mb.box("stone", A + t * (u0 - 0.08) + out * 0.06, t, inw, w + 0.16, 0.3, za - 0.10, za + 0.03)


def facade(mb, A, B, z_top, fam, openings_extra=(), skip_bay=lambda i, u: False, mat=None, piers=True,
           wall_mat=None, bands=(), z_bottom=0.0, ignore=(), gaps=(), gaps_z=8.0, skip_row=lambda uc, lab: False,
           heads=None, inner="auto", bay_at=None, pier_at=None):
    """Exterior wall from A to B (counter-clockwise polygon edge => outward is to the right of A->B).
    gaps: (u0, u1) spans along the wall with no piers, and no bands below gaps_z (entrance surrounds).
    r03: a row may carry a 7th element (glass material key, or 'void'); the inner wall face gets the interior
    finish (INNER); heads=<material> (or fam['heads']) adds a soldier course over every clear-glazed window."""
    A, B = Vector(A), Vector(B)
    d = B - A
    L = d.length
    if L < 0.4:
        return
    t = d / L
    out = Vector((t.y, -t.x))
    wm = wall_mat or fam["mat"]
    im = INNER.get(wm) if inner == "auto" else inner
    hd = heads or (fam.get("heads") if fam is not None else None)
    holes = []
    if fam is not None:  # r04: bay_at / pier_at give explicit bay centres and pier lines (uneven 1932 rhythm)
        centers, pitch = (list(bay_at), fam["pitch"]) if bay_at is not None else bays(L, fam)
        for i, uc in enumerate(centers):
            if skip_bay(i, uc):
                continue
            for row in fam["rows"]:
                lab, za, zb, w, nm, tr = row[:6]
                if zb > z_top - 0.4 or skip_row(uc, lab):
                    continue
                holes.append((uc - w / 2, uc + w / 2, za, zb, nm, tr) + tuple(row[6:7]))
    for o in openings_extra:
        holes.append(o)
    for (u0, u1, cov) in runs(A, t, out, L, ignore=ignore):
        zb0 = max(z_bottom, cov)
        if zb0 >= z_top - 1e-3:
            continue
        hh = [h for h in holes if h[0] >= u0 - 1e-3 and h[1] <= u1 + 1e-3 and h[2] >= zb0 - 1e-6]
        vd = [h[:4] for h in hh if len(h) > 6 and h[6] == "void"]
        for (a, b, za, zb) in rect_fill(u0, u1, zb0, z_top, [h[:4] for h in hh]):
            wbox(mb, wm, im, A, t, out, a, b, za, zb, u0, u1, zb0, z_top, voids=vd)
        for h in hh:
            g = h[6] if len(h) > 6 else "glass"
            if g == "void":
                continue
            window(mb, A, t, out, h[0], h[1], h[2], h[3], h[4], h[5], glass=g)
            if hd and g == "glass":
                mb.box(hd, A + t * (h[0] - 0.05), t, out, h[1] - h[0] + 0.1, 0.02, h[3], h[3] + 0.22)
        if fam is not None and piers:
            pw, pp, pz0, pz1 = fam["pier"]
            centers, pitch = (list(bay_at), fam["pitch"]) if bay_at is not None else bays(L, fam)
            edges = list(pier_at) if pier_at is not None else \
                [c - pitch / 2 for c in centers] + ([centers[-1] + pitch / 2] if centers else [])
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


# ---------------------------------------------------------------- 1932 north wing (r03)
def louvre(mb, P, t, o, w, z0, z1, pitch=0.14):
    """r06: louvred panel on a wall face starting at P, running w along t, projecting along o: dark frame,
    recessed dark back and sloped-looking horizontal slats."""
    mb.box("metal_dark", P, t, o, w, 0.05, z0, z1)
    n = int((z1 - z0 - 0.12) / pitch)
    for k in range(n):
        z = z0 + 0.08 + k * pitch
        mb.box("metal_panel", Vector(P) + Vector(t) * 0.06, t, o, w - 0.12, 0.11, z, z + 0.035)
        mb.box("metal_panel", Vector(P) + Vector(t) * 0.06, t, o, w - 0.12, 0.08, z + 0.035, z + 0.06)


def roof_unit(mb, c, size, z0, h, fans=1):
    """r06: packaged rooftop air handler on a curb at uv centre c: metal cabinet, lid, round fan hoods."""
    la, lb = size
    mb.box("metal_dark", uv(c[0] - la / 2 - 0.1, c[1] - lb / 2 - 0.1), U2, V2, la + 0.2, lb + 0.2, z0, z0 + 0.25)
    mb.box("metal_panel", uv(c[0] - la / 2, c[1] - lb / 2), U2, V2, la, lb, z0 + 0.25, z0 + h)
    mb.box("metal_panel", uv(c[0] - la / 2 - 0.05, c[1] - lb / 2 - 0.05), U2, V2, la + 0.1, lb + 0.1,
           z0 + h, z0 + h + 0.06)
    for k in range(5):  # access-panel seams on the long side
        mb.box("metal_dark", uv(c[0] - la / 2 + la * (k + 0.5) / 5, c[1] - lb / 2 - 0.01), U2, V2, 0.02, 0.02,
               z0 + 0.35, z0 + h - 0.1)
    for k in range(fans):
        fc = uv(c[0] - la / 2 + la * (k + 0.5) / fans, c[1])
        cyl(mb, "metal_dark", (fc.x, fc.y), min(0.55, lb * 0.3), z0 + h + 0.06, z0 + h + 0.32)
        cyl(mb, "vent", (fc.x, fc.y), min(0.45, lb * 0.24), z0 + h + 0.32, z0 + h + 0.36)


def build_1932(mb):
    poly = VOL["w1932"]  # [uv(0,0), uv(69.73,0), uv(69.73,19.55), uv(0,19.55)]
    fam = FAM["old"]
    L = 69.73
    pc = 54.07  # pavilion = bays 3+4 from the NE end (u 50.58..57.56)
    # stone base course, water table under the floor-1 sills, floor-3 sill course, brick frieze and stone cornice
    old_bands = [(0.0, 0.3, 0.06, "stone"), (2.8, 3.4, 0.2, "stone"), (12.95, 13.1, 0.10, "stone"),
                 (15.45, 15.8, 0.10, "brick_old"), (15.8, 16.2, 0.32, "stone")]
    A, B = Vector(uv(L, 0)), Vector(uv(0, 0))  # NW (mall) facade walked NE -> SW
    t = (B - A).normalized()
    out = Vector((t.y, -t.x))
    s_pc = L - pc
    # r04 bay rhythm (research ANSWER 10: plans I02-I05 + M23): fourteen 3.515 m bays SW of the pavilion and three
    # NE of it, piers midway between bays, pavilion piers carrying the downpipes at s_pc +/- 4.85; no pilasters
    pv = 4.85
    bay_u = [1.93 + 3.515 * k for k in range(14)] + [60.53, 64.05, 67.57]
    bay_at = sorted(L - u_ for u_ in bay_u)
    ne = [s for s in bay_at if s < s_pc]
    sw = [s for s in bay_at if s > s_pc]
    pier_at = [ne[0] - 1.76] + [(a + b) / 2 for a, b in zip(ne, ne[1:])] + [s_pc - pv, s_pc + pv] + \
        [(a + b) / 2 for a, b in zip(sw, sw[1:])] + [sw[-1] + 1.76]
    extra = []
    # r04 (research REQ 12a/b; door-scale heights tied to this portal): 0.78 m flanking windows - G 1x2 0.40-2.15
    # under the water table, F1 1x3 4.05-6.35, F2 1x3 from the keystone top to the crest top; no F3 flanking
    # windows (solid brick out to the downpipes, only the triple window over the crest)
    kz = 5.15 + 2.08 + 0.07   # old_portal spring line + R3 + keystone projection
    for side in (-1, 1):
        c = s_pc + side * 3.63
        for (za, zb, tr) in ((0.40, 2.15, [0.5]), (4.05, 6.35, [1 / 3, 2 / 3]), (kz, 9.82, [1 / 3, 2 / 3])):
            extra.append((c - 0.39, c + 0.39, za, zb, 0, tr))
    # r05 (review_r04 E1): the attic triple window is wider - three 0.70 m lights between 0.25 m stone mullions
    # under a continuous stone head and sill (M01, M21, ren22_p01; widths estimated on the 2.10 m door frame)
    for k in (-0.95, 0.0, 0.95):
        extra.append((s_pc + k - 0.35, s_pc + k + 0.35, 13.2, 15.05, 0, None))
    # Masonry opening behind the full limestone soffit. The stone and
    # bronze fanlight supply the curved reveal without stepped masonry stubs.
    extra.append((s_pc - 1.12, s_pc + 1.12, 0.0, 6.27, 0, None, "void"))
    facade(mb, A, B, 16.2, fam, openings_extra=extra, bands=old_bands, gaps=[(s_pc - 2.2, s_pc + 2.2)],
           gaps_z=8.0, bay_at=bay_at, pier_at=pier_at)
    for sg in (-1, 1):  # stone mullions of the triple window (M21)
        mb.box("stone_portal", A + t * (s_pc + sg * 0.475 - 0.125), t, out, 0.25, 0.08, 13.2, 15.05)
    mb.box("stone_portal", A + t * (s_pc - 1.45), t, out, 2.9, 0.10, 15.05, 15.32)   # continuous head
    mb.box("stone_portal", A + t * (s_pc - 1.45), t, out, 2.9, 0.12, 12.98, 13.24)   # continuous sill
    C = A + t * s_pc
    old_portal(mb, C, t, out)
    portal_ramps(mb, C, t, out)
    crest_1932(mb, C, t, out)

    def bay_details(A_, t_, o_, uc):
        # herringbone spandrel between floors 1 and 2 on a stone strip, framed panel lines under the floor-1
        # sills, two-course corbelled head over the floor-2 windows (2015 NE-corner photo, ruler-scaled)
        mb.box("brick_pat", A_ + t_ * (uc - 0.85), t_, o_, 1.7, 0.03, 7.4, 8.6)
        mb.box("stone", A_ + t_ * (uc - 0.95), t_, o_, 1.9, 0.06, 7.3, 7.4)
        mb.box("brick_old", A_ + t_ * (uc - 0.8), t_, o_, 1.6, 0.04, 3.48, 3.52)
        mb.box("brick_old", A_ + t_ * (uc - 0.8), t_, o_, 1.6, 0.04, 4.10, 4.14)
        mb.box("brick_old", A_ + t_ * (uc - 0.975), t_, o_, 1.95, 0.04, 11.55, 11.75)
        mb.box("brick_old", A_ + t_ * (uc - 1.075), t_, o_, 2.15, 0.08, 11.75, 11.9)

    for uc in bay_at:
        bay_details(A, t, out, uc)
    for uu, so in ((s_pc - pv, 0.10), (s_pc + pv, 0.10), (0.40, 0.10), (L - 0.35, 0.03)):  # copper downpipes (M21, M23)
        mb.box("copper", A + t * (uu - 0.08) + out * so, t, out, 0.16, 0.14, 0.0, 15.6)
    # NE end (u = L): 4 bays
    # r05 (review_r04 E8): the NE end basement openings are glass-block panels in the latest photo (M05, 2015);
    # research notes they may have changed in later renovations
    fam_ne = dict(fam, pitch=4.0, rows=[("b", 0.4, 2.25, 1.6, 0, None, "glassblock_grid")] + list(fam["rows"][1:]))
    facade(mb, uv(L, 19.55), uv(L, 0), 16.2, fam_ne, bands=old_bands)
    A2, B2 = Vector(uv(L, 19.55)), Vector(uv(L, 0))
    t2 = (B2 - A2).normalized()
    o2 = Vector((t2.y, -t2.x))
    for uc in bays(19.55, fam_ne)[0]:
        bay_details(A2, t2, o2, uc)
    # SE face (court side): same family where it rises above neighbours
    facade(mb, uv(0, 19.55), uv(L, 19.55), 16.2, fam, bands=old_bands)
    # SW end (u = 0): mostly behind Gatewood; the exposed strip carries one window column (M02, M12)
    sw_ops = [(0.55, 1.75, r[1], r[2], 1, r[5]) for r in fam["rows"]]
    facade(mb, uv(0, 0), uv(0, 19.55), 16.2, None, openings_extra=sw_ops, wall_mat="brick_old", bands=old_bands)
    # roof: truncated hip, eave 16.2, crest 19.0 (LiDAR), flat crown membrane, terracotta vents
    rp = [Vector(p) for p in poly]
    hip_roof(mb, rp, 16.25, [6.0] * 4, 19.0, "tile_old", "memb_dark", over=0.5, fascia="copper")
    # r04: uv is left-handed, so walk the rooftop boxes counter-clockwise in xy (outer face = brick, not int_wall)
    q = ccw([uv(32.0, 12.4), uv(47.3, 12.4), uv(47.3, 19.6), uv(32.0, 19.6)])
    for i in range(4):
        facade(mb, q[i], q[(i + 1) % 4], 19.35, None, wall_mat="brick_old", z_bottom=16.2)
    flat(mb, "memb_dark", q, 19.35)
    coping(mb, q, 19.45)
    q = ccw([uv(42.0, 19.6), uv(47.3, 19.6), uv(47.3, 23.6), uv(42.0, 23.6)])
    for i in range(4):
        facade(mb, q[i], q[(i + 1) % 4], 19.8, None, wall_mat="brick_old", z_bottom=11.7, ignore=("w1929",))
    flat(mb, "memb_dark", q, 19.8)
    coping(mb, q, 19.9)
    # r06 (review_r05 E10): central penthouse detail read on the M16/M17 aerials (sizes are estimates): louvred
    # intake panels on the exposed SE (court) and NE faces, a steel door on the SE face, rooftop air handler and
    # exhaust fans (the mall-side face is buried by the hip crown at 19.0)
    for u0 in (33.0, 36.4):
        louvre(mb, uv(u0, 19.6), U2, V2, 2.6, 16.9, 18.9)
    louvre(mb, uv(47.3, 17.6), V2, U2, 1.8, 17.6, 18.9)
    mb.box("metal_dark", uv(40.0, 19.6), U2, V2, 1.0, 0.05, 16.25, 18.4)       # SE door (estimate)
    mb.box("stone", uv(39.85, 19.6), U2, V2, 1.3, 0.08, 18.4, 18.55)            # its head
    roof_unit(mb, (35.2, 15.2), (5.0, 3.4), 19.8, 1.35, fans=2)
    roof_unit(mb, (41.6, 15.4), (3.0, 2.4), 19.8, 1.0, fans=1)
    for u in (11.0, 23.0, 37.0, 49.5, 55.5):
        c = uv(u, 10.6)
        cyl(mb, "vent", c, 0.42, 18.95, 19.75)
        cyl(mb, "vent", c, 0.55, 19.75, 19.9)


# ---------------------------------------------------------------- Gatewood (r03)
def build_g1(mb):
    """Gatewood mall wing: NW face uses the GIS pilaster rhythm (piers at v=2.30, bays at v=2.50). r03: Gatewood
    bands, soldier-course heads, stone caps on the narrow piers and bands on the wide piers, returns to the eave."""
    fam = FAM["gw16"]
    z = 16.0
    # M02, M24 and I17 show tall paired sashes filling the recessed mall bays.
    # Retain a narrow brick shoulder at the returns and the documented F3 heads.
    rows = [
        ("1", 0.53, 3.83, 1.92, (0.48, 0.52), (0.79,), "gw_glass"),
        ("2", 8.48, 11.66, 1.92, (0.18, 0.82), (0.34, 0.72), "gw_glass"),
        ("3", 13.25, 15.35, 1.50, (0.20, 0.80), (0.45, 0.80), "gw_glass"),
    ]

    def bay_windows(u0, u1):
        c = (u0 + u1) / 2
        return [(c - r[3] / 2, c + r[3] / 2, r[1], r[2], r[4], r[5]) for r in rows]

    segs = [(-28.61, -26.09, 2.30, "corner"), (-26.09, -25.87, 2.50, None), (-25.87, -20.91, 3.82, "portal"),
            (-20.91, -20.71, 2.50, None), (-20.71, -18.27, 2.30, "pier"), (-18.27, -16.04, 2.50, "bay"),
            (-16.04, -15.02, 2.30, None), (-15.02, -12.79, 2.50, "bay"), (-12.79, -11.77, 2.30, None),
            (-11.77, -9.54, 2.50, "bay"), (-9.54, -8.53, 2.30, None), (-8.53, -6.29, 2.50, "bay"),
            (-6.29, -3.76, 2.30, "pier")]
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
                   (B - A).normalized(), Vector((-(B - A).y, (B - A).x)).normalized() * -1, 0.8, 0.06, 0.7, 1.5)
            # r05 (review_r04 E9): the corner stone carries the date '2011' (M02)
            tq = (B - A).normalized()
            Pq = A + tq * 1.25 + Vector((tq.y, -tq.x)) * 0.115
            TEXTS.append(("GW_Cornerstone_2011", "2011", 0.2, (Pq.x, Pq.y, 1.02), math.atan2(tq.y, tq.x), "letter"))
        facade(mb, A, B, z, None, openings_extra=ex, wall_mat="brick_gw", ignore=("g1",), bands=GW_BANDS16,
               heads="brick_soldier")
        if v == 2.30 and kind is None:  # stone caps on the narrow piers (2024 Commons photo)
            c = (u0 + u1) / 2
            mb.box("stone", uv(c - 0.55, v - 0.12), U2, V2, 1.02, 0.22, 3.31, 3.54)
        elif kind in ("pier", "corner"):
            mb.box("stone", uv(u0, v - 0.08), U2, V2, u1 - u0, 0.22, 3.31, 3.54)
    for u in (-26.09, -20.71, -18.27, -16.04, -15.02, -12.79, -11.77, -9.54, -8.53, -6.29):
        mb.box("brick_gw", uv(u, 2.30), V2, U2, 0.2, 0.001, 0.0, z)  # returns between the 2.30 and 2.50 planes
    # NE face, walked ccw (v 14.30 -> 2.30) so 'out' points away from g1; the part hidden by gw_low (v > 5.15,
    # below 13.3) is dropped by runs() and replaced by the int_gw party wall
    facade(mb, uv(-3.76, 14.30), uv(-3.76, 2.30), z, FAM["gw16"], bands=GW_BANDS16, ignore=("g1",))
    facade(mb, uv(-28.61, 14.30), uv(-3.76, 14.30), z, FAM["gw16"], bands=GW_BANDS16)
    # The M24 lamp partly masks the third of four return bays.
    facade(mb, uv(-28.61, 2.30), uv(-28.61, 14.30), z, fam, bands=GW_BANDS16,
           bay_at=(1.65, 4.47, 7.29, 10.11), pier_at=(3.06, 5.88, 8.70))
    q = [Vector(uv(-28.61, 2.30)), Vector(uv(-3.76, 2.30)), Vector(uv(-3.76, 14.30)), Vector(uv(-28.61, 14.30))]
    hip_roof(mb, q, 16.0, [6.0] * 4, 19.0, "tile_gw", "tile_gw", over=0.6)


def arch_keystone(mb, C, t, out, zs, r0, r1, d0, d1):
    ring(mb, "stone", C, t, out, zs, r0, r1, 83, 97, d0, d1, n=3)


def gw_portal(mb, A, B, v_door):
    """Gatewood portal bay (r03 rebuild; 2024 Commons view, Scholer 0727-35, study photos x483-x486), walked NE -> SW
    from A (u -20.91) to B (u -25.87) on the v = 2.30 plane: limestone arch on square piers (plinth, two fillets,
    capital) with a flat lintel carrying the bronze 'ROGER B. GATEWOOD WING' plaque, a moulded voussoir ring with
    keystone and brick tympanum, an open porch (stone soffit, paving) in front of the recessed glazed entry, a glazed
    side door SW of the arch, and the two-bay upper wall with a continuous floor-2 sill, the floor-3 stringcourse
    and the eave frieze."""
    A, B = Vector(A), Vector(B)
    L = (B - A).length
    t = (B - A) / L
    out = Vector((t.y, -t.x))
    inw = -out
    rec = v_door - 2.30
    zs, sc, r_in, r_out = 5.35, 2.0, 1.42, 2.05
    pf = 0.55

    def at(s, d=0.0):
        return A + t * s + out * d

    # porch: paving, side walls, soffit and the glazed back wall at v_door
    mb.box("stone", at(-0.05, pf), t, inw, 4.1, pf + rec, 0.0, 0.06)
    for s0, s1 in ((-0.3, 0.0), (4.0, 4.12)):
        mb.box("brick_gw", at(s0, -0.15), t, inw, s1 - s0, rec - 0.15, 0.0, 4.8)
    mb.box("stone", at(0.0, -0.15), t, inw, 4.0, rec - 0.15, 4.8, 5.0)
    D = at(0.0, -rec)
    window(mb, D, t, out, 0.6, 3.4, 0.06, 4.6, 3, [0.78], inset=0.05, glass="door_glass")
    for (a_, b_, za, zb) in rect_fill(0.0, 4.0, 0.0, 7.8, [(0.6, 3.4, 0.06, 4.6)]):
        wbox(mb, "brick_gw", "int_wall_gw", D, t, out, a_, b_, za, zb, 0.0, 4.0, 0.0, 7.8, th=0.3, gi=0.05)
    # arch piers
    for s0, s1 in ((-0.05, 1.0), (3.0, 4.05)):
        w = s1 - s0
        mb.box("stone", at(s0, pf), t, inw, w, pf + 0.15, 0.0, zs - 0.35)
        mb.box("stone", at(s0 - 0.04, pf + 0.05), t, inw, w + 0.08, pf + 0.2, 0.0, 1.1)
        for z0, z1 in ((1.25, 1.43), (4.15, 4.3)):
            mb.box("stone", at(s0 - 0.02, pf + 0.03), t, inw, w + 0.04, pf + 0.18, z0, z1)
        mb.box("stone", at(s0 - 0.06, pf + 0.07), t, inw, w + 0.12, pf + 0.22, zs - 0.35, zs)
    # lintel with the bronze plaque and lettering
    mb.box("stone", at(1.0, 0.5), t, inw, 2.0, 0.65, 4.8, 5.3)
    mb.box("bronze_dark", at(1.15, 0.515), t, inw, 1.7, 0.015, 4.85, 5.2)
    C = at(sc, 0.518)
    hdg = math.atan2(t.y, t.x)
    TEXTS.append(("GW_Plaque_0", "ROGER B. GATEWOOD WING", 0.13, (C.x, C.y, 5.03), hdg, "bronze"))
    TEXTS.append(("GW_Plaque_1", "OF MECHANICAL ENGINEERING", 0.085, (C.x, C.y, 4.885), hdg, "bronze"))
    # voussoir ring with inner and outer fasciae, keystone, tympanum
    Cc = at(sc)
    n = 18

    def ring(r0, r1, d0, d1, mat):
        for i in range(n):
            a0, a1 = math.pi * i / n, math.pi * (i + 1) / n
            p = [(r0, a0), (r1, a0), (r1, a1), (r0, a1)]
            qf = [Vector(((Cc + t * (r * math.cos(a)) + out * d1).x, (Cc + t * (r * math.cos(a)) + out * d1).y,
                          zs + r * math.sin(a))) for r, a in p]
            qb = [Vector(((Cc + t * (r * math.cos(a)) + out * d0).x, (Cc + t * (r * math.cos(a)) + out * d0).y,
                          zs + r * math.sin(a))) for r, a in p]
            mb.poly(mat, qf[::-1])
            for k in range(4):
                mb.poly(mat, [qf[k], qb[k], qb[(k + 1) % 4], qf[(k + 1) % 4]])

    ring(r_in, r_out, 0.0, 0.5, "stone")
    ring(r_in, r_in + 0.1, 0.5, 0.55, "stone")
    ring(r_out - 0.1, r_out, 0.5, 0.55, "stone")
    arch_keystone(mb, Cc, t, out, zs, r_in + 0.14, r_out + 0.075, 0.50, 0.58)
    tym = [Vector(((Cc + t * (r_in * math.cos(math.pi * i / n)) - out * 0.05).x,
                   (Cc + t * (r_in * math.cos(math.pi * i / n)) - out * 0.05).y, zs + r_in * math.sin(math.pi * i / n)))
           for i in range(n + 1)]
    mb.poly("brick_gw", tym[::-1])
    mb.box("brick_gw", at(1.0, 0.0), t, inw, 2.0, 0.1, 5.3, zs)
    spand = [Vector((at(-0.05).x, at(-0.05).y, zs)), Vector((at(-0.05).x, at(-0.05).y, 7.8)),
             Vector((at(4.05).x, at(4.05).y, 7.8)), Vector((at(4.05).x, at(4.05).y, zs))]
    spand += [Vector(((Cc + t * (r_out * math.cos(math.pi * i / n))).x, (Cc + t * (r_out * math.cos(math.pi * i / n))).y,
                      zs + r_out * math.sin(math.pi * i / n))) for i in range(1, n)]
    mb.poly("brick_gw", spand[::-1])
    # glazed side door SW of the arch
    for (a_, b_, za, zb) in rect_fill(4.05, L, 0.0, 7.8, [(4.11, 4.89, 0.0, 3.55)]):
        wbox(mb, "brick_gw", "int_wall_gw", A, t, out, a_, b_, za, zb, 4.05, L, 0.0, 7.8)
    window(mb, A, t, out, 4.11, 4.89, 0.0, 3.55, 0, [0.77], glass="gw_glass")
    # upper wall: two windows per floor, continuous floor-2 sill, stringcourse, frieze
    holes = [(0.55, 2.05, 8.6, 11.7), (2.91, 4.41, 8.6, 11.7), (0.6, 2.0, 13.25, 15.35), (2.96, 4.36, 13.25, 15.35)]
    for (a_, b_, za, zb) in rect_fill(0.0, L, 7.8, 16.0, holes):
        wbox(mb, "brick_gw", "int_wall_gw", A, t, out, a_, b_, za, zb, 0.0, L, 7.8, 16.0)
    for (a_, b_, za, zb) in holes:
        window(mb, A, t, out, a_, b_, za, zb, (0.18, 0.82), (0.36, 0.73), glass="gw_glass")
        mb.box("brick_soldier", A + t * (a_ - 0.05), t, out, b_ - a_ + 0.1, 0.02, zb, zb + 0.22)
    mb.box("stone", A + t * 0.05, t, out, L - 0.1, 0.04, 8.45, 8.62)
    mb.box("stone", A, t, out, L, 0.18, 12.95, 13.25)
    mb.box("brick_gw", A, t, out, L, 0.06, 15.5, 15.75)


def build_gatewood(mb):
    build_g1(mb)
    # west wing: GIS north-south west wall, other walls on the courtyard block's 45-degree frame; eave 15.8
    g2 = ccw([tuple(p) for p in VOL["g2_west"]])
    build_quad_block(mb, g2, 15.8, FAM["gw16"], GW_BANDS16, lambda P: roof_g2(mb, P))
    # courtyard block: eave 20.0, equal 6.5 m hip bands rising to the 23.0 light-well rim, well floor 17.8
    g3 = ccw([tuple(p) for p in VOL["g3_court"]])
    S = [Vector(p) for p in VOL["g3_south"]]
    fam = FAM["gw20"]
    facade(mb, S[0], S[1], 20.0, fam, bands=GW_BANDS20, ignore=("g3",))
    facade(mb, S[1], S[2], 20.0, None, wall_mat="brick_gw", bands=GW_BANDS20, ignore=("g3",))
    rec_ops = [(0.5, 6.9, 0.0, 4.3, 5, 0.7, "door_glass")]  # recessed south entrance storefront
    facade(mb, S[2], S[3], 20.0, dict(fam, rows=fam["rows"][1:]), openings_extra=rec_ops, bands=GW_BANDS20,
           ignore=("g3",))
    facade(mb, S[3], S[4], 20.0, None, wall_mat="brick_gw", bands=GW_BANDS20, ignore=("g3",))
    facade(mb, S[4], S[5], 20.0, fam, bands=GW_BANDS20, ignore=("g3",))
    P = [Vector(p) for p in g3]
    for i in range(4):
        a, b = P[i], P[(i + 1) % 4]
        if a.y < -25 and b.y < -25:
            continue  # south edge handled above
        facade(mb, a, b, 20.0, fam, bands=GW_BANDS20)
    hip_roof(mb, P, 20.0, [6.5] * 4, 23.0, "tile_gw", "memb_white", over=0.6, well=([6.5] * 4, 23.0, 17.8))
    # low connector over the atrium (roof 12.7) with the five pyramid skylights over void B (r04: ANSWER 9, p46)
    for poly in VOL["gw_low"]:
        P = ccw([tuple(p) for p in poly])
        for i in range(len(P)):
            facade(mb, P[i], P[(i + 1) % len(P)], 13.3, FAM["gw13"], bands=GW_BANDS16[:1])
        slab(mb, P, [sky_poly(c, SKY_R) for c in skylights()], 12.7, 0.0, "memb_white", None, None)
        coping(mb, P, 13.3)
    for c in skylights():
        skylight(mb, c)
    for poly in VOL["gw_east"]:
        P = ccw([tuple(p) for p in poly])
        for i in range(len(P)):
            facade(mb, P[i], P[(i + 1) % len(P)], 19.2, dict(FAM["gw18"], end=0.45, pitch=2.9), bands=GW_BANDS16)
        flat(mb, "memb_white", P, 17.8)
        coping(mb, P, 19.2)
    q = [uv(18.0, 43.0), uv(23.2, 43.0), uv(23.2, 52.6), uv(18.0, 52.6)]  # brick rooftop enclosure (LiDAR 21.7)
    for i in range(4):
        facade(mb, q[i], q[(i + 1) % 4], 21.7, None, wall_mat="brick_gw", z_bottom=17.8)
    flat(mb, "memb_white", [(p.x, p.y) for p in inset_poly([Vector(p) for p in q], [0.3] * 4)], 21.0)
    coping(mb, q, 21.75)
    for k in range(2):
        mb.box("metal_dark", uv(18.6 + k * 2.5, 43.0), U2, -V2, 1.6, 0.04, 18.6, 19.8)
    # r06 (review_r05 E10): SW mechanical penthouse (M16, M17; sizes estimated): louvre bands on the long faces,
    # air-handling units with fan hoods on its roof, an exhaust fan curb
    for v0 in (44.0, 47.6):
        louvre(mb, uv(18.0, v0), V2, -U2, 3.0, 18.4, 20.9)
        louvre(mb, uv(23.2, v0), V2, U2, 3.0, 18.4, 20.9)
    roof_unit(mb, (20.6, 45.4), (3.4, 3.2), 21.0, 1.6, fans=2)
    roof_unit(mb, (20.6, 50.4), (2.8, 2.4), 21.0, 1.1, fans=1)
    q = [uv(10.8, 31.0), uv(23.0, 31.0), uv(23.0, 36.8), uv(10.8, 36.8)]  # ribbed metal-clad box (M13, LiDAR 16.3)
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
    build_annex_108(mb)


# ======================================================================== r04 overrides: 1929 and 1942/1948 wings
# Appended by assemble_r03.py --rev r04 after ext.py. Explicit per-face openings replace the r5 uniform families
# (M16 2022 aerial, M17 2023 6-inch ortho, M19 2015 NW aerial, 2015 study photo); positions along each face are
# estimates read from the rectified aerials (change_log.md r04). Roofs follow r5 (LiDAR); the r5 brick link across
# the light court is replaced by the rooftop duct seen on M16/M17; rooftop boxes are walked counter-clockwise so
# their brick (not the interior finish) faces outward.


def lozenge(mb, mat, A, t, out, s, zc, hw, hh, d=0.02):
    """Brick diamond panel on a wall face (front + 4 sides, d proud)."""
    pts = [(hw, 0.0), (0.0, hh), (-hw, 0.0), (0.0, -hh)]
    F = [_wp(A, t, out, s + x, d, zc + z) for x, z in pts]
    Bk = [_wp(A, t, out, s + x, 0.0, zc + z) for x, z in pts]
    mb.poly(mat, F)
    for i in range(4):
        j = (i + 1) % 4
        mb.poly(mat, [F[i], Bk[i], Bk[j], F[j]])


def _fr4(a, b):
    A, B = Vector(a), Vector(b)
    t = (B - A).normalized()
    return A, B, t, Vector((t.y, -t.x))


def build_1929(mb):
    """1929 laboratory wing (r04): NE face with paired windows between brick piers and a narrow end column, SE end
    with two floors of wide windows over the G044B window, G044 receiving door and GS03 stair door / window (REQ
    12e), SW face with the loading-dock overhead door and two window columns; r5 roof (flat membrane behind a
    parapet, central red gable)."""
    bands = [(1.25, 1.45, 0.1, "stone")]
    rows = {r[0]: r for r in FAM["1929"]["rows"]}
    # NE face (light court), walked SE -> NW: s = 67.38 - v
    A, B, t, out = _fr4(uv(48.1, 67.38), uv(48.1, 19.55))
    ops = []
    for v in (27.6, 32.8, 38.0, 43.1, 48.3, 53.5, 58.6, 63.8):
        sc = 67.38 - v
        for c in (sc - 1.0375, sc + 1.0375):   # r04 (REQ 12c): two 1.775 m sashes about a 0.30 m mullion
            for lab in ("b", "1", "2", "3"):
                if lab == "3" and abs(v - 32.8) < 0.1:
                    continue  # the rooftop duct enters the wall here
                za, zb = rows[lab][1], rows[lab][2]
                if lab == "b":
                    ops.append((c - 0.8875, c + 0.8875, za, zb, 1, None, "glass_dark"))
                else:
                    ops.append((c - 0.8875, c + 0.8875, za, zb, 1, 0.7))
    sn = 67.38 - 23.8  # narrow window column next to the 1932 bar
    for lab in ("1", "2", "3"):
        ops.append((sn - 0.35, sn + 0.35, rows[lab][1], rows[lab][2], 0, 0.7))
    facade(mb, A, B, 13.0, None, openings_extra=ops, wall_mat="brick_old", bands=bands)
    for v in (25.0, 30.2, 35.4, 40.55, 45.7, 50.9, 56.05, 61.2, 66.4):   # r04 (REQ 12c): ~1.15 m pilasters
        mb.box("brick_old", A + t * (67.38 - v - 0.575), t, out, 1.15, 0.12, 1.4, 12.4)
    # SE end: s = u - 26.8. r04 (research REQ 12e, I02 / M14 plans): G044B window (under the FID108 canopy), G044
    # receiving door (personnel leaf + coiling door, NE of the annex), GS03 stair exit door and stair window; the
    # F1 / F2 wide windows are unchanged (G heights under the canopy are estimates)
    A, B, t, out = _fr4(uv(26.8, 67.38), uv(48.1, 67.38))
    ops = [(sc - 1.3, sc + 1.3, rows[lab][1], rows[lab][2], 3, 0.7) for sc in (2.7, 8.0, 13.3, 18.6)
           for lab in ("2", "3")]
    ops.append((1.05, 2.90, 1.5, 3.4, 1, 0.6))                      # G044B window
    ops.append((15.9, 17.7, rows["1"][1], rows["1"][2], 1, 0.7))    # GS03 stair window
    ops.append((9.1, 10.0, 0.0, 2.3, 0, None, "metal_dark"))         # G044 personnel leaf
    ops.append((10.0, 12.65, 0.0, 3.1, 0, None, "void"))             # G044 coiling door (below)
    ops.append((13.0, 13.95, 0.0, 2.3, 0, None, "metal_dark"))       # GS03 stair exit door
    facade(mb, A, B, 13.0, None, openings_extra=ops, wall_mat="brick_old", bands=bands,
           gaps=[(9.0, 12.75), (12.9, 14.05)])
    mb.box("metal_panel", A + t * 10.0 - out * 0.15, t, -out, 2.65, 0.06, 0.0, 3.1)   # coiling door curtain
    for k in range(1, 11):
        mb.box("metal_dark", A + t * 10.0 - out * 0.12, t, out, 2.65, 0.02, k * 0.28, k * 0.28 + 0.02)
    mb.box("metal_dark", A + t * 9.95, t, out, 2.75, 0.30, 3.1, 3.45)   # coil housing under the canopy
    # SW face: s = v - 19.55; loading-dock overhead door under two window columns
    A, B, t, out = _fr4(uv(26.8, 19.55), uv(26.8, 67.38))
    d0, d1 = 37.85, 41.05
    ops = [(d0, d1, 1.2, 3.55, 0, None, "void")]
    ops += [(sc - 1.3, sc + 1.3, rows[lab][1], rows[lab][2], 3, 0.7) for sc in (39.05, 44.25) for lab in ("2", "3")]
    facade(mb, A, B, 13.0, None, openings_extra=ops, wall_mat="brick_old", bands=bands, gaps=[(d0, d1)])
    mb.box("metal_panel", A + t * d0 - out * 0.15, t, -out, d1 - d0, 0.06, 1.2, 3.55)  # overhead door
    for k in range(1, 8):
        mb.box("metal_dark", A + t * d0 - out * 0.12, t, out, d1 - d0, 0.02, 1.2 + k * 0.29, 1.22 + k * 0.29)
    # roof (r5, LiDAR): flat membrane behind the parapet, central red gable hipped at the SE end
    poly = ccw([tuple(p) for p in VOL["w1929"]])
    P = [Vector(p) for p in poly]
    ip = inset_poly(P, [0.3] * 4)
    flat(mb, "memb_weathered", [(p.x, p.y) for p in ip], 11.7)
    coping(mb, P, 13.0)
    for i in range(4):
        a, b = ip[i], ip[(i + 1) % 4]
        mb.poly("brick_old", [Vector((b.x, b.y, 11.7)), Vector((a.x, a.y, 11.7)), Vector((a.x, a.y, 12.9)),
                              Vector((b.x, b.y, 12.9))])
    # M16/M17: 58% ridge strip, offset toward the SW with a wider NE roof deck.
    u0, u1, ur = 28.15, 40.60, 34.375
    v0, v1, vh = 19.55, 66.0, 61.0
    a, b, c, d = uv(u0, v0), uv(u1, v0), uv(u1, v1), uv(u0, v1)
    r0, r1 = uv(ur, v0), uv(ur, vh)

    def P3(p, z):
        return Vector((p.x, p.y, z))
    zr, ze = 14.9, 11.75
    mb.poly("tile_1929", [P3(a, ze), P3(d, ze), P3(r1, zr), P3(r0, zr)][::-1])
    mb.poly("tile_1929", [P3(b, ze), P3(r0, zr), P3(r1, zr), P3(c, ze)][::-1])
    mb.poly("tile_1929", [P3(d, ze), P3(c, ze), P3(r1, zr)][::-1])
    mb.poly("brick_old", [P3(a, ze), P3(r0, zr), P3(b, ze)][::-1])


def build_1942(mb):
    """1942/1948 east wing (r04): NE face with the aerial bay rhythm, a steel exit door, a narrow stair window and
    the glass-block entrance (stone surround, half-round medallion, lamp, steps), brick diamonds under the
    parapet; SE end with paired doors; SW light-court face on a 3.77 m rhythm; r5 roofs and penthouse; rooftop
    duct from the 1929 wing to the penthouse (M16, M17) instead of the r5 brick link; M16/M17 roof hatches."""
    bands = [(1.15, 1.35, 0.1, "stone")]
    fam = FAM["1942"]
    rows = {r[0]: r for r in fam["rows"]}

    def bay_ops(sc, labs=("b", "1", "2"), tr=None):
        return [(sc - rows[l][3] / 2, sc + rows[l][3] / 2) + tuple(rows[l][1:3]) +
                ((rows[l][4], tr if (tr is not None and l != "b") else rows[l][5])) +
                tuple(rows[l][6:7]) for l in labs]

    # NE face, walked SE -> NW: s = 67.33 - v
    A, B, t, out = _fr4(uv(69.42, 67.33), uv(69.42, 19.55))

    def bx(mat, s0, s1, d0, d1, z0, z1):
        mb.box(mat, A + t * s0 + out * d0, t, out, s1 - s0, d1 - d0, z0, z1)

    reg = sorted(67.33 - v for v in (21.8, 25.3, 28.8, 32.3, 45.3, 49.0, 52.6, 56.3, 60.6, 64.9))
    # r06 (review_r05 W2; schedule 1.B): the 1942 office bays 8-10 (v 45.3, 49.0, 52.6) carry 2x3 sash
    offices = [67.33 - v for v in (45.3, 49.0, 52.6)]
    ops = [o for sc in reg for o in bay_ops(sc, tr=([1 / 3, 2 / 3] if min(abs(sc - x) for x in offices) < 0.1
                                                    else None))]
    sx = 67.33 - 34.8  # steel exit door with a floor-2 window above
    ops.append((sx - 0.5, sx + 0.5, 0.3, 2.6, 0, None, "metal_dark"))
    ops += bay_ops(sx, ("2",))
    sn = 67.33 - 37.5  # narrow stair window
    ops += [(sn - 0.35, sn + 0.35, rows[l][1], rows[l][2], 0, 0.7) for l in ("1", "2")]
    se = 67.33 - 41.3  # glass-block entrance
    ops.append((se - 0.95, se + 0.95, 0.6, 2.8, 1, 0.82, "door_glass"))
    # r06 (review_r05 W2; schedule 1.B, M07 east-elevation photo): 8-column x 12-row glass-block stair window,
    # z 3.8-7.2, built block by block (0.20 x 0.26 m units, 0.025 m light mortar) in a void opening
    gb0, gb1, gz0, gz1 = se - 0.95, se + 0.95, 3.8, 7.2
    ops.append((gb0, gb1, gz0, gz1, 0, None, "void"))
    facade(mb, A, B, 8.4, None, openings_extra=ops, wall_mat="brick_old", bands=bands,
           gaps=[(24.4, 27.7), (sx - 0.6, sx + 0.6)])
    bx("concrete_ext", gb0, gb1, -0.24, -0.20, gz0, gz1)               # mortar bed behind the blocks
    cw, ch = (gb1 - gb0) / 8, (gz1 - gz0) / 12
    for i in range(8):
        for j in range(12):
            bx("glassblock_unit", gb0 + i * cw + 0.0125, gb0 + (i + 1) * cw - 0.0125, -0.20, -0.12,
               gz0 + j * ch + 0.0125, gz0 + (j + 1) * ch - 0.0125)
    bx("stone", gb0 - 0.08, gb1 + 0.08, -0.12, 0.06, gz0 - 0.12, gz0)  # stone sill
    for s0 in (se - 1.3, se + 0.95):  # stone jambs, head, half-round medallion, lamp, four steps
        bx("stone", s0, s0 + 0.35, 0.0, 0.18, 0.0, 2.8)
    bx("stone", se - 1.3, se + 1.3, 0.0, 0.18, 2.8, 2.95)
    disc_seg(mb, "stone", A + t * se, t, out, 2.95, 0.5, 0, 180, 0.0, 0.18, n=12)
    bx("bronze", se - 0.08, se + 0.08, 0.18, 0.30, 3.05, 3.3)
    for (h, dpt) in ((0.15, 1.2), (0.3, 0.9), (0.45, 0.6), (0.6, 0.3)):
        bx("stone", se - 1.5, se + 1.5, 0.0, dpt, 0.0, h)
    for a_, b_ in zip(reg, reg[1:]):  # piers between neighbouring regular bays
        if b_ - a_ < 4.5:
            bx("brick_old", (a_ + b_) / 2 - 0.25, (a_ + b_) / 2 + 0.25, 0.0, 0.08, 1.3, 7.6)
    for sc in reg:
        lozenge(mb, "brick_soldier", A, t, out, sc, 7.8, 0.60, 0.38, d=0.045)
        lozenge(mb, "brick_pat", A, t, out, sc, 7.8, 0.47, 0.28, d=0.050)
    # SE end: s = u - 54.2
    A, B, t, out = _fr4(uv(54.2, 67.33), uv(69.42, 67.33))
    ops = [o for sc in (2.8, 12.0) for o in bay_ops(sc)] + bay_ops(7.6, ("2",))
    ops.append((6.4, 8.6, 0.3, 2.9, 1, 0.8, "door_glass"))
    facade(mb, A, B, 8.4, None, openings_extra=ops, wall_mat="brick_old", bands=bands, gaps=[(6.3, 8.7)])
    mb.box("stone", A + t * 6.2, t, out, 2.6, 0.45, 0.0, 0.3)  # step
    # SW light-court face: 12 bays
    facade(mb, uv(54.2, 19.55), uv(54.2, 67.33), 8.4, dict(fam, pitch=3.77, end=1.27), bands=bands)
    # roofs (r5, LiDAR): 1948 part 7.6, 1942 part 7.9, parapet 8.3, cross parapet
    poly = ccw([tuple(p) for p in VOL["w1942"]])
    P = [Vector(p) for p in poly]
    ip = inset_poly(P, [0.3] * 4)
    for (va, vb, zr) in ((19.85, 38.65, 7.6), (38.95, 67.03, 7.9)):
        flat(mb, "memb_weathered", [uv(54.5, va), uv(69.12, va), uv(69.12, vb), uv(54.5, vb)], zr)
    coping(mb, P, 8.4)
    for i in range(4):
        a_, b_ = ip[i], ip[(i + 1) % 4]
        mb.poly("brick_old", [Vector((b_.x, b_.y, 7.6)), Vector((a_.x, a_.y, 7.6)), Vector((a_.x, a_.y, 8.3)),
                              Vector((b_.x, b_.y, 8.3))])
    mb.box("brick_old", uv(54.5, 38.65), U2, V2, 14.62, 0.3, 7.6, 8.3)
    mb.box("stone", uv(54.5, 38.6), U2, V2, 14.62, 0.4, 8.3, 8.4)
    # 1948 lift/stair penthouse (11.3), walls from the roof (not from the parapet line)
    q = ccw([uv(58.0, 33.8), uv(63.5, 33.8), uv(63.5, 37.8), uv(58.0, 37.8)])
    for i in range(4):
        facade(mb, q[i], q[(i + 1) % 4], 11.3, None, wall_mat="brick_old", z_bottom=7.6, ignore=("w1942",))
    flat(mb, "memb_weathered", q, 11.3)
    coping(mb, q, 11.4)
    # rooftop duct (research ANSWER 9; M16, M17): 1929 NE wall -> across the light court -> elbow into the
    # penthouse NW wall (v 33.8); stiffener ribs every 2.4 m; steel legs only where it crosses the 1948 roof
    mb.box("duct", uv(48.1, 31.5), U2, V2, 15.1, 1.7, 8.42, 9.85)
    mb.box("duct", uv(61.5, 33.2), U2, V2, 1.7, 0.6, 8.42, 9.85)
    for u in (50.5, 52.9, 55.3, 57.7, 60.1):
        mb.box("duct", uv(u - 0.04, 31.46), U2, V2, 0.08, 1.78, 8.38, 9.89)
    for u in (55.6, 57.9, 60.3):
        for v in (31.65, 33.05):
            mb.box("metal_dark", uv(u - 0.05, v - 0.05), U2, V2, 0.1, 0.1, 7.6, 8.42)
    for (u, v, zr, zt) in ((59.8, 25.8, 7.6, 8.25), (63.6, 25.8, 7.6, 8.25), (59.9, 46.3, 7.9, 8.35),
                           (63.7, 46.6, 7.9, 8.35), (59.9, 53.3, 7.9, 8.35), (60.0, 59.3, 7.9, 8.35)):
        hatch(mb, u, v, zr, zt)  # roof hatches with low domes (M16, M17, ANSWER 9)
    mb.box("metal_panel", uv(62.35, 64.75), U2, V2, 0.7, 0.7, 7.92, 8.6)  # hooded exhaust fan (M17, ANSWER 9)
    mb.box("metal_panel", uv(62.2, 64.6), U2, V2, 1.0, 1.0, 8.6, 8.68)
    mb.box("metal_dark", uv(62.3, 64.7), U2, V2, 0.8, 0.8, 8.68, 8.92)
    cyl(mb, "metal_panel", tuple(uv(63.25, 65.6)), 0.06, 7.92, 9.6)  # thin vent stack beside it


def hatch(mb, u, v, zr, zt):
    """Roof hatch with a low four-sided dome (M16, M17; ANSWER 9): 1.1 m metal curb, translucent dome to zt."""
    zc = zt - 0.15
    mb.box("metal_panel", uv(u - 0.55, v - 0.55), U2, V2, 1.1, 1.1, zr + 0.02, zc)
    lo = [Vector(uv(u + a, v + b)) for a, b in ((0.52, 0.52), (-0.52, 0.52), (-0.52, -0.52), (0.52, -0.52))]
    hi = [Vector(uv(u + a, v + b)) for a, b in ((0.25, 0.25), (-0.25, 0.25), (-0.25, -0.25), (0.25, -0.25))]
    for i in range(4):  # uv-CCW runs clockwise in world xy, so each side is listed j -> i to face out
        j = (i + 1) % 4
        mb.poly("glassblock", [(lo[j].x, lo[j].y, zc), (lo[i].x, lo[i].y, zc), (hi[i].x, hi[i].y, zt),
                               (hi[j].x, hi[j].y, zt)])
    mb.poly("glassblock", [(p.x, p.y, zt) for p in hi[::-1]])


def build_annex_108(mb):
    """FID108 single-storey annex on the 1929 SE end, r04 (research REQ 12e, I02 / M14 plans + 2018 LiDAR roof
    3.70-3.74): plan u 30.00-35.82, v 67.38-70.95, brick on a stone base, SE face with a pair of steel doors
    (u 31.3-32.7) and a single door (u 34.3-35.2); the flat roof continues as a canopy over u 28.0-39.5,
    v 67.38-75.1 on steel posts, white fascia (facade schedule). The G044 receiving door lies NE of the annex under
    the canopy (build_1929)."""
    bands = [(0.0, 0.45, 0.06, "stone")]
    zt = 3.72
    facade(mb, uv(30.0, 70.95), uv(35.82, 70.95), zt, None, wall_mat="brick_old", bands=bands,
           openings_extra=[(1.3, 2.7, 0.0, 2.3, 0, None, "metal_dark"), (4.3, 5.2, 0.0, 2.3, 0, None, "metal_dark")],
           gaps=[(1.2, 2.8), (4.2, 5.3)])
    facade(mb, uv(30.0, 67.38), uv(30.0, 70.95), zt, None, wall_mat="brick_old", bands=bands)
    facade(mb, uv(35.82, 70.95), uv(35.82, 67.38), zt, None, wall_mat="brick_old", bands=bands)
    mb.box("metal_dark", uv(31.99, 70.95), U2, V2, 0.02, 0.03, 0.0, 2.3)   # meeting stile of the pair
    mb.box("memb_gray", uv(28.0, 67.38), U2, V2, 11.5, 7.72, zt, zt + 0.28)  # roof / canopy deck
    for (p, ax, ay, la) in ((uv(28.0, 75.1), U2, V2, 11.5), (uv(28.0, 67.38), V2, U2, 7.72),
                            (uv(39.5, 67.38), V2, U2, 7.72)):  # white fascia on the free edges
        mb.box("memb_white", Vector(p) - Vector(ay) * 0.03, ax, ay, la, 0.06, zt - 0.06, zt + 0.34)
    for (u, v) in ((28.15, 74.95), (28.15, 71.2), (34.0, 74.95), (39.35, 74.95), (39.35, 71.2)):  # canopy posts
        mb.box("metal_dark", uv(u - 0.1, v - 0.1), U2, V2, 0.2, 0.2, 0.0, zt)


# ======================================================================== r04 overrides: portal, ramps, crest
# Appended by assemble_r03.py --rev r04 after ext.py / ext_r04.py. Sizes are estimates read from the 2025
# close-ups (M21 gallery_12, M23 msktd_06, M26 msktd_v12, M20 portal carving) scaled on the dark-bronze door
# frame taken as 2.0 m wide; see change_log.md r04 for the source of each value.


def carved_mat(name, color, dark, scale=9.0, strength=0.8):
    """Carved limestone (rosette band, spring blocks, crest): noise-driven bump plus a darker relief tint."""
    m, nt, b = principled(name, color, rough=0.9, spec=0.15)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = 6.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.35
    cr.color_ramp.elements[0].color = (*dark, 1)
    cr.color_ramp.elements[1].position = 0.65
    cr.color_ramp.elements[1].color = (*color, 1)
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = strength
    bp.inputs["Distance"].default_value = 0.02
    nt.links.new(tc.outputs["UV"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    m.diffuse_color = (*color, 1)
    return m


def _wp(C, t, out, x, d, z):
    q = C + t * x + out * d
    return Vector((q.x, q.y, z))


def ring(mb, mat, C, t, out, zc, r0, r1, a0, a1, d0, d1, n=8, inner=True, outer=True, caps=True):
    """Solid annular segment on a wall face: radii r0..r1 about (C, zc), angles a0..a1 in degrees (0 = +t,
    90 = up), depth d0..d1 along out. Outward normals; the back face (d0) is left open."""
    def P(r, a, d):
        return _wp(C, t, out, r * math.cos(math.radians(a)), d, zc + r * math.sin(math.radians(a)))
    ang = [a0 + (a1 - a0) * k / n for k in range(n + 1)]
    for k in range(n):
        a, b = ang[k], ang[k + 1]
        mb.poly(mat, [P(r0, a, d1), P(r1, a, d1), P(r1, b, d1), P(r0, b, d1)])
        if outer:
            mb.poly(mat, [P(r1, a, d1), P(r1, a, d0), P(r1, b, d0), P(r1, b, d1)])
        if inner and r0 > 1e-6:
            mb.poly(mat, [P(r0, b, d1), P(r0, b, d0), P(r0, a, d0), P(r0, a, d1)])
    if caps:
        mb.poly(mat, [P(r0, a0, d1), P(r0, a0, d0), P(r1, a0, d0), P(r1, a0, d1)])
        mb.poly(mat, [P(r1, a1, d1), P(r1, a1, d0), P(r0, a1, d0), P(r0, a1, d1)])


def disc_seg(mb, mat, C, t, out, zc, r, a0, a1, d0, d1, n=12, back=False):
    """Solid circular sector (half-disc, full disc) on a wall face, outward normals; back face optional."""
    full = a1 - a0 >= 359.99
    m = n if full else n + 1
    pts = [(r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), r * math.sin(math.radians(a0 + (a1 - a0) * k / n)))
           for k in range(m)]
    if not full:
        pts = [(0.0, 0.0)] + pts
    F = [_wp(C, t, out, x, d1, zc + z) for x, z in pts]
    Bk = [_wp(C, t, out, x, d0, zc + z) for x, z in pts]
    mb.poly(mat, F)
    for i in range(len(F)):
        j = (i + 1) % len(F)
        mb.poly(mat, [F[i], Bk[i], Bk[j], F[j]])
    if back:
        mb.poly(mat, Bk[::-1])


def octa_e(mb, mat, C, t, out, zc, hw, hh, ch, d0, d1):
    """Elongated (chamfered-rectangle) octagon on a wall face, half-width hw, half-height hh, chamfer ch."""
    pts = [(hw, -hh + ch), (hw, hh - ch), (hw - ch, hh), (-hw + ch, hh), (-hw, hh - ch), (-hw, -hh + ch),
           (-hw + ch, -hh), (hw - ch, -hh)]
    mb.poly(mat, [_wp(C, t, out, x, d1, zc + z) for x, z in pts])
    for i in range(8):
        (x0, z0), (x1, z1) = pts[i], pts[(i + 1) % 8]
        mb.poly(mat, [_wp(C, t, out, x0, d1, zc + z0), _wp(C, t, out, x0, d0, zc + z0),
                      _wp(C, t, out, x1, d0, zc + z1), _wp(C, t, out, x1, d1, zc + z1)])


def bar(mb, mat, p0, p1, w, h):
    """Rectangular bar from p0 to p1 (3D points), width w across in plan, height h (sloped rails)."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    n = Vector((-d.y, d.x, 0.0))
    n = (n.normalized() if n.length > 1e-9 else Vector((1.0, 0.0, 0.0))) * (w / 2)
    z = Vector((0.0, 0.0, h / 2))
    c0 = [p0 - n - z, p0 + n - z, p0 + n + z, p0 - n + z]
    c1 = [p1 - n - z, p1 + n - z, p1 + n + z, p1 - n + z]
    for i in range(4):
        j = (i + 1) % 4
        mb.poly(mat, [c0[i], c0[j], c1[j], c1[i]])
    mb.poly(mat, c0[::-1])
    mb.poly(mat, c1)


def slab4(mb, mat, q, zt, zb=0.0):
    """Prism over a plan polygon q with per-vertex top heights zt and a flat bottom zb (ramps, curbs, landing);
    the bottom face is left open (it sits on the ground)."""
    q = [Vector((p[0], p[1])) for p in q]
    zt = list(zt)
    n = len(q)
    if sum(q[i].x * q[(i + 1) % n].y - q[(i + 1) % n].x * q[i].y for i in range(n)) < 0:
        q, zt = q[::-1], zt[::-1]
    top = [Vector((p.x, p.y, z)) for p, z in zip(q, zt)]
    mb.poly(mat, top)
    for i in range(n):
        j = (i + 1) % n
        mb.poly(mat, [Vector((q[i].x, q[i].y, zb)), Vector((q[j].x, q[j].y, zb)), top[j], top[i]])


def old_portal(mb, C, t, out):
    """1932 entrance, r04 rebuild (M20, M21, M23, M26; research ANSWER 10): smooth inner order (soffit, reveal
    piers) with the lettered lintel across it at the spring line, continuous carved rosette band, smooth outer
    order with carved blocks at 45/135 degrees and a carved keystone, carved acanthus impost panels; recessed
    dark-bronze door frame (2.10 m) with paired glazed doors, a single-pane transom, a dark head band and a gridded
    fanlight (10 columns x 5 tiers) with a dark central ornament. Estimates scaled on the frontal M21 close-up.
    r04 (research REQ 12d/f): outer radius 2.15, smooth circular extrados - the 45/135 blocks end flush on the
    arc and only the apex keystone projects (0.07 m)."""
    C = Vector((C.x, C.y))
    # r05 (review_r04 E3): fanlight radius widened to the 2.10 m door frame (M21 gallery_10/12: the fanlight spans
    # the full door-frame width), inner order unchanged
    R0, R1, R2, R3 = 1.11, 1.34, 1.57, 2.08  # fanlight / inner order / carved band / outer order radii
    zs, zi, dp = 5.15, 4.64, -0.45           # spring line, impost (lintel bottom), door plane behind the wall face
    fi, fb, fo = 0.19, 0.29, 0.34              # fronts of the inner order, carved band and outer order
    S = "stone_portal"

    def bx(mat, x0, x1, d0, d1, z0, z1):
        mb.box(mat, C + t * x0 + out * d0, t, out, x1 - x0, d1 - d0, z0, z1)

    def rosette(x, z, d):
        """Eight-petal carved rosette (about 0.20 m) on a face at depth d."""
        disc_seg(mb, "stone_carved", C + t * x, t, out, z, 0.085, 0, 360, d, d + 0.025, n=12)
        for k in range(8):
            a = math.radians(22.5 + 45 * k)
            disc_seg(mb, "stone_carved", C + t * (x + 0.06 * math.cos(a)), t, out, z + 0.06 * math.sin(a), 0.032,
                     0, 360, d + 0.025, d + 0.045, n=8)
        disc_seg(mb, "stone_portal", C + t * x, t, out, z, 0.03, 0, 360, d + 0.025, d + 0.06, n=8)

    for sg in (-1, 1):
        def sx(a, b):
            return (a, b) if sg > 0 else (-b, -a)
        bx(S, *sx(1.05, R1), dp, fi, 0.35, zi)                    # inner reveal pier (continues the soffit)
        bx(S, *sx(1.05, R1), dp, fi + 0.04, 0.0, 0.35)            # its plinth
        bx(S, *sx(R1, R3), -0.05, fo, 0.35, zi)                   # outer pier (carved band zone + outer order)
        bx(S, *sx(R1, R3), -0.05, fo + 0.04, 0.0, 0.35)           # plinth
        bx("stone_carved", *sx(R1, R2 - 0.006), -0.05, fo + 0.03, zi, zs)  # carved impost panel under the band
        bx("stone_carved", *sx(R2 + 0.006, R3), -0.05, fo + 0.03, zi, zs)  # carved acanthus impost block
    bx(S, -R1, R1, dp, fi, zi, zs)                      # lettered lintel across the inner order (M20, M21)
    P = C + out * (fi + 0.0007)
    hdg = math.atan2(t.y, t.x)
    TEXTS.append(("Entrance_Name_0", "MECHANICAL", 0.18, (P.x, P.y, 4.97), hdg, "letter"))
    TEXTS.append(("Entrance_Name_1", "ENGINEERING", 0.18, (P.x, P.y, 4.78), hdg, "letter"))
    ring(mb, S, C, t, out, zs, R0, R1, 0, 180, dp, fi, n=16, caps=False)               # soffit + inner order
    ring(mb, "stone_carved", C, t, out, zs, R1, R2, 0, 180, dp, fb, n=16, caps=False)  # carved band
    rm_b = 0.5 * (R1 + R2)
    for k in range(1, 18):
        angle = math.pi * k / 18
        rosette(rm_b * math.cos(angle), zs + rm_b * math.sin(angle), fb)

    ring(mb, S, C, t, out, zs, R2, R3, 0, 180, -0.05, fo, n=24, caps=False)            # outer order
    rm = (R2 + R3) / 2
    ring(mb, "stone_carved", C, t, out, zs, R2, R3 + 0.07, 83, 97, -0.05, fo + 0.05, n=2)  # carved keystone (M20)
    for ang in (45, 135):  # carved square blocks with a boss, flush with the smooth extrados (M20, REQ 12f)
        ring(mb, "stone_carved", C, t, out, zs, R2, R3, ang - 10, ang + 10, -0.05, fo + 0.04, n=2)
        cb = C + t * (rm * math.cos(math.radians(ang)))
        disc_seg(mb, "stone_carved", cb, t, out, zs + rm * math.sin(math.radians(ang)), 0.12, 0, 360,
                 fo + 0.04, fo + 0.09, n=12)
    # recessed door assembly in the door plane
    D = C + out * dp
    bx(S, -1.05, 1.05, dp, 0.0, 0.0, 0.12)               # threshold
    bx("frame", -1.05, 1.05, dp, dp + 0.10, 4.25, zi)    # dark-bronze head band
    bx("frame", -1.05, -0.97, dp, dp + 0.10, 0.12, 4.25)  # frame stiles (frame 2.10 m wide, M21)
    bx("frame", 0.97, 1.05, dp, dp + 0.10, 0.12, 4.25)
    bx("frame", -0.97, 0.97, dp, dp + 0.10, 2.55, 2.84)  # transom bar
    bx("frame", -0.04, 0.04, dp, dp + 0.08, 0.12, 2.55)  # meeting stiles
    for (u0, u1) in ((-0.97, -0.04), (0.04, 0.97)):
        window(mb, D, t, out, u0, u1, 0.12, 2.55, 0, None, inset=0.0, glass="door_glass")
    window(mb, D, t, out, -0.97, 0.97, 2.84, 4.25, 0, None, inset=0.0, glass="door_glass")
    # fanlight: glass half-disc, arched frame, 10 x 5 muntin grid, dark central ornament
    disc_seg(mb, "glass", C, t, out, zs, R0, 0, 180, dp - 0.04, dp, n=16)
    ring(mb, "frame", C, t, out, zs, R0 - 0.06, R0, 0, 180, dp, dp + 0.05, n=16, caps=False)
    bx("frame", -R0, R0, dp, dp + 0.05, zs, zs + 0.06)
    for k in range(1, 10):
        x = -R0 + 2 * R0 * k / 10
        h = math.sqrt(max(0.0, (R0 - 0.03) ** 2 - x * x))
        if h > 0.1:
            bx("frame", x - 0.015, x + 0.015, dp, dp + 0.03, zs + 0.06, zs + h)
    for j in range(1, 5):
        z = zs + R0 * j / 5
        w = math.sqrt(max(0.0, (R0 - 0.03) ** 2 - (z - zs) ** 2))
        bx("frame", -w, w, dp, dp + 0.03, z - 0.015, z + 0.015)
    disc_seg(mb, "frame", C, t, out, zs + 0.06, 0.2, 0, 180, dp, dp + 0.06, n=10)



def portal_ramps(mb, C, t, out):
    """Concrete landing and the two accessible ramps in front of the 1932 portal (M21 gallery_12 close-up, M16
    2022 aerial): a short NE ramp along the wall and a wider SW ramp turning out to the walk, curbs and two-rail
    steel guards. Plan sizes are estimates read from the aerial; ground is flat in the library, so the rise
    (landing 0.12 m) is nominal."""
    C = Vector((C.x, C.y))
    zl, z0 = 0.12, 0.02
    M = "concrete_ext"

    def P(s, o):
        q = C + t * s + out * o
        return (q.x, q.y)

    def rail_line(p0, p1, za, zb):
        a, b = Vector(P(*p0)), Vector(P(*p1))
        k = max(1, int(round((b - a).length / 1.55)))
        for i in range(k + 1):
            q = a.lerp(b, i / k)
            zq = za + (zb - za) * i / k
            mb.box("steel", Vector((q.x - 0.025, q.y - 0.025)), Vector((1.0, 0.0)), Vector((0.0, 1.0)), 0.05, 0.05,
                   zq, zq + 0.97)
        for hgt in (0.70, 0.95):
            bar(mb, "steel", (a.x, a.y, za + hgt), (b.x, b.y, zb + hgt), 0.045, 0.045)

    slab4(mb, M, [P(-2.6, 0.0), P(2.7, 0.0), P(3.83, 2.2), P(-2.6, 2.2)], [zl] * 4)  # landing
    # NE ramp along the wall
    slab4(mb, M, [P(-2.6, 0.6), P(-2.6, 2.4), P(-11.6, 2.4), P(-11.6, 0.6)], [zl, zl, z0, z0])
    slab4(mb, M, [P(-2.6, 2.4), P(-2.6, 2.55), P(-11.6, 2.55), P(-11.6, 2.4)], [zl + 0.15, zl + 0.15, z0 + 0.15,
                                                                                 z0 + 0.15])
    rail_line((-2.6, 2.475), (-11.6, 2.475), zl + 0.15, z0 + 0.15)
    rail_line((-2.6, 0.66), (-11.6, 0.66), zl, z0)
    # SW ramp turning out to the walk; its SW curb continues the landing edge
    slab4(mb, M, [P(0.9, 2.2), P(3.83, 2.2), P(6.4, 7.2), P(3.2, 7.2)], [zl, zl, z0, z0])
    dx, do = 0.1334, -0.0686  # 0.15 m normal offset of the curb line (2.7, 0) -> (6.4, 7.2) toward +s
    slab4(mb, M, [P(2.7, 0.0), P(2.7 + dx, 0.0), P(3.83 + dx, 2.2 + do), P(3.83, 2.2)], [zl + 0.15] * 4)
    slab4(mb, M, [P(3.83, 2.2), P(3.83 + dx, 2.2 + do), P(6.4 + dx, 7.2 + do), P(6.4, 7.2)],
          [zl + 0.15, zl + 0.15, z0 + 0.15, z0 + 0.15])
    rail_line((2.77, 0.1), (3.9, 2.2), zl + 0.15, zl + 0.15)
    rail_line((3.9, 2.2), (6.47, 7.15), zl + 0.15, z0 + 0.15)
    rail_line((0.96, 2.3), (3.26, 7.15), zl, z0)


def relief(mb, mat, C, t, out, zc, pts, d0, d1):
    """Flat relief plate: polygon pts (x, z) about (C, zc), CCW seen from outside, extruded d0..d1 along out."""
    F = [_wp(C, t, out, x, d1, zc + z) for x, z in pts]
    Bk = [_wp(C, t, out, x, d0, zc + z) for x, z in pts]
    mb.poly(mat, F)
    for i in range(len(F)):
        j = (i + 1) % len(F)
        mb.poly(mat, [F[i], Bk[i], Bk[j], F[j]])


def crest_1932(mb, C, t, out, zc=8.80):
    """Carved limestone crest centred over the portal between the second- and third-floor windows (M20, M21,
    M23; research ANSWER 10): 1.46 x 0.80 m elongated octagon in a patterned-brick border, moulded frame, carved
    field with a relief shield and ribbon scrolls. Sizes and height are estimates scaled on the M21 door frame."""
    C = Vector((C.x, C.y))
    # M20: the field is a shallow 1.8:1 octagon, with its shield inside the frame.
    octa_e(mb, "brick_pat", C, t, out, zc, 0.97, 0.56, 0.15, 0.001, 0.019)
    octa_e(mb, "stone_portal", C, t, out, zc, 0.87, 0.48, 0.13, 0.020, 0.082)
    octa_e(mb, "stone_portal", C, t, out, zc, 0.79, 0.42, 0.11, 0.082, 0.104)
    octa_e(mb, "stone_carved", C, t, out, zc, 0.71, 0.35, 0.10, 0.104, 0.125)
    shield = [(0.20, 0.26), (-0.20, 0.26), (-0.20, -0.03), (-0.15, -0.18), (-0.08, -0.27), (0.0, -0.31),
              (0.08, -0.27), (0.15, -0.18), (0.20, -0.03)]
    relief(mb, "stone_carved", C, t, out, zc, shield, 0.125, 0.19)
    for sg in (-1, 1):  # ribbon scrolls either side of the shield, curled ends
        rib = [(0.22, -0.08), (0.38, -0.04), (0.38, 0.04), (0.22, 0.0)]
        relief(mb, "stone_carved", C, t, out, zc, [(sg * x, z) for x, z in (rib if sg > 0 else rib[::-1])],
              0.125, 0.16)
        disc_seg(mb, "stone_carved", C + t * (sg * 0.40), t, out, zc, 0.045, 0, 360, 0.125, 0.165, n=10)


def hip_roof(mb, poly, z_eave, ridge_d, z_ridge, roof_mat, top_mat=None, over=0.45, well=None, fascia="metal_dark",
             well_mat="precast_buff"):
    """Hipped / truncated-hip / hipped-ring roof on a convex quad (r5 body).
    ridge_d: per-edge inset of the crest polyline; well=(per-edge inset, z_inner_eave, z_floor) for a light well.
    r04: the light-well walls are buff precast with a row of dark windows per edge (M19 2015 NW aerial)."""
    poly = ccw([Vector(p) for p in poly])
    n = len(poly)
    ridge_d = per_edge(poly, ridge_d)
    outer = inset_poly(poly, [-over] * n)
    crest = inset_poly(poly, ridge_d)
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
        mb.poly(well_mat, [Vector((b.x, b.y, zf)), Vector((a.x, a.y, zf)), Vector((a.x, a.y, zi)),
                           Vector((b.x, b.y, zi))])
        L = (b - a).length
        if L > 2.0 and zi - zf > 3.0:
            tt = (b - a) / L
            nin = Vector((-tt.y, tt.x))
            k = max(1, int(L / 3.4))
            for j in range(k):
                uc = L * (j + 0.5) / k
                mb.box("glass_dark", a + tt * (uc - 0.65), tt, nin, 1.3, 0.03, zf + 0.6, min(zf + 2.8, zi - 0.3))
    flat(mb, top_mat or "memb_white", inner, zf)
    return crest


# ======================================================================== r03 interior: core helpers
# Levels, layouts and their evidence: research/second_pass/buildings/mechanical_engineering/interior_layout.md
import mathutils.geometry as MG

SQ2 = math.sqrt(2.0)


class Fr:
    """Local plan frame: p(a, b) = o + ax * a + ay * b (metres). box() normalises min/max, skips degenerate boxes."""

    def __init__(self, o, ax, ay):
        self.o, self.ax, self.ay = Vector(o), Vector(ax).normalized(), Vector(ay).normalized()

    def p(self, a, b):
        return self.o + self.ax * a + self.ay * b

    def pts(self, ab):
        return [tuple(self.p(a, b)) for a, b in ab]

    def box(self, mb, mat, a0, b0, a1, b1, z0, z1, fm=None, skip=()):
        a0, a1 = sorted((a0, a1))
        b0, b1 = sorted((b0, b1))
        z0, z1 = sorted((z0, z1))
        if a1 - a0 < 1e-3 or b1 - b0 < 1e-3 or z1 - z0 < 1e-3:
            return
        mb.box(mat, self.p(a0, b0), self.ax, self.ay, a1 - a0, b1 - b0, z0, z1, skip=skip, fm=fm)


BAR = Fr(uv(0, 0), U2, V2)                                    # a = u, b = v (1932/1929/1942 and the low connector)
GF = Fr(uv(-17.36, 13.47), (U2 + V2) / SQ2, (V2 - U2) / SQ2)  # courtyard block: a along the NE face, b to the SW


def slab(mb, outer, holes, z, th, top, bot=None, side=None):
    """Floor plate / ceiling / roof deck on an arbitrary polygon (xy) with holes: top face at z, optional
    downward face at z - th and optional edge faces."""
    rings = [[Vector((p[0], p[1], 0.0)) for p in r] for r in [outer] + list(holes)]
    allp = [p for r in rings for p in r]
    for tri in MG.tessellate_polygon(rings):
        a, b, c = (allp[i] for i in tri)
        if (b - a).cross(c - a).z < 0:
            b, c = c, b
        if top:
            mb.poly(top, [(q.x, q.y, z) for q in (a, b, c)])
        if bot:
            mb.poly(bot, [(q.x, q.y, z - th) for q in (a, c, b)])
    if side and th > 0:
        for r in rings:
            for i in range(len(r)):
                p, q = r[i], r[(i + 1) % len(r)]
                mb.poly(side, [(p.x, p.y, z - th), (q.x, q.y, z - th), (q.x, q.y, z), (p.x, p.y, z)])


def plate(mb, F, ab, holes_ab, z, th, top, bot, side="int_white"):
    slab(mb, F.pts(ab), [F.pts(h) for h in holes_ab], z, th, top, bot, side)


def rect(a0, b0, a1, b1):
    return [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]


def wall(mb, F, a0, b0, a1, b1, z0, z1, doors=(), mat="int_wall", th=0.15, wins=(), dh=2.2, dw=1.0):
    """Partition centred on an axis-aligned line of frame F. doors: centres along the wall (wood leaf in a dark
    frame); wins: (centre, width, sill z, head z) interior glazing in dark bronze frames."""
    along_a = abs(a1 - a0) >= abs(b1 - b0)
    s0, s1 = sorted((a0, a1)) if along_a else sorted((b0, b1))
    c = (b0 + b1) / 2 if along_a else (a0 + a1) / 2
    doors = [d for d in doors if s0 + 0.05 <= d - dw / 2 and d + dw / 2 <= s1 - 0.05]
    wins = [w for w in wins if s0 + 0.05 <= w[0] - w[1] / 2 and w[0] + w[1] / 2 <= s1 - 0.05]
    holes = [(d - dw / 2, d + dw / 2, z0, min(z1, z0 + dh)) for d in doors] + \
            [(w - ww / 2, w + ww / 2, za, zb) for w, ww, za, zb in wins]

    def bx(m, sa, sb, d0, d1, za, zb):
        if along_a:
            F.box(mb, m, sa, c + d0, sb, c + d1, za, zb)
        else:
            F.box(mb, m, c + d0, sa, c + d1, sb, za, zb)

    for (sa, sb, za, zb) in rect_fill(s0, s1, z0, z1, holes):
        bx(mat, sa, sb, -th / 2, th / 2, za, zb)
    e = th / 2 + 0.012
    for d in doors:
        zt = min(z1, z0 + dh)
        bx("door", d - dw / 2 + 0.04, d + dw / 2 - 0.04, -0.022, 0.022, z0, zt - 0.04)
        for s in (d - dw / 2, d + dw / 2 - 0.05):
            bx("frame", s, s + 0.05, -e, e, z0, zt)
        bx("frame", d - dw / 2, d + dw / 2, -e, e, zt - 0.05, zt)
    for w, ww, za, zb in wins:
        bx("rail_glass", w - ww / 2, w + ww / 2, -0.01, 0.01, za, zb)
        for s in (w - ww / 2, w + ww / 2 - 0.06):
            bx("frame", s, s + 0.06, -e, e, za, zb)
        bx("frame", w - ww / 2, w + ww / 2, -e, e, za, za + 0.06)
        bx("frame", w - ww / 2, w + ww / 2, -e, e, zb - 0.06, zb)
        n = int(ww / 1.6)
        for k in range(1, n + 1):
            s = w - ww / 2 + ww * k / (n + 1)
            bx("frame", s - 0.03, s + 0.03, -e, e, za, zb)


def lights(mb, F, a0, b0, a1, b1, z, sa=2.4, sb=2.4, pa=0.6, pb=1.2):
    """Emissive 0.6 x 1.2 ceiling panels on a grid, hung just below the ceiling at z."""
    a0, a1 = sorted((a0, a1))
    b0, b1 = sorted((b0, b1))
    na, nb = max(1, int((a1 - a0) / sa)), max(1, int((b1 - b0) / sb))
    for i in range(na):
        for j in range(nb):
            ca, cb = a0 + (a1 - a0) * (i + 0.5) / na, b0 + (b1 - b0) * (j + 0.5) / nb
            F.box(mb, "int_light", ca - pa / 2, cb - pb / 2, ca + pa / 2, cb + pb / 2, z - 0.025, z - 0.002,
                  skip=("top",))


def flight(mb, F, a0, b0, a1, b1, z0, z1, axis="b", rev=False, mat="terrazzo"):
    """Straight solid stair in the rectangle, rising z0 -> z1 along +axis (rev: along -axis); 0.17 m risers."""
    L = (b1 - b0) if axis == "b" else (a1 - a0)
    n = max(2, int(round((z1 - z0) / 0.17)))
    for k in range(n):
        s0, s1 = L * k / n, L * (k + 1) / n
        if rev:
            s0, s1 = L - s1, L - s0
        zt = z0 + (z1 - z0) * (k + 1) / n
        zb = max(z0, zt - 0.42)
        if axis == "b":
            F.box(mb, "int_white", a0, b0 + s0, a1, b0 + s1, zb, zt, fm={"top": mat})
        else:
            F.box(mb, "int_white", a0 + s0, b0, a0 + s1, b1, zb, zt, fm={"top": mat})


def ustair(mb, F, a0, b0, a1, b1, levels, mat="terrazzo", land=1.3):
    """Switch-back stair: up along b on the a0 half, half landing at b1, back along -b on the a1 half. The floor
    landings are the slabs at b0..b0+land (cut the slab holes over a0..a1, b0+land..b1)."""
    am = (a0 + a1) / 2
    for zl, zh in zip(levels, levels[1:]):
        zm = (zl + zh) / 2
        flight(mb, F, a0, b0 + land, am - 0.06, b1 - land, zl, zm, "b", mat=mat)
        F.box(mb, "int_white", a0, b1 - land, a1, b1, zm - 0.3, zm, fm={"top": mat})
        flight(mb, F, am + 0.06, b0 + land, a1, b1 - land, zm, zh, "b", rev=True, mat=mat)
    F.box(mb, "int_white", am - 0.06, b0 + land, am + 0.06, b1 - land, levels[0], levels[-1] + 1.0)
    F.box(mb, "wood", am - 0.08, b0 + land, am + 0.08, b1 - land, levels[-1] + 1.0, levels[-1] + 1.06)


def seg_rail(mb, P0, P1, z, h=1.07):
    """Glass balustrade with a wood handrail and a dark shoe along the segment P0 -> P1 (xy)."""
    P0, P1 = Vector(P0[:2]), Vector(P1[:2])
    d = P1 - P0
    L = d.length
    if L < 0.05:
        return
    t = d / L
    n = Vector((-t.y, t.x))
    mb.box("rail_glass", P0 - n * 0.012, t, n, L, 0.024, z + 0.05, z + h - 0.06)
    mb.box("wood", P0 - n * 0.045, t, n, L, 0.09, z + h - 0.06, z + h)
    mb.box("metal_rail", P0 - n * 0.035, t, n, L, 0.07, z, z + 0.05)


# ---------------------------------------------------------------- furniture (simple boxes, one mesh per material)
def table(mb, F, a, b, la, lb, z, top="desk", h=0.74):
    F.box(mb, top, a, b, a + la, b + lb, z + h - 0.04, z + h)
    if la >= lb:
        for s in (a + 0.06, a + la - 0.11):
            F.box(mb, "furn_dark", s, b + 0.08, s + 0.05, b + lb - 0.08, z, z + h - 0.04)
    else:
        for s in (b + 0.06, b + lb - 0.11):
            F.box(mb, "furn_dark", a + 0.08, s, a + la - 0.08, s + 0.05, z, z + h - 0.04)


def chair(mb, F, a, b, z, face="+b", mat="chair"):
    """Task chair centred at (a, b); the back is on the side opposite 'face' (r04: mat = shell colour)."""
    F.box(mb, mat, a - 0.23, b - 0.23, a + 0.23, b + 0.23, z + 0.42, z + 0.49)
    F.box(mb, "furn_dark", a - 0.03, b - 0.03, a + 0.03, b + 0.03, z, z + 0.42)
    off = {"+b": (0, -1), "-b": (0, 1), "+a": (-1, 0), "-a": (1, 0)}[face]
    if off[1]:
        bb = b + off[1] * 0.21
        F.box(mb, mat, a - 0.22, bb - 0.03, a + 0.22, bb + 0.03, z + 0.49, z + 0.92)
    else:
        aa = a + off[0] * 0.21
        F.box(mb, mat, aa - 0.03, b - 0.22, aa + 0.03, b + 0.22, z + 0.49, z + 0.92)


def bench(mb, F, a, b, la, lb, z, top="lab_top"):
    F.box(mb, "lab_base", a, b, a + la, b + lb, z, z + 0.86)
    F.box(mb, top, a - 0.03, b - 0.03, a + la + 0.03, b + lb + 0.03, z + 0.86, z + 0.91)


def machine(mb, F, a, b, la, lb, z, h=1.6):
    F.box(mb, "machine", a, b, a + la, b + lb, z, z + h * 0.62)
    F.box(mb, "machine", a + la * 0.15, b + lb * 0.2, a + la * 0.65, b + lb * 0.8, z + h * 0.62, z + h)
    F.box(mb, "lab_base", a + la * 0.65, b + lb * 0.3, a + la * 0.95, b + lb * 0.7, z + h * 0.62, z + h * 0.7)


def sofa(mb, F, a, b, la, lb, z, back="-b"):
    F.box(mb, "sofa", a, b, a + la, b + lb, z, z + 0.43)
    if back in ("-b", "+b"):
        bb = b if back == "-b" else b + lb - 0.2
        F.box(mb, "sofa", a, bb, a + la, bb + 0.2, z + 0.43, z + 0.82)
    else:
        aa = a if back == "-a" else a + la - 0.2
        F.box(mb, "sofa", aa, b, aa + 0.2, b + lb, z + 0.43, z + 0.82)


def wboard(mb, F, a0, b0, a1, b1, z):
    """Whiteboard 1.2 m high on a wall line (thin box), aluminium edge."""
    F.box(mb, "board", a0, b0, a1, b1, z + 0.9, z + 2.1)
    F.box(mb, "lab_base", a0, b0, a1, b1, z + 0.86, z + 0.9)


def classroom(mb, F, a0, b0, a1, b1, z, front="-b", rows=None, tw=0.45, bspan=None):
    """Rows of 2-seat tables with black chairs facing 'front' (a whiteboard on the front wall)."""
    if front in ("-b", "+b"):
        span, depth = (a0 + 0.9, a1 - 0.9), (b0 + 1.9, b1 - 0.8) if front == "-b" else (b0 + 0.8, b1 - 1.9)
    else:
        span, depth = (b0 + 0.9, b1 - 0.9), (a0 + 1.9, a1 - 0.8) if front == "-a" else (a0 + 0.8, a1 - 1.9)
    n = rows or max(2, int((depth[1] - depth[0]) / 1.25))
    m = max(1, int((span[1] - span[0] + 0.6) / 2.0))
    for i in range(n):
        d = depth[0] + (depth[1] - depth[0]) * (i + 0.5) / n
        for j in range(m):
            s = span[0] + (span[1] - span[0]) * (j + 0.5) / m
            if front in ("-b", "+b"):
                table(mb, F, s - 0.8, d - tw / 2, 1.6, tw, z)
                cb = d + (0.45 if front == "-b" else -0.45)
                for k in (-0.4, 0.4):
                    chair(mb, F, s + k, cb, z, face="+b" if front == "+b" else "-b")
            else:
                table(mb, F, d - tw / 2, s - 0.8, tw, 1.6, z)
                ca = d + (0.45 if front == "-a" else -0.45)
                for k in (-0.4, 0.4):
                    chair(mb, F, ca, s + k, z, face="+a" if front == "+a" else "-a")
    # bspan: explicit board extent along the front wall (keeps the board on a solid stretch, off the windows)
    s0, s1 = bspan if bspan else ((a0 + 1.5, a1 - 1.5) if front in ("-b", "+b") else (b0 + 1.5, b1 - 1.5))
    if front == "-b":
        wboard(mb, F, s0, b0, s1, b0 + 0.03, z)
    elif front == "+b":
        wboard(mb, F, s0, b1 - 0.03, s1, b1, z)
    elif front == "-a":
        wboard(mb, F, a0, s0, a0 + 0.03, s1, z)
    else:
        wboard(mb, F, a1 - 0.03, s0, a1, s1, z)


def office(mb, F, a0, b0, a1, b1, z, win="-b"):
    """One desk under the window wall with a chair, a bookcase on the back wall."""
    ca, cb = (a0 + a1) / 2, (b0 + b1) / 2
    if win in ("-b", "+b"):
        bd = b0 + 0.6 if win == "-b" else b1 - 1.35
        table(mb, F, ca - 0.75, bd, 1.5, 0.75, z)
        chair(mb, F, ca, bd + (1.15 if win == "-b" else -0.4), z, face=win)
        bb = b1 - 0.4 if win == "-b" else b0 + 0.05
        F.box(mb, "furn_dark", a0 + 0.3, bb, min(a1 - 0.3, a0 + 1.3), bb + 0.35, z, z + 1.8)
    else:
        ad = a0 + 0.6 if win == "-a" else a1 - 1.35
        table(mb, F, ad, cb - 0.75, 0.75, 1.5, z)
        chair(mb, F, ad + (1.15 if win == "-a" else -0.4), cb, z, face=win)
        aa = a1 - 0.4 if win == "-a" else a0 + 0.05
        F.box(mb, "furn_dark", aa, b0 + 0.3, aa + 0.35, min(b1 - 0.3, b0 + 1.3), z, z + 1.8)


# ---------------------------------------------------------------- atrium skylights (gw_low roof, p46 roof plan)
# r04 (research ANSWER 9): five 2.8 m square glass pyramids in one row on the courtyard (GF) axis over void B,
# centres GF a = 12.80 + 3.95 k, b = -2.10, over one recessed ceiling coffer (GF a 11.4-30.0, b -3.5..-0.7)
SKY_R = 1.98  # half-diagonal of the 2.8 m square curb (a diamond in uv)
SKY_A = [12.80 + 3.95 * k for k in range(5)]
SKY_B = -2.10


def skylights():
    """uv centres of the five pyramid skylights (GF a = SKY_A, b = SKY_B)."""
    return [(-17.36 + (a - SKY_B) / SQ2, 13.47 + (a + SKY_B) / SQ2) for a in SKY_A]


def sky_coffer():
    """xy outline of the recessed atrium ceiling coffer under the skylight row (11.9 -> 12.15)."""
    return gfp(rect(11.4, -3.5, 30.0, -0.7))


def sky_shafts():
    """xy outlines of the 2.6 m white shafts rising from the coffer plane (12.15) to the roof deck (12.7)."""
    return [gfp(rect(a - 1.3, SKY_B - 1.3, a + 1.3, SKY_B + 1.3)) for a in SKY_A]


def sky_poly(c, r):
    u, v = c
    return [tuple(uv(u + r, v)), tuple(uv(u, v + r)), tuple(uv(u - r, v)), tuple(uv(u, v - r))]


def skylight(mb, c):
    """Pyramid skylight (ANSWER 9; heights are estimates): white 2.6 m shaft from the 12.15 coffer plane to the
    12.7 deck, 0.1 m dark-bronze curb to 13.15, glass pyramid to 13.78 with hip and mid rafters."""
    Pi = [Vector(p) for p in sky_poly(c, SKY_R - 0.1 * SQ2)]
    Po = [Vector(p) for p in sky_poly(c, SKY_R)]
    for i in range(4):  # sky_poly runs clockwise in world xy: [a, b, b', a'] faces point into the shaft
        a, b = Pi[i], Pi[(i + 1) % 4]
        ao, bo = Po[i], Po[(i + 1) % 4]
        mb.poly("int_white", [(a.x, a.y, 12.15), (b.x, b.y, 12.15), (b.x, b.y, 12.7), (a.x, a.y, 12.7)])
        mb.poly("bronze_dark", [(a.x, a.y, 12.7), (b.x, b.y, 12.7), (b.x, b.y, 13.15), (a.x, a.y, 13.15)])
        mb.poly("bronze_dark", [(bo.x, bo.y, 12.7), (ao.x, ao.y, 12.7), (ao.x, ao.y, 13.15), (bo.x, bo.y, 13.15)])
        mb.poly("bronze_dark", [(a.x, a.y, 13.15), (b.x, b.y, 13.15), (bo.x, bo.y, 13.15), (ao.x, ao.y, 13.15)])
    cx = Vector(uv(*c))
    apex = (cx.x, cx.y, 13.78)
    for i in range(4):
        ao, bo = Po[i], Po[(i + 1) % 4]
        mb.poly("glass", [(bo.x, bo.y, 13.15), (ao.x, ao.y, 13.15), apex])
        m = (ao + bo) / 2
        for q in (ao, m):  # hip and mid rafters
            bar(mb, "bronze_dark", (q.x, q.y, 13.18), (apex[0], apex[1], apex[2] + 0.02), 0.06, 0.06)


# ======================================================================== r03 interior: 1932 bar (BAR frame: a = u, b = v)
# Levels from the r03 window rows (slab bottom >= head, floor top <= sill - 0.35): G 0.05, F1 3.45, F2 7.9; r04: F3
# 11.85 and attic 15.45 (I22 2022 section floor-to-floor estimate; F3 slab directly over the F2 heads). Double-loaded corridor b 8.975-11.325; rooms split on the 3.4911 m bay piers. Evidence: 2025 Purdue
# evacuation plans p12-p15 (corridor, portal switch-back stair and elevator on every floor, room numbers) and the 2015
# MSKTD space plans p42-p47 (bar rooms at the Gatewood junction); room uses and sizes elsewhere are estimates
# (interior_layout.md).
BAR_LV = [(0.05, None), (3.45, 3.0), (7.9, 7.25), (11.85, 11.5), (15.45, 15.1)]
BAR_CEIL = [3.0, 7.25, 11.5, 15.1]
BM0, BM1, BC0, BC1 = 0.35, 8.825, 11.475, 19.2   # mall-side and court-side room depths (b)
CORR = (8.975, 11.325)
END_A = 62.29   # r04: corridor and mall-side rooms end on the NE pier pair (r03's EK(18) line cut the 64.05 window)
END_C = 1.7 + 3.4911 * 18   # 64.54: court-side rooms keep the r03 pier line; the NE end room runs the full depth
ST1, ST1_LV = (12.3, 11.55, 15.55, 19.1), [0.05, 3.45, 7.9, 11.85, 15.45]
HALL = (52.2, 55.9)   # portal stair hall (p12-p15) between wall lines: H1 52.275-54.0, divider 54.0-54.1, H2 54.1-55.825
OUT_F1 = [(0.35, 0.35), (52.275, 0.35), (52.275, 8.52), (54.05, 8.52), (54.05, 4.6), (55.825, 4.6), (55.825, 0.35),
          (69.38, 0.35), (69.38, 19.2), (0.35, 19.2)]   # F1: notch over the G->F1 flight, F1 landing on the east half
ELEV = (46.3, 49.6, 3.6)   # elevator shaft a0, a1 and back wall b (p12-p15 'Elev.' beside the portal stair)
FLANK_U = (54.07 - 3.63, 54.07 + 3.63)   # r04: portal flanking window centres (build_1932: s_pc -/+ 3.63)


def EK(k):
    return 1.7 + 3.4911 * k


def PK(j):
    """r04 mall-side piers between the ANSWER 10 window bays (centres 1.93 + 3.515 k): partitions on the mall side
    land on these (and on the pavilion piers 49.22 / 58.92 and the NE pier 62.29), never across a window."""
    return 3.6875 + 3.515 * j


def offices(a0, a1, kind="office", K=EK):
    e = [a0] + [K(k) for k in range(0, 20) if a0 + 1.5 < K(k) < a1 - 1.5] + [a1]
    return [(x, y, kind) for x, y in zip(e, e[1:])]


# r04: mall-side rooms re-cut on PK (the r03 EK lines crossed the r04 mall windows at 19.16, 29.63, 40.10, 57.48 and
# 64.54); F1 1057 (I32/I42) and its SW twin are sage-green collaboration rooms
M_ROOMS = {
    # I10 mall side, southwest to northeast: G003, G009, G015 and G053.
    # The schematic partitions are snapped to adjacent exterior piers.
    0: [(0.35, PK(3), "lab"), (PK(3), PK(6), "lab"), (PK(6), PK(10), "lab"), (PK(10), 46.3, "lab"),
        (46.3, 49.6, "elev"), (49.6, 52.2, "office"), (52.2, 55.9, "hall"),
        (55.9, 58.92, "office"), (58.92, END_A, "lab")],
    # I11 mall side, southwest to northeast: broad rooms 1003, 1009
    # and 1015, followed by elevator/portal and collaboration rooms.
    1: [(0.35, PK(2), "class"), (PK(2), PK(5), "class"), (PK(5), 46.3, "class"),
                                     (46.3, 49.6, "elev"), (49.6, 52.2, "collab"), (52.2, 55.9, "hall"),
                                     (55.9, 58.92, "collab"), (58.92, END_A, "office")],
    # I12 shows a broad 2007 group and broad 2051/2053 rooms
    # among the small rooms; I13 shows the long 3021 room farther east.
    2: offices(0.35, PK(2), K=PK) + [(PK(2), PK(4), "office"), (PK(4), PK(6), "class")]
       + offices(PK(6), PK(8), K=PK) + [(PK(8), PK(10), "class"), (PK(10), 46.3, "class"),
         (46.3, 49.6, "elev"), (49.6, 52.2, "office"), (52.2, 55.9, "hall"),
         (55.9, 58.92, "office"), (58.92, END_A, "office")],
    3: offices(0.35, PK(9), K=PK) + [(PK(9), 46.3, "complab"), (46.3, 49.6, "elev"),
         (49.6, 52.2, "office"), (52.2, 55.9, "hall"), (55.9, 58.92, "office"),
         (58.92, END_A, "office")],
}
# r04 (research REQ 12g): no second court stair - its bay EK(12)-EK(13) is a closed shaft / custodial room. F1 court
# side per the lead's I11 sequence, snapped to the court piers (the lead's u values run ~1.2-1.5 m higher than this
# model's exterior-tied grid): ST1, class 1006, class 1012, 3D print lab 1020/1022, connector 1023 toward the 1929
# wing, restroom core 1062/1064 with the I40 navy alcove at its NE corner, then the class behind the donor wall
# (door moved past the donor wall: optional 4th item = door centre) and the offices.
C_ROOMS = {
    # I10 court side: G004, stair, long G010 and the smaller G020/G022 group.
    0: [(0.35, EK(3), "lab"), (EK(3), EK(4), "stair"), (EK(4), EK(8), "lab"),
        (EK(8), EK(10), "lab"), (EK(10), EK(12), "lab"), (EK(12), EK(13), "shaft"),
        (EK(13), EK(14), "rest"), (EK(14), EK(15), "rest"), (EK(15), END_C, "lab")],
    1: offices(0.35, EK(3)) + [(EK(3), EK(4), "stair"), (EK(4), EK(6), "class"), (EK(6), EK(9), "class"),
                               (EK(9), EK(11), "lab"), (EK(11), EK(12), "corr"), (EK(12), EK(15), "core"),
                               (EK(15), EK(17), "class", EK(17) - 1.0)] + offices(EK(17), END_C),
    2: [(0.35, EK(3), "class"), (EK(3), EK(4), "stair")] + offices(EK(4), EK(7)) + [(EK(7), EK(10), "class")] +
       offices(EK(10), EK(12)) + [(EK(12), EK(13), "shaft"), (EK(13), EK(14), "rest"), (EK(14), EK(15), "rest")] +
       offices(EK(15), END_C),
    3: offices(0.35, EK(3)) + [(EK(3), EK(4), "stair"), (EK(4), EK(7), "class")] + offices(EK(7), EK(12)) +
       [(EK(12), EK(13), "shaft"), (EK(13), EK(14), "rest"), (EK(14), EK(15), "rest"), (EK(15), EK(17), "class")] +
       offices(EK(17), END_C),
}
END_ROOM = {0: "lab", 1: "class", 2: "class", 3: "complab"}


def pwall(mb, F, a0, b0, a1, b1, z0, z1, holes=(), doors=(), mat="int_wall", th=0.15, dh=2.2, dw=1.0,
          dmat="door", fmat="frame", lite=None, fronts=(), pair=False, wins=()):
    """Partition on an axis line of F with cased open passages (holes: (s0, s1, za, zb)) and leafed doors.
    r04 (I28): dmat / fmat = leaf and frame materials; lite = (width, z_lo, z_hi) vision lite centred in each leaf;
    fronts = (s0, s1) storefront spans (glass to 2.75 on 1.2 m mullions, frosted film band 0.9-1.8)."""
    along_a = abs(a1 - a0) >= abs(b1 - b0)
    s0, s1 = sorted((a0, a1)) if along_a else sorted((b0, b1))
    c = (b0 + b1) / 2 if along_a else (a0 + a1) / 2

    def bx(m, sa, sb, d0, d1, za, zb):
        if along_a:
            F.box(mb, m, sa, c + d0, sb, c + d1, za, zb)
        else:
            F.box(mb, m, c + d0, sa, c + d1, sb, za, zb)

    H = [(max(s0, h0), min(s1, h1), max(z0, za), min(z1, zb)) for h0, h1, za, zb in holes
         if h1 > s0 + 0.01 and h0 < s1 - 0.01]
    D = [d for d in doors if s0 + 0.05 <= d - dw / 2 and d + dw / 2 <= s1 - 0.05 and
         not any(h0 - 0.1 < d + dw / 2 and d - dw / 2 < h1 + 0.1 for h0, h1, _, _ in H)]
    SF = [(f0, f1) for f0, f1 in fronts if s0 + 0.05 <= f0 and f1 <= s1 - 0.05 and f1 - f0 > 0.6 and
          not any(f0 - 0.1 < d + dw / 2 and d - dw / 2 < f1 + 0.1 for d in D) and
          not any(h0 - 0.1 < f1 and f0 < h1 + 0.1 for h0, h1, _, _ in H)]
    # r04 (I35): interior windows (s0, s1, sill, head above z0), glazed and framed in fmat on four sides
    W = [(w0, w1, z0 + wa, min(z1 - 0.05, z0 + wb)) for w0, w1, wa, wb in wins if s0 + 0.05 <= w0 and w1 <= s1 - 0.05]
    zt = min(z1, z0 + dh)
    zs = min(z1, z0 + 2.75)
    for (sa, sb, za, zb) in rect_fill(s0, s1, z0, z1, H + [(d - dw / 2, d + dw / 2, z0, zt) for d in D] +
                                      [(f0, f1, z0, zs) for f0, f1 in SF] + W):
        bx(mat, sa, sb, -th / 2, th / 2, za, zb)
    e = th / 2 + 0.012
    for w0, w1, za, zb in W:
        bx("rail_glass", w0, w1, -0.006, 0.006, za, zb)
        for s in (w0, w1 - 0.05):
            bx(fmat, s, s + 0.05, -e, e, za, zb)
        for zz in (za, zb - 0.05):
            bx(fmat, w0, w1, -e, e, zz, zz + 0.05)
    for h0, h1, za, zb in H:
        for s in (h0, h1 - 0.05):
            bx("frame", s, s + 0.05, -e, e, za, zb)
        if zb < z1 - 0.01:
            bx("frame", h0, h1, -e, e, zb - 0.05, zb)
    for d in D:
        # pair=True: double door, two leaves meeting at d, each with its own centred lite
        leaves = ([(d - dw / 2 + 0.04, d - 0.005), (d + 0.005, d + dw / 2 - 0.04)] if pair else
                  [(d - dw / 2 + 0.04, d + dw / 2 - 0.04)])
        for l0, l1 in leaves:
            lc, lw = (l0 + l1) / 2, (min(lite[0], l1 - l0 - 0.2) if lite else 0.0)
            cut = [(lc - lw / 2, lc + lw / 2, z0 + lite[1], min(zt - 0.2, z0 + lite[2]))] if lw > 0.05 else []
            for (sa, sb, za, zb) in rect_fill(l0, l1, z0, zt - 0.04, cut):
                bx(dmat, sa, sb, -0.022, 0.022, za, zb)
            for (sa, sb, za, zb) in cut:
                bx("rail_glass", sa, sb, -0.006, 0.006, za, zb)
        for s in (d - dw / 2, d + dw / 2 - 0.05):
            bx(fmat, s, s + 0.05, -e, e, z0, zt)
        bx(fmat, d - dw / 2, d + dw / 2, -e, e, zt - 0.05, zt)
    for f0, f1 in SF:
        n = max(1, int(round((f1 - f0) / 1.2)))
        bx("rail_glass", f0, f1, -0.006, 0.006, z0 + 0.1, zs - 0.05)
        bx("frost", f0, f1, -0.009, 0.009, z0 + 0.9, z0 + 1.8)
        for k in range(n + 1):
            s = f0 + (f1 - f0 - 0.05) * k / n
            bx(fmat, s, s + 0.05, -e, e, z0, zs)
        bx(fmat, f0, f1, -e, e, z0, z0 + 0.1)
        bx(fmat, f0, f1, -e, e, zs - 0.05, zs)


def party(mb, A, t, out, u0, u1, z0, z1, m_out, m_in, wins=(), cased=()):
    """Party wall that replaces the hidden part of an exterior wall (same 0.35 m slot as the facade wall):
    outer half m_out, inner half m_in; wins = facade-style windows (old court windows kept inside the atrium)."""
    inw = -out
    for (a, b, za, zb) in rect_fill(u0, u1, z0, z1, [h[:4] for h in list(wins) + list(cased)]):
        mb.box(m_out, A + t * a, t, inw, b - a, 0.175, za, zb)
        mb.box(m_in, A + t * a + inw * 0.175, t, inw, b - a, 0.175, za, zb)
    for h in wins:
        window(mb, A, t, out, h[0], h[1], h[2], h[3], h[4], h[5])
    for (a, b, za, zb) in cased:
        for s in (a, b - 0.06):
            mb.box("frame", A + t * s - inw * 0.01, t, inw, 0.06, 0.37, za, zb)
        mb.box("frame", A + t * a - inw * 0.01, t, inw, b - a, 0.37, zb - 0.06, zb)


def _edge(p0, p1):
    A, B = Vector(p0), Vector(p1)
    L = (B - A).length
    t = (B - A) / L
    return A, t, Vector((t.y, -t.x)), L


def labroom(mb, F, a0, b0, a1, b1, z, machines=False):
    la, lb = a1 - a0, b1 - b0
    blen = min(3.2, la - 2.2)
    if blen < 1.2 or lb < 2.6:
        return
    nb = max(1, int((la - 1.6) / (blen + 1.2)))
    rows = max(1, int((lb - 1.8) / 2.4))
    for j in range(rows):
        cb = b0 + 1.1 + (lb - 2.2) * (j + 0.5) / rows
        for i in range(nb):
            ca = a0 + 0.8 + (la - 1.6) * (i + 0.5) / nb
            if machines and (i + j) % 2:
                machine(mb, F, ca - 0.8, cb - 0.6, 1.6, 1.2, z)
            else:
                bench(mb, F, ca - blen / 2, cb - 0.45, blen, 0.9, z)


def restroom(mb, F, a0, b0, a1, b1, z):
    """Toilet stalls along the a0 wall, vanity along the a1 wall."""
    n = max(1, int((b1 - b0 - 2.0) / 0.95))
    for k in range(n + 1):
        b = b0 + 1.2 + 0.95 * k
        F.box(mb, "int_white", a0, b - 0.015, a0 + 1.5, b + 0.015, z + 0.3, z + 2.0)
    F.box(mb, "int_white", a0 + 1.47, b0 + 1.2, a0 + 1.5, b0 + 1.2 + 0.95 * n, z + 0.3, z + 2.0)
    F.box(mb, "furn_dark", a1 - 0.55, b0 + 1.0, a1 - 0.1, b1 - 1.0, z, z + 0.8)
    F.box(mb, "lab_top", a1 - 0.6, b0 + 1.0, a1 - 0.05, b1 - 1.0, z + 0.8, z + 0.86)


def room_fill(mb, F, kind, a0, b0, a1, b1, z, win, front="-a", bspan=None):
    if a1 - a0 < 2.0 or b1 - b0 < 2.0:
        return
    if kind == "office":
        office(mb, F, a0, b0, a1, b1, z, win)
    elif kind in ("class", "complab"):
        classroom(mb, F, a0, b0, a1, b1, z, front=front, bspan=bspan)
    elif kind == "lab":
        labroom(mb, F, a0, b0, a1, b1, z, machines=z < 1.0)
    elif kind == "rest":
        restroom(mb, F, a0, b0, a1, b1, z)
    elif kind == "collab":
        collab(mb, F, a0, b0, a1, b1, z)


def elev_door(mb, F, ca, z0):
    """Stainless two-leaf elevator door in the corridor wall (b 8.9) with a dark centre seam."""
    F.box(mb, "lab_base", ca - 0.55, 8.88, ca + 0.55, 8.92, z0, z0 + 2.15)
    F.box(mb, "metal_dark", ca - 0.01, 8.865, ca + 0.01, 8.935, z0, z0 + 2.15)


def _solid(mb, mat, v):
    """Closed 8-vertex prism (v0-v3 a loop on one side, v4-v7 the matching loop); faces wound outward."""
    o = Vector((0.0, 0.0, 0.0))
    c = sum((Vector(p) for p in v), o) / 8.0
    for f in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        q = [Vector(v[i]) for i in f]
        n = (q[1] - q[0]).cross(q[2] - q[0])
        mb.poly(mat, q if n.dot(sum(q, o) / 4.0 - c) >= 0 else q[::-1])


def sband(mb, F, mat, a0, a1, bs, zs, be, ze, lo, hi):
    """Sloped band across a0..a1 of frame F following a flight from (bs, zs) to (be, ze), from lo to hi above it."""
    v = []
    for a in (a0, a1):
        v += [(*F.p(a, bs), zs + lo), (*F.p(a, be), ze + lo), (*F.p(a, be), ze + hi), (*F.p(a, bs), zs + hi)]
    _solid(mb, mat, v)


def portal_hall(mb):
    """1932 main stair hall behind the portal (2025 evacuation plans p12-p15: switch-back stair G-F3 beside the
    elevator). G: vestibule screen at b 1.9; H1 (west half) G->F1 straight run with a half landing, H2 (east half)
    passage to the corridor. F1->F3: switch-backs with half landings at the facade (behind the solid name panel and
    the solid upper wall); r04: open well with raked glass guards per I27 (r03 had a solid divider wall). Positions
    fitted to the portal."""
    F = BAR
    z0, z1 = 0.05, 3.45
    F.box(mb, "terrazzo", 52.275, 0.35, 55.825, 8.825, z0, z0 + 0.008, skip=("bottom",))
    pwall(mb, F, 52.2, 1.9, 55.9, 1.9, z0, 3.0, doors=(53.2, 54.9), dh=2.6)
    flight(mb, F, 52.275, 2.5, 54.0, 4.92, z0, 1.75)
    F.box(mb, "int_white", 52.275, 4.92, 54.0, 6.0, 1.45, 1.75, fm={"top": "terrazzo"})
    flight(mb, F, 52.275, 6.0, 54.0, 8.52, 1.75, z1)
    # I27: keep the rising flight visible above a low white stringer with a
    # clear raked balustrade and wood grip along the open side.
    for bs, zs, be, ze in ((2.5, z0, 4.92, 1.75), (4.92, 1.75, 6.0, 1.75), (6.0, 1.75, 8.52, z1)):
        sband(mb, F, "int_white", 54.0, 54.10, bs, zs, be, ze, max(-0.25, -zs), 0.12)
        sband(mb, F, "rail_glass", 54.035, 54.055, bs, zs, be, ze, 0.12, 1.01)
        sband(mb, F, "wood", 54.012, 54.078, bs, zs, be, ze, 1.01, 1.07)
    for zl, zm, zh in ((z1, 4.95, 7.9), (7.9, 9.875, 11.85)):   # H2 rises toward the facade, H1 back
        hs = 4.6 if zl < 4.0 else 7.2
        flight(mb, F, 54.1, 1.65, 55.825, hs, zl, zm, rev=True)
        F.box(mb, "int_white", 52.275, 0.45, 55.825, 1.65, zm - 0.3, zm, fm={"top": "terrazzo"})
        flight(mb, F, 52.275, 1.65, 54.0, 7.2, zm, zh)
        # r04 (I27): open well instead of the r03 divider wall - white steel stringers, raked glass guards with a
        # wood handrail on the well edge of each flight, stainless wall rails (I27 shows the glass guard between flights)
        for (bs, zs, be, ze), d in (((1.65, zm, 7.2, zh), -1.0), ((hs, zl, 1.65, zm), 1.0)):
            ae, ag = 54.05 + 0.05 * d, 54.05 + 0.015 * d
            sband(mb, F, "int_white", ae, ae - 0.02 * d, bs, zs, be, ze, -0.45, 0.22)
            sband(mb, F, "rail_glass", ag - 0.01, ag + 0.01, bs, zs, be, ze, 0.05, 1.01)
            sband(mb, F, "wood", ag - 0.03, ag + 0.03, bs, zs, be, ze, 1.01, 1.07)
            aw = 52.345 if d < 0 else 55.755
            sband(mb, F, "steel", aw - 0.02, aw + 0.02, bs, zs, be, ze, 0.88, 0.92)
    seg_rail(mb, F.p(54.05, 4.6), F.p(54.05, 8.52), z1)       # F1 landing edge over the G->F1 run
    seg_rail(mb, F.p(54.1, 7.2), F.p(55.825, 7.2), 11.85)     # F3 edge over the H2 flight
    lights(mb, F, 52.4, 0.6, 55.7, 8.6, 15.1, sa=1.65, sb=2.6)
    lights(mb, F, 52.4, 0.5, 55.7, 1.6, 4.65, sa=1.65, sb=1.1)   # vestibule, under the F1->F2 landing
    lights(mb, F, 54.2, 4.7, 55.6, 8.4, 3.0, sa=1.4, sb=1.8)     # G passage under the F1 landing
    for zc in (7.25, 11.5):                                       # landing strips at F1 and F2
        lights(mb, F, 52.4, 7.35, 55.7, 8.7, zc, sa=1.65, sb=1.3)


def corridor_finish(mb, F, z0, z1, a0=0.35, a1=END_A - 0.075):
    """r04 (I38 G and I40 F1, post-2025 photos of the bar corridors): grey checkerboard terrazzo in 3 ft squares on
    the corridor axis (square size an estimate), white 2x2 lay-in ceiling with transverse linear LED slots about
    every 2.4 m. (The r04 draft's resilient floor with inlay bands came from I28, which is the 1929 corridor.)"""
    b0, b1 = CORR
    F.box(mb, "terrazzo_check", a0, b0, a1, b1, z0, z0 + 0.008, skip=("bottom",))
    F.box(mb, "ceil_corr", a0, b0, a1, b1, z1 - 0.012, z1 - 0.004, skip=("top", "f0", "f1", "f2", "f3"))
    n = max(1, int((a1 - a0) / 2.44))
    for k in range(n):
        ca = a0 + (a1 - a0) * (k + 0.5) / n
        F.box(mb, "led_slot", ca - 0.05, b0 + 0.3, ca + 0.05, b1 - 0.3, z1 - 0.017, z1 - 0.012, skip=("top",))


def build_bar_interior(mb):
    F = BAR
    # ---- floor plates (vinyl over a tiled ceiling; concrete ground floor and attic)
    for i, (zt, zb) in enumerate(BAR_LV):
        if i == 0:
            plate(mb, F, rect(0.35, 0.35, 69.38, 19.2), [], zt, 0.05, "concrete", None, None)
            continue
        holes = [rect(ST1[0], ST1[1] + 1.3, ST1[2], ST1[3])]
        if i <= 3:   # the elevator shaft runs G-F3 (r04 REQ 12g: no second court stair ST2)
            holes += [rect(ELEV[0] + 0.075, ELEV[2] + 0.075, ELEV[1] - 0.075, 8.825)]
        if i in (2, 3):   # portal stair hall (F1 has the OUT_F1 notch)
            holes.append(rect(HALL[0] + 0.075, 0.45, HALL[1] - 0.075, 7.2))
        out_i = OUT_F1 if i == 1 else rect(0.35, 0.35, 69.38, 19.2)
        if i == 2:   # r04 (REQ 12a): slots in the F2 slab edge behind the flanking windows (sill 7.37 < floor 7.9)
            out_i = [(0.35, 0.35)] + [p for c in FLANK_U for p in ((c - 0.45, 0.35), (c - 0.45, 0.95),
                                                                     (c + 0.45, 0.95), (c + 0.45, 0.35))] + \
                [(69.38, 0.35), (69.38, 19.2), (0.35, 19.2)]
        plate(mb, F, out_i, holes, zt, zt - zb,
              "concrete" if i == 4 else "vinyl", "ceil_bar")
    # ---- floors G..F3: corridor, rooms, partitions, lights
    for i in range(4):
        z0, z1 = BAR_LV[i][0], BAR_CEIL[i]
        corridor_finish(mb, F, z0, z1)
        for rooms, (b0, b1), bw, win, ae in ((M_ROOMS[i], (BM0, BM1), 8.9, "-b", END_A),
                                             (C_ROOMS[i], (BC0, BC1), 11.4, "+b", END_C)):
            doors, holes = [], []
            for room in rooms:
                a0, a1, kind = room[:3]
                if kind == "hall":   # G: passage on the east half; F1-F3: landings open to the corridor
                    holes.append((54.15, 55.75, z0, z0 + 2.6) if i == 0 else (HALL[0] + 0.1, HALL[1] - 0.1, z0, z0 + 2.75))
                elif kind == "elev":   # shaft b 3.6-8.825 with doors on the corridor, small office at the facade
                    holes.append((a0 + 1.1, a1 - 1.1, z0, z0 + 2.15))
                    elev_door(mb, F, (a0 + a1) / 2, z0)
                    wall(mb, F, a0, ELEV[2], a1, ELEV[2], z0, z1)
                    room_fill(mb, F, "office", a0 + 0.075, b0, a1 - 0.075, ELEV[2] - 0.075, z0, win)
                    lights(mb, F, a0 + 0.4, b0 + 0.4, a1 - 0.4, ELEV[2] - 0.4, z1)
                elif kind == "stair":
                    doors.append((a0 + a1) / 2)
                elif kind == "corr":   # r04 (REQ 12g): connector 1023 toward the 1929 wing
                    holes.append((a0 + 0.1, a1 - 0.1, z0, z0 + 2.6))
                    connector_1023(mb, F, a0, b0, a1, b1, z0, z1)
                elif kind == "core":   # r04 (REQ 12g): restroom core 1062 / 1064, open navy alcove at the NE corner
                    holes.append((a1 - 1.75, a1 - 0.075, z0, z0 + 2.75))
                    core_f1(mb, F, a0, b0, a1, b1, z0, z1)
                else:
                    # r04: doors stay inside the corridor (it ends at END_A; the last court room runs to END_C)
                    doors.append(room[3] if len(room) > 3 else
                                 min(a0 + 1.0 if a1 - a0 > 2.6 else (a0 + a1) / 2, END_A - 0.65))
                    room_fill(mb, F, kind, a0 + 0.075, b0, a1 - 0.075, b1, z0, win)
                    lights(mb, F, a0 + 0.4, b0 + 0.4, a1 - 0.4, b1 - 0.4, z1)
            pwall(mb, F, 0.35, bw, ae, bw, z0, z1, holes=holes, doors=doors, dmat="oak_door", fmat="frame_grey",
                  lite=(0.3, 0.55, 1.95))
            for r0, r1 in zip(rooms, rooms[1:]):
                wall(mb, F, r1[0], b0, r1[0], b1, z0, z1, doors=(2.0,) if r0[2] == "elev" else ())
        # r04: NE end room - mall side from the NE pier (END_A), court side from the r03 pier line (END_C)
        wall(mb, F, END_A, 0.35, END_A, 11.475, z0, z1, doors=(10.15,))
        wall(mb, F, END_C, 11.475, END_C, 19.2, z0, z1)
        # board on the solid court-wall stretch past the last court window (65.41-67.15), not over the glass
        room_fill(mb, F, END_ROOM[i], END_C + 0.075, 0.35, 69.38, 19.2, z0, "+a", front="+b", bspan=(67.45, 69.15))
        lights(mb, F, END_A + 0.4, 0.75, 69.0, 11.0, z1)
        lights(mb, F, END_C + 0.4, 11.9, 69.0, 18.8, z1)
    bar_features(mb)
    for c in FLANK_U:   # glass guard and steel cap on the F2 window slots
        F.box(mb, "rail_glass", c - 0.45, 0.945, c + 0.45, 0.955, 7.9, 8.9)
        F.box(mb, "steel", c - 0.45, 0.93, c + 0.45, 0.97, 8.9, 8.94)
    # ---- stairs (switch-back, court side; r04 REQ 12g: ST1 only, no second court stair) and the portal stair hall
    for (a0, b0, a1, b1), lv in ((ST1, ST1_LV),):
        ustair(mb, F, a0, b0, a1, b1, lv)
        seg_rail(mb, F.p(a0, b0 + 1.3), F.p((a0 + a1) / 2, b0 + 1.3), lv[-1])
    portal_hall(mb)
    # ---- attic: air handlers on the attic floor, a few service lights under the roof crown
    for a in (20.0, 34.0, 48.0):
        machine(mb, F, a, 7.5, 2.4, 1.6, 15.45, h=1.4)
    lights(mb, F, 8.0, 7.5, 62.0, 12.0, 18.9, sa=6.0, sb=4.5)
    # ---- party walls where the exterior wall is hidden by Gatewood / 1929 / 1942 (same runs() as facade())
    fam = FAM["old"]
    A, t, out, L = _edge(uv(0, 19.55), uv(69.73, 19.55))
    cen, _ = bays(L, fam)
    for (u0, u1, cov) in runs(A, t, out, L):
        if cov <= 0.0:
            continue
        gw = (u0 + u1) / 2 < 26.8   # atrium side: the old court windows stay as dark-framed interior windows
        wins = []
        if gw:
            for uc in cen:
                if EK(3) < uc < EK(4):
                    continue   # stair bay (landings would cross the windows)
                for r in fam["rows"]:
                    lab, za, zb, w = r[:4]
                    if lab in ("b", "1") and uc + w / 2 > 10.45:
                        continue   # back wall of Classroom 1130 (tiered floor, ceiling 7.3): rows b and 1 bricked
                    if lab in ("b", "1", "2") and zb <= cov - 0.3 and u0 + 0.05 <= uc - w / 2 and uc + w / 2 <= u1 - 0.05:
                        wins.append((uc - w / 2, uc + w / 2, za, zb, r[4], r[5]))
        links = [(max(u0 + 0.03, EK(11) + 0.10), min(u1 - 0.03, EK(12) - 0.10), 5.0, 7.18)]
        cased = [h for h in links if not gw and h[1] - h[0] > 1.6 and h[3] <= cov]
        party(mb, A, t, out, u0, u1, 0.0, cov, "int_wall_gw" if gw else "int_wall", "int_wall", wins, cased)
    A, t, out, L = _edge(uv(0, 0), uv(0, 19.55))   # SW end behind Gatewood: corridor openings at G and F2
    for (s0, s1, cov) in runs(A, t, out, L):
        if cov <= 0.0:
            continue
        cased = [c for c in ((9.65, 10.65, 0.05, 2.3), (9.65, 10.65, 7.9, 10.2))
                 if c[0] >= s0 + 0.05 and c[1] <= s1 - 0.05 and c[3] <= cov]
        party(mb, A, t, out, s0, s1, 0.0, cov, "int_wall_gw", "int_wall", (), cased)


def collab(mb, F, a0, b0, a1, b1, z):
    """r04 (I32 / I42, room 1057 on F1 behind the NE flanking window, and its SW twin): sage green walls, grey
    marbled carpet, a 3.0 x 1.5 m cluster of grey tables with eight grey chairs, a 4.5 m whiteboard on the NE
    partition (sizes are photo estimates). a0..a1, b0..b1 are the inner wall faces (b1 = corridor wall)."""
    ca, cb = (a0 + a1) / 2, (b0 + b1) / 2
    zt = z + 3.75
    F.box(mb, "carpet_marble", a0, b0, a1, b1, z, z + 0.006, skip=("bottom",))
    side = [(1.45, 2.55, z, z + 2.25)] if abs(a0 - 0.075 - ELEV[1]) < 0.01 else []   # door from the elevator office
    for (sa, sb, za, zc) in rect_fill(b0, b1, z + 0.006, zt, side):
        F.box(mb, "sage", a0, sa, a0 + 0.012, sb, za, zc)
    F.box(mb, "sage", a1 - 0.012, b0, a1, b1, z + 0.006, zt)
    d = a0 + 0.925 if a1 - a0 > 2.45 else ca   # corridor door (build_bar_interior rule)
    for (sa, sb, za, zc) in rect_fill(a0 + 0.012, a1 - 0.012, z + 0.006, zt, [(d - 0.55, d + 0.55, z, z + 2.25)]):
        F.box(mb, "sage", sa, b1 - 0.012, sb, b1, za, zc)
    off = min(1.05, (a1 - a0) / 2 - 0.26)
    table(mb, F, ca - 0.75, cb - 1.5, 1.5, 3.0, z, top="frame_grey")
    for k in (-1.0, 0.0, 1.0):
        chair(mb, F, ca - off, cb + k, z, face="+a", mat="chair_grey")
        chair(mb, F, ca + off, cb + k, z, face="-a", mat="chair_grey")
    for s in (-1, 1):
        chair(mb, F, ca, cb + s * 1.95, z, face="-b" if s > 0 else "+b", mat="chair_grey")
    wboard(mb, F, a1 - 0.03, cb - 2.25, a1 - 0.012, cb + 2.25, z)
    # r05 (review_r04 I4): second whiteboard on the opposite (left in I32) partition, clear of the side door
    lb0 = b0 + 0.4 if not side else max(b0 + 0.4, 2.85)
    if b1 - 0.4 - lb0 > 1.5:
        wboard(mb, F, a0 + 0.012, lb0, a0 + 0.03, min(b1 - 0.4, lb0 + 3.6), z)


def bar_features(mb):
    """r04 corridor features from the post-2025 photos, fitted to the model's doors (positions are estimates):
    G 'One Brick Higher' history wall on the court-side wall u 16-35 (I38); F1 donor wall u 54.2-58.2 just NE of the
    navy-tiled restroom alcove (core_f1; research REQ 12g, I40 camera at the NE end looking SW; r04 draft: u 49-53
    with a tiled restroom door) and a flag sign beside the 1023 connector opening."""
    F = BAR
    bf = CORR[1]                      # court-side (SE) corridor wall face; the corridor lies at b < bf
    h = math.atan2(-V2.x, V2.y)       # FONT heading: faces -v (toward the corridor), reads toward -u
    # ---- G: salt-glazed buff brick, full height, around the lab doors at 16.66 and 27.14
    z0, z1 = BAR_LV[0][0], BAR_CEIL[0]
    for (sa, sb, za, zb) in rect_fill(15.9, 35.2, z0, z1, [(d - 0.55, d + 0.55, z0, z0 + 2.25) for d in (16.66, 27.14)]):
        F.box(mb, "brick_glazed", sa, bf - 0.012, sb, bf, za, zb)
    for a in (18.3, 20.3, 22.3, 24.3):         # black exhibit panels about 1.5 x 1.4 m
        F.box(mb, "panel_black", a, bf - 0.05, a + 1.5, bf - 0.012, z0 + 0.9, z0 + 2.3)
    for (a0, a1, za, zb) in ((29.3, 33.3, 0.85, 0.95), (29.3, 33.3, 1.95, 2.05), (29.3, 29.4, 0.95, 1.95),
                             (33.2, 33.3, 0.95, 1.95)):   # oak-framed display case under the title
        F.box(mb, "oak", a0, bf - 0.10, a1, bf - 0.012, z0 + za, z0 + zb)
    F.box(mb, "panel_black", 29.4, bf - 0.03, 33.2, bf - 0.012, z0 + 0.95, z0 + 1.95)
    F.box(mb, "rail_glass", 29.4, bf - 0.09, 33.2, bf - 0.08, z0 + 0.95, z0 + 1.95)
    F.box(mb, "red_box", 34.0, bf - 0.30, 34.6, bf - 0.012, z0 + 0.9, z0 + 1.5)
    for nm, body, size, zl, mk in (("Int_History_Wall_Title", "ONE BRICK HIGHER", 0.34, 2.3, "letter_white"),
                                   ("Int_History_Wall_Subtitle", "THE HISTORY OF PURDUE MECHANICAL ENGINEERING", 0.10,
                                    2.12, "letter_gold")):
        TEXTS.append((nm, body, size, (*F.p(31.3, bf - 0.025), z0 + zl), h, mk))
    # ---- F1: black donor wall with standoff glass name panels (the navy alcove is drawn by core_f1)
    z0, z1 = BAR_LV[1][0], BAR_CEIL[1]
    F.box(mb, "donor_black", 54.2, bf - 0.03, 58.2, bf, z0, z1)
    for i in range(4):
        for j in range(3):
            a, zb = 54.5 + 0.875 * i, z0 + 1.2 + 0.55 * j
            F.box(mb, "rail_glass", a, bf - 0.07, a + 0.7, bf - 0.06, zb, zb + 0.42)
            for k in range(3):
                F.box(mb, "letter_white", a + 0.12, bf - 0.036, a + 0.58, bf - 0.03, zb + 0.1 + 0.1 * k,
                      zb + 0.118 + 0.1 * k)
    TEXTS.append(("Int_Donor_Wall_Title", "IN GRATITUDE TO OUR DONORS", 0.15, (*F.p(56.2, bf - 0.045), z0 + 2.95), h,
                  "letter_white"))
    F.box(mb, "panel_black", 43.98, bf - 0.40, 44.02, bf - 0.012, z0 + 2.25, z0 + 2.55)   # flag sign



def connector_1023(mb, F, a0, b0, a1, b1, z0, z1):
    """I11: through link to the 1929 cross-corridor, rising 1.55 m across the modeled floors."""
    c0, c1 = a0 + 0.075, a1 - 0.075
    z_to = 5.0
    step_start, step_end = b0 + 0.75, b0 + 3.90
    F.box(mb, "terrazzo_check", c0, b0, c1, step_start, z0, z0 + 0.008, skip=("bottom",))
    flight(mb, F, c0, step_start, c1, step_end, z0, z_to)
    F.box(mb, "int_white", c0, step_end, c1, 19.55, z_to - 0.22, z_to,
          fm={"top": "terrazzo"})
    for u in (c0 + 0.075, c1 - 0.075):
        sband(mb, F, "steel", u - 0.024, u + 0.024, step_start, z0, step_end, z_to, 0.89, 0.94)
        sband(mb, F, "steel", u - 0.024, u + 0.024, step_end, z_to, b1, z_to, 0.89, 0.94)
    F.box(mb, "ceil_corr", c0, b0, c1, b1, z1 - 0.012, z1 - 0.004,
          skip=("top", "f0", "f1", "f2", "f3"))
    for k in range(3):
        cb = b0 + (b1 - b0) * (k + 0.5) / 3
        F.box(mb, "led_slot", c0 + 0.3, cb - 0.05, c1 - 0.3, cb + 0.05,
              z1 - 0.017, z1 - 0.012, skip=("top",))


def core_f1(mb, F, a0, b0, a1, b1, z0, z1):
    """r04 (research REQ 12g; I40 gallery_18 and I11 p13): F1 restroom core 1062 / 1064 between the partition lines
    a0..a1, with an open navy-tiled entry alcove (1.75 x 1.725 m, photo estimate) at its NE corner on the corridor:
    restroom 1062 is entered from the alcove's SW side through a small vestibule, 1064 lies behind the alcove.
    The 1062 / 1064 wall sits on the court pier one bay west of a1 (EK(14)), so no partition ends behind the
    court-face glass (drycheck dry_r04i); the exact 1062 / 1064 split is an estimate."""
    aw, bb, e = a1 - 1.75, b0 + 1.725, a1 - 0.075
    ap = a1 - 3.4911   # court pier one bay west of a1 (EK(14) for the F1 core)
    zt = z0 + 2.75
    dm = (aw + a1) / 2
    wall(mb, F, aw - 0.075, b0, aw - 0.075, bb, z0, z1, doors=(b0 + 0.55,), dw=0.9)
    wall(mb, F, ap + 0.075, bb + 0.075, e, bb + 0.075, z0, z1, doors=(dm,), dw=0.9)
    wall(mb, F, ap, bb, ap, b1, z0, z1)
    F.box(mb, "terrazzo_check", aw, b0, e, bb, z0, z0 + 0.008, skip=("bottom",))
    F.box(mb, "ceil_corr", aw, b0, e, bb, zt, zt + 0.008, skip=("top",))
    for (sa, sb, za, zb) in rect_fill(b0 + 0.015, bb, z0, zt, [(b0 + 0.1, b0 + 1.0, z0, z0 + 2.2)]):
        F.box(mb, "tile_navy", aw, sa, aw + 0.015, sb, za, zb)
    for (sa, sb, za, zb) in rect_fill(aw + 0.015, e - 0.015, z0, zt, [(dm - 0.45, dm + 0.45, z0, z0 + 2.2)]):
        F.box(mb, "tile_navy", sa, bb - 0.015, sb, bb, za, zb)
    F.box(mb, "tile_navy", e - 0.015, b0 + 0.015, e, bb, z0, zt)
    lights(mb, F, aw + 0.3, b0 + 0.3, e - 0.3, bb - 0.3, zt, sa=1.2, sb=1.2)
    restroom(mb, F, a0 + 0.075, bb, ap - 0.075, b1, z0)   # 1062: fixtures clear of the vestibule strip b0..bb
    lights(mb, F, a0 + 0.4, b0 + 0.4, ap - 0.4, b1 - 0.4, z1)
    lights(mb, F, ap + 0.3, b0 + 0.3, aw - 0.45, bb - 0.3, z1, sa=1.2, sb=1.2)   # vestibule
    restroom(mb, F, ap + 0.075, bb + 0.15, e, b1, z0)   # 1064
    lights(mb, F, ap + 0.4, bb + 0.55, e - 0.4, b1 - 0.4, z1)


# ======================================================================== r03 interior: 1929 and 1942/1948 wings (BAR frame)
# 1929 (u 27.15-47.75, v 19.55-67.03): raised ground floor 1.2 over a crawl space, floors 5.0 and 8.5, ceiling 11.35
# under the 11.7 roof. Layout from the 2025 Purdue evacuation plans p12-p14 (crops pc_1929 / pc_1929s), fitted to the
# window piers VK(k): G - corridor under the ridge, rooms G026-G044B on the SW side, receiving room behind the SW
# overhead door (plan 'Ramp up' / G044), Project Machine Shop G029/G039 on the NE side, elevator lobby with
# G025A/G025/G027, loading hall, SE stair and G047; F1/F2 - corridor along the NE wall, cross corridor at the elevator,
# small-room band (1028-1044 / 2034-2048) and big labs (1026-1048 / 2024-2046), F2 cross corridor toward Gatewood
# east (v 41.8-43.6, closed doors: level change not modelled). The elevator shaft is shortened to v 19.55-21.75 so it
# clears the first NE window; the plans show it on floor 3 too (penthouse above the 1929 roof not modelled).
# 1942/1948: floors 1.3 and 4.5, ceiling 7.25; double-loaded office corridor u 60.8-62.8, research lab across the
# SE end, NE entrance hall with the glass-block stair light (estimate). Details: interior_layout.md.


def VK(k):
    return 20.95 + 4.503 * k


def WK(k):
    return 20.85 + 3.4754 * k


E42 = [WK(k) for k in range(1, 13)]


def vsplit(v0, v1, edges, kind):
    e = [v0] + [x for x in edges if v0 + 1.0 < x < v1 - 1.0] + [v1]
    return [(x, y, kind) for x, y in zip(e, e[1:])]


def wing_side(mb, z0, z1, rooms, ua, ub, cwu, win, holes=(), doors=()):
    """One side of a wing corridor (rooms along v): furniture, lights, corridor wall with doors, cross walls."""
    F = BAR
    dd = list(doors)
    for (v0, v1, kind) in rooms:
        if kind in ("stair", "hall", "balcony"):
            continue
        dd.append(v0 + 1.0 if v1 - v0 > 2.6 else (v0 + v1) / 2)
        room_fill(mb, F, kind, ua, v0 + 0.075, ub, v1 - 0.075, z0, win, front="-b")
        lights(mb, F, ua + 0.4, v0 + 0.4, ub - 0.4, v1 - 0.4, z1)
    pwall(mb, F, cwu, rooms[0][0], cwu, rooms[-1][1], z0, z1, holes=holes, doors=dd)
    for (v0, v1, kind) in rooms[1:]:
        wall(mb, F, ua, v0, ub, v0, z0, z1)


def shop_tool(mb, F, a, b, z, is_lathe):
    F.box(mb, "machine", a - 0.82, b - 0.37, a + 0.82, b + 0.37, z, z + 0.78)
    F.box(mb, "frame_grey", a - 0.85, b - 0.40, a + 0.85, b + 0.40, z + 0.78, z + 0.85)
    if is_lathe:
        for x in (a - 0.72, a + 0.57):
            F.box(mb, "machine", x, b - 0.30, x + 0.15, b + 0.30, z + 0.85, z + 1.20)
        for y in (b - 0.15, b + 0.15):
            F.box(mb, "steel", a - 0.57, y, a + 0.57, y + 0.035, z + 0.88, z + 0.93)
        F.box(mb, "lab_base", a - 0.25, b - 0.30, a + 0.14, b + 0.30, z + 0.85, z + 1.13)
    else:
        F.box(mb, "machine", a - 0.38, b + 0.09, a + 0.38, b + 0.38, z + 0.85, z + 1.65)
        F.box(mb, "machine", a - 0.29, b - 0.27, a + 0.29, b + 0.28, z + 1.43, z + 1.65)
        cyl(mb, "steel", F.p(a, b - 0.16), 0.055, z + 1.13, z + 1.43)
        F.box(mb, "steel", a - 0.56, b - 0.33, a + 0.56, b + 0.08, z + 0.94, z + 1.03)
    F.box(mb, "metal_dark", a - 0.28, b - 0.393, a + 0.26, b - 0.372, z + 0.63, z + 0.77)
    for x in (a - 0.18, a, a + 0.18):
        cyl(mb, "steel", F.p(x, b - 0.402), 0.022, z + 0.65, z + 0.69, n=8)


def machine_shop(mb, F, a0, b0, a1, b1, z):
    """Project Machine Shop (G029/G039): lathes and mills on a grid, a work bench every third place."""
    ni, nj = max(1, int((a1 - a0 - 2.0) / 3.4)), max(1, int((b1 - b0 - 2.0) / 3.2))
    for i in range(ni):
        for j in range(nj):
            ca = a0 + 1.0 + (a1 - a0 - 2.0) * (i + 0.5) / ni
            cb = b0 + 1.0 + (b1 - b0 - 2.0) * (j + 0.5) / nj
            if (i + j) % 3 == 2:
                bench(mb, F, ca - 1.2, cb - 0.45, 2.4, 0.9, z)
            else:
                shop_tool(mb, F, ca, cb, z, is_lathe=(i + j) % 3 == 0)


def dock_fill(mb, F, a0, b0, a1, b1, z):
    """Receiving room behind the SW overhead door (v 57.4-60.6): dock plate, pallets with crates north of the aisle."""
    F.box(mb, "metal_dark", a0, 57.5, a0 + 1.8, 60.5, z, z + 0.02)
    for cb in (b0 + 0.8, b0 + 2.6):
        for k in range(3):
            ca = a0 + 3.0 + 1.6 * k
            F.box(mb, "wood", ca, cb, ca + 1.2, cb + 1.0, z, z + 0.15)
            F.box(mb, "lab_base", ca + 0.1, cb + 0.1, ca + 1.1, cb + 0.9, z + 0.15, z + 0.65 + 0.3 * (k % 2))


# r04 (I35): oak-framed observation windows in the G corridor walls (sill 0.9, head 2.2 above the floor; spans fitted
# between the model's doors and partitions, estimates)
G_OBS_SW = [(31.7, 34.2, 0.9, 2.2), (36.3, 38.7, 0.9, 2.2), (40.8, 43.2, 0.9, 2.2), (45.4, 48.4, 0.9, 2.2),
            (48.8, 51.8, 0.9, 2.2)]
G_OBS_NE = [(32.6, 35.6, 0.9, 2.2), (37.6, 40.6, 0.9, 2.2), (42.2, 45.2, 0.9, 2.2)]
# walls: (u0, v0, u1, v1, doors, holes (s0, s1, height), [door width, [pwall keyword dict]]);
# rooms: (u0, v0, u1, v1, kind, window side)
G29_WALLS = [(36.2, 19.55, 36.2, 67.03, (21.0, 31.0, 35.5, 40.0, 44.5, 62.5), ((53.2, 56.0, 2.8), (57.6, 60.4, 3.0)),
              1.0, dict(wins=G_OBS_SW, dmat="oak_door", fmat="oak", lite=(0.3, 0.55, 1.95)))] + \
    [(27.15, VK(k), 36.2, VK(k), (), ()) for k in (2, 3, 4, 5, 7, 9)] + [
    (38.6, 21.75, 38.6, 25.45, (23.6,), ()),
    (38.6, 25.45, 38.6, VK(8), (30.0, 50.0), (), 1.8, dict(wins=G_OBS_NE, fmat="frame_grey")),
    (38.6, 21.75, 47.75, 21.75, (43.15,), ()), (44.6, 19.55, 44.6, 21.75, (), ((20.1, 21.2, 2.15),)),
    (41.7, 21.75, 41.7, 25.45, (), ()), (44.6, 21.75, 44.6, 25.45, (23.6,), ()), (38.6, 25.45, 47.75, 25.45, (), ()),
    # r04: the shop divider and the VK(8) wall cut the r04 NE windows (43.28-44.83, 56.88-58.43): the divider moves
    # to the 45.7 pier, the VK(8) wall jogs to the 56.05 pier at the corridor
    (38.6, 45.7, 47.75, 45.7, (), ((39.4, 42.4, 3.2), (43.4, 46.9, 3.2))),
    (38.6, VK(8), 45.6, VK(8), (), ((41.8, 44.8, 3.0),)), (45.6, 56.05, 47.75, 56.05, (), ()),
    # r04: the SE stair wall moves from u 41.375 to 41.425 (flush with the stair side) to clear the edge of the SE-end
    # window at u 38.8-41.4
    (41.425, 60.355, 41.425, 67.03, (), ((65.8, 66.95, 2.3),)),
    (41.425, 60.355, 45.6, 60.355, (), ()), (45.6, 56.05, 45.6, 67.03, (58.5,), ())]
G29_ROOMS = [
    (27.15, 19.55, 36.125, VK(2) - 0.075, "lab", "-a"), (27.15, VK(2) + 0.075, 36.125, VK(3) - 0.075, "lab", "-a"),
    (27.15, VK(3) + 0.075, 36.125, VK(4) - 0.075, "office", "-a"),
    (27.15, VK(4) + 0.075, 36.125, VK(5) - 0.075, "office", "-a"),
    (27.15, VK(5) + 0.075, 36.125, VK(7) - 0.075, "lab", "-a"), (27.15, VK(7) + 0.075, 36.125, VK(9) - 0.075, "dock", "-a"),
    (27.15, VK(9) + 0.075, 36.125, 67.03, "office", "-a"), (38.675, 19.55, 44.525, 21.675, None, ""),
    (38.675, 21.825, 41.625, 25.375, "office", "+b"), (41.775, 21.825, 44.525, 25.375, "office", "+b"),
    (44.675, 21.825, 47.75, 25.375, "office", "+a"), (38.675, 25.525, 47.75, VK(8) - 0.075, "shop", "+a"),
    (36.275, VK(8), 41.3, 67.03, None, ""), (41.45, VK(8) + 0.075, 45.525, 60.28, None, ""),
    (45.675, 56.125, 47.75, 67.03, None, "")]
# r04 (I28 / I31): floor 1 labs 1026-1048 run from the SW wall to the u 42.5 line; pods 1034 / 1044 and open alcoves
# lie between that line and the NE corridor (lab doors, storefronts and pods: wing_f1)
F1_ROOMS = [
    (27.15, 19.55, 36.125, VK(2) - 0.075, "lab", "-a"), (36.275, 23.975, 41.3, VK(2) - 0.075, "lab", "-a"),
    (41.45, 23.975, 45.525, VK(2) - 0.075, "office", "+a"), (27.15, VK(2) + 0.075, 42.425, VK(4) - 0.075, "lab", "-a"),
    (27.15, VK(4) + 0.075, 42.425, VK(6) - 0.075, "lab", "-a"), (27.15, VK(6) + 0.075, 42.425, VK(8) - 0.075, "lab", "-a"),
    (27.15, VK(8) + 0.075, 41.3, 67.03, "lab", "-a"), (41.45, VK(8) + 0.075, 42.425, 60.28, None, "")]
F2_ROOMS = [
    (27.15, 19.55, 36.125, 23.825, "office", "-a"), (27.15, 23.975, 36.125, VK(2) - 0.075, "class", "-a"),
    (36.275, 23.975, 41.3, VK(2) - 0.075, "class", "-a"), (41.45, 23.975, 45.525, VK(2) - 0.075, "office", "+a"),
    (27.15, VK(2) + 0.075, 45.525, 41.65, "complab", "-a"), (27.15, 43.75, 45.525, VK(8) - 0.075, "lab", "-a"),
    (27.15, VK(8) + 0.075, 41.3, 67.03, "lab", "-a"), (41.45, VK(8) + 0.075, 45.525, 60.28, "office", "+a")]
UP_COMMON = [(36.275, 19.55, 44.525, 21.675, None, ""), (36.275, 21.825, 45.525, 23.825, None, "")]
# r04 (research REQ 12h; I28, I31, I37): pods 1034 / 1044 - white drywall outside, royal blue inside, a single oak
# door with a lite in the NW end, solid SE end with the TV, two 2-panel storefronts (frosted band) in BOTH long walls
# (spans are photo estimates kept clear of the lab partitions VK(4) / VK(8) behind the SW walls)
PF34 = [(36.45, 38.75), (39.35, 41.7)]
PF44S, PF44N = [(52.0, 54.3), (54.75, 56.8)], [(52.0, 54.3), (54.75, 57.05)]
PODS = [(34.6, 43.3, PF34, PF34, 44.05), (51.0, 59.0, PF44S, PF44N, 44.55)]


def upper_walls(f2):
    w = [(44.6, 19.55, 44.6, 21.75, (), ()), (44.6, 21.75, 47.75, 21.75, (), ((45.65, 46.75, 2.15),)),
         (36.2, 23.9, 45.6, 23.9, (39.0, 43.5), ()), (41.375, 23.9, 41.375, VK(2), (), ()),
         (27.15, VK(2), 45.6, VK(2), (), ()), (41.425, 60.355, 45.6, 60.355, (), ()),
         (41.425, 60.355, 41.425, 67.03, (66.4,), ())]
    if not f2:   # floor 1 (r04, I28 / I31): labs on the u 42.5 line, pods 1034 / 1044 (REQ 12h), open alcoves
        S = dict(dmat="oak_door", fmat="frame_grey", lite=(0.3, 0.55, 1.95))
        return w + [
            (36.2, 19.55, 36.2, VK(2), (20.7,), ()), (45.6, 23.9, 45.6, VK(2), (), ()),
            (45.6, 60.355, 45.6, 65.73, (), ()), (27.15, VK(4), 42.5, VK(4), (), ()),
            (27.15, VK(6), 42.5, VK(6), (), ()), (27.15, VK(8), 42.5, VK(8), (), ()),
            (42.5, VK(2), 42.5, 34.6, (31.0,), (), 1.8, dict(S, fronts=[(32.05, 34.45)], pair=True)),
            (42.5, 34.6, 42.5, 43.3, (), (), 1.0, dict(S, fronts=PF34)),
            (42.5, 43.3, 42.5, VK(6), (44.3,), (), 1.8, dict(S, fronts=[(45.35, 47.85)], pair=True)),
            (42.5, VK(6), 42.5, 51.0, (50.0,), (), 1.8, dict(S, fronts=[(48.1, 48.95)], pair=True)),
            (42.5, 51.0, 42.5, 59.0, (), (), 1.0, dict(S, fronts=PF44S)), (42.5, 59.0, 42.5, 60.355, (59.7,), (), 1.0, S),
            (42.5, 34.6, 45.6, 34.6, (44.05,), (), 1.0, S), (42.5, 43.3, 45.6, 43.3, (), ()),
            (45.6, 34.6, 45.6, 43.3, (), (), 1.0, dict(S, fronts=PF34)),
            (42.5, 51.0, 45.6, 51.0, (44.55,), (), 1.0, S),
            (45.6, 51.0, 45.6, 59.0, (), (), 1.0, dict(S, fronts=PF44N)), (42.5, 59.0, 45.6, 59.0, (), ())]
    return w + [   # floor 2: rooms 2024-2048 and the cross corridor toward Gatewood east
        (36.2, 19.55, 36.2, VK(2), (21.0, 26.0), ()), (27.15, 23.9, 36.2, 23.9, (), ()),
        (27.15, 41.725, 45.6, 41.725, (), ()), (27.15, 43.675, 45.6, 43.675, (), ()),
        (27.15, VK(8), 45.6, VK(8), (), ()), (41.425, VK(8), 41.425, 60.355, (), ()),
        (45.6, 23.9, 45.6, 65.73, (31.5, 40.0, 45.0, 55.0, 58.6), ((41.8, 43.6, 2.6),))]


def build_1929_interior(mb):
    F = BAR
    ua, ub = 27.15, 47.75
    outer = rect(ua, 19.55, ub, 67.03)
    holes = [rect(44.675, 19.6, 47.7, 21.675), rect(41.5, 60.43, 45.475, 65.73)]   # elevator shaft, SE stair
    plate(mb, F, outer, [], 1.2, 1.2, "concrete", None, "int_white")
    plate(mb, F, outer, holes, 5.0, 0.35, "vinyl", "ceil_bar")
    plate(mb, F, outer, holes, 8.5, 0.35, "vinyl", "ceil_bar")
    slab(mb, F.pts(outer), [], 11.35, 0.0, None, "ceil_bar")
    for i, (z0, z1) in enumerate(((1.2, 4.65), (5.0, 8.15), (8.5, 11.35))):
        if i == 0:
            spec, rooms = G29_WALLS, G29_ROOMS
            F.box(mb, "concrete", 36.275, 19.55, 38.525, VK(8), z0, z0 + 0.008, skip=("bottom",))   # r04: I35
            wing_g(mb, z0, z1)
            F.box(mb, "lab_base", 44.58, 20.1, 44.62, 21.2, z0, z0 + 2.15)   # elevator doors (G: lobby side)
            F.box(mb, "metal_dark", 44.565, 20.64, 44.635, 20.66, z0, z0 + 2.15)
        else:
            spec, rooms = upper_walls(i == 2), (F1_ROOMS if i == 1 else F2_ROOMS) + UP_COMMON
            fl = [(36.275, 19.55, 44.525, 21.825), (36.275, 21.825, 45.6, 23.825)] + \
                ([(45.675, 21.825, ub, 67.03), (ua, 41.8, 45.6, 43.6)] if i == 2 else [])
            for (a0, b0, a1, b1) in fl:
                F.box(mb, "terrazzo", a0, b0, a1, b1, z0, z0 + 0.008, skip=("bottom",))
            if i == 1:
                wing_f1(mb, z0, z1)   # r04: I28 corridor finishes, pods, slate brick window wall
            else:
                lights(mb, F, 45.9, 22.0, 47.5, 66.8, z1, sa=2.0, sb=3.4)
            F.box(mb, "lab_base", 45.65, 21.73, 46.75, 21.77, z0, z0 + 2.15)   # elevator doors on the cross corridor
            F.box(mb, "metal_dark", 46.19, 21.715, 46.21, 21.785, z0, z0 + 2.15)
            if i == 2:   # closed doors to the Gatewood east wing at the SW end of the cross corridor
                F.box(mb, "door", ua, 41.95, ua + 0.05, 43.45, z0, z0 + 2.2)
                F.box(mb, "frame", ua, 41.9, ua + 0.07, 43.5, z0 + 2.2, z0 + 2.26)
                lights(mb, F, 27.5, 41.8, 45.3, 43.6, z1, sa=2.4, sb=1.8)
        for (u0, v0, u1, v1, dd, hh, *ex) in spec:
            pwall(mb, F, u0, v0, u1, v1, z0, z1, holes=[(s0, s1, z0, z0 + h) for s0, s1, h in hh], doors=dd,
                  dw=ex[0] if ex else 1.0, **(ex[1] if len(ex) > 1 else {}))
        for (u0, v0, u1, v1, kind, win) in rooms:
            if kind == "shop":
                machine_shop(mb, F, u0, v0, u1, v1, z0)
            elif kind == "dock":
                dock_fill(mb, F, u0, v0, u1, v1, z0)
            elif kind:
                room_fill(mb, F, kind, u0, v0, u1, v1, z0, win, front="-b")
            lights(mb, F, u0 + 0.4, v0 + 0.4, u1 - 0.4, v1 - 0.4, z1)
        lights(mb, F, 41.7, 60.6, 45.3, 66.8, z1, sa=1.9, sb=2.1)   # SE stair
    Fm = Fr(F.p(0.0, 67.03), U2, -V2)   # SE stair frame: b measured from the SE wall inward
    ustair(mb, Fm, 41.5, 0.0, 45.475, 6.6, [1.2, 5.0, 8.5])
    seg_rail(mb, Fm.p(41.5, 1.3), Fm.p(43.43, 1.3), 8.5)
    # SW face behind Gatewood (gw_low / gw_east): party wall in the hidden runs of the exterior wall
    poly = ccw([tuple(p) for p in VOL["w1929"]])
    for i in range(4):
        A, t, out, L = _edge(poly[i], poly[(i + 1) % 4])
        if out.dot(Vector(U2)) < -0.9:
            for (s0, s1, cov) in runs(A, t, out, L):
                if cov > 0.0:
                    party(mb, A, t, out, s0, s1, 0.0, min(cov, 13.0), "int_wall_gw", "int_wall")


# r04: 1942/1948 cross walls stand on the brick piers of the r04 facades (ext_r04 build_1942; its window centres are
# photo estimates): NE piers between the 2.0 m bays (v 21.8-32.3, 45.3-64.9), the steel door / floor-2 window at 34.8
# and the narrow stair window at 37.5; SW light-court piers on the 3.77 m rhythm (bays from v 19.55 + 1.27).
NE42 = [23.55, 27.05, 30.55, 33.55, 36.475, 47.15]
SW42 = [24.59, 28.36, 32.13, 47.21]
ST42 = (35.9, 43.44)   # SW stair hall between two SW piers (r03: WK(4)-WK(6), which cut r04 windows)


def build_1942_interior(mb):
    F = BAR
    ua, ub = 54.55, 69.07
    cw = (60.8, 62.8)
    v9 = 50.9   # SE research-lab wall on a pier of both faces (NE 50.0-51.6, SW 50.1-51.87); r03: WK(9) = 52.13
    g_out = [(ua, 19.55), (ub, 19.55), (ub, 39.71), (66.2, 39.71), (66.2, 42.89), (ub, 42.89), (ub, 66.98),
             (62.95, 66.98), (62.95, 64.5), (60.45, 64.5), (60.45, 66.98), (ua, 66.98)]   # r04: SE vestibule notch
    f1_out = [(ua, 19.55), (ub, 19.55), (ub, 39.71), (65.0, 39.71), (65.0, 42.89), (ub, 42.89), (ub, 66.98),
              (ua, 66.98)]
    plate(mb, F, g_out, [], 1.3, 1.3, "vinyl", None, "int_white")
    plate(mb, F, f1_out, [rect(57.6, 37.1, 60.5, 42.35)], 4.5, 0.25, "vinyl", "ceil_bar")
    slab(mb, F.pts(rect(ua, 19.55, ub, 66.98)), [], 7.25, 0.0, None, "ceil_bar")
    for i, (z0, z1) in enumerate(((1.3, 4.25), (4.5, 7.25))):
        sw = vsplit(19.55, ST42[0], SW42, "office") + [(ST42[0], ST42[1], "stair")] + \
            vsplit(ST42[1], v9, SW42, "office")
        # r04: NE entrance hall re-centred on the glass-block entrance at v 41.3 (ext_r04, M16 / M17 estimate)
        ne = vsplit(19.55, 39.71, NE42, "office") + [(39.71, 42.89, "hall" if i == 0 else "balcony")] + \
            vsplit(42.89, v9, NE42, "office")
        F.box(mb, "terrazzo", cw[0] + 0.075, 19.55, cw[1] - 0.075, v9 - 0.075, z0, z0 + 0.008, skip=("bottom",))
        lights(mb, F, cw[0] + 0.3, 19.9, cw[1] - 0.3, v9 - 0.3, z1, sa=1.6, sb=3.4)
        wing_side(mb, z0, z1, sw, ua, cw[0] - 0.075, cw[0], "-a", doors=[36.5])
        if i == 0:
            wing_side(mb, z0, z1, ne, cw[1] + 0.075, ub, cw[1], "+a", holes=[(40.25, 42.35, z0, z0 + 2.4)])
        else:
            wing_side(mb, z0, z1, ne, cw[1] + 0.075, ub, cw[1], "+a", doors=[41.3])
        wall(mb, F, ua, v9, ub, v9, z0, z1, doors=(61.8,))
        labroom(mb, F, ua, v9 + 0.075, ub, 66.98, z0)   # SE research lab across the end
        lights(mb, F, ua + 0.5, v9 + 0.5, ub - 0.5, 66.6, z1)
        lights(mb, F, 54.9, ST42[0] + 0.4, 60.4, ST42[1] - 0.4, z1, sa=2.7)   # stair hall
    # straight stair G -> F1 inside the stair hall (rises toward -v), rails round the F1 opening
    flight(mb, F, 57.6, 37.1, 60.5, 42.35, 1.3, 4.5, axis="b", rev=True)
    seg_rail(mb, F.p(57.6, 37.1), F.p(57.6, 42.35), 4.5)
    seg_rail(mb, F.p(57.6, 42.35), F.p(60.5, 42.35), 4.5)
    # NE entrance: vestibule at the door sill (r04: 0.6, four outside steps), short flight up to the raised ground
    # floor, double-height hall
    F.box(mb, "int_white", 67.9, 39.71, ub, 42.89, 0.0, 0.6, fm={"top": "terrazzo"})
    F.box(mb, "int_white", 66.2, 39.71, 67.9, 42.89, 0.0, 0.6)
    flight(mb, F, 66.2, 39.71, 67.9, 42.89, 0.6, 1.3, axis="a", rev=True)
    seg_rail(mb, F.p(65.0, 39.71), F.p(65.0, 42.89), 4.5)
    lights(mb, F, 65.3, 40.06, 68.8, 42.54, 7.25, sa=1.7, sb=1.6)
    # r04: SE vestibule behind the paired glazed doors (sill 0.3, ext_r04): landing and a short flight up to the
    # raised ground floor in the aisle between the lab benches, guard rails along it (estimate, like the NE entrance;
    # replaces the plinth face that showed through the door glass)
    F.box(mb, "int_white", 60.45, 66.3, 62.95, 66.98, 0.0, 0.3, fm={"top": "terrazzo"})
    F.box(mb, "int_white", 60.45, 64.5, 62.95, 66.3, 0.0, 0.3)
    flight(mb, F, 60.45, 64.5, 62.95, 66.3, 0.3, 1.3, axis="b", rev=True)
    seg_rail(mb, F.p(60.45, 64.5), F.p(60.45, 66.98), 1.3)
    seg_rail(mb, F.p(62.95, 64.5), F.p(62.95, 66.98), 1.3)


# ---------------------------------------------------------------- r04 1929 corridor features (I35 G, I28 / I31 F1)
def uph_bench(mb, F, a0, b0, a1, b1, z, mat="bench_blue"):
    """Upholstered bench: dark plinth, cushion 0.30-0.46 m."""
    F.box(mb, "furn_dark", a0 + 0.04, b0 + 0.04, a1 - 0.04, b1 - 0.04, z, z + 0.3)
    F.box(mb, mat, a0, b0, a1, b1, z + 0.3, z + 0.46)


def wall_tv(mb, F, a0, b0, a1, b1, z0, z1, face):
    """Wall TV: black bezel box with an emissive screen on the 'face' side (+a / -a / +b / -b)."""
    F.box(mb, "tv_black", a0, b0, a1, b1, z0, z1)
    d, k = 0.004, 0.04
    if face == "+a":
        F.box(mb, "tv_screen", a1, b0 + k, a1 + d, b1 - k, z0 + k, z1 - k)
    elif face == "-a":
        F.box(mb, "tv_screen", a0 - d, b0 + k, a0, b1 - k, z0 + k, z1 - k)
    elif face == "+b":
        F.box(mb, "tv_screen", a0 + k, b1, a1 - k, b1 + d, z0 + k, z1 - k)
    else:
        F.box(mb, "tv_screen", a0 + k, b0 - d, a1 - k, b0, z0 + k, z1 - k)


def wing_g(mb, z0, z1):
    """r04 1929 ground-floor corridor (I35, looking NW; sizes and positions are photo estimates): sealed concrete
    floor (build_1929_interior), a white rectangular duct and a red sprinkler main exposed under the ceiling, linear
    pendant lights, a yellow safety cabinet, and a TV with a blue bench outside the shop."""
    F = BAR
    b0, b1 = 19.9, VK(8) - 0.3
    F.box(mb, "duct_white", 37.3, b0, 38.2, b1, z1 - 0.55, z1 - 0.15)
    for k in range(int((b1 - b0) / 4.0) + 1):   # duct hangers
        cb = b0 + 0.3 + 4.0 * k
        F.box(mb, "metal_dark", 37.25, cb - 0.02, 38.25, cb + 0.02, z1 - 0.58, z1 - 0.55)
        F.box(mb, "metal_dark", 37.25, cb - 0.01, 37.27, cb + 0.01, z1 - 0.55, z1)
    F.box(mb, "pipe_red", 36.55, b0, 36.67, b1, z1 - 0.32, z1 - 0.2)
    n = int((b1 - b0) / 3.2)
    for k in range(n):
        cb = b0 + (b1 - b0) * (k + 0.5) / n
        F.box(mb, "frame_grey", 36.86, cb - 0.62, 36.98, cb + 0.62, z1 - 0.95, z1 - 0.89)
        F.box(mb, "led_slot", 36.88, cb - 0.6, 36.96, cb + 0.6, z1 - 0.96, z1 - 0.95, skip=("top",))
        for s in (-0.5, 0.5):
            F.box(mb, "metal_dark", 36.915, cb + s - 0.004, 36.925, cb + s + 0.004, z1 - 0.89, z1)
    F.box(mb, "cabinet_yellow", 38.075, 46.55, 38.525, 47.65, z0, z0 + 1.65)
    F.box(mb, "metal_dark", 38.068, 47.09, 38.075, 47.11, z0 + 0.1, z0 + 1.55)   # door seam
    wall_tv(mb, F, 38.47, 47.85, 38.525, 48.95, z0 + 1.5, z0 + 2.15, "-a")
    TEXTS.append(("Int_1929_G_TV_Text", "MANUFACTURING STUDIO", 0.07, (*F.p(38.46, 48.4), z0 + 1.86),
                  math.atan2(-U2.x, U2.y), "letter_white"))
    uph_bench(mb, F, 36.275, 45.6, 36.725, 47.6, z0)


def wing_f1(mb, z0, z1):
    """r04 1929 floor 1 (I28 NE corridor looking SE, I31 pod 1034; sizes and positions are photo estimates fitted to
    the model's grid): light grey resilient floor with two dark inlay bands, white lay-in ceiling with transverse
    LED slots, slate-painted brick on the window wall with ~0.16 m grey riser pipes ~0.25 m inside it on the pilaster
    lines (REQ 12i: no freestanding corridor columns), royal-blue pod 1034
    with a 12-seat table and TV, pod 1044 conference room, a blue bench and TV by the SE stair, a flag sign."""
    F = BAR
    ub = 47.75
    cor = [(45.675, 21.825, ub, 67.03), (42.575, VK(2) + 0.075, 45.675, 34.525), (42.575, 43.375, 45.675, 50.925),
           (42.575, 59.075, 45.675, 60.28)]
    for (a0, b0, a1, b1) in cor:
        F.box(mb, "vinyl_corr", a0, b0, a1, b1, z0, z0 + 0.008, skip=("bottom",))
        F.box(mb, "ceil_corr", a0, b0, a1, b1, z1 - 0.012, z1 - 0.004, skip=("top", "f0", "f1", "f2", "f3"))
    for vb in (45.5, 49.5):
        F.box(mb, "inlay_dark", 42.575, vb - 0.15, ub, vb + 0.15, z0 + 0.008, z0 + 0.011, skip=("bottom",))
    n = int((67.03 - 21.825) / 2.44)
    for k in range(n):
        cb = 21.825 + (67.03 - 21.825) * (k + 0.5) / n
        a_lo = 42.8 if any(b0 + 0.3 < cb < b1 - 0.3 for (_, b0, _, b1) in cor[1:]) else 45.9
        F.box(mb, "led_slot", a_lo, cb - 0.05, ub - 0.2, cb + 0.05, z1 - 0.017, z1 - 0.012, skip=("top",))
    # window wall: painted slate-blue brick between the floor-1 openings (ext_r04 REQ 12c pairs: 1.775 m sashes at
    # vc -/+ 1.0375 about a 0.30 m mullion, and the narrow window)
    wins = [(23.45, 24.15)] + [w for vc in (27.6, 32.8, 38.0, 43.1, 48.3, 53.5, 58.6, 63.8)
                               for w in ((vc - 1.925, vc - 0.15), (vc + 0.15, vc + 1.925))]
    r2 = FAM["1929"]["rows"][2]
    for (sa, sb, za, zb) in rect_fill(21.825, 67.03, z0, z1, [(w0, w1, r2[1], r2[2]) for w0, w1 in wins]):
        F.box(mb, "brick_slate", ub - 0.012, sa, ub, sb, za, zb)
    for vc in (25.0, 30.2, 35.4, 40.55, 45.7, 50.9, 56.05, 61.2):
        cyl(mb, "col_grey", F.p(47.5, vc), 0.08, z0, z1)   # riser pipe (I28, REQ 12i)
    # pod 1034 (I31): blue carpet, white 4.5 x 1.2 m table, 12 yellow chairs, TV on the SE end wall
    F.box(mb, "carpet_blue", 42.575, 34.675, 45.525, 43.225, z0, z0 + 0.01, skip=("bottom",))
    table(mb, F, 43.45, 36.7, 1.2, 4.5, z0, top="int_white")
    for k in range(5):
        cb = 37.15 + 0.9 * k
        chair(mb, F, 43.0, cb, z0, face="+a", mat="chair_yellow")
        chair(mb, F, 45.1, cb, z0, face="-a", mat="chair_yellow")
    chair(mb, F, 44.05, 36.15, z0, face="+b", mat="chair_yellow")
    chair(mb, F, 44.05, 41.75, z0, face="-b", mat="chair_yellow")
    wall_tv(mb, F, 43.35, 43.17, 44.75, 43.225, z0 + 1.1, z0 + 1.9, "-b")
    lights(mb, F, 42.975, 35.075, 45.125, 42.825, z1)
    # pod 1044: conference room (same construction as 1034, REQ 12h): grey chairs, TV on the SE end wall
    F.box(mb, "carpet_blue", 42.575, 51.075, 45.525, 58.925, z0, z0 + 0.01, skip=("bottom",))
    table(mb, F, 43.4, 53.1, 1.2, 3.8, z0, top="desk")
    for k in range(4):
        cb = 53.55 + 0.95 * k
        chair(mb, F, 42.95, cb, z0, face="+a", mat="chair_grey")
        chair(mb, F, 45.05, cb, z0, face="-a", mat="chair_grey")
    wall_tv(mb, F, 43.35, 58.87, 44.75, 58.925, z0 + 1.1, z0 + 1.9, "-b")
    lights(mb, F, 42.975, 51.475, 45.125, 58.525, z1)
    # pods: royal-blue 6 mm facing on the inner faces, cut around the storefronts and the NW door (outside: white)
    for (v0, v1, sw, ne, dn) in PODS:
        for ua, fr in ((42.575, sw), (45.519, ne)):
            for (sa, sb, za, zb) in rect_fill(v0 + 0.075, v1 - 0.075, z0, z1, [(f0, f1, z0, z0 + 2.75) for f0, f1 in fr]):
                F.box(mb, "royal_blue", ua, sa, ua + 0.006, sb, za, zb)
        for (sa, sb, za, zb) in rect_fill(42.581, 45.519, z0, z1, [(dn - 0.5, dn + 0.5, z0, z0 + 2.2)]):
            F.box(mb, "royal_blue", sa, v0 + 0.075, sb, v0 + 0.081, za, zb)
        F.box(mb, "royal_blue", 42.581, v1 - 0.081, 45.519, v1 - 0.075, z0, z1)
    # corridor: bench and TV on the SE stair wall, flag sign at pod 1044
    uph_bench(mb, F, 45.675, 61.6, 46.125, 63.6, z0)
    wall_tv(mb, F, 45.675, 62.0, 45.73, 63.2, z0 + 1.45, z0 + 2.15, "+a")
    F.box(mb, "panel_black", 45.675, 51.18, 45.975, 51.22, z0 + 2.3, z0 + 2.55)


# ======================================================================== r03 interior: Gatewood (shared constants/helpers)
# Gatewood levels: floor 1 at 0.15 (double height to the 7.3 slab soffit; small rooms get a 4.0 drop ceiling),
# floor 2 at 7.9 (soffit 7.3), floor 3 at 12.9 (soffit 11.75; r04: I22 puts Gatewood F3 1.118 m above bar F3 11.85,
# held 0.35 under the row-3 sills at 13.25); ceilings 15.45 (W block, east wing), 19.4 / 17.5
# (courtyard block under the hip / light well), 11.9 under the atrium roof. Plates are inset on exterior faces and
# reach the party line where the neighbour owns the wall slot. Room names/numbers: Purdue room lists and photos;
# positions are estimates (interior_layout.md).
GW_LV = [(0.15, None), (7.9, 7.3), (12.9, 11.75)]
W_F1 = [(-28.44, 2.85), (-25.87, 2.85), (-25.87, 4.15), (-20.91, 4.15), (-20.91, 2.85), (-4.11, 2.85),
        (-4.11, 13.95), (-18.335, 13.95), (-30.87, 26.485), (-40.18, 17.175)]
W_UP = [(-28.44, 2.85), (-4.11, 2.85), (-4.11, 13.95), (-18.335, 13.95), (-30.87, 26.485), (-40.18, 17.175)]
G3P = [(0, 0.68), (0.68, 0), (33.85, 0), (33.85, 18.75), (21.75, 18.75), (21.75, 17.255), (13.65, 17.255),
       (13.65, 18.75), (0, 18.75)]
LOW = [(0, 5.5), (-3.76, 5.5), (-3.76, 14.30), (-16.53, 14.30), (6.825, 37.655), (5.03, 39.45), (26.8, 39.45),
       (26.8, 19.55), (0, 19.55)]
VOID_A = [(-11.7, 18.6), (-1.2, 18.6), (-1.2, 23.4), (-6.9, 23.4)]
# void B (2025 floor-2 plan p14 + atrium photo): legs along the floor-2 corridor (v 27.43) and the void-edge
# corridor (u 9.2), far edge on GF a = 32.1 in front of the clock landing, closed by the courtyard-block face (b = 0)
VOID_B = [(-3.4, 27.43), (9.2, 27.43), (9.2, 32.31), (5.34, 36.17)]
EAST = [(26.8, 39.8), (26.8, 53.99), (9.365, 53.99), (6.04, 50.665), (2.86, 53.845), (-0.32, 50.665),
        (-3.5, 53.845), (-6.4325, 50.9125), (4.68, 39.8)]
LOBBY = [(6.04, 50.665), (9.22, 53.845), (6.955, 56.11), (3.775, 52.93)]
W_ST = (-13.0, 9.0, -9.7, 18.4)     # W block switch-back stair (GF frame)
G3_ST = (0.25, 4.2, 3.55, 13.4)     # courtyard-block stair (GF frame)
E_ST = (23.35, 44.5, 26.3, 53.5)    # east wing stair (BAR frame); r04: west edge 23.0 -> 23.35 (enclosure wall EW)
EW, ES = 23.2, 42.98   # r04: east stair enclosure walls on the facade piers (u 22.98-24.16 NE face, v 42.36-43.59 E face)


def xy(F, ab):
    return F.pts(ab) if F is not None else [tuple(p) for p in ab]


def uvp(ab):
    """BAR-frame (u, v) list -> xy list."""
    return [tuple(uv(u, v)) for u, v in ab]


def gfp(ab):
    return GF.pts(ab)


def ok_xy(p, poly, excl=()):
    return pip(p, poly) and not any(pip(p, e) for e in excl)


def fits(F, a0, b0, a1, b1, poly, excl=(), m=0.4):
    """True when the rectangle (grown by m) lies inside poly (xy) and outside every excluded polygon."""
    pts = [tuple(F.p(a, b))[:2] for a in (a0 - m, (a0 + a1) / 2, a1 + m) for b in (b0 - m, (b0 + b1) / 2, b1 + m)]
    return all(ok_xy(p, poly, excl) for p in pts)


def grid_fill(mb, F, a0, b0, a1, b1, z, poly, kind="bench", excl=(), sa=3.8, sb=2.8):
    """Furniture grid on frame F, keeping only items that fit inside poly and outside excl (xy polygons)."""
    na, nb = max(1, int((a1 - a0) / sa)), max(1, int((b1 - b0) / sb))
    for i in range(na):
        for j in range(nb):
            ca, cb = a0 + (a1 - a0) * (i + 0.5) / na, b0 + (b1 - b0) * (j + 0.5) / nb
            if kind == "bench" and fits(F, ca - 1.4, cb - 0.45, ca + 1.4, cb + 0.45, poly, excl, 0.7):
                bench(mb, F, ca - 1.4, cb - 0.45, 2.8, 0.9, z)
            elif kind == "machine" and fits(F, ca - 0.9, cb - 0.6, ca + 0.9, cb + 0.6, poly, excl, 0.8):
                if (i + j) % 3 == 2:
                    bench(mb, F, ca - 1.2, cb - 0.45, 2.4, 0.9, z)
                else:
                    machine(mb, F, ca - 0.9, cb - 0.6, 1.8, 1.2, z, h=1.8)
            elif kind == "desk" and fits(F, ca - 1.5, cb - 0.8, ca + 1.5, cb + 0.8, poly, excl, 0.5):
                for s in (-0.75, 0.75):   # four-desk pod with low screens
                    table(mb, F, ca + s - 0.7, cb - 0.75, 1.4, 0.7, z)
                    table(mb, F, ca + s - 0.7, cb + 0.05, 1.4, 0.7, z)
                    chair(mb, F, ca + s, cb - 1.05, z, face="+b")
                    chair(mb, F, ca + s, cb + 1.05, z, face="-b")
                F.box(mb, "furn_dark", ca - 1.45, cb - 0.02, ca + 1.45, cb + 0.02, z + 0.74, z + 1.2)
            elif kind == "study" and fits(F, ca - 0.9, cb - 0.9, ca + 0.9, cb + 0.9, poly, excl, 0.4):
                table(mb, F, ca - 0.6, cb - 0.6, 1.2, 1.2, z)
                for (da, db, f) in ((0, -0.85, "+b"), (0, 0.85, "-b"), (-0.85, 0, "+a"), (0.85, 0, "-a")):
                    chair(mb, F, ca + da, cb + db, z, face=f)
            elif kind == "lounge" and fits(F, ca - 1.2, cb - 1.2, ca + 1.2, cb + 1.2, poly, excl, 0.4):
                sofa(mb, F, ca - 1.0, cb - 1.2, 2.0, 0.8, z, back="-b")
                sofa(mb, F, ca - 1.0, cb + 0.4, 2.0, 0.8, z, back="+b")
                F.box(mb, "wood", ca - 0.5, cb - 0.3, ca + 0.5, cb + 0.3, z, z + 0.4)


def plights(mb, F, a0, b0, a1, b1, z, poly, excl=(), sa=2.4, sb=2.4):
    """Ceiling panels on a grid, kept only where the panel lies inside poly / outside excl."""
    na, nb = max(1, int((a1 - a0) / sa)), max(1, int((b1 - b0) / sb))
    for i in range(na):
        for j in range(nb):
            ca, cb = a0 + (a1 - a0) * (i + 0.5) / na, b0 + (b1 - b0) * (j + 0.5) / nb
            if fits(F, ca - 0.3, cb - 0.6, ca + 0.3, cb + 0.6, poly, excl, 0.2):
                F.box(mb, "int_light", ca - 0.3, cb - 0.6, ca + 0.3, cb + 0.6, z - 0.025, z - 0.002, skip=("top",))


def row(mb, F, rooms, b0, b1, z0, z1, cw, win, front="-a", dc=None, ceil=None, ends=(False, False)):
    """Room row between b0 and b1 along a: rooms = [(a0, a1, kind)], cross walls at each a0 (after the first;
    ends adds the outer end walls), corridor wall on line b = cw with a door per room (dc: door offset from a0) and
    a cased opening for 'open' rooms, fill + lights, optional drop ceiling height for the row."""
    doors, holes = [], []
    for (a0, a1, kind) in rooms:
        if kind == "open":
            holes.append((a0 + 0.15, a1 - 0.15, z0, min(z1, z0 + 3.2)))
            lights(mb, F, a0 + 0.4, min(b0, b1) + 0.4, a1 - 0.4, max(b0, b1) - 0.4, ceil if ceil else z1)
            continue
        if kind == "void":
            continue
        doors.append(a0 + (dc if dc else (1.0 if a1 - a0 > 2.6 else (a1 - a0) / 2)))
        if kind != "none":
            room_fill(mb, F, kind, a0 + 0.075, min(b0, b1), a1 - 0.075, max(b0, b1), z0, win, front=front)
        zl = ceil if ceil else z1
        lights(mb, F, a0 + 0.4, min(b0, b1) + 0.4, a1 - 0.4, max(b0, b1) - 0.4, zl)
        if ceil:
            F.box(mb, "int_white", a0, min(b0, b1), a1, max(b0, b1), ceil, ceil + 0.05, fm={"bottom": "ceil_bar"})
    pwall(mb, F, rooms[0][0], cw, rooms[-1][1], cw, z0, z1, holes=holes, doors=doors)
    for (a0, a1, kind) in rooms[1:]:
        wall(mb, F, a0, b0, a0, b1, z0, z1)
    for flag, a in zip(ends, (rooms[0][0], rooms[-1][1])):
        if flag:
            wall(mb, F, a, b0, a, b1, z0, z1)


def piers(P0, P1, fam, F):
    """Frame-a coordinates of the pier midpoints between the window centres of facade P0 -> P1 (bays())."""
    A, B = Vector(P0), Vector(P1)
    t = (B - A).normalized()
    cen = [A + t * c for c in bays((B - A).length, fam)[0]]
    a = sorted((p - F.o).dot(F.ax) for p in cen)
    return [(x + y) / 2 for x, y in zip(a, a[1:])]


def snap(x, mids, tol=1.8):
    m = min(mids, key=lambda q: abs(q - x)) if mids else x
    return m if abs(m - x) <= tol else x


def iwall(mb, F, a0, b0, a1, b1, z0, z1, pitch=3.4, ww=2.6, doors=(), sill=0.9, head=3.1, mat="int_wall"):
    """Corridor wall with a run of dark-framed interior windows on 'pitch' (doors take precedence)."""
    along_a = abs(a1 - a0) >= abs(b1 - b0)
    s0, s1 = sorted((a0, a1)) if along_a else sorted((b0, b1))
    wins = []
    n = int((s1 - s0) / pitch)
    for k in range(n):
        c = s0 + (s1 - s0 - n * pitch) / 2 + pitch * (k + 0.5)
        if all(abs(c - d) > ww / 2 + 0.7 for d in doors):
            wins.append((c, ww, z0 + sill, z0 + head))
    wall(mb, F, a0, b0, a1, b1, z0, z1, doors=doors, mat=mat, wins=wins)


def party_runs(mb, p0, p1, z0, zmax, m_out="int_wall_gw", m_in="int_wall", only=None, cased=(), clip=None):
    """Party wall in the hidden runs of the exterior edge p0 -> p1 (ccw, so 'out' points at the neighbour):
    z0 .. min(cov, zmax); only = covering height to accept (e.g. 13.3 for the atrium); clip = (smin, smax)."""
    A, t, out, L = _edge(p0, p1)
    for (s0, s1, cov) in runs(A, t, out, L):
        if cov <= 0.0 or (only is not None and abs(cov - only) > 0.05):
            continue
        if clip:
            s0, s1 = max(s0, clip[0]), min(s1, clip[1])
            if s1 - s0 < 0.05:
                continue
        zt = min(cov, zmax)
        if zt - z0 < 0.05:
            continue
        cs = [c for c in cased if c[0] >= s0 + 0.05 and c[1] <= s1 - 0.05 and c[3] <= zt]
        party(mb, A, t, out, s0, s1, z0, zt, m_out, m_in, (), cs)


ROMAN = ("XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI")


def _face(mb, mat, pts, n3):
    """Planar polygon whose normal is turned to face n3."""
    nrm = (pts[1] - pts[0]).cross(pts[2] - pts[0])
    mb.poly(mat, pts if nrm.dot(n3) >= 0 else pts[::-1])


def clock(mb, c_xy, n_xy, z0=7.9):
    """Heavilon Hall tower clock as shown in the Gatewood atrium (Purdue atrium photo purdue_gatewood_atrium.jpg;
    'Clock' symbol at the apex of the 2025 floor-2 plan): a square dark tower frame on the floor-2 apex landing,
    white dial with black Roman numerals facing down the atrium (n_xy), glass mechanism case under the dial at rail
    height, and a small glass pendulum box hung below the floor-2 slab. Sizes are estimates from the photo."""
    n = Vector(n_xy[:2]).normalized()
    w = Vector((-n.y, n.x))                       # the viewer's right when facing the dial
    n3, up = Vector((n.x, n.y, 0.0)), Vector((0.0, 0.0, 1.0))
    w3 = Vector((w.x, w.y, 0.0))
    CF = Fr(Vector(c_xy[:2]), w, n)              # a across the dial, b toward the viewer
    CF.box(mb, "furn_dark", -0.85, -0.55, 0.85, 0.45, z0, z0 + 0.3)              # plinth
    CF.box(mb, "glass", -0.7, -0.4, 0.7, 0.3, z0 + 0.3, z0 + 1.05)               # mechanism case
    for a in (-0.72, 0.68):
        for b in (-0.42, 0.28):
            CF.box(mb, "furn_dark", a, b, a + 0.04, b + 0.04, z0 + 0.3, z0 + 1.05)
    CF.box(mb, "furn_dark", -0.85, -0.55, 0.85, 0.45, z0 + 1.05, z0 + 1.15)
    CF.box(mb, "furn_dark", -1.05, -0.45, 1.05, 0.25, z0 + 1.15, z0 + 3.25)      # dial housing (2.1 m square)
    CF.box(mb, "wood", -1.12, -0.52, 1.12, 0.32, z0 + 3.25, z0 + 3.4)            # cornice
    apex = Vector((*CF.p(0.0, -0.1), z0 + 3.85))
    cap = [Vector((*CF.p(a, b), z0 + 3.4)) for a, b in ((-1.12, -0.52), (1.12, -0.52), (1.12, 0.32), (-1.12, 0.32))]
    for k in range(4):
        p, q = cap[k], cap[(k + 1) % 4]
        mid = (p + q) / 2
        _face(mb, "furn_dark", [p, q, apex], Vector((mid.x - apex.x, mid.y - apex.y, 0.0)))
    zc, r = z0 + 2.15, 0.9
    C = Vector((*CF.p(0.0, 0.262), zc))
    m = 32
    ring = [C + w3 * (r * math.cos(2 * math.pi * k / m)) + up * (r * math.sin(2 * math.pi * k / m)) for k in range(m)]
    _face(mb, "clock_face", ring, n3)
    for k in range(m):                            # bronze bezel ring
        a, b = ring[k], ring[(k + 1) % m]
        _face(mb, "bronze", [a, b, C + (b - C) * 1.1 + n3 * 0.004, C + (a - C) * 1.1 + n3 * 0.004], n3)
    h = math.atan2(w.y, w.x)
    for k, body in enumerate(ROMAN):              # numerals upright round the dial (FONT objects, see main)
        phi = math.radians(30 * k)
        P = C + w3 * (0.7 * math.sin(phi)) + up * (0.7 * math.cos(phi)) + n3 * 0.018
        TEXTS.append(("Clock_Numeral_%02d" % k, body, 0.15, (P.x, P.y, P.z - 0.055), h, "metal_dark"))
    for phi, L, wd in ((math.radians(300), 0.42, 0.05), (math.radians(60), 0.66, 0.035)):   # hands at 10:10
        d = w3 * math.sin(phi) + up * math.cos(phi)
        s = w3 * math.cos(phi) - up * math.sin(phi)
        b0 = C + n3 * 0.03 - d * 0.1
        _face(mb, "metal_dark", [b0 - s * wd, b0 + d * (L + 0.1) - s * wd * 0.4, b0 + d * (L + 0.1) + s * wd * 0.4,
                                 b0 + s * wd], n3)
    CF.box(mb, "metal_dark", -0.04, 0.262, 0.04, 0.3, zc - 0.04, zc + 0.04)        # centre boss
    # pendulum box below the floor-2 slab (soffit 7.3)
    CF.box(mb, "furn_dark", -0.33, -0.28, 0.33, 0.28, z0 - 2.5, z0 - 2.4)
    CF.box(mb, "glass", -0.3, -0.25, 0.3, 0.25, z0 - 2.4, z0 - 0.6)
    for a in (-0.32, 0.28):
        for b in (-0.27, 0.23):
            CF.box(mb, "furn_dark", a, b, a + 0.04, b + 0.04, z0 - 2.4, z0 - 0.6)
    CF.box(mb, "bronze", -0.015, -0.015, 0.015, 0.015, z0 - 2.0, z0 - 0.6)          # rod
    CF.box(mb, "bronze", -0.14, -0.03, 0.14, 0.03, z0 - 2.15, z0 - 1.87)            # bob


# ======================================================================== r03 interior: Gatewood W block and courtyard block


def w_excl(fl):
    """Areas of the W block that are not the open g2 zone on floor fl (1, 2, 3), as xy polygons."""
    ex = [uvp(rect(-30.6, 8.45, -4.11, 10.75)), uvp(rect(-17.7, 10.6, -4.11, 13.95)),
          gfp(rect(W_ST[0] - 0.7, W_ST[1] - 0.7, W_ST[2] + 0.7, W_ST[3] + 0.4))]
    ex.append(uvp(rect(-28.7, 2.85, -4.11, 10.75)) if fl == 1 else uvp(rect(-26.2, 2.85, -4.11, 8.6)))
    return ex


def build_w_interior(mb):
    F = BAR
    wf1, wup = uvp(W_F1), uvp(W_UP)
    sth = gfp(rect(W_ST[0], W_ST[1] + 1.3, W_ST[2], W_ST[3]))
    slab(mb, wf1, [], 0.15, 0.15, "terrazzo", None, "int_white")
    for zt, zb in GW_LV[1:]:
        slab(mb, wup, [sth], zt, zt - zb, "carpet", "ceil_bar", "int_white")
    slab(mb, wup, [], 15.45, 0.0, None, "ceil_bar")
    se = piers(uv(-28.61, 14.30), uv(-3.76, 14.30), FAM["gw16"], BAR)
    s13, s85, s175 = snap(-13.0, se), snap(-8.5, se), snap(-17.5, se)
    # ---- floor 1 (0.15, double height to 7.3)
    z0, z1 = 0.15, 7.3
    wall(mb, F, -25.87, 4.15, -25.87, 7.4, z0, 4.6)                     # vestibule 1H12 behind the portal
    wall(mb, F, -20.91, 4.15, -20.91, 8.525, z0, z1)
    wall(mb, F, -25.87, 7.4, -20.91, 7.4, z0, 4.6, doors=(-24.5, -22.3), mat="rail_glass", th=0.04, dh=2.6, dw=1.6)
    F.box(mb, "int_white", -25.87, 4.15, -20.91, 7.4, 4.6, 4.66, fm={"bottom": "ceil_bar"})
    F.box(mb, "int_wall_gw", -25.87, 4.15, -20.91, 4.3, 4.66, z1)
    lights(mb, F, -25.5, 4.5, -21.3, 7.0, 4.6, sa=2.0, sb=1.6)
    F.box(mb, "wood", -27.7, 8.1, -26.6, 10.3, z0, z0 + 1.05)            # lobby: reception desk, seating
    F.box(mb, "lab_top", -27.75, 8.05, -26.55, 10.35, z0 + 1.05, z0 + 1.1)
    sofa(mb, F, -25.0, 9.7, 2.4, 0.8, z0, back="+b")
    sofa(mb, F, -22.3, 9.7, 1.2, 0.8, z0, back="+b")
    lights(mb, F, -28.0, 7.7, -21.2, 10.4, z1, sa=2.3, sb=1.4)
    iwall(mb, F, -20.91, 8.525, -4.11, 8.525, z0, z1, doors=(-19.7, -6.2))   # Research Lab 1164 (high bay)
    grid_fill(mb, F, -20.4, 3.5, -4.6, 8.0, z0, wf1, "machine", sa=3.4, sb=2.25)
    for b in (3.3, 8.1):   # bridge-crane runway beams and the bridge with its hoist
        F.box(mb, "metal_dark", -20.8, b - 0.12, -4.25, b + 0.12, 6.3, 6.6)
    F.box(mb, "metal_dark", -12.6, 3.2, -12.2, 8.2, 6.0, 6.3)
    F.box(mb, "machine", -12.55, 5.4, -12.25, 5.9, 5.4, 6.0)
    lights(mb, F, -20.5, 3.3, -4.5, 8.1, z1, sa=3.3, sb=2.4)
    F.box(mb, "int_white", -20.91, 8.6, -4.11, 10.6, 4.0, 4.06, fm={"bottom": "ceil_bar"})   # corridor ceiling
    lights(mb, F, -20.6, 8.6, -4.4, 10.6, 4.0, sa=2.4, sb=2.0)
    row(mb, F, [(s175, s13, "rest"), (s13, -8.7, "rest"), (-8.7, -6.3, "open"), (-6.3, -4.11, "office")],
        10.675, 13.95, z0, z1, 10.675, "+b", ceil=4.0, ends=(True, False))
    grid_fill(mb, GF, -15.5, 0.5, -0.5, 18.5, z0, wf1, "machine", w_excl(1), sa=3.4, sb=2.6)
    plights(mb, GF, -15.5, 0.5, -0.5, 18.5, z1, wf1, w_excl(1)[2:3], 3.0, 3.0)
    # ---- floors 2 and 3 (offices and conference rooms on the mall side, lab / open office in the g2 tail)
    nw = [-26.1, -23.39, -19.5, -15.53, -12.28, -9.035, -4.11]   # pier centres of the NW face
    for k, (z0, z1) in enumerate(((7.9, 11.75), (12.9, 15.45))):
        F.box(mb, "vinyl", -30.5, 8.6, -4.11, 10.6, z0, z0 + 0.006, skip=("bottom",))
        lights(mb, F, -30.2, 8.6, -4.4, 10.6, z1, sa=3.25, sb=2.0)
        mr = [(x, y, "office") for x, y in zip(nw, nw[1:])]
        if k == 0:   # conference rooms 2163-2165
            mr[2:5] = [(x, y, "class") for (x, y, _) in mr[2:5]]
            sr = [(s175, s13, "rest"), (s13, -9.0, "office"), (-9.0, -6.0, "open"), (-6.0, -4.11, "office")]
        else:
            sr = [(s175, s13, "rest"), (s13, s85, "office"), (s85, -4.11, "office")]
        row(mb, F, mr, 2.85, 8.525, z0, z1, 8.525, "-b", front="-a", ends=(True, False))
        row(mb, F, sr, 10.675, 13.95, z0, z1, 10.675, "+b", ends=(True, False))
        grid_fill(mb, GF, -15.5, 0.5, -0.5, 18.5, z0, wup, ("desk", "bench")[k], w_excl(2), sa=3.6, sb=3.0)
        plights(mb, GF, -15.5, 0.5, -0.5, 18.5, z1, wup, w_excl(2)[2:3], 3.0, 3.0)
    # ---- W stair (switch-back against the SW wall) with its enclosure
    ustair(mb, GF, *W_ST, [0.15, 7.9, 12.9])
    seg_rail(mb, GF.p(W_ST[0], W_ST[1] + 1.3), GF.p((W_ST[0] + W_ST[2]) / 2, W_ST[1] + 1.3), 12.9)
    for z0, z1 in ((0.15, 7.3), (7.9, 11.75), (12.9, 15.45)):
        wall(mb, GF, W_ST[0] - 0.1, W_ST[1], W_ST[0] - 0.1, W_ST[3], z0, z1)
        wall(mb, GF, W_ST[2] + 0.1, W_ST[1], W_ST[2] + 0.1, W_ST[3], z0, z1, doors=(W_ST[1] + 0.65,))
    # ---- party walls: g1 / atrium (cased links at the corridor and the balcony), g1 / g3 corner, g2 / g3
    party_runs(mb, uv(-3.76, 14.30), uv(-3.76, 2.30), 0.0, 13.3, only=13.3,
               cased=[(3.9, 5.5, 0.15, 3.4), (3.9, 5.5, 7.9, 10.2)])
    party_runs(mb, uv(-28.61, 14.30), uv(-3.76, 14.30), 0.0, 13.3, only=13.3,
               cased=[(20.11, 22.11, 0.15, 3.4), (19.61, 22.61, 7.9, 10.2)])
    party_runs(mb, uv(-28.61, 14.30), uv(-3.76, 14.30), 0.0, 16.0, only=20.0)
    party_runs(mb, GF.p(0.0, 19.1), GF.p(0.0, 0.0), 0.0, 15.8, clip=(0.0, 18.42),
               cased=[(15.6, 17.6, 0.15, 3.4), (15.6, 17.6, 7.9, 10.2), (15.6, 17.6, 12.9, 15.2)])


def build_g3_interior(mb):
    F = GF
    g3p = gfp(G3P)
    sth = gfp(rect(G3_ST[0], G3_ST[1] + 1.3, G3_ST[2], G3_ST[3]))
    well = rect(6.5, 6.5, 27.7, 12.6)
    wellb = rect(6.38, 6.38, 27.82, 12.72)  # bulkhead 0.12 m outside the brick light-well walls (no z-fighting)
    slab(mb, g3p, [], 0.15, 0.15, "terrazzo", None, "int_white")
    for zt, zb in GW_LV[1:]:
        slab(mb, g3p, [sth], zt, zt - zb, "carpet", "ceil_g3", "int_white")
    slab(mb, g3p, [gfp(wellb)], 19.4, 0.0, None, "ceil_g3")
    slab(mb, gfp(wellb), [], 17.5, 0.0, None, "ceil_g3")
    F.box(mb, "int_white", *wellb[0], *wellb[2], 17.5, 19.4, skip=("top", "bottom"))   # bulkhead under the well
    S = [Vector(p) for p in VOL["g3_south"]]
    fam = FAM["gw20"]
    sp = sorted(piers(S[0], S[1], fam, F) + piers(S[4], S[5], fam, F) +
                piers(S[2], S[3], dict(fam, rows=fam["rows"][1:]), F))
    a7, a28 = snap(8.8, sp), snap(28.0, sp)   # r04: a7 on the pier past the 6.4-7.6 window (snap(7.0) missed by 0.07)
    a5 = snap(5.1, sp)   # r04: F2 landing / first office wall on the pier between the 2.47-4.07 and 6.2-7.8 windows
    # ---- floor 1: corridor open to the atrium, interior-window wall, study rooms, labs 1185 / 1183, south lobby
    z0, z1 = 0.15, 7.3
    iwall(mb, F, 3.8, 4.0, 13.65, 4.0, z0, z1, doors=(5.4, a7 + 1.0))
    pwall(mb, F, 13.65, 4.0, 21.75, 4.0, z0, z1, holes=[(14.0, 21.4, z0, 4.3)])
    iwall(mb, F, 21.75, 4.0, 33.85, 4.0, z0, z1, doors=(22.8, a28 + 1.0))
    for a in (a7, 13.65, 21.75, a28):
        wall(mb, F, a, 4.0, a, 17.3 if a in (13.65, 21.75) else 18.75, z0, z1)
    wall(mb, F, 3.8, 11.4, a7, 11.4, z0, 4.0, doors=(5.4,))
    for r in (rect(3.8, 4.0, a7, 18.75), rect(0.0, 13.75, 3.8, 18.75)):
        F.box(mb, "int_white", *r[0], *r[2], 4.0, 4.06, fm={"bottom": "ceil_bar"})
        lights(mb, F, r[0][0] + 0.4, r[0][1] + 0.4, r[2][0] - 0.4, r[2][1] - 0.4, 4.0)
    grid_fill(mb, F, 3.9, 4.1, a7 - 0.1, 11.3, z0, g3p, "study", sa=3.0, sb=3.4)
    grid_fill(mb, F, 3.9, 11.5, a7 - 0.1, 18.6, z0, g3p, "study", sa=3.0, sb=3.4)
    grid_fill(mb, F, 0.1, 13.85, 3.7, 18.6, z0, g3p, "study", sa=3.6, sb=2.5)
    labroom(mb, F, a7 + 0.1, 4.1, 13.55, 18.65, z0)
    grid_fill(mb, F, 14.3, 5.2, 21.1, 16.4, z0, g3p, "lounge", sa=3.4, sb=3.7)
    grid_fill(mb, F, 21.9, 4.2, a28 - 0.1, 18.6, z0, g3p, "machine", sa=3.0, sb=2.8)
    labroom(mb, F, a28 + 0.1, 4.1, 33.75, 18.65, z0, machines=True)
    for a0, a1 in ((a7, 13.65), (13.65, 21.75), (21.75, a28), (a28, 33.85)):
        lights(mb, F, a0 + 0.4, 4.4, a1 - 0.4, 18.3, z1, sa=2.6, sb=2.8)
    lights(mb, F, 0.8, 0.6, 33.4, 3.6, z1, sa=3.4, sb=3.0)
    # ---- floor 2: balcony over the atrium, inner rooms, corridor, south offices on the window piers
    z0, z1 = 7.9, 11.75
    seg_rail(mb, F.p(19.72, 0.0), F.p(30.04, 0.0), z0)
    iwall(mb, F, 3.8, 4.0, 33.85, 4.0, z0, z1, doors=(5.0, 11.6, 18.4, 25.2, 31.0))
    row(mb, F, [(3.8, 10.6, "class"), (10.6, 17.4, "class"), (17.4, 24.2, "lab"), (24.2, 33.85, "lab")],
        4.0, 11.0, z0, z1, 11.0, "-b", front="-a")
    lights(mb, F, 0.8, 0.6, 33.4, 3.6, z1, sa=3.4, sb=3.0)
    lights(mb, F, 4.1, 11.1, 33.6, 13.5, z1, sa=3.4, sb=2.4)
    for (a0, a1, b1) in ((a5, 13.65, 18.75), (13.65, 21.75, 17.255), (21.75, 33.85, 18.75)):
        e = [a0] + [m for m in sp if a0 + 1.5 < m < a1 - 1.5] + [a1]
        row(mb, F, [(x, y, "office") for x, y in zip(e, e[1:])], 13.6, b1, z0, z1, 13.6, "+b", ends=(True, False))
    lights(mb, F, 0.4, 13.9, a5 - 0.4, 18.4, z1, sa=1.5, sb=2.4)
    # ---- floor 3: open research lab under the hip ceiling and the light-well bulkhead
    z0 = 12.9
    grid_fill(mb, F, 4.4, 0.8, 33.4, 18.2, z0, g3p, "bench", sa=4.2, sb=2.9)
    plights(mb, F, 0.5, 0.5, 33.6, 18.5, 19.4, g3p, [gfp(wellb)], 3.4, 3.0)
    lights(mb, F, 6.8, 6.8, 27.4, 12.3, 17.5, sa=3.4, sb=2.0)
    # ---- stair and enclosure (all floors)
    ustair(mb, F, *G3_ST, [0.15, 7.9, 12.9])
    seg_rail(mb, F.p(G3_ST[0], G3_ST[1] + 1.3), F.p((G3_ST[0] + G3_ST[2]) / 2, G3_ST[1] + 1.3), 12.9)
    for z0, z1 in ((0.15, 7.3), (7.9, 11.75), (12.9, 19.4)):
        wall(mb, F, 3.8, 4.0, 3.8, 13.75, z0, z1, doors=(4.85,))
        wall(mb, F, 0.0, 13.75, 3.8, 13.75, z0, z1)   # r04: 13.5 -> 13.75, clear of the F3 clerestory window (b 12.07-13.57)
    # ---- party walls: east wing / atrium corner (cased links), floor-3 strip above the atrium roof
    party_runs(mb, F.p(34.2, 19.1), F.p(34.2, 0.0), 0.0, 19.2,
               cased=[(5.5, 8.1, 0.15, 3.4), (5.5, 8.1, 7.9, 10.2), (5.5, 8.1, 12.9, 15.2)])
    party_runs(mb, F.p(34.2, 0.0), F.p(0.0, 0.0), 12.9, 13.3, only=13.3)


# ======================================================================== r03 interior: Gatewood atrium, east wing, assembly
# Atrium floor 2 follows the 2015 MSKTD space plan p45 (to scale) and the 2025 evacuation plan p14, fitted to the
# model envelope (the atrium/east-wing party line at v 39.45-39.8 comes from the exterior).
LOW2 = [(0, 5.5), (-3.76, 5.5), (-3.76, 14.30), (-16.53, 14.30), (-3.4, 27.43), (9.2, 27.43), (9.2, 32.31),
        (5.34, 36.17), (6.825, 37.655), (5.03, 39.45), (26.8, 39.45), (26.8, 19.55), (0, 19.55)]   # void B notch
COLS = [(-11.2, 18.95), (-1.55, 18.95), (-1.55, 23.05), (9.55, 27.1), (9.55, 32.3)]  # r04: no column at (-2.3, 26.9)
CLOCK_GF = (33.1, -1.5)   # p14 'Clock' at the apex landing (GF frame), dial facing down the atrium (-a)


def edge_piers(poly, d, fam, F):
    """Pier midpoints (frame a) of the facade edges of poly whose outward normal is along d (xy)."""
    P = ccw([tuple(p) for p in poly])
    res = []
    for i in range(len(P)):
        A, t, out, L = _edge(P[i], P[(i + 1) % len(P)])
        if out.dot(Vector(d)) > 0.9 and L > 3.0:
            res += piers(P[i], P[(i + 1) % len(P)], fam, F)
    return sorted(res)


def classroom_1130(mb):
    """Tiered classroom (Purdue room list: ME 1130 in the Gatewood atrium block): eight 0.15 m tiers rising to the
    back (the old court wall of the 1932 bar), continuous tables with black chairs, centre aisle, front flat zone
    with lectern and whiteboards; double height to the 7.3 soffit. Size and orientation are estimates."""
    F = BAR
    wall(mb, F, 10.6, 19.55, 10.6, 39.45, 0.15, 7.3, doors=(35.8, 38.2), dw=1.6)
    for k in range(8):
        v1 = 34.5 - 1.87 * k
        v0, h = v1 - 1.87, 0.15 + 0.15 * (k + 1)
        F.box(mb, "int_white", 10.675, max(19.55, v0), 26.8, v1, 0.15, h, fm={"top": "carpet"}, skip=("bottom",))
        for (s0, s1) in ((11.3, 17.9), (19.3, 26.2)):
            table(mb, F, s0, v1 - 0.58, s1 - s0, 0.45, h)
            n = int((s1 - s0) / 0.7)
            for j in range(n):
                chair(mb, F, s0 + (s1 - s0) * (j + 0.5) / n, v1 - 1.05, h, face="+b")
    # r05 (review_r04 I2, I15 photo): one long dark slate chalkboard with a chalk tray instead of two whiteboards,
    # and horizontal wood rails across the front wall (heights are photo estimates)
    F.box(mb, "chalkboard", 11.6, 39.39, 25.6, 39.45, 1.0, 2.0)
    F.box(mb, "frame_grey", 11.6, 39.33, 25.6, 39.45, 0.96, 1.0)
    for k in range(6):   # horizontal panel reveals on the front wall above the board (I15)
        zr = 2.45 + 0.62 * k
        F.box(mb, "frame_grey", 10.675, 39.43, 26.8, 39.45, zr, zr + 0.025)
    for k in range(7):   # and on the aisle-side wall above the doors
        zr = 2.45 + 0.62 * k
        F.box(mb, "frame_grey", 10.675, 19.6, 10.695, 39.43, zr, zr + 0.025)
    F.box(mb, "wood", 17.9, 37.0, 19.3, 37.6, 0.15, 1.1)   # lectern / instructor station
    F.box(mb, "board", 14.5, 39.4, 23.2, 39.42, 3.3, 6.6)  # projection screen
    # I15: long parallel rows of recessed linear fixtures.
    for a in (12.0, 15.1, 18.2, 21.3, 24.4):
        for b in (20.3, 24.9, 29.5, 34.1):
            F.box(mb, "led_slot", a - 0.08, b, a + 0.08, b + 4.35, 7.277, 7.291, skip=("top",))


def display_case(mb, F, a, b):
    width, depth = 0.59, 1.04
    for z0, z1 in ((0.15, 0.55), (2.37, 2.47)):
        F.box(mb, "wood", a, b, a + width, b + depth, z0, z1)
    for u in (a + 0.022, a + width - 0.045):
        for v in (b + 0.022, b + depth - 0.045):
            F.box(mb, "bronze_dark", u, v, u + 0.023, v + 0.023, 0.55, 2.37)
        F.box(mb, "rail_glass", u, b + 0.045, u + 0.008, b + depth - 0.043, 0.55, 2.37)
    for v in (b + 0.036, b + depth - 0.044):
        F.box(mb, "rail_glass", a + 0.045, v, a + width - 0.045, v + 0.008, 0.55, 2.37)
    for level in (0.88, 1.29, 1.70, 2.11):
        F.box(mb, "rail_glass", a + 0.045, b + 0.045, a + width - 0.045, b + depth - 0.045, level, level + 0.014)
    F.box(mb, "case_light", a + 0.05, b + 0.12, a + 0.065, b + depth - 0.12, 2.33, 2.37)


def build_atrium(mb):
    F = BAR
    low, low2 = uvp(LOW), uvp(LOW2)
    va, vb = uvp(VOID_A), uvp(VOID_B)
    cof = sky_coffer()
    slab(mb, low, [], 0.15, 0.15, "terrazzo", None, "int_white")
    slab(mb, low2, [va], 7.9, 0.6, "carpet", "ceil_g3", "int_white")
    slab(mb, low, [cof], 11.9, 0.0, None, "ceil_g3")   # r04: tile grid on the courtyard axis (I25, ANSWER 9)
    for i in range(4):  # coffer sides 11.9-12.15 (rect runs clockwise in world xy: faces point into the recess)
        p, q = Vector(cof[i]), Vector(cof[(i + 1) % 4])
        mb.poly("int_white", [(p.x, p.y, 11.9), (q.x, q.y, 11.9), (q.x, q.y, 12.15), (p.x, p.y, 12.15)])
    slab(mb, cof, sky_shafts(), 12.15, 0.0, None, "int_white")
    for c in COLS:
        cyl(mb, "column", uv(*c), 0.33, 0.15, 11.9)
    for P in (VOID_A, VOID_B):
        for i in range(len(P) - (1 if P is not VOID_A else 0)):
            rail = seg_rail
            if P is VOID_B and i == 2:     # r04: frameless glass nose in front of the clock (I25)
                rail = glass_rail
            elif P is VOID_B and i == 1:   # r04: side bridge with three warm-wood rails on steel posts (I26)
                rail = wood_rail
            rail(mb, uv(*P[i]), uv(*P[(i + 1) % len(P)]), 7.9)
    clock(mb, GF.p(*CLOCK_GF), -(Vector(U2) + Vector(V2)) / SQ2, 7.9)
    # ---- floor 1: link corridor, open atrium (lounge, study, display cases), kitchen / IDF, classroom 1130
    classroom_1130(mb)
    # Brown-framed, tall ground-level display lites with a separate transom.
    pwall(mb, F, 7.0, 22.0, 7.0, 32.0, 0.15, 4.0, doors=(25.0, 29.8), fmat="frame_brown",
          dmat="oak_door", lite=(0.32, 0.53, 1.96),
          wins=[(22.35, 24.07, 0.34, 2.68), (22.35, 24.07, 2.76, 3.57),
                (25.93, 27.65, 0.34, 2.68), (25.93, 27.65, 2.76, 3.57),
                (30.52, 31.76, 0.34, 2.68), (30.52, 31.76, 2.76, 3.57)])
    for v in (22.0, 27.0, 32.0):
        wall(mb, F, 7.0, v, 10.6, v, 0.15, 4.0)
    F.box(mb, "int_white", 7.0, 22.0, 10.6, 32.0, 4.0, 4.06, fm={"bottom": "ceil_bar"})
    F.box(mb, "furn_dark", 9.95, 22.3, 10.5, 26.7, 0.15, 1.05)
    F.box(mb, "lab_top", 9.9, 22.3, 10.55, 26.7, 1.05, 1.1)
    F.box(mb, "machine", 9.7, 27.6, 10.45, 31.4, 0.15, 2.3)
    lights(mb, F, 7.4, 22.4, 10.2, 31.6, 4.0, sa=1.8, sb=2.5)
    # I18: freestanding tall display cabinets stand at intervals along the
    # wall, with warm plinths, clear sheet glass and lit glass shelves.
    for a0, b0 in ((6.23, 23.0), (6.23, 27.25), (6.23, 31.26)):
        display_case(mb, F, a0, b0)
    for b0 in (24.3, 28.5, 32.85):
        F.box(mb, "wood", 6.13, b0, 6.81, b0 + 1.60, 0.15, 0.44)
        F.box(mb, "sofa", 6.12, b0 + 0.03, 6.64, b0 + 1.57, 0.44, 0.55)

    cx = [uvp(rect(c[0] - 0.9, c[1] - 0.9, c[0] + 0.9, c[1] + 0.9)) for c in COLS]
    ex1 = cx + [uvp(rect(6.8, 19.55, 26.8, 39.45)), uvp(rect(-3.76, 5.5, 0.0, 19.9)), uvp(rect(5.4, 34.2, 8.6, 37.4))]
    grid_fill(mb, F, -12.0, 15.0, 6.8, 27.0, 0.15, low, "lounge", ex1, sa=4.2, sb=4.0)
    grid_fill(mb, F, -3.0, 27.0, 6.8, 38.5, 0.15, low, "study", ex1, sa=3.2, sb=3.0)
    # I18: a close-spaced series of small recessed lamps on each verge and
    # small directional track fixtures rather than a grid of luminous panels.
    for b in (20.4, 22.3, 24.2, 26.1, 28.0, 29.9, 31.8, 33.7, 35.6, 37.5):
        for a in (6.4, 4.8):
            if ok_xy(F.p(a, b), low2, (va, vb)):
                cyl(mb, "frame_grey", F.p(a, b), 0.072, 7.25, 7.30)
                cyl(mb, "case_light", F.p(a, b), 0.051, 7.245, 7.252)
        if ok_xy(F.p(-1.85, b), low2, (va, vb)):
            F.box(mb, "steel", -1.88, b - 0.8, -1.82, b + 0.8, 7.235, 7.27)
            cyl(mb, "bronze_dark", F.p(-1.85, b), 0.082, 7.06, 7.23)
            cyl(mb, "case_light", F.p(-1.85, b), 0.055, 7.055, 7.07)
    lights(mb, F, -3.5, 5.8, -0.25, 19.3, 7.3, sa=3.0, sb=2.4)
    # ---- floor 2 (p45 / p14): tutoring rooms 2142 / 2138 / 2134 and student workroom 2130 on the old court wall,
    #      corridor v 25.3-27.43 on the void-B edge, void-edge corridor u 9.2-10.6, student lounge 2137, the open
    #      Railside lounge 2108, offices 2129-2121 and 2128-2122 either side of corridor u 21.0-22.6; clock landing
    z0, z1 = 7.9, 11.9
    row(mb, F, [(0.0, 6.65, "class"), (6.65, 13.15, "class"), (13.15, 19.65, "class"), (19.65, 26.8, "complab")],
        19.55, 25.3, z0, z1, 25.3, "-b", front="-a", ends=(True, False))
    wall(mb, F, 10.6, 27.43, 26.8, 27.43, z0, z1)
    wall(mb, F, 10.6, 27.43, 10.6, 33.2, z0, z1, doors=(32.3,), wins=((29.4, 2.4, z0 + 0.9, z0 + 3.0),))
    wall(mb, F, 10.6, 33.2, 16.4, 33.2, z0, z1)
    grid_fill(mb, F, 11.0, 27.5, 16.4, 33.1, z0, low2, "lounge", [], sa=2.9, sb=2.8)     # 2137 student lounge
    lights(mb, F, 11.0, 27.8, 16.0, 32.8, z1)
    grid_fill(mb, F, 10.8, 33.3, 16.4, 39.2, z0, low2, "lounge", [], sa=2.9, sb=2.95)    # 2108 Railside (open)
    for k in range(3):   # counter with stools facing the void along the Railside edge
        F.box(mb, "lab_top", 10.75, 33.6 + 1.9 * k, 11.15, 35.2 + 1.9 * k, z0 + 1.02, z0 + 1.07)
        F.box(mb, "furn_dark", 10.85, 33.7 + 1.9 * k, 11.05, 35.1 + 1.9 * k, z0, z0 + 1.02)
    wall(mb, F, 16.4, 27.43, 16.4, 39.45, z0, z1)
    pwall(mb, F, 21.0, 27.43, 21.0, 39.45, z0, z1, doors=[27.43 + 2.404 * k + 1.8 for k in range(5)], dw=0.9)
    pwall(mb, F, 22.6, 27.43, 22.6, 39.45, z0, z1, doors=[27.43 + 3.005 * k + 2.1 for k in range(4)], dw=0.9)
    for k in range(5):   # offices 2129 .. 2121 (interior offices, desk away from the door wall)
        b0, b1 = 27.43 + 2.404 * k, 27.43 + 2.404 * (k + 1)
        if k:
            wall(mb, F, 16.4, b0, 21.0, b0, z0, z1)
        office(mb, F, 16.5, b0 + 0.08, 20.9, b1 - 0.08, z0, win="-a")
        lights(mb, F, 16.8, b0 + 0.4, 20.6, b1 - 0.4, z1)
    for k in range(4):   # student organisation offices 2128 .. 2122 against the 1929 wall
        b0, b1 = 27.43 + 3.005 * k, 27.43 + 3.005 * (k + 1)
        if k:
            wall(mb, F, 22.6, b0, 26.8, b0, z0, z1)
        office(mb, F, 22.7, b0 + 0.08, 26.7, b1 - 0.08, z0, win="+a")
        lights(mb, F, 23.0, b0 + 0.4, 26.4, b1 - 0.4, z1)
    lights(mb, F, 21.0, 25.5, 22.6, 39.2, z1, sa=1.6, sb=3.0)
    ex2 = cx + [uvp(rect(-0.2, 19.55, 26.8, 25.4)), uvp(rect(10.45, 27.35, 26.8, 33.3)),
                uvp(rect(16.25, 33.1, 26.8, 39.45)), va, vb]
    plights(mb, F, -16.0, 5.5, 26.8, 39.45, z1, low2, ex2 + [cof], 3.0, 3.0)
    # ---- party walls: atrium / east wing (floor-1 lab door; floor-2 corridor u 21.0-22.6 continues north)
    pwall(mb, F, 5.03, 39.625, 26.8, 39.625, 0.0, 13.3, th=0.35, mat="int_wall_gw",
          holes=[(5.4, 6.8, 0.15, 2.5), (21.15, 22.45, 7.9, 10.1)])
    lob = uvp(LOBBY)
    slab(mb, lob, [], 0.15, 0.15, "terrazzo", None, "int_white")
    slab(mb, lob, [], 4.0, 0.0, None, "ceil_bar")
    for poly in VOL["gw_east"]:
        P = ccw([tuple(p) for p in poly])
        for i in range(len(P)):
            party_runs(mb, P[i], P[(i + 1) % len(P)], 4.0, 4.6, only=4.6)
    plights(mb, F, 3.8, 50.7, 9.2, 56.1, 4.0, lob, (), 1.6, 1.6)


def build_east_interior(mb):
    F = BAR
    east = uvp(EAST)
    sth = uvp(rect(E_ST[0], E_ST[1] + 1.3, E_ST[2], E_ST[3]))
    slab(mb, east, [], 0.15, 0.15, "terrazzo", None, "int_white")
    for zt, zb in GW_LV[1:]:
        slab(mb, east, [sth], zt, zt - zb, "vinyl", "ceil_bar", "int_white")
    slab(mb, east, [], 15.45, 0.0, None, "ceil_bar")
    fam = dict(FAM["gw18"], end=0.45, pitch=2.9)
    npr = edge_piers(VOL["gw_east"][0], -Vector(V2), fam, F)
    spr = edge_piers(VOL["gw_east"][0], Vector(V2), fam, F)
    ex = [uvp(rect(EW - 0.3, ES - 0.3, 26.8, 53.99))]
    # ---- floor 1: high-bay lab open to the side lobby, stair enclosure
    grid_fill(mb, F, -5.0, 40.4, 22.4, 53.6, 0.15, east, "machine", ex + [uvp(rect(2.5, 47.5, 9.5, 54.0))],
              sa=3.4, sb=2.6)
    plights(mb, F, -6.0, 39.8, 26.8, 54.0, 7.3, east, ex, 3.0, 3.0)
    for (z0, z1) in ((0.15, 7.3), (7.9, 11.75), (12.9, 15.45)):
        wall(mb, F, EW, ES, EW, 53.99, z0, z1, doors=(45.15,))
        wall(mb, F, EW, ES, 26.8, ES, z0, z1)
    ustair(mb, F, *E_ST, [0.15, 7.9, 12.9])
    seg_rail(mb, F.p(E_ST[0], E_ST[1] + 1.3), F.p((E_ST[0] + E_ST[2]) / 2, E_ST[1] + 1.3), 12.9)
    # ---- floors 2 and 3: corridor v 44.5-46.5, offices / classroom on the north, labs in the sawtooth bays
    for k, (z0, z1) in enumerate(((7.9, 11.75), (12.9, 15.45))):
        F.box(mb, "terrazzo", -0.5, 44.5, EW, 46.5, z0, z0 + 0.006, skip=("bottom",))
        lights(mb, F, 0.0, 44.5, 22.6, 46.5, z1, sa=3.0, sb=2.0)
        e = [4.75] + [snap(x, npr) for x in (9.4, 14.1, 18.6)] + [EW]
        kinds = ("office", "class", "office", "open") if k == 0 else ("office",) * 4   # F2: link to the atrium
        row(mb, F, [(x, y, kd) for x, y, kd in zip(e, e[1:], kinds)], 39.8, 44.5, z0, z1, 44.5, "-b",
            front="-a", ends=(False, False))
        s1 = snap(14.5, spr)
        pwall(mb, F, -0.5, 46.5, EW, 46.5, z0, z1, doors=(1.0, 7.0, s1 + 1.0))
        wall(mb, F, 6.04, 46.5, 6.04, 50.6, z0, z1)
        wall(mb, F, s1, 46.5, s1, 53.9, z0, z1)
        grid_fill(mb, F, -6.0, 46.8, 22.6, 53.8, z0, east, "bench" if k == 0 else "desk", ex, sa=3.6, sb=2.6)
        plights(mb, F, -6.0, 46.6, 22.8, 54.0, z1, east, ex, 2.8, 2.6)
    # ---- party walls: gw_east / 1929 above the 1929 roof belongs to the facade; nothing else to add


def build_interior(M, root):
    """r03 interior: one object per material for each part, all parented to AssetRoot (first-pass interior objects
    stay in the hidden ME_FirstPass_Interior_Superseded_r03 collection)."""
    parts = (("Interior_1932_Bar", build_bar_interior), ("Interior_1929", build_1929_interior),
             ("Interior_1942_1948", build_1942_interior), ("Interior_Gatewood_W", build_w_interior),
             ("Interior_Gatewood_Court", build_g3_interior), ("Interior_Gatewood_East", build_east_interior),
             ("Interior_Gatewood_Atrium", build_atrium))
    n = 0
    for name, fn in parts:
        mb = MB()
        fn(mb)
        n += len(mb.build(PFX + name, M, root))
    return n


# ======================================================================== r04 interior: Heavilon Hall clock and rails
# Replaces the r03 clock() (int_gw.py; the later definition wins in the assembled builder). Geometry after the
# research lead's calibrated reading of the I25 close-up (42 in glass rail = 1.067 m scale), I26 / I18 views and the
# T06 pendulum facts (facade_and_detail_schedules.md 4B), re-read by the modeler on I25 (tour_clock_closeup.jpg):
# front / back double arch, condensed mesh Roman numerals, 60 minute ticks, silver 9-3 bar, pear bob, drive weight
# on a pulley at the left back leg. All sizes are photo estimates (dial-scale 1.96 m bezel = 660 px).

ROMAN_W = {"I": 0.18, "V": 0.44, "X": 0.44}          # glyph advance in numeral heights (condensed dial capitals)


def _ring_quads(mb, mat, C, w3, up, n3, r0, r1, d, m=48, nf=None):
    """Flat annulus r0..r1 in the dial plane, offset d along n3, facing nf (default n3)."""
    o = C + n3 * d
    for k in range(m):
        p, q = 2 * math.pi * k / m, 2 * math.pi * (k + 1) / m
        e0 = w3 * math.cos(p) + up * math.sin(p)
        e1 = w3 * math.cos(q) + up * math.sin(q)
        _face(mb, mat, [o + e0 * r0, o + e0 * r1, o + e1 * r1, o + e1 * r0], nf if nf is not None else n3)


def _disc(mb, mat, C, w3, up, n3, r, d, m=32, nf=None):
    o = C + n3 * d
    _face(mb, mat, [o + (w3 * math.cos(2 * math.pi * k / m) + up * math.sin(2 * math.pi * k / m)) * r
                    for k in range(m)], nf if nf is not None else n3)


def _rim(mb, mat, C, w3, up, n3, r, d0, d1, m=48):
    """Cylindrical edge band of radius r between depths d0 and d1 (normal outward)."""
    for k in range(m):
        p, q = 2 * math.pi * k / m, 2 * math.pi * (k + 1) / m
        e0 = w3 * math.cos(p) + up * math.sin(p)
        e1 = w3 * math.cos(q) + up * math.sin(q)
        _face(mb, mat, [C + e0 * r + n3 * d0, C + e1 * r + n3 * d0, C + e1 * r + n3 * d1, C + e0 * r + n3 * d1],
              e0 + e1)


def _pipe_arc(mb, mat, C, w3, up, n3, R, rt, d, m=24, k=8):
    """Round tube (radius rt) on the upper half circle of radius R about C in the dial plane, offset d along n3."""
    rings = []
    for i in range(m + 1):
        p = math.pi * i / m
        e = w3 * math.cos(p) + up * math.sin(p)
        Q = C + n3 * d + e * R
        rings.append((e, [Q + (e * math.cos(2 * math.pi * j / k) + n3 * math.sin(2 * math.pi * j / k)) * rt
                          for j in range(k)]))
    for (e0, r0), (e1, r1) in zip(rings, rings[1:]):
        for j in range(k):
            j1 = (j + 1) % k
            t = 2 * math.pi * (j + 0.5) / k
            _face(mb, mat, [r0[j], r0[j1], r1[j1], r1[j]], (e0 + e1) * (0.5 * math.cos(t)) + n3 * math.sin(t))


def _lathe(mb, mat, c, prof, m=16):
    """Surface of revolution about the vertical through c; prof = [(r, z), ...] top to bottom, z strictly falling."""
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
        for j in range(m):
            p, q = 2 * math.pi * j / m, 2 * math.pi * (j + 1) / m
            pts = [Vector((c[0] + r0 * math.cos(p), c[1] + r0 * math.sin(p), z0)),
                   Vector((c[0] + r0 * math.cos(q), c[1] + r0 * math.sin(q), z0)),
                   Vector((c[0] + r1 * math.cos(q), c[1] + r1 * math.sin(q), z1)),
                   Vector((c[0] + r1 * math.cos(p), c[1] + r1 * math.sin(p), z1))]
            if r0 < 1e-6:
                pts = pts[1:]
            elif r1 < 1e-6:
                pts = pts[:3]
            h = (p + q) / 2
            _face(mb, mat, pts, Vector((math.cos(h), math.sin(h), (r0 - r1) / (z1 - z0))))


def _numeral(mb, mat, C, d, s, n3, body, r0, H, dd):
    """Radial dial numeral: baseline at radius r0, height H, reading along s, foot toward the centre (I25)."""
    strokes, x = [], 0.0
    for ch in body:          # (x_foot, x_head, width, foot serif) in numeral heights
        a = ROMAN_W[ch]
        if ch == "I":
            strokes.append((x + a / 2, x + a / 2, 0.10, True))
        elif ch == "V":
            strokes += [(x + a / 2, x + 0.07, 0.10, False), (x + a / 2, x + a - 0.07, 0.04, False)]
        else:
            strokes += [(x + a - 0.08, x + 0.08, 0.10, True), (x + 0.08, x + a - 0.08, 0.04, True)]
        x += a
    o = C + n3 * dd

    def P(u, v):
        return o + s * ((u - x / 2) * H) + d * (r0 + v * H)
    for (xf, xh, wd, fs) in strokes:
        _face(mb, mat, [P(xf - wd / 2, 0.0), P(xf + wd / 2, 0.0), P(xh + wd / 2, 1.0), P(xh - wd / 2, 1.0)], n3)
        for (xx, v0, v1) in ((xh, 0.96, 1.0),) + (((xf, 0.0, 0.04),) if fs else ()):
            _face(mb, mat, [P(xx - wd / 2 - 0.035, v0), P(xx + wd / 2 + 0.035, v0),
                            P(xx + wd / 2 + 0.035, v1), P(xx - wd / 2 - 0.035, v1)], n3)


def _hand(mb, mat, C, w3, up, n3, phi, L, wd, dd, spade=None):
    """Tapered blade from a short counterweight tail to a point at radius L (optional spade at spade * L)."""
    d = w3 * math.sin(phi) + up * math.cos(phi)
    s = w3 * math.cos(phi) - up * math.sin(phi)
    o = C + n3 * dd
    tl = o - d * (0.16 * L)
    _face(mb, mat, [tl - s * wd * 0.8, o + d * (L - 0.06) - s * wd * 0.35, o + d * L,
                    o + d * (L - 0.06) + s * wd * 0.35, tl + s * wd * 0.8], n3)
    if spade:
        q = o + d * (spade * L)
        _face(mb, mat, [q - d * 0.07, q - s * wd * 2.2, q + d * 0.09, q + s * wd * 2.2], n3)


def clock(mb, c_xy, n_xy, z0=7.9):
    """r04 Heavilon Hall clock (1895) on the floor-2 landing nose, dial facing n_xy (I25 re-read).
    Frame: two identical brown round-tube arches (tube 0.066 m, centreline R 1.045 m, i.e. 2.16 m outer, just
    outside the 1.96 m bezel) standing one behind the other 0.40 m apart, joined by web plates and a tie at the dial
    axis. The translucent white annulus dial (1.88 m, silver bezel 1.96 m, clear 0.88 m centre) hangs in the front
    arch with a silver bar across the 9-3 line, condensed radial Roman numerals with IIII (0.26 m), 60 minute
    ticks and black hands set as in I25 (minute ~0:01, hour ~11:06). The green cast-iron cabriole movement table on
    its oak plinth stands behind the dial (~0.5 m, between the back legs); a leading-off rod rises to the dial
    centre; the drive weight hangs from a pulley on the left back leg; the pendulum (wood rod, dark pear bob)
    hangs in the glass / stainless vitrine under the slab."""
    n = Vector(n_xy[:2]).normalized()
    w = Vector((-n.y, n.x))                       # the viewer's right when facing the dial
    n3, up = Vector((n.x, n.y, 0.0)), Vector((0.0, 0.0, 1.0))
    w3 = Vector((w.x, w.y, 0.0))
    CF = Fr(Vector(c_xy[:2]), w, n)              # a across the dial, b toward the viewer
    bm = -0.5                                     # movement / pendulum axis behind the dial plane (I25 estimate)
    CM = Fr(Vector(c_xy[:2]) + n * bm, w, n)
    # ---- plinth and movement
    CM.box(mb, "oak", -0.75, -0.45, 0.75, 0.45, z0, z0 + 0.08)
    zp = z0 + 0.08
    for a in (-0.52, 0.47):                       # cabriole legs with pad feet
        for b in (-0.27, 0.22):
            CM.box(mb, "iron_green", a - 0.03, b - 0.03, a + 0.08, b + 0.08, zp, zp + 0.04)
            CM.box(mb, "iron_green", a, b, a + 0.05, b + 0.05, zp + 0.04, z0 + 0.67)
    CM.box(mb, "iron_green", -0.58, -0.32, 0.58, 0.32, z0 + 0.67, z0 + 0.72)          # bedplate
    for b in (-0.2, 0.14):                        # arched A-frames carrying the wheel train
        for sg in (-1.0, 1.0):
            p0 = Vector((*CM.p(sg * 0.46, b), z0 + 0.72))
            p1 = Vector((*CM.p(sg * 0.40, b), z0 + 0.72))
            p2 = Vector((*CM.p(sg * 0.07, b), z0 + 1.22))
            p3 = Vector((*CM.p(sg * 0.13, b), z0 + 1.22))
            _face(mb, "iron_green", [p0, p1, p2, p3], n3)
        CM.box(mb, "iron_green", -0.14, b - 0.01, 0.14, b + 0.01, z0 + 1.2, z0 + 1.25)
    for (a, zz, r) in ((-0.12, 0.98, 0.2), (0.17, 0.9, 0.13), (0.05, 1.12, 0.09), (-0.2, 1.16, 0.07)):
        Cw = Vector((*CM.p(a, 0.17), z0 + zz))
        _disc(mb, "brass", Cw, w3, up, n3, r, 0.0, m=24)
        _ring_quads(mb, "brass", Cw, w3, up, n3, r * 0.82, r * 0.9, 0.006, m=24)
        CM.box(mb, "brass", a - 0.012, -0.2, a + 0.012, 0.17, z0 + zz - 0.012, z0 + zz + 0.012)   # arbor
    # ---- frame: front arch in the dial plane, back arch 0.40 m behind (I25: back legs read left of the front ones)
    zc = z0 + 2.25
    R, rt, bb = 1.045, 0.033, -0.40
    za = zc + 0.02                                # slightly stilted springing (I25: crown gap > side gap)
    C, Ca = Vector((*CF.p(0.0, 0.0), zc)), Vector((*CF.p(0.0, 0.0), za))
    for b in (0.0, bb):
        for sg in (-1.0, 1.0):
            cyl(mb, "frame_brown", CF.p(sg * R, b), rt, z0, za, n=10, cap=False)
        _pipe_arc(mb, "frame_brown", Ca, w3, up, n3, R, rt, b)
    for sg in (-1.0, 1.0):
        CF.box(mb, "frame_brown", sg * (R - 0.09), bb - 0.09, sg * (R + 0.09), 0.09, z0, z0 + 0.02)  # base plate
        for (zw0, zw1) in ((0.53, 0.67), (1.28, 1.50)):                               # web plates (I25)
            CF.box(mb, "frame_brown", sg * (R - 0.006), bb, sg * (R + 0.006), 0.0, z0 + zw0, z0 + zw1)
        CF.box(mb, "frame_brown", sg * (R - 0.02), bb, sg * (R + 0.02), 0.0, zc - 0.02, zc + 0.02)   # axis tie
        CF.box(mb, "frame_brown", sg * 0.955, -0.02, sg * (R - rt + 0.005), 0.06, zc - 0.05, zc + 0.05)  # bracket
    CF.box(mb, "steel", -0.05, -0.015, 0.05, 0.06, zc + 0.96, za + R - rt + 0.005)     # crown clip
    # ---- dial (front face 0.08 ahead of the frame plane)
    bd = 0.08
    _ring_quads(mb, "clock_face", C, w3, up, n3, 0.44, 0.94, bd)
    _ring_quads(mb, "clock_face", C, w3, up, n3, 0.44, 0.94, bd - 0.025, nf=-n3)
    _ring_quads(mb, "steel", C, w3, up, n3, 0.94, 0.98, bd + 0.004)                   # silver bezel
    _rim(mb, "steel", C, w3, up, n3, 0.98, bd - 0.03, bd + 0.004)
    _disc(mb, "glass", C, w3, up, n3, 0.44, bd - 0.012)                               # clear centre window
    CF.box(mb, "steel", -0.95, bd + 0.005, 0.95, bd + 0.015, zc - 0.075, zc - 0.045)   # silver 9-3 bar
    for k in range(60):                                                               # minute ticks
        phi = 2 * math.pi * k / 60
        d = w3 * math.sin(phi) + up * math.cos(phi)
        s = w3 * math.cos(phi) - up * math.sin(phi)
        o = C + n3 * (bd + 0.003)
        _face(mb, "metal_dark", [o + d * 0.85 - s * 0.0125, o + d * 0.85 + s * 0.0125,
                                 o + d * 0.915 + s * 0.0125, o + d * 0.915 - s * 0.0125], n3)
    for k, body in enumerate(ROMAN):              # radial numerals, IIII at 4 (meshes, not FONT objects)
        phi = math.radians(30 * k)
        d = w3 * math.sin(phi) + up * math.cos(phi)
        s = w3 * math.cos(phi) - up * math.sin(phi)
        _numeral(mb, "metal_dark", C, d, s, n3, body, 0.53, 0.26, bd + 0.003)
    _hand(mb, "metal_dark", C, w3, up, n3, math.radians(333), 0.74, 0.04, bd + 0.025, spade=0.62)   # hour
    _hand(mb, "metal_dark", C, w3, up, n3, math.radians(5), 0.90, 0.028, bd + 0.035)                # minute
    _disc(mb, "metal_dark", C, w3, up, n3, 0.045, bd + 0.045, m=20)                   # centre boss
    _rim(mb, "metal_dark", C, w3, up, n3, 0.045, bd + 0.02, bd + 0.045, m=20)
    cyl(mb, "steel", CF.p(0.0, -0.1), 0.008, zp, zc, n=8)                            # leading-off rod
    # ---- drive weight on a pulley at the left back leg (I25)
    CF.box(mb, "frame_brown", -(R + 0.02), bb - 0.015, -(R + 0.22), bb + 0.015, zc - 0.03, zc + 0.01)
    _disc(mb, "steel", Vector((*CF.p(-(R + 0.19), bb + 0.02), zc - 0.06)), w3, up, n3, 0.05, 0.0, m=16)
    CF.box(mb, "steel", -(R + 0.243), bb - 0.003, -(R + 0.237), bb + 0.003, z0 + 1.26, zc - 0.06)   # cable
    CF.box(mb, "metal_dark", -(R + 0.34), bb - 0.08, -(R + 0.14), bb + 0.08, z0 + 1.02, z0 + 1.26)  # weight
    CF.box(mb, "brass", -(R + 0.3), bb + 0.08, -(R + 0.18), bb + 0.085, z0 + 1.1, z0 + 1.18)        # label
    # ---- pendulum vitrine under the slab (soffit z0 - 0.6): wood rod stub and dark pear bob near the top
    zs, zv = z0 - 0.6, 6.45
    CM.box(mb, "glass", -0.275, -0.275, 0.275, 0.275, zv, zs, skip=("top",))
    for a in (-0.255, 0.255):
        for b in (-0.255, 0.255):
            cyl(mb, "steel", CM.p(a, b), 0.018, zv - 0.03, zs, n=10, cap=False)
    for zr in (zv + 0.12, zv - 0.03):                                                 # stainless foot frames
        for (a0, b0, a1, b1) in ((-0.265, -0.265, 0.265, -0.245), (-0.265, 0.245, 0.265, 0.265),
                                 (-0.265, -0.245, -0.245, 0.245), (0.245, -0.245, 0.265, 0.245)):
            CM.box(mb, "steel", a0, b0, a1, b1, zr, zr + 0.025)
    CM.box(mb, "oak", -0.014, -0.014, 0.014, 0.014, zs - 0.06, zs)
    _lathe(mb, "metal_dark", CM.p(0.0, 0.0), [(0.0, zs - 0.05), (0.03, zs - 0.055), (0.06, zs - 0.075),
                                              (0.085, zs - 0.11), (0.09, zs - 0.14), (0.085, zs - 0.17),
                                              (0.07, zs - 0.21), (0.05, zs - 0.25), (0.03, zs - 0.285),
                                              (0.014, zs - 0.31), (0.012, zs - 0.32), (0.0, zs - 0.335)])


def glass_rail(mb, P0, P1, z, h=1.07):
    """r04: frameless clear glass guard in a stainless base shoe with a round stainless cap rail (clock landing
    nose, I25)."""
    P0, P1 = Vector(P0[:2]), Vector(P1[:2])
    d = P1 - P0
    L = d.length
    if L < 0.05:
        return
    t = d / L
    n = Vector((-t.y, t.x))
    mb.box("steel", P0 - n * 0.035, t, n, L, 0.07, z, z + 0.1)                      # base shoe
    mb.box("rail_glass", P0 - n * 0.01, t, n, L, 0.02, z + 0.1, z + h - 0.04)
    t3, n3, up = Vector((t.x, t.y, 0.0)), Vector((n.x, n.y, 0.0)), Vector((0.0, 0.0, 1.0))
    A = Vector((P0.x, P0.y, z + h - 0.025))
    B = A + t3 * L
    for j in range(8):                                                                # round cap rail
        e0 = n3 * math.cos(math.pi * j / 4) + up * math.sin(math.pi * j / 4)
        e1 = n3 * math.cos(math.pi * (j + 1) / 4) + up * math.sin(math.pi * (j + 1) / 4)
        _face(mb, "steel", [A + e0 * 0.025, B + e0 * 0.025, B + e1 * 0.025, A + e1 * 0.025], e0 + e1)


def wood_rail(mb, P0, P1, z, h=1.07):
    """r04: side-bridge guard with three warm-wood rails on steel posts (I26)."""
    P0, P1 = Vector(P0[:2]), Vector(P1[:2])
    d = P1 - P0
    L = d.length
    if L < 0.05:
        return
    t = d / L
    n = Vector((-t.y, t.x))
    k = max(1, int(round(L / 1.2)))
    for i in range(k + 1):
        s = min(max(L * i / k - 0.025, 0.0), L - 0.05)
        mb.box("steel", P0 + t * s - n * 0.025, t, n, 0.05, 0.05, z, z + h - 0.02)
    for zr in (0.38, 0.72, h - 0.07):
        mb.box("wood", P0 - n * 0.035, t, n, L, 0.07, z + zr, z + zr + 0.07)


# ======================================================================== r03 main
SUPERSEDED = "ME_FirstPass_Interior_Superseded_r03"
FIRST_PASS_INTERIOR = ("ME_Official_857_Estimated_Floor", "ME_Official_108_Estimated_Floor", "ME_Slide12_Partition")
from mathutils import Matrix
BAKED = []


def world_of(o):
    """World matrix from the stored transform chain. matrix_world is not evaluated for hidden objects, so after a
    reload it reads back as identity; never trust it for the kept (hidden) first-pass objects."""
    if o.parent is None:
        return o.matrix_basis.copy()
    return world_of(o.parent) @ o.matrix_parent_inverse @ o.matrix_basis


def world_points(ob, W):
    if ob.type == "MESH":
        return [W @ v.co for v in ob.data.vertices]
    return [W.translation.copy()]


def keep_first_pass_interior(coll, root):
    """Brief 1.5: never delete the first-pass interior. Its estimated floor plates and slide-12 partitions are
    superseded by the r03 interior, so they move (unchanged in world space) into a hidden child collection of
    Asset_mechanical_engineering instead of being deleted. Their parent becomes AssetRoot (identity) with the world
    matrix preserved: in the base asset some were parented to first-pass shell objects that are deleted below,
    which would otherwise shift them."""
    sub = bpy.data.collections.get(SUPERSEDED)
    if sub is None:
        sub = bpy.data.collections.new(SUPERSEDED)
    if sub.name not in [c.name for c in coll.children]:
        coll.children.link(sub)
    moved = []
    before = {}
    rw_inv = world_of(root).inverted()
    for ob in list(coll.all_objects):
        if ob.name.startswith(FIRST_PASS_INTERIOR):
            W = world_of(ob)
            before[ob.name] = world_points(ob, W)
            if ob.parent is not None and ob.parent != root:
                print(PFX + "REPARENT", ob.name, "from", ob.parent.name)
            L = rw_inv @ W
            ob.parent = root
            ob.matrix_parent_inverse = Matrix.Identity(4)
            if ob.type == "MESH":
                # bake the transform into the mesh data: a hidden object's matrix_world reloads as identity, and
                # with baked data identity is its true placement under AssetRoot (identity at the asset origin)
                if ob.data.users > 1:
                    ob.data = ob.data.copy()
                ob.data.transform(L)
                ob.data.update()
                ob.matrix_basis = Matrix.Identity(4)
                BAKED.append(ob.name)
            else:
                ob.matrix_basis = L
            for c in list(ob.users_collection):
                if c != sub:
                    c.objects.unlink(ob)
            if sub not in ob.users_collection:
                sub.objects.link(ob)
            ob.hide_render = True
            ob.hide_viewport = True
            moved.append(ob.name)
    sub.hide_render = True
    sub.hide_viewport = True
    def walk(lc):
        if lc.collection == sub:
            lc.hide_viewport = True
        for ch in lc.children:
            walk(ch)

    for sc in bpy.data.scenes:
        for vl in sc.view_layers:
            walk(vl.layer_collection)
    return sub, moved, before


def main():
    coll = bpy.data.collections[COLL]
    root = bpy.data.objects[ROOT]
    sub, moved, before = keep_first_pass_interior(coll, root)
    print(PFX + "KEPT_FIRST_PASS_INTERIOR", len(moved), sorted(moved)[:3], "...")
    removed = {}
    for ob in list(coll.all_objects):
        if ob.name == ROOT or sub in ob.users_collection:
            continue
        key = "_".join(ob.name.split("_")[:3])
        removed[key] = removed.get(key, 0) + 1
        bpy.data.objects.remove(ob, do_unlink=True)
    print(PFX + "REMOVED", sum(removed.values()), sorted(removed.items()))
    bpy.context.view_layer.update()
    # Placement check from the stored transform chain (not matrix_world, stale for hidden objects): every kept
    # first-pass vertex must stay where it was. audit/complete_me/partitions.py built the slide-12 partitions at
    # world z 0..3.8, which the chain reproduces (r03 build 1 misread them at z -1.9..1.9 via matrix_world).
    vmax = 0.0
    for n in moved:
        ob = bpy.data.objects[n]
        for a, b in zip(before[n], world_points(ob, world_of(ob))):
            vmax = max(vmax, (a - b).length)
    print(PFX + "FIRST_PASS_MAX_VERTEX_DELTA", round(vmax, 6), "baked", len(BAKED))
    # Safety net (brief 1.5, below grade): nothing in the asset may lie below z=0, hidden or not.
    restored = []
    for n in moved:
        ob = bpy.data.objects[n]
        if ob.type != "MESH" or len(ob.data.vertices) == 0:
            continue
        zmin = min(p.z for p in world_points(ob, world_of(ob)))
        if zmin < -1e-4:
            ob.data.transform(Matrix.Translation((0.0, 0.0, -zmin)))
            ob.data.update()
            restored.append((n, round(-zmin, 4)))
    bpy.context.view_layer.update()
    print(PFX + "FIRST_PASS_Z_RESTORED", len(restored), sorted(set(s for _, s in restored)), restored[:3])
    for ch in list(coll.children):
        if ch != sub and len(ch.all_objects) == 0:
            bpy.data.collections.remove(ch)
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
    for lib in list(bpy.data.libraries):
        print(PFX + "LIBRARY_PRESENT", lib.filepath)
    M = mats()
    VOLUMES.clear()
    VOLUMES.extend([("w1932", VOL["w1932"], 16.2), ("w1929", VOL["w1929"], 13.0), ("w1942", VOL["w1942"], 8.4),
                    ("g1", VOL["g1_mall"], 16.0), ("g2", VOL["g2_west"], 15.8), ("g3", VOL["g3_court"], 20.0)] +
                   [("gw_low", p, 13.3) for p in VOL["gw_low"]] + [("gw_east", p, 19.2) for p in VOL["gw_east"]] +
                   [("side_entry", VOL["side_entry"], 4.6)])
    TEXTS.clear()
    mb = MB()
    build_1932(mb)
    mb.build(PFX + "1932_North_Wing", M, root)
    build_1929(mb)
    mb.build(PFX + "1929_Central_Lab", M, root)
    build_1942(mb)
    mb.build(PFX + "1942_1948_East_Wing", M, root)
    build_gatewood(mb)
    mb.build(PFX + "Gatewood", M, root)
    n_int = build_interior(M, root)   # before the FONT loop: the atrium clock appends its numerals to TEXTS
    # r04: the MECHANICAL / ENGINEERING lines are placed by old_portal() on the impost band (TEXTS)
    texts = list(TEXTS)
    for (nm, body, size, loc, h, mk, *spin) in texts:
        cu = bpy.data.curves.new(PFX + nm, "FONT")
        cu.body = body
        cu.size = size
        cu.align_x = "CENTER"
        cu.extrude = 0.01 if size > 0.1 else 0.004
        ob = bpy.data.objects.new(PFX + nm, cu)
        coll.objects.link(ob)
        ob.parent = root
        ob.location = loc
        ob.rotation_euler = (math.pi / 2, spin[0] if spin else 0.0, h)   # r04: optional in-plane spin (clock)
        ob.data.materials.append(M.get(mk) or M["letter"])
    root["revision"] = "r07"
    root["evidence"] = "Mechanical Engineering r07: r06 exterior and I10 to I13 as-built interior topology"
    n_mesh = sum(1 for o in coll.all_objects if o.type == "MESH")
    print(PFX + "DONE", len(coll.all_objects), "objects", n_mesh, "meshes", n_int, "interior objects,",
          len(sub.objects), "superseded first-pass interior objects kept hidden")


main()
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath, compress=True)

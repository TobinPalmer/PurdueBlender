"""Neil Armstrong Hall of Engineering - interior builder (r09+, Rossen second pass, rank 18).

Imported by build_neil_armstrong_hall_second_pass.py (main()):
    capture_first_pass(root)  remember each first-pass object's r8 world matrix (once) and drop the two hidden strays
    add_materials(M)          procedural interior materials (plaster, carpet, terrazzo, ceiling grid, lamps, ...)
    run(G, M, root, mb)       floors, walls, signature spaces, stairs, ceilings, furniture, first-pass program objects

Evidence and estimates: research/second_pass/buildings/neil_armstrong_hall/interior_layout.md. In short:
  - levels: bar + SE wing L1 0.05 / L2 5.95 / L3 11.95 (agree with the exterior window rows and floor-line transoms);
    west wing L1 double height to its W2 slab (top 8.25) behind the two-storey window units, glass top floors at 11.95;
    the lower level (Purdue News 2007: "four floors, including a lower level") is NOT modelled: the review harness puts
    its ground plane at the asset's lowest point, so anything below grade would float the building in review renders.
  - signature spaces: south atrium (glazed lab wall, curved balconies, red sloped ceiling, white trusses, suspended
    Apollo capsule replica, grey vestibule at the rear doors - purdue2007 / Commons 2025 photos), NW entrance lobby
    with the feature stair and the astronaut exhibit, lecture hall ARMS 1010, high-bay studio.
  - room layout: corridor and room lines are estimates that follow the facade rhythm (labelled in interior_layout.md).
"""
import bpy, bmesh, math
from mathutils import Vector, Matrix

FP_TAG = "sp_r8_world"
STRAYS = ("ARMS_Apollo_Service_Module", "ARMS_Apollo_Engine_Nozzle")   # hidden first-pass strays at the origin
M = {}
ROOT = None
SLABS = []      # (outer, holes, ztop, thickness, label) for the window check
INST = []       # instanced furniture objects
LOG = []


# ---------------------------------------------------------------- first-pass capture
def capture_first_pass(root):
    """Store each first-pass object's r8 world matrix once, so relocation is idempotent on re-runs."""
    for n in STRAYS:   # two hidden duplicates sitting at the asset origin, 9-12 m up (no photo shows them)
        ob = bpy.data.objects.get(n)
        if ob:
            bpy.data.objects.remove(ob, do_unlink=True)
    for ob in bpy.data.objects:
        if not ob.name.startswith(("ARMS_", "Apollo")) or ob.name.startswith("ARMS_SP_"):
            continue
        if FP_TAG not in ob:
            ob[FP_TAG] = [v for row in ob.matrix_world for v in row]


def r8m(ob):
    v = list(ob[FP_TAG])
    return Matrix([v[0:4], v[4:8], v[8:12], v[12:16]])


# ---------------------------------------------------------------- materials
def _mat(name, col, rough=0.6, metal=0.0, emit=0.0, ecol=None):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*(ecol or col), 1)
        b.inputs["Emission Strength"].default_value = emit
    nt.links.new(b.outputs[0], out.inputs[0])
    m.diffuse_color = (*col, 1)
    return m, nt, b


def _brick(nt, b, c1, c2, mcol, w, h, mortar, bump=0.0):
    uv = nt.nodes.new("ShaderNodeTexCoord")
    t = nt.nodes.new("ShaderNodeTexBrick")
    t.offset = 0.5
    t.inputs["Scale"].default_value = 1.0
    t.inputs["Brick Width"].default_value = w
    t.inputs["Row Height"].default_value = h
    t.inputs["Mortar Size"].default_value = mortar
    t.inputs["Color1"].default_value = (*c1, 1)
    t.inputs["Color2"].default_value = (*c2, 1)
    t.inputs["Mortar"].default_value = (*mcol, 1)
    nt.links.new(uv.outputs["UV"], t.inputs["Vector"])
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    if bump:
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump
        nt.links.new(t.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])


def _speckle(nt, b, c1, c2, scale):
    uv = nt.nodes.new("ShaderNodeTexCoord")
    t = nt.nodes.new("ShaderNodeTexNoise")
    t.inputs["Scale"].default_value = scale
    r = nt.nodes.new("ShaderNodeValToRGB")
    r.color_ramp.elements[0].position = 0.42
    r.color_ramp.elements[1].position = 0.62
    r.color_ramp.elements[0].color = (*c1, 1)
    r.color_ramp.elements[1].color = (*c2, 1)
    nt.links.new(uv.outputs["UV"], t.inputs["Vector"])
    nt.links.new(t.outputs["Fac"], r.inputs["Fac"])
    nt.links.new(r.outputs["Color"], b.inputs["Base Color"])


def add_materials(MM):
    """Interior finishes (MDPI Sensors 2020 fig. 5 corridor: painted CMU, polished floor, lay-in ceiling with linear
    fluorescents, oak doors; purdue2007 atrium photos: light terrazzo, white panels, red sloped ceiling)."""
    global M
    M = MM
    P = "ARMS_SP_Int_"
    M["plaster"] = _mat(P + "Plaster_White", (0.80, 0.79, 0.76), 0.9)[0]
    m, nt, b = _mat(P + "Painted_CMU", (0.78, 0.77, 0.73), 0.85)
    _brick(nt, b, (0.79, 0.78, 0.74), (0.77, 0.76, 0.72), (0.70, 0.69, 0.66), 0.406, 0.203, 0.006, bump=0.05)
    M["cmu"] = m
    m, nt, b = _mat(P + "Terrazzo_Light", (0.66, 0.64, 0.60), 0.22)
    _speckle(nt, b, (0.70, 0.68, 0.64), (0.52, 0.50, 0.47), 60.0)
    M["terrazzo"] = m
    m, nt, b = _mat(P + "Polished_Concrete", (0.56, 0.56, 0.54), 0.3)
    _speckle(nt, b, (0.58, 0.58, 0.56), (0.50, 0.50, 0.48), 4.0)
    M["polished"] = m
    m, nt, b = _mat(P + "Carpet_Grey", (0.22, 0.24, 0.27), 1.0)
    _speckle(nt, b, (0.24, 0.26, 0.29), (0.17, 0.19, 0.22), 90.0)
    M["carpet"] = m
    m, nt, b = _mat(P + "Lay_In_Ceiling", (0.84, 0.84, 0.82), 0.9)
    _brick(nt, b, (0.85, 0.85, 0.83), (0.83, 0.83, 0.81), (0.62, 0.62, 0.62), 1.2, 0.6, 0.012)
    M["ceiling"] = m
    M["lamp"] = _mat(P + "Lamp_Panel", (0.95, 0.95, 0.92), 0.5, emit=3.0, ecol=(1.0, 0.95, 0.86))[0]
    M["oak"] = _mat(P + "Oak_Door", (0.45, 0.30, 0.17), 0.5)[0]
    M["whitepanel"] = _mat(P + "White_Panel", (0.82, 0.82, 0.80), 0.4)[0]
    M["whitesteel"] = _mat(P + "White_Steel", (0.86, 0.86, 0.85), 0.35, 0.3)[0]
    m, nt, b = _mat(P + "Window_Blind", (0.76, 0.75, 0.71), 0.8)
    _brick(nt, b, (0.78, 0.77, 0.73), (0.74, 0.73, 0.69), (0.60, 0.59, 0.56), 20.0, 0.03, 0.002)
    M["blind"] = m
    M["labtop"] = _mat(P + "Epoxy_Top", (0.04, 0.04, 0.045), 0.3)[0]
    M["labcab"] = _mat(P + "Lab_Casework", (0.55, 0.58, 0.60), 0.45, 0.2)[0]
    M["desk"] = _mat(P + "Desk_Laminate", (0.62, 0.56, 0.47), 0.5)[0]
    M["chair"] = _mat(P + "Chair_Black", (0.08, 0.085, 0.10), 0.7)[0]
    M["monitor"] = _mat(P + "Monitor", (0.02, 0.02, 0.025), 0.2)[0]
    m, nt, b = _mat(P + "Wall_Tile", (0.84, 0.85, 0.85), 0.3)
    _brick(nt, b, (0.85, 0.86, 0.86), (0.83, 0.84, 0.84), (0.70, 0.70, 0.70), 0.3, 0.3, 0.004)
    M["tile"] = m
    M["stainless"] = _mat(P + "Stainless", (0.62, 0.62, 0.64), 0.25, 0.9)[0]
    m, nt, b = _mat(P + "Exposed_Aggregate_Column", (0.60, 0.58, 0.55), 0.9)
    _speckle(nt, b, (0.64, 0.62, 0.58), (0.45, 0.43, 0.40), 25.0)
    M["column"] = m
    M["locker"] = _mat(P + "Locker_Grey", (0.42, 0.45, 0.48), 0.4, 0.3)[0]
    M["board"] = _mat(P + "Whiteboard", (0.92, 0.92, 0.92), 0.15)[0]
    M["intglass"] = M.get("glass") or _mat(P + "Glass", (0.8, 0.85, 0.85), 0.05)[0]
    M["dock"] = _mat(P + "Dock_Concrete", (0.50, 0.50, 0.48), 0.8)[0]


# ---------------------------------------------------------------- 2D helpers
def V2(p):
    return Vector((p[0], p[1]))


def clip(poly, n, c):
    """Sutherland-Hodgman: keep the part of poly where n.p >= c."""
    n = V2(n)
    P = [V2(p) for p in poly]
    out = []
    for k in range(len(P)):
        a, b = P[k - 1], P[k]
        da, db = n.dot(a) - c, n.dot(b) - c
        if db >= 0:
            if da < 0:
                out.append(a + (b - a) * (da / (da - db)))
            out.append(b)
        elif da >= 0:
            out.append(a + (b - a) * (da / (da - db)))
    res = []
    for p in out:
        if not res or (p - res[-1]).length > 1e-4:
            res.append(p)
    if len(res) > 1 and (res[0] - res[-1]).length < 1e-4:
        res.pop()
    return res if len(res) >= 3 else []


def xyclip(poly, x0=None, x1=None, y0=None, y1=None):
    for n, c in (((1, 0), x0), ((-1, 0), None if x1 is None else -x1), ((0, 1), y0), ((0, -1), None if y1 is None else -y1)):
        if c is not None and poly:
            poly = clip(poly, n, c)
    return poly


def abclip(poly, a0=None, a1=None, b0=None, b1=None):
    """Clip in the west wing frame (a along U_W, b along V_W from W_SB)."""
    U, W, O = G["U_W"], G["V_W"], G["W_SB"]
    for n, c in ((U, a0), (-U, None if a1 is None else -a1), (W, b0), (-W, None if b1 is None else -b1)):
        if c is not None and poly:
            poly = clip(poly, n, c + n.dot(O))
    return poly


def seg_in(A, B, poly):
    """Parts of segment A-B inside poly."""
    A, B = V2(A), V2(B)
    d = B - A
    ts = [0.0, 1.0]
    P = [V2(p) for p in poly]
    for k in range(len(P)):
        p, q = P[k - 1], P[k]
        e = q - p
        den = d.x * e.y - d.y * e.x
        if abs(den) < 1e-12:
            continue
        s = ((p.x - A.x) * e.y - (p.y - A.y) * e.x) / den
        r = ((p.x - A.x) * d.y - (p.y - A.y) * d.x) / den
        if 0.0 < s < 1.0 and 0.0 <= r <= 1.0:
            ts.append(s)
    ts.sort()
    return [(A + d * s0, A + d * s1) for s0, s1 in zip(ts, ts[1:]) if s1 - s0 > 1e-6 and G["inside"](A + d * ((s0 + s1) / 2), P)]


def inpoly(p, outer, holes=()):
    ins = G["inside"]
    return ins(V2(p), [V2(q) for q in outer]) and not any(ins(V2(p), [V2(q) for q in h]) for h in holes)


G = {}


# ---------------------------------------------------------------- 3D helpers (all geometry goes into the shared MB)
def bx(mb, mat, x0, y0, x1, y1, z0, z1, fm=None):
    mb.box(mat, (x0, y0), (1, 0), (0, 1), x1 - x0, y1 - y0, z0, z1, fm=fm)


def wpt(a, b):
    return G["WL"](a, b)


def wbx(mb, mat, a0, b0, a1, b1, z0, z1, fm=None):
    """Box in the west wing frame."""
    mb.box(mat, wpt(a0, b0), G["U_W"], G["V_W"], a1 - a0, b1 - b0, z0, z1, fm=fm)


def iwall(mb, A, B, z0, z1, doors=(), t=0.15, mat="plaster", poly=None, leaf="oak", fm=None):
    """Interior wall centred on A-B, clipped to poly; doors = (u from A, width[, height]); oak leaves closed."""
    A0, B0 = V2(A), V2(B)
    d = B0 - A0
    L = d.length
    if L < 0.05:
        return
    tt = d / L
    nr = Vector((-tt.y, tt.x))
    for (P0, P1) in (seg_in(A0, B0, poly) if poly else [(A0, B0)]):
        s0, s1 = (P0 - A0).dot(tt), (P1 - A0).dot(tt)
        holes = []
        for dr in doors:
            c, w = dr[0], dr[1]
            h = dr[2] if len(dr) > 2 else 2.2
            if s0 + w / 2 < c < s1 - w / 2:
                holes.append((c - w / 2 - s0, c + w / 2 - s0, z0, z0 + h))
        for (u0, u1, za, zb) in G["rect_fill"](0, s1 - s0, z0, z1, holes):
            mb.box(mat, P0 + tt * u0 - nr * (t / 2), tt, nr, u1 - u0, t, za, zb, fm=fm)
        for (u0, u1, za, zb) in holes:
            if leaf:
                mb.box(leaf, P0 + tt * (u0 + 0.04) - nr * 0.022, tt, nr, u1 - u0 - 0.08, 0.044, za, zb - 0.04)
                mb.box("intglass", P0 + tt * (u0 + 0.18) - nr * 0.025, tt, nr, 0.12, 0.05, za + 1.0, zb - 0.3)
            mb.box("stainless", P0 + tt * u0 - nr * (t / 2 + 0.01), tt, nr, u1 - u0, t + 0.02, zb - 0.04, zb)


def glasswall(mb, A, B, z0, z1, pitch=1.5, t=0.06, sill=0.0, mullion="frame", poly=None):
    """Glazed partition (lab wall, meeting rooms): glass sheet with mullions and a head/base rail."""
    A0, B0 = V2(A), V2(B)
    for (P0, P1) in (seg_in(A0, B0, poly) if poly else [(A0, B0)]):
        d = P1 - P0
        L = d.length
        tt = d / L
        nr = Vector((-tt.y, tt.x))
        if sill > 0:
            mb.box("whitepanel", P0 - nr * 0.06, tt, nr, L, 0.12, z0, z0 + sill)
        g0, g1 = P0, P1
        mb.quad("intglass", [Vector((g0.x, g0.y, z0 + sill)), Vector((g1.x, g1.y, z0 + sill)), Vector((g1.x, g1.y, z1)),
                             Vector((g0.x, g0.y, z1))])
        n = max(1, int(round(L / pitch)))
        for k in range(n + 1):
            mb.box(mullion, P0 + tt * (min(L - 0.05, max(0.0, L * k / n - 0.025))) - nr * t / 2, tt, nr, 0.05, t, z0, z1)
        for (za, zb) in ((z0, z0 + 0.05), (z1 - 0.05, z1)):
            mb.box(mullion, P0 - nr * t / 2, tt, nr, L, t, za, zb)


def slab(mb, outer, holes, ztop, top="terrazzo", th=0.3, under="plaster", edge="whitepanel", label=""):
    """Floor plate: top, underside and edges (outer edges and hole edges)."""
    if not outer or len(outer) < 3:
        return
    O = [V2(p) for p in G["ccw"]([tuple(p) for p in outer])]
    H = [[V2(p) for p in h] for h in holes]
    G["poly_holes"](mb, top, [tuple(p) for p in O], [[tuple(p) for p in h] for h in H], ztop, under=under, thick=th, edge=edge)
    for k in range(len(O)):
        a, b = O[k - 1], O[k]
        mb.quad(edge, [Vector((a.x, a.y, ztop - th)), Vector((b.x, b.y, ztop - th)), Vector((b.x, b.y, ztop)),
                       Vector((a.x, a.y, ztop))])
    SLABS.append((O, H, ztop, th, label))


def ceiling(mb, outer, holes, z, ax=(1.0, 0.0), pitch=(3.0, 2.4), lamps=True, mat="ceiling", label="", top=None):
    """Lay-in ceiling (faces down) with 1.2 x 0.6 m emissive panels on a grid inside the outline. mat=None: lamps only
    (on a slab soffit at z). top: underside of the slab above, for bulkheads round the holes (stair openings)."""
    if not outer or len(outer) < 3:
        return
    O = [V2(p) for p in G["ccw"]([tuple(p) for p in outer])]
    H = [[V2(p) for p in h] for h in holes]
    if mat:
        tmp = G["MB"]()
        G["poly_holes"](tmp, mat, [tuple(p) for p in O], [[tuple(p) for p in h] for h in H], z)
        for q in tmp.parts.get(mat, []):
            mb.quad(mat, q[::-1])
        SLABS.append((O, H, z + 0.02, 0.0, label + "_ceiling"))
        if top is not None and top - z > 0.05:
            for h in H:
                for k in range(len(h)):
                    a, b = h[k - 1], h[k]
                    mb.quad("whitepanel", [Vector((a.x, a.y, z)), Vector((b.x, b.y, z)), Vector((b.x, b.y, top)),
                                           Vector((a.x, a.y, top))])
    if not lamps:
        return
    ux = V2(ax).normalized()
    uy = Vector((-ux.y, ux.x))
    pr = [p.dot(ux) for p in O]
    qr = [p.dot(uy) for p in O]
    i0, i1 = int(min(pr) / pitch[0]) - 1, int(max(pr) / pitch[0]) + 1
    j0, j1 = int(min(qr) / pitch[1]) - 1, int(max(qr) / pitch[1]) + 1
    for i in range(i0, i1 + 1):
        for j in range(j0, j1 + 1):
            c = ux * (i * pitch[0] + pitch[0] / 2) + uy * (j * pitch[1] + pitch[1] / 2)
            corners = [c + ux * sx * 0.75 + uy * sy * 0.45 for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            if all(inpoly(p, O, H) for p in corners):
                q = [c + ux * sx * 0.6 + uy * sy * 0.3 for sx, sy in ((-1, -1), (-1, 1), (1, 1), (1, -1))]
                mb.quad("lamp", [Vector((p.x, p.y, z - 0.012)) for p in q])


def sloped_quad(mb, mat, p0, p1, z0, z1, h):
    """Vertical parallelogram along a stair flight (glass balustrade / stringer), h tall above the nosing line."""
    mb.quad(mat, [Vector((p0.x, p0.y, z0)), Vector((p1.x, p1.y, z1)), Vector((p1.x, p1.y, z1 + h)), Vector((p0.x, p0.y, z0 + h))])


def stair(mb, o, ax, ay, z0, z1, w=1.5, gap=0.2, tread=0.28, land=1.8, mat="terrazzo", core="cmu", rail="steel",
          arrive=False, half=True, core_top=None):
    """Two-flight switchback stair for one storey: flight 1 along +ax in lane 0 (ay 0..w), half landing at the far
    end, flight 2 back along -ax in lane 1 (ay w+gap..2w+gap); a solid core wall fills the gap (enclosed egress stair)
    unless core is None, in which case glass balustrades run along both flights (feature stair)."""
    o, ax, ay = V2(o), V2(ax).normalized(), V2(ay).normalized()
    rise = z1 - z0
    m = max(2, int(math.ceil(rise / 0.18 / 2.0)))
    r = rise / (2 * m)
    Lf = (m - 1) * tread
    for f in range(2):
        zs = z0 + f * m * r
        for i in range(m - 1):
            zt = zs + (i + 1) * r
            if f == 0:
                p = o + ax * (i * tread)
                mb.box(mat, p, ax, ay, tread, w, max(z0 - 0.02, zt - r - 0.14), zt)
            else:
                p = o + ax * (Lf - (i + 1) * tread) + ay * (w + gap)
                mb.box(mat, p, ax, ay, tread, w, max(z0 - 0.02, zt - r - 0.14), zt)
    zl = z0 + m * r
    if half:
        mb.box(mat, o + ax * Lf, ax, ay, land, 2 * w + gap, zl - 0.25, zl)   # half landing
    if arrive:
        mb.box(mat, o - ax * land, ax, ay, land, 2 * w + gap, z1 - 0.25, z1)   # floor landing at the top
    if core:
        mb.box(core, o + ay * w, ax, ay, Lf, gap, z0, z1 + 0.9 if core_top is None else core_top)
    else:
        for f, (yo, za, zb) in enumerate(((w + gap / 2, z0, zl), (w + gap / 2, zl, z1))):
            p0, p1 = (o, o + ax * Lf) if f == 0 else (o + ax * Lf, o)
            sloped_quad(mb, "intglass", p0 + ay * yo, p1 + ay * yo, za, zb, 1.0)
            sloped_quad(mb, rail, p0 + ay * (yo - 0.03), p1 + ay * (yo - 0.03), za + 0.98, zb + 0.98, 0.05)
        for yo in (0.0, 2 * w + gap):
            for f, (za, zb) in enumerate(((z0, zl), (zl, z1))):
                p0, p1 = (o, o + ax * Lf) if f == 0 else (o + ax * Lf, o)
                if (f == 0 and yo == 0.0) or (f == 1 and yo > 0):
                    sloped_quad(mb, "intglass", p0 + ay * yo, p1 + ay * yo, za, zb, 1.0)
        e = [o + ax * Lf, o + ax * (Lf + land), o + ax * (Lf + land) + ay * (2 * w + gap), o + ax * Lf + ay * (2 * w + gap)]
        for a, b in zip(e, e[1:]):   # guards round the open half landing
            sloped_quad(mb, "intglass", a, b, zl, zl, 1.0)
    return Lf


def rail(mb, pts, z, h=1.07, mat="intglass", cap="stainless"):
    """Glass guard rail with a steel cap along a polyline at floor height z."""
    P = [V2(p) for p in pts]
    for a, b in zip(P, P[1:]):
        if (b - a).length < 0.01:
            continue
        mb.quad(mat, [Vector((a.x, a.y, z)), Vector((b.x, b.y, z)), Vector((b.x, b.y, z + h)), Vector((a.x, a.y, z + h))])
        t = (b - a).normalized()
        nr = Vector((-t.y, t.x))
        mb.box(cap, a - nr * 0.03, t, nr, (b - a).length, 0.06, z + h, z + h + 0.05)


# ---------------------------------------------------------------- furniture templates (shared meshes)
def template(name, parts):
    """parts: (mat, x0, y0, z0, x1, y1, z1) boxes in local metres -> one multi-material mesh."""
    me = bpy.data.meshes.new("ARMS_SP_Int_T_" + name)
    bm = bmesh.new()
    order = []
    for (mat, x0, y0, z0, x1, y1, z1) in parts:
        if mat not in order:
            order.append(mat)
        mi = order.index(mat)
        v = [bm.verts.new((x, y, z)) for z in (z0, z1) for (x, y) in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            bm.faces.new([v[i] for i in f]).material_index = mi
    bm.to_mesh(me)
    bm.free()
    for mat in order:
        me.materials.append(M[mat])
    return me


def inst(me, tag, p, rot=0.0, z=0.05):
    ob = bpy.data.objects.new("ARMS_SP_Int_F_%s_%03d" % (tag, len(INST)), me)
    ob.location = (p[0], p[1], z)
    ob.rotation_euler = (0.0, 0.0, rot)
    bpy.data.collections[G["COLL"]].objects.link(ob)
    ob.parent = ROOT
    INST.append(ob)
    return ob


def make_templates():
    T = {}
    T["desk"] = template("Desk", [("desk", -0.8, -0.4, 0.72, 0.8, 0.4, 0.75), ("labcab", -0.78, -0.38, 0.0, -0.72, 0.38, 0.72),
                                   ("labcab", 0.72, -0.38, 0.0, 0.78, 0.38, 0.72), ("labcab", -0.75, 0.3, 0.3, 0.75, 0.34, 0.72),
                                   ("monitor", -0.3, 0.12, 0.76, 0.3, 0.16, 1.12)])
    T["chair"] = template("Chair", [("chair", -0.25, -0.25, 0.42, 0.25, 0.25, 0.48), ("chair", -0.25, -0.3, 0.48, 0.25, -0.24, 0.95),
                                     ("stainless", -0.03, -0.03, 0.0, 0.03, 0.03, 0.42), ("stainless", -0.28, -0.03, 0.0, 0.28, 0.03, 0.04)])
    T["bench"] = template("LabBench", [("labtop", -1.8, -0.75, 0.88, 1.8, 0.75, 0.92), ("labcab", -1.75, -0.7, 0.0, 1.75, 0.7, 0.88),
                                        ("labcab", -1.8, -0.1, 0.92, 1.8, 0.1, 1.8), ("labtop", -1.8, -0.35, 1.45, 1.8, 0.35, 1.48)])
    T["longbench"] = template("StudioBench", [("desk", -2.4, -0.6, 0.86, 2.4, 0.6, 0.9), ("steel", -2.35, -0.55, 0.0, -2.25, 0.55, 0.86),
                                               ("steel", 2.25, -0.55, 0.0, 2.35, 0.55, 0.86), ("labcab", -2.3, -0.5, 0.15, 2.3, 0.5, 0.2)])
    T["table"] = template("Table", [("desk", -0.9, -0.45, 0.72, 0.9, 0.45, 0.75), ("steel", -0.85, -0.4, 0.0, -0.8, 0.4, 0.72),
                                     ("steel", 0.8, -0.4, 0.0, 0.85, 0.4, 0.72)])
    T["conf"] = template("ConferenceTable", [("oak", -2.4, -0.7, 0.72, 2.4, 0.7, 0.76), ("labcab", -1.8, -0.3, 0.0, 1.8, 0.3, 0.72)])
    T["locker"] = template("Lockers", [("locker", -1.5, -0.25, 0.0, 1.5, 0.25, 1.9)])
    T["shelf"] = template("Shelving", [("labcab", -1.0, -0.3, 0.0, 1.0, 0.3, 2.1)])
    T["stall"] = template("ToiletStall", [("whitepanel", -0.45, -0.75, 0.15, -0.43, 0.75, 1.95), ("whitepanel", 0.43, -0.75, 0.15, 0.45, 0.75, 1.95),
                                           ("whitepanel", -0.43, -0.77, 0.15, 0.43, -0.75, 1.95), ("stainless", -0.2, 0.35, 0.0, 0.2, 0.75, 0.42)])
    T["sink"] = template("Vanity", [("labtop", -1.8, -0.3, 0.82, 1.8, 0.3, 0.86), ("board", -1.8, 0.28, 1.0, 1.8, 0.3, 2.0)])
    T["sofa"] = template("Sofa", [("chair", -1.0, -0.4, 0.0, 1.0, 0.4, 0.42), ("chair", -1.0, 0.25, 0.42, 1.0, 0.4, 0.8)])
    return T



# ================================================================ r09 layout (estimates are labelled in interior_layout.md)
L1, L2, L3, W2 = 0.05, 5.95, 11.95, 8.25
TH = 0.25                     # upper slabs: undersides 5.70 / 8.00 / 11.70 sit behind the floor-line transoms
CEIL = {L1: 4.2, L2: 10.0, L3: 15.9}
ROOF_IN = 16.65               # underside of the bar roof deck (membrane at 16.7)
ATR_X, ATR_N = (-45.85, -22.0), -0.5          # atrium: curtain-wall ends .. glazed lab wall (purdue2007 photos)
BALC = ((-48.0, -0.5), (-36.0, -6.5), (-45.85, -12.25))   # curved L2 balcony edge: Bezier p0, control, p1
LOB_X, LOB_Y = -58.0, (3.0, 13.6)             # NW lobby void in the bar (x < LOB_X, LOB_Y[0] < y < LOB_Y[1])
GAL_X = (-68.6, -58.6)                        # first-pass balcony slabs re-fitted as the gallery along the north glass
COR_W, COR_E = (9.0, 11.8), (1.3, 4.1)        # corridors west / east of the core (Sensors 2020 fig. 4b / 7 plan)
HB_X = (8.0, 30.0)                            # high-bay studio behind the loading dock (L1 + L2 double height)
ELOB_X = 64.0                                 # east entrance lobby beyond this x
CST = (-5.9, -1.0)                            # core stair origin (flights along +y)
EST = (52.0, 6.0)                             # east stair origin (flights along +x)
WH1_A, WH1_B = (5.6, 26.4), (2.1, 18.9)       # ARMS 1010 in the wing frame (a, b)
WH2_A, WH2_B = (5.0, 20.5), (23.5, 39.0)      # second tiered hall (estimate)
WCOR_B = (19.5, 22.5)                         # corridor A across the wing
WST_B, WST_A = (22.5, 32.5), 3.3              # wing stair hall: double height behind the SW entrance window
WLOB_A, WLOB_B = 21.8, 32.5                   # lobby part inside the wing (a > WLOB_A, b > WLOB_B)
KIT = {   # kind: (pitch u, pitch v, half size u, half size v, [(template, du, dv, rot)])
    "office": (2.8, 3.0, 0.85, 1.15, [("desk", 0.0, 0.0, 0.0), ("chair", 0.0, -0.75, 0.0)]),
    "class": (2.4, 2.3, 0.95, 1.0, [("table", 0.0, 0.0, 0.0), ("chair", -0.45, -0.7, 0.0), ("chair", 0.45, -0.7, 0.0)]),
    "lab": (4.8, 4.0, 1.85, 1.35, [("bench", 0.0, 0.0, 0.0), ("chair", -1.0, -1.1, 0.0), ("chair", 1.0, 1.1, math.pi)]),
    "studio": (6.0, 3.6, 2.45, 1.25, [("longbench", 0.0, 0.0, 0.0), ("chair", -1.2, -0.95, 0.0), ("chair", 1.2, 0.95, math.pi)]),
}


def XL(c):
    return (Vector((c, -300.0)), Vector((c, 300.0)))


def YL(c):
    return (Vector((-300.0, c)), Vector((300.0, c)))


def AL(a):
    return (V2(wpt(a, -150.0)), V2(wpt(a, 150.0)))


def BL(b):
    return (V2(wpt(-150.0, b)), V2(wpt(150.0, b)))


def _dseg(p, A, B):
    ab = B - A
    t = max(0.0, min(1.0, (p - A).dot(ab) / ab.length_squared))
    return (p - (A + ab * t)).length


def offs(poly, ds):
    """Offset edge k (P[k] -> P[k+1], counter-clockwise) inward by ds[k]; neighbours re-intersected."""
    P = [V2(p) for p in poly]
    n = len(P)
    L = []
    for k in range(n):
        t = (P[(k + 1) % n] - P[k]).normalized()
        L.append((P[k] + Vector((-t.y, t.x)) * ds[k], t))
    out = []
    for k in range(n):
        (p, d), (q, e) = L[k - 1], L[k]
        out.append(q if abs(d.x * e.y - d.y * e.x) < 1e-6 else V2(G["isect"](p, d, q, e)))
    return out


def piece(poly, cuts=(), ext=TH):
    """Floor piece: exterior edges pulled in by ext (behind the glass, inside the brick); edges on cut lines kept."""
    if not poly:
        return []
    P = [V2(p) for p in G["ccw"]([tuple(p) for p in poly])]
    n = len(P)
    ds = [0.0 if any(_dseg(P[k], A, B) < 2e-3 and _dseg(P[(k + 1) % n], A, B) < 2e-3 for A, B in cuts) else ext
          for k in range(n)]
    return offs(P, ds)


def rect(x0, y0, x1, y1):
    return [Vector((x0, y0)), Vector((x1, y0)), Vector((x1, y1)), Vector((x0, y1))]


def wrect(a0, b0, a1, b1):
    return [V2(wpt(a0, b0)), V2(wpt(a1, b0)), V2(wpt(a1, b1)), V2(wpt(a0, b1))]


def cen(poly):
    return sum((V2(p) for p in poly), Vector((0.0, 0.0))) / len(poly)


def bar_line_x(y):
    """x of the bar's straight west end line (BAR_NW - ENTRY_CORNER - (-55, -4)) at height y in plan."""
    E, B6 = V2(G["BAR"][5]), V2(G["BAR"][6])
    return B6.x + (E.x - B6.x) * (y - B6.y) / (E.y - B6.y)


def balcony_poly():
    B = G["BAR"]
    cur = G["bezier"](BALC[2], BALC[1], BALC[0], 14)
    return [V2(B[6]), V2(B[0])] + [V2(p) for p in cur] + [Vector((bar_line_x(ATR_N), ATR_N))]


def wing_block():
    B = G["BAR"]
    return [V2(G["W_WB"]), V2(G["W_SB"]), V2(G["W_E"]), V2(B[0]), V2(B[6]), V2(B[5])]


def sw_cuts():
    B = G["BAR"]
    return [(V2(B[5]), V2(B[6])), (V2(B[6]), V2(B[0]))]


def bar_pieces(z):
    """Bar floor plate at L2 / L3 as non-overlapping pieces: the atrium, the NW lobby and (L2) the high bay stay open."""
    B, sw = G["BAR"], sw_cuts()
    ps = []
    if z == L2:
        ps += [piece(xyclip(B, x0=ATR_X[1], x1=HB_X[0]), [XL(ATR_X[1]), XL(HB_X[0])]),
               piece(xyclip(B, x0=HB_X[0], x1=HB_X[1], y0=COR_E[0]), [XL(HB_X[0]), XL(HB_X[1]), YL(COR_E[0])]),
               piece(xyclip(B, x0=HB_X[1], x1=40.5), [XL(HB_X[1]), XL(40.5)])]
    else:
        ps.append(piece(xyclip(B, x0=ATR_X[1], x1=40.5), [XL(ATR_X[1]), XL(40.5)]))
    ps.append(piece(xyclip(B, x0=40.5), [XL(40.5), (Vector((40.5, -12.5)), V2(B[1]))]))
    ps.append(piece(xyclip(B, x0=-48.0, x1=ATR_X[1], y0=ATR_N), [XL(-48.0), XL(ATR_X[1]), YL(ATR_N)]))
    if z == L2:
        ps.append(balcony_poly())
    ps.append(piece(xyclip(B, x0=GAL_X[1], x1=-48.0, y0=LOB_Y[1]), [XL(GAL_X[1]), XL(-48.0), YL(LOB_Y[1])] + sw))
    ps.append(piece(xyclip(B, x0=LOB_X, x1=-48.0, y0=ATR_N, y1=LOB_Y[1]),
                    [XL(LOB_X), XL(-48.0), YL(ATR_N), YL(LOB_Y[1])] + sw))
    ps.append(piece(xyclip(B, x1=LOB_X, y0=ATR_N, y1=LOB_Y[0]), [XL(LOB_X), YL(ATR_N), YL(LOB_Y[0])] + sw))
    return [p for p in ps if p]


def wing_w2_pieces():
    WB, sw = wing_block(), sw_cuts()
    return [p for p in (
        piece(abclip(WB, b1=WST_B[0]), [BL(WST_B[0])] + sw),
        piece(abclip(WB, a0=WST_A, b0=WST_B[0], b1=WLOB_B), [AL(WST_A), BL(WST_B[0]), BL(WLOB_B)] + sw),
        piece(abclip(WB, a1=WLOB_A, b0=WLOB_B), [AL(WLOB_A), BL(WLOB_B)] + sw)) if p]


def se_piece():
    return piece(xyclip(G["SE_WING"], y1=-12.5), [YL(-12.5)])


def stair_holes():
    return [rect(CST[0] - 0.05, CST[1], CST[0] + 3.25, CST[1] + 6.33), rect(EST[0], EST[1] - 0.05, EST[0] + 6.33, EST[1] + 3.25)]


def floors(mb):
    """All floor plates; holes go to the piece that holds them. Upper slab edges read as exposed concrete."""
    B = G["BAR"]
    slab(mb, [V2(p) for p in B], [], L1, top="terrazzo", th=0.05, label="bar_L1")
    slab(mb, wing_block(), [], L1, top="terrazzo", th=0.05, label="wing_L1")
    slab(mb, xyclip(G["SE_WING"], y1=-12.5), [], L1, top="terrazzo", th=0.05, label="se_L1")
    for z in (L2, L3):
        for k, p in enumerate(bar_pieces(z)):
            hs = [h for h in stair_holes() if inpoly(cen(h), p)]
            slab(mb, p, hs, z, top="polished", th=TH, edge="column", label="bar_%s_%d" % (("L2", "L3")[z > 6], k))
    sp = se_piece()
    slab(mb, sp, [[V2(q) for q in G["SE_STAIR_HOLE"]]], L2, top="polished", th=TH, edge="column", label="se_L2")
    for k, p in enumerate(wing_w2_pieces()):
        slab(mb, p, [], W2, top="carpet", th=TH, edge="column", label="wing_W2_%d" % k)


def rug(mb, poly, z, mat="carpet", holes=()):
    if poly:
        G["poly_holes"](mb, mat, [tuple(V2(p)) for p in G["ccw"]([tuple(V2(p)) for p in poly])],
                        [[tuple(V2(q)) for q in h] for h in holes], z + 0.012)


def furnish(T, kind, poly, z, ax=(1.0, 0.0), holes=(), margin=0.6):
    """Grid of furniture sets inside poly (each set's footprint plus margin must lie inside)."""
    if not poly:
        return 0
    pu, pv, hu, hv, items = KIT[kind]
    u = V2(ax).normalized()
    v = Vector((-u.y, u.x))
    P = [V2(p) for p in poly]
    us, vs = [p.dot(u) for p in P], [p.dot(v) for p in P]
    phi = math.atan2(u.y, u.x)
    n = 0
    uu = min(us) + margin + hu
    while uu <= max(us) - margin - hu + 1e-6:
        vv = min(vs) + margin + hv
        while vv <= max(vs) - margin - hv + 1e-6:
            c = u * uu + v * vv
            if all(inpoly(c + u * su * (hu + margin) + v * sv * (hv + margin), P, holes) for su in (-1, 1) for sv in (-1, 1)):
                for (tn, du, dv, r) in items:
                    inst(G["T"][tn], kind, c + u * du + v * dv, phi + r, z)
                n += 1
            vv += pv
        uu += pu
    return n


def straight_stair(mb, p0, d, w, z0, z1, n1, tread=0.28, land=2.0, mat="terrazzo"):
    """Feature stair: two straight flights of n1 risers with a mid landing, glass balustrades with steel caps and
    white stringers; it runs from p0 along d, w wide to the left of d, and ends at the upper slab edge."""
    p0, d = V2(p0), V2(d).normalized()
    nl = Vector((-d.y, d.x))
    r = (z1 - z0) / (2 * n1)
    Lf = (n1 - 1) * tread
    for f in range(2):
        s0, zb = f * (Lf + land), z0 + f * n1 * r
        for i in range(n1 - 1):
            zt = zb + (i + 1) * r
            mb.box(mat, p0 + d * (s0 + i * tread), d, nl, tread, w, max(z0, zt - r - 0.14), zt)
        za, ze = zb, zb + (n1 - 1) * r
        for side in (0.0, w):
            a, b = p0 + d * s0 + nl * side, p0 + d * (s0 + Lf) + nl * side
            sloped_quad(mb, "intglass", a, b, za + r, ze + r, 1.0)
            sloped_quad(mb, "stainless", a, b, za + r + 1.0, ze + r + 1.0, 0.05)
            sloped_quad(mb, "whitepanel", a - nl * (0.02 if side == 0 else -0.02), b - nl * (0.02 if side == 0 else -0.02),
                        za - 0.3, ze - 0.3, 0.42)
    zl = z0 + n1 * r
    mb.box(mat, p0 + d * Lf, d, nl, land, w, zl - 0.3, zl)
    for side in (0.0, w):
        sloped_quad(mb, "intglass", p0 + d * Lf + nl * side, p0 + d * (Lf + land) + nl * side, zl, zl, 1.0)
    return 2 * Lf + land

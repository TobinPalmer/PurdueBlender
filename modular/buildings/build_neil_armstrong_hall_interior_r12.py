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
from mathutils.bvhtree import BVHTree

FP_TAG = "sp_r8_world"
STRAYS = ("ARMS_Apollo_Service_Module", "ARMS_Apollo_Engine_Nozzle")   # first-pass pieces hidden under the capsule in r8
R8_BASE = "r08_e899a2878020.blend"   # cached copy of the r8 asset (SHA-256 e899a287...), outside the working copy
M = {}
ROOT = None
SLABS = []      # (outer, holes, ztop, thickness, label) for the window check
INST = []       # instanced furniture objects
LOG = []
RELEASE = "r12 a 2026-12-11"  # the frozen per-revision copy gets its tag here (cache scratch mk_release.py)


# ---------------------------------------------------------------- first-pass capture
def restore_strays(root):
    """Early r09 builds dropped the two hidden first-pass pieces under the capsule (service module, engine nozzle).
    The brief keeps every first-pass object, so they are appended back from the cached r8 asset with their r8 pose,
    material and hidden state (the 2025 photo shows the command module alone). No-op once they are present."""
    import os
    miss = [n for n in STRAYS if n not in bpy.data.objects]
    if not miss:
        return
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.normpath(os.path.join(here, "..", "..", "..", "cache", "neil_armstrong_hall", "assets", R8_BASE))
    if not os.path.exists(src):
        print("ARMS_INT_WARN r8 base not found, strays not restored:", src)
        return
    with bpy.data.libraries.load(src, link=False) as (a, b):
        b.objects = [n for n in a.objects if n in miss]
    coll = root.users_collection[0]
    for ob in [o for o in b.objects if o]:
        par = ob.parent
        w = (par.matrix_basis if par else Matrix()) @ ob.matrix_parent_inverse @ ob.matrix_basis
        coll.objects.link(ob)
        ob.parent = root
        ob.matrix_parent_inverse = root.matrix_world.inverted()
        ob.matrix_basis = w
        if par and par.name != root.name and not par.users_collection:
            bpy.data.objects.remove(par, do_unlink=True)   # appended copy of the r8 root
        for i, m in enumerate(ob.data.materials):
            base = m.name[:-4] if m and m.name[-4:-3] == "." and m.name[-3:].isdigit() else None
            if base and base in bpy.data.materials:
                ob.data.materials[i] = bpy.data.materials[base]
        ob[FP_TAG] = [v for row in w for v in row]
        print("ARMS_INT restored first-pass %s at %s hide_render=%s hide_viewport=%s" % (
            ob.name, tuple(round(c, 2) for c in w.translation), ob.hide_render, ob.hide_viewport))
        ob.hide_render = ob.hide_viewport = True
    for lib in list(bpy.data.libraries):
        if os.path.basename(lib.filepath) == R8_BASE:
            bpy.data.libraries.remove(lib)


def capture_first_pass(root):
    """Store each first-pass object's r8 world matrix once, so relocation is idempotent on re-runs."""
    restore_strays(root)
    for ob in bpy.data.objects:
        if not ob.name.startswith(("ARMS_", "Apollo")) or ob.name.startswith("ARMS_SP_"):
            continue
        if FP_TAG not in ob:
            ob[FP_TAG] = [v for row in ob.matrix_world for v in row]


def r8m(ob):
    v = list(ob[FP_TAG])
    return Matrix([v[0:4], v[4:8], v[8:12], v[12:16]])


def bake_pose(ob):
    """Viewport-disabled objects are left out of the depsgraph, so after a fresh open their matrix_world reads as
    identity: the r09 harness bounds saw the hidden service module at the origin, 1.4 m below grade, and sp_render put
    its ground plane at -1.42 (scratch inspect_strays, r09). Bake the pose into the mesh (undoing an earlier bake)."""
    if ob.type != "MESH":
        return
    w = ob.matrix_world.copy()
    if "sp_baked" in ob:
        v = list(ob["sp_baked"])
        ob.data.transform(Matrix([v[0:4], v[4:8], v[8:12], v[12:16]]).inverted())
    elif ob.data.users > 1:
        ob.data = ob.data.copy()
    ob.data.transform(w)
    ob["sp_baked"] = [x for row in w for x in row]
    ob.matrix_world = Matrix()
    LOG.append("baked hidden %s pose into its mesh at (%.2f, %.2f, %.2f)" % ((ob.name,) + tuple(w.translation)))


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


def _brick(nt, b, c1, c2, mcol, w, h, mortar, bump=0.0, offset=0.5):
    uv = nt.nodes.new("ShaderNodeTexCoord")
    t = nt.nodes.new("ShaderNodeTexBrick")
    t.offset = offset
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
    # r11: dimmer panels for the glass top floors (review_r09: W3 light grids glare through the ribbon glazing)
    M["lamp_dim"] = _mat(P + "Lamp_Panel_Dim", (0.90, 0.90, 0.88), 0.5, emit=0.22, ecol=(1.0, 0.95, 0.86))[0]
    M["ochre"] = _mat(P + "Corridor_Ochre", (0.54, 0.36, 0.11), 0.70)[0]
    M["corridor_sill"] = _mat(P + "Corridor_Sill_Brush_Champagne", (0.48, 0.43, 0.34), 0.55, 0.20)[0]
    M["exit_red"] = _mat(P + "Interior_Equipment_Red", (0.37, 0.027, 0.016), 0.55)[0]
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
    # r09: atrium floor = polished mid-grey stone with strong reflections; capsule replica in matte grey (Commons 2025)
    m, nt, b = _mat(P + "Polished_Stone_Grey", (0.30, 0.30, 0.29), 0.1)
    _speckle(nt, b, (0.33, 0.33, 0.32), (0.21, 0.21, 0.205), 45.0)
    M["stone_grey"] = m
    # int3: darker and less metallic; the int2 renders showed the capsule near-white under its four spots
    M["capsule"] = _mat(P + "Capsule_Grey", (0.066, 0.071, 0.076), 0.43, 0.26)[0]
    M["capsule_base"] = _mat(P + "Capsule_Base", (0.030, 0.033, 0.038), 0.61, 0.12)[0]
    M["flag_red"] = _mat(P + "Flag_Red", (0.45, 0.04, 0.05), 0.6)[0]
    M["flag_blue"] = _mat(P + "Flag_Blue", (0.05, 0.07, 0.24), 0.6)[0]
    # atrium east wall: large cream stone-look panels in stack bond (Commons 2025 photo)
    m, nt, b = _mat(P + "Cream_Panel", (0.66, 0.62, 0.55), 0.55)
    _brick(nt, b, (0.67, 0.63, 0.56), (0.64, 0.60, 0.53), (0.45, 0.43, 0.39), 1.5, 1.2, 0.008, offset=0.0)
    M["creampanel"] = m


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


def ceiling(mb, outer, holes, z, ax=(1.0, 0.0), pitch=(3.0, 2.4), lamps=True, mat="ceiling", label="", top=None,
            lamp="lamp"):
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
                mb.quad(lamp, [Vector((p.x, p.y, z - 0.012)) for p in q])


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
    if G.get("EE_TOWER"):   # r10: east tower L3 floor (the wing west of it has its roof and glass top floor here)
        slab(mb, piece([V2(p) for p in G["EE_TOWER"]], [YL(-12.5)]), [], L3, top="polished", th=TH, edge="column",
             label="tw_L3")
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
            pa, pb = a - nl * (0.02 if side == 0 else -0.02), b - nl * (0.02 if side == 0 else -0.02)
            zs = max(za - 0.3, z0 - 0.05)   # r10: the first flight's stringer foot stops at the floor (r09: 0.3 below it)
            mb.quad("whitepanel", [Vector((pa.x, pa.y, zs)), Vector((pb.x, pb.y, ze - 0.3)), Vector((pb.x, pb.y, ze + 0.12)),
                                   Vector((pa.x, pa.y, za + 0.12))])
    zl = z0 + n1 * r
    mb.box(mat, p0 + d * Lf, d, nl, land, w, zl - 0.3, zl)
    for side in (0.0, w):
        sloped_quad(mb, "intglass", p0 + d * Lf + nl * side, p0 + d * (Lf + land) + nl * side, zl, zl, 1.0)
    return 2 * Lf + land



# ================================================================ r09 helpers: members, convex clip, room rows
def beam(mb, mat, p, q, w=0.12, h=None):
    """Rectangular member between 3D points p and q (truss chords and webs, hangers)."""
    p, q = Vector(p), Vector(q)
    d = q - p
    if d.length < 1e-4:
        return
    t = d.normalized()
    s = t.cross(Vector((0, 0, 1)) if abs(t.z) < 0.95 else Vector((1, 0, 0))).normalized()
    u = s.cross(t).normalized()
    c = [p + s * (a * w / 2) + u * (b * (h or w) / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    e = [x + d for x in c]
    for k in range(4):
        mb.quad(mat, [c[k], c[k - 3], e[k - 3], e[k]])
    mb.quad(mat, c[::-1])
    mb.quad(mat, e)


def cclip(poly, cv):
    """Clip poly to the convex polygon cv."""
    C = [V2(p) for p in G["ccw"]([tuple(V2(p)) for p in cv])]
    P = [V2(p) for p in poly]
    for k in range(len(C)):
        if not P:
            break
        t = (C[k] - C[k - 1]).normalized()
        nn = Vector((-t.y, t.x))
        P = clip(P, nn, nn.dot(C[k - 1]))
    return P


def frame(o, U):
    o, U = V2(o), V2(U).normalized()
    V = Vector((-U.y, U.x))
    return lambda u, v: o + U * u + V * v


XY = frame((0.0, 0.0), (1.0, 0.0))


def rooms(mb, P, cuts, v0, v1, z, zt, kind=None, door_v=None, out=None, door_at=1.0, dw=1.0, nodoor=(), cv=None):
    """Row of rooms between consecutive u-cuts across v0..v1 in frame P(u, v): cross walls at the inner cuts, the
    corridor wall along v = door_v with one door per room (door_at from the room's low-u wall), furniture of `kind`
    (a name, or a list cycled per room where None leaves the room empty). out: wall clip; cv: convex furniture clip."""
    for u in cuts[1:-1]:
        iwall(mb, P(u, v0), P(u, v1), z, zt, poly=out)
    if door_v is not None:
        ds = [(u - cuts[0] + door_at, dw) for k, u in enumerate(cuts[:-1]) if k not in nodoor]
        iwall(mb, P(cuts[0], door_v), P(cuts[-1], door_v), z, zt, doors=ds, poly=out)
    n = 0
    if kind:
        U = P(1.0, 0.0) - P(0.0, 0.0)
        for k, (u0, u1) in enumerate(zip(cuts, cuts[1:])):
            kd = kind if isinstance(kind, str) else kind[k % len(kind)]
            r = [P(u0 + 0.08, v0), P(u1 - 0.08, v0), P(u1 - 0.08, v1), P(u0 + 0.08, v1)]
            c = cv or out
            r = cclip(r, c) if c else r
            if r and kd:
                n += furnish(G["T"], kd, r, z, ax=U)
    return n


# ---------------------------------------------------------------- first-pass objects: kept, re-placed from r8 pose
def fp(*prefixes):
    return [ob for ob in bpy.data.objects if FP_TAG in ob and ob.name.startswith(prefixes)]


def r8box(obs):
    lo, hi = [1e9] * 3, [-1e9] * 3
    for ob in obs:
        m = r8m(ob)
        pts = [m @ Vector(c) for c in ob.bound_box] if ob.type == "MESH" else [m.translation]
        for p in pts:
            lo = [min(a, b) for a, b in zip(lo, p)]
            hi = [max(a, b) for a, b in zip(hi, p)]
    return Vector(lo), Vector(hi)


def xform(target, anchor, rot=0.0, s=(1.0, 1.0, 1.0)):
    return (Matrix.Translation(Vector(target)) @ Matrix.Rotation(rot, 4, "Z") @
            Matrix.Diagonal(Vector((s[0], s[1], s[2], 1.0))) @ Matrix.Translation(-Vector(anchor)))


def place(obs, target, z0=None, rot=0.0, s=(1.0, 1.0, 1.0), anchor=None, pre=None, tag=""):
    """Move a first-pass group from its r8 pose: anchor (default: r8 box centre at its base) -> (x, y, z0)."""
    if not obs:
        LOG.append("place %s: no objects" % tag)
        return None
    lo, hi = r8box(obs)
    a = Vector(anchor) if anchor else Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
    X = xform((target[0], target[1], a.z if z0 is None else z0), a, rot, s)
    for ob in obs:
        ob.matrix_world = X @ (pre(ob) if pre else Matrix()) @ r8m(ob)
    LOG.append("place %-14s %3d obj  r8 (%.1f,%.1f)-(%.1f,%.1f) -> (%.1f,%.1f,%.2f) rot %d" % (
        tag, len(obs), lo.x, lo.y, hi.x, hi.y, target[0], target[1], a.z if z0 is None else z0, round(math.degrees(rot))))
    return X


def clusters(obs, gap=1.5):
    """Split a first-pass group into clusters along r8 x (study tables, display cases)."""
    cs = []
    for ob in sorted(obs, key=lambda o: sum(r8box([o])[i].x for i in (0, 1))):
        lo, hi = r8box([ob])
        if cs and lo.x - cs[-1][1] < gap:
            cs[-1][0].append(ob)
            cs[-1][1] = max(cs[-1][1], hi.x)
        else:
            cs.append([[ob], hi.x])
    return [c[0] for c in cs]


# ================================================================ r10 ARMS 1010: 150-seat tiered lecture hall
# Layout after the Purdue 360-tour photo of the hall and the registrar seating chart (rows A-I, 150 seats); every
# dimension below is an estimate (change_log r10). Wing frame: a across the hall (stage axis a = 16), b toward the
# stage (front wall b = 19.5, back wall b = 3.35); the audience faces +b and its right hand is +a.
AUD_AX, AUD_B0, AUD_P, AUD_H = 16.0, 15.0, 1.10, 0.26     # axis, row A table front, row pitch, riser per row
AUD_TH = math.radians(20.0)                                # side banks turn this far toward the stage
AUD_W0, AUD_SP, AUD_XW = 5.6, 0.8, 1.0                     # row A centre-bank length, seat pitch, wheelchair space
AUD_AISLE, AUD_AW = 8.6, 10.1                              # stepped aisles beyond |a - 16| = 8.6; tiers run into walls
AUD_ROWS = ("X" + "S" * 12 + "X", "S" * 16, "S" * 17, "S" * 17, "S" * 18, "S" * 19, "S" * 20, "S" * 20,
            "S" * 6 + "XX" + "S" * 5)                      # registrar chart rows A-I (X = wheelchair space)
AUD_TOP, AUD_MOD, AUD_SEAT = (-0.04, 0.48), (0.0, 0.025), 0.76   # table top, modesty panel, seat: offsets behind line


def aud_materials():
    """ARMS 1010 finishes (Purdue 360-tour photo): white table tops, grey modesty panels, black chairs and pedestals,
    concrete tiers, charcoal carpet, honey maple panels, light grey walls, black chalkboard, green exit signs."""
    if "aud_white" in M:
        return
    M["aud_white"] = _mat("ARMS_SP_Int_Aud_TableWhite", (0.75, 0.75, 0.74), 0.35)[0]
    M["aud_grey"] = _mat("ARMS_SP_Int_Aud_Modesty", (0.19, 0.20, 0.21), 0.45, 0.3)[0]
    M["aud_black"] = _mat("ARMS_SP_Int_Aud_Black", (0.025, 0.025, 0.025), 0.4, 0.5)[0]
    m, nt, b = _mat("ARMS_SP_Int_Aud_Concrete", (0.40, 0.38, 0.33), 0.75)
    _speckle(nt, b, (0.36, 0.34, 0.30), (0.45, 0.43, 0.38), 40.0)
    M["aud_conc"] = m
    m, nt, b = _mat("ARMS_SP_Int_Aud_Carpet", (0.035, 0.036, 0.04), 0.95)
    _speckle(nt, b, (0.03, 0.031, 0.035), (0.06, 0.06, 0.065), 300.0)
    M["aud_carpet"] = m
    m, nt, b = _mat("ARMS_SP_Int_Aud_Maple", (0.58, 0.34, 0.12), 0.45)
    _speckle(nt, b, (0.55, 0.32, 0.11), (0.62, 0.37, 0.14), 6.0)
    M["aud_maple"] = m
    M["aud_fabric"] = _mat("ARMS_SP_Int_Aud_WallGrey", (0.58, 0.59, 0.61), 0.85)[0]
    M["aud_chalk"] = _mat("ARMS_SP_Int_Aud_Chalkboard", (0.02, 0.022, 0.022), 0.8)[0]
    M["aud_wall"] = _mat("ARMS_SP_Int_Aud_Wall", (0.6, 0.6, 0.6), 0.8)[0]
    M["aud_exit"] = _mat("ARMS_SP_Int_Aud_Exit", (0.05, 0.6, 0.15), 0.5, 0.0, 4.0)[0]


def aud_w(r):
    """Centre-bank length of row (tier) r: the rows are parallel offsets, so each is 2 P tan(TH / 2) longer."""
    return AUD_W0 + 2.0 * r * AUD_P * math.tan(AUD_TH / 2)


def aud_z(r):
    return L1 + r * AUD_H


def aud_f(r, x):
    """b of tier r's riser line at lateral offset x from the axis (straight across the aisles); r = 10: back wall."""
    if r > len(AUD_ROWS):
        return 3.35
    return AUD_B0 - r * AUD_P + max(0.0, min(abs(x), AUD_AISLE) - aud_w(r) / 2) * math.tan(AUD_TH)


def aud_pt(r, s, off=0.0, mitre=False):
    """Wing-frame (a, b, turn) at arc length s along row r (centred on the axis), off metres behind the row line.
    mitre: s is a bend (|s| = w / 2) and the point lies on the bend's bisector."""
    w2 = aud_w(r) / 2
    B = AUD_B0 - r * AUD_P
    sg = 1.0 if s >= 0 else -1.0
    if mitre:
        return AUD_AX + sg * (w2 + off * math.tan(AUD_TH / 2)), B - off, 0.0
    if abs(s) <= w2:
        return AUD_AX + s, B - off, 0.0
    d, c, sn = abs(s) - w2, math.cos(AUD_TH), math.sin(AUD_TH)
    return AUD_AX + sg * (w2 + d * c + sn * off), B + d * sn - c * off, sg * AUD_TH


def aw(a, b, z=0.0):
    p = V2(wpt(a, b))
    return Vector((p.x, p.y, z))


def aud_seats(r):
    """(s, kind) of each place in row r laid out by arc length and centred on the axis, and the row's half length."""
    ws = [AUD_XW if k == "X" else AUD_SP for k in AUD_ROWS[r]]
    s, out = -sum(ws) / 2, []
    for k, w in zip(AUD_ROWS[r], ws):
        out.append((s + w / 2, k))
        s += w
    return out, sum(ws) / 2


def aud_prism(mb, mat, pts, z0, z1, bottom=True):
    """Vertical prism over a convex world-XY polygon (either winding)."""
    P = [V2(p) for p in pts]
    if sum(P[i - 1].x * P[i].y - P[i].x * P[i - 1].y for i in range(len(P))) < 0:
        P = P[::-1]
    lo = [Vector((p.x, p.y, z0)) for p in P]
    hi = [Vector((p.x, p.y, z1)) for p in P]
    mb.quad(mat, hi)
    if bottom:
        mb.quad(mat, lo[::-1])
    for i in range(len(P)):
        mb.quad(mat, [lo[i - 1], lo[i], hi[i], hi[i - 1]])


def aud_breaks(r, se):
    w2 = aud_w(r) / 2
    return [-se] + ([-w2, w2] if w2 < se else []) + [se]


def aud_band(mb, mat, r, se, o0, o1, z0, z1, centre=True):
    """Prism along row r between offsets o0..o1 behind its line, |s| <= se, mitred at the bends; centre=False leaves
    out the centre-bank piece (a first-pass desk is re-fitted there) and fills the mitre wedges beside it instead."""
    w2 = aud_w(r) / 2
    ss = aud_breaks(r, se)
    for i in range(len(ss) - 1):
        if not centre and len(ss) == 4 and i == 1:
            continue
        q = [aw(*aud_pt(r, s, o, mitre=(len(ss) == 4 and abs(s) == w2))[:2])
             for s, o in ((ss[i], o0), (ss[i + 1], o0), (ss[i + 1], o1), (ss[i], o1))]
        aud_prism(mb, mat, q, z0, z1)
    if not centre and len(ss) == 4:
        B = AUD_B0 - r * AUD_P
        for sg in (-1.0, 1.0):
            q = [aw(AUD_AX + sg * w2, B - o0), aw(AUD_AX + sg * w2, B - o1), aw(*aud_pt(r, sg * w2, o1, mitre=True)[:2])]
            aud_prism(mb, mat, q, z0, z1)


def aud_box(mb, mat, r, s, off, hs, ho, z0, z1):
    """Box centred on row r's point (s, off), hs along the row and ho across it."""
    a, b, t = aud_pt(r, s, off)
    U, V = G["U_W"], G["V_W"]
    tx = U * math.cos(t) + V * math.sin(t)          # along the row (world)
    fx = U * -math.sin(t) + V * math.cos(t)         # toward the stage (world)
    c = V2(wpt(a, b))
    mb.box(mat, c - tx * hs - fx * ho, tx, fx, 2 * hs, 2 * ho, z0, z1)


def aud_posts(mb, r, se, z):
    """Black table pedestals (post and foot) at most 2 m apart along row r."""
    ss = aud_breaks(r, se)
    for s0, s1 in zip(ss, ss[1:]):
        n = max(1, int(math.ceil((s1 - s0) / 2.0)))
        for k in range(n):
            s = s0 + (k + 0.5) * (s1 - s0) / n
            aud_box(mb, "aud_black", r, s, 0.24, 0.035, 0.035, z, z + 0.71)
            aud_box(mb, "aud_black", r, s, 0.24, 0.03, 0.22, z, z + 0.03)


def aud_tiers(mb, ncov):
    """Concrete tiers 1-9 (9 = rear cross aisle, up to the back wall): one block per cell between the riser lines,
    and a half step in front of each riser in the side aisles. Tiers 1..ncov: the centre block is a first-pass riser."""
    n = len(AUD_ROWS)
    for r in range(1, n + 1):
        z, zp = aud_z(r), aud_z(r - 1)
        xs = {0.0, aud_w(r) / 2, AUD_AISLE, AUD_AW}
        if r < n:
            xs.add(aud_w(r + 1) / 2)
        xs = sorted(xs)
        hc = aud_w(r) / 2 if r <= ncov else -1.0
        for sg in (-1.0, 1.0):
            for x0, x1 in zip(xs, xs[1:]):
                if x1 <= hc + 1e-6:
                    continue
                a0, a1 = AUD_AX + sg * x0, AUD_AX + sg * x1
                q = [aw(a0, aud_f(r + 1, x0)), aw(a1, aud_f(r + 1, x1)), aw(a1, aud_f(r, x1)), aw(a0, aud_f(r, x0))]
                aud_prism(mb, "aud_conc", q, zp, z, bottom=False)
            am, aM = sorted((AUD_AX + sg * AUD_AISLE, AUD_AX + sg * AUD_AW))
            fa, fb = aud_f(r, AUD_AISLE), aud_f(r - 1, AUD_AISLE)
            wbx(mb, "aud_conc", am, fa, aM, (fa + fb) / 2, zp, zp + AUD_H / 2)


def aud_srail(mb, a, b0, z0, b1, z1, w=0.05, h=0.05):
    """Sloped square stainless hand rail on the side wall, wing frame (b0, z0) -> (b1, z1)."""
    p = [V2(wpt(a, b0)), V2(wpt(a, b1)), V2(wpt(a + w, b1)), V2(wpt(a + w, b0))]
    sloped_quad(mb, "stainless", p[0], p[1], z0, z1, h)
    sloped_quad(mb, "stainless", p[3], p[2], z0, z1, h)
    mb.quad("stainless", [Vector((q.x, q.y, zz + h)) for q, zz in zip(p, (z0, z1, z1, z0))])
    mb.quad("stainless", [Vector((q.x, q.y, zz)) for q, zz in zip(p, (z0, z1, z1, z0))][::-1])


def aud_fit(ob, a0, b0, a1, b1, z0, z1, mat=None):
    """Re-fit a first-pass box object: its local bounds -> the wing-frame box (local x along a, y along b)."""
    if ob.type != "MESH" or not ob.data.vertices:
        ob.matrix_world = Matrix.Translation(aw((a0 + a1) / 2, (b0 + b1) / 2, z0))
        return
    co = [v.co for v in ob.data.vertices]
    lo = Vector([min(c[i] for c in co) for i in range(3)])
    d = [max(1e-6, max(c[i] for c in co) - lo[i]) for i in range(3)]
    ob.matrix_world = (Matrix.Translation(aw(a0, b0, z0)) @ Matrix.Rotation(G["PHI_AUD"], 4, "Z") @
                       Matrix.Diagonal(Vector(((a1 - a0) / d[0], (b1 - b0) / d[1], (z1 - z0) / d[2], 1.0))) @
                       Matrix.Translation(-lo))
    if mat:
        aud_refinish(ob, mat)


def aud_refinish(ob, mat):
    """New finish for a first-pass object (every slot but the reshape's chair-black base); a mesh that objects
    outside ARMS 1010 share is copied first (one copy per mesh)."""
    if ob.type != "MESH":
        return
    cp = G["AUD_CP"]
    me = ob.data
    if me.name in cp:
        ob.data = me = cp[me.name]
    elif me.users > 1 and any(o.data == me and not o.name.startswith("ARMS_Aud1010_") for o in bpy.data.objects):
        cp[me.name] = me.copy()
        ob.data = me = cp[me.name]
    if not me.materials:
        me.materials.append(mat)
    for i, m in enumerate(me.materials):
        if i == 0 or m != M["chair"]:
            me.materials[i] = mat
    for sl in ob.material_slots:
        if sl.link == "OBJECT":
            sl.material = mat


def aud_fp(phi):
    """Re-fit, re-place and re-finish the first-pass ARMS 1010 objects (none deleted); returns the chairs (seated by
    aud1010) and the numbers of desks and risers re-fitted into rows / tiers."""
    obs = {ob.name: ob for ob in fp("ARMS_Aud1010_", "ARMS_Light_Aud1010_")}
    used, cnt = set(), {}

    def take(key):
        hit = sorted((ob for nm, ob in obs.items() if key in nm and nm not in used), key=lambda o: o.name)
        used.update(o.name for o in hit)
        cnt[key.strip("_")] = len(hit)
        return hit

    for ob in take("_Floor"):
        aud_fit(ob, 6.0, 3.425, 26.0, 19.385, L1 - 0.03, L1 + 0.004, M["aud_carpet"])
    for ob in take("_Stage_Dais"):
        aud_fit(ob, 9.0, 17.6, 23.0, 19.385, L1 - 0.02, L1 + 0.15, M["aud_carpet"])
    for ob in take("_Partition_W"):
        aud_fit(ob, 6.0, 3.425, 6.045, 16.75, L1, 7.4, M["aud_fabric"])
    for ob in take("_Partition_N"):
        aud_fit(ob, 6.0, 19.385, 26.0, 19.425, L1, 7.4, M["aud_wall"])
    for ob in take("_Partition_S"):
        aud_fit(ob, 6.0, 3.425, 26.0, 3.465, L1, 7.4, M["aud_wall"])
    risers = take("_Riser_")[:len(AUD_ROWS)]
    for k, ob in enumerate(risers):
        r = k + 1
        w2, B = aud_w(r) / 2, AUD_B0 - r * AUD_P
        aud_fit(ob, AUD_AX - w2, B - AUD_P, AUD_AX + w2, B, aud_z(r - 1), aud_z(r), M["aud_conc"])
    desks = take("_Desk_")[:len(AUD_ROWS)]
    for k, ob in enumerate(desks):
        w2, B, z = aud_w(k) / 2, AUD_B0 - k * AUD_P, aud_z(k)
        aud_fit(ob, AUD_AX - w2, B - AUD_TOP[1], AUD_AX + w2, B - AUD_TOP[0], z + 0.71, z + 0.74, M["aud_white"])
    for ob in take("_Screen_L"):
        aud_fit(ob, 11.45, 19.30, 20.55, 19.38, L1 + 2.3, L1 + 5.7)
    for ob in take("_Screen_R"):
        aud_fit(ob, 11.25, 19.18, 20.75, 19.38, L1 + 5.75, L1 + 5.97)
    for ob in take("_Chalkboard"):
        aud_fit(ob, 11.45, 19.345, 20.55, 19.385, L1 + 1.0, L1 + 2.15, M["aud_chalk"])
    for i, ob in enumerate(take("CeilingLight")):
        ac = AUD_AX + (-9.0, -5.4, -1.8, 1.8, 5.4, 9.0)[i % 6]
        aud_fit(ob, ac - 0.08, 4.0, ac + 0.08, 18.8, 7.36, 7.39, M["lamp"])
    for i, ob in enumerate(take("ARMS_Light_")):
        a, b = ((10.6, 8.0), (16.0, 8.0), (21.4, 8.0), (10.6, 14.0), (16.0, 14.0), (21.4, 14.0))[i % 6]
        ob.matrix_world = Matrix.Translation(aw(a, b, 6.9))
    pod = take("_Smart_Podium") + take("_Podium_Seal")
    p = V2(wpt(19.3, 18.4))
    place(pod, (p.x, p.y), L1 + 0.15, phi, tag="aud1010 lectern")
    chairs = take("_Chair_")
    for ob in chairs:
        aud_refinish(ob, M["aud_black"])
    rest = [ob for nm, ob in sorted(obs.items()) if nm not in used]
    o = V2(wpt(-21.0, 13.615))
    X0 = Matrix.Translation((o.x, o.y, 0.0)) @ Matrix.Rotation(phi, 4, "Z")
    for ob in rest:
        ob.matrix_world = X0 @ r8m(ob)
    LOG.append("ARMS 1010 first pass: %d objects (%s); %d left on the r09 rigid move %s" % (
        len(obs), ", ".join("%s %d" % kv for kv in sorted(cnt.items())), len(rest), [ob.name for ob in rest][:6]))
    return chairs, len(desks), len(risers)


def aud1010(mb):
    """ARMS 1010 (r10) after the 360-tour photo and the seating chart: nine faceted rows (A-I) of white tables with
    grey modesty panels and black chairs on concrete tiers - a straight centre bank and side banks turned 20 deg toward
    the stage - stepped aisles along both side walls, a rear cross aisle with two oak exit-door pairs, a maple panel
    wall on the audience's right and a light grey left wall, a charcoal-carpet stage with a wide screen over a black
    chalkboard, the lectern right of centre and linear ceiling lights. The first-pass objects are re-fitted as the
    floor, stage, wall linings, centre tiers 1-5, row A-E centre table tops, 40 of the chairs, screen, chalkboard and
    lights. All dimensions are estimates (change_log r10)."""
    aud_materials()
    T, U = G["T"], G["U_W"]
    phi = math.atan2(U.y, U.x)
    G["PHI_AUD"], G["AUD_CP"] = phi, {}
    if "audchair" not in T:
        T["audchair"] = template("AudChair", [
            ("aud_black", -0.23, -0.21, 0.42, 0.23, 0.23, 0.48), ("aud_black", -0.22, -0.27, 0.46, 0.22, -0.21, 0.88),
            ("aud_black", -0.03, -0.03, 0.04, 0.03, 0.03, 0.42), ("aud_black", -0.28, -0.03, 0.0, 0.28, 0.03, 0.04),
            ("aud_black", -0.03, -0.28, 0.0, 0.03, 0.28, 0.04)])
    chairs, ndesk, nris = aud_fp(phi)
    aud_tiers(mb, nris)
    k = nx = 0
    for r in range(len(AUD_ROWS)):
        z = aud_z(r)
        seats, half = aud_seats(r)
        se = half + 0.1
        aud_band(mb, "aud_white", r, se, AUD_TOP[0], AUD_TOP[1], z + 0.71, z + 0.74, centre=r >= ndesk)
        aud_band(mb, "aud_grey", r, se, AUD_MOD[0], AUD_MOD[1], z + 0.10, z + 0.71)
        aud_posts(mb, r, se, z)
        for s, kind in seats:
            if kind == "X":
                nx += 1
                continue
            a, b, t = aud_pt(r, s, AUD_SEAT)
            p = V2(wpt(a, b))
            if k < len(chairs):
                ob = chairs[k]
                lo, hi = r8box([ob])
                anc = ((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z)
                ob.matrix_world = xform((p.x, p.y, z), anc, phi + t, (1.0, 1.0, 1.15)) @ r8m(ob)
            else:
                inst(T["audchair"], "AudChair", p, phi + t, z)
            k += 1
    # stage nosing, chalk tray, instructor table, ceiling projector, light strip across the front
    wbx(mb, "aud_white", 9.0, 17.57, 23.0, 17.6, L1, L1 + 0.15)
    wbx(mb, "stainless", 11.45, 19.28, 20.55, 19.345, L1 + 0.95, L1 + 1.0)
    inst(T["table"], "aud1010", wpt(13.0, 18.3), phi, L1 + 0.15)
    wbx(mb, "aud_black", 15.8, 10.3, 16.2, 10.75, 6.70, 6.92)
    wbx(mb, "aud_black", 15.97, 10.5, 16.03, 10.56, 6.92, 7.4)
    wbx(mb, "lamp", 6.5, 17.9, 25.5, 18.05, 7.36, 7.39)
    # maple panel wall on the audience's right: ten panels of alternating depth on a dark reveal backing
    wbx(mb, "aud_black", 25.985, 4.2, 26.0, 16.75, L1, L1 + 5.4)
    for i in range(10):
        b0, b1 = 4.2 + 1.255 * i, 4.2 + 1.255 * (i + 1)
        wbx(mb, "aud_maple", 26.0 - (0.06 if i % 2 else 0.10), b0 + 0.006, 25.985, b1 - 0.006, L1, L1 + 5.4)
    # hand rails along both stepped aisles (0.9 m over the nosings), exit signs over the side doors
    n9 = len(AUD_ROWS)
    for ar in (6.12, 25.83):
        aud_srail(mb, ar, aud_f(n9, AUD_AISLE), aud_z(n9) + 0.9, aud_f(1, AUD_AISLE), aud_z(1) + 0.9)
    for a0, a1 in ((6.0, 6.08), (25.92, 26.0)):
        wbx(mb, "aud_exit", a0, 17.6, a1, 18.0, L1 + 2.45, L1 + 2.67)
    # rear cross aisle: two oak exit-door pairs with jamb-and-head frames and exit signs (shown closed; what lies
    # behind them is not documented)
    zc = aud_z(n9)
    for ac in (8.2, 23.8):
        wbx(mb, "oak", ac - 1.0, 3.465, ac - 0.9, 3.6, zc, zc + 2.2)
        wbx(mb, "oak", ac + 0.9, 3.465, ac + 1.0, 3.6, zc, zc + 2.2)
        wbx(mb, "oak", ac - 0.9, 3.465, ac + 0.9, 3.6, zc + 2.1, zc + 2.2)
        for s0 in (-0.9, 0.0):
            wbx(mb, "oak", ac + s0 + 0.01, 3.465, ac + s0 + 0.89, 3.51, zc + 0.01, zc + 2.09)
            l0 = ac - 0.27 if s0 < 0 else ac + 0.15
            wbx(mb, "intglass", l0, 3.505, l0 + 0.12, 3.515, zc + 1.0, zc + 1.8)
            wbx(mb, "stainless", ac + s0 + 0.08, 3.51, ac + s0 + 0.82, 3.56, zc + 0.98, zc + 1.04)
        wbx(mb, "aud_exit", ac - 0.17, 3.465, ac + 0.17, 3.55, zc + 2.3, zc + 2.48)
    # walls (side doors centred at b 17.8, clear of the aisle steps) and the ceiling
    iwall(mb, wpt(5.925, 3.3), wpt(5.925, 19.5), L1, W2 - 0.25, doors=((14.5, 1.8),))
    iwall(mb, wpt(26.075, 3.3), wpt(26.075, 19.5), L1, W2 - 0.25, doors=((14.5, 1.8),))
    iwall(mb, wpt(-3.0, 19.5), wpt(31.5, 19.5), L1, W2 - 0.25, doors=((5.0, 1.8), (31.0, 1.8)), poly=wing_out())
    iwall(mb, wpt(5.925, 3.35), wpt(26.075, 3.35), L1, W2 - 0.25)
    ceiling(mb, wrect(5.925, 3.425, 26.075, 19.425), [], 7.4, ax=U, lamps=False, label="arms1010")
    LOG.append("ARMS 1010 r10: %d rows, %d seats (%d first-pass chairs, %d new), %d wheelchair spaces; centre tiers "
               "1-%d and row A-%s table tops from first-pass risers/desks; cross aisle z %.2f; %d chairs unused" % (
                   len(AUD_ROWS), k, min(k, len(chairs)), max(0, k - len(chairs)), nx, nris, "ABCDEFGHI"[max(0, ndesk - 1)],
                   zc, max(0, len(chairs) - k)))


def wing_out():
    """West wing inner wall line (0.25 m in from the brick; exact on the bar line B0-B6-B5, which has no wall at L1)."""
    return [V2(wpt(0.23, 0.25)), V2(wpt(30.19, 0.25)), V2(wpt(32.23, 11.25)), V2(wpt(31.08, 23.66)),
            V2(wpt(31.77, 41.45)), V2(wpt(-2.83, 41.45))]


def wing_cv():
    """Convex version of wing_out() for furniture clipping (drops the slight B6 kink)."""
    w = wing_out()
    return w[:3] + w[4:]



# ================================================================ r09 bar storeys (x -48 .. 64; atrium and lobbies built separately)
ESX = (46.6, 49.2)            # N-S corridor from COR_E to the SE wing (lines up with the wing's SW corridor)


def wall_top(z):
    return {L1: L2 - TH, L2: L3 - TH, L3: ROOF_IN}[z]


def hole_rails(mb, h, z, open_side):
    """Guards round a stair opening at the top storey; open_side = (p, q) part of an edge left open (arrival)."""
    H = [V2(p) for p in h] + [V2(h[0])]
    for a, b in zip(H, H[1:]):
        segs = [(a, b)]
        if open_side:
            p, q = V2(open_side[0]), V2(open_side[1])
            if _dseg(p, a, b) < 1e-3 and _dseg(q, a, b) < 1e-3:
                t = (b - a).normalized()
                s0, s1 = sorted(((p - a).dot(t), (q - a).dot(t)))
                segs = [(a, a + t * s0), (a + t * s1, b)]
        for p0, p1 in segs:
            if (p1 - p0).length > 0.05:
                rail(mb, [p0, p1], z)


def west_lab_corridor(mb, z, zt):
    """Purdue OFE north-lab corridor, polished terrazzo and aluminum storefront."""
    y, y_far = COR_W
    head = min(z + 2.72, CEIL[z])
    for xa, xb in ((-48.0, -40.0), (-40.0, -32.0), (-32.0, -22.0)):
        # Solid ochre piers carry the visual break between separate labs.
        bx(mb, "ochre", xa, y - 0.09, xa + 0.42, y + 0.09, z, head)
        x_door = xa + 1.45
        glasswall(mb, (xa + 0.42, y), (x_door - 0.48, y), z, head, pitch=1.05, sill=0.07)
        glasswall(mb, (x_door + 0.48, y), (xb - 0.05, y), z, head, pitch=1.25, sill=0.07)
        glasswall(mb, (x_door - 0.48, y), (x_door + 0.48, y), z, z + 2.17, pitch=1.0, sill=0.13)
        for x0, x1 in ((xa + 0.42, x_door - 0.48), (x_door + 0.48, xb - 0.05)):
            bx(mb, "corridor_sill", x0, y - 0.05, x1, y + 0.05, z + 0.60, z + 0.66)
            bx(mb, "frame", x0, y - 0.04, x1, y + 0.04, z + 2.16, z + 2.21)
            bx(mb, "whitepanel", x0, y - 0.055, x1, y - 0.04, z + 0.09, z + 0.60)
        bx(mb, "stainless", x_door + 0.29, y - 0.10, x_door + 0.33, y - 0.037, z + 0.88, z + 1.13)
        bx(mb, "plaster", xa, y - 0.075, xb, y + 0.075, head, zt)
    for x in (-43.5, -35.5, -26.0):
        bx(mb, "column", x, y_far - 0.17, x + 0.44, y_far + 0.07, z, head)
    rug(mb, rect(-48.0, y + 0.02, -22.0, y_far - 0.02), z, mat="terrazzo")


def bar_level(mb, z):
    zt, out, n = wall_top(z), piece(G["BAR"]), 0
    T = G["T"]
    # north offices along Stadium Ave west of the core (doors on COR_W); labs between COR_W and the glazed atrium wall
    cuts = list(G.get("NORTH_CUTS_W") or [-48.0] + sorted(53.0 - 3.6667 * k for k in range(14, 28) if 53.0 - 3.6667 * k > -45.0))
    n += rooms(mb, XY, cuts, COR_W[1], 16.75, z, zt, kind="office", door_v=COR_W[1], out=out)
    iwall(mb, (-48.0, COR_W[1]), (-48.0, 16.75), z, zt)
    if z == L2:
        west_lab_corridor(mb, z, zt)
        iwall(mb, (-22.0, COR_W[0]), (-2.5, COR_W[0]), z, zt,
              doors=((1.5, 1.8), (13.0, 1.0)))
    else:
        iwall(mb, (-48.0, COR_W[0]), (-2.5, COR_W[0]), z, zt,
              doors=((1.5, 1.0), (9.5, 1.0), (17.5, 1.0), (27.5, 1.8), (39.0, 1.0)))
    for x in (-48.0, -40.0, -32.0, -22.0):
        iwall(mb, (x, ATR_N), (x, COR_W[0]), z, zt)
    for x0, x1, y0 in ((-48.0, -40.0, ATR_N), (-40.0, -32.0, ATR_N), (-32.0, -22.0, ATR_N), (-22.0, -12.0, -2.6)):
        n += furnish(T, "lab", rect(x0 + 0.1, y0 + 0.1, x1 - 0.1, COR_W[0] - 0.1), z)
    # core: restrooms, egress stair, elevators (painted CMU)
    for x in (-12.0, -6.2):
        iwall(mb, (x, -2.6), (x, COR_W[0]), z, zt, t=0.2, mat="cmu")
    iwall(mb, (-12.0, 4.0), (-6.2, 4.0), z, zt, mat="tile")
    iwall(mb, (-6.2, 5.5), (-2.5, 5.5), z, zt, t=0.2, mat="cmu")
    iwall(mb, (-2.5, -2.6), (-2.5, 5.5), z, zt, doors=((0.8, 1.0),), t=0.2, mat="cmu")
    iwall(mb, (-2.5, 5.5), (-2.5, COR_W[0]), z, zt, doors=((0.9, 1.1), (2.6, 1.1)), t=0.2, mat="cmu", leaf="stainless")
    for (y0, y1) in ((-2.6, 4.0), (4.0, COR_W[0])):
        for i in range(int((y1 - y0 - 1.2) / 0.9)):
            inst(T["stall"], "wc", (-7.05, y0 + 0.55 + 0.9 * i), -math.pi / 2, z)
        inst(T["sink"], "wc", (-11.6, (y0 + y1) / 2), math.pi / 2, z)
    if z < L3:
        stair(mb, CST, (0.0, 1.0), (1.0, 0.0), z, L2 if z == L1 else L3)
        stair(mb, EST, (1.0, 0.0), (0.0, 1.0), z, L2 if z == L1 else L3)
    else:
        h1, h2 = stair_holes()
        hole_rails(mb, h1, z, (h1[0], h1[0] + Vector((1.75, 0.0))))
        hole_rails(mb, h2, z, (h2[0], h2[0] + Vector((0.0, 1.8))))
    # connector x -2.5 .. 1.66 between COR_W, COR_E and the south corridor
    if G.get("NORTH_LOBBY"):   # r09: entrance lobby behind the north blade entry replaces the 1.66 office wall
        lx0, lx1 = G["NORTH_LOBBY"]
        iwall(mb, (lx0, COR_W[1]), (lx0, 16.75), z, zt, poly=out)
        iwall(mb, (lx1, COR_E[1]), (lx1, 16.75), z, zt, poly=out)
        lxm = (lx0 + lx1) / 2   # lounge set behind the middle blade, clear of the two door paths (estimate)
        inst(T["sofa"], "lounge", (lxm, 12.4), 0.0, z)
        inst(T["sofa"], "lounge", (lxm, 15.6), math.pi, z)
        inst(T["table"], "lounge", (lxm, 14.0), 0.0, z)
    else:
        iwall(mb, (1.66, COR_E[1]), (1.66, 16.75), z, zt, poly=out)
    iwall(mb, (1.66, -2.6), (1.66, COR_E[0]), z, zt, doors=((1.9, 1.0),) if z < L3 else ())
    iwall(mb, (-22.0, -2.6), (-2.5, -2.6), z, zt, doors=((8.0, 1.0), (13.0, 1.0)))
    # south labs / classrooms on the courtyard side (doors on the south corridor)
    if G.get("SOUTH_CUTS_L12"):   # r09: partitions on the south facade piers (exterior builder)
        scuts = [-22.0] + ([x for x in G["SOUTH_CUTS_L12"] if x <= HB_X[0] + 0.01] if z < L3 else list(G["SOUTH_CUTS_L3"]) + [40.5])
    else:
        scuts = [-22.0, -15.0, -8.18, -1.36, 5.45] + ([HB_X[0]] if z < L3 else [12.27, 19.09, 25.91, 32.73, 40.5])
    n += rooms(mb, XY, scuts, -12.25, -4.6, z, zt, kind=("lab", "class"), door_v=-4.6, out=out)
    if z < L3:
        iwall(mb, (1.66, -2.6), (HB_X[0], -2.6), z, zt)
        iwall(mb, (1.66, COR_E[0]), (HB_X[0], COR_E[0]), z, zt)
        n += furnish(T, "office", rect(1.8, -2.5, 7.9, 1.2), z)
        ecs = [x for x in (G.get("SOUTH_CUTS_L12") or [35.25]) if HB_X[1] + 0.5 < x < 40.0]
        n += rooms(mb, XY, [HB_X[1]] + ecs + [40.5], -12.25, COR_E[0], z, zt, kind=("lab", "class"), door_v=COR_E[0], out=out)
        n += rooms(mb, XY, [40.5, ESX[0]], -12.5, COR_E[0], z, zt, kind="office", door_v=COR_E[0], out=out)
        n += rooms(mb, XY, [ESX[1], 54.0, 59.0, ELOB_X], -12.5, COR_E[0], z, zt, kind=("office", "class", "office"),
                   door_v=COR_E[0], out=out)
        for x in (40.5, ESX[0], ESX[1], ELOB_X):
            iwall(mb, (x, -12.5), (x, COR_E[0]), z, zt)
        iwall(mb, (40.5, -12.5), (ESX[0], -12.5), z, zt)
        iwall(mb, (ESX[1], -12.5), (ELOB_X, -12.5), z, zt)
        iwall(mb, (ELOB_X, -12.5), (72.0, -12.5), z, zt, doors=((4.85, 3.5, 3.0),), leaf=None)   # SE corridor
        # r10: no SE corner room; the east tower is open to the east lobby (RESEARCH ANSWER 8)
    else:
        iwall(mb, (1.66, -2.6), (40.5, -2.6), z, zt)
        iwall(mb, (40.5, -12.25), (40.5, COR_E[0]), z, zt)
        iwall(mb, (ELOB_X, -12.25), (ELOB_X, COR_E[0]), z, zt)
        n += rooms(mb, XY, [1.66, 8.0, 14.5, 21.0, 27.5, 34.0, 40.5], -2.6, COR_E[0], z, zt, kind="office",
                   door_v=COR_E[0], out=out)
        n += rooms(mb, XY, [40.5, 47.0, 53.5, 59.0, ELOB_X], -12.25, COR_E[0], z, zt, kind=("lab", "office", "class", "office"),
                   door_v=COR_E[0], out=out)
    # north rooms east of the connector (doors on COR_E); kind None = east stair enclosure
    ks = list(G.get("NORTH_KINDS_E") or ["lab", "class", "lab", "office", "lab", "class", "office", None, "class"])
    ecuts = list(G.get("NORTH_CUTS_E") or [1.66, 9.0, 16.33, 23.67, 31.0, 38.33, 45.67, 50.2, 58.5, ELOB_X])
    n += rooms(mb, XY, ecuts, COR_E[1], 16.75, z, zt, kind=ks,
               door_v=COR_E[1], out=out)
    iwall(mb, (ELOB_X, COR_E[1]), (ELOB_X, 16.75), z, zt, poly=out)
    # east entrance lobby: lounge seating
    for x in (68.0, 73.0):
        inst(T["sofa"], "lounge", (x, -9.0), 0.0, z)
        inst(T["sofa"], "lounge", (x, -5.4), math.pi, z)
        inst(T["table"], "lounge", (x, -7.2), 0.0, z)
    LOG.append("bar level %.2f: %d furniture sets" % (z, n))


def _hb_split(p):
    if min(v.x for v in p) < HB_X[0] - 1.0 and max(v.x for v in p) > HB_X[1] + 1.0:
        return [q for q in (xyclip(p, x1=HB_X[0]), xyclip(p, x0=HB_X[0], x1=HB_X[1], y0=COR_E[0]), xyclip(p, x0=HB_X[1])) if q]
    return [p]


def bar_ceilings(mb, z):
    """Lay-in ceilings (x -48 .. 64) under the slab above, with bulkheads round the stair openings; lamps-only soffits
    in the lobbies and under the atrium balcony; the high bay (L1 + L2) stays open to its own soffit."""
    bp = balcony_poly()
    if z == L3:
        pcs, top, soff = bar_pieces(L3), None, ROOF_IN - 0.005
    else:
        nz = L2 if z == L1 else L3
        pcs, top, soff = bar_pieces(nz), nz - TH, nz - TH - 0.005
        if z == L2:
            pcs = [q for p in pcs for q in _hb_split(p)]
    for p in pcs:
        if len(p) == len(bp) and (cen(p) - cen(bp)).length < 1e-6:
            ceiling(mb, p, [], soff, mat=None)
            continue
        c = xyclip(p, x0=-48.0, x1=ELOB_X)
        if c:
            hs = [h for h in stair_holes() if inpoly(cen(h), c)] if z < L3 else []
            ceiling(mb, c, hs, CEIL[z], top=top, label="bar_%d" % int(z))
        for q in (xyclip(p, x1=-48.0), xyclip(p, x0=ELOB_X)):
            if q:
                ceiling(mb, q, [], soff, mat=None)



# ================================================================ r09 south atrium and NW entrance lobby
def zred(y):
    """Red sloped atrium ceiling: 16.1 at the glazed lab wall, falling toward the sunshade curtain wall."""
    return 16.1 + (y - ATR_N) * 0.143


def atrium(mb):
    T = G["T"]
    B = G["BAR"]
    # glazed lab wall (three storeys of lab glass between white floor bands) and the full-height east wall
    for za, zb in ((L1, CEIL[L1]), (L2 + 0.3, CEIL[L2]), (L3 + 0.3, CEIL[L3])):
        glasswall(mb, (-48.0, ATR_N), (ATR_X[1], ATR_N), za, zb, pitch=2.0)
    for za, zb in ((CEIL[L1], L2 + 0.3), (CEIL[L2], L3 + 0.3), (CEIL[L3], ROOF_IN)):
        bx(mb, "whitepanel", -48.0, ATR_N - 0.08, ATR_X[1], ATR_N + 0.08, za, zb)
    iwall(mb, (ATR_X[1], -12.25), (ATR_X[1], ATR_N), L1, ROOF_IN, doors=((8.65, 1.8),))
    # its atrium face above the vestibule: cream panels up to the red ceiling, with groups of narrow vertical slots
    # (dark louvres) by the lab-wall corner on each level (Commons 2025 photo; slot sizes estimated)
    xc = ATR_X[1] - 0.085
    mb.quad("creampanel", [Vector((xc, -12.25, 3.75)), Vector((xc, -12.25, zred(-12.25))),
                           Vector((xc, ATR_N - 0.08, zred(ATR_N - 0.08))), Vector((xc, ATR_N - 0.08, 3.75))])
    for za, zb in ((4.5, 5.5), (7.2, 9.8), (12.6, 14.6)):
        for k in range(3):
            y0 = ATR_N - 1.6 + 0.3 * k
            bx(mb, "spandrel", xc - 0.012, y0, xc, y0 + 0.14, za, zb)
    # red sloped ceiling, dark shadow box above it behind the curtain glass, white N-S trusses under it
    poly = G["ccw"]([tuple(p) for p in xyclip(B, x1=ATR_X[1], y1=ATR_N)])
    poly = [V2(p) for p in offs(poly, [0.15] * len(poly))]
    mb.quad("red", [Vector((p.x, p.y, zred(p.y))) for p in poly][::-1])
    ys = -12.3
    cx = G["CURTAIN_X"]
    mb.quad("spandrel", [Vector((cx[0], ys, zred(ys) - 0.08)), Vector((cx[1], ys, zred(ys) - 0.08)),
                         Vector((cx[1], ys, ROOF_IN)), Vector((cx[0], ys, ROOF_IN))])
    for x in (-44.0, -40.0, -36.0, -32.0, -28.0, -24.0):
        y0, y1, dz = -12.0, ATR_N - 0.2, 0.9
        top = lambda y: zred(y) - 0.12
        beam(mb, "whitesteel", (x, y0, top(y0)), (x, y1, top(y1)), w=0.12)
        beam(mb, "whitesteel", (x, y0, top(y0) - dz), (x, y1, top(y1) - dz), w=0.12)
        k, y = 0, y0
        while y < y1 - 0.01:
            yn = min(y1, y + 1.5)
            beam(mb, "whitesteel", (x, y, top(y) - dz), (x, y, top(y)), w=0.08)
            a, b = (y, yn) if k % 2 == 0 else (yn, y)
            beam(mb, "whitesteel", (x, a, top(a) - dz), (x, b, top(b)), w=0.07)
            y, k = yn, k + 1
        beam(mb, "whitesteel", (x, y1, top(y1) - dz), (x, y1, top(y1)), w=0.08)
    # curved L2 balcony and L3 edge guards
    rail(mb, G["bezier"](BALC[2], BALC[1], BALC[0], 14), L2)
    rail(mb, [(bar_line_x(ATR_N) + 0.3, ATR_N), (-48.0, ATR_N)], L3)
    # Room 1036: angled inner door line and silver-grey enclosure, from
    # the registered first-floor atrium plan and the 2025 Commons photo.
    outer_y = -12.25
    A, inner_east = V2((-31.45, -7.45)), V2((ATR_X[1], -10.08))
    t = (inner_east - A).normalized()
    n = Vector((-t.y, t.x))
    length = (inner_east - A).length
    iwall(mb, (-31.45, outer_y), A, L1, 3.52, t=0.2, mat="seawolf")
    for s0, s1 in ((0.0, 0.65), (3.05, 4.70), (7.10, length)):
        glasswall(mb, A + t * s0, A + t * s1, L1, 3.03, pitch=1.1, sill=0.20)
    for anchor in (0.65, 4.70):
        for i in range(2):
            p0 = A + t * (anchor + 1.20 * i)
            p1 = p0 + t * 1.20
            glasswall(mb, p0, p1, L1, 2.72, pitch=1.2, sill=0.20)
            mb.box("stainless", p0 + t * 0.26 + n * 0.055, t, n, 0.68, 0.034, 1.0, 1.06)
        glasswall(mb, A + t * anchor, A + t * (anchor + 2.40), 2.72, 3.03, pitch=2.4)
    mb.box("seawolf", A - n * 0.12, t, n, length, 0.22, 3.02, 3.57)
    cap = [(-31.45, outer_y), (ATR_X[1], outer_y), tuple(inner_east), tuple(A)]
    mb.quad("seawolf", [Vector((x, y, 3.57)) for x, y in cap])
    mb.quad("seawolf", [Vector((x, y, 3.51)) for x, y in reversed(cap)])
    # Seven pale structural columns just inboard of the sunshade glazing.
    # Keep the two eastern door routes free.
    for x in (-44.55, -41.30, -38.05, -34.80, -31.55, -28.3, -25.05):
        if x < -31.6:
            bx(mb, "whitepanel", x, -11.82, x + 0.27, -11.45, L1, zred(-11.45))
        else:
            bx(mb, "whitepanel", x, -11.82, x + 0.27, -11.45, 3.60, zred(-11.45))
    # polished grey stone over the atrium floor (Commons 2025 photo)
    rug(mb, xyclip(B, x0=-48.0, x1=ATR_X[1], y1=ATR_N), L1, mat="stone_grey")
    # benches along the lab wall and by the curtain wall
    for (x, y) in ((-46.0, -1.4), (-30.0, -1.4), (-26.0, -1.4), (-44.0, -11.3), (-40.5, -11.3)):
        bx(mb, "oak", x, y, x + 2.4, y + 0.5, L1 + 0.40, L1 + 0.46)
        for dx in (0.15, 2.15):
            bx(mb, "stainless", x + dx, y + 0.05, x + dx + 0.1, y + 0.45, L1, L1 + 0.40)


def dome(mb, mat, c, r, sag, z, n=32, rings=4):
    """Shallow spherical cap hanging below z (rim radius r, depth sag): the capsule's blunt heat-shield face."""
    R = (r * r + sag * sag) / (2 * sag)
    zc = z - sag + R
    ring = [(r * (1 - i / rings), zc - math.sqrt(max(R * R - (r * (1 - i / rings)) ** 2, 0.0))) for i in range(rings + 1)]
    P = lambda rr, aa, zz: Vector((c[0] + rr * math.cos(aa), c[1] + rr * math.sin(aa), zz))
    for i in range(rings):
        (r0, z0), (r1, z1) = ring[i], ring[i + 1]
        for k in range(n):
            a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
            if r1 < 1e-6:
                mb.quad(mat, [P(r0, a1, z0), P(r0, a0, z0), P(0.0, 0.0, z1)])
            else:
                mb.quad(mat, [P(r0, a1, z0), P(r0, a0, z0), P(r1, a0, z1), P(r1, a1, z1)])


def fit(ob, P, Q, sxy=1.0):
    """Stretch a first-pass rod (long along its local z) so its local base centre sits at P and its top at Q."""
    bb = [Vector(c) for c in ob.bound_box]
    zl, zh = min(c.z for c in bb), max(c.z for c in bb)
    cx, cy = sum(c.x for c in bb) / 8.0, sum(c.y for c in bb) / 8.0
    v = Q - P
    R = v.to_track_quat("Z", "Y").to_matrix().to_4x4()
    ob.matrix_world = (Matrix.Translation(P) @ R @ Matrix.Diagonal(Vector((sxy, sxy, v.length / (zh - zl), 1.0))) @
                       Matrix.Translation((-cx, -cy, -zl)))


CAP_C, CAP_Z = Vector((-35.5, -5.8)), 7.6   # capsule axis; underside of its heat-shield rim


def capsule_marks(mb, X, cmo, az=math.radians(200.0)):
    """'UNITED STATES' over a small flag on the cone, facing the west end of the atrium (Commons 2025 photo).
    int3: each sits on the facet that a horizontal ray toward the capsule axis hits (BVH ray cast against the placed
    command module), 8-12 mm out along that facet's normal. int2 put them on the straight chord from the widest ring
    to the hatch ring; neither rendered (the log line compares that chord point with the shell)."""
    ws = [X @ r8m(cmo) @ v.co for v in cmo.data.vertices]
    tree = BVHTree.FromPolygons(ws, [tuple(p.vertices) for p in cmo.data.polygons])
    rad = lambda p: math.hypot(p.x - CAP_C.x, p.y - CAP_C.y)
    zb, zt = min(p.z for p in ws), max(p.z for p in ws)
    d = Vector((math.cos(az), math.sin(az), 0.0))

    def facet(z):
        hit, n, _i, _dist = tree.ray_cast(Vector((CAP_C.x, CAP_C.y, z)) + d * 6.0, -d)
        if hit is None:
            raise RuntimeError("capsule_marks: horizontal ray at z %.2f missed the command module" % z)
        n = (n if n.dot(d) > 0 else -n).normalized()
        yu = (Vector((0.0, 0.0, 1.0)) - n * n.z).normalized()
        return hit, n, yu, yu.cross(n)

    z0 = zb + 0.56 * (zt - zb)
    S, Zn, Yu, Xr = facet(z0 + 0.06)
    cu = bpy.data.curves.new("ARMS_SP_Int_Capsule_Text", "FONT")
    cu.body, cu.size, cu.extrude = "UNITED\nSTATES", 0.17, 0.004
    cu.align_x, cu.align_y = "CENTER", "CENTER"
    cu.materials.append(M["monitor"])
    ob = bpy.data.objects.new("ARMS_SP_Int_Capsule_Text", cu)
    bpy.data.collections[G["COLL"]].objects.link(ob)
    ob.parent = ROOT
    m = Matrix((Xr, Yu, Zn)).transposed().to_4x4()
    m.translation = S + Zn * 0.012
    ob.matrix_world = m
    F, Fn, Fu, Fr = facet(z0 - 0.27)
    w, h = 0.27, 0.14
    Q = lambda u, v, e: F + Fr * u + Fu * v + Fn * e
    for i in range(13):
        va, vb = h / 2 - (i + 1) * h / 13, h / 2 - i * h / 13
        mb.quad("flag_red" if i % 2 == 0 else "whitepanel", [Q(-w / 2, va, 0.006), Q(w / 2, va, 0.006),
                                                             Q(w / 2, vb, 0.006), Q(-w / 2, vb, 0.006)])
    mb.quad("flag_blue", [Q(-w / 2, h / 2 - 7 * h / 13, 0.008), Q(-w / 2 + 0.4 * w, h / 2 - 7 * h / 13, 0.008),
                          Q(-w / 2 + 0.4 * w, h / 2, 0.008), Q(-w / 2, h / 2, 0.008)])
    rb = max(rad(p) for p in ws)
    zo = min(p.z for p in ws if rad(p) > rb - 0.03)
    ro = rb + (max(rad(p) for p in ws if p.z > zt - 0.03) - rb) * 0.56
    zo += 0.56 * (zt - zo)
    LOG.append("capsule marks: text on the shell at r %.2f z %.2f, flag at r %.2f z %.2f; shell z %.2f-%.2f; "
               "int2 chord point r %.2f vs shell r %.2f at z %.2f" % (rad(S), S.z, rad(F), F.z, zb, zt, ro,
                                                                    rad(facet(zo)[0]), zo))


def place_atrium_fp(mb):
    """First-pass atrium program re-fitted: compass inlay; the suspended Apollo command module, now matte grey with a
    blunt rounded base like the replica in the Commons 2025 photo (the r8 service module and nozzle stay hidden in
    it); its four cables re-rigged from the hatch ring up to the red ceiling; the four RCS blocks re-used as spot-light
    cans hung from the truss bottom chords and aimed at the capsule (with the four first-pass spots); one lounge group."""
    C = CAP_C
    for piece in fp("ARMS_Terrazzo_Inlay_Ring_", "ARMS_Compass_Radial_"):
        piece.hide_render = True
        piece.hide_set(True)
    vis = fp("ARMS_Apollo_Command_Module", "ARMS_Apollo_HeatShield", "ARMS_Apollo_Docking_Probe")
    cm = [o for o in vis if o.name.startswith("ARMS_Apollo_Command_Module")]
    if cm:
        lo, hi = r8box(vis)
        a = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
        X = place(vis + fp(*STRAYS), C, z0=CAP_Z, anchor=a, tag="capsule")
        for ob in fp(*STRAYS):
            bake_pose(ob)
        capsule_marks(mb, X, cm[0])
        for ob in vis:
            if "Docking" not in ob.name:
                for i in range(len(ob.data.materials)):
                    ob.data.materials[i] = M["capsule_base" if "HeatShield" in ob.name else "capsule"]
                LOG.append("capsule shading %s: smooth, %d of %d edges sharp (> 40 deg)" % (
                    ob.name, smooth_sharp(ob.data), len(ob.data.edges)))
        hs = [o for o in vis if "HeatShield" in o.name]
        if hs:
            l2, h2 = r8box(hs)
            for piece in hs:
                piece.hide_render = True
                piece.hide_set(True)
            dome(mb, "capsule_base", C, 0.49 * min(h2.x - l2.x, h2.y - l2.y),
                 0.55, CAP_Z + 0.15, n=64, rings=10)
        mw = r8m(cm[0])
        ws = [mw @ v.co for v in cm[0].data.vertices]
        ztop = max(p.z for p in ws)
        rt = max(math.hypot(p.x - a.x, p.y - a.y) for p in ws if p.z > ztop - 0.03)
        zt = CAP_Z + (ztop - a.z)
        # r10: 1 vertical apex cable + 3 diagonal stays from rim lugs up to the white trusses (interior_layout row 176;
        # r09 hung four near-vertical cables from the hatch ring). The apex cable ends on a short spreader between the
        # x -36 / -32 trusses; stay anchors are bottom-chord points on the trusses (positions are estimates).
        def rig13():
            cables = sorted(fp("ARMS_Suspension_Cable_"), key=lambda o: o.name)
            radial = lambda p: math.hypot(p.x - a.x, p.y - a.y)
            rb = max(radial(p) for p in ws)
            zr = CAP_Z + (min(p.z for p in ws if radial(p) > rb - 0.03) - a.z)
            chord = lambda y: zred(y) - 0.12 - 0.9 - 0.06       # underside of a truss bottom chord
            rig = []
            if cables:
                zs = zred(C.y) - 0.12 - 0.9
                beam(mb, "whitesteel", (-36.0, C.y, zs), (-32.0, C.y, zs), w=0.12)
                fit(cables[0], Vector((C.x, C.y, zt - 0.01)), Vector((C.x, C.y, zs - 0.06)))
                rig.append("apex z %.2f-%.2f" % (zt - 0.01, zs - 0.06))
            for ob, q in zip(cables[1:], ((-32.0, -1.63), (-40.0, -5.01), (-36.0, -10.8))):
                q = Vector(q)
                d = (q - C).normalized()
                P = Vector((C.x + d.x * (rb + 0.02), C.y + d.y * (rb + 0.02), zr + 0.06))
                Q = Vector((q.x, q.y, chord(q.y)))
                fit(ob, P, Q)
                rig.append("stay (%.2f, %.2f, %.2f)->(%.1f, %.2f, %.2f) %.0f deg" % (
                    P.x, P.y, P.z, Q.x, Q.y, Q.z, math.degrees(math.atan2(Q.z - P.z, (Q - P).to_2d().length))))
            LOG.append("capsule rig 1+3: rim r %.2f z %.2f; %s" % (rb, zr, "; ".join(rig)))
        soft("capsule_rig", rig13)
        cans = sorted(fp("ARMS_Apollo_RCS_Block_"), key=lambda o: o.name)
        spots = sorted(fp("ARMS_Light_Spacecraft_Spot_"), key=lambda o: o.name)
        aim = Vector((C.x, C.y, CAP_Z + 1.4))
        for k, (x, dy) in enumerate(((-40.0, 3.0), (-40.0, -3.0), (-32.0, 3.0), (-32.0, -3.0))):
            y = C.y + dy
            F = Vector((x, y, zred(y) - 0.12 - 0.9 - 0.22))
            q = (aim - F).to_track_quat("-Z", "Y").to_matrix().to_4x4()
            if k < len(cans):
                c0 = sum((Vector(c) for c in cans[k].bound_box), Vector()) / 8.0
                cans[k].matrix_world = (Matrix.Translation(F) @ q @ Matrix.Diagonal(Vector((0.55, 0.55, 0.8, 1.0))) @
                                        Matrix.Translation(-c0))
            if k < len(spots):
                spots[k].matrix_world = Matrix.Translation(F + (aim - F).normalized() * 0.17) @ q
                spots[k].data.energy *= 0.28
        LOG.append("capsule: grey CM at (%.1f, %.1f) z %.2f-%.2f, hatch ring r %.2f; %d cables, %d cans, %d spots" % (
            C.x, C.y, CAP_Z - 0.32, zt, rt, len(fp("ARMS_Suspension_Cable_")), len(cans), len(spots)))
    place(fp("ARMS_Lounge_Sofa_1", "ARMS_Coffee_Table_1"), (-38.0, -10.5), z0=L1, tag="lounge1")


def nw_lobby(mb):
    """NW entrance lobby: three-storey void behind the glazed west end, feature stair up to the gallery along the north
    glass, void guards (2016_01/04 photos, purdue2007)."""
    B = G["BAR"]
    straight_stair(mb, (LOB_X - 0.2, LOB_Y[0] - 0.4), (0.0, 1.0), 2.0, L1, L2, 17)
    for z in (L2, L3):
        fill = piece(xyclip(B, x1=GAL_X[0], y0=LOB_Y[1]), [XL(GAL_X[0]), YL(LOB_Y[1])] + sw_cuts())
        slab(mb, fill, [], z, top="polished", th=TH, edge="column", label="lobby_fill")
        rail(mb, [(bar_line_x(LOB_Y[0]) + 0.3, LOB_Y[0]), (LOB_X, LOB_Y[0]), (LOB_X, LOB_Y[1])], z)
        if z == L3:
            rail(mb, [(GAL_X[1], LOB_Y[1]), (LOB_X, LOB_Y[1])], z)


# ---------------------------------------------------------------- r10 NW entry: vestibule and X-37B (estimates)
NW_VEST = (22.4, 28.8, 38.3, 41.45, 0.9)   # wing frame a0, a1, b0, b1, chamfer: ACM box round the two NW door pairs
X37 = (26.8, 38.4, 8.4, 1.0)               # X-37B display: centre a, b; axis z; scale (8.9 m x 4.5 m vehicle)


def soft(name, f):
    """Optional r10 feature: an exception is printed (ARMS_INT_SOFT_ERROR) and logged but does not fail the stage."""
    import traceback
    try:
        f()
    except Exception:
        print("ARMS_INT_SOFT_ERROR", name)
        traceback.print_exc()
        LOG.append("SOFT ERROR in %s" % name)


def plate(mb, mat, pts, n, th):
    """Thin prism from a planar 3D polygon pts, th thick along the unit normal n."""
    top = [p + n * (th / 2) for p in pts]
    bot = [p - n * (th / 2) for p in pts]
    mb.quad(mat, top)
    mb.quad(mat, bot[::-1])
    for k in range(len(pts)):
        mb.quad(mat, [bot[k - 1], bot[k], top[k], top[k - 1]])


def nw_vestibule(mb):
    """Grey ACM (Sea Wolf) vestibule round the two NW door pairs: solid side walls to the curtain wall, chamfered glass
    front with two glass door pairs, flat roof (frp_nw_lobby_bridges_02, 2016_01 crop; size and position estimates)."""
    a0, a1, b0, b1, c = NW_VEST
    P = [V2(wpt(a, b)) for a, b in ((a0, b1), (a0, b0 + c), (a0 + c, b0), (a1 - c, b0), (a1, b0 + c), (a1, b1))]
    zg, zf = L1 + 2.65, L1 + 3.25
    for k, (A, B) in enumerate(zip(P, P[1:])):
        if k in (0, 4):
            iwall(mb, A, B, L1, zf, t=0.12, mat="seawolf")
            continue
        glasswall(mb, A, B, L1, zg, pitch=2.3 if k == 2 else 0.9)
        tt = (B - A).normalized()
        nr = Vector((-tt.y, tt.x))
        mb.box("seawolf", A - nr * 0.08, tt, nr, (B - A).length, 0.16, zg, zf)
    A, B = P[2], P[3]
    tt = (B - A).normalized()
    nr = Vector((-tt.y, tt.x))
    for u in (0.2, 1.1, 2.0, 2.6, 3.5, 4.4):              # door stiles: two pairs of 0.9 m leaves
        mb.box("frame", A + tt * (u - 0.03) - nr * 0.04, tt, nr, 0.06, 0.08, L1, L1 + 2.45)
    mb.box("frame", A - nr * 0.04, tt, nr, (B - A).length, 0.08, L1 + 2.4, L1 + 2.5)
    for u in (0.65, 1.55, 3.05, 3.95):                    # push bars on both faces
        for s in (-1.0, 1.0):
            mb.box("stainless", A + tt * (u - 0.3) + nr * (s * 0.07 - 0.015), tt, nr, 0.6, 0.03, L1 + 1.0, L1 + 1.04)
    G["poly_holes"](mb, "seawolf", G["ccw"]([tuple(p) for p in P]), [], zf + 0.12, under="seawolf", thick=0.12,
                    edge="seawolf")
    LOG.append("NW vestibule (estimate): a %.1f-%.1f, b %.2f-%.2f, roof %.2f; inner face %.2f m with 2 door pairs" % (
        a0, a1, b0, b1, zf + 0.12, (B - A).length))


def x37b(mb):
    """Full-scale X-37B model hung in the NW lobby (2016_01 crop: 'U.S. AIR' lettering ~8 m up behind the doors-bay
    glass), nose toward the bar, port side to the glass; simplified hull, delta wings, V-tails and body flap after the
    published 8.9 m x 4.5 m vehicle. Position, height and scale are estimates."""
    M["x37"] = _mat("ARMS_SP_Int_X37B_Black", (0.035, 0.035, 0.04), 0.55)[0]
    ca, cb, cz, s = X37
    e1 = Vector((G["U_W"][0], G["U_W"][1], 0.0)).normalized()
    e2 = Vector((G["V_W"][0], G["V_W"][1], 0.0)).normalized()
    e3 = Vector((0.0, 0.0, 1.0))
    o = V2(wpt(ca, cb))
    O = Vector((o.x, o.y, cz))
    P = lambda x, y, z: O + (e1 * x + e2 * y + e3 * z) * s
    half = [(0.6, -0.6), (0.85, -0.35), (0.85, 0.25), (0.55, 0.6)]
    sec = half + [(-y, z) for (y, z) in half[::-1]]
    R = [[P(x, y * k, z * k + dz) for (y, z) in sec] for (x, k, dz) in
         ((-4.45, 1.0, 0.0), (1.9, 1.0, 0.0), (3.6, 0.55, -0.1), (4.45, 0.12, -0.25))]
    for r0, r1 in zip(R, R[1:]):
        for i in range(len(sec)):
            mb.quad("x37", [r0[i - 1], r0[i], r1[i], r1[i - 1]])
    mb.quad("x37", R[0][::-1])
    mb.quad("x37", R[-1])
    for sg in (1.0, -1.0):
        plate(mb, "x37", [P(x, sg * y, -0.45) for (x, y) in ((0.4, 0.7), (-3.2, 2.27), (-4.0, 2.27), (-4.1, 0.7))],
              e3, 0.12 * s)
        r = P(0.0, sg * 0.55, 0.6)
        fd = e2 * (0.643 * sg) + e3 * 0.766
        fin = [r - e1 * (2.7 * s), r - e1 * (4.45 * s), r - e1 * (4.45 * s) + fd * (1.3 * s),
               r - e1 * (3.7 * s) + fd * (1.3 * s)]
        plate(mb, "x37", fin, fd.cross(e1).normalized(), 0.08 * s)
    plate(mb, "x37", [P(-4.4, -0.7, -0.56), P(-4.4, 0.7, -0.56), P(-4.75, 0.7, -0.56), P(-4.75, -0.7, -0.56)], e3,
          0.06 * s)
    for x in (-2.6, 1.6):
        for y in (-0.3, 0.3):
            p = P(x, y, 0.6)
            mb.box("stainless", (p.x - 0.006, p.y - 0.006), (1, 0), (0, 1), 0.012, 0.012, p.z, 11.84)
    for sg in (1.0, -1.0):
        cu = bpy.data.curves.new("ARMS_SP_Int_X37B_Text", "FONT")
        cu.body, cu.size, cu.extrude = "U.S. AIR FORCE", 0.36 * s, 0.003
        cu.align_x, cu.align_y = "CENTER", "CENTER"
        cu.materials.append(M["whitepanel"])
        ob = bpy.data.objects.new("ARMS_SP_Int_X37B_Text", cu)
        bpy.data.collections[G["COLL"]].objects.link(ob)
        ob.parent = ROOT
        nrm = e2 * sg
        m = Matrix((-e1 * sg, e3, nrm)).transposed().to_4x4()
        m.translation = P(-0.6, 0.85 * sg, -0.05) + nrm * 0.012
        ob.matrix_world = m
    LOG.append("X-37B (estimate): centre a %.1f b %.1f z %.2f; nose a %.2f, tail a %.2f; span %.2f m; hangers to 11.84" % (
        ca, cb, cz, ca + 4.45 * s, ca - 4.75 * s, 4.54 * s))


def place_lobby_fp():
    """First-pass lobby program: balconies -> gallery along the north glass, Hall of Heroes (honor wall, floor, cases),
    study tables (lobby + balcony), lounge group; the r8 stair pieces go to the high bay (high_bay)."""
    def pre(ob):
        if "GlassRail" in ob.name or "Handrail" in ob.name:   # leave the feature stair's arrival open
            return Matrix.Translation((20.5, 0, 0)) @ Matrix.Diagonal(Vector((0.84, 1.0, 1.0, 1.0))) @ Matrix.Translation((-20.5, 0, 0))
        return Matrix()
    g = ((GAL_X[0] + GAL_X[1]) / 2, (LOB_Y[1] + 16.75) / 2)
    place(fp("ARMS_Balcony_Level2_"), g, z0=L2 - 0.4, rot=math.pi, s=(0.1923, 0.7, 1.0), pre=pre, tag="gallery_L2")
    place(fp("ARMS_Balcony_Level3_"), g, z0=L3 - 0.4, rot=math.pi, s=(0.1923, 0.7, 1.0), tag="gallery_L3")
    place(fp("ARMS_Astronaut_Honor_"), (-48.175, 4.25), z0=0.06, rot=math.pi / 2, s=(0.5625, 1.0, 1.0), tag="honor_wall")
    place(fp("ARMS_HallOfHeroes_Floor"), (-52.0, 4.45), z0=0.0, rot=math.pi / 2, s=(0.528, 0.571, 0.4), tag="hoh_floor")
    for k, y in enumerate((1.4, 3.6, 5.8, 8.0)):
        grp = fp(*["ARMS_Display_%s_%d" % (s, k) for s in ("Pedestal", "GlassCase", "Artifact", "GoldPlaque")] +
                 ["ARMS_Light_Case_%d" % k])
        place(grp, (-52.6, y), z0=0.064, rot=math.pi / 2, tag="display_%d" % k)
    cl = clusters(fp("ARMS_Study_Table_", "ARMS_Table_Leg_", "ARMS_Chair_N_", "ARMS_Chair_S_", "ARMS_Table_Lamp_"))
    LOG.append("study table clusters: %d" % len(cl))
    spots = (((-65.0, 15.0), 0.0, L1), ((-54.0, 15.0), 0.0, L1), ((-48.5, -5.0), math.pi / 2, L2), ((-45.0, -8.0), math.pi / 2, L2))
    for c, (p, r, z) in zip(cl, spots):
        place(c, p, z0=z, rot=r, tag="study")
    place(fp("ARMS_Lounge_Sofa_0", "ARMS_Coffee_Table_0"), (-61.8, 8.5), z0=L1, tag="lounge0")



# ================================================================ r09 west wing (ARMS 1010 block, W2, glass top floor W3)
def wing_cell(a0, b0, a1, b1):
    return cclip(wrect(a0, b0, a1, b1), wing_out())


def west_wing(mb):
    T, U, V = G["T"], G["U_W"], G["V_W"]
    phi = math.atan2(U.y, U.x)
    wo = wing_out()
    PW = frame(G["W_SB"], U)
    zt1, zt2 = W2 - TH, 11.85
    n = 0
    # ---- L1: ARMS 1010 with the lounge strip, SE passage and east foyer round it (double height to the W2 slab)
    aud1010(mb)
    for b in (6.0, 10.0, 14.0, 17.5):
        inst(T["sofa"], "lounge", wpt(0.9, b), phi + math.pi / 2, L1)
        inst(T["table"], "lounge", wpt(2.4, b), phi + math.pi / 2, L1)
    for a in (9.0, 12.2, 15.4, 18.6, 21.8):
        inst(T["locker"], "locker", wpt(a, 3.0), phi, L1)
    n += furnish(T, "class", wing_cell(26.3, 4.0, 31.0, 11.0), L1, ax=U)
    # stair hall (feature stair 1 up to W2), WH2 classroom, restrooms, study room by the NW window
    stair(mb, wpt(-1.2, WST_B[0]), V, U, L1, W2, w=2.0, gap=0.2, core=None)
    iwall(mb, wpt(WST_A, WST_B[0]), wpt(WST_A, 41.45), L1, zt1, doors=((1.5, 1.0),))
    iwall(mb, wpt(WLOB_A, WST_B[0]), wpt(WLOB_A, 41.45), L1, zt1, doors=((14.0, 1.8),))
    iwall(mb, wpt(WST_A, WST_B[0]), wpt(31.6, WST_B[0]), L1, zt1, doors=((1.7, 1.8), (16.7, 1.8), (19.7, 1.0), (26.2, 1.0)), poly=wo)
    ceiling(mb, wrect(WST_A + 0.08, WST_B[0] + 0.08, WLOB_A - 0.08, 41.4), [], 7.4, ax=U, label="wh2")
    wbx(mb, "board", 8.0, 41.25, 17.0, 41.4, L1 + 0.95, L1 + 2.35)
    n += furnish(T, "class", wrect(WST_A + 0.2, 23.0, WLOB_A - 0.2, 39.6), L1, ax=U)
    iwall(mb, wpt(26.6, WST_B[0]), wpt(26.6, WLOB_B), L1, zt1, mat="tile")
    iwall(mb, wpt(31.03, WST_B[0]), wpt(31.42, WLOB_B), L1, zt1, t=0.2, mat="cmu")
    iwall(mb, wpt(WLOB_A, WLOB_B), wpt(31.42, WLOB_B), L1, zt1, t=0.2, mat="cmu")
    ceiling(mb, wing_cell(WLOB_A + 0.08, WST_B[0] + 0.08, 31.3, WLOB_B - 0.08), [], 3.0, ax=U, label="wing_wc")
    for a0 in (22.4, 27.1):
        for i in range(5):
            inst(T["stall"], "wc", wpt(a0 + 0.9 * i, WLOB_B - 0.85), phi, L1)
    for a in (22.18, 26.98):
        inst(T["sink"], "wc", wpt(a, 26.3), phi + math.pi / 2, L1)
    # Clip the stair-hall partition to the west wing inner line. Its outer
    # end projected through the west brick facade and read as a second pier.
    iwall(mb, wpt(-2.6, WLOB_B), wpt(WST_A, WLOB_B), L1, zt1,
          doors=((4.1, 1.0),), poly=wo)
    n += furnish(T, "class", wing_cell(-2.0, 33.2, 3.1, 41.2), L1, ax=U)
    for r in (wrect(-1.5, 0.25, 32.5, 3.35), wrect(-1.5, 3.35, 5.925, WCOR_B[0]), wrect(26.075, 3.35, 33.0, WCOR_B[0]),
              wrect(-2.5, WCOR_B[0], 32.5, WCOR_B[1]), wrect(-3.0, WLOB_B, WST_A, 41.45)):
        ceiling(mb, cclip(r, wo), [], zt1 - 0.005, ax=U, mat=None)
    # ---- W2 (8.25): corridor A, two room bands with a cross corridor, rooms by the stair hall and along the NW face
    iwall(mb, wpt(2.2, 11.0), wpt(2.2, WCOR_B[0]), W2, zt2)
    iwall(mb, wpt(2.2, 11.0), wpt(33.0, 11.0), W2, zt2, poly=wo)
    n += rooms(mb, PW, [2.2, 8.6, 15.0, 21.4, 27.8, 33.0], 11.0, WCOR_B[0], W2, zt2, kind=("office", "class"),
               door_v=WCOR_B[0], out=wo)
    n += rooms(mb, PW, [-0.5, 6.4, 12.8, 19.2, 25.6, 33.0], 0.25, 8.6, W2, zt2, kind=("class", "office"), door_v=8.6, out=wo)
    iwall(mb, wpt(WST_A, WST_B[0]), wpt(WST_A, WLOB_B), W2, zt2)
    iwall(mb, wpt(WST_A, WLOB_B), wpt(WLOB_A, WLOB_B), W2, zt2)
    glasswall(mb, wpt(WLOB_A, WLOB_B), wpt(31.42, WLOB_B), W2, 11.45, sill=0.9)
    n += rooms(mb, PW, [WST_A, 9.5, 15.6, WLOB_A, 31.6], WST_B[0], WLOB_B, W2, zt2, kind=("class", "office", "office", "class"),
               door_v=WST_B[0], out=wo)
    n += rooms(mb, PW, [-3.0, 4.0, 10.0, 16.0, WLOB_A], 34.7, 41.45, W2, zt2, kind="office", door_v=34.7, out=wo)
    glasswall(mb, wpt(WLOB_A, 34.7), wpt(WLOB_A, 41.45), W2, 11.45, sill=0.9)
    rail(mb, [wpt(WLOB_A, WLOB_B), wpt(WLOB_A, 34.7)], W2)
    jp = [V2(wpt(31.42, WLOB_B)), V2(G["BAR"][6]), V2(G["BAR"][0])]
    for A, B in zip(jp, jp[1:]):
        iwall(mb, A, B, L2 - TH, zt2, t=0.2)
    # stair 2 up to the glass top floor through the roof opening; W2 landing and guards round the stair hall
    stair(mb, wpt(-0.2, 30.9), -V, U, W2, L3, w=1.65, gap=0.2, core=None)
    wbx(mb, "carpet", -2.3, 30.9, WST_A, WLOB_B, W2 - TH, W2)
    rail(mb, [wpt(-1.45, WST_B[0]), wpt(1.0, WST_B[0])], W2)
    rail(mb, [wpt(-2.0, 30.9), wpt(-0.2, 30.9)], W2)
    rail(mb, [wpt(1.45, 30.9), wpt(WST_A, 30.9)], W2)
    for p in wing_w2_pieces():
        ceiling(mb, p, [], 11.45, ax=U, label="wing_W2")
    ceiling(mb, wing_cell(-3.0, WST_B[0], WST_A, WLOB_B), [[V2(q) for q in G["WING_STAIR_HOLE"]]], 11.85, ax=U,
            mat="plaster", label="wing_hall")
    ceiling(mb, wing_cell(WLOB_A, WLOB_B, 33.0, 41.45), [], 11.85, ax=U, mat="plaster", label="wing_lobby")
    # ---- W3: glass top floor - open office under a lay-in ceiling, guards round the stair opening
    if G["TOP_FLOORS"]:
        o, hs = G["TOP_FLOORS"][0]
        H = [[V2(q) for q in h] for h in hs]
        ceiling(mb, o, [], 14.55, ax=U, label="wing_W3", lamp="lamp_dim")
        n += furnish(T, "office", o, L3, ax=U, holes=H, margin=0.8)
        h = G["WING_STAIR_HOLE"]
        hole_rails(mb, h, L3, (wpt(1.65, 30.9), wpt(3.5, 30.9)))
    LOG.append("west wing: %d furniture sets" % n)



# ================================================================ r09 high-bay studio (behind the loading dock)
def pipe_rail(mb, pts, z, h=1.07, step=1.6):
    """Industrial guard: steel posts with a top and a mid rail along a polyline at floor height z."""
    P = [V2(p) for p in pts]
    for a, b in zip(P, P[1:]):
        L = (b - a).length
        if L < 0.05:
            continue
        k = max(1, int(math.ceil(L / step)))
        for i in range(k + 1):
            p = a + (b - a) * (i / k)
            beam(mb, "steel", (p.x, p.y, z), (p.x, p.y, z + h), w=0.05)
        for zz in (z + 0.53, z + h):
            beam(mb, "steel", (a.x, a.y, zz), (b.x, b.y, zz), w=0.05)


def high_bay(mb):
    """High-bay studio x 8 .. 30 (L1 + L2 double height to the L3 slab): painted CMU walls, observation glass from the
    L2 corridor, dock platform at truck-bed height inside the overhead door (exterior: door sill 1.0 m), studio benches,
    steel joists; the first-pass high-bay luminaires re-hung under the slab and the r8 stair pieces re-used as the stair
    to an inspection platform (the first pass modelled that flight flat at mid-height; it is sloped up here)."""
    T = G["T"]
    x0, x1, y0, y1 = HB_X[0], HB_X[1], -12.25, COR_E[0]
    zt = L3 - TH
    iwall(mb, (x0, y0), (x0, y1), L1, zt, doors=((-3.6 - y0, 1.8),), t=0.2, mat="cmu")
    iwall(mb, (x1, y0), (x1, y1), L1, zt, t=0.2, mat="cmu")
    iwall(mb, (x0, y1), (x1, y1), L1, L2 + 1.0, doors=((4.0, 1.8),), t=0.2, mat="cmu")
    glasswall(mb, (x0 + 0.1, y1), (x1 - 0.1, y1), L2 + 1.0, L2 + 3.25, pitch=2.0)
    iwall(mb, (x0, y1), (x1, y1), L2 + 3.25, zt, t=0.2, mat="cmu")
    rug(mb, rect(x0 + 0.1, -12.1, x1 - 0.1, y1 - 0.1), L1, mat="polished")
    for x in (12.75, 17.25, 21.75, 26.25):                       # steel joists under the L3 slab
        bx(mb, "steel", x - 0.1, -12.1, x + 0.1, y1 - 0.1, zt - 0.5, zt)
    # dock platform inside the overhead door and the man door, steps at its west end, leveler plate, guards
    dx0, dx1 = G["LOADING_DOCK_X"][0] - 0.5, G["LOADING_DOCK_X"][1] + 2.8
    bx(mb, "dock", dx0, -12.1, dx1, -8.0, L1, 1.0)
    for k in range(2):
        bx(mb, "dock", dx0 - 0.32 * (k + 1), -10.4, dx0 - 0.32 * k, -8.6, L1, 1.0 - 0.95 / 3 * (k + 1))
    bx(mb, "steel", G["LOADING_DOCK_X"][0], -12.1, G["LOADING_DOCK_X"][1], -10.3, 1.0, 1.015)
    pipe_rail(mb, [(dx0, -8.6), (dx0, -8.0), (dx1, -8.0), (dx1, -12.05)], 1.0)
    pipe_rail(mb, [(dx0, -12.05), (dx0, -10.4)], 1.0)
    n = furnish(T, "studio", rect(x0 + 0.4, -7.4, x1 - 0.4, y1 - 0.4), L1, holes=[rect(24.9, -10.6, x1, -1.5)])
    for y in (-11.2, -9.0, -6.8):
        inst(T["shelf"], "hb", (x0 + 0.45, y), math.pi / 2, L1)
    # first-pass luminaires (5 clusters x 2) and their lights: r8 x -25 .. 7 step 8 -> 5 bays, y 0 / 12 -> -9.5 / -1.5
    xs = (10.5, 15.0, 19.5, 24.0, 28.5)
    k = 0
    for ob in fp("ARMS_HighBay_Luminaire_", "ARMS_Light_HighBay_"):
        m = r8m(ob)
        if ob.type == "MESH":
            lo, hi = r8box([ob])
            c = (lo + hi) / 2
        else:
            c = m.translation
        i = max(0, min(4, int(round((c.x + 25.0) / 8.0))))
        ob.matrix_world = Matrix.Translation((xs[i] - c.x, (-9.5 if c.y < 6.0 else -1.5) - c.y, -3.65)) @ m
        k += 1
    LOG.append("high bay: %d first-pass luminaires / lights re-hung" % k)
    # r8 stair pieces: flight + rail sheared up to the landing (z' = z + 0.436 (-2.94 - y), r8 frame), landing ->
    # inspection platform at 2.75 m on four posts
    def shear(ob):
        if "Landing" in ob.name:
            return Matrix()
        S = Matrix.Identity(4)
        S[2][1], S[2][3] = -0.436, 0.436 * -2.94
        return S
    grp = fp("ARMS_Stair_Flight", "ARMS_Stair_Landing", "ARMS_Stair_Railing")
    X = place(grp, (27.5, -6.0), z0=L1, pre=shear, tag="hb_platform")
    if X is not None:
        fx0, fx1 = 25.83, 29.03
        yb, yt, ntr = -2.275, -7.775, 14
        g, r = (yb - yt) / ntr, 2.4 / ntr
        for i in range(ntr - 1):                                  # treads on the sloped flight
            ztop = 0.35 + (i + 1) * r
            bx(mb, "steel", fx0, yb - (i + 1) * g, fx1, yb - i * g, ztop - 0.12, ztop)
        for (x, y) in ((25.95, -9.6), (28.95, -9.6), (25.95, -7.45), (28.95, -7.45)):
            beam(mb, "steel", (x, y, L1), (x, y, 2.45), w=0.15)
        pipe_rail(mb, [(fx0, -7.4), (fx0, -9.7), (fx1, -9.7)], 2.75)
        sloped_quad(mb, "steel", Vector((fx0, yb)), Vector((fx0, yt)), 0.35 + 0.95, 2.75 + 0.95, 0.05)
        for f in (0.0, 0.33, 0.66):
            yy = yb + (yt - yb) * f
            zz = 0.35 + 2.4 * f
            beam(mb, "steel", (fx0, yy, zz), (fx0, yy, zz + 0.98), w=0.05)
    LOG.append("high bay: %d studio bench sets" % n)


# ================================================================ r09 SE wing (L1, L2; the glass top floor W3 above)
def se_frames():
    W, Tp, Es = V2(G["SE_W"]), V2(G["SE_TIP"]), V2(G["E_SOUTH"])
    U1, U2 = (Tp - W).normalized(), (Es - Tp).normalized()
    return U1, U2, frame(W, U1), frame(Tp, U2)


def _lx(p, d, q, e):
    return V2(G["isect"](V2(p), V2(d), V2(q), V2(e)))


def _ul(A, B, y):
    """Distance along A-B to where it reaches height y in plan."""
    return (B - A).length * (A.y - y) / (A.y - B.y)


def se_wing(mb):
    """SE wing L1 / L2 (estimate after the Sensors 2020 fig. 4b plan and the facade rhythm): a room band along each
    exterior face (cross walls on the window piers), a corridor parallel to each face - they cross near the tip and meet
    the bar at the ESX corridor and the east lobby - the enclosed stair up to the glass top floor and two store rooms in
    the inner triangle; W3: open office round the stair opening."""
    T = G["T"]
    U1, U2, PSW, PSE = se_frames()
    sp = se_piece()
    X, yS, big = Vector((1.0, 0.0)), Vector((0.0, -12.5)), 200.0
    # r10: SW-side corridor between v 5.5 and 7.25 (its walls meet the SE face 0.17 / 0.18 m clear of the r10 windows)
    seo = cclip(sp, [PSW(-big, 7.25), PSW(big, 7.25), PSW(big, big), PSW(-big, big)])
    K1 = _lx(PSW(0, 7.25), U1, yS, X)
    K2 = _lx(PSE(0, 8.95), U2, yS, X)
    K3 = _lx(PSW(0, 7.25), U1, PSE(0, 8.95), U2)
    K4 = _lx(PSW(0, 7.25), U1, PSE(0, 6.75), U2)
    st = [V2(q) for q in G["SE_STAIR_HOLE"]]
    sx0, sy0, sx1, sy1 = st[0].x, st[0].y, st[2].x, st[2].y
    ew, pw = sx1 + 0.2, sy0 - 0.2
    xl = lambda y: K1.x + (K3.x - K1.x) * (K1.y - y) / (K1.y - K3.y)
    inner = [K1, K3, K2]
    room_a = cclip(rect(ew, -40.0, 100.0, -12.5), inner)
    room_b = cclip(rect(0.0, -40.0, 100.0, pw), inner)
    # r10 (RESEARCH ANSWER 8): SE-face rooms end at the east tower (u > pc[-1]), which is open to the east lobby
    pc = [7.3] + list(G.get("SE_CUTS_SE") or [12.86, 19.29, 22.5, 26.4])
    tw = cclip(sp, [PSE(pc[-1], -big), PSE(big, -big), PSE(big, big), PSE(pc[-1], big)])
    spc = cclip(sp, [PSE(-big, -big), PSE(pc[-1], -big), PSE(pc[-1], big), PSE(-big, big)])
    n = 0
    for z, zt, cz, top in ((L1, L2 - TH, CEIL[L1], L2 - TH), (L2, 11.85, CEIL[L2], 11.9)):
        n += rooms(mb, PSW, [3.3, 7.37, 11.06, 14.75, 18.44, 22.12, 26.5], 0.25, 5.5, z, zt, kind="office",
                   door_v=5.5, out=sp)
        n += rooms(mb, PSE, pc, 0.25, 6.75, z, zt, kind=("lab", "class", "office", None),
                   door_v=6.75, out=seo, door_at=2.0)
        iwall(mb, PSE(pc[-1], 0.25), PSE(pc[-1], 6.75), z, zt)   # r10: tower side of the last room
        iwall(mb, K1, K3, z, zt, doors=((_ul(K1, K3, (sy0 + sy1) / 2), 1.0),))
        iwall(mb, K4, PSW(27.0, 7.25), z, zt, poly=sp)
        iwall(mb, K3, K2, z, zt, doors=((_ul(K3, K2, -19.6), 1.0), (_ul(K3, K2, -15.2), 1.0)))
        iwall(mb, (xl(pw), pw), (ew, pw), z, zt, t=0.2, mat="cmu")
        iwall(mb, (ew, pw), (ew, -12.5), z, zt, t=0.2, mat="cmu")
        stair(mb, st[0], (1.0, 0.0), (0.0, 1.0), z, L2 if z == L1 else L3)
        if room_a:
            for y in (-13.8, -15.8):
                inst(T["shelf"], "store", (ew + 0.45, y), math.pi / 2, z)
        if room_b:
            for x in (55.5, 57.6):
                inst(T["shelf"], "store", (x, pw - 0.45), 0.0, z)
        ceiling(mb, spc, [st], cz, ax=U1, top=top, label="se_%d" % int(z))
        if tw:   # r10: east tower, lamps on the slab soffit
            ceiling(mb, tw, [], (L2 if z == L1 else L3) - TH, ax=U2, mat=None, label="tw_%d" % int(z))
    if len(G["TOP_FLOORS"]) > 1:
        o, hs = G["TOP_FLOORS"][1]
        ceiling(mb, o, [], 14.55, ax=U2, label="se_W3", lamp="lamp_dim")
        n += furnish(T, "office", o, L3, ax=U2, holes=[rect(sx0 - 1.2, sy0 - 1.2, sx1 + 1.2, sy1 + 1.2)], margin=0.8)
        hole_rails(mb, st, L3, (Vector((sx0, sy0 + 1.7)), Vector((sx0, sy1))))
    LOG.append("SE wing: %d furniture sets; inner triangle K1 (%.2f,%.2f) K3 (%.2f,%.2f) K2 (%.2f,%.2f)" % (
        n, K1.x, K1.y, K3.x, K3.y, K2.x, K2.y))



# ================================================================ r09 finish: roof soffit, blinds, fill lights; checks; entry point
def finish(mb):
    """Plaster soffit under the bar roof deck; window blinds (estimate: closed along the ARMS 1010 lounge strip, which
    is kept dark for projection; deterministic partial blinds on ~40 % of the bar's top-row windows); soft area fill
    in the atrium, NW lobby and high bay."""
    ceiling(mb, piece(G["BAR"]), [], ROOF_IN, mat="plaster", lamps=False, label="deck")
    if G.get("EE_TOWER"):   # r10: east tower top storey ceiling
        ceiling(mb, piece([V2(p) for p in G["EE_TOWER"]], [YL(-12.5)]), [], ROOF_IN, mat="plaster", label="deck_tw")
    U, V, O = G["U_W"], G["V_W"], V2(G["W_SB"])
    wo = wing_out()
    nc = npart = 0
    for k, (A, t, inw, u0, u1, za, zb, kind, ins) in enumerate(G["WINDOWS"]):
        if kind != "win":
            continue
        A2, t2, n2 = V2(A), V2(t), V2(inw)
        mid = A2 + t2 * ((u0 + u1) / 2) + n2 * (ins + 0.6)
        a, b = (mid - O).dot(U), (mid - O).dot(V)
        closed = 5.0 < a < 27.0 and b < 3.6 and inpoly(mid, wo)
        part = (not closed and 12.5 < za < 14.0 and zb - za < 3.6 and u1 - u0 < 4.0 and (k * 7 + 3) % 5 < 2
                and inpoly(mid, [V2(p) for p in G["BAR"]]))
        if not (closed or part):
            continue
        drop = (zb - za - 0.04) if closed else (zb - za) * (0.35 if k % 2 else 0.6)
        q0 = A2 + t2 * (u0 + 0.02) + n2 * (ins + 0.16)
        q1 = A2 + t2 * (u1 - 0.02) + n2 * (ins + 0.16)
        zl, zh = zb - 0.02 - drop, zb - 0.02
        mb.quad("blind", [Vector((q0.x, q0.y, zl)), Vector((q1.x, q1.y, zl)), Vector((q1.x, q1.y, zh)), Vector((q0.x, q0.y, zh))])
        mb.box("whitepanel", q0 - n2 * 0.03, t2, n2, u1 - u0 - 0.04, 0.06, zh - 0.05, zh)
        nc, npart = nc + closed, npart + part
    LOG.append("blinds: %d closed, %d part-lowered" % (nc, npart))
    fills = (((-40.0, -6.0, 13.2), 6.0, 1500.0), ((-33.0, -6.0, 13.2), 6.0, 1500.0), ((-26.5, -6.0, 13.2), 6.0, 1500.0),
             ((-62.5, 11.0, 13.5), 4.0, 900.0), ((-61.0, 6.0, 13.5), 4.0, 900.0), ((19.0, -5.5, 10.6), 8.0, 1200.0))
    for k, (p, size, w) in enumerate(fills):
        ld = bpy.data.lights.new("ARMS_SP_Int_Fill_%d" % k, "AREA")
        ld.energy, ld.size, ld.color = w, size, (1.0, 0.96, 0.9)
        ob = bpy.data.objects.new("ARMS_SP_Int_Fill_%d" % k, ld)
        ob.location = p
        bpy.data.collections[G["COLL"]].objects.link(ob)
        ob.parent = ROOT


FLOOR_BANDS = ((5.7, 6.1), (11.7, 12.1))   # opaque floor-line transoms on every tall glazed wall (exterior builder)


def window_check():
    """No floor slab or ceiling may cross a glazed opening: sample 0.6 m inside each window at five points along it.
    A slab or ceiling whose whole depth sits behind one of the opaque floor-line transoms of a tall glazed wall
    (east entrance bay, north curtain wall, south curtain wall, glazed west end and wing bays; all > 8 m tall) is
    hidden from outside, the way a curtain-wall spandrel hides a slab edge; those are counted separately."""
    bad, hidden = [], 0
    for (A, t, inw, u0, u1, za, zb, kind, ins) in G["WINDOWS"]:
        if kind != "win":
            continue
        A2, t2, n2 = V2(A), V2(t), V2(inw)
        for (O, H, zs, th, lab) in SLABS:
            if lab.startswith("deck") or zs < za + 0.05 or zs - th > zb - 0.05:
                continue
            for f in (0.1, 0.3, 0.5, 0.7, 0.9):
                p = A2 + t2 * (u0 + (u1 - u0) * f) + n2 * (ins + 0.6)
                if inpoly(p, O, H):
                    if zb - za > 8.0 and any(b0 - 0.01 <= zs - th and zs <= b1 + 0.01 for b0, b1 in FLOOR_BANDS):
                        hidden += 1
                    else:
                        bad.append("%s z %.2f / window z %.2f-%.2f at (%.1f, %.1f)" % (lab, zs, za, zb, p.x, p.y))
                    break
    LOG.append("window check: %d slab or ceiling crossings; %d slab edges hidden behind floor-line transoms"
               % (len(bad), hidden))
    LOG.extend("  " + s for s in bad[:15])
    return bad


def smooth_sharp(me, deg=40.0):
    """Smooth shading split at edges sharper than deg: drop the generic 'sharp_face' attribute (absent = smooth) and
    write 'sharp_edge' from the face angles (Blender 4.1+ attribute API). Returns the number of sharp edges."""
    if "sharp_face" in me.attributes:
        me.attributes.remove(me.attributes["sharp_face"])
    nrm = {}
    for p in me.polygons:
        for k in p.edge_keys:
            nrm.setdefault(k, []).append(p.normal.copy())
    lim = math.radians(deg)
    flags = [len(nrm.get(e.key, ())) != 2 or nrm[e.key][0].angle(nrm[e.key][1], 0.0) > lim for e in me.edges]
    sh = me.attributes.get("sharp_edge") or me.attributes.new("sharp_edge", "BOOLEAN", "EDGE")
    sh.data.foreach_set("value", flags)
    me.update()
    return sum(flags)


# int3: first-pass furniture boxes get real shapes in place. Parts are (u0, u1, v0, v1, w0, w1, slot) in the object's
# own local bounding box: u along x, v along y with v = 1 the side the piece faces, w up; slot 0 = the first-pass
# finish, slot 1 = black. Each part list spans the whole box, so local bounds (and r8box) stay the same on re-runs.
CHAIR = ((0, 1, 0.05, 1, 0.50, 0.58, 0), (0, 1, 0, 0.12, 0.58, 1, 0),                 # seat, back
         (0.42, 0.58, 0.45, 0.61, 0.04, 0.50, 1), (0.2, 0.8, 0.25, 0.85, 0, 0.04, 1))   # post, base
SOFA = ((0, 1, 0, 1, 0, 0.55, 0), (0, 1, 0, 0.25, 0.55, 1, 0),                         # seat block, back
        (0, 0.1, 0.25, 1, 0.55, 0.75, 0), (0.9, 1, 0.25, 1, 0.55, 0.75, 0))             # arms
SCREEN = ((0, 1, 0, 0.5, 0, 1, 1), (0.03, 0.97, 0.5, 1, 0.04, 0.96, 0))                # black frame, panel in front
BOX_FACES = ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (3, 0, 4, 7), (1, 2, 6, 5))


def reshape(ob, parts, flip):
    """Rebuild one first-pass box mesh as the given parts inside its local bounds (flip: the piece faces local -y)."""
    me = ob.data
    co = [v.co.copy() for v in me.vertices]
    lo = Vector([min(c[i] for c in co) for i in range(3)])
    hi = Vector([max(c[i] for c in co) for i in range(3)])
    d = hi - lo
    names = [m.name if m else "" for m in me.materials]
    if M["chair"].name not in names:
        me.materials.append(M["chair"])
        names.append(M["chair"].name)
    slot = (0, names.index(M["chair"].name))
    verts, faces, mats = [], [], []
    for (u0, u1, v0, v1, w0, w1, s) in parts:
        xs = sorted((lo.x + u0 * d.x, lo.x + u1 * d.x))
        ys = sorted((hi.y - v0 * d.y, hi.y - v1 * d.y) if flip else (lo.y + v0 * d.y, lo.y + v1 * d.y))
        zs = (lo.z + w0 * d.z, lo.z + w1 * d.z)
        b = len(verts)
        verts += [(xs[1 if i in (1, 2) else 0], ys[1 if i > 1 else 0], zs[k]) for k in (0, 1) for i in range(4)]
        faces += [tuple(b + j for j in f) for f in BOX_FACES]
        mats += [slot[s]] * 6
    me.clear_geometry()
    me.from_pydata(verts, [], faces)
    me.polygons.foreach_set("material_index", mats)
    me.update()
    return d


def reshape_fp():
    """Lecture-hall and study chairs (seat, back, black post and base), lounge sofas (seat block, back, arms) and the
    ARMS 1010 projection screens (black frame round the first-pass white panel) rebuilt inside their first-pass
    boxes; objects keep names, poses, materials and local bounds. A mesh shared by pieces facing opposite ways is
    copied first. Re-runs rebuild the same geometry from the same bounds."""
    jobs = ((("ARMS_Aud1010_Chair_", "ARMS_Chair_S_"), CHAIR, False), (("ARMS_Chair_N_",), CHAIR, True),
            (("ARMS_Lounge_Sofa_",), SOFA, False), (("ARMS_Aud1010_Screen_",), SCREEN, True))
    done, n, skip, dims = {}, 0, [], {}
    for pre, parts, flip in jobs:
        for ob in sorted(fp(*pre), key=lambda o: o.name):
            if ob.type != "MESH" or len(ob.data.vertices) not in (8, 8 * len(parts)):
                skip.append(ob.name)
                continue
            key = (pre[0], flip)
            if done.get(ob.data.name, key) != key:
                ob.data = ob.data.copy()
            if ob.data.name not in done:
                d = reshape(ob, parts, flip)
                done[ob.data.name] = key
                tag = next(p for p in pre if ob.name.startswith(p))
                dims.setdefault(tag, "%s %.2f x %.2f x %.2f" % (ob.name, d.x, d.y, d.z))
            n += 1
    LOG.append("furniture reshaped in place: %d objects on %d meshes; skipped %d %s; boxes: %s" % (
        n, len(done), len(skip), skip[:4], "; ".join(dims.values())))


def run(G_in, MM, root, mb):
    """Build the whole interior into the shared MB, one object per material and stage; first-pass objects re-placed."""
    global ROOT, M
    import traceback
    G.update(G_in)
    print("ARMS_INT release", RELEASE, __file__)
    ROOT, M = root, MM
    M["fpterr"] = bpy.data.materials.get("ARMS_Terrazzo_Cream") or M["terrazzo"]
    M["spandrel"] = _mat("ARMS_SP_Int_Spandrel", (0.08, 0.08, 0.09), 0.5)[0]
    G["T"] = make_templates()
    del SLABS[:], INST[:], LOG[:]
    errs = []

    def stage(name, *fns):
        for f in fns:
            try:
                f()
            except Exception:
                errs.append(name)
                print("ARMS_INT_ERROR", name)
                traceback.print_exc()
        mb.build(name, M, root)

    stage("ARMS_SP_Int_Floors", lambda: floors(mb))
    stage("ARMS_SP_Int_Bar", *[(lambda z=z: (bar_level(mb, z), bar_ceilings(mb, z))) for z in (L1, L2, L3)])
    stage("ARMS_SP_Int_Atrium", lambda: atrium(mb), lambda: place_atrium_fp(mb))
    stage("ARMS_SP_Int_Lobby", lambda: nw_lobby(mb), place_lobby_fp)
    stage("ARMS_SP_Int_NWEntry", lambda: soft("nw_vestibule", lambda: nw_vestibule(mb)),
          lambda: soft("x37b", lambda: x37b(mb)))
    stage("ARMS_SP_Int_Wing", lambda: west_wing(mb))
    stage("ARMS_SP_Int_HighBay", lambda: high_bay(mb))
    stage("ARMS_SP_Int_SE", lambda: se_wing(mb))
    stage("ARMS_SP_Int_Finish", lambda: finish(mb), reshape_fp)
    try:
        window_check()
    except Exception:
        errs.append("window_check")
        traceback.print_exc()
    LOG.append("furniture instances: %d; slabs/ceilings checked: %d" % (len(INST), len(SLABS)))
    for s in LOG:
        print("ARMS_INT", s)
    if errs:
        raise RuntimeError("ARMS interior stages failed: %s" % ", ".join(errs))

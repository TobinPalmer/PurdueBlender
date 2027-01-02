"""Raise the Chi Psi lodge onto its front terrace, as in the chapter's 2024 photo.

Run once on the saved library:
  blender -b modular/buildings/chi_psi.blend --python modular/buildings/raise_chi_psi_terrace.py

Rise (1.6 m), flight split and bank slopes are estimated from one frontal photo.
"""
import bmesh
import bpy
from mathutils import Vector

H = 1.6
R = Vector((-0.534, -0.846, 0))  # viewer's right when facing the front
N = Vector((-0.846, 0.534, 0))   # out of the front facade
R.normalize(); N.normalize()
Z = Vector((0, 0, 1))
col = bpy.data.collections["Asset_chi_psi"]
assert "ChiPsi_Site_Terrace" not in bpy.data.objects, "already raised"


def uvz(p):
    return p.dot(R), p.dot(N), p.z


def P(u, v, z):
    return R * u + N * v + Z * z


def drop_islands(name, test):
    o = bpy.data.objects[name]
    bm = bmesh.new(); bm.from_mesh(o.data)
    seen, doomed = set(), []
    for start in bm.verts:
        if start in seen:
            continue
        stack, isl = [start], []
        seen.add(start)
        while stack:
            x = stack.pop(); isl.append(x)
            for e in x.link_edges:
                y = e.other_vert(x)
                if y not in seen:
                    seen.add(y); stack.append(y)
        pts = [uvz(o.matrix_world @ x.co) for x in isl]
        lo = [min(c) for c in zip(*pts)]; hi = [max(c) for c in zip(*pts)]
        if test(lo, hi):
            doomed += isl
    n = len(doomed)
    bmesh.ops.delete(bm, geom=doomed, context="VERTS")
    bm.to_mesh(o.data); bm.free()
    return n


# Old four-step stoop and its rails.
print("old steps verts", drop_islands("ChiPsi_Foundations_Slabs_Patio",
      lambda lo, hi: lo[1] > 11.4 and lo[0] > -8.3 and hi[0] < -3.7))
print("old rail verts", drop_islands("ChiPsi_Exterior_Portico_Trim_Signage",
      lambda lo, hi: lo[1] > 11.3 and lo[0] > -7.6 and hi[0] < -4.3 and hi[2] < 1.5))

# Extent of everything that sits on the ground, so the terrace carries it.
ground = [uvz(o.matrix_world @ v.co) for o in col.all_objects if o.type == "MESH" for v in o.data.vertices]
ground = [p for p in ground if p[2] < 1.0]
u0 = min(p[0] for p in ground) - 0.3
u1 = max(p[0] for p in ground) + 0.3
v0 = min(p[1] for p in ground) - 0.3
v1 = 11.47  # top of the entry stair
assert max(p[1] for p in ground) <= v1 + 0.01
print("terrace top", u0, u1, v0, v1)

for o in list(col.all_objects):
    if o.parent is None:
        o.location.z += H


def material(name, rgb, rough=0.95):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = rough
    noise = nt.nodes.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 9
    coord = nt.nodes.new("ShaderNodeNewGeometry")
    nt.links.new(coord.outputs["Position"], noise.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[0].color = (*[c * 0.7 for c in rgb], 1)
    ramp.color_ramp.elements[1].position = 0.65
    ramp.color_ramp.elements[1].color = (*rgb, 1)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    m.diffuse_color = (*rgb, 1)
    return m


concrete = bpy.data.materials["ChiPsi_Concrete_Walk"]
steel = bpy.data.materials["ChiPsi_Stainless_Steel"]
mulch = material("ChiPsi_Bank_Mulch", (0.30, 0.12, 0.045))
grass = material("ChiPsi_Bank_Grass", (0.07, 0.16, 0.025))


def mesh(name, verts, faces, mats, slots):
    me = bpy.data.meshes.new(name)
    me.from_pydata([P(*v) for v in verts], [], faces)
    for m in mats:
        me.materials.append(m)
    for poly, s in zip(me.polygons, slots):
        poly.material_index = s
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); col.objects.link(o)
    return o


def prism(name, quad_bottom, quad_top, mats, slots):
    v = quad_bottom + quad_top
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return mesh(name, v, f, mats, slots)


def box(name, ua, ub, va, vb, za, zb, m):
    q = [(ua, va), (ub, va), (ub, vb), (ua, vb)]
    return prism(name, [(u, v, za) for u, v in q], [(u, v, zb) for u, v in q], [m], [0] * 6)


# Terrace: a core with sloped sides and back, then a front bank either side of the stair.
RUN, FRONT = 2.2, 2.9
prism("ChiPsi_Site_Terrace",
      [(u0 - RUN, v0 - RUN, 0), (u1 + RUN, v0 - RUN, 0), (u1 + RUN, v1, 0), (u0 - RUN, v1, 0)],
      [(u0, v0, H), (u1, v0, H), (u1, v1, H), (u0, v1, H)],
      [grass], [0] * 6)


def bank(name, ua, ub, ua_low, ub_low, m):
    return prism(name,
                 [(ua_low, v1, 0), (ub_low, v1, 0), (ub_low, v1 + FRONT, 0), (ua_low, v1 + FRONT, 0)],
                 [(ua, v1, H), (ub, v1, H), (ub, v1 + 0.01, H), (ua, v1 + 0.01, H)],
                 [m], [0] * 6)


SL, SR = -8.1, -3.8
bank("ChiPsi_Site_Bank_Left", u0, SL, u0 - RUN, SL, mulch)
bank("ChiPsi_Site_Bank_Right_Mulch", SR, 0.6, SR, 0.6, mulch)
bank("ChiPsi_Site_Bank_Right_Grass", 0.6, u1, 0.6, u1 + RUN, grass)

# Stair: two flights of six risers with a mid landing.
riser, tread, landing = H / 12 + 0.48 / 12, 0.30, 1.2
top = H + 0.48
flights = []
v, z = v1, top
for f in range(2):
    start_v, start_z = v, z
    for i in range(5):
        z -= riser
        box(f"ChiPsi_Site_Step_{f}{i}", SL, SR, v, v + tread, 0, z, concrete)
        v += tread
    z -= riser
    flights.append((start_v, start_z, v, z))
    if f == 0:
        box("ChiPsi_Site_Landing", SL, SR, v, v + landing, 0, z, concrete)
        v += landing
assert abs(z) < 1e-6
print("stair ends at v", v, "riser", riser)


def beam(name, a, b, r):
    a, b = Vector(a), Vector(b)  # (u, v, z)
    d = P(*b) - P(*a)
    side = d.cross(Z)
    side = side.normalized() if side.length > 1e-4 else R.copy()
    up = side.cross(d).normalized()
    pts = [p + side * sx * r + up * sy * r for p in (P(*a), P(*b)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    faces = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    me = bpy.data.meshes.new(name); me.from_pydata(pts, [], faces); me.materials.append(steel)
    o = bpy.data.objects.new(name, me); col.objects.link(o)


for k, u in enumerate((SL + 0.15, (SL + SR) / 2, SR - 0.15)):
    for f, (va, za, vb, zb) in enumerate(flights):
        # za is the level at the head of the flight, zb at its foot
        head, foot = (u, va - 0.05, za + 0.92), (u, vb + 0.1, zb + 0.92)
        beam(f"ChiPsi_Site_Rail_{k}{f}", head, foot, 0.028)
        beam(f"ChiPsi_Site_Post_{k}{f}a", (u, va - 0.05, za - 0.02), head, 0.025)
        beam(f"ChiPsi_Site_Post_{k}{f}b", (u, vb + 0.1, zb - 0.02), foot, 0.025)

bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath, compress=True)

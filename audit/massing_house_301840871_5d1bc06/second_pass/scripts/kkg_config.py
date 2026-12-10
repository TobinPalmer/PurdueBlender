"""Shared constants, world-coordinate plan geometry, and BMesh primitives for Rank 92: Kappa Kappa Gamma."""
import math
import bmesh
import bpy
from mathutils import Vector

# Manifest & World-Coordinate Contract (kind = massing, exact Purdue GIS FID 782)
ASSET_ID = "massing_house_301840871_5d1bc06"
SCENE_NAME = "Building_massing_house_301840871_5d1bc06"
COLL_NAME = "Asset_massing_house_301840871_5d1bc06"
ROOT_NAME = "AssetRoot_massing_house_301840871_5d1bc06"

# Exact 12-vertex U-plan wing envelopes (strictly matching FID 782 within 0.04 m, 0.11° cardinal!)
# North Wing: X=[-402.45, -379.75], Y=[71.85, 82.88] (w/ NE courtyard step X=[-390.98, -388.84], Y=[71.85, 75.05])
# Central Spine: X=[-402.45, -390.98], Y=[54.98, 75.05]
# South Wing: X=[-403.78, -384.72], Y=[43.72, 54.98]
NW_X0, NW_X1, NW_Y0, NW_Y1 = -402.45, -379.75, 71.85, 82.88
NOTCH_X0, NOTCH_X1, NOTCH_Y0, NOTCH_Y1 = -390.98, -388.84, 71.85, 75.05
CS_X0, CS_X1, CS_Y0, CS_Y1 = -402.45, -390.98, 54.98, 75.05
SW_X0, SW_X1, SW_Y0, SW_Y1 = -403.78, -384.72, 43.72, 54.98

# Wall thickness (32 cm exterior Rostone + interior plaster separation so ZERO exterior stone shows indoors!)
EXT_T = 0.32
INT_T = 0.14

# Vertical Datum (100% LiDAR-verified: eave ~7.2 m, mansard flat deck 10.90 m, chimneys 12.40 m)
Z_GRADE = 0.00
Z_F1 = 0.60
Z_F1_CEIL = 3.85
Z_F2 = 4.10
Z_F2_CEIL = 7.10
Z_EAVE = 7.22
Z_F3 = 7.35
Z_F3_CEIL = 10.55
Z_ROOF = 10.90
Z_CHIM = 12.40
MANSARD_SETBACK = 1.65  # ~65.4 deg French mansard slope over 3.60 m rise (7.30 -> 10.90)

# Strictly within-manifest permanent site bounds (X=[-404.15, -379.40], Y=[43.35, 83.25])
SITE_X0, SITE_X1 = -404.12, -379.42
SITE_Y0, SITE_Y1 = 43.38, 83.22

# Entry Portal Y-center on Central Spine East Courtyard wall (matches photo bay 4!)
ENTRY_Y = 66.20


def bm_box(bm, x0, x1, y0, y1, z0, z1, mat_idx=0, cap_bot=True, cap_top=True):
    """Axis-aligned box with clean outward normals and per-face box UVs."""
    if x1 <= x0 + 1e-5 or y1 <= y0 + 1e-5 or z1 <= z0 + 1e-5:
        return []
    v = [
        bm.verts.new((x0, y0, z0)), bm.verts.new((x1, y0, z0)),
        bm.verts.new((x1, y1, z0)), bm.verts.new((x0, y1, z0)),
        bm.verts.new((x0, y0, z1)), bm.verts.new((x1, y0, z1)),
        bm.verts.new((x1, y1, z1)), bm.verts.new((x0, y1, z1)),
    ]
    defs = [
        (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7),
    ]
    if cap_bot:
        defs.append((3, 2, 1, 0))
    if cap_top:
        defs.append((4, 5, 6, 7))
    faces = []
    for idxs in defs:
        f = bm.faces.new([v[i] for i in idxs])
        f.material_index = mat_idx
        faces.append(f)
    return faces


def bm_cyl(bm, cx, cy, z0, z1, r0, r1=None, segs=16, mat_idx=0, cap_bot=True, cap_top=True):
    """Vertical cylinder / frustum with clean outward normals."""
    if r1 is None:
        r1 = r0
    bot = [bm.verts.new((cx + r0 * math.cos(2 * math.pi * i / segs),
                         cy + r0 * math.sin(2 * math.pi * i / segs), z0)) for i in range(segs)]
    top = [bm.verts.new((cx + r1 * math.cos(2 * math.pi * i / segs),
                         cy + r1 * math.sin(2 * math.pi * i / segs), z1)) for i in range(segs)]
    faces = []
    for i in range(segs):
        j = (i + 1) % segs
        f = bm.faces.new([bot[i], bot[j], top[j], top[i]])
        f.material_index = mat_idx
        f.smooth = True
        faces.append(f)
    if cap_bot and r0 > 1e-4:
        fb = bm.faces.new(list(reversed(bot)))
        fb.material_index = mat_idx
        faces.append(fb)
    if cap_top and r1 > 1e-4:
        ft = bm.faces.new(top)
        ft.material_index = mat_idx
        faces.append(ft)
    return faces


def bm_prism_z(bm, pts_xy, z0, z1, mat_idx=0, cap_bot=True, cap_top=True):
    """Extrude CCW 2D polygon along Z."""
    n = len(pts_xy)
    bot = [bm.verts.new((x, y, z0)) for x, y in pts_xy]
    top = [bm.verts.new((x, y, z1)) for x, y in pts_xy]
    faces = []
    for i in range(n):
        j = (i + 1) % n
        f = bm.faces.new([bot[i], bot[j], top[j], top[i]])
        f.material_index = mat_idx
        faces.append(f)
    if cap_bot:
        fb = bm.faces.new(list(reversed(bot)))
        fb.material_index = mat_idx
        faces.append(fb)
    if cap_top:
        ft = bm.faces.new(top)
        ft.material_index = mat_idx
        faces.append(ft)
    return faces


def bm_uv_quad(bm, p0, p1, p2, p3, mat_idx=0, uv_layer=None):
    """Single UV-mapped quad (p0=BL, p1=BR, p2=TR, p3=TL facing viewer)."""
    vs = [bm.verts.new(p) for p in (p0, p1, p2, p3)]
    f = bm.faces.new(vs)
    f.material_index = mat_idx
    if uv_layer is not None:
        uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
        for loop, uv in zip(f.loops, uvs):
            loop[uv_layer].uv = uv
    return f


def bm_wall_with_openings(bm, axis, fixed_c, t_lo, t_hi, s0, s1, z0, z1, openings, mat_idx=0):
    """Build a crisp solid wall along 'x' (fixed Y) or 'y' (fixed X) punched with clean rectangular openings.
    openings: list of (os0, os1, oz0, oz1) strictly within [s0, s1] x [z0, z1].
    """
    # Collect unique sorted cut coordinates along S and Z
    scuts = sorted({round(s0, 4), round(s1, 4)} | {round(max(s0, min(s1, v)), 4) for o in openings for v in (o[0], o[1])})
    zcuts = sorted({round(z0, 4), round(z1, 4)} | {round(max(z0, min(z1, v)), 4) for o in openings for v in (o[2], o[3])})
    for i in range(len(scuts) - 1):
        sa, sb = scuts[i], scuts[i + 1]
        if sb - sa < 1e-4:
            continue
        sm = 0.5 * (sa + sb)
        # Merge contiguous solid Z segments in this S-strip to minimize face count!
        z_runs = []
        for j in range(len(zcuts) - 1):
            za, zb = zcuts[j], zcuts[j + 1]
            if zb - za < 1e-4:
                continue
            zm = 0.5 * (za + zb)
            in_open = any(o[0] < sm < o[1] and o[2] < zm < o[3] for o in openings)
            if not in_open:
                if z_runs and abs(z_runs[-1][1] - za) < 1e-4:
                    z_runs[-1] = (z_runs[-1][0], zb)
                else:
                    z_runs.append((za, zb))
        for za, zb in z_runs:
            if axis == "x":
                bm_box(bm, sa, sb, fixed_c + t_lo, fixed_c + t_hi, za, zb, mat_idx)
            else:
                bm_box(bm, fixed_c + t_lo, fixed_c + t_hi, sa, sb, za, zb, mat_idx)


def assign_box_uvs(bm, scale=0.5):
    """Assign clean world-space triplanar box UVs to faces that do not already have explicit [0..1] UVs."""
    uv_layer = bm.loops.layers.uv.verify()
    for f in bm.faces:
        # Skip faces already mapped to full [0..1] image quad (e.g., signage/art/rugs)
        if len(f.loops) == 4:
            uvs = [l[uv_layer].uv for l in f.loops]
            if any(abs(u.x - 1.0) < 1e-3 and abs(u.y - 1.0) < 1e-3 for u in uvs) and any(abs(u.x) < 1e-3 and abs(u.y) < 1e-3 for u in uvs):
                continue
        n = f.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for loop in f.loops:
            co = loop.vert.co
            if az >= ax and az >= ay:
                loop[uv_layer].uv = (co.x * scale, co.y * scale)
            elif ax >= ay:
                loop[uv_layer].uv = (co.y * scale, co.z * scale)
            else:
                loop[uv_layer].uv = (co.x * scale, co.z * scale)


def finish_mesh(bm, name, mats, coll, root, uv_scale=0.5):
    """Finalize BMesh -> clean Blender object parented under AssetRoot."""
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    assign_box_uvs(bm, scale=uv_scale)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    obj = bpy.data.objects.new(name, me)
    coll.objects.link(obj)
    obj.parent = root
    return obj


def add_area_light(name, loc, target, energy, size_x, size_y, color, coll, root):
    """Create a native Cycles AREA light 100% invisible to camera, glossy, and transmission rays!"""
    ldata = bpy.data.lights.new(name=name, type="AREA")
    ldata.shape = "RECTANGLE"
    ldata.size = size_x
    ldata.size_y = size_y
    ldata.energy = energy
    ldata.color = color
    lobj = bpy.data.objects.new(name, ldata)
    lobj.location = Vector(loc)
    direction = Vector(target) - Vector(loc)
    if direction.length > 1e-4:
        lobj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    lobj.visible_camera = False
    lobj.visible_glossy = False
    lobj.visible_transmission = False
    coll.objects.link(lobj)
    lobj.parent = root
    return lobj

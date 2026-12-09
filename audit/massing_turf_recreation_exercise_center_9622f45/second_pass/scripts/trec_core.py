"""Core geometry helpers, coordinate transforms, and native light utilities for Rank 167 TREC."""
import math
import bpy
import bmesh
from mathutils import Vector, Matrix

ASSET_ID = "massing_turf_recreation_exercise_center_9622f45"
SCENE_NAME = f"Building_{ASSET_ID}"
COL_NAME = f"Asset_{ASSET_ID}"

# Verified Purdue GIS OID 312 campus world transform
CX_W, CY_W = -898.7814, 122.5062
YAW_RAD = math.radians(-1.44609)
COS_Y, SIN_Y = math.cos(YAW_RAD), math.sin(YAW_RAD)

# Exact orthogonal local building envelope (u = East, v = North)
U_MIN, U_MAX = -21.498, 21.560
V_MIN, V_MAX = -36.880, 36.882

# Verified LiDAR & architectural datums (roof + ridge cap peaks at 14.48 m <= 14.51 m)
Z_GRADE = 0.00
Z_L1 = 0.15
Z_BRICK_CAP_BOT = 3.58
Z_BRICK_TOP = 3.85
Z_CANOPY_BOT = 3.55
Z_CANOPY_TOP = 4.05
Z_L2 = 4.25
Z_CLER_BOT = 7.35
Z_CLER_TOP = 8.95
Z_EAVE = 9.35
Z_RIDGE = 14.26

# 8 structural portal bays along N-S length
BAY_VS = [-36.30, -28.00, -19.40, -10.80, -2.20, 6.40, 15.00, 24.20, 36.30]


def tw(u, v, z):
    """Transform local TREC (u=East, v=North, z=Up) to world campus coordinates."""
    return Vector((CX_W + u * COS_Y - v * SIN_Y, CY_W + u * SIN_Y + v * COS_Y, z))


def roof_z(u):
    """Symmetric 3:12 gable roof underside elevation at lateral offset u."""
    half_w = 21.560
    slope = (Z_RIDGE - Z_EAVE) / half_w
    return Z_RIDGE - slope * abs(u)


def make_obj(name, col, bm, mats):
    """Finalize a bmesh into a Blender Mesh object linked only to col."""
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    for m in mats:
        mesh.materials.append(m)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    col.objects.link(obj)
    return obj


class MeshBuilder:
    """Clean bmesh builder in local TREC (u, v, z) space with exact box/planar UVs."""

    def __init__(self, name, col):
        self.name = name
        self.col = col
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.mats = []
        self.mat_idx = {}

    def _mi(self, mat):
        if mat.name not in self.mat_idx:
            self.mat_idx[mat.name] = len(self.mats)
            self.mats.append(mat)
        return self.mat_idx[mat.name]

    def _assign_box_uv(self, face, uv_scale=1.0):
        n = face.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for lp in face.loops:
            co = lp.vert.co
            dx, dy = co.x - CX_W, co.y - CY_W
            lu = dx * COS_Y + dy * SIN_Y
            lv = -dx * SIN_Y + dy * COS_Y
            lz = co.z
            if az >= ax and az >= ay:
                lp[self.uv_layer].uv = (lu * uv_scale, lv * uv_scale)
            elif ax >= ay:
                lp[self.uv_layer].uv = (lv * uv_scale, lz * uv_scale)
            else:
                lp[self.uv_layer].uv = (lu * uv_scale, lz * uv_scale)

    def add_quad(self, p0, p1, p2, p3, mat, uv_rect=None, uv_scale=1.0):
        """Add a single quad in local (u, v, z) coordinates."""
        vs = [self.bm.verts.new(tw(*p)) for p in (p0, p1, p2, p3)]
        f = self.bm.faces.new(vs)
        f.material_index = self._mi(mat)
        if uv_rect is not None:
            u0, v0, u1, v1 = uv_rect
            uvs = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
            for lp, uv in zip(f.loops, uvs):
                lp[self.uv_layer].uv = uv
        else:
            f.normal_update()
            self._assign_box_uv(f, uv_scale)
        return f

    def add_poly(self, pts_uvz, mat, uv_scale=1.0):
        """Add an arbitrary polygon in local (u, v, z) coordinates."""
        vs = [self.bm.verts.new(tw(*p)) for p in pts_uvz]
        f = self.bm.faces.new(vs)
        f.material_index = self._mi(mat)
        f.normal_update()
        self._assign_box_uv(f, uv_scale)
        return f

    def add_box(self, u0, u1, v0, v1, z0, z1, mat, uv_scale=1.0, skip_faces=()):
        """Add an axis-aligned box in local (u, v, z) coordinates with outward normals."""
        if u1 <= u0 + 1e-6 or v1 <= v0 + 1e-6 or z1 <= z0 + 1e-6:
            return
        mi = self._mi(mat)
        c = [
            self.bm.verts.new(tw(u0, v0, z0)),
            self.bm.verts.new(tw(u1, v0, z0)),
            self.bm.verts.new(tw(u1, v1, z0)),
            self.bm.verts.new(tw(u0, v1, z0)),
            self.bm.verts.new(tw(u0, v0, z1)),
            self.bm.verts.new(tw(u1, v0, z1)),
            self.bm.verts.new(tw(u1, v1, z1)),
            self.bm.verts.new(tw(u0, v1, z1)),
        ]
        face_defs = [
            ("z-", (0, 3, 2, 1)),
            ("z+", (4, 5, 6, 7)),
            ("v-", (0, 1, 5, 4)),
            ("v+", (2, 3, 7, 6)),
            ("u-", (3, 0, 4, 7)),
            ("u+", (1, 2, 6, 5)),
        ]
        for key, idxs in face_defs:
            if key in skip_faces:
                continue
            f = self.bm.faces.new([c[i] for i in idxs])
            f.material_index = mi
            f.normal_update()
            self._assign_box_uv(f, uv_scale)

    def add_gable_prism_v(self, u0, u1, v0, v1, z_bot, z_top_fn, mat, uv_scale=1.0, split_u0=True):
        """Extrude a vertical gable wall/panel between v0 and v1 whose top follows z_top_fn(u)."""
        if u1 <= u0 + 1e-6 or v1 <= v0 + 1e-6:
            return
        if split_u0 and u0 < -1e-4 and u1 > 1e-4:
            self.add_gable_prism_v(u0, 0.0, v0, v1, z_bot, z_top_fn, mat, uv_scale, split_u0=False)
            self.add_gable_prism_v(0.0, u1, v0, v1, z_bot, z_top_fn, mat, uv_scale, split_u0=False)
            return
        za, zb = z_top_fn(u0), z_top_fn(u1)
        if za <= z_bot + 1e-5 and zb <= z_bot + 1e-5:
            return
        mi = self._mi(mat)
        c = [
            self.bm.verts.new(tw(u0, v0, z_bot)),
            self.bm.verts.new(tw(u1, v0, z_bot)),
            self.bm.verts.new(tw(u1, v1, z_bot)),
            self.bm.verts.new(tw(u0, v1, z_bot)),
            self.bm.verts.new(tw(u0, v0, za)),
            self.bm.verts.new(tw(u1, v0, zb)),
            self.bm.verts.new(tw(u1, v1, zb)),
            self.bm.verts.new(tw(u0, v1, za)),
        ]
        for idxs in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (3, 0, 4, 7), (1, 2, 6, 5)):
            f = self.bm.faces.new([c[i] for i in idxs])
            f.material_index = mi
            f.normal_update()
            self._assign_box_uv(f, uv_scale)

    def add_sloped_slab(self, u0, u1, v0, v1, z0_a, z0_b, thick, mat, uv_scale=1.0):
        """Add a sloped rectangular prism from (u0, z0_a) to (u1, z0_b) extruded vertically by thick."""
        mi = self._mi(mat)
        c = [
            self.bm.verts.new(tw(u0, v0, z0_a)),
            self.bm.verts.new(tw(u1, v0, z0_b)),
            self.bm.verts.new(tw(u1, v1, z0_b)),
            self.bm.verts.new(tw(u0, v1, z0_a)),
            self.bm.verts.new(tw(u0, v0, z0_a + thick)),
            self.bm.verts.new(tw(u1, v0, z0_b + thick)),
            self.bm.verts.new(tw(u1, v1, z0_b + thick)),
            self.bm.verts.new(tw(u0, v1, z0_a + thick)),
        ]
        for idxs in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (3, 0, 4, 7), (1, 2, 6, 5)):
            f = self.bm.faces.new([c[i] for i in idxs])
            f.material_index = mi
            f.normal_update()
            self._assign_box_uv(f, uv_scale)

    def add_cyl(self, uc, vc, z0, z1, r, mat, segs=12):
        """Vertical cylinder in local (u, v, z) space."""
        self.add_cyl_axis((uc, vc, z0), (uc, vc, z1), r, mat, segs=segs)

    def add_cyl_axis(self, p0, p1, r, mat, segs=10):
        """Cylinder along arbitrary segment from p0 to p1 in local (u, v, z) space."""
        a, b = Vector(p0), Vector(p1)
        axis = b - a
        length = axis.length
        if length < 1e-5 or r < 1e-5:
            return
        ez = axis.normalized()
        up = Vector((0, 0, 1)) if abs(ez.z) < 0.9 else Vector((1, 0, 0))
        ex = ez.cross(up).normalized()
        ey = ez.cross(ex).normalized()
        mi = self._mi(mat)
        ring0, ring1 = [], []
        for i in range(segs):
            ang = 2.0 * math.pi * i / segs
            off = (ex * math.cos(ang) + ey * math.sin(ang)) * r
            ring0.append(self.bm.verts.new(tw(*(a + off))))
            ring1.append(self.bm.verts.new(tw(*(b + off))))
        for i in range(segs):
            j = (i + 1) % segs
            f = self.bm.faces.new([ring0[i], ring0[j], ring1[j], ring1[i]])
            f.material_index = mi
            f.normal_update()
            self._assign_box_uv(f, 1.0)
        for ring, rev in ((ring0, True), (ring1, False)):
            f = self.bm.faces.new(list(reversed(ring)) if rev else ring)
            f.material_index = mi
            f.normal_update()
            self._assign_box_uv(f, 1.0)

    def add_sphere(self, uc, vc, zc, r, mat, segs=10, rings=6):
        """Small UV sphere in local (u, v, z) space (e.g., soccer balls)."""
        mi = self._mi(mat)
        ret = bmesh.ops.create_uvsphere(
            self.bm, u_segments=segs, v_segments=rings, radius=r,
            matrix=Matrix.Translation(tw(uc, vc, zc))
        )
        for v in ret["verts"]:
            for f in v.link_faces:
                f.material_index = mi

    def add_organic_shrub(self, uc, vc, z0, radius, height, mat_foliage, mat_wood, seed=0):
        """Multi-frond branching organic shrub (woody stems + angled leafy fronds, zero spheres/cubes)."""
        n_stems = 10
        for i in range(n_stems):
            ang = (2.0 * math.pi * i / n_stems) + (seed * 0.73)
            lean = radius * (0.42 + 0.42 * ((i * 3 + seed) % 4) / 3.0)
            sh = height * (0.65 + 0.35 * ((i * 5 + seed) % 3) / 2.0)
            p0 = (uc + 0.04 * math.cos(ang), vc + 0.04 * math.sin(ang), z0)
            p1 = (uc + lean * math.cos(ang), vc + lean * math.sin(ang), z0 + sh * 0.85)
            self.add_cyl_axis(p0, p1, 0.022, mat_wood, segs=6)
            for k in range(5):
                t = 0.25 + 0.17 * k
                bx = p0[0] + (p1[0] - p0[0]) * t
                by = p0[1] + (p1[1] - p0[1]) * t
                bz = p0[2] + (p1[2] - p0[2]) * t
                for side in (-1, 1):
                    fa = ang + side * (0.50 + 0.28 * (k % 2))
                    fl = radius * (0.52 - 0.05 * k)
                    fw = radius * 0.22
                    dx, dy = math.cos(fa), math.sin(fa)
                    px, py = -dy, dx
                    q0 = (bx, by, bz)
                    q1 = (bx + dx * fl * 0.55 + px * fw, by + dy * fl * 0.55 + py * fw, bz + 0.09 + 0.03 * k)
                    q2 = (bx + dx * fl, by + dy * fl, bz + 0.03 - 0.02 * k)
                    q3 = (bx + dx * fl * 0.55 - px * fw, by + dy * fl * 0.55 - py * fw, bz + 0.08 + 0.02 * k)
                    self.add_quad(q0, q1, q2, q3, mat_foliage, uv_scale=2.0)

    def build(self):
        return make_obj(self.name, self.col, self.bm, self.mats)


def add_light(col, name, ltype, pos_uv, energy, color=(1.0, 0.98, 0.94),
              size=1.2, size_y=None, rot_euler=(0.0, 0.0, 0.0)):
    """Create a native Cycles light with ALL camera/glossy/transmission/volume visibility flags False."""
    ld = bpy.data.lights.new(name + "_Data", type=ltype)
    ld.energy = energy
    ld.color = color
    if ltype == "AREA":
        if size_y is not None:
            ld.shape = "RECTANGLE"
            ld.size = size
            ld.size_y = size_y
        else:
            ld.shape = "SQUARE"
            ld.size = size
    elif ltype == "POINT":
        ld.shadow_soft_size = size
    lo = bpy.data.objects.new(name, ld)
    lo.location = tw(*pos_uv)
    lo.rotation_euler = (rot_euler[0], rot_euler[1], rot_euler[2] + YAW_RAD)
    lo.visible_camera = False
    lo.visible_glossy = False
    lo.visible_transmission = False
    lo.visible_volume_scatter = False
    col.objects.link(lo)
    return lo

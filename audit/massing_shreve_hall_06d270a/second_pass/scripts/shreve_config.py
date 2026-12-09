"""
Exact Geodetic Constants, Architectural Dimensions & Zero-SAT-Overlap Mesh Helpers
for Rank 169: Eleanor B. Shreve Residence Hall (SHRV, massing_shreve_hall_06d270a).
"""
import math
from pathlib import Path
import bmesh
import bpy
from mathutils import Matrix, Vector

ASSET_ID = "massing_shreve_hall_06d270a"
ASSET_REL = Path("modular/buildings") / f"{ASSET_ID}.blend"
SCENE_NAME = f"Building_{ASSET_ID}"
COLL_NAME = f"Asset_{ASSET_ID}"
TEX_DIR = Path("audit") / ASSET_ID / "second_pass" / "textures"

# Purdue GIS FID 258 exact world center & rotation (+0.318 deg CCW)
CX = -955.226
CY = -67.813
THETA = math.radians(0.318)
COS_T = math.cos(THETA)
SIN_T = math.sin(THETA)


def W(u: float, v: float, z: float) -> Vector:
    """Transform local Shreve (u=East, v=North, z=Up) to exact campus world XYZ."""
    return Vector((CX + u * COS_T - v * SIN_T, CY + u * SIN_T + v * COS_T, z))


def W_dir(du: float, dv: float, dz: float = 0.0) -> Vector:
    return Vector((du * COS_T - dv * SIN_T, du * SIN_T + dv * COS_T, dz))


# ============================================================================
# EXACT HORIZONTAL ENVELOPES (Local u=East, v=North, meters)
# Calibrated to Purdue GIS FID 258, 2018 3DEP LiDAR NDHM & GSV sv_01..14
# ============================================================================
U_W0, U_W1 = -42.89, -30.84      # West 8-story Tower (12.05 m wide)
U_E0, U_E1 =  30.84,  42.89      # East 8-story Tower (12.05 m wide)
V_T0, V_T1 = -36.93,  36.93      # Tower N-S span (73.86 m = 22 x 3.357 m bays)
WALL_T = 0.28                    # Exterior masonry wall thickness

# 22-Bay outer long facade centers (indices 0..21 from South to North)
N_BAYS = 22
BAY_W = (V_T1 - V_T0) / N_BAYS   # 3.3573 m per bay
BAY_V = [V_T0 + (i + 0.5) * BAY_W for i in range(N_BAYS)]
# Solid brick stairwell shafts: South = bays 2,3; North = bays 18,19
STAIR_BAYS = {2, 3, 18, 19}
OUTER_WIN_BAYS = [i for i in range(N_BAYS) if i not in STAIR_BAYS]  # 2 + 14 + 2 = 18
# Inner courtyard tower window bays: South projecting (0..5 = 6 bays), North projecting (17..21 = 5 bays)
INNER_WIN_BAYS = [0, 1, 2, 3, 4, 5, 17, 18, 19, 20, 21]             # 6 + 5 = 11 bays
WIN_W = 1.46                     # Crisp vertical recessed window ribbon width

# North Ceremonial Commons & URSC Colonnade Pavilion (facing 3rd Street, +V)
U_COL_W_BRK = -19.30             # West red-brick return wing west edge
U_COL_W     = -16.10             # Fin 0 (westmost of 11 vertical limestone fins)
U_COL_E     =  15.80             # Fin 10 (eastmost of 11 fins -> 10 bays x 3.19 m)
U_COL_E_LIM =  19.27             # East solid Indiana limestone corner volume east edge
FIN_W       =   0.40             # Limestone fin width
FIN_COUNT   =  11                # 11 projecting vertical limestone fins -> 10 bays
FIN_STEP    = (U_COL_E - U_COL_W) / (FIN_COUNT - 1)  # 3.19 m center-to-center

V_COL_GLASS =  26.05             # Recessed 2-story URSC colonnade glass plane
V_COL_FIN   =  26.72             # Limestone fin tips & overhanging cornice front
V_PORT_OUT  =  22.80             # NW & NE covered portico limestone piers / fascia front
V_PORT_IN   =  18.80             # NW & NE covered portico recessed glazed entrance wall
V_COM_N     =  13.30             # Step between 6.45 m URSC colonnade & 7.50 m main commons
V_COM_S     =  -2.70             # Step from 7.50 m main commons down to 4.20 m SW/SE low wings
V_LOW_S_W   = -17.74             # South face of SW 1-story wing
V_LOW_S_E   = -16.76             # South face of SE 1-story wing
U_SPINE_W   =  -9.40             # Central N-S elevated spine west edge (8.40 m roof)
U_SPINE_E   =   9.44             # Central N-S elevated spine east edge
V_SPINE_S   = -24.00             # South face of central N-S elevated spine
U_DOCK_W    =  -6.28             # South loading dock canopy & apron west edge
U_DOCK_E    =   6.36             # South loading dock canopy & apron east edge
V_DOCK_S    = -29.77             # South tip of loading dock canopy

# ============================================================================
# EXACT VERTICAL ELEVATIONS (Meters, LiDAR NDHM & GIS FID 258 verified)
# ============================================================================
# 8-Story Residential Towers: F1 limestone base + 7 brick upper floors
Z_F_TOWER = [0.00, 2.32, 4.95, 7.58, 10.21, 12.84, 15.47, 18.10]
H_F1_TOWER = 2.32                # F1 limestone base + belt course
H_FU_TOWER = 2.63                # Upper floor-to-floor height (7 x 2.63 = 18.41 -> 20.73)
Z_TOWER_DECK = 20.73             # Roof membrane elevation
Z_TOWER_COPE = 21.00             # Roof coping top (LiDAR 20.75-21.04 m)
Z_TOWER_PH   = 25.85             # Twin fluted silver penthouses (LiDAR 25.81-25.85 m)

# Commons / URSC / Low Wings
Z_PORT_CAN_B = 3.65              # Portico canopy soffit
Z_PORT_CAN_T = 4.15              # Portico limestone fascia top
Z_PORT_ROOF  = 5.15              # Portico brick parapet top (LiDAR 5.15 m)
Z_COL_F2     = 3.25              # 2F floor slab top in URSC & Central Commons
Z_COL_ROOF   = 6.45              # North URSC colonnade limestone cornice top (LiDAR 6.42 m)
Z_COM_ROOF   = 7.50              # Central 2-story main commons parapet (LiDAR 7.50 m)
Z_SPINE_ROOF = 8.40              # Central N-S elevated spine parapet (LiDAR 8.40 m)
Z_CENT_PH    = 11.55             # Central rooftop fluted mechanical penthouse (LiDAR 11.55 m)
Z_LOW_ROOF   = 4.20              # SW & SE 1-story brick wings parapet (LiDAR 4.15 m)
Z_DOCK_ROOF  = 4.35              # South dark-metal loading dock canopy (LiDAR 4.26 m)


class BMBuilder:
    """Clean local-(u,v,z) to world-XYZ bmesh builder with automatic material indexing & UV."""

    def __init__(self, name: str, mats_dict: dict):
        self.name = name
        self.mats_dict = mats_dict
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.mat_list = []
        self.mat_idx = {}

    def _mi(self, mat_key: str) -> int:
        if mat_key not in self.mat_idx:
            self.mat_idx[mat_key] = len(self.mat_list)
            self.mat_list.append(self.mats_dict[mat_key])
        return self.mat_idx[mat_key]

    def quad(self, pts_uvz, mat_key: str, uvs=None):
        """Add a single outward-oriented quad/polygon from local (u,v,z) tuples."""
        mi = self._mi(mat_key)
        verts = [self.bm.verts.new(W(p[0], p[1], p[2])) for p in pts_uvz]
        try:
            f = self.bm.faces.new(verts)
        except ValueError:
            return None
        f.material_index = mi
        if uvs is not None:
            for loop, uv in zip(f.loops, uvs):
                loop[self.uv_layer].uv = uv
        else:
            # Compute true geometric face normal immediately (before normal_update!) for crisp box UVs
            v0, v1, v2 = verts[0].co, verts[1].co, verts[2].co
            n = (v1 - v0).cross(v2 - v0)
            if n.length > 1e-9:
                n.normalize()
            for loop in f.loops:
                co = loop.vert.co
                if abs(n.z) > 0.7:
                    loop[self.uv_layer].uv = (co.x * 0.5, co.y * 0.5)
                elif abs(n.x) > abs(n.y):
                    loop[self.uv_layer].uv = (co.y * 0.5, co.z * 0.5)
                else:
                    loop[self.uv_layer].uv = (co.x * 0.5, co.z * 0.5)
        return f

    def box(self, u0, u1, v0, v1, z0, z1, mat_key: str, face_mats=None, skip_faces=None):
        """
        Add an axis-aligned local box [u0,u1] x [v0,v1] x [z0,z1].
        face_mats: optional dict with keys in {'-u','+u','-v','+v','-z','+z'}.
        skip_faces: optional set of face keys to omit (prevents hidden internal faces).
        """
        if u1 <= u0 + 1e-6 or v1 <= v0 + 1e-6 or z1 <= z0 + 1e-6:
            return
        fm = face_mats or {}
        sk = skip_faces or set()
        # 8 corners
        c000 = (u0, v0, z0); c100 = (u1, v0, z0); c110 = (u1, v1, z0); c010 = (u0, v1, z0)
        c001 = (u0, v0, z1); c101 = (u1, v0, z1); c111 = (u1, v1, z1); c011 = (u0, v1, z1)
        defs = [
            ("-z", (c000, c010, c110, c100)),
            ("+z", (c001, c101, c111, c011)),
            ("-v", (c000, c100, c101, c001)),
            ("+v", (c110, c010, c011, c111)),
            ("-u", (c010, c000, c001, c011)),
            ("+u", (c100, c110, c111, c101)),
        ]
        for k, pts in defs:
            if k not in sk:
                self.quad(pts, fm.get(k, mat_key))

    def rot_box(self, cu, cv, z0, z1, lu, lv, ang_deg, mat_key: str):
        """Add a yaw-rotated box centered at (cu, cv) in local XY."""
        rad = math.radians(ang_deg)
        ca, sa = math.cos(rad), math.sin(rad)
        hu, hv = lu * 0.5, lv * 0.5
        raw = [(-hu, -hv), (hu, -hv), (hu, hv), (-hu, hv)]
        b = [(cu + x * ca - y * sa, cv + x * sa + y * ca, z0) for x, y in raw]
        t = [(cu + x * ca - y * sa, cv + x * sa + y * ca, z1) for x, y in raw]
        self.quad((b[0], b[3], b[2], b[1]), mat_key)
        self.quad((t[0], t[1], t[2], t[3]), mat_key)
        for i in range(4):
            j = (i + 1) % 4
            self.quad((b[i], b[j], t[j], t[i]), mat_key)

    def cyl(self, cu, cv, z0, z1, r, mat_key: str, segs=12, r_top=None):
        """Add a vertical cylinder or tapered frustum."""
        rt = r if r_top is None else r_top
        bot = [(cu + r * math.cos(2 * math.pi * i / segs), cv + r * math.sin(2 * math.pi * i / segs), z0) for i in range(segs)]
        top = [(cu + rt * math.cos(2 * math.pi * i / segs), cv + rt * math.sin(2 * math.pi * i / segs), z1) for i in range(segs)]
        self.quad(list(reversed(bot)), mat_key)
        self.quad(top, mat_key)
        for i in range(segs):
            j = (i + 1) % segs
            self.quad((bot[i], bot[j], top[j], top[i]), mat_key)

    def sign_quad(self, p0, p1, p2, p3, mat_key: str):
        """Add an upright UV-mapped quad (0,0)->(1,0)->(1,1)->(0,1) for crisp signage/screens."""
        self.quad((p0, p1, p2, p3), mat_key, uvs=[(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)])

    def finalize(self, coll):
        me = bpy.data.meshes.new(self.name)
        self.bm.normal_update()
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mat_list:
            me.materials.append(m)
        ob = bpy.data.objects.new(self.name, me)
        coll.objects.link(ob)
        return ob


def add_invisible_area_light(coll, name: str, u: float, v: float, z: float,
                             energy: float, sx: float, sy: float,
                             color=(1.0, 0.94, 0.86), spread_deg=135.0):
    """Create a native Cycles AREA light strictly invisible to camera/glossy/transmission rays."""
    ld = bpy.data.lights.new(name=name, type="AREA")
    ld.shape = "RECTANGLE"
    ld.size = sx
    ld.size_y = sy
    ld.energy = energy
    ld.color = color
    if hasattr(ld, "spread"):
        ld.spread = math.radians(spread_deg)
    lo = bpy.data.objects.new(name=name, object_data=ld)
    lo.location = W(u, v, z)
    lo.rotation_euler = (0.0, 0.0, THETA)
    lo.visible_camera = False
    lo.visible_glossy = False
    lo.visible_transmission = False
    coll.objects.link(lo)
    return lo

"""Second-pass exterior builder: Purdue Graduate Student Center (PGSC).

Building id massing_purdue_graduate_student_center_af9c5c7 (README second-pass rank 42).
Mode: exterior-only (AGENT_BRIEF 1.6).  The first-pass interior objects of
modular/buildings/build_massing_purdue_graduate_student_center_af9c5c7.py are re-created with
identical names, materials, transforms and modifiers.  Only the interior floor plate is clipped
to the enclosed rooms: the first-pass plate ran out under the open arcade at +0.12 m, which is a
visible exterior defect.  See audit/<id>/second_pass/change_log.md.

Headless and deterministic (no network, no external files, procedural materials only):
  blender -b --factory-startup --python <this file> -- [--out X.blend] [--rev rNN] [--report X.json]
Default output: the official asset path modular/buildings/<id>.blend.

Evidence ids are those of audit/<id>/second_pass/reference_index.json and of the research
dossier research/second_pass/buildings/<id>/README.md:
  GIS-01   Purdue GIS BuildingShapes FID 526 ring = enclosed ground-floor walls (v0..v8)
  REF-01, REF-02, REF-11   2025 ground photos of the SW arcade: 3 square brick piers, brick
           fascia band (soldier / stretcher / header / stretcher / soldier), metal coping,
           Bay 1 bronze storefront with 2025 window graphics, Bay 2 brick wall with 2 windows
  REF-06, REF-07   leaf-off orthophoto / OSM: the pier line stands outside FID edge v3-v2
  REF-09   LiDAR: SW coping about 4.02 m above the pier base (RESEARCH ANSWER 2)
  REF-12   CSO ground plan: v1-v0, v0-v8, v8-v7, v7-v6 are windowless garage walls
  REF-13   7x course recount of REF-01: pier 39 courses, band 3+6+1+6+3 courses
  PRIOR-SV Google Street View 2025-08 pano: the NW face (pier, wide open portal, jamb pier)
Heights are counted in US modular courses (3 courses = 203.2 mm), so they are scale-free
counts, not surveys; lengths marked "estimate" are photo-derived (see change_log.md).
"""
import bpy
import json
import math
import sys
from pathlib import Path
from mathutils import Vector

HERE = Path(__file__).resolve()
ROOT = HERE.parents[2]
ASSET_ID = "massing_purdue_graduate_student_center_af9c5c7"
COLLECTION_NAME = "Asset_" + ASSET_ID
SCENE_NAME = "Building_" + ASSET_ID
ROOT_NAME = "AssetRoot_" + ASSET_ID
ASSET_PATH = ROOT / "modular" / "buildings" / (ASSET_ID + ".blend")
FOOTPRINT_SOURCES = [
    ROOT / "audit" / "purdue_graduate_student_center" / "sources" / "purdue_gis_pgsc_fid526_2026-10-26.geojson",
    ROOT / "research" / "second_pass" / "buildings" / ASSET_ID / "sources" / "purdue_gis_pgsc_fid526_2026-10-26.geojson",
]
GEO_ORIGIN_LAT = 40.4274
GEO_ORIGIN_LON = -86.9137
LON_METERS_AT_ORIGIN = 111412.84 * math.cos(math.radians(GEO_ORIGIN_LAT))
LAT_METERS = 111040.0
EV = "pgsc_sp_evidence"

# ---------------------------------------------------------------- facade frame (dossier 4.1)
# u_SE runs along the SW arcade toward the SE, v_NE runs from the street toward the garage.
EU = Vector((0.6455, -0.7638)).normalized()
EN = Vector((0.7638, 0.6455)).normalized()


def L(u, v):
    """Local XY (2D Vector) of facade coordinates (u_SE, v_NE)."""
    return Vector((EU.x * u + EN.x * v, EU.y * u + EN.y * v))


def UV(p):
    return (p.x * EU.x + p.y * EU.y, p.x * EN.x + p.y * EN.y)


# ---------------------------------------------------------------- plan (m, u/v frame)
VF = -13.555          # outer face of piers + fascia (estimate: REF-11 pier return 0.55-0.60 m
#                       in front of FID edge v3-v2 at v=-12.98; REF-06/07/09 put it outside GIS)
PIER_W = 0.914        # square piers, 4.5 brick lengths (estimate: REF-01 Pier 2 face 55 px at the
#                       4.14 px soldier pitch = 0.90 m; 4.5 stretchers counted on its face)
U_NW = -10.30         # NW face line (FID v5) = outer face of Pier 1 and of the fascia return
U_STEP = -2.39        # Pier 2 NW face = Bay 1 / Bay 2 step wall (REF-02: the step wall returns into
#                       Pier 2's NW face).  Estimate: REF-01 fascia soldier counts P1->P2 120.8 and
#                       P2->P3 126.8 (bay ratio 0.96, camera solve agrees), fitted to the GIS span
#                       v5..v2 (photo span 17.6 m, GIS 17.07 m).  GIS edge v4-v3 lies at u=-4.61;
#                       the deviation is documented in change_log.md / TODO_handoff.md
U_SE = 6.77           # SE end of the modeled arcade at FID v2 (Piers 4-6 stand outside GIS)
PIERS = [(U_NW, U_NW + PIER_W), (U_STEP, U_STEP + PIER_W), (U_SE - PIER_W, U_SE)]
T_F = 0.36            # fascia beam depth (veneer + backup, estimate)
V_SF = -11.785        # Bay 1 storefront line (FID v5-v4)
V_B2 = -12.98         # Bay 2 brick wall outer face (FID v3-v2)
V_G = -6.79           # garage edge: end of the strip roof and of the NW fascia return (FID v6)
U_C = -7.50           # lobby corner brick column u -7.50..-7.13 (estimate: REF-01 camera solve at
#                       f 700-1100 px, scaled to this layout; RESEARCH ANSWER 2 had -8.69)
CORNER_W = 0.37       # corner column width (same solve, 0.35-0.38 m)
SF_SIDE, SF_DOORS = 0.42, 1.56   # sidelight / paired doors (RESEARCH ANSWER 2 Q2); the 2x4
#                       graphics grid takes the rest (2.76 m: REF-01 solve puts its right edge at
#                       u -4.32..-4.42, and its panels read about 2:1 wide in REF-01)
V_NWG = -9.75         # NE end of the lobby's NW-facing glazing (RESEARCH ANSWER 2 Q1)
V_JAMB = -7.85        # NW face: open portal ends, brick jamb pier to v6 (RESEARCH ANSWER 2 Q1)
WALL_T = 0.30         # enclosure walls (veneer + CMU backup, estimate)

# ---------------------------------------------------------------- vertical datums (m)
C = 0.2032 / 3.0      # US modular course (REF-13 recount; RESEARCH ANSWER 2 Q3)
Z_SOFFIT = 39 * C     # fascia underside = pier top: 39 courses (REF-13)
Z_SLAB0 = Z_SOFFIT + 0.07   # arcade soffit = roof-slab underside (soffit set back, estimate)
BAND = [("soldier", 39 * C, 42 * C), ("brick", 42 * C, 48 * C), ("header", 48 * C, 49 * C),
        ("brick", 49 * C, 55 * C), ("soldier", 55 * C, 58 * C)]   # REF-13 band 3+6+1+6+3
Z_BRICK_TOP = 58 * C
Z_COPING = Z_BRICK_TOP + 0.13   # 0.13 m metal coping; top 4.06 vs LiDAR 4.02 (REF-09)
COP_OVER = 0.03       # coping overhang on the street faces
ROOF_STRIP = (3.70, 3.90)   # strip roof top at the fascia back / at the garage edge (estimate)
Z_ROOF_FLAT = 3.90          # under-garage roof top (hidden by the garage deck in the campus)
FLOOR_Z = 0.03              # first-pass interior floor plate level (kept)
SF_ROWS = [0.10, 0.725, 1.385, 2.045, Z_SLAB0 - 0.02]   # storefront rails (REF-01/REF-02)
BRICK_ZREF = 2 * C          # 8:1 common-bond header rows at courses 3, 12, 21, 30, 39 (REF-13)
WIN_W = 9 * C               # 9 soldiers wide = 0.61 m (REF-01 soldier count under/over W1 and W2)
WIN_U = [(-0.69, -0.69 + WIN_W), (4.82 - WIN_W, 4.82)]   # Bay 2 windows: W1 left / W2 right edge
#                       from the REF-01 camera solve (f 700-1100), scaled to this layout (estimate)
WIN_Z = (12 * C, 30 * C)    # sill / head: 0.61 x 1.22 m openings (REF-13 course counts)


def args():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out, rev, report = str(ASSET_PATH), "dev", ""
    for k, v in zip(a[::2], a[1::2]):
        if k == "--out":
            out = v
        elif k == "--rev":
            rev = v
        elif k == "--report":
            report = v
    return out, rev, report


# ---------------------------------------------------------------- footprint (GIS FID 526)
def load_footprint():
    src = next(p for p in FOOTPRINT_SOURCES if p.exists())
    fc = json.loads(src.read_text(encoding="utf-8"))
    feature = next(f for f in fc.get("features", []) if int(f.get("id", -1)) == 526)
    ring_ll = feature["geometry"]["coordinates"][0]
    world = [((lon - GEO_ORIGIN_LON) * LON_METERS_AT_ORIGIN, (lat - GEO_ORIGIN_LAT) * LAT_METERS)
             for lon, lat in ring_ll[:-1]]
    bx = [min(p[0] for p in world), max(p[0] for p in world)]
    by = [min(p[1] for p in world), max(p[1] for p in world)]
    anchor = ((bx[0] + bx[1]) * 0.5, (by[0] + by[1]) * 0.5)
    pts = [Vector((x - anchor[0], y - anchor[1])) for x, y in world]
    return src, anchor, pts


def signed_area(P):
    return 0.5 * sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1]
                     for i in range(len(P)))


def line_x(p, dvec, q, evec):
    """Intersection of p + s*dvec and q + r*evec (2D Vectors)."""
    den = dvec.x * evec.y - dvec.y * evec.x
    s = ((q.x - p.x) * evec.y - (q.y - p.y) * evec.x) / den
    return p + dvec * s


# ---------------------------------------------------------------- materials
def _nodes(m):
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    p = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if p is None:
        p = nt.nodes.new("ShaderNodeBsdfPrincipled")
        out = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), None) \
            or nt.nodes.new("ShaderNodeOutputMaterial")
        nt.links.new(p.outputs["BSDF"], out.inputs["Surface"])
    return nt, p


def _set(p, name, val):
    s = p.inputs.get(name)
    if s is None:
        raise KeyError(f"Principled BSDF has no input {name!r}")
    s.default_value = val


def mat_plain(name, rgb, rough=0.6, metal=0.0, **extra):
    m = bpy.data.materials.new(name)
    nt, p = _nodes(m)
    _set(p, "Base Color", (*rgb, 1.0)); _set(p, "Roughness", rough); _set(p, "Metallic", metal)
    for k, v in extra.items():
        _set(p, k.replace("_", " "), v)
    m.diffuse_color = (*rgb, 1.0)
    return m


def _lk(nt, sock, val):
    if hasattr(val, "is_output"):
        nt.links.new(val, sock)
    else:
        sock.default_value = val


def _mix(nt, fac, a, b, blend="MIX"):
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.blend_type = blend
    _lk(nt, _sock(mx.inputs, "Factor_Float", "VALUE"), fac)
    _lk(nt, _sock(mx.inputs, "A_Color", "RGBA", 0), a)
    _lk(nt, _sock(mx.inputs, "B_Color", "RGBA", 1), b)
    return _sock(mx.outputs, "Result_Color", "RGBA")


def _sock(socks, ident, typ, idx=0):
    """Socket by identifier, falling back to the idx-th socket of that type."""
    s = next((s for s in socks if s.identifier == ident), None)
    return s if s is not None else [s for s in socks if s.type == typ][idx]


# Ironspot blend sampled from REF-01/REF-11 (linear RGB): near-black ironspot, plum, maroon,
# two reds and an orange-red; buff-grey mortar.
BRICK_TONES = [(0.00, (0.038, 0.017, 0.017)), (0.10, (0.091, 0.021, 0.026)),
               (0.20, (0.141, 0.019, 0.018)), (0.35, (0.305, 0.039, 0.021)),
               (0.60, (0.376, 0.048, 0.023)), (0.85, (0.456, 0.080, 0.032))]
MORTAR = (0.680, 0.610, 0.456)


def mat_brick(name, brick_w, row_h, offset, offset_freq=2, squash=1.0, squash_freq=2):
    """UV brick (U = metres along the face, V = metres above the course datum): per-brick
    random tone from a second brick texture through a constant colour ramp, speckle, recessed
    joints.  squash/squash_freq give the common-bond header rows."""
    m = bpy.data.materials.new(name)
    nt, p = _nodes(m)
    _set(p, "Roughness", 0.86)
    uv = nt.nodes.new("ShaderNodeTexCoord").outputs["UV"]

    def brick_tex(c1, c2, mortar):
        bt = nt.nodes.new("ShaderNodeTexBrick")
        bt.offset, bt.offset_frequency = offset, offset_freq
        bt.squash, bt.squash_frequency = squash, squash_freq
        for k, v in (("Scale", 1.0), ("Mortar Size", 0.009), ("Mortar Smooth", 0.15), ("Bias", 0.0),
                     ("Brick Width", brick_w), ("Row Height", row_h)):
            bt.inputs[k].default_value = v
        bt.inputs["Color1"].default_value = (*c1, 1); bt.inputs["Color2"].default_value = (*c2, 1)
        bt.inputs["Mortar"].default_value = (*mortar, 1)
        nt.links.new(uv, bt.inputs["Vector"])
        return bt

    rnd = brick_tex((0, 0, 0), (1, 1, 1), (0, 0, 0))
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    els = ramp.color_ramp.elements
    while len(els) < len(BRICK_TONES):
        els.new(0.5)
    for el, (pos, rgb) in zip(els, BRICK_TONES):
        el.position, el.color = pos, (*rgb, 1)
    nt.links.new(rnd.outputs["Color"], ramp.inputs["Fac"])
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 140.0
    noise.inputs["Detail"].default_value = 3.0
    nt.links.new(uv, noise.inputs["Vector"])
    sp = nt.nodes.new("ShaderNodeValToRGB")
    sp.color_ramp.elements[0].position, sp.color_ramp.elements[0].color = 0.42, (0.80, 0.80, 0.80, 1)
    sp.color_ramp.elements[1].position, sp.color_ramp.elements[1].color = 0.62, (1.04, 1.04, 1.04, 1)
    nt.links.new(noise.outputs["Fac"], sp.inputs["Fac"])
    toned = _mix(nt, 1.0, ramp.outputs["Color"], sp.outputs["Color"], "MULTIPLY")
    col = _mix(nt, rnd.outputs["Fac"], toned, (*MORTAR, 1.0))
    nt.links.new(col, p.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.invert = True
    bump.inputs["Strength"].default_value = 0.35
    bump.inputs["Distance"].default_value = 0.004
    nt.links.new(rnd.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], p.inputs["Normal"])
    m.diffuse_color = (0.24, 0.035, 0.022, 1)
    return m


def make_materials():
    M = {}
    M["brick"] = mat_brick("PGSC | ironspot modular brick, common bond (8:1 headers)",
                           0.2032, C, 0.5, 2, 0.5, 9)
    M["soldier"] = mat_brick("PGSC | ironspot brick soldier course", C, 3 * C, 0.0)
    M["header"] = mat_brick("PGSC | ironspot brick header course", 0.1016, C, 0.5)
    M["coping"] = mat_plain("PGSC | dark bronze prefinished metal coping", (0.070, 0.058, 0.045), 0.45, 0.3)
    M["bronze"] = mat_plain("PGSC | dark bronze anodized storefront aluminum", (0.026, 0.019, 0.015), 0.35, 0.6)
    M["glass"] = mat_plain("PGSC | tinted storefront glass", (0.08, 0.10, 0.10), 0.02, 0.0,
                           Transmission_Weight=0.85, IOR=1.5)
    M["soffit"] = mat_plain("PGSC | painted arcade soffit", (0.753, 0.716, 0.610), 0.85)
    M["lintel"] = mat_plain("PGSC | dark brown painted steel band underside", (0.12, 0.065, 0.06), 0.55)
    M["bench"] = mat_plain("PGSC | light precast concrete (benches, planters)", (0.55, 0.51, 0.42), 0.85)
    M["soil"] = mat_plain("PGSC | planter soil and mulch", (0.09, 0.06, 0.04), 1.0)
    M["letters"] = mat_plain("PGSC | off-white dimensional letters", (0.83, 0.83, 0.77), 0.35)
    M["roof"] = mat_plain("PGSC | tan roof membrane", (0.305, 0.262, 0.188), 0.9)
    M["lens"] = mat_plain("PGSC | recessed downlight lens", (0.9, 0.88, 0.8), 0.3, 0.0,
                          Emission_Color=(1.0, 0.86, 0.66, 1.0), Emission_Strength=2.0)
    M["camera"] = mat_plain("PGSC | security camera housing", (0.02, 0.02, 0.02), 0.25)
    M["film_gold"] = mat_plain("PGSC | 2025 window graphic, gold", (0.20, 0.13, 0.045), 0.5)
    M["film_green"] = mat_plain("PGSC | 2025 window graphic, green", (0.10, 0.30, 0.05), 0.5)
    M["film_blue"] = mat_plain("PGSC | 2025 window graphic, blue", (0.03, 0.20, 0.50), 0.5)
    M["film_red"] = mat_plain("PGSC | 2025 window graphic, orange-red", (0.55, 0.12, 0.05), 0.5)
    M["film_photo"] = mat_plain("PGSC | 2025 window graphic, photo panel", (0.09, 0.08, 0.07), 0.5)
    M["film_text"] = mat_plain("PGSC | 2025 window graphic lettering", (0.85, 0.85, 0.82), 0.5)
    # first-pass materials kept with identical names/values for the carried-over interior
    M["concrete"] = mat_plain("PGSC | precast garage concrete", (0.56, 0.55, 0.51), 0.82)
    M["i_floor"] = mat_plain("PGSC | warm interior terrazzo", (0.40, 0.36, 0.30), 0.74)
    M["i_wall"] = mat_plain("PGSC | interior painted gypsum", (0.73, 0.70, 0.63), 0.8)
    M["i_furn"] = mat_plain("PGSC | dark walnut furniture", (0.20, 0.095, 0.047), 0.68)
    M["i_seat"] = mat_plain("PGSC | lounge upholstery", (0.20, 0.25, 0.25), 0.9)
    return M


# ---------------------------------------------------------------- mesh accumulator
def newell(pts):
    n = Vector((0.0, 0.0, 0.0))
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        n.x += (a.y - b.y) * (a.z + b.z)
        n.y += (a.z - b.z) * (a.x + b.x)
        n.z += (a.x - b.x) * (a.y + b.y)
    return n.normalized() if n.length > 1e-12 else Vector((0.0, 0.0, 1.0))


class MB:
    """Faces with their own vertices, one material per face and metric UVs: horizontal faces
    get (x, y); vertical faces get U along the face (to the right as seen from outside) and
    V = z - zref, so brick courses line up across faces that share zref."""

    def __init__(self):
        self.verts, self.faces, self.mats, self.fmat, self.fuv = [], [], [], [], []

    def face(self, pts, mat, zref=0.0):
        pts = [Vector(p) for p in pts]
        n = newell(pts)
        if abs(n.z) > 0.7:
            uvs = [(p.x, p.y) for p in pts]
        else:
            h = Vector((-n.y, n.x, 0.0)).normalized()
            uvs = [(p.x * h.x + p.y * h.y, p.z - zref) for p in pts]
        if mat not in self.mats:
            self.mats.append(mat)
        i0 = len(self.verts)
        self.verts.extend(pts)
        self.faces.append(list(range(i0, i0 + len(pts))))
        self.fmat.append(self.mats.index(mat))
        self.fuv.append(uvs)

    def prism(self, poly, z0, z1, side, top=None, bot=None, zref=0.0, ztop=None,
              skip_top=False, skip_bot=False):
        """Vertical prism over a 2D polygon.  side = one material, or a list with one material
        (or None = no face) per edge of a CCW polygon.  ztop(x, y) = planar sloped top."""
        P = [Vector((p[0], p[1])) for p in poly]
        per_edge = isinstance(side, list)
        if per_edge:
            assert signed_area(P) > 0 and len(side) == len(P), "per-edge materials need a CCW polygon"
        elif signed_area(P) < 0:
            P.reverse()
        first = next(m for m in (side if per_edge else [side]) if m is not None)
        top, bot = top or first, bot or first
        zt = (lambda x, y: z1) if ztop is None else ztop
        for i in range(len(P)):
            a, b = P[i], P[(i + 1) % len(P)]
            m = side[i] if per_edge else side
            if m is not None:
                self.face([(a.x, a.y, z0), (b.x, b.y, z0), (b.x, b.y, zt(b.x, b.y)),
                           (a.x, a.y, zt(a.x, a.y))], m, zref)
        if not skip_top:
            self.face([(p.x, p.y, zt(p.x, p.y)) for p in P], top)
        if not skip_bot:
            self.face([(p.x, p.y, z0) for p in reversed(P)], bot)

    def box(self, u0, u1, v0, v1, z0, z1, side, top=None, bot=None, zref=0.0, **kw):
        """Box in the facade frame; per-edge order is SW (v0), SE (u1), NE (v1), NW (u0)."""
        self.prism([L(u0, v0), L(u1, v0), L(u1, v1), L(u0, v1)], z0, z1, side, top, bot, zref, **kw)

    def cyl(self, c, r, z0, z1, mat, seg=16, **kw):
        self.prism([c + Vector((math.cos(2 * math.pi * k / seg), math.sin(2 * math.pi * k / seg))) * r
                    for k in range(seg)], z0, z1, mat, **kw)


class Facade:
    """Planar facade: origin O (2D) on the outer face, outward normal N, R = right as seen from
    outside.  P(s, d) = O + R*s - N*d (s along the face, d = depth behind the outer face)."""

    def __init__(self, O, N):
        self.O, self.N = Vector(O), Vector(N).normalized()
        self.R = Vector((-self.N.y, self.N.x))

    def P(self, s, d):
        return self.O + self.R * s - self.N * d

    def box(self, mb, s0, s1, d0, d1, z0, z1, mat, **kw):
        mb.prism([self.P(s0, d0), self.P(s1, d0), self.P(s1, d1), self.P(s0, d1)], z0, z1, mat, **kw)


OBJS = []


def emit(name, mb, coll, role, ev):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in mb.verts], [], mb.faces)
    for m in mb.mats:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", mb.fmat)
    uvl = me.uv_layers.new(name="UVMap")
    uvl.data.foreach_set("uv", [c for uvs in mb.fuv for uv in uvs for c in uv])
    if me.validate(verbose=False):
        print("PGSC_WARNING mesh validate changed", name)
    me.update()
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    ob[EV], ob["pgsc_role"] = ev, role
    OBJS.append(ob)
    return ob


def text_obj(name, body, coll, mat, origin, R, N, cap_h, length=None, depth=0.0, standoff=0.0,
             role="exterior_signage", ev="", spacing=(1.0, 1.0)):
    """Letters laid out along R (2D, right as seen from outside), up = +Z, faces toward N (2D
    outward normal, R x Z = N, so nothing is mirrored).  cap_h = capital height; length
    condenses the line to that overall length; depth = letter thickness; standoff = gap;
    spacing = (character, word) spacing factors applied before the fit to length."""
    cu = bpy.data.curves.new(name + " | layout", "FONT")
    cu.body = body
    cu.space_character, cu.space_word = spacing
    cu.align_x, cu.align_y = "LEFT", "BOTTOM_BASELINE"
    cu.size, cu.extrude, cu.resolution_u = 1.0, depth * 0.5, 5
    tmp = bpy.data.objects.new(name + " | layout", cu)
    bpy.context.scene.collection.objects.link(tmp)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    bpy.data.objects.remove(tmp)
    bpy.data.curves.remove(cu)
    xs = [v.co.x for v in me.vertices]
    x0, x1, ytop = min(xs), max(xs), max(v.co.y for v in me.vertices)
    sy = cap_h / ytop
    sx = length / (x1 - x0) if length else sy
    R3, N3, Z3 = Vector((R.x, R.y, 0.0)), Vector((N.x, N.y, 0.0)), Vector((0.0, 0.0, 1.0))
    for v in me.vertices:
        x, y, z = v.co
        v.co = origin + R3 * ((x - x0) * sx) + Z3 * (y * sy) + N3 * (z + depth * 0.5 + standoff)
    me.name = name
    me.materials.append(mat)
    me.update()
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    ob[EV], ob["pgsc_role"] = ev, role
    ob["pgsc_text_scale_xy"] = [round(sx, 4), round(sy, 4)]
    OBJS.append(ob)
    return ob


# ---------------------------------------------------------------- SW arcade: piers, band, coping
def build_arcade(M, coll):
    mb = MB()
    br = M["brick"]
    for k, (u0, u1) in enumerate(PIERS):
        # below the band all four faces; above the band underside only the part behind the band
        # rises to the soffit, without faces coplanar with the band or its NW/SE returns
        mb.box(u0, u1, VF, VF + PIER_W, 0.0, Z_SOFFIT, br, zref=BRICK_ZREF, skip_top=True, skip_bot=True)
        mb.box(u0, u1, VF + T_F, VF + PIER_W, Z_SOFFIT, Z_SLAB0,
               [None, None if k == len(PIERS) - 1 else br, br, None if k == 0 else br],
               zref=BRICK_ZREF, skip_top=True, skip_bot=True)
    emit("PGSC arcade brick piers 1-3", mb, coll, "exterior_structure",
         "REF-01/REF-02/REF-11: three square brick piers (0.91 m, 4.5 brick lengths, estimate), "
         "outer face on the pier line VF=-13.555 (estimate, outside FID edge v3-v2 per REF-06/07/09); "
         "spacing from REF-01 soldier counts fitted to the GIS span v5..v2 (estimate)")
    mb = MB()
    for key, z0, z1 in BAND:
        m = M[key]
        zr = z0 - C if key == "brick" else z0      # stretcher zones: no common-bond header row
        bot = M["lintel"] if z0 == BAND[0][1] else None   # REF-02: smooth dark brown, no joints
        mb.box(U_NW, U_SE, VF, VF + T_F, z0, z1, [m, m, m, m], bot=bot, zref=zr,
               skip_top=True, skip_bot=bot is None)
        mb.box(U_NW, U_NW + T_F, VF + T_F, V_G, z0, z1, [None, m, None, m], bot=bot, zref=zr,
               skip_top=True, skip_bot=bot is None)
        mb.box(U_SE - T_F, U_SE, VF + T_F, -12.70, z0, z1, [None, m, m, m], bot=bot, zref=zr,
               skip_top=True, skip_bot=bot is None)
    emit("PGSC brick fascia band (soldier, stretcher, header, stretcher, soldier)", mb, coll,
         "exterior_band", "REF-13 course recount of REF-01: soldier 2.64-2.84, 6 stretcher courses, "
         "header course 3.25-3.32, 6 stretcher courses, soldier 3.73-3.93 (modular course counts); "
         "returns along the NW face to the garage edge (PRIOR-SV) and closes at the SE end (v2); "
         "underside dark brown painted steel (REF-02 4x crop: uniform, no mortar joints)")
    mb = MB()
    c = M["coping"]
    mb.box(U_NW - COP_OVER, U_SE + COP_OVER, VF - COP_OVER, VF + T_F + 0.02, Z_BRICK_TOP, Z_COPING, c)
    mb.box(U_NW - COP_OVER, U_NW + T_F + 0.02, VF + T_F + 0.02, V_G, Z_BRICK_TOP, Z_COPING, c)
    mb.box(U_SE - T_F - 0.02, U_SE + COP_OVER, VF + T_F + 0.02, -12.70, Z_BRICK_TOP, Z_COPING, c)
    emit("PGSC prefinished metal coping on the band", mb, coll, "exterior_trim",
         "REF-01/REF-11 dark metal coping; top 4.06 m (58 courses + 0.13 m coping) vs LiDAR "
         "4.02 m above the pier base (REF-09, RESEARCH ANSWER 2)")


# ---------------------------------------------------------------- storefront frames
def frame_grid(mb, F, s0, s1, M, cols, rows=SF_ROWS, w=0.05, depth=0.15):
    """Bronze frame: jambs at s0/s1, vertical mullions at the cols positions, a bottom rail
    0..rows[0], transoms at the inner rows values and a head rail up to the soffit."""
    b = M["bronze"]
    F.box(mb, s0, s0 + w, 0, depth, 0.0, Z_SLAB0, b)
    F.box(mb, s1 - w, s1, 0, depth, 0.0, Z_SLAB0, b)
    for c in cols:
        F.box(mb, c - w / 2, c + w / 2, 0, depth, rows[0], rows[-1], b, skip_top=True, skip_bot=True)
    F.box(mb, s0 + w, s1 - w, 0, depth, 0.0, rows[0], b, skip_bot=True)
    for z in rows[1:-1]:
        F.box(mb, s0 + w, s1 - w, 0, depth, z - w / 2, z + w / 2, b)
    F.box(mb, s0 + w, s1 - w, 0, depth, rows[-1] - w, Z_SLAB0, b, skip_top=True)


def build_storefront(M, coll):
    F = Facade(L(0.0, V_SF), -EN)          # s = u along the Bay 1 storefront line
    s0, s1 = U_C + CORNER_W, U_STEP
    d1 = s1 - SF_SIDE                      # grid | paired doors | sidelight (widths: constants)
    g1 = d1 - SF_DOORS
    cm = 0.5 * (s0 + g1)                   # the grid's single vertical mullion
    mb = MB()
    b = M["bronze"]
    w = 0.05
    frame_grid(mb, F, s0, g1, M, [cm])
    frame_grid(mb, F, d1, s1, M, [])
    F.box(mb, g1, d1, 0, 0.15, SF_ROWS[3] - w / 2, SF_ROWS[3] + w / 2, b)     # door head rail
    F.box(mb, g1, d1, 0, 0.15, Z_SLAB0 - 0.07, Z_SLAB0, b, skip_top=True)    # transom head rail
    leaf = (d1 - g1) / 2
    zt = SF_ROWS[3] - w / 2 - 0.005
    for k in range(2):                     # two glazed leaves: stiles 0.06, rails 0.18 / 0.06
        a0, a1 = g1 + k * leaf + 0.005, g1 + (k + 1) * leaf - 0.005
        for sa, sb, za, zb in ((a0, a0 + 0.06, 0.0, zt), (a1 - 0.06, a1, 0.0, zt),
                               (a0 + 0.06, a1 - 0.06, 0.0, 0.18), (a0 + 0.06, a1 - 0.06, zt - 0.06, zt)):
            F.box(mb, sa, sb, 0.035, 0.115, za, zb, b, skip_bot=True)
        sp = a1 - 0.11 if k == 0 else a0 + 0.11  # vertical pulls beside the meeting stiles
        F.box(mb, sp - 0.0125, sp + 0.0125, -0.06, -0.035, 0.90, 1.35, b)
        for zz in (0.93, 1.32):
            F.box(mb, sp - 0.01, sp + 0.01, -0.035, 0.035, zz - 0.01, zz + 0.01, b,
                  skip_top=True, skip_bot=True)
    emit("PGSC Bay 1 dark bronze storefront frame and paired doors", mb, coll, "exterior_storefront",
         "REF-01/REF-02: 2x4 grid, paired glazed doors under a glass transom, 1x4 sidelight; rails at "
         "0.10/0.725/1.385/2.045 m and widths 2.76/1.56/0.42 m are photo-derived estimates "
         "(door/sidelight RESEARCH ANSWER 2 Q2; grid and lobby corner u=-7.50 from the REF-01 "
         "camera solve)")
    mb = MB()
    F.box(mb, s0 + w, s1 - w, 0.065, 0.085, SF_ROWS[0], Z_SLAB0 - 0.07, M["glass"])
    emit("PGSC Bay 1 storefront glass", mb, coll, "exterior_glazing", "REF-01/REF-02")
    films = [  # (row 1 = top, column, material, word, cap height m, start / length as panel fraction)
        (1, 0, "film_gold", "PURDUE", 0.22, 0.04, 0.90), (1, 1, "film_photo", None, 0, 0, 0),
        (2, 0, "film_photo", None, 0, 0, 0), (2, 1, "film_green", "GRADUATE", 0.19, 0.03, 0.94),
        (3, 0, "film_blue", "STUDENT", 0.21, 0.04, 0.90), (3, 1, "film_photo", None, 0, 0, 0),
        (4, 0, "film_photo", None, 0, 0, 0), (4, 1, "film_red", "CENTER", 0.20, 0.10, 0.80)]
    mb = MB()
    zb = {1: (SF_ROWS[3] + w / 2, SF_ROWS[4] - w), 2: (SF_ROWS[2] + w / 2, SF_ROWS[3] - w / 2),
          3: (SF_ROWS[1] + w / 2, SF_ROWS[2] - w / 2), 4: (SF_ROWS[0], SF_ROWS[1] - w / 2)}
    cs = {0: (s0 + w, cm - w / 2), 1: (cm + w / 2, g1 - w)}
    for r, c, mk, word, cap, f0, fl in films:
        F.box(mb, cs[c][0], cs[c][1], 0.060, 0.062, zb[r][0], zb[r][1], M[mk])
        if word:
            width = cs[c][1] - cs[c][0]
            o = F.P(cs[c][0] + f0 * width, 0.0595)
            text_obj(f"PGSC window graphic lettering {word}", word, coll, M["film_text"],
                     Vector((o.x, o.y, (zb[r][0] + zb[r][1]) / 2 - cap / 2)), F.R, F.N, cap,
                     length=fl * width, role="exterior_graphics",
                     ev="REF-01/REF-02 2025 window graphics (word order top-down, sizes and colours "
                        "estimated from the photos)")
    emit("PGSC Bay 1 2025 window graphic panels", mb, coll, "exterior_graphics",
         "REF-01/REF-02: coloured panels PURDUE / GRADUATE / STUDENT / CENTER alternating with "
         "photo panels inside the 2x4 grid (2025 condition)")
    # brick corner pier, lobby NW brick wall (to the walkway end wall), NW-facing lobby glazing
    mb = MB()
    br, iw = M["brick"], M["i_wall"]
    mb.box(U_C, U_C + CORNER_W, V_SF - 0.04, V_SF + 0.25, 0.0, Z_SLAB0, br, zref=BRICK_ZREF,
           skip_top=True, skip_bot=True)
    mb.box(U_C, U_C + WALL_T, V_NWG, V_G + WALL_T, 0.0, Z_SLAB0, [br, iw, iw, br], zref=BRICK_ZREF,
           skip_top=True, skip_bot=True)
    emit("PGSC lobby brick corner pier and NW lobby wall", mb, coll, "exterior_walls",
         "REF-01 narrow brick corner column left of the graphics grid (u -7.50..-7.13, REF-01 "
         "camera solve, estimate); RESEARCH ANSWER 2 Q1: lobby NW wall glazed from the corner to "
         "v=-9.75, brick beyond (positions estimate)")
    G = Facade(L(U_C, 0.0), -EU)           # s = -v along the NW-facing lobby glazing
    g0s, g1s = -V_NWG, -(V_SF + 0.25)
    mb = MB()
    frame_grid(mb, G, g0s, g1s, M, [(g0s + g1s) / 2])
    emit("PGSC lobby NW-facing storefront frame", mb, coll, "exterior_storefront",
         "REF-02 dark 4-row glazing facing NW beside the storefront corner (RESEARCH ANSWER 2 Q1)")
    mb = MB()
    G.box(mb, g0s + w, g1s - w, 0.065, 0.085, SF_ROWS[0], Z_SLAB0 - 0.07, M["glass"])
    emit("PGSC lobby NW-facing glass", mb, coll, "exterior_glazing", "REF-02")


# ---------------------------------------------------------------- polygon helpers
def _left(t):
    return Vector((-t.y, t.x))


def chain_offset(pts, d, closed=False):
    """Mitred offset of a polyline (or ring) by d to the left = interior side of a CCW chain."""
    n = len(pts)
    out = []
    for i in range(n):
        has_prev, has_next = closed or i > 0, closed or i < n - 1
        t1 = (pts[i] - pts[i - 1]).normalized() if has_prev else None
        t2 = (pts[(i + 1) % n] - pts[i]).normalized() if has_next else None
        if t1 is not None and t2 is not None and abs(t1.x * t2.y - t1.y * t2.x) > 1e-6:
            out.append(line_x(pts[i] + _left(t1) * d, t1, pts[i] + _left(t2) * d, t2))
        else:
            out.append(pts[i] + _left(t2 if t2 is not None else t1) * d)
    return out


def clip_v(poly, vc, keep_below):
    """Sutherland-Hodgman clip of a 2D polygon by the facade line v = vc."""
    def inside(p):
        v = UV(p)[1]
        return v <= vc + 1e-9 if keep_below else v >= vc - 1e-9
    out = []
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]
        ia, ib = inside(a), inside(b)
        if ia:
            out.append(a)
        if ia != ib:
            va, vb = UV(a)[1], UV(b)[1]
            out.append(a.lerp(b, (vc - va) / (vb - va)))
    ded = []
    for p in out:
        if not ded or (p - ded[-1]).length > 1e-6:
            ded.append(p)
    if len(ded) > 2 and (ded[0] - ded[-1]).length < 1e-6:
        ded.pop()
    return ded


# ---------------------------------------------------------------- walls
def build_walls(M, coll, fp):
    br, iw = M["brick"], M["i_wall"]
    mb = MB()
    # Bay 1 / Bay 2 step wall (FID v4-v3): from Pier 2's back face to just behind the storefront
    mb.box(U_STEP, U_STEP + WALL_T, VF + PIER_W, V_SF + WALL_T, 0.0, Z_SLAB0, [None, iw, iw, br],
           zref=BRICK_ZREF, skip_top=True, skip_bot=True)
    # Bay 2 brick wall (FID v3-v2) with two 0.61 x 1.22 m windows in soldier-course panels
    ua, ub = U_STEP + WALL_T, 6.60
    edges = [ua] + [x for pair in WIN_U for x in pair] + [ub]
    v0, v1 = V_B2, V_B2 + WALL_T
    for k in range(0, len(edges), 2):        # solid piers of wall between the windows
        mb.box(edges[k], edges[k + 1], v0, v1, 0.0, Z_SLAB0, [br, br, iw, br], zref=BRICK_ZREF,
               skip_top=True, skip_bot=True)
    for wu0, wu1 in WIN_U:                    # window columns: brick, soldiers, opening, soldiers
        for z0, z1, key, zr in ((0.0, 6 * C, "brick", BRICK_ZREF), (6 * C, WIN_Z[0], "soldier", 6 * C),
                                (WIN_Z[1], 39 * C, "soldier", WIN_Z[1]),
                                (39 * C, Z_SLAB0, "brick", BRICK_ZREF)):
            m = M[key]
            mb.box(wu0, wu1, v0, v1, z0, z1, [m, None, iw, None], top=m, bot=m, zref=zr,
                   skip_top=z1 != WIN_Z[0], skip_bot=z0 != WIN_Z[1])
    # NW face: brick jamb pier between the open portal and the garage column at v6
    mb.box(U_NW, U_NW + T_F, V_JAMB, V_G, 0.0, Z_SOFFIT, [br, br, None, br], zref=BRICK_ZREF,
           skip_top=True, skip_bot=True)
    # walkway NE end: closed at the garage edge (simplification, see change_log / TODO_handoff)
    mb.box(U_NW + 0.15, U_C, V_G, V_G + WALL_T, 0.0, Z_SLAB0, [br, None, iw, None], zref=BRICK_ZREF,
           skip_top=True, skip_bot=True)
    emit("PGSC enclosure brick walls (step wall, Bay 2 wall, NW jamb pier, walkway end)", mb, coll,
         "exterior_walls", "REF-01: Bay 2 brick wall with two windows in soldier panels (2 soldiers "
         "below, 3 above, REF-13); RESEARCH ANSWER 2 Q1: NW jamb pier v -7.85..-6.79; walkway end "
         "wall at v6 is a simplification (the walkway continues into the garage bay)")
    mb = MB()
    fr = Facade(L(0.0, V_B2), -EN)
    for wu0, wu1 in WIN_U:
        fw = 0.05
        for s_a, s_b, z_a, z_b in ((wu0, wu0 + fw, WIN_Z[0], WIN_Z[1]), (wu1 - fw, wu1, WIN_Z[0], WIN_Z[1]),
                                   (wu0 + fw, wu1 - fw, WIN_Z[0], WIN_Z[0] + fw),
                                   (wu0 + fw, wu1 - fw, WIN_Z[1] - fw, WIN_Z[1])):
            fr.box(mb, s_a, s_b, 0.08, 0.14, z_a, z_b, M["bronze"])
        fr.box(mb, wu0 + fw, wu1 - fw, 0.10, 0.12, WIN_Z[0] + fw, WIN_Z[1] - fw, M["glass"])
    emit("PGSC Bay 2 windows (dark bronze frames, glass)", mb, coll, "exterior_glazing",
         "REF-01 two narrow windows in Bay 2 (0.61 x 1.22 m, sill 12 courses, head 30 courses, REF-13)")
    # hidden garage-side walls and the S wall: v2 -> v1 -> v0 -> v8 -> v7 -> v6 (interior on the left)
    outer = [L(ub, V_B2)] + fp
    inner = chain_offset(outer, WALL_T)
    mb, mc = MB(), MB()
    for i in range(len(outer) - 1):
        quad = [outer[i], outer[i + 1], inner[i + 1], inner[i]]
        mb.prism(quad, 0.0, Z_BRICK_TOP, [br, None, iw, None], zref=BRICK_ZREF, skip_top=True,
                 skip_bot=True)
        end = M["coping"] if i == 0 else None
        mc.prism(quad, Z_BRICK_TOP, Z_COPING, [M["coping"], None, M["coping"], end], skip_bot=True)
    emit("PGSC S wall and garage-side enclosure walls (GIS FID 526 v2-v1-v0-v8-v7-v6)", mb, coll,
         "exterior_walls", "GIS-01 ring; REF-12: windowless walls toward the garage; dossier: the S wall "
         "v2-v1 is unbroken brick (height = band top, estimate)")
    emit("PGSC flush metal coping on the enclosure walls", mc, coll, "exterior_trim",
         "flush (no overhang) so the asset stays inside the manifest bounds; colour as REF-01 coping")
    return outer


# ---------------------------------------------------------------- roof slab / arcade soffit
def build_roof(M, coll, fp):
    outline = [L(U_NW, VF), L(U_SE, VF)] + fp
    assert signed_area(outline) > 0, "roof outline must be CCW"
    ring = chain_offset(outline, 0.15, closed=True)
    v_back = VF + T_F

    def z_strip(x, y):
        v = UV(Vector((x, y)))[1]
        return ROOF_STRIP[0] + (v - v_back) * (ROOF_STRIP[1] - ROOF_STRIP[0]) / (V_G - v_back)

    mb = MB()
    for keep_below, ztop in ((True, z_strip), (False, None)):
        part = clip_v(ring, V_G, keep_below)
        if signed_area(part) < 0:
            part.reverse()
        sides = [None if abs(UV(part[i])[1] - V_G) < 1e-6 and abs(UV(part[(i + 1) % len(part)])[1] - V_G) < 1e-6
                 else M["soffit"] for i in range(len(part))]
        mb.prism(part, Z_SLAB0, Z_ROOF_FLAT, sides, top=M["roof"], bot=M["soffit"], ztop=ztop)
    emit("PGSC roof slab, arcade soffit and lobby ceiling", mb, coll, "exterior_roof",
         "soffit at 39 courses + 0.07 m (REF-01/REF-02 soffit set just above the band underside); "
         "strip roof 3.70-3.90 m behind the band, flat 3.90 m under the garage (estimates)")


# ---------------------------------------------------------------- soffit details, sign
def build_details(M, coll):
    mb = MB()
    for u in (-8.2, -5.8, -3.4):           # recessed downlights (REF-02 shows them in Bay 1)
        c = L(u, -12.49)
        mb.cyl(c, 0.095, Z_SLAB0 - 0.006, Z_SLAB0 - 0.001, M["letters"], seg=20, skip_top=True)
        mb.cyl(c, 0.070, Z_SLAB0 - 0.008, Z_SLAB0 - 0.006, M["lens"], seg=20, skip_top=True)
    emit("PGSC arcade recessed downlights", mb, coll, "exterior_lighting",
         "REF-02 recessed round downlights in the Bay 1 soffit (count and spacing estimate)")
    mb = MB()
    cu, cv = -9.25, -12.90                 # dome camera arm beside Pier 1 (REF-02)
    mb.cyl(L(cu, cv), 0.022, Z_SLAB0 - 0.11, Z_SLAB0 - 0.001, M["camera"], seg=12, skip_top=True)
    mb.box(cu - 0.05, cu + 0.13, cv - 0.045, cv + 0.045, Z_SLAB0 - 0.20, Z_SLAB0 - 0.11, M["camera"])
    emit("PGSC security camera under the soffit", mb, coll, "exterior_fixtures",
         "REF-02 black security camera hanging from the soffit next to Pier 1 (size estimate)")
    mb = MB()
    for b0, b1 in BENCH_U:                 # seat block on a recessed base, 0.19 m off the glass
        v1 = V_SF - 0.19
        v0 = v1 - 0.45
        mb.box(b0 + 0.10, b1 - 0.10, v0 + 0.08, v1 - 0.08, 0.0, 0.20, M["bench"],
               skip_top=True, skip_bot=True)
        mb.box(b0, b1, v0, v1, 0.20, 0.55, M["bench"])
    emit("PGSC precast concrete benches at the storefront", mb, coll, "exterior_site",
         "REF-01/REF-02: two light precast concrete block benches on recessed bases in front of "
         "the lobby storefront; u from REF-01 against the storefront ruler with parallax, size "
         "from REF-01 proportions (estimate)")
    mb = MB()                              # long bench centred in Bay 2: thick seat slab on 2 recessed legs
    (b0, b1), (v0, v1), (zl, zs) = BENCH2_U, BENCH2_V, BENCH2_Z
    for l0, l1 in BENCH2_LEGS:
        mb.box(l0, l1, v0 + 0.06, v1 - 0.06, 0.0, zl, M["bench"], skip_top=True, skip_bot=True)
    mb.box(b0, b1, v0, v1, zl, zs, M["bench"])
    emit("PGSC precast concrete bench in Bay 2", mb, coll, "exterior_site",
         "REF-01 native x 1407-1615: long light precast concrete bench, 0.33 m seat slab on two low "
         "block legs (x 1425-1461 / 1556-1599), centred between the Bay 2 windows; u and front v "
         "from the REF-01 camera solve (f 900) with the leg base read against the local wall base "
         "(estimate, about +-0.15 m in v); 0.45 m depth assumed (seat top not readable)")
    mb = MB()
    for wu0, wu1 in WIN_U:                 # one round planter centred under each Bay 2 window
        planter(mb, M, L((wu0 + wu1) * 0.5, PLANTER_V))
    ob = emit("PGSC round precast planters in Bay 2", mb, coll, "exterior_site",
              "REF-01 native x 1279-1344 / 1700-1801 and REF-11: two round light precast bowl planters "
              "(rounded foot) centred under the Bay 2 windows; diameter about 0.89 m, height about 0.53 m from "
              "the REF-01 camera solve (estimate); centre about 0.6 m off the wall from the base "
              "read against the local wall base (estimate, about +-0.2 m); flowers omitted "
              "(no-foliage rule), soil top only")
    smooth_curved(ob)


def planter(mb, M, c, seg=40):
    """Round bowl planter: rounded foot, straight body, flat rim annulus, inner lip, soil top."""
    ri, zs = PLANTER_IN

    def ring(r, z):
        return [(c.x + r * math.cos(2 * math.pi * k / seg), c.y + r * math.sin(2 * math.pi * k / seg), z)
                for k in range(seg)]
    rings = [ring(r, z) for r, z in PLANTER_PROFILE]
    ro, zr = PLANTER_PROFILE[-1]
    b1, i1, i0 = rings[-1], ring(ri, zr), ring(ri, zs)
    for k in range(seg):
        j = (k + 1) % seg
        for a, b in zip(rings, rings[1:]):
            mb.face([a[k], a[j], b[j], b[k]], M["bench"])       # foot and body, outward
        mb.face([b1[k], b1[j], i1[j], i1[k]], M["bench"])     # rim annulus, up
        mb.face([i0[j], i0[k], i1[k], i1[j]], M["bench"])     # inner lip, facing the axis
    mb.face(i0, M["soil"])                                    # soil, up


def smooth_curved(ob, angle=30.0):
    """Weld the per-face vertices and smooth-shade; edges sharper than angle stay crisp.
    (Mesh.set_sharp_from_angle is absent in Blender 5.2.3, so the edges are marked in bmesh.)"""
    if ob is None:
        return
    try:
        import bmesh
        me = ob.data
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        lim = math.radians(angle)
        for e in bm.edges:
            e.smooth = not (len(e.link_faces) == 2 and e.calc_face_angle(0.0) > lim)
        for f in bm.faces:
            f.smooth = True
        bm.to_mesh(me)                      # the mesh stays flat and unwelded if anything above fails
        bm.free()
        me.update()
    except Exception as exc:
        print("PGSC_WARNING smoothing skipped", ob.name, exc)


def build_sign(M, coll):
    o = L(SIGN_U0, VF)
    text_obj("PGSC fascia sign PURDUE GRADUATE STUDENT CENTER", "PURDUE GRADUATE STUDENT CENTER",
             coll, M["letters"], Vector((o.x, o.y, SIGN_Z)), EU, -EN, SIGN_CAP, length=SIGN_LEN,
             depth=0.025, standoff=0.02, role="exterior_signage", spacing=(1.10, 1.6),
             ev="REF-01/REF-02: one line of off-white dimensional capitals on the band, standing on "
                "the lower soldier course; cap height 3 courses (0.203 m); starts at Pier 1's SE face "
                "and runs 5.29 m (REF-01 camera solve at f 700-1100, scaled to this layout; estimate)")


SIGN_U0, SIGN_LEN = -9.40, 5.29
BENCH_U = [(-7.60, -6.60), (-5.65, -4.65)]   # REF-01 x 957-996 / 1035-1077 (estimate)
BENCH2_U, BENCH2_V, BENCH2_Z = (1.03, 3.26), (-13.86, -13.41), (0.13, 0.46)   # REF-01 x 1407-1615
BENCH2_LEGS = [(1.22, 1.64), (2.65, 3.07)]     # REF-01 x 1425-1461 / 1556-1599 (estimate)
PLANTER_V = -13.66                              # planter centres (REF-01 base offsets; estimate)
PLANTER_PROFILE = [(0.32, 0.0), (0.365, 0.018), (0.405, 0.055), (0.432, 0.11), (0.445, 0.18),
                   (0.445, 0.535)]              # (r, z) bowl profile (REF-01 x 1700-1801 outline; estimate)
PLANTER_IN = (0.385, 0.47)                      # inner lip radius, soil level (estimate)
SIGN_CAP = 3 * C
SIGN_Z = 42 * C + 0.01


# ---------------------------------------------------------------- interior (first pass, kept)
def cube(name, loc, dims, mat, collection, angle=0.0, bevel=0.0):
    """Verbatim first-pass helper so the carried-over interior objects stay identical."""
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dims
    obj.rotation_euler[2] = angle
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    for old in list(obj.users_collection):
        old.objects.unlink(obj)
    collection.objects.link(obj)
    if mat:
        obj.data.materials.append(mat)
    if bevel:
        mod = obj.modifiers.new("Soft dressed edges", "BEVEL")
        mod.width = bevel
        mod.segments = 2
        mod.affect = "EDGES"
        obj.modifiers.new("Weighted corner normals", "WEIGHTED_NORMAL")
    return obj


def build_interior(M, coll, pts, fp):
    ring = fp + [L(U_C, V_G), L(U_C, V_SF), L(U_STEP, V_SF), L(U_STEP, V_B2)]
    assert signed_area(ring) > 0, "enclosure ring must be CCW"
    ring = chain_offset(ring, 0.15, closed=True)   # floor edge inside the walls / behind the glass
    me = bpy.data.meshes.new("PGSC interior floor outline")
    me.from_pydata([(p.x, p.y, FLOOR_Z) for p in ring], [], [tuple(range(len(ring)))])
    me.materials.append(M["i_floor"])
    ob = bpy.data.objects.new("PGSC interior floor | schematic", me)
    coll.objects.link(ob)
    ob[EV], ob["pgsc_role"] = "first-pass floor plate at +0.12 m, clipped to the enclosed rooms", "interior"
    # Spatial estimates and fit-out derive from the interior dossier, REF-21–30.
    zpart=2.72
    wall=M["i_wall"]
    maple=mat_plain("PGSC natural maple",(.54,.34,.16),.55)
    charcoal=mat_plain("PGSC charcoal laminate",(.046,.049,.053),.48)
    olive=mat_plain("PGSC lounge olive",(.35,.4,.105),.77)
    tile=mat_plain("PGSC acoustic ceiling",(.77,.75,.70),.88)
    grid=mat_plain("PGSC ceiling grid",(.52,.51,.47),.8)
    linen=mat_plain("PGSC upholstered navy",(.06,.12,.205),.77)
    silver=mat_plain("PGSC satin steel",(.36,.38,.4),.38)
    white=mat_plain("PGSC screen field",(.89,.86,.81),.54)

    batches={}
    def box(name,x0,y0,x1,y1,z0,z1,material,local=False):
        if min(x1-x0,y1-y0,z1-z0)<.001:
            return
        key=(name,material)
        verts,faces=batches.setdefault(key,([],[]))
        corners=[L(u,v) if local else Vector((u,v)) for u,v in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))]
        start=len(verts)
        verts.extend([(q.x,q.y,z) for z in (z0,z1) for q in corners])
        faces.extend([tuple(start+i for i in f) for f in
            ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))])

    def area(name,u,v,z,w,watts,local=False):
        light=bpy.data.lights.new(name,"AREA")
        light.energy,light.shape,light.size,light.size_y=watts,"RECTANGLE",w,.59
        light.color=(1,.94,.84)
        ob=bpy.data.objects.new(name,light)
        coll.objects.link(ob)
        p=L(u,v) if local else Vector((u,v))
        ob.location=(p.x,p.y,z)
        ob.visible_camera=False
        ob.visible_glossy=False
        ob.visible_transmission=False

    def room(x0,y0,x1,y1,local=False,skip_south=False,door=None):
        # door tuple indicates side and near edge. Windowed outside faces belong
        # to the shell. Below is only this room's interior liner and ceiling.
        edges=[("west",y0,y1,x0),("east",y0,y1,x1),("north",x0,x1,y1)]
        if not skip_south: edges.append(("south",x0,x1,y0))
        for side,start,end,depth in edges:
            def piece(a,b,z0,z1):
                rect=(depth-.055,a,depth+.055,b) if side in ("west","east") else (a,depth-.055,b,depth+.055)
                box("PGSC partition",*rect,z0,z1,olive if side=="west" and x0>8 else wall,local)
            if door and side==door[0]:
                a=door[1]
                piece(start,a,FLOOR_Z,zpart)
                piece(a+.97,end,FLOOR_Z,zpart)
                piece(a,a+.97,2.12,zpart)
            else:
                piece(start,end,FLOOR_Z,zpart)
        box("PGSC suspended ceiling grid",x0,y0,x1,y1,zpart+.028,zpart+.05,grid,local)
        nx=max(1,round((x1-x0)/.61))
        ny=max(1,round((y1-y0)/.61))
        dx,dy=(x1-x0)/nx,(y1-y0)/ny
        for i in range(nx):
            for j in range(ny):
                a,b=x0+i*dx,y0+j*dy
                box("PGSC acoustic panel",a+.007,b+.007,a+dx-.007,b+dy-.007,zpart,zpart+.028,tile,local)
                if i%5==2 and j%5==2:
                    area("PGSC recessed troffer",a+dx/2,b+dy/2,zpart-.04,1.20,82,local)

    def table(x,y,w,d,local=False):
        box("PGSC laminate table",x-w/2,y-d/2,x+w/2,y+d/2,.731,.777,charcoal,local)
        for i in (-1,1):
            for j in (-1,1):
                u,v=x+i*(w/2-.10),y+j*(d/2-.09)
                box("PGSC table leg",u-.023,v-.023,u+.023,v+.023,FLOOR_Z,.733,silver,local)

    def chair(x,y,side=1,local=False):
        box("PGSC chair sled",x-.18,y-.03,x+.18,y+.03,.07,.10,silver,local)
        box("PGSC chair stem",x-.04,y-.04,x+.04,y+.04,.09,.43,silver,local)
        box("PGSC chair cushion",x-.21,y-.22,x+.21,y+.22,.43,.49,linen,local)
        z=y+side*.19
        box("PGSC chair back",x-.19,z-.03,x+.19,z+.03,.48,.90,charcoal,local)

    room(-7.13,-11.65,-2.45,-6.70,True,True,("east",-7.9))
    room(-2.34,-12.75,2.48,-6.70,True,True,("west",-7.9))
    room(-1.60,-13.38,6.93,-3.32,False,True,("east",-6.3))
    room(-1.60,-3.15,3.89,1.73,False,True,("east",.18))
    room(8.65,-11.6,14.8,-3.07,False,False,("west",-7.3))
    room(-4.8,2,-1.75,6.3,False,False,("south",-3.55))

    # Reception counter follows the photographed convex face.
    for i in range(12):
        x=-6.92+i*.23
        center=-8.84-.31*math.sin(math.pi*(i+.5)/12)
        box("PGSC segmented maple reception face",x,center,x+.231,center+.50,.08,1.03,maple,True)
        box("PGSC charcoal reception cap",x-.018,center-.054,x+.245,center+.55,1.03,1.083,charcoal,True)
    amber=mat_plain("PGSC amber pendant",(.68,.245,.035),.29)
    for i in range(6):
        x=-6.81+i*.42
        box("PGSC amber pendant",x-.079,-8.87,x+.079,-8.71,2.06,2.24,amber,True)
        area("PGSC warm reception pendant",x,-8.79,2.05,.12,17,True)

    table(.05,-9.80,3.55,1.2,True)
    for i in range(6):
        for side in (-1,1):
            chair(-1.36+i*.56,-9.80+side*.89,side,True)
    box("PGSC 108 wall display",-2.267,-10.85,-2.238,-9.09,1.13,2.15,charcoal,True)

    for y in (-11.7,-9.43,-7.1,-4.8):
        for x in (.1,3.65):
            table(x,y,2.93,.71)
            for u in (-.94,0,.94):
                chair(x+u,y+.58)
    for x in (.05,4.23):
        box("PGSC 105 retractable projection screen",x-.04,-3.39,x+2.25,-3.35,1.33,2.55,white)
    for x in (-1.34,-.72,-.1,.52,1.14,1.76,2.38,3.0):
        box("PGSC kitchen maple base",x,-2.98,x+.59,-2.41,.07,.88,maple)
        box("PGSC kitchen recessed pull",x+.22,-2.42,x+.43,-2.384,.74,.766,silver)
    box("PGSC kitchen stone counter",-1.39,-3.00,3.64,-2.36,.88,.923,charcoal)
    box("PGSC pass-through counter",-1.37,-3.28,3.62,-3.00,1.018,1.055,silver)
    for x in (-1.29,3.49):
        box("PGSC pass-through side channel",x,-3.265,x+.05,-3.165,1.05,2.14,silver)
    for y in (-10.02,-7.55,-4.83):
        box("PGSC 120 banquette seat",12.13,y-.86,14.43,y-.25,.28,.54,linen)
        box("PGSC 120 banquette back",12.13,y-.90,14.43,y-.77,.48,1.05,linen)
        table(13.24,y+.16,1.85,.66)
        chair(13.16,y+.82)
    box("PGSC lounge coffee cabinet",8.80,-6.30,9.37,-4.55,.06,.92,maple)
    box("PGSC lounge coffee worktop",8.76,-6.35,9.40,-4.50,.92,.97,charcoal)
    table(-3.31,4.10,1.8,.9)
    for x in (-3.68,-2.98):
        for side in (-1,1):
            chair(x,4.10+side*.74,side)
    # Photo-visible fittings for Room 108, the Lounge and student kitchen.
    bright_maple=mat_plain("PGSC kitchen honey maple",(.65,.44,.22),.56)
    near_black=mat_plain("PGSC black appliance enamel",(.023,.023,.025),.27)
    slate=mat_plain("PGSC rose taupe carpet",(.36,.24,.20),.89)
    textile=mat_plain("PGSC sage cushion",(.38,.43,.225),.83)
    for x0,y0,x1,y1,local in [(-2.25,-12.69,2.40,-6.77,True),
                                (-1.52,-13.25,6.86,-3.39,False),
                                (8.72,-11.52,14.71,-3.14,False)]:
        box("PGSC fitted carpet",x0,y0,x1,y1,.031,.040,slate,local)
    box("PGSC black refrigerator",-1.48,-2.48,-.55,-1.39,.041,1.87,near_black)
    box("PGSC chrome refrigerator handle",-.60,-2.55,-.56,-2.45,.73,1.66,silver)
    for x in (-1.48,-.79,-.10,.59,1.28,1.97,2.66,3.35):
        box("PGSC tall maple upper cabinet",x,1.22,x+.63,1.638,1.54,2.49,bright_maple)
        box("PGSC maple base cabinet",x,1.02,x+.63,1.64,.045,.88,bright_maple)
        box("PGSC kitchen cabinet handle",x+.49,1.00,x+.54,1.035,.63,.792,silver)
        box("PGSC upper cabinet handle",x+.49,1.18,x+.54,1.22,1.60,1.73,silver)
    box("PGSC rear black counter",-1.50,.99,3.84,1.65,.88,.933,near_black)
    box("PGSC countertop microwave",-.84,1.02,-.30,1.45,.934,1.30,near_black)
    box("PGSC microwave trim",-.82,1.00,-.32,1.02,1.002,1.271,silver)
    box("PGSC kitchen steel sink",1.6,1.03,2.36,1.54,.932,.948,silver)
    box("PGSC sink bowl",1.66,1.087,2.30,1.48,.948,.957,near_black)
    box("PGSC raised faucet",1.95,1.464,2.01,1.51,.949,1.277,silver)
    box("PGSC faucet spout",1.95,1.30,2.01,1.51,1.243,1.277,silver)
    box("PGSC 108 whiteboard",2.414,-11.1,2.43,-8.09,1.02,2.26,white,True)
    box("PGSC 108 whiteboard tray",2.34,-11.11,2.435,-8.07,.996,1.031,silver,True)
    for y in (-8.99,-6.08):
        for x in (10.2,13.1):
            box("PGSC lounge wood frame",x-.94,y-.32,x+.94,y+.32,.24,.34,maple)
            for u in (-.93,.93):
                for v in (-.31,.28):
                    box("PGSC lounge frame post",x+u-.037,y+v-.038,x+u+.037,y+v+.038,.037,.69,maple)
                box("PGSC lounge armrest",x+u-.06,y-.39,x+u+.06,y+.34,.65,.701,maple)
            box("PGSC lounge sage seat",x-.9,y-.318,x+.9,y+.30,.341,.493,textile)
            side=.29 if x>11 else -.31
            box("PGSC lounge sage back",x-.9,y+side-.035,x+.9,y+side+.06,.49,1.0,textile)
    for y in (-10.91,-7.37,-3.71):
        box("PGSC lounge bulletin frame",14.70,y-.47,14.745,y+.47,1.13,2.20,charcoal)
        box("PGSC lounge notice board",14.68,y-.42,14.71,y+.42,1.18,2.15,maple)
        for j,z in enumerate((1.32,1.58,1.86)):
            box("PGSC notice sheet",14.676,y-.27+j*.035,14.684,y-.04+j*.035,z,z+.235,white)
    box("PGSC lounge wall display",11.34,-3.16,13.12,-3.128,1.16,2.19,near_black)
    for (name,material),(verts,faces) in batches.items():
        data=bpy.data.meshes.new(name)
        data.from_pydata(verts,[],faces)
        data.materials.append(material)
        obj=bpy.data.objects.new(name,data)
        coll.objects.link(obj)
        obj[EV]="Ground floor evidence REF-21 through REF-30"
        obj["pgsc_role"]="interior"
    return ring


# ---------------------------------------------------------------- main
MANIFEST_XY = ((-17.118, 15.634), (-14.799, 13.577))
EXPECTED_UV = [(8.385, 13.384), (20.443, 3.154), (6.767, -12.972), (-4.618, -12.986), (-4.611, -11.798),
               (-10.300, -11.766), (-10.274, -6.788), (-10.182, 8.986), (4.622, 8.854)]


def setup_scene(rev, anchor):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0      # no .blend1 next to the asset
    scene = bpy.context.scene
    scene.name = SCENE_NAME
    scene["asset_id"] = ASSET_ID
    scene["coordinate_frame"] = "local; Placement marker supplies campus XY"
    scene["placement_origin_xy_m"] = list(anchor)
    scene["sp_revision"] = rev
    scene.unit_settings.system = "METRIC"
    scene.render.engine = "CYCLES"
    scene.render.resolution_x, scene.render.resolution_y = 1500, 1000
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    world = bpy.data.worlds.new("PGSC neutral daylight")
    try:
        world.use_nodes = True
    except Exception:
        pass
    nt = world.node_tree
    bg = next((n for n in nt.nodes if n.type == "BACKGROUND"), None)
    if bg is None:
        bg = nt.nodes.new("ShaderNodeBackground")
        wo = next((n for n in nt.nodes if n.type == "OUTPUT_WORLD"), None) or nt.nodes.new("ShaderNodeOutputWorld")
        nt.links.new(bg.outputs[0], wo.inputs[0])
    bg.inputs["Color"].default_value = (0.36, 0.44, 0.56, 1.0)
    bg.inputs["Strength"].default_value = 0.48
    scene.world = world
    return scene


def main():
    out, rev, report_path = args()
    src, anchor, pts = load_footprint()
    dev = [round((Vector(UV(p)) - Vector(e)).length, 4) for p, e in zip(pts, EXPECTED_UV)]
    if len(pts) != 9 or max(dev) > 0.05:
        raise RuntimeError(f"FID 526 ring differs from the frame used for the constants: {dev}")
    fp = [L(U_SE, V_B2), pts[1], pts[0], pts[8], pts[7], L(U_NW, V_G)]   # v2', v1, v0, v8, v7, v6'
    scene = setup_scene(rev, anchor)
    coll = bpy.data.collections.new(COLLECTION_NAME)
    coll["asset_id"] = ASSET_ID
    coll["coordinate_frame"] = "local; Placement marker supplies campus XY"
    coll["placement_origin_xy_m"] = list(anchor)
    coll["sp_revision"] = rev
    scene.collection.children.link(coll)
    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    coll.objects.link(root)
    M = make_materials()
    build_arcade(M, coll)
    build_storefront(M, coll)
    build_walls(M, coll, fp)
    build_roof(M, coll, fp)
    build_details(M, coll)
    build_sign(M, coll)
    build_interior(M, coll, pts, fp)
    for ob in coll.all_objects:
        if ob is not root:
            ob.parent = root
    bpy.context.view_layer.update()
    geo = [o for o in coll.all_objects if o.type == "MESH"]
    corners = [o.matrix_world @ Vector(c) for o in geo for c in o.bound_box]
    bmin = [round(min(c[i] for c in corners), 4) for i in range(3)]
    bmax = [round(max(c[i] for c in corners), 4) for i in range(3)]
    inside = all(MANIFEST_XY[i][0] - 1e-3 <= bmin[i] and bmax[i] <= MANIFEST_XY[i][1] + 1e-3
                 for i in range(2)) and bmin[2] >= -1e-6
    if not inside:
        print("PGSC_WARNING bounds outside the manifest:", bmin, bmax)
    no_mat = [o.name for o in geo if not o.data.materials or any(m is None for m in o.data.materials)]
    if no_mat:
        print("PGSC_WARNING meshes without material:", no_mat)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True)
    report = {"asset_id": ASSET_ID, "revision": rev, "out": str(out), "footprint_source": str(src),
              "fid_vertex_deviation_m": dev, "objects": len(coll.all_objects), "meshes": len(geo),
              "vertices": sum(len(o.data.vertices) for o in geo),
              "faces": sum(len(o.data.polygons) for o in geo),
              "materials": len(bpy.data.materials), "bounds_min": bmin, "bounds_max": bmax,
              "inside_manifest_xy": inside, "meshes_without_material": no_mat,
              "constants": {"VF": VF, "Z_SOFFIT": Z_SOFFIT, "Z_SLAB0": Z_SLAB0, "Z_BRICK_TOP": Z_BRICK_TOP,
                            "Z_COPING": Z_COPING, "U_C": U_C, "V_NWG": V_NWG, "V_JAMB": V_JAMB,
                            "SIGN": [SIGN_U0, SIGN_LEN, SIGN_CAP, SIGN_Z]}}
    print("PGSC_BUILD_REPORT " + json.dumps(report))
    if report_path:
        Path(report_path).parent.mkdir(parents=True, exist_ok=True)
        Path(report_path).write_text(json.dumps(report, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()

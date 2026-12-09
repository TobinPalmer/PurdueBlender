"""Fresh-open Cycles Metal GPU render + verifier-parity technical audit suite for R202 Alpha Chi Omega (revision_r02)."""
from __future__ import annotations
import bpy, bmesh, math, json, hashlib, time, datetime
from collections import defaultdict
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT_DIR = Path("/Users/tobin/Documents/Code/Blender/PurdueMap")
ASSET_ID = "alpha_chi_omega_fid765"
BLEND = ROOT_DIR / "modular/buildings" / f"{ASSET_ID}.blend"
REV_DIR = ROOT_DIR / "audit" / ASSET_ID / "second_pass/revision_r02"
EXT_DIR = REV_DIR / "renders_exterior"
INT_DIR = REV_DIR / "renders_interior"
EXT_DIR.mkdir(parents=True, exist_ok=True)
INT_DIR.mkdir(parents=True, exist_ok=True)

THETA = math.radians(46.28)
CT, ST = math.cos(THETA), math.sin(THETA)


def W(u: float, v: float, z: float) -> Vector:
    return Vector((u * CT - v * ST, u * ST + v * CT, z))


def compute_sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def build_bvh(objs):
    av, ap, info = [], [], []
    for o in objs:
        base = len(av); mw = o.matrix_world
        for v in o.data.vertices: av.append(mw @ v.co)
        for p in o.data.polygons:
            vs = list(p.vertices)
            mn = o.data.materials[p.material_index].name if p.material_index < len(o.data.materials) else "?"
            for k in range(1, len(vs) - 1):
                ap.append((base + vs[0], base + vs[k], base + vs[k + 1]))
                info.append((o.name, mn))
    return BVHTree.FromPolygons(av, ap), info


def run_fresh_open_audit(sha: str) -> dict:
    scene = bpy.context.scene
    coll = bpy.data.collections.get(f"Asset_{ASSET_ID}")
    root = bpy.data.objects.get(f"AssetRoot_{ASSET_ID}")
    meshes = [o for o in coll.objects if o.type == "MESH"] if coll else []
    lights = [o for o in coll.objects if o.type == "LIGHT"] if coll else []
    solid_objs = [o for o in meshes if "Glazing" not in o.name]

    min_v = Vector((1e9, 1e9, 1e9)); max_v = Vector((-1e9, -1e9, -1e9))
    for o in meshes:
        for c in o.bound_box:
            wc = o.matrix_world @ Vector(c)
            min_v.x = min(min_v.x, wc.x); min_v.y = min(min_v.y, wc.y); min_v.z = min(min_v.z, wc.z)
            max_v.x = max(max_v.x, wc.x); max_v.y = max(max_v.y, wc.y); max_v.z = max(max_v.z, wc.z)

    flat = [m.name for m in bpy.data.materials if not m.use_nodes or len(m.node_tree.nodes) <= 2]
    packed = [i.name for i in bpy.data.images if i.packed_file]
    unpacked = [i.name for i in bpy.data.images if not i.packed_file and i.source != "GENERATED"]

    # 1. Centroid-referenced outward normal check (exact verifier-1 parity)
    closed_total = 0; inverted_total = 0
    for o in solid_objs:
        bm = bmesh.new(); bm.from_mesh(o.data)
        bm.faces.ensure_lookup_table(); bm.edges.ensure_lookup_table()
        vis = set()
        for f in bm.faces:
            if f.index in vis: continue
            comp = []; st = [f]; vis.add(f.index)
            while st:
                cur = st.pop(); comp.append(cur)
                for e in cur.edges:
                    for nf in e.link_faces:
                        if nf.index not in vis: vis.add(nf.index); st.append(nf)
            if len(comp) >= 4 and all(len(e.link_faces) == 2 for fc in comp for e in fc.edges):
                closed_total += 1
                vset = list({v for fc in comp for v in fc.verts})
                ctr = sum((o.matrix_world @ v.co for v in vset), Vector()) / len(vset)
                vol = 0.0
                for fc in comp:
                    vs = [(o.matrix_world @ v.co) - ctr for v in fc.verts]
                    for k in range(1, len(vs) - 1):
                        vol += vs[0].dot(vs[k].cross(vs[k + 1]))
                if vol < 0:
                    inverted_total += 1
        bm.free()

    # 2. Exterior glazing + DEEP 3F dormer continuity check (exact verifier-1 parity)
    bvh_all, _ = build_bvh(solid_objs)
    bvh_roof, _ = build_bvh([bpy.data.objects["AXO_MansardRoof"]])
    bvh_f3s, _ = build_bvh([bpy.data.objects["AXO_F3_Structure"]])
    gobj = bpy.data.objects["AXO_ExteriorGlazing"]
    mw_g = gobj.matrix_world
    blocked_panes = 0; d3_tot = 0; d3_roof = 0; d3_wall = 0
    for p in gobj.data.polygons:
        vs = [mw_g @ gobj.data.vertices[vi].co for vi in p.vertices]
        if len(vs) < 4: continue
        n = (vs[1] - vs[0]).cross(vs[2] - vs[0]).normalized()
        ctr = sum(vs, Vector()) / len(vs)
        ho = 0; hi = 0
        for a in (0.25, 0.5, 0.75):
            for b in (0.25, 0.5, 0.75):
                pt = (1-a)*(1-b)*vs[0] + a*(1-b)*vs[1] + a*b*vs[2] + (1-a)*b*vs[3]
                if bvh_all.ray_cast(pt + n * 0.015, n, 0.35)[0] is not None: ho += 1
                if bvh_all.ray_cast(pt - n * 0.015, -n, 0.25)[0] is not None: hi += 1
        if ho >= 7 or hi >= 7:
            blocked_panes += 1
        if ctr.z > 7.2:
            d3_tot += 1
            if bvh_roof.ray_cast(ctr - n * 0.02, -n, 4.0)[0] is not None: d3_roof += 1
            if bvh_f3s.ray_cast(ctr - n * 0.02, -n, 2.2)[0] is not None: d3_wall += 1

    # 3. Strict 2D-clipped SAT 4mm & 6mm
    tris = []
    for o in solid_objs:
        mw = o.matrix_world; me = o.data
        for p in me.polygons:
            vs = [mw @ me.vertices[vi].co for vi in p.vertices]
            mn = me.materials[p.material_index].name if p.material_index < len(me.materials) else "?"
            for k in range(1, len(vs) - 1):
                a, b, c = vs[0], vs[k], vs[k + 1]
                cr = (b - a).cross(c - a)
                if cr.length * 0.5 < 1e-6: continue
                tris.append((o.name, mn, a, b, c, cr.normalized()))

    def tri_ov(a0, a1, a2, b0, b1, b2, n):
        ax = a1 - a0
        if ax.length < 1e-7: return 0.0
        u = ax.normalized(); v = n.cross(u)
        prj = lambda pt: ((pt - a0).dot(u), (pt - a0).dot(v))
        poly = [prj(b0), prj(b1), prj(b2)]
        clip = [prj(a0), prj(a1), prj(a2)]
        if (clip[1][0]-clip[0][0])*(clip[2][1]-clip[0][1]) - (clip[1][1]-clip[0][1])*(clip[2][0]-clip[0][0]) < 0:
            clip = [clip[0], clip[2], clip[1]]
        for i in range(3):
            p1, p2 = clip[i], clip[(i+1)%3]
            ex, ey = p2[0]-p1[0], p2[1]-p1[1]
            out = []
            if not poly: return 0.0
            for j in range(len(poly)):
                c1, c2 = poly[j], poly[(j+1)%len(poly)]
                d1 = ex*(c1[1]-p1[1]) - ey*(c1[0]-p1[0])
                d2 = ex*(c2[1]-p1[1]) - ey*(c2[0]-p1[0])
                if d1 >= -1e-9:
                    out.append(c1)
                    if d2 < -1e-9:
                        t = d1 / (d1 - d2); out.append((c1[0] + t*(c2[0]-c1[0]), c1[1] + t*(c2[1]-c1[1])))
                elif d2 >= -1e-9:
                    t = d1 / (d1 - d2); out.append((c1[0] + t*(c2[0]-c1[0]), c1[1] + t*(c2[1]-c1[1])))
            poly = out
        if len(poly) < 3: return 0.0
        ar = sum(poly[i][0]*poly[(i+1)%len(poly)][1] - poly[(i+1)%len(poly)][0]*poly[i][1] for i in range(len(poly)))
        return abs(ar) * 0.5

    va, fa = [], []
    for _, _, a, b, c, _ in tris:
        base = len(va); va.extend([a, b, c]); fa.append((base, base+1, base+2))
    tbvh = BVHTree.FromPolygons(va, fa, epsilon=0.0065)
    c4 = {"diff": 0, "cross": 0, "same": 0}; c6 = {"diff": 0, "cross": 0, "same": 0}
    for i, j in tbvh.overlap(tbvh):
        if i >= j: continue
        oa, ma, a0, a1, a2, na = tris[i]
        ob, mb, b0, b1, b2, nb = tris[j]
        if na.dot(nb) < 0.96: continue
        sep = abs((b0 - a0).dot(na))
        if sep > 0.006: continue
        if tri_ov(a0, a1, a2, b0, b1, b2, na) < 0.0001: continue
        cat = "diff" if ma != mb else ("cross" if oa != ob else "same")
        c6[cat] += 1
        if sep <= 0.004: c4[cat] += 1

    # 4. Image UV orientation
    img_mats = {m.name for m in bpy.data.materials if m.use_nodes and any(n.type == "TEX_IMAGE" for n in m.node_tree.nodes)}
    uv_tot = 0; uv_mir = 0
    for o in solid_objs:
        me = o.data; uvl = me.uv_layers.active
        if not uvl: continue
        for p in me.polygons:
            mn = me.materials[p.material_index].name if p.material_index < len(me.materials) else "?"
            if mn not in img_mats or len(p.loop_indices) < 3: continue
            uv_tot += 1
            l0, l1, l2 = p.loop_indices[0], p.loop_indices[1], p.loop_indices[2]
            du1, dv1 = uvl.data[l1].uv.x - uvl.data[l0].uv.x, uvl.data[l1].uv.y - uvl.data[l0].uv.y
            du2, dv2 = uvl.data[l2].uv.x - uvl.data[l0].uv.x, uvl.data[l2].uv.y - uvl.data[l0].uv.y
            if du1 * dv2 - dv1 * du2 < -1e-6:
                uv_mir += 1

    # 5. Grouped furnishing floating audit (> 18 mm to structural/shell/trim BVH)
    struct_objs = [o for o in solid_objs if "Furnishings" not in o.name]
    furn_objs = [o for o in solid_objs if "Furnishings" in o.name]
    bvh_struct, _ = build_bvh(struct_objs)
    furn_islands_tot = 0; float_groups_cnt = 0
    for o in furn_objs:
        me = o.data; mw = o.matrix_world
        bm = bmesh.new(); bm.from_mesh(me)
        bm.faces.ensure_lookup_table(); bm.verts.ensure_lookup_table()
        vis = set(); isls = []
        for f in bm.faces:
            if f.index in vis: continue
            cf = []; cv = set(); st = [f]; vis.add(f.index)
            while st:
                cur = st.pop(); cf.append(cur)
                for v in cur.verts: cv.add(v.index)
                for e in cur.edges:
                    for nf in e.link_faces:
                        if nf.index not in vis: vis.add(nf.index); st.append(nf)
            pts = [mw @ bm.verts[vi].co for vi in cv]
            isls.append({
                "pts": pts,
                "bb": (min(p.x for p in pts), max(p.x for p in pts),
                       min(p.y for p in pts), max(p.y for p in pts),
                       min(p.z for p in pts), max(p.z for p in pts)),
            })
        bm.free()
        furn_islands_tot += len(isls)
        parent = list(range(len(isls)))
        def find(a):
            while parent[a] != a: parent[a] = parent[parent[a]]; a = parent[a]
            return a
        pad = 0.020
        for i in range(len(isls)):
            x0, x1, y0, y1, z0, z1 = isls[i]["bb"]
            for j in range(i + 1, len(isls)):
                ox0, ox1, oy0, oy1, oz0, oz1 = isls[j]["bb"]
                if ox1 >= x0-pad and ox0 <= x1+pad and oy1 >= y0-pad and oy0 <= y1+pad and oz1 >= z0-pad and oz0 <= z1+pad:
                    ri, rj = find(i), find(j)
                    if ri != rj: parent[ri] = rj
        groups = {}
        for i in range(len(isls)):
            groups.setdefault(find(i), []).append(i)
        for g_idxs in groups.values():
            g_pts = [p for idx in g_idxs for p in isls[idx]["pts"]]
            md = 999.0
            for p in g_pts:
                loc, _, _, d = bvh_struct.find_nearest(p, 2.0)
                if loc is not None and d < md:
                    md = d
                    if md <= 0.018: break
            if md > 0.018:
                float_groups_cnt += 1

    # 6. Floor diagnostics (verifier-1 parity)
    floor_diag = {}
    for fname in ("AXO_F1_Structure", "AXO_F2_Structure", "AXO_F3_Structure"):
        obj = bpy.data.objects[fname]
        floor_mats = defaultdict(float)
        mw = obj.matrix_world
        for p in obj.data.polygons:
            mi = p.material_index
            mname = obj.data.materials[mi].name if (0 <= mi < len(obj.data.materials) and obj.data.materials[mi]) else "NONE"
            n = (mw.to_3x3() @ p.normal).normalized()
            c = mw @ p.center
            if n.z > 0.9:
                floor_mats[f"{mname}@z={round(c.z,2)}"] += p.area
        floor_diag[fname] = {k: round(v, 2) for k, v in sorted(floor_mats.items(), key=lambda x: -x[1])[:8]}

    return {
        "asset_id": ASSET_ID,
        "revision": "revision_r02",
        "blend_path": str(BLEND.relative_to(ROOT_DIR)),
        "blend_sha256": sha,
        "blend_bytes": BLEND.stat().st_size,
        "blender_version": bpy.app.version_string,
        "scene_name": scene.name,
        "collection_name": coll.name if coll else None,
        "root_name": root.name if root else None,
        "object_count": len(coll.objects) if coll else 0,
        "mesh_count": len(meshes),
        "light_count": len(lights),
        "invisible_lights": sum(1 for l in lights if not l.visible_camera),
        "total_verts": sum(len(o.data.vertices) for o in meshes),
        "total_faces": sum(len(o.data.polygons) for o in meshes),
        "cameras_in_blend": len(bpy.data.cameras),
        "fonts_in_blend": len(bpy.data.fonts),
        "libraries_in_blend": len(bpy.data.libraries),
        "packed_images": len(packed),
        "unpacked_images": unpacked,
        "materials_total": len(bpy.data.materials),
        "flat_2node_materials": len(flat),
        "local_bounds_m": {
            "x": [round(min_v.x, 4), round(max_v.x, 4)],
            "y": [round(min_v.y, 4), round(max_v.y, 4)],
            "z": [round(min_v.z, 4), round(max_v.z, 4)],
        },
        "closed_shells_total": closed_total,
        "closed_shells_inverted": inverted_total,
        "exterior_glazing_panes": len(gobj.data.polygons),
        "exterior_glazing_short_blocked": blocked_panes,
        "dormer_3f_total": d3_tot,
        "dormer_3f_roof_blocked": d3_roof,
        "dormer_3f_wall_blocked": d3_wall,
        "sat_4mm_sameN": c4,
        "sat_6mm_sameN": c6,
        "image_uv_quads_total": uv_tot,
        "image_uv_quads_mirrored": uv_mir,
        "furnishing_islands_total": furn_islands_tot,
        "floating_groups_gt18mm": float_groups_cnt,
        "floor_diagnostics": floor_diag,
        "all_gates_pass": (
            scene.name == f"Building_{ASSET_ID}"
            and coll is not None and root is not None
            and len(bpy.data.cameras) == 0 and len(bpy.data.fonts) == 0 and len(bpy.data.libraries) == 0
            and len(unpacked) == 0 and len(flat) == 0
            and inverted_total == 0 and blocked_panes == 0
            and d3_roof == 0 and d3_wall == 0
            and sum(c4.values()) == 0 and sum(c6.values()) == 0
            and uv_mir == 0 and float_groups_cnt == 0
        ),
    }


def setup_cycles(scene):
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = (d.type == "METAL")
    scene.cycles.device = "GPU"
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 8
    scene.cycles.transparent_max_bounces = 8
    scene.cycles.sample_clamp_indirect = 5.0
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    scene.view_settings.exposure = 0.0
    scene.render.image_settings.file_format = "PNG"


def setup_world(scene, sun_elev_deg=38.0, sun_rot_deg=118.0, strength=0.15):
    w = bpy.data.worlds.new("RenderWorld")
    scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = strength
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(sun_elev_deg)
    sky.sun_rotation = math.radians(sun_rot_deg)
    if hasattr(sky, "air_density"):
        sky.air_density = 1.15
    if hasattr(sky, "dust_density"):
        sky.dust_density = 0.9
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    return sky, bg


def add_temp_ground_plane(scene):
    me = bpy.data.meshes.new("_TmpLawn")
    verts = [W(-70, -70, -0.025), W(70, -70, -0.025), W(70, 70, -0.025), W(-70, 70, -0.025),
             W(-2.7, -17.78, -0.008), W(+2.85, -17.78, -0.008), W(+2.85, -12.10, -0.008), W(-2.7, -12.10, -0.008),
             W(-34.0, -19.5, -0.008), W(+34.0, -19.5, -0.008), W(+34.0, -17.80, -0.008), W(-34.0, -17.80, -0.008)]
    faces = [(0, 1, 2, 3), (4, 5, 6, 7), (8, 9, 10, 11)]
    me.from_pydata(verts, [], faces)
    m_lawn = bpy.data.materials.new("_TmpLawnMat"); m_lawn.use_nodes = True
    bsdf = m_lawn.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.055, 0.115, 0.032, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.94
    m_walk = bpy.data.materials.new("_TmpWalkMat"); m_walk.use_nodes = True
    bsdf2 = m_walk.node_tree.nodes["Principled BSDF"]
    bsdf2.inputs["Base Color"].default_value = (0.48, 0.46, 0.42, 1.0)
    bsdf2.inputs["Roughness"].default_value = 0.88
    me.materials.append(m_lawn); me.materials.append(m_walk)
    me.polygons[0].material_index = 0
    me.polygons[1].material_index = 1
    me.polygons[2].material_index = 1
    obj = bpy.data.objects.new("_TmpLawn", me)
    scene.collection.objects.link(obj)
    return obj


def make_cam(scene, name="_RenderCam"):
    cd = bpy.data.cameras.new(name)
    co = bpy.data.objects.new(name, cd)
    scene.collection.objects.link(co)
    scene.camera = co
    return co


def aim_cam(co, loc: Vector, tgt: Vector, lens: float = 32.0, ortho_scale: float | None = None):
    co.location = loc
    direction = (tgt - loc)
    if ortho_scale is not None:
        co.data.type = "ORTHO"
        co.data.ortho_scale = ortho_scale
        if abs(direction.normalized().z) > 0.999:
            co.rotation_euler = (0.0, 0.0, 0.0)
        else:
            co.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    else:
        co.data.type = "PERSP"
        co.data.lens = lens
        co.data.clip_start = 0.08
        co.data.clip_end = 500.0
        co.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def main():
    t_start = time.time()
    sha = compute_sha256(BLEND)
    bpy.ops.wm.open_mainfile(filepath=str(BLEND))
    audit = run_fresh_open_audit(sha)
    print("FRESH_OPEN_AUDIT:", json.dumps(audit, indent=2))
    (REV_DIR / "fresh_open_check.json").write_text(json.dumps(audit, indent=2) + "\n")
    if not audit["all_gates_pass"]:
        raise RuntimeError("Technical gates FAILED — aborting render!")

    scene = bpy.context.scene
    setup_cycles(scene)
    sky, bg = setup_world(scene, sun_elev_deg=36.0, sun_rot_deg=128.0, strength=0.14)
    add_temp_ground_plane(scene)
    cam = make_cam(scene)

    rendered = []

    def shoot(path: Path, loc: Vector, tgt: Vector, lens=32.0, res=(1280, 800), samples=44,
              ortho=None, sun_rot=None, sun_elev=None, bg_str=None, exp=0.0):
        if sun_rot is not None: sky.sun_rotation = math.radians(sun_rot)
        if sun_elev is not None: sky.sun_elevation = math.radians(sun_elev)
        if bg_str is not None: bg.inputs["Strength"].default_value = bg_str
        scene.view_settings.exposure = exp
        scene.render.resolution_x, scene.render.resolution_y = res
        scene.cycles.samples = samples
        aim_cam(cam, loc, tgt, lens=lens, ortho_scale=ortho)
        scene.render.filepath = str(path)
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        dt = round(time.time() - t0, 2)
        rendered.append({"file": str(path.relative_to(REV_DIR)), "res": list(res), "samples": samples, "sec": dt})
        print(f"RENDERED {path.name} ({dt}s)")

    # ------------------------------------------------------------------
    # 12 EXTERIOR RENDERS (including patio fireplace back probe_02 & 2F balcony French door closeup)
    # ------------------------------------------------------------------
    shoot(EXT_DIR / "ext_01_front_se_hero.png",              W(0.0, -37.0, 5.2),   W(0.0, -4.0, 4.8),  lens=34, res=(1440, 900), samples=32, sun_rot=128, sun_elev=34, bg_str=0.14)
    shoot(EXT_DIR / "ext_02_sw_oblique_hero.png",            W(-28.0, -29.5, 5.0), W(-1.0, -3.5, 5.0), lens=32, res=(1440, 900), samples=32, sun_rot=138, sun_elev=34, bg_str=0.14)
    shoot(EXT_DIR / "ext_03_ne_oblique_patio.png",           W(+27.5, -26.5, 6.2), W(+1.5, -1.5, 4.8), lens=32, res=(1440, 900), samples=28, sun_rot=92,  sun_elev=36, bg_str=0.14)
    shoot(EXT_DIR / "ext_04_nw_rear_golf.png",               W(-4.0, +42.0, 6.5),  W(0.0, +4.0, 4.8),  lens=34, res=(1280, 800), samples=28, sun_rot=295, sun_elev=36, bg_str=0.15)
    shoot(EXT_DIR / "ext_05_sw_end_elev.png",                W(-40.0, -2.0, 5.2),  W(-8.0, -2.0, 5.2), lens=36, res=(1280, 800), samples=28, sun_rot=195, sun_elev=34, bg_str=0.15)
    shoot(EXT_DIR / "ext_06_ne_end_elev.png",                W(+39.0, +1.5, 5.2),  W(+6.0, +1.5, 4.8), lens=36, res=(1280, 800), samples=28, sun_rot=62,  sun_elev=36, bg_str=0.15)
    shoot(EXT_DIR / "ext_07_closeup_portico_pediment.png",   W(+0.2, -21.8, 4.4),  W(+0.1, -10.5, 5.4), lens=36, res=(1440, 900), samples=32, sun_rot=125, sun_elev=32, bg_str=0.14)
    shoot(EXT_DIR / "ext_08_closeup_rear_patio_fireplace.png", W(+10.8, +14.8, 3.6), W(+11.2, +5.4, 2.0), lens=28, res=(1440, 900), samples=32, sun_rot=58, sun_elev=38, bg_str=0.15)
    shoot(EXT_DIR / "ext_08b_probe02_patio_fp_back.png",     Vector((12.5, 22.5, 6.2)), Vector((1.5, 9.5, 3.8)), lens=32, res=(1280, 800), samples=28, sun_rot=45, sun_elev=38, bg_str=0.15)
    shoot(EXT_DIR / "ext_09_aerial_oblique_se.png",          W(-26.0, -34.0, 26.0), W(0.0, +1.0, 4.0), lens=34, res=(1280, 800), samples=28, sun_rot=130, sun_elev=40, bg_str=0.14)
    shoot(EXT_DIR / "ext_10_aerial_oblique_nw.png",          W(+28.0, +32.0, 25.0), W(0.0, +1.5, 4.0), lens=34, res=(1280, 800), samples=28, sun_rot=45,  sun_elev=40, bg_str=0.14)
    shoot(EXT_DIR / "ext_11_aerial_nadir_top.png",           Vector((1.0, -1.5, 60.0)), Vector((1.0, -1.5, 0.0)), ortho=48.0, res=(1100, 1100), samples=24, sun_rot=135, sun_elev=48, bg_str=0.15)

    # ------------------------------------------------------------------
    # 20 INTERIOR ROOM + VERIFICATION PROBE RENDERS (including exact probe_03..probe_07 & probe_10 angles!)
    # ------------------------------------------------------------------
    shoot(INT_DIR / "int_01_1f_grand_foyer.png",             W(+3.5, -7.8, 1.85),  W(-1.6, -3.5, 1.75), lens=22, res=(1280, 800), samples=28, sun_rot=130, sun_elev=35, bg_str=0.22, exp=0.45)
    shoot(INT_DIR / "int_01b_probe04_foyer_stair_soffit.png", Vector((6.0, -4.8, 1.70)), Vector((0.8, -5.2, 2.55)), lens=24, res=(1280, 800), samples=28, sun_rot=135, sun_elev=32, bg_str=0.22, exp=0.40)
    shoot(INT_DIR / "int_02_1f_formal_living.png",           W(-6.2, -4.4, 1.80),  W(-15.0, -5.8, 1.45), lens=21, res=(1280, 800), samples=28, sun_rot=130, sun_elev=35, bg_str=0.22, exp=0.45)
    shoot(INT_DIR / "int_02b_probe05_living_piano.png",      Vector((-3.2, -10.4, 1.55)), Vector((-0.2, -12.6, 0.90)), lens=28, res=(1280, 800), samples=28, sun_rot=135, sun_elev=32, bg_str=0.22, exp=0.40)
    shoot(INT_DIR / "int_03_1f_rec_billiard_lounge.png",     W(-3.4, +3.2, 1.85),  W(-3.4, +13.5, 1.55), lens=20, res=(1440, 900), samples=32, sun_rot=250, sun_elev=35, bg_str=0.22, exp=0.45)
    shoot(INT_DIR / "int_04_1f_dining_room_patio.png",       W(+1.2, +2.4, 1.85),  W(+6.4, +9.2, 1.45), lens=21, res=(1440, 900), samples=32, sun_rot=60,  sun_elev=38, bg_str=0.18, exp=0.35)
    shoot(INT_DIR / "int_05_1f_chapter_library.png",         W(+6.2, -7.6, 1.80),  W(+10.4, -4.6, 1.30), lens=22, res=(1280, 800), samples=28, sun_rot=125, sun_elev=35, bg_str=0.22, exp=0.45)
    shoot(INT_DIR / "int_06_1f_commercial_kitchen.png",      W(+8.6, +0.3, 1.85),  W(+14.8, -1.0, 1.35), lens=21, res=(1280, 800), samples=28, sun_rot=60,  sun_elev=38, bg_str=0.22, exp=0.45)
    shoot(INT_DIR / "int_06b_probe03_kitchen_sink.png",      Vector((6.5, 6.3, 1.95)), Vector((11.2, 10.8, 1.15)), lens=26, res=(1280, 800), samples=28, sun_rot=135, sun_elev=32, bg_str=0.22, exp=0.40)
    shoot(INT_DIR / "int_07_1f_house_director.png",          W(-8.2, +0.4, 1.80),  W(-13.4, -0.6, 1.25), lens=22, res=(1280, 800), samples=24, sun_rot=250, sun_elev=35, bg_str=0.22, exp=0.45)
    shoot(INT_DIR / "int_08_2f_gallery_balcony.png",         W(-1.8, -4.5, 5.15),  W(+1.2, -9.8, 4.90), lens=22, res=(1280, 800), samples=28, sun_rot=128, sun_elev=36, bg_str=0.18, exp=0.35)
    shoot(INT_DIR / "int_09_2f_carnation_bathroom.png",      W(+5.2, +4.4, 5.15),  W(+1.4, +6.6, 4.80), lens=20, res=(1280, 800), samples=28, sun_rot=60,  sun_elev=38, bg_str=0.22, exp=0.40)
    shoot(INT_DIR / "int_09b_probe06_bath_fixtures.png",     Vector((-3.2, 6.8, 5.15)), Vector((0.5, 4.4, 4.75)), lens=24, res=(1280, 800), samples=28, sun_rot=135, sun_elev=32, bg_str=0.22, exp=0.40)
    shoot(INT_DIR / "int_09c_2f_shower_alcove.png",          W(+3.6, +4.6, 5.15),  W(+4.2, +8.4, 5.05), lens=24, res=(1280, 800), samples=28, sun_rot=60,  sun_elev=38, bg_str=0.22, exp=0.40)
    shoot(INT_DIR / "int_10_2f_bedroom_suite.png",           W(-11.2, -4.4, 5.10), W(-13.8, -7.2, 4.65), lens=21, res=(1280, 800), samples=24, sun_rot=130, sun_elev=35, bg_str=0.22, exp=0.45)
    shoot(INT_DIR / "int_10b_probe10_2f_ne1_art.png",        Vector((11.2, 2.4, 5.25)), Vector((9.19, 0.59, 5.30)), lens=28, res=(1280, 800), samples=24, sun_rot=135, sun_elev=32, bg_str=0.22, exp=0.45)
    shoot(INT_DIR / "int_11_3f_cold_air_dorm.png",           W(-11.0, -5.0, 8.40), W(-16.0, -1.5, 7.80), lens=21, res=(1280, 800), samples=28, sun_rot=130, sun_elev=38, bg_str=0.22, exp=0.45)
    shoot(INT_DIR / "int_12_3f_laundry_room.png",            W(-2.2, +6.8, 8.40),  W(-5.2, +3.4, 7.85), lens=21, res=(1280, 800), samples=28, sun_rot=250, sun_elev=38, bg_str=0.22, exp=0.45)
    shoot(INT_DIR / "int_12b_probe07_3f_laundry.png",        Vector((-7.3, -0.7, 8.40)), Vector((-4.6, 1.2, 7.80)), lens=25, res=(1280, 800), samples=28, sun_rot=250, sun_elev=35, bg_str=0.22, exp=0.45)
    shoot(INT_DIR / "int_13_3f_central_mansard_lounge.png",  W(+0.2, -2.5, 8.40),  W(-7.8, -7.2, 7.90), lens=21, res=(1280, 800), samples=28, sun_rot=130, sun_elev=38, bg_str=0.22, exp=0.45)

    # ------------------------------------------------------------------
    # 3 UNCROPPED FULL-FLOOR ARCHITECTURAL CUTAWAYS (clean geometric bmesh bisect_plane)
    # ------------------------------------------------------------------
    cut_specs = [
        ("cutaway_f1.png", 2.85, ["AXO_MansardRoof", "AXO_F2_Structure", "AXO_F2_Furnishings", "AXO_F3_Structure", "AXO_F3_Furnishings"]),
        ("cutaway_f2.png", 6.15, ["AXO_MansardRoof", "AXO_F3_Structure", "AXO_F3_Furnishings"]),
        ("cutaway_f3.png", 9.15, ["AXO_MansardRoof"]),
    ]
    for fname, zcut, hide_names in cut_specs:
        bpy.ops.wm.open_mainfile(filepath=str(BLEND))
        scene = bpy.context.scene
        setup_cycles(scene)
        sky, bg = setup_world(scene, sun_elev_deg=55.0, sun_rot_deg=125.0, strength=0.18)
        cam = make_cam(scene)
        for hn in hide_names:
            o = bpy.data.objects.get(hn)
            if o: o.hide_render = True
        for o in bpy.data.objects:
            if o.type != "MESH" or o.hide_render:
                continue
            bm = bmesh.new()
            bm.from_mesh(o.data)
            geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
            if geom:
                bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0.0, 0.0, zcut), plane_no=(0.0, 0.0, 1.0),
                                       clear_outer=True)
            bm.to_mesh(o.data)
            bm.free()
            o.data.update()
        shoot(INT_DIR / fname, W(-14.0, -34.0, 38.0), W(0.0, +2.0, zcut - 1.4),
              ortho=42.0, res=(1400, 1100), samples=28, sun_rot=125, sun_elev=55, bg_str=0.18, exp=0.15)

    meta = {
        "asset_id": ASSET_ID,
        "revision": "revision_r02",
        "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "blend_path": str(BLEND.relative_to(ROOT_DIR)),
        "blend_sha256": sha,
        "blend_bytes": BLEND.stat().st_size,
        "blender_version": bpy.app.version_string,
        "render_engine": "CYCLES_METAL_GPU",
        "total_render_seconds": round(time.time() - t_start, 2),
        "exterior_renders": [r for r in rendered if r["file"].startswith("renders_exterior")],
        "interior_renders": [r for r in rendered if r["file"].startswith("renders_interior")],
        "technical_gates": audit,
    }
    (REV_DIR / "metadata.json").write_text(json.dumps(meta, indent=2) + "\n")
    print(f"ALL {len(rendered)} RENDERS COMPLETE in {meta['total_render_seconds']}s! SHA256={sha}")


if __name__ == "__main__":
    main()

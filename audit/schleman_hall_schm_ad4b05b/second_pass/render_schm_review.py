"""
Review, Reopen Verification, Matched Exterior, 100%-Native Interior & Cutaway Floor-Plan Renderer
for Helen B. Schleman Hall (massing_schleman_hall_schm_ad4b05b, GIS FID 224).
Usage:
  blender --background --threads 2 --python audit/massing_schleman_hall_schm_ad4b05b/second_pass/render_schm_review.py < /dev/null -- r01 16 [--only=name1,name2]
"""

import bpy
import os
import sys
import json
import math
import hashlib
from mathutils import Vector

BLEND_REL = os.path.join("modular", "buildings", "massing_schleman_hall_schm_ad4b05b.blend")
COL_NAME = "Asset_massing_schleman_hall_schm_ad4b05b"
ROOT_NAME = "AssetRoot_massing_schleman_hall_schm_ad4b05b"

CX = -127.8054
CY = -176.7655
THETA = math.radians(1.2786)
COS_T = math.cos(THETA)
SIN_T = math.sin(THETA)


def uvz(u, v, z):
    return Vector((CX + u * COS_T - v * SIN_T, CY + u * SIN_T + v * COS_T, z))


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()


def setup_cycles(sc, rx=1000, ry=640, samples=16, exposure=0.0):
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 8
    sc.cycles.diffuse_bounces = 4
    sc.cycles.glossy_bounces = 3
    sc.cycles.transmission_bounces = 6
    sc.cycles.transparent_max_bounces = 8
    sc.render.resolution_x = rx
    sc.render.resolution_y = ry
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'None'
    sc.view_settings.exposure = exposure


def set_world(sc, color, strength):
    w = sc.world or bpy.data.worlds.new("SCHM_RevWorld")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (*color, 1.0)
    bg.inputs["Strength"].default_value = strength
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def add_cam(sc, loc, target, lens=28, ortho=None):
    for o in list(sc.collection.objects):
        if o.type == 'CAMERA':
            bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new("SCHM_RevCam")
    cd.lens = lens
    cd.clip_start = 0.05
    cd.clip_end = 2000.0
    if ortho:
        cd.type = 'ORTHO'
        cd.ortho_scale = ortho
    co = bpy.data.objects.new("SCHM_RevCam", cd)
    sc.collection.objects.link(co)
    co.location = loc
    d = Vector(target) - Vector(loc)
    co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.camera = co
    return co


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    rev = argv[0] if argv else "r01"
    samples = int(argv[1]) if len(argv) > 1 else 16
    only_set = None
    for a in argv:
        if a.startswith("--only="):
            only_set = set(x.strip() for x in a.split("=", 1)[1].split(",") if x.strip())

    blend_abs = os.path.abspath(BLEND_REL)
    rev_dir = os.path.abspath(os.path.join("audit", "massing_schleman_hall_schm_ad4b05b", "second_pass", f"revision_{rev}"))
    ext_dir = os.path.join(rev_dir, "renders")
    int_dir = os.path.join(rev_dir, "renders_interior")
    os.makedirs(ext_dir, exist_ok=True)
    os.makedirs(int_dir, exist_ok=True)

    digest = sha256(blend_abs)
    bpy.ops.wm.open_mainfile(filepath=blend_abs)
    sc = bpy.context.scene
    col = bpy.data.collections.get(COL_NAME)
    assert col is not None, f"Missing collection {COL_NAME}"
    objs = list(col.all_objects)
    root = bpy.data.objects.get(ROOT_NAME)

    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    materialless = []
    for o in objs:
        if o.type == 'MESH':
            if not o.data.materials:
                materialless.append(o.name)
            for c in o.bound_box:
                wc = o.matrix_world @ Vector(c)
                mn = Vector((min(mn.x, wc.x), min(mn.y, wc.y), min(mn.z, wc.z)))
                mx = Vector((max(mx.x, wc.x), max(mx.y, wc.y), max(mx.z, wc.z)))

    ext_imgs = [img.name for img in bpy.data.images if not img.packed_file and img.filepath]
    leaked = [o.name for o in bpy.data.objects if o not in objs]
    report = {
        "building_id": "massing_schleman_hall_schm_ad4b05b",
        "revision": rev,
        "asset_path": "modular/buildings/massing_schleman_hall_schm_ad4b05b.blend",
        "asset_sha256": digest,
        "scene": sc.name,
        "collection": COL_NAME,
        "root_identity": (root is not None and tuple(round(v, 4) for v in root.location) == (0.0, 0.0, 0.0)),
        "object_count": len(objs),
        "mesh_count": sum(1 for o in objs if o.type == 'MESH'),
        "light_count": sum(1 for o in objs if o.type == 'LIGHT'),
        "leaked_objects_outside_collection": leaked,
        "material_count": len(bpy.data.materials),
        "materialless_meshes": materialless,
        "unpacked_external_images": ext_imgs,
        "bounds_min_m": [round(v, 4) for v in mn],
        "bounds_max_m": [round(v, 4) for v in mx],
        "size_m": [round(v, 4) for v in (mx - mn)],
        "blender_version": bpy.app.version_string,
    }
    with open(os.path.join(rev_dir, "reopen_verification.json"), "w") as f:
        json.dump(report, f, indent=2)
    print("REOPEN REPORT:", json.dumps(report, indent=2))

    # Neutral daylight environment & ground plane at Z=-0.02 (ZERO fake interior helper lights!)
    setup_cycles(sc, rx=1000, ry=640, samples=samples, exposure=-0.25)
    set_world(sc, (0.64, 0.74, 0.88), 0.70)
    bpy.ops.mesh.primitive_plane_add(size=400, location=(CX, CY, -0.02))
    g = bpy.context.active_object
    g.name = "SCHM_RevGround"
    gm = bpy.data.materials.new("SCHM_RevGroundMat")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.30, 0.31, 0.28, 1.0)
    g.data.materials.append(gm)

    sun_d = bpy.data.lights.new("SCHM_RevSun", 'SUN')
    sun_d.energy = 3.0
    sun_d.angle = math.radians(1.8)
    sun = bpy.data.objects.new("SCHM_RevSun", sun_d)
    sc.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(46), 0.0, math.radians(-38))

    # 1. Matched-Angle Exterior Views
    ext_views = {
        "matched_east_portal_detail": (uvz(18.5, 12.2, 2.2), uvz(9.8, 12.4, 3.1), 38),
        "matched_se_oval_1185": (uvz(46.0, -40.0, 2.6), uvz(4.0, -2.0, 7.2), 34),
        "matched_west_founders_1180": (uvz(-46.0, 34.0, 2.6), uvz(-4.0, 1.0, 7.2), 34),
        "matched_sw_arch_detail_1182": (uvz(-22.5, -15.5, 2.5), uvz(-11.2, -10.9, 6.2), 32),
        "matched_south_se_2019": (uvz(17.5, -41.5, 2.0), uvz(-2.0, -26.8, 6.4), 28),
    }
    for nm, (loc, tgt, lens) in ext_views.items():
        if only_set is not None and nm not in only_set:
            continue
        # Adjust sun azimuth nicely for West views so West facade is sunlit too!
        if "west" in nm or "sw" in nm:
            sun.rotation_euler = (math.radians(46), 0.0, math.radians(125))
        else:
            sun.rotation_euler = (math.radians(46), 0.0, math.radians(-38))
        add_cam(sc, loc, tgt, lens=lens)
        sc.render.filepath = os.path.join(ext_dir, nm + ".png")
        bpy.ops.render.render(write_still=True)
        print("Rendered exterior matched:", nm)

    # 2. 100%-Native Eye-Level Interior Perspectives (ZERO external fill lights!)
    sun.rotation_euler = (math.radians(44), 0.0, math.radians(115))  # golden daylight through West arches & East windows
    setup_cycles(sc, rx=1000, ry=640, samples=samples, exposure=0.45)
    int_views = {
        "int_east_vestibule": (uvz(2.4, -12.4, 2.05), uvz(9.6, -12.35, 1.95), 24),
        "int_west_arched_stairwell": (uvz(-6.50, -12.35, 7.65), uvz(-10.95, -10.90, 8.95), 20),
        "int_1f_corridor": (uvz(0.0, -12.5, 2.05), uvz(0.0, 10.0, 1.95), 24),
        "int_1f_classroom_112": (uvz(10.5, -25.2, 2.10), uvz(2.5, -15.0, 1.70), 24),
        "int_1f_sw_lounge_113": (uvz(-10.8, -15.8, 2.10), uvz(-4.0, -23.5, 1.55), 24),
        "int_2f_odos_reception_207": (uvz(3.0, -3.5, 6.05), uvz(5.8, 4.4, 6.00), 24),
        "int_2f_osrr_conference_216": (uvz(10.8, -25.2, 6.10), uvz(1.2, -18.5, 5.75), 24),
        "int_2f_sls_library": (uvz(-10.8, -15.6, 6.05), uvz(-3.0, -23.5, 5.60), 24),
        "int_3f_hub_315": (uvz(-2.5, 1.2, 10.10), uvz(-6.8, 6.8, 9.85), 22),
    }
    for nm, (loc, tgt, lens) in int_views.items():
        if only_set is not None and nm not in only_set:
            continue
        add_cam(sc, loc, tgt, lens=lens)
        sc.render.filepath = os.path.join(int_dir, nm + ".png")
        bpy.ops.render.render(write_still=True)
        print("Rendered interior eye-level:", nm)

    # 3. Crisp Orthographic Cutaway Floor Plans (Floors 1, 2, 3)
    setup_cycles(sc, rx=840, ry=1280, samples=max(12, samples // 2), exposure=0.25)
    set_world(sc, (0.86, 0.88, 0.91), 0.90)
    sun_d.energy = 1.6
    sun.rotation_euler = (math.radians(20), 0.0, math.radians(25))

    def set_col_hide(cname, hide):
        c = bpy.data.collections.get(cname)
        if c:
            c.hide_render = hide
            for o in list(c.all_objects):
                if o is not None:
                    o.hide_render = hide

    cutaways = [
        ("cutaway_floor3", 11.65, ["SCHM_Roof"], ["SCHM_Ceiling_Floor3"]),
        ("cutaway_floor2", 7.75, ["SCHM_Roof", "SCHM_Interior_Floor3"], []),
        ("cutaway_floor1", 3.75, ["SCHM_Roof", "SCHM_Interior_Floor3", "SCHM_Interior_Floor2"], []),
    ]
    for nm, z_cut, hide_cols, hide_objs in cutaways:
        if only_set is not None and nm not in only_set:
            continue
        for cn in ("SCHM_Roof", "SCHM_Interior_Floor3", "SCHM_Interior_Floor2", "SCHM_Interior_Floor1"):
            set_col_hide(cn, cn in hide_cols)
        for on in ("SCHM_Ceiling_Floor3",):
            ob = bpy.data.objects.get(on)
            if ob:
                ob.hide_render = (on in hide_objs)
        cam = add_cam(sc, uvz(0.0, 0.0, 65.0), uvz(0.0, 0.0, 0.0), ortho=62.0)
        cam.data.clip_start = 65.0 - z_cut
        cam.data.clip_end = 100.0
        sc.render.filepath = os.path.join(int_dir, nm + ".png")
        bpy.ops.render.render(write_still=True)
        print("Rendered cutaway:", nm)


if __name__ == "__main__":
    main()

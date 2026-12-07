"""Reopen-verification, matched exterior close-ups, and interior review renderer
for Stanley Coulter Hall (stanley_coulter_hall).

Usage:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" --background --threads 2 \
      --python audit/stanley_coulter_hall/second_pass/render_sc_review.py < /dev/null -- r01
"""
import os
import sys
import json
import math
import hashlib
import bpy
from mathutils import Vector

BLEND_REL = "modular/buildings/stanley_coulter_hall.blend"
ROT_RAD = math.radians(0.8904531075037848)
COS_R = math.cos(ROT_RAD)
SIN_R = math.sin(ROT_RAD)


def uvz(u, v, z):
    return Vector((u * COS_R - v * SIN_R, u * SIN_R + v * COS_R, z))


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def setup_cycles(sc, rx=1000, ry=640, samples=24, exposure=-0.35):
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception:
        pass
    sc.cycles.max_bounces = 6
    sc.cycles.diffuse_bounces = 3
    sc.cycles.glossy_bounces = 3
    sc.cycles.transmission_bounces = 6
    sc.cycles.transparent_max_bounces = 6
    sc.render.resolution_x = rx
    sc.render.resolution_y = ry
    sc.render.film_transparent = False
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'None'
    sc.view_settings.exposure = exposure


def set_world(sc, sky_rgb=(0.62, 0.72, 0.86), strength=0.65):
    w = bpy.data.worlds.new("SC_ReviewWorld")
    w.use_nodes = True
    nt = w.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value = (*sky_rgb, 1.0)
    bg.inputs[1].default_value = strength
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs[0], out.inputs[0])
    sc.world = w


def add_cam(sc, loc, target, lens=28, ortho=None):
    for o in list(bpy.data.objects):
        if o.name.startswith("SC_RevCam"):
            bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new("SC_RevCam")
    cd.lens = lens
    cd.clip_start = 0.05
    cd.clip_end = 2000.0
    if ortho:
        cd.type = 'ORTHO'
        cd.ortho_scale = ortho
    co = bpy.data.objects.new("SC_RevCam", cd)
    sc.collection.objects.link(co)
    co.location = loc
    d = Vector(target) - Vector(loc)
    co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.camera = co
    return co


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    rev = argv[0] if argv else "r01"
    samples = int(argv[1]) if len(argv) > 1 else 24
    cutaways_only = "--cutaways-only" in argv
    only_set = None
    for a in argv:
        if a.startswith("--only="):
            only_set = set(x.strip() for x in a.split("=", 1)[1].split(",") if x.strip())

    blend_abs = os.path.abspath(BLEND_REL)
    rev_dir = os.path.abspath(os.path.join("audit", "stanley_coulter_hall", "second_pass", f"revision_{rev}"))
    ext_dir = os.path.join(rev_dir, "renders")
    int_dir = os.path.join(rev_dir, "renders_interior")
    os.makedirs(ext_dir, exist_ok=True)
    os.makedirs(int_dir, exist_ok=True)

    digest = sha256(blend_abs)
    bpy.ops.wm.open_mainfile(filepath=blend_abs)
    sc = bpy.context.scene
    col = bpy.data.collections.get("Asset_stanley_coulter_hall")
    assert col is not None, "Missing Asset_stanley_coulter_hall collection!"

    # Verify portability & bounds
    dg = bpy.context.evaluated_depsgraph_get()
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    materialless = []
    objs = list(col.all_objects)
    for o in objs:
        if o.type in {'MESH', 'CURVE', 'FONT'}:
            oe = o.evaluated_get(dg)
            for c in oe.bound_box:
                w = oe.matrix_world @ Vector(c)
                mn = Vector(map(min, mn, w))
                mx = Vector(map(max, mx, w))
            if o.type == 'MESH' and len(o.data.materials) == 0:
                materialless.append(o.name)

    ext_imgs = [im.filepath for im in bpy.data.images if not im.packed_file and im.filepath]
    root = bpy.data.objects.get("AssetRoot_stanley_coulter_hall")
    report = {
        "building_id": "stanley_coulter_hall",
        "revision": rev,
        "asset_path": BLEND_REL,
        "asset_sha256": digest,
        "collection": col.name,
        "root_identity": (list(root.location) == [0, 0, 0] and list(root.scale) == [1, 1, 1]) if root else False,
        "object_count": len(objs),
        "mesh_count": sum(1 for o in objs if o.type == 'MESH'),
        "light_count": sum(1 for o in objs if o.type == 'LIGHT'),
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

    # Add neutral ground plane & sun for exterior matched-angle views
    setup_cycles(sc, rx=1000, ry=640, samples=samples, exposure=-0.30)
    set_world(sc, (0.62, 0.72, 0.86), 0.65)
    bpy.ops.mesh.primitive_plane_add(size=300, location=(0, 0, -0.02))
    g = bpy.context.active_object
    g.name = "SC_RevGround"
    gm = bpy.data.materials.new("SC_RevGroundMat")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.30, 0.31, 0.28, 1.0)
    g.data.materials.append(gm)

    sun_d = bpy.data.lights.new("SC_RevSun", 'SUN')
    sun_d.energy = 2.8
    sun_d.angle = math.radians(2.0)
    sun = bpy.data.objects.new("SC_RevSun", sun_d)
    sc.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(48), 0.0, math.radians(32))

    # 1. Matched-angle Exterior Close-ups & Courtyard Oblique
    if not cutaways_only:
        ext_views = {
            "matched_south_portico": (uvz(-7.5, -35.5, 2.2), uvz(1.2, -21.7, 4.6), 30),
            "matched_ne_corner": (uvz(39.0, 41.5, 2.4), uvz(20.5, 22.0, 5.2), 28),
            "matched_north_service": (uvz(4.0, 41.0, 2.2), uvz(-8.0, 28.5, 4.8), 28),
            "matched_courtyard_oblique": (uvz(-18.0, -18.0, 32.0), uvz(0.0, 6.0, 4.0), 30),
        }
        for nm, (loc, tgt, lens) in ext_views.items():
            if only_set is not None and nm not in only_set:
                continue
            add_cam(sc, loc, tgt, lens=lens)
            sc.render.filepath = os.path.join(ext_dir, nm + ".png")
            bpy.ops.render.render(write_still=True)
            print("Rendered exterior matched:", nm)

        # 2. Eye-level Interior Perspectives (well-lit with interior lights + exterior sun/sky!)
        setup_cycles(sc, rx=1000, ry=640, samples=samples, exposure=1.25)
        int_views = {
            "int_lobby_1H02": (uvz(0.0, -13.8, 4.10), uvz(0.0, -21.2, 3.25), 24),
            "int_south_gallery_2H01": (uvz(-12.8, -19.8, 7.95), uvz(6.0, -20.2, 8.05), 24),
            "int_lecture_SC239": (uvz(1.2, -14.8, 8.70), uvz(5.5, -3.5, 7.55), 24),
            "int_lab_SC231": (uvz(-8.8, -16.8, 7.95), uvz(-2.5, -4.0, 7.45), 24),
            "int_basement_rotunda": (uvz(0.0, 2.1, 1.45), uvz(0.0, 6.6, 1.25), 22),
            "int_sc136_lounge": (uvz(3.7, -14.3, 4.10), uvz(6.8, -20.6, 3.85), 24),
            "int_north_lab_179": (uvz(7.8, 15.2, 4.15), uvz(16.0, 21.8, 3.55), 24),
        }
        for nm, (loc, tgt, lens) in int_views.items():
            if only_set is not None and nm not in only_set:
                continue
            add_cam(sc, loc, tgt, lens=lens)
            sc.render.filepath = os.path.join(int_dir, nm + ".png")
            bpy.ops.render.render(write_still=True)
            print("Rendered interior eye-level:", nm)

    # 3. Cutaway Floor Plans (Top-down orthographic per floor — clean architectural diagram!)
    setup_cycles(sc, rx=1000, ry=960, samples=max(16, samples // 2), exposure=0.20)
    set_world(sc, (0.85, 0.87, 0.90), 0.9)
    sun_d.energy = 1.6
    sun.rotation_euler = (math.radians(20), 0.0, math.radians(25))

    # Helper to hide/unhide collections & clip exterior walls cleanly using a boolean/visibility approach
    # Even cleaner: hide upper collections + roof, and for Basement/1F hide ceilings/upper floor meshes!
    def set_col_hide(cname, hide):
        c = bpy.data.collections.get(cname)
        if c:
            c.hide_render = hide
            for o in list(c.all_objects):
                if o is not None:
                    o.hide_render = hide

    # Hide roof for all cutaways
    set_col_hide("SC_Roof", True)
    # Create an orthographic camera looking straight down from Z=65, using clip_start to slice cleanly!
    # Wait: Cycles camera clip_start slices EVERYTHING above z_cut cleanly!! Let's use clip_start = 65 - z_cut!
    cutaways = [
        ("cutaway_floor2", 9.65, ["SC_Roof"], ["SC_Ceiling_Floor2"]),
        ("cutaway_floor1", 5.80, ["SC_Roof", "SC_Interior_Floor2"], []),
        ("cutaway_basement", 2.15, ["SC_Roof", "SC_Interior_Floor2", "SC_Interior_Floor1"], ["SC_Courtyard_Terrace_And_Skylight"]),
    ]
    for nm, z_cut, hide_cols, hide_objs in cutaways:
        if only_set is not None and nm not in only_set:
            continue
        for cn in ("SC_Roof", "SC_Interior_Floor2", "SC_Interior_Floor1", "SC_Interior_Basement"):
            set_col_hide(cn, cn in hide_cols)
        for on in ("SC_Ceiling_Floor2", "SC_Courtyard_Terrace_And_Skylight"):
            ob = bpy.data.objects.get(on)
            if ob:
                ob.hide_render = (on in hide_objs)
        cam = add_cam(sc, uvz(0.0, 2.2, 65.0), uvz(0.0, 2.2, 0.0), ortho=64.0)
        cam.data.clip_start = 65.0 - z_cut
        cam.data.clip_end = 100.0
        sc.render.filepath = os.path.join(int_dir, nm + ".png")
        bpy.ops.render.render(write_still=True)
        print("Rendered cutaway:", nm)


if __name__ == "__main__":
    main()

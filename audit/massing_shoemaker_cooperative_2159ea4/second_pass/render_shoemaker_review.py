"""
Review, Reopen Verification, Matched Exterior, 100%-Native Interior & Cutaway Floor-Plan Renderer
for Shoemaker Cooperative House (massing_shoemaker_cooperative_2159ea4, GIS FID 800).
Usage:
  blender --background --threads 2 --python audit/massing_shoemaker_cooperative_2159ea4/second_pass/render_shoemaker_review.py < /dev/null -- r01 16 [--only=name1,name2]
"""

import bpy
import os
import sys
import json
import math
import hashlib
from mathutils import Vector

BLEND_REL = os.path.join("modular", "buildings", "massing_shoemaker_cooperative_2159ea4.blend")
COL_NAME = "Asset_massing_shoemaker_cooperative_2159ea4"
ROOT_NAME = "AssetRoot_massing_shoemaker_cooperative_2159ea4"

CX = 346.4000
CY = -50.1382
THETA = math.radians(38.5604)
UX, UY = math.cos(THETA), math.sin(THETA)
VX, VY = -UY, UX


def uvz(u, v, z):
    return Vector((CX + u * UX + v * VX, CY + u * UY + v * VY, z))


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()


def setup_cycles(sc, rx=960, ry=600, samples=16, exposure=0.0):
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.05
    sc.cycles.use_light_tree = True
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 6
    sc.cycles.diffuse_bounces = 3
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 4
    sc.cycles.transparent_max_bounces = 6
    sc.render.resolution_x = rx
    sc.render.resolution_y = ry
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'None'
    sc.view_settings.exposure = exposure


def set_world(sc, color, strength):
    w = sc.world or bpy.data.worlds.new("SOSH_RevWorld")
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
    cd = bpy.data.cameras.new("SOSH_RevCam")
    cd.lens = lens
    cd.clip_start = 0.05
    cd.clip_end = 2000.0
    if ortho:
        cd.type = 'ORTHO'
        cd.ortho_scale = ortho
    co = bpy.data.objects.new("SOSH_RevCam", cd)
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
    rev_dir = os.path.abspath(os.path.join("audit", "massing_shoemaker_cooperative_2159ea4", "second_pass", f"revision_{rev}"))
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
    bad_lights = []
    for o in objs:
        if o.type == 'MESH':
            if not o.data.materials:
                materialless.append(o.name)
            for c in o.bound_box:
                wc = o.matrix_world @ Vector(c)
                mn = Vector((min(mn.x, wc.x), min(mn.y, wc.y), min(mn.z, wc.z)))
                mx = Vector((max(mx.x, wc.x), max(mx.y, wc.y), max(mx.z, wc.z)))
        elif o.type == 'LIGHT':
            if o.visible_camera or o.visible_glossy or o.visible_transmission:
                bad_lights.append(o.name)

    ext_imgs = [img.name for img in bpy.data.images if not img.packed_file and img.filepath]
    packed_imgs = [img.name for img in bpy.data.images if img.packed_file]
    leaked = [o.name for o in bpy.data.objects if o not in objs]
    report = {
        "building_id": "massing_shoemaker_cooperative_2159ea4",
        "revision": rev,
        "asset_path": "modular/buildings/massing_shoemaker_cooperative_2159ea4.blend",
        "asset_sha256": digest,
        "scene": sc.name,
        "collection": COL_NAME,
        "root_identity": (root is not None and tuple(round(v, 4) for v in root.location) == (0.0, 0.0, 0.0)),
        "object_count": len(objs),
        "mesh_count": sum(1 for o in objs if o.type == 'MESH'),
        "light_count": sum(1 for o in objs if o.type == 'LIGHT'),
        "bad_visible_lights": bad_lights,
        "leaked_objects_outside_collection": leaked,
        "material_count": len(bpy.data.materials),
        "materialless_meshes": materialless,
        "packed_images": packed_imgs,
        "unpacked_external_images": ext_imgs,
        "bounds_min_m": [round(v, 4) for v in mn],
        "bounds_max_m": [round(v, 4) for v in mx],
        "size_m": [round(v, 4) for v in (mx - mn)],
        "blender_version": bpy.app.version_string,
    }
    with open(os.path.join(rev_dir, "reopen_verification.json"), "w") as f:
        json.dump(report, f, indent=2)
    print("REOPEN REPORT:", json.dumps(report, indent=2))

    # Neutral daylight environment & exterior-only lawn skirt at Z=-0.02 (footprint cutout: NEVER blocks basement!)
    setup_cycles(sc, rx=1000, ry=640, samples=samples, exposure=-0.25)
    set_world(sc, (0.64, 0.75, 0.89), 0.72)
    import bmesh
    bm_g = bmesh.new()
    # Exact exterior lawn strips around the 10-vertex building footprint (Z = -0.02, zero overlap with basement interior!)
    def add_ground_rect(u0, u1, v0, v1, z=-0.02):
        vs = [bm_g.verts.new(uvz(u, v, z)) for (u, v) in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
        bm_g.faces.new(vs)
    # 4 outer half-planes outside bounding rectangle u in [-8.36, +8.67], v in [-8.90, +14.18]
    add_ground_rect(-200.0, 200.0, 14.18, 200.0)       # NW lawn (under monument sign!)
    add_ground_rect(-200.0, 200.0, -200.0, -8.90)      # SE rear yard
    add_ground_rect(8.67, 200.0, -8.90, 14.18)         # NE Northwestern Ave side
    add_ground_rect(-200.0, -8.36, -8.90, 14.18)       # SW parking lot
    # Exterior notches inside bounding rect but outside the 10-vertex footprint:
    add_ground_rect(7.52, 8.67, -8.90, 3.05)           # NE entry wing sidewalk/steps notch
    add_ground_rect(-8.36, -4.00, -2.92, 14.18)        # SW parking lot north of rear wing
    add_ground_rect(-8.36, -3.84, -8.90, -5.41)        # SW parking lot south of rear wing
    me_g = bpy.data.meshes.new("SOSH_RevGroundMesh")
    bm_g.to_mesh(me_g)
    bm_g.free()
    g = bpy.data.objects.new("SOSH_RevGround", me_g)
    sc.collection.objects.link(g)
    gm = bpy.data.materials.new("SOSH_RevGroundMat")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.24, 0.29, 0.22, 1.0)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.90
    g.data.materials.append(gm)

    sun_d = bpy.data.lights.new("SOSH_RevSun", 'SUN')
    sun_d.energy = 2.8
    sun_d.angle = math.radians(1.8)
    sun = bpy.data.objects.new("SOSH_RevSun", sun_d)
    sc.collection.objects.link(sun)

    # 1. Complete Exterior Review Set (ALL 4 elevations, matched obliques, roof aerial, portal & sign closeups!)
    ext_views = {
        "matched_nw_hero_color": (uvz(12.5, 29.5, 2.5), uvz(2.8, 12.0, 4.4), 30, (44, 0, -145)),
        "ext_nw_elevation": (uvz(2.3, 34.0, 4.4), uvz(2.3, 14.0, 4.4), 34, (42, 0, -155)),
        "ext_ne_full_elevation": (uvz(34.0, 2.5, 4.8), uvz(7.8, 2.5, 4.4), 30, (44, 0, -55)),
        "matched_ne_portal_steps": (uvz(17.5, 1.0, 2.3), uvz(7.5, 1.4, 2.7), 32, (46, 0, -65)),
        "matched_sign_closeup": (uvz(6.2, 20.6, 1.42), uvz(5.2, 16.5, 1.38), 36, (44, 0, -145)),
        "matched_sw_parking_wing": (uvz(-22.5, -3.5, 4.5), uvz(-2.5, 1.5, 4.0), 28, (46, 0, 125)),
        "matched_se_rear_oblique": (uvz(16.0, -24.0, 4.8), uvz(1.8, -4.0, 4.5), 28, (46, 0, 25)),
        "ext_roof_aerial": (uvz(20.0, 24.0, 28.0), uvz(1.5, 2.0, 4.5), 32, (42, 0, -125)),
    }
    for nm, (loc, tgt, lens, srot) in ext_views.items():
        if only_set is not None and nm not in only_set:
            continue
        sun.rotation_euler = tuple(math.radians(a) for a in srot)
        add_cam(sc, loc, tgt, lens=lens)
        sc.render.filepath = os.path.join(ext_dir, nm + ".png")
        bpy.ops.render.render(write_still=True)
        print("Rendered exterior:", nm)

    # 2. 100%-Native Eye-Level Interior Perspectives (ZERO fake helper lights!)
    sun.rotation_euler = (math.radians(44), 0.0, math.radians(-135))
    setup_cycles(sc, rx=1000, ry=640, samples=samples, exposure=0.12)
    int_views = {
        "int_1f_foyer": (uvz(5.2, 1.7, 2.15), uvz(5.2, -1.95, 2.00), 28),
        "int_1f_bum_room": (uvz(5.8, 9.6, 2.25), uvz(-1.5, 11.7, 1.90), 20),
        "int_1f_bum_neon": (uvz(-1.0, 9.8, 2.25), uvz(4.6, 13.6, 2.05), 22),
        "int_1f_living_arches": (uvz(7.4, 3.8, 2.25), uvz(4.6, 9.6, 2.05), 22),
        "int_basement_dining": (uvz(7.4, 4.0, -0.55), uvz(3.6, 11.2, -0.95), 22),
        "int_basement_kitchen": (uvz(0.6, 4.0, -0.55), uvz(-2.2, 11.2, -0.85), 22),
        "int_1f_study": (uvz(1.2, 2.4, 2.25), uvz(-2.0, 7.8, 1.85), 22),
        "int_2f_bedroom": (uvz(1.3, 13.2, 5.45), uvz(-2.8, 9.6, 4.95), 22),
        "int_2f_corner_balcony": (uvz(7.6, 9.9, 5.45), uvz(8.0, 14.0, 5.10), 22),
    }
    for nm, (loc, tgt, lens) in int_views.items():
        if only_set is not None and nm not in only_set:
            continue
        add_cam(sc, loc, tgt, lens=lens)
        sc.render.filepath = os.path.join(int_dir, nm + ".png")
        bpy.ops.render.render(write_still=True)
        print("Rendered interior eye-level:", nm)

    # 3. Crisp Orthographic Cutaway Floor Plans (Basement, Floor 1, Floor 2)
    setup_cycles(sc, rx=900, ry=1000, samples=max(12, samples // 2), exposure=0.25)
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
        ("cutaway_floor2", 6.45, ["SOSH_Roof"], ["SOSH_Ceiling_Floor2"]),
        ("cutaway_floor1", 3.35, ["SOSH_Roof", "SOSH_Interior_Floor2"], []),
        ("cutaway_basement", 0.25, ["SOSH_Roof", "SOSH_Interior_Floor2", "SOSH_Interior_Floor1"], []),
    ]
    for nm, z_cut, hide_cols, hide_objs in cutaways:
        if only_set is not None and nm not in only_set:
            continue
        for cn in ("SOSH_Roof", "SOSH_Interior_Floor2", "SOSH_Interior_Floor1", "SOSH_Interior_Basement"):
            set_col_hide(cn, cn in hide_cols)
        for on in ("SOSH_Ceiling_Floor2",):
            ob = bpy.data.objects.get(on)
            if ob:
                ob.hide_render = (on in hide_objs)
        cam = add_cam(sc, uvz(1.5, 2.5, 48.0), uvz(1.5, 2.5, 0.0), ortho=31.0)
        cam.data.clip_start = 48.0 - z_cut
        cam.data.clip_end = 80.0
        sc.render.filepath = os.path.join(int_dir, nm + ".png")
        bpy.ops.render.render(write_still=True)
        print("Rendered cutaway:", nm)


if __name__ == "__main__":
    main()

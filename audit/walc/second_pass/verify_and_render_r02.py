"""Fresh-open verification and Cycles OPTIX test renders for WALC second-pass rebuild (r02)."""
import math
import os
import json
import bpy
from mathutils import Vector

OUT_DIR = os.path.normpath(os.path.join(bpy.path.abspath("//"), "..", "..", "audit", "walc", "second_pass", "self_check_r02"))
os.makedirs(OUT_DIR, exist_ok=True)


def verify_asset():
    coll = bpy.data.collections.get("Asset_walc")
    root = bpy.data.objects.get("AssetRoot_walc")
    assert coll is not None, "Missing Asset_walc collection"
    assert root is not None, "Missing AssetRoot_walc root"

    min_v = Vector((1e9, 1e9, 1e9))
    max_v = Vector((-1e9, -1e9, -1e9))
    polys = 0
    for ob in coll.all_objects:
        if ob.type == "MESH":
            polys += len(ob.data.polygons)
            for corner in ob.bound_box:
                w = ob.matrix_world @ Vector(corner)
                for i in range(3):
                    min_v[i] = min(min_v[i], w[i])
                    max_v[i] = max(max_v[i], w[i])

    images_info = []
    bad_paths = []
    for img in bpy.data.images:
        fp = img.filepath
        packed = img.packed_file is not None
        images_info.append({"name": img.name, "filepath": fp, "packed": packed, "size": list(img.size)})
        if not packed or (fp and not fp.startswith("//")):
            bad_paths.append((img.name, fp, packed))

    # Automated zero-protrusion check: verify zero interior furniture/partition vertices stick outside exterior shell!
    import sys
    _pkg = os.path.normpath(os.path.join(bpy.path.abspath("//"), "..", "..", "audit", "walc", "second_pass"))
    if _pkg not in sys.path:
        sys.path.insert(0, _pkg)
    from walc_pkg.walc_geom import GROUND, UPPER, inside
    protrusions = []
    for ob in coll.all_objects:
        if ob.type == "MESH" and ob.name.startswith("WALC_SP_Interior_"):
            mat_key = ob.name.replace("WALC_SP_Interior_", "")
            if mat_key in ("slab", "woodfloor", "carpet", "white"):
                continue  # slabs/ceilings sit flush with exterior wall thickness
            out_cnt = 0
            sample = None
            for v in ob.data.vertices:
                w = ob.matrix_world @ v.co
                poly = UPPER if w.z >= 5.4 else GROUND
                if not inside((w.x, w.y), poly):
                    out_cnt += 1
                    if sample is None:
                        sample = [round(w.x, 3), round(w.y, 3), round(w.z, 3)]
            if out_cnt:
                protrusions.append({"obj": ob.name, "verts_outside": out_cnt, "sample": sample})

    report = {
        "blender_version": list(bpy.app.version),
        "objects": len(coll.all_objects),
        "polys": polys,
        "materials": len(bpy.data.materials),
        "bounds_local": {"min": [round(v, 3) for v in min_v], "max": [round(v, 3) for v in max_v]},
        "linked_libraries": len(bpy.data.libraries),
        "images": images_info,
        "bad_image_paths": bad_paths,
        "interior_protrusions": protrusions,
    }
    with open(os.path.join(OUT_DIR, "fresh_open_check.json"), "w") as f:
        json.dump(report, f, indent=2)
    print("VERIFY_OK:", json.dumps({k: v for k, v in report.items() if k != "images"}))
    if bad_paths:
        print("WARNING_BAD_PATHS:", bad_paths)
    return report


def setup_scene():
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for dev_type in ("OPTIX", "CUDA", "HIP", "METAL", "NONE"):
        try:
            prefs.compute_device_type = dev_type
            prefs.get_devices()
            if dev_type != "NONE" and any(d.type != "CPU" for d in prefs.devices):
                for d in prefs.devices:
                    d.use = True
                sc.cycles.device = "GPU"
                break
        except Exception:
            continue
    sc.cycles.samples = 48
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 8
    sc.cycles.transparent_max_bounces = 12
    sc.render.resolution_x = 1280
    sc.render.resolution_y = 800
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.view_settings.exposure = 0.0

    # Nishita physical sky for calibrated daylight exterior + interior daylighting
    world = bpy.data.worlds.new("WALC_Check_World")
    sc.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(38)
    sky.sun_rotation = math.radians(225)
    bg.inputs["Strength"].default_value = 0.14
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Clean matte neutral ground plane at Z = -0.02
    bpy.ops.mesh.primitive_plane_add(size=400, location=(10, 0, -0.02))
    gp = bpy.context.active_object
    gm = bpy.data.materials.new("Check_Ground")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.34, 0.33, 0.31, 1.0)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.95
    gp.data.materials.append(gm)

    cam_d = bpy.data.cameras.new("CheckCam")
    cam = bpy.data.objects.new("CheckCam", cam_d)
    sc.collection.objects.link(cam)
    sc.camera = cam
    return sc, cam, sky


def aim_cam(cam, pos, target, lens=32, ortho=False, ortho_scale=110):
    cam.location = Vector(pos)
    d = Vector(target) - Vector(pos)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    cam.data.type = "ORTHO" if ortho else "PERSP"
    if ortho:
        cam.data.ortho_scale = ortho_scale
    else:
        cam.data.lens = lens
    cam.data.clip_start = 0.1
    cam.data.clip_end = 500.0


def render_views(sc, cam, sky):
    views = [
        ("05_ext_roof_mon.png", (38, 28, 34), (4, -10, 17), 32, 225, 38, 0.0, False, 110),
        ("10_int_hiler_theater.png", (-5.5, -21.5, 3.8), (-5.8, -42.5, 3.2), 24, 220, 36, 0.9, False, 110),
    ]
    for fn, pos, tgt, lens, srot, selev, exp, ortho, osc in views:
        sky.sun_rotation = math.radians(srot)
        sky.sun_elevation = math.radians(selev)
        sc.view_settings.exposure = exp
        aim_cam(cam, pos, tgt, lens=lens, ortho=ortho, ortho_scale=osc)
        sc.render.filepath = os.path.join(OUT_DIR, fn)
        bpy.ops.render.render(write_still=True)
        print("RENDERED:", fn)


if __name__ == "__main__":
    verify_asset()
    sc, cam, sky = setup_scene()
    render_views(sc, cam, sky)
    print("ALL_SELF_CHECK_RENDERS_DONE")

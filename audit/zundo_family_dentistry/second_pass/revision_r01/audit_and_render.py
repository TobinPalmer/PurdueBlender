"""
Fresh-open Cycles METAL GPU renderer & audit metadata generator for:
R224 Zundo Family Dentistry (zundo_family_dentistry) — revision_r01.
Opens modular/buildings/zundo_family_dentistry.blend read-only (NEVER saves back!).
"""
from __future__ import annotations

import hashlib
import json
import math
import os
from datetime import datetime, timezone
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

REPO = Path("/Users/tobin/Documents/Code/Blender/PurdueMap")
BLEND_PATH = REPO / "modular" / "buildings" / "zundo_family_dentistry.blend"
OUT_DIR = REPO / "audit" / "zundo_family_dentistry" / "second_pass" / "revision_r01"
EXT_DIR = OUT_DIR / "renders_exterior"
INT_DIR = OUT_DIR / "renders_interior"
SCRATCH_AUDIT = Path("/Users/tobin/.t3/userdata/providers/antigravity/7be9b928ae8cba283f02640839db79b9ad29c4740201527659e873129d9e1991/antigravity-acp/brain/3e0f157f-cc99-47b2-826e-76b4718fc4db/scratch/audit_zundo_r01.json")


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def setup_cycles(scene: bpy.types.Scene, samples: int = 20, w: int = 1280, h: int = 854):
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = (d.type == "METAL")
    scene.cycles.device = "GPU"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.03
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 6
    scene.render.resolution_x = w
    scene.render.resolution_y = h
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0


def setup_sky(scene: bpy.types.Scene, sun_elev_deg: float = 34.0, sun_rot_deg: float = 135.0, strength: float = 0.16):
    w = bpy.data.worlds.new("Zundo_Render_World")
    scene.world = w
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
    sky.air_density = 1.0
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def add_temp_site_ground(scene: bpy.types.Scene):
    """Non-saved contextual lawn & South/SE asphalt parking surround at Z = -0.015 m for realistic exterior framing."""
    objs = []
    def mk_plane(name, x0, x1, y0, y1, z, col_a, col_b, rough):
        bm = bmesh.new()
        vs = [bm.verts.new((x0, y0, z)), bm.verts.new((x1, y0, z)),
              bm.verts.new((x1, y1, z)), bm.verts.new((x0, y1, z))]
        bm.faces.new(vs)
        me = bpy.data.meshes.new(name + "_m")
        bm.to_mesh(me); bm.free()
        m = bpy.data.materials.new(name + "_mat")
        nt = m.node_tree; nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Roughness"].default_value = rough
        tc = nt.nodes.new("ShaderNodeTexCoord")
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = 0.45
        nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].color = (*col_a, 1.0)
        cr.color_ramp.elements[1].color = (*col_b, 1.0)
        nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        me.materials.append(m)
        o = bpy.data.objects.new(name, me)
        scene.collection.objects.link(o)
        objs.append(o)
    # Lush lawn base + seamless parking asphalt apron + East Northwestern Ave sidewalk
    mk_plane("_Tmp_Lawn", -80.0, 80.0, -80.0, 80.0, -0.020, (0.07, 0.16, 0.045), (0.11, 0.22, 0.065), 0.92)
    mk_plane("_Tmp_Asphalt_S", -18.0, 26.0, -34.0, -13.90, -0.012, (0.06, 0.062, 0.068), (0.09, 0.092, 0.098), 0.86)
    mk_plane("_Tmp_Asphalt_SE", +3.80, 26.0, -14.20, -6.10, -0.014, (0.06, 0.062, 0.068), (0.09, 0.092, 0.098), 0.86)
    mk_plane("_Tmp_Walk_E", +11.6, +13.6, -34.0, +34.0, -0.008, (0.42, 0.40, 0.37), (0.50, 0.48, 0.45), 0.82)
    return objs


def create_cam(scene: bpy.types.Scene) -> bpy.types.Object:
    cd = bpy.data.cameras.new("_Tmp_Cam")
    co = bpy.data.objects.new("_Tmp_Cam", cd)
    scene.collection.objects.link(co)
    scene.camera = co
    return co


def aim_cam(cam_obj: bpy.types.Object, loc, target, lens: float = 28.0, ortho_scale: float | None = None):
    cam_obj.location = Vector(loc)
    direction = Vector(target) - Vector(loc)
    rot_quat = direction.to_track_quat("-Z", "Y")
    cam_obj.rotation_euler = rot_quat.to_euler()
    if ortho_scale is not None:
        cam_obj.data.type = "ORTHO"
        cam_obj.data.ortho_scale = ortho_scale
    else:
        cam_obj.data.type = "PERSP"
        cam_obj.data.lens = lens
    cam_obj.data.clip_start = 0.05
    cam_obj.data.clip_end = 300.0


def render_view(scene, cam_obj, out_path: Path, loc, target, lens: float = 28.0,
                samples: int = 20, exposure: float = 0.0, sun_rot: float | None = None,
                sun_elev: float | None = None, ortho_scale: float | None = None, sky_str: float = 0.16):
    if sun_rot is not None or sun_elev is not None:
        setup_sky(scene, sun_elev_deg=sun_elev or 34.0, sun_rot_deg=sun_rot or 135.0, strength=sky_str)
    scene.cycles.samples = samples
    scene.view_settings.exposure = exposure
    aim_cam(cam_obj, loc, target, lens=lens, ortho_scale=ortho_scale)
    scene.render.filepath = str(out_path)
    bpy.ops.render.render(write_still=True)


def main():
    EXT_DIR.mkdir(parents=True, exist_ok=True)
    INT_DIR.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
    scene = bpy.context.scene

    # Record fresh-open check immediately before adding temporary render helpers
    blend_sha = sha256_file(BLEND_PATH)
    blend_size = BLEND_PATH.stat().st_size
    blend_mtime = datetime.fromtimestamp(BLEND_PATH.stat().st_mtime, tz=timezone.utc).isoformat()
    mesh_objs = [o for o in bpy.data.objects if o.type == "MESH"]
    lights = [o for o in bpy.data.objects if o.type == "LIGHT"]
    fresh_check = {
        "blend_path": str(BLEND_PATH),
        "blend_sha256": blend_sha,
        "blend_size_bytes": blend_size,
        "blend_mtime_utc": blend_mtime,
        "blender_version": bpy.app.version_string,
        "scene_name": scene.name,
        "collections": [c.name for c in bpy.data.collections],
        "objects_total": len(bpy.data.objects),
        "meshes_count": len(mesh_objs),
        "mesh_names": sorted(o.name for o in mesh_objs),
        "lights_count": len(lights),
        "cameras_in_blend": len(bpy.data.cameras),
        "fonts_in_blend": len(bpy.data.fonts),
        "curves_in_blend": len(bpy.data.curves),
        "packed_images_count": sum(1 for im in bpy.data.images if im.packed_file is not None),
        "missing_images_count": sum(1 for im in bpy.data.images if im.name not in ("Render Result", "Viewer Node") and im.packed_file is None),
    }
    if SCRATCH_AUDIT.exists():
        fresh_check["forensic_audit"] = json.loads(SCRATCH_AUDIT.read_text())
    (OUT_DIR / "fresh_open_check.json").write_text(json.dumps(fresh_check, indent=2))

    setup_cycles(scene, samples=20, w=1280, h=854)
    setup_sky(scene, sun_elev_deg=34.0, sun_rot_deg=135.0, strength=0.16)
    tmp_ground = add_temp_site_ground(scene)
    cam = create_cam(scene)

    rendered_files = []

    # ------------------------------------------------------------------
    # 1. 8 EXTERIOR RENDERS (S01-S07 Coverage!)
    # ------------------------------------------------------------------
    ext_views = [
        ("ext_01_se_hero_entry_sign.png",         (+20.5, -18.5, +4.8), (+3.0, -3.2, +2.0),  30.0, 20, -0.25, 130.0, 34.0, None),
        ("ext_02_east_northwestern_monument.png", (+24.0, +0.7, +3.2),  (+4.5, +0.7, +2.2),  30.0, 20, -0.25, 118.0, 32.0, None),
        ("ext_03_south_parking_porch_gable.png",  (+1.2, -26.5, +3.6),  (+0.5, -9.0, +2.1),  30.0, 20, -0.25, 148.0, 34.0, None),
        ("ext_04_west_operatories_hvac.png",      (-28.5, -0.5, +3.6),  (-4.5, -0.2, +2.1),  28.0, 20, -0.25, 240.0, 34.0, None),
        ("ext_05_north_lindberg_gable.png",       (+2.5, +26.5, +3.8),  (+0.2, +9.0, +2.2),  28.0, 20, -0.25, 45.0,  34.0, None),
        ("ext_06_ne_oblique.png",                 (+21.5, +19.5, +6.5), (+2.0, +2.5, +2.0),  28.0, 20, -0.25, 72.0,  36.0, None),
        ("ext_07_sw_oblique.png",                 (-20.5, -22.5, +5.8), (-2.5, -4.5, +2.0),  28.0, 20, -0.25, 215.0, 34.0, None),
        ("ext_08_aerial_nadir_s02.png",           (+1.2, -1.0, +42.0),  (+1.2, -1.0, +2.0),  35.0, 20, -0.35, 142.0, 48.0, 46.0),
    ]
    for fname, loc, tgt, lens, smp, exp, srot, selev, osc in ext_views:
        out_p = EXT_DIR / fname
        render_view(scene, cam, out_p, loc, tgt, lens=lens, samples=smp, exposure=exp,
                    sun_rot=srot, sun_elev=selev, ortho_scale=osc, sky_str=0.16)
        rendered_files.append(str(out_p.relative_to(OUT_DIR)))

    # ------------------------------------------------------------------
    # 2. 12 INTERIOR RENDERS (Every Walkable Room / Clinical Zone!)
    # ------------------------------------------------------------------
    setup_sky(scene, sun_elev_deg=34.0, sun_rot_deg=135.0, strength=0.09)
    int_views = [
        # 101 Reception: looking WNW at Zundo logo feature wall, check-in desk, lounge chairs & OPEN clinical archway!
        ("int_01_reception_logo_waiting.png",       (+8.15, -3.10, +1.55), (+4.10, +1.85, +1.45), 22.0, 20, -0.15),
        # 101 Reception: looking SW from NE Kids' Nook across play table, waiting chairs, refreshment bar & SE entry doors
        ("int_02_reception_kids_nook_bar.png",      (+8.15, +4.95, +1.55), (+4.40, -2.10, +1.15), 22.0, 20, -0.15),
        # Central Clinical Spine Corridor looking North from South entry door
        ("int_03_clinical_corridor_spine.png",      (-0.20, -11.40, +1.58), (-0.20, +6.50, +1.45), 22.0, 20, -0.15),
        # Operatory 1 (Op1): looking WSW from NE corner across dental chair, delivery unit, LED light, stools & West/South windows
        ("int_04_operatory_1_dental_chair.png",     (-1.60, -9.15, +1.58), (-4.40, -10.55, +1.05), 21.0, 20, -0.15),
        # Operatory 3 (Op3): looking WSW showing dental chair, South 12-o'clock cabinetry/hollowed sink & North panoramic X-ray display
        ("int_05_operatory_3_rear_sink_xray.png",   (-1.55, -1.05, +1.58), (-4.35, -3.15, +1.10), 21.0, 20, -0.15),
        # Room 102 Central Sterilization Bay: subway-tile backsplash, quartz counter, hollowed sink & twin steam autoclaves w/ green LEDs
        ("int_06_sterilization_bay_autoclaves.png", (+1.05, -0.82, +1.50), (+3.05, -2.70, +1.15), 21.0, 20, -0.15),
        # Room 103 Digital CBCT/Panoramic X-Ray Alcove: C-arm panoramic scanner, control desk & glowing panoramic radiograph screen
        ("int_07_cbct_panoramic_xray_alcove.png",   (+1.15, +5.15, +1.55), (+2.35, +2.30, +1.38), 21.0, 20, -0.15),
        # Room 104 4-Wall Subway-Tiled ADA Restroom: Vanity + hollowed 3D porcelain sink + mirror + frosted window (unobstructed!)
        ("int_08_ada_restroom_104_ajar.png",        (+1.15, -7.70, +1.48), (+2.35, -4.25, +1.08), 20.0, 20, -0.10),
        # Room 104B ADA Restroom Toilet, Sloan Flushometer, Twin Stainless Grab Bars & Frosted Window (clear of ajar door!)
        ("int_08b_ada_restroom_104_toilet.png",     (+1.38, -4.55, +1.42), (+2.58, -7.65, +0.85), 20.0, 20, -0.10),
        # Room 110 Private Consultation Room: walnut round table + 4 chairs, stocked bookcase, 55" dental chart, oak floor & West window
        ("int_09_consult_room_110.png",             (-1.60, +7.20, +1.55), (-4.40, +4.80, +1.18), 21.0, 20, -0.15),
        # Room 111 Doctors' Executive Office: walnut executive desk, lamp, leather chair, guest chairs, bookcase & West/North windows
        ("int_10_doctors_office_111.png",           (-1.60, +11.45, +1.58), (-4.30, +8.75, +1.12), 21.0, 20, -0.15),
        # Room 112 Staff Breakroom & Kitchenette: shot from North looking South across bistro table, French-door fridge & hollowed sink kitchenette!
        ("int_11_staff_breakroom_112.png",          (+1.20, +11.65, +1.52), (+2.35, +6.10, +1.08), 20.0, 20, -0.15),
        # Room 105 Dental Air Compressor, Vacuum Suction & Utility Room
        ("int_12_mech_compressor_105.png",          (+1.10, -8.60, +1.55), (+2.60, -11.10, +0.95), 22.0, 20, -0.10),
    ]
    for fname, loc, tgt, lens, smp, exp in int_views:
        out_p = INT_DIR / fname
        render_view(scene, cam, out_p, loc, tgt, lens=lens, samples=smp, exposure=exp)
        rendered_files.append(str(out_p.relative_to(OUT_DIR)))

    # ------------------------------------------------------------------
    # 3. FULL 11-ZONE ARCHITECTURAL FLOORPLAN CUTAWAY (temporarily slice roof & Z>=2.84 m ceiling!)
    # ------------------------------------------------------------------
    roof_obj = bpy.data.objects.get("Zundo_CrossGable_Shingle_Roof")
    if roof_obj:
        roof_obj.hide_render = True
    for oname in ("Zundo_Interior_Structure_And_Doors", "Zundo_Exterior_Walls_And_Gables",
                  "Zundo_Exterior_Trim_Porches_And_Site", "Zundo_Interior_Clinical_And_Furnishings"):
        obj = bpy.data.objects.get(oname)
        if obj is None:
            continue
        me = obj.data
        bm = bmesh.new()
        bm.from_mesh(me)
        to_del = [f for f in bm.faces if all(v.co.z >= 2.82 for v in f.verts)]
        if to_del:
            bmesh.ops.delete(bm, geom=to_del, context="FACES")
            bm.to_mesh(me)
        bm.free()
    out_cut = INT_DIR / "cut_01_full_clinic_floorplan.png"
    render_view(scene, cam, out_cut, (+1.2, -1.0, +34.0), (+1.2, -1.0, +0.5),
                lens=35.0, samples=20, exposure=-0.20, sun_rot=135.0, sun_elev=55.0, ortho_scale=44.0, sky_str=0.14)
    rendered_files.append(str(out_cut.relative_to(OUT_DIR)))

    # Write revision_r01 metadata.json (stale_renders == 0!)
    render_meta = []
    blend_mtime_s = BLEND_PATH.stat().st_mtime
    stale = 0
    for rel in rendered_files:
        p = OUT_DIR / rel
        mt = p.stat().st_mtime
        if mt < blend_mtime_s:
            stale += 1
        render_meta.append({"file": rel, "size_bytes": p.stat().st_size, "mtime_utc": datetime.fromtimestamp(mt, tz=timezone.utc).isoformat()})
    metadata = {
        "building_id": "massing_zundo_family_dentistry_f840e2b",
        "building_name": "Zundo Family Dentistry",
        "revision": "revision_r01",
        "blend_path": "modular/buildings/zundo_family_dentistry.blend",
        "blend_sha256": blend_sha,
        "blend_size_bytes": blend_size,
        "blend_mtime_utc": blend_mtime,
        "blender_version": bpy.app.version_string,
        "renders_count": len(render_meta),
        "stale_renders": stale,
        "renders": render_meta,
    }
    (OUT_DIR / "metadata.json").write_text(json.dumps(metadata, indent=2))
    print(f"ZUNDO_R01_RENDERS_DONE: {len(render_meta)} renders, stale={stale}, sha256={blend_sha}")


if __name__ == "__main__":
    main()

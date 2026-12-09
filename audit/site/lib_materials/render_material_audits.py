#!/usr/bin/env python3
"""
Independent headless reopen verification + studio swatch board & Purdue campus
mini-diorama audit renderer for modular/site/libraries/campus_materials_library.blend.

Usage:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" \
      --background --factory-startup \
      --python audit/site/lib_materials/render_material_audits.py < /dev/null
"""

import hashlib
import json
import math
from datetime import datetime, timezone
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[3]
LIB_BLEND = ROOT / "modular" / "site" / "libraries" / "campus_materials_library.blend"
AUDIT_DIR = Path(__file__).resolve().parent
AUDIT_DIR.mkdir(parents=True, exist_ok=True)

ORDERED_MATERIALS = [
    # 1. Roadway & Markings (14)
    "Mat_Asphalt_Road_Fresh",
    "Mat_Asphalt_Road_Weathered",
    "Mat_Asphalt_CycleTrack_Smooth",
    "Mat_Paint_White_Thermoplastic",
    "Mat_Paint_Yellow_DoubleLine",
    "Mat_Paint_BikeLane_Green",
    "Mat_Paint_Crosswalk_White",
    "Mat_Paint_Parking_ADA_Blue",
    "Mat_ThirdSt_MotionP",
    "Mat_ThirdSt_GoldStripe",
    "Mat_ThirdSt_BlackAccent",
    "Mat_ThirdSt_BoilermakerSpecial",
    "Mat_ThirdSt_BellTower",
    "Mat_ThirdSt_GiantLeapsText",
    # 2. Concrete & Masonry Hardscape (10)
    "Mat_Concrete_Sidewalk_Sawcut_5ft",
    "Mat_Concrete_Curb_Weathered",
    "Mat_Concrete_Plaza_ExposedAgg",
    "Mat_Concrete_Bridge_Deck",
    "Mat_Brick_Purdue_Herringbone",
    "Mat_Brick_Purdue_FlemishBond",
    "Mat_Brick_Purdue_SoldierBorder",
    "Mat_Limestone_Bedford_Dressed",
    "Mat_Limestone_Bedford_SplitFace",
    "Mat_Granite_Plaza_Dark",
    # 3. Turf, Soil & Water (7)
    "Mat_Turf_Midwest_Lush",
    "Mat_Turf_Athletic_Striped",
    "Mat_Mulch_Hardwood_Dark",
    "Mat_Soil_Bioswale_Damp",
    "Mat_Gravel_RiverStone_Bioswale",
    "Mat_Water_Wabash_River",
    "Mat_Riprap_Riverbank_Stone",
    # 4. Metals & Fixture Finishes (6)
    "Mat_Metal_PurdueBlack_CastIron",
    "Mat_Metal_Galvanized_Pole",
    "Mat_Metal_Weathering_Steel",
    "Mat_Metal_Bronze_Plaque",
    "Mat_Wood_Teak_BenchSlat",
    "Mat_Glass_BusShelter",
]

DECAL_NAMES = {
    "Mat_ThirdSt_MotionP",
    "Mat_ThirdSt_BoilermakerSpecial",
    "Mat_ThirdSt_BellTower",
    "Mat_ThirdSt_GiantLeapsText",
}

CLOSEUP_12 = [
    "Mat_Asphalt_Road_Weathered",
    "Mat_Concrete_Sidewalk_Sawcut_5ft",
    "Mat_Concrete_Plaza_ExposedAgg",
    "Mat_Brick_Purdue_Herringbone",
    "Mat_Brick_Purdue_FlemishBond",
    "Mat_Brick_Purdue_SoldierBorder",
    "Mat_Limestone_Bedford_Dressed",
    "Mat_Limestone_Bedford_SplitFace",
    "Mat_Granite_Plaza_Dark",
    "Mat_Turf_Midwest_Lush",
    "Mat_Turf_Athletic_Striped",
    "Mat_Water_Wabash_River",
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_reopen_and_catalog():
    """Open the exact saved library .blend directly and inspect every gate."""
    bpy.ops.wm.open_mainfile(filepath=str(LIB_BLEND))

    mats = {m.name: m for m in bpy.data.materials}
    missing = [n for n in ORDERED_MATERIALS if n not in mats]
    if missing:
        raise RuntimeError(f"Missing required materials in saved blend: {missing}")

    unpacked = [im.name for im in bpy.data.images if im.source == "FILE" and im.packed_file is None]
    if unpacked:
        raise RuntimeError(f"Unpacked external images found: {unpacked}")

    not_assets = [n for n in ORDERED_MATERIALS if mats[n].asset_data is None]
    if not_assets:
        raise RuntimeError(f"Materials not marked as Asset Browser assets: {not_assets}")

    no_object_coord = []
    catalog_entries = []
    for name in ORDERED_MATERIALS:
        m = mats[name]
        has_obj_coord = False
        if m.node_tree:
            for n in m.node_tree.nodes:
                if n.type == "TEX_COORD":
                    for lk in m.node_tree.links:
                        if lk.from_node == n and lk.from_socket.name == "Object":
                            has_obj_coord = True
        if not has_obj_coord:
            no_object_coord.append(name)

        packed_imgs = []
        if m.node_tree:
            for n in m.node_tree.nodes:
                if n.type == "TEX_IMAGE" and n.image is not None:
                    packed_imgs.append({
                        "name": n.image.name,
                        "size": list(n.image.size),
                        "colorspace": n.image.colorspace_settings.name,
                        "packed": n.image.packed_file is not None,
                    })

        catalog_entries.append({
            "name": m.name,
            "category": m.get("category", ""),
            "coordinate_space": m.get("coordinate_space", ""),
            "meter_scale": float(m.get("meter_scale", 1.0)),
            "roughness_range": m.get("roughness_range", ""),
            "provenance": m.get("provenance", ""),
            "license": m.get("license", ""),
            "asset_marked": m.asset_data is not None,
            "asset_tags": [t.name for t in m.asset_data.tags] if m.asset_data else [],
            "uses_object_coords": has_obj_coord,
            "packed_images": packed_imgs,
        })

    if no_object_coord:
        raise RuntimeError(f"Materials missing Object-space texture coordinates: {no_object_coord}")

    summary = {
        "module_id": "lib_materials",
        "asset_path": "modular/site/libraries/campus_materials_library.blend",
        "asset_sha256": sha256_file(LIB_BLEND),
        "asset_size_bytes": LIB_BLEND.stat().st_size,
        "verified_at_utc": datetime.now(timezone.utc).isoformat(),
        "blender_version": bpy.app.version_string,
        "material_count": len(catalog_entries),
        "packed_image_count": len([im for im in bpy.data.images if im.packed_file is not None]),
        "unpacked_image_count": len(unpacked),
        "all_asset_marked": True,
        "all_object_space_scaled": True,
        "materials": catalog_entries,
    }
    out_json = AUDIT_DIR / "material_catalog.json"
    out_json.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"VERIFIED_REOPEN_OK: {len(catalog_entries)} materials, {summary['packed_image_count']} packed images, sha256={summary['asset_sha256'][:16]}...")
    return summary


def setup_render_engine(scene, width, height, samples=48):
    scene.render.engine = "BLENDER_EEVEE"
    scene.eevee.taa_render_samples = samples
    scene.eevee.use_raytracing = True
    scene.eevee.use_shadows = True
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = 0.05


def setup_lighting(scene, mode="daylight"):
    # Remove previous lights
    for obj in list(scene.objects):
        if obj.type == "LIGHT":
            bpy.data.objects.remove(obj, do_unlink=True)

    world = bpy.data.worlds.new(f"World_{mode}")
    if world.node_tree is None:
        world.use_nodes = True
    wn = world.node_tree.nodes
    wl = world.node_tree.links
    wn.clear()
    out = wn.new("ShaderNodeOutputWorld")
    bg = wn.new("ShaderNodeBackground")
    sky = wn.new("ShaderNodeTexSky")
    sky.sky_type = "HOSEK_WILKIE"
    sky.sun_disc = True
    sky.sun_size = math.radians(0.6)

    if mode == "daylight":
        sky.sun_elevation = math.radians(52)
        sky.sun_rotation = math.radians(215)
        sky.sun_intensity = 1.25
        sky.air_density = 1.0
        sky.ozone_density = 1.0
        bg.inputs["Strength"].default_value = 0.95
        scene.view_settings.exposure = 0.10

        sun_d = bpy.data.lights.new("Sun_Daylight", "SUN")
        sun_d.energy = 3.2
        sun_d.angle = math.radians(2.2)
        sun_d.color = (1.0, 0.985, 0.955)
        sun = bpy.data.objects.new("Sun_Daylight", sun_d)
        scene.collection.objects.link(sun)
        sun.rotation_euler = (math.radians(38), math.radians(-12), math.radians(-35))

        # Soft neutral sky dome fill to prevent crushed shadow blacks in EEVEE
        fill_d = bpy.data.lights.new("Sky_Fill", "AREA")
        fill_d.energy = 12000
        fill_d.shape = "DISK"
        fill_d.size = 48.0
        fill_d.color = (0.78, 0.86, 1.0)
        fill_d.use_shadow = False
        fill = bpy.data.objects.new("Sky_Fill", fill_d)
        scene.collection.objects.link(fill)
        fill.location = (-12, 10, 26)
        fill.rotation_euler = (Vector((0, -8, 0)) - fill.location).to_track_quat("-Z", "Y").to_euler()
    else:
        # Warm low-angle golden hour raking sun (15 deg elevation)
        sky.sun_elevation = math.radians(14)
        sky.sun_rotation = math.radians(255)
        sky.sun_intensity = 1.35
        sky.air_density = 1.8
        sky.ozone_density = 1.2
        bg.inputs["Strength"].default_value = 0.85
        scene.view_settings.exposure = 0.18

        sun_d = bpy.data.lights.new("Sun_GoldenHour", "SUN")
        sun_d.energy = 3.6
        sun_d.angle = math.radians(1.6)
        sun_d.color = (1.0, 0.77, 0.48)
        sun = bpy.data.objects.new("Sun_GoldenHour", sun_d)
        scene.collection.objects.link(sun)
        # Low grazing angle (74 deg from zenith = 16 deg elevation) to pop bump & joints!
        sun.rotation_euler = (math.radians(74), math.radians(6), math.radians(-62))

        fill_d = bpy.data.lights.new("BlueHour_SkyFill", "AREA")
        fill_d.energy = 7500
        fill_d.shape = "DISK"
        fill_d.size = 48.0
        fill_d.color = (0.58, 0.72, 1.0)
        fill_d.use_shadow = False
        fill = bpy.data.objects.new("BlueHour_SkyFill", fill_d)
        scene.collection.objects.link(fill)
        fill.location = (16, 12, 22)
        fill.rotation_euler = (Vector((0, -8, 0)) - fill.location).to_track_quat("-Z", "Y").to_euler()

    wl.new(sky.outputs["Color"], bg.inputs["Color"])
    wl.new(bg.outputs["Background"], out.inputs["Surface"])
    scene.world = world


def look_at(cam_obj, target):
    cam_obj.rotation_euler = (Vector(target) - cam_obj.location).to_track_quat("-Z", "Y").to_euler()


def make_box(col, name, center, dims, mat, uv_top=False, z_rot=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=dims, verts=bm.verts)
    if abs(z_rot) > 1e-6:
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Vector((0, 0, 1)).rotation_difference(Vector((0, 0, 1))).to_matrix(), verts=bm.verts)
    bmesh.ops.translate(bm, vec=center, verts=bm.verts)
    if uv_top:
        uv_layer = bm.loops.layers.uv.new("UVMap")
        x0 = center[0] - dims[0] * 0.5
        y0 = center[1] - dims[1] * 0.5
        for f in bm.faces:
            for lp in f.loops:
                lp[uv_layer].uv = ((lp.vert.co.x - x0) / dims[0], (lp.vert.co.y - y0) / dims[1])
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    if mat is not None:
        mesh.materials.append(mat)
    obj = bpy.data.objects.new(name, mesh)
    col.objects.link(obj)
    return obj


def make_decal_quad(col, name, center, width, height, mat):
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    bmesh.ops.scale(bm, vec=(width, height, 1.0), verts=bm.verts)
    bmesh.ops.translate(bm, vec=center, verts=bm.verts)
    uv_layer = bm.loops.layers.uv.new("UVMap")
    x0 = center[0] - width * 0.5
    y0 = center[1] - height * 0.5
    for f in bm.faces:
        for lp in f.loops:
            lp[uv_layer].uv = ((lp.vert.co.x - x0) / width, (lp.vert.co.y - y0) / height)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(mat)
    obj = bpy.data.objects.new(name, mesh)
    col.objects.link(obj)
    return obj


def make_sphere(col, name, center, radius, mat):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=20, radius=radius)
    bmesh.ops.translate(bm, vec=center, verts=bm.verts)
    for f in bm.faces:
        f.smooth = True
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(mat)
    obj = bpy.data.objects.new(name, mesh)
    col.objects.link(obj)
    return obj


def make_cylinder(col, name, base_center, radius, height, mat, segs=28):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=radius, radius2=radius, depth=height)
    bmesh.ops.translate(bm, vec=(base_center[0], base_center[1], base_center[2] + height * 0.5), verts=bm.verts)
    for f in bm.faces:
        f.smooth = True
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(mat)
    obj = bpy.data.objects.new(name, mesh)
    col.objects.link(obj)
    return obj


def link_library_materials():
    with bpy.data.libraries.load(str(LIB_BLEND), link=True) as (src, dst):
        dst.materials = [n for n in ORDERED_MATERIALS if n in src.materials]
    return {m.name: m for m in dst.materials}


def render_swatch_boards():
    """Render full 37-material daylight + golden-hour swatch boards + 12-material close-up."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    mats = link_library_materials()
    col = bpy.data.collections.new("SwatchRender")
    scene.collection.children.link(col)

    # Neutral dark-gray matte studio backdrop slab under all swatches
    bg_mat = bpy.data.materials.new("Studio_Backdrop")
    bs = bg_mat.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (0.045, 0.047, 0.052, 1.0)
    bs.inputs["Roughness"].default_value = 0.92
    make_box(col, "Studio_Floor", (0.0, -7.5, -0.04), (36.0, 28.0, 0.08), bg_mat)

    # Layout 37 swatches in 7 columns x 6 rows (clean grid for crisp PIL label overlay)
    cols = 7
    pitch_x = 2.65
    pitch_y = 3.05
    swatch_positions = []

    for idx, name in enumerate(ORDERED_MATERIALS):
        mat = mats[name]
        r = idx // cols
        c = idx % cols
        cx = (c - (cols - 1) / 2.0) * pitch_x
        cy = -r * pitch_y
        swatch_positions.append({"name": name, "row": r, "col": c, "x": cx, "y": cy})

        if name in DECAL_NAMES:
            # Smooth asphalt slab + decal card on top
            make_box(col, f"TileBase_{name}", (cx, cy, 0.03), (2.10, 2.10, 0.06), mats["Mat_Asphalt_CycleTrack_Smooth"])
            h_dec = 1.00 if name == "Mat_ThirdSt_GiantLeapsText" else 1.92
            make_decal_quad(col, f"Decal_{name}", (cx, cy, 0.066), 1.92, h_dec, mat)
        else:
            if name == "Mat_Glass_BusShelter":
                # Thin crisp tempered architectural glass sheet suspended over brick & turf reference bars
                make_box(col, "Glass_RefBack", (cx, cy, 0.015), (2.10, 2.10, 0.03), mats["Mat_Concrete_Sidewalk_Sawcut_5ft"])
                make_box(col, "Glass_RefBar_1", (cx - 0.42, cy, 0.035), (0.42, 1.95, 0.015), mats["Mat_Brick_Purdue_Herringbone"])
                make_box(col, "Glass_RefBar_2", (cx + 0.42, cy, 0.035), (0.42, 1.95, 0.015), mats["Mat_Turf_Midwest_Lush"])
                make_box(col, f"Tile_{name}", (cx, cy, 0.085), (2.06, 2.06, 0.018), mat, uv_top=True)
                make_box(col, "Glass_UprightPane", (cx - 0.18, cy + 0.18, 0.48), (1.35, 0.02, 0.76), mat)
            else:
                # 2.10 m x 2.10 m flat metric tile (big enough to show 5ft sawcut joint & brick bond!)
                make_box(col, f"Tile_{name}", (cx, cy, 0.03), (2.10, 2.10, 0.06), mat, uv_top=True)
            make_sphere(col, f"Sphere_{name}", (cx + 0.56, cy + 0.54, 0.38), 0.29, mat)

    # Orthographic-perspective slightly angled studio camera capturing all 7x6 tiles cleanly below header bar
    cam_d = bpy.data.cameras.new("SwatchBoard_Cam")
    cam_d.type = "ORTHO"
    cam_d.ortho_scale = 21.8
    cam_d.clip_start = 0.1
    cam_d.clip_end = 200.0
    cam = bpy.data.objects.new("SwatchBoard_Cam", cam_d)
    scene.collection.objects.link(cam)
    # 58-degree elevated studio view shifted slightly north so Row 1 clears the 74px studio header bar cleanly
    center_y = -2.5 * pitch_y
    cam.location = (0.0, center_y - 8.8, 19.5)
    look_at(cam, (0.0, center_y + 1.05, 0.0))
    scene.camera = cam

    setup_render_engine(scene, 2400, 1800, samples=48)

    # 1. Neutral Daylight Swatch Board
    setup_lighting(scene, "daylight")
    raw_day = AUDIT_DIR / "_raw_swatch_board_daylight.png"
    scene.render.filepath = str(raw_day)
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", raw_day)

    # 2. Golden Hour Swatch Board
    setup_lighting(scene, "golden_hour")
    raw_gold = AUDIT_DIR / "_raw_swatch_board_golden_hour.png"
    scene.render.filepath = str(raw_gold)
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", raw_gold)

    # Save exact screen-space pixel projection of each swatch center for crisp PIL labeling!
    from bpy_extras.object_utils import world_to_camera_view
    proj_meta = []
    for sp in swatch_positions:
        co_bot = Vector((sp["x"], sp["y"] - 1.18, 0.02))
        ndc = world_to_camera_view(scene, cam, co_bot)
        proj_meta.append({
            "name": sp["name"],
            "u": float(ndc.x),
            "v": float(1.0 - ndc.y),
        })
    (AUDIT_DIR / "_swatch_label_coords.json").write_text(json.dumps(proj_meta, indent=2), encoding="utf-8")

    # 3. Close-up Hardscape & Turf 12-material inspection board (4x3 grid at tight grazing angle)
    for obj in list(col.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    make_box(col, "Studio_Floor_CU", (0.0, -3.5, -0.04), (24.0, 18.0, 0.08), bg_mat)

    cu_cols = 4
    cu_px = 2.65
    cu_py = 2.90
    cu_meta = []
    for idx, name in enumerate(CLOSEUP_12):
        mat = mats[name]
        r = idx // cu_cols
        c = idx % cu_cols
        cx = (c - (cu_cols - 1) / 2.0) * cu_px
        cy = -r * cu_py
        # Larger 2.35 m x 2.35 m tile for athletic stripes & sawcut joints to shine!
        make_box(col, f"CU_Tile_{name}", (cx, cy, 0.03), (2.35, 2.35, 0.06), mat, uv_top=True)
        make_sphere(col, f"CU_Sph_{name}", (cx + 0.64, cy + 0.62, 0.36), 0.30, mat)
        cu_meta.append({"name": name, "x": cx, "y": cy})

    cam_d.ortho_scale = 12.2
    cam.location = (0.0, -1.0 * cu_py - 7.8, 10.5)
    look_at(cam, (0.0, -1.0 * cu_py + 0.55, 0.0))
    setup_render_engine(scene, 1920, 1200, samples=56)
    setup_lighting(scene, "daylight")
    raw_cu = AUDIT_DIR / "_raw_swatch_closeup_hardscape_turf.png"
    scene.render.filepath = str(raw_cu)
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", raw_cu)

    cu_proj = []
    for sp in cu_meta:
        ndc = world_to_camera_view(scene, cam, Vector((sp["x"], sp["y"] - 1.28, 0.02)))
        cu_proj.append({"name": sp["name"], "u": float(ndc.x), "v": float(1.0 - ndc.y)})
    (AUDIT_DIR / "_closeup_label_coords.json").write_text(json.dumps(cu_proj, indent=2), encoding="utf-8")


def render_campus_mini_diorama():
    """
    Build & render a realistic 22 m x 15 m Purdue Campus Mini-Diorama Test Strip
    demonstrating all 4 material families together at real campus Z-stack elevations
    (roadway + markings + Third St branded cycle track + 6-inch curb + 5ft sawcut
    sidewalk + soldier/herringbone/flemish brick plaza + Bedford limestone seatwall +
    sunken rain-garden bioswale + lush Midwest & striped athletic turf + Wabash River
    riprap & water + Purdue cast-iron/galvanized/Corten/bronze/teak/glass fixtures).
    """
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    mats = link_library_materials()
    col = bpy.data.collections.new("Purdue_Campus_MiniDiorama")
    scene.collection.children.link(col)

    # Deep subgrade base (top at Z = -0.26 m) so sunken bioswales (-0.14 m) & Wabash River (-0.16 m) sit cleanly visible!
    make_box(col, "Diorama_Subgrade", (1.0, 0.0, -0.56), (26.0, 18.0, 0.60), mats["Mat_Soil_Bioswale_Damp"])

    # 1. ROADWAY CORRIDOR (X: -11.0 to -3.6, Y: -7.5 to +7.5, Z = 0.000 m)
    # Main weathered arterial roadway + fresh resurfaced lane strip
    make_box(col, "Road_Weathered", (-8.8, 0.0, -0.02), (4.6, 15.0, 0.04), mats["Mat_Asphalt_Road_Weathered"])
    make_box(col, "Road_FreshPatch", (-5.5, 0.0, -0.02), (2.1, 15.0, 0.04), mats["Mat_Asphalt_Road_Fresh"])

    # Road paint markings at Z = +0.008 m (strict Section 3.2 Z-stack!)
    make_box(col, "Paint_Yellow_L", (-9.15, 0.0, 0.005), (0.12, 14.8, 0.006), mats["Mat_Paint_Yellow_DoubleLine"])
    make_box(col, "Paint_Yellow_R", (-8.90, 0.0, 0.005), (0.12, 14.8, 0.006), mats["Mat_Paint_Yellow_DoubleLine"])
    make_box(col, "Paint_White_Edge", (-6.65, 0.0, 0.005), (0.14, 14.8, 0.006), mats["Mat_Paint_White_Thermoplastic"])
    # FHWA Green Bike Lane (X: -6.50 to -4.90)
    make_box(col, "BikeLane_Green", (-5.70, 0.0, 0.004), (1.50, 14.8, 0.006), mats["Mat_Paint_BikeLane_Green"])
    # Crosswalk bars across foreground (Y = -5.6)
    for cx_bar in (-10.3, -9.5, -8.7, -7.9, -7.1):
        make_box(col, f"Crosswalk_{cx_bar:.1f}", (cx_bar, -5.4, 0.006), (0.45, 2.2, 0.006), mats["Mat_Paint_Crosswalk_White"])
    # ADA Blue parking stall box (back left road shoulder)
    make_box(col, "ADA_Blue_Stall", (-10.1, 4.6, 0.006), (1.35, 1.35, 0.006), mats["Mat_Paint_Parking_ADA_Blue"])

    # 2. THIRD STREET PROMENADE SMOOTH CYCLE TRACK (X: -4.5 to -0.3, Z = +0.025 m)
    make_box(col, "ThirdSt_CycleTrack", (-2.4, 0.0, -0.005), (4.2, 15.0, 0.06), mats["Mat_Asphalt_CycleTrack_Smooth"])
    # Boilermaker Gold + Black promenade edge accent bands
    make_box(col, "ThirdSt_BlackBand_L", (-4.32, 0.0, 0.028), (0.28, 14.8, 0.006), mats["Mat_ThirdSt_BlackAccent"])
    make_box(col, "ThirdSt_GoldBand_L", (-4.05, 0.0, 0.028), (0.20, 14.8, 0.006), mats["Mat_ThirdSt_GoldStripe"])
    make_box(col, "ThirdSt_GoldBand_R", (-0.65, 0.0, 0.028), (0.20, 14.8, 0.006), mats["Mat_ThirdSt_GoldStripe"])
    make_box(col, "ThirdSt_BlackBand_R", (-0.38, 0.0, 0.028), (0.28, 14.8, 0.006), mats["Mat_ThirdSt_BlackAccent"])
    # Third Street Packed Branding Decals (Z = +0.034 m)
    make_decal_quad(col, "Decal_MotionP", (-2.35, -3.5, 0.034), 2.35, 2.35, mats["Mat_ThirdSt_MotionP"])
    make_decal_quad(col, "Decal_GiantLeaps", (-2.35, 0.0, 0.034), 3.10, 1.55, mats["Mat_ThirdSt_GiantLeapsText"])
    make_decal_quad(col, "Decal_BellTower", (-2.35, 3.6, 0.034), 2.25, 2.25, mats["Mat_ThirdSt_BellTower"])

    # 3. RAISED 6-INCH WEATHERED CONCRETE CURB (X = -0.15, Z = +0.150 m)
    make_box(col, "Curb_6inch", (-0.15, 0.0, 0.075), (0.22, 15.0, 0.15), mats["Mat_Concrete_Curb_Weathered"])

    # 4. PEDESTRIAN SIDEWALK + PURDUE BRICK PLAZA (X: 0.0 to +6.2, Z = +0.030 m..0.150 m behind curb)
    # 5x5 ft sawcut broom-finished concrete promenade (X: 0.0 to +3.1)
    make_box(col, "Sidewalk_Sawcut_5ft", (1.55, 0.0, 0.075), (3.10, 15.0, 0.15), mats["Mat_Concrete_Sidewalk_Sawcut_5ft"])
    # Purdue Red Clay Soldier Course Border (X: 3.10 to 3.55)
    make_box(col, "Brick_Soldier_Border", (3.32, 0.0, 0.078), (0.44, 15.0, 0.152), mats["Mat_Brick_Purdue_SoldierBorder"])
    # Herringbone Brick Forecourt Plaza (front half Y: -7.5 to 0.0, X: 3.55 to 6.8)
    make_box(col, "Plaza_Herringbone", (5.18, -3.75, 0.077), (3.26, 7.5, 0.150), mats["Mat_Brick_Purdue_Herringbone"])
    # Flemish Bond Brick Terrace + Dark Granite Border Band (back half Y: 0.0 to +4.2, X: 3.55 to 6.8)
    make_box(col, "Plaza_FlemishBond", (5.18, 2.1, 0.077), (3.26, 4.2, 0.150), mats["Mat_Brick_Purdue_FlemishBond"])
    make_box(col, "Plaza_Granite_Inlay", (5.18, 0.0, 0.080), (3.26, 0.42, 0.154), mats["Mat_Granite_Plaza_Dark"])
    # Exposed-Aggregate Concrete Plaza Apron (back Y: 4.2 to 7.5, X: 3.55 to 6.8)
    make_box(col, "Plaza_ExposedAgg", (5.18, 5.85, 0.077), (3.26, 3.3, 0.150), mats["Mat_Concrete_Plaza_ExposedAgg"])

    # 5. BEDFORD LIMESTONE TIERED SEATWALL + SUNKEN BIOSWALE (X: 6.8 to 9.3)
    # Tiered 20" (0.51 m) seatwall: split-face Bedford limestone veneer + dressed Bedford limestone coping
    make_box(col, "Seatwall_SplitFace_Base", (6.95, -2.6, 0.34), (0.42, 6.2, 0.44), mats["Mat_Limestone_Bedford_SplitFace"])
    make_box(col, "Seatwall_Dressed_Coping", (6.95, -2.6, 0.59), (0.48, 6.3, 0.09), mats["Mat_Limestone_Bedford_Dressed"])
    # Corten Weathering Steel Bioswale Weir / Planter Retaining Edge
    make_box(col, "Bioswale_Corten_Weir", (6.95, 2.6, 0.25), (0.10, 3.6, 0.32), mats["Mat_Metal_Weathering_Steel"])
    # Sunken Bioswale Basin (Z = -0.18 m): Damp soil + River Stone cobble drainage + Dark Hardwood Mulch
    make_box(col, "Bioswale_DampSoil", (8.10, -2.5, -0.14), (2.10, 4.4, 0.08), mats["Mat_Soil_Bioswale_Damp"])
    make_box(col, "Bioswale_RiverStone", (8.10, 1.4, -0.12), (2.10, 3.4, 0.08), mats["Mat_Gravel_RiverStone_Bioswale"])
    make_box(col, "PlantingBed_Mulch", (8.10, -5.8, 0.02), (2.10, 2.6, 0.08), mats["Mat_Mulch_Hardwood_Dark"])

    # 6. CALIBRATED MIDWEST TURF + ATHLETIC STRIPED TURF + WABASH RIVER CORNER (X: 9.2 to 13.0)
    make_box(col, "Lawn_Midwest_Lush", (11.1, -3.5, 0.03), (3.8, 8.0, 0.08), mats["Mat_Turf_Midwest_Lush"])
    # Back-right athletic turf strip (wide enough to show clear 5-yard stripes!)
    make_box(col, "Lawn_Athletic_Striped", (11.1, 2.6, 0.03), (3.8, 4.2, 0.08), mats["Mat_Turf_Athletic_Striped"])
    # Wabash River corner (far back-right Y: 4.7 to 7.5, X: 6.9 to 13.0)
    make_box(col, "Bridge_Deck_Apron", (7.8, 6.2, 0.20), (2.2, 2.6, 0.14), mats["Mat_Concrete_Bridge_Deck"])
    make_box(col, "Riverbank_Riprap", (9.6, 6.1, -0.02), (1.7, 2.8, 0.36), mats["Mat_Riprap_Riverbank_Stone"])
    make_box(col, "Wabash_River_Water", (11.7, 6.1, -0.16), (2.7, 2.8, 0.06), mats["Mat_Water_Wabash_River"])

    # 7. ARCHITECTURAL FIXTURES & MATERIAL FINISH SHOWCASE ON PLAZA
    # Historic Purdue Black cast-iron fluted post + bollards
    make_cylinder(col, "Fixture_AcornPost", (0.55, -2.5, 0.15), 0.08, 3.2, mats["Mat_Metal_PurdueBlack_CastIron"])
    make_cylinder(col, "Fixture_AcornBase", (0.55, -2.5, 0.15), 0.19, 0.55, mats["Mat_Metal_PurdueBlack_CastIron"])
    for by in (-5.8, -4.6):
        make_cylinder(col, f"Fixture_Bollard_{by:.1f}", (0.45, by, 0.15), 0.09, 0.92, mats["Mat_Metal_PurdueBlack_CastIron"])
    # Galvanized traffic signal pole
    make_cylinder(col, "Fixture_GalvPole", (-0.15, 4.5, 0.15), 0.10, 4.0, mats["Mat_Metal_Galvanized_Pole"])
    # Limestone gateway pier with Bronze Purdue commemorative plaque
    make_box(col, "Pier_SplitFace", (4.5, -6.2, 0.72), (0.82, 0.82, 1.15), mats["Mat_Limestone_Bedford_SplitFace"])
    make_box(col, "Pier_DressedCap", (4.5, -6.2, 1.35), (0.94, 0.94, 0.12), mats["Mat_Limestone_Bedford_Dressed"])
    make_box(col, "Fixture_BronzePlaque", (4.5, -6.62, 0.85), (0.52, 0.04, 0.38), mats["Mat_Metal_Bronze_Plaque"])
    # Modern WALC Teak-Slat Bench on Cast-Iron Frame
    for s_i, dz in enumerate((0.52, 0.52, 0.52)):
        make_box(col, f"Bench_TeakSeat_{s_i}", (4.9, -1.8 + s_i * 0.14, 0.56), (1.75, 0.11, 0.04), mats["Mat_Wood_Teak_BenchSlat"])
    for b_i in range(2):
        make_box(col, f"Bench_TeakBack_{b_i}", (4.9, -1.42, 0.78 + b_i * 0.15), (1.75, 0.04, 0.11), mats["Mat_Wood_Teak_BenchSlat"])
    make_box(col, "Bench_Leg_L", (4.2, -1.65, 0.34), (0.08, 0.44, 0.40), mats["Mat_Metal_PurdueBlack_CastIron"])
    make_box(col, "Bench_Leg_R", (5.6, -1.65, 0.34), (0.08, 0.44, 0.40), mats["Mat_Metal_PurdueBlack_CastIron"])
    # CityBus Shelter tempered glass windscreen & roof canopy on sidewalk/plaza edge
    make_box(col, "Shelter_Frame_L", (1.2, 2.4, 1.30), (0.10, 0.10, 2.30), mats["Mat_Metal_PurdueBlack_CastIron"])
    make_box(col, "Shelter_Frame_R", (1.2, 4.8, 1.30), (0.10, 0.10, 2.30), mats["Mat_Metal_PurdueBlack_CastIron"])
    make_box(col, "Shelter_Roof", (1.5, 3.6, 2.46), (1.45, 2.75, 0.08), mats["Mat_Metal_PurdueBlack_CastIron"])
    make_box(col, "Shelter_GlassBack", (1.2, 3.6, 1.32), (0.03, 2.28, 2.05), mats["Mat_Glass_BusShelter"])
    make_box(col, "Shelter_GlassSide", (1.75, 2.4, 1.32), (1.05, 0.03, 2.05), mats["Mat_Glass_BusShelter"])

    # Camera: crisp architectural hero 3/4 view spanning full road (incl. yellow double line, crosswalk, ADA blue)
    # -> Third St -> 5ft sidewalk + brick plaza -> Bedford limestone seatwall -> sunken bioswale -> lush & striped turf -> Wabash River!
    cam_d = bpy.data.cameras.new("Diorama_Cam")
    cam_d.lens = 26.0
    cam_d.clip_start = 0.1
    cam_d.clip_end = 400.0
    cam = bpy.data.objects.new("Diorama_Cam", cam_d)
    scene.collection.objects.link(cam)
    cam.location = (-1.8, -17.8, 9.4)
    look_at(cam, (1.0, -0.4, 0.25))
    scene.camera = cam

    setup_render_engine(scene, 2048, 1152, samples=64)

    # 4. Neutral Daylight Mini-Diorama
    setup_lighting(scene, "daylight")
    out_day = AUDIT_DIR / "diorama_campus_strip_daylight.png"
    scene.render.filepath = str(out_day)
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", out_day)

    # 5. Golden-Hour Mini-Diorama
    setup_lighting(scene, "golden_hour")
    out_gold = AUDIT_DIR / "diorama_campus_strip_golden_hour.png"
    scene.render.filepath = str(out_gold)
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", out_gold)


def main():
    verify_reopen_and_catalog()
    render_swatch_boards()
    render_campus_mini_diorama()
    print("ALL_AUDITS_COMPLETE")


if __name__ == "__main__":
    main()

"""Multi-angle Cycles OPTIX visual audit renderer for Wave 1 `roads_central_ns`.

Links `Roads_Central_NS` directly from `modular/site/roads/roads_central_ns.blend`
(proving clean reopen + portable nested relative links to Wave 0 material & prop libraries)
and renders:
  1. `01_topdown_corridor_overview.png` — Top-down orthographic full corridor network + building clearance pads
  2. `02_street_university_3rd_signal.png` — Eye-level University St & 3rd St signalized intersection
  3. `03_street_grant_wood_signal.png` — Eye-level S Grant St & W Wood St 4-way signalized intersection
  4. `04_street_oval_drive_historic.png` — Eye-level Oval Drive historic loop, islands & Purdue acorn lamps
  5. `05_street_russell_2nd_stop.png` — Eye-level N Russell St & 2nd St stop-controlled bike corridor
  6. `06_closeup_curb_ada_crosswalk_grate.png` — Macro close-up: 6" curb, gutter, ADA ramp, storm grate & crosswalk
  7. `07_closeup_oval_island_acorn_lamp.png` — Macro close-up: Oval Dr curved curb, turf island & Purdue acorn lamp
  8. `08_closeup_rrfb_bus_shelter.png` — Macro close-up: mid-block RRFB beacon crosswalk & CityBus shelter
"""

import json
import math
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

AUDIT_DIR = Path(__file__).resolve().parent
ROOT = AUDIT_DIR.parents[2]
ROADS_BLEND = ROOT / "modular" / "site" / "roads" / "roads_central_ns.blend"
MASK_PATH = ROOT / "research" / "campus_environment" / "building_footprints_mask.json"


def setup_cycles(samples: int = 48, res_x: int = 2000, res_y: int = 1125):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.refresh_devices()
    used_gpu = False
    for dev_type in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = dev_type
            prefs.refresh_devices()
            if any(d.type == dev_type for d in prefs.devices):
                for d in prefs.devices:
                    d.use = (d.type == dev_type)
                scene.cycles.device = "GPU"
                used_gpu = True
                break
        except Exception:
            pass
    if not used_gpu:
        scene.cycles.device = "CPU"

    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 3
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Base Contrast"
    scene.view_settings.exposure = 0.05


def setup_daylight(sun_elev_deg: float = 42.0, sun_az_deg: float = 148.0, bg_strength: float = 0.16):
    scene = bpy.context.scene
    world = bpy.data.worlds.new("Purdue_Daylight")
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(sun_elev_deg)
    sky.sun_rotation = math.radians(sun_az_deg)
    sky.air_density = 1.0
    sky.ozone_density = 1.2
    bg.inputs["Strength"].default_value = bg_strength
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    scene.world = world


def add_preview_context_ground_and_buildings():
    """Add preview-only subgrade lawn (-0.020m) & low translucent context building pads to inspect clearance."""
    # Subgrade turf plane strictly at Z = -0.020 m (matching Layer A Terrain contract!)
    bm_g = bmesh.new()
    bm_g.faces.new([
        bm_g.verts.new((-1600, -1400, -0.020)),
        bm_g.verts.new((2000, -1400, -0.020)),
        bm_g.verts.new((2000, 1400, -0.020)),
        bm_g.verts.new((-1600, 1400, -0.020)),
    ])
    me_g = bpy.data.meshes.new("Preview_Subgrade_Mesh")
    bm_g.to_mesh(me_g); bm_g.free()
    mat_g = bpy.data.materials.new("Preview_Turf_Mat")
    bsdf_g = mat_g.node_tree.nodes["Principled BSDF"]
    bsdf_g.inputs["Base Color"].default_value = (0.14, 0.24, 0.08, 1.0)
    bsdf_g.inputs["Roughness"].default_value = 0.92
    me_g.materials.append(mat_g)
    obj_g = bpy.data.objects.new("Preview_Subgrade_Turf", me_g)
    bpy.context.scene.collection.objects.link(obj_g)

    # Low architectural massing silhouettes from building_footprints_mask.json (preview-only context!)
    mask = json.loads(MASK_PATH.read_text(encoding="utf-8"))
    bm_b = bmesh.new()
    for b in mask.get("buildings", []):
        if not b.get("in_campus_bounds", True):
            continue
        bb = b["footprint_bbox_xy_m"]
        if bb[1] < -800 or bb[0] > 1000 or bb[3] < -1300 or bb[2] > 1250:
            continue
        poly = b["polygon_xy_m"]
        if len(poly) < 3:
            continue
        zb = b.get("z_bounds_m") or [0.0, 11.0]
        h = max(4.0, min(24.0, float(zb[1]) - float(zb[0]))) if len(zb) >= 2 else 10.0
        bot = [bm_b.verts.new((p[0], p[1], 0.0)) for p in poly]
        top = [bm_b.verts.new((p[0], p[1], h)) for p in poly]
        n = len(poly)
        for i in range(n):
            in_n = (i + 1) % n
            try:
                bm_b.faces.new((bot[i], bot[in_n], top[in_n], top[i]))
            except ValueError:
                pass
        try:
            bm_b.faces.new(top)
        except ValueError:
            pass
    bmesh.ops.recalc_face_normals(bm_b, faces=bm_b.faces)
    me_b = bpy.data.meshes.new("Preview_Buildings_Context_Mesh")
    bm_b.to_mesh(me_b); bm_b.free()
    mat_b = bpy.data.materials.new("Preview_Building_Clay")
    bsdf_b = mat_b.node_tree.nodes["Principled BSDF"]
    bsdf_b.inputs["Base Color"].default_value = (0.48, 0.34, 0.27, 1.0)  # muted Purdue brick-clay context
    bsdf_b.inputs["Roughness"].default_value = 0.85
    me_b.materials.append(mat_b)
    obj_b = bpy.data.objects.new("Preview_Buildings_Context", me_b)
    bpy.context.scene.collection.objects.link(obj_b)
    return obj_b


def set_camera(loc, target, lens=35.0, ortho_scale=None):
    cam = bpy.context.scene.camera
    if cam is None:
        cam_d = bpy.data.cameras.new("AuditCam")
        cam = bpy.data.objects.new("AuditCam", cam_d)
        bpy.context.scene.collection.objects.link(cam)
        bpy.context.scene.camera = cam
    cam_d = cam.data
    if ortho_scale is not None:
        cam_d.type = "ORTHO"
        cam_d.ortho_scale = ortho_scale
    else:
        cam_d.type = "PERSP"
        cam_d.lens = lens
    cam_d.clip_start = 0.1
    cam_d.clip_end = 4000.0
    cam.location = Vector(loc)
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()


def render_shot(name: str, res_x: int = 2000, res_y: int = 1125, samples: int = 48):
    scene = bpy.context.scene
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.cycles.samples = samples
    out_p = AUDIT_DIR / name
    scene.render.filepath = str(out_p)
    bpy.ops.render.render(write_still=True)
    print("RENDERED", name)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    setup_cycles(samples=48, res_x=2000, res_y=1125)
    setup_daylight(sun_elev_deg=40.0, sun_az_deg=142.0, bg_strength=0.16)

    # Link the saved Roads_Central_NS collection directly!
    with bpy.data.libraries.load(str(ROADS_BLEND), link=True) as (src, dst):
        if "Roads_Central_NS" not in src.collections:
            raise RuntimeError("Roads_Central_NS collection not found!")
        dst.collections = ["Roads_Central_NS"]
    roads_col = dst.collections[0]
    bpy.context.scene.collection.children.link(roads_col)

    bldg_obj = add_preview_context_ground_and_buildings()

    # Locate one real CityBus shelter & one real RRFB crossing beacon from the linked collection for close-up framing!
    bus_locs = []
    rrfb_locs = []
    for o in roads_col.all_objects:
        if o.type == "EMPTY" and o.instance_collection:
            cname = o.instance_collection.name
            if cname == "Prop_CityBus_Shelter":
                bus_locs.append(o.matrix_world.translation.copy())
            elif cname == "Prop_Pedestrian_CrossingBeacon":
                rrfb_locs.append(o.matrix_world.translation.copy())
    print(f"Found {len(bus_locs)} linked CityBus shelters, {len(rrfb_locs)} linked RRFB beacons")

    # 1. Top-down Orthographic Overview of full roads_central_ns corridor network
    set_camera(loc=(120.0, -90.0, 900.0), target=(120.0, -90.0, 0.0), ortho_scale=2350.0)
    render_shot("01_topdown_corridor_overview.png", res_x=2000, res_y=2000, samples=36)

    # 2. Eye-level Street View: North University Street & 3rd Street Signalized Intersection (-252.1, -14.6)
    set_camera(loc=(-249.0, -56.0, 2.6), target=(-252.1, -12.0, 2.2), lens=32.0)
    render_shot("02_street_university_3rd_signal.png", res_x=2000, res_y=1125, samples=48)

    # 3. Eye-level Street View: South Grant Street & West Wood Street 4-Way Signalized Intersection (285.8, -585.2)
    set_camera(loc=(288.0, -622.0, 2.8), target=(285.8, -583.0, 2.4), lens=32.0)
    render_shot("03_street_grant_wood_signal.png", res_x=2000, res_y=1125, samples=48)

    # 4. Eye-level Historic Campus View: Oval Drive sweeping north arc, curbed turf island & Purdue Acorn Lamps!
    set_camera(loc=(-78.0, -170.0, 3.0), target=(-22.0, -162.0, 1.8), lens=30.0)
    render_shot("04_street_oval_drive_historic.png", res_x=2000, res_y=1125, samples=48)

    # 5. Eye-level Street View: North Russell Street & 2nd Street Stop-Controlled Bike Corridor (-461.9, -126.6)
    set_camera(loc=(-459.0, -166.0, 2.6), target=(-461.9, -124.0, 1.8), lens=32.0)
    render_shot("05_street_russell_2nd_stop.png", res_x=2000, res_y=1125, samples=48)

    # 6. Macro Close-up: S Grant St & W Wood St corner — 6" curb, gutter, solid ADA tactile ramp, storm grate, crosswalk & signal pole!
    set_camera(loc=(283.5, -599.5, 1.55), target=(291.5, -588.5, 0.75), lens=36.0)
    render_shot("06_closeup_curb_ada_crosswalk_grate.png", res_x=2000, res_y=1125, samples=56)

    # 7. Macro Close-up: Oval Drive south entry curbed landscaped island + historic black fluted Purdue Acorn Lamp!
    set_camera(loc=(-104.5, -330.0, 1.85), target=(-95.5, -347.5, 1.55), lens=36.0)
    render_shot("07_closeup_oval_island_acorn_lamp.png", res_x=2000, res_y=1125, samples=56)

    # 8. Macro Close-up: South Grant Street CityBus Shelter on solid concrete boarding pad + bike lane + crosswalk!
    set_camera(loc=(284.5, -616.0, 1.95), target=(292.0, -600.5, 1.25), lens=38.0)
    render_shot("08_closeup_bus_shelter_streetscape.png", res_x=2000, res_y=1125, samples=56)

    print("ALL_ROADS_CENTRAL_NS_RENDERS_COMPLETE")


if __name__ == "__main__":
    main()

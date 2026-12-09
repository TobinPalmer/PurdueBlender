import bpy
import json
import math
from pathlib import Path
from mathutils import Vector

out_dir = Path(r"C:\Users\Tobin\Documents\Blender\PurdueMap\audit\site\wave4_master_integration")
out_dir.mkdir(parents=True, exist_ok=True)

# 1. INDEPENDENT AUDIT OF FRESH-OPENED MASTER BLEND
libs = list(bpy.data.libraries)
missing_libs = []
non_rel_libs = []
site_libs = []
for lib in libs:
    fp = lib.filepath or ""
    if not fp.startswith("//"):
        non_rel_libs.append({"name": lib.name, "filepath": fp})
    abs_p = Path(bpy.path.abspath(fp)) if fp else None
    if bool(getattr(lib, "is_missing", False)) or not (abs_p and abs_p.is_file()):
        missing_libs.append({"name": lib.name, "filepath": fp})
    if "modular/site/" in fp.replace("\\", "/").lower() or "site/" in fp.replace("\\", "/").lower():
        site_libs.append({"name": lib.name, "filepath": fp})

def col_children_names(cname):
    c = bpy.data.collections.get(cname)
    if not c:
        return None
    return {
        "child_collections": sorted([ch.name for ch in c.children]),
        "direct_objects_count": len(c.objects),
        "all_objects_count": len(c.all_objects),
    }

site_groups = {
    g: col_children_names(g)
    for g in (
        "Site_00_Terrain_Wabash",
        "Site_01_Roads_Corridors",
        "Site_02_Campus_Precincts",
        "Site_03_Preserved_Fountains_And_Landmarks",
    )
}

# Check Site_03 preserved objects breakdown
s3 = bpy.data.collections.get("Site_03_Preserved_Fountains_And_Landmarks")
s3_breakdown = {"loeb": 0, "engineering_fountain": 0, "skybridge": 0, "camera": 0, "other": 0, "sample_other": []}
if s3:
    for o in s3.all_objects:
        low = o.name.lower()
        if "loeb" in low or "founderspark" in low:
            s3_breakdown["loeb"] += 1
        elif "fountain" in low:
            s3_breakdown["engineering_fountain"] += 1
        elif "skybridge" in low:
            s3_breakdown["skybridge"] += 1
        elif o.type == "CAMERA" or low.startswith("cam_"):
            s3_breakdown["camera"] += 1
        else:
            s3_breakdown["other"] += 1
            if len(s3_breakdown["sample_other"]) < 15:
                s3_breakdown["sample_other"].append(o.name)

# Check for ANY banned legacy crude site objects active in scene
banned_prefixes = (
    "Purdue_Terrain_Ground",
    "Purdue_Road_",
    "Purdue_Dedicated_",
    "Purdue_Raised_",
    "Purdue_Intersection_",
    "Purdue_Elevated_",
    "Centennial_Mall_",
    "WALC_Entrance_",
    "Third_Street_",
    "Engineering_Mall_",
    "Linked_Engineering_Mall_Patch",
    "Asset_campus_site",
)
legacy_conflicts = []
for o in bpy.context.scene.objects:
    # Only flag if from campus_site.blend or local master (NOT our new Terrain_Campus_Wabash!)
    lib_fp = (o.library.filepath if o.library else "").replace("\\", "/").lower()
    if any(o.name.startswith(p) for p in banned_prefixes):
        if "campus_site.blend" in lib_fp or "engineering_mall_groundwork_patch" in lib_fp or o.library is None:
            legacy_conflicts.append({"name": o.name, "lib": lib_fp})
for c in bpy.context.scene.collection.children_recursive:
    if c.name in ("Linked_Engineering_Mall_Patch", "Asset_campus_site"):
        legacy_conflicts.append({"collection": c.name})

placement_markers = [o.name for o in bpy.context.scene.objects if o.name.startswith("Placement_")]
pgsc_ok = bpy.data.collections.get("MasterOverride_NorthwesternParkingGarage_PGSC") is not None

# Count active 18 site modules
linked_site_18 = []
for g in ("Site_00_Terrain_Wabash", "Site_01_Roads_Corridors", "Site_02_Campus_Precincts"):
    col = bpy.data.collections.get(g)
    if col:
        for ch in col.children:
            linked_site_18.append(ch.name)
        for o in col.objects:
            if o.type == "EMPTY" and o.instance_type == "COLLECTION" and o.instance_collection:
                linked_site_18.append(o.instance_collection.name)

audit = {
    "blend_path": bpy.data.filepath,
    "blender_version": bpy.app.version_string,
    "total_libraries": len(libs),
    "missing_libraries_count": len(missing_libs),
    "missing_libraries": missing_libs[:20],
    "non_relative_libraries_count": len(non_rel_libs),
    "non_relative_libraries": non_rel_libs[:20],
    "site_libraries_count": len(site_libs),
    "site_groups": site_groups,
    "site_modules_linked_count": len(set(linked_site_18)),
    "site_modules_linked": sorted(set(linked_site_18)),
    "site_03_preserved_breakdown": s3_breakdown,
    "legacy_conflicts_count": len(legacy_conflicts),
    "legacy_conflicts": legacy_conflicts[:20],
    "placement_markers_count": len(placement_markers),
    "pgsc_override_present": pgsc_ok,
    "scene_objects_total": len(bpy.context.scene.objects),
}
(out_dir / "independent_master_audit.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")
print("MASTER_AUDIT_SUMMARY", json.dumps({
    "libs": len(libs),
    "missing": len(missing_libs),
    "non_rel": len(non_rel_libs),
    "site_18": len(set(linked_site_18)),
    "s3": s3_breakdown,
    "legacy_conflicts": len(legacy_conflicts),
    "placements": len(placement_markers),
    "pgsc": pgsc_ok,
}))

# 2. RENDER 6 LIVE SHOWCASE VIEWS DIRECTLY FROM purdue_campus_master.blend (read-only, never save!)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "GPU"
try:
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = True
except Exception:
    scene.cycles.device = "CPU"

scene.cycles.samples = 48
scene.cycles.use_denoising = True
scene.cycles.transparent_max_bounces = 24
scene.cycles.max_bounces = 8
scene.cycles.diffuse_bounces = 3
scene.cycles.glossy_bounces = 3
scene.render.resolution_x = 1600
scene.render.resolution_y = 900
scene.render.resolution_percentage = 100
scene.view_settings.view_transform = "AgX"
scene.view_settings.exposure = 0.0

# Ensure crisp daytime sky for showcase clarity (without modifying saved .blend)
w = bpy.data.worlds.new("Wave4_Showcase_Daylight")
scene.world = w
wn = w.node_tree.nodes
wl = w.node_tree.links
wn.clear()
sky = wn.new("ShaderNodeTexSky")
sky.sky_type = "MULTIPLE_SCATTERING"
sky.sun_disc = True
sky.sun_elevation = math.radians(36.0)
sky.sun_rotation = math.radians(145.0)
sky.air_density = 1.15
if hasattr(sky, "aerosol_density"):
    sky.aerosol_density = 1.0
bg = wn.new("ShaderNodeBackground")
bg.inputs["Strength"].default_value = 0.28
out_w = wn.new("ShaderNodeOutputWorld")
wl.new(sky.outputs["Color"], bg.inputs["Color"])
wl.new(bg.outputs["Background"], out_w.inputs["Surface"])

# Mute any dark sunset sun if present so daylight sky dominates cleanly
for o in scene.objects:
    if o.type == "LIGHT" and "sunset" in o.name.lower():
        o.hide_render = True

cam_data = bpy.data.cameras.new("Wave4_Showcase_Cam")
cam_data.clip_start = 0.2
cam_data.clip_end = 10000.0
cam_obj = bpy.data.objects.new("Wave4_Showcase_Cam", cam_data)
scene.collection.objects.link(cam_obj)
scene.camera = cam_obj

def set_cam(loc, target, lens=32.0):
    cam_obj.location = Vector(loc)
    direction = Vector(target) - Vector(loc)
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    cam_data.lens = lens

shots = [
    ("01_master_full_campus_aerial.png", (-920.0, -820.0, 620.0), (-60.0, 80.0, 0.0), 28.0),
    ("02_master_walc_belltower_engineering_core.png", (-145.0, -90.0, 72.0), (15.0, 75.0, 8.0), 32.0),
    ("03_master_memorial_mall_loeb_pmu_state.png", (-118.0, -342.0, 36.0), (35.0, -210.0, 8.0), 30.0),
    ("04_master_third_street_promenade.png", (-555.0, -14.0, 12.0), (-320.0, -10.0, 4.0), 32.0),
    ("05_master_north_athletics_slayter_hill.png", (-860.0, 290.0, 110.0), (-260.0, 720.0, 10.0), 28.0),
    ("06_master_wabash_chauncey_myers_bridge.png", (760.0, -350.0, 115.0), (1300.0, -110.0, -12.0), 30.0),
]

for fname, loc, tgt, lens in shots:
    set_cam(loc, tgt, lens)
    scene.render.filepath = str(out_dir / fname)
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", fname)

print("WAVE4_MASTER_VERIFY_DONE")

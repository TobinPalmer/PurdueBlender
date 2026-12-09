"""Neutral-daylight Cycles METAL GPU render suite for VMIF second-pass r01 (exterior + interior)."""
import bpy
import math
import pathlib
from mathutils import Vector

ASSET_ID = "massing_veterinary_medicine_isolation_facility_66d1305"
BLEND_PATH = pathlib.Path(f"/Users/tobin/Documents/Code/Blender/PurdueMap/modular/buildings/{ASSET_ID}.blend")
BASE_DIR = pathlib.Path(f"/Users/tobin/Documents/Code/Blender/PurdueMap/audit/{ASSET_ID}/second_pass/revision_r01")
EXT_DIR = BASE_DIR / "renders_exterior"
INT_DIR = BASE_DIR / "renders_interior"
EXT_DIR.mkdir(parents=True, exist_ok=True)
INT_DIR.mkdir(parents=True, exist_ok=True)

OX, OY = -138.357527, -1046.114271
THETA = math.radians(-1.1735)
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)

def uv(u, v, z=0.0):
    return Vector((OX + u * COS_T - v * SIN_T, OY + u * SIN_T + v * COS_T, z))

bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
sc = bpy.context.scene
sc.render.engine = "CYCLES"

# Enable METAL GPU cleanly on macOS
prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "METAL"
prefs.get_devices()
gpu_ok = False
for d in prefs.devices:
    if d.type == "METAL":
        d.use = True
        gpu_ok = True
    else:
        d.use = False
sc.cycles.device = "GPU" if gpu_ok else "CPU"
print("Cycles device:", sc.cycles.device, "METAL:", gpu_ok)

sc.cycles.samples = 48
sc.cycles.use_adaptive_sampling = True
sc.cycles.adaptive_threshold = 0.02
sc.cycles.use_denoising = True
sc.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
try:
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
except Exception:
    pass
sc.render.resolution_x = 1280
sc.render.resolution_y = 800
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = "PNG"
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "None"
sc.view_settings.exposure = 0.0

# Neutral Daylight World + Crisp Sun + Ground Context Plane (temporary in memory, NEVER saved back to .blend!)
world = bpy.data.worlds.new("VMIF_RenderWorld")
sc.world = world
world.use_nodes = True
nt = world.node_tree
bg = nt.nodes.get("Background")
bg.inputs["Color"].default_value = (0.58, 0.72, 0.90, 1.0)
bg.inputs["Strength"].default_value = 0.65

# Sun lamp (clear neutral daylight from SSW/NW swapped per view if needed, default SW elevation 42 deg)
sun_d = bpy.data.lights.new("TempSun", "SUN")
sun_d.energy = 3.6
sun_d.angle = math.radians(1.2)
sun_d.color = (1.0, 0.98, 0.94)
sun_o = bpy.data.objects.new("TempSun", sun_d)
sc.collection.objects.link(sun_o)

def set_sun(azim_deg, elev_deg=38.0, energy=3.6):
    sun_d.energy = energy
    # Point sun from (azim, elev) toward origin
    az = math.radians(azim_deg)
    el = math.radians(elev_deg)
    d = Vector((-math.cos(el)*math.sin(az), -math.cos(el)*math.cos(az), -math.sin(el)))
    sun_o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()

# Neutral matte campus ground plane at Z = -0.015 (paved concrete/asphalt apron + surrounding turf)
bpy.ops.mesh.primitive_plane_add(size=180.0, location=uv(18.5, 4.0, -0.015))
gnd = bpy.context.active_object
gnd.name = "TempGround"
gm = bpy.data.materials.new("TempGroundMat")
gm.use_nodes = True
gb = gm.node_tree.nodes["Principled BSDF"]
gb.inputs["Base Color"].default_value = (0.28, 0.28, 0.26, 1.0)
gb.inputs["Roughness"].default_value = 0.92
gnd.data.materials.append(gm)

# Temporary camera
cam_d = bpy.data.cameras.new("TempCam")
cam_o = bpy.data.objects.new("TempCam", cam_d)
sc.collection.objects.link(cam_o)
sc.camera = cam_o

def render_view(out_path, eye_uvz, tgt_uvz, lens=32.0, ortho_scale=None, sun_az=215.0, sun_el=38.0, sun_e=3.6, bg_str=0.65):
    only = __import__("os").environ.get("ONLY_VIEWS", "").strip()
    if only and out_path.name not in set(only.split(",")):
        return
    bg.inputs["Strength"].default_value = bg_str
    set_sun(sun_az, sun_el, sun_e)
    eye = uv(*eye_uvz)
    tgt = uv(*tgt_uvz)
    cam_o.location = eye
    cam_o.rotation_euler = (tgt - eye).to_track_quat("-Z", "Y").to_euler()
    if ortho_scale is not None:
        cam_d.type = "ORTHO"
        cam_d.ortho_scale = ortho_scale
    else:
        cam_d.type = "PERSP"
        cam_d.lens = lens
    cam_d.clip_start = 0.08
    cam_d.clip_end = 400.0
    sc.render.filepath = str(out_path)
    bpy.ops.render.render(write_still=True)
    print("Rendered:", out_path.name)

# ==============================================================================
# 1. EXTERIOR RENDERS (11 Views)
# ==============================================================================
# Cardinal Elevations (elevated slightly so full facade + roof silhouettes read clearly)
render_view(EXT_DIR / "ext_elev_north.png", (18.5, 42.0, 5.2), (18.5, 10.0, 2.5), lens=38.0, sun_az=325.0, sun_el=36.0)
render_view(EXT_DIR / "ext_elev_south.png", (18.5, -38.0, 5.2), (18.5, 0.0, 2.5), lens=38.0, sun_az=210.0, sun_el=38.0)
render_view(EXT_DIR / "ext_elev_west.png",  (-26.0, 4.0, 4.5), (4.0, 4.0, 2.3), lens=38.0, sun_az=245.0, sun_el=36.0)
render_view(EXT_DIR / "ext_elev_east.png",  (62.0, 4.0, 4.5), (34.0, 4.0, 2.3), lens=38.0, sun_az=125.0, sun_el=36.0)

# 4 Hero 3/4 Obliques
render_view(EXT_DIR / "ext_hero_nw.png", (-16.0, 32.0, 10.5), (16.5, 5.0, 2.4), lens=34.0, sun_az=310.0, sun_el=38.0)
render_view(EXT_DIR / "ext_hero_ne.png", (52.0, 32.0, 10.5), (19.5, 5.0, 2.4), lens=34.0, sun_az=45.0, sun_el=38.0)
render_view(EXT_DIR / "ext_hero_sw.png", (-16.0, -24.0, 10.5), (16.5, 2.0, 2.4), lens=34.0, sun_az=220.0, sun_el=38.0)
render_view(EXT_DIR / "ext_hero_se.png", (52.0, -24.0, 10.5), (20.5, 2.0, 2.4), lens=34.0, sun_az=140.0, sun_el=38.0)

# Entrance & Receiving Bay Closeups
render_view(EXT_DIR / "ext_closeup_staff_entry.png", (15.8, 22.8, 2.5), (16.6, 12.8, 2.35), lens=32.0, sun_az=335.0, sun_el=36.0)
render_view(EXT_DIR / "ext_closeup_receiving_bay.png", (-10.2, 1.2, 2.2), (0.0, 5.2, 1.9), lens=32.0, sun_az=240.0, sun_el=36.0)

# Top-Down Orthographic Roof Plan (matching Esri World Imagery aerial!)
render_view(EXT_DIR / "ext_roof_ortho.png", (18.5, 3.0, 65.0), (18.5, 3.0, 0.0), ortho_scale=46.0, sun_az=200.0, sun_el=48.0)

# ==============================================================================
# 2. INTERIOR RENDERS (10 Views: Full Cutaway + 9 Detailed Room/Corridor Views!)
# ==============================================================================
# Full Cutaway Overview (temporarily hide roofs + exterior ceiling deck only for plan_00!)
roof_obj = bpy.data.objects.get("VMIF_Roofs")
if roof_obj:
    roof_obj.hide_render = True
render_view(INT_DIR / "int_00_cutaway_plan.png", (18.5, -20.0, 34.0), (18.5, 3.5, 1.0), lens=36.0, sun_az=210.0, sun_el=52.0, sun_e=2.4, bg_str=0.45)
if roof_obj:
    roof_obj.hide_render = False

# Enclosed Interior Views (with roof ON, relying on true native Cycles AREA lights + real daylight windows!)
# 1. Central Bio-Security Viewing Corridor looking East down all 8 stall observation windows & protocol doors
render_view(INT_DIR / "int_01_corridor_stalls.png", (18.2, 5.22, 1.65), (34.5, 5.22, 1.45), lens=24.0, sun_az=140.0, sun_el=36.0, sun_e=2.8, bg_str=0.55)
# 2. Equine Negative-Pressure Isolation Stall Closeup (Stall 2: shows waterer, 2-sided corner hay rack, tie ring & clerestory!)
render_view(INT_DIR / "int_02_equine_stall.png", (26.15, 7.15, 1.58), (28.35, 9.75, 1.32), lens=18.5, sun_az=330.0, sun_el=36.0, sun_e=2.8, bg_str=0.55)
# 3. Cattle Isolation Stall 8 w/ Steel Restraint Squeeze Chute (u=33.14..36.77, v=0.34..3.84)
render_view(INT_DIR / "int_03_cattle_stall.png", (33.45, 3.35, 1.68), (35.85, 1.45, 1.15), lens=21.0, sun_az=160.0, sun_el=36.0, sun_e=2.8, bg_str=0.55)
# 4. Large-Animal Treatment & Exam Suite (equine stocks, red endoscopy monitor cart, stainless table & tambour cabinets!)
render_view(INT_DIR / "int_04_treatment_exam.png", (1.20, 7.08, 1.62), (5.55, 9.10, 1.22), lens=21.0, sun_az=320.0, sun_el=36.0, sun_e=2.8, bg_str=0.55)
# 5. Central Sterilization / Autoclave & Washroom (u=7.50..11.87, v=6.94..10.10)
render_view(INT_DIR / "int_05_sterilization_autoclave.png", (10.55, 7.35, 1.62), (8.30, 9.20, 1.25), lens=22.0, sun_az=320.0, sun_el=36.0, sun_e=2.8, bg_str=0.55)
# 6a. Staff Bio-Security Entry Airlock & Gowning/Locker Room (u=12.21..16.16, v=6.61..12.54)
render_view(INT_DIR / "int_06a_staff_airlock.png", (13.60, 7.15, 1.65), (14.70, 11.40, 1.30), lens=22.0, sun_az=340.0, sun_el=36.0, sun_e=2.8, bg_str=0.55)
# 6b. Complete ADA Restroom & Decontamination Shower (u=16.30..18.90, v=6.61..12.54)
render_view(INT_DIR / "int_06b_ada_restroom.png", (17.55, 6.95, 1.55), (17.55, 10.60, 1.05), lens=20.0, sun_az=340.0, sun_el=36.0, sun_e=2.8, bg_str=0.55)
# 7. Clinician 24/7 Video Monitoring Office (dual-monitor 8-stall CCTV workstation, L-desk, caster chair, whiteboard)
render_view(INT_DIR / "int_07_clinician_office.png", (19.45, 7.35, 1.62), (21.35, 10.10, 1.15), lens=21.0, sun_az=340.0, sun_el=36.0, sun_e=2.8, bg_str=0.55)
# 8. Negative-Pressure HEPA / HVAC Mechanical Plant (4 AHUs w/ BMS gauges, duct risers, boilers, hydronic piping & control panel)
render_view(INT_DIR / "int_08_hepa_mechanical.png", (17.08, -6.20, 1.78), (17.08, 2.40, 1.48), lens=18.5, sun_az=200.0, sun_el=36.0, sun_e=2.4, bg_str=0.50)

print("ALL 21 RENDERS COMPLETE!")

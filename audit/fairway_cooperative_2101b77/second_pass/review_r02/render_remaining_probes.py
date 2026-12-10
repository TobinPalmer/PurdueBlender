import bpy
import bmesh
import json
import math
import os
from mathutils import Vector
from mathutils.bvhtree import BVHTree

OUT_DIR = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/fairway_cooperative_2101b77/second_pass/review_r02"
RENDERS_DIR = os.path.join(OUT_DIR, "renders")
os.makedirs(RENDERS_DIR, exist_ok=True)

ORIGIN = Vector((-1148.6409, 524.7750, 0.0))
EU = Vector((0.514994, -0.857194, 0.0)).normalized()
EV = Vector((0.857194, 0.514994, 0.0)).normalized()
EZ = Vector((0.0, 0.0, 1.0))

def uvz_to_world(u, v, z):
    return ORIGIN + EU * u + EV * v + EZ * z

# Measure exact stair door headroom from z_fl + 0.35 upward (clear of floor slab)
all_verts, all_tris, tri_meta = [], [], []
for obj in bpy.data.objects:
    if obj.type != "MESH":
        continue
    me = obj.data; mw = obj.matrix_world
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces[:])
    base = len(all_verts)
    for v in bm.verts: all_verts.append(mw @ v.co)
    for f in bm.faces:
        mn = me.materials[f.material_index].name if (0 <= f.material_index < len(me.materials) and me.materials[f.material_index]) else "None"
        all_tris.append((base + f.verts[0].index, base + f.verts[1].index, base + f.verts[2].index))
        tri_meta.append((obj.name, mn))
    bm.free()
bvh = BVHTree.FromPolygons(all_verts, all_tris, all_triangles=True)

headroom_exact = {}
for lvl, z_floor in [("L0", 0.12), ("L1", 3.30), ("L2", 6.50)]:
    # Cast from z_floor + 0.35 upward right in front of West (u=10.97, v=3.20) & East (u=23.17, v=9.15) fire doors
    hw, _, iw, dw = bvh.ray_cast(uvz_to_world(10.97, 3.20, z_floor + 0.35), EZ, 4.0)
    he, _, ie, de = bvh.ray_cast(uvz_to_world(23.17, 9.15, z_floor + 0.35), EZ, 4.0)
    headroom_exact[lvl] = {
        "west_clear_headroom_m": round(dw + 0.35, 2) if hw else None,
        "west_overhead_mat": tri_meta[iw][1] if hw else None,
        "east_clear_headroom_m": round(de + 0.35, 2) if he else None,
        "east_overhead_mat": tri_meta[ie][1] if he else None,
    }

# Update inspection_report.json with exact stair headroom
rep_path = os.path.join(OUT_DIR, "inspection_report.json")
with open(rep_path) as f:
    rep = json.load(f)
rep["arch_checks"]["stair_door_headroom_exact"] = headroom_exact
with open(rep_path, "w") as f:
    json.dump(rep, f, indent=2)
print("HEADROOM_EXACT:", json.dumps(headroom_exact))

scene = bpy.context.scene
scene.render.engine = "CYCLES"
prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "METAL"
prefs.get_devices()
for d in prefs.devices:
    d.use = (d.type == "METAL")
scene.cycles.device = "GPU"
scene.cycles.samples = 36
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 8
scene.cycles.diffuse_bounces = 4
scene.cycles.glossy_bounces = 4
scene.cycles.transmission_bounces = 6
scene.render.resolution_x = 1280
scene.render.resolution_y = 854
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "None"
scene.view_settings.exposure = 0.25

world = bpy.data.worlds.new("_VerifierSky2")
scene.world = world
nt = world.node_tree
nt.nodes.clear()
out = nt.nodes.new("ShaderNodeOutputWorld")
bg = nt.nodes.new("ShaderNodeBackground")
bg.inputs["Strength"].default_value = 0.30
sky = nt.nodes.new("ShaderNodeTexSky")
sky.sky_type = "MULTIPLE_SCATTERING"
sky.sun_disc = True
sky.sun_elevation = math.radians(34.0)
sky.sun_rotation = math.radians(215.0)
sky.air_density = 1.1
nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

cam_data = bpy.data.cameras.new("_VerifierCam2")
cam_obj = bpy.data.objects.new("_VerifierCam2", cam_data)
scene.collection.objects.link(cam_obj)
scene.camera = cam_obj

def render_probe(fname, cam_uvz, tgt_uvz, lens=20.0, exposure=0.25):
    scene.view_settings.exposure = exposure
    loc = uvz_to_world(*cam_uvz)
    tgt = uvz_to_world(*tgt_uvz)
    cam_obj.location = loc
    cam_obj.rotation_euler = (tgt - loc).normalized().to_track_quat("-Z", "Y").to_euler()
    cam_obj.data.lens = lens
    cam_obj.data.clip_start = 0.05
    cam_obj.data.clip_end = 350.0
    scene.render.filepath = os.path.join(RENDERS_DIR, fname)
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED {fname}")

# Re-render L1 West Stairwell INSIDE from the open landing/flight looking across BOTH stair flight & fire door!
render_probe("r02_v_int_04_l1_west_stair_inside.png", (11.15, 0.70, 4.95), (12.10, 3.60, 4.55), lens=18.0, exposure=0.25)
# L1 East-Stair North Quiet Study Alcove (formerly sealed dark void!)
render_probe("r02_v_int_05_l1_east_alcove_open.png", (23.1, 14.5, 4.80), (26.5, 13.2, 4.45), lens=20.0, exposure=0.25)
# L1 Living Room fireplace firebox close-up (recessed soot brick, grate, embers, split logs, beveled leather sofas)
render_probe("r02_v_int_06_l1_fireplace_close.png", (22.6, 4.9, 4.65), (27.3, 3.2, 4.35), lens=28.0, exposure=0.25)
# L1 Study SW-3 (L-shaped around Elevator) verifying clear SW window & zero furniture overlap
render_probe("r02_v_int_07_l1_study_sw3_clear.png", (18.6, 5.6, 4.80), (15.5, 1.2, 4.50), lens=20.0, exposure=0.25)
# L0 AV/IT Server Room (formerly sealed dark void!)
render_probe("r02_v_int_08_l0_av_server_room.png", (26.3, 14.4, 1.55), (23.2, 13.0, 1.20), lens=20.0, exposure=0.25)

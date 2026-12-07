import os
import json
import math
import bpy
from mathutils import Vector

REPO_ROOT = os.path.abspath(os.getcwd())
BLEND_PATH = os.path.join(REPO_ROOT, "modular", "buildings", "heine_pharmacy.blend")
OUT_DIR = os.path.abspath(os.path.join(REPO_ROOT, "audit", "heine_pharmacy", "second_pass", "review_r04"))
REND_DIR = os.path.abspath(os.path.join(OUT_DIR, "renders"))
os.makedirs(REND_DIR, exist_ok=True)

V4 = Vector((15.511, 33.991, 0.0))
V5 = Vector((36.169, 8.369, 0.0))
V6 = Vector((6.529, -15.552, 0.0))
U_SE = (V5 - V4).normalized()
U_SW = (V6 - V5).normalized()
ORIGIN = V4

def diag_pt(s_sw, s_nw, z):
    return ORIGIN + U_SW * s_sw + U_SE * s_nw + Vector((0.0, 0.0, z))

bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)

# Breakdown of coplanar overlaps by height (Z=0 vs above-ground wall/jamb/soffit)
col = bpy.data.collections["Asset_heine_pharmacy"]
mesh_objs = [o for o in col.all_objects if o.type == 'MESH']
buckets = {}
for o in mesh_objs:
    mw = o.matrix_world
    nm = mw.to_3x3().inverted_safe().transposed()
    me = o.data
    mats = [m.name if m else "NONE" for m in me.materials]
    for p in me.polygons:
        if p.area < 0.005:
            continue
        n = (nm @ p.normal).normalized()
        c = mw @ p.center
        d = n.dot(c)
        mname = mats[p.material_index] if p.material_index < len(mats) else "NONE"
        key = (round(n.x, 1), round(n.y, 1), round(n.z, 1), round(d * 50.0))
        buckets.setdefault(key, []).append((o.name, mname, c, n, p.area))

z0_overlaps = 0
wall_overlaps = 0
wall_samples = []
for items in buckets.values():
    if len(items) < 2 or len(items) > 400:
        continue
    for i in range(len(items)):
        oa, ma, ca, na, aa = items[i]
        for j in range(i + 1, len(items)):
            ob, mb, cb, nb, ab = items[j]
            if oa == ob or ma == mb or na.dot(nb) < 0.995:
                continue
            dist_plane = abs((cb - ca).dot(na))
            if dist_plane > 0.006:
                continue
            r_min = math.sqrt(min(aa, ab) / math.pi)
            r_max = math.sqrt(max(aa, ab) / math.pi)
            dist_xy = ((cb - ca) - na * ((cb - ca).dot(na))).length
            if dist_xy < max(0.08, r_min * 0.75) and dist_xy < r_max + r_min * 0.5:
                if abs(ca.z) < 0.05 and abs(na.z) > 0.9:
                    z0_overlaps += 1
                else:
                    wall_overlaps += 1
                    if len(wall_samples) < 20:
                        wall_samples.append(f"{oa}[{ma}] vs {ob}[{mb}] @ ({ca.x:.2f},{ca.y:.2f},{ca.z:.2f}) n=({na.x:.2f},{na.y:.2f},{na.z:.2f})")

with open(os.path.join(OUT_DIR, "overlap_breakdown.json"), "w", encoding="utf-8") as f:
    json.dump({"z0_bottom_overlaps": z0_overlaps, "above_ground_wall_overlaps": wall_overlaps, "wall_samples": wall_samples}, f, indent=2)
print("OVERLAP_BREAKDOWN:", z0_overlaps, wall_overlaps)

sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = 10
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4
sc.cycles.diffuse_bounces = 2
sc.cycles.glossy_bounces = 2
sc.cycles.transparent_max_bounces = 4
sc.render.resolution_x = 768
sc.render.resolution_y = 552
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'PNG'
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Base Contrast'

w = bpy.data.worlds.new("_VERIF_SKY2")
sc.world = w
w.use_nodes = True
nt = w.node_tree
nt.nodes.clear()
out = nt.nodes.new("ShaderNodeOutputWorld")
bg = nt.nodes.new("ShaderNodeBackground")
bg.inputs["Strength"].default_value = 0.16
sky = nt.nodes.new("ShaderNodeTexSky")
sky.sky_type = 'MULTIPLE_SCATTERING'
sky.sun_elevation = math.radians(38.0)
sky.sun_rotation = math.radians(130.0)
nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

bpy.ops.mesh.primitive_plane_add(size=260.0, location=(0.0, 0.0, -0.02))
gp = bpy.context.active_object
gm = bpy.data.materials.new("_VG2")
gm.use_nodes = True
gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.30, 0.31, 0.28, 1.0)
gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
gp.data.materials.append(gm)

cam_d = bpy.data.cameras.new("_VC2")
cam = bpy.data.objects.new("_VC2", cam_d)
sc.collection.objects.link(cam)
sc.camera = cam

def point_cam(loc, tgt, lens=28.0):
    cam.location = Vector(loc)
    cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = lens
    cam.data.clip_start = 0.08
    cam.data.clip_end = 500.0

sc.view_settings.exposure = 0.0
for fname, loc, tgt, lens in [
    ("ext_west_wing.png", (-66.0, -14.0, 13.0), (-26.0, -4.0, 7.2), 30.0),
    ("ext_roof_full.png", (0.0, -22.0, 108.0), (0.0, 0.0, 10.0), 42.0),
]:
    point_cam(loc, tgt, lens)
    sc.render.filepath = os.path.abspath(os.path.join(REND_DIR, fname))
    bpy.ops.render.render(write_still=True)

sc.view_settings.exposure = 0.70
for fname, loc, tgt, lens in [
    ("probe_01_commons_atrium.png", (-19.8, -8.2, 5.45), (-3.8, -10.0, 6.2), 21.0),
    ("probe_02_commons_branding.png", (-5.5, -2.8, 5.30), (-4.2, 1.4, 5.20), 21.0),
    ("probe_03_f1_lobby.png", diag_pt(1.8, 16.4, 1.65), diag_pt(11.0, 16.4, 1.55), 22.0),
    ("probe_04_f1_pharmacy_118.png", diag_pt(6.4, 23.6, 1.65), diag_pt(1.6, 28.5, 1.50), 22.0),
    ("probe_05_f1_auditorium_172.png", (-3.8, -20.2, 2.60), (-10.2, -29.5, 1.50), 21.0),
    ("probe_06_f1_lecture_164.png", (-22.8, -23.1, 2.45), (-22.8, -31.8, 1.55), 22.0),
    ("probe_07_f4_chem_lab.png", diag_pt(10.2, 1.8, 12.85), diag_pt(18.5, 4.4, 12.35), 22.0),
]:
    point_cam(loc, tgt, lens)
    sc.render.filepath = os.path.abspath(os.path.join(REND_DIR, fname))
    bpy.ops.render.render(write_still=True)

print("PART2_DONE")

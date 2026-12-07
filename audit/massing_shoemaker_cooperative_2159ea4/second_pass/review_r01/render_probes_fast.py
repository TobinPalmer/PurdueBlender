import bpy, bmesh, os, json, math
from mathutils import Vector

ASSET = "modular/buildings/massing_shoemaker_cooperative_2159ea4.blend"
REV_DIR = os.path.abspath("audit/massing_shoemaker_cooperative_2159ea4/second_pass/review_r01")
OUT_DIR = os.path.join(REV_DIR, "renders")
os.makedirs(OUT_DIR, exist_ok=True)

CX = 346.4000
CY = -50.1382
THETA = math.radians(38.5604)
UX, UY = math.cos(THETA), math.sin(THETA)
VX, VY = -UY, UX

def uvz(u, v, z):
    return Vector((CX + u * UX + v * VX, CY + u * UY + v * VY, z))

bpy.ops.wm.open_mainfile(filepath=os.path.abspath(ASSET))
sc = bpy.context.scene

# Quick inspection of mesh objects in Interior collections
col = bpy.data.collections.get("Asset_massing_shoemaker_cooperative_2159ea4")
mesh_info = []
for o in col.all_objects:
    if o.type == 'MESH':
        mesh_info.append({
            "name": o.name,
            "verts": len(o.data.vertices),
            "faces": len(o.data.polygons),
            "mats": [m.name for m in o.data.materials if m]
        })
with open(os.path.join(REV_DIR, "mesh_inventory.json"), "w") as f:
    json.dump(mesh_info, f, indent=2)

# Exterior ground skirt
bm_g = bmesh.new()
def add_ground_rect(u0, u1, v0, v1, z=-0.02):
    vs = [bm_g.verts.new(uvz(u, v, z)) for (u, v) in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
    bm_g.faces.new(vs)
add_ground_rect(-200.0, 200.0, 14.18, 200.0)
add_ground_rect(-200.0, 200.0, -200.0, -8.90)
add_ground_rect(8.67, 200.0, -8.90, 14.18)
add_ground_rect(-200.0, -8.36, -8.90, 14.18)
add_ground_rect(7.52, 8.67, -8.90, 3.05)
add_ground_rect(-8.36, -4.00, -2.92, 14.18)
add_ground_rect(-8.36, -3.84, -8.90, -5.41)
me_g = bpy.data.meshes.new("VR_SOSH_GroundMesh")
bm_g.to_mesh(me_g)
bm_g.free()
g = bpy.data.objects.new("VR_SOSH_Ground", me_g)
sc.collection.objects.link(g)
gm = bpy.data.materials.new("VR_SOSH_GM")
gm.use_nodes = True
gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.25, 0.29, 0.23, 1.0)
gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.90
g.data.materials.append(gm)

w = bpy.data.worlds.new("VR_SOSH_W")
w.use_nodes = True
nt = w.node_tree
nt.nodes.clear()
out = nt.nodes.new("ShaderNodeOutputWorld")
bg = nt.nodes.new("ShaderNodeBackground")
sky = nt.nodes.new("ShaderNodeTexSky")
sky.sky_type = "MULTIPLE_SCATTERING"
sky.sun_disc = True
sky.sun_elevation = math.radians(34.0)
sky.sun_rotation = math.radians(125.0)
sky.air_density = 1.0
bg.inputs["Strength"].default_value = 0.14
nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
sc.world = w

sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = 10
sc.cycles.use_adaptive_sampling = True
sc.cycles.adaptive_threshold = 0.06
sc.cycles.use_light_tree = True
sc.cycles.use_denoising = True
try:
    sc.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception:
    pass
sc.cycles.max_bounces = 4
sc.cycles.diffuse_bounces = 2
sc.cycles.glossy_bounces = 2
sc.cycles.transmission_bounces = 3
sc.cycles.transparent_max_bounces = 4
sc.render.resolution_x = 800
sc.render.resolution_y = 520
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'PNG'
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'None'
sc.view_settings.exposure = 0.12

def add_cam(sc, loc, tgt, lens=22):
    for o in list(sc.collection.objects):
        if o.type == 'CAMERA':
            bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new("VR_SOSH_Cam")
    cd.lens = lens
    cd.clip_start = 0.05
    cd.clip_end = 1000.0
    co = bpy.data.objects.new("VR_SOSH_Cam", cd)
    sc.collection.objects.link(co)
    co.location = Vector(loc)
    co.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = co

int_views = [
    ("int_02_bum_room", uvz(5.8, 9.6, 2.25), uvz(-1.5, 11.7, 1.90), 20),
    ("int_03_bum_neon", uvz(-1.0, 9.8, 2.25), uvz(4.6, 13.6, 2.05), 22),
    ("int_04_living_arches", uvz(7.4, 3.8, 2.25), uvz(4.6, 9.6, 2.05), 22),
    ("int_05_basement_dining", uvz(7.4, 4.0, -0.55), uvz(3.6, 11.2, -0.95), 22),
    ("int_06_basement_kitchen", uvz(0.6, 4.0, -0.55), uvz(-2.2, 11.2, -0.85), 22),
    ("int_07_1f_study", uvz(1.2, 2.4, 2.25), uvz(-2.0, 7.8, 1.85), 22),
    ("int_08_2f_bedroom", uvz(1.3, 13.2, 5.45), uvz(-2.8, 9.6, 4.95), 22),
    ("probe_10_1f_stairwell", uvz(2.2, -3.5, 2.30), uvz(0.8, 0.2, 1.60), 20),
    ("probe_11_1f_bath", uvz(-1.2, -1.8, 2.15), uvz(-3.2, 1.5, 1.65), 20),
    ("probe_12_2f_bath", uvz(-1.2, -1.8, 5.35), uvz(-3.2, 1.5, 4.85), 20),
]
for nm, loc, tgt, lens in int_views:
    add_cam(sc, loc, tgt, lens=lens)
    sc.render.filepath = os.path.join(OUT_DIR, nm + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", nm)

print("SOSH FAST PROBES COMPLETE!")

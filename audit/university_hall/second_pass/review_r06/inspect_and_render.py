import bpy, os, json, math, hashlib
from mathutils import Vector

ASSET = "modular/buildings/university_hall.blend"
REV_DIR = os.path.abspath("audit/university_hall/second_pass/review_r06")
OUT_DIR = os.path.join(REV_DIR, "renders")
os.makedirs(OUT_DIR, exist_ok=True)

def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

digest = sha256_file(ASSET)
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(ASSET))
sc = bpy.context.scene
col = bpy.data.collections.get("Asset_university_hall")
objs = list(col.all_objects) if col else []
stray = [o.name for o in bpy.data.objects if col is None or o.name not in col.all_objects]

dg = bpy.context.evaluated_depsgraph_get()
mn = Vector((1e9, 1e9, 1e9))
mx = Vector((-1e9, -1e9, -1e9))
plinth_mn = Vector((1e9, 1e9, 1e9))
plinth_mx = Vector((-1e9, -1e9, -1e9))
mesh_objs = []; lights = []; cams = []; missing_mat = []; mats_used = set()
total_verts = 0; total_faces = 0

for o in objs:
    if o.type == 'MESH':
        mesh_objs.append(o)
        oe = o.evaluated_get(dg)
        me = oe.to_mesh()
        total_verts += len(me.vertices)
        total_faces += len(me.polygons)
        for v in me.vertices:
            w = oe.matrix_world @ v.co
            mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
            if o.name == 'Ext_LimestonePlinth':
                plinth_mn = Vector(map(min, plinth_mn, w)); plinth_mx = Vector(map(max, plinth_mx, w))
        oe.to_mesh_clear()
        ms = [m.name for m in o.data.materials if m]
        if not ms: missing_mat.append(o.name)
        mats_used.update(ms)
    elif o.type == 'LIGHT':
        lights.append({"name": o.name, "visible_camera": bool(o.visible_camera), "energy": round(o.data.energy, 2)})
    elif o.type == 'CAMERA':
        cams.append(o.name)

unpacked = [i.name for i in bpy.data.images if i.source in {'FILE','SEQUENCE','MOVIE'} and i.packed_file is None]
ext_libs = [l.filepath for l in bpy.data.libraries]
text_scripts = [t.name for t in bpy.data.texts]
root = bpy.data.objects.get("AssetRoot_university_hall")

insp = {
    "asset_path": ASSET,
    "asset_sha256": digest,
    "scenes": [s.name for s in bpy.data.scenes],
    "active_scene": sc.name,
    "collections": [c.name for c in bpy.data.collections],
    "expected_collection_present": col is not None,
    "stray_objects_outside_collection": stray,
    "asset_root": {
        "name": root.name, "loc": [round(x, 4) for x in root.location],
        "rot_deg": [round(math.degrees(x), 3) for x in root.rotation_euler],
        "scale": [round(x, 4) for x in root.scale]
    } if root else None,
    "object_count": len(objs),
    "mesh_object_count": len(mesh_objs),
    "native_light_count": len(lights),
    "camera_visible_lights": [l["name"] for l in lights if l["visible_camera"]],
    "cameras_in_asset": cams,
    "total_verts": total_verts,
    "total_faces": total_faces,
    "bounds_min": [round(x, 4) for x in mn],
    "bounds_max": [round(x, 4) for x in mx],
    "size_m": [round(x, 4) for x in (mx - mn)],
    "plinth_bounds_xy": [[round(plinth_mn.x, 4), round(plinth_mx.x, 4)], [round(plinth_mn.y, 4), round(plinth_mx.y, 4)]],
    "unpacked_images": unpacked,
    "external_libraries": ext_libs,
    "text_scripts": text_scripts,
    "missing_material_objs": missing_mat,
    "materials_count": len(mats_used),
}
with open(os.path.join(REV_DIR, "inspection_report.json"), "w") as f:
    json.dump(insp, f, indent=2)
print("UH r06 INSPECTION:", json.dumps(insp, indent=2))

# Building local center (matching r05)
cx = 0.5 * (plinth_mn.x + plinth_mx.x)
cy = 0.5 * (plinth_mn.y + plinth_mx.y)
def pt(bx, by, bz):
    return Vector((cx + bx, cy + by, bz))

sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = 12
sc.cycles.use_denoising = True
try:
    sc.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception:
    pass
sc.cycles.max_bounces = 4
sc.cycles.diffuse_bounces = 2
sc.cycles.glossy_bounces = 2
sc.cycles.transmission_bounces = 4
sc.cycles.transparent_max_bounces = 4
sc.render.film_transparent = False
sc.view_settings.view_transform = 'Standard'
sc.view_settings.look = 'None'

w = bpy.data.worlds.new('VR_UH6_World')
w.use_nodes = True
nt = w.node_tree; nt.nodes.clear()
bg = nt.nodes.new('ShaderNodeBackground')
bg.inputs[0].default_value = (0.64, 0.74, 0.88, 1.0)
bg.inputs[1].default_value = 0.60
out = nt.nodes.new('ShaderNodeOutputWorld')
nt.links.new(bg.outputs[0], out.inputs[0])
sc.world = w

sun_d = bpy.data.lights.new('VR_UH6_Sun', 'SUN')
sun_d.energy = 2.6; sun_d.angle = math.radians(2.0)
sun = bpy.data.objects.new('VR_UH6_Sun', sun_d)
sc.collection.objects.link(sun)

bpy.ops.mesh.primitive_plane_add(size=240, location=(cx, cy, -0.02))
gnd = bpy.context.active_object; gnd.name = 'VR_UH6_Ground'
gm = bpy.data.materials.new('VR_UH6_GroundMat'); gm.use_nodes = True
gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.31, 0.32, 0.29, 1.0)
gm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.9
gnd.data.materials.append(gm)

cam_d = bpy.data.cameras.new('VR_UH6_Cam')
cam_d.clip_start = 0.1; cam_d.clip_end = 5000.0
cam = bpy.data.objects.new('VR_UH6_Cam', cam_d)
sc.collection.objects.link(cam)
sc.camera = cam

def render_view(name, loc, target, lens=30, ortho=None, exposure=-0.35, sun_rot=None, res=(800, 520), clip_start=0.1):
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.view_settings.exposure = exposure
    cam_d.clip_start = clip_start
    sun.rotation_euler = sun_rot if sun_rot else (math.radians(46), 0.0, math.radians(-125))
    if ortho:
        cam_d.type = 'ORTHO'; cam_d.ortho_scale = ortho
    else:
        cam_d.type = 'PERSP'; cam_d.lens = lens
    cam.location = loc
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(OUT_DIR, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", name)

sun_e = (math.radians(46), 0.0, math.radians(-125))
sun_w = (math.radians(46), 0.0, math.radians(55))

# Exterior spire tower & overall sanity views
render_view("ext_01_se_oblique", pt(34, -28, 2.8), pt(0, -3, 13.0), lens=28, sun_rot=sun_e)
render_view("ext_02_detail_spire_tower", pt(24, -22, 11.5), pt(7.5, -9.0, 21.5), lens=46, sun_rot=sun_e, res=(760, 680))
render_view("ext_03_spire_gable_sw_close", pt(-4, -24, 15.0), pt(8.0, -9.0, 21.8), lens=48, sun_rot=sun_w, res=(760, 600))

# Interior fix verification views (100% native lighting!)
render_view("int_01_student_commons", pt(5.5, -5.0, 4.35), pt(-1.5, 5.2, 5.4), lens=20, exposure=0.45, sun_rot=sun_e)
render_view("int_02_south_classroom_1f", pt(6.8, -19.2, 4.3), pt(0.8, -13.8, 4.2), lens=22, exposure=0.45, sun_rot=sun_e)
render_view("int_03_north_gallery_portal_1f", pt(-2.5, 2.0, 4.35), pt(-2.5, 9.5, 4.2), lens=22, exposure=0.45, sun_rot=sun_e)
# Ground North Men's Restroom (X=-8.5..-1.65, Y=-0.25..2.65)
render_view("int_04_ground_restroom_n", pt(-2.2, 1.7, 1.50), pt(-7.5, 0.8, 1.15), lens=18, exposure=0.55, sun_rot=sun_w)
# Ground South Women's Restroom (X=-8.5..-1.65, Y=-5.35..-0.40)
render_view("int_05_ground_restroom_s", pt(-2.2, -4.3, 1.50), pt(-7.8, -2.0, 1.15), lens=18, exposure=0.55, sun_rot=sun_w)

# Cutaway floor plans (Ground, 1F, 3F)
fill_d = bpy.data.lights.new('VR_UH6_CutFill', 'SUN')
fill_d.energy = 1.4
fill = bpy.data.objects.new('VR_UH6_CutFill', fill_d)
sc.collection.objects.link(fill)
fill.rotation_euler = (math.radians(15), 0.0, 0.0)

roof_names = {'Ext_RoofsSlate', 'Ext_RoofDiamonds', 'Ext_RoofMembrane', 'Ext_DormersSlate', 'Ext_DormersTrim', 'Ext_TowerBrick', 'Ext_TowerTrim', 'Int_AtticInterior', 'Ext_Cornice'}
for pname, cz in [("plan_00_ground", 2.15), ("plan_01_first", 6.2), ("plan_03_third", 14.3)]:
    hidden = []
    for o in objs:
        if o.type == 'MESH':
            zs = [(o.matrix_world @ Vector(c)).z for c in o.bound_box]
            if o.name in roof_names or min(zs) >= cz - 0.05:
                o.hide_render = True
                hidden.append(o)
    render_view(pname, pt(0, 0, 80.0), pt(0, 0, 0.0), ortho=48.0, exposure=0.25, res=(640, 680), clip_start=80.0 - cz, sun_rot=(math.radians(20), 0.0, math.radians(-125)))
    for o in hidden:
        o.hide_render = False

print("UNIVERSITY HALL r06 INDEPENDENT VERIFICATION RENDERS COMPLETE!")

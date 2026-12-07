import bpy, bmesh, os, json, math, hashlib
from mathutils import Vector

ASSET = "modular/buildings/massing_grissom_hall_01fd0e0.blend"
REV_DIR = os.path.abspath("audit/massing_grissom_hall_01fd0e0/second_pass/review_r03")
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
col = bpy.data.collections.get("Asset_massing_grissom_hall_01fd0e0")
objs = list(col.all_objects) if col else []
stray = [o.name for o in bpy.data.objects if col is None or o.name not in col.all_objects]
dg = bpy.context.evaluated_depsgraph_get()

mn = Vector((1e9, 1e9, 1e9)); mx = Vector((-1e9, -1e9, -1e9))
mesh_cnt = 0; lights = []; cams = []; missing_mat = []; mats_used = set()
total_verts = 0; total_faces = 0

for o in objs:
    if o.type == 'MESH':
        mesh_cnt += 1
        oe = o.evaluated_get(dg); me = oe.to_mesh()
        total_verts += len(me.vertices); total_faces += len(me.polygons)
        for v in me.vertices:
            w = oe.matrix_world @ v.co
            mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
        oe.to_mesh_clear()
        ms = [m.name for m in o.data.materials if m]
        if not ms: missing_mat.append(o.name)
        mats_used.update(ms)
    elif o.type == 'LIGHT':
        lights.append({
            "name": o.name,
            "visible_camera": bool(o.visible_camera),
            "visible_glossy": bool(o.visible_glossy),
            "visible_transmission": bool(o.visible_transmission),
        })
    elif o.type == 'CAMERA':
        cams.append(o.name)

unpacked = [i.name for i in bpy.data.images if i.source in {'FILE','SEQUENCE','MOVIE'} and i.packed_file is None]
packed = [i.name for i in bpy.data.images if i.packed_file is not None]
ext_libs = [l.filepath for l in bpy.data.libraries]
text_scripts = [t.name for t in bpy.data.texts]
root = bpy.data.objects.get("AssetRoot_massing_grissom_hall_01fd0e0")

manifest = json.load(open("modular/manifest.json"))
m_entry = [x for x in manifest["assets"] if x["id"] == "massing_grissom_hall_01fd0e0"][0]

insp = {
    "asset_path": ASSET,
    "asset_sha256": digest,
    "scenes": [s.name for s in bpy.data.scenes],
    "active_scene": sc.name,
    "collections": [c.name for c in bpy.data.collections],
    "expected_collection_present": col is not None,
    "stray_objects_outside_collection": stray,
    "asset_root": {
        "name": root.name, "loc": [round(x,4) for x in root.location],
        "rot_deg": [round(math.degrees(x),4) for x in root.rotation_euler],
        "scale": [round(x,4) for x in root.scale]
    } if root else None,
    "object_count": len(objs),
    "mesh_object_count": mesh_cnt,
    "native_light_count": len(lights),
    "camera_visible_lights": [l["name"] for l in lights if l["visible_camera"]],
    "glossy_visible_lights": [l["name"] for l in lights if l["visible_glossy"]],
    "transmission_visible_lights": [l["name"] for l in lights if l["visible_transmission"]],
    "cameras_in_asset": cams,
    "total_verts": total_verts,
    "total_faces": total_faces,
    "bounds_min": [round(x,4) for x in mn],
    "bounds_max": [round(x,4) for x in mx],
    "size_m": [round(x,4) for x in (mx - mn)],
    "manifest_entry": m_entry,
    "packed_images": packed,
    "unpacked_images": unpacked,
    "external_libraries": ext_libs,
    "text_scripts": text_scripts,
    "missing_material_objs": missing_mat,
    "materials_count": len(mats_used),
}
with open(os.path.join(REV_DIR, "inspection_report.json"), "w") as f:
    json.dump(insp, f, indent=2)
print("GRIS r03 INSPECTION:", json.dumps(insp, indent=2))

# Grissom world coordinate frame
ORIGIN_X = 218.3422
ORIGIN_Y = -138.2622
YAW_RAD = math.radians(0.612)
COS_Y = math.cos(YAW_RAD); SIN_Y = math.sin(YAW_RAD)
def to_world(u, v, z):
    return Vector((ORIGIN_X + u * COS_Y - v * SIN_Y, ORIGIN_Y + u * SIN_Y + v * COS_Y, z))

def setup_scene(sc, exposure=-0.25):
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
    sc.cycles.samples = 12; sc.cycles.use_denoising = True
    try: sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception: pass
    sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 4; sc.cycles.transparent_max_bounces = 6
    sc.render.film_transparent = False
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'None'
    sc.view_settings.exposure = exposure
    w = bpy.data.worlds.new('VR_GRIS_W'); w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear()
    bg = nt.nodes.new('ShaderNodeBackground')
    bg.inputs['Color'].default_value = (0.58, 0.68, 0.82, 1.0)
    bg.inputs['Strength'].default_value = 0.90
    out = nt.nodes.new('ShaderNodeOutputWorld'); nt.links.new(bg.outputs['Background'], out.inputs['Surface'])
    sc.world = w
    sd = bpy.data.lights.new('VR_GRIS_Sun', 'SUN'); sd.energy = 3.2; sd.angle = math.radians(1.5)
    sun = bpy.data.objects.new('VR_GRIS_Sun', sd); sc.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(50), math.radians(15), math.radians(135))
    bpy.ops.mesh.primitive_plane_add(size=260, location=(ORIGIN_X + 20.0, ORIGIN_Y + 30.0, -0.02))
    g = bpy.context.active_object; g.name = 'VR_GRIS_Ground'
    gm = bpy.data.materials.new('VR_GRIS_GM'); gm.use_nodes = True
    gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.28, 0.29, 0.27, 1.0)
    gm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.92
    g.data.materials.append(gm)
    cd = bpy.data.cameras.new('VR_GRIS_Cam'); cd.clip_start = 0.08; cd.clip_end = 500.0
    cam = bpy.data.objects.new('VR_GRIS_Cam', cd); sc.collection.objects.link(cam); sc.camera = cam
    return sun, cam, cd

sun, cam, cd = setup_scene(sc, exposure=-0.25)

def rview(name, loc, tgt, lens=30.0, ortho=None, exp=-0.25, sun_rot=None, res=(800, 520)):
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.view_settings.exposure = exp
    sun.rotation_euler = sun_rot if sun_rot else (math.radians(50), math.radians(15), math.radians(135))
    if ortho:
        cd.type = 'ORTHO'; cd.ortho_scale = ortho
    else:
        cd.type = 'PERSP'; cd.lens = lens
    p0 = to_world(*loc); p1 = to_world(*tgt)
    cam.location = p0
    cam.rotation_euler = (p1 - p0).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(OUT_DIR, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", name)

sun_se = (math.radians(50), math.radians(15), math.radians(135))
sun_nw = (math.radians(50), math.radians(15), math.radians(-45))

# 7 Exterior views
rview("ext_01_east_colonnade", (57.5, 29.8, 4.2), (38.5, 29.8, 7.6), lens=34.0, sun_rot=sun_se)
rview("ext_02_se_grant_hero", (62.0, -14.0, 4.5), (32.0, 26.0, 8.8), lens=32.0, sun_rot=sun_se)
rview("ext_03_south_1906", (19.65, -34.0, 3.2), (19.65, 0.0, 7.8), lens=30.0, sun_rot=sun_se)
rview("ext_04_sw_oblique", (-22.0, -24.0, 5.0), (14.0, 18.0, 7.5), lens=32.0, sun_rot=sun_nw)
rview("ext_05_nw_courtyard", (-16.0, 62.0, 12.0), (22.0, 32.0, 7.5), lens=34.0, sun_rot=sun_nw)
rview("ext_06_detail_ionic_portal", (49.0, 26.0, 5.2), (38.8, 30.2, 6.4), lens=38.0, sun_rot=sun_se)
rview("ext_07_roof_ortho", (19.0, 31.0, 80.0), (19.0, 31.0, 0.0), ortho=70.0, sun_rot=sun_se, res=(680, 780))

# 10 Interior views (100% NATIVE ASSET LIGHTING!)
rview("int_01_f1_student_center", (23.2, 22.8, 1.75), (32.5, 32.5, 2.25), lens=20.0, exp=0.25, sun_rot=sun_se)
rview("int_02_f1_advising_hightop", (29.0, 31.8, 1.65), (27.8, 38.5, 1.65), lens=21.0, exp=0.25, sun_rot=sun_se)
rview("int_03_f1_corridor_alcove", (18.8, 12.6, 1.65), (10.5, 15.8, 1.55), lens=21.0, exp=0.25, sun_rot=sun_se)
rview("int_04_f1_gris103", (24.5, 3.2, 1.65), (34.0, 7.5, 1.50), lens=21.0, exp=0.25, sun_rot=sun_se)
rview("int_05_f1_work_cafe", (26.5, 41.2, 1.65), (32.5, 52.0, 1.55), lens=21.0, exp=0.25, sun_rot=sun_se)
rview("int_06_f2_grad_hub", (30.5, 21.2, 7.25), (32.5, 39.0, 7.15), lens=21.0, exp=0.25, sun_rot=sun_se)
rview("int_07_f2_gris225", (25.0, 3.2, 7.15), (33.5, 7.2, 6.85), lens=21.0, exp=0.25, sun_rot=sun_se)
rview("int_08_f2_courtyard_team", (17.2, 16.2, 7.15), (12.2, 20.8, 6.95), lens=20.0, exp=0.25, sun_rot=sun_nw)
rview("int_09_f3_faculty_corr", (28.6, 25.2, 12.15), (24.5, 38.0, 12.00), lens=21.0, exp=0.25, sun_rot=sun_se)
rview("int_10_f1_restroom", (9.2, 16.0, 1.60), (6.2, 21.0, 1.35), lens=20.0, exp=0.25, sun_rot=sun_nw)

# 3 Bisected floor-plan cutaways
for nm, z_cut, z_cam in [("plan_01_first", 3.35, 36.0), ("plan_02_second", 8.65, 42.0), ("plan_03_third", 13.05, 48.0)]:
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(ASSET))
    sc = bpy.context.scene
    sun, cam, cd = setup_scene(sc, exposure=0.10)
    for obj in list(bpy.data.objects):
        if obj.type != 'MESH' or obj.name.startswith('VR_'): continue
        bm = bmesh.new(); bm.from_mesh(obj.data)
        inv = obj.matrix_world.inverted()
        p_co = inv @ Vector((ORIGIN_X, ORIGIN_Y, z_cut))
        p_no = (inv.to_3x3() @ Vector((0, 0, 1))).normalized()
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=p_co, plane_no=p_no, clear_outer=True)
        bm.to_mesh(obj.data); bm.free()
    rview(nm, (19.0, 31.0, z_cam), (19.0, 31.0, z_cut - 1.5), ortho=68.0, exp=0.10, sun_rot=sun_se, res=(680, 860))

print("GRISSOM HALL r03 INDEPENDENT VERIFICATION RENDERS COMPLETE!")

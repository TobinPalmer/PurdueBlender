import bpy, bmesh, os, json, math, hashlib
from mathutils import Vector

ASSET = "modular/buildings/krannert_building.blend"
REV_DIR = os.path.abspath("audit/krannert_building/second_pass/review_r04")
OUT_DIR = os.path.join(REV_DIR, "renders")
os.makedirs(OUT_DIR, exist_ok=True)

h = hashlib.sha256()
with open(ASSET, "rb") as f:
    for chunk in iter(lambda: f.read(1 << 20), b""):
        h.update(chunk)
digest = h.hexdigest()

bpy.ops.wm.open_mainfile(filepath=os.path.abspath(ASSET))
sc = bpy.context.scene
col = bpy.data.collections.get("Asset_krannert_building")
objs = list(col.all_objects) if col else []
stray = [o.name for o in bpy.data.objects if o not in objs]
root = bpy.data.objects.get("AssetRoot_krannert_building")

mn = Vector((1e9, 1e9, 1e9))
mx = Vector((-1e9, -1e9, -1e9))
mesh_cnt = 0
total_verts = 0
total_faces = 0
lights = []
cams = []
missing_mat = []
mats_used = set()

for o in objs:
    if o.type == 'MESH':
        mesh_cnt += 1
        total_verts += len(o.data.vertices)
        total_faces += len(o.data.polygons)
        if not o.data.materials:
            missing_mat.append(o.name)
        for m in o.data.materials:
            if m:
                mats_used.add(m.name)
        for c in o.bound_box:
            wc = o.matrix_world @ Vector(c)
            mn = Vector((min(mn.x, wc.x), min(mn.y, wc.y), min(mn.z, wc.z)))
            mx = Vector((max(mx.x, wc.x), max(mx.y, wc.y), max(mx.z, wc.z)))
    elif o.type == 'LIGHT':
        lights.append({
            "name": o.name, "type": o.data.type,
            "visible_camera": bool(o.visible_camera),
            "visible_glossy": bool(o.visible_glossy),
            "visible_transmission": bool(o.visible_transmission),
        })
    elif o.type == 'CAMERA':
        cams.append(o.name)

packed = [i.name for i in bpy.data.images if i.packed_file]
unpacked = [i.name for i in bpy.data.images if not i.packed_file and i.filepath]
ext_libs = [l.filepath for l in bpy.data.libraries]
ext_fonts = [fn.filepath for fn in bpy.data.fonts if fn.filepath and fn.filepath != '<builtin>' and not fn.packed_file]
text_scripts = [t.name for t in bpy.data.texts]

manifest = json.load(open("modular/manifest.json"))
m_entry = [x for x in manifest["assets"] if x["id"] == "krannert_building"][0]

insp = {
    "asset_path": ASSET,
    "asset_sha256": digest,
    "scenes": [s.name for s in bpy.data.scenes],
    "active_scene": sc.name,
    "collections": [c.name for c in bpy.data.collections],
    "expected_collection_present": col is not None,
    "stray_objects_outside_collection": stray,
    "asset_root": {
        "name": root.name,
        "loc": [round(x, 4) for x in root.location],
        "rot_deg": [round(math.degrees(x), 4) for x in root.rotation_euler],
        "scale": [round(x, 4) for x in root.scale],
    } if root else None,
    "object_count": len(objs),
    "mesh_object_count": mesh_cnt,
    "native_light_count": len(lights),
    "camera_visible_lights": [l["name"] for l in lights if l["visible_camera"]],
    "cameras_in_asset": cams,
    "total_verts": total_verts,
    "total_faces": total_faces,
    "bounds_min": [round(x, 4) for x in mn],
    "bounds_max": [round(x, 4) for x in mx],
    "size_m": [round(x, 4) for x in (mx - mn)],
    "manifest_entry": m_entry,
    "packed_images": packed,
    "unpacked_images": unpacked,
    "external_libraries": ext_libs,
    "external_fonts": ext_fonts,
    "text_scripts": text_scripts,
    "missing_material_objs": missing_mat,
    "materials_count": len(mats_used),
}
with open(os.path.join(REV_DIR, "inspection_report.json"), "w") as f:
    json.dump(insp, f, indent=2)
print("KRAN r04 INSPECTION:", json.dumps(insp, indent=2))

def setup_scene(sc, rx=860, ry=540, samples=10, exposure=-0.30, is_interior=False):
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception:
        pass
    sc.cycles.max_bounces = 5 if is_interior else 4
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 4
    sc.cycles.transparent_max_bounces = 6
    sc.render.resolution_x = rx
    sc.render.resolution_y = ry
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    sc.view_settings.exposure = exposure
    w = bpy.data.worlds.new('VR_KRAN_W')
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    bg = nt.nodes.new('ShaderNodeBackground')
    bg.inputs['Color'].default_value = (0.64, 0.74, 0.88, 1.0)
    bg.inputs['Strength'].default_value = 0.85 if is_interior else 0.65
    out = nt.nodes.new('ShaderNodeOutputWorld')
    nt.links.new(bg.outputs['Background'], out.inputs['Surface'])
    sc.world = w

    bpy.ops.mesh.primitive_plane_add(size=480, location=(0, 0, -0.02))
    g = bpy.context.active_object
    g.name = "VR_KRAN_Ground"
    gm = bpy.data.materials.new("VR_KRAN_GroundMat")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.31, 0.32, 0.29, 1.0)
    g.data.materials.append(gm)

    sun_d = bpy.data.lights.new("VR_KRAN_Sun", 'SUN')
    sun_d.energy = 3.0
    sun_d.angle = math.radians(1.8)
    sun = bpy.data.objects.new("VR_KRAN_Sun", sun_d)
    sc.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(46), 0.0, math.radians(-28))
    return sun

def add_cam(sc, loc, tgt, lens=28, ortho=None, clip_start=0.08):
    for o in list(sc.collection.objects):
        if o.type == 'CAMERA':
            bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new("VR_KRAN_Cam")
    cd.lens = lens
    cd.clip_start = clip_start
    cd.clip_end = 5000.0
    if ortho:
        cd.type = 'ORTHO'
        cd.ortho_scale = ortho
    co = bpy.data.objects.new("VR_KRAN_Cam", cd)
    sc.collection.objects.link(co)
    co.location = Vector(loc)
    co.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = co
    return co

sun = setup_scene(sc, rx=860, ry=540, samples=10, exposure=-0.35, is_interior=False)

ext_views = [
    ("ext_01_north_wikimedia", (18.0, 96.0, 4.8), (3.0, 17.3, 15.8), 28, None, -28),
    ("ext_02_nw_oblique", (-68.0, 74.0, 6.0), (0.0, 10.0, 16.0), 26, None, -120),
    ("ext_03_north_canopy_closeup", (12.0, 40.0, 3.0), (3.0, 18.5, 3.2), 30, None, -28),
    ("ext_04_east_skybridge", (74.0, 34.0, 5.5), (34.0, 7.0, 13.5), 28, None, -28),
    ("ext_05_south_courtyard", (46.0, -64.0, 7.5), (4.0, -8.0, 14.5), 26, None, 150),
    ("ext_06_west_dock", (-82.0, -34.0, 7.0), (-24.0, -6.0, 14.5), 26, None, 150),
    ("ext_07_hero_oblique_ne", (76.0, 88.0, 56.0), (2.0, 2.0, 14.5), 32, None, -28),
    ("ext_08_roof_ortho", (1.5, 0.5, 165.0), (1.5, 0.5, 0.0), 35, 118.0, -28),
]

for nm, loc, tgt, lens, ortho, yaw in ext_views:
    sun.rotation_euler = (math.radians(46), 0.0, math.radians(yaw))
    if ortho:
        sc.render.resolution_x = 900
        sc.render.resolution_y = 660
    else:
        sc.render.resolution_x = 860
        sc.render.resolution_y = 540
    add_cam(sc, loc, tgt, lens=lens, ortho=ortho)
    sc.render.filepath = os.path.join(OUT_DIR, nm + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", nm)

# 100%-Native Eye-Level Interior Views (NO external fill lights!)
sc.render.resolution_x = 860
sc.render.resolution_y = 540
sc.cycles.samples = 12
sc.cycles.max_bounces = 5
sc.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.85
sun.rotation_euler = (math.radians(46), 0.0, math.radians(-28))

int_views = [
    ("int_01_1f_drawing_room", (31.0, 13.8, 1.85), (15.0, 11.2, 1.35), 21, 1.15),
    ("int_02_1f_helical_stair", (8.8, 7.2, 1.75), (4.6, 0.2, 2.45), 21, 1.15),
    ("int_03_1f_krannert_auditorium", (-11.9, -5.6, 4.15), (-11.9, -19.5, 2.55), 21, 1.25),
    ("int_04_2f_parrish_winding", (-2.8, 14.2, 6.45), (12.5, 7.5, 5.75), 21, 1.15),
    ("int_05_2f_parrish_daybeds", (13.6, 8.2, 6.25), (20.8, 12.6, 5.55), 21, 1.15),
    ("int_06_2f_bloomberg_lab", (-13.0, 6.2, 6.35), (-22.0, 13.5, 6.10), 21, 1.15),
    ("int_07_2f_rawls_skybridge", (33.5, 6.7, 6.30), (40.8, 6.7, 6.20), 21, 1.15),
    ("int_08_3f_case_classroom", (12.6, 14.8, 11.45), (1.6, 11.8, 10.25), 21, 1.15),
    ("int_09_7f_executive_boardroom", (15.5, 14.8, 28.45), (3.5, 11.8, 27.95), 21, 1.15),
]

for nm, loc, tgt, lens, exp in int_views:
    sc.view_settings.exposure = exp
    add_cam(sc, loc, tgt, lens=lens)
    sc.render.filepath = os.path.join(OUT_DIR, nm + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", nm)

# 5 Bisected Orthographic Cutaway Floor Plans
plans = [
    ("plan_01_1f", 2.05),
    ("plan_02_2f_parrish", 6.65),
    ("plan_03_3f_case", 11.10),
    ("plan_04_5f_faculty", 19.90),
    ("plan_05_7f_exec", 28.70),
]
for nm, zcut in plans:
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(ASSET))
    sc = bpy.context.scene
    col = bpy.data.collections["Asset_krannert_building"]
    for o in list(col.all_objects):
        if o.type == 'MESH':
            bm = bmesh.new()
            bm.from_mesh(o.data)
            inv = o.matrix_world.inverted()
            p_loc = inv @ Vector((0, 0, zcut))
            n_loc = (inv.to_3x3() @ Vector((0, 0, 1))).normalized()
            geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
            if geom:
                bmesh.ops.bisect_plane(bm, geom=geom, plane_co=p_loc, plane_no=n_loc, clear_outer=True, clear_inner=False)
            bm.to_mesh(o.data)
            bm.free()
            o.data.update()
    sun = setup_scene(sc, rx=900, ry=640, samples=10, exposure=-0.15, is_interior=False)
    sun.rotation_euler = (math.radians(30), 0.0, math.radians(-25))
    add_cam(sc, (1.5, 0.5, 165.0), (1.5, 0.5, 0.0), ortho=116.0)
    sc.render.filepath = os.path.join(OUT_DIR, nm + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", nm)

print("KRANNERT BUILDING r04 INDEPENDENT VERIFICATION RENDERS COMPLETE!")

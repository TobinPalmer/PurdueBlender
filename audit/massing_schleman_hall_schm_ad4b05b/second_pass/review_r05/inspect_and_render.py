import bpy, bmesh, os, json, math, hashlib
from mathutils import Vector

ASSET = "modular/buildings/massing_schleman_hall_schm_ad4b05b.blend"
REV_DIR = os.path.abspath("audit/massing_schleman_hall_schm_ad4b05b/second_pass/review_r05")
OUT_DIR = os.path.join(REV_DIR, "renders")
os.makedirs(OUT_DIR, exist_ok=True)

h = hashlib.sha256()
with open(ASSET, "rb") as f:
    for chunk in iter(lambda: f.read(1 << 20), b""):
        h.update(chunk)
digest = h.hexdigest()

bpy.ops.wm.open_mainfile(filepath=ASSET)
sc = bpy.context.scene
col = bpy.data.collections.get("Asset_massing_schleman_hall_schm_ad4b05b")
objs = list(col.all_objects) if col else []
stray = [o.name for o in bpy.data.objects if o not in objs]
root = bpy.data.objects.get("AssetRoot_massing_schleman_hall_schm_ad4b05b")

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
            "name": o.name,
            "type": o.data.type,
            "energy": round(o.data.energy, 2),
            "visible_camera": bool(o.visible_camera),
            "visible_glossy": bool(o.visible_glossy),
            "visible_transmission": bool(o.visible_transmission),
        })
    elif o.type == 'CAMERA':
        cams.append(o.name)

packed = [i.name for i in bpy.data.images if i.packed_file]
unpacked = [i.name for i in bpy.data.images if not i.packed_file and i.filepath]
ext_libs = [l.filepath for l in bpy.data.libraries]
text_scripts = [t.name for t in bpy.data.texts]

manifest = json.load(open("modular/manifest.json"))
m_entry = [x for x in manifest["assets"] if x["id"] == "massing_schleman_hall_schm_ad4b05b"][0]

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
    "glossy_visible_lights": [l["name"] for l in lights if l["visible_glossy"]],
    "transmission_visible_lights": [l["name"] for l in lights if l["visible_transmission"]],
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
    "text_scripts": text_scripts,
    "missing_material_objs": missing_mat,
    "materials_count": len(mats_used),
}
with open(os.path.join(REV_DIR, "inspection_report.json"), "w") as f:
    json.dump(insp, f, indent=2)
print("SCHM r05 INSPECTION:", json.dumps(insp, indent=2))

CX = -127.8054
CY = -176.7655
THETA = math.radians(1.2786)
COS_T = math.cos(THETA)
SIN_T = math.sin(THETA)

def uvz(u, v, z):
    return Vector((CX + u * COS_T - v * SIN_T, CY + u * SIN_T + v * COS_T, z))

def setup_scene(sc, rx=860, ry=560, samples=10, exposure=-0.20, sky_col=(0.66, 0.75, 0.88), sky_str=0.72):
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception:
        pass
    sc.cycles.max_bounces = 6
    sc.cycles.diffuse_bounces = 3
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 5
    sc.cycles.transparent_max_bounces = 6
    sc.render.resolution_x = rx
    sc.render.resolution_y = ry
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'None'
    sc.view_settings.exposure = exposure
    w = bpy.data.worlds.new('VR_SCHM_W')
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    bg = nt.nodes.new('ShaderNodeBackground')
    bg.inputs['Color'].default_value = (*sky_col, 1.0)
    bg.inputs['Strength'].default_value = sky_str
    out = nt.nodes.new('ShaderNodeOutputWorld')
    nt.links.new(bg.outputs['Background'], out.inputs['Surface'])
    sc.world = w

    bpy.ops.mesh.primitive_plane_add(size=400, location=(CX, CY, -0.02))
    g = bpy.context.active_object
    g.name = "VR_SCHM_Ground"
    gm = bpy.data.materials.new("VR_SCHM_GroundMat")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.30, 0.31, 0.29, 1.0)
    g.data.materials.append(gm)

    sun_d = bpy.data.lights.new("VR_SCHM_Sun", 'SUN')
    sun_d.energy = 3.0
    sun_d.angle = math.radians(1.8)
    sun = bpy.data.objects.new("VR_SCHM_Sun", sun_d)
    sc.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(46), 0.0, math.radians(-38))
    return sun

def add_cam(sc, loc, tgt, lens=28, ortho=None):
    for o in list(sc.collection.objects):
        if o.type == 'CAMERA':
            bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new("VR_SCHM_Cam")
    cd.lens = lens
    cd.clip_start = 0.05
    cd.clip_end = 2000.0
    if ortho:
        cd.type = 'ORTHO'
        cd.ortho_scale = ortho
    co = bpy.data.objects.new("VR_SCHM_Cam", cd)
    sc.collection.objects.link(co)
    co.location = loc
    co.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = co
    return co

sun = setup_scene(sc, rx=860, ry=560, samples=10, exposure=-0.20)

ext_views = [
    ("ext_01_se_oval_hero", uvz(45.0, -39.0, 2.8), uvz(3.5, -2.0, 7.0), 34, None, -38),
    ("ext_02_east_portal_detail", uvz(18.5, 12.2, 2.3), uvz(9.8, 12.4, 3.1), 38, None, -38),
    ("ext_03_south_end", uvz(14.0, -44.0, 2.2), uvz(-1.5, -26.5, 6.2), 30, None, -30),
    ("ext_04_west_founders_hero", uvz(-46.0, 34.0, 2.8), uvz(-4.0, 0.5, 7.0), 34, None, 128),
    ("ext_05_sw_arch_detail", uvz(-22.5, -15.5, 2.6), uvz(-11.2, -10.9, 6.2), 32, None, 128),
    ("ext_06_ne_north_oblique", uvz(38.0, 42.0, 4.5), uvz(1.0, 4.0, 7.2), 32, None, -130),
    ("ext_07_roof_ortho", uvz(0.0, 0.0, 85.0), uvz(0.0, 0.0, 0.0), 35, 62.0, -38),
]

for nm, loc, tgt, lens, ortho, yaw_deg in ext_views:
    sun.rotation_euler = (math.radians(46), 0.0, math.radians(yaw_deg))
    if ortho:
        sc.render.resolution_x = 700
        sc.render.resolution_y = 1040
    else:
        sc.render.resolution_x = 860
        sc.render.resolution_y = 560
    add_cam(sc, loc, tgt, lens=lens, ortho=ortho)
    sc.render.filepath = os.path.join(OUT_DIR, nm + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", nm)

# 100%-Native Eye-Level Interior Views (NO external interior lights!)
sc.render.resolution_x = 860
sc.render.resolution_y = 560
sc.cycles.samples = 12
sc.view_settings.exposure = 0.45
sun.rotation_euler = (math.radians(44), 0.0, math.radians(115))

int_views = [
    ("int_01_f1_east_vestibule", uvz(2.4, -12.4, 2.05), uvz(9.6, -12.35, 1.95), 24),
    ("int_02_f1_corridor", uvz(0.0, -12.5, 2.05), uvz(0.0, 10.0, 1.95), 24),
    ("int_03_f1_classroom_112", uvz(10.5, -25.2, 2.10), uvz(2.5, -15.0, 1.70), 24),
    ("int_04_f1_sw_lounge_108", uvz(-10.5, -25.0, 2.10), uvz(-2.8, -15.5, 1.70), 24),
    ("int_05_west_arched_stairwell", uvz(-6.50, -12.35, 7.65), uvz(-10.95, -10.90, 8.95), 20),
    ("int_06_f2_odos_207", uvz(3.0, -3.5, 6.05), uvz(5.8, 4.4, 6.00), 24),
    ("int_07_f2_osrr_216", uvz(10.8, -25.2, 6.10), uvz(2.8, -15.2, 5.65), 24),
    ("int_08_f2_sls_library", uvz(-10.8, -15.6, 6.05), uvz(-3.0, -23.5, 5.60), 24),
    ("int_09_f3_classroom_and_hub", uvz(10.5, 25.0, 10.10), uvz(2.5, 15.0, 9.70), 24),
    ("int_10_f3_corridor_and_hub", uvz(-7.5, -4.0, 10.05), uvz(-2.5, 6.0, 9.75), 24),
]

for nm, loc, tgt, lens in int_views:
    add_cam(sc, loc, tgt, lens=lens)
    sc.render.filepath = os.path.join(OUT_DIR, nm + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", nm)

# 3 Bisected Orthographic Cutaway Floor Plans
plans = [
    ("plan_01_first", 3.55),
    ("plan_02_second", 7.55),
    ("plan_03_third", 11.55),
]
for nm, zcut in plans:
    bpy.ops.wm.open_mainfile(filepath=ASSET)
    sc = bpy.context.scene
    for o in list(bpy.data.objects):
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
    sun = setup_scene(sc, rx=700, ry=1060, samples=10, exposure=0.20, sky_col=(0.86, 0.88, 0.90), sky_str=0.90)
    sun.data.energy = 1.6
    sun.rotation_euler = (math.radians(22), 0.0, math.radians(25))
    add_cam(sc, uvz(0.0, 0.0, 60.0), uvz(0.0, 0.0, 0.0), ortho=60.0)
    sc.render.filepath = os.path.join(OUT_DIR, nm + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", nm)

print("SCHLEMAN HALL r05 INDEPENDENT VERIFICATION RENDERS COMPLETE!")
